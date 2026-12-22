"""The published numbers of the joined joint: tables come from their stored runs, the prediction is unchanged, an edited one is refused. SPDX-License-Identifier: MIT"""
import copy, json, unittest
from independent.commercial.joint import predict
from independent.commercial.joint.cases import layers, report
from independent.commercial.joint.cases.faults import CASES, LEVEL0


class Published(unittest.TestCase):
    def test_level_tables_come_from_their_numbers(self):
        for f in report.OUT.glob('levels-*.json'): d = json.loads(f.read_text()); self.assertEqual(report.levels_table(d) + '\n', f.with_suffix('.md').read_text(), f.name); self.assertTrue(all(r['same_values'] for r in d['rows']), 'both levels must get the same faults')

    def test_chosen_lists_name_real_faults(self): self.assertLessEqual({*LEVEL0, *layers.CASES}, set(CASES))

    @unittest.skipUnless(predict.FILE.exists(), 'no prediction made yet')
    def test_prediction_is_unchanged_and_an_edit_shows(self):
        """The file is locked by a checksum over all of it. One digit changed must be refused."""
        d = json.loads(predict.FILE.read_text()); self.assertEqual(predict.total(d), d['checksum']); e = copy.deepcopy(d); e['predictions']['frozen_mm']['high'] += 1; self.assertNotEqual(predict.total(e), d['checksum']); self.assertEqual(d['stopped_for_nothing'], [])


if __name__ == '__main__': unittest.main()
