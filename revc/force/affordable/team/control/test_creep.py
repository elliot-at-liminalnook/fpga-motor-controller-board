"""Hand calculation vs simulation for the type-2 creep term.

Hand calculation (single-integrator force loop on a relaxing object):
mode 4 commands a contact-side velocity move = omega*comp*e, where comp is
the controller's nominal compliance at 4.5 N (motion.inc formula) and e the
force error. In a slow steady relaxation the loop must keep moving, so
e = move/(omega*comp): a lag set by how fast the object relaxes. As the
relaxation slows between the one-gram windows the lag shrinks (0.57 -> 0.17
gf on device 2), which reads as a 0.4 gf step error (limit 0.25 gf).

Checks (GM2804 model, development devices 2, 18, 26, all 'delayed'):
1. creep_ki = 0: measured window error matches move/(omega*comp) within
   10 % + 0.03 gf in each of the three windows (observed within ~7 %).
2. creep_ki = 1600: the change of the error between the pre-step window and
   the step window shrinks (type-2 action removes the ramp lag).
Does not cover: other materials, geared drives, transfer devices.
"""
import unittest
import numpy as np
from .. import common
from ... import jobs as j
from . import bench

GF = .00980665


def windows(ki, dev):
    c = common.devices("development", dev + 1)[dev]
    q = bench.wrap(common.cheap(c, "gm28")).modify(law=dict(creep_ki=ki, creep_max=.001))
    L, F = q.law, 4.5
    comp = (1 / np.sqrt(L["spring"] ** 2 + 2 * L["spring_curve"] * F) + .5 * .0011 / np.sqrt(F)
            + .014 / (1 + (F / .012) ** 2) + .000055)
    y = bench.engine(q, 3, 0)
    out = []
    for end in (j.BASE, j.BASE + j.PULSE, j.BASE + 2 * j.PULSE):
        sl = slice(end - j.W, end)
        e = float(np.mean(y.request[sl] - y.estimated[sl]))
        pred = float(np.mean(y.desired_v[sl])) / (L["omega"] * comp)
        out.append((e, pred))
    return out


class Creep(unittest.TestCase):
    def test_lag_matches_hand(self):
        for dev in (2, 18, 26):
            for e, pred in windows(0., dev):
                self.assertLess(abs(e - pred), .1 * abs(pred) + .03 * GF, (dev, e / GF, pred / GF))

    def test_type2_shrinks_window_drift(self):
        for dev in (2, 18, 26):
            a = windows(0., dev); b = windows(1600., dev)
            da = abs(a[1][0] - a[0][0]); db = abs(b[1][0] - b[0][0])
            self.assertLess(db, da, (dev, da / GF, db / GF))



class Gate(unittest.TestCase):
    """Regression (simulation, known answers from 17:44 run, gate_od.005_*.csv):
    adversary candidate with a 5 mN output-hinge friction. Without creep the
    delayed objects 2 and 18 fail one-gram; gated creep passes them and keeps
    the hard object 13 passing. Hand rule for the gate: delayed objects need
    0.37-0.45 mm/s of commanded motion early in the plateau (see test above),
    above the 0.2 mm/s gate; hunting averages near zero."""
    def test_gate(self):
        from ..adversary import attack as A
        from . import scan
        for dev, want0, want1 in ((2, 0, 1), (18, 0, 1), (13, 1, 1)):
            d = common.devices("development", dev + 1)[dev]
            q = A.ASSEMBLED["n20cap_rigid"](d).modify(rig=A.SENSOR["phidgets3132"])
            q = q.modify(law=dict(tare=A.free_air_tare(q)))
            q = bench.wrap(q).modify(world=dict(output_dry=.005))
            for ki, want in ((0., want0), (1600., want1)):
                r = scan.family(q.modify(law=dict(creep_ki=ki, creep_max=.001, creep_vfc=1.5,
                                                  creep_vmin=.0002)), 3)
                self.assertEqual(int(r["success"]), want, (dev, ki, r["relative_gf"]))


class GateSignal(unittest.TestCase):
    """Hand calculation for the gate threshold. A delayed object that leaves a
    0.57 gf lag (device 2, test above) needs move = omega*comp*e
    = 95 /s * 0.678 mm/N * 0.57 gf = 0.36 mm/s of steady commanded motion.
    Check (adversary candidate, 5 mN hinge friction, creep off): the median
    of the 1.5 Hz low-pass of the commanded motion over the steady hold is
    within x0.5..x2.5 of 0.36 mm/s on delayed devices 2, 18, 26 (observed
    0.39-0.43), and below half the 0.2 mm/s gate on non-relaxing hard and
    index devices 13, 11 (observed 0.02-0.04). Does not cover: other
    materials, transfer devices; wu_b objects (0.7 mm/s) also open the gate."""
    def signal(self, dev):
        from ..adversary import attack as A
        d = common.devices("development", dev + 1)[dev]
        q = A.ASSEMBLED["n20cap_rigid"](d).modify(rig=A.SENSOR["phidgets3132"])
        q = q.modify(law=dict(tare=A.free_air_tare(q)))
        y = bench.engine(bench.wrap(q).modify(world=dict(output_dry=.005)), 3, 0)
        v, r = np.asarray(y.desired_v), np.asarray(y.request)
        k0 = j.BASE - 1
        while k0 > 0 and abs(r[k0] - r[j.BASE - 1]) <= .02 and r[k0] >= .5:
            k0 -= 1
        a = -np.expm1(-2 * np.pi * 1.5 / 20000.)
        lp, acc = [], 0.
        for x in v[k0:j.BASE + 2 * j.PULSE]:
            acc += a * (x - acc); lp.append(acc)
        return float(np.median(np.abs(lp)))

    def test_gate_signal(self):
        hand = 95. * .000678 * .57 * GF
        self.assertAlmostEqual(hand, .00036, delta=.00001)
        for dev in (2, 18, 26):
            m = self.signal(dev)
            self.assertTrue(.5 * hand < m < 2.5 * hand, (dev, m))
            self.assertGreater(m, .0002)
        for dev in (13, 11):
            self.assertLess(self.signal(dev), .0001, dev)


if __name__ == "__main__":
    unittest.main()
