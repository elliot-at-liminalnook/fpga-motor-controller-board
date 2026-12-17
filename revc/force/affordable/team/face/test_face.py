"""Hand calculations against code and simulation for the face study.

  revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.face.test_face
"""
import json
import math
import unittest
import numpy as np
from .. import common as c
from . import faces as F
from .run import OUT


class Material(unittest.TestCase):
    def test_neo_hookean_modulus(self):
        # Hand: 86 psi = 592.9 kPa; G = 592.9/1.75 = 338.8 kPa; E = 3G = 1.016 MPa.
        self.assertAlmostEqual(F.E_DS30 / 1e6, 1.0164, delta=.002)

    def test_gent_cross_check(self):
        # Gent 30A: .0981*(56+228.70)/(.137505*(254-76.2)) = 1.142 MPa; within 15 % of 1.016.
        self.assertAlmostEqual(F.gent_E(30) / 1e6, 1.142, delta=.005)
        self.assertLess(abs(F.gent_E(30) / F.E_DS30 - 1), .15)

    def test_flat_pad(self):
        # Hand: S = 10/(4*2) = 1.25; Ec = 1.016*(1+2*1.5625) = 4.192 MPa;
        # A = 78.54 mm^2; k = 4.192e6*78.54e-6/0.002 = 1.646e5 N/m (tol 1 %).
        self.assertAlmostEqual(F.flat_pad_k(F.E_DS30, .002, .010) / 1.646e5, 1., delta=.01)

    def test_hertz_dome_and_fit(self):
        # Hand: E* = 1.016/(1-.49^2) = 1.337 MPa; 4/3 E* sqrt(.008) = 1.595e5 N/m^1.5.
        # At 1 N: x = (1/1.595e5)^(2/3) = 0.340 mm. Quadratic fit within 30.5 % everywhere 0.01-5 N.
        x = (1 / (4 / 3 * F.E_DS30 / (1 - .49 ** 2) * math.sqrt(.008))) ** (2 / 3)
        self.assertAlmostEqual(x * 1e3, .340, delta=.003)
        k0, cc, worst = F.fit_quadratic(F.E_DS30, .49, .008)
        self.assertLess(worst, .305)
        f1 = k0 * x + cc * x * x / 2
        self.assertLess(abs(f1 - 1), .305)

    def test_dash_conversion(self):
        # Hand: eta .1, k 1000 N/m, omega 2 pi 20 = 125.66 rad/s -> c = .796 N s/m.
        self.assertAlmostEqual(F.dash(1000.), .7958, delta=.001)

    def test_drum(self):
        # Hand: T = 1.016e6*5e-4*.02/.51 = 19.92 N/m; k_s = 2 pi 19.92/ln(5/1.5) = 125.2/1.204 = 104.0 N/m.
        # Backing: S = 3/2 = 1.5; Ec = 1.016*(1+4.5) = 5.590 MPa; A = 7.069 mm^2; K = 5.590e6*7.069e-6/5e-4 = 7.90e4 N/m.
        k_s, g, K = F.drum(F.E_DS30, 5e-4, 1.5e-3, 5e-3, .02, 2.5e-4)
        self.assertAlmostEqual(k_s, 104.0, delta=.5)
        self.assertAlmostEqual(K / 7.90e4, 1., delta=.01)

    def test_cushion(self):
        # Hand: S = 3/6 = .5; Ec = 1.016*1.5 = 1.525 MPa; K = 1.525e6*7.069e-6/1.5e-3 = 7.19e3 N/m.
        self.assertAlmostEqual(F.FACES["DRUM_DS30_CUSHION"]["face_stiff"] / 7.19e3, 1., delta=.01)

    def test_ecoflex_modulus(self):
        # Hand: 10 psi = 68.95 kPa; E = 3*68.95/1.75 = 118.2 kPa.
        self.assertAlmostEqual(F.E_ECO30 / 1e3, 118.2, delta=.3)

    def test_cap_masses(self):
        # Hand: cap volume pi*9e-6*(0.024-0.003)/3 = 1.979e-7 m^3; x1080/3 = 71.3 mg.
        self.assertAlmostEqual(F.M_DOME_SIL * 1e6, 71.25, delta=.2)


class Fidelity(unittest.TestCase):
    def test_ref_face_is_frozen_p_priced(self):
        """P_face('REF') must reproduce the frozen P_priced bit for bit (DEV 1, Touch and Squeeze),
        and a cheap face must differ only in face_* world fields."""
        from ..final import candidates as K
        case = c.devices("development", 2)[1]
        a, ea = F.P_face("REF", case)
        b, eb = K.P_priced(case)
        for k in (1, 5):
            self.assertTrue(np.array_equal(ea(a, k).actual, eb(b, k).actual))
        d, _ = F.P_face("DRUM_DS30_CUSHION", case)
        changed = {k for k in set(d.world) | set(b.world) if d.world.get(k) != b.world.get(k)}
        self.assertTrue(changed and all(k.startswith("face_") for k in changed), changed)
        self.assertEqual({k: v for k, v in d.law.items() if k != "tare"},
                         {k: v for k, v in b.law.items() if k != "tare"})
        self.assertEqual(d.rig, b.rig)


class StaticCompression(unittest.TestCase):
    """Simulation vs hand: a linear face under a steady hold compresses F/k."""

    def test_hold_compression_lin300(self):
        from ..final import bench as B
        case = c.devices("development", 1)[0]
        q, eng = F.P_face("LIN_300", case)
        y = eng(q, 4)
        k = q.world["face_spring"]
        n = len(y.sensed)
        sl = slice(int(.8 * n), n)
        comp = float(np.mean(y.carrier[sl] - y.finger[sl]))
        force = float(np.mean(y.actual[sl]))
        # Hand: x = F/k (spring only; dashpot force vanishes when steady). tol 5 %.
        self.assertGreater(force, .3)
        self.assertAlmostEqual(abs(comp) / (force / k), 1., delta=.05)


    def test_hold_compression_dome(self):
        # Hand: solve k0 x + c x^2/2 = F for the per-device Hertz-fit face (tol 5 %).
        case = c.devices("development", 1)[0]
        q, eng = F.P_face("SIL_DOME", case)
        y = eng(q, 4)
        sl = slice(int(.8 * len(y.sensed)), None)
        comp = abs(float(np.mean(y.carrier[sl] - y.finger[sl])))
        f = float(np.mean(y.actual[sl]))
        k0, cc = q.world["face_spring"], q.world["face_curve"]
        x = (-k0 + math.sqrt(k0 * k0 + 2 * cc * f)) / cc
        self.assertAlmostEqual(comp / x, 1., delta=.05)


class TouchOvershoot(unittest.TestCase):
    """Hand model peak = 1 gf + v T_eff k_series (T_eff from the rigid tip only)
    against simulated Touch peaks on the hard DEV object. Stated tolerance: 40 %
    (the model is a fixed-braking-time idealisation; worst gap -38 % at 3 kN/m).
    The predicted 2 gf threshold (843 N/m series) must be within a factor 2 of
    the simulated crossing (about 450 N/m)."""

    def test_touch_model(self):
        from . import touch
        rows = touch.run()
        for r in rows:
            self.assertLess(abs(r["hand_peak_gf"] / r["peak_gf"] - 1), .40, r["face"])
        T = rows[0]["T_eff_ms"] * 1e-3
        k_hand = 1. * touch.GF / (rows[0]["v_contact"] * T)
        ks = [r["k_series"] for r in rows][::-1]
        pk = [r["peak_gf"] for r in rows][::-1]
        k_sim = float(np.interp(2., pk, ks))
        self.assertLess(max(k_hand / k_sim, k_sim / k_hand), 2.)


class Results(unittest.TestCase):
    """Recompute headline retention from the stored rows (tolerance 0.001)."""

    def test_summary_matches_rows(self):
        from . import summary as S
        for tag in ("dev", "dev2", "dev3", "xfer", "tol", "xwear", "xhinge"):
            p = OUT / f"summary_{tag}.json"
            if not p.is_file():
                continue
            stored = json.loads(p.read_text())
            fresh = S.summarise(S.load(tag))
            for name, v in stored.items():
                self.assertAlmostEqual(v["mean"], fresh[name]["mean"], delta=1e-3)

    def test_headline_cushion_transfer(self):
        """The headline claim: the cushion drum meets the floors on transfer 160-223 and
        no new peak hazards (fails if the stored result changes)."""
        p = OUT / "summary_xfer.json"
        if not p.is_file():
            self.skipTest("transfer not run")
        v = json.loads(p.read_text())["DRUM_DS30_CUSHION"]
        self.assertTrue(v["meets_if_supported"])
        self.assertEqual(v["new_peak_hazards"], 0)
        self.assertEqual(v["devices"], 64)


if __name__ == "__main__":
    unittest.main()
