#!/usr/bin/env python3
"""Checks on the additions to the moteus firmware and on Revision E's own C.

    bin/light python3 -B -m unittest tests/test_firmware.py -v   (about 20 s)

Every simulated result here is compared with a hand calculation written beside it.
Live parts need the builds in firmware/README.md and are skipped without them; the
stored results in firmware/results/ are checked either way.
"""
import json
import math
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

BASE = pathlib.Path(__file__).resolve().parent.parent
OURS = BASE / "firmware"
VENDOR = BASE / "vendor/moteus"
RESULTS = OURS / "results"
IMAGES = BASE / "build/fwext"
PROBE = BASE / "build/fwemu-target/release/ext"

HZ = 170e6
STEP_US = 5666 / 170.0     # one control step at 30 kHz
KT = 8.3 / 304.0           # Nm per peak phase ampere, vendor motor model
POLE_PAIRS = 7
FEATURES = ["torque", "reflex", "recorder", "supervisor", "deadtime", "sync"]


def rows(name, **match):
    out = [json.loads(line) for line in (RESULTS / f"{name}.jsonl").read_text().splitlines()]
    return [r for r in out if all(r.get(k) == v for k, v in match.items())]


def model_torque(amps):
    """fw/test/motor_model.h current_to_torque with the emulator's constants."""
    if amps < 22.5:
        return amps * KT
    return 22.5 * KT + 0.6638 * math.log2(1 + (amps - 22.5) * 0.02494)


def built(*paths):
    missing = [str(p) for p in paths if not p.exists()]
    return unittest.skipIf(missing, f"not built: {missing}")


class Patches(unittest.TestCase):
    def test_apply_to_the_untouched_vendor_tree(self):
        with tempfile.TemporaryDirectory(dir=BASE / "build") as where:
            shutil.copytree(VENDOR / "fw", pathlib.Path(where) / "fw", symlinks=True)
            for patch in sorted((OURS / "patches").glob("*.patch")):
                done = subprocess.run(["patch", "-p1", "--fuzz=0", "-i", str(patch)], cwd=where,
                                      capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stdout)
            features = (pathlib.Path(where) / "fw/ext_features.h").read_text()
            self.assertEqual(re.findall(r"#define MOTEUS_EXT_[A-Z]+ (\d)", features), ["0"] * 6)

    def test_vendor_licence_lines_are_kept(self):
        for patch in (OURS / "patches").glob("*.patch"):
            text = patch.read_text()
            self.assertFalse(re.search(r"^-.*(Licen[sc]e|Copyright)", text, re.M), patch.name)
            if patch.name.startswith("ext_"):
                self.assertIn("Apache License, Version 2.0", text)

    def test_switched_off_is_the_vendor_firmware(self):
        """Same size of every section, and the same cycles in every mode as round one."""
        size = json.loads((RESULTS / "size.json").read_text())["variants"]["off"]
        # emulator/README.md and readelf of build/firmware/moteus.elf.
        self.assertEqual(size, {"flash": 253492 + 0x114 + 0x1c0 + 0xb70 + 0x7768, "ccm": 0x7768,
                                "static_ram": 0xb70 + 0x8f0})
        first = [json.loads(l) for l in (BASE / "emulator/results/timing.jsonl").read_text().splitlines()]
        compared = 0
        for r in rows("timing", image="off", features="", pwm_arg=30000):
            pwm = 0 if r["board"] == "moteus-c1" else 30000   # 30 kHz is the c1's default
            other = [f for f in first if f["firmware"] == "pinned" and f["board"] == r["board"]
                     and f["mode_name"] == r["mode_name"] and f["pwm_arg"] == pwm]
            self.assertEqual(len(other), 1)
            self.assertAlmostEqual(r["isr_cycles"]["max"], other[0]["isr_cycles"]["max"], delta=20)
            compared += 1
        self.assertEqual(compared, 24)


class Memory(unittest.TestCase):
    def test_everything_fits_but_not_with_much_to_spare(self):
        size = json.loads((RESULTS / "size.json").read_text())
        everything = size["variants"]["all"]
        self.assertLess(everything["ccm"], size["ccm_bytes"])
        self.assertLess(size["ccm_bytes"] - everything["ccm"], 1024)
        # Application 0x08010000 up to the settings at 0x0807f000.
        self.assertLess(everything["flash"], 0x0807f000 - 0x08010000)

    def test_ram(self):
        ram = {r["image"]: r for r in rows("function", kind="ram")}
        # Any one addition fits the vendor's 24,000 byte pool, and all of them do not.
        for f in FEATURES:
            self.assertLess(ram[f]["pool_used"], 24000)
        self.assertGreater(ram["all"]["pool_used"], 24000)
        added = sum(ram[f]["pool_used"] - ram["off"]["pool_used"] for f in FEATURES)
        self.assertAlmostEqual(ram["all"]["pool_used"] - ram["off"]["pool_used"], added, delta=100)
        # The stack comes down from 80 KB and the fixed data ends at 5,728.
        self.assertGreater(ram["all"]["lowest_stack"] - 5728, 30000)

    def test_recorder_fits_the_second_memory(self):
        """Two events of 200 samples of 16 bytes and 8 bytes of bookkeeping, in 16 KB."""
        header = (OURS / "patches/ext_recorder.patch").read_text()
        self.assertIn("static_assert(sizeof(Sample) == 16);", header)
        self.assertLess(2 * (200 * 16 + 8), 16384)


class Timing(unittest.TestCase):
    def test_nothing_failed(self):
        for name in ("function", "timing", "margin"):
            self.assertEqual(rows(name, kind="error"), [])
        self.assertTrue(all(r["mode_ok"] for r in rows("timing")))

    def test_worst_step_fits(self):
        for board in ("c1", "n1", "x1"):
            worst = max(r["isr_cycles"]["max"] for r in rows(
                "timing", image="all", board=f"moteus-{board}", pwm_arg=30000))
            self.assertLess(worst, 5666)

    def test_parts_add_up_to_the_whole(self):
        """Costs measured one at a time predict the cost of all together."""
        for board in ("c1", "n1", "x1"):
            def cost(image, **more):
                match = dict(image=image, board=f"moteus-{board}", pwm_arg=30000, **more)
                return {r["mode_name"]: r["isr_cycles"]["p50"] for r in rows("timing", **match)}
            base = cost("off", features="")
            whole = cost("all")
            mode = "hold against 0.1 Nm"
            parts = sum(cost(f)[mode] - base[mode] for f in FEATURES)
            self.assertAlmostEqual(whole[mode] - base[mode], parts, delta=0.35 * parts)

    def test_bus_replies_at_1_khz(self):
        """All additions at once: every reply is in time at 20 and 15 kHz. At 30 kHz one in
        ten is late, although the control step itself still fits."""
        def late(image, board, pwm):
            r = rows("margin", image=image, board=f"moteus-{board}", pwm_arg=pwm, extra_cycles=0)[0]
            self.assertFalse(r["failed"])
            return r["unanswered"]
        for board in ("n1", "x1"):
            self.assertEqual(late("all", board, 0), 0)
        for board in ("c1", "n1", "x1"):
            self.assertEqual(late("off", board, 30000), 0)
            self.assertGreater(late("all", board, 30000), 0)

    def test_random_moments_find_late_replies_that_fifty_queries_missed(self):
        """`margin` asks exactly every 1 ms. That is 20 whole steps at 20 kHz, so all its
        queries land at one point of the step. `more` asks 500 times at random moments."""
        def ask(image, board, pwm, extra=False):
            r, = rows("more", kind="queries", image=image, board=f"moteus-{board}", pwm_arg=pwm,
                      lease_and_clock=extra)
            self.assertEqual((r["queries"], r["fault"], r["mode"]), (500, 0, 10))
            self.assertEqual(r["phases_seen_of_20"], 20)
            return r["late"]
        self.assertEqual(HZ / 1000 % 8500, 0)
        for extra in (False, True):
            self.assertEqual(ask("all", "n1", 0, extra), 0)
            self.assertEqual(ask("all", "x1", 0, extra), 0)
            self.assertGreater(ask("all", "c1", 30000, extra), 10)
        # The failure the smaller sample hid: this addition alone is too much at 30 kHz.
        for image in ("off", *FEATURES):
            old = rows("margin", image=image, board="moteus-c1", pwm_arg=30000, extra_cycles=0)[0]
            self.assertEqual(old["unanswered"], 0)
            self.assertEqual(ask(image, "c1", 30000) > 0, image == "supervisor", image)

    def test_60_khz_loses_control_steps(self):
        """A step longer than 1.5 PWM periods (4,248 cycles) makes the next one start late, so
        two periods become three. 600 steps' worth of time then holds 400."""
        r = rows("timing", image="all", pwm_arg=60000, mode_name="field weakening active")[0]
        self.assertGreater(r["isr_cycles"]["p50"], 4248)
        self.assertAlmostEqual(r["isr_cycles"]["n"] / 600, 2 / 3, delta=0.01)


class Function(unittest.TestCase):
    """Images with one addition, and the image with all of them, must both pass."""

    def test_saturated_torque(self):
        for image in ("torque", "all"):
            for r in rows("function", kind="torque", image=image):
                asked = r["asked_Nm"]
                if r["method"] == "linear":
                    # The linear drive makes asked / Kt amperes.
                    self.assertAlmostEqual(r["made_Nm"], model_torque(asked / KT), delta=0.03 * asked)
                else:
                    self.assertAlmostEqual(r["made_Nm"], asked, delta=0.03 * asked)
            worst = rows("function", kind="torque", image=image, method="linear", ideal_A=66.7)[0]
            self.assertAlmostEqual(1 - worst["made_Nm"] / worst["asked_Nm"], 0.17, delta=0.02)

    def test_friction_error_by_hand(self):
        """Without compensation the 1 Nm/rev position gain has to find the 0.03 Nm:
        the error is about 0.03 rev."""
        for image in ("torque", "all"):
            r = {x["compensation"]: x for x in rows("function", kind="friction", image=image)}
            self.assertAlmostEqual(r["none"]["rms_rev"], 0.03, delta=0.008)
            self.assertLess(r["exact"]["rms_rev"], 0.3 * r["none"]["rms_rev"])
            for name in ("20% low", "20% high"):
                self.assertLess(r[name]["rms_rev"], 0.4 * r["none"]["rms_rev"])

    def test_reflex_acts_in_the_step_that_sees_it(self):
        """A reading converted just after one step's sample waits a step; the new duty
        is written later in the step that reads it, and takes effect at the next half
        PWM period: at most two steps in all."""
        for image in ("reflex", "all"):
            r = rows("function", kind="reflex", image=image, case="force")[0]
            self.assertEqual((r["duty_write_us"]["n"], r["trips"]), (r["n"], r["n"]))
            self.assertLess(r["duty_write_us"]["max"] - r["duty_write_us"]["min"], 1.1 * STEP_US)
            self.assertLess(r["duty_effect_us"]["max"], 2 * STEP_US)
            self.assertEqual(r["stayed_off_despite_host"], r["n"])
            self.assertAlmostEqual(r["reversed_us"]["p50"] - r["duty_effect_us"]["p50"],
                                   self.reversal_us(), delta=0.25 * self.reversal_us())

    @staticmethod
    def reversal_us():
        """11 A towards -5 A until -2.2 A. With gain w L and resistance feedforward each
        step removes (w + R / L) T of the error, as it was one step earlier."""
        part = (2 * math.pi * 1000 + 0.047 / 28.6e-6) * STEP_US * 1e-6
        old = now = 16.0
        steps = 0
        while now > 2.8:
            old, now = now, now - part * old
            steps += 1
        return steps * STEP_US

    def test_lease(self):
        for image in ("reflex", "all"):
            r = rows("function", kind="reflex", image=image, case="lease")[0]
            self.assertAlmostEqual(r["half_torque_at_ms"], 20, delta=0.3)
            self.assertLess(abs(r["end_torque_Nm"]), 0.002)

    def test_reflex_at_the_advised_20_khz(self):
        """The same two steps at most, now 50 us each."""
        r = rows("function", kind="reflex", image="all", board="moteus-n1", case="force")[0]
        self.assertAlmostEqual(r["period_us"], 50, delta=0.1)
        self.assertEqual((r["trips"], r["stayed_off_despite_host"]), (r["n"], r["n"]))
        self.assertLess(r["duty_effect_us"]["max"], 100)

    def test_speed_trip_is_much_slower_than_force_trip(self):
        for image in ("reflex", "all"):
            r = rows("function", kind="reflex", image=image, case="speed")[0]
            force = rows("function", kind="reflex", image=image, case="force")[0]
            self.assertEqual(r["cause"], 2)
            self.assertGreater(r["over_to_reversed_torque_us"], 10 * force["reversed_us"]["max"])

    def test_margin_against_force_noise_by_hand(self):
        """The force trip acts on one reading. With normal noise at 20,000 readings a second,
        the limit must sit 5.6 rms above the true force for under one false trip an hour.
        An estimate: no noise was simulated on the force reading."""
        per_hour = lambda z: 20000 * 3600 * 0.5 * math.erfc(z / math.sqrt(2))
        self.assertLess(per_hour(5.6), 1)
        self.assertGreater(per_hour(5.5), 1)

    def test_hard_stop_looks_like_a_frozen_encoder(self):
        """Known failure, kept. A healthy encoder on a joint that cannot move repeats one word.
        3 A is 3 Kt = 0.082 Nm, so pushing harder than that trips. A reading that flickers by
        a fraction of a count hides it, and a limit above the contact current avoids it."""
        limit = 3 * KT
        self.assertAlmostEqual(limit, 0.082, delta=0.001)
        seen = rows("more", kind="press")
        self.assertEqual(len(seen), 16)
        for r in seen:
            trips = r["stuck_A"] == 3 and r["encoder_noise_counts"] == 0 and r["torque_Nm"] > limit
            self.assertEqual(r["fault"], 62 if trips else 0, r)

    def test_two_additions_disagree_until_the_limit_is_raised(self):
        """Everything really on. The reflex test pushes 11 A against a joint that cannot move:
        with 3 A the encoder check ends the 20 ms lease early, with 20 A it does not."""
        for what, stuck, ends, fault in (("together", 3, 10.1, 62), ("together-raised", 20, 20.0, 0)):
            r, = rows("more", kind="together", stuck_A=stuck)
            self.assertEqual((r["finished"], r["fault"]), (True, fault), what)
            force, lost = rows("more", kind="reflex", case="force"), rows("more", kind="reflex", case="lease")
            k = (3, 20).index(stuck)
            self.assertEqual((force[k]["trips"], force[k]["stayed_off_despite_host"]), (60, 60))
            self.assertAlmostEqual(lost[k]["half_torque_at_ms"], ends, delta=0.3)

    def test_what_the_raised_limit_costs(self):
        off = {r["case"]: r["bridge_off_s"] for r in rows("more", kind="raised")}
        self.assertIsNone(off["frozen, turning slowly"])
        self.assertAlmostEqual(off["frozen, turning"], 0.066, delta=0.01)
        self.assertAlmostEqual(off["frozen, turning at 10 rev/s"], 0.016, delta=0.003)

    def test_recorder_shape(self):
        for image in ("recorder", "all"):
            r = rows("function", kind="recorder", image=image)[0]
            self.assertEqual((r["samples"], r["before"], r["cause"]), (200, 150, 33))
            self.assertEqual(r["frames_to_read"], math.ceil(200 / 3))
            self.assertTrue(r["consecutive"] and r["wrong_clear_refused"] and r["cleared"])
            self.assertEqual((r["second_sequence"], r["second_samples"]), (2, 200))
            # Against the simulated motor itself.
            self.assertLess(r["worst_current_error_A"], 0.1)
            self.assertLess(r["worst_velocity_error"], 0.2)

    HEALTHY = "healthy"
    # What the additions cannot see. These are results, not to-dos.
    MISSED = {"frozen, holding load", "frozen at rest, no load",
              "slipped 30 deg electrical, turning at 2 rev/s", "slipped 90 deg electrical, turning"}

    def test_supervisor(self):
        for image in ("supervisor", "all"):
            seen = rows("function", kind="supervisor", image=image)
            self.assertEqual(len(seen), 23)
            for r in seen:
                caught = r["bridge_off_s"] is not None
                name = r["case"]
                self.assertEqual(caught, not name.startswith(self.HEALTHY) and name not in self.MISSED, name)
                if caught:
                    self.assertIn(r["events_s_mode_fault"][-1][2], (60, 61, 62))

    def test_speed_below_which_a_slip_is_invisible(self):
        """Residual = 2 sin(slip / 2) * flux * electrical speed. At 0.5 V a 90 degree slip
        shows above 3.1 rev/s and a 30 degree slip above 8.4 rev/s."""
        flux = KT / (1.5 * POLE_PAIRS)
        per_rev = flux * 2 * math.pi * POLE_PAIRS
        speed = {d: 0.5 / (2 * math.sin(math.radians(d) / 2) * per_rev) for d in (30, 90)}
        self.assertAlmostEqual(speed[90], 3.1, delta=0.1)
        self.assertAlmostEqual(speed[30], 8.4, delta=0.1)
        cases = {r["case"]: r for r in rows("function", kind="supervisor", image="supervisor")}
        self.assertIsNone(cases["slipped 90 deg electrical, turning"]["bridge_off_s"])       # 2.0
        self.assertIsNotNone(cases["slipped 90 deg electrical, turning at 5 rev/s"]["bridge_off_s"])
        late = cases["slipped 30 deg electrical, turning at 12 rev/s"]
        # It was still speeding up through 8.4 rev/s when it was caught.
        self.assertLess(late["speed_before"], speed[30])
        self.assertGreater(late["peak_speed_rev_s"], speed[30])

    def test_self_test_moves_the_joint_very_little(self):
        """1 A for 2 ms, back 4 ms, forward 2 ms: at most a t^2 = 0.0003 rev, at
        a t = 0.16 rev/s."""
        a = 1.0 * KT / 5.6e-5
        self.assertAlmostEqual(a * 0.002 ** 2 / (2 * math.pi), 0.00031, delta=0.00001)
        r = rows("function", kind="supervisor", image="supervisor",
                 case="frozen at rest, no load, tested at rest")[0]
        self.assertAlmostEqual(r["peak_speed_rev_s"], a * 0.002 / (2 * math.pi), delta=0.02)
        self.assertLess(r["moved_rev"], 0.002)

    def test_dead_time(self):
        """400 ns at 30 kHz from 24 V is 0.29 V a leg. Its fifth and seventh harmonics
        leave (4/pi)(1/5 - 1/7) of that on the q axis at six times 28 Hz, which the
        400 Hz current loop holds to about 3 mNm rms."""
        volts = 400e-9 * 30000 * 24 * 4 / math.pi * (1 / 5 - 1 / 7)
        w, bw = 2 * math.pi * 6 * 28, 2 * math.pi * 400
        z = complex(0.047 + bw * 28.6e-6, w * 28.6e-6 - bw * 0.047 / w)
        expected = volts / abs(z) * KT / math.sqrt(2)
        for image in ("deadtime", "all"):
            r = {(x["compensated_ns"], x["band_A"]): x["ripple_rms_Nm"] for x in rows(
                "function", kind="deadtime", image=image) if x["dead_ns"] > 0}
            self.assertAlmostEqual(r[0, 0.1], expected, delta=0.45 * expected)
            self.assertLess(r[400, 0.1], 0.15 * r[0, 0.1])
            self.assertLess(r[300, 0.1], 0.4 * r[0, 0.1])
            # The wrong width near zero current wastes nearly all of it.
            self.assertGreater(r[400, 0.5], 0.8 * r[0, 0.1])

    def test_two_drives_start_together(self):
        """Each acts in the nearest step, so half a step early or late: two drives are
        within one step plus what the clocks disagree by."""
        for image in ("sync", "all"):
            for r in rows("function", kind="sync", image=image):
                self.assertEqual(r["not_seen"], 0)
                self.assertLess(max(abs(r["a_minus_b_us"][k]) for k in ("min", "max")), STEP_US + 15)
        worst = max(abs(r["a_minus_b_us"][k]) for r in rows("function", kind="sync") for k in ("min", "max"))
        report = (BASE.parents[1] / "docs/independent-commercial/FIRMWARE.md").read_text()
        self.assertIn(f"within {worst:.0f} µs of each other", report)      # the report said 47, from an older run


class RevisionE(unittest.TestCase):
    REPORT = json.loads((RESULTS / "reve.json").read_text())
    ROWS = REPORT["rows"]
    BUDGET = {k: HZ / k / 1000 for k in (20, 30, 40, 60)}

    def get(self, path, options, flags="-O3"):
        r, = [r for r in self.ROWS if (r["path"], r["options"], r["optimisation"]) == (path, options, flags)]
        return r

    def test_it_controls_the_current_and_matches_this_computer(self):
        self.assertEqual(len(self.ROWS), 15)
        for r in self.ROWS:
            self.assertEqual((r["fault"], r["valid"]), (0, r["steps"]))
            self.assertLessEqual(r["widths_differ_from_host_by_at_most"], 2)
            self.assertLess(r["error_peak"], 1.2)

    def test_every_way_of_adding_up_agrees_with_revision_e(self):
        """Exact, in all 400 steps, and each planted reading at a rail is found."""
        for r in self.ROWS:
            self.assertEqual([r[k] for k in ("packed_wrong", "fast_wrong", "checked_wrong", "rail_wrong")], [0] * 4)

    def test_adding_up_by_hand(self):
        """A running total needs two additions a reading and five cycles to load eight: 591
        cycles for 225 readings before any loop overhead. Looking for a reading at a rail adds
        two operations a reading: 450. A loop that multiplies and compares needs at least 8."""
        for r in self.ROWS:
            self.assertGreater(r["fast_max"], 225 * (2 + 5 / 8))
            self.assertLess(r["fast_max"], 1.6 * 225 * (2 + 5 / 8))
            self.assertAlmostEqual(r["checked_max"] - r["fast_max"], 450, delta=30)
            self.assertGreater(r["packed_max"], 225 * 8)
            self.assertLess(r["packed_max"], r["accumulate_max"])

    def test_twenty_kilohertz(self):
        """What fits 8,500 cycles, and what does not."""
        def share(options, flags, edges=False):
            r = self.get("regulate", options, flags)
            return (r["control_max"] + r["checked_max"] + edges * r["edge_max"]) / self.BUDGET[20]
        for flags in ("-O3", "-O3 -ffast-math"):
            self.assertLess(share("off", flags), 0.85)
            self.assertLess(share("picked", flags), 0.90)
            self.assertGreater(share("picked", flags, edges=True), 1.10)
        self.assertGreater(share("on", "-O3"), 1.0)
        self.assertLess(share("on", "-O3 -ffast-math"), 1.0)
        # The first report's "no" came from our slow adding up.
        slow = self.get("regulate", "on")
        self.assertGreater(slow["control_max"] + slow["packed_max"], self.BUDGET[20])

    def test_its_own_deadline(self):
        """New timings are due one 60 kHz period after the last reading. The middle of the
        readings is half a step before their end, so age = 1/2 + 1/3 = 5/6 of a step."""
        self.assertAlmostEqual((5 / 6 - 1 / 2) * self.BUDGET[20], self.BUDGET[60])
        for r in self.ROWS:
            if r["path"] == "regulate":
                self.assertGreater(r["control_max"], 1.7 * self.BUDGET[60])
        first = [self.get("first", "on", f)["control_max"] / self.BUDGET[60] for f in ("-O3", "-O3 -ffast-math")]
        self.assertAlmostEqual(first[0], 1.0, delta=0.06)
        self.assertLess(first[1], 1.0)

    def test_it_refuses_a_later_update(self):
        """Fault 32 is E_PROFILE in current.h: the code will not run with age = 1.5 steps."""
        self.assertEqual(self.REPORT["update_one_step_later"], {"steps": 375, "valid": 0, "fault": 32})


@built(PROBE, IMAGES / "recorder.elf", IMAGES / "off.elf")
class Live(unittest.TestCase):
    def ext(self, image, what, features):
        return subprocess.run([PROBE, IMAGES / f"{image}.elf", "c1", "30000", what, features],
                              capture_output=True, text=True, timeout=100)

    def test_recorder_again(self):
        now = json.loads(self.ext("recorder", "recorder", "recorder").stdout)
        stored = rows("function", kind="recorder", image="recorder")[0]
        self.assertEqual(now, {k: stored[k] for k in now})

    def test_the_vendor_image_has_no_recorder(self):
        """A planted failure: the same check must fail on firmware without the addition."""
        self.assertNotEqual(self.ext("off", "recorder", "").returncode, 0)


if __name__ == "__main__":
    unittest.main()
