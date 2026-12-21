import unittest
from dataclasses import replace
import numpy as np

from ..controller import witness as w,continuity
from ..lab import orient as o,couple as c


class Witness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/f'bin/{name}.so').exists() for name in ('wire','track')):
            raise unittest.SkipTest('Run pickup first')
        cls.fn=c.wire.connect()
        cls.tracker=c.s.attach()

    def check_change(self,channel='local',kind='normal'):
        x=c.prepare(self.fn,'development',303,c.Spec(n=50))
        s=o.open_record(self.tracker,x,channel,132)
        if kind!='late':
            s=o.open_record(self.tracker,x,channel,132,kind)
        else:s.line[-6:]*=.92
        g=o.handoff.fit(w.tail(s),x.d.m,6)
        err=w.error(x.d.m,s,g,16)
        return x,s,g,err

    def test_clean_and_scale(self):
        x,s,g,r=self.check_change()
        self.assertTrue(g.valid)
        self.assertFalse(r.verdict())
        self.assertFalse(continuity.assess(s,x.d.m,g).note())
        x,s,g,bad=self.check_change(kind='scale')
        self.assertTrue(bad.verdict())
        self.assertLess(bad.gain,.94)
        self.assertGreater(bad.gain,.90)

    def test_late_only(self):
        x,s,g,r=self.check_change(kind='late')
        self.assertTrue(g.valid)
        self.assertFalse(r.verdict())
        self.assertTrue(continuity.assess(s,x.d.m,g).note())

    def test_two_matched_errors(self):
        x,s,g,r=self.check_change(kind='together')
        self.assertTrue(g.valid)
        self.assertFalse(r.verdict())
        self.assertFalse(continuity.assess(s,x.d.m,g).note())
        self.assertGreater(abs(c.p.delta(g.angle,x.bypass[0,0])),3.)
        with self.assertRaises(ValueError):
            w.error(x.d.m,replace(s,tick=np.arange(len(s.tick))),g)
