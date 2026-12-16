"""A quiet grip is insufficient evidence of weight transfer."""
import unittest

from ..setdown import NEW,carry,check


class PutDown(unittest.TestCase):
    def test_weight_and_feedback_loss(self):
        s=carry(0,NEW)
        plain=check(s,"level")
        self.assertTrue(plain["no_table"])
        self.assertTrue(plain["cleared"])
        for h in (-60.,60.):
            soft=check(s,"continue_down",h,extra=.505)
            self.assertTrue(soft["completed"] and soft["inferred"])
            self.assertLess(abs(soft["weight_error_gf"]),1.6)
            self.assertLess(soft["excess5_N"],.03)
            self.assertLess(soft["bounce_um"],.01)
        for fault in ("seized","cut"):
            bad=check(s,"continue_down",fault=fault,extra=.505)
            self.assertTrue(bad["sensing_fault"])
            self.assertFalse(bad["completed"] or bad["inferred"])

    def test_slow_before_contact(self):
        s=carry(9,NEW)
        plain=check(s,"level")
        soft=check(s,"continue_down",extra=.505)
        self.assertTrue(soft["completed"])
        self.assertLess(soft["landing_uJ"]*50.,plain["landing_uJ"])
        self.assertLess(soft["excess5_N"],.09)
        self.assertLess(abs(soft["weight_error_gf"]),2.)
        # Check pre-impact kinetic energy against the loss at the floor.
        for r in (plain,soft):
            ideal=.5*.36*r["arrival_mm_s"]**2
            self.assertAlmostEqual(ideal,r["landing_uJ"],delta=.01*ideal)
