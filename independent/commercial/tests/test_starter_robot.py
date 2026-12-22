"""Exercises 8 to 10 of the first weekend guide, followed by a program. The checks are in test_starter.py. SPDX-License-Identifier: MIT. OUR SIMULATION."""
import sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from independent.commercial.tests import test_starter as base


@unittest.skipUnless(base.READY, base.READY_WHY)
class Followed(base.Steps, unittest.TestCase):
    PART = base.ROBOT

    def test_a_robot_does_not_fall_faster_than_a_stone(self):
        """Nor, limp in every joint, three times slower."""
        d = self.runs("stand --then limp")[1]; self.assertGreater(min(d["after_s"]), d["free_fall_s"]); self.assertLess(max(d["after_s"]), 3 * d["free_fall_s"])


def tearDownModule(): base.tearDownModule()


if __name__ == "__main__": unittest.main()
