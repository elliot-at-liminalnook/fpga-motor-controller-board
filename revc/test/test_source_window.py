import unittest
from dataclasses import replace
import math
import numpy as np
from revc import source_window as s
from revc import cell_curves as c
from revc.held import Mismatch


class TestSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs=list(s.cases())
        cls.tbl=s.load_curves()
        cls.nine=next(r for r in cls.jobs if r.series==9 and r.architecture=='region'
                      and r.reduction==12 and r.event=='two' and r.axes==24)

    def test_current_bracket(self):
        table={10:[(.1,4.),(.25,3.7),(.5,3.5)],20:[(.1,3.8),(.25,3.4)]}
        self.assertEqual(s.combine(table,10),table[10])
        self.assertEqual(s.combine(table,21),[])
        self.assertEqual(s.combine(table,9),[])
        pts=s.combine(table,15)
        self.assertEqual(len(pts),2)
        self.assertAlmostEqual(pts[0][1],3.9)
        self.assertIsNone(s.interp(pts,.4))
        table[20][1]=(.23,3.3)
        with self.assertRaises(Mismatch):s.combine(table,12.)

    def test_integral(self):
        # 31 V initially, 27 V 1 Ah later. Cut at 28 V.
        pts=[(.5,31.),(1.,29.),(1.5,27.)]
        q,why=s.first_crossing(pts,28.)
        self.assertEqual(why,'voltage crossing')
        self.assertEqual(q,1.25)
        self.assertAlmostEqual(s.integral(pts,q),29.5*.75)
        self.assertEqual(s.first_crossing(pts,29.)[0],1.)
        self.assertEqual(s.first_crossing(pts,31.)[0],.5)
        self.assertEqual(s.first_crossing(pts,26.)[0],1.5)
        self.assertIsNone(s.first_crossing(pts,32.)[0])
        self.assertIsNone(s.first_crossing([],32.)[0])

    def test_curve_shortened(self):
        a=s.predict(self.nine,s.Exposure('P50B',4),self.tbl)
        self.assertEqual(a['end_reason'],'trace ends above floor')
        self.assertEqual(a['crossing_or_bound_Ah'],2.5)
        self.assertEqual(a['three_quarter_margin_V'],'')
        b=s.predict(self.nine,s.Exposure('P45B',2),self.tbl)
        self.assertEqual(b['segment_Wh'],'')
        self.assertEqual(b['end_reason'],'no current bracket')

    def test_exposure(self):
        e=s.Exposure('P45B',5)
        for d in ({'parallel':0},{'parallel':True},{'extra_mohm':-1},
                  {'extra_mohm':math.inf},{'allowance_V':math.nan}):
            with self.assertRaises(Mismatch): replace(e,**d)
        with self.assertRaises(Mismatch): replace(self.nine,reserve_A=149.)

    def test_raised_floor(self):
        self.assertEqual(len(self.jobs),48)
        self.assertEqual((self.nine.floor_V,self.nine.reserve_A),(26.1,133.25))
        cases={(j.series,j.reduction):j for j in self.jobs
               if j.architecture=='region' and j.axes==24 and j.event=='two'}
        for n in (8,9):
            self.assertEqual(cases[n,8].reserve_A,142.5)
            self.assertEqual(cases[n,8].floor_V,27.98)
        self.assertEqual(cases[10,8].floor_V,29.)
        self.assertEqual(cases[10,8].reserve_A,136.25)

    def test_source_loss_only_once(self):
        a=s.predict(self.nine,s.Exposure('P45B',5,0.),self.tbl)
        b=s.predict(self.nine,s.Exposure('P45B',5,3.,.05),self.tbl)
        self.assertAlmostEqual(a['halfway_margin_V']-b['halfway_margin_V'],9*.05+.003*133.25,places=5)
        self.assertAlmostEqual(b['external_loss_W'],.003*133.25**2,places=5)
        self.assertLess(b['segment_Wh'],a['segment_Wh'])

    def test_incremental_estimate(self):
        j=self.nine
        u=self.jobs[self.jobs.index(j)-1]
        a=s.pulse(u,j,s.Exposure('P45B',5),self.tbl)
        self.assertAlmostEqual(a['prior_V']-a['after_step_V'],(133.25-107.5)*(.003+.015*9/5))
        with self.assertRaises(Mismatch): s.pulse(u,replace(j,axes=48),s.Exposure('P45B',5),self.tbl)

    def test_no_stroke(self):
        spec=c.SOURCES['P45B']
        d=np.full((362,556,3),255.)
        with self.assertRaises(Mismatch):c.trace(d,spec,1.,0)
        x=round(spec.x_zero+spec.px_per_Ah)
        d[140,x-1:x+2]=spec.palette[0]
        with self.assertRaises(Mismatch):c.trace(d,spec,1.,0)
        d[140,x-2:x+3]=spec.palette[0]
        self.assertEqual(c.trace(d,spec,1.,0)[0],140.)

    def test_removal(self):
        rows=s.omission(self.tbl)
        self.assertEqual(len(rows),276)
        self.assertAlmostEqual(max(abs(r['error_V']) for r in rows),.03)
