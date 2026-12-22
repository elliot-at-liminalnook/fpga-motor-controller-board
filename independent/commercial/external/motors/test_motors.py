"""Known-answer tests for every method, then checks of the stored results.
Run: ../../bin/light python3 -B -m unittest -v test_motors
SPDX-License-Identifier: MIT"""
import json
import math
import unittest
import numpy as np
import cogging
import deadtime
import saturation
import thermal
import u8
from paths import HERE, RAW

R = json.loads((HERE / "results.json").read_text())


class Methods(unittest.TestCase):
    """Synthetic inputs with answers worked out by hand. No download needed."""

    def test_commutation_angle_recovered(self):
        I = np.array([5., 10., 20.])
        E, Z, miss = u8.intercept(I, 2.9 * np.exp(1j * math.radians(30)) + (.08 + .05j) * I)
        self.assertAlmostEqual(math.degrees(np.angle(E)), 30, 9)
        self.assertAlmostEqual(Z.real, .08, 9)
        self.assertLess(miss, 1e-9)

    def test_saliency_hand_point(self):
        # Lq 45 uH, Ld 15 uH, 20 A, flux 2.7 mWb, lag 30 deg.
        # cos30 * (1 - 30e-6*20*0.5/2.7e-3) = 0.8660 * 0.8889 = 0.7698
        rows = [dict(lag_deg=d, L_uH=45 - 30 * math.sin(math.radians(d)) ** 2, E_open=2 * math.pi * 100 * 2.7e-3,
                     hz=100, Nm_at_20A=1., R=.08) for d in (0, 15, 30, 50)]
        s = u8.saliency(rows, 20)
        self.assertAlmostEqual(s["Ld_uH"], 15, 6)
        self.assertAlmostEqual(s["salient"][2], .7698, 4)
        self.assertAlmostEqual(s["nonsalient"][2], .8660, 4)
        # 2 pi 100 * 30e-6 * sin30 cos30 = 8.162 milliohm
        self.assertAlmostEqual(s["R_drop_predicted_mohm"][2], 8.162, 2)

    def test_spectrum_with_speed_wander(self):
        t = np.arange(120000) / u8.FS
        p = 2 * np.pi * 525 * t + 1.5 * np.sin(2 * np.pi * 25 * t)
        v = np.gradient(p) * u8.FS * 2.67e-3 * (np.exp(1j * p) + .025 * np.exp(-5j * p) + .02 * np.exp(13j * p))
        s = u8.spectrum(v, 1500)
        self.assertAlmostEqual(s["psi_mWb"], 2.67, 2)
        self.assertAlmostEqual(s["h-5"], 2.5, 1)
        self.assertAlmostEqual(s["h+13"], 2.0, 1)
        self.assertLess(s["h+7"], .1)

    def test_floating_neutral_staircase(self):
        # Phase errors +1,-1,-1 V average to -1/3 V, leaving +4/3,-2/3,-2/3.
        q = deadtime.model((1., 1., 0.), deadtime.SHAPES["sign"], np.array([[10., -5., -5.]]), np.zeros((1, 3)))
        np.testing.assert_allclose(q, [[4 / 3, -2 / 3, -2 / 3]])

    def test_voltage_error_recovered(self):
        th = np.linspace(0, 2 * np.pi, 400)
        sets = [(i := a * deadtime.star(np.cos(th), np.sin(th)), None, 0 * i) for a in (2, 15, 60)]
        f = deadtime.SHAPES["tanh"]
        sets = [(i, deadtime.model((3.4, 9., .012), f, i, e), e) for i, _, e in sets]
        np.testing.assert_allclose(deadtime.fit(sets, f), (3.4, 9., .012), rtol=1e-4)
        self.assertGreater(deadtime.rms(deadtime.fit(sets, deadtime.SHAPES["sign"]), deadtime.SHAPES["sign"], sets), .3)

    def test_cooling_constant(self):
        t = np.arange(0, 5400, 2.)
        T = np.round(25 + 40 * np.exp(-t / 4000))         # whole degrees, like the robot log
        self.assertAlmostEqual(thermal.cooling(t, T, 25.)[0][0][1] / 4000, 1, 2)

    def test_known_failure_whole_record_harmonic(self):
        # Seen on real 1500 rpm data: a fixed-frequency average over 3 s cancels when speed wanders.
        # Phase wander of amplitude 1.5 rad leaves J0(1.5) = 0.512 of the true fundamental.
        t = np.arange(120000) / u8.FS
        p = 2 * np.pi * 525 * t + 1.5 * np.sin(2 * np.pi * 25 * t)
        self.assertAlmostEqual(abs(np.exp(1j * p - 2j * np.pi * 525 * t).mean()), .512, 2)

    def test_known_failure_cooling_bound(self):
        # Seen on the Go2 logs: a 900 s ceiling returned 900 s, not an answer. Real joints need far more.
        self.assertGreater(min(f["tau_s"] for f in R["thermal"]["go2"]["fits"]), 900)
        self.assertLess(max(f["tau_s"] for f in R["thermal"]["go2"]["fits"]), 4e4)

    def test_rotor_lag(self):
        # Winding held at 20 C, magnet from 80 C, one time constant: 20 + 60/e = 42.07
        self.assertAlmostEqual(thermal.follow(np.full(2001, 20.), 80., 1000.)[2000], 42.07, 1)

    def test_magnet_coefficient(self):
        g = np.random.default_rng(1)
        n = 4000
        i, q, pm, sw, w = (g.uniform(*b, n) for b in ((-150, 0), (-150, 150), (20, 110), (20, 130), (1500, 5000)))
        psi = .056 * (1 - .0011 * (pm - 60)) + 2e-4 * i + .02 * q / w
        c = np.linalg.lstsq(thermal.flux_design(i, q, pm, sw, w), psi, rcond=None)[0]
        self.assertAlmostEqual(c[-4] / c[0], -.11, 5)      # percent per kelvin

    def test_digitiser(self):
        im = np.full((496, 1022, 3), 255, np.uint8)
        p = cogging.PLOTS["20200815-pre-fix-torque-ripple.png"]
        for c in range(170, 889):
            turn = (c - 169) / 660 * 60000 / 65536
            im[int(round(267.5 - 3737.5 * .012 * math.sin(2 * math.pi * 14 * turn))), c] = (31, 119, 180)
        k, a = cogging.orders(*cogging.trace(im, p), 90)
        self.assertEqual(k[np.argmax(a)], 14)
        self.assertAlmostEqual(a.max(), .012, 3)

    def test_saturation_hand_value(self):
        # be8108: kt 8.3/135 = .061481. 20.5 A linear = 1.26037.
        # 1.0255*log2(1+37.33*.04212) = 1.0255*1.36407 = 1.39885. Sum 2.65922 / 3.55547 = .7479
        self.assertAlmostEqual(saturation.kept("be8108", 57.83), .7479, 3)


    def test_bench_form_recovered(self):
        I = np.arange(2., 61., 2.)
        r = saturation.bench_form(I, .08 * I / (1 + (I / 95) ** 2))
        self.assertAlmostEqual(r["flux_half_a"], 95, 3)


class Findings(unittest.TestCase):
    """Fail if a stored number stops supporting the sentence in EVIDENCE-MOTORS.md."""

    def test_generated_voltage_agrees_two_ways(self):
        for r in R["u8"]["angle"]["rows"]:
            self.assertLess(abs(r["E"] / r["E_open"] - 1), .035)

    def test_low_current_torque_hand_check(self):
        # 1.5 * 21 pairs * 2.675 mWb * cos(11.95 deg) = .0824 N m/A, against the transducer
        kt = 1.5 * 21 * 2.675e-3 * math.cos(math.radians(R["u8"]["angle"]["rows"][0]["lag_deg"]))
        self.assertLess(abs(R["u8"]["saturation"]["kt_low"] / kt - 1), .04)

    def test_angle_lag_is_a_delay(self):
        a = R["u8"]["angle"]
        self.assertTrue(350 < a["delay_us"] < 420)
        self.assertLess(a["worst_line_miss_deg"], .5)

    def test_saliency_explains_torque_loss(self):
        s = R["u8"]["angle"]["saliency"]
        m, a, b = (np.array(s[k]) for k in ("measured", "salient", "nonsalient"))
        self.assertLess(abs(a - m).max(), .035)
        self.assertGreater(abs(b - m).max(), .10)
        # The in-phase voltage falls the right way but only about 60% as far, so losses remain unexplained.
        share = np.array(s["R_drop_measured_mohm"][2:]) / np.array(s["R_drop_predicted_mohm"][2:])
        self.assertTrue(((share > .5) & (share < .8)).all(), share)

    def test_saturation(self):
        s = R["u8"]["saturation"]
        self.assertTrue(19 < s["loss_at_50_pct"] < 23)
        self.assertGreater(s["held_error_pct"]["line"], 10 * s["held_error_pct"]["log"])

    def test_step_shaped_error_is_wrong(self):
        s = R["deadtime"]["shapes"]
        self.assertGreater(s["sign"]["held_rms_V"], 2.5 * s["tanh"]["held_rms_V"])
        # hand: 200 V * 10 kHz * 1.683 us = 3.37 V
        self.assertAlmostEqual(200 * 1e4 * R["deadtime"]["equivalent_time_us"] * 1e-6, s["tanh"]["dv_V"], 2)

    def test_magnet_cooling_and_pulse(self):
        m = R["thermal"]["magnet"]
        self.assertTrue(all(-.12 < x < -.09 for x in m["pct_per_K"]))
        self.assertTrue(all(b > a for a, b in zip(m["held_rms_pct"], m["held_rms_without_magnet_pct"])))
        self.assertGreater(min(R["thermal"]["go2"]["median_tau_s"].values()), 3 * 1115)
        # hand at 50 A: 338.8 W * 3.5 s / 20.1 K = 59 J/K
        p = R["u8"]["pulse"]
        self.assertLess(abs(p["loss_W"][-1] * 3.5 / p["rise_K"][-1] / p["J_per_K"] - 1), .06)

    def test_digitised_plots_match_printed_statistics(self):
        for v in R["cogging"].values():
            self.assertLess(abs(v["sd_Nm"] - v["printed_sd"]), .0011)
            self.assertLess(abs(v["pp_Nm"] / v["printed_pp"] - 1), .08)

    @unittest.skipUnless((RAW / "u8-dyno").exists(), "raw files not downloaded")
    def test_raw_replay(self):
        self.assertAlmostEqual(u8.angle_sweep()["delay_us"], R["u8"]["angle"]["delay_us"], 1)
        self.assertAlmostEqual(deadtime.run()["shapes"]["tanh"]["dv_V"], R["deadtime"]["shapes"]["tanh"]["dv_V"], 3)


if __name__ == "__main__":
    unittest.main()
