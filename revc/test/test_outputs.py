import unittest
from revc.check import output_names
from revc.held import HERE,Mismatch


class EvidenceWriters(unittest.TestCase):
    def test_preserve_spring_run(self):
        outputs=output_names((p.name,p.read_text()) for p in HERE.glob('*.py'))
        self.assertEqual(outputs['balance.csv'],'support.py')
        self.assertEqual(outputs['phase-power.csv'],'balance.py')

    def test_duplicate_branch_name(self):
        first="save(EVIDENCE/'balance.csv',table,record)"
        second="baseline.save(EVIDENCE / 'balance.csv',other,record)"
        with self.assertRaisesRegex(Mismatch,'Duplicate evidence file'):
            output_names([('support.py',first),('balance.py',second)])
