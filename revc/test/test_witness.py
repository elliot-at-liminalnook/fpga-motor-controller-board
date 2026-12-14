import math
import unittest
from dataclasses import replace
from revc.witness import Experiment,Rig,tests as experiments,summarize,FIELDS
from revc.held import Mismatch


class WitnessTests(unittest.TestCase):
    def test_geometry(self):
        # For balanced sinusoidal current one lead can be zero. The
        # larger absolute reading of two leads is at least half amplitude.
        q=[math.tau*k/3600 for k in range(3600)]
        peak=min(max(abs(math.sin(a)),abs(math.sin(a-2*math.pi/3))) for a in q)
        self.assertAlmostEqual(peak,.5)
        self.assertEqual(min(abs(math.sin(a)) for a in q),0.)

    def test_defined_samples(self):
        all_cases=[e for n in ('P','arm','H') for e in experiments(n)]
        self.assertEqual(len(all_cases),len({c.name for c in all_cases}))
        for c in all_cases:
            self.assertTrue(c.line().endswith('\n'))
            stride=1800//c.n
            times=[667-900+stride//2+round(.036*c.lag)+i*stride for i in range(c.n)]
            self.assertLessEqual(abs(sum(times)/c.n-667-.036*c.lag),1.)
            self.assertLess(max(times),1680)
        exp=Experiment('x',Rig('H'))
        for bad in [replace(exp,n=11),replace(exp,mode='typo'),replace(exp,mask=8)]:
            with self.assertRaises(Mismatch):bad.line()

    def test_alarm_alone_cannot_pass(self):
        e=Experiment('x',Rig('H'),mode='half')
        r={k:0 for k in FIELDS}
        r.update(alarm=116881,reason=1,flags=1,b_off=-1,stopped=-1,legacy=-1,last=116881)
        with self.assertRaises(Mismatch):summarize(e,r)
        r.update(stopped=116882,last=116887)
        with self.assertRaises(Mismatch):summarize(e,r)
        r.update(last=116881)
        self.assertEqual(summarize(e,r)['outcome'],'witness stopped')
        r.update(alarm=-1,stopped=-1,flags=0,reason=0)
        self.assertEqual(summarize(e,r)['outcome'],'undetected')
