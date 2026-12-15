import math
import unittest

from revc import buyer_motion as b
from revc.held import Mismatch


class MotionLimits(unittest.TestCase):
    def test_nine_cell_hand_example(self):
        # 144 rad/s motor, 40 A, 2.5 mm² wire, 80 °C, 16 µH, 7 pole pairs.
        r = b.point(12, 9, 15000, 20, 'nominal')
        wire = .1 * .00821 * (1 + .00393 * 60)
        path = .039 + .003 + .001 + wire
        self.assertAlmostEqual(r['lead_mohm'], 1000 * (wire + .001))
        ideal = math.hypot(7 * 144 * 16.e-6 * 40, path * 40 + .08 * 144 * 2/3)
        self.assertAlmostEqual(r['margin_12_V'], 24.795 - ideal / (.91 * .57735), places=4)
        self.assertEqual(r['transfer_W'], 887.5)
        self.assertEqual(r['normal_fit'], 1)
        self.assertEqual(r['fast_fit'], 0)

    def test_gain_changes_feasibility(self):
        x = b.point(8, 9, 20000, 20, 'nominal')
        y = b.point(8, 9, 20000, 10, 'nominal')
        self.assertEqual((x['earlier_fast_fit'], x['fast_fit'], y['fast_fit']), (1, 0, 1))
        self.assertAlmostEqual(y['sample_mA'], 2 * x['sample_mA'], places=5)
        self.assertLess(x['electrical_speed'], y['electrical_speed'])

    def test_sensor_range(self):
        x = b.point(8, 10, 17000, 40, 'saturated')
        self.assertGreater(x['required_A'], x['ceiling_A'])
        self.assertEqual((x['position_speed'], x['first_limit']), ('', 'current'))

    def test_speed_planner(self):
        # An 8 to 1 gear, 8 cells at 95% of 23.2 V, no field weakening.
        x = b.point(8, 8, 15000, 20, 'nominal', case='continuous')
        self.assertEqual((x['fast_fit'], x['position_fast']), (1, 0))
        self.assertAlmostEqual(x['planner_cap'], .91 * 22.04 * .5 / (8 * 2/3 * .08), places=4)

    def test_direct_rate_bound(self):
        lead = b.line(8, 'local_bus')
        axis = b.motor('H', 8, lead, 1.)
        band = b.rate_band(axis, 60., 27.55, 42., lead, 20, 24.)
        self.assertEqual(band, (27358, 30000))
        self.assertFalse(b.point(8, 10, band[0]-2, 20, 'nominal')['position_fast'])
        self.assertTrue(b.point(8, 10, band[0], 20, 'nominal')['position_fast'])

    def test_double_rate_high_temperature(self):
        # Strong flux and higher resistance need less current but more voltage.
        x = b.point(8, 10, 28044, 20, 'high_drop')
        y = b.point(8, 10, 28044, 20, 'nominal')
        self.assertLess(x['required_A'], y['required_A'])
        self.assertEqual((x['position_fast'], y['position_fast']), (0, 1))

    def test_history(self):
        r = b.historical()
        self.assertEqual(sum(g['tested'] for g in r), 7730)
        self.assertGreater(min(g['corrected_min_V'] for g in r), 1.10)
        self.assertEqual(sum(g['sign_changes'] for g in r), 0)

    def test_negative_speed(self):
        lead = b.line(8, 'local_bus')
        axis = b.motor('H', 8, lead, 1.)
        with self.assertRaises(Mismatch):
            b.rate_band(axis, 60., 27.55, 42., lead, 20, -24.)
