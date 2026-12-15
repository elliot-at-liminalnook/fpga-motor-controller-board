import csv
from pathlib import Path
import subprocess
import tempfile
import unittest

import numpy as np

from .. import EVIDENCE


class CurrentTests(unittest.TestCase):
    def test_carry_arithmetic(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp)/"carry"
            subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O2",
                            "-ffp-contract=off", str(Path(__file__).with_name("carry.cpp")),
                            "-o", str(exe)], check=True)
            subprocess.run([str(exe)], check=True)

    def test_quantization(self):
        # One uniformly distributed converter step before rounding gives
        # an unbiased mean at every fractional code. The result fails if
        # noise is added only to the already-rounded outputs.
        offsets = (np.arange(4096) + .5) / 4096 - .5
        for ideal in [-233.136, -1.8, -.49, 0., .178, 201.98]:
            result = np.rint(ideal + offsets)
            self.assertLess(abs(result.mean()-ideal), .5/len(offsets))
            self.assertLessEqual(result.std(), .5)
        self.assertGreater(abs(np.mean(np.rint(.42)+offsets)-.42), .4)

    def test_paired_readings(self):
        with (EVIDENCE/"sampling.csv").open() as f:
            rows = list(csv.DictReader(f))
        a, b = ([r for r in rows if float(r["half_codes"]) == v] for v in (0., .5))
        self.assertEqual(len(a), 48)
        for x, y in zip(a, b, strict=True):
            for f in ("axis", "target_gf", "samples", "shift", "carrier"):
                self.assertEqual(x[f], y[f])
            # An observed comparison on fixed inputs. No claim over all noise.
            self.assertLess(float(y["rms_gf"]), float(x["rms_gf"]))

    def test_timing_miss_remains_visible(self):
        with (EVIDENCE/"carry.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 44)
        self.assertLess(min(int(r["at_two_ticks"]) for r in rows), 0)
        self.assertGreater(min(int(r["at_two_ticks"]) for r in rows if r["samples"] == "7"), 0)


if __name__ == "__main__":
    unittest.main()
