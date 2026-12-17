"""calib2 checks (train devices only; light job, about 10 s).

Run: revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.calib2.test_calib2

Hand calculation (link: station self-test mean force). The law holds its own
corrected reading at 4.5 N: ls * (raw(F) - tare) = 4.5, with
raw(F) = beta F + bias + nl (F/R)^2 (calib truth rig), tare ~ bias (free-air tare),
and ls the one-point station gain. So the true held force F solves
    ls (beta F + nl F^2 / R^2) = 4.5.
The self-test's station mean force over its last 0.3 s should equal that F within
TOL_N = 4 mN (hysteresis 1.95 mN / beta, the tare's own noise, a dither residue
and the 0.5 mN station noise; the dither is 239 Hz and averages out over 0.3 s).
Units in a limit cycle (station ripple > 5 gf) are excluded: their mean is not a
steady hold. Also checks arm 'e' here equals spread/arms.py arm (e) gain_bk3.
"""
from __future__ import annotations
import unittest
import numpy as np
from ... import jobs as J
from ..calib import identify as I
from ..spread import arms as A
from . import recipes as R

TOL_N = 4e-3


def hand_force(ls, beta, nl, target=4.5, R_=I.RANGE_N):
    a, b, c = ls * nl / R_ ** 2, ls * beta, -target
    return (-b + np.sqrt(b * b - 4 * a * c)) / (2 * a) if abs(a) > 1e-12 else target / b


class Calib2(unittest.TestCase):
    def test_hand_vs_selftest_mean_force(self):
        checked = 0
        for i in range(6):
            case = J.sample(J.POP["train"], i)
            arms, info = R.build(case, ["e"])
            q0 = A.nominal(case); _, rig = A.draw(case, q0)
            t = R.selftest(arms["e"])
            if t["ripple_gf"] > 5:
                continue
            F = hand_force(info["ls"], rig["beta"], rig["nonlin"])
            with self.subTest(device=i):
                self.assertLess(abs((4.5 + t["mean_err_N"]) - F), TOL_N,
                                f"sim {4.5 + t['mean_err_N']:.5f} N vs hand {F:.5f} N")
            checked += 1
        self.assertGreaterEqual(checked, 4)

    def test_arm_e_is_spread_gain_bk3(self):
        case = J.sample(J.POP["train"], 3)
        mine = R.build(case, ["e"])[0]["e"]
        theirs = A.build_arms(case)[0]["gain_bk3"]
        self.assertEqual(mine.law, theirs.law)
        self.assertEqual(mine.world, theirs.world)
        self.assertEqual(mine.rig, theirs.rig)

    def test_pick_rule(self):
        class P:  # fake profiles: selftest is monkeypatched below
            def __init__(self, r): self.r = r
        saved = R.selftest
        try:
            R.selftest = lambda p, rng=None: dict(ripple_gf=p.r, mean_err_N=0., seconds=1.24)
            self.assertEqual(R.pick(dict(e=P(1.), e_tr0=P(0.1), e_tr50=P(.2)))[0], "e")
            self.assertEqual(R.pick(dict(e=P(30.), e_tr0=P(0.5), e_tr50=P(.2)))[0], "e_tr0")
            self.assertEqual(R.pick(dict(e=P(30.), e_tr0=P(9.), e_tr50=P(6.)))[0], "e_tr50")
            k, _, s = R.pick(dict(e=P(30.), e_tr0=P(9.), e_tr50=P(16.)))
            self.assertEqual(k, "e_tr0"); self.assertAlmostEqual(s, 3 * 1.24)
        finally:
            R.selftest = saved


if __name__ == "__main__":
    unittest.main()
