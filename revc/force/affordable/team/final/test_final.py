"""Checks that the frozen snapshot is what it claims to be (simulation only).

T1  Snapshot sources match SOURCES.sha256 (taken at the copy, 18:06 EST).
T2  With every added law field at its default (relax=0, creep_ki=0) each
    snapshot is BIT-IDENTICAL to the frozen bench (lab.engine) on mode 4
    profiles: several development devices and materials, families 1, 3 (+1 gf
    change), 5 and 10, for the GM2804 cheap() profile and the leader drive with
    cell and tare. Tolerance: exact equality of every readout column.
T3  relax=1 on the snapshot reproduces learn's published development results
    (revc/out/affordable/team/learn/results/closed_candrelax_0_12.csv, learn
    build 203eabbf, bulletin 17:49/17:55) on devices 0-3, all six families:
    success identical and peak_N within 1e-9 relative.
T4  Reference wrapper is the frozen reference; conditions touch the right side.
T5  Condition fields land where NOMINATION.md says.
T6  Gated creep on sim_creep reproduces control's development file
    revc/out/affordable/team/control/gate_od0._0_1600.csv (control 17:44,
    build 590fea37, rigid leader, output_dry 0) on devices 0-2: success identical.
T7  Negative control for T2: relax=1 does change the family 3 trace (so T2's
    equality is not vacuous).
T8  Hand calculation for the runner's scoring (evaluate.compare): 4 devices,
    reference passes everything, candidate loses device 3 in Touch and gains
    nothing: Touch retention 3/4 = 0.75, mean (0.75 + 5) / 6 = 0.958333;
    one simulator exception makes the verdict INVALID and is counted once,
    separately from the task failure. Pair bootstrap of identical arrays is [1, 1].
T9  The runner's pinned build hashes are the current snapshot hashes.
T10 Auditor case: point estimate >= 0.90 with 95% lower bound < 0.90 is
    INCONCLUSIVE (protocol), point estimate < 0.90 is FAILS.
Not covered: other populations, other conditions, families 6-9.

Run: revc/force/affordable/team/run python3 -B -m unittest -v revc.force.affordable.team.final.test_final
"""
import csv, hashlib, unittest
from pathlib import Path
import numpy as np
from ... import lab
from ...approach import result as frozen_result
from ... import jobs as J
from .. import common as c
from . import bench as B, candidates as K

HERE = Path(__file__).resolve().parent
LEARN = c.OUT / "learn" / "results"


def result(q, k, engine):
    if k == 3:
        return J.adjustments({s: engine(q, 3, s) for s in (0, 1, -1)})
    return J.grade(k, engine(q, k), q.device.gap)


class Snapshot(unittest.TestCase):
    def test_t1_sources(self):
        for line in (HERE / "SOURCES.sha256").read_text().splitlines():
            h, name = line.split()
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), h, name)

    def test_t2_bit_identical(self):
        devs = c.devices("development", 6)[::2] + c.devices("development", 1, 5)
        for d in devs:
            leader = K._leader_drive(d)
            leader = leader.modify(law=dict(tare=K.free_air_tare(leader)))
            for name, q in (("cheap_gm28", c.cheap(d, "gm28")), ("leader", leader)):
                for k, ch in ((1, 0), (3, 1), (5, 0), (10, 0)):
                    a = lab.engine(q, k, ch)
                    for snap in B.SNAPSHOTS:
                        b = B.engine(B.wrap(q, snap), k, ch)
                        self.assertTrue(np.array_equal(np.asarray(a).view(float), np.asarray(b).view(float)),
                                        f"{snap} differs from frozen: device {d.index} {name} family {k}")

    def test_t3_relax_reproduces_learn(self):
        path = LEARN / "closed_candrelax_0_12.csv"
        if not path.is_file():
            self.skipTest("learn results absent")
        with open(path) as fh:
            rows = {(int(r["device"]), int(r["family"])): r for r in csv.DictReader(fh)}
        for d in c.devices("development", 4):
            q, eng = K.P_leader_relax(d, "rigid")
            for k in c.FAMILIES:
                r = result(q, k, eng)
                want = rows[(d.index, k)]
                self.assertEqual(int(r["success"]), int(want["success"]), (d.index, k))
                if want["peak_N"] not in ("", None) and "peak_N" in r:
                    self.assertAlmostEqual(float(r["peak_N"]), float(want["peak_N"]),
                                           delta=1e-9 * max(1., abs(float(want["peak_N"]))))

    def test_t4_reference_wrapper_is_frozen(self):
        d = c.devices("development", 1)[0]
        q, eng = K.reference(d, "rigid")
        self.assertIs(eng, lab.engine)
        self.assertEqual(q, lab.reference(d))   # rigid does not touch the reference
        q, _ = K.reference(d, "hinge4mN")
        self.assertEqual(q.world, dict(output_dry=.004))
        self.assertEqual(int(result(lab.reference(d), 1, lab.engine)["success"]),
                         int(frozen_result(lab.reference(d), 1)["success"]))

    def test_t5_conditions(self):
        d = c.devices("development", 5)[4]          # device 4 has generator presliding
        q, _ = K.P_leader_relax(d, "rigid")
        self.assertEqual((q.world["pre"], q.world["hard_share"]), (0., 0.))
        q0, _ = K.P_leader_relax(d, "bench")
        self.assertNotIn("pre", q0.world)
        qw, _ = K.P_leader_relax(d, "wear135")
        self.assertAlmostEqual(qw.world["dry"] / q0.world["dry"], 1.35)
        self.assertEqual(qw.law["coulomb"], q0.law["coulomb"])   # not re-identified
        qp, _ = K.P_priced(d, "bench")
        self.assertEqual((qp.world["guide_k"], qp.world["output_dry"], qp.law["guide"]), (60., 0., 60.))
        self.assertEqual(qp.law["spring"], 2000.)

    def test_t6_gated_creep_reproduces_control(self):
        path = c.OUT / "control" / "gate_od0._0_1600.csv"
        if not path.is_file():
            self.skipTest("control results absent")
        with open(path) as fh:
            rows = {(int(r["device"]), int(r["family"])): r for r in csv.DictReader(fh)}
        for d in c.devices("development", 3):
            q, eng = K.C_creep(d, "rigid")
            q = q.modify(world=dict(output_dry=0.))
            for k in c.FAMILIES:
                if (d.index, k) in rows:
                    self.assertEqual(int(result(q, k, eng)["success"]),
                                     int(float(rows[(d.index, k)]["success"])), (d.index, k))

    def test_t7_relax_changes_trace(self):
        d = c.devices("development", 1)[0]
        q, eng = K.P_leader_relax(d, "rigid")
        a = np.asarray(eng(q.modify(law=dict(relax=0.)), 3, 1)).view(float)
        b = np.asarray(eng(q, 3, 1)).view(float)
        self.assertFalse(np.array_equal(a, b))

    def test_t8_scoring_hand_calc(self):
        from . import evaluate as E
        rows = []
        for i in range(4):
            for k in E.FAMILIES:
                rows.append(dict(design="reference", condition="bench", device=i, family=k, success=1,
                                 exception="", trip=0, peak_N=.01))
                ok = 0 if (k == 1 and i == 3) else 1
                rows.append(dict(design="X", condition="bench", device=i, family=k, success=ok,
                                 exception="", trip=0, peak_N=.01))
        r = E.compare(rows, "X", "bench", 4, boot=False)
        self.assertAlmostEqual(r["families"]["1"]["retained"], .75)
        self.assertAlmostEqual(r["mean"], (0.75 + 5) / 6, places=12)
        self.assertEqual((r["families"]["1"]["losses"], r["families"]["1"]["gains"]), (1, 0))
        self.assertEqual(r["exceptions"], 0)
        rows[-1] = dict(rows[-1], success=0, exception="boom")
        r = E.compare(rows, "X", "bench", 4, boot=False)
        self.assertEqual(r["exceptions"], 1)
        self.assertTrue(r["verdict"].startswith("INVALID"))
        ones = {k: np.ones(8, int) for k in E.FAMILIES}
        self.assertEqual(E.pair_bootstrap(ones, ones, reps=50), (1., 1.))

    def test_t10_inconclusive_verdict(self):
        """Auditor case (2026-12-16). PROTOCOL.md: "Label a point estimate above
        90% with a lower bound below it inconclusive", so that case must be
        INCONCLUSIVE, not FAILS. 48 devices = 24 pairs; the reference passes every
        family on every device (48 >= 24, all supported).
        Hand calculation, case A: the candidate fails all six families on devices
        0, 2, ..., 10 (one device in each of 6 pairs): every family 42/48 = 0.875,
        mean 0.875 < 0.90 -> FAILS.
        Case B: fails all six families on devices 0, 2, 4, 6 (4 pairs): every
        family 44/48, mean 0.91667 >= 0.90. A pair resample draws X of the 4 bad
        pairs, X ~ Binomial(24, 1/6), mean retention 1 - X/48, below 0.90 when
        X >= 5 (P about 0.37), so the 2.5% bound is below 0.90 -> INCONCLUSIVE."""
        from . import evaluate as E
        n = 48

        def rows_for(lose):
            rows = []
            for i in range(n):
                for k in E.FAMILIES:
                    rows.append(dict(design="reference", condition="bench", device=i, family=k,
                                     success=1, exception="", trip=0, peak_N=.01))
                    rows.append(dict(design="X", condition="bench", device=i, family=k,
                                     success=0 if (i, k) in lose else 1, exception="", trip=0,
                                     peak_N=.01))
            return rows
        # Case A: lose every family on devices 0, 2, 4, 6, 8, 10 (6 pairs).
        lose = {(i, k) for i in range(0, 12, 2) for k in E.FAMILIES}
        r = E.compare(rows_for(lose), "X", "bench", n, boot=True)
        self.assertAlmostEqual(r["mean"], 42 / 48, places=12)   # 0.875 -> FAILS
        self.assertEqual(r["verdict"], "FAILS")
        lose = {(i, k) for i in range(0, 8, 2) for k in E.FAMILIES}   # case B: 4 pairs
        r = E.compare(rows_for(lose), "X", "bench", n, boot=True)
        self.assertAlmostEqual(r["mean"], 44 / 48, places=12)   # 0.91667 >= 0.9
        self.assertLess(r["ci95"][0], .9)
        self.assertTrue(r["verdict"].startswith("INCONCLUSIVE"), r["verdict"])

    def test_t9_pinned_builds(self):
        from . import evaluate as E
        self.assertEqual({s: B.build_hash(s) for s in B.SNAPSHOTS}, E.FROZEN_BUILDS)


if __name__ == "__main__":
    unittest.main()
