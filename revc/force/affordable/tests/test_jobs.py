"""Negative tests against the actual scoring functions."""
import unittest
import numpy as np
from .. import jobs as j
from ...finger import TRACE


def make(job,delta=0):
    r,o=j.schedule(job,delta)
    z=np.zeros(len(r),dtype=[(k,"d") for k in TRACE]).view(np.recarray)
    z.request=r
    z.actual=z.request
    z.estimated=r
    z.peak=r
    z.least=r
    return z


class Scoring(unittest.TestCase):
    def test_schedule_preserved(self):
        t,o=j.schedule(5)
        m=j.MATCH.inputs(.001)
        np.testing.assert_array_equal(t,m[:,0])
        np.testing.assert_array_equal(o,m[:,list(j.finger.INPUT).index("withdraw")])
        for k in (1,2,4,5,10):
            y=make(k)
            self.assertEqual(j.grade(k,y,.001)["success"],1)
            y.digital[33]=1.
            self.assertEqual(j.grade(k,y,.001)["success"],0)

    def test_false_clear(self):
        y=make(2)
        y.finger[-99]=.0011
        self.assertEqual(j.grade(2,y,.001)["success"],0)

    def test_impact_and_domain(self):
        y=make(1)
        y.peak[0]=2.1*j.GF
        self.assertEqual(j.grade(1,y,.001)["success"],0)
        y.peak[0]=0
        y.x[37]=.008001
        self.assertEqual(j.grade(1,y,.001)["success"],0)

    def test_step(self):
        outputs={v:make(3,v) for v in [0,-1,1]}
        self.assertEqual(j.adjustments(outputs)["success"],1)
        outputs[1].actual[j.BASE:j.BASE+j.PULSE]-=.26*j.GF
        self.assertEqual(j.adjustments(outputs)["success"],0)
        outputs[1].estimated[0]=.04
        with self.assertRaisesRegex(ValueError,"history"):
            j.adjustments(outputs)

    def test_match_drift(self):
        outputs={v:make(3,v) for v in [0,-1,1]}
        for k in (0,1):
            outputs[k].actual[j.BASE:j.BASE+j.PULSE]+=(-1 if k else 1)*.2*j.GF
        self.assertEqual(j.adjustments(outputs)["success"],0)

    def test_disconnected(self):
        y=make(5)
        y.least[j.seconds(.73)]=0.
        self.assertEqual(j.grade(5,y,.001)["success"],0)
        y=make(1)
        y.actual[222]=np.nan
        with self.assertRaisesRegex(ValueError,"invalid trace"):
            j.grade(1,y,.001)
