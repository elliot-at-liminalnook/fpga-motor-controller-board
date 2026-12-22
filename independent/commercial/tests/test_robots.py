"""Robot survey: counts, hand sums, planted faults, past mistakes. Snippet checks skip if the git-ignored raw copies are absent."""
import importlib.util, json, pathlib, sys, unittest
sys.dont_write_bytecode = True
H = pathlib.Path(__file__).resolve().parents[1]/"studies/robots"
s = importlib.util.spec_from_file_location("robots_check", H/"check.py"); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
REPORT = H.parents[3]/"docs/independent-commercial/topics/ROBOTS.md"
NAMES = {r["name"]: r for r in C.D.ROWS}
def result(n): return NAMES[n]["cells"]["measured"]
class T(unittest.TestCase):
    def test_shape(self):
        S = C.summary(); self.assertGreaterEqual(S["robots"], 25)
        self.assertEqual(len(NAMES), S["robots"]); self.assertEqual(sum(S["by_class"].values()), S["robots"])
        for j in C.D.JOBS:   # a job must rest on bought hardware; without an instrument it may only be called demonstrated
            for n in j["robots"]:
                self.assertIn(NAMES[n]["class"], ("bought", "module"))
                if "| seen |" in result(n): self.assertIn("demonstrated", j["status"])
        self.assertEqual(C.problems([*C.cells(), *C.reasons()], raw=False), [])
    def test_hand_sums(self):   # by hand: sqrt(3.355), sqrt(4.709), 2.170*28, 6.9*9.81*.171, 9.81*.275^2/8, 4.905*.275, 3.45*1.349^2, 350/10.15, 4.905*.02^2, 4.905*.1^2
        for k, v in {"tello_landing_m_s": 1.832, "solo_landing_m_s": 2.170, "solo_travel_in_28_ms_mm": 60.8, "tello_landing_J": 11.57, "tello_rise_from_275_ms_mm": 92.7, "tello_landing_from_275_ms_m_s": 1.349,
                     "tello_landing_from_275_ms_J": 6.28, "dexwrist_rise_ms": 34.5, "free_fall_in_20_ms_mm": 1.96, "free_fall_in_100_ms_mm": 49.1}.items():
            self.assertAlmostEqual(C.sums()[k]/v, 1, delta=.002)
    def test_planted(self):
        self.assertTrue(C.problems([("x", "drive", ["a", "guess", "solo", "abcdefgh"])], raw=False))
        self.assertTrue(C.problems([("x", "drive", ["a", "vendor", "nosource", "abcdefgh"])], raw=False))
        if C.have_raw(): self.assertTrue(C.problems([("x", "drive", ["a", "vendor", "solo", "uses a VESC in every joint"])])); self.assertTrue(C.problems([("x", "drive", ["a", "vendor", "solo", ""])]))
    # Mistakes a reviewer found in the first version. Each stays here with its known answer.
    def test_solo_tests_ran_on_bought_boards(self): self.assertEqual(NAMES["Solo"]["class"], "module")
    def test_scripted_slip_ramp_is_not_a_reflex(self):
        x = result("Tactile slip-reflex hand"); self.assertIn("closed loop", x); self.assertIn("19", x); self.assertNotIn("185", x)
    def test_sensing_error_is_not_control_error(self):
        self.assertIn("force sensing", result("FORTE gripper")); self.assertIn("not an accuracy", result("MAGPIE gripper"))
        for n in ("ToddlerBot", "ARX arm, Minimalist Compliance Control"): self.assertIn("force estimate", result(n)); self.assertIn("+/-", result(n))
    def test_best_bandwidth_is_not_left_out(self):
        self.assertIn("150 Hz", result("Stanford Doggo")); self.assertIn("rise time", result("DexWrist"))
    def test_undescribed_balance_angle_is_not_a_measurement(self): self.assertIn("| seen |", result("WPI wheeled biped"))
    def test_drives_findable_in_stored_pages(self):
        self.assertEqual(NAMES["ORCA hand"]["class"], "bought"); self.assertEqual(NAMES["DIABLO"]["class"], "maker"); self.assertIn("cutoff", NAMES["AR4"]["cells"]); self.assertIn("drive", NAMES["Duke Humanoid"]["cells"]); self.assertIn("Mini Cheetah", NAMES)
    @unittest.skipUnless(C.have_raw(), "raw copies absent")
    def test_snippets_and_hashes(self):
        self.assertEqual(C.problems([*C.cells(), *C.reasons()]), []); self.assertEqual(C.hashes(), [])
    def test_saved_and_report(self):
        S = C.summary(); self.assertEqual(json.loads((H/"robots.json").read_text())["summary"], S); t = REPORT.read_text()
        b = S["by_class"]
        for x in (f"{S['robots']} robots", f"| Bought drive | {b['bought']} |", f"| Bought bare board | {b['module']} |", f"| Own board | {b['custom']} |", f"| Made by the robot's maker | {b['maker']} |", f"| Not found | {b['unknown']} |",
                  f"{S['unknown']} of {S['cells']} cells", f"{S['cutoff_known']} of the {S['robots']}", *C.table()): self.assertIn(x, t)
        self.assertEqual(t.count("\n## What this does not show"), 1); self.assertGreater(t.index("## What this does not show"), t.rindex("\n## Reproduce"))
if __name__ == "__main__": unittest.main()
