"""Every planted recording fault must be refused, for the right reason.

    bin/light python3 -B -m unittest tests.test_measurement_faults      (from independent/commercial)
"""
import io, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from measurement import faults, fmt, synth as Y
from measurement.score import score

SAVED = json.loads((ROOT / 'measurement/faults.json').read_text())


class Faults(unittest.TestCase):
    def test_all_refused_for_the_right_reason(self):
        """An early version of this check only asked for INVALID. It passed while every clean file was INVALID too."""
        n = 0
        for t, row in faults.table().items():
            for f, x in row.items():
                with self.subTest(test=t, fault=f):
                    self.assertNotIn('INVALID', x['clean'].values()); self.assertTrue(x['refused'], x); self.assertTrue(x['right_reason'], x); n += 1
        self.assertEqual((SAVED['planted'], SAVED['refused'], SAVED['right_reason']), (n, n, n))

    def test_known_slips_are_still_listed_honestly(self):
        now = faults.slips(); self.assertEqual(set(now), set(SAVED['not_caught']))
        for k, v in now.items(): self.assertNotIn('INVALID', v['after'].values(), k); self.assertEqual(v['after'], SAVED['not_caught'][k]['after'])
        x = now['capacitance entered 30% too large hides a voltage that falls 50% too slowly']; self.assertEqual((x['before']['capacitor_model'], x['after']['capacitor_model'], x['after']['stops']), ('FAIL', 'PASS', 'FAIL'))      # the time limit still catches it

    def test_text_that_is_not_a_recording(self):
        for text in ('', 'hello', '# bench_csv: 1\n# test: magic\nt_s\n1\n', '# bench_csv: 1\n# test: heat\nt_s,rep\n1,x\n1\n'):
            self.assertEqual(set(score(fmt.read(io.StringIO(text)))['verdicts'].values()), {'INVALID'})

    def test_coarse_but_honest_readings_are_not_called_clipped(self):
        import numpy as np
        g = np.random.default_rng(1); self.assertFalse(fmt.piled_up(np.round(g.normal(0, 1, 20000), 1))); self.assertFalse(fmt.piled_up(np.round(np.sin(np.linspace(0, 40, 20000)), 2)))
        self.assertTrue(fmt.piled_up(np.minimum(np.round(g.normal(0, 1, 20000), 2), 1.5)))


if __name__ == '__main__': unittest.main()
