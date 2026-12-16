"""Evaluate voltage delivery, stroke and recovery separately from controller fit."""
import unittest
import numpy as np
from ...held import Mismatch
from ..coil_driver import PULSE,FIRM,FEATHER,STRONG,LSB,stage
from ..pressure_lap import replay
from ..finger import run,balance,INPUT
from ..ease import decay,check


class Installed(unittest.TestCase):
    def test_voltage(self):
        t,h,r,y,law=stage(3,FIRM)
        u,w,c,z,m=r
        code=y.aux_volts/LSB
        self.assertLess(max(abs(code-np.rint(code))),1.e-9)
        self.assertLessEqual(max(abs(code)),536.)
        self.assertEqual(code[m["start"]],0.)
        self.assertAlmostEqual(c["fine_bound"]/LSB,536.)
        self.assertAlmostEqual(u[-1,list(INPUT).index("voice_fault")],.0026)
        self.assertLess(max(abs(balance(y))),1.e-9)
        for patch in (dict(voice_period=0.),dict(voice_inl=.2)):
            with self.assertRaises(Mismatch):run(u[:8],w|patch,c,z)

    def test_pulse_arrives_after_contact(self):
        t,h,r,y,law=stage(1,FEATHER,PULSE)
        u,w,c,z,m=r
        j=m["start"]
        self.assertEqual(np.count_nonzero(u[:,list(INPUT).index("voice_fault")]),1)
        q=u.copy()
        q[:,list(INPUT).index("voice_fault")]=0.
        base=run(q[:j+100],w,c,z)
        np.testing.assert_array_equal(y.actual[:j],base.actual[:j])
        self.assertGreater(max(y.aux_current[j:j+2]),.02)
        self.assertGreater(max(abs(y.actual[j:j+100]-base.actual[j:j+100])),.001)

    def test_transitions(self):
        y,leg,parts=replay(2,FIRM,adapt=decay())
        moves,plan=leg
        for a in moves:
            j,n=a["at"],a["count"]
            self.assertTrue(np.all(y.fine_ok[j:j+2*n]))
            self.assertFalse(y.fine_ok[j-1] or y.fine_ok[j+2*n])
            self.assertTrue(np.all(y.fine_base[j:j+2*n]==y.request[j-1]))
            self.assertEqual(y.aux_volts[j],0.)
        self.assertLessEqual(max(y.peak[-1000:]),0.)
        self.assertFalse(max(y.digital))
        self.assertGreater(max(abs(y.aux_x)),.00015)
        self.assertLess(max(abs(balance(y))),1.e-9)

    def test_return_trades_speed_for_accuracy(self):
        a=check(1,STRONG,"main",2)
        b=check(1,STRONG,"main",4)
        self.assertEqual(a["duration_ms"],b["duration_ms"])
        self.assertGreater(b["velocity_mm_s"],a["velocity_mm_s"])
        self.assertTrue(b["touch"] and b["clear"] and b["ok"])


if __name__=="__main__":
    unittest.main()
