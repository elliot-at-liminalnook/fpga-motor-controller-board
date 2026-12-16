"""Checks for team/spread (hand calculations vs simulation). Light: ~20 s.

  revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.spread.test_spread

Uses TRAIN devices only, so it never touches the scored transfer population.
"""
from __future__ import annotations
import unittest
import numpy as np
from ... import jobs as J
from ..final import candidates as K
from ..calib import identify as I
from . import arms as A

TRAIN = J.POP["train"]
HOLD_TOL = .02     # Hold tolerance 0.02 N at 1 N = 2 % gain error budget (PROTOCOL.md)


def device(i):
    a = J.sample(TRAIN, i)
    q0 = A.nominal(a)
    w, r = A.draw(a, q0)
    return a, q0, q0.modify(world=w, rig=r), w, r


def gain_hand(beta, nl, F_s, F=1.0, R=I.RANGE_N):
    """Hand calculation of the one-point station gain residual at force F.

    Own bridge: raw = beta*F + bias + nl*(F/R)^2 (+ hysteresis h, + noise).
    The station fits a line through the idle zero and ONE step at F_s:
        slope_hat = beta + nl*F_s/R^2  (+- h/F_s)
    The controller reads F_hat = (raw - tare)/slope_hat. At F (secant slope):
        F_hat/F - 1 = (beta + nl*F/R^2)/(beta + nl*F_s/R^2) - 1
                    ~ nl*(F - F_s)/(beta*R^2)               (+- h/(beta*F_s))
    Numbers (1 sigma): nl 0.02 N, F_s ~4 N, R 7.649 N, F 1 N:
        0.02*3/58.5 = 0.10 %;  h/F_s = 0.00195/4 = 0.05 %.
    Against the Hold budget of 2 % that is about 1/13 at 1 sigma.
    Without the station (tare only) the error is beta - 1, sd 10 %: P(|e| < 2 %)
    ~ 0.16 for a normal spread, which is why tare-only loses Hold/Squeeze."""
    return (beta + nl * F / R**2) / (beta + nl * F_s / R**2) - 1


class Spread(unittest.TestCase):
    def test_nominal_is_frozen_primary(self):
        """Without variation the builder reproduces candidates.P_priced bit for bit."""
        for i in (0, 1):
            a = J.sample(TRAIN, i)
            p1 = A.finish(A.nominal(a), {})
            p2 = K.P_priced(a, "bench")[0]
            self.assertTrue(np.array_equal(p1.parameters(), p2.parameters()))

    def test_variation_reaches_plant_not_law(self):
        a, q0, q, w, r = device(2)
        p = A.finish(q, {})
        self.assertNotEqual(p.rig["beta"], q0.rig["beta"])
        self.assertNotEqual((p.device.world | p.world)["dry"], (q0.device.world | q0.world)["dry"])
        self.assertEqual(p.law["coulomb"], q0.law["coulomb"])      # law stays nameplate
        self.assertEqual(p.law.get("load_scale", 1.), 1.)

    def test_gain_residual_matches_hand(self):
        """Simulated one-point station gain error vs the hand formula; tolerance
        is the hysteresis bound h/F_s plus 0.05 % for noise and readability."""
        h = K.CELL["memory"]
        for i in range(4):
            a, q0, q, w, r = device(i)
            ls, F_s, secs, tries = A.station_gain(q, np.random.default_rng(i))
            beta, nl = r["beta"], r["nonlin"]
            meas = ls * (beta + nl / I.RANGE_N**2) - 1       # F_hat/F - 1 at 1 N
            pred = gain_hand(beta, nl, F_s)
            self.assertLess(abs(meas - pred), h / (beta * F_s) + 5e-4, (i, meas, pred))
            self.assertLess(abs(meas), HOLD_TOL / 4)
            self.assertAlmostEqual(secs, 1.2, places=6)       # 0.1 s idle + 0.1 s approach + 1 s hold

    def test_breakaway_fixed_procedure(self):
        """Settled reverse leg, travel inside the 8 mm stroke, estimate near the
        controller-referred friction (train range 1.02-1.19 x, ramp_train16.log)."""
        a, q0, q, w, r = device(0)
        bk = A.breakaway(q)
        self.assertTrue(bk["settled"])
        self.assertLess(bk["travel_m"], A.STROKE_M)
        cou, flag, raw = A.coulomb_from(bk, q)
        self.assertFalse(flag)
        truth = w["dry"] * (q0.device.world | q0.world)["kt"] / w["kt"]
        self.assertTrue(.95 < raw / truth < 1.25, raw / truth)

    def test_worn_unit_nan_falls_back(self):
        """Planted failure: a ramp that cannot break the unit away (as the worn
        unit in CALIB-REVIEW detail B). NaN must never reach the law."""
        a, q0, q, w, r = device(0)
        bk = A.breakaway(q, peak_A=.2 * q.law["coulomb"] / q.law["newton_A"])
        self.assertTrue(np.isnan(bk["i_fwd"]))
        cou, flag, raw = A.coulomb_from(bk, q)
        self.assertTrue(flag)
        self.assertEqual(cou, q.law["coulomb"])
        self.assertTrue(np.isfinite(cou))
        # out-of-stroke travel is also rejected
        cou2, flag2, _ = A.coulomb_from(dict(i_fwd=.1, i_rev=-.1, travel_m=.009), q)
        self.assertTrue(flag2)
        self.assertEqual(cou2, q.law["coulomb"])

    def test_dither_scaling_hand(self):
        """Hand: band = coulomb + traction*4.5 N = 1.559 + 0.3324*4.5 = 3.055 N;
        at the nominal band the scaled dither is the frozen 3 N (0.1501 A)."""
        a = J.sample(TRAIN, 0)
        q0 = A.nominal(a)
        band = q0.law["coulomb"] + q0.law["traction"] * A.LOAD_BAND_N
        self.assertAlmostEqual(band, 3.055, delta=.01)
        self.assertAlmostEqual(q0.law["dither"] * q0.law["newton_A"], 3.0, places=6)


if __name__ == "__main__":
    unittest.main()
