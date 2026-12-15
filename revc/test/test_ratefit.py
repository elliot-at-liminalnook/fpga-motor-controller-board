import math
import unittest
from revc import ratefit as rf
from revc.held import HERE,Mismatch


class TestRateFilter(unittest.TestCase):
    def test_tuning(self):
        self.assertEqual(rf.Filter(2,.75).gains(),(.4375,.0625,0.))
        self.assertEqual(rf.Filter(3,.5).gains(),(.875,.5625,.125))
        for args in [(0,.5),(1,.5),(2,.25),(3,1.),(2,float('nan'))]:
            self.assertRaises(Mismatch,rf.Filter(*args).gains)

    def test_response(self):
        ref=rf.sensitivity(rf.Filter())
        self.assertAlmostEqual(ref['rate_gain'],math.sqrt(2.)/4.)
        self.assertAlmostEqual(ref['acceleration_offset_frames'],-2.-ref['lead'],places=6)
        for f in rf.options()[1:]:
            y=rf.sensitivity(f)
            self.assertAlmostEqual(y['first_moment'],-1.)
            self.assertGreater(y['phase_gain'],0.)
            if f.order==2:self.assertLess(y['acceleration_offset_frames'],-1.)
            else:self.assertAlmostEqual(y['acceleration_offset_frames'],0.,places=6)

    def test_jobs(self):
        modes=rf.options()
        jobs=list(rf.exercises())
        self.assertEqual(len({j.input().run.name for j in jobs}),162)
        for f in modes:
            trials=[j for j in jobs if j.design==f]
            self.assertEqual(len(trials),18)
            for trial in trials:
                self.assertEqual(trial.stimulus().replace(' '+f.line()+' ',' ',1),
                                 trial.input().code())

    def test_isolation(self):
        base={x:(HERE/'m4'/x).read_text() for x in ('step.c','execute.hpp','guarded.cpp')}
        temp=rf.prepare(base)
        self.assertNotIn('tracker.h',base['step.c'])
        self.assertIn('estimate_displacement(',temp['step.c'])
        self.assertIn('bits>=14',temp['guarded.cpp'])
        self.assertRaises(Mismatch,rf.prepare,temp)
