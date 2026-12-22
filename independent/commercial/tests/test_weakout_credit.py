"""The credit what-if of studies/weakout/credit.py. SPDX-License-Identifier: MIT"""
import json, unittest
from pathlib import Path
from studies.shake import model as M
from studies.weakout import credit as C
R = Path(C.__file__).resolve().parent / 'results'


class Credit(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r = C.run(20000)['cases']; cls.saved = json.loads(C.OUT.read_text())['cases']

    def loss(self, case, plan, t='free_time'): return self.r[case][t]['average_loss'][plan]

    def test_each_swap_starts_from_the_original_table(self):
        """Failure seen: swaps piled up, so crediting moteus alone also helped Revision E."""
        self.assertEqual(self.loss('moteus_only', 'custom'), self.loss('neither', 'custom')); self.assertEqual(self.loss('reve_only', 'stock'), self.loss('neither', 'stock'))
        self.assertLess(self.loss('reve_only', 'custom'), self.loss('neither', 'custom') - 1000); self.assertLess(self.loss('moteus_only', 'stock'), self.loss('neither', 'stock') - 1000)

    def test_neither_is_shake(self):
        s = json.loads((Path(M.__file__).parent / 'results.json').read_text())['views']['base']
        for t in s:
            for k, x in s[t]['share'].items(): self.assertAlmostEqual(self.saved['neither'][t]['share'][k], x, places=9)

    def test_leg_numbers_are_the_runs(self):
        d = json.loads((R / 'leg_20ms.json').read_text())['leg']
        for w, k in (('moteus, check and both rules, hot', 'checked'), ('Revision E newest, monitor', 'reve')):
            self.assertTrue(all(x['runs'] == 60 for x in d[w].values())); self.assertAlmostEqual(max(x['off_mm'] for x in d[w].values()), C.LEG[k], delta=.06)
        self.assertGreater(max(x['off_mm'] for x in d['Revision E newest, monitor, hot'].values()), 130)

    def test_saved_run_repeats(self):
        for c in C.CASES:
            for t in ('as_drawn', 'free_time'):
                for k, x in self.saved[c][t]['share'].items(): self.assertAlmostEqual(self.r[c][t]['share'][k], x, delta=.02)


if __name__ == '__main__': unittest.main()
