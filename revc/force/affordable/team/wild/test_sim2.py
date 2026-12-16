"""sim2 (trim + copied creep term) must equal sim when creep_ki = 0.

Known answer: bit-identical readouts for the frozen trim settings on two
development devices, families 3 (+1 gf) and 5. Tolerance: exact.
"""
import unittest
import numpy as np
from ..common import devices
from . import bench, bench2
from .trim import micro, BEST


class Sim2(unittest.TestCase):
    def setUp(self):
        if not (bench.library_path()[0].is_file() and bench2.library_path()[0].is_file()):
            self.skipTest("wild benches not built")

    def test_identical_without_creep(self):
        for c in devices("development", 2):
            q = micro(c, trim=BEST)
            q2 = bench2.CProfile(q.device, q.rig, q.law, q.world, q.old)
            for job, ch in ((3, 1), (5, 0)):
                a = bench.engine(q, job, ch)
                b2 = bench2.engine(q2, job, ch)
                for k in ("actual", "trim_N"):
                    np.testing.assert_array_equal(np.asarray(a[k] if not hasattr(a, k) else getattr(a, k)),
                                                  np.asarray(getattr(b2, k)))

    def test_mount_reaction_reaches_motor(self):
        # Plumbing check: with trim_mount=1 the coil reaction enters the
        # motor-side force, so the motor path changes (development device 0,
        # One gram +1 gf: about 32 um, sim 17:51) while trim_mount=0 does not.
        c = devices("development", 1)[0]
        q = bench2.wrap(micro(c, trim=BEST))
        a = bench2.engine(q, 3, 1)
        m = bench2.engine(q.modify(rig=dict(trim_mount=1.)), 3, 1)
        self.assertGreater(float(np.abs(np.asarray(a.x) - np.asarray(m.x)).max()), 1e-6)


if __name__ == "__main__":
    unittest.main()
