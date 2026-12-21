import csv
import gzip
import unittest
import numpy as np
from reve.lab import thumb as t,dispatch as d


class Trace(unittest.TestCase):
    def test_decode(self):
        # A two-byte IT instruction, a wide multiply, branch and return.
        asm=" 10000: bf18      \tit\tne\n 10002: ee60 0a81 \tvmul.f32\ts1,s1,s2\n 10006: d101      \tbne.n\t1000c\n 1000c: 4770      \tbx\tlr"
        trace=np.array([4,0,0,32769,3,6],'<u2').tobytes()
        val,info=t.costs(trace,t.parse(asm))
        self.assertEqual(info['unique'],4)
        self.assertEqual((val[0]['refill'],val[0]['optimistic'],val[0]['table']),(2,3,8))
        with self.assertRaises(ValueError):t.costs(trace[:-2],t.parse(asm))
        bad=np.array([4,0,0,1,3,6],'<u2').tobytes()
        with self.assertRaises(ValueError):t.costs(bad,t.parse(asm))
        with self.assertRaises(ValueError):t.parse('no body')

    def test_challenge(self):
        with gzip.open(d.EVIDENCE/'instructions-traces.csv.gz','rt') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),1628)
        self.assertEqual({r['task'] for r in rows},set(d.TASKS)|{'loss','retry'})
        for name in d.REJECTIONS:
            for event in ('loss','retry'):
                self.assertEqual(sum(r['fault']==name and r['task']==event for r in rows),5)
        for r in rows:
            for key in ('optimistic','table','busy','instructions','transfers','divides'):
                r[key]=int(r[key])
        tasks,frames=d.reduce(rows)
        self.assertEqual(len(frames),224)
        self.assertGreater(min(i['optimistic_fast'] for i in frames),8400)
        self.assertLess(max(i['optimistic_block'] for i in frames),8400)
        self.assertGreater(min(i['optimistic_base'] for i in frames),8400)
        self.assertEqual(max(i['table_detailed'] for i in frames),29115)
        self.assertTrue(any(i['task']=='slot0' for i in tasks))
