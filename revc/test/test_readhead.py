import unittest
from dataclasses import replace
from revc import readhead as b
from revc.held import Mismatch


class TestBiss(unittest.TestCase):
    def test_examples(self):
        self.assertEqual([x['crc'] for x in b.published()],[61,28,51])

    def test_reported_fields(self):
        for reading in [0,1,2,1234,262143]:
            self.assertEqual(b.fields(b.frame(reading)),(0,reading,0))
            self.assertEqual(b.fields(b.frame(reading,2)),(0,reading,1))
            for status in (0,1):
                self.assertEqual(b.fields(b.frame(reading,status)),(4,0,0))
        self.assertEqual(b.round_phase(262143),65534)
        self.assertEqual(b.round_phase(2),4)

    def test_fault_structure(self):
        reference=b.frame(132873)
        for bit in range(48):
            bad=reference^(1<<bit)
            expected=8 if bit<5 else 2 if bit<=30 else 1
            self.assertEqual(b.fields(bad),(expected,0,0))
            for second in range(bit):self.assertNotEqual(b.fields(bad^(1<<second))[0],0)
        patterns=list(b.slips())
        self.assertEqual(len(patterns),35)
        self.assertEqual({v['mask'] for v in patterns},{v['mask'] for v in b.slips(0)})
        self.assertEqual(sum(v['warning'] for v in patterns),4)
        self.assertIn(1,{v['mechanical_counts'] for v in patterns})
        self.assertGreater(max(v['mechanical_counts'] for v in patterns),100000)

    def test_coverage(self):
        jobs=list(b.jobs())
        self.assertEqual(len(set(j.trial.run.name for j in jobs)),105)
        self.assertEqual(len([j for j in jobs if j.fault=='bits']),40)
        for j in jobs:self.assertTrue(j.line().startswith(j.trial.run.line().rstrip()+' '))
        for bad in [dict(head=4),dict(offset=1.),dict(residue=-1),dict(mask=1),
                    dict(fault='bits'),dict(fault='bits',mask=2**48),dict(fault='unknown')]:
            self.assertRaises(Mismatch,replace(jobs[0],**bad).line)

    def test_reject_unspecified_width(self):
        for p in [-1,262144]:self.assertRaises(Mismatch,b.frame,p)
        for v in [-1,2**48]:self.assertRaises(Mismatch,b.fields,v)
        for v in [-1,2**20]:self.assertRaises(Mismatch,b.checksum,v,20)
