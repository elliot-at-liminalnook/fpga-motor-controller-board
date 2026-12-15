"""Do not let improved examples erase held failures or credit slower hardware."""
import csv
import unittest
from dataclasses import replace

from revc import arm_trip as m
from revc.held import Mismatch


class ArmTrip(unittest.TestCase):
    def test_inverted_thresholds_and_growth(self):
        early,latest=(m.profile(s) for s in ('first','high'))
        self.assertAlmostEqual(early['pos_A'],63.081,places=3)
        self.assertTrue(63.<early['pos_A']<early['neg_A']<latest['neg_A']<latest['pos_A'])
        self.assertAlmostEqual(latest['bound_A'],latest['pos_A']+.44*latest['growth_A_us'])
        self.assertLess(latest['bound_A'],72.)

    def test_do_not_reoptimize_delay(self):
        a,b=(m.profile(s) for s in ('high','late'))
        for k in ('pos_A','neg_A','large_k','small_k','first_A'):
            self.assertEqual(a[k],b[k])
        self.assertAlmostEqual(b['delay_ns']-a['delay_ns'],350.)
        self.assertGreater(b['bound_A'],72.)
        self.assertLess(m.profile('lowfirst')['pos_A'],60.)

    def test_held_inputs(self):
        orig=m.arm.Trial('held',shoulder='backward',after=500)
        copy=m.Trial('held',shoulder='backward',after=500)
        self.assertEqual(orig.line().split(),copy.line().split()[:-3])
        for changes in ({'control':'test'},{'gate':'free'},{'L':0.},{'steps':3}):
            with self.assertRaises(Mismatch):replace(copy,**changes).line()

    def test_injections_and_corners(self):
        rows=list(m.trials())
        self.assertEqual(len(rows),126)
        self.assertEqual(len(rows),len({r.label for r in rows}))
        for kind in ('off','jump','change'):
            block=[r for r in rows if r.label.startswith(kind+'_reverse')]
            self.assertEqual(len(block),14)
            self.assertEqual({r.control for r in block},{kind})
        self.assertTrue(all(0.<=float(t.line().split()[-1])<=790.0001 for t in rows))

    def records(self):
        with (m.EVIDENCE/'arm-trip.csv').open() as f:
            return [{k:(v if k in ('case','divider','guard','fault','kind') or v=='' else float(v))
                     for k,v in row.items()} for row in csv.DictReader(f)]

    def test_missing_trials_or_hidden_baseline(self):
        rows=self.records()
        m.check(rows)
        with self.assertRaises(Mismatch):m.check(rows[:-1])
        rows[0]['H_peak_A']=72.
        with self.assertRaises(Mismatch):m.check(rows)

    def test_broken_veto_cannot_pass(self):
        rows=self.records()
        next(r for r in rows if r['case']=='jump_reverse_960')['H_flags']=0
        with self.assertRaises(Mismatch):m.check(rows)

    def test_native(self):
        self.assertIn('angle boundaries',m.analytic()['result'])
