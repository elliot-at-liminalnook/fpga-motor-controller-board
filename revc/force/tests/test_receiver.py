"""Test current polarity, physical input calibration and switched reception."""
import math
import unittest
import numpy as np

from revc.held import Mismatch
from ..finger import run,schedule,FS
from ..clocked import rtl
from ..clock_steps import EDGES
from ..clock_calibrate import devices
from ..clock_phase import locked
from ..receiver import STANDARD,QUIET,AMP,SIM,REAL,controller,bench


class TestReceiver(unittest.TestCase):
    def test_nominal_amperes_and_preserved_limit(self):
        self.assertAlmostEqual(REAL/SIM,1.10)
        self.assertAlmostEqual(REAL*32768./8.,22.)
        for p in (STANDARD,QUIET):
            self.assertEqual(p.gain*p.ohm,.15)
        w=STANDARD.response(noise=0.)
        correct=bench(0,True,w,1.4,.831)
        wrong=bench(0,True,w,1.4,.831,cal=False)
        self.assertLess(abs(correct["error_mA"]),2.)
        self.assertAlmostEqual(wrong["error_mA"],140.,delta=2.)
        with self.assertRaises(Mismatch):run(schedule(.01),w,controller(True))
        with self.assertRaises(Mismatch):run(schedule(.01),w|EDGES,controller(True)|dict(span=8.8))

    def test_noise_density_and_derivative_cancellation(self):
        self.assertAlmostEqual(QUIET.std()/STANDARD.std(),.2*62./39.)
        # After exact pole cancellation the step response should match
        # the single-lag state model followed by the same quantization.
        x=schedule(.035,current=.31*np.sin(2*math.pi*93.*np.arange(700)/FS))
        g=AMP*.001
        w=EDGES|dict(lag_us=g,dither=0.,adc_gain=10./11.,witness_gain=10./11.)
        c=controller(True)|dict(drive=2.)
        source=run(x,w,c)
        alt=STANDARD.response(inductance=1.6,other=.73,noise=0.,hold=0)
        alt.update(spare_tau_ns=AMP)
        test=run(x,EDGES|alt,c)
        for k in ("pu","pv","pw","q_adc","d_adc","actual"):
            np.testing.assert_array_equal(source[k],test[k])
        self.assertFalse(np.any(test.over_range))

    def test_input_can_be_stale_away_from_the_pulse_centre(self):
        x=schedule(.012,current=.12)
        w=EDGES|QUIET.response(noise=0.)
        c=controller(True)
        self.assertFalse(run(x,w,c).frozen_inputs.any())
        late=w|dict(sample_phase=.56)
        self.assertGreater(np.mean(run(x,late,c).frozen_inputs),3.)
        self.assertFalse(run(x,late|dict(main_hold=0),c).frozen_inputs.any())

    def test_shared_error_changes_polarity_only_without_centring(self):
        i,t,angle,w=next((i,t,a,w) for i,t,a,w in devices()
                if np.sin(a)*w["common_A"]<-.003)
        self.assertGreaterEqual(i,0)
        with rtl():
            for rounding in (0,1):
                r=locked(.0013,angle,t,.916667,dict(nearest=rounding),w)
                self.assertLess(r["motor_error_mA"],-1.3)
                s=locked(.0013,angle,t,.916667,dict(nearest=rounding,clarke_center=1),w)
                self.assertLess(abs(s["motor_error_mA"]),.5)

    def test_offset_removal_does_not_hide_a_raw_trip(self):
        u=schedule(.01,current=.1)
        w=EDGES|QUIET.response(noise=0.,extra=.070)
        with rtl():
            y=run(u,w,controller(False))
        self.assertEqual(y.current_fault[0],0)
        self.assertTrue(np.all(y.current_fault[1:]==8))
        self.assertTrue(np.all(y.digital[1:]))
        self.assertFalse(y.pu[1:].any() or y.pv[1:].any() or y.pw[1:].any())
