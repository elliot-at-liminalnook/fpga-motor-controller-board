# SPDX-License-Identifier: MIT
"""Actuator calibration study: known answers, leakage traps, and the numbers the report quotes."""
import json, re, sys, unittest
from pathlib import Path
import numpy as np
C = Path(__file__).resolve().parents[1]; S = C / "studies/characterize"
sys.path.insert(0, str(S))
import accuracy as A, ankle, current as cur, data as dt, detect, drift, floor, models as M

HAVE = dt.ZIP.exists(); HAVE_ANKLE = len(ankle.files()) == 7
R = json.loads((S / "results.json").read_text())


def wave(n=4000, seed=0):
    r = np.random.default_rng(seed); t = np.arange(n) / dt.FS
    return 0.8 * np.sin(1.3 * t) + 0.3 * np.sin(3.1 * t + 1) + 0 * r.random(), 1.0 * np.sin(0.7 * t + .4) + 0.5 * np.sin(2.3 * t)


def first_change(f, i, q, k):
    """First feature row that moves when raw samples from k onward are altered."""
    a = f(i, q); i2, q2 = i.copy(), q.copy(); i2[k:] += 5; q2[k:] += .3; d = np.abs(f(i2, q2) - a).max(1) > 1e-12
    return int(np.argmax(d)) if d.any() else len(i)


class Causality(unittest.TestCase):
    def test_features_never_see_the_future(self):
        q, i = wave(1200)
        for k in (300, 777): self.assertGreaterEqual(first_change(dt.features, i, q, k), k)

    def test_the_trap_catches_a_centred_filter(self):          # planted fault
        from scipy.signal import savgol_filter
        q, i = wave(1200); peek = lambda i, q: np.column_stack([dt.features(savgol_filter(i, 21, 3), q)])
        self.assertLess(first_change(peek, i, q, 777), 777)

    def test_hold_uses_last_past_sample(self):
        t, x = np.array([0., .004, .013]), np.array([1., 2., 3.])
        np.testing.assert_array_equal(dt.hold(t, x, np.array([0, .003, .004, .0129, .013, .02])), [1, 1, 2, 2, 3, 3])

    def test_angle_weight_and_trajectory_are_not_features(self):
        self.assertFalse({"q", "mass", "tau", "traj", "kp"} & set(dt.KEYS)); self.assertLessEqual(max(M.ML), len(dt.KEYS) - 1)

    def test_strict_folds_share_neither_trajectory_nor_weight(self):
        D = dict(traj=np.repeat(["a", "b", "c"], 6), mass=np.tile([1., 2., 3.], 6)); seen = np.zeros(18, int)
        for tr, te in A.folds(D, "both"):
            self.assertFalse(set(D["traj"][tr]) & set(D["traj"][te])); self.assertFalse(set(D["mass"][tr]) & set(D["mass"][te])); seen += te
        np.testing.assert_array_equal(seen, 1)

    @unittest.skipUnless(HAVE, "servo recordings not downloaded")
    def test_real_recording(self):
        n, d, t, col = next(dt.servo_logs("xm430")); g = np.arange(0, t[-1], 1 / dt.FS); k = len(g) // 2
        self.assertGreaterEqual(first_change(dt.features, dt.hold(t, col("load"), g), dt.hold(t, col("position"), g), k), k)


class KnownAnswers(unittest.TestCase):
    def test_friction_memories_by_hand(self):
        # Move 10 mrad one way: Dahl(10 mrad) = 1 - e^-1; a 25 mrad stop is 0.4 stretched; a 4 mrad stop has slipped.
        # Then 2 mrad back: that Dahl state = -1 + (0.6321 + 1) e^-0.2; the 4 mrad stop falls from 1 to 0.5.
        q = np.r_[0, np.linspace(0, .010, 101), np.linspace(.010, .008, 41)[1:]]; Zd, Zs, _ = dt.memory(q, 0 * q)
        self.assertAlmostEqual(Zd[101, 2], 1 - np.exp(-1), 6); self.assertAlmostEqual(Zs[101, 3], .4, 6); self.assertAlmostEqual(Zs[101, 1], 1, 6)
        self.assertAlmostEqual(Zd[-1, 2], -1 + (2 - np.exp(-1)) * np.exp(-.2), 6); self.assertAlmostEqual(Zs[-1, 1], .5, 6)

    def test_ankle_moment_by_hand(self):
        # 100 N straight up through the sole origin, 0.02288 m ahead of the pitch axis: ground lifts the toe.
        F, Z = np.array([[0., 0, 100]]), np.zeros((1, 3)); p, r = ankle.ankle_torque(F, Z)
        self.assertAlmostEqual(p[0], 2.288, 6); self.assertAlmostEqual(r[0], 0, 9)
        # 10 N forward at the sole, 0.1072 m below the axis.
        self.assertAlmostEqual(ankle.ankle_torque(np.array([[10., 0, 0]]), Z)[0][0], 1.072, 6)

    def test_physics_fit_recovers_a_planted_gear(self):
        q, i = wave(6000); X = dt.features(i, q); z = X[:, M.IX["stop2"]]; ic = X[:, M.IX["i25"]]
        y = 3.0 * ic + .1 - .30 * z - .20 * z * abs(ic) - .05 * X[:, M.IX["v"]]; m = M.Physics("Maxwell slip+load").fit(X[:4000], y[:4000]); w = m.w
        self.assertEqual(m.c, 1); self.assertAlmostEqual(w[0], 3.0, 1); self.assertAlmostEqual(w[2 + 2] / .30, 1, 1); self.assertAlmostEqual(w[7 + 2] / .20, 1, 1)
        self.assertLess(np.abs(m.predict(X[4000:]) - y[4000:]).max(), .02)
        line = M.Physics("straight line").fit(X[:4000], y[:4000]); self.assertGreater(np.abs(line.predict(X[4000:]) - y[4000:]).mean(), .2)

    def test_learners_fit_a_known_curve(self):
        r = np.random.default_rng(1); X = r.normal(size=(6000, len(dt.KEYS))); y = np.sin(X[:, M.ML[0]]) + .5 * X[:, M.ML[1]]; noise = .1 * r.normal(size=6000)
        for m, lim in ((M.Trees(), .16), (M.Net(steps=2500), .12), (M.GP(), .35)):
            e = m.fit(X[:4500], (y + noise)[:4500]).predict(X[4500:]) - y[4500:]; self.assertLess(np.sqrt(np.mean(e**2)), lim, type(m).__name__)

    def test_floor_finds_planted_unexplainable_noise(self):
        r = np.random.default_rng(2); x = r.uniform(-1, 1, (12000, 2)); y = 2 * x[:, 0] + np.sin(3 * x[:, 1]) + r.normal(0, .3, 12000); g = r.integers(0, 60, 12000)
        f = floor.gamma(x, y, g, g, np.ones(12000, bool)); self.assertAlmostEqual(f["sd_extrapolated_nm"] / .3, 1, delta=.08)
        # Hide the second input: what it contributed becomes unexplainable too. sd(sin 3u), u uniform on [-1, 1] = sqrt(1/2 - sin(6)/12)
        f = floor.gamma(x[:, :1], y, g, g, np.ones(12000, bool)); self.assertAlmostEqual(f["sd_extrapolated_nm"] / np.sqrt(.09 + .5 - np.sin(6) / 12), 1, delta=.08)

    def test_wandering_zero_adds_in_quadrature(self):
        q, i = wave(24000); L = np.repeat(np.arange(60), 400); r = np.random.default_rng(3)
        D = dict(X=dt.features(i, q), i200=i, log200=L, log=L, at200=np.tile(np.arange(400), 60)); X = cur.respoil(D, cur.spoil("wandering zero", 100, 5))
        same = cur.respoil(D, lambda i, l: i); shift = (X - same)[:, M.IX["i50"]]
        self.assertLess(np.ptp(shift[:400]), 1e-9); self.assertAlmostEqual(np.std(shift) / .1, 1, delta=.25); self.assertLess(np.abs(X - same)[:, M.IX["di"]].max(), 1e-9)
        self.assertAlmostEqual(cur.spoil("steps", 80)(np.array([.119, .121]), 0)[1], .16, 9)

    def test_repair_of_a_shifted_zero(self):
        q, i = wave(4000); X = dt.features(i, q); m = M.Physics("Coulomb+viscous").fit(X, 3 * X[:, 2] - .2 * np.tanh(X[:, 4] / .02))
        y = m.predict(X) + .4; self.assertAlmostEqual(drift.Tuned(m, "zero only").fit(X[:100], y[:100], None).w[1] - m.w[1], .4, 9)

    def test_alarm_counting_by_hand(self):
        z = np.zeros(6000); z[[100, 101, 120, 1000, 5000]] = [3, 3, 3, 2, 1]; L = np.zeros(6000, int)
        self.assertEqual(detect.events(z > .5, L), 3)          # rows 100-120 fall inside one second
        h = detect.limit(z, L, .5, 2.); self.assertTrue(2 <= h <= 2.05)   # 2 minutes at 0.5 a minute allow one alarm

    def test_blanking_lasts_a_fifth_of_a_second(self):
        ok = np.ones(50, bool); ok[10] = False; u = detect.usable(dict(ok=ok, log=np.zeros(50, int))); self.assertEqual(np.flatnonzero(~u).tolist(), list(range(10, 21)))


class Reported(unittest.TestCase):
    """The numbers in CALIBRATION.md come from results.json and obey the hand calculations."""
    def test_hand_calculation_of_current_error(self):
        # A new zero each recording adds K*x in quadrature. Holds while the fit is not much altered (up to 20 mA here: within 3%).
        for n in A.SERVOS:
            r = R["current"][n]; b, K = r["as recorded"]["rmse_nm"], r["K_nm_per_a"]
            for ma in (2, 5, 20): self.assertAlmostEqual(r[f"wandering zero {ma} mA"]["rmse_nm"] / np.hypot(b, K * ma / 1e3), 1, delta=.03)

    def test_report_tables_match_results(self):
        # Every accuracy, sensor and current-error cell quoted in the report is re-read from results.json.
        t = (Path(__file__).resolve().parents[3] / "docs/independent-commercial/CALIBRATION.md").read_text().splitlines()
        row = lambda s: [[float(x.replace("\u2212", "-")) for x in re.findall(r"[-\u2212]?\d+(?:\.\d+)?", c)] for c in next(l for l in t if l.startswith("| " + s + " |")).split("|")[2:-1]]
        for n in A.SERVOS:
            c, a = row(n.upper()), R["accuracy"][f"{n}/both"]
            for i, m in enumerate(("straight line", "Maxwell slip+load", "physics+net")): self.assertAlmostEqual(c[i][0], a[m]["all"]["mae_nm"], delta=.00051)
            b = a["physics+net"]["all"]; self.assertAlmostEqual(c[3][0], b["removed_pct"], delta=.51)
            for q, w in zip(c[3][1:], b["removed_ci"]): self.assertAlmostEqual(abs(q), w, delta=.51)
            self.assertAlmostEqual(c[4][0], a["physics+net"]["still"]["removed_pct"], delta=.51)
        for lab, ns in (("Hip roll L / R", ("hip_l", "hip_r")), ("Ankle pitch L / R", ("pitch_l", "pitch_r")), ("Ankle roll L / R", ("roll_l", "roll_r"))):
            c = row(lab)
            for k, n in enumerate(ns):
                a = R["accuracy"][f"{n}/new motion"]
                for i, m in enumerate(("straight line", "Maxwell slip+load", "physics+net")): self.assertAlmostEqual(c[i][k], a[m]["all"]["mae_nm"], delta=.0051)
                self.assertAlmostEqual(c[3][k], a["physics+net"]["all"]["removed_pct"], delta=.51); self.assertAlmostEqual(c[4][k], a["physics+net"]["still"]["removed_pct"], delta=.51)
        for lab, ma in (("Zero drifts after calibration, 5 mA", 5), ("Same, 20 mA", 20), ("Same, 50 mA", 50), ("Same, 100 mA", 100)):
            for c, n in zip(row(lab), ("xm430", "xm540", "xh540", "pitch_l")): self.assertAlmostEqual(c[0], R["current"][n][f"zero moved after calibration {ma} mA"]["worse_pct"], delta=.51)
        for lab, k in (("Torque sensor, 20 ms late", "simulated torque sensor 20 ms late, alone"), ("Torque sensor, 100 ms late", "simulated torque sensor 100 ms late, alone")):
            c = row(lab); x, y = R["sensors"]["xm540"][k], R["sensors"]["pitch_l"][k]
            for q, w, d in ((c[0], x["mae_nm"], .00051), (c[1], x["still_mae_nm"], .00051), (c[2], y["mae_nm"], .0051)): self.assertAlmostEqual(q[0], w, delta=d)

    def test_controls(self):
        for n in A.SERVOS: self.assertLess(R["accuracy"][f"{n}/both"]["control: no current"]["all"]["removed_pct"], -50)

    def test_reference_checks(self):
        r = R["reference"]["ankle"]; self.assertLess(r["pressure_centre_rms_gap_m_max"], .0005); self.assertLess(max(map(abs, r["foot_minus_plate_force_pct_min_max"])), 3)

    def test_every_part_present(self):
        for p in ("accuracy", "floor", "holding_band", "sensors", "current", "small_changes", "drift", "temperature", "online", "one_weight", "detect", "reference"): self.assertIn(p, R)
        self.assertNotIn("NaN", json.dumps(R))

    @unittest.skipUnless(HAVE_ANKLE, "ankle recordings not downloaded")
    def test_ankle_data_recomputes(self):
        d = ankle.read(ankle.files()[2]); z = d["l_zmp"]; c = np.interp(z[:, 0], d["t"], -d["l_M"][:, 1] / d["l_F"][:, 2])
        self.assertLess(np.sqrt(np.mean((c - z[:, 1]) ** 2)), .0005)


if __name__ == "__main__": unittest.main()
