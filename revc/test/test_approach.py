"""Kinematics and one-way causality for the search through uncertain contact."""
from dataclasses import replace
import unittest
import numpy as np

from revc import approach as a
from revc.held import Mismatch
from revc.test.test_flex_arm import read


class Reach(unittest.TestCase):
    def test_duration(self):
        trials=list(a.cases())
        self.assertEqual((len(trials),len({x.label for x in trials})),(40,40))
        self.assertEqual(sum(4*t.frames for t in trials),905200)
        self.assertEqual(set(a.SELECT)-{x.label for x in trials},set())
        for name,expected in [('sweep',.2),('slow',.12)]:
            t=a.make('test',name)
            q=a.planned(t)
            self.assertEqual(q[399],0.)
            self.assertAlmostEqual(q[-1],.08)
            self.assertAlmostEqual(np.max(np.diff(q))*.48/a.arm.DT,expected)
            for wall in a.WALLS:
                self.assertTrue(np.array_equal(q,a.planned(replace(t,height_mm=wall))))
        self.assertEqual(a.analytical()['reference'],'12 integrated references')

    def test_data(self):
        t=a.make('sample','sweep')
        zero=np.zeros(t.frames)
        q=a.planned(t)
        x=dict(seen=zero,force=zero,latch=zero-1)
        x['h']=np.repeat(np.r_[0.,q[9::10]],10)[:t.frames]
        x['e']=x['h']*.5
        self.assertEqual(a.independent(t,{},x,zero,zero),-1)
        for k in ('h','e','force','seen','latch'):
            changed=x[k].copy()
            changed[403]+=1.e-4
            with self.assertRaises(Mismatch):
                a.independent(t,{},{**x,k:changed},zero,zero)
        for changes in [dict(scale=.9),dict(strategy=9),dict(layout='local')]:
            with self.assertRaises(Mismatch):replace(t,**changes).line()

    def test_impact(self):
        rows=read('approach-results')
        a.check(rows)
        for r in rows:
            if r['latch']>=0:
                self.assertAlmostEqual(r['latch']%10.,0.)
                self.assertGreaterEqual((r['latch']-r['contact'])*.05,r['delay_ms'])
            self.assertLessEqual(r['reported_N'],50.)
            self.assertLess(r['balance_J'],2.e-4)
        for name,key,amount in [('sweep_missing','latch',0),('sweep_24','contact',-1),
                                ('slow_fine','force_N',-2.),('short_36','contact',200)]:
            broken=[dict(r,**{key:amount}) if r['case']==name else r for r in rows]
            with self.assertRaises(Mismatch):a.check(broken)
