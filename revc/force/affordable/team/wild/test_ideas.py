"""Hand checks of the kill calculations. python3 -B -m unittest revc.force.affordable.team.wild.test_ideas"""
import math, unittest
from . import ideas as I


class Ideas(unittest.TestCase):
    def test_wrist(self):
        # 0.5 gf / 0.374 kg = 0.0049033 / 0.374 = 0.01311 m/s^2 (hand calculation)
        self.assertAlmostEqual(I.wrist_sensor()["accel_for_tol_m_s2"], 0.01311, places=4)

    def test_camera(self):
        d = I.camera()
        self.assertAlmostEqual(d["frame_ms"], 16.667, places=2)
        self.assertEqual(d["meets_15ms"], 0)       # 26.7 ms > 15 ms
        # 0.0098 N / (20 N/m * 0.035 s) = 14.0 mm/s
        self.assertAlmostEqual(d["touch_speed_limit_mm_s"], 14.01, delta=0.05)

    def test_sensorless(self):
        # device 0: 2.0139 mm object travel vs 1.6667 mm spring travel at 1 N -> +121 %
        self.assertAlmostEqual(I.sensorless_spring()["force_error_pct"], 120.8, delta=0.2)

    def test_lift(self):
        # 0.36*9.80665/(2*0.5) = 3.530 N
        self.assertAlmostEqual(I.lift_friction()["need_N"], 3.530, places=3)

    def test_differential(self):
        # 0.0015 * 9 N * 2.25/5 = 0.006075 N
        self.assertAlmostEqual(I.differential(4.5)["imbalance_N"], 0.006075, places=6)
        # saving = (11.9+2.03+60-8)/2 - 4 = 28.965
        self.assertAlmostEqual(I.differential_cost()["saving"], 28.965, places=3)

    def test_trim_heat(self):
        # 0.5 N / 0.475 N/A = 1.0526 A; P = 1.0526^2 * 4.12 = 4.565 W
        d = I.trim_heat(0.5)
        self.assertAlmostEqual(d["current_A"], 1.0526, places=3)
        self.assertAlmostEqual(d["power_W"], 4.565, places=2)
        # copper: 3.2 m * pi * (63.5 um)^2 * 8960 = 0.363 g
        self.assertAlmostEqual(d["copper_g"], 0.363, places=2)

    def test_dual_range(self):
        # 0.002 N / 0.01 = 0.2 N low-stage range; single stage 0.002/5 = 0.04 %
        d = I.dual_range(0.01)
        self.assertAlmostEqual(d["max_low_range_N"], 0.2, places=9)
        self.assertAlmostEqual(d["single_stage_h_needed"], 0.0004, places=9)

    def test_track_delay(self):
        # 2 sin(pi*5*0.035) * 0.1 / sqrt 2
        self.assertAlmostEqual(I.track_delay_error(0.035), 2 * math.sin(math.pi * .175) * .1 / math.sqrt(2), places=9)


if __name__ == "__main__":
    unittest.main()
