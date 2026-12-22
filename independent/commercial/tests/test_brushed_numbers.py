# SPDX-License-Identifier: MIT
"""Hand checks on the one-board-for-everything numbers."""
import json, math, sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studies.brushed import universality as u


class Numbers(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.r = json.loads((u.HERE / "universality.json").read_text())

    def test_sense_scale_by_hand(self):
        s = u.sensing()                                          # 3.3 V / 4096 = 0.8057 mV; / 20 / 0.5 mohm = 80.57 mA; 4 N per A
        self.assertAlmostEqual(s["x1"]["mA_per_code"], 80.57, 2); self.assertAlmostEqual(s["c1"]["mA_per_code"], 20.14, 2)
        self.assertAlmostEqual(s["x1"]["tip_N_per_code"], 0.322, 3); self.assertAlmostEqual(s["x1"]["drift_mA_30C"], 600)
        self.assertAlmostEqual(s["project finger card"]["sense_heat_W_at_30A"], 6.75)      # 1.5 x 900 x 5 mohm
        self.assertAlmostEqual(s["x1"]["noise_0_100Hz_mA"][0], 360 * 0.8165 * math.sqrt(100 / 7500), delta=0.01)
        self.assertAlmostEqual(s["XL330 servo"]["friction_tip_N"], 0.0119 / 0.035, 2)
        self.assertAlmostEqual(s["XL330 servo"]["motor_mA_if_supply_reads_100mA_at_stall"], 383, delta=1)      # sqrt(0.1 A x 1.47 A)
        for lo_hi, want in zip(s["c1"]["noise_0_100Hz_mA"], (2.55, 6.31)): self.assertAlmostEqual(lo_hi, want, delta=0.01)      # 1.9 and 4.7 codes x 20.14 mA x 0.8165 / sqrt(150)
        self.assertEqual(s["r5"]["mA_per_code"], s["x1"]["mA_per_code"]); self.assertAlmostEqual(s["x1"]["gain40_mA_per_code"], 40.28, 2); self.assertAlmostEqual(s["x1"]["gain40_full_scale_A"], 70)

    def test_two_leg_switching(self):
        """Centre-aligned switching over two legs equals one leg at twice the rate. Checked by marching the actual leg pattern."""
        for L, peak, heat in ((250e-6, 0.494, 1.028), (65e-6, 0.922, 1.38)):                      # the reviewer's own time march
            a, b = u.two_leg(48, 0.375, 15e3, L=L), u.ripple(48, 0.375, 30e3, L=L)
            self.assertAlmostEqual(a["peak_A"], b["peak_A"], delta=3e-3); self.assertAlmostEqual(a["heat_ratio"], b["heat_ratio"], delta=5e-3)
            self.assertAlmostEqual(b["peak_A"], peak, delta=3e-3); self.assertAlmostEqual(b["heat_ratio"], heat, delta=5e-3)

    def test_heavy_joint_power_by_hand(self):
        h = u.heavy(); self.assertAlmostEqual(h["needed_W"], 460.8 + 210.6, 1)      # 60 A x 0.08 x 8 x 12 rad/s; 1.5 x 3600 x 39 mohm
        self.assertAlmostEqual(h["needed_phase_V"], 5.12 + 2.34, 2); self.assertIsNone(h["allowed_W"]["48 V"]["r5"]); self.assertAlmostEqual(h["allowed_W"]["36 V"]["r4"], 525)
        self.assertEqual((h["allowed_W"]["24 V"]["r5"], h["allowed_W"]["48 V"]["x1"], h["allowed_W"]["48 V"]["n1"]), (600, 500, 667))

    def test_planted_mistakes_are_current_and_all_caught(self):
        from studies.brushed import mutations as m
        r = json.loads((m.HERE / "mutations.json").read_text()); self.assertEqual(r["source_sha256"], m.digest(), "rerun studies/brushed/mutations.py")
        self.assertEqual((r["planted"], r["caught"]), (len(m.PLANTED), len(m.PLANTED)))

    def test_ripple_three_ways(self):
        for V, f, L in ((6, 40e3, 65e-6), (24, 15e3, 250e-6), (48, 15e3, 65e-6), (48, 40e3, 650e-6)):
            a, b = u.ripple(V, 0.375, f, L=L), u.stepped(V, 0.375, f, L=L)
            self.assertAlmostEqual(a["peak_A"], b["peak_A"], delta=2e-3 * a["peak_A"]); self.assertAlmostEqual(a["pp_A"], b["pp_A"], delta=2e-3 * a["pp_A"])
        a = u.ripple(48, 0.375, 40e3, L=650e-6); D = 0.375 * 4.49 / 48
        self.assertAlmostEqual(a["pp_A"], 48 * D * (1 - D) / (650e-6 * 40e3), delta=0.01 * a["pp_A"])       # straight-line approximation
        self.assertAlmostEqual(a["rms_A"], math.sqrt(0.375**2 + a["pp_A"]**2 / 12), delta=1e-3)

    def test_stuck_switch_by_hand(self):
        row = next(x for x in u.brushed() if x["volts"] == 48 and x["L_uH"] == 250)
        self.assertAlmostEqual(row["stuck_on_A"], 10.69, 2); self.assertAlmostEqual(row["stuck_on_W"], 513, delta=1); self.assertAlmostEqual(row["us_to_1A"], 5.5, delta=0.05)

    def test_shelf(self):
        for n, rate in ((8, 0.02), (24, 0.05), (48, 0.1)):
            k, m = u.shelf(n, rate), n * rate; cdf = lambda k: sum(math.exp(-m) * m**i / math.factorial(i) for i in range(k + 1))
            self.assertGreaterEqual(cdf(k), 0.95); self.assertTrue(k == 0 or cdf(k - 1) < 0.95)

    def test_cards_reproduce_project_rows(self):
        c = u.cards(); one = c["robots"][0]
        self.assertAlmostEqual(one["three_sizes_USD"], 8 * (195.96518 + 221.83071 + 270.49863), 2); self.assertEqual(c["area_cm2"]["H-m4"], 104.44)
        self.assertEqual(sum(abs(r["extra_percent"]) < 1 for r in c["robots"]), 1)                # the tie is one case in nine
        self.assertTrue(all(9 < r["extra_percent"] < 20 for r in c["robots"][1:]))

    def test_hand_mass(self): self.assertAlmostEqual(u.hand()["x1 board"]["shoulder_Nm"], 16 * 0.0238 * 9.81 * 0.6, 6)

    def test_recorded_file_is_current(self):
        now = json.loads(json.dumps(u.everything()))
        for k in ("sensing", "heavy", "brushed", "cards", "hand16", "bought", "spares", "software", "wire", "robots"): self.assertEqual(now[k], self.r[k], k)      # robots was missing here, so a corrected price went unnoticed

    def test_report_savings(self):
        """moteus $18,818.80 less servo and RobStride $15,295.00 is $3,523.80, or 35 hours at $100."""
        t = (u.HERE.parents[3] / "docs/independent-commercial/topics/BRUSHED.md").read_text(); r = self.r["robots"]; self.assertAlmostEqual(r["24 | 1"]["servo+smart saves"], 18818.8 - 15295.0, 6)
        for size, name, key in (("24 | 1", "24 joints | Bus servos on fingers, moteus elsewhere", "servo+moteus"), ("24 | 1", "24 joints | Bus servos on fingers, RobStride elsewhere", "servo+smart"), ("48 hands | 1", "48 joints, 24 of them fingers | Bus servos on fingers, moteus elsewhere", "servo+moteus")):
            self.assertIn(f"| {name} | ${r[size][key + ' saves']:,.0f} | {r[size][key + ' hours at $100']:.0f} hours |", t)


if __name__ == "__main__": unittest.main()
