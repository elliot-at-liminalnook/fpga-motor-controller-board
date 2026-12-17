import unittest
import numpy as np
from revd import sensing as s


class Interventions(unittest.TestCase):
    def setUp(self):
        self.case=s.M.J.sample(s.SEED,0)
        self.design=s.ARMS['short']

    def gain(self,level):
        q,e=s.instrument(self.case,self.design,level)
        return s.load_estimate(q,self.case,level,e)

    def test_coupled(self):
        q,_=s.instrument(self.case,self.design,'full')
        startup=s.M.S.gain(*s.M.S.observations(q.rig,self.case.seed))
        self.assertEqual(startup,self.gain('full'))
        for k in ('2k','12bit','8bit','angle','play','pickup','microslip'):
            self.assertEqual(startup,self.gain(k))
        self.assertEqual(self.gain('zero_only'),1.)
        self.assertAlmostEqual(self.gain('mass_minus')/self.gain('mass_plus'),1.02/.98,delta=.001)
        self.assertEqual(self.gain('coins'),self.gain('coins'))

    def test_angle(self):
        q,_=s.instrument(self.case,self.design,'quad')
        self.assertAlmostEqual(q.rig['resolution']*q.world['ratio'],np.pi/6.)
        self.assertAlmostEqual(q.rig['resolution']*q.world['radius']*1.e6,32.344,delta=.02)

    def test_paired(self):
        a=s.M.inherited(self.case,self.design)
        b=s.prepare(self.case,self.design,'full')
        self.assertEqual(a[1],b[1])
        np.testing.assert_array_equal(a[0].parameters(),b[0].parameters())
        c=s.prepare(self.case,self.design,'slow_drift')
        self.assertEqual(c[1],b[1])
        self.assertEqual(sum(b[0].parameters()!=c[0].parameters()),1)
