import unittest
from itertools import combinations
from revc import paced as p
from revc.held import Mismatch


class PaceTests(unittest.TestCase):
    def test_codes(self):
        for word in p.CODES.values():
            self.assertGreaterEqual(word.bit_count(),16)
            for bit in range(32):
                self.assertNotIn(word^(1<<bit),p.CODES.values())
        for a,b in combinations(p.CODES.values(),2):
            self.assertGreaterEqual((a^b).bit_count(),16)

    def test_schedule(self):
        for mode in p.MODES:
            total=0
            for j in range(50):
                desired=p.planned(mode,j,total)
                self.assertLessEqual(abs(desired),16)
                total+=4*desired
            if mode in ('slow','fast'):
                self.assertLess(abs(abs(total)-800),300)
        self.assertEqual(p.marker(32*8400),32*3875)

    def test_unannounced_slip(self):
        values=dict.fromkeys(p.FIELDS,0)
        values.update(codeword=p.CODES[0],rx=1,observed_step=3875,observed_span=32*3875)
        self.assertEqual(p.timeline([values]*50,'fixed','none'),0)
        for key in set(p.FIELDS)-{'tracker'}:
            with self.assertRaises(Mismatch):
                p.timeline([values,{**values,key:values[key]+1}],'fixed','none')

    def test_bad_history(self):
        item=dict.fromkeys(p.FIELDS,0)
        item.update(codeword=p.CODES[0],rx=1,observed_step=3875,observed_span=32*3875)
        adjusted={**item,'elapsed_trim':4,'order':4,'observed_step':3877,'observed_span':124002}
        self.assertEqual(p.timeline([item,item,adjusted],'long','none'),4)
        with self.assertRaises(Mismatch):
            p.timeline([item,item,adjusted,{**adjusted,'prior':4,'total':4,
                                          'observed_span':124004}],'long','none')
