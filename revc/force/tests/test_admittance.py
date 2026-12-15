import unittest

import numpy as np

from revc.held import Mismatch
from ..admittance import (ANCHOR, OBS, HIGH, SOFT, SPRING, endpoint, forced, margin,
                          crossings, refine, mode, trial, load, control)
from ..finger import run, schedule
from ..routing import ROUTES, summary
from ..switched import outcome
from ..unseen import stimulus, spectrum


class AdmittanceTest(unittest.TestCase):
    def test_forced_frequency_response(self):
        # Below 1.3 kHz, allow 1% for quantization, modulation and the
        # omitted time images in the harmonic approximation. A spurious
        # magnetic correction must break this check at low frequency.
        data=forced()
        healthy=[r["relative_error"] for r in data if not r["wrong_magnet"]]
        corrupted=[r["relative_error"] for r in data if r["wrong_magnet"]]
        self.assertEqual(len(healthy),48)
        self.assertLess(max(healthy),.01)
        self.assertGreater(max(corrupted),.25)

    def test_map_and_clock_discretizations_agree_at_the_boundary(self):
        rows=[r for r in crossings() if r["critical_N_m"]]
        self.assertEqual(len(rows),12)
        self.assertLess(max(abs(r["growth_per_s"]) for r in rows),.25)
        self.assertLess(max(abs(r["offset_hz"]) for r in rows),.1)

    def test_placement_is_affine_in_impedance_and_changes_stability(self):
        w=trial(29,True)|SOFT
        hz=np.geomspace(.1,4e3,411)
        def sample(r):
            return 1./endpoint(hz,w|dict(tip_mass=w["load_mass"]*r),ANCHOR)[0]
        np.testing.assert_allclose(sample(.27),.27*sample(1.)+.73*sample(0.),
                                   rtol=2.e-12,atol=2.e-12)
        self.assertLess(min(sample(0.).real),0.)
        self.assertGreater(min(sample(.27).real),.5)
        self.assertGreater(mode(w,ANCHOR,4000.)[0],1.)
        self.assertLess(mode(w,ANCHOR,1000.)[0],-10.)
        self.assertLess(mode(w,ANCHOR,28000.)[0],-20.)
        w["tip_mass"]=.27*w["load_mass"]
        self.assertLess(mode(w,ANCHOR,4000.)[0],-10.)
        self.assertFalse(refine(hz,w,ANCHOR))

    def test_continuous_spring_minimum(self):
        grid=np.linspace(10.,1200.,500)
        y=endpoint(grid,trial(5,True)|SPRING,HIGH)[0]
        sep,k,f=margin(grid,y)
        actual=abs(1.+k*y[grid==f]/(2j*np.pi*f)).item()
        self.assertAlmostEqual(actual,sep,places=12)
        brute=min(min(abs(1.+v*y/(2j*np.pi*grid))) for v in np.linspace(50.,30000.,401))
        self.assertGreaterEqual(brute,sep-1.e-12)
        self.assertLess(brute-sep,.01)

    def test_the_mean_can_lie(self):
        w=trial(5,True)|ROUTES["small"]|dict(switched=1.,sample_phase=0.,pole_nf=.8,refine=2.)
        y=run(stimulus("gentle"),w,HIGH,spectrum(5,True))
        self.assertLess(summary(y)["step_error_gf"],.25)
        self.assertLess(abs(outcome(y)["tail_mean_N"]-.12),.001)
        self.assertGreater(outcome(y)["no_contact_fraction"],.65)
        self.assertGreater(max(y.peak),.68)
        self.assertEqual(max(y.digital),0.)

    def test_linear_approximation_rejects_unsupported_settings(self):
        with self.assertRaises(Mismatch):
            load(ROUTES["small"])
        with self.assertRaises(Mismatch):
            control(dict(command=1,damper=3))
        with self.assertRaises(Mismatch):
            run(schedule(.02),{},ANCHOR|dict(anchor=0.))
