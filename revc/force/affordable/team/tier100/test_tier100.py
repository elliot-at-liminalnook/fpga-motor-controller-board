"""Checks for the tier-100 study. Run:
python3 -B -m unittest revc.force.affordable.team.tier100.test_tier100

Each test compares a model output with an independent hand calculation and
fails beyond a stated tolerance.
"""
from __future__ import annotations
import csv, json, math, unittest
from dataclasses import replace
from pathlib import Path
from ..econ import cost as C
from . import price as P

OUT = Path(__file__).resolve().parents[5] / "revc/out/affordable/team/tier100"
GF = 0.00980665


class Price(unittest.TestCase):
    def test_reproduces_econ(self):
        """My merged-table pricing reproduces econ's own rows within $0.01."""
        for a in ("micro_lean_enc", "micro_lean", "n20_lean"):
            for r in (C.FULL, replace(C.FULL, **P.DW)):
                self.assertAlmostEqual(P.price(a, r)["total"], C.design(a, r)["total"], delta=.01)

    def test_micro_lean_enc_hand_sum(self):
        """Hand sum, dead-weight station, batch 8, yield 0.9 (9 starts):
        parts per start 11.90+1.6427+1+1.5+6+1.5+1.5+1.5+1+1+4 = 32.5427 -> x9/8 = 36.611
        labor (60+6.2) min x 9/8 x $0.75 = 55.856; board 5.22 (econ); robot 235/24 = 9.792
        infra (20x3+60)/24 x 0.75 = 3.75; station (85.06 + 4 h x 45)/80 = 3.313. Sum 114.54."""
        parts = (11.90 + 1.6427 + 1 + 1.5 + 6 + 1.5 + 1.5 + 1.5 + 1 + 1 + 4) * 9 / 8
        labor = 66.2 * 9 / 8 * .75
        board = (12 * 1.3752 + 3 * 5.6308 + 36 + 36 + 3 * 2.22 + 3 * 4.4135) / 24
        total = parts + labor + board + 235 / 24 + 3.75 + (85.06 + 180) / 80
        self.assertAlmostEqual(total, 114.54, delta=.02)
        self.assertAlmostEqual(P.price("micro_lean_enc", replace(C.FULL, **P.DW))["total"], total,
                               delta=.02)

    def test_commodity_cell_saving(self):
        """Commodity cell saves (6.00 - 3.95) x 9/8 = $2.31 per accepted hinge at batch 8."""
        r = replace(C.FULL, **P.DW)
        d = P.price("micro_lean_enc", r)["total"] - P.price("micro_lean_enc_cc", r)["total"]
        self.assertAlmostEqual(d, (6.00 - 3.95) * 9 / 8, delta=.01)

    def test_minutes_for_100(self):
        """Ten minutes cost 10 x 9/8 x 45/60 = $8.4375; minutes_for inverts the total."""
        r = replace(C.FULL, **P.DW)
        m = P.minutes_for("micro_lean_enc", 100., r)
        self.assertAlmostEqual(P.price("micro_lean_enc", r, minutes=m)["total"], 100., delta=.01)
        self.assertAlmostEqual(60 - m, (114.54 - 100) / .84375, delta=.05)


class Physics(unittest.TestCase):
    def test_commodity_hysteresis(self):
        """TAL220F 1 kg: +-0.05 %FS hysteresis -> 0.0005 x 9.80665 N = 0.0049 N (+-1e-4)."""
        from .sim import COMMODITY_CELL
        self.assertAlmostEqual(COMMODITY_CELL["memory"], .0005 * 9.80665, delta=1e-4)
        # 2.5x the Phidgets-like cell the frozen candidates use (0.00195 N)
        self.assertAlmostEqual(COMMODITY_CELL["memory"] / .00195, 2.51, delta=.02)

    def test_encoder_step_and_band(self):
        """Encoder step at the contact x 2 kN/m against the One-gram tolerance 0.25 gf
        (2.45 mN): FIT0483 stock 16.2 um -> 32 mN (13x the tolerance), 12-bit motor-shaft
        encoder 0.055 um -> 0.11 mN. Friction band at 4.5 N: 2.819 + 0.667 x 4.5 = 5.82 N."""
        from ..final import drives as D
        from ... import jobs as J
        case = J.sample(J.POP["development"], 0)
        stock = D.make(case, "micro")
        enc = D.make(case, "micro", motor_counts=4096)
        step = lambda q: q.rig["resolution"] * q.world["radius"]
        self.assertAlmostEqual(step(stock) * 2000, .0323, delta=.001)
        self.assertGreater(step(stock) * 2000 / (.25 * GF), 10)
        self.assertAlmostEqual(step(enc) * 2000, 2 * math.pi / (4096 * 100) * .0036 * 2000, delta=1e-6)
        w = enc.world
        self.assertAlmostEqual(w["dry"] + w["per_load"] * 4.5, 5.82, delta=.02)
        # 10 N dither / worn band (x1.35) = 10 / 7.86 = 1.27 (motors' wear-tolerance rule)
        self.assertAlmostEqual(10 / (1.35 * 5.82), 1.27, delta=.01)


class Simulation(unittest.TestCase):
    """Recompute every retention in each report from its per-case rows by hand
    (reference-and-candidate successes / reference successes per family, mean over
    supported-or-not families as common.retention does). Tolerance 1e-9."""

    def test_reports_match_rows(self):
        reports = sorted(OUT.glob("*_report.json"))
        reports = [p for p in reports if not p.name.startswith("smoke")]
        if not reports:
            self.skipTest("no simulation output yet")
        for p in reports:
            rep = json.loads(p.read_text())
            rows = list(csv.DictReader((OUT / p.name.replace("_report.json", "_rows.csv")).open()))
            for r in rep["results"]:
                d, c = r["design"], r["condition"]
                fam = []
                for k, v in r["families"].items():
                    ref = {x["device"] for x in rows if x["design"] == "reference" and
                           x["condition"] == c and x["family"] == k and x["success"] == "1"}
                    alt = {x["device"] for x in rows if x["design"] == d and
                           x["condition"] == c and x["family"] == k and x["success"] == "1"}
                    self.assertEqual(len(ref), v["ref_successes"], (p.name, d, c, k))
                    self.assertEqual(len(alt), v["alt_successes"], (p.name, d, c, k))
                    if ref:
                        fam.append(len(ref & alt) / len(ref))
                        self.assertAlmostEqual(fam[-1], v["retained"], delta=1e-9)
                self.assertAlmostEqual(sum(fam) / len(fam), r["mean"], delta=1e-9, msg=(p.name, d, c))
                self.assertEqual(r["exceptions"], 0, (p.name, d, c))

    def test_no_final_or_spent_population(self):
        from .sim import FINAL_SEED, indices
        from ... import jobs as J
        self.assertNotIn(FINAL_SEED, J.POP.values())
        with self.assertRaises(SystemExit):
            indices("transfer", 100, 10)
        with self.assertRaises(SystemExit):
            indices("choice", 0, 10)


if __name__ == "__main__":
    unittest.main()
