"""Plant wrong records and confirm check_claims.py notices. Run: python3 site/test/test_check_claims.py"""
import copy, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_claims as C


class Claims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.gears, cls.slides = C.load()
        cls.good = next(r for r in cls.rows if r['command_gf'] == '1.0' and r['complete'] == '1')

    def differ(self, *data):
        return [name for name, found, published in C.report(*data) if found != published]

    def test_records_match(self):
        self.assertEqual(self.differ(self.rows, self.gears, self.slides), [])

    def test_each_catch_rule_matters(self):
        good = next(t['jobs']['7'] for t in self.gears if t['design'] == 'robust' and C.caught(t['jobs']['7']))
        for key, bad in dict(moved=0, detected=0, false=1, control_valid=0, trip=1, recovered=0,
                             slide_mm=2.01, peak_N=7.51, travel_mm=8.01, held_min_mm=17.9).items():
            self.assertFalse(C.caught(dict(good, **{key: bad})), key)

    def test_planted_changes_are_noticed(self):
        gears = copy.deepcopy(self.gears)
        next(t for t in gears if t['design'] == 'robust' and C.caught(t['jobs']['7']))['jobs']['7']['slide_mm'] = 5
        self.assertEqual(self.differ(self.rows, gears, self.slides), ['Lifted objects that then slid, and were caught'])
        for score, name in (('step', 'Simulated hands that changed a strong grip by 1 gram-force'),
                            ('complete', 'Hands that also kept their total force on target')):
            rows = copy.deepcopy(self.rows)
            for r in rows:
                if (r['seed'], r['index']) == (self.good['seed'], self.good['index']): r[score] = '0'
            self.assertEqual(self.differ(rows, self.gears, self.slides), [name])
        self.assertEqual(self.differ(self.rows, self.gears, self.slides[1:]),
                         ['Slides an earlier design noticed', 'Slides that design fully recovered'])

    def test_objects_never_lifted_are_not_slides(self):
        """The mistake found on 2026-12-23: 10 of the 32 recorded slides had failed the lift."""
        jobs = [t['jobs'] for t in self.gears if t['design'] == 'robust']
        self.assertEqual(sum(j['7'].get('moved', 0) for j in jobs), 32)
        self.assertEqual(sum(j['7'].get('moved', 0) for j in jobs if not j['6']['success']), 10)
        self.assertEqual(C.slip(self.gears), (110, 120, 3, 22))

    def test_stored_verdicts_agree(self):
        for t in self.gears:
            self.assertEqual(C.caught(t['jobs']['7']), bool(t['jobs']['7']['success']))


if __name__ == '__main__':
    unittest.main()
