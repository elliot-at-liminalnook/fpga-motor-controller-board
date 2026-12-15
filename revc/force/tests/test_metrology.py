import tempfile
from pathlib import Path
import unittest
import numpy as np

from revc.held import Mismatch
from ..metrology import FS, acquire, describe, start_point, block


class MetrologyTests(unittest.TestCase):
    def test_misleading_estimate(self):
        # Independent clocks and directions. The hand thinks +Y is 1 N.
        # The object feels a 3-4-5 resultant with 4 N of normal load.
        time = np.arange(6001) * .01
        h = np.zeros((len(time), 7))
        h[:, 0] = time
        h[:, 2] = h[:, 5] = 1
        y = np.zeros((56*FS, 3))
        y[10*FS:] = [3., 0., -4.]
        row = describe("test", 1, 1, h, y)
        self.assertEqual(row["first_s"], 10)
        self.assertEqual(row["hand_estimate_rms_error_N"], 0)
        self.assertEqual(row["reference_magnitude_rms_error_N"], 4.)
        self.assertEqual(row["reference_z_mean_N"], -4.)
        self.assertEqual(describe("test", 1, 0, h, y)["reference_magnitude_rms_error_N"], "")

    def test_spurious_touch(self):
        x = np.zeros(8*FS)
        x[:600] = .9
        with self.assertRaises(Mismatch):
            start_point(x, .2)
        x[3*FS:] = 1
        self.assertEqual(start_point(x, .2), 3*FS)
        with self.assertRaises(Mismatch):
            block(x, 29)

    def test_reject_changed_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "changed"
            p.write_bytes(b"bad data")
            with self.assertRaises(Mismatch):
                acquire(False, p)


if __name__ == "__main__":
    unittest.main()
