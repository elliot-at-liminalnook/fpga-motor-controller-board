"""Challenge the delivered sensor history, independently of the floor model."""
import unittest
from dataclasses import replace
import numpy as np

from ..side_budget import component,slope,TAPS,PRECISE
from ..handoff import Notice,RAW,MIXED,FILTER,record


class TwoTimeScales(unittest.TestCase):
    def test_linear_voltage(self):
        r=np.random.default_rng(3294)
        x=r.normal(size=(7,7))*.001
        transfer=r.normal(size=(2,7))*4000.
        J=slope(x,lambda v:v@transfer.T)
        np.testing.assert_allclose(J,np.tile(transfer,(7,1,1)),rtol=1.e-7)
        for mode in TAPS,PRECISE:
            std,rho=component(J,mode)
            full,_=component(J,mode,2.)
            self.assertTrue(np.all((rho>0.) & (rho<.5)))
            np.testing.assert_allclose(std**2*(1.+rho)/2.,full**2)

    def test_same_converter_uses_same_filter_at_every_tap(self):
        for dt in (1.,2.,10.,40.,100.):
            a=PRECISE.apply(np.zeros(7),np.ones(7),dt)
            b=TAPS.apply(np.zeros(7),np.ones(7),dt)
            np.testing.assert_array_equal(a,np.full(7,b[-1]))
            self.assertGreater(min(b[:6]),4.*b[-1])

    def test_release_gate(self):
        q=Notice(True,False,False,.04,.014)
        self.assertTrue(q.accept())
        for x in [dict(residual=.021),dict(weight=.03),dict(failed=True),
                  dict(inferred=False),dict(pressure_trip=True)]:
            self.assertFalse(replace(q,**x).accept())

    def test_failed_confirmation_preserves_grip(self):
        s=RAW.scene(0)
        a=record(s,RAW)
        self.assertTrue(a["lifted"] and a["supported"])
        self.assertEqual(a["allowed"],0)
        self.assertGreater(a["final_touch_N"],3.5)
        self.assertEqual(a["hold_ms"],100.)
        s=MIXED.scene(0)
        b=record(s,MIXED)
        self.assertTrue(b["allowed"] and b["completed"] and b["clear"])
        self.assertFalse(b["late_lift"] or b["unsupported"])
        self.assertLess(abs(b["actual_gf"]),3.)

    def test_unavailable_support(self):
        s=FILTER.scene(0)
        for e,t in [(1500.,""),(0.,"cut"),(0.,"seized")]:
            r=record(s,FILTER,e,t)
            self.assertTrue(r["lifted"] and r["denied_holds"])
            if t:self.assertTrue(r["reported"])
            self.assertFalse(r["allowed"] or r["clear"])
            if e:self.assertFalse(r["supported"])
