"""openstack/fast: the compiled test runner against the Python one, and the two robot-scale tests. OUR SIMULATION. SPDX-License-Identifier: MIT
The full comparison, 70 runs, is openstack/fast/equal.py. Here are the quick ones, planted faults and hand calculations."""
import json, math, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
from independent.commercial.openstack import fast
from independent.commercial.openstack.demo.scripts.move import path
from independent.commercial.openstack.fast import equal, make, mutants, robotscale as rs
from independent.commercial.openstack.interface import load, run, scene as scenes, standin, world as worlds

ONE, MANY, R = equal.ONE, equal.MANY, "demo/robots/"
STEP = MANY + "step.toml"


def same(a, b): return all(a[k].shape == b[k].shape and np.array_equal(a[k], b[k], equal_nan=True) for k in a)


class Equal(unittest.TestCase):
    def test_bit_for_bit(self):
        """A normal run, contact, a fault, silence, a free robot, a slow cable with lost messages, and the maker's code."""
        for c in (dict(path=MANY + "touch.toml", robot=R + "leg3"), dict(path=MANY + "slip.toml", robot=R + "knee1"), dict(path=ONE + "silent.toml"), dict(path=ONE + "hello.toml"), dict(path=ONE + "hold.toml"), dict(path=MANY + "stand.toml"),
                  dict(path=STEP, robot=R + "leg3", extra=dict(bus="mjcanfd", fault=[dict(t=.2, until=.4, target="bus:0", type="frame_loss", value=.3)])), dict(path=ONE + "slip.toml", level="switch")):
            x = equal.both(**{"level": "joint"} | c); self.assertTrue(x["equal"], x); self.assertEqual(x["largest_difference"], 0., c); self.assertGreater(x["messages"], 500)

    def test_a_planted_error_is_seen(self):
        """The compiled drive acts on each command 50 us late. The comparison must notice."""
        plain = fast.execute; true = standin.timing
        def late(*a, **k):
            with mock.patch.object(standin, "timing", lambda b: (lambda x: (x[0], x[1] + 50e-6, x[2]))(true(b))): return plain(*a, **k)
        with mock.patch.object(fast, "execute", late): x = equal.both(STEP, R + "knee1", "joint")
        self.assertFalse(x["equal"]); self.assertFalse(x["ok"]["numbers"]); self.assertGreater(x["largest_difference"], 1e-6)

    def test_record(self):
        d = json.loads((fast.HERE / "equal.json").read_text()); self.assertEqual((d["runs"], d["equal"], d["largest_difference"]), (70, 70, 0.)); names = {(x["test"], x["robot"], x["level"]) for x in d["all"]}
        for n in run.NAMES: self.assertTrue(any(x[0] == n for x in names), n)
        for p in (fast.STACK / "demo/scenarios").glob("*.toml"): self.assertTrue(any(x[0] == p.stem for x in names), p.stem)

        self.assertEqual({x["note"] for x in d["all"] if x["note"]}, {c["note"] for c in equal.SAFETY})

    def test_safety_code_matches_python(self):
        """Refusals, limits, drive faults and a reversed joint: none of it was in the first 49 runs. Each ends as named, for the stated reason, in both runners."""
        ends = {"target passes the end stop": ("refused", "rad is outside"), "target moves too fast": ("refused", "speed limit allows"), "target is not a number": ("error", "is nan"), "target is infinite": ("error", "velocity is nan"), "negative stiffness": ("refused", "negative stiffness"),
                "drive reports a fault: overtemperature": ("fault", "overtemp"), "drive reports a fault: voltage": ("fault", "voltage"), "drive switched itself off": ("fault", "Did it restart"), "drive never switches on": ("fault", "did not switch on"), "drive timed out by itself": ("fault", "timeout"), "torque clamped": ("aborted", "from its target"), "speed clamped": ("finished", ""), "reversed joint": ("finished", "")}
        seen = {}
        for c in equal.cases("safety"):
            if c["level"] == "switch": continue
            x = equal.both(**c); self.assertTrue(x["equal"], x); self.assertEqual(x["largest_difference"], 0., c); seen[c["note"]] = (x["ended"], x["why"])
        for n, (end, why) in ends.items(): self.assertEqual(seen[n][0], end, n); self.assertIn(why, seen[n][1], n)

    def test_the_hint_about_degrees_is_the_same(self):
        """The compiled copy used to drop it. 20 rad is 20 x 57.3 = 1146 degrees, and 20 degrees is 0.35 rad, which the knee can reach."""
        c = next(c for c in equal.cases("safety") if "degrees" in c["note"]); x = equal.both(**c); self.assertTrue(x["equal"], x); self.assertIn("20 rad is 1146 degrees; for 20 degrees write deg(20).", x["why"])

    def test_missing_safety_code_is_noticed(self):
        """All 18 planted changes are recorded in mutants.json. Two are planted again here, one per file."""
        d = json.loads((fast.HERE / "mutants.json").read_text()); self.assertEqual([x["change"] for x in d["changes"]], [m[0] for m in mutants.LIST]); self.assertTrue(all(x["noticed"] for x in d["changes"])); self.assertEqual((len(d["changes"]), d["safety_runs"]), (18, len(equal.SAFETY)))
        for n in ("end stop not refused", "overtemperature read as healthy"): self.assertTrue(mutants.one(*next(m for m in mutants.LIST if m[0] == n))["noticed"], n)

    def test_a_changed_script_is_not_run_from_its_old_copy(self):
        for f in fast.PORTED: self.assertIsNotNone(fast.ported(fast.STACK / f), f"{f} changed: port the change to engine.cpp, run equal.py, then update SUMS")
        s = load.scenario(fast.STACK / STEP)["script"]
        with mock.patch.dict(fast.SUMS, {"demo/scripts/move.py": "0" * 12}):
            self.assertIsNone(fast.ported(s)); r, a = fast.execute(STEP, R + "knee1"); self.assertEqual(r["control"], "python")
            with self.assertRaises(load.FileError): fast.execute(STEP, R + "knee1", control="compiled")
        r, b = fast.execute(STEP, R + "knee1"); self.assertEqual(r["control"], "compiled"); self.assertTrue(same(a, b))

    def test_simulator_failure_is_an_error(self):
        """Stock gear on a 15 g finger link cannot be stepped at 50 us (make.py): the run must stop, not return numbers."""
        js = load.robot(fast.HERE / "robots/robot48"); hard = load.robot(fast.STACK / R / "knee1")[0]["gear"]
        with self.assertRaisesRegex(RuntimeError, "ran away"): fast.execute(STEP, "fast/robots/robot48", joints=[dict(j, gear=hard) for j in js])

    def test_robots_match_make_py(self):
        for p, t in make.files().items(): self.assertEqual((make.OUT / p).read_text(), t, p)


class LostDrive(unittest.TestCase):
    def test_python_world_agrees(self):
        """The new fault, added to the untouched Python world in six lines, gives the same run bit for bit. So does the script in Python."""
        class World(worlds.World):
            gone = ()
            def __init__(self, *a, **k):
                super().__init__(*a, **k); push, pop = self.twin.push, self.twin.pop
                self.twin.push = lambda j, *x: None if j in self.gone else push(j, *x); self.twin.pop = lambda: [x for x in pop() if x[0] not in self.gone]
            def _fault(self, f, on): self.gone = (self.names.index(f["target"]),)
        s = dict(fast.scenario("fast/scenarios/drop.toml"), duration_s=1.)
        with mock.patch.object(run.worlds, "World", World): a, x = run.execute(s, "joint", out=False, parts="openstack")
        b, y = fast.execute(s); c, z = fast.execute(s, control="python"); self.assertTrue(same(x, y)); self.assertTrue(same(y, z)); self.assertEqual((a["status"], a["why"]), (b["status"], b["why"])); self.assertGreater(y["seen/left_knee/age_s"][-1], .3)

    def test_one_lost_wrist_fells_a_robot_that_stops_everything(self):
        """By hand no sooner than 0.1 s of silence plus 0.1 m of free fall, 0.143 s. And within 0.4 s."""
        d, r, tr = rs.drop(rs.STAND, rs.STOP, "left_wrist_roll"); self.assertEqual((d["ended"], d["verdict"]), ("stale", "fail")); self.assertGreater(d["fell_after_s"], rs.by_hand()["free_fall_s"]); self.assertLess(d["fell_after_s"], .4)

    def test_the_same_program_is_safe_on_one_knee(self):
        """It coasts from at most 3.4 rad/s and does not reach its end stop at 2.4 rad."""
        o = rs.lone_knee(); self.assertNotEqual(o["ended"], "finished"); self.assertLess(o["furthest_rad"], .8); self.assertLess(o["rest_speed_rad_s"], .5)

    def test_a_damping_drive_sinks_and_a_holding_one_does_not(self):
        """Knee torque by hand: half the weight on a lever of 0.35 sin 0.1. Sinking speed: gear torque less friction, over the damping of 6.4 N.m.s/rad."""
        d, _, _ = rs.drop(rs.STAND); h = rs.by_hand(); self.assertLess(abs(d["knee_before_nm"]) / h["knee_static_nm"], 1.1); self.assertGreater(abs(d["knee_before_nm"]) / h["knee_static_nm"], .9)
        self.assertLess(abs(d["sink_rad_s"] / h["sink_rad_s"](d["knee_after_nm"]) - 1), .15); self.assertIsNotNone(d["fell_after_s"])
        d, r, _ = rs.drop(); self.assertIsNone(d["fell_after_s"]); self.assertEqual(r["verdict"], "pass"); self.assertLess(abs(d["sink_rad_s"]), .02)


class SharedSupply(unittest.TestCase):
    def test_old_environment_cannot_see_it(self):
        """Private supplies that take current back: a drive sees its own wire only, 33.6 V + 0.05 ohm x at most a few A."""
        d, _, _ = rs.brake(shared=False); self.assertLess(d["highest_drive_v"], 34.); self.assertGreater(d["most_returned_a"], 5)

    def test_one_joint_passes_and_six_fail(self):
        a, r, _ = rs.brake(("left_elbow",)); self.assertEqual(r["verdict"], "pass"); self.assertLess(a["highest_rail_v"], 37)
        b, r, _ = rs.brake(); self.assertEqual(r["verdict"], "fail"); self.assertGreater(b["highest_rail_v"], 51); self.assertEqual([c["name"] for c in r["checks"] if c["verdict"] == "fail"], ["supply stays below the weakest board"])

    def test_the_check_that_the_guard_study_adds(self):
        """It trips at battery + 8 V. Factory settings: every healthy drive goes over. By hand, a resistor of 0.5 ohm from 36 V passing the 8 to 10 A that come back settles near 36 + 0.5 x 9 = 40.5 V at most, below 41.6."""
        a = rs.brake()[0]["guard_check"]; self.assertEqual((a["limit_v"], a["drives_above"]), (41.6, 24)); self.assertGreater(a["longest_ms"], 50); self.assertGreater(rs.brake(supply=dict(clamp_v=40., clamp_ohm=1.))[0]["guard_check"]["drives_above"], 0)
        b = rs.brake(supply=dict(clamp_v=36., clamp_ohm=.5))[0]; self.assertEqual(b["guard_check"]["drives_above"], 0); self.assertLess(b["highest_rail_v"], 36 + .5 * b["most_returned_a"]); self.assertGreater(b["highest_rail_v"], 38)

    def test_the_voltage_is_a_setting_and_a_capacitor(self):
        """Heating starts 3 V below servo.max_voltage: 53 V as shipped on an n1. Twenty times the capacitance and the supply never gets there."""
        self.assertAlmostEqual(rs.brake()[0]["highest_rail_v"], 53, delta=.5); self.assertLess(rs.brake(supply=dict(c_f=.02))[0]["highest_rail_v"], 45)

    def test_one_knee_on_a_bench_rises_too(self):
        """Its own 1.47 mF fill where the robot's 12.3 mF do not: a rise is not proof of a robot-scale problem."""
        b = rs.bench(); self.assertGreater(b["highest_rail_v"], 50); self.assertGreater(b["highest_rail_v"], rs.brake(("left_elbow",))[0]["highest_rail_v"] + 10)

    def test_scenario_as_shipped_passes(self):
        r, tr = fast.execute("fast/scenarios/brake.toml"); self.assertEqual(r["verdict"], "pass"); self.assertGreater(tr["truth/rail/v"].max(), 37.); self.assertLess(tr["truth/rail/v"].max(), 40.)

    def test_battery_by_hand(self):
        """A battery that takes current back rises by resistance x current: 33.6 V + 0.05 ohm x I."""
        d, _, tr = rs.brake(supply=dict(returns=True)); self.assertAlmostEqual(d["highest_rail_v"], 33.6 + .05 * d["most_returned_a"], delta=.05); self.assertLess(np.abs(33.6 - .05 * tr["truth/rail/source_a"] - tr["truth/rail/v"]).max(), 1e-9)

    def test_no_charge_is_lost(self):
        """What the source gave, less what the bridges and the resistor took, is what the capacitors gained: 1 mF, and 24 x 0.47 mF at the drives."""
        r, tr = rs.brake(supply=dict(clamp_v=40., clamp_ohm=1.))[1:]; b = r["supply"]; gain = 1e-3 * (b["rail_v"] - 33.6) + 470e-6 * sum(tr[k][-1] - 33.6 for k in tr if k.startswith("truth/") and k.endswith("/bus_v"))
        self.assertGreater(b["clamp_c"], .05); self.assertAlmostEqual(b["source_c"] - b["drives_c"] - b["clamp_c"], gain, delta=1e-6)

    def test_a_perfect_shared_supply_equals_private_ones(self):
        """Different integration of the drive's capacitor (exact there, backward Euler here), so close and not equal."""
        a, _, x = rs.brake(shared=False); b, _, y = rs.brake(supply=dict(r_ohm=1e-7, returns=True)); self.assertLess(np.abs(x["truth/left_elbow/q_rad"] - y["truth/left_elbow/q_rad"]).max(), 1e-3); self.assertAlmostEqual(a["highest_drive_v"], b["highest_drive_v"], delta=.1)

    def pencil(self, c_f):
        """One knee without gear friction, on a capacitor that only it can fill. Torque from the path and the leg's inertia, copper loss from
        torque, the rest goes into the capacitor. Knows nothing of drives, buses or the engine. -> highest voltage"""
        m = worlds.body(fast.HERE / "robots/strong1/robot.urdf", "openstack"); E = Emin = .5 * c_f * 33.6**2; top = E; h = 1e-4
        for t in np.arange(.8, 1.12, h):
            q, v, a = path(1.2, [[.8, .3, 0.]], t); tau = m.inverse([q], [v], [a])[0] + 3.125e-4 * 81 * a; i = tau / 9 / .08; E = max(Emin, E - h * (tau * v + 1.5 * .044 * i * i)); top = max(top, E)
        return math.sqrt(2 * top / c_f)

    def test_energy_by_hand(self):
        s = fast.scenario(STEP); s = dict(s, args=dict(moves=dict(left_knee=[[.1, .6, 1.2], [.8, .3, 0.]])), check=[], supply=dict(volts=33.6, r_ohm=.05, c_f=.01, returns=False, why="")); js = [dict(j, gear=j["gear"] | dict(fric_fixed_nm=0., fric_load=0., backlash_rad=0.)) for j in load.robot(fast.HERE / "robots/strong1")]
        _, tr = fast.execute(s, "fast/robots/strong1", joints=js); rise = tr["truth/rail/v"].max() - 33.6; hand = self.pencil(.01 + 470e-6) - 33.6; print(f"\nknee into 10.5 mF: {rise:.2f} V simulated, {hand:.2f} V by hand"); self.assertLess(abs(rise / hand - 1), .15); self.assertGreater(abs(rise / (self.pencil(.02) - 33.6) - 1), .3)

    def test_supply_words_are_checked(self):
        t = (fast.HERE / "scenarios/brake.toml").read_text(); d = fast.HERE / "scenarios"
        for a, b, e in (("r_ohm", "r_mohm", "unknown key"), ("why = \"8 full", "why = 3 #", "must be str"), ("returns = false", "returns = 0", "true or false")):
            with tempfile.NamedTemporaryFile("w", dir=d, suffix=".toml") as f:
                f.write(t.replace(a, b)); f.flush()
                with self.assertRaisesRegex(load.FileError, e): fast.scenario(f.name)


class CarryOn(unittest.TestCase):
    def test_its_position_guard_still_stops_everything(self):
        """A knee sinking at 0.12 rad/s is 0.1 rad off after about 0.8 s, plus the 0.1 s to notice. The program then stops all drives, and the page used to leave that out."""
        d = json.loads((fast.HERE / "robotscale.json").read_text())["drive_lost"]; a, b = d["carry_on_knee"], d["carry_on_knee_no_guard"]; self.assertEqual((a["ended"], b["ended"]), ("aborted", "finished")); self.assertLess(a["program_stopped_all_after_s"], a["fell_after_s"]); self.assertLess(a["trunk_sunk_by_then_m"], .02); self.assertGreater(b["fell_after_s"], a["fell_after_s"])
        x = rs.drop(script="fast/scripts/carry_on.py", robot=rs.STAND); x = x[0] if isinstance(x, tuple) else x; self.assertEqual((x["ended"], x["program_stopped_all_after_s"]), (a["ended"], a["program_stopped_all_after_s"]))


class Record(unittest.TestCase):
    """The page quotes these files."""
    def test_page(self):
        p = (fast.HERE.parents[3] / "docs/independent-commercial/topics/ENGINE.md").read_text(); d = json.loads((fast.HERE / "robotscale.json").read_text()); f = json.loads((fast.HERE / "perf.json").read_text()); S = d["shared_supply"]
        for x in (S["one_elbow"]["highest_rail_v"], d["one_knee_on_a_bench_supply"]["highest_rail_v"], S["all_six"]["highest_rail_v"], S["all_six_drives_set_to_40v"]["highest_rail_v"], S["all_six_battery_takes_it"]["highest_rail_v"]): self.assertIn(f"{x:.1f} V", p)
        for k in ("all_six_resistor", "all_six_stronger_resistor", "all_six_4_mf", "all_six_20_mf", "all_six_c1_factory_setting"): self.assertIn(f"{S[k]['highest_rail_v']:.1f} V", p)
        q = json.loads((fast.HERE / "equal.json").read_text()); self.assertIn(f"{q['messages']:,} identical", p); self.assertIn(f"{q['equal']} of {q['runs']} equal", p); self.assertIn(f"{d['drive_lost']['carry_on_knee']['program_stopped_all_after_s']:.2f} s", p)
        for k in ("stop_all_wrist", "carry_on_knee", "carry_on_knee_no_guard"): self.assertIn(f"{d['drive_lost'][k]['fell_after_s']:.2f} s", p)
        for n, c in f["compiled"].items(): self.assertIn(f"| {n} | {c['cycle_processor_time']['median_us']:g} µs | {c['cycle_processor_time']['p99_us']:g} µs | {c['cycle_processor_time']['worst_us']:.0f} µs |", p); self.assertIn(f"{c['compiled']['times_real_time']:g}×", p)


if __name__ == "__main__": unittest.main()
