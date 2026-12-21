"""Check the bound against hand work and a deliberately optimistic step."""
import math
import unittest

from reve.lab import brake_room as b


class Rejection(unittest.TestCase):
    def test_hand_balance(self):
        # For a 250.2 W source, 88.3224 mJ reaches the 54 V threshold.
        end = b.voltage(50.4, 250.2, 470., 88322.4/250.2)
        self.assertAlmostEqual(end,54,places=11)
        first = b.filter_bound(50.4,54.,53.,15000)
        self.assertEqual(first,19)
        self.assertLess(54-3.6*(14/15)**18,53)
        self.assertGreater(54-3.6*(14/15)**19,53)

    def test_late_feedback(self):
        n, upper = b.most_favorable(50.4,54.,250.2,470.,15000)
        self.assertEqual(n,6)
        self.assertLess(upper,54-3.6*(14/15)**6)
        self.assertLess(upper,53)
        for phase in (1e-5, .3, .99999):
            q,v = b.last_sample(50.4,54.,250.2,470.,15000,phase)
            self.assertLessEqual(q,n)
            self.assertLessEqual(v,upper+1e-9)

    def test_power_scaling_and_small_signal(self):
        low, high = [b.required_cap(42.,54.,w,15000,53.) for w in (100.,200.)]
        self.assertTrue(math.isclose(low*2,high,rel_tol=1e-9))
        self.assertGreater(b.last_sample(42.,54.,25.,4700.,15000,1.)[1],53.)
        with self.assertRaises(ValueError):
            b.last_sample(42.,54.,0.,4700.,15000,1.)
        with self.assertRaises(ValueError):
            b.filter_bound(42.,54.,54.,15000)
