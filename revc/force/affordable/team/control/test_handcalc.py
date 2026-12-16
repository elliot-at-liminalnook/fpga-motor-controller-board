"""Hand calculations versus simulation for the control investigation.

1. Stick-slip breakaway (frozen bench, mode 4, FIT0483 model, development
   device 2, unchanged one-gram trial): the largest measured current in the
   last 400 ms must match the hand-calculated forward breakaway current
   (load + band)/newton_A = 0.114 A within 15 %. Gap explained: the bench adds
   the guide spring, cable/face dynamics and current ripple; the controller
   overshoots breakaway while ramping. Observed 0.12-0.13 A.
2. Impulse hold current (copy, mode 5): between pulses the commanded current
   equals set/newton_A (band middle) within 1 %.
3. Pulse scaling: the hand 1-DOF pulse model FAILS for short pulses; the
   test pins the size of the disagreement (see the test docstring).
Does not cover: other devices or drives, refined time steps.
"""
import unittest
import numpy as np
from ... import lab
from .. import common
from . import bench, handcalc

GF = .00980665


class Hand(unittest.TestCase):
    def test_breakaway(self):
        c = common.devices("development", 3)[2]
        y = lab.engine(common.cheap(c, "micro"), 3, 0)
        tail = np.asarray(y.q)[-int(.4 * 20000):]
        k = handcalc.micro_constants("micro")
        calc = handcalc.breakaway(k, 4.5)["forward_A"]
        self.assertAlmostEqual(calc, .1142, places=3)
        self.assertLess(abs(tail.max() / calc - 1), .15, (tail.max(), calc))

    def test_hold_current(self):
        c = common.devices("development", 6)[5]
        q = bench.wrap(common.cheap(c, "micro")).modify(law=dict(mode=5))
        y = bench.engine(q, 3, 0)
        on = np.asarray(y.alert) > 0
        amps = np.asarray(y.amps)[on]
        mid = 4.5 / q.law["newton_A"]
        mode = np.median(amps)
        self.assertLess(abs(mode / mid - 1), .01, (mode, mid))

    def test_pulse_scaling(self):
        """Characterization of a FAILED hand model (kept as a known gap).

        Hand 1-DOF model: force change grows ~w^2.3 and is 0.003-0.3 gf for
        0.5-5 ms. Bench (Pololu model, device 5): every completed pulse moves
        0.2-1.9 gf, with no clear dependence on width; widths <= 1.2 ms still
        give a median >= 0.2 gf. Tolerances: long pulses (>= 2.5 ms) bench/hand
        median ratio in [1, 8]; short pulses (<= 1.2 ms) bench median >= 0.2 gf
        while hand < 0.02 gf. Unexplained: probably PWM current ripple acting
        as micro-dither and stick-slip release, neither in the hand model.
        Consequence: the smallest controllable correction is ~0.3-0.5 gf.
        """
        c = common.devices("development", 6)[5]
        q = bench.wrap(common.cheap(c, "hpcb")).modify(law=dict(mode=5))
        pairs = []
        for s in (1, -1):
            y = bench.engine(q, 3, s)
            got = np.asarray(y.guard); w = np.asarray(y.phase)
            idx = np.flatnonzero(np.diff(got) != 0) + 1
            pairs += [(w[i], got[i]) for i in idx if w[i] > 0]
        pairs = np.array(pairs)
        k = handcalc.micro_constants("hpcb")
        h = handcalc.breakaway(k, 4.5)["half_band_A"]
        hand = np.array([handcalc.pulse(k, 4.5, 1.05 * h, w)[1] for w, _ in pairs])
        long = pairs[:, 0] >= .0025
        short = pairs[:, 0] <= .0012
        self.assertGreaterEqual(long.sum(), 3); self.assertGreaterEqual(short.sum(), 3)
        ratio = float(np.median(pairs[long, 1] / hand[long]))
        self.assertTrue(1. <= ratio <= 8., ratio)
        self.assertGreaterEqual(float(np.median(pairs[short, 1])), .2 * GF)
        self.assertLess(float(np.max(hand[short])), .02 * GF)


if __name__ == "__main__":
    unittest.main()
