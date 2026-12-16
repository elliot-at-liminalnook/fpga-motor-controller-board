"""Hand calculations and regression checks for the bench audit (python3 -B -m unittest).

python3 -B -m unittest revc.force.affordable.team.simaudit.test_bench
"""
import unittest
import numpy as np
from .. import common as C
from ... import lab, jobs as j, motors
from ...approach import result


class BenchAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev = C.devices("development", 4)

    def test_contact_referred_constants(self):
        """Hand: FIT0483-like N20 100:1 (motors.cheap): NA = kt*ratio/radius = 90.36 N/A,
        reflected mass J*(ratio/radius)^2 = 3.858 kg (+0.010 kg finger in the law),
        one encoder count at the tip = 2*pi/1400*3.6 mm = 16.16 um. Tolerance 0.5 %."""
        q = C.cheap(self.dev[0], "micro")
        d = motors.drives()["micro"]
        self.assertAlmostEqual(q.law["newton_A"] / 90.36, 1, delta=.005)
        self.assertAlmostEqual((q.law["mass"] - .010) / 3.858, 1, delta=.005)
        self.assertAlmostEqual(d.resolution * d.radius / 16.16e-6, 1, delta=.005)

    def test_controller_friction_equals_plant(self):
        """Issue 1: the law's friction constants are the plant's own values (no unit variation)."""
        q = C.cheap(self.dev[0], "micro")
        self.assertEqual(q.law["coulomb"], q.world["dry"])
        self.assertEqual(q.law["traction"], q.world["per_load"])
        self.assertEqual(q.law["drag"], q.world["viscous"])

    def test_energy_balance(self):
        """Calculation: source - work - heat - loss - stored = 0 up to rounding. Tolerance 1e-6 of source."""
        for motor in ("micro", "gm28"):
            for k in (1, 4):
                y = lab.engine(C.cheap(self.dev[1], motor), k)
                r = y.source - y.work - y.heat - y.loss - y.energy
                self.assertLess(np.max(np.abs(r)) / max(np.max(np.abs(y.source)), 1e-9), 1e-6)

    def test_refinement_keeps_outcomes(self):
        """Numerical: refine x2 keeps touch/hold outcomes and moves touch tail < 0.4 gf, hold peak < 12 mN
        (bounds from the 8-device sweep: 0.38 gf and 9.4 mN worst)."""
        for c in self.dev[:2]:
            a = C.cheap(c, "micro"); b = a.modify(world=dict(refine=2))
            for k, key, tol in ((1, "tail_worst_gf", .4), (4, "hold_peak_N", .012)):
                da = j.grade(k, lab.engine(a, k), c.gap); db = j.grade(k, lab.engine(b, k), c.gap)
                self.assertEqual(da["success"], db["success"])
                self.assertLess(abs(da[key] - db[key]), tol)

    def test_dither_needs_rigid_stick(self):
        """Regression of the presliding finding on device 3: dither passes one-gram with rigid
        stick (pre 0) and fails with 20 um Maxwell-slip presliding (ripple > 2 gf)."""
        c = self.dev[3]
        rigid = result(C.cheap(c, "micro", dither=True).modify(world=dict(pre=0., hard_share=0.)), 3)
        soft = result(C.cheap(c, "micro", dither=True).modify(world=dict(pre=2e-5, hard_share=0.)), 3)
        self.assertEqual(rigid["success"], 1)
        self.assertEqual(soft["success"], 0)
        self.assertGreater(soft["ripple_gf"], 2.)


if __name__ == "__main__":
    unittest.main()


class SubstepFloor(unittest.TestCase):
    def test_one_substep_per_frame_is_unconverged(self):
        """Hand: the face plate (about 6e-5 kg) on the engaged backing (24 kN/m) plus a hard object
        (14 kN/m) has omega = sqrt(38e3/6e-5) = 2.5e4 rad/s, so omega*h = 1.26 at h = 50 us (one
        substep per frame) but 0.63 at 25 us. With one substep the engine's own iteration guard
        ('transmission needs shorter integration') rejects 7 of 8 gm28 squeeze runs; common.scorecard
        counts those as task failures. Two substeps reproduce the base 6/8."""
        w = np.sqrt((24000. + 14190.) / 6e-5)
        self.assertGreater(w * 50e-6, 1.0)
        self.assertLess(w * 25e-6, 0.7)
        devs = C.devices("development", 8)

        def ok(c, carrier):
            try:
                return j.grade(5, lab.engine(C.cheap(c, "gm28").modify(rig=dict(carrier=carrier)), 5), c.gap)["success"]
            except ValueError:   # 'transmission needs shorter integration': the engine's own guard
                return 0
        two = sum(ok(c, 2) for c in devs)
        one = sum(ok(c, 1) for c in devs)
        self.assertEqual(two, 6)
        self.assertLess(one, two)
