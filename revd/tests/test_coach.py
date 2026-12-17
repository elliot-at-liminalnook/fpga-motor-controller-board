import unittest
from dataclasses import replace
import numpy as np
from revd import coach as c, diagnosis as d, assembly as a


class Commissioning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=a.shop.Batch(118461734,15)

    def simulate(self,faults=(),method='physics',world=a.World(),**kw):
        b=self.b
        z=a.variables(b,world)
        m,f=a.construct(z,a.WIDE,world,force=faults)
        o=c.witness(b,z,m,f,a.WIDE,method,**kw)
        return m,f,o

    def test_identical_failures(self):
        # The lever only compares a ratio. Independent span is informative
        # unless both references share the same scale error.
        w=a.World(bad_jig=.04)
        m,f,o=self.simulate(world=w)
        self.assertTrue(np.all(c.decide(o,a.WIDE,'physics').action!=d.READY))
        m,f,o=self.simulate(world=w,common=.04)
        x=c.score(m,f,c.decide(o,a.WIDE,'physics'),w)
        self.assertGreater(x['miss'].mean(),.8)

    def test_held_for_unknown_gain(self):
        w=a.World(span_band=.125)
        m,f,o=self.simulate(world=w)
        self.assertGreater((c.decide(o,a.WIDE,'check').action==d.CELL).mean(),.25)

    def test_replacement(self):
        v=c.run(self.b,a.WIDE,a.World(),force=('shorted',),compliance=1.)[0]
        self.assertTrue((v['action']==d.DRIVE).all())
        self.assertGreater(v['final']['good'].mean(),.85)
        self.assertFalse(v['initial']['ready'].any())

    def test_unsafe_never_good(self):
        m,f,o=self.simulate(('weak',))
        r=c.decide(o,a.WIDE,'physics')
        x=c.score(m,f,replace(r,action=r.action*0),a.World())
        self.assertFalse(x['good'].any())
        self.assertTrue(x['unsafe'].all())
        self.assertTrue(x['miss'].all())

    def test_no_override(self):
        m,f,o=self.simulate(('swapped',))
        n=c.features(o,a.WIDE).shape[1]
        for x in (-1.,1.):
            model=dict(coefficients=np.full((3,n),x).tolist(),codes=list(c.TARGETS))
            r=c.decide(o,a.WIDE,'combined',model)
            old=c.decide(o,a.WIDE,'same')
            self.assertTrue(np.all((r.action!=d.READY)|(old.action==d.READY)))
        o['coast'][0]=np.inf
        self.assertEqual(c.decide(o,a.WIDE,'combined',model).action[0],d.STOP)

    def test_features(self):
        m,f,o=self.simulate()
        x=c.features(o,a.WIDE)
        o['true_frict']=m['gear']
        o['unknown']=np.full_like(m['gear'],np.nan)
        np.testing.assert_array_equal(c.features(o,a.WIDE),x)
        k,friction,h=c.envelope(o,a.WIDE)
        self.assertLess(abs(np.median(friction)-1.),.08)
        self.assertGreater(np.corrcoef(m['gear'],friction)[0,1],.9)
