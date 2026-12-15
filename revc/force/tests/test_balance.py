import math
import unittest

import numpy as np

from revc.held import Mismatch
from .. import GF
from ..finger import LOOP, run, schedule, balance
from ..touch import JOBS, OBS, PI, measure, start


class BalanceTests(unittest.TestCase):
    def test_voltage_damping(self):
        # Nearly fixed speed. Back EMF acts through the total resistance.
        speed=.02
        w=dict(x0=-.001, v0=speed, magnet=0., shape_deg=0., third_deg=0.,
               sigma_deg=0., bits=20., viscous=0., load_mass=1.e5)
        for ratio in (.6,1.,1.5):
            a=run(schedule(.02), w, dict(voltage=ratio,drive=2))
            found=-np.mean(a.q[-125:])*LOOP["factor"]/speed
            expected=LOOP["factor"]**2/(1.5*.79*ratio)
            self.assertTrue(math.isclose(found, expected, rel_tol=.002))
            self.assertLess(max(abs(balance(a))),1.e-10)
        with self.assertRaises(Mismatch):
            run(schedule(.01),w,dict(voltage=.1))

    def test_estimator_must_stop(self):
        # The original estimator kept reporting motion after a 10 percent
        # torque mismatch even though position stopped changing.
        u=start()
        w=JOBS["changed"]|dict(theta=.01)
        old=run(u,w,OBS|dict(damper=2))
        new=run(u,w,OBS)
        self.assertGreater(abs(np.mean(old.velocity[-400:])), .003)
        self.assertLess(abs(np.mean(new.velocity[-400:])), .00010)
        self.assertGreater(measure(old)["level_gf"], 2.)
        self.assertLess(measure(new)["level_gf"], .1)
        self.assertLess(measure(new)["step_error_gf"], .1)

    def test_damping_does_not_fix_a_bad_gauge(self):
        u=start()
        nominal=run(u,JOBS["light"],OBS)
        bad=run(u,JOBS["light"]|dict(zero=GF),OBS)
        self.assertAlmostEqual(np.mean(bad.estimated[-900:]),.1,delta=.1*GF)
        self.assertAlmostEqual(np.mean(bad.actual[-900:]-nominal.actual[-900:]),
                               -GF,delta=.1*GF)
        self.assertGreater(measure(bad)["estimate_gf"],.9)
        self.assertLess(measure(bad)["step_error_gf"],.15)

    def test_fast_correction_can_damage_a_grasp(self):
        w=JOBS["light"]|dict(theta=math.radians(.12))
        u=start()
        a=run(u,w,PI|dict(cog=1.))
        b=run(u,w,OBS)
        self.assertGreater(max(a.actual),1.)
        self.assertLess(max(b.actual),.115)
        self.assertEqual(a.digital[-1],0.)

    def test_mean_can_hide_ripple(self):
        a=measure(run(start(),JOBS["hard"],OBS))
        self.assertLess(a["level_gf"],.25)
        self.assertLess(a["step_error_gf"],.25)
        self.assertGreater(a["peak_error_gf"],1.)
        self.assertTrue(math.isinf(a["settle_ms"]))

    def test_holds_require_all_samples(self):
        u=start()
        a=run(u, JOBS["light"], OBS)
        a.actual[:]=a.request
        a.peak[:]=a.request
        ok=measure(a)
        self.assertTrue(ok["level_gf"]<1.e-10)
        self.assertAlmostEqual(ok["rise_gf"],1.)
        self.assertEqual(ok["settle_ms"],0.)
        a.actual[-1]+=2*GF
        bad=measure(a)
        self.assertTrue(math.isinf(bad["settle_ms"]))
        self.assertAlmostEqual(bad["peak_error_gf"],2.)
