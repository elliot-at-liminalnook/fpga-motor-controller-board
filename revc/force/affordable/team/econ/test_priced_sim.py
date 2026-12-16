"""Hand checks for priced_sim.py (python3 -B -m unittest ...econ.test_priced_sim).

1. The composed profile carries the priced parts: the sensor rig fields, the
   3 N dither converted with the drive's own N/A, and the motors catalogue's
   motor-shaft encoder of 16,384 counts per motor turn (MT6701 resolution taken
   from motors/drives.py, not checked against a datasheet here).
2. Dither sized to the friction band (motors' rule): 3 N against the drive's
   contact-referred band at 4.5 N, ratio within 0.8-1.2.
3. Hall noise: 0.46 gf x 5/7.5 / sqrt(2) = 0.2168 gf per sample (sensing hall.py).
4. Priced mechanics: plant series stiffness = device value x 2600/600 (spring.cable
   scales the reference's 600 N/m nominal), law spring 2600, pivot 150 N/m in both
   plant and law, no output friction. Hand: force per encoder count at the pad =
   2600 N/m x count length; must be below the 4.9 mN Touch tolerance (calib).
5. For every 24-device run present (all, springs, geared): retention recomputed by hand from the per-case
   detail (reference AND candidate / reference, per family, then the mean over
   families with reference successes) matches the summary within 0.001.
"""
import csv
import math
import unittest

from .. import common as c
from ..motors import drives as D
from . import priced_sim as P

GF = 0.00980665
TOUCH_TOL_N = 0.0049


class PricedSim(unittest.TestCase):
    def setUp(self):
        self.k = c.devices("development", 1)[0]

    def test_profile_carries_priced_parts(self):
        q = P.drive(self.k, P.HALL, tare=False)
        for f, v in P.HALL.items():
            self.assertAlmostEqual(float(q.rig[f]), float(v), places=9, msg=f)
        self.assertAlmostEqual(q.law["dither"] * q.law["newton_A"], 3.0, delta=0.01)
        d = D.catalogue()["n20_10x10"][0]
        self.assertAlmostEqual(q.rig["resolution"], 2 * math.pi / (16384 * d.ratio), delta=1e-12)

    def test_dither_matches_band(self):
        band = [r for r in D.summary() if r["drive"] == "n20_10x10"][0]["friction_at_4p5N"]
        self.assertGreater(3.0 / band, 0.8)
        self.assertLess(3.0 / band, 1.2)

    def test_hall_noise(self):
        self.assertAlmostEqual(P.HALL["force_rms"] / GF, 0.46 * 5 / 7.5 / 2 ** 0.5, delta=1e-4)
        self.assertAlmostEqual(P.HALL["force_rms"] / GF, 0.2168, delta=1e-3)

    def test_priced_mechanics(self):
        q = P.assembled(self.k)
        w = q.device.world
        self.assertAlmostEqual(q.world["series"], w["series"] * 2600. / 600., delta=1e-9)
        self.assertEqual(q.law["spring"], 2600.)
        self.assertEqual(q.world["guide_k"], 150.)
        self.assertEqual(q.law["guide"], 150.)
        self.assertEqual(q.world["output_dry"], 0.)
        um = [r for r in D.summary() if r["drive"] == "n20_10x10"][0]["count_um"]
        per_count = 2600. * um * 1e-6
        self.assertLess(per_count, TOUCH_TOL_N)
        b = P.assembled(self.k, pivot=False, bearing=True)
        self.assertAlmostEqual(b.world["output_dry"], 0.008, delta=1e-12)

    def test_retention_by_hand(self):
        files = [f for f in sorted(P.OUT.glob("priced_sim_24_0*.csv")) if "detail" not in f.name]
        if not files:
            self.skipTest("24-device run not present")
        for summ in files:
            self._check(summ, summ.with_name(summ.stem + "_detail.csv"))

    def _check(self, summ, det):
        rows = list(csv.DictReader(det.read_text().splitlines()))
        ref = {(r["device"], r["family"]): int(r["success"]) for r in rows if r["config"] == "reference"}
        for s in csv.DictReader(summ.read_text().splitlines()):
            alt = {(r["device"], r["family"]): int(r["success"])
                   for r in rows if r["config"] == s["config"]}
            shares = []
            for fam in c.FAMILIES:
                keys = [k for k in ref if k[1] == str(fam)]
                n = sum(ref[k] for k in keys)
                both = sum(1 for k in keys if ref[k] and alt[k])
                if n:
                    shares.append(both / n)
            self.assertAlmostEqual(float(s["retention"]), sum(shares) / len(shares), delta=1e-3,
                                   msg=s["config"])


if __name__ == "__main__":
    unittest.main()
