"""A motion comparison cannot change the available friction."""
import unittest
import numpy as np

from ..take_weight import OLD,FILTER,equip,plan,result,travel
from ..take_roll import GLIDE,SHORT,SWIFT,EASY
from ..take_trade import capacity


class AcquireWeight(unittest.TestCase):
    def test_pressure_capacity(self):
        r=capacity(0.,0.,.5,4.,.36*9.80665)
        self.assertAlmostEqual(r["static_N"],.469606)
        self.assertAlmostEqual(r["slipped_N"],-.130394)
        self.assertGreater(r["one_slip_N"],0.)
        x=np.deg2rad(-1.5)
        b=capacity(x,x,.5,4.,.36*9.80665)
        self.assertLess(b["one_slip_N"],0.)
        self.assertGreater(b["remaining_N"],0.)

    def test_continuous_join(self):
        for law in (GLIDE,SHORT,SWIFT,EASY):
            a=law.stroke/(.5*law.first*(law.first-.020)+.020**2/6.)
            t=np.array([0.,law.first,law.first+law.rest])
            step=1.e-6
            z=travel(t,law)
            np.testing.assert_allclose(z,[0.,law.stroke,.02],atol=1.e-12)
            p=travel(t+step,law)
            q=travel(t-step,law)
            np.testing.assert_allclose((p-q)/(2.*step),[0.,a*(law.first-.01),0.],atol=1.e-8)
            np.testing.assert_allclose((p-2.*z+q)/step**2,[0.,a,0.],atol=4.e-4)

    def test_weigh_the_compliance_before_lifting(self):
        s,k,g=equip(4,2000.)
        self.assertLess(abs(k/4400.-1.),.06)
        old=result(s,g,k,OLD,FILTER)
        new=result(s,g,k,plan(k,FILTER.meter.sigma),FILTER)
        self.assertLess(old["clearance_mm"],10.)
        self.assertGreater(old["slip_um"],9000.)
        self.assertGreater(new["clearance_mm"],19.)
        self.assertLess(new["slip_um"],1.)
        self.assertLess(new["extra_ms"],70.)
        self.assertEqual(new["carried"],1)

    def test_mechanical_sag_can_fail_with_no_slip(self):
        s,k,g=equip(4,470.)
        r=result(s,g,k,plan(k,FILTER.meter.sigma),FILTER)
        self.assertLess(r["slip_um"],1.)
        self.assertGreater(r["sag_mm"],3.)
        self.assertFalse(r["carried"] or r["down"])
        self.assertIsNone(plan(None,FILTER.meter.sigma))
        r=result(s,g,k,None,FILTER)
        self.assertTrue(r["declined"] and r["down"])
