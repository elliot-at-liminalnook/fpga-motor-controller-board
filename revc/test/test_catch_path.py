from dataclasses import replace
import math
import unittest

from revc import catch_path as c
from revc.held import Mismatch


class FlexibleCatch(unittest.TestCase):
    def test_stiff_no_gap_limit(self):
        # With a rigid path the earlier first-moment expression is recovered.
        link = c.Link(100,10,1.e15,0.,3.)
        q = c.bound(link,.005,4.)
        self.assertEqual(q['speed_factor'],1.)
        exact = link.ramp.reach(.18,4.,.005)
        self.assertAlmostEqual(q['travel_deg'],math.degrees(exact),delta=2.e-6)

    def test_unloaded_hand_calculation(self):
        # With zero gravity and zero initial energy, this bound still admits
        # the gap and half the full-brake elastic deflection.
        link = c.Link(100,10,4000.,.15,3.)
        r = c.bound(link,0.,0.)
        self.assertAlmostEqual(r['travel_deg'],.15+math.degrees(56.7/8000.))
        self.assertEqual(r['speed_test_rpm'],0.)
        self.assertEqual(r['work_J'],0.)

    def test_energy_and_speed(self):
        link = c.Link()
        a = c.bound(link,.4)
        J = link.part['J_micro']*1.e-6
        # Maximize residual energy over the output displacement and strain.
        d = math.radians(a['free_deg']+a['ramp_flex_deg']+link.gap)
        z = c.T/link.K
        kinetic = .4+c.T*(d+z)-.5*link.K*z*z
        for t in (.0,.01,.1,.4,.7):
            for strain in (0.,.003,.01,.03):
                e = .4+c.T*t-.5*link.K*strain**2-a['sliding_Nm']*max(0.,t-strain-d)
                self.assertLessEqual(e,kinetic)
        self.assertAlmostEqual(a['speed_test_rpm'],60.*math.sqrt(2.*kinetic/J)/(2.*math.pi))

    def test_speed_and_torque_blocks(self):
        for r in (c.bound(c.Link(),2.),c.bound(c.Link(70,8),.1)):
            self.assertNotEqual(r['status'],'conditional')
            self.assertEqual(r['room15'],0)
            self.assertEqual(r['travel_deg'],'')
        with self.assertRaises(Mismatch):c.bound(c.Link(),-.1)
        with self.assertRaises(Mismatch):c.Link(K=0.)
        with self.assertRaises(Mismatch):c.motion(c.Link(),1.,20.,.001)

    def test_coast_at_fixed_speed(self):
        link = c.Link(80,20,4000.,0.,3.)
        e = .5*(c.J+link.ramp.reflected)*4.
        r = c.motion(link,e,0.,8.e-6,.04,load=0.)
        self.assertAlmostEqual(r['deg'],math.degrees(.08),places=8)
        self.assertAlmostEqual(r['rpm'],40.*60./math.tau)
        self.assertAlmostEqual(r['spring_Nm'],0.)
        self.assertAlmostEqual(r['work_J'],0.)

    def test_flexible_delayed_catch(self):
        quiet = c.Link(100,10,4000.,.15,11.)
        slow = c.bound(quiet,.39)
        self.assertGreater(slow['travel_deg'],22.)
        self.assertEqual(slow['speed_factor'],.7)
        for side in (-1.,0.,1.):
            r = c.motion(quiet,.39,slow['sliding_Nm'],8.e-6,side=side)
            self.assertLess(r['deg'],slow['travel_deg'])
            self.assertGreater(r['deg'],15.)
            self.assertLess(r['error_uJ'],5.)

    def test_parked_capacity_is_distinct(self):
        target,capacity = c.parked(90,10,4000.,c.lp.K)
        self.assertAlmostEqual(capacity,22.09,delta=.01)
        self.assertAlmostEqual(target,.77,delta=.001)
        self.assertFalse(c.bound(c.Link(),.39)['room15'])
