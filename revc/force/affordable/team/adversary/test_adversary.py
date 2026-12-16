"""Regression tests for the adversary's findings. Each pairs a hand
calculation with the frozen bench (or the independent lumped model) and fails
outside a stated tolerance.

Run: revc/force/affordable/team/run python3 -B -m unittest \
        revc.force.affordable.team.adversary.test_adversary
Runtime about 60 s (single thread).
"""
import unittest
import numpy as np
from .. import common as c
from ... import lab, jobs as J
from . import attack as A, twins as T

GF = 0.00980665


def dev0():
    return c.devices("development", 1)[0]


def dev1():
    """Device 0 fails Squeeze even with a perfect sensor; device 1 passes."""
    return c.devices("development", 2)[1]


class SensorZero(unittest.TestCase):
    """Calc: a zero offset b on the only force sensor shifts the regulated true
    force by -b. Touch tolerance is 0.5 gf, so 0.3 gf passes and 0.6 gf fails.
    Tolerance on the shift: 0.15 gf (noise and finite settling)."""

    def test_offset_moves_force_by_offset(self):
        d = dev0()
        for b, ok in ((.3, 1), (.6, 0)):
            r = c.family(A.sensor(d, "bias+%sgf" % b), 1)
            self.assertEqual(r["success"], ok, b)
            self.assertAlmostEqual(r["tail_bias_gf"], -b, delta=.15)

    def test_free_air_tare_removes_10gf_offset(self):
        d = dev0()
        r = c.family(A.sensor(d, "bias+10gf", tare=True), 1)
        self.assertEqual(r["success"], 1)
        self.assertLess(abs(r["tail_bias_gf"]), .5)


class SensorGain(unittest.TestCase):
    """Calc: reading = beta*f, so the loop holds f = 1 N / beta.
    beta 1.03 -> mean error -0.0291 N (Hold limit 0.02 N, fails).
    Tolerance 15% of the predicted error."""

    def test_gain_error_hold(self):
        r = c.family(A.sensor(dev0(), "gain1.03"), 4)
        want = 1. / 1.03 - 1.
        self.assertEqual(r["success"], 0)
        self.assertAlmostEqual(r["hold_mean_N"], want, delta=.15 * abs(want))


class SensorHysteresis(unittest.TestCase):
    """Calc: the bench's hysteresis term is memory*(f-returning)*10 with a
    0.10 N play band, i.e. +-memory newtons after a reversal. After the 4 N
    squeeze the gentle 1 gf hold reads +-memory N off: memory 0.005 -> 0.5 gf
    (= tolerance, fails); 0.002 -> 0.2 gf (passes)."""

    def test_squeeze_hysteresis_threshold(self):
        d = dev1()
        self.assertEqual(c.family(A.sensor(d, "hyst0.002"), 5)["success"], 1)
        self.assertEqual(c.family(A.sensor(d, "hyst0.005"), 5)["success"], 0)


class SensorCreep(unittest.TestCase):
    """Known answer from the sweep (8/8 dev devices): 1% creep (tau 0.35 s)
    fails Squeeze, 0.3% passes on device 1."""

    def test_creep_threshold(self):
        d = dev1()
        self.assertEqual(c.family(A.sensor(d, "creep0.003"), 5)["success"], 1)
        self.assertEqual(c.family(A.sensor(d, "creep0.01"), 5)["success"], 0)


class MotorInvariance(unittest.TestCase):
    """Calc: with integral force feedback on the tip sensor, steady force does
    not depend on kt, R or motor friction. The hot motor and motor spread must
    leave Hold mean error within the noise (0.002 N) of the baseline."""

    def test_hot_and_spread_do_not_matter(self):
        d = dev0()
        base = c.family(c.cheap(d), 4)["hold_mean_N"]
        for q in (A.hot(d), A.spread(d)):
            r = c.family(q, 4)
            self.assertEqual(r["success"], 1)
            self.assertAlmostEqual(r["hold_mean_N"], base, delta=.002)


class Twins(unittest.TestCase):
    def test_lumped_friction_band(self):
        """Calc: at rest the contact force is ambiguous within 2*Fc =
        16.15 gf for the same current. Physics bound: |dF| <= 2 Fc. The
        quasi-static ramps must realise at least half the band."""
        t = T.lumped_twin()
        band = 2 * .0792 / GF
        self.assertLessEqual(abs(t["dforce_gf"]), band * 1.001)
        self.assertGreaterEqual(abs(t["dforce_gf"]), .5 * band)

    def test_hot_motor_twin(self):
        """Calc: equal current, hot kt -7% -> dF = 0.07*k_i*i_mean =
        7.6 gf on dev 0. Sim gave 8.96 gf (18% above; unexplained, see
        ADVERSARY.md). Tolerance 30%. Encoder must match within one count
        (1.46 um at the tip) and mean current within 1 mA (ripple sd 15 mA)."""
        r = T.hot_twin(dev0(), rounds=2)
        calc = .07 * 11.3158 * .094334 / GF
        self.assertLess(abs(r["denc_um"]), 1.46)
        self.assertLess(abs(r["dcur_mA"]), 1.)
        self.assertAlmostEqual(r["dforce_gf"], calc, delta=.30 * calc)


if __name__ == "__main__":
    unittest.main()


class SurpriseGap(unittest.TestCase):
    """Calc: mode 4 caps requested near-contact speed at 9 mm/s, so first
    contact cannot come before gap/9 mm/s (2.5 mm -> 278 ms). Sim on device 1:
    1.7 mm passes Fragile (first contact 266 ms), 2.5 mm fails (382 ms) while
    the reference passes both. Known answer, not a tolerance test."""

    def test_gap_cliff(self):
        from dataclasses import replace
        d = dev1()
        for g, ok in ((1.7, 1), (2.5, 0)):
            dd = replace(d, gap=g * 1e-3)
            r = c.family(c.cheap(dd), 2)
            self.assertEqual(r["success"], ok, g)
            self.assertGreaterEqual(r["first_ms"], 1000 * g * 1e-3 / .009 * .95)
            self.assertEqual(c.family(c.reference(dd), 2)["success"], 1)


class DitherTransfer(unittest.TestCase):
    """Known answer (sim): the FIT0483 dither (115 mA, 239 Hz) keeps One gram
    on only 4 of the 9 unseen transfer devices where the reference passes."""

    def test_dither_retention_on_transfer(self):
        from . import dither as D
        both = refn = 0
        for k, d in enumerate(c.devices("transfer", 16)):
            run = lambda q: J.adjustments({s: lab.engine(q, 3, s) for s in (0, 1, -1)})["success"]
            ref = run(c.reference(d))
            refn += ref
            both += ref and run(D.variant(d, "original", k))
        self.assertEqual((refn, both), (9, 4))


class HonestyAudit(unittest.TestCase):
    """Tripwire rule: candidates must not read hidden Case fields. Planted
    violation must be caught; the shipped cheap and reference makers and the
    adversary's own tare procedure must be clean."""

    def test_planted_cheat_caught(self):
        from . import honesty as H
        d = dev0()
        cheat = lambda x: c.cheap(x).modify(law=dict(spring=x.world["series"]))
        self.assertIn("world", H.audit(cheat, d))
        self.assertEqual(H.law_sensitivity(cheat, d), {"law": ["spring"]})
        leak_gap = lambda x: c.cheap(x).modify(law=dict(seek=x.gap))
        self.assertIn("gap", H.audit(leak_gap, d))

    def test_clean_makers(self):
        from . import honesty as H
        d = dev0()
        for make in (c.cheap, c.reference, lambda x: A.sensor(x, "bias+2gf", tare=True)):
            self.assertEqual(H.audit(make, d), {})
        self.assertEqual(H.law_sensitivity(c.cheap, d), {})
