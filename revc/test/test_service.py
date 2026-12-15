"""Check the interpretation of ARM instructions and the proposed timing budget."""
import unittest
from revc import service as s
from revc.held import Mismatch


class Replay(unittest.TestCase):
    def test_opcodes(self):
        for code,group in [('ite','it'),('ittte','it'),('ble','b'),('bfc','bfc'),
                           ('vaddgt.f32','vadd'),('bne.n','b'),('ldrcs.w','ldr')]:
            self.assertEqual(s.base(code),group)
        self.assertRaises(ValueError,s.base,'foo')
        self.assertEqual(s.multiple('r0!, {r1, r2, r3, r4}'),4)
        self.assertEqual(s.multiple('{d8-d13}'),12)
        self.assertEqual(s.multiple('{r3-r7, sl, fp, pc}'),8)
        self.assertRaises(Mismatch,s.multiple,'{d8-d3}')

    def test_taken(self):
        fixture=('   0:\te92d 4010\tstmdb\tsp!, {r4, lr}\n'
                 '   4:\t681a     \tldr\tr2, [r3]\n'
                 '   6:\td101     \tbne.n\tc <return>\n'
                 '   8:\tedd0 0a00\tvldr\ts1, [r0]\n'
                 '   c:\tbd10     \tpop\t{r4, pc}\n')
        costs=s.assembly(fixture)
        short=s.timing([0,4,6,12],costs)
        long=s.timing([0,4,6,8,12],costs)
        self.assertEqual(short['branches'],2)
        self.assertEqual(long['branches'],1)
        self.assertEqual(short['transfers'],5)
        self.assertEqual(short['table'],4+5+4)
        self.assertEqual(long['table'],5+6+2)
        self.assertEqual(s.decode('vdiv.f32',4,'s8, s1, s3').extra,13)
        for transfer in ('mrs','msr'):
            self.assertEqual(s.decode(transfer,4,'r1, CPSR').extra,1)
        self.assertEqual(s.decode('vstr',4,'d3, [r0]').memory,2)

    def test_budget(self):
        self.assertEqual(s.AVAILABLE,1724)
        self.assertEqual(s.LAST,round(6.5*8400/7)-1680)
        self.assertLessEqual(s.TIMESTAMP,s.COST_START)
        self.assertRaises(Mismatch,s.timing,[4],{})
