"""Examples that a peak number alone must not be able to clear."""
import unittest
from reve.lab import buy


class DriveTests(unittest.TestCase):
    def test_electrical_work(self):
        # H task, 4.8 Nm at 96 rad/s and 39 milliohms per winding.
        self.assertAlmostEqual(buy.power(60.), 460.8 + 210.6, places=9)
        self.assertAlmostEqual(buy.power(-60.), -460.8 + 210.6, places=9)
        self.assertAlmostEqual(buy.power(-60., 0.), 210.6, places=9)

    def test_transfer(self):
        self.assertAlmostEqual(buy.mj_limit('x1',42), 625.)
        self.assertLess(buy.mj_limit('x1',42),buy.power(60))
        self.assertGreater(buy.mj_limit('x1',42,17),buy.power(60))
        self.assertAlmostEqual(buy.mj_limit('n1',36), 1333.)
        self.assertAlmostEqual(buy.mj_limit('c1',42), 150.)
        with self.assertRaises(ValueError):
            buy.mj_limit('n1', 54.001)

    def test_trip(self):
        self.assertAlmostEqual(buy.s1_peak(43.5),60)
        self.assertAlmostEqual(buy.s1_peak(45),56)
        self.assertLess(buy.s1_peak(44.5),60)
        with self.assertRaises(ValueError):
            buy.s1_peak(51)
        rows = list(buy.windows())
        self.assertEqual(len(rows),7*6*6)
        no_room = [r for r in rows if r['drive']=='s1' and r['cells']==12 and
                   r['source']=='clamp']
        self.assertEqual(len(no_room),3)
        self.assertTrue(all(r['result']=='high rail' and r['published_peak_A'] is None
                            for r in no_room))

    def test_braking(self):
        self.assertAlmostEqual(buy.headroom_us(12,13,200,5),500.)
        self.assertEqual(buy.headroom_us(11,10,10,30),0)
        case = buy.sink(9,4)
        self.assertLess(case['instantaneous_2ohm_W'],case['required_W'])
        self.assertAlmostEqual(case['required_W'],1000.8)
        self.assertGreater(case['min_R_by_high_V_and_80A_ohm'],
                           case['max_R_by_low_V_ohm'])
        self.assertLess(buy.sink(9,1)['duty'],1)
        self.assertLess(buy.sink(9,1)['low_2ohm_W'],buy.sink(9,1)['gross_W'])

    def test_prices(self):
        self.assertEqual(buy.price('pro',48),214)
        self.assertEqual(buy.price('n1',8),149)
        self.assertEqual(buy.catalog()['pro']['option_USD'],40)
        self.assertIsNone(buy.catalog()['mkvi']['bare_g'])
        self.assertIsNone(buy.catalog()['c1']['option_USD'])
        with self.assertRaises(ValueError):
            buy.price('pro', -2)
