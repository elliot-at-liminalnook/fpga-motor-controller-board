"""Independent spectral checks for the virtual weighing procedure."""
from dataclasses import replace
import unittest
import numpy as np

from ..shake import FS,G,CHOICE,VALIDATE,probe,infer


class MovingMass(unittest.TestCase):
    def test_known_mass_and_dc_shift(self):
        c=CHOICE
        t,p=c.drive()
        a=12.*p
        b=.0072*a
        ready=np.ones(len(t),bool)
        r=infer(c,b,a+.02*G,ready)
        self.assertTrue(r["accepted"])
        self.assertAlmostEqual(r["fit_g"],7.2)
        self.assertAlmostEqual(r["change"],0.)
        self.assertFalse(infer(c,b,-a,ready)["accepted"])
        self.assertFalse(infer(c,b,np.roll(a,10),ready)["accepted"])
        self.assertFalse(infer(c,b+.003,a,ready)["accepted"])
        self.assertFalse(infer(c,b,a*.08,ready)["accepted"])
        ready[c.part.start]=False
        self.assertFalse(infer(c,b,a,ready)["accepted"])

    def test_silent_touch_and_offset_do_not_prove_clearance(self):
        for s in (CHOICE,replace(CHOICE,extra=20.),replace(CHOICE,gap_mm=0.)):
            value,y=probe(1,s,VALIDATE)
            self.assertTrue(value["accepted"])
            self.assertEqual(value["touch"],s.gap_mm==0.)
            self.assertLess(abs(value["error_pct"]),3.)
            self.assertLess(value["balance_nJ"],.01)
        for s in (replace(CHOICE,gain=-1.),replace(CHOICE,delay_us=500.),
                  replace(CHOICE,omit=True),replace(CHOICE,rms_g=.025)):
            self.assertFalse(probe(1,s,VALIDATE)[0]["accepted"])
