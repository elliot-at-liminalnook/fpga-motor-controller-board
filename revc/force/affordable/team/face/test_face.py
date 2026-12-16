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

    def test_cap_masses(self):
        # Hand: cap volume pi*9e-6*(0.024-0.003)/3 = 1.979e-7 m^3; x1080/3 = 71.3 mg.
        self.assertAlmostEqual(F.M_DOME_SIL * 1e6, 71.25, delta=.2)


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


class Results(unittest.TestCase):
    """Recompute headline retention from the stored rows (tolerance 0.001)."""

    def test_summary_matches_rows(self):
        from . import summary as S
        for tag in ("dev", "xfer"):
            p = OUT / f"summary_{tag}.json"
            if not p.is_file():
                continue
            stored = json.loads(p.read_text())
            fresh = S.summarise(S.load(tag))
            for name, v in stored.items():
                self.assertAlmostEqual(v["mean"], fresh[name]["mean"], delta=1e-3)


if __name__ == "__main__":
    unittest.main()
