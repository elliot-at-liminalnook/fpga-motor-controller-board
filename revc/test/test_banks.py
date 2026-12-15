"""Guard the independent sample-buffer test and its timing assumptions."""
import unittest
from revc import banks as b
from revc.held import Mismatch


class BankWindow(unittest.TestCase):
    def test_shared_arithmetic(self):
        original=(b.HERE/'m4/step.c').read_text()
        after='    float phase[5];'
        for n in b.SIZES:
            for method in b.METHODS:
                program=b.rewrite(n,method)
                self.assertIn(f'!window_ready(in,{n}u)',program)
                self.assertEqual(original.split(after)[-1],program.split(after)[-1])
                self.assertNotIn('in->raw',program)
                self.assertIn('out->stop=h->fault;return;',program.split('if(bad)')[1].split(after)[0])
        with self.assertRaises(Mismatch):b.rewrite(0,'scalar')
        with self.assertRaises(Mismatch):b.rewrite(7,'unknown')

    def test_separate_margins(self):
        t=next(b.trials(20))
        data=0,1732,t.stream.last,0,0.,0.,100.,400.,800.,100.,400.,800.,100.,400.,800.,100.,400.,800.
        q=b.evaluate(data,t)
        self.assertEqual(q['last'],5756)
        self.assertEqual(q['busy_snapshot_left'],68)
        self.assertEqual(q['packed_busy_left'],8400-5756-256-96-800-300)
        self.assertEqual(q['original_busy_left']-q['packed_busy_left'],96)
        with self.assertRaises(Mismatch):b.evaluate((*data[:2],5755,*data[3:]),t)

    def test_alignment(self):
        for n in b.SIZES:
            group=list(b.trials(n))
            for t in group:
                self.assertEqual(t.analog.run.n,n)
                self.assertTrue(t.line())
                self.assertEqual(t.analog.run.frames,320)
            if n%2==0:
                for i in range(10):self.assertEqual((56+2*i*n)%4,0)

    def test_snapshot_can_be_lost_before_deadline(self):
        results=[dict(groups=n,snapshot_left=8400//n-352,
                    packed_busy_spare=390,scalar_busy_spare=-148) for n in b.SIZES]
        rows=list(b.schedule(results))
        r=next(a for a in rows if a['groups']==20 and a['extra_clocks']==96)
        self.assertEqual((r['blocked_snapshots'],r['packed_late']),(1,0))
