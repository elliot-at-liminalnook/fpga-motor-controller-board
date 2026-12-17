import unittest
import numpy as np
from dataclasses import replace
from revd.shop import Batch,printed


class CohortTests(unittest.TestCase):
    def test_permanent_and_renewed(self):
        a=Batch(941077,5)
        b=replace(a,episode=1)
        self.assertEqual(len(a.normal(2)),240)
        np.testing.assert_array_equal(a.normal(55,.25),b.normal(55,.25))
        self.assertFalse(np.array_equal(a.normal(55,.25,True),b.normal(55,.25,True)))
        self.assertTrue(np.all(np.abs(a.band(6))<=1.))
        self.assertFalse(np.array_equal(a.normal(55),a.normal(56)))

    def test_replay_one_shop(self):
        a=Batch(800398,19)
        b=replace(a,start=13,robots=1)
        x=printed(a)
        for k,v in printed(b).items():
            np.testing.assert_array_equal(v,x[k][13*48:14*48])
        for k in ('plate','setting'):
            self.assertEqual(np.ptp(printed(b)[k]),0)

    def test_variance_sharing(self):
        a=Batch(613119,1500)
        for f in (0.,.40,1.):
            x=a.normal(77,f).reshape(a.robots,a.width)
            self.assertAlmostEqual(float(np.std(x)),1.,delta=.08)
            self.assertAlmostEqual(np.corrcoef(x[:,0],x[:,1])[0,1],f,delta=.08)
