"""Checks of the two-ratio lever and its bounded gain calibration."""
from dataclasses import replace
import unittest
import numpy as np

from ..armature import evaluate
from ..linkage import FEATHER,FIRM,STRONG,BALANCED,command,LISTED,trial,examine
from ..voice import fixture,locked
from ..finger import run,schedule,balance
from ...held import Mismatch


class Linkage(unittest.TestCase):
    def test_frequency_disagreement(self):
        w,c=fixture(BALANCED)
        r=(None,w,c,None,dict(seed=1,i=0))
        self.assertAlmostEqual(np.sqrt(w["voice_k"]/w["voice_kg"])/2./np.pi,219.53,delta=.2)
        LISTED.apply(r,FIRM)
        self.assertAlmostEqual(np.sqrt(w["voice_k"]/w["voice_kg"])/2./np.pi,200.,places=10)

    def test_static(self):
        for guide in (0.,.002):
            a=evaluate(guide,-.35)
            self.assertLess(a["force_diff_nN"],30.)
            self.assertLess(a["stroke_diff_nm"],.01)
            self.assertLess(a["error_nJ"],.05)

    def test_shape_and_slip_validation(self):
        w,c=fixture(BALANCED)
        for delta in (dict(voice_cubic=1.),dict(voice_fade=-1.,voice_span=.001),
                      dict(voice_slip=.01),dict(voice_stick=1.),dict(voice_shift=.5)):
            with self.assertRaises(Mismatch):run(schedule(.002),w|delta,c)
        for delta in (dict(fine_wait=33),dict(fine_wait=-1.),dict(fine_learn=110.),
                      dict(fine_learn=200.,fine_span=.001)):
            with self.assertRaises(Mismatch):run(schedule(.002),w,c|delta)
        with self.assertRaises(Mismatch):locked(w|dict(voice_slip=.001),30.)
        with self.assertRaises(Mismatch):command(replace(FIRM,grip=8.))

    def test_only_past_measurements(self):
        task=replace(FIRM,count=8)
        t,h,r,y,law=trial(3,task)
        x,w,c,z,m=r
        cut=m["start"]+800
        q=x.copy()
        q[cut:,0]=task.baseline
        other=run(q,w,c,z)
        for field in ("fine_scale","aux_current","aux_volts","actual","x"):
            np.testing.assert_array_equal(y[field][:cut],other[field][:cut])
        self.assertGreater(max(abs(y.aux_volts-other.aux_volts)),.04)
        history=y.fine_scale[m["start"]:]
        self.assertGreater(np.ptp(history),.01*history[0])
        self.assertGreaterEqual(min(history),.69*history[0])
        self.assertLessEqual(max(history),1.56*history[0])
        self.assertLessEqual(max(abs(y.aux_volts)),c["fine_bound"])
        self.assertLess(max(abs(balance(y))),1.e-9)

    def test_keep_counterexamples(self):
        # Improving RMS may cost a peak. Preserve the held-out failure.
        missed=examine(13,FEATHER)
        self.assertGreater(missed["extreme_gf"],.50)
        self.assertLess(missed["rms_gf"],.08)
        self.assertFalse(missed["trigger"])
        b=examine(3,STRONG)
        self.assertGreater(b["rotor_mm"],10.)
        self.assertGreater(b["limited_pct"],.1)
        self.assertFalse(b["held"])
        self.assertLess(b["travel_pct"],100.)


if __name__=="__main__":
    unittest.main()
