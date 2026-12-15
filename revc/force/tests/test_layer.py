"""Independent limits for the radial, interpolated and moving contacts."""
import unittest

import numpy as np

from revc.held import Mismatch
from .. import GF
from ..layer import disk,flat,parabola,psi
from ..coating import Layer,DEPTHS,interpolate,read
from ..finger import run,balance,schedule


class LayerTest(unittest.TestCase):
    def test_disk_halfspace_and_hertz(self):
        self.assertAlmostEqual(disk(0.,1.),2.)
        self.assertAlmostEqual(disk(1.,1.),4./np.pi)
        self.assertAlmostEqual(disk(100.,1.),.01,delta=.000001)
        self.assertLess(abs(flat(0.,n=384)-1.),.001)
        f,a,p=parabola(0.,n=384)
        self.assertAlmostEqual(f,1.,delta=2.e-4)
        self.assertAlmostEqual(a,1.,delta=.005)
        self.assertAlmostEqual(p,2./np.pi,delta=.0001)
        self.assertLess(psi(np.array([.01]),.5).item(),psi(np.array([.01]),.49).item())
        self.assertGreater(flat(2.,.5),flat(2.,None))

    def test_power_integral_and_inverse(self):
        for mode in (1,2,3):
            layer=Layer(mode=mode)
            z=DEPTHS[1:-2:3]*1.017
            loads=np.array([layer.at(d*layer.unit) for d in z])
            self.assertTrue(np.all(np.diff(loads[:,0])>0.))
            for d,(f,u,*_) in zip(z,loads,strict=True):
                q=d*layer.unit
                change=1.e-5*q
                slope=(layer.at(q+change)[1]-layer.at(q-change)[1])/(2.*change)
                self.assertAlmostEqual(slope/f,1.,delta=5.e-7)
            for i in (0,1):
                d=layer.inverse(GF)
                self.assertAlmostEqual(layer.inverse(layer.at(d)[i],i),d,delta=1.e-13)
            with self.assertRaises(Mismatch): interpolate(DEPTHS[-1],read()[mode])

    def test_feedback_misses_the_first_peak_on_thin_rubber(self):
        from ..collision import guarded
        r,d=guarded(6,"thin",refine=2.)
        i=np.argmax(r.peak)
        self.assertGreater(r.peak[i],1.7*GF)
        self.assertLess(abs(r.estimated[i]),.1*GF)
        self.assertEqual((d["complete"],d["stable"],d["small"]),(0,1,1))

    def test_static_reaction_in_cpp(self):
        # Match the pressure to a stationary opposing force. An active
        # spring would drift, and a swapped thickness or modulus fails.
        for mode in (1,2,3):
            layer=Layer(mode=mode)
            for load in (.25*GF,GF,.12):
                x=layer.inverse(load)
                w=layer.inputs()|dict(x0=x,magnet=0.,viscous=0.)
                a=run(schedule(.006,target=0.,external=-load),w,dict(drive=0.))
                np.testing.assert_allclose(a.actual,load,rtol=2.e-9)
                self.assertLess(max(abs(a.x-x)),1.e-12)
        with self.assertRaises(Mismatch):
            run(schedule(.005),dict(contact_law=1))
        with self.assertRaises(Mismatch):
            run(schedule(.005),Layer().inputs()|dict(g1=.1))

    def test_kinetic_energy_predicts_first_impact_without_a_drive(self):
        mass=.010+.000002*(4./.04)**2
        for layer in (Layer(),Layer(.015,.0003,260000.,2)):
            v=.005
            x=layer.inverse(.5*mass*v*v,1)
            f=layer.at(x)[0]
            world=layer.inputs()|dict(magnet=0.,viscous=0.,refine=4.,v0=v,
              load_mass=.010,inertia=.000002,radius=.04,ratio=4.)
            y=run(schedule(.04),world,dict(drive=0.))
            self.assertAlmostEqual(max(y.peak)/f,1.,delta=1.e-5)
            self.assertLess(max(abs(balance(y))),1.e-11)


if __name__=="__main__":
    unittest.main()
