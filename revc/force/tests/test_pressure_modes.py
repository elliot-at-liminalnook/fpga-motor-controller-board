"""Check pressure damping against independent limits and clock sequences."""
from types import SimpleNamespace
import unittest

import numpy as np
from scipy.linalg import expm

from revc.held import Mismatch
from ..damp import choices,mix
from ..finger import FS,WORLD,run,schedule
from ..pressure_modes import (fixture,plant,face_load,mechanics,transitions,dominant,
                               window,DEPTH,PERIOD)
from ..observer import design


class PressureModesTest(unittest.TestCase):
    def test_travel_model_and_static_compliance(self):
        for i in (0,1,2,19):
            _,world,_=fixture(i,10.5)
            w=SimpleNamespace(**(WORLD|world))
            for z in (.00001,.00032,w.face_knee,w.face_knee+w.face_ramp,.0009):
                k=face_load(w,z)[1]
                h=1.e-11
                d=(face_load(w,z+h)[0]-face_load(w,z-h)[0])/(2.*h)
                self.assertAlmostEqual(d/k,1.,delta=1.e-6)
            K=1./w.pad
            mat,read,ks,kf=mechanics(w,10.5,K)
            amp=1./(w.kt*w.ratio/w.radius)
            z,y=1./K,1./K+1./kf
            x=y+1./ks
            equilibrium=np.array([x,0.,amp,amp,y,0.,z,0.,amp*(w.r+w.feed)])
            self.assertLess(max(abs(mat@equilibrium)),2.e-8)
            self.assertAlmostEqual(read@equilibrium,w.gain)

    def test_periodic_sensor(self):
        # One force impulse sequence sampled every 1/921600 s.
        # Compare the scheduled sums with five independent running means.
        w=SimpleNamespace(**(WORLD|fixture(5,10.5)[1]))
        mat,read,_,_=mechanics(w,10.5,1./w.pad)
        # Start from unrelated states each control interval and combine
        # the results three times through the full schedule.
        n=3*PERIOD
        states=np.random.default_rng(246).normal(size=(n,9))
        states[:,[0,4,6]]*=1.e-5
        t=np.arange(1,1152*3+1)/921600.
        frame=np.ceil(t*FS-1.e-10).astype(int)-1
        q=np.rint((t*FS-frame)*1152).astype(int)
        transfers={j:read@expm(mat*j/(1152*FS)) for j in set(q)}
        samples=np.array([transfers[tick]@states[k] for k,tick in zip(frame,q,strict=True)])
        for _ in range(5):
            samples=np.convolve(samples,np.ones(64)/64.)[:len(samples)]
        summed=samples[63::64]
        issued=.5*(summed[::2]+summed[1::2])
        for lag in (0.,20.,76.5,137.8):
            h=window(mat,read,lag)
            future=np.zeros(n+DEPTH)
            for k in range(n):
                future[k+1:k+1+DEPTH]+=h[k%PERIOD]@states[k]
            latest=np.floor((np.arange(n+1)/FS-lag*1.e-6)*7200+1.e-9).astype(int)-1
            r=np.where(latest>=0,issued[latest],0.)
            np.testing.assert_allclose(future[:n+1],r,atol=1.e-9,rtol=1.e-9)

    def test_oscillation_can_be_induced_and_removed(self):
        q,w,_=fixture(5,10.5)
        m=plant(w,10.5,1./w["pad"])
        laws=choices()
        def growth(k): return dominant(m,q["law"]|laws[k],.59)
        self.assertGreater(growth("fast")[0],60.)
        self.assertAlmostEqual(growth("fast")[1],m.tone,delta=18.)
        self.assertLess(growth("slow")[0],-60.)
        for k in (dict(damper=1.),dict(delay=1.),dict(lead=.01)):
            with self.assertRaises(Mismatch):
                transitions(m,q["law"]|k,.59)

    def test_fixed_coefficients_and_load_threshold(self):
        from ..steady import BOUNDED
        from ..hold_margin import sample,variation
        for load in (1.,2.,4.):
            m,q,scale,route=sample(2,load,variation()[2])
            a=transitions(m,q|BOUNDED,scale)
            b=transitions(m,q,scale)
            self.assertEqual(len(a),25)
            # The two filters have internal states even when they
            # have no effect on the mechanics or the drive.
            if load==1.:
                np.testing.assert_allclose(a[:,:8],b[:,:8],atol=1.e-14)
            else:
                self.assertGreater(abs(a[:,:8]-b[:,:8]).max(),1.e-8)
            self.assertTrue(np.isfinite(a).all())

    def test_damping_is_off_when_unloaded(self):
        base=design(4.,"motion")["law"]
        x=schedule(.06,surface=.09,target=.00981)
        ref=run(x,loop=base)
        y=run(x,loop=base|mix())
        np.testing.assert_array_equal(y.portion,0.)
        np.testing.assert_array_equal(ref.amps,y.amps)
        for k in (dict(rate_share=1.1),dict(rate_cutoff=0.),dict(rate_stroke=-.1),
                  dict(rate_slew=0.),dict(rate_motion=0.)):
            with self.assertRaises(Mismatch): run(x,loop=base|mix()|k)


if __name__=="__main__":
    unittest.main()
