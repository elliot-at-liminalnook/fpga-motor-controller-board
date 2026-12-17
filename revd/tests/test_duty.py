import unittest
from dataclasses import replace
import numpy as np
from revd import duty as d


def render(plan):
    blocks=[]
    prior=0.
    for ticks,level,gap,withdraw,supply in plan:
        u=d.C.M.I.finger.schedule(ticks/d.HZ,surface=gap)
        k=np.arange(1,ticks+1)/ticks
        u[:,0]=prior+(level-prior)*(k*k*(3.-2.*k))
        u[:,3]=supply
        u[:,12]=withdraw
        blocks.append(u)
        prior=level
    return np.vstack(blocks)


class Thermal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=d.C.unit(d.SEED,0)[0].modify(world=d.C.M.C.STATION_OBJECT)
        cls.plan=d.cycles(2.5)
        cls.off=d.parameters('cold',0,d.conditions(d.A.shop.Batch(31672,1)))

    def test_sample_identity(self):
        y=d.run(self.p,self.plan,self.off,block=1)
        u=render(self.plan)
        old=d.C.M.B.run(self.p,u)
        for new,orig in [('target','request'),('peak','peak'),('actual','actual'),
                    ('estimated','estimated'),('peak_A','max_amp'),('heat_J','heat'),
                    ('min_margin','margin'),('bus_J','source'),('trip','digital')]:
            np.testing.assert_array_equal(y[new],old[orig])

    def test_nocurrent(self):
        # No input. Compare energy against a separate matrix exponential.
        from scipy.linalg import expm
        v=replace(self.off,preheat=15.)
        p=d.section(.5,0.,.01,supply=0.)
        y=d.run(self.p,[p],v)
        self.assertLess(y.heat_J[-1],.00001)
        flow=1./v.rw
        eq=np.array([[-flow,flow],[flow,-flow-1./v.rh]])/np.array([[v.cw],[v.ch]])
        w,b=expm(eq*.5)@np.array([15.,15.])
        self.assertAlmostEqual(y.winding_K[-1],w,delta=.0001)
        self.assertAlmostEqual(y.case_K[-1],b,delta=.0001)
        self.assertLess(max(abs(y.thermal_J)),1.e-8)

    def test_averaging(self):
        a=d.run(self.p,self.plan,block=1)
        b=d.run(self.p,self.plan)
        np.testing.assert_allclose(a.actual.reshape(-1,100).mean(1),b.actual,atol=1.e-12)
        np.testing.assert_array_equal(a.peak.reshape(-1,100).max(1),b.peak)
        np.testing.assert_array_equal(a.bus_J[99::100],b.bus_J)
        self.assertLess(max(abs(b.thermal_J)),1.e-8)
        self.assertGreater(b.resistance[-1],b.resistance[0])
        self.assertTrue(np.isfinite(d.describe(b,2.5)['end_N']))

    def test_counterfactual(self):
        # Time before any retare decision cannot depend on the switch.
        a=d.run(self.p,self.plan,d.Thermal())
        b=d.run(self.p,self.plan,d.Thermal(retare=1))
        np.testing.assert_array_equal(a[:-1],b[:-1])
        self.assertEqual(b.hidden_zero.max(),0.)

    def test_trip(self):
        p=self.p.modify(rig={'threshold':.376})
        y=d.run(p,d.cycles(2.5,grip=6.9))
        self.assertGreater(y.trip.max(),0.)
        self.assertGreater(y.trip[-1],0.)
        with self.assertRaises(ValueError): d.run(self.p,self.plan,block=301)
        with self.assertRaises(ValueError): d.run(self.p,self.plan,replace(self.off,cw=0.))
