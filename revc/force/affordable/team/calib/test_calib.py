"""Hand calculations versus simulation for the calibration study.

Run: revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.calib.test_calib
Each test states the hand calculation and the tolerance.
"""
from __future__ import annotations
import ast, unittest
from pathlib import Path
import numpy as np
from .. import common as c
from . import truth as T, station as S, identify as I, cost as K

GF = 0.00980665
HERE = Path(__file__).parent


class Isolation(unittest.TestCase):
    def test_identifier_never_imports_truth(self):
        """identify.py may only see records; it must not import truth/common/lab."""
        tree = ast.parse((HERE / "identify.py").read_text())
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                names |= {a.name for a in n.names} | {n.module or ""}
            elif isinstance(n, ast.Import):
                names |= {a.name for a in n.names}
        self.assertTrue(names <= {"__future__", "annotations", "numpy"}, names)


class SensorTolerance(unittest.TestCase):
    """Controller regulates its estimate: est = (raw - tare)*scale = F + bias -> F = target - bias."""

    def test_zero_error_shifts_touch_force(self):
        # Hand: Touch final-window bias = -e/GF gf. Tolerance 0.15 gf (noise, settling).
        a = c.devices("development", 2)
        # Gap found: at e=8 mN (0.82 gf) the finger made no contact at all
        # (tail bias -1.0 gf, not -0.82): the bias exceeds the 6 mN contact
        # threshold (law wall_start) before touching, so the shift model holds
        # only below it. 8 mN is checked for failure only.
        for e in (.002, .004, .008):
            for d in a:
                r = c.family(T.plant(d, {"bias": e}), 1)
                if e < .006:
                    self.assertAlmostEqual(r["tail_bias_gf"], -e / GF, delta=.15)
                # Hand: success needs |e| < 0.5 gf = 4.90 mN minus noise.
                self.assertEqual(r["success"], int(e < .5 * GF))

    def test_gain_error_shifts_squeeze_plateau(self):
        # Hand: beta=1.03 -> actual = 4/1.03 = 3.883 N -> plateau error 0.117 N > 0.08 limit.
        for d in c.devices("development", 2):
            r = c.family(T.plant(d, {"beta": 1.03}), 5)
            self.assertAlmostEqual(r["grip_worst_N"], 4 - 4 / 1.03, delta=.03)
            self.assertEqual(r["success"], 0)


class Identification(unittest.TestCase):
    def test_step_gain_error_explained_by_nonlinearity(self):
        """Two-point fit (idle zero, one 1 s level) on a quadratic bridge.

        Hand: slope = beta + nl*F/R^2 -> load_scale*beta - 1 = -nl*F/(R^2*beta).
        Tolerance 0.05 % absolute between predicted and simulated error.
        """
        for d in c.devices("development", 4):
            tr = T.draw(d); q = T.plant(d, tr)
            idle = I.tare(S.idle(q, rng=np.random.default_rng(1)))
            st = S.stop_steps(q, levels=(.3,), rng=np.random.default_rng(2))
            g = I.sensor_steps(st, idle["tare"])
            sim = g["load_scale"] * tr["beta"] - 1
            F = st["ref_N"][0]
            hand = -tr["nonlin"] * F / (I.RANGE_N ** 2 * tr["beta"])
            self.assertAlmostEqual(sim, hand, delta=5e-4)
            self.assertLess(abs(sim), .005)   # requirement-derived bound: 1 % / 2

    def test_runtime_tare_noise(self):
        """Hand: per-ms sample sd ~0.95 mN, 80 samples -> SEM 0.106 mN.

        The bridge noise is coloured (three-tap correlation), so allow 3x:
        rms error over 8 devices must be below 0.32 mN.
        """
        e = []
        for d in c.devices("development", 8):
            tr = T.draw(d); q = T.plant(d, tr)
            e.append(I.tare(S.idle(q, rng=np.random.default_rng(d.index)))["tare"] - tr["bias"])
        self.assertLess(np.sqrt(np.mean(np.square(e))), 3 * .95e-3 / np.sqrt(80))

    def test_free_motion_mass(self):
        """Hand: reflected mass J/r^2 + load mass = 3e-6/0.0038^2 + load_mass. Tolerance 10 %."""
        d = c.devices("development", 1)[0]
        q = T.nominal(d)
        fr = I.free(S.free_steps(q), 0.043 / 0.0038)
        hand = 3e-6 / .0038 ** 2 + d.world["load_mass"]
        self.assertAlmostEqual(fr["mass"] / hand, 1., delta=.10)
        self.assertAlmostEqual(fr["guide"] / 50., 1., delta=.25)

    def test_force_constant(self):
        """Hand: kt/mpr/adc_gain = 0.043/0.0038 = 11.32 N/A on a nameplate unit. Tolerance 8 %."""
        d = c.devices("development", 1)[0]
        q = T.nominal(d)
        m = I.motor(S.stop_ramp(q, ramp_s=1.0), guide=50.)
        self.assertAlmostEqual(m["newton_A"] / (0.043 / 0.0038 / d.world["adc_gain"]), 1., delta=.08)


class Cost(unittest.TestCase):
    def test_balance_station_1000(self):
        # Hand: (1020+995+500+12*45+150)/1000 + (3.2+120)*1.05/3600*45 = 3.205 + 1.617 = 4.822
        r = K.per_unit(K.STATIONS["balance"], 1000)
        self.assertAlmostEqual(r["total_per_unit"], 4.822, delta=.01)


if __name__ == "__main__":
    unittest.main()
