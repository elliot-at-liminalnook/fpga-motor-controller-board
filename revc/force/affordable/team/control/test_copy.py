"""The copied bench must reproduce the frozen bench bit for bit on mode 4.

Hand check: identical source (except one include path) and identical
compiler flags must yield identical IEEE results; tolerance is zero.
Covers: 2 development devices, motors gm28 / micro / hpcb, families 1, 3
(one sign), 5. Does not cover every family or device, or new modes.
"""
import unittest
import numpy as np
from ... import lab
from .. import common
from . import bench


class Copy(unittest.TestCase):
    def test_mode4_bitwise(self):
        for case in common.devices("development", 2):
            for motor in ("gm28", "micro", "hpcb"):
                q = common.cheap(case, motor)
                for job, change in ((1, 0), (3, 1), (5, 0)):
                    a = lab.engine(q, job, change)
                    b = bench.engine(bench.wrap(q), job, change)
                    self.assertTrue(np.array_equal(np.asarray(a).view(float), np.asarray(b).view(float)),
                                    f"{case.index} {motor} {job}")


if __name__ == "__main__":
    unittest.main()
