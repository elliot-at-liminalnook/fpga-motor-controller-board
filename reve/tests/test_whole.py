import unittest
import numpy as np
from ..lab import whole as q
from ..controller import spatial


class Whole(unittest.TestCase):
    def test_non_identifiability(self):
        for n in (1,6,20):
            stats=q.collision(n)
            self.assertLess(stats['max_phase_difference'],1e-11)
            self.assertLess(stats['max_encoder_difference_rad'],1e-12)
            self.assertAlmostEqual(stats['max_torque_ratio'],1./.92,5)
            self.assertGreater(stats['error_rms_pct'],5)

    def test_cycle(self):
        base=q.coast.Map(7,-1,.07,(),0.,.123,(),mode='offset')
        m=spatial.Ripple(base,(1,),(.078+0j,),0.,0.,0.)
        x=np.array([0.,np.pi,np.pi/2])
        y=base.axis(x)
        np.testing.assert_allclose(m.strength(y),[1.078,.922,1.])
        np.testing.assert_allclose(m.strength(y)*abs(m.currents(y)),1.)
        self.assertFalse(m.warning())
        self.assertTrue(q.p.replace(m,agreement=.5).warning())
        with self.assertRaises(q.identify.Refusal):m.currents(y,2)

    def test_new_wave(self):
        if not (q.wire.OUT/'bin/wire.so').exists():self.skipTest('Build wire first')
        fn=q.wire.connect()
        for fault in ('distorted','unequal'):
            sample=q.pair(fn,2250,'GBM','light',fault)
            self.assertLess(sample['actual_rms'],sample['prior_rms'])
            self.assertEqual(sample['prior_ok'],0)
