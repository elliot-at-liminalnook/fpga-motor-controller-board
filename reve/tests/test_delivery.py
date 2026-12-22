import unittest
import numpy as np

from ..lab import combined as plan,report_budget as rb


class Sender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        call,meta=rb.library()
        cls.encode=staticmethod(call)
        cls.stats=meta['angle']

    def test_rounding(self):
        self.assertEqual(self.stats['legacy'],2)
        self.assertEqual(self.stats['miss'],0)
        self.assertLess(self.stats['delta_max'],1.e-9)
        self.assertEqual(self.stats['exact'],16717)

    def test_packed(self):
        x,y=rb.challenge()
        np.testing.assert_array_equal(self.encode(x,[]),y)

    def test_failures(self):
        x,y=rb.challenge(128)
        for phase in range(3):
            for offset in range(25):
                z=x.copy()
                z['x'][12,phase,offset]=65535
                self.assertTrue(self.encode(z,[])[12,10]&1)
        for col,bad in [('center',8.),('displacement',np.nan),('tag',5)]:
            z=x.copy()
            z[col][64]=bad
            self.assertFalse(self.encode(z,[])[64:,10].any())


class Time(unittest.TestCase):
    def test_releases(self):
        link=plan.Link('none',0,0,0)
        clock=plan.CORE
        for kind in plan.b.COSTS:
            q,chunks,cost=plan.settings(kind,'send')
            for k in (0,6,10):
                nominal=plan.b.timeline(clock,q,chunks,True,False,12,k)
                actual,stable=plan.step(clock,q,chunks,(0,0),k,1,link,1.)
                if all(r['slack']>=0 for r in nominal):
                    self.assertTrue(stable)
                    self.assertEqual([r['slack'] for r in nominal],[r['control'] for r in actual])
                self.assertEqual(sum(r['cost'] for r in nominal),sum(r['work'] for r in actual))

    def test_spill(self):
        q,chunks,events=plan.settings('table','send')
        early=plan.PATHS[2]
        full=plan.PATHS[0]
        good,a=plan.step(plan.CORE,q,chunks,events,10,0,full,1.)
        other,b=plan.step(plan.CORE,q,chunks,events,10,0,early,1.)
        self.assertTrue(a and b)
        self.assertTrue(any(row['carry_in']>0 for row in good))
        for j in range(3):
            self.assertEqual(good[j]['carry_in'],good[j-1]['carry_out'])
            self.assertEqual(good[j]['publish']-other[j]['publish'],1420)
        _,ok=plan.step(plan.CORE,q,chunks,(4000,4000),10,0,full,1.)
        self.assertFalse(ok)

    def test_interleaved(self):
        from ..lab import slot_order as sched
        rng=np.random.default_rng(17)
        for kind in plan.b.COSTS:
            cfg=plan.settings(kind,'report_clock')
            link=plan.PATHS[1]
            for factor in (1.,1.2):
                cost,locked,gate,post=sched.bounds(cfg,link,factor)
                for j in rng.integers(0,len(cost),size=50):
                    options=[sched.CHOICES[i] for i in sched.INDEX[:,j]]
                    trace,valid=plan.step(plan.CORE,*cfg,0,0,link,factor,vary=options)
                    self.assertEqual(bool(locked[j]),valid)
                    self.assertEqual(sum(x['work'] for x in trace),cost[j])
                    if valid:
                        self.assertEqual(min(x['control'] for x in trace),gate[j])
                        self.assertEqual(min(x['publish'] for x in trace),post[j])
