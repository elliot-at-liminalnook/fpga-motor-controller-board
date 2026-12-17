from dataclasses import replace
import unittest
import numpy as np
from revd import reaction as r


class Wrist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ps=r.V.inputs(3,r.R.STAGED,r.SEED)

    def test_carried_force(self):
        c=replace(r.F.Policy(),carried=.18,noise=0.)
        y=r.F.grip(self.ps,3,r.SEED,c)
        ind=np.arange(20,len(y),20)
        # Each sensor update observes the previous object impulse.
        np.testing.assert_allclose(y.raw_reaction[ind],
            y.shear[ind-1]+.18*(9.80665+y.lift_accel[ind]),atol=1e-10)
        self.assertAlmostEqual(y.raw_reaction[0],.18*9.80665)

    def test_jolt_is_physical(self):
        c=r.policy(3,'correct',r.BUMP)
        y=r.F.grip(self.ps,3,r.SEED,c)
        self.assertAlmostEqual(y.arm.max(),.02025,places=8)
        self.assertAlmostEqual(-y.lift_accel.min(),4*np.pi**2*r.BUMP/.105**2,delta=.0001)
        self.assertLess(y.balance.max(),1.e-7)
        self.assertAlmostEqual(y.arm[-1],.020)

    def test_estimate(self):
        # An ideal acceleration reading cancels the carrier term, not
        # the real change of supported object load.
        c=replace(r.F.Policy(),carried=.18,noise=0.,jolt=r.BUMP,compensate=1,
          estimated_mass=.18,accelerometer_noise=0.,accel_latency=0)
        p=r.F.grip(self.ps,3,r.SEED,c)
        q=r.F.grip(self.ps,3,r.SEED,replace(c,carried=0.,compensate=0))
        np.testing.assert_array_equal(p.reading,q.reading)
        np.testing.assert_array_equal(p.speed,q.speed)
        self.assertFalse(np.array_equal(p.raw_reaction,q.raw_reaction))
