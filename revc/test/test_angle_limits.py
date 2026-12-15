import unittest
from revc import angle_limits as a
from revc.held import Mismatch


class Limits(unittest.TestCase):
    def test_pitch_response(self):
        u=a.detail(12)
        self.assertAlmostEqual(u['electrical_counts'],112.)
        self.assertAlmostEqual(u['one_period_mA']/a.detail(16)['one_period_mA'],16.,places=5)
        self.assertLess(u['one_period_mA'],u['upper_mA'])
        self.assertLess(abs(u['one_period_mA']-u['euler_mA']),.1)

    def test_delay_can_consume_the_margin(self):
        x=a.residual(16,50.,.3,1.,.00175)
        self.assertTrue(x['inside'])
        self.assertLess(a.residual(16,50.,.5,1.,.00175)['change_margin'],0.)
        self.assertLess(a.residual(16,50.,.3,50.,.00175)['mismatch_margin'],0.)
        self.assertRaises(Mismatch,a.residual,14,0.,0.,0.,0.)

    def test_ideal_rest(self):
        z=a.residual(16,0.,0.,0.,0.,0.)
        self.assertEqual(z['rate_bound'],7.)
        self.assertEqual(z['change_bound'],14.)
        self.assertEqual(z['disagreement_bound'],59.5)
