import csv
import unittest
from revc.held import Mismatch
from revc.margin import margins,DATA


class Comparison(unittest.TestCase):
    def setUp(self):
        self.rows=list(csv.DictReader(DATA.read_text().splitlines()))
        self.example=[r for r in self.rows if r['job']=='guarded' and r['path'].startswith('both')]

    def test_account(self):
        results={r['case']:r for r in margins(self.rows)}
        self.assertEqual(len(results),17)
        a=results['smd']
        self.assertAlmostEqual(a['parts_USD'],29.70)
        self.assertAlmostEqual(a['extra_copper_W'],60**2*1.5*.00177,delta=.025)
        low=results['tht_low']
        self.assertAlmostEqual(low['series_uH'],3.3*.8*.7)
        self.assertFalse(low['clears_both'])
        self.assertTrue(results['tht']['clears_both'])
        self.assertFalse(results['tht']['beyond_025'])
        self.assertTrue(results['loaded_v336']['beyond_025'])
        self.assertFalse(results['extreme_v336']['clears_both'])

    def test_independent_scan(self):
        trials=list(margins(self.example))
        self.assertEqual(len(trials),1)
        # At equal offset a threshold can gain on one side only by
        # spending clearance on the other. Check the best of five choices.
        for v in self.example:
            val=float(v['threshold_A'])
            a=val-float(v['needed_A'])
            b=72.-float(v['worst_A'])
            self.assertLessEqual(min(a,b),trials[0]['smaller_room_A']+1.e-6)

    def test_negative(self):
        first,*rest=self.example
        for cases in [rest, self.example+[first], [],[dict(first,missed='1')]+rest,
                      [dict(first, worst_A='95')]+rest,[dict(first,residual_mV='0')]+rest]:
            with self.assertRaises(Mismatch):list(margins(cases))
