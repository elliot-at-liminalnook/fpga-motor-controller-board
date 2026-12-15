import math
import unittest
import numpy as np

from revc.held import Mismatch
from ..baseline import permitted
from ..probes import paired
from ..reference import score, tone, GF


class OriginalTests(unittest.TestCase):
    def test_force_convention(self):
        self.assertAlmostEqual(1.e-3 * 9.80665 * .035, 343.23275e-6, places=15)
        self.assertAlmostEqual(.0007/(GF * .035), 2.0394324259558565, places=10)

    def test_sine(self):
        # At a non-integer phase relative to the observation window.
        for start in [0, 311, 1200, 1941]:
            t = (np.arange(start, start + 1600) + .5)/20000. - .06
            y = .88 + .004*np.sin(100*np.pi*t - .8) + .001*np.cos(200*np.pi*t)
            s = score(y, start, .9, .002)
            self.assertAlmostEqual(s["gain"], 2.)
            self.assertAlmostEqual(s["phase"], math.degrees(-.8))
            self.assertAlmostEqual(s["bias"], -.02)
            self.assertAlmostEqual(s["other"], .001/math.sqrt(2))

    def test_ramp_is_a_false_tone(self):
        rise = np.linspace(.13, .14, 1600, endpoint=False)
        expected = .01 / (1600 * math.sin(math.pi/400))
        self.assertAlmostEqual(tone(rise, 1600).real, -expected)
        self.assertAlmostEqual(tone(rise, 1600).imag, 0.)
        self.assertEqual(score(np.ones(1600), 80, 1., .2)["phase"], "")

    def test_window(self):
        for bad in [np.zeros(888), np.full(400, np.nan), []]:
            with self.assertRaises(Mismatch):
                tone(bad, 0)

    def test_matched(self):
        n, i, *_ = paired()
        for axis in [0, 1]:
            self.assertAlmostEqual(n.reference(1300, axis), .14*(1-2*axis))
            self.assertAlmostEqual(i.reference(1300, axis), .1393*(1-2*axis))
            self.assertEqual(n.reference(290, axis), i.reference(290, axis))

    def test_frozen(self):
        self.assertTrue(permitted("revc/force/probes.py"))
        for path in ("revc/force.py", "revc/plant/link.hpp", "revc/force2/probes.py",
                     "revc/evidence/dyno-arm.csv", "docs/rev-c/SHORTLIST.md"):
            self.assertFalse(permitted(path))


if __name__ == "__main__":
    unittest.main()
