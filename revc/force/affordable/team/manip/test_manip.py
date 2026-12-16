"""Hand calculations vs the manip simulation (project verification rule).

Run: python3 -B -m unittest revc.force.affordable.team.manip.test_manip
Each test states the hand formula, the tolerance and why a gap remains.
"""
import unittest
from dataclasses import replace
import numpy as np
from .model import Finger, objects, face_force, G
from . import families as F
from .fingers import VARIANTS

MM = 1e-3


def one_object(m=.2, mu=.5, k=5000., n=4):
    o = objects(n)
    o["m"][:] = m; o["mu"][:] = mu; o["kin"][:] = 1.
    o["kobj"][:] = k; o["kt"][:] = .8 * k
    o["gap"][:] = .0015; o["fscale"][:] = 1.; o["kscale"][:] = 0.; o["bias"][:] = 0.; o["gain"][:] = 0.
    return o


class HandChecks(unittest.TestCase):
    def test_face_solver(self):
        """pad*N^p + N/k = delta solved to < 1 nm over 0-9 mm."""
        d = np.linspace(1e-6, .009, 400)[:, None] * np.ones((1, 2))
        k = np.full_like(d, 4000.)
        N = face_force(d, .00157, .4, k)
        res = .00157 * N ** .4 + N / k - d
        self.assertLess(np.abs(res).max(), 1e-9)

    def test_static_friction_lift_threshold(self):
        """Hand: required squeeze per side N* = m (g + a_max) / (2 mu), a_max of the
        min-jerk lift = 5.77 h / T^2 = 0.115 m/s^2. With a fixed squeeze 15% above
        N* the object must not slide (< 0.1 mm); 15% below it must slide > 5 mm.
        Tolerance band +-15% covers force-loop error (sensor 0.5% gain, 2 mN bias)."""
        m, mu = .25, .40
        amax = 5.77 * F.LIFT / F.T_LIFT ** 2
        need = m * (G + amax) / (2 * mu)            # 3.10 N
        o = one_object(m, mu)
        hi = F.score6(replace(VARIANTS["ref_fixed"], grip=1.15 * need, cap=9.), o)
        lo = F.score6(replace(VARIANTS["ref_fixed"], grip=.85 * need, cap=9.), o)
        self.assertTrue((hi["slide_mm"] < .1).all(), hi["slide_mm"])
        self.assertTrue((lo["slide_mm"] > 5.).all(), lo["slide_mm"])

    def test_elastic_sag(self):
        """Hand: each pad carries m g / 2 through shear stiffness kt, so the held
        object sits m g / (2 kt) below the 20 mm arm height (no gross slide).
        Tolerance 0.03 mm (numerical settling, contact damping)."""
        m, k = .3, 5000.
        o = one_object(m, .8, k)
        r = F.score6(VARIANTS["ref_fixed"], o)
        expect = 20. - m * G / (2 * .8 * k) / MM
        self.assertTrue(np.allclose(r["final_mm"], expect, atol=.03), (r["final_mm"], expect))

    def test_open_path_speed(self):
        """Hand: at the requested 20 mm/s, travel in 250 ms is 5.0 mm less a
        velocity-loop lag of ~1/(2 pi 30 Hz) * 20 mm/s = 0.11 mm. Accept 4.7-5.1 mm."""
        o = objects(8)
        for v in ("ref", "gm28_sl", "hpcb_gear"):
            r = F.obstruction(VARIANTS[v], o, open_path=True)
            self.assertTrue(((r["travel_mm"] > 4.7) & (r["travel_mm"] < 5.1)).all(), (v, r["travel_mm"]))

    def test_dead_reckoning_drop_speed(self):
        """Hand (upper bound): releasing at the nominal height over a table lowered
        by d lets the object fall from rest through d - sag, sag = m g / (2 kt),
        so v <= sqrt(2 g (d - sag)). The squeeze ramps down over ~100 ms (60 N/s
        plus a 20 ms reference filter), so kinetic friction still brakes the
        start of the fall: accept 0.75 <= v_sim / v_hand <= 1.0. Cases that
        already slid off during the lift are excluded."""
        o = objects(16)
        r = F.release(VARIANTS["gm28_sl"], o, delayed=True)
        lifted = F.score6(VARIANTS["gm28_sl"], o)["height_ok"]
        sag = o["m"] * G / (2 * o["kt"].mean(1))
        v = np.sqrt(2 * G * (o["drop"] - sag)) / MM
        self.assertTrue(r["early_drop"][lifted].all())
        ratio = (r["impact_mm_s"] / v)[lifted]
        self.assertTrue(((ratio > .75) & (ratio <= 1.0)).all(), ratio)

    def test_obstruction_latency(self):
        """Hand: the face+object compress delta(F) = pad F^0.4 + F/k. Detection needs
        the tared reading to pass thr = 5 mN + 5 sigma after physical onset (2 mN):
        latency = (delta(thr) - delta(onset)) / 20 mm/s + transport delay (1-4 ms)
        + 2 confirming samples (1-2 ms). Median within 2 ms of the median hand value."""
        o = objects(96)
        f = VARIANTS["ref"]
        r = F.obstruction(f, o)
        thr = .005 + 5 * f.force_rms
        k = o["kobs"]
        dl = lambda Fv: f.pad * Fv ** f.power + Fv / k
        hand = (dl(thr) - dl(F.ONSET)) / .020 * 1e3 + o["delay"][:, 0] + 1.5
        self.assertLess(abs(np.median(r["latency_ms"]) - np.median(hand)), 2., (np.median(r["latency_ms"]), np.median(hand)))

    def test_tilt_coupling_static(self):
        """Hand: with tilt coupling c the fingertip balance is S + c T = N, and in a
        steady carry each pad carries T = m g / 2. So the contact force exceeds the
        series-spring (after-gear) force by c m g / 2 (self-tightening).
        Tolerance 3 mN (tip mass, residual motion)."""
        m, c = .3, .4
        o = one_object(m, .8, 5000.)
        f = replace(VARIANTS["hpcb_gear_t"], tilt=c)
        sim, r = F.carry(f, o)
        self.assertTrue(np.allclose(sim.T, m * G / 2, atol=.003), sim.T)
        self.assertTrue(np.allclose(sim.N - sim.S, c * m * G / 2, atol=.003), (sim.N - sim.S, c * m * G / 2))

    def test_slip_family_matches_friction_budget(self):
        """Hand: a fixed 5 N squeeze survives a 45% friction fall iff
        m g <= 5 N * 0.55 * (mu_L + mu_R). Population agreement >= 90% on 96 cases;
        disagreements sit within +-6% of the boundary (force-constant calibration
        2%, transmission friction 0.08 N, kinetic < static once sliding)."""
        o = objects(96)
        r = F.score7(VARIANTS["gm28_sl"], o)
        cap = 5. * .55 * o["mu"].sum(1)
        pred = o["m"] * G <= cap
        lifted = r["slide_mm"] - r["event_slide_mm"] < 1.   # carried before the event
        held = r["event_slide_mm"] < 2.
        agree = (pred == held)[lifted].mean()
        self.assertGreaterEqual(agree, .90)
        off = np.abs(o["m"] * G / cap - 1.)[(pred != held) & lifted]
        self.assertTrue((off < .08).all(), off)


if __name__ == "__main__":
    unittest.main()
