"""Hand calculation versus simulation checks for the mech investigation.

Run: revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.mech.test_mech
"""
import unittest
import numpy as np
from ... import GF, lab
from ...leaves import FACE
from ...spring import cable
from .. import common as c
from . import handcalc as h


class Blades(unittest.TestCase):
    def test_linear_bias_matches_exact_beam(self):
        # Tolerance 3%: the linear 1.2 P/L term omits higher orders in P L^2/EI.
        for P in (0.05, 0.5, 1.0, 1.8):
            for d in (1e-4, 2.5e-4):
                lin = h.blade_bias_linear(P, d, FACE.length)
                ex = h.single_bias_exact(FACE, P, d)
                self.assertLess(abs(lin - ex) / abs(ex), 0.03)

    def test_matches_paused_agent_elastica(self):
        # blades.csv (leaves.py, large-deflection elastica): face, 0.25 mm,
        # 1.8 N tangential -> shear_bias 2.894 gf. Linear hand calc 2.93 gf.
        self.assertAlmostEqual(h.blade_bias_linear(1.8, 2.5e-4, FACE.length) / GF, 2.894, delta=0.1)

    def test_double_parallelogram_cancels_first_order(self):
        # Residual must be second order: at least 4x smaller than single for P<=1 N.
        for P in (0.05, 0.5, 1.0):
            s = h.single_bias_exact(FACE, P, 2.5e-4)
            d, _ = h.double_bias_exact(FACE, P, 2.5e-4)
            self.assertLess(abs(d), abs(s) / 4)


class SensingFlexure(unittest.TestCase):
    def test_double_parallelogram_at_sensing_stiffness(self):
        # Linear hand value 1.2 P d / L must match the exact single-guide
        # beam within 3%, and the double guide must be >= 50x smaller.
        from ...leaves import TRANSFER
        d = 1.0 / TRANSFER.k
        lin = h.blade_bias_linear(1.8, d, TRANSFER.length)
        ex = h.single_bias_exact(TRANSFER, 1.8, d)
        dbl, _ = h.double_bias_exact(TRANSFER, 1.8, d)
        self.assertLess(abs(lin - ex) / ex, 0.03)
        self.assertLess(abs(dbl) * 50, abs(ex))


class StickSlip(unittest.TestCase):
    def test_quantum_independent_of_stiffness(self):
        # Closed-form: jump = 2 Fs (1 - s). Check against a tiny explicit
        # mass-spring-friction integration for two stiffnesses (tolerance 10%).
        Fs, s, m = 0.08, 0.9, 0.2
        for k in (600., 6000.):
            jump = simulate_stick_slip(Fs, s, m, k)
            self.assertAlmostEqual(jump, h.stick_slip_jump(Fs, s), delta=0.1 * h.stick_slip_jump(Fs, s))


def simulate_stick_slip(Fs, s, m, k, rate=0.005, dt=1e-5):
    """Motor mass m pushes through spring k against a fixed wall; motor force
    ramps slowly. Return the first jump in spring force at breakaway."""
    x = v = 0.0
    F = 0.99 * Fs  # start just below breakaway; slow ramp
    stuck = True
    before = None
    t = 0.0
    while t < 20.:
        t += dt
        F += rate * dt
        spring = k * x
        net = F - spring
        if stuck:
            if abs(net) > Fs:
                stuck = False
                before = spring
            else:
                continue
        a = (net - s * Fs * np.sign(v if v else net)) / m
        v_new = v + a * dt
        if v != 0 and np.sign(v_new) != np.sign(v):
            stuck = True
            return k * x - before
        v = v_new
        x += v * dt
    raise RuntimeError("no slip")


class Travel(unittest.TestCase):
    def test_linear_spring_travel_budget(self):
        # Hand: travel at 4.5 N = surface gap + object indentation + face
        # compression (~0.5 mm) + F/k. Simulation: max driven travel in the
        # family-3 trial. Tolerance 20% (face law, overshoot and noise omitted).
        case = c.devices("development", 1)[0]
        for k in (4000., 12000.):
            q = cable(c.cheap(case, "gm28"), k, 0.)
            y = lab.engine(q, 3, 0)
            sim_mm = 1e3 * float(np.max(np.abs(y.x)))
            hand_mm = 1e3 * (case.gap + h.object_deflection(case.world, 4.5) + 0.5e-3
                             + h.spring_stretch(case.world["series"] * k / 600., 0., 4.5))
            self.assertLess(abs(sim_mm - hand_mm) / hand_mm, 0.20, (k, sim_mm, hand_mm))


class Backlash(unittest.TestCase):
    def test_single_mesh_mc_mean(self):
        # Mean of one mesh = j0 + ds (two uniform[0,ds] -> mean ds) + 0 (centre error symmetric).
        j0, da, ds = h.ASSUMED_PROCESSES["fdm_printed"]
        s = h.backlash_mc("fdm_printed", stages=((0.035, 1.0),), lever=0.035)
        self.assertAlmostEqual(float(np.mean(s)), j0 + ds, delta=0.03 * (j0 + ds))

    def test_capstan_no_slip(self):
        T0 = h.capstan_min_pretension(10., 0.1, 3)
        e = np.exp(0.1 * 2 * np.pi * 3)
        self.assertLessEqual((T0 + 5) / (T0 - 5), e * (1 + 1e-9))


if __name__ == "__main__":
    unittest.main()


class SideLoad(unittest.TestCase):
    def test_hold_bias_equals_coupling_times_side_load(self):
        # Hand: closed loop holds the biased reading, so true mean error =
        # -shear * P. Tolerance 0.002 N (noise and relaxation of the object).
        from . import sideload
        rows = sideload.run(n=1, P=1.8)
        for r in rows:
            self.assertAlmostEqual(r["sim_mean_err_N"], r["hand_mean_err_N"], delta=0.002, msg=r)


class OutputFriction(unittest.TestCase):
    def test_track_fails_when_output_friction_exceeds_peak_tolerance(self):
        # Hand rule: friction on the contact side of the series spring is a
        # force dead band the loop must cross on every reversal, so Track
        # (peak limit 0.075 N) passes when F_out << 0.075 N and fails when
        # F_out >> 0.075 N. Tolerance: a factor of 2 either side.
        from ...approach import result
        cases = c.devices("development", 4)
        low = sum(result(c.cheap(cs).modify(world=dict(output_dry=0.0375)), 10)["success"] for cs in cases)
        high = sum(result(c.cheap(cs).modify(world=dict(output_dry=0.15)), 10)["success"] for cs in cases)
        self.assertGreaterEqual(low, 3)
        self.assertLessEqual(high, 1)
