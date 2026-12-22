"""openstack/second: a second maker's drive behind the same scripts. OUR SIMULATION; vendor code executed for moteus and VESC. SPDX-License-Identifier: MIT
Our program links nothing of VESC: it starts second/vesc's GPL program and talks through a pipe."""
import json, math, re, struct, sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
from independent.commercial.openstack.demo import scene as demo
from independent.commercial.openstack.demo.scripts.move import path
from independent.commercial.openstack.interface import load
from independent.commercial.openstack.interface.core import Command, Fault, Frame, Mode, Unsupported
from independent.commercial.openstack.interface.drive import FAULT as MOTEUS_FAULT
from independent.commercial.openstack.second import conform, drivers, openwire as ow, parts, report, run

KNEE, TOP = "left_knee", run.TOP
_kept = {}
needs_vesc = unittest.skipUnless(parts.PROGRAM.exists(), parts.HELP)


def kept(test, drive, robot="knee1", **more):
    k = test, drive, robot, repr(more)
    if k not in _kept: _kept[k] = run.execute(test, robot, drive, **more)
    return _kept[k]


def driver(name):
    j = load.robot(demo.HERE / "robots/knee1", level="switch")[0]
    from independent.commercial.openstack.interface import live
    w = type("Silent", (), dict(now=lambda s: 0., send=lambda s, f: None, poll=lambda s: []))()
    return run.Bot([j], w, 500., kinds={KNEE: name})._d[KNEE], j


class Units(unittest.TestCase):
    def test_full_stiffness_by_hand(self):
        """40 N.m/turn and 0.5 N.m.s/turn at the motor, 9:1: x 81 / 2 pi = 515.7 N.m/rad and 6.446 N.m.s/rad."""
        k, d = parts.full(driver("moteus")[1]); self.assertAlmostEqual(k, 515.66, 1); self.assertAlmostEqual(d, 6.446, 3)

    def test_can_bits_bit_by_bit(self):
        """Stuff the worst pattern as a CAN sender does: after five equal bits, one opposite bit, which starts the next run."""
        for n in (0, 4, 7, 8):
            raw, sent, last, length = 54 + 8 * n, 0, None, 0; bit = 0; left = 5
            for i in range(raw):
                b = bit
                sent += 1; length = length + 1 if b == last else 1; last = b
                if length == 5: sent += 1; last = 1 - b; length = 1; bit = 1 - b                      # the worst sender goes on with the stuffed bit's value
            self.assertEqual(sent + 13, drivers.can_bits(n))
        self.assertEqual((drivers.can_bits(8), drivers.can_bits(4)), (160, 120))

    def test_bus_load_by_hand(self):
        """VESC, a joint and cycle: SET_POS 120 + STATUS_1 160 + STATUS_4 160 + STATUS_5 16 + a question and answer every fifth cycle 62 = 518."""
        b = drivers.VescPosition.card.bits_per_cycle; self.assertAlmostEqual(b, 120 + 320 + 16 + (drivers.can_bits(7) + 160) / 5, delta=1); self.assertEqual(int(1e6 / 500 // b), 3); self.assertEqual(int(1e6 / 500 // drivers.OpenWire.card.bits_per_cycle), 5)

    def test_openwire_round_trip(self):
        m = ow.read(ow.COMMAND, ow.command(ow.HOLDING, 3, -12.34567, 7.77, -.4321)); self.assertEqual((m["mark"], m["mode"]), (3, 1))
        for k, v, step in (("pos", -12.34567, 2e-5), ("vel", 7.77, .02), ("ff", -.4321, 1e-4)): self.assertLessEqual(abs(m[k] - v), step / 2 + 1e-12)
        h = ow.read(ow.HOLD, ow.hold(6.366, .0796, .6667, .1)); self.assertAlmostEqual(h["k"], 6.366, 3); self.assertAlmostEqual(h["expiry_s"], .1, 6)
        with self.assertRaises(ValueError): ow.read(ow.COMMAND, bytes(7))


class VescMessages(unittest.TestCase):
    def test_position_message(self):
        """SET_POS (comm_can.c:1617-1650) takes degrees x 1e6. With p_pid_ang_div = 9 the loop works at the output: 0.5 rad = 28.647890 degrees."""
        d, _ = driver("vesc_position"); f = d._encode(Command(Mode.POSITION, .5), 0.)[0]; self.assertEqual((f.id, struct.unpack(">i", f.data)[0]), (4 << 8 | d.spec.id, 28647890))

    def test_status_messages(self):
        """STATUS_1 at 1000 electrical rpm, 5.0 A, duty negative: the motor turns forward but is pushed back (mcpwm_foc.c:1187)."""
        d, j = driver("vesc_host"); i = d.spec.id; pp = j["motor"]["pole_pairs"]
        d._decode(Frame("can", struct.pack(">ihh", 1000, 50, -100), 9 << 8 | i, False, 0), 0.); d._decode(Frame("can", struct.pack(">ihh", 0, 240, 0), 27 << 8 | i, False, 0), 0.)
        s = d._decode(Frame("can", struct.pack(">hhhh", 315, 0, 0, 4500), 16 << 8 | i, False, 0), 1.)
        self.assertAlmostEqual(s.velocity, 1000 / pp / 60 * math.tau / 9, 6); self.assertAlmostEqual(s.current, -5., 6); self.assertAlmostEqual(s.torque, -5 * .0273 * 9, 3); self.assertAlmostEqual(s.temp, 31.5); self.assertAlmostEqual(s.volts, 24.)

    @unittest.skipUnless((TOP / "vendor/bldc/datatypes.h").exists(), "vendor sources are not here: bin/fetch-vendor")
    def test_every_vendor_fault_has_a_neutral_name(self):
        t = (TOP / "vendor/bldc/datatypes.h").read_text(); names = re.findall(r"FAULT_CODE_\w+", t[t.index("FAULT_CODE_NONE = 0"):t.index("} mc_fault_code;")]); self.assertEqual(len(names), len(drivers.VESC_FAULT)); f = drivers.VESC_FAULT
        for n, w in (("ABS_OVER_CURRENT", Fault.OVERCURRENT), ("OVER_TEMP_MOTOR", Fault.OVERTEMP), ("ENCODER_SLIP", Fault.ENCODER), ("ABS_OVERSPEED", Fault.MOTION), ("FLASH_CORRUPTION_MC_CFG", Fault.CONFIG), ("UNDER_VOLTAGE", Fault.VOLTAGE)): self.assertIs(f[names.index("FAULT_CODE_" + n)], w, n)
        for i, n in enumerate(names):
            if "ENCODER" in n or "RESOLVER" in n: self.assertIs(f[i], Fault.ENCODER, n)


class Runs(unittest.TestCase):
    def test_moteus_gives_the_demos_own_numbers(self):
        """The neutral runner must not change the first drive: 5.34 mrad, as openstack/demo with the same files."""
        a, ta = run.demo.HERE, None; r, tr = kept("step", "moteus"); from independent.commercial.openstack.demo import run as old; r0, t0 = old.go("knee1", "step", "switch")
        self.assertEqual(r["verdict"], "pass"); self.assertLess(np.abs(tr[f"truth/{KNEE}/q_rad"] - t0[f"truth/{KNEE}/q_rad"]).max(), 1e-9)

    @needs_vesc
    def test_lag_of_a_loop_that_takes_no_speed(self):
        """Full damping on the measured speed drags the joint behind by damping / stiffness = 12.5 ms x speed. The path's own speed, by hand: two moves of
        0.8 rad in 0.45 s, mean square 2 x 10/7 x 0.8^2 / 0.45 / 1.1 s, 1.92 rad/s RMS, so 24 mrad. Weight and inertia, also not sent, add some. 20 %."""
        r, tr = kept("step", "vesc_position", more=dict(p_kd=0., p_kd_proc=1.)); k, d = parts.full(driver("moteus")[1]); hand = 1e3 * d / k * math.sqrt(2 * 10 / 7 * .8**2 / .45 / 1.1); self.assertAlmostEqual(hand, 24., delta=.1)
        self.assertAlmostEqual(run.facts(r, tr)["error_rms_mrad"] / hand, 1., delta=.2); self.assertEqual(r["verdict"], "fail"); self.assertGreater(r["dropped"][KNEE]["velocity"], 300)

    def lost_by_hand(self):
        """The last reading is from the cycle at 0.398 s. When is the target 0.1 rad past it? One 2 ms cycle to notice."""
        s = run.scenario("lost"); m = s["args"]["moves"][KNEE]; q = path(0., m, .398)[0]; t = .398
        while path(0., m, t)[0] - q < .1: t += 1e-4
        return t

    def test_lost_bus_moteus(self):
        r, tr = kept("lost", "moteus"); self.assertEqual(r["verdict"], "pass"); self.assertAlmostEqual(r["ended_s"], self.lost_by_hand(), delta=.004); self.assertGreater(tr[f"truth/{KNEE}/q_rad"][-1], .7)

    @needs_vesc
    def test_lost_bus_vesc_as_the_factory_sets_it(self):
        """Factory time-out: a coast. No current after 0.1 s, and the knee falls. Noticing is as quick as with moteus: the guard is ours."""
        r, tr = kept("lost", "vesc_position", more=dict(brake_a=0.)); t = tr["t"]; self.assertEqual([c["name"] for c in r["checks"] if c["verdict"] != "pass"], ["knee ends slow"]); self.assertAlmostEqual(r["ended_s"], self.lost_by_hand(), delta=.004)
        self.assertGreater(np.abs(tr[f"truth/{KNEE}/iq_a"][(t > .45) & (t < .49)]).mean(), 5); self.assertLess(np.abs(tr[f"truth/{KNEE}/iq_a"][t > .53]).max(), .5); self.assertLess(tr[f"truth/{KNEE}/q_rad"][-1], .1)

    @needs_vesc
    def test_vesc_brake_holds_one_knee_but_not_the_leg(self):
        """The first report left the vendor's braking current at 0 and called the fall a limit of VESC. Set to 10 A it stops the single knee. In the leg it does not.
        Why: the firmware first shorts the motor and regulates only once the current has reached the set value (mcpwm_foc.c:3336-3355). By hand, a short at speed w
        carries at most kt / 1.5 x 9 w / R, here 5 A at 1.6 rad/s, so 10 A is never reached and the fall goes on. In the run it carries far less."""
        r, tr = kept("lost", "vesc_position"); t = tr["t"]; self.assertEqual(r["verdict"], "pass"); self.assertGreater(tr[f"truth/{KNEE}/q_rad"][-1], .5); self.assertAlmostEqual(np.abs(tr[f"truth/{KNEE}/iq_a"][(t > .52) & (t < .56)]).max(), 10., delta=1.)
        r, tr = kept("lost", "vesc_position", "leg3"); t = tr["t"]; self.assertEqual([c["name"] for c in r["checks"] if c["verdict"] != "pass"], ["knee ends slow"]); m = driver("moteus")[1]["motor"]
        w = np.abs(tr[f"truth/{KNEE}/qd_rad_s"][t > .55]).max(); most = m["kt_nm_a"] / 1.5 * 9 * w / m["r_ohm"]; self.assertLess(most, 10.); self.assertLess(np.abs(tr[f"truth/{KNEE}/iq_a"][t > .55]).max(), most)

    @needs_vesc
    def test_half_a_lost_bus_is_noticed_if_the_program_asks(self):
        """FOUND HERE, then corrected by a reviewer. VESC talks by itself, so its readings stay fresh when it hears nothing. That was our program's mistake, not the drive's:
        it answers questions too, and only an answer proves that it hears. Same end as moteus, 0.8 s. With the old rule planted back, the program goes on until the knee is off."""
        for d in ("moteus", "vesc_position"): r, _ = kept("oneway", d); self.assertEqual((r["verdict"], r["status"]), ("pass", "stale"), d); self.assertAlmostEqual(r["ended_s"], .8, delta=.005)
        keep = run.Bot.age; run.Bot.age = run.bots.Bot.age
        try: r, _ = run.execute("oneway", "knee1", "vesc_position")
        finally: run.Bot.age = keep
        self.assertEqual((r["verdict"], r["status"]), ("fail", "aborted")); self.assertGreater(r["ended_s"], .85)

    def test_only_an_answer_to_our_own_question_counts(self):
        """The mark is in the ten bits of the mask that ask for nothing. commands.c:384-392 sends the whole mask back."""
        d, _ = driver("vesc_position"); d.clock = 3.; q = [f for _ in range(d.ask_every) for f in d.poll()]; self.assertEqual(len(q), 1); mask = q[0].data[3:7]
        back = lambda m: Frame("can", bytes([d.spec.id, 0, 50]) + m + bytes(1), 8 << 8 | drivers.HOST, False, 0)
        with self.assertRaises(drivers.BadFrame): d._decode(back(((d.n // d.ask_every + 1) << 22 | 1 << 15).to_bytes(4, "big")), 3.1)
        self.assertIsNone(d.heard); d._decode(back(mask), 3.1); self.assertEqual(d.heard, 3.)
        with self.assertRaises(drivers.BadFrame): d._decode(back(mask), 3.2)

    @needs_vesc
    def test_vescs_own_speed_is_good_enough_once_it_is_fast_enough(self):
        """The first report said our law needs its own speed estimate. A reviewer raised the firmware's. By hand (foc_math.c, foc_pll_run) its speed lags kp / ki behind a
        changing one: 2000 / 30000 = 67 ms as delivered, far more than the 12.5 ms of damping over stiffness. At w = 3000 rad/s, kp = 2 w and ki = w^2, it is 0.7 ms."""
        self.assertGreater(2000 / 30000, 5 * .0125); self.assertLess(2 / 3000, .0125 / 10)
        f = lambda **m: run.facts(*kept("step", "vesc_inside", more=dict(speed_hz=0., **m))) ; slow, fast = f(), f(pll_rad_s=3000.); self.assertGreater(slow["shake_nm"], 1.5); self.assertLess(fast["shake_nm"], .5); self.assertLess(fast["error_rms_mrad"], 7.)

    @needs_vesc
    def test_touch_is_refused_not_faked(self):
        r, _ = kept("touch", "vesc_position"); self.assertEqual((r["status"], r["verdict"]), ("error", "fail")); self.assertIn("no per-command stiffness", r["why"])

    @needs_vesc
    def test_our_law_inside_vesc_follows_as_moteus_does(self):
        a, b = (run.facts(*kept("step", d))["error_rms_mrad"] for d in ("vesc_inside", "moteus")); self.assertAlmostEqual(a / b, 1., delta=.1)

    @needs_vesc
    def test_two_makers_on_one_leg(self):
        """The point of a neutral interface: a mixed leg, one script."""
        r, _ = run.execute("slip", "leg3", dict(left_hip_pitch="moteus", left_knee="vesc_inside", left_ankle_pitch="own_board")); self.assertEqual(r["verdict"], "pass", r["why"])

    def test_only_the_ideal_bus(self):
        with self.assertRaisesRegex(ValueError, "ideal bus"): parts.World([], "", kinds={}, bus="light")


class Conformance(unittest.TestCase):
    def found(self, *broken): v = conform.verdict("own_board", conform.check("own_board", broken)); return {n for n, x in v.items() if x["verdict"] == "BREAKS"}, v

    def test_the_example_board_meets_all_but_what_it_declares(self): b, v = self.found(); self.assertEqual(b, set()); self.assertEqual([n for n, x in v.items() if x["verdict"] == "declared"], ["slip"])

    def test_planted_mistakes_are_found(self):
        for mistake, must in (("sign", "stiffness"), ("per_turn", "stiffness"), ("ceiling", "ceiling"), ("expiry", "expiry"), ("mark", "marks")):
            with self.subTest(mistake): self.assertIn(must, self.found(mistake)[0])

    def test_the_stand_is_the_same_joint(self): cut = lambda p: p.read_text().split("\n", 1)[1]; self.assertEqual(cut(run.HERE / "clamp/joints.toml"), cut(demo.HERE / "robots/knee1/joints.toml"))


class Report(unittest.TestCase):
    def test_report_is_made_from_the_tracked_numbers(self): self.assertEqual((run.HERE / "report.md").read_text(), report.text())

    def test_settings_are_the_ones_chosen(self):
        """Quiet host: least error of all grid points whose gear torque shakes less than twice as much as with moteus, on each development unit."""
        d = json.loads((run.HERE / "tune.json").read_text()); base = [u["shake_nm"] for u in d["moteus"][0]["units"]]; self.assertEqual(len(d["host"]), 20); self.assertEqual({u.split(":")[0] for u in d["units"]}, {"development"})
        quiet = [x for x in d["host"] if all(u["ended"] == "finished" and u["shake_nm"] < 2 * b for u, b in zip(x["units"], base))]; k = max(x["setting"]["k"] for x in quiet); best = min((x for x in quiet if x["setting"]["k"] == k), key=lambda x: max(u["error_rms_mrad"] for u in x["units"])); self.assertEqual(best["setting"], report.QUIET)
        self.assertIn(dict(law_s=parts.VESC["law_s"], speed_hz=parts.VESC["speed_hz"]), [x["setting"] for x in d["inside"]]); self.assertIn(dict(p_kd=parts.VESC["p_kd"], p_kd_proc=parts.VESC["p_kd_proc"]), [x["setting"] for x in d["position"]])
        calm = lambda which: [x for x in d[which] if all(u["ended"] == "finished" and u["shake_nm"] < 2 * b for u, b in zip(x["units"], base))]; worst = lambda x: max(u["error_rms_mrad"] for u in x["units"])
        self.assertEqual(len(d["stiffer"]), 45); self.assertEqual(min((x for x in calm("stiffer") if x["setting"]["p_kp"] <= 2), key=worst)["setting"], report.STIFF); self.assertEqual(min(calm("estimator"), key=worst)["setting"], report.MORE["vesc_inside_own_speed"])
        self.assertEqual([x["setting"]["brake_a"] for x in d["brake"] if x["knee1"] and all(y["verdict"] == "pass" for y in x["knee1"])], [10., 12.]); self.assertFalse(any(all(y["verdict"] == "pass" for y in x["leg3"]) for x in d["brake"]))

    def test_full_stiffness_from_the_computer_cannot_be_steady(self):
        """By hand: with the rotor alone, damping over inertia sets the speed of the loop, 6.446 / (5.6e-5 x 81) = 1421 rad/s. A delay T leaves it steady only below (pi / 2) / T.
        T is at least one 2 ms cycle: 785 rad/s. So full damping must shake, and the quiet setting, 0.06 of it, must not."""
        w = 6.446 / (5.6e-5 * 81); self.assertGreater(w, math.pi / 2 / .002); self.assertLess(w * report.QUIET["d"], math.pi / 2 / .002 / 5)
        n = json.loads(report.OUT.read_text())["nominal"]; self.assertGreater(n["vesc_host/knee1/step"]["facts"]["shake_nm"], 5); self.assertLess(n["vesc_host_quiet/knee1/step"]["facts"]["shake_nm"], 1)


if __name__ == "__main__": unittest.main()
