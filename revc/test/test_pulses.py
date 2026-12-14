import math
import unittest
from dataclasses import replace
from revc.held import Mismatch
from revc.pulses import trials,Case,a,SPEC


class SpeedWindow(unittest.TestCase):
    def test_known_motion(self):
        pitch=math.tau/4096
        # Four exact mechanical pitches per filtered line. A 30% spacing
        # error can produce one long or short interval. Quantization gives
        # at most 1/4 clock error in the measured four-edge mean.
        for limit,amax in [(6800,7200*8),(15360,1000*8)]:
            T=(limit/4.+.25)/36e6
            self.assertLess(.5*pitch+1.125*amax*T*T,.7*pitch)
            self.assertGreater(2*pitch-6*amax*T*T,1.3*pitch)
            self.assertGreater(pitch/T-4*amax*T,0.)
            self.assertLess(2*(limit/4.+.25)+3.,8191.)
        # The slower window cannot cover the same imposed acceleration.
        T=15360/4./36e6
        self.assertLess(2*pitch-6*7200*8*T*T,1.3*pitch)

    def test_inputs(self):
        cases=list(trials())
        self.assertEqual(len(set(c.name for c in cases)),len(cases))
        for c in cases:
            self.assertTrue(c.line(SPEC))
        for values in [dict(limit=16000),dict(edge=1800),dict(shift=-200),dict(phase=.5)]:
            with self.assertRaises(Mismatch):replace(Case(a.Test('H')),**values).line(SPEC)
