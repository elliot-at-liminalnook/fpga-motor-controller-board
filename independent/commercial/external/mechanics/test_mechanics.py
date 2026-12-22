#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Known-answer tests. Run: ../../bin/light python3 -m unittest -v test_mechanics

Tests that need the downloads skip when they are absent. They check our
arithmetic and the headline numbers, not the honesty of anyone's instrument.
"""
import math, pickle, tempfile, unittest, zipfile
from common import *
import friction_fit as ff
import dxl, compare, library
import bam_table as bt

have = lambda p: (RAW / p).exists()
res = lambda n: json.loads((HERE / n).read_text())


class Pieces(unittest.TestCase):
    def test_dahl_by_hand(self):
        # From rest, travel of ln(2)*delta gives 1/2; reversing by the same gives -1/4.
        d = 0.01; s = math.log(2) * d
        z = dahl(np.array([0.0, s, 0.0]), d)
        np.testing.assert_allclose(z, [0, 0.5, -0.25], atol=1e-12)

    def test_dahl_ignores_sample_rate(self):
        t = np.linspace(0, 1, 4001); q = 0.1 * np.minimum(t, 0.6) - 0.1 * np.maximum(t - 0.6, 0)
        a = dahl(q, 0.01); b = dahl(q[::50], 0.01)
        np.testing.assert_allclose(a[::50], b, atol=2e-6 + 1e-9)

    def test_pickle_refuses_code(self):
        class Evil:
            def __reduce__(self): return (print, ("ran",))
        with tempfile.NamedTemporaryFile(suffix=".pickle") as f:
            pickle.dump(Evil(), f); f.flush()
            with self.assertRaises(pickle.UnpicklingError): safe_unpickle(f.name)

    def test_pickle_reads_arrays(self):
        with tempfile.NamedTemporaryFile(suffix=".pickle") as f:
            pickle.dump({"s": np.arange(3.0)}, f, protocol=4); f.flush()   # the datasets use the older layout
            np.testing.assert_array_equal(safe_unpickle(f.name)["s"], [0, 1, 2])

    def test_score_units(self):
        s = score([0.1, -0.1], [2.0, -2.0], 0.5)          # 0.1 N.m on 2 N.m at 0.5 N.m/A
        self.assertAlmostEqual(s["mae_pct_of_mean_ref"], 5.0); self.assertAlmostEqual(s["mae_equiv_ma"], 200.0)

    def planted(self, noise=0.0, seed=3):
        rng = np.random.default_rng(seed); t = np.arange(0, 60, 0.01)
        q = 0.8 * np.sin(1.1 * t) + 0.3 * np.sin(2.7 * t); v = np.gradient(q, t); a = np.gradient(v, t)
        i = 1.5 * np.sin(0.6 * t) + 0.5 * np.sin(3.3 * t + 1)
        z = {d: dahl(q, d) for d in ff.DELTAS}
        tau = 3 * i + 0.1 - z[0.01] * (0.4 + 0.5 * np.abs(i) + 0.2 * np.exp(-(v / 0.15) ** 2)) - 0.05 * v - 0.02 * a
        return dict(i=i, v=v, a=a, z=z, tau=tau + noise * rng.standard_normal(len(t)))

    def test_fit_recovers_planted_friction(self):
        d = self.planted(0.01); tr = np.arange(len(d["i"])) < 3000
        m = ff.fit("extended", d, tr); p = ff.params(m)
        self.assertEqual((p["dahl_travel_rad"], p["stribeck_rad_s"]), (0.01, 0.15))
        for k, x in dict(K=3, b=0.1, Fc=0.4, g=0.5, Fs=0.2, B=0.05, Jr=0.02).items():
            self.assertAlmostEqual(p[k], x, delta=0.01, msg=k)
        e = (ff.predict(m, d) - d["tau"])[~tr]; self.assertLess(np.abs(e).mean(), 0.0095)

    def test_offset_does_not_count_as_friction(self):
        # First version compared against K*i with no offset, which credited the
        # friction model with removing a plain offset. Frictionless + offset -> ~0 gain.
        d = self.planted(); d["tau"] = 3 * d["i"] + 0.5; tr = np.ones(len(d["i"]), bool)
        mae = {k: np.abs(ff.predict(ff.fit(k, d, tr), d) - d["tau"]).mean() for k in ff.NAMES}
        self.assertGreater(mae["proportional"], 0.4); self.assertLess(mae["constant"], 1e-3)

    def test_folds_never_see_their_rows(self):
        d = self.planted(); n = len(d["i"]); d["ok"] = np.ones(n, bool)
        te = np.arange(n) < n // 3; d["tau"] = np.where(te, 1e3, d["tau"])      # poison the test fold
        e = dxl.evaluate(d, [te])
        self.assertGreater(np.abs(e["extended"][te]).min(), 900)                # so it cannot have fitted it
        self.assertTrue(np.isnan(e["extended"][~te]).all())


class HandCalculations(unittest.TestCase):
    def test_bam_band_matches_algebra(self):
        # m3 while moving: friction = base + c*|ext - motor|, opposite signs, so
        # up: t = (L(1+c)+base)/(1-c)   down: t = (L(1-c)-base)/(1+c)
        try: m = bt.load("mx64", "m3")
        except ImportError: self.skipTest("vendor/bam absent")
        p = m.get_parameter_values(); c, b, L = p["load_friction_base"], p["friction_base"], 1.5
        dn, up = bt.band(m, L, 1.0)
        self.assertAlmostEqual(up, (L * (1 + c) + b) / (1 - c), places=6)
        self.assertAlmostEqual(dn, (L * (1 - c) - b) / (1 + c), places=6)

    def test_joint_conversion(self):
        # Heavy: 0.08 N.m/A x 8 = 0.64 N.m/A. 20 mA -> 12.8 mN.m = 0.148 % of 8.64 N.m.
        r = res("compare_result.json")["joints"]["heavy"]
        self.assertAlmostEqual(r["current_error_nm"], 0.0128, places=9)
        self.assertAlmostEqual(r["current_error_pct_of_load"], 0.14815, places=4)

    def test_calculated_and_delivered_torque_differ_by_efficiency(self):
        # The document once called the calculated-torque error "output torque". Finger, 2 mA:
        # 0.002 x 0.02 x 10 = 0.4 mN.m calculated; x 0.7 = 0.28 mN.m delivered; of 0.14 N.m: 0.286 % and 0.20 %.
        j = res("compare_result.json")["joints"]
        for n, calc, out in (("finger", 0.2857, 0.20), ("arm", 0.50, 0.40), ("heavy", 0.1481, 0.1333)):
            self.assertAlmostEqual(j[n]["current_error_pct_of_load"], calc, places=3)
            self.assertAlmostEqual(j[n]["current_error_delivered_pct_of_load"], out, places=3)
        self.assertAlmostEqual(j["finger"]["mA_as_pct_of_load"]["200"]["calculated"], 28.571, places=2)
        self.assertAlmostEqual(j["finger"]["mA_as_pct_of_load"]["200"]["delivered"], 20.0, places=2)

    def test_when_current_error_matters(self):
        # sqrt(r^2 + e^2) = 1.1 r gives r = 2.182 e. Heavy, 20 mA: 2.182 x 0.1481 = 0.323 %.
        r = res("compare_result.json"); t = r["leftover_friction_pct_of_load_below_which_current_adds_10pct"]
        self.assertAlmostEqual(t["heavy"]["20"]["calculated"], 0.3233, places=3)
        self.assertAlmostEqual(t["finger"]["200"]["calculated"], 62.35, places=1)
        # Finger: sqrt(4.675^2 + 4^2) / sqrt(4.675^2 + 0.4^2) = 1.311. PACT friction 0.14/0.86 - 0.14 = 22.79 mN.m: 1.015.
        g = r["total_error_growth_2_to_20_mA_pct"]
        self.assertAlmostEqual(g["finger_projected_tendon_no_friction_fit"], 31.1, delta=0.1)
        self.assertAlmostEqual(g["finger_pact_first_joint_no_friction_fit"], 1.5, delta=0.05)
        self.assertAlmostEqual(g["finger_pact_first_joint_after_typical_fit"], 5.6, delta=0.1)
        self.assertAlmostEqual(g["heavy_cable_stage"], 6.6, delta=0.1)
        # Heavy, 20 to 200 mA: 0.39 N.m taken as it stands, then as 0.39/1.96 = 0.199 N.m RMS.
        h = r["ten_times_worse_current_sensing_heavy_ak80_9"]
        self.assertAlmostEqual(h["increase_pct"], 5.2, delta=0.1); self.assertAlmostEqual(h["increase_pct_if_residual_is_read_as_rms"], 18.7, delta=0.2)

    def test_ak80_9_balance(self):
        T = 8.64; t = compare.ak80_9(T) + T
        self.assertAlmostEqual(t - 0.37 - 0.088 * t, T, places=12)
        self.assertAlmostEqual(compare.ak80_9(T), 1.2394, places=4)

    def test_efficiency_rule(self):
        # XH540 by hand: lifting 1.9965/2.87 = 0.70, lowering 2.87/4.022 = 0.71. The symmetric rule holds.
        for m, e in res("compare_result.json")["servo_efficiency"].items():
            self.assertLess(abs(e["lifting"] - e["lowering"]), 0.03, m); self.assertTrue(0.55 < e["lifting"] < 0.75, m)

    def test_tendon_projection(self):
        # 0.14 N.m / 35 mm = 4 N; 0.08238 + 0.0128*4 = 0.13358 N; x 35 mm = 4.6753 mN.m
        self.assertAlmostEqual(compare.raven_tendon(0.14), 0.0046753, places=7)


@unittest.skipUnless(have("dxl-bench/servo_bench_logs.zip"), "download absent")
class Bench(unittest.TestCase):
    def test_archive_holds_a_non_json_file(self):          # chk.py once parsed a CAD file as a log
        with zipfile.ZipFile(dxl.ZIP) as z: self.assertTrue(any(n.endswith(".step") for n in z.namelist()))

    def test_gravity_reference_by_hand(self):
        logs, _ = dxl.load("xm540"); r = max(logs, key=lambda x: x["meta"]["grav"])
        with zipfile.ZipFile(dxl.ZIP) as z: d = json.loads(z.read(r["meta"]["file"]))
        ma = d.get("arm_mass", d.get("arm-mass"))
        self.assertAlmostEqual(r["meta"]["grav"], (d["mass"] + ma / 2) * 9.80665 * d["length"], places=9)

    def test_headlines(self):
        r = res("dxl_result.json")
        for m, base, left in (("xm430", 0.303, 0.236), ("xm540", 0.434, 0.229), ("xh540", 0.321, 0.157)):
            u = r[m]["unseen_trajectory_type"]
            self.assertAlmostEqual(u["constant"]["all"]["mae_nm"], base, delta=0.005)
            self.assertAlmostEqual(u["extended"]["all"]["mae_nm"], left, delta=0.005)

    def test_own_constant_error_is_not_the_fitted_line(self):
        # The document once gave the fitted-line error as "from current alone". The line has
        # already absorbed part of the friction, so the motor's own constant must miss by more.
        r = res("dxl_result.json"); c = res("compare_result.json")["joints"]["arm"]["transmissions"]
        for m, nm, pct in (("xm430", 0.492, 49.4), ("xm540", 0.827, 73.1), ("xh540", 0.474, 43.2)):
            own = r[m]["ideal_motor_ke_times_i"]["all"]; line = r[m]["unseen_trajectory_type"]["constant"]["all"]
            self.assertAlmostEqual(own["mae_nm"], nm, delta=0.005); self.assertAlmostEqual(own["mae_pct_of_mean_ref"], pct, delta=0.5)
            self.assertGreater(own["mae_nm"], 1.4 * line["mae_nm"])
            if m != "xm430":
                k = next(x for x in c if m.upper() in x); self.assertAlmostEqual(c[k]["friction_nm"], own["mae_nm"], places=5)

    def test_volts_and_torque_agree_on_the_motor(self):
        # ke from volts and speed only; K from torque only. SI: they should match.
        r = res("dxl_result.json")
        for m in ("xm430", "xm540", "xh540"):
            self.assertLess(abs(r[m]["voltage_check"]["all"]["ke_output_vs_rad"] / r[m]["K_nm_per_a"] - 1), 0.10)


@unittest.skipUnless(have("ergocub"), "download absent")
class Harmonic(unittest.TestCase):
    def test_yaw_false_torque_by_hand(self):
        y = res("ergocub_result.json")["hip_yaw_100to1"]
        self.assertAlmostEqual(y["left"]["false_torque_nm"][1], 0.047 * 100 * 0.867385, delta=1e-3)
        self.assertLess(y["left"]["true_torque_abs_max_nm"], 0.1)
        self.assertGreater(y["left"]["direction_dependent_nm"][0], 3 * y["left"]["angle_dependent_nm_abs_max"])

    def test_download_hashes(self):
        self.assertEqual(library.verify(quiet=True), [])


if __name__ == "__main__":
    unittest.main()
