"""Hand calculations versus simulation for the control investigation.

1. Stick-slip breakaway (frozen bench, mode 4, FIT0483 model, development
   device 2, unchanged one-gram trial): the largest measured current in the
   last 400 ms must match the hand-calculated forward breakaway current
   (load + band)/newton_A = 0.114 A within 15 %. Gap explained: the bench adds
   the guide spring, cable/face dynamics and current ripple; the controller
   overshoots breakaway while ramping. Observed 0.12-0.13 A.
2. Impulse hold current (copy, mode 5): between pulses the commanded current
   equals set/newton_A (band middle) within 1 %.
3. Pulse scaling (copy, mode 5, Pololu model, non-relaxing device 5): the
   observed force change per pulse grows with pulse width with a log-log
   slope between 1 and 3.5 (hand 1-DOF model: ~2.3), and the magnitude is
   within a factor of 4 of the hand model at the same width. The bench adds
   face compliance, presliding at low speed and ringing, which the 1-DOF
   model omits.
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
        c = common.devices("development", 6)[5]
        q = bench.wrap(common.cheap(c, "hpcb")).modify(law=dict(mode=5))
        pairs = []
        for s in (1, -1):
            y = bench.engine(q, 3, s)
            n = np.asarray(y.learned); got = np.asarray(y.guard); w = np.asarray(y.phase)
            # one sample per completed learning step (guard changes value)
            idx = np.flatnonzero(np.diff(got) != 0) + 1
            pairs += [(w[i], got[i]) for i in idx if got[i] > .1 * GF and w[i] > 0]
        pairs = np.array(pairs)
        self.assertGreaterEqual(len(pairs), 4, pairs)
        if np.ptp(np.log(pairs[:, 0])) > .3:
            slope = np.polyfit(np.log(pairs[:, 0]), np.log(pairs[:, 1]), 1)[0]
            self.assertTrue(1. <= slope <= 3.5, slope)
        k = handcalc.micro_constants("hpcb")
        h = handcalc.breakaway(k, 4.5)["half_band_A"]
        ratios = [got / handcalc.pulse(k, 4.5, 1.05 * h, w)[1] for w, got in pairs]
        med = float(np.median(ratios))
        self.assertTrue(.25 <= med <= 4., (med, pairs))


if __name__ == "__main__":
    unittest.main()
