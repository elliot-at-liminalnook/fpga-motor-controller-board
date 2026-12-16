"""Hand calculations that the cost model must reproduce.

Run: python3 -B -m unittest revc.force.affordable.team.econ.test_cost
Tolerance: $0.05 per hinge unless stated (rounding of hand arithmetic).
"""
import unittest
from dataclasses import replace

from . import cost

TOL = 0.05


class Reference(unittest.TestCase):
    def test_reproduces_805(self):
        # COST.md: $363.27 parts + $202.50 labor (270 min) + $194.25 drive + $45 position
        r = cost.reference(cost.ORIGINAL)
        self.assertAlmostEqual(r["total"], 805.02, delta=0.01)
        self.assertAlmostEqual(r["parts_local"], 363.27, delta=0.01)
        self.assertAlmostEqual(r["labor_local"], 202.50, delta=0.01)

    def test_matches_frozen_shop_model(self):
        from revc.force import shop
        self.assertAlmostEqual(cost.reference(cost.ORIGINAL)["total"],
                               shop.bill("lift")["allocated_USD"], delta=0.005)

    def test_station_spread_over_eight(self):
        # COST.md: $3,470 shared fixture over 8 builds adds $434 each
        r = cost.reference(replace(cost.ORIGINAL, station_units=8, host=True))
        self.assertAlmostEqual(r["station"], 3470 / 8, delta=0.01)

    def test_full_boundary(self):
        # 9 starts for 8 accepted. Parts: hand sum over shop.csv with 9 starts is
        # whole packs; check only labor and the fixed additions by hand.
        r = cost.reference(cost.FULL)
        self.assertEqual(r["starts"], 9)
        self.assertAlmostEqual(r["labor_local"], 270 * 9 / 8 * 0.75, delta=TOL)
        self.assertAlmostEqual(r["station"], 3470 / 80, delta=TOL)
        self.assertAlmostEqual(r["robot_share"], 80 / 24, delta=TOL)


class Candidates(unittest.TestCase):
    def test_servo_current_original(self):
        # ST3215 21.99 + bracket 1 + print 1.5 + pad 1 + fasteners 1 + harness 3
        local = 21.99 + 1 + 1.5 + 1 + 1 + 3
        labor = 20 * 0.75
        board = 15 / 24                    # one bus adapter per 24
        robot = (35 + 60) / 24             # supply and cutoff, no host
        infra = (20 * 1 + 60) / 24 * 0.75  # one board bring-up plus robot integration
        hand = local + labor + board + robot + infra
        self.assertAlmostEqual(cost.design("servo_cur", cost.ORIGINAL)["total"], hand, delta=TOL)

    def test_n20_hall_full(self):
        # bearings 2 x 3.50 (mech 16:49: keep output ball bearings); magnets are a 10-pack
        per_start = 6.99 + 1.5 + 1 + 1 + 1 + 3 + 3.386 + 1.5 + 7
        local = (9 * per_start + 1.68) / 8
        labor = 55 * 9 / 8 * 0.75
        board = (12 * 1.3752 + 3 * 5.6308 + 3 * 12 + 24 * 1.5 + 3 * 2.22) / 24
        robot = (60 + 35 + 60 + 80) / 24
        infra = (20 * 3 + 60) / 24 * 0.75
        station = (995 + 300 + 6 * 45) / 80
        hand = local + labor + board + robot + infra + station
        self.assertAlmostEqual(hand, 114.06, delta=TOL)
        self.assertAlmostEqual(cost.design("n20_hall", cost.FULL)["total"], hand, delta=TOL)

    def test_cheap_bench_full(self):
        # Reference hinge+press kits with GM2804 replacing GL30 and a TMC6300 board.
        per_start = (38.99 + 22 + 7 + 2 * 3.5 + 21 + 19 + 12 + 9 + 25 + 15.78
                     + 5.56 + 17 + 4.86 + 12)
        local = 9 * per_start / 8
        labor = 131 * 9 / 8 * 0.75
        board = (24 * 4.7883 + 6 * 5.6308 + 3 * 12 + 24 * 1.5 + 3 * 2.22) / 24
        robot = 235 / 24
        infra = (20 * 3 + 60) / 24 * 0.75
        station = 3470 / 80
        hand = local + labor + board + robot + infra + station
        self.assertAlmostEqual(cost.design("cheap_bench", cost.FULL)["total"], hand, delta=TOL)

    def test_n20_cell_enc_gain_station(self):
        per_start = 6.99 + 1.5 + 1 + 0.5 + 1 + 1 + 2 * 3 + 6 + 1.569 + 1 + 1.5 + 7
        local = 9 * per_start / 8
        labor = (70 + 5) * 9 / 8 * 0.75
        board = (12 * 1.3752 + 3 * 4.4135 + 3 * 5.6308 + 36 + 36 + 3 * 2.22) / 24
        station = (820 + 150 + 3 * 45) / 80
        hand = local + labor + board + 235 / 24 + 3.75 + station
        r = replace(cost.FULL, station="gain", calib_min=5.0)
        self.assertAlmostEqual(cost.design("n20_cell_enc", r)["total"], hand, delta=TOL)
        self.assertAlmostEqual(hand, 135.30, delta=TOL)

    def test_gimbal_lean_full(self):
        # flexure pivot $1.5 replaces two $3.50 bearings (mech 17:05)
        per_start = 21.99 + 1.6427 + 1 + 1.5 + 1.5 + 1 + 0.5 + 1.5 + 1 + 1 + 4 + 6 + 1.5  # + series spring
        local = 9 * per_start / 8
        labor = 80 * 9 / 8 * 0.75
        board = (24 * 4.7883 + 3 * 4.4135 + 6 * 5.6308 + 36 + 36 + 3 * 2.22) / 24
        hand = local + labor + board + 235 / 24 + 3.75 + (1295 + 270) / 80
        self.assertAlmostEqual(cost.design("gimbal_lean", cost.FULL)["total"], hand, delta=TOL)
        self.assertAlmostEqual(hand, 160.28, delta=TOL)

    def test_n20_capstan_hall2_full(self):
        # Pololu 3071 at the 5+ break (9 starts); 18 MLX90393 at the 10+ break; one 10-pack of magnets.
        per_start = (25.25 + 1.6427 + 1 + 1.5 + 1.5 + 1 + 0.5 + 1.5 + 1 + 1 + 4
                     + 2 * 2.0163 + 1.5 + 1.5)   # pivot 1.5, spring 1.5, guide 1.5
        local = (9 * per_start + 1.68) / 8
        labor = 80 * 9 / 8 * 0.75
        board = (12 * 1.3752 + 3 * 5.6308 + 36 + 36 + 3 * 2.22) / 24
        hand = local + labor + board + 235 / 24 + 3.75 + (1295 + 270) / 80
        d = cost.design("n20_capstan_hall2", cost.FULL)
        self.assertAlmostEqual(d["parts_local"], local, delta=TOL)
        self.assertAlmostEqual(d["total"], hand, delta=TOL)
        self.assertAlmostEqual(hand, 158.27, delta=TOL)

    def test_deadweight_station(self):
        # Calib's DIY station: $85.06 capital + 4 h, 6.2 operator minutes instead of 10.
        r = cost.SCENARIOS["full_deadweight_station"]
        base = cost.design("n20_capstan_hall2", cost.FULL)["total"]
        hand = base - (1295 + 270) / 80 + (85.06 + 180) / 80 - (10 - 6.2) * 9 / 8 * 0.75
        self.assertAlmostEqual(cost.design("n20_capstan_hall2", r)["total"], hand, delta=TOL)
        self.assertAlmostEqual(hand, 138.82, delta=TOL)

    def test_micro_lean_full(self):
        # FIT0483 11.90 + Phidgets 6 (9 < 10 break) + spring, pivot, print 1.5 each
        # + pad 1 + fasteners 1 + combined harness 4; 65 minutes.
        local = 9 * (11.9 + 6 + 1.5 + 1.5 + 1.5 + 1 + 1 + 4) / 8
        labor = 65 * 9 / 8 * 0.75
        board = (12 * 1.3752 + 3 * 5.6308 + 3 * 4.4135 + 36 + 36 + 3 * 2.22) / 24
        hand = local + labor + board + 235 / 24 + 3.75 + (1295 + 270) / 80
        self.assertAlmostEqual(cost.design("micro_lean", cost.FULL)["total"], hand, delta=TOL)
        self.assertAlmostEqual(hand, 125.12, delta=TOL)

    def test_free_labor_floor_exceeds_25(self):
        # Even at zero labor every built design is above the $25 tier on the full boundary.
        free = replace(cost.FULL, hour=0.0)
        for a in cost.archs():
            self.assertGreater(cost.design(a, free)["total"], 25.0, a)

    def test_monotone(self):
        for a in cost.archs():
            base = cost.design(a, cost.FULL)["total"]
            self.assertGreater(cost.design(a, replace(cost.FULL, labor=2.0))["total"], base)
            self.assertGreater(cost.design(a, replace(cost.FULL, yield_fraction=0.7))["total"], base)
            self.assertLessEqual(cost.design(a, replace(cost.FULL, robot=48))["total"], base + 1e-9)

    def test_prices_have_provenance(self):
        for k, p in cost.prices().items():
            self.assertTrue(p["observed"], k)
            if p["kind"] != "allowance":
                self.assertTrue(p["url"], k)


class Uncertainty(unittest.TestCase):
    def test_reproducible_and_bracketed(self):
        a = cost.uncertainty("n20_cell_direct", n=300)
        self.assertEqual(a, cost.uncertainty("n20_cell_direct", n=300))
        probs = [a[f"P_le_{t}"] for t in cost.TIERS]
        self.assertEqual(probs, sorted(probs))
        # Median lies between the optimistic and pessimistic deterministic cases.
        lo = cost.design("n20_cell_direct", cost.OPTIMISTIC)["total"]
        hi = cost.design("n20_cell_direct", cost.PESSIMISTIC)["total"]
        self.assertTrue(lo < a["p50"] < hi, (lo, a["p50"], hi))


class Quote(unittest.TestCase):
    def test_quote_matches_csv_design(self):
        hinge = {"n20_hall": 1, "print_part": 1, "capstan_printed": 1, "pad": 1,
                 "fasteners": 1, "harness": 1, "tmag5273": 1, "magnet_d21b": 1, "sensor_pcb": 1,
                 "bearing_mr126": 2}
        board = {"drv8833": 4, "stm32g431": 1, "board_fab": 1, "board_passives": 8, "mspm0": 1}
        q = cost.quote(hinge, board, minutes=45, calib=10)
        self.assertAlmostEqual(q["total"], cost.design("n20_hall")["total"], delta=1e-9)


class DIY(unittest.TestCase):
    def test_n20_hall_pair(self):
        # 3 starts (2 + 1 rejected), single-unit prices, 1 board (8 channels) with 5-board minimum.
        hinge = 3 * (6.99 + 1.5 + 1 + 1 + 1 + 3 + 3.386 + 1.5 + 7) + 1.68
        board = 4 * 1.5911 + 5.6308 + 5 * 12 + 8 * 1.5 + 2.22
        robot = 60 + 35 + 60
        d = cost.diy("n20_hall", 2)
        self.assertAlmostEqual(d["parts"], hinge + board + robot, delta=TOL)


if __name__ == "__main__":
    unittest.main()
