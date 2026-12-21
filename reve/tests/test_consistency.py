from dataclasses import replace
import unittest

import numpy as np

from ..lab import polarity as c
from ..controller import consistency as cs,identify


class Proof(unittest.TestCase):
    def test_challenge(self):
        d=c.p.setup('M83','core','local','development',31)
        a=c.fixture(d,31,0,'plain','development')
        self.assertLess(abs(cs.voltage(a,c.FRAME,c.SERIAL)-2.5),.017)
        for b in (replace(a,authorized_fixture=False),replace(a,samples=-a.samples),
                  replace(a,order=a.order[:-1]+(a.order[0],)),
                  replace(a,samples=a.samples[:,:,::-1]),replace(a,samples=a.samples+.03),
                  replace(a,run=a.run-1),replace(a,site='left')):
            with self.assertRaises(identify.Refusal):cs.voltage(b,c.FRAME,c.SERIAL)

    def test_bad_positions(self):
        if not (c.wire.OUT/'bin/wire.so').exists():self.skipTest('Build wire first')
        fn=c.wire.connect()
        # Swapping both sets of labels gets the wrong answer. Keep that case.
        for k in ('plain','invert','scale','wrong_mark','mirror','common_orientation','after'):
            r=c.simulate(fn,2491,'MJ','OA',k)
            if k=='plain':self.assertEqual(r['good'],1)
            elif k=='common_orientation':self.assertEqual(r['wrong'],1)
            elif k=='after':
                # 0.9 rad is almost exactly a pole pitch for this motor.
                # The electrical test passes despite disastrous joint error.
                self.assertEqual(r['good'],1)
                self.assertEqual(r['stale_zero'],1)
                self.assertGreater(r['moved_zero'],51.)
                self.assertLess(r['peak_deg'],5.)
            else:self.assertEqual(r['proposed'],0)

    def test_matching_ambiguity(self):
        d=c.p.setup('N34','core','local','development',32,'invert')
        a=c.fixture(d,32,0,'shared','development')
        self.assertLess(abs(cs.voltage(a,c.FRAME,c.SERIAL)-2.5),.017)
        self.assertTrue(np.all(d.scale<0))
