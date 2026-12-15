"""Brute-force comparators and negative controls for the arm/permission boundary."""
import unittest
from revc.command_fit import assess,compatible
from revc.held import Mismatch


class CommandFit(unittest.TestCase):
    def test_all_small_endpoints(self):
        # Exhaust all pairs at small scale with all 20 slots. Include the
        # slightly wider set of reports allowed at the rail. No interval shortcut.
        cap=9
        admissible=set()
        for start in range(-cap,cap+1):
            for end in range(-cap,cap+1):
                v=[start+int((1 if end>=start else -1)*((abs(end-start)*i+10)//20))
                   for i in range(20)]
                first=[a for a in range(-cap-1,cap+2) if all(abs(a-x)<=1 for x in v[:10])]
                second=[b for b in range(-cap-1,cap+2) if all(abs(b-x)<=1 for x in v[10:])]
                admissible.update((a,b) for a in first for b in second)
        for a in range(-cap-1,cap+2):
            for b in range(-cap-1,cap+2):
                self.assertEqual(compatible(a,b,cap),(a,b) in admissible,(a,b))
        self.assertEqual(max(abs(a-b) for a,b in admissible),3)

    def test_breaks_in_the_arm(self):
        self.assertTrue(compatible(1,4))
        self.assertTrue(compatible(-1,-4))
        self.assertFalse(compatible(1,5))
        self.assertFalse(compatible(0,101))  # normal ramp-up
        self.assertFalse(compatible(611,-3690))  # withdrawal at 139.5 ms
        self.assertTrue(compatible(-3690,-3690))
        self.assertFalse(compatible(9832,9832))

    def test_bound_independent_of_the_start(self):
        # 10 consecutive equal reports force two allowed references nine
        # ticks apart to stay within two units. Check all possible offsets.
        longest=0
        for d in range(26215):
            r=[(i*d+10)//20 for i in range(20)]
            if any(r[j+9]-r[j]<=2 for j in range(11)):
                longest=d
                self.assertLessEqual(max(b-a for a,b in zip(r,r[1:]+[d])),1)
        self.assertEqual(longest,6)

    def test_false_report_or_criterion(self):
        base='1311 6 5 1\n0 0\n101 64\n'
        def read(t):
            return assess([('test','cold','H',1,10,[0,619028])],{'H':{'span':80}},t)
        counts,table,events=read(base)
        self.assertEqual(counts['report_bound'],3)
        self.assertEqual(table[0]['incompatible_ms'],1)
        self.assertEqual(events[0]['step'],101)
        for bad in (base.replace('101','104'),base.replace('64','0'),
                    base.replace('1311','1310'),base+'1 0\n'):
            with self.assertRaises(Mismatch):read(bad)
