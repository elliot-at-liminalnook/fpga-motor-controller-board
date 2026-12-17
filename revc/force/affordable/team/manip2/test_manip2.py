"""Hand-calculation checks for manip2 (each fails beyond a stated tolerance).

python3 -B -m unittest revc.force.affordable.team.manip2.test_manip2   (~60 s)
"""
import unittest
import numpy as np
from ..manip.model import objects, drive_params
from ..manip import families as F1, fingers as FI
from . import families2 as F2, fingers2 as G, calc as C, tilt15 as T


class CopyReproducesManip(unittest.TestCase):
    def test_lead_tilt_f9_identical(self):
        """The manip2 copy with all added features off must reproduce manip exactly."""
        o = objects(6, seed=0)
        a = F1.score9(FI.VARIANTS["lead_tilt"], o); b = F2.score9(G.V["lead_tilt"], o)
        self.assertTrue((a["success"] == b["success"]).all())
        self.assertTrue(np.allclose(a["impact_delayed"], b["impact_delayed"]))

    def test_pp_fields_match_frozen(self):
        """pp_tilt carries the frozen P_priced constants (candidates.py)."""
        from ..final import candidates as K
        f = G.V["pp_tilt"]
        self.assertEqual(f.k_series, K.SPRING_K); self.assertEqual(f.k_pivot, K.PIVOT_K)
        self.assertEqual(f.dither, K.LEADER_DITHER_N); self.assertEqual(f.hyst, K.CELL["memory"])
        self.assertEqual(f.drive, K.LEADER_DRIVE)


class DitherRipple(unittest.TestCase):
    def test_contact_ripple_below_hand_bound(self):
        """Hand (friction-free 2-mass, contact tangent stiffness at 5 N): N ripple
        at 239 Hz. The simulated ripple (lock-in over the steady carry) must be
        <= 1.5x the hand value (friction only reduces it; 1.5 covers the object's
        compliance spread 2.2-8.8 kN/m) and far below the 36 mN step threshold."""
        f = G.V["pp_tilt"]; P = drive_params(f)
        hand = C.dither_ripple(3., 239., f.k_series, P["mr"], f.tip_mass, C.contact_k(5.))["N"]
        o = objects(4, seed=5)
        sim, r = F2.carry(f, o)
        t = r["t"]; N = r["N"][:, :, 0]
        w = (t > 1.55) & (t < 2.15)
        ph = np.exp(-2j * np.pi * 239. * t[w])
        amp = np.abs(2 * (N[w] - N[w].mean(0)).T @ ph / w.sum())
        self.assertTrue((amp <= 1.5 * hand).all(), (amp, hand))
        self.assertTrue((amp < .036 / 4).all())


class SlipSlide(unittest.TestCase):
    def test_slide_from_true_force_history(self):
        """Hand: a = g(1 - N(t)/N_k) integrated from the simulated true squeeze history
        predicts the simulated gross slide within 30 % (+0.2 mm) for slips that the
        reflex arrests (< 5 mm). Gap: elastic shear, tilt coupling, unequal pads."""
        f = G.V["pp_tilt_pos"]; o = objects(8, seed=3)
        r7 = F2.event_ratio(o); info = {}

        def event(sim, t):
            if abs(t - F2.T_EV) < F2.DT / 2:
                cap = (sim.mu_s * sim.N).sum(1)
                d = np.minimum(o["m"] * F2.G / (r7 * cap), 1.)
                sim.mu_s *= d[:, None]; sim.mu_k *= d[:, None]
                info["Nk"] = o["m"] * F2.G / sim.mu_k.sum(1)
        sim, r = F2.carry(f, o, extra=F2._slip_detector(f), t_end=F2.T_EV + .4, event=event)
        t = r["t"]; i0 = np.searchsorted(t, F2.T_EV)
        n = 0
        for b in range(8):
            s_sim = r["pl"][-1, b] - r["pl"][i0, b]
            if s_sim > .005 or s_sim < .0002: continue
            s_hand = C.slide_from_N(t, r["N"][:, b].mean(1), info["Nk"][b], i0)
            self.assertLess(abs(s_sim - s_hand), .3 * s_sim + .0002, (b, s_sim, s_hand))
            n += 1
        self.assertGreaterEqual(n, 3)

    def test_ramp_needed_monotone(self):
        """Hand: more latency or a larger shortfall needs a faster squeeze rise."""
        a = C.ramp_needed(5., 6., .005); b = C.ramp_needed(5., 6., .02); c = C.ramp_needed(5., 6.5, .005)
        self.assertLess(a, b); self.assertLess(a, c)
        # closed form for an instant step to N_max at t_d: s = 1/2 a0 t_d^2 + v^2/(2 a1)
        a0 = 9.80665 * (1 - 5 / 6.); a1 = 9.80665 * (7.5 / 6. - 1)
        hand = .5 * a0 * .02 ** 2 + (a0 * .02) ** 2 / (2 * a1)
        self.assertAlmostEqual(C.slide_ramp(5., 6., .02, 1e7), hand, delta=.03 * hand)


class SlipEvent(unittest.TestCase):
    def test_7c_is_paired_and_requires_recovery(self):
        """Family 7c: the post-event friction depends only on the object (paired across
        designs), and the static capacity at 5 N per side is m g / r < m g (calc), so a
        design squeezing <= 5 N must slip: every case starts sliding."""
        o = objects(4, seed=6)
        a = F2.score7b(G.V["ref_fixed"], o, absolute=True)
        b = F2.score7b(G.V["pp_tilt"], o, absolute=True)
        self.assertTrue(np.allclose(a["need_k_N"], b["need_k_N"], rtol=1e-9))
        self.assertTrue((a["ratio"] >= F2.RC_LO).all() and (a["ratio"] <= F2.RC_HI).all())
        self.assertTrue(np.isfinite(b["onset_s"]).all())
        self.assertFalse(b["detected"].any())          # no detector -> never alarms


class Tilt(unittest.TestCase):
    def test_ratio(self):
        """Hand: reading/N = cos + (kt/kn) sin^2/cos (stick); cos +- mu sin (slide)."""
        self.assertAlmostEqual(float(T.ratio_stick(.8)), .9285 + .8 * .1486, delta=1e-3)
        self.assertAlmostEqual(float(T.ratio_slide(.5)), .9285 + .5 * .3714, delta=1e-3)
        self.assertAlmostEqual(float(np.degrees(T.TH)), 21.80, delta=.01)
        # a vector check: force (N, T) projected on the motion direction (cos, sin)
        N, Tt = 2., .8 * .4 * 2.
        self.assertAlmostEqual(N * np.cos(T.TH) + Tt * np.sin(T.TH), 2 * float(T.ratio_stick(.8)), delta=1e-9)

    def test_bench_gain_scales_hold_plateau(self):
        """Frozen bench (sim), P_priced, Hold: a reading gain r moves the delivered
        plateau to target/r. Hand: last-50 ms force ratio = 1/1.048 within 0.5 %."""
        from ... import jobs as J
        from ..final import candidates as K
        case = J.sample(J.POP["development"], 0)
        q, eng = K.P_priced(case)
        a = J.grade(4, eng(q, 4), q.device.gap)["last50ms_N"]
        q2 = q.modify(rig=dict(beta=q.rig.get("beta", 1.) * 1.048))
        b = J.grade(4, eng(q2, 4), q2.device.gap)["last50ms_N"]
        self.assertAlmostEqual(b / a, 1 / 1.048, delta=.005)


if __name__ == "__main__":
    unittest.main()
