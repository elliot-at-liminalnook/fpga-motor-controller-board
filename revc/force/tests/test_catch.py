"""Support, delayed evidence and failed catches are separate outcomes."""
import unittest

import numpy as np

from revc.held import Mismatch
from ..arrest import analytic,descent
from ..catch import score,PROBE,REFLEX,SEED,SHOCK,ratios
from ..qualification import INTEGRAL,RESERVE
from ..departure import VERIFY,BLIND
from ..challenges import scenario
from ..pickup import example,Example
from ..transfer import G,DT,FS


class SupportTest(unittest.TestCase):
    def test_arrest_is_not_the_static_test(self):
        # 40% deficit for 10 ms, then 20% spare. Braking takes
        # 20 ms more, total downward travel is 0.5 g*0.4*0.01*0.03.
        s,d=descent(0.,.01,.6,1.2)
        self.assertAlmostEqual(s,.03)
        self.assertAlmostEqual(d,G*.00006)
        self.assertIsNone(descent(0.,.01,.6,1.))
        with self.assertRaises(Mismatch):
            descent(0.,-.01,.6,1.2)
        checks=list(analytic())
        self.assertEqual(len(checks),18)
        self.assertEqual(sum(x["observed_mm"] is None for x in checks),6)
        self.assertTrue(all(x["observed_mm"]>x["rigid_mm"] for x in checks if x["rigid_mm"]))
        # At 330 g the static limit is below this grip. The sliding
        # limit can already be above it on the same contacts.
        b=ratios(Example(),.48,7.5)
        self.assertGreater(b["max_rest"],1.)
        self.assertLess(b["max_sliding"],1.)

    def test_no_movement_or_oracle_in_force_only_mode(self):
        e=Example()
        a,r=scenario(e,"matched",INTEGRAL)
        b,s=scenario(e,"matched",INTEGRAL,extra=dict(blind=0.,normal_scale=0.,shear_scale=0.))
        self.assertTrue(r["neat"])
        self.assertEqual(r,s)
        self.assertTrue(np.all(b.block.read_normal_a<.015))
        for q,w in ((a.left.request,b.left.request),(a.block.lift,b.block.lift),
                    (a.block.height,b.block.height)):
            np.testing.assert_array_equal(q,w)
        self.assertEqual(a.block.active_speed.max(),0.)
        self.assertTrue(a.block.trial_count.max()>=1)
        self.assertGreater(a.block.stage[-1],0.)

    def test_temporary_motion_limit_does_not_leak_back_in_time(self):
        a,_=scenario(Example(),"matched",INTEGRAL)
        b,_=scenario(Example(),"slick",INTEGRAL)
        onset=round(SHOCK*FS)
        np.testing.assert_array_equal(a.block[:onset],b.block[:onset])
        t=np.flatnonzero(b.block.active_speed)
        self.assertGreater(t[0],onset)
        self.assertAlmostEqual(b.block.catch_on[-1],t[0]*DT)
        self.assertLessEqual(len(t),1+round(FS*INTEGRAL["sprint_time"]))
        self.assertEqual(t[-1]-t[0]+1,len(t))
        self.assertEqual(b.block.active_speed[-1],0.)
        self.assertLessEqual(max(b.left.request),7.5)
        self.assertLessEqual(max(b.right.request),7.5)
        self.assertLess(max(b.left.peak),8.)
        self.assertGreater(b.block.height[-1],.018)
        self.assertLess(max(abs(b.block.balance_J)),1.e-8)

    def test_recover_a_slow_slide_and_retain_a_drop(self):
        small=example(26,SEED)
        self.assertFalse(score(small,REFLEX,"slick")["caught"])
        self.assertTrue(score(small,INTEGRAL,"slick")["recovered"])
        hostile=score(example(23,SEED),INTEGRAL,"slick")
        self.assertFalse(hostile["caught"])
        self.assertGreater(hostile["need_sliding_N"],7.5)
        self.assertLess(hostile["max_normal_N"],8.)
        incorrect=score(example(13,RESERVE),INTEGRAL,"matched",at=1.,duration=1.45)
        self.assertTrue(incorrect["false_departure"])
        self.assertFalse(incorrect["supported"])

    def test_guard_rejects_a_second_rise_and_soft_contact(self):
        for j in (13,87):
            e=example(j,RESERVE)
            old=score(e,INTEGRAL,at=1.,duration=1.45)
            new=score(e,VERIFY,at=1.,duration=1.45)
            self.assertTrue(old["false_departure"])
            self.assertFalse(new["false_departure"])
            self.assertTrue(new["recovered"])
            self.assertGreater(new["detected_ms"],old["detected_ms"])
        g,r=scenario(example(0,BLIND),"soft",VERIFY)
        self.assertEqual(g.block.stage[-1],-1.)
        self.assertLess(max(g.block.lift),.00018)
        self.assertEqual(g.block.trial_count[-1],0)
        self.assertFalse(r["carried"])
        self.assertFalse(np.any(g.block.active_speed))

    def test_frozen_updates_are_distinct_from_missing_data(self):
        g,_=scenario(Example(),"frozen",INTEGRAL)
        self.assertEqual(g.block.stage[-1],-1.)
        self.assertEqual(g.block.duplicate[-1],1.)
        self.assertGreater(g.block.fresh[-1],1000)
        self.assertFalse(np.any(g.block.active_speed))
        with self.assertRaises(Mismatch):
            scenario(Example(),"matched",PROBE|dict(sprint_time=4.))
