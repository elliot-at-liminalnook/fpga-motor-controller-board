import unittest
from dataclasses import replace
import numpy as np
from revc import orient as c
from revc.held import Mismatch


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.f,self.r=(c.motor('H',7,'ordinary',s,3) for s in (1,-1))

    def test_unobserved_rotor_cannot_veto(self):
        before=c.solve(self.f,self.r,7,.08,8.)
        altered=c.solve(replace(self.f,true_field=self.f.true_field+2.),self.r,7,.08,8.)
        self.assertGreater(altered.pop('external_truth_deg'),100)
        self.assertLess(before.pop('external_truth_deg'),.25)
        self.assertEqual(altered,before)

    def test_stopped_or_missing_fixture(self):
        zero=np.zeros(c.N)
        for bad in [replace(self.f,marker=zero),replace(self.f,uv=zero,vw=zero),
                    replace(self.f,count=self.f.count+262144),self.r,
                    replace(self.f,count=self.f.count[:-1]),replace(self.f,uv=zero+np.nan)]:
            with self.assertRaises(Mismatch):c.solve(bad,self.r,7,.08,8.)

    def test_signed_poles_are_independent_of_sensor(self):
        for n in (4,7,14,20):
            for sign in (1,-1):
                for fault in ('ordinary','encoder_reverse','phase_exchange'):
                    s=c.motor('P',n,fault,sign,5)
                    _,p,kt,spread=c.derive(s)
                    self.assertEqual(p,-n if fault=='phase_exchange' else n)
                    self.assertAlmostEqual(kt,.02,places=4)
                    self.assertLess(spread,.01)

    def test_map_all_permutations(self):
        cases=list(c.current_map())
        self.assertEqual(len(cases),144)
        self.assertEqual({(x['mapping'],x['polarity']) for x in cases if x['pass_map']},{('UVW','+++')})
