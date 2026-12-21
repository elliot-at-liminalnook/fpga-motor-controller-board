"""Ensure staging cannot expand a grant or wait for an average to hide danger."""
from dataclasses import replace
import unittest
import numpy as np

from ..controller import staged as test,identify
from ..lab import precheck as g


class Staged(unittest.TestCase):
    def test_allowance(self):
        for key,stage in g.MODELS:
            h,_=g.lab.external(key,stage,True)
            for portion in (.65,.9):
                w,q=test.allocate(h,portion)
                self.assertLessEqual(w.energy+q.extra_energy,h.approved.energy_J)
                self.assertLessEqual(w.duration+q.extra_time,h.approved.duration_s)
                self.assertLessEqual(w.peak,portion*h.approved.current_ceiling)
                self.assertGreater(min(np.diff(q.widths)),0.)
                self.assertEqual(tuple(q.widths[-3:]),tuple(w.lengths))
                self.assertGreater(q.extra_energy,0.)
                self.assertGreater(q.extra_time,0.)
            for k in ('duration_s','energy_J'):
                bad=replace(h,approved=replace(h.approved,**{k:1.e-11}))
                with self.assertRaises(identify.Refusal):test.allocate(bad,.65)

    def test_early_and_late(self):
        h,_=g.lab.external('D63','S',True)
        w,_=test.allocate(h,.65)
        neutral=g.pc.EXCITE-g.pc.EXCITE.mean(axis=1,keepdims=True)
        observations=np.repeat(neutral[:,None,:],32,axis=1)
        width=w.lengths[0]
        def rejects(v):
            return test.review(h,width,v,.05)
        self.assertFalse(rejects(observations))
        for late in (False,True):
            bad=observations.copy()
            bad[:,4 if late else 0:32 if late else 4]*=5
            self.assertTrue(rejects(bad))
        self.assertTrue(rejects(observations*0))
        with self.assertRaises(identify.Refusal):rejects(observations[:,1:])
        with self.assertRaises(identify.Refusal):test.review(h,1.e-9,observations,.05)
        with self.assertRaises(identify.Refusal):test.review(h,1.e-3,observations,.05)
