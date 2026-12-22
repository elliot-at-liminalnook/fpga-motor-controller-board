"""openstack/demo: the four blocks joined. OUR SIMULATION; level switch executes the maker's control source. SPDX-License-Identifier: MIT"""
import json, math, sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
from independent.commercial.openstack.demo import limits, make, pace, run as demo, scene
from independent.commercial.openstack import built
from independent.commercial.openstack.interface import load, world as worlds
from independent.commercial.openstack.robot import urdf

KNEE = "left_knee"
_kept = {}


def kept(test, robot, level="joint"):
    """Each run once per test session."""
    k = test, robot, level
    if k not in _kept: _kept[k] = demo.go(robot, test, level)
    return _kept[k]


class Files(unittest.TestCase):
    def test_robots_match_make_py(self):
        for p, t in make.files().items(): self.assertEqual((make.OUT / p).read_text(), t, p)

    def test_the_leg_is_the_robots_left_leg(self):
        """Mass below the hip by hand, half-weight leg of robot/make.py: hip .3 + .4, thigh .7 + .45, shin .45 + .2, ankle .15, foot .25 = 2.9 kg."""
        hung = lambda r, parts: sum(l.m for l in urdf.read(scene.HERE / f"robots/{r}/robot.urdf").links if l.name.startswith(tuple("left_" + p for p in parts)))
        self.assertAlmostEqual(hung("robot24", ("hip", "thigh", "shin", "ankle", "foot")), 2.9, 9); self.assertAlmostEqual(hung("leg3", ("thigh", "shin", "ankle", "foot")), 2.2, 9); self.assertAlmostEqual(hung("knee1", ("shin", "ankle", "foot")), 1.05, 9)

    def test_one_script_for_all(self): self.assertEqual({load.scenario(p)["script"] for p in (scene.HERE / "scenarios").glob("*.toml")}, {str((scene.HERE / "scripts/move.py").resolve())})

    def test_misspelt_world_is_refused(self):
        p = scene.HERE / "worlds/planted_by_test.toml"
        try:
            p.write_text("schema = 1\nflor = true\n")
            with self.assertRaisesRegex(load.FileError, "Did you mean 'floor'"): scene.read("planted_by_test")
        finally: p.unlink()

    def test_interface_is_left_as_found(self):
        a, b = worlds.World, worlds.body
        with self.assertRaises(ValueError): scene.execute("slip", "knee1", joints=[dict(j, name="other") for j in load.robot(scene.HERE / "robots/knee1")])
        self.assertIs(worlds.World, a); self.assertIs(worlds.body, b)


class Hand(unittest.TestCase):
    """Known answers."""
    def test_steady_push(self):
        """Worked out in demo/run.py, steady_push(). The hip's give halves the push of the same knee."""
        for r, about in (("knee1", 11.1), ("leg3", 5.5)): sim, hand = demo.steady_push(r); self.assertAlmostEqual(hand, about, 1); self.assertLess(abs(sim / hand - 1), .05, r)

    def test_standing_robot_weighs_what_it_should(self):
        """Trunk 4, legs 2 x 2.9, arms 2 x 3.2: 16.2 kg, 158.9 N."""
        r, tr = kept("stand", "stand24"); f = demo.facts("stand", tr); self.assertEqual(r["verdict"], "pass"); self.assertLess(abs(f["floor_n"] / (16.2 * 9.81) - 1), .01)

    def test_slip_is_stopped_when_expected(self):
        """The slipped sensor itself shows 0.45 / 9 = 0.050 rad of the 0.060 guard. The motor then pushes the wrong way with its 6 N.m limit on
        0.1 kg.m2: the last 0.010 rad take 18 ms at most. Two to three 2 ms cycles pass before the program can act."""
        for r in ("knee1", "leg3"):
            x, tr = kept("slip", r); s = demo.facts("slip", tr)["stopped_after_s"]; self.assertEqual(x["status"], "aborted"); self.assertGreaterEqual(s, 0.); self.assertLess(s, .018 + 3 * .002 + .002)


    def test_a_stop_without_the_slip_fails(self):
        """Found by a reviewer: the fault test passed although the fault never came. A 60 N bump at 0.2 s trips the same guard."""
        bump = dict(t=.2, until=.25, target="left_shin", type="push", force_n=[60., 0., 0.], point_m=[0., 0., -.3]); slip, = load.scenario(scene.HERE / "scenarios/slip.toml")["fault"]
        for fault in ([bump], [bump, slip]): r, _ = scene.execute("slip", "knee1", change=dict(fault=fault)); self.assertEqual((r["status"], r["verdict"]), ("aborted", "fail")); self.assertLess(r["ended_s"], .45); self.assertIn("it had to be from 0.45 to 0.5 s", r["why"])
        r, _ = scene.execute("slip", "knee1", change=dict(fault=[])); self.assertEqual((r["status"], r["verdict"]), ("finished", "fail"))

    def test_how_late_a_slip_is_noticed_depends_on_its_size(self):
        """By hand, 7 pole pairs: cos(7 x slip) of the torque is left. 0.1 rad leaves 76 %, so the drive still holds, the reading is right and
        only the joint is wrong by 0.1 / 9 = 11 mrad plus play and friction: nothing to notice. 0.9 rad is a full turn and shows as 0.1 rad, above the 0.06 guard."""
        d = {(x["robot"], x["slip_rad"]): x for x in json.loads((scene.HERE / "limits.json").read_text())["slips"]}
        for r in limits.ROBOTS: self.assertEqual([d[r, s]["noticed"] for s in limits.SLIPS], [False, False, True, True, True, True, True]); self.assertGreater(d[r, .2]["after_s"], .1); self.assertLess(d[r, .9]["after_s"], .005)
        for k in (("knee1", .1), ("knee1", .2)):
            now = limits.slip(*k); self.assertEqual(now["noticed"], d[k]["noticed"]); self.assertAlmostEqual(now["off_target_rad"], d[k]["off_target_rad"], delta=1e-3)
        self.assertLess(d["knee1", .1]["settled_off_rad"], .1 / 9 + .00576 + .005)

    def test_push_with_play_by_hand(self):
        """Half of the drop from knee to leg is the hip's springiness, the rest is play in two gears. Within 5 %."""
        p = json.loads((scene.HERE / "limits.json").read_text())["pushes"]
        for r in limits.ROBOTS:
            for n in ("no play", "with play"): self.assertLess(abs(p["smooth_pad"][n]["simulated"][r] / p["smooth_pad"][n]["by_hand"][r] - 1), .05, (r, n))
            self.assertAlmostEqual(limits.push(r)[0], p["gears"]["as built"][r], delta=.01)
        self.assertAlmostEqual(limits.by_hand("knee1"), demo.steady_push("knee1")[1], 9); share = lambda n: p["gears"][n]["leg3"] / p["gears"][n]["knee1"]; self.assertAlmostEqual(share("no play"), .5, delta=.03); self.assertLess(share("as built"), .35)
        self.assertEqual((scene.HERE / "limits.md").read_text(), limits.report(json.loads((scene.HERE / "limits.json").read_text())))


class Setup(unittest.TestCase):
    def test_missing_drive_code_names_the_script(self):
        with self.assertRaisesRegex(FileNotFoundError, "adapters/moteus/build.sh"): built.adapter("libnot_there")

    def test_current_loop_is_one_the_makers_tool_allows(self):
        """moteus_tool.py:2476: at most the control rate over 30. n1 runs at 20 kHz here."""
        for r in make.KEEP:
            for j in load.robot(scene.HERE / "robots" / r): self.assertLessEqual(j["conf"]["servo.pid_dq_hz"], 20000 / 30 + 1); self.assertLessEqual(j["conf"]["motor_position.sources.0.pll_filter_hz"], j["conf"]["servo.pid_dq_hz"])

    def test_the_tools_default_makes_these_joints_shake(self):
        """200 Hz, the tool's default, with our stiffness. Kept: whoever copies the gains must also set the loop speed."""
        slow = lambda: [dict(j, conf=j["conf"] | {"servo.pid_dq_hz": 200., "motor_position.sources.0.pll_filter_hz": 200.}) for j in load.robot(scene.HERE / "robots/knee1")]
        r, tr = scene.execute("step", "knee1", joints=slow()); self.assertEqual(r["verdict"], "fail"); self.assertGreater(demo.facts("step", tr)["peak_gear_nm"], 10.)

    def test_stored_pace(self):
        """24 joints cost most of a 2 ms cycle or more; the exact number belongs to the computer, so only its size is checked."""
        d = json.loads((scene.HERE / "pace.json").read_text())["joints"]; m = {int(k): max(x["median_ms"] for x in v) for k, v in d.items()}; self.assertLess(m[3], 1.); self.assertGreater(m[24], 1.); self.assertGreater(len(pace.cycles("knee1")), 400)


class Joined(unittest.TestCase):
    def test_gear_torque_is_newton_metres_at_both_levels(self):
        """Level "joint" once reported it times the 50 us step, 20,000 times too small (test_openstack_twin.py)."""
        a, b = (kept("step", "knee1", l)[1][f"truth/{KNEE}/gear_nm"] for l in ("joint", "switch")); self.assertGreater(np.abs(a).max(), 1.); self.assertLess(abs(np.abs(a).max() / np.abs(b).max() - 1), .1)

    def test_contact_reaches_the_robot_and_scripts_cannot_see_it(self):
        r, tr = kept("touch", "leg3"); self.assertGreater(tr["truth/body/push_x_n"].max(), 5.); self.assertFalse([k for k in tr if k.startswith("seen") and "body" in k])
        _, free = scene.execute("touch", "leg3", scene="slip"); self.assertEqual(free["truth/body/push_x_n"].max(), 0.)        # no world file, no pad

    def test_24_joints_and_one_in_detail(self):
        r, tr = kept("slip", "robot24", "mixed"); self.assertEqual((r["verdict"], len(r["levels"]), [n for n, l in r["levels"].items() if l == "switch"]), ("pass", 24, [KNEE])); _, a = kept("slip", "robot24"); _, leg = kept("slip", "leg3")
        c = demo.compare("slip", a, tr, r["levels"]); self.assertTrue(all(v["ok"] for k, v in c.items() if k in demo.LIMIT), c)
        c = demo.compare("slip", leg, a, make.PITCH); self.assertLess(c["angle_mrad"]["value"], 1e-3)                     # same leg on a fixed trunk: must be the same numbers

    def test_road_to_hardware_changes_nothing(self):
        """Through the maker's Python library the program sees the same numbers, and no hidden ones."""
        p = demo.library_path(); self.assertEqual((p["largest_difference"], p["same_ending"], p["truth_visible"]), (0., True, False)); self.assertEqual(p["checks"]["stopped before the end stop"], "cannot tell")

    def test_a_planted_difference_is_caught(self):
        _, a = kept("step", "leg3")
        self.assertTrue(demo.compare("step", a, a, make.PITCH)["angle_mrad"]["ok"]); c = demo.compare("step", a, {k: (v + .002 if k == f"truth/{KNEE}/q_rad" else v) for k, v in a.items()}, make.PITCH); self.assertFalse(c["angle_mrad"]["ok"]); self.assertAlmostEqual(c["angle_mrad"]["value"], 2., 6)

    def test_a_wrong_ankle_torque_is_caught(self):
        """Found by a reviewer: only the knee's torque was scored. 0.2 N.m planted on the ankle's peak must fail, 0.02 must not."""
        _, a = kept("step", "leg3"); k = "truth/left_ankle_pitch/gear_nm"; i = np.argmax(np.abs(a[k]) * (a["t"] > .1))
        for x, ok in ((.2, False), (.02, True)): b = a[k].copy(); b[i] += math.copysign(x, b[i]); self.assertEqual(demo.compare("step", a, a | {k: b}, make.PITCH)["other_torque"]["ok"], ok)

    def test_bookkeeping_is_counted_apart(self):
        d = json.loads((scene.HERE / "results.json").read_text()); self.assertEqual([demo.within(d, k)[1] for k in ("knee", "leg", "robot", "bookkeeping")], [3, 3, 3, 3]); self.assertEqual(demo.within(d, "bookkeeping")[0], 3)

    def test_published_results(self):
        d = json.loads((scene.HERE / "results.json").read_text()); self.assertEqual(set(d["runs"]), {"/".join(r) for r in demo.RUNS}); self.assertTrue(d["all_runs_pass"]); self.assertEqual(demo.misses(d), set(demo.KNOWN)); self.assertEqual({x["verdict"] for x in d["with_cable"]["tests"].values()}, {"pass"}); self.assertEqual((scene.HERE / "report.md").read_text(), demo.report(d))
        for k in ("knee1/slip/joint", "leg3/slip/joint", "leg3/touch/joint"):
            r, t, l = k.split("/"); now = demo.facts(t, kept(t, r, l)[1])
            for n, v in now.items(): self.assertAlmostEqual(v, d["runs"][k]["facts"][n], delta=1e-3 * max(1, abs(v)), msg=f"{k} {n}: run demo.run again")


if __name__ == "__main__": unittest.main()
