import math
import unittest

import numpy as np

from revc.held import Mismatch
from ..finger import FS, DT, run, schedule, balance
from ..stability import (fir, weights, poles, candidates, mode,
                         schedule as transitions)
from ..switched import spot, outcome
from ..unseen import trial


class StabilityTests(unittest.TestCase):
    def test_filter_delay(self):
        impulse=fir()
        self.assertEqual(len(impulse),380)
        np.testing.assert_array_equal(impulse,impulse[::-1])
        self.assertEqual(impulse.sum(),1.)
        self.assertEqual(impulse@np.arange(380),189.5)
        # The three components are 189.5 modulator samples, 20 us
        # delivery and the age of the most recent completed reading.
        enc,pad=weights(10000.,100.,20.)
        self.assertEqual(len(enc),50)
        np.testing.assert_allclose(enc@np.arange(enc.shape[1]),[2.,3.]*25,atol=1.e-10)
        delay=pad@np.arange(pad.shape[1])*DT
        self.assertGreaterEqual(min(delay),189.5/921600.+.000020-1.e-10)
        self.assertLess(max(delay),189.5/921600.+.000020+1/7200.)
        with self.assertRaises(Mismatch):
            weights(12345.,100.,20.)

    def test_resolve_lifted_alias(self):
        # Two states rotating at exactly 360 Hz. A 400 Hz recorder alone
        # would suggest 40 Hz. Growth of the amplitude is known separately.
        for rate in (360.,123.,617.):
            a=math.tau*rate/FS
            c,s=math.cos(a), math.sin(a)
            one=np.array([[c,-s],[s,c]])*math.exp(27./FS)
            g,f=poles([one]*50)[0]
            self.assertAlmostEqual(g,27.,places=8)
            self.assertAlmostEqual(f,rate,places=8)

    def test_origin_of_period(self):
        w=trial(61,False)
        law=candidates(False)["search"]
        base=transitions(w,law,1./w["pad"])
        normal=poles(base)[0]
        shifted=poles(np.roll(base,7,axis=0))[0]
        np.testing.assert_allclose(normal,shifted,atol=1.e-7,rtol=1.e-9)
        self.assertGreater(normal[0],70.)
        self.assertTrue(360.<normal[1]<390.)
        self.assertLess(mode(w,candidates(False)["reduced"],1./w["pad"])[0],-20.)

    def test_no_load_switches(self):
        # At identical 50% duty the winding sees no line voltage. The
        # three output capacitors each dissipate C V^2 per full cycle.
        for n in (.5,1.,2.):
            a=run(schedule(.01),dict(switched=1.,sample_phase=0.,pole_nf=n,
                                      dither=0.,magnet=0.,dead=0.))
            expected=3*n*1.e-9*12**2*600
            self.assertAlmostEqual(a.charge_J[-1],expected,places=12)
            self.assertAlmostEqual(a.source[-1],expected,places=12)
            self.assertEqual(max(a.max_amp),0.)
            self.assertLess(max(abs(balance(a))),1.e-12)
        with self.assertRaises(Mismatch):
            run(schedule(.005),dict(switched=1.,dead=9.e-6))
        with self.assertRaises(Mismatch):
            run(schedule(.005),dict(sample_phase=.125))

    def test_dangerous_search_result(self):
        result=outcome(spot(False,"pinch",phase=.5))
        self.assertGreater(result["no_contact_fraction"],.19)
        self.assertGreater(result["tail_sd_gf"],170.)
        self.assertEqual(result["stopped"],0)
        self.assertTrue(350.<=result["signal_Hz"]<=370.)
        self.assertLess(result["energy_error_uJ"],2.)
        coarse=outcome(spot(False,"pinch",phase=.5,refine=1))
        self.assertGreater(coarse["energy_error_uJ"],2.)
        safe=outcome(spot(False,"pinch",label="reduced"))
        self.assertEqual(safe["no_contact_fraction"],0.)
        self.assertLess(safe["tail_sd_gf"],2.)

    def test_move_the_adc(self):
        bad=outcome(spot(True,"gentle",phase=.5))
        moved=outcome(spot(True,"gentle",phase=0.))
        self.assertGreater(bad["pulse_fraction"],.99)
        self.assertGreater(bad["tail_sd_gf"],4.)
        self.assertEqual(moved["pulse_fraction"],0.)
        self.assertLess(moved["tail_sd_gf"],.55)
        self.assertGreater(moved["nearest_edge_ns"],4000.)
