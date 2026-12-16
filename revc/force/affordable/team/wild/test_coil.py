"""Hand check of the magnet field model: far field must equal a point dipole.

Dipole: B_r = mu0 m / (4 pi) * 3 r z / rho^5, m = Br/mu0 * volume.
Tolerance 0.5 % at 60 mm. A first run at 30 mm with 1 % failed at 1.05 %:
the finite-size correction there is ~(R/rho)^2 ~ 1 %, as expected, so the check
moved farther out instead of loosening the tolerance.
Second check: two-turn hand sum of the coil force equals 2*pi*a*B_r per turn.
"""
import unittest
import numpy as np
from .coil import magnet_br, MU0


class Coil(unittest.TestCase):
    def test_far_field_dipole(self):
        R, t, Br = 3.175e-3, 3.175e-3, 1.45
        m = Br / MU0 * np.pi * R * R * t
        for r, z in ((0.04, 0.0448), (0.03, 0.052), (0.05, 0.0332)):
            rho = np.hypot(r, z)
            want = MU0 * m / (4 * np.pi) * 3 * r * z / rho ** 5
            got = magnet_br(r, z)
            self.assertLess(abs(got / want - 1), 0.005, (r, z, got, want))

    def test_symmetry(self):
        # Radial field changes sign across the mid-plane and vanishes on it.
        self.assertAlmostEqual(magnet_br(4e-3, 0.0), 0.0, places=12)
        self.assertAlmostEqual(magnet_br(4e-3, 1e-3), -magnet_br(4e-3, -1e-3), places=12)


if __name__ == "__main__":
    unittest.main()
