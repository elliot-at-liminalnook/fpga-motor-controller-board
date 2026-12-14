"""Scoping and arithmetic tests for the buy-side models."""
import math
import unittest
from revc.held import Mismatch
from revc.commercial import loss_w,unit,basket,mix,screen,motor_output,PROF


class Screening(unittest.TestCase):
    def test_tiers_and_no_imaginary_quote(self):
        self.assertEqual(unit('moteus-c1',99),('USD',65.))
        self.assertEqual(unit('moteus-c1',100),('USD',61.))
        self.assertEqual(unit('ODrive-S1',40),('USD',145.))
        for bad in ({'ODrive-fan':4},{'VESC-6-MkVI':1},{'moteus-c1':0}):
            with self.assertRaises(Mismatch):
                basket(bad)
        self.assertEqual(mix(8,'n1')['usd'],3632)
        self.assertEqual(mix(8,'x1')['usd'],3448)
        self.assertAlmostEqual(mix(16,'n1')['grams']-mix(16,'x1')['grams'],558.4)
        self.assertEqual(mix(16,'n1')['usd'],6880)
        self.assertEqual(mix(16,'x1')['usd'],6832)

    def test_grid_and_current_symmetry(self):
        x=loss_w('x1',33.6,17500,-30)
        self.assertAlmostEqual(x,sum(w*loss_w('x1',v,hz,30)
                                  for v,w in ((24,.1),(36,.4)) for hz in (15000,20000)))
        for v,hz in ((55,20000),(44,10000),(47,50000)):
            with self.assertRaises(Mismatch):
                loss_w('x1',v,hz,30.)

    def test_voltage_power_and_thermal_have_separate_limits(self):
        # 12 rad/s * 8 * 0.08 Nm/A * 60 A plus 1.5 * 0.039 * 60^2.
        mechanical,copper,volts=motor_output(PROF['H'],60,12.)
        self.assertAlmostEqual(mechanical+copper,671.4)
        self.assertAlmostEqual(volts,math.hypot(7.46,.64512))
        self.assertAlmostEqual(sum(motor_output(PROF['H'],-60,12.)[:2]),-250.2)
        fast=screen('x1','H',48,24000,'fan_12v')
        slow=screen('x1','H',48,15000,'fan_12v')
        hot=screen('x1','H',48,24000,'none')
        self.assertLess(slow['power_margin_W'],0.)
        self.assertGreater(slow['margin_C'],fast['margin_C'])
        self.assertGreater(fast['margin_C'],0.)
        self.assertLess(hot['margin_C'],0.)
        self.assertEqual(hot['pulse_from_steady_screen'],'exceeds')
        self.assertEqual(fast['pulse_from_steady_screen'],'candidate only')
        self.assertEqual(slow['pulse_from_steady_screen'],'exceeds')
        self.assertAlmostEqual(fast['dc_A']*48,283.05+20.925+1.25,places=4)
