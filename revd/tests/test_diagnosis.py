from dataclasses import replace
import unittest
import numpy as np
from revd import diagnosis as d, repair as r, assembly as a


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=a.shop.Batch(7151738,12)
        cls.z=a.variables(cls.b)

    def see(self,tool,faults=(),spec=a.WIDE):
        m,f=a.construct(self.z,spec,force=faults)
        return d.observe(self.b,self.z,m,f,spec,tool),m,f

    def test_unidentifiable(self):
        # Reversing both directions makes internally consistent signs.
        clean=self.see('internal')[0]
        double=self.see('internal',('reverse','backwards'))[0]
        crossed=self.see('internal',('swapped',))[0]
        for k in clean:
            np.testing.assert_array_equal(clean[k],double[k])
            np.testing.assert_array_equal(clean[k],crossed[k])
        seen=self.see('witness',('reverse','backwards'))[0]
        self.assertFalse(np.any(d.decide(seen,'witness').action==d.READY))

    def test_global_scale(self):
        # Every unit sees the same mass error. The high ratio still agrees.
        b=self.b
        w=a.World(bad_jig=.04)
        z=a.variables(b,w)
        m,f=a.construct(z,a.WIDE,w,force=())
        q,x=r.assess(b,z,m,f,a.WIDE,w,'lever')
        self.assertGreater(x['miss'].mean(),.8)
        self.assertAlmostEqual(float(np.median(m['beta']*q.scale)),1/1.04,delta=.003)

    def test_high_path(self):
        q,m,f=self.see('lever',('snag',))
        self.assertTrue((abs(q['span']/d.REFERENCE-1.)<.060).all())
        self.assertTrue((abs(q['high']/(3.*q['span'])-1.)>.020).all())
        self.assertFalse((d.decide(q,'lever').action==d.READY).any())

    def test_spring_blindness(self):
        visible=self.see('lever',spec=a.WIDE)[0]
        thin,m,f=self.see('lever',spec=a.THIN)
        for k in thin: np.testing.assert_array_equal(visible[k],thin[k])
        n=d.accepted(m,f,d.decide(thin,'lever'),a.World())['unsafe'].sum()
        extra=self.see('strip',spec=a.THIN)[0]
        m1=d.accepted(m,f,d.decide(extra,'strip','thin'),a.World())['unsafe'].sum()
        self.assertGreater(n,50)
        self.assertLess(m1,.05*n)

    def test_rework_is_local(self):
        z=self.z;f=a.issues(z,a.WIDE,a.World(),force=('reverse','pad'))
        q=d.decide(self.see('lever',('reverse','pad'))[0],'lever')
        clean=a.issues(z,a.WIDE,a.World(),force=())
        fixed=q.action==d.WIRE
        self.assertGreater(fixed.mean(),.9)
        _,f2=r.repair(z,f,z,clean,q,np.ones(self.b.size,bool))
        self.assertFalse(f2['reverse'][fixed].any())
        self.assertTrue(f2['pad'][fixed].all())

    def test_hold_and_coverage(self):
        o,m,f=self.see('lever')
        o['press'][0]=np.nan
        q=d.decide(o,'lever')
        self.assertEqual(q.action[0],d.STOP)
        metrics=r.series(self.b,a.WIDE,a.World(),'lever')[0]
        for t in ('initial','final'):
            j=metrics[t]
            np.testing.assert_array_equal(j['good']|j['miss'],j['ready'])
            np.testing.assert_array_equal(j['good']|j['false_hold'],j['usable'])
        passed=metrics['initial']['ready']
        np.testing.assert_array_equal(metrics['initial']['good'][passed],metrics['final']['good'][passed])
        summary=r.table(metrics,self.b)
        self.assertEqual(sum(summary['initial']['needs48']),self.b.robots)
