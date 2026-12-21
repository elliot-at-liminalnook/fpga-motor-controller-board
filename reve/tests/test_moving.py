import ctypes as c
from dataclasses import replace
import unittest
import numpy as np

from ..controller import encoder,identify
from ..lab import moving as t


class Profile(unittest.TestCase):
    def test_geometry(self):
        m=t.coast.Map(-20,1,2.,(.13,-.04),.00011,.04,(),'trial')
        q=encoder.profile(m,4,35,1,.1,.05)
        self.assertEqual(q.phase_sign,-1)
        self.assertEqual(q.origin,-2.)
        self.assertAlmostEqual(q.delay,2.2,6)
        with self.assertRaises(identify.Refusal):encoder.profile(m,6,35,1,.1,.05)
        with self.assertRaises(identify.Refusal):encoder.profile(replace(m,m=0),4,35,1,.1,.05)
        with self.assertRaises(identify.Refusal):
            encoder.profile(replace(m,corrections=(float('nan'),.1)),4,35,1,.1,.05)
        with self.assertRaises(identify.Refusal):
            encoder.profile(replace(m,corrections=(*([0.]*10),2.,0.)),4,35,1,.1,.05)


class Estimate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (t.OUT/'bin/track.so').exists():raise unittest.SkipTest('Build track first')
        cls.lib=t.attach()
        cls.receive=t.wire.connect()

    def test_axes(self):
        dll=c.CDLL(str(t.OUT/'bin/track.so'))
        n=262145
        pairs=np.zeros((n,2),np.float32)
        dll.check_units.argtypes=[c.c_void_p,c.c_int]
        dll.check_units.restype=None
        dll.check_units(pairs.ctypes.data,n)
        oracle=np.exp(1j*np.linspace(-128.,128.,n))
        self.assertLess(max(abs(pairs[:,0]+1j*pairs[:,1]-oracle)),2.e-7)

    def test_chronology(self):
        # Every trace rolls over serial and capture times.
        for k in t.USERS:
            d=t.setup(self.receive,'M83',k,'development',123)
            original=t.observations(d,'development',123,'positive')
            g=t.definition(d.m,k,1,.13)
            good=t.decode(self.lib,g,original.events)
            self.assertTrue((good[19:,5]==0).all())
            for stress,issue in [('late',32),('garbled',2),('cross',128),('drop',16)]:
                r=t.observations(d,'development',123,'positive',stress)
                z=t.decode(self.lib,g,r.events)
                np.testing.assert_array_equal(z[:r.fault_at],good[:r.fault_at])
                self.assertTrue((z[r.fault_at:,5]==issue).all())
                self.assertTrue((z[r.fault_at:,:2]==0).all())
            missing=t.observations(d,'development',123,'positive','stale')
            frozen=t.decode(self.lib,g,missing.events)
            self.assertEqual(frozen[-1,5],0)
            self.assertLess(abs(frozen[-1,3]),1.e-5)
            self.assertGreater(t.score(d,missing,frozen)['upcoming_peak'],170.)

    def test_sign_and_wind(self):
        d=t.setup(self.receive,'M83','reference','development',192)
        for reverse in (-1,1):
            for order in (-1,1):
                en=replace(d.plant.sensor,sign=reverse,zero=.91)
                truth=replace(d.plant.machine,order=order,zero=1.33)
                machine=replace(d.plant,machine=truth,sensor=en)
                signed=20*reverse*order
                motor=t.coast.Map(signed,reverse,float(t.p.delta(1.33-signed*.91,0.)),
                              (),0.,truth.K,(),'trial')
                f=t.Fit(machine,motor,True,'')
                for v in (-1.,1.):
                    r=t.observations(f,'development',1,'positive',v0=v*105)
                    for a in range(3):
                        q=t.definition(motor,'reference',a,.18)
                        z=t.decode(self.lib,q,r.events)
                        s=t.score(f,r,z)
                        self.assertTrue(s['within'])
                        self.assertLess(s['angle_peak'],.32)
                        self.assertLess(s['shaft_rms'],.01)
