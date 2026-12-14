import unittest
from dataclasses import replace
from revc import aperture as a,m4zero as z,m4drive as m
from revc.held import Mismatch


class Conversion(unittest.TestCase):
    def test_prescaler(self):
        self.assertTrue(a.admissible())
        # Five converters sharing a clock still require compatible triggers.
        self.assertFalse(a.admissible(timer=1))
        self.assertFalse(a.admissible(timer=6))
        self.assertFalse(a.admissible((4,4,2,2,2)))
        self.assertFalse(a.admissible(same_clock=False))
        self.assertFalse(a.admissible((1,)*5))
        self.assertTrue(a.admissible(timer=8))

    def test_one_bit_window(self):
        self.assertLess(a.bit_window(240,20.,50.,0.)['hold_margin_ns'],0.)
        self.assertLess(a.bit_window(240,20.,25.,3.)['setup_margin_ns'],0.)
        shifted=a.bit_window(240,20.,100./3,3.)
        self.assertAlmostEqual(shifted['setup_margin_ns'],8.+1./6.,6)
        self.assertAlmostEqual(shifted['hold_margin_ns'],10.)

    def test_clocks(self):
        self.assertEqual(m.Run(n=7,shift=1680).slack,1680+600-52)
        with self.assertRaises(Mismatch):m.Run(n=8).line()
        with self.assertRaises(Mismatch):m.Run(shift=1681).line()
        with self.assertRaises(Mismatch):m.Run(n=4,shift=800).line()
        # Distinct points visited on the repeated triangular carrier.
        for k in (3,5):
            self.assertEqual(len({j*k%7 for j in range(7)}),7)
        self.assertEqual(len({j*3%6 for j in range(6)}),2)

    def test_independent_zero(self):
        flat=z.sequence((1,0,0,0,0),0.)
        self.assertEqual(z.estimate(flat),(1.,0.,0.,0.,0.))
        for flag in ('inhibited','supported','stationary','verified_zero'):
            with self.assertRaises(Mismatch):z.estimate(flat,replace(z.Quiet(),**{flag:False}))
        with self.assertRaises(Mismatch):z.estimate(flat[:8])
        with self.assertRaises(Mismatch):z.estimate(z.sequence((4.6,0,0,0,0),0.))
        flat[37][3]=2057
        with self.assertRaises(Mismatch):z.estimate(flat)

    def test_boundary(self):
        a=z.estimate(z.sequence((-2.,1.,1.,-2.,1.),0.))
        self.assertEqual(sum(a[:3]),0.)
        self.assertEqual(a[:2],a[-2:])
        # An apparent zero on every lead can encode a nonzero torque.
        self.assertEqual(-a[0]*80./1638.4,.09765625)
