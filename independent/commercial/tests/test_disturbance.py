# SPDX-License-Identifier: MIT
"""Hand calculations and small known-answer cases for studies/disturbance."""
import json, sys, unittest
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parents[1] / "studies" / "disturbance"; sys.path.insert(0, str(D))
import sim, det, impact, report, study  # noqa: E402

FS = 8000


def plain(**kw):
    """Arm joint with no friction, no play, a stiff gear and no gravity."""
    p = sim.unit("arm_planetary", "dahl", "development", 0)
    for k, v in dict(Fc=0, g=0, B=0, bl=0, k=2e4, d=6., grav=0, Ghat=0, enc_noise=0, enc_ecc=0, ffc=0, kt=.05, Jr=.005, JL=.045, Jhat=.05, **kw).items(): setattr(p, k, v)
    return p


class Plant(unittest.TestCase):
    def test_first_sample_is_finite(self):
        # The zero-length first move once divided 0 by 0 and every run "diverged".
        o, _ = sim.run(plain(), .01, 1); self.assertTrue(np.isfinite(o).all())

    def test_steady_push_against_held_joint(self):
        # Hold still: motor torque must equal the push. 2 N.m / (8 x 0.05) = 5 A.
        p = plain(qlo=-1e-9, qhi=1e-9); ext = np.full(2 * FS, -2.); o, _ = sim.run(p, 2, 1, ext); self.assertAlmostEqual(o[-FS:, 0].mean(), 5., delta=.02)   # mean: encoder rounding makes the current chatter
        # and the angle error is 2 / kp
        self.assertAlmostEqual(-o[-FS:, 3].mean(), 2 / p.kp + 2 / p.k, delta=2e-4)

    def test_friction_hides_part_of_a_small_push(self):
        # Balance at rest: kp x + Fc (1 - exp(-x/delta)) = push. The drive only feels kp x.
        # Fine encoder on purpose: with 14-bit rounding the joint chatters and this friction model lets go.
        p = plain(qlo=-1e-9, qhi=1e-9); p.Fc = .4; p.dl[0] = .001; p.enc_lsb = 1e-7; ext = np.zeros(3 * FS); ext[FS:] = .2; o, _ = sim.run(p, 3, 1, ext)
        x = np.linspace(0, .01, 200001); want = p.kp * x[np.argmin(abs(p.kp * x + .4 * (1 - np.exp(-x / .001)) - .2))]
        self.assertLess(want, .06); self.assertAlmostEqual(-o[-FS:, 0].mean() * .4, want, delta=.015)

    def test_impact_matches_two_body_formula(self):
        # F = v sqrt(mu k); quarter cycle. Leg at 2 m/s into 60 N/mm, free 75 kg body.
        x = impact.hit("leg_planetary", 0, 2., "lower_leg", False); f, t = impact.formula(x["speed"], 60e3, x["total"], 75)
        self.assertAlmostEqual(x["peak"] / f, 1, delta=.05); self.assertAlmostEqual(x["to_peak"] / t, 1, delta=.1)
        # by hand: J/r^2 = 0.2/0.16 = 1.25 kg nominal, sqrt(1.23 x 60000) = 272 N per m/s
        self.assertAlmostEqual(impact.formula(1, 60e3, 1.25, 75)[0], 271.6, delta=.5)

    def test_touch_happens_in_a_narrow_speed_band(self):
        # Touch once came at any speed above the target, so a row labelled 0.37 m/s mixed 0.25 to 2.3 m/s.
        for i in range(4): x = impact.hit("leg_planetary", i, .25, "lower_leg", True)["speed"]; self.assertTrue(.249 <= x <= .278, x)

    def test_a_soft_cover_lowers_the_first_peak_by_the_square_root_of_stiffness(self):
        # Free hand, 75 N/mm alone or in series with 10 N/mm: sqrt(75 / 8.82) = 2.92 times lower.
        a, b = (impact.hit("arm_planetary", 0, 1., "hand", False, cover=c)["peak"] for c in (None, impact.COVER)); self.assertAlmostEqual(a / b, 2.92, delta=.3)

    def test_a_late_reaction_cannot_change_the_first_peak(self):
        a = impact.hit("leg_planetary", 0, 2., "lower_leg", False)["peak"]; b = impact.hit("leg_planetary", 0, 2., "lower_leg", False, 2, .02)["peak"]; self.assertAlmostEqual(a, b, delta=1e-6)


class Detectors(unittest.TestCase):
    def setUp(s):
        # Rigid 0.05 kg.m2 joint, no friction, constant motor torque 0, external step of 1 N.m at 1 s: a = 20 rad/s2
        n = 2 * FS; t = np.arange(n) / FS; s.v = 20 * np.clip(t - 1, 0, None); s.q = 10 * np.clip(t - 1, 0, None)**2; s.tau = np.zeros(n)
        s.m = det.Model(8, .1); s.m.delta = .003; s.m.w = np.zeros(9); s.m.w[0] = .05; s.S = det.signals(s.m, s.q, s.v, s.tau, FS)

    def test_momentum_observer_step(s):
        k = FS + int(.02 * FS); s.assertAlmostEqual(s.S["mom15"][k], 1 - np.exp(-2 * np.pi * 15 * .02), delta=.01)

    def test_all_observers_settle_at_the_true_torque(s):
        for k, y in s.S.items():
            if not k.startswith("mf"): s.assertAlmostEqual(y[-1], 1 - np.exp(-2 * np.pi * float(k[3:])) if k.startswith("mom") else 1, delta=.02, msg=k)

    def test_matched_filter_sees_the_step_then_forgets_it(s):
        y = s.S["mf15"]; s.assertAlmostEqual(y[FS + int(.02 * FS)], 1, delta=.05); s.assertAlmostEqual(y[-1], 0, delta=.01)

    def test_no_detector_uses_the_future(s):
        q, v, u = s.q.copy(), s.v.copy(), s.tau.copy(); c = int(1.5 * FS); q[c:] += .1; v[c:] -= 3; u[c:] = 9; T = det.signals(s.m, q, v, u, FS)
        for k in T: np.testing.assert_allclose(T[k][:c], s.S[k][:c], atol=1e-9, err_msg=k)

    def test_calibration_recovers_inertia(self):
        # With plain least squares this came out 25-80% wrong because measured acceleration is noisy.
        b = sim.JOINTS["arm_cable"]; p = sim.unit("arm_cable", "dahl", "development", 1); o, _ = sim.run(p, 60, 3); o = o.astype(float)
        m = det.Model(8, .15).fit(o[:, 1], o[:, 2], 8 * b["kt"] * det.sense(o[:, 0], np.random.default_rng(0), b["lsb"]), o[:, 8], FS); self.assertAlmostEqual(m.w[0] / (p.Jr + p.JL) * p.kt / b["kt"], 1, delta=.1)

    def ideal(self, seed, f, **kw):
        """Leg with a springy gear, no friction, no play and an exact encoder."""
        b = sim.JOINTS["leg_planetary"]; p = sim.unit("leg_planetary", "dahl", "development", 0)
        for n in ("Fc", "g", "Fs", "B", "Bn", "tr", "ffc", "bl", "enc_noise", "enc_ecc"): setattr(p, n, 0.)
        p.enc_lsb = 1e-9
        for n, v in kw.items(): setattr(p, n, v)
        o = sim.run(p, 40, seed)[0].astype(float); return p, b, (o[:, 1], o[:, 2], b["N"] * b["kt"] * o[:, 0]), o

    def test_flexible_gear_term_equals_link_inertia_over_stiffness(self):
        # link angle = q - S / k, so the rigid balance is wrong by (JL / k) S''. Leaving this out cost the leg most of its sensitivity.
        p, b, x, o = self.ideal(1, 10); m = det.Model(b["N"], .03 * b["vmax"]).fit(*x, o[:, 8], FS); F = det.Flex().fit(m, *x, FS, (10,)); self.assertAlmostEqual(F.w[10][0] / (p.JL / p.k), 1, delta=.05)
        _, _, y, _ = self.ideal(2, 10); r, _ = F.parts(*y, FS, 10); self.assertLess(F.signals(*y, FS)["flex10"][FS:].std(), .2 * r[FS:].std())

    def test_flexible_gear_detector_does_not_use_the_future(self):
        p, b, x, o = self.ideal(1, 10); m = det.Model(b["N"], .03 * b["vmax"]).fit(*x, o[:, 8], FS); F = det.Flex().fit(m, *x, FS, (10,)); c = 20 * FS; y = [a.copy() for a in x]; y[2][c:] += 5
        for k, v in F.signals(*y, FS).items(): np.testing.assert_allclose(v[:c], F.signals(*x, FS)[k][:c], atol=1e-9)

    def test_output_encoder_detector_corrects_the_motor_encoder_turn_error(self):
        # 6 mrad once per motor turn looks like k x .006 / 8 = 1.2 N.m of false wind-up. The first pass had no term for it.
        # Kept slow: at full speed the same error also spoils the acceleration estimate, which this term cannot mend.
        p, b, x, o = self.ideal(1, 10, enc_ecc=.006, vmax=2, amax=20); m = det.Model(b["N"], .03 * b["vmax"]).fit(*x, o[:, 8], FS); T = det.Twist().fit(m, x[0], x[1], o[:, 3], FS, p.k); y = T.signals(x[0], x[1], o[:, 3], FS)["twist50"][FS:]
        self.assertLess(y.std(), .25 * p.k * .006 / 8 / np.sqrt(2))

    def test_one_board_keeps_its_gain_error_between_recordings(self):
        # Gain error was once redrawn for every recording, so "stock" sensing carried drift that calibration could never absorb.
        b = sim.JOINTS["arm_cable"]; log = sim.run(sim.unit("arm_cable", "dahl", "development", 0), 2, 1)[0]; r = np.random.default_rng(0); x, y = (study.Seen(log, b, r, "stock_1k", (.7, 1, 2), (.05, 0)).tau for _ in range(2))
        t = 8 * b["kt"] * log[::8, 0]; self.assertAlmostEqual(np.mean(x) / np.mean(t), 1.05, delta=.01); self.assertAlmostEqual(np.mean(y) / np.mean(t), 1.05, delta=.01)

    def test_sensing(self):
        r = np.random.default_rng(0); x = det.sense(np.full(80000, 1.), r, .08, gain=0, off=0); self.assertAlmostEqual(x.std(), .08 * np.sqrt(1 + 1 / 12), delta=.002); self.assertAlmostEqual(np.abs(x / .08 - np.round(x / .08)).max(), 0, delta=1e-6)


class Scoring(unittest.TestCase):
    def test_a90_of_a_known_curve(self):
        r = np.random.default_rng(1); A = np.exp(r.uniform(np.log(.1), np.log(10), 20000)); z = 4 * np.log(A / 1.); hit = r.random(20000) < 1 / (1 + np.exp(-z))
        self.assertAlmostEqual(report.a90(A, hit), np.exp(np.log(9) / 4), delta=.06)      # logistic at 0.9: z = ln 9

    def test_never_detected_is_reported_as_none(self): self.assertIsNone(report.a90(np.linspace(.1, 1, 500), np.zeros(500)))

    def test_always_detected_gives_the_smallest_tested_value(self):
        # A pad sensor that caught everything was once listed as catching nothing.
        self.assertAlmostEqual(report.a90(np.linspace(.1, 1, 500), np.ones(500)), .1)

    def test_an_alarm_that_never_stops_is_not_reported_as_one_alarm(self):
        # The cable arm with an unannounced load once read as 9 alarms an hour and a 0.05 N push. It was in alarm most of the time.
        d = {"x|N": np.ones(7200), "unitN": np.zeros(7200, int)}; self.assertEqual(report.alarms(d, "x", .5), 1); self.assertEqual(report.share_on(d, "x", .5), 1.)

    def test_alarm_count_and_threshold(self):
        d = {"x|N": np.array([0, 3, 3, 0, 2, 0, 0, 5.] * 900), "unitN": np.zeros(7200, int)}     # one hour of half-second blocks
        self.assertEqual(report.alarms(d, "x", 4), 900); self.assertEqual(report.alarms(d, "x", 1), 2700); d["x|N"][:] = 0; d["x|N"][[5, 50]] = 1, 2
        k = report.limit(d, "x"); self.assertEqual(report.alarms(d, "x", k), 1)


class Results(unittest.TestCase):
    """The tracked result files still say what the report says."""
    @classmethod
    def setUpClass(cls): cls.r = json.loads((D / "result.json").read_text()); cls.j = cls.r["joints"]; cls.a = staticmethod(lambda o: o["a90_moving_100ms_n"])

    def test_results_come_from_this_code(self): self.assertEqual(self.r["code"], study.CODE)

    def test_no_reported_filter_is_the_slowest_one_tried(self):
        # The first pass stopped its search at the slowest filter on three joints and reported that as the limit of a stock drive.
        for j, R in self.j.items():
            for g in ("momentum", "matched", "flexible gear"): self.assertFalse(R["detectors"][g]["slowest_tried"], (j, g))

    def test_leg_is_limited_by_the_gear_not_by_friction(self):
        # The first report blamed friction everywhere.
        R = self.j["leg_planetary"]; m = self.a(R["detectors"]["momentum"]); self.assertGreater(self.a(R["changed"]["nofric:stock_1k"]["momentum"]), .7 * m); self.assertLess(self.a(R["changed"]["rigid:stock_1k"]["momentum"]), .5 * m)

    def test_motion_harder_than_calibration_raises_false_alarms(self):
        R = self.j["leg_planetary"]; self.assertGreater(R["shift"]["hard"]["momentum"]["per_hour"], 10 * R["detectors"]["momentum"]["per_hour"] + 5)

    def test_finer_current_sensing_than_stock_gains_little_on_geared_joints(self):
        for j in ("finger_spur", "arm_planetary", "leg_planetary"):
            for g in ("momentum", "matched", "flexible gear"): s, p = (self.a(self.j[j]["sensing"][x][g]) for x in ("stock_1k", "perfect_1k")); self.assertGreater(p, .85 * s, (j, g))

    def test_three_steps_of_noise_hurt_the_cable_finger(self):
        S = self.j["finger_tendon"]["sensing"]; best = lambda n: min(self.a(o) for o in S[n].values()); self.assertGreater(best("noise3_1k"), 1.3 * best("stock_1k"))

    def test_motor_push_makes_the_formula_speed_too_high_for_a_clamped_leg(self):
        for r in json.loads((D / "impact.json").read_text())["limit_speed"]:
            if r["joint"] == "leg_planetary" and r["clamped"] and r["torque_limit_share"] == 1: self.assertLess(r["median_reaches"], .9 * r["formula_speed"])


if __name__ == "__main__": unittest.main()
