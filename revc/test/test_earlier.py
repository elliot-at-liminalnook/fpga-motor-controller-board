import unittest
from dataclasses import replace
from revc import earlier as e
from revc.held import Mismatch


class Earlier(unittest.TestCase):
    def test_instruction_stream(self):
        fixture=('   0:\te92d 4010\tstmdb\tsp!, {r4, lr}\n'
                 '   4:\t681a     \tldr\tr2, [r3]\n'
                 '   6:\td101     \tbne.n\tc <return>\n'
                 '   8:\tedd0 0a00\tvldr\ts1, [r0]\n'
                 '   c:\tbd10     \tpop\t{r4, pc}\n')
        prepared=e.table(fixture)
        self.assertIn('6 2 0 0 0 1 0\n',prepared)
        self.assertIn('12 2 2 0 1 0 0\n',prepared)
        self.assertRaises(ValueError,e.table,fixture.replace('pop','bogus'))

    def test_deadline(self):
        self.assertEqual(e.margin(6120,1395,883),-554)
        self.assertEqual(e.margin(2495,1395,883),841)
        self.assertEqual(e.margin(2495,3625,883),841)
        self.assertEqual(e.margin(2495,3626,883),840)
        self.assertEqual(e.margin(2495,3626,883,841),-1)

    def test_schedule(self):
        group=list(e.cases())
        self.assertEqual(len(group),79)
        self.assertEqual(len({t.name for t in group}),len(group))
        for t in group:self.assertEqual(t.line().split()[0],t.name)
        for t in [replace(group[0],event='typo'),replace(group[0],stamps=141),
                  replace(group[0],run=replace(group[0].run,n=6))]:
            self.assertRaises(Mismatch,t.line)
