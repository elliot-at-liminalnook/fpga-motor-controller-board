"""Preserve the nominal success and the off-nominal failures together."""
import csv
import unittest

from .. import EVIDENCE


class BoundaryTests(unittest.TestCase):
    def test_eta(self):
        with (EVIDENCE/"edges.csv").open() as f:
            cases = {(float(p["actual_eta"]), int(p["axis"]), int(p["mode"])): p
                     for p in csv.DictReader(f)}
        self.assertEqual(len(cases), 48)
        for axis in (0,1):
            self.assertLess(float(cases[.7, axis, 0]["ac_gain"]), .02)
            self.assertAlmostEqual(float(cases[.7, axis, 1]["ac_gain"]), 1., delta=.1)
            self.assertLess(float(cases[.69, axis, 1]["ac_gain"]), .01)
            self.assertGreater(float(cases[.71, axis, 1]["ac_gain"]), 5.)
            self.assertGreater(float(cases[.73, axis, 1]["excess_gf"]), 50.)
            self.assertEqual(cases[.73, axis, 1]["halt_ms"], "")
            for eta, reason in ((.67, '4'),(.9, '8')):
                halted = cases[eta, axis, 1]
                self.assertEqual(halted["outer_code"], reason)
                self.assertEqual(halted["rms_gf"], "")
                self.assertGreater(float(halted["halt_ms"]), 0.)


if __name__ == "__main__":
    unittest.main()
