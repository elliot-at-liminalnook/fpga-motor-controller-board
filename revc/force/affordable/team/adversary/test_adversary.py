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


class ContactLocation(unittest.TestCase):
    """Calc: joint-torque sensing reads F*(1 + d/35 mm). At d = 1 mm the
    Hold loop settles at 1 N/(1 + 1/35) -> mean error -0.0278 N (limit 0.02).
    Tolerance 15%. A tip cell (offcenter 0) is unaffected; a location estimate
    within 0.5 mm restores Hold."""

    def test_joint_torque_location_error(self):
        from . import geometry as G
        d = dev1()
        q = c.cheap(d).modify(rig=dict(offcenter=1. / G.LEVER_MM))
        r = G.family(q, 4, 1.)
        want = 1. / (1. + 1. / 35.) - 1.
        self.assertEqual(r["success"], 0)
        self.assertAlmostEqual(r["hold_mean_N"], want, delta=.15 * abs(want))
        self.assertEqual(G.family(c.cheap(d), 4, 3.)["success"], 1)
        fixed = q.modify(law=dict(load_scale=35. / (35. + 3. + .5)))
        self.assertEqual(G.family(fixed, 4, 3.)["success"], 1)


class CantileverLocation(unittest.TestCase):
    """Calc check by independent numeric integration (no bench): a cantilever
    read at x_m with load at a >= x_m deflects F x_m^2 (3a - x_m)/(6EI), so the
    reading changes 3/(3a - x_m) per unit a: 15%/mm at a = x_m = 10 mm.
    Tolerance 1% relative."""

    def test_sensitivity(self):
        def deflection(a, xm, n=20000):
            x = np.linspace(0., xm, n)
            M = np.where(x < a, a - x, 0.)          # moment per unit F/EI
            slope = np.concatenate(([0.], np.cumsum((M[1:] + M[:-1]) / 2 * np.diff(x))))
            return float(np.sum((slope[1:] + slope[:-1]) / 2 * np.diff(x)))
        a, xm, h = 10., 10., 1e-3
        d0 = deflection(a, xm)
        self.assertAlmostEqual(d0, xm**2 * (3 * a - xm) / 6, delta=.01 * d0)
        sens = (deflection(a + h, xm) - deflection(a - h, xm)) / (2 * h) / d0
        self.assertAlmostEqual(sens, 3 / (3 * a - xm), delta=.01 * sens)
        self.assertAlmostEqual(sens, .15, delta=.0015)


class DelayedMaterial(unittest.TestCase):
    """Known answer (sim): on the relaxing 'delayed' material the reference
    passes One gram and the cheap mode-4 finger fails by step error (0.31-0.52
    gf on 6 of 6 transfer devices; limit 0.25 gf). Development device 2 is
    'delayed' and shows the same split."""

    def test_delayed_one_gram(self):
        d = c.devices("development", 3)[2]
        self.assertEqual(d.material, "delayed")
        r, a = c.family(c.reference(d), 3), c.family(c.cheap(d), 3)
        self.assertEqual((r["success"], a["success"]), (1, 0))
        self.assertGreater(a["relative_gf"], .25)
        self.assertLess(r["relative_gf"], .1)


class WearBestCandidate(unittest.TestCase):
    """Known answer (sim): N20 10:1 + 10:1 capstan (motors model, rigid stick,
    dither 3 N) with a Phidgets-like cell passes One gram on development
    device 3. Plant friction x1.5 with old constants fails it; re-identified
    friction plus dither x1.5 restores it. 48 transfer devices: One gram
    retention 68% -> 12% -> 68%."""

    def test_wear_and_repair(self):
        d = c.devices("development", 4)[3]
        def make(flags):
            q = A.ASSEMBLED["n20cap_rigid"](d).modify(rig=A.SENSOR["phidgets3132"])
            q = q.modify(law=dict(tare=A.free_air_tare(q)))
            if "wear" in flags:
                q = q.modify(world=dict(dry=q.world["dry"] * 1.5, per_load=q.world["per_load"] * 1.5))
            if "repair" in flags:
                q = q.modify(law=dict(coulomb=q.world["dry"], traction=q.world["per_load"],
                                      dither=min(q.law["dither"] * 1.5, .95 * q.law["max_I"])))
            return q
        self.assertEqual(c.family(make(()), 3)["success"], 1)
        self.assertEqual(c.family(make(("wear",)), 3)["success"], 0)
        self.assertEqual(c.family(make(("wear", "repair")), 3)["success"], 1)


class ExceptionsAreNotFailures(unittest.TestCase):
    """Planted violation: an invalid rig (latency beyond the bench limit of
    100 ticks) raises in the simulator. common.scorecard scores that as six
    ordinary failures; strict_scorecard must report six errors."""

    def test_errors_counted(self):
        bad = lambda d: c.cheap(d).modify(rig=dict(latency=1000))
        out, rows, errors = A.strict_scorecard(bad, [dev0()])
        self.assertEqual(errors, 6)
        self.assertTrue(all(r["error"] for r in rows))
        shared, _ = c.scorecard(bad, [dev0()])
        self.assertEqual(sum(sum(v) for v in shared.values()), 0)  # silent in the shared helper


class CreepTermWearCliff(unittest.TestCase):
    """Control's type-2 creep term on the leading N20 capstan design (dev
    device 3, 'index' material, One gram). Nominal passes; 20% more gear
    friction (law not re-identified) sticks the gear and the step error
    jumps to ~0.6 gf (fail); a 1.35x dither restores it. Calc: band 3.1 N
    (motors) x1.2 = 3.7 N > 3 N dither; 4.05 N dither > 3.7 N."""

    def run3(self, variant):
        from ..control import bench as CB
        from ..wild.trim import result
        from . import creep as C
        d = c.devices("development", 4)[3]
        q = CB.wrap(C.frozen_candidate(d, variant)).modify(law=C.CREEP)
        return result(q, 3, CB.engine)

    def test_cliff(self):
        self.assertEqual(self.run3("base")["success"], 1)
        worn = self.run3("wear1.2")
        self.assertEqual(worn["success"], 0)
        self.assertGreater(worn["relative_gf"], .4)
        self.assertEqual(self.run3("dith1.35w1.2")["success"], 1)


class CreepTermLatency(unittest.TestCase):
    """Late force readings with the creep term (dev device 4, 'thin', One
    gram): 1 ms added latency passes, 5 ms fails with a step error above
    0.4 gf. The plain gm28 bench tolerated 5 ms (SensorSweep)."""

    def test_latency(self):
        from ..control import bench as CB
        from ..wild.trim import result
        from . import creep as C
        d = c.devices("development", 5)[4]
        run = lambda v: result(CB.wrap(C.frozen_candidate(d, v)).modify(law=C.CREEP), 3, CB.engine)
        self.assertEqual(run("lat1ms")["success"], 1)
        late = run("lat5ms")
        self.assertEqual(late["success"], 0)
        self.assertGreater(late["relative_gf"], .4)


class RelaxPredictorWear(unittest.TestCase):
    """learn's relaxation predictor with a 4.05 N dither on the leader (dev
    device 4, 'thin', One gram): passes new and at gear friction x1.5, fails
    at x2 with a step error above 0.4 gf. Calc: band 3.06 N (motors) x2 =
    6.1 N = 1.5x the dither; x1.5 = 4.6 N = 1.13x, which the predictor still
    tolerates in this bench (no hand model of how much stick it absorbs)."""

    def test_wear(self):
        from ..learn import bench as LB
        from ..wild.trim import result
        from . import creep as C
        d = c.devices("development", 5)[4]
        run = lambda v: result(LB.wrap(C.frozen_candidate(d, v)).modify(law=dict(relax=1.)), 3, LB.engine)
        self.assertEqual(run("dith1.35")["success"], 1)
        self.assertEqual(run("dith1.35w1.5")["success"], 1)
        worn = run("dith1.35w2")
        self.assertEqual(worn["success"], 0)
        self.assertGreater(worn["relative_gf"], .4)


class PricedMechanicsFragileWear(unittest.TestCase):
    """Priced leader mechanics (2 kN/m linear spring, 60 N/m flexure, 4.05 N
    dither, relax=1) on dev device 5 ('hard'): Fragile passes new (peak
    ~0.112 N) and fails at gear friction x1.5 (peak ~0.118 N). On a hard
    object the first-contact overshoot grows with the stick band. No hand
    model of the overshoot; tolerance on the peaks is 3 mN."""

    def test_fragile(self):
        from ..learn import bench as LB
        from ..wild.trim import result
        from . import priced as P
        d = c.devices("development", 6)[5]
        new = result(P.make("k2000_p60_d4")(d), 2, LB.engine)
        worn = result(P.make("k2000_p60_d4_w1.5")(d), 2, LB.engine)
        self.assertEqual((new["success"], worn["success"]), (1, 0))
        self.assertAlmostEqual(new["peak_N"], .112, delta=.003)
        self.assertAlmostEqual(worn["peak_N"], .118, delta=.003)
