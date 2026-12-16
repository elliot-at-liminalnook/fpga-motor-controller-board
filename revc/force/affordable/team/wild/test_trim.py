"""Checks for the trim (macro-mini) copy of the bench.

1. With trim off, the copied bench reproduces the frozen bench exactly.
2. Hand calculation: once the macro is stuck, the integral trim must supply
   about 1 gf / T extra force for a 1 gf contact step, where
   T = k_contact / (k_contact + k_series + k_guide) from device parameters.
   Tolerance 35 %: the hand calculation ignores macro creep, relaxation of the
   object between windows and the face's viscous term.
3. The simulated contact step equals the requested 1 gf within 0.25 gf
   (the family-3 limit); integral action on the sensor forces it.
Requires the wild bench to be built (team/q python3 -B -m revc.force.affordable.team.wild.bench).
"""
import unittest
import numpy as np
from ... import jobs as j, lab
from ..common import devices, cheap
from . import bench as b
from .trim import micro

GF = j.GF


def series_k(w, F):
    half = .5 * w["gap"]
    # F = series*a + curve*a^2/2 -> a
    s, c = w["series"], w["curve"]
    a = (-s + np.sqrt(s * s + 2 * c * F)) / c if c else F / s
    return s + c * a


def contact_k(w, F):
    # face: stiff branch beyond knee; pad: power law F = (d/pad)^(1/power)
    face = w["face_spring"] + w["face_stiff"]
    pad = F ** (1 - w["power"]) / (w["power"] * w["pad"])
    return 1. / (1. / face + 1. / pad)


class Trim(unittest.TestCase):
    def setUp(self):
        if not b.library_path()[0].is_file():
            self.skipTest("wild bench not built")

    def test_copy_identical(self):
        for c in devices("development", 2):
            q = cheap(c, "micro")
            for k, s in ((1, 0), (3, 1), (5, 0)):
                a = lab.engine(q, k, s)
                z = b.engine(b.wrap(q), k, s)
                self.assertTrue(np.array_equal(a.actual, z.actual), (c.index, k))

    def test_hand_trim(self):
        for c in devices("development", 4):
            q = micro(c, trim={})
            y0, y1 = b.engine(q, 3, 0), b.engine(q, 3, 1)
            W, B, P = j.W, j.BASE, j.PULSE
            step = (y1.actual[B + P - W:B + P].mean() - y0.actual[B + P - W:B + P].mean()) / GF
            dtrim = (y1.trim_N[B + P - W:B + P].mean() - y0.trim_N[B + P - W:B + P].mean())
            w = c.world | q.world
            ks, kc = series_k(w, 4.5), contact_k(w, 4.5)
            T = kc / (kc + ks + w.get("guide_k", 0.))
            want = GF / T
            self.assertLess(abs(step - 1.), .25, (c.index, step))
            self.assertLess(abs(dtrim / want - 1.), .35, (c.index, dtrim, want, T))


if __name__ == "__main__":
    unittest.main()
