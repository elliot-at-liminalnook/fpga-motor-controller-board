import unittest
import numpy as np
from revc import edge_map as edges,gate_choices as gc,gate_result as review
from revc.held import Mismatch


class SwitchMap(unittest.TestCase):
    def test_profile_disjoint_and_symmetric(self):
        work=list(edges.workload())
        self.assertEqual(len(work),516)
        self.assertEqual(len(set(work)),516)
        for m,i in work:
            self.assertIn((m,-i),work)
            m.task(i).check()
        with self.assertRaises(Mismatch):edges.symmetric((1.,2.,3.))
        with self.assertRaises(Mismatch):edges.symmetric((0.,2.,2.))

    def test_edge_integral(self):
        task=edges.modes()[0].task(12.)
        # Both directions. A finite ramp is equivalent to a step
        # at its midpoint. Add a triangular overvoltage on the plateau.
        for a,b in ((0.,48.),(48.,0.)):
            z=dict(t=np.array([0.,task.before,task.before+10.,task.before+12.,
                         task.before+14.,task.end-8.,task.end])*1e-9,
                   pole=np.array([a,a,b,b+6.,b,b,b]))
            delay,area,end=edges.energy_delay(task,z,a,b)
            self.assertAlmostEqual(area,(a-b)*5.+12.)
            self.assertAlmostEqual(delay,5.+12./(a-b))
            self.assertEqual(end,0.)

    def test_missing_data(self):
        self.assertRaises(Mismatch,review.accept,[],[],[])
        row=dict(warning_count=0,span_last_A=.10,span_last_V=.02,
                 input_check_nJ=0.,residual_storage_nJ=-.02)
        self.assertEqual(gc.quality(row),'')
        self.assertEqual(gc.quality(dict(row,span_last_V=.16,residual_storage_nJ=-2.)),'tail storage')
        self.assertEqual(gc.quality(dict(row,warning_count=1,input_check_nJ=-12.)),'warning energy')
