#!/usr/bin/env python3
"""Checks on the moteus firmware emulator measurements.

    bin/light python3 -B -m unittest tests/test_emulator.py -v   (about 25 s)

Three kinds: the setup is what we say it is, the results agree with hand
calculations and with the vendor's published hardware numbers, and each fault
found keeps its known answer. Needs the build described in emulator/README.md;
without it the live tests are skipped and say so, the stored ones still run.
"""
import json
import math
import pathlib
import re
import subprocess
import unittest

BASE = pathlib.Path(__file__).resolve().parent.parent
VENDOR = BASE / "vendor/moteus"
RESULTS = BASE / "emulator/results"
ELF = BASE / "build/firmware/moteus.elf"
PROBE = BASE / "build/emu-target/release/probe"
OURS = BASE / "build/emu-target/release/emulator"
THEIRS = BASE / "build/firmware/vendor-emulator"

HZ = 170e6
# The simulated motor, vendor/moteus/fw/test/spmsm_motor_simulator.h:27-52.
KT = 8.3 / 304.0        # Nm per peak phase ampere
R = 0.047               # phase resistance, ohm
J = 5.6e-5              # kg m^2
B = 3e-5                # Nm s/rad
KD = 0.05               # firmware default, Nm per rev/s
LOAD = 0.1              # Nm


def rows(name, **match):
    out = [json.loads(line) for line in (RESULTS / f"{name}.jsonl").read_text().splitlines()]
    return [r for r in out if all(r.get(k) == v for k, v in match.items())]


def one(name, **match):
    found = rows(name, **match)
    assert len(found) == 1, (name, match, len(found))
    return found[0]


def built(*paths):
    missing = [str(p) for p in paths if not p.exists()]
    return unittest.skipIf(missing, f"not built: {missing}")


class Setup(unittest.TestCase):
    def test_vendor_tree_untouched(self):
        lock = dict(line.split()[0:3:2] for line in (BASE / "vendor.lock").read_text().splitlines()
                    if not line.startswith("#"))
        git = lambda *a: subprocess.check_output(["git", "-C", VENDOR, *a], text=True).strip()
        self.assertEqual(git("rev-parse", "HEAD"), lock["moteus"])
        self.assertEqual(git("status", "--porcelain", "--ignored"), "")

    def test_no_measurement_failed(self):
        for path in RESULTS.glob("*.jsonl"):
            for line in path.read_text().splitlines():
                self.assertNotEqual(json.loads(line)["kind"], "error", line[:300])

    def test_every_dependency_has_a_hash_and_an_origin(self):
        table = [line.split("\t")
                 for line in (BASE / "emulator/dependencies.tsv").read_text().splitlines()
                 if not line.startswith("#")][1:]
        self.assertGreater(len(table), 50)
        for name, _, sha, size in table:
            self.assertRegex(sha, r"^[0-9a-f]{64}$")
            self.assertNotEqual(name, "?")
            self.assertLess(int(size), 500_000_000)

    @built(OURS, THEIRS, ELF)
    def test_instrumented_emulator_equals_vendor_binary(self):
        """With nothing injected, our copy must print exactly what theirs does."""
        args = ["--board=n1", "--motor", ELF, "300", "conf set motor.poles 14",
                "conf set motor.resistance_ohm 0.047", "conf set motor.Kv 304",
                "conf set servopos.position_min nan", "conf set servopos.position_max nan",
                "d pos nan 2 nan", "1500"]
        a, b = (subprocess.check_output([tool, *args]) for tool in (THEIRS, OURS))
        self.assertIn(b"final_timer", a)
        self.assertEqual(a, b)

    @built(PROBE, ELF)
    def test_results_reproduce(self):
        out = subprocess.check_output([PROBE, ELF, "c1", "0", "gate"], text=True)
        live = [json.loads(line) for line in out.splitlines()]
        stored = [{k: v for k, v in r.items() if k not in ("firmware", "pwm_arg")}
                  for r in rows("gate", board="moteus-c1")]
        self.assertEqual(live, stored)


class Timing(unittest.TestCase):
    def test_period_by_hand(self):
        for r in rows("timing"):
            pwm = r["pwm_arg"] or {"moteus-c1": 30000, "moteus-n1": 20000,
                                   "moteus-x1": 15000}[r["board"]]
            by_hand = HZ / pwm * (2 if pwm > 30000 else 1)
            self.assertLessEqual(abs(r["period_cycles"] - by_hand), 4)

    def test_agrees_with_the_vendors_own_expectations(self):
        """EXPECTED in fw/emulator/tests/modes_test.rs, with its tolerances."""
        text = (VENDOR / "fw/emulator/tests/modes_test.rs").read_text()
        names = {"position": "position hold", "trajectory": "trajectory",
                 "velocity": "constant velocity", "loaded": "hold against 0.1 Nm",
                 "field weakening enabled": "trajectory, field weakening enabled",
                 "field weakening enabled, jerk": "jerk limited, field weakening enabled",
                 "field weakening": "field weakening active"}
        checked = 0
        for board in ["moteus-c1", "moteus-n1", "moteus-x1"]:
            block = text.split(f'"{board}",')[1].split("],")[0]
            for name, value in re.findall(r'\("([^"]+)", (\d+)\)', block):
                if name in names:
                    ours = one("timing", firmware="pinned", board=board, pwm_arg=0,
                               mode_name=names[name])["final_timer"]["max"]
                    self.assertLessEqual(ours, int(value) + 25, (board, name))
                    self.assertGreaterEqual(ours, int(value) - 60, (board, name))
                    checked += 1
        self.assertEqual(checked, 21)

    def test_agrees_with_published_hardware(self):
        """Vendor's x1 readings (fw/emulator/README.md) against release 1.2.1.

        The readings are for a firmware close to the 1.2 release, not for the
        pinned commit, whose control interrupt is about 200 cycles shorter.
        """
        published = {"idle": 2183, "position hold": 3493, "trajectory": 3668,
                     "trajectory, field weakening enabled": 3907}
        for mode, cycles in published.items():
            r = one("timing", firmware="release-1.2.1", board="moteus-x1", mode_name=mode)
            self.assertLess(abs(r["final_timer"]["p50"] / cycles - 1), 0.01, mode)
            pinned = one("timing", firmware="pinned", board="moteus-x1", pwm_arg=0, mode_name=mode)
            self.assertLess(pinned["final_timer"]["p50"], 0.97 * cycles, mode)

    def test_background_time_by_hand(self):
        """Interrupt plus background must fill the period, less entry costs.

        The background figure is a mean and the interrupt figures are
        percentiles, and jerk limited motion has two lengths of interrupt, so
        the mean interrupt is only known to lie between the shortest and longest.
        """
        for r in rows("timing"):
            free = r["period_cycles"] - r["background_cycles_per_period"]
            self.assertGreater(free - r["isr_cycles"]["min"], 0, r["mode_name"])
            self.assertLess(free - r["isr_cycles"]["max"], 330, r["mode_name"])

    def test_above_30_khz_the_budget_is_one_and_a_half_pwm_periods(self):
        """Found here: past it the control rate falls to 2/3 and nothing reports it.

        The timer interrupt is masked while the control step runs. It then sees
        only the latest end of count, so a step longer than 1.5 PWM periods
        loses a top of count (fw/bldc_servo.cc:764-797,853) and the control step
        runs every third PWM period instead of every second.
        """
        for board in ["moteus-c1", "moteus-n1", "moteus-x1"]:
            steps = rows("margin", board=board, pwm_arg=60000)
            budget = 3 * steps[0]["arr"]
            good, bad = steps[-2], steps[-1]
            self.assertAlmostEqual(good["rate_kept"], 1.0, delta=0.001)
            self.assertLess(good["isr_cycles_max"], budget)
            self.assertLess(bad["rate_kept"], 0.95)
            self.assertGreaterEqual(bad["rate_kept"], 2 / 3 - 0.001)
            self.assertGreater(bad["isr_cycles_max"], budget - 40)
            self.assertEqual((bad["mode"], bad["fault"]), (10, 0))

    def test_command_latency(self):
        """No command may be lost, and none can beat one control step."""
        for r in rows("latency"):
            self.assertEqual(r["missed"], 0)
            self.assertEqual(r["frame_to_duty_effect"]["n"], 300)
            self.assertGreater(r["frame_to_duty_effect"]["min"],
                               r["frame_to_duty_write"]["min"])
            self.assertGreater(r["frame_to_duty_write"]["min"], 3180)

    def test_duty_write_against_half_period(self):
        """c1 at 30 kHz misses the mid-period update; n1 and x1 defaults make it."""
        for r in rows("timing", firmware="pinned", pwm_arg=0, mode=10):
            late = r["duty_write_after_sample"]["max"] > r["arr"]
            self.assertEqual(late, r["board"] == "moteus-c1", r["mode_name"])

    @built(THEIRS, ELF)
    def test_raw_current_mode_makes_the_half_period(self):
        """Correction: the README once gave two half periods for every c1 mode.

        The duty write precedes final_timer, so a final_timer under 2833 cycles
        proves the duty loads at the middle of the period. Position mode is later.
        """
        half = HZ / 30000 / 2
        for command, early in [("d dq 0 1", True), ("d pos nan 0 nan", False)]:
            text = subprocess.check_output(
                [THEIRS, "--board=c1", "--motor", ELF, "300", "conf set motor.poles 14",
                 "conf set motor.resistance_ohm 0.047", "conf set motor.Kv 304", command, "1500"],
                text=True)
            low, high = map(int, re.findall(r"final_timer: min=(\d+) max=(\d+)", text)[-1])
            if early:
                self.assertLess(high, half)
            else:
                self.assertGreater(low - 105, half)

    def test_duty_write_at_60_khz(self):
        """Same code, same cycles: the write must land where 30 kHz puts it.

        The probe times it from the nearest top of count, one PWM period late.
        """
        for board in ["moteus-c1", "moteus-n1", "moteus-x1"]:
            for r in rows("timing", firmware="pinned", board=board, pwm_arg=60000, mode=10):
                same = one("timing", firmware="pinned", board=board, mode_name=r["mode_name"],
                           arr=2833)
                late = r["duty_write_after_sample"]["max"] + 2 * r["arr"]
                self.assertLess(abs(late - same["duty_write_after_sample"]["max"]), 40)
                self.assertEqual(-(-late // r["arr"]), 3)

    def test_overrun_is_detected(self):
        """Planted: enough added work must end in PWM cycle overrun, code 37."""
        for board in ["moteus-c1", "moteus-n1", "moteus-x1"]:
            last = rows("margin", board=board, pwm_arg=0)[-1]
            self.assertTrue(last["failed"])
            self.assertEqual((last["mode"], last["fault"]), (1, 37))
            self.assertGreater(last["isr_cycles_max"], 0.97 * last["period_cycles"])

    def test_margin_costs_what_it_should(self):
        """Each added cycle must come out of background time, one for one."""
        for board in ["moteus-c1", "moteus-n1", "moteus-x1"]:
            steps = rows("margin", board=board, pwm_arg=0)
            a, b = steps[0], steps[5]
            lost = (a["background_fraction"] - b["background_fraction"]) * a["period_cycles"]
            self.assertLess(abs(lost - 500), 25, board)
            self.assertAlmostEqual(b["rate_kept"], 1.0, delta=0.001)


class Faults(unittest.TestCase):
    def case(self, kind, name, board="moteus-c1"):
        return one(kind, board=board, case=name)

    def test_timeout_after_100_ms(self):
        for r in rows("timeout"):
            at = next(t for t, mode, _ in r["events_s_mode_fault"] if mode == 11)
            self.assertGreater(at, 0.099)
            self.assertLess(at, 0.103)

    def test_default_timeout_lets_a_load_sink(self):
        """Mode 12 only damps: speed = load / (kd + viscous drag)."""
        for board in ["moteus-c1", "moteus-n1", "moteus-x1"]:
            r = self.case("timeout", "timeout_mode 12, speed 0, load 0.1", board)
            by_hand = LOAD / (KD + 2 * math.pi * B)
            self.assertAlmostEqual(r["end_speed_rev_s"], by_hand, delta=0.05 * by_hand)

    def test_brake_timeout_speed(self):
        """Shorted phases at low speed: T = Kt^2 w / (1.5 R)."""
        r = self.case("timeout", "timeout_mode 15, speed 0, load 0.1")
        by_hand = LOAD / (KT**2 / (1.5 * R) + B) / (2 * math.pi)
        self.assertAlmostEqual(r["end_speed_rev_s"], by_hand, delta=0.03 * by_hand)

    def test_stopped_timeout_drops_the_load(self):
        r = self.case("timeout", "timeout_mode 0, speed 0, load 0.1")
        t = 0.4 - r["bridge_off_s"]
        by_hand = LOAD / B * (1 - math.exp(-B * t / J)) / (2 * math.pi)
        self.assertAlmostEqual(r["end_speed_rev_s"], by_hand, delta=0.03 * by_hand)

    def test_position_timeout_holds(self):
        r = self.case("timeout", "timeout_mode 10, speed 0, load 0.1")
        self.assertLess(abs(r["moved_rev"]), 0.001)
        self.assertAlmostEqual(abs(r["tail_torque_Nm"]), LOAD, delta=0.005)

    def last_state(self, r):
        return tuple(r["events_s_mode_fault"][-1][1:])

    def test_encoder_faults_are_silent_by_default(self):
        """Known answer. The drive stays in position mode with no hard fault."""
        for board in ["moteus-c1", "moteus-n1", "moteus-x1"]:
            for name in ["frozen, turning", "frozen, holding load", "all ones, turning",
                         "all zeros, turning", "slipped 180 deg electrical, turning"]:
                mode, code = self.last_state(self.case("encoder", name, board))
                self.assertEqual(mode, 10, (board, name))
                self.assertTrue(code == 0 or code >= 96, (board, name, code))

    def test_frozen_encoder_current_by_hand(self):
        """The position loop winds up against a reading that never moves.

        After 0.3 s at 2 rev/s: (kp * 0.6 rev + kd * 2 rev/s) / Kt. We record the
        largest of the three phase currents, which with the rotor stopped is
        between 0.866 and 1 times that peak. Only x1 allows this much current.
        """
        r = self.case("encoder", "frozen, turning", "moteus-x1")
        by_hand = (4 * 0.6 + KD * 2) / KT
        self.assertGreater(r["tail_peak_phase_A"], 0.85 * by_hand)
        self.assertLess(r["tail_peak_phase_A"], 1.02 * by_hand)

    def test_slipped_encoder_runs_away(self):
        r = self.case("encoder", "slipped 180 deg electrical, turning")
        self.assertGreater(r["peak_speed_rev_s"], 80)
        self.assertLess(r["peak_speed_rev_s"], 304 * 24 / 60)   # no-load limit at 24 V

    def test_error_limits_catch_moving_encoder_faults(self):
        """Position mode only. test_moteus.py shows the limits do nothing in current mode."""
        for board in ["moteus-c1", "moteus-n1", "moteus-x1"]:
            for name in ["frozen, turning, error limits set",
                         "all ones, turning, error limits set",
                         "slipped 180 deg electrical, turning, error limits set"]:
                mode, code = self.last_state(self.case("encoder", name, board))
                self.assertEqual(mode, 1)
                self.assertIn(code, (49, 50))

    def test_error_limits_cannot_see_a_still_frozen_encoder(self):
        r = self.case("encoder", "frozen, holding load, error limits set")
        self.assertEqual(self.last_state(r)[0], 10)

    def test_gate_driver(self):
        silent = self.case("gate", "driver dead while running, nFAULT not asserted")
        self.assertEqual(self.last_state(silent), (10, 0))
        self.assertEqual(self.last_state(self.case("gate", "nFAULT asserted while running")), (1, 33))
        for ones in ["all ones", "all zeros"]:
            r = self.case("gate", f"disconnected before enable, SPI reads {ones}")
            self.assertEqual(self.last_state(r), (1, 33))


if __name__ == "__main__":
    unittest.main()
