"""Hand calculation vs simulation checks for the motors investigation.

Run: python3 -B -m unittest revc.force.affordable.team.motors.test_motors
(~20 s; light job). Tolerances are stated per test.
"""
import unittest
import numpy as np
from ...approach import result
from .. import common as c
from . import hand as H, drives as D, sweep as S

IDX = (2, 4, 5, 7, 11, 12)


def cases():
    return [c.devices("development", 1, i)[0] for i in IDX]


class Calculations(unittest.TestCase):
    def test_contact_referred_screen(self):
        # drives.summary() must equal the hand formulas to 1e-6 relative.
        rows = {r["drive"]: r for r in D.summary()}
        for name, (d, gap, usd, src) in D.catalogue().items():
            r = rows[name]
            self.assertAlmostEqual(r["reflected_kg"], H.reflected_mass(d.J, d.radius, d.ratio),
                                   delta=1e-4 + 1e-6 * r["reflected_kg"])
            self.assertAlmostEqual(r["newton_per_A"], H.newton_per_amp(d.kt, d.radius, d.ratio),
                                   delta=.01)

    def test_sensorless_band(self):
        # Even the GM2804 direct drive cannot hold +/-0.05 N on current alone:
        # band at 1 N = 0.0792 + 0.0417 = 0.121 N (calculation).
        self.assertAlmostEqual(H.friction_band(.0792, .0417, 1.), .1209, places=4)
        self.assertFalse(H.sensorless_hold_feasible(.0792, .0417))


class AgainstSimulation(unittest.TestCase):
    def test_capacity_trip(self):
        # Hand: GM2804 trips at 1.2 x 0.9 A = 1.08 A -> 12.22 N. Friction x16
        # needs 8.77 N (margin +3.4 N, no trip); x32 needs 13.04 N (margin
        # -0.8 N, trip). Simulation must agree on trip/no-trip for both.
        nA = .043 / .0038
        for scale, expect_trip in ((16., False), (32., True)):
            m = H.capacity_margin(nA, 1.08, 4.5, .0792 * scale, .0417 * scale)
            self.assertEqual(m < 0, expect_trip)
            w = dict(dry=.0792 * scale, per_load=.0417 * scale)
            trips = [result(S.make(k, world=w), 3)["trip"] for k in cases()[:3]]
            self.assertEqual(all(trips), expect_trip, (scale, trips))
            self.assertEqual(any(trips), expect_trip, (scale, trips))

    def test_self_locking(self):
        # Hand: back-driving stops at p >= 1. Tolerance: the simulated loss of
        # One-gram (all six fail, median ripple > 10 gf) must occur between
        # 0.5 p* and p*, and at 0.5 p* at least half must still pass. Gap: the
        # sim fails already at p = 0.9 because the remaining back-drive margin
        # (1 - p) * 4.5 N = 0.45 N is below the limit-cycle amplitude.
        p = H.self_locking_per_load()
        lo = [result(S.make(k, world=dict(per_load=.5 * p)), 3) for k in cases()]
        hi = [result(S.make(k, world=dict(per_load=p)), 3) for k in cases()]
        self.assertGreaterEqual(sum(d["success"] for d in lo), 3)
        self.assertEqual(sum(d["success"] for d in hi), 0)
        self.assertGreater(np.median([d["ripple_gf"] for d in hi]), 10.)

    def test_encoder_quantum(self):
        # Hand: 3.8 mm radius, 16384 counts -> 1.46 um; 1024 -> 23.3 um at the
        # contact. Sim: 1024 counts fails all six, 16384 passes at least four.
        self.assertAlmostEqual(H.count_at_contact(.0038, 16384) * 1e6, 1.457, places=3)
        self.assertAlmostEqual(H.count_at_contact(.0038, 1024) * 1e6, 23.32, places=2)
        fine = [result(S.make(k), 3)["success"] for k in cases()]
        coarse = [result(S.make(k, rig=dict(resolution=2 * np.pi / 1024)), 3)["success"]
                  for k in cases()]
        self.assertGreaterEqual(sum(fine), 4)
        self.assertEqual(sum(coarse), 0)
        # A 12-bit encoder on a 100:1 motor shaft at 3.6 mm: 0.055 um/count.
        self.assertAlmostEqual(H.count_motor_side(.0036, 100., 4096) * 1e6, .0552, places=3)

    def test_cogging_wells(self):
        # Hand: cogging stiffness A*84/mpr vs controller spring 16000 N/m.
        # GM2804 direct (mpr 3.8 mm): A = 0.5 N -> 11 kN/m (0.69 k*), A = 2 N ->
        # 44 kN/m (2.8 k*). Tolerance: pass >= 5/6 below 0.7 k*, <= 2/6 above
        # 2.5 k*. Gap: between 0.7 and 2.5 k* the outcome is device dependent
        # (A = 1 N, 1.4 k*: 4/6).
        k_star = 16000.
        for A, below in ((.5, True), (2., False)):
            ks = H.cogging_stiffness(A, 84., .0038)
            self.assertTrue(ks < .7 * k_star if below else ks > 2.5 * k_star)
            n = sum(result(S.make(k, rig=dict(harmonic=A)), 3)["success"] for k in cases())
            if below:
                self.assertGreaterEqual(n, 5)
            else:
                self.assertLessEqual(n, 2)
        # GM2804 + 5:1 capstan: cogging 0.947 N at mpr 0.76 mm -> 105 kN/m.
        d = D.catalogue()["gm28_cap5"][0]
        self.assertAlmostEqual(H.cogging_stiffness(.00072 / d.mpr, 84., d.mpr), 104709., delta=50.)


if __name__ == "__main__":
    unittest.main()
