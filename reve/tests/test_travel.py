"""Keep false charges, silent conditions and whole-slot alarm margins visible."""
import unittest
import numpy as np
from ..lab import travel as t


class Travel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.detector=t.connect(t.library()[0])

    def test_old_wheel_and_fresh_torque_failures(self):
        import csv
        import gzip
        with gzip.open(t.EVIDENCE/'travel-drive.csv.gz','rt') as fp:
            rows=list(csv.DictReader(fp))
        with (t.EVIDENCE/'travel-exposed.csv').open() as fp:
            exposed=list(csv.DictReader(fp))
        for i,motor,alarm,bad in [(6005,'MAD',1203,1209),(6007,'M83',1203,1212),
                                   (6507,'M83',1206,1211)]:
            row,=[x for x in rows+exposed if x['index']==str(i) and
                    x['motor']==motor and x['episode']=='low_stale']
            self.assertEqual([int(row[k]) for k in ['original','identical','reverse']],[bad,alarm,bad])
            self.assertEqual((row['old_unsafe'],row['both_unsafe']),('1','0'))
        hazards=[z for z in rows if z['event']!='-' and int(z['first_bad'])>=0]
        active=[z for z in hazards if z['both_false']=='0']
        eligible=[z for z in active if z['exceeds_disk']=='0']
        self.assertEqual((len(hazards),len(active),len(eligible)),(780,763,748))
        self.assertTrue(all(x['both_unsafe']=='0' for x in eligible))
        self.assertEqual(sum(int(x['both_false']) for x in rows),75)
        self.assertEqual(sum(int(x['both_hidden']) for x in rows),190)

    def test_physical_evidence_not_number_of_packets(self):
        disk=np.zeros(60,dtype=int)
        disk[15:]=4
        raw=np.zeros_like(disk)
        fn=self.detector
        self.assertEqual(t.when(fn,'light',raw,disk),(-1,0))
        disk[39:]=5
        self.assertEqual(t.when(fn,'light',raw,disk),(42,1))
        self.assertEqual(t.when(fn,'light',raw,-disk),(42,1))
        pair=(np.arange(60)//3%2)*16
        self.assertEqual(t.when(fn,'light',pair,disk),(42,2))
        self.assertEqual(t.when(fn,'light',pair,disk,pair=False),(-1,0))

    def test_preserve_multicode_and_common_failure(self):
        k=np.arange(3000)
        self.assertEqual(t.when(self.detector,'light',k//3%3*16,k),(-1,0))
        self.assertEqual(t.when(self.detector,'light',k*0,k*0),(-1,0))

    def test_replay_colored_signals(self):
        for i,motor,label in t.BAD:
            scene=next(x for x in t.SCENES if x[0]==label)
            a,b=t.measure(self.detector,'challenge' if i==5912 else 'confirmation',
                          i,motor,scene,[3,5])
            self.assertEqual(b['healthy'],-1)
            if i in (6222,6226):self.assertEqual(a['reason'],2)
