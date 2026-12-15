from dataclasses import replace
import unittest

from revc import assessment as a
from revc.held import Mismatch


class Coverage(unittest.TestCase):
    def setUp(self):
        self.requirements = (a.ROOT/'REQUIREMENTS.md').read_text()
        self.verification = (a.ROOT/'VERIFICATION.md').read_text()
        self.audit = a.AUDIT.read_text()
        self.rows,self.gates,self.history = a.register(self.requirements,self.verification,self.audit)
        self.events,self.arith,self.control,self.mutants = map(a.read_csv, a.CASES)

    def test_all_ids(self):
        a.annotate(a.ITEMS,self.rows,self.gates)
        self.assertEqual(len(self.rows),21)
        self.assertTrue(all(v['state']=='Open' for v in self.gates.values()))
        self.assertEqual(len(self.history),11)
        self.assertEqual(self.rows['FUT1']['state'],'Deferred')
        self.assertTrue(all(r['identities'] for r in self.rows.values()))

    def test_no_silent_release(self):
        for k in ('Verified','Closed','Pass','Deferred'):
            with self.assertRaisesRegex(Mismatch,'Invalid claim'):
                a.annotate([replace(a.ITEMS[0],state=k)],self.rows,self.gates)

    def test_trace_register(self):
        with self.assertRaisesRegex(Mismatch,'disagree'):
            a.register(self.requirements,self.verification.replace('SAF1, SAF2, SAF4, REC2.', 'SAF1, SAF4, REC2.'),self.audit)
        with self.assertRaisesRegex(Mismatch,'risk history'):
            a.register(self.requirements,self.verification,self.audit.replace('| R10 P1','| XX P1'))
        with self.assertRaisesRegex(Mismatch,'Missing requirement'):
            a.annotate(a.ITEMS[:-1],self.rows,self.gates)
        with self.assertRaisesRegex(Mismatch,'repeated assessment'):
            a.annotate([a.ITEMS[0],a.ITEMS[0]],self.rows,self.gates)

    def test_evidence_links(self):
        with self.assertRaisesRegex(Mismatch,'Missing data'):
            a.annotate([replace(a.ITEMS[0],records='')],self.rows,self.gates)
        with self.assertRaisesRegex(Mismatch,'Missing or unexpected'):
            a.annotate([replace(a.ITEMS[0],reports='../../README')],self.rows,self.gates)

    def check_cases(self):
        a.defect_check(self.events,self.arith,self.control,self.mutants)

    def test_escaped_fault_is_preserved(self):
        self.check_cases()
        next(r for r in self.events if r['test']=='delay')['final_live']='0'
        with self.assertRaisesRegex(Mismatch,'Undetected stale'):
            self.check_cases()

    def test_false_direction(self):
        next(r for r in self.events if r['test']=='swap')['A_end_speed']='1'
        with self.assertRaisesRegex(Mismatch,'Motor lead'):
            self.check_cases()

    def test_tampered_result(self):
        next(r for r in self.arith if r['variant']=='s16' and float(r['A'])==60)['out_of_tolerance']='0'
        with self.assertRaisesRegex(Mismatch,'Subtraction'):
            self.check_cases()

    def test_hidden_mutation(self):
        next(r for r in self.mutants if r['status']=='SURVIVED')['status']='BOUNDARY'
        with self.assertRaisesRegex(Mismatch,'Mutation'):
            self.check_cases()
