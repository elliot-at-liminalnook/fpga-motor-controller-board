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
        """Permission withdrawn at 0.9 s: bridge inhibited in the same step.
        The plant models an inhibited bridge as zero applied voltage, so the
        unloading spring back-drives the motor and back-EMF current flows
        (observed ~0.05 A); a first hand calculation that expected L/R decay
        to <10 mA was wrong and is recorded in EMBEDDED.md. What must hold:
        (a) supply energy drawn is constant after the inhibit (tolerance 1e-12 J);
        (b) contact force relaxes to the friction band: hand calc with the law's
        friction estimate coulomb/(1-traction) = 0.079/0.958 = 0.083 N; plant
        friction differs, so require < 0.2 N after 0.5 s."""
        y = run(profile(CASE, 8, 0., at=.9, protect=1))
        i0 = int(round(.9 * j.HZ)) + 1
        self.assertLess(float(np.ptp(y.source[i0:])), 1e-12)
        self.assertLess(float(np.mean(y.actual[int(1.4 * j.HZ):])), .2)
        self.assertTrue(np.all(y.guard[i0:] == 3))

    def test_glitch_needs_manual_restart(self):
        """Permission off for 50 ms then back: drive must stay off (latched,
        no supply energy after the glitch). With a manual restart at 1.2 s the
        hold must recover (final force within 0.05 N of the 1 N target)."""
        y = run(profile(CASE, 9, 0., at=.9, protect=1))
        i0 = int(round(.9 * j.HZ)) + 1
        self.assertEqual(int(y.guard[-1]), 3)
        self.assertLess(float(np.ptp(y.source[i0:])), 1e-12)
        z = run(profile(CASE, 9, 0., at=.9, protect=1, law=dict(restart_at=1.2)))
        self.assertEqual(int(z.guard[-1]), 0)
        self.assertLess(abs(float(np.mean(z.actual[-400:])) - 1.0), .05)

    def test_no_false_alarm_fault_free(self):
        """The supervisor must not latch on fault-free runs (families 1-5, 10)."""
        q = profile(CASE, 0, 0., protect=1)
        for k in (1, 2, 4, 5, 10):
            self.assertEqual(float(np.max(run(q, k).guard)), 0., k)


class Regressions(unittest.TestCase):
    def test_delayed_first_update_still_anchors_encoder(self):
        """Failure seen 17:15: with outer jitter the first force-law update ran
        at tick>0, the encoder was never anchored, position = absolute shaft
        angle, retention fell to 0.55 (50 us) / 0.59 (200 us) but 0.958 at
        100 us (seed luck). Known answer after the fix: jitter of 1..4 ticks
        changes no Hold result, and position before contact stays < 1 mm."""
        for jt in (1, 4):
            q = cheap(CASE, "gm28").modify(law=dict(precision=1, jitter_ticks=jt))
            y = run(q, 4)
            self.assertLess(float(np.max(np.abs(y.encoder[:2000]))), 1e-3, jt)
            self.assertEqual(int(j.grade(4, y, CASE.gap)["success"]), 1, jt)

    def test_inner_decimation_holds_command(self):
        """Failure seen 17:15: inner_div only changed the PI gains while the
        loop still ran every 50 us. Known answer: with inner_div=4 the bridge
        command (z.amps) changes at most every 4th frame."""
        q = cheap(CASE, "gm28").modify(law=dict(precision=1, inner_div=4, outer=1))
        y = run(q, 4)
        changes = np.flatnonzero(np.diff(y.amps) != 0) + 1
        self.assertTrue(np.all(changes % 4 == 0))


    def test_geared_drive_needs_drive_aware_current_check(self):
        """Failure seen 17:18: default supervisor (agree_N 2.5 N, implied limit
        9 N) false-alarmed within 34-160 ms on the hpcb/micro gearmotors with
        dither. Hand calc: newton_A 94.7 N/A x dither 0.112 A = 10.6 N of
        current-implied force swing, larger than both thresholds. Known answer:
        default thresholds alarm; guard_for() thresholds do not, and Hold passes."""
        from .lean import guard_for
        q = cheap(CASE, "hpcb", dither=True).modify(law=dict(protect=1))
        self.assertGreater(float(np.max(run(q, 4).guard)), 0.)
        q2 = q.modify(law=guard_for(q.law))
        y = run(q2, 4)
        self.assertEqual(float(np.max(y.guard)), 0.)
        self.assertEqual(int(j.grade(4, y, CASE.gap)["success"]), 1)
        self.assertGreater(guard_for(q.law)["agree_N"], 10.)   # the check is blind on this drive


    def test_frozen_encoder_cut_within_3ms(self):
        """Failure seen 17:00: frozen encoder detected only after 44-124 ms
        (current disagreement), force peak 5.5 N in Hold. Fault-free encoder
        codes never repeat longer than 0.8 ms in this model (sim, 8 devices x
        5 families), so a 3 ms identical-code window (enc_stuck_s) cuts the
        drive. Known answer: detected < 3.5 ms, peak after fault <= 1 N
        target + 0.05 N, no alarm on the fault-free run."""
        y = run(profile(CASE, 7, 0., at=.9, law=dict(enc_stuck_s=.003)))
        i0 = int(round(.9 * j.HZ))
        first = int(np.flatnonzero(y.guard[i0:] > 0)[0])
        self.assertLess(first / j.HZ, .0035)
        self.assertEqual(int(np.max(y.alert)), 10)
        self.assertLess(float(np.max(y.actual[i0:])), 1.05)
        ok = run(profile(CASE, 0, 0., law=dict(enc_stuck_s=.003)))
        self.assertEqual(float(np.max(ok.guard)), 0.)


if __name__ == "__main__":
    unittest.main()
