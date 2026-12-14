"""Manual DC checks, credible wiring mistakes and source reconciliation."""
import math
import unittest
from dataclasses import replace
from revc.feed import point,Tree
from revc.held import Mismatch
from revc.harness import (Setting,LAYOUT,GAUGE,size,evaluate,report,tree_info,CABLE,WireLimit)


class Feeder(unittest.TestCase):
    def test_point(self):
        # 10 A through 0.2 ohm with a 24 V supply consumes 220 W at 22 V.
        self.assertEqual(point(24.,.2,220.),(22.,10.))
        self.assertEqual(point(24.,.2,-260.),(26.,-10.))
        for p in (220.,0.,-260.):
            x=Tree([-1]).solve(24.,[.2],[p])
            self.assertAlmostEqual(x.amps[0],point(24.,.2,p)[1])
            self.assertAlmostEqual(x.source_w,p+20. if p else 0.)
        with self.assertRaises(Mismatch):
            point(24.,.2,721.)
        with self.assertRaises((Mismatch,ValueError)):
            Tree([-1]).solve(24.,[.2],[730.])
        with self.assertRaises(Mismatch):
            Tree([1,0])

    def test_parallel_and_regen(self):
        # A pair of identical 0.2 ohm downstream cables is 0.1 ohm when
        # equally loaded. With the common 0.1 ohm the answer is 10 A.
        tree=Tree([-1,0,0])
        line=[.1,.2,.2]
        x=tree.solve(24.,line,[0.,110.,110.])
        self.assertAlmostEqual(x.voltage[0],23.)
        self.assertAlmostEqual(x.voltage[2],22.)
        self.assertAlmostEqual(x.amps[0],10.)
        y=tree.solve(24.,[.01,.02,.02],[0.,300.,-300.])
        self.assertLess(y.amps[0],.27)
        self.assertGreater(y.amps[1],12.)
        self.assertLess(y.amps[2],-12.)
        self.assertGreater(y.voltage[2],24.)
        self.assertAlmostEqual(sum(y.watts),y.source_w)
        self.assertAlmostEqual(y.voltage[0]-y.voltage[2],.02*y.amps[2])

    def test_harness_bound_and_phase_count(self):
        s=Setting()
        for layout in LAYOUT:
            tree,dc,ph=size(layout,s)
            p,f=evaluate(tree,dc,ph,s,'peak',23.2)
            self.assertGreaterEqual(min(f.voltage),23.2*.95-1e-7)
            t,run=evaluate(tree,dc,ph,s,'run',23.2)
            self.assertAlmostEqual(t[0][1],1.5*30**2*ph[0].length*.00339*(1+.00393*60))
            self.assertAlmostEqual(ph[0].grams,ph[0].length*3*72)
            self.assertEqual(len(p),s.axes)
            for i in range(s.axes):
                u=i+len(dc)-s.axes
                reach=ph[i].length
                while u>0:
                    reach+=dc[u].length
                    u=tree.parent[u]
                self.assertAlmostEqual(reach,s.length)
        for w in tree_info():
            self.assertLessEqual(w['modeled_Wm'],w['budget_Wm']+1e-6)
        self.assertEqual(report('local_bus',replace(s,equal_drop=False))['peak_verdict'],'outside')
        self.assertEqual(report('local_bus',s)['peak_verdict'],'steady electrical only')

    def test_unknowns_do_not_pass(self):
        s=Setting()
        with self.assertRaises(WireLimit):
            size('central',replace(s,axes=48,cells=6))
        with self.assertRaises(WireLimit):
            size('local_star',replace(s,drop_target=.001))
        self.assertEqual(report('local_bus',replace(s,cells=12))['regen_bus_V'],'')
        self.assertTrue(all(b['max_mohm_m']<a['max_mohm_m'] and b['g_m']>a['g_m']
                            for a,b in zip(CABLE,CABLE[1:])))
