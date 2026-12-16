"""Regression tests for attack2 (simulation + calculation; no physical measurement).

Run: PYTHONPATH=. revc/force/affordable/team/run python3 -B -m unittest \
         revc.force.affordable.team.attack2.test_attack2
Each test states its tolerance. Failure cases use TRANSFER devices >= 160 with a
known answer recorded from the attack runs (revc/out/affordable/team/attack2/).
"""
from __future__ import annotations
import unittest
import numpy as np
from ... import jobs as J
from ..final import candidates as K
from . import attack as A, hand as H

GF = A.GF


def run_family(i, label_or_imp, k):
    imp = A.find(label_or_imp) if isinstance(label_or_imp, str) else label_or_imp
    q = A.make(A.device(i), imp)
    return A.result(q, k, A.engine_for(imp))


class PrimaryUnchanged(unittest.TestCase):
    """With no impairment the rebuilt profile IS the frozen P_priced (exact)."""
    def test_identical(self):
        for i in (160, 255):
            case = A.device(i)
            self.assertEqual(A.make(case, {}), K.P_priced(case, "bench")[0])

    def test_engine_identity(self):
        case = A.device(161)
        q = A.make(case, {})
        u = case.inputs(1)
        self.assertIs(A.transform(u, {}), u)


class StuckLSB(unittest.TestCase):
    """A stuck-high LSB equals the bench's 2-count quantizer with a -0.5 count grid
    shift plus a constant 1-count offset (exact, tolerance 0)."""
    def test_identity(self):
        v = np.random.default_rng(1).uniform(-5000, 5000, 200000)
        stuck = np.round(v).astype(np.int64) | 1
        self.assertEqual(set(np.unique(stuck - 2 * np.round((v - .5) / 2))), {1.})
        stuck2 = np.round(v).astype(np.int64) | 3
        self.assertEqual(set(np.unique(stuck2 - 4 * np.round((v - 1.5) / 4))), {3.})


class TareHandCalc(unittest.TestCase):
    """The declared free-air tare picks up exactly the hand-calculated offsets."""
    def test_temperature(self):
        q = A.pre_tare(A.device(160), dict(rig=A.TEMP))
        d = A.tare(q, dict(temperature=10.)) - A.tare(q, dict(temperature=0.))
        # hand: 39 mg/K x 10 K = 3.825e-3 N; tolerance 2 %
        self.assertAlmostEqual(d / (10 * A.TC_ZERO), 1., delta=.02)

    def test_pose(self):
        q = A.pre_tare(A.device(160), {})
        a = A.G * np.sin(np.radians(22.))
        d = A.tare(q, dict(base_accel=a)) - A.tare(q, {})
        # hand: (sensor_mass 2 g + this device's face mass 0.066 g) x 3.674 m/s2
        # = 7.59e-3 N = 0.774 gf; tolerance 3 % (sim/hand = 1.015: the rest is the
        # free-air position loop's response to the gravity step)
        m = .002 + (q.device.world | q.world)["face_mass"]
        self.assertAlmostEqual(d / (m * a), 1., delta=.03)


class CreepInput(unittest.TestCase):
    def test_integral(self):
        u = A.device(160).inputs(5)
        y = A.transform(u, dict(creep=1000 * A.CREEP_FS))
        got = y[-1, A.NAMES.index("fault")]
        # hand: 1000 x 1.6 g/h (FS) x integral of the Squeeze request; tolerance 1e-9 gf
        self.assertAlmostEqual(got / GF, H.creep_offset_gf(1000, 5), delta=1e-9)


class TouchShift(unittest.TestCase):
    """Simulation vs hand calculation in the LINEAR range (|error| < 0.5 gf): a stale
    tare moves the Touch tail bias by -error (true force lower). Tolerance 0.06 gf.
    Beyond about +0.5 gf the response is NOT linear (see PhantomContact)."""
    def test_shift_temperature(self):
        b = run_family(160, "baseline", 1)["tail_bias_gf"]
        s = run_family(160, "a_stale+10", 1)["tail_bias_gf"]
        self.assertAlmostEqual(s - b, -H.temp_offset_gf(10), delta=.06)   # -0.39 gf

    def test_shift_pose(self):
        b = run_family(161, "baseline", 1)["tail_bias_gf"]
        s = run_family(161, "c_m2g_10deg+", 1)["tail_bias_gf"]
        # sign: base_accel > 0 adds +m*a to the reading -> true force lower
        self.assertAlmostEqual(s - b, -H.pose_offset_gf(.002, 10), delta=.06)  # -0.347 gf


class PhantomContact(unittest.TestCase):
    """FAILURE (sim, transfer 160): a reading offset of +0.78 gf (stale tare across
    +20 K, 39 mg/K) makes Touch stall before the surface: peak true force < 0.1 gf
    (known answer 0.0 gf), success 0. Baseline on the same device: success 1."""
    def test_stall(self):
        d0 = run_family(160, "baseline", 1)
        d = run_family(160, "a_stale+20", 1)
        self.assertEqual(d0["success"], 1)
        self.assertEqual(d["success"], 0)
        self.assertLess(d["peak_N"] / GF, .1)


if __name__ == "__main__":
    unittest.main()
