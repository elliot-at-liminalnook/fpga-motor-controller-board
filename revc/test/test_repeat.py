import unittest
from revc import repeat as r,repeat_pins as p
from revc.held import Mismatch


class GuardTests(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(r.clocks(2800,6), (1598,1602))
        self.assertEqual(r.clocks(2800,6,4), (1596,1604))
        self.assertEqual(r.clocks(8400,100,4),(4777,4823))
        self.assertGreater(r.clocks(2808,6)[0],1602)
        self.assertLess(r.clocks(2792,6)[1],1598)
        self.assertLess(r.clocks(2792,12)[1],1604)
        self.assertGreaterEqual(r.clocks(2792,12)[1],1598)

    def test_level_windows(self):
        rows=r.levels()
        self.assertEqual([v['high'] for v in rows],[0,1,0,1,0,1,0])
        self.assertEqual(min(v['margin'] for v in rows),10)
        self.assertEqual(rows[3]['settings'],18817)
        self.assertEqual(rows[-1]['earliest_end'],4777)

    def test_assignment(self):
        items=p.revised(p.b.signals())
        self.assertEqual(len(p.check(items)),38)
        v=next(x for x in items if x['role']=='Hall V')
        v.update(port='PA8',lead='69')
        with self.assertRaises(Mismatch):p.check(items)
        v.update(port='PA9',lead='70',signal='ADC5_IN1')
        with self.assertRaises(Mismatch):p.check(items)
