from collections import Counter
from itertools import combinations
import csv
import struct
import unittest
from revc import width_report as wire,width_budget as budget,exchange
from revc.held import EVIDENCE,Mismatch


class PulseReport(unittest.TestCase):
    def test_layout(self):
        payload=wire.message(0x12345678,0xabc,0xdef,[1792,11200,20608])
        self.assertEqual(payload,[0x5678,0x1234,0xfabc,0xe0de,0x5780,0xaa10,0x7d69])
        for arg in ((0,1,4095,[1792]*3),(0,0,1,[1792]*3),
                    (1,1,1,[1791]*3),(1,1,1,[20609]*3),
                    (2**32,1,1,[1792]*3),(1,1,1,[1792]*4)):
            with self.assertRaises(Mismatch):wire.message(*arg)

    def test_integrity_distance(self):
        def bits(x):
            return int.from_bytes(struct.pack('<7H',*x),'little')
        frame=bits(wire.message(1200,2048,2048,[11200]*3))
        def remainder(msg):
            data=msg.to_bytes(14,'little')
            return (msg>>96)^exchange.checksum(data[:12],wire.SEED,wire.POLY)
        self.assertEqual(remainder(frame),0)
        err=[remainder(frame^(1<<k)) for k in range(112)]
        pairs={a^b for a,b in combinations(err,2)}
        self.assertEqual(len(set(err)),112)
        self.assertNotIn(0,err)
        self.assertNotIn(0,pairs)
        self.assertEqual(len(pairs),6216)
        self.assertTrue(pairs.isdisjoint(err))
        # The generator contains (x+1), so no odd weight can vanish.
        self.assertEqual((0x10000|wire.POLY).bit_count()%2,0)
        # Preserve a six-bit legal current substitution with the same widths.
        other=bits(wire.message(1200,2115,2050,[11200]*3))
        self.assertEqual(frame^other,sum(1<<i for i in (32,33,38,45,96,102)))
        self.assertEqual(remainder(other),0)

    def test_longer_packet(self):
        for s in budget.al.conditions():
            lo,hi=budget.serial(s)
            self.assertLess(budget.al.THRESHOLD,lo)
            self.assertGreaterEqual(lo,budget.FIRST)
            self.assertLessEqual(hi,budget.LAST)
            self.assertEqual(budget.serial(s,72)[1],s.elapsed)

    def test_monitor_queue(self):
        s=list(budget.al.conditions())[9]
        work=[(2068,[(k,853,455,333,939) for k in range(20)])]
        trial=budget.schedule(s,6,work,'direct',622,2.)
        self.assertGreater(trial['queued'],0)
        self.assertEqual(trial['pulse_late'],0)
        self.assertLess(budget.schedule(s,6,work,'direct',622,4.)['pulse_left'],0)
        overload=budget.schedule(s,6,work,'direct',1500,2.)
        self.assertGreater(overload['current_late'],0)
        self.assertLess(overload['reuse_left'],0)

    def test_fault_controls(self):
        with (EVIDENCE/'width-report.csv').open() as f:
            scores=list(csv.DictReader(f))
        for marked,miss in (('0',20),('1',0)):
            cases=[r for r in scores if r['marked']==marked]
            totals=Counter(r['status'] for r in cases)
            self.assertEqual(totals,Counter(ran=46,caught=66-miss,escaped=miss))
            if marked=='1':
                later={r['case']:int(r['reaction_us']) for r in cases if int(r['reaction_us'] or 0)>50}
                self.assertEqual(later,{'half':2450,'fault_offset':2150})
