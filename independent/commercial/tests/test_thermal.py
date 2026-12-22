"""Heat study: solver against hand calculations, losses against the maker's compiled code, and the headline pulses.
SPDX-License-Identifier: Apache-2.0"""
import json, math, pathlib, re, unittest
import numpy as np
from scipy.special import k0, k1
from independent.commercial.studies.thermal import conduct, drive, parts, run

HERE = pathlib.Path(__file__).resolve().parents[1]


def plate(w, h, layers=2, copper=True):
    """A plain rectangular board, w x h mm, 0.05 mm bitmap."""
    s = (round(h / .05), round(w / .05)); m = np.full((layers,) + s, copper)
    return dict(maps=m, outline=np.ones(s, bool), holes=np.zeros((0, 4)), meta=dict(fine_mm=.05))


def solve(b, ties, heat):
    """ties: (nodes, W/K each to zero); heat: (nodes, W each)."""
    g = b.nodes(1.)[0]
    for n, c in ties: b.link(n, g, c)
    G, C = b.matrix(); u = np.zeros(b.n)
    for n, q in heat: np.add.at(u, n, q)
    return conduct.splu(G[:g, :g].tocsc()).solve(u[:g]), G[:g, :g], C[:g]


class Hand(unittest.TestCase):
    def test_through_thickness(self):
        # 100 mm2, 1 W on top, 0.3 mm of 0.3 W/mK then 1000 W/m2K: 0.3e-3/(0.3e-4) + 1/(1000e-4) = 10 + 10 = 20 K
        b = conduct.Board(plate(10, 10), [.07, .07], [.3], 1.)
        t, _, _ = solve(b, [(b.id[1].ravel(), 1000 * b.area)], [(b.id[0].ravel(), .01)])
        self.assertAlmostEqual(t[b.id[0]].mean(), 20., delta=.02)

    def test_along_a_strip(self):
        # 1 W enters one end cell, leaves at the other: 19 mm of 0.07 mm x 5 mm copper = 19e-3/(390*3.5e-7) = 139.2 K; laminate shares 0.4%
        b = conduct.Board(plate(20, 5, 1), [.07], [], 1.)
        t, _, _ = solve(b, [(b.id[0][:, -1], 1e6)], [(b.id[0][:, 0], .2)])
        self.assertAlmostEqual(t[b.id[0][0, 0]], 139.2, delta=.2)

    def test_planted_gap_blocks_heat(self):
        # A 0.2 mm slot, far narrower than the 1 mm cell. Laminate alone crosses it: 0.2e-3/(0.8*0.15e-3*5e-3) = 333 K/W
        g = plate(20, 5, 2); g["maps"][0][:, 200:204] = False; g["maps"][1][:] = False
        b = conduct.Board(g, [.07, .07], [.3], 1., dict(k_z=1e-9))
        t, _, _ = solve(b, [(b.id[0][:, -1], 1e6)], [(b.id[0][:, 0], .2)])
        self.assertAlmostEqual(t[b.id[0][0, 0]], 333 + 19e-3 / (390 * 3.5e-7 + .8 * 7.5e-7), delta=6.)

    def test_spreading_from_a_round_source(self):
        # Thin sheet cooled by h both sides, Bessel solution with m = sqrt(2h/kt): a = 3 mm, 1 W, h = 50, k t = 390*0.14e-3
        h, kt, a = 50., 390 * .14e-3, 3e-3; m = math.sqrt(2 * h / kt)
        exact = k0(m * a) / (2 * math.pi * kt * m * a * k1(m * a))
        b = conduct.Board(plate(160, 160, 1), [.14], [], 1.)
        y, x = np.mgrid[:160, :160] + .5; r = np.hypot(x - 80, y - 80); src = b.id[0][r <= 3.]
        t, _, _ = solve(b, [(b.id[0].ravel(), 2 * h * b.area)], [(src, 1. / len(src))])
        edge = b.id[0][abs(r - 3.) < .5]; self.assertAlmostEqual(t[edge].mean() / exact, 1., delta=.05)

    def test_via_joins_only_its_layers(self):
        g = plate(5, 5, 3); g["holes"] = np.array([[2.5, 2.5, .254, 0b101]])
        b = conduct.Board(g, [.07] * 3, [.2, .2], 5., dict(k_z=1e-9)); top, mid, bot = b.id[:, 0, 0]
        t, _, _ = solve(b, [([bot], 1e6), ([mid], 1e-6)], [([top], 1.)])
        wall = math.pi * .229 * .025e-6; self.assertAlmostEqual(t[top], .54e-3 / (390 * wall), delta=.2)

    def test_figure_13(self):
        for (t, v), got in zip(parts.FIG13, parts.fit_ladder()[4]): self.assertAlmostEqual(got / v, 1., delta=.06)


class X1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full = parts.build(cell=1., h_front=96.3); cls.fan = drive.Case("fan", model=cls.full.reduce())
        cls.res = json.loads((HERE / "studies/thermal/results.json").read_text())

    def test_parameters_are_the_vendors(self):
        cc = (HERE / "vendor/moteus/fw/moteus_hw.cc").read_text(); cc = cc[cc.index("FDMT80080DC, a Dual Cool"):cc.index("// moteus-r5\n", cc.index("FDMT80080DC, a Dual Cool"))]
        mine = (HERE / "studies/thermal/firmware.cpp").read_text(); num = lambda s: [float(v) for v in re.findall(r"[-\d.]+(?:e-?\d+)?(?=f|\b)", s.replace("f", ""))]
        found = re.findall(r"fet_thermal\.(\w+)\s*=\s*([^;]+);", cc); self.assertEqual(len(found), 28)
        for k, v in found:
            m = re.search(r"p\.%s\s*=\s*([^;]+);" % k, mine); self.assertIsNotNone(m, k); self.assertEqual(num(v), num(m.group(1)), k)

    def test_loss_copy_matches_compiled_vendor_code(self):
        for th in (0., .7, 2.9):
            for rot in (False, True):
                out = np.zeros(12); drive.lib().estimate(drive.ptr(self.fan.op(37.8, 15000, th, rot)), 45., 70., drive.ptr(out))
                w, s = drive.losses(37.8, 15000, 45., th, out[6:], rotating=rot, diode=.7e-6); w = w.copy(); w[1::2] += s
                np.testing.assert_allclose(w, out[:6], rtol=2e-4)

    def test_covered_face_matches_the_makers_plate(self):
        # First version left the covered face cooling itself: 5.5 K/W where the maker measured 8.6 (mpat.html:3135), and flattered every plate.
        t = dict(g=.30, plate_G=.05, plate_C=10.); R = lambda h: parts.r_lab(parts.build(cell=1., h_front=h, h_back=21.65, top=t))
        self.assertAlmostEqual(R(.01), 8.6, delta=.3); self.assertLess(R(21.65), 6.)

    def test_junctions_against_the_makers_network(self):
        from independent.commercial.studies.thermal import blind
        y = drive.Case("still", cell=1., h_front=21.55).dc; m = blind.network("x1")
        ratio = [(y[i, i] - y[6, i]) / (m[i, i] - m[6, i]) for i in range(6)]
        self.assertLess(max(ratio), 1.35); self.assertGreater(min(ratio), .7); self.assertAlmostEqual(ratio[5], 1., delta=.1)   # 5 is the far, hottest one

    def test_heat_balance_and_reduction(self):
        y = self.full.solve().solve(self.full.B[:, :10])
        amb = np.asarray(self.full.G.sum(axis=0)).ravel()                 # what each node loses to air
        np.testing.assert_allclose(amb @ y, 1., rtol=1e-8)
        # Same 0.2 s step by brute force on every cell, 200 backward-Euler steps
        dt = 1e-3; lu = self.full.solve(1 / dt); x = np.zeros(len(self.full.C)); u = self.full.B[:, 0]
        for _ in range(200): x = lu.solve(self.full.C / dt * x + u)
        self.assertAlmostEqual((self.full.L @ x)[0], self.fan.m.rise(.2)[0, 0], delta=.01)

    def test_compiled_pulse_matches_python(self):
        # Constant 30 A: the compiled loop must stay on the independently solved steady state.
        s = self.fan.steady(37.8, 15000, 30, 1.); tr = self.fan.pulse(37.8, 15000, 30, 30, .3, 1.)
        self.assertAlmostEqual(tr[-1, 2], s["T"].max(), delta=.05); self.assertAlmostEqual(tr[-1, 4], s["therm"], delta=.05)

    def test_reproduces_the_project_number_with_its_assumption(self):
        # docs/rev-c/JUNCTION.md 53.5 A at 33.6 V; docs/rev-e/REDUCTION.md 48.98 A at 37.8 V (both at b4a9646)
        for V, a in ((33.6, 53.5), (37.8, 48.98)):
            got = min(drive.average_board(V, 15000, 30, 60, .2, t)[-1, 1] for t in np.arange(36) * np.pi / 18); self.assertAlmostEqual(got, a, delta=.8)

    def test_headline_on_a_coarser_grid(self):
        P = min(self.fan.pulse(37.8, 15000, 30, 60, .2, t)[-1, 1] for t in np.arange(36) * np.pi / 18)
        row = [q for q in self.res["fan_pulse"] if q["plant"] == "nominal" and q["V"] == 37.8][0]
        self.assertAlmostEqual(P, row["ms200"]["least_A"], delta=1.5)
        hold = max(self.fan.steady(37.8, 15000, 30, t)["T"].max() for t in np.arange(36) * np.pi / 18)
        row = [q for q in self.res["fan_hold"] if q["plant"] == "nominal" and q["V"] == 37.8][0]; self.assertAlmostEqual(hold, row["hot_C"], delta=5.)


class Corrections(unittest.TestCase):
    """Each of these is a mistake an outside reviewer found in the first version of the report, kept as a known answer."""
    @classmethod
    def setUpClass(cls):
        z = np.load(HERE / "studies/thermal/fan_model.npz"); cls.fan = drive.Case("fan", model=conduct.Small(z["A"], z["B"], z["L"]))
        cls.res = json.loads((HERE / "studies/thermal/results.json").read_text())
        cls.doc = (HERE.parents[1] / "docs/independent-commercial/topics/THERMAL.md").read_text()
        cls.angles = np.arange(36) * np.pi / 18

    def least(self, c, V, seconds=.2, hz=15000): return min(c.pulse(V, hz, 30, 60, seconds, t)[-1, 1] for t in self.angles)

    def test_saved_half_mm_model_is_the_board(self):
        self.assertAlmostEqual(self.fan.dc[6] @ np.r_[np.full(6, .7 / 6), 0, 0, 0, .3, 0], 2.1, delta=.02)
        one = parts.build(cell=1., h_front=96.3).solve(); m = parts.build(cell=1., h_front=96.3); y = m.L @ one.solve(m.B)
        np.testing.assert_allclose(np.diag(self.fan.dc[:6, :6]), np.diag(y[:6, :6]), rtol=.13)

    def test_pessimistic_heat_reaches_the_makers_table(self):
        # 1.35 times the heat was said to cover the maker's 2025 table. It fell short in five of twelve rows.
        still = drive.Case("still", cell=1., h_front=21.55); short = {1.35: 0, run.HARSH["scale"]: 0}
        for c, R, amps in ((still, 8.1, (10, 25)), (self.fan, 2.1, (30, 60))):
            for V in (24, 36, 48):
                for a in amps:
                    for s in short: short[s] += c.like(scale=s, extra_jc=1.2).steady(V, 15000, a, 0, True)["therm"] - 40 < R * drive.table_W(V, a) - .15
        self.assertGreaterEqual(short[1.35], 4); self.assertEqual(short[run.HARSH["scale"]], 0)

    def test_pessimistic_pulse_is_cut_at_37V8(self):
        # The first report said "full in both cases": true only on 1 mm cells with 1.35 times the heat.
        coarse = drive.Case("fan", cell=1., h_front=96.3)
        self.assertAlmostEqual(self.least(coarse.like(scale=1.35, extra_jc=1.2), 37.8), 60., delta=.05)
        self.assertAlmostEqual(self.least(self.fan.like(**run.HARSH), 37.8), 55., delta=.5)
        self.assertAlmostEqual(self.least(self.fan.like(**run.HARSH), 33.6), 60., delta=.05)
        self.assertAlmostEqual(self.least(self.fan, 42.), 60., delta=.05)

    def test_project_cut_needs_both_inputs_at_33V6(self):
        # The first report blamed the average thermistor alone. The project also uses the maker's older, higher heat table.
        warm = [self.fan.steady(33.6, 15000, a, 0., True)["therm"] for a in (30, 60)]
        avg = lambda T: min(drive.average_board(33.6, 15000, 30, 60, .2, t, therm=T)[-1, 1] for t in self.angles)
        self.assertAlmostEqual(avg(None), 53., delta=.3); self.assertAlmostEqual(avg(warm), 60., delta=.05)
        row = [q for q in self.res["cause_of_the_cut"] if q["V"] == 33.6][0]
        self.assertAlmostEqual(self.least(self.fan.like(scale=row["table_heat_over_formula"]), 33.6), 60., delta=.05)

    def test_two_second_row_that_was_left_out(self):
        # The custom stage gets through 60 A for 2 s where the x1's protection cuts. Forced to 60 A the two are within 5 C.
        q = [q for q in self.res["custom_stage_on_x1_copper_33V6"] if q["plant"] == "nominal"][0]
        F = [self.fan.pulse(33.6, 15000, 30, 60, 2., t, fault=1e4, board_fault=1e4) for t in self.angles]
        self.assertAlmostEqual(max(f[-1, 2] for f in F), q["x1_forced_60A_2s_C"], delta=.2)
        self.assertAlmostEqual(self.least(self.fan, 33.6, 2.), q["x1_own_2s_A"], delta=.1); self.assertLess(q["x1_own_2s_A"], 59.)
        self.assertLess(q["custom_60A_2s_C"], 150.); self.assertLess(q["x1_forced_60A_2s_C"] - q["custom_60A_2s_C"], 5.)

    def test_revision_b_row_says_the_x1_trims(self):
        for q in self.res["revb_cooling"]["x1"]: self.assertLess(q["x1_own_limit_A"], 30.)

    def test_idle_heat_split_is_the_grid_mean(self):
        self.assertAlmostEqual(parts.idle_share().mean(), .7, delta=.02)

    def test_the_document_quotes_these_results(self):
        n = lambda v: "full" if v > 59.95 else str(round(v)); R = self.res; two = lambda a, b: a if a == b == "full" else f"{a} / {b}"
        for V in (24, 33.6, 37.8, 42, 48):
            h = [[q for q in R["fan_hold"] if q["plant"] == k and q["V"] == V][0] for k in ("nominal", "harsh")]
            p = [[q for q in R["fan_pulse"] if q["plant"] == k and q["V"] == V][0] for k in ("nominal", "harsh")]
            row = f"| {V} V | {round(h[0]['hot_C'])} / {round(h[1]['hot_C'])} °C | " + " | ".join(two(*[n(q[s]["least_A"]) for q in p]) for s in ("ms200", "s2")) + " |"
            self.assertIn(row, self.doc)


if __name__ == "__main__": unittest.main()
