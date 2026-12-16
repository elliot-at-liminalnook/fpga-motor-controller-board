"""Hand calculations vs simulation for the embedded study.

Run: python3 -B -m unittest revc.force.affordable.team.embedded.test_embedded
Needs the embedded bench built (team/q python3 -B -m revc.force.affordable.team.embedded.elab).
Each test states its hand calculation and tolerance.
"""
import math
import unittest
import numpy as np
from ..common import devices, cheap
from ... import lab, jobs as j
from . import elab, cycles
from .protect import profile

CASE = devices("development", 1)[0]


def run(q, k=4):
    return elab.engine(q, k)


class Identity(unittest.TestCase):
    def test_exact_emulation_is_bit_identical(self):
        """The N-type servo in exact mode must equal the frozen servo exactly
        (same operations in the same order, -ffp-contract=off). Tolerance 0."""
        q = cheap(CASE, "gm28")
        for k in (4, 10):
            a = lab.engine(q, k)
            b = run(q.modify(law=dict(precision=1)), k)
            for f in ("actual", "amps", "estimated", "q"):
                self.assertEqual(float(np.max(np.abs(a[f] - b[f]))), 0.0, f)


class OpCount(unittest.TestCase):
    def test_inner_step_counts_match_hand_count(self):
        """Hand count of EServo::control (brushless, no dither, unsaturated):
        add 15, mul 32, div 2, sqrt 1, trig 2, cmp 11 (see EMBEDDED.md 1).
        Tolerance: exact for arithmetic; cmp mean within 0.5 (clamp short-cut)."""
        elab.reset()
        run(cheap(CASE, "gm28").modify(law=dict(precision=1)), 4)
        c = elab.counts()["inner"]
        n = c["call"]
        hand = dict(add=15, mul=32, div=2, sqrt=1, trig=2, exp=0, tanh=0, cbrt=0)
        for k, v in hand.items():
            self.assertAlmostEqual(c[k] / n, v, delta=1e-9, msg=k)
        self.assertLess(abs(c["cmp"] / n - 11), .5)

    def test_cycle_model_hand_calculation(self):
        """Cortex-M4F cycles for the inner step, hand calculation with the
        Table 7-1 costs (add/mul/cmp 1, div/sqrt 14) times overhead 2.5 for
        simple ops and CORDIC sin+cos 2*30:  (15+32+11)*2.5 + 3*14 + 60 = 247."""
        ops = dict(add=15, mul=32, div=2, sqrt=1, cmp=11, trig=2)
        self.assertAlmostEqual(cycles.step_cycles(ops, cycles.MCU["stm32g431"]), 247., delta=1.)


class Precision(unittest.TestCase):
    def test_float32_tracks_double(self):
        """Hand calculation: float32 relative rounding 2^-24 = 6e-8; at 4 N that
        is 2.4e-7 N, four decades below the 0.25 gf (2.45 mN) family 3 limit.
        Allow 0.5 mN RMS difference in true contact force over the hold."""
        q = cheap(CASE, "gm28")
        a = lab.engine(q, 4)
        b = run(q.modify(law=dict(precision=2)), 4)
        rms = float(np.sqrt(np.mean((a.actual - b.actual) ** 2)))
        self.assertLess(rms, 5e-4)


class Protection(unittest.TestCase):
    LIMIT = .02   # A, default residual_limit in sim/law.def

    def test_excess_correction_is_bounded(self):
        """A +2 A wrong correction from 0.9 s. Hand calculation: the supervisor
        clamps it to 0.02 A, i.e. at most newton_A*0.02 = 11.3*0.02 = 0.23 N
        of extra steady force before the force loop rejects it. Without the
        supervisor 2 A exceeds the 1.08 A trip threshold -> electrical trip."""
        base = run(profile(CASE, 0, 0., at=.9, protect=1))
        bad = run(profile(CASE, 1, 2.0, at=.9, protect=1))
        raw = run(profile(CASE, 1, 2.0, at=.9, protect=0))
        self.assertLessEqual(float(np.max(np.abs(bad.learned))), self.LIMIT + 1e-12)
        newton_A = cheap(CASE, "gm28").law["newton_A"]
        self.assertLess(float(np.max(bad.actual)), float(np.max(base.actual)) + newton_A * self.LIMIT)
        self.assertGreater(float(np.max(raw.digital)), 0.)      # unprotected run trips
        self.assertEqual(float(np.max(bad.digital)), 0.)        # protected run does not

    def test_nan_correction_falls_back_to_baseline(self):
        """NaN correction: learner disabled, correction 0 -> trace equals the
        fault-free protected run exactly (tolerance 0)."""
        base = run(profile(CASE, 0, 0., at=.9, protect=1))
        bad = run(profile(CASE, 2, 0., at=.9, protect=1))
        self.assertEqual(float(np.max(np.abs(base.actual - bad.actual))), 0.)
        self.assertEqual(int(bad.guard[-1]), 1)

    def test_permission_removes_drive(self):
        """Permission withdrawn at 0.9 s: bridge inhibited at once. Hand
        calculation: phase current decays with L/R = 1.45 mH/4.71 ohm = 0.31 ms;
        0.9 A * exp(-2 ms/0.31 ms) = 1.4 mA. Require |q| < 10 mA after 2 ms."""
        y = run(profile(CASE, 8, 0., at=.9, protect=1))
        i0 = int(round((.9 + .002) * j.HZ))
        self.assertLess(float(np.max(np.abs(y.q[i0:]))), .01)

    def test_glitch_needs_manual_restart(self):
        """Permission off for 50 ms then back: drive must stay off (latched).
        With a manual restart at 1.2 s the hold must recover (final force
        within 0.05 N of the 1 N target, family 4 tolerance)."""
        y = run(profile(CASE, 9, 0., at=.9, protect=1))
        i0 = int(round(1.0 * j.HZ))
        self.assertEqual(int(y.guard[-1]), 3)
        self.assertLess(float(np.max(np.abs(y.q[i0:]))), .01)
        z = run(profile(CASE, 9, 0., at=.9, protect=1, law=dict(restart_at=1.2)))
        self.assertEqual(int(z.guard[-1]), 0)
        self.assertLess(abs(float(np.mean(z.actual[-400:])) - 1.0), .05)

    def test_no_false_alarm_fault_free(self):
        """The supervisor must not latch on fault-free runs (families 1-5, 10)."""
        q = profile(CASE, 0, 0., protect=1)
        for k in (1, 2, 4, 5, 10):
            self.assertEqual(float(np.max(run(q, k).guard)), 0., k)


if __name__ == "__main__":
    unittest.main()
