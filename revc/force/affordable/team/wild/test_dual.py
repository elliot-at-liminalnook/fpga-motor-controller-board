"""Hand check of the dual-range pickup against the hysteresis threshold.

Hand calculation: the low stage's hysteresis band = h * dual_N with
h = memory / 5 N. The sensing sweep found Squeeze passes with a 2 mN band and
fails at 5 mN (19/24 -> 1/24, gm28). So:
  memory 10 mN, no dual            -> band 10 mN   -> Squeeze fails (<= 1 of 8)
  memory 10 mN, dual 0.2 N         -> band 0.4 mN  -> Squeeze as at 2 mN (>= ref - 1)
  memory 20 mN, dual 1.5 N         -> band 6 mN    -> Squeeze fails (<= 1 of 8)
Runs family 5 on 8 development devices (about 15 s).
"""
import unittest
from ..common import devices
from . import bench as b
from .dual import make
from .trim import wild


class Dual(unittest.TestCase):
    def setUp(self):
        if not b.library_path()[0].is_file():
            self.skipTest("wild bench not built")

    def count(self, memory, dual_N):
        f = make("gm28", memory, dual_N)
        return sum(wild(f(c), 5)["success"] for c in devices("development", 8))

    def test_threshold(self):
        base = self.count(0.002, 0.)
        self.assertLessEqual(self.count(0.01, 0.), 1)
        self.assertGreaterEqual(self.count(0.01, 0.2), base - 1)
        self.assertLessEqual(self.count(0.02, 1.5), 1)

    def test_band_formula(self):
        # dual_memory passed to the plant equals h * dual_N
        q = make("gm28", 0.01, 0.2)(devices("development", 1)[0])
        self.assertAlmostEqual(q.rig["dual_memory"], 0.01 / 5 * 0.2, places=12)


if __name__ == "__main__":
    unittest.main()
