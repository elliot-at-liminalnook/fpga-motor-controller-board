"""Smooth finger: hand calculations, the pinned Arm result, one swap at a time, a bought drive, and planted faults.

    bin/light python3 -B -m unittest tests.test_smoothfinger      (from independent/commercial, about a minute)
"""
import json, math, sys, unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from studies.smoothfinger import pinned as p

R = json.loads((p.HERE / "results.json").read_text()); SKEW = json.loads((p.HERE / "skew.json").read_text()); LOGIC = json.loads((p.HERE / "logic.json").read_text())
GF_NM = .00980665*.035                      # one gram-force at 35 mm
MA_PER_GF = 1e3*GF_NM/(10*.02)              # 10:1 gear, 0.02 N.m per peak phase ampere
have_drive = (ROOT / "build/moteus/libmoteus.so").exists()


class Hand(unittest.TestCase):
    def test_current_for_one_gram_force(self): self.assertAlmostEqual(MA_PER_GF, 1.716, delta=.001)
    def test_code_sizes(self):
        self.assertAlmostEqual(16e3/(.8*4096), 4.883, delta=.001)                                  # Arm path: +-8 A over 80% of 4096 codes
        for key, shunt in (("drives_c1", .002), ("drives_c1_10mohm", .01), ("drives_c1_20mohm", .02)):  # 3.3 V, gain 20
            lsb = float(R[key]["results"]["0.6"]["drive"].split("lsb_mA")[1].split()[0]); self.assertAlmostEqual(lsb, 3300/4096/shunt/20, delta=.002)
    def test_fully_stuck_error(self):
        # A load that does not move at all misses the whole sine: 2.04 gf / sqrt 2.
        stuck = .0007/GF_NM/math.sqrt(2); self.assertAlmostEqual(stuck, 1.442, delta=.001)
        for k in ("friction:arm_0:3", "friction:arm_0.5:3", "friction:c1_10mohm:3", "friction:c1_20mohm:3"): self.assertAlmostEqual(R[k]["results"]["median"], stuck, delta=.05)
        for ax in ("axis_a", "axis_b"): self.assertAlmostEqual(LOGIC["results"]["friction 0.0010297 N.m"][ax]["rms_gf"], stuck, delta=.05)
    def test_ripple_against_code(self):
        # Review found that rounding alone is not the cause. Winding ripple at the 4 N operating point, one leg high and two low.
        # Both paths switch at 60 kHz. One 20 kHz pulse per update triples the ripple, so readings cross codes and the average keeps the detail.
        # 0.7 A x 0.3717 ohm = 0.26 V per phase, so about 1.5 x 0.26 V / 24 V of each period drives the winding, in two halves.
        def ripple_ma(hz): return 1e3*(24*2/3)/900e-6*(1.5*.7*.3717/24/hz/2)
        self.assertAlmostEqual(ripple_ma(20e3), 7.2, delta=.1); self.assertAlmostEqual(ripple_ma(60e3), 2.4, delta=.1)
        self.assertGreater(ripple_ma(20e3), 4.883); self.assertLess(ripple_ma(60e3), 4.883/2+.1)     # over one code, about half a code
    def test_half_range_reaches_the_motor_limit(self):
        self.assertAlmostEqual(2048*4.8828e-3, 10, delta=.001); self.assertAlmostEqual(2048*4.8828e-3/2, 5, delta=.001)   # the motor's limit is 5 A
    def test_logic_sensor_noise(self):
        # Uniform +-A at every tick, averaged over 900 stream bits, then three phases into one: A/sqrt3 x sqrt(2/3) / sqrt900.
        for amp in (.05, .15, .4):
            hand = 1e3*amp/math.sqrt(3)*math.sqrt(2/3)/30
            for ax in ("axis_a", "axis_b"): self.assertLess(abs(LOGIC["results"][f"sensor noise +-{amp:g} A, friction 0.0 N.m"][ax]["sensed_minus_true_ma"]/hand - 1), .06)
        # AMC1306M05, SBAS734D p. 8: signal-to-noise 82.5 dB typical, 78 dB minimum at 50 mV peak. Across 5 milliohm:
        ma = [50/math.sqrt(2)/10**(db/20)/5e-3 for db in (82.5, 78)]; self.assertAlmostEqual(ma[0], .53, delta=.01); self.assertAlmostEqual(ma[1], .89, delta=.01)
    def test_skew(self):
        # Extra false force = steepest acceleration slope x effective mass / length x 25 us. An upper estimate, so allow 25%.
        f = SKEW["fixed_change_us"]; hand = 25*SKEW["hand"]["n_per_us"]; seen = f["25"]["worst_n"] - f["0"]["worst_n"]
        self.assertLess(abs(seen/hand - 1), .25)
        self.assertEqual((f["0"]["false_contacts"], f["25"]["false_contacts"]), (0, 64))
        self.assertAlmostEqual(f["25"]["worst_n"], 1.7181614, delta=.001)                          # recorded at the pin
        self.assertEqual(SKEW["two_free_running_clocks_time_stamped"]["false_contacts"], 0)
        self.assertEqual(SKEW["two_free_running_clocks_newest_reading"]["false_contacts"], 64)


class Rerun(unittest.TestCase):
    def test_recorded_arm_number(self): self.assertAlmostEqual(p.arm()[0]["rms_gf"], 1.00315731, delta=2e-8)
    def test_recorded_logic_number(self):
        self.assertAlmostEqual(LOGIC["results"]["as pinned"]["axis_a"]["rms_gf"], .311528351, delta=2e-8); self.assertTrue(LOGIC["byte_identical_to_recorded_trace"])
    def test_ways_to_fix_the_arm_path(self):
        # Removing the rounding fixes it. Slower pulses, whose larger ripple moves readings across codes, mostly fix it with the rounding left in.
        kw = dict(frames=8000, start=6400); base = p.arm(**kw)[0]["rms_gf"]
        self.assertGreater(base, .8); self.assertLess(p.arm(dict(ADC_FRAC=60), **kw)[0]["rms_gf"], .4); self.assertLess(p.arm(pulses=1, **kw)[0]["rms_gf"], .65)
    def test_one_force_is_not_representative(self):
        # 0.7 gf more average force moves the pinned Arm result a lot; the unrounded one hardly moves.
        q = {k[8:]: v["results"] for k, v in R.items() if k.startswith("partner:")}; self.assertGreater(q["as pinned"]["highest"]/q["as pinned"]["lowest"], 2)
        self.assertLess(q["current not rounded"]["highest"] - q["current not rounded"]["lowest"], .05)
        # Candidates that did not explain why the logic path tolerates the same rounding.
        for k in ("pulse steps as in the logic path", "one update more delay", "0.1 code of noise after rounding"): self.assertGreater(q[k]["median"], .7, k)
    def test_same_rounding_does_not_break_the_logic_path(self):
        # The reverse test. The first report expected about 1 gf and had not run it.
        self.assertTrue(LOGIC["relinked_without_rounding_is_byte_identical"]); r = LOGIC["results"]
        one = [r[f"sensor input rounded to 1 codes, held {h} ticks"][a]["rms_gf"] for h in (1, 257, 1800) for a in ("axis_a", "axis_b")]
        self.assertLess(max(one), .5); self.assertGreater(max(one), .4)
        self.assertGreater(r["sensor input rounded to 2 codes, held 257 ticks"]["axis_b"]["rms_gf"], .55)   # the hook does act
    def test_friction_rows_use_the_chosen_setting(self):
        # The first table ran the stock c1 at 100 Hz although 25 Hz had been chosen, with one seed.
        rows = {k: v["results"] for k, v in R.items() if k.startswith("friction:c1")}; self.assertEqual(len(rows), 20)
        for k, r in rows.items():
            sel = {b: v for b, v in r["selection_rms_gf"].items() if v is not None}; self.assertEqual(float(min(sel, key=sel.get)), r["bandwidth_hz"], k); self.assertEqual(r["units"], 24)
    def test_sampling_instant_swap_runs(self):
        # Found here: moving the instant used to leave the speed estimator's clock behind and stopped the run.
        self.assertLess(abs(p.arm(frames=3200, start=1600, shift=1596)[0]["rms_gf"] - 1.24), .15)
    @unittest.skipUnless(have_drive, "build the moteus adapter first")
    def test_bought_drive(self):
        a = p.drive(noise=.6, bw=1000, seed=5, opts={"servo.current_sense_ohm": .02}, shunt=.02)["rms_gf"]; b = p.drive(noise=.6, bw=200, seed=5)["rms_gf"]
        self.assertLess(a, .5); self.assertGreater(b, .8)
    @unittest.skipUnless(have_drive, "build the moteus adapter first")
    def test_bandwidth_stops_at_1000(self):
        # The adapter follows the maker's tool: control rate / 30. The old 2000 Hz column was a copy. Writing the setting directly does change it.
        kw = dict(noise=.6, seed=5, shunt=.02); o = {"servo.current_sense_ohm": .02}; a = p.drive(bw=1000, opts=o, **kw)["rms_gf"]
        self.assertEqual(a, p.drive(bw=2000, opts=o, **kw)["rms_gf"]); self.assertNotEqual(a, p.drive(bw=1000, opts={**o, "servo.pid_dq_hz": 2000}, **kw)["rms_gf"])
    @unittest.skipUnless(have_drive, "build the moteus adapter first")
    def test_planted_wrong_resistor_setting(self):
        # New resistors fitted but the drive not told: it reads ten times too much current and must not score well.
        try: x = p.drive(noise=.6, bw=200, seed=5, shunt=.02)["rms_gf"]
        except ValueError: return
        self.assertGreater(x, 20)
    def test_planted_missing_frame(self):
        with self.assertRaises(ValueError): p.parse("P 0 0 1 2\nP 0 2 1 2\n", 0, 2)


if __name__ == "__main__": unittest.main()
