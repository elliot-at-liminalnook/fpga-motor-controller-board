"""Hand calculation vs simulation checks for the motors investigation.

Run: python3 -B -m unittest revc.force.affordable.team.motors.test_motors
(~20 s; light job). Tolerances are stated per test.
"""
import unittest
import numpy as np
from ...approach import result
from .. import common as c
from . import hand as H, drives as D, sweep as S

IDX = (2, 4, 5, 7, 11, 12)


def cases():
    return [c.devices("development", 1, i)[0] for i in IDX]


class Calculations(unittest.TestCase):
    def test_contact_referred_screen(self):
        # drives.summary() must equal the hand formulas to 1e-6 relative.
        rows = {r["drive"]: r for r in D.summary()}
        for name, (d, gap, usd, src) in D.catalogue().items():
            r = rows[name]
            self.assertAlmostEqual(r["reflected_kg"], H.reflected_mass(d.J, d.radius, d.ratio),
                                   delta=1e-4 + 1e-6 * r["reflected_kg"])
            self.assertAlmostEqual(r["newton_per_A"], H.newton_per_amp(d.kt, d.radius, d.ratio),
                                   delta=.01)

    def test_sensorless_band(self):
        # Even the GM2804 direct drive cannot hold +/-0.05 N on current alone:
        # band at 1 N = 0.0792 + 0.0417 = 0.121 N (calculation).
        self.assertAlmostEqual(H.friction_band(.0792, .0417, 1.), .1209, places=4)
        self.assertFalse(H.sensorless_hold_feasible(.0792, .0417))


class AgainstSimulation(unittest.TestCase):
    def test_capacity_trip(self):
        # Hand: GM2804 trips at 1.2 x 0.9 A = 1.08 A -> 12.22 N. Friction x16
        # needs 8.77 N (margin +3.4 N, no trip); x32 needs 13.04 N (margin
        # -0.8 N, trip). Simulation must agree on trip/no-trip for both.
        nA = .043 / .0038
        for scale, expect_trip in ((16., False), (32., True)):
            m = H.capacity_margin(nA, 1.08, 4.5, .0792 * scale, .0417 * scale)
            self.assertEqual(m < 0, expect_trip)
            w = dict(dry=.0792 * scale, per_load=.0417 * scale)
            trips = [result(S.make(k, world=w), 3)["trip"] for k in cases()[:3]]
            self.assertEqual(all(trips), expect_trip, (scale, trips))
            self.assertEqual(any(trips), expect_trip, (scale, trips))

    def test_self_locking(self):
        # Hand: back-driving stops at p >= 1. Tolerance: the simulated loss of
        # One-gram (all six fail, median ripple > 10 gf) must occur between
        # 0.5 p* and p*, and at 0.5 p* at least half must still pass. Gap: the
        # sim fails already at p = 0.9 because the remaining back-drive margin
        # (1 - p) * 4.5 N = 0.45 N is below the limit-cycle amplitude.
        p = H.self_locking_per_load()
        lo = [result(S.make(k, world=dict(per_load=.5 * p)), 3) for k in cases()]
        hi = [result(S.make(k, world=dict(per_load=p)), 3) for k in cases()]
        self.assertGreaterEqual(sum(d["success"] for d in lo), 3)
        self.assertEqual(sum(d["success"] for d in hi), 0)
        self.assertGreater(np.median([d["ripple_gf"] for d in hi]), 10.)

    def test_encoder_quantum(self):
        # Hand: 3.8 mm radius, 16384 counts -> 1.46 um; 1024 -> 23.3 um at the
        # contact. Sim: 1024 counts fails all six, 16384 passes at least four.
        self.assertAlmostEqual(H.count_at_contact(.0038, 16384) * 1e6, 1.457, places=3)
        self.assertAlmostEqual(H.count_at_contact(.0038, 1024) * 1e6, 23.32, places=2)
        fine = [result(S.make(k), 3)["success"] for k in cases()]
        coarse = [result(S.make(k, rig=dict(resolution=2 * np.pi / 1024)), 3)["success"]
                  for k in cases()]
        self.assertGreaterEqual(sum(fine), 4)
        self.assertEqual(sum(coarse), 0)
        # A 12-bit encoder on a 100:1 motor shaft at 3.6 mm: 0.055 um/count.
        self.assertAlmostEqual(H.count_motor_side(.0036, 100., 4096) * 1e6, .0552, places=3)

    def test_cogging_wells(self):
        # Hand: cogging stiffness A*84/mpr vs controller spring 16000 N/m.
        # GM2804 direct (mpr 3.8 mm): A = 0.5 N -> 11 kN/m (0.69 k*), A = 2 N ->
        # 44 kN/m (2.8 k*). Tolerance: pass >= 5/6 below 0.7 k*, <= 2/6 above
        # 2.5 k*. Gap: between 0.7 and 2.5 k* the outcome is device dependent
        # (A = 1 N, 1.4 k*: 4/6).
        k_star = 16000.
        for A, below in ((.5, True), (2., False)):
            ks = H.cogging_stiffness(A, 84., .0038)
            self.assertTrue(ks < .7 * k_star if below else ks > 2.5 * k_star)
            n = sum(result(S.make(k, rig=dict(harmonic=A)), 3)["success"] for k in cases())
            if below:
                self.assertGreaterEqual(n, 5)
            else:
                self.assertLessEqual(n, 2)
        # GM2804 + 5:1 capstan: cogging 0.947 N at mpr 0.76 mm -> 105 kN/m.
        d = D.catalogue()["gm28_cap5"][0]
        self.assertAlmostEqual(H.cogging_stiffness(.00072 / d.mpr, 84., d.mpr), 104709., delta=50.)

    def test_dither_must_reach_band(self):
        # Hand: with rigid stick (no presliding) a dither only keeps the rotor
        # sliding if its force amplitude reaches the static band. GM2804 with
        # friction x4: band at 4.5 N = 4*(0.0792 + 0.0417*4.5) = 1.07 N.
        # Prediction: 0.3 N (< band/3) no rescue (<= 2/6); 1.2 N (>= band)
        # rescue (>= 4/6). Gap: the rule ignores ripple, which limits light rotors.
        band = H.friction_band(.0792 * 4, .0417 * 4, 4.5)
        self.assertAlmostEqual(band, 1.067, places=3)
        w = dict(dry=.0792 * 4, per_load=.0417 * 4, pre=0., hard_share=0.)
        low = sum(result(S.make(k, world=w, dither=True, dither_N=.3), 3)["success"] for k in cases())
        high = sum(result(S.make(k, world=w, dither=True, dither_N=1.2), 3)["success"] for k in cases())
        self.assertLessEqual(low, 2)
        self.assertGreaterEqual(high, 4)

    def test_n20_capstan_reaches_ideal_motor_on_tune(self):
        # Hand rule (test_dither_must_reach_band): rigid stick is linearized when
        # the dither force reaches the band. N20 10:1 + 10:1 capstan band at
        # 4.5 N = 3.06 N (screen). With 3 N dither it should reach the ideal-
        # motor ceiling within one device on the tune population (13 devices
        # where the reference passes); without dither it should be well below.
        from .tune3 import ceiling
        from .candidates import dith
        row = {r["drive"]: r for r in D.summary()}["n20_10x10"]
        self.assertAlmostEqual(row["friction_at_4p5N"], 3.055, places=2)
        ok = [k for k in c.devices("tune", 24) if result(c.reference(k), 3)["success"]]
        ideal = sum(ceiling(24, "tune"))
        rigid = dict(pre=0., hard_share=0.)
        dith3 = sum(result(D.make(k, "n20_10x10", world=rigid, after=dith(k, "n20_10x10", 3.)), 3)["success"]
                    for k in ok)
        bare = sum(result(D.make(k, "n20_10x10", world=rigid), 3)["success"] for k in ok)
        self.assertGreaterEqual(dith3, ideal - 1)
        self.assertLessEqual(bare, ideal - 3)

    def test_geared_dither_band_rule(self):
        # Same hand rule on a geared drive whose band exceeds the load: FIT0483
        # model with a motor-shaft 12-bit encoder, band at 4.5 N = 2.82 + 0.667
        # * 4.5 = 5.82 N (calculation). Rigid stick. Dither 3 N (0.5 band) must
        # not rescue (<= 1/6); 8 N (1.4 band) must (>= 4/6).
        from .candidates import dith
        band = {r["drive"]: r for r in D.summary()}["micro"]["friction_at_4p5N"]
        self.assertAlmostEqual(band, 5.82, places=1)
        rigid = dict(pre=0., hard_share=0.)
        n = {f: sum(result(D.make(k, "micro", motor_counts=4096, world=rigid,
                                  after=dith(k, "micro", f)), 3)["success"] for k in cases())
             for f in (3., 8.)}
        self.assertLessEqual(n[3.], 1)
        self.assertGreaterEqual(n[8.], 4)

    def test_hot_winding_costs_heat_not_control(self):
        # Hand: GM2804 at the 0.9 A limit with R x1.8 needs 0.9*(4.5*1.8+0.21)
        # = 7.48 V < 10 V bus, so the current loop never saturates and the
        # scorecard should not change with the controller left at cold R.
        from .hand import voltage_headroom
        from . import sweep as S
        q = S.make(c.devices("development", 1)[0])
        w = q.world
        self.assertGreater(voltage_headroom(q.law["max_I"], w["r"], w["feed"], w["bus"], 1.8), 2.)
        cs = c.devices("development", 4)
        cold, _ = c.scorecard(lambda k: S.make(k, calibrated=False), cs)
        hot, _ = c.scorecard(lambda k: S.make(k, world=dict(r=w["r"] * 1.8), calibrated=False), cs)
        self.assertEqual({k: sum(v) for k, v in cold.items()}, {k: sum(v) for k, v in hot.items()})

    def test_stock_geared_encoder_suffices_with_band_dither(self):
        # Hand: the band rule (dither >= ~1.4 band) predicts the FIT0483 with its
        # STOCK 14-count-per-motor-turn encoder (16.2 um at the contact, from the
        # screen) passes One gram under rigid stick with an 8 N dither and fails
        # without. The direct-drive encoder floor (test_encoder_quantum: 23 um ->
        # 0/6) does NOT carry over; that gap is unexplained (see MOTORS.md 5).
        from .candidates import dith
        row = {r["drive"]: r for r in D.summary()}["micro"]
        self.assertAlmostEqual(row["count_um"], 16.2, places=0)
        rigid = dict(pre=0., hard_share=0.)
        with_d = sum(result(D.make(k, "micro", world=rigid, after=dith(k, "micro", 8.)), 3)["success"]
                     for k in cases())
        without = sum(result(D.make(k, "micro", world=rigid), 3)["success"] for k in cases())
        self.assertGreaterEqual(with_d, 4)
        self.assertLessEqual(without, 1)

    def test_dither_frequency_ripple(self):
        # Hand: ripple ~ F/(m w^2) -> 60 Hz leaves (239/60)^2 = 15.9 x the ripple of
        # 239 Hz. Tolerance: a factor of 3 either way (the effective contact
        # stiffness and the cable resonance are not in the hand model). Also the
        # 60 Hz dither must lose One gram (ripple far above the 2 gf limit).
        import numpy as np
        from .candidates import dith
        from .hand import dither_ripple_ratio
        from .probe3 import detail
        rigid = dict(pre=0., hard_share=0.)
        out = {f: [detail(D.make(k, "micro", world=rigid, after=dith(k, "micro", 8., f))) for k in cases()]
               for f in (60., 239.)}
        ratio = np.median([x[3] for x in out[60.]]) / np.median([x[3] for x in out[239.]])
        pred = dither_ripple_ratio(60., 239.)
        self.assertGreater(ratio, pred / 3)
        self.assertLess(ratio, pred * 3)
        self.assertEqual(sum(x[0] for x in out[60.]), 0)

    def test_creep_term_needs_fine_encoder(self):
        # Hand: the control investigator's creep term integrates the velocity
        # correction a second time, so encoder quantization noise accumulates.
        # Stock FIT0483: 16.2 um per count at the contact; with a 12-bit motor-
        # shaft encoder 16.2 * 14 / 4096 = 0.055 um. Prediction: with creep on,
        # the motor-shaft version keeps >= 3 more of the 13 tune reference
        # One-gram successes than the stock encoder (sim: 10 vs 3), rigid stick.
        # Depends on team/control/bench (another investigator's copy).
        from ..control import bench, scan
        from .creep_check import CONFIGS
        cs = c.devices("tune", 24)
        ref, _ = c.scorecard(c.reference, cs, families=(3,))
        cs = [k for k, s in zip(cs, ref[3]) if s]
        self.assertEqual(len(cs), 13)
        def kept(name):
            mk = CONFIGS[name]
            r = scan.card(lambda k: bench.wrap(mk(k).modify(world=dict(pre=0., hard_share=0.)))
                          .modify(law=dict(creep_ki=1600., creep_max=.001)), cs, families=(3,))
            self.assertFalse(any("error" in x for x in r))
            return sum(int(x["success"]) for x in r)
        stock, fine = kept("FIT0483 stock dither 8 N"), kept("FIT0483 + motor-shaft enc dither 8 N")
        self.assertGreaterEqual(fine - stock, 3)

    def test_creep_wear_needs_dither_resizing(self):
        # Hand: N20 capstan band at 4.5 N = 3.06 N (screen); at wear x1.35 it is
        # 4.13 N, so a 3 N dither is 0.73 x band (< 1: stick returns) and One gram
        # should collapse; re-sizing the dither to 3 N x 1.35 and re-identifying the
        # friction constants keeps the ratio at 0.98 and should restore it.
        # Prediction: old <= 4 of 10 dev reference successes, re-sized >= 8.
        from . import creep_tune as T
        rows = {r["variant"]: r["kept"] for r in T.wear(24, "development", scales=(1.35,), save=False)}
        self.assertLessEqual(rows["old dither, old constants"], 4)
        self.assertGreaterEqual(rows["dither x s, re-identified"], 8)

    def test_dither_margin_sets_wear_tolerance(self):
        from .candidates import dith
        # Hand: with old constants the leader tolerates wear up to dither/band.
        # 4 N / 3.06 N = 1.31 -> wear x1.25 kept, x1.5 lost. Prediction on dev
        # (10 One-gram reference successes): x1.25 >= 8, x1.5 <= 4.
        from . import creep_tune as T
        ok = T.ref_ok("development")
        w0 = D.make(ok[0], "n20_10x10").world
        def kept(s):
            w = dict(dry=w0["dry"] * s, per_load=w0["per_load"] * s, pre=0., hard_share=0.)
            from ..control import bench, scan
            r = scan.card(lambda k: bench.wrap(D.make(k, "n20_10x10", world=w, calibrated=False,
                                                      after=dith(k, "n20_10x10", 4.)))
                          .modify(law=dict(creep_ki=1600., creep_max=.001)), ok, families=(3,))
            self.assertFalse(any("error" in x for x in r))
            return sum(int(x["success"]) for x in r)
        self.assertAlmostEqual(4. / {r["drive"]: r for r in D.summary()}["n20_10x10"]["friction_at_4p5N"], 1.31, places=2)
        self.assertGreaterEqual(kept(1.25), 8)
        self.assertLessEqual(kept(1.5), 4)


if __name__ == "__main__":
    unittest.main()
