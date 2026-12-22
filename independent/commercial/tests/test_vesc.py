# SPDX-License-Identifier: GPL-3.0-or-later
"""Real VESC firmware (vedderb/bldc) against hand calculations. OUR SIMULATION of the motor.

    cd independent/commercial && bin/light adapters/vesc/build.sh
    bin/light python3 -m unittest tests.test_vesc -v

Each test states its formula and tolerance. Every case runs in its own process."""
import importlib.util, json, math, subprocess, sys, unittest
from pathlib import Path

TOP = Path(__file__).resolve().parents[1]
A = TOP / "adapters" / "vesc"
sys.path.insert(0, str(A)); sys.path.insert(0, str(TOP))
if not (TOP / "build" / "vesc" / "libvesc.so").exists():
    subprocess.run([str(A / "build.sh")], check=True, stdout=subprocess.DEVNULL)
_s = importlib.util.spec_from_file_location("vesc_characterise", A / "characterise.py")
ch = importlib.util.module_from_spec(_s); _s.loader.exec_module(ch)
from bench import bm
RE = json.loads((A / "recheck.json").read_text())


def bench(iq=10, w=0., speed_cmd_t=.05, f_zv=30000, opts=None, more=None, lib="libvesc", motor="H", bw=1100):
    base = {"config": {"current_bw_hz": bw}, "board": {"pwm_hz": f_zv / 2}, "options": {"f_zv": f_zv, **(opts or {})},
            "windows": [{"t0": .2, "t1": .3}], "commands": [{"t": speed_cmd_t, "mode": "current", "iq_a": iq}]}
    return bm.run(bm.case(lib, motor, speed=w, iq=iq, duration=.3, more=bm.merge(base, more)))


class Vendor(unittest.TestCase):
    def test_sources_untouched(self):
        v = str(TOP / "vendor" / "bldc")
        self.assertEqual(subprocess.run(["git", "-C", v, "status", "--porcelain"], capture_output=True, text=True).stdout, "")
        self.assertTrue(subprocess.run(["git", "-C", v, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.startswith("87253a99"))

    def test_board_numbers(self):
        # 3.3 V / 4095 / 0.5 mohm / 20 = 80.6 mA per code; 360 ns asked -> 60 counts of 168 MHz.
        b = ch.run("board_case")
        self.assertAlmostEqual(b["lsb_ma"], 3300 / 4095 / .0005 / 20, delta=.01)
        self.assertAlmostEqual(b["dead_ns"], 60 / .168, delta=.1)
        self.assertEqual(b["pwm_hz"], 15000)


class Current(unittest.TestCase):
    def test_gain_rule(self):
        # kp = L*w, ki = R*w with w = 1/1000 us (conf_general.c). 0.1 %.
        r = ch.run("step_case")
        self.assertAlmostEqual(r["kp"], 20e-6 * 1000, delta=2e-5); self.assertAlmostEqual(r["ki"], .05 * 1000, delta=.05)

    def test_step_matches_written_out_loop(self):
        # Same PI law on an R-L load written out by hand; 63 % time within 2 %, overshoot within 0.03.
        # The rig always loads the duty after half a period. At f_zv 60000 that is quicker than the vendor's 25 us
        # calculation allows, so that case checks the arithmetic only; Delay below holds the realistic numbers.
        for kw in (dict(), dict(bw=1000), dict(bw=2000), dict(bw=2000, sample_mode=1), dict(bw=2000, f_zv=60000)):
            with self.subTest(**kw):
                r = ch.run("step_case", **kw)
                self.assertAlmostEqual(r["t63_us"] / r["model_t63_us"], 1, delta=.02)
                self.assertAlmostEqual(r["overshoot"], r["model_overshoot"], delta=.03)

    def test_control_rate_is_clamped_at_30_khz(self):
        self.assertEqual(max(r["control_hz"] for r in ch.run("rates_case")), 30000)

    def test_5ma_is_ignored_by_default(self):
        # cc_min_current = 0.05 A: below it the bridge stays off.
        r = ch.run("low_case", amps=[.005, .1], angles=2)["rows"]
        self.assertEqual(r[0]["bridge_on"], 0); self.assertAlmostEqual(r[0]["mean_err_ma"], -5, delta=1e-6)
        self.assertEqual(r[1]["bridge_on"], 1); self.assertLess(abs(r[1]["mean_err_ma"]), 5)

    def test_small_current_starts_late_not_never(self):
        # Integrator climbs over the dead-time voltage: t = td*Vbus*fpwm*(2/sqrt 3)/(ki*i). 15 %.
        for iq in (.005, .02):
            r = ch.run("start_case", iq=iq)
            self.assertAlmostEqual(r["seconds"] / r["hand_s"], 1, delta=.15)
            self.assertAlmostEqual(r["final_a"], iq, delta=.001)

    def test_dead_time_error_grows_with_speed(self):
        # Late rising edges put the sample td/2 off the ripple centre: error = td/2 * w_e*flux / L. 10 %.
        w = 192; hand = 357.1e-9 / 2 * w * .08 / 1.5 / 16e-6
        for f in (30000, 60000):
            e = [bench(w=w, f_zv=f, more={"bridge": {"deadtime_s": d}}).win()["iq"] for d in (0, 357.142857e-9)]
            self.assertAlmostEqual((e[0] - e[1]) / hand, 1, delta=.10)


class Delay(unittest.TestCase):
    """Correction: we reported 1.5 kHz and 77 degrees at 30 kHz PWM, with the duty loaded after 16.7 us."""
    def test_longer_delay_costs_phase_as_calculated(self):
        # Half a period more: 360 x crossover x 16.7 us = 6.9 degrees less margin; 0.5 degree.
        a, b = (RE["delay"][f"30 kHz PWM, duty after {n} period"] for n in ("half a", "a full"))
        self.assertAlmostEqual(a["phase_margin_deg"] - b["phase_margin_deg"], 360 * a["crossover_hz"] / 60000, delta=.5)
        self.assertAlmostEqual(b["bw_3db_hz"] / 2014, 1, delta=.05)      # replication/loop formula, written separately
        self.assertAlmostEqual(b["bw_3db_hz"] / RE["delay"]["15 kHz PWM, V0+V7"]["bw_3db_hz"], 1, delta=.02)     # same delay, same loop rate

    def test_option_moves_the_duty_by_half_a_period(self):
        # The first voltage change after a command step arrives 1/60000 s later; one trace row is 1/60000 s.
        t = []
        for n in (1, 2):
            c = [{"t": 0, "mode": "current", "iq_a": 5}, {"t": .1, "mode": "current", "iq_a": 15}]
            r = bm.run(bm.case("libvesc", "H", duration=.102, more={"commands": c, "config": {"current_bw_hz": 1100}, "sense": {"noise_codes": 0}, "options": {"f_zv": 60000, "latch_halves": n}}), trace=True)
            self.assertTrue(r.ok, r.err); k = max(range(len(r.tr["t"])), key=lambda i: r.tr["t"][i] >= .1); d = r.tr["da"] - r.tr["db"]
            t.append(next(r.tr["t"][i] for i in range(k, len(d)) if abs(d[i] - d[k - 2]) > .02))
        self.assertAlmostEqual(t[1] - t[0], 1 / 60000, delta=2e-6)

    def test_little_gets_through_around_zero_current(self):
        z = RE["zero"]
        for c in "14":
            self.assertIsNone(z[f"default, on 0 A, {c} nF"]["bw_3db_hz"]); self.assertLess(z[f"default, on 0 A, {c} nF"]["peak_gain"], .4)
            self.assertGreater(z[f"default, on 12 A, {c} nF"]["bw_3db_hz"], 150); self.assertLess(z[f"1100 Hz, on 0 A, {c} nF"]["bw_3db_hz"], 200)


class Noise(unittest.TestCase):
    """Correction: 5 mA passes were quoted at an assumed 0.6 counts only."""
    def test_wander_by_hand(self):
        for k, x in RE["wander"].items():
            with self.subTest(k): self.assertAlmostEqual(x["wander_ma"] / x["hand_ma"], 1, delta=.2)

    def test_5ma_needs_quiet_electronics(self):
        n = lambda codes: sum(x["passed"] for k, x in RE["steps"].items() if k.startswith("motor P") and k.endswith(f" {codes} counts"))
        self.assertEqual([n(c) for c in (.6, 2.06, 2.93)], [6, 3, 0])


class Frames(unittest.TestCase):
    def test_all_wirings_and_directions(self):
        # Torque = Kt * iq = 0.0525 Nm at 1 A whatever the wiring; 2 %.
        for r in ch.run("frames_case"):
            with self.subTest(swap=r["swap"], sign=r["sign"]):
                self.assertAlmostEqual(r["torque"], .0525, delta=.00105)
                self.assertAlmostEqual(math.remainder(r["pos"] - .4, 2 * math.pi), 0, delta=.02)
                self.assertAlmostEqual(r["vel"], 250, delta=5)

    def test_no_impedance_or_d_axis_command(self):
        m = ch.run("modes_case"); self.assertEqual((m["IMPEDANCE"], m["CURRENT with id"], m["POSITION"]), (-1, -1, 0))


class Position(unittest.TestCase):
    def test_stiffness_equals_kp(self):
        # Deflection = load / kp when stable; 2 %.
        r = ch.run("stiffness_case", kp=20, kd=.06, pid=10000)
        self.assertTrue(r["stable"]); self.assertAlmostEqual(r["stiffness"] / 20, 1, delta=.02)

    def test_default_1khz_rate_limits_stiffness(self):
        self.assertFalse(ch.run("stiffness_case", kp=20, kd=.06, pid=1000)["stable"])


class Faults(unittest.TestCase):
    def test_overcurrent_coasts_then_restarts(self):
        r = ch.run("overcurrent_case")
        self.assertEqual(r["fault"], 4); self.assertLessEqual(r["cross_to_off_us"], 2e6 / 15000)
        self.assertGreater(r["restarts"], 0); self.assertAlmostEqual(r["off_for_ms"], 500, delta=25)

    def test_overvoltage_integrator(self):
        # Excess volts are summed per control sample; trip above 5 % of the limit. Within 2 samples of 66.7 us.
        r = ch.run("overvoltage_case")
        self.assertEqual(r["fault"], 1); self.assertAlmostEqual(r["trip_us"] / 66.7, r["samples_expected"], delta=2)

    def test_encoder_loss_takes_51_ms(self):
        # 1 s error average reaches 5 %: -ln(0.95) s = 51.3 ms. 3 %. Torque reverses before the trip.
        r = ch.run("encoder_case")
        self.assertEqual(r["fault"], 11); self.assertAlmostEqual(r["trip_ms"] / r["expected_ms"], 1, delta=.03)
        self.assertLess(r["torque_min"], -.9 * r["torque_before"]); self.assertEqual(r["on_after"], 0)

    def turned(self, erpm, fault, iq=5, check=0, dur=1., **more):
        c = {"commands": [{"t": .05, "mode": "current", "iq_a": iq}], "faults": [{"t": .3, **fault}], "options": {"additional_faults": check}}
        r = bm.run(bm.case("libvesc", "H", speed=erpm / 7 * math.tau / 60, duration=dur, more=bm.merge(c, more)), trace=True); self.assertTrue(r.ok, r.err); return r

    def test_wrong_but_well_formed_encoder_is_not_noticed(self):
        # Correction: we described only a failed check code. Half an electrical turn of slip multiplies torque by cos(180) = -1.
        slip = {"type": "enc_jump", "value": math.pi / 7}
        r = self.turned(2500, slip); self.assertEqual(r["tele_fault"], 0)
        self.assertAlmostEqual(r.tr["iq"][-200:].mean(), -5, delta=.2); self.assertAlmostEqual(r.tr["tele_iq"][-200:].mean(), 5, delta=.2)
        self.assertEqual(self.turned(2500, {"type": "enc_freeze"})["tele_fault"], 0)
        self.assertEqual(self.turned(2500, {"type": "enc_drop"}, encoder={"drop_word": "zero", "drop_silent": 1})["tele_fault"], 0)

    def test_optional_slip_check(self):
        # encoder/encoder.c:817-841: gap above 15 degrees for more than 500 ms, above 1.1 x 1500 electrical rpm. Never sees a freeze.
        slip = {"type": "enc_jump", "value": math.pi / 7}
        r = self.turned(2500, slip, check=1); self.assertEqual(r["tele_fault"], 30); self.assertAlmostEqual(1e3 * (r["tele_fault_t"] - .3), 501, delta=3)
        self.assertEqual(self.turned(1000, slip, check=1)["tele_fault"], 0); self.assertEqual(self.turned(2500, {"type": "enc_freeze"}, check=1)["tele_fault"], 0)

    def test_dead_current_channel_triples_the_current(self):
        # The loop sees 1/3 of the current at the worst angle. 10 A asked: 30 A, no fault. 30 A asked: 90 A, unbalance fault 18.
        for iq, code in ((10, 0), (30, 18)):
            r = self.turned(5 * 7 * 60 / math.tau, {"type": "gain_step", "ch": 0, "value": 0}, iq=iq, dur=1.3)
            self.assertAlmostEqual(max(map(math.hypot, r.tr["id"], r.tr["iq"])), 3 * iq, delta=1.5); self.assertEqual(r["tele_fault"], code)

    def test_command_timeout_coasts(self):
        r = ch.run("timeout_case")     # 100 ms plus up to one 10 ms check, plus a little decay
        self.assertGreaterEqual(r["torque_gone_ms"], 99); self.assertLessEqual(r["torque_gone_ms"], 113)
        self.assertEqual(r["bridge_off"], 0); self.assertTrue(r["recovers"])

    def test_temperature_derating(self):
        r = ch.run("temp_case", t=82); self.assertAlmostEqual(r["limit_now"] / r["hand_limit"], 1, delta=.02)


class Regressions(unittest.TestCase):
    """Failures met while building the adapter, kept small."""
    def test_switch_on_into_turning_motor(self):
        # Without phase-divider readings the integrator starts at 0 V against 10.2 V EMF and the
        # 90 A limit trips. That was an adapter gap, not a VESC fault.
        r = [bench(iq=2, w=192, bw=0, opts={"emf_sense": e}) for e in (0, 1)]
        self.assertEqual(r[0]["tele_fault"], 4); self.assertEqual(r[1]["tele_fault"], 0); self.assertLess(r[1]["i_peak_a"], 15)

    def test_same_with_true_divider_readings(self):
        r = ch.run("catch_case"); self.assertEqual(r["fault"], 0); self.assertLess(r["peak_a"], 5)

    def test_null_pointer_store_is_the_vendors(self):
        # mcpwm_foc.c:2078 passes null results to :2048. Skipped by port_null_guard, counted here.
        self.assertGreater(ch.run("detect_case", name="res_ind")["null_stores"], 0)
