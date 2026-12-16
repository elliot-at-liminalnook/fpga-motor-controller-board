"""Use an independent cycle fit and preserve the false success on the beam."""
from dataclasses import replace
import unittest
import numpy as np

from ...held import Mismatch
from .. import GF
from ..oscillate import Tone,direct,NEW
from ..finger import run,FS,INPUT
from ..harmony import LEARN,LIGHT,BEAM,play,stats


class Periodic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=Tone(80)
        cls.rig,out=play(6,cls.t)
        cls.y=out[1]
        cls.k=cls.rig[-1]["first"]

    def test_first_update_matches_independent_projection(self):
        t,y,k=self.t,self.y,self.k
        n=t.period
        self.assertFalse(np.any(y.adjustment[:k+2*n]))
        self.assertEqual(max(y.repeat_block),0.)
        self.assertLessEqual(max(abs(y.adjustment)),LEARN.limit)
        phase=2.*np.pi*(np.arange(n)+.5)/n
        # Use least squares with a floating offset for the first usable
        # cycle. Use a real rotation matrix with a different phase basis.
        X=np.column_stack((np.cos(phase),np.sin(phase),np.ones(n)))
        v=y.corrected[k+n:k+2*n]
        a,b,_=np.linalg.lstsq(X,v,rcond=None)[0]
        def rotate(vec,angle):
            s,c=np.sin(angle),np.cos(angle)
            return np.array([[c,s],[-s,c]])@vec
        error=np.array([0.,t.size])-rotate([a,b],2.*np.pi*t.Hz*LEARN.delay)
        model=LEARN.rate*rotate(error,np.deg2rad(LEARN.ahead*t.Hz))
        model*=min(1.,LEARN.limit/np.linalg.norm(model))
        ramp=np.sin(.25*phase)**2
        expected=ramp*(X[:,:2]@model)
        np.testing.assert_allclose(y.adjustment[k+2*n:k+3*n],expected,atol=2.e-14)

    def test_missing_packets_abort_correction(self):
        t,k=self.t,self.k
        u,w,c,z,m=self.rig
        start=k+8*t.period
        v=u.copy()
        p=c.copy()
        x=t.draw(len(u)-k)
        v[k:,0]+=x
        LEARN.law(t)(p,v,k,x)
        v[start:,list(INPUT).index("omit")]=1.
        fault=run(v,w,p,z)
        np.testing.assert_array_equal(fault.actual[:start],self.y.actual[:start])
        first=np.flatnonzero(fault.repeat_block)[0]
        self.assertGreaterEqual(first,start)
        self.assertLess(first,start+24)
        self.assertFalse(np.any(fault.adjustment[first:]))
        self.assertTrue(np.all(fault.repeat_block[first:]))
        with self.assertRaises(Mismatch):
            run(v,w,p|dict(period=123.5),z)

    def test_measured_amplitude_does_not_establish_force(self):
        t=self.t
        rig,out=play(6,t,BEAM,which=(1,))
        s=stats(t,rig,out[1])
        self.assertGreater(s["gain"],9.5)
        self.assertLess(s["seen_gain"],.25)
        self.assertLess(s["correction_gf"],3.58)
        self.assertLess(s["balance_nJ"],1.)
        improved=stats(t,self.rig,self.y)
        self.assertLess(improved["rms_gf"],.08)
        self.assertLess(abs(improved["gain"]-1.),.015)
        self.assertGreater(improved["first4_gf"],.4)
