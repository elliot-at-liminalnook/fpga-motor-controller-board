"""Preserve the independently measured interface between current and force."""
import math
import unittest
import numpy as np

from revc.held import Mismatch
from .. import finger,clocked,clock_pwm,core_oracle
from ..clock_steps import EDGES,same


class TestClocked(unittest.TestCase):
    def test_no_silent_fallback(self):
        u=finger.schedule(.002,current=.13)
        old=finger.library()[0]
        with clocked.rtl():
            self.assertIsNot(finger.library()[0],old)
            for law in ({"drive":0.},{"carrier":6.},{"voltage":.75},{"initial":.001}):
                with self.assertRaises(Mismatch):finger.run(u,loop=law)
        self.assertIs(finger.library()[0],old)
        before=finger.run(u)
        with clocked.rtl():after=finger.run(u)
        self.assertTrue(np.any(after.pv!=before.pv))
        self.assertGreater(np.mean(after.q[-20:]),.1)

    def test_signed_states_and_residuals(self):
        a=core_oracle.random(41733,900)
        a[0,:3]=[0,23500,-23500]
        a[0,3]=0
        m=core_oracle.Reference()
        reference=np.array([m.step(x) for x in a])
        y=clocked.clocks(a)
        self.assertGreater(y[0,0],26000)
        np.testing.assert_array_equal(y,reference)
        # Reverse two phases in the acquisition path only.
        b=a.copy()
        b[:,1:3]=a[:,2:0:-1]
        self.assertLess(clocked.clocks(b)[0,0],-26000)
        a[1,2]=-32769
        with self.assertRaises(Mismatch):clocked.clocks(a)

    def test_blanking_and_wrong_phase(self):
        a=clock_pwm.capture()
        v=clock_pwm.validate(a)
        self.assertEqual(v["line_error"],0)
        self.assertEqual(v["blank_min"],2)
        for j,increment in ((5,1),(6,-1),(7,-1),(8,1),(3,-1),(2,-1)):
            x=a.copy()
            x[103,j]+=increment
            with self.assertRaises(Mismatch):clock_pwm.validate(x)

    def test_offset_does_not_cancel_in_the_single_phase_transform(self):
        # Choose quadrature so that the common offset on phase U
        # is aligned with torque, and remove random rounding.
        w=dict(dither=0.,common_A=8./1638.4,sigma_deg=0.,shape_deg=0.,
               third_deg=0.,commutation=math.pi/2.)
        law=dict(origin=math.pi/2.,drive=2.)
        u=finger.schedule(.0005)
        c=finger.run(u,w,law)
        with clocked.rtl():
            r=finger.run(u,w,law)
            centered=finger.run(u,w,law|dict(clarke_center=1.))
        self.assertAlmostEqual(centered.q_adc[0],0.)
        with self.assertRaises(Mismatch):finger.run(u,w,law|dict(clarke_center=1.))
        self.assertAlmostEqual(c.q_adc[0],0.)
        self.assertLess(r.q_adc[0],-.0045)
        self.assertGreater(r.q_adc[0],-.0051)
        # This common error is too small for the input-fault latch.
        self.assertFalse(r.digital.any())

    def test_switched_stays_passive_and_detects_lost_sensor(self):
        u=finger.schedule(.02,current=.022)
        with clocked.rtl():
            x=finger.run(u,EDGES,{"drive":2})
            y=finger.run(u,EDGES|dict(offset=12.),{"drive":2})
        self.assertTrue(np.all(np.isfinite(x.actual)))
        self.assertGreater(max(x.current_pp),.0001)
        self.assertFalse(x.digital.any())
        self.assertLess(max(abs(finger.balance(x))),1.e-6)
        self.assertTrue(np.all(y.digital))
        self.assertFalse(y.pu.any() or y.pv.any() or y.pw.any())

    def test_changed_pair_fails(self):
        a=dict(i=12,seed=77,load_N=4.,place="before",material="steel")
        with self.assertRaises(Mismatch):same([a]*3,[a,a,dict(a,i=14)])
