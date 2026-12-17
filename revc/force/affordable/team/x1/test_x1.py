"""Hand checks for the X1 sensitivity (light, < 10 s)."""
import unittest
from ... import jobs as J
from ..final import candidates as K1
from ..final2 import candidates as C
from . import x1


class T(unittest.TestCase):
    def test_half_width_value(self):
        # hand: 390 mg * 9.80665 m/s^2 = 3.8246 mN; the frozen model uses 1.95 mN (~half)
        self.assertAlmostEqual(x1.HALF_WIDTH_N, 3.8246e-3, delta=1e-6)
        self.assertAlmostEqual(K1.CELL["memory"] * 2, x1.HALF_WIDTH_N, delta=0.08e-3)

    def test_only_memory_changes(self):
        case = J.sample(x1.SEED, 0)
        a, b = C.n20_drive(case), x1.n20_drive_h2(case)
        self.assertEqual(b.rig["memory"], x1.HALF_WIDTH_N)
        self.assertEqual(dict(a.rig, memory=0), dict(b.rig, memory=0))
        self.assertEqual(a.world, b.world)
        self.assertEqual(a.law, b.law)

    def test_stored_trip_survives_csv(self):
        # Failure seen 2026-12-16 20:16: the stored V2_priced wear135 trip ("1.0" in the
        # CSV) was dropped on reload. report.json counts exactly 1 such trip.
        from ..final import evaluate as E1
        rows = [r for r in x1.stored_rows() if r["condition"] == "wear135"]
        trips = E1.table(rows, "V2_priced", "wear135", 256)[2]
        self.assertEqual(sum(int(t.sum()) for t in trips.values()), 1)


if __name__ == "__main__":
    unittest.main()
