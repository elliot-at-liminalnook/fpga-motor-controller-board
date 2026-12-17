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


class SqueezeTailShift(unittest.TestCase):
    """Sim vs calc: Squeeze ends at 1 gf after a 4 N grip. On device 162 the baseline
    tail already sits +0.251 gf high (sensor hysteresis branch after unloading, sim).
    A -5 K stale tare (-0.195 gf reading) must add +0.195 gf: tolerance 0.03 gf.
    This is why Squeeze, not Touch, fails first for NEGATIVE zero errors."""
    def test_shift(self):
        b = run_family(162, "baseline", 5)["tail_bias_gf"]
        s = run_family(162, "a_stale-5", 5)["tail_bias_gf"]
        self.assertAlmostEqual(s - b, H.temp_offset_gf(5), delta=.03)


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


A22 = A.G * np.sin(np.radians(22.))


class Failures(unittest.TestCase):
    """Known-answer failure cases found on TRANSFER devices (sim). Each asserts the
    baseline success, the impaired failure and, where tested, the fix."""
    def test_stale10_touch_168(self):
        # +10 K stale tare = +0.39 gf: Touch tail error crosses 0.5 gf on device 168
        self.assertEqual(run_family(168, "baseline", 1)["success"], 1)
        d = run_family(168, "a_stale+10", 1)
        self.assertEqual(d["success"], 0)
        self.assertGreater(d["tail_worst_gf"], .5)

    def test_pose_minus22_touch_160(self):
        # tilt -22 deg after tare, 2 g sensing-side mass: reading 0.75 gf LOW, finger
        # presses harder; tail error > 0.5 gf. Re-tare in the pose of use fixes it.
        imp = dict(use_in=dict(base_accel=-A22))
        self.assertEqual(run_family(160, "baseline", 1)["success"], 1)
        self.assertEqual(run_family(160, imp, 1)["success"], 0)
        fix = dict(tare_in=dict(base_accel=-A22), use_in=dict(base_accel=-A22))
        self.assertEqual(run_family(160, fix, 1)["success"], 1)

    def test_pose_plus22_touch_fixed_by_imu_160(self):
        imp = dict(use_in=dict(base_accel=A22))
        self.assertEqual(run_family(160, imp, 1)["success"], 0)
        fix = dict(use_in=dict(base_accel=A22, reference_a=A22))   # law tip = 2 g (frozen)
        self.assertEqual(run_family(160, fix, 1)["success"], 1)

    def test_lean_squeeze_162(self):
        # 1 kSPS + 2 ms force latency: Squeeze fails on device 162 (baseline passes)
        self.assertEqual(run_family(162, "baseline", 5)["success"], 1)
        self.assertEqual(run_family(162, "g_lean", 5)["success"], 0)

    def test_lean_fragile_165(self):
        self.assertEqual(run_family(165, "baseline", 2)["success"], 1)
        self.assertEqual(run_family(165, "g_lean", 2)["success"], 0)


class MoreFailures(unittest.TestCase):
    def test_ntc_listing_overcorrects_163(self):
        # thermistor + LISTING tempco on a unit whose true tempco is half: at +20 K the
        # correction overshoots by -0.39 gf -> Squeeze fails; exact-unit NTC passes.
        self.assertEqual(run_family(163, "baseline", 5)["success"], 1)
        self.assertEqual(run_family(163, "fix_a_stale+20_ntc", 5)["success"], 1)
        self.assertEqual(run_family(163, "fix_a_stale+20_ntc_unit0.5", 5)["success"], 0)

    def test_range_4p6_trips_one_gram_172(self):
        # One gram peaks ~4.62 N: a 4.6 N reading range trips (graded failure), 5.0 N does not
        d = run_family(172, "d_range4.6", 3)
        self.assertEqual(d["success"], 0)
        self.assertGreaterEqual(d["trip"], 1)
        self.assertEqual(run_family(172, "d_range5.0", 3)["success"], 1)

    def test_lean_mild_all_touch_stall_162(self):
        # 1 kSPS + 2 ms + +5 K stale + 5 deg pose + drift + encoder: Touch never touches
        self.assertEqual(run_family(162, "baseline", 1)["success"], 1)
        d = run_family(162, "g_lean_mild_all", 1)
        self.assertEqual(d["success"], 0)
        self.assertLess(d["peak_N"] / GF, .1)


# One known-answer case per impairment whose 96-device run did not MEET the protocol
# (label, transfer index, family): baseline success 1, impaired success 0 (sim, recorded
# 19:33 EST from revc/out/affordable/team/attack2/*_160_96.csv by first flip).
KNOWN = [('a_stale+20', 160, 1), ('a_stale-10', 162, 5), ('a_stale-5', 169, 5),
         ('b_creepneg3000x', 162, 5), ('z_+0.50gf', 160, 1), ('z_+0.60gf', 160, 1),
         ('c_m2g_22deg+', 160, 1), ('c_m2g_22deg-', 160, 1), ('c_m2g_90deg+', 160, 1),
         ('c_m5g_22deg+', 160, 1), ('c_m2g_5deg-', 169, 5), ('c_m2g_10deg-', 162, 5),
         ('d_range4.6', 165, 3), ('e_hyst_after_grip-', 169, 5), ('e_drift1gfps_d2', 160, 1),
         ('g_lean', 162, 1), ('g_lean_mild_all', 160, 1), ('g_lean_mild_fixed', 162, 1),
         ('g_lean_mild_all_rmshalf', 160, 1), ('g_lean_mild_all_neg', 162, 1),
         ('fix_a_stale+20_ntc_unit0.5', 162, 5)]


class KnownFailures(unittest.TestCase):
    def test_all(self):
        for lbl, i, k in KNOWN:
            with self.subTest(label=lbl, device=i, family=k):
                self.assertEqual(run_family(i, "baseline", k)["success"], 1)
                self.assertEqual(run_family(i, lbl, k)["success"], 0)


if __name__ == "__main__":
    unittest.main()
