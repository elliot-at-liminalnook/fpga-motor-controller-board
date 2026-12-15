import math
import unittest
from revc import brake_interface as b
from revc.held import Mismatch


class Coil(unittest.TestCase):
    def test_restart(self):
        # Size 90 at 24 V for 140 ms draws 10.024 J. At 8 W nominal
        # the whole cycle must last at least 1.253 s without holding.
        self.assertAlmostEqual(b.off_requirement(90, 140.), 1113.)
        self.assertAlmostEqual(b.off_requirement(90, 140., 3123.), 1113.)
        self.assertGreater(b.off_requirement(90, 140., 5000., 25.2, 8.4), 1750.)

    def test_power(self):
        for size, pulse in [(60, 70), (70, 100), (90, 140), (100, 140)]:
            for keep in (0., 5032.):
                f = b.BRAKES[size]
                idle = b.off_requirement(size, pulse, keep)
                self.assertAlmostEqual((f['pull_W']*pulse + f['open_W']*keep)/
                                       (pulse + keep + idle), f['open_W'])
                self.assertGreater((f['pull_W']*pulse + f['open_W']*keep)/
                                   (pulse + keep + idle - 1.), f['open_W'])

    def test_pulse_ranges(self):
        self.assertEqual(b.possible(35., 0.), (70., 105.))
        lo, hi = b.possible(70., .2)
        self.assertAlmostEqual(lo, 168.)
        self.assertAlmostEqual(hi, 168.)
        lo, hi = b.possible(70., .21)
        self.assertGreater(lo, hi)
        rows = {r['size']: r for r in b.coils()}
        self.assertFalse(rows[60]['switch150_at_mean'])
        self.assertFalse(rows[60]['sbc_range_at_edge'])
        self.assertTrue(rows[90]['switch150_at_mean'])

    def test_no_response(self):
        # A fixed 17.28 N m applied to 0.1835992 kg m² for 112.5 ms.
        slow = next(r for r in b.no_response() if r['size'] == 90 and
                    r['initial_rad_s'] == 0. and r['timing_multiplier'] == 6.)
        self.assertAlmostEqual(slow['before_torque_deg'],
                               math.degrees(.5*17.28*.1125**2/.1835992), places=5)
        self.assertGreater(slow['before_torque_deg'], 15.)

    def test_slow_stroke(self):
        rows = {r['timing']: r for r in b.delays() if r['trial'] == 'g12_slow_b1000'
                and r['axis']=='A' and r['event']=='power' and r['model']=='90x10_late'}
        self.assertEqual(rows['earlier']['within_15deg'], 1)
        self.assertEqual(rows['cover_only']['within_15deg'], 0)
        self.assertEqual(rows['appendix_only']['within_15deg'], 0)
        self.assertEqual(rows['external_and_appendix']['within_15deg'], 0)
        self.assertAlmostEqual(rows['appendix_only']['total_wait_ms'], 30.5)
        self.assertAlmostEqual(rows['external_and_appendix']['total_wait_ms'], 33.5)

    def test_torque(self):
        p = b.coast.path()
        self.assertIsNone(b.requirement(p, 17.28, .4, math.radians(1.)))
        required = b.requirement(p, 17.28, .4, math.radians(15.))
        x = b.replace(p, brake=required)
        self.assertAlmostEqual(math.degrees(x.reach(.18, 17.28, .4)), 15.)

    def test_fault_scope(self):
        for size in (0, 120):
            with self.assertRaises(Mismatch):
                b.off_requirement(size, 70.)
        for t in (float('nan'), -100.):
            with self.assertRaises(Mismatch):
                b.off_requirement(90, t)

    def test_prior_response(self):
        self.assertEqual(sum(r['timing'] == 'earlier' for r in b.delays()), 72)
