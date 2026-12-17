"""Checks for freeze v2 (simulation only).

T1  Vendored files hash to VENDOR.sha256 (vendored column), so later edits by
    investigators to team/spread, calib, calib2, face, manip2 cannot change v2.
T2  V1 arm BIT-IDENTICAL to v1 P_priced: same profile (law, rig, world) and
    identical readout columns (actual, sensed) on families 1, 3 (+1 gf), 5, 10
    for development devices 0 and 3, bench and wear135.
T3  Spread draws deterministic: same device -> identical draw on repeat and
    independent of the face; different devices -> different draws; the V2
    profile is identical when built twice.
T4  Calibration reads no hidden truth into the law: the law constants that differ
    from the nominal design finished on the same plant are a subset of
    {load_scale, coulomb, traction, tare}; traction is one of the three
    self-test settings (nominal, 0, half nominal); coulomb and load_scale equal
    the procedure outputs (breakaway, station gain) recomputed independently;
    no law key equals a hidden plant friction value. Honesty tripwire: every
    hidden-field read made while building V2 is in the allow-list of
    plant-side reads (spread generator, face spread, station noise seeds,
    spring/bench plumbing), as the 19:25 audit recorded.
T5  V2_priced_refface on 'bench' equals calib2's recipes.build(..., 'sel')
    profile exactly (the integration did not change the investigator recipe).
T6  wear135 is applied after commissioning: law constants except tare equal the
    bench ones; plant dry and per_load are 1.35 x bench.
T7  Hand calculation, face: membrane drum k_s = 104 N/m (face 19:08, calc) within 5 %;
    gap 0.25 mm; ramp 0.35 mm.
T8  Seed derivation: sha256('final2-'+commit) differs from the v1 seed and every
    jobs.POP seed for HEAD; and the v1 derivation for the same commit differs.
T9  Station blind to the test object (auditor 19:40): swapping every
    test-object contact field (pad, power, relaxation) leaves the deployed law
    unchanged; calib2's station view (station_object=None) is shown to change it.
Not covered: the final population, transfer, physical validity of the face model.

Run: revc/force/affordable/team/run python3 -B -m unittest -v revc.force.affordable.team.final2.test_final2
"""
import hashlib, inspect, subprocess, unittest
from dataclasses import replace
from pathlib import Path
import numpy as np
from ... import jobs as J
from .. import common as c
from ..adversary import honesty as H
from ..final import candidates as K1, evaluate as E1
from . import candidates as C, v_arms as A, v_recipes as R, v_faces as F, evaluate as E2

HERE = Path(__file__).resolve().parent
DEV = c.devices("development", 4)


def readout(q, k, engine):
    if k == 3:
        return [engine(q, 3, s) for s in (0, 1, -1)]
    return [engine(q, k)]


class V2(unittest.TestCase):
    def test_t1_vendored(self):
        for line in (HERE / "VENDOR.sha256").read_text().splitlines():
            if line.startswith("#"):
                continue
            orig, oh, name, vh = line.split()
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), vh, name)

    def test_t2_v1_bit_identical(self):
        for d in (DEV[0], DEV[3]):
            for cnd in ("bench", "wear135"):
                a, ea = C.V1_P_priced(d, cnd)
                b, eb = K1.P_priced(d, cnd)
                self.assertEqual((a.law, a.rig, a.world), (b.law, b.rig, b.world))
                for k in (1, 3, 5, 10):
                    for ya, yb in zip(readout(a, k, ea), readout(b, k, eb)):
                        self.assertTrue(np.array_equal(ya.actual, yb.actual))
                        self.assertTrue(np.array_equal(ya.sensed, yb.sensed))

    def test_t3_spread_deterministic(self):
        d0, d1 = DEV[0], DEV[1]
        w1 = A.draw(d0, C.nominal(d0)); w2 = A.draw(d0, C.nominal(d0))
        self.assertEqual(w1, w2)
        wf = A.draw(d0, C.nominal(d0, face=False))
        self.assertEqual(w1, wf)            # face fields are not spread fields
        self.assertNotEqual(w1, A.draw(d1, C.nominal(d1)))
        a, _ = C.V2_priced(d0); b, _ = C.V2_priced(d0)
        self.assertEqual((a.law, a.rig, a.world), (b.law, b.rig, b.world))

    def test_t4_no_hidden_truth(self):
        for d in DEV[:3]:
            for drv, face in ((C.n20_drive, True), (C.fit_drive, True)):
                q0 = C.nominal(d, drv, face)
                q, law, info = C.commission(d, q0)
                dep = A.finish(q, law)
                nom = A.finish(q, {})
                diff = {k for k in set(dep.law) | set(nom.law) if dep.law.get(k) != nom.law.get(k)}
                self.assertLessEqual(diff, {"load_scale", "coulomb", "traction"})
                tr0 = q0.law["traction"]
                self.assertIn(dep.law["traction"], (tr0, 0., .5 * tr0))
                ls = A.station_gain(q.modify(world=C.STATION_OBJECT), np.random.default_rng(d.index))[0]
                cou = A.coulomb_from(A.breakaway(q), q)[0]
                self.assertEqual(dep.law["load_scale"], ls)
                self.assertEqual(dep.law["coulomb"], cou)
                w = q.device.world | q.world
                for k in ("dry", "per_load", "kt", "viscous"):
                    if k in w:
                        self.assertNotIn(w[k], [v for kk, v in dep.law.items()
                                                if kk in ("coulomb", "traction", "kt", "drag")], k)
        allowed = {"bench.py:73", "bench.py:74", "bench.py:147", "spring.py:14", "v_arms.py:74",
                   "v_faces.py:265", "v_truth.py:45"}
        src, start = inspect.getsourcelines(C.commission)
        allowed |= {f"candidates.py:{start + i}" for i, l in enumerate(src) if "case.index" in l}
        # final2 device_face: seed/index key of the per-unit face spread (plant side)
        src, start = inspect.getsourcelines(C.device_face)
        allowed |= {f"candidates.py:{start + i}" for i, l in enumerate(src) if "case.seed" in l}
        for name in ("V2_priced_profile", "V2_fit0483_profile", "V2_priced_refface_profile"):
            reads = H.audit(getattr(C, name), DEV[0])
            seen = {w for v in reads.values() for w in v}
            self.assertLessEqual(seen, allowed, name)

    def test_t5_equals_calib2_sel(self):
        for d in DEV[:2]:
            out, _ = R.build(d, which=("sel",))
            # station_object=None: calib2's station view (inherits the test object), T9
            a, _ = C.calibrated(d, "bench", C.n20_drive, False, station_object=None)
            s = out["sel"]
            self.assertEqual((a.law, a.rig, a.world), (s.law, s.rig, s.world))

    def test_t6_wear_after_commissioning(self):
        d = DEV[0]
        b, _ = C.V2_priced(d, "bench"); w, _ = C.V2_priced(d, "wear135")
        strip = lambda p: {k: v for k, v in p.law.items() if k != "tare"}
        self.assertEqual(strip(b), strip(w))
        for k in ("dry", "per_load"):
            self.assertAlmostEqual(w.world[k], 1.35 * b.world[k], places=12)

    def test_t7_face_hand_calc(self):
        f = F.FACES[C.FACE]
        self.assertAlmostEqual(f["face_spring"] / 104., 1., delta=.05)
        self.assertAlmostEqual(f["face_knee"], 2.5e-4, places=9)
        self.assertAlmostEqual(f["face_ramp"], 3.5e-4, places=9)

    def test_t8_seed(self):
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        _, s2 = E2.seed_from(head)
        _, s1 = E1.seed_from(head)
        self.assertNotEqual(s2, s1)
        self.assertNotEqual(s2, E2.V1_SEED)
        self.assertNotIn(s2, J.POP.values())

    def test_t9_station_blind_to_test_object(self):
        # Auditor 2026-12-16: the station procedures must not see the test object.
        # Replace every test-object contact field of the case with another
        # material's (wu_a/delayed/hard/thin, incl. relaxation) and require the
        # deployed law to be identical. Planted violation: calib2's station view
        # (station_object=None) must change the law for the same swap, so the
        # test is shown to catch the leak it guards against.
        obj = ("pad", "power", "g1", "g2", "g3", "t1", "t2", "t3")
        donors = [c.devices("development", 8)[k] for k in (0, 2, 5, 4)]
        caught = False
        for d in DEV[:2]:
            base, _ = C.V2_priced(d)
            for o in donors:
                w = {k: v for k, v in d.world.items() if k not in obj} | {
                    k: o.world[k] for k in obj if k in o.world}
                d2 = replace(d, world=w)
                swap, _ = C.V2_priced(d2)
                self.assertEqual(base.law, swap.law, (d.index, o.material))
                leak_a, _ = C.calibrated(d, "bench", C.n20_drive, True, station_object=None)
                leak_b, _ = C.calibrated(d2, "bench", C.n20_drive, True, station_object=None)
                caught |= leak_a.law != leak_b.law
        self.assertTrue(caught, "planted violation (calib2 station view) not detected")


if __name__ == "__main__":
    unittest.main()
