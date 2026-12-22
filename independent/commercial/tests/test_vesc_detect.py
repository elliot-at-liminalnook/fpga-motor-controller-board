# SPDX-License-Identifier: GPL-3.0-or-later
"""The vendor's own commissioning routines on a simulated motor with known constants.
Setup starts from wrong values (R and L at 40 %, flux at 60 %). About 20 s.

    cd independent/commercial && bin/light python3 -m unittest tests.test_vesc_detect -v"""
import unittest
from tests.test_vesc import ch


class Detect(unittest.TestCase):
    def test_resistance_inductance_offsets(self):
        r = ch.run("detect_case", name="res_ind"); err, R, L = r["result"][:3]; t = r["true"]
        self.assertEqual(err, 0); self.assertAlmostEqual(R / t["r"], 1, delta=.01); self.assertAlmostEqual(L / t["l"], 1, delta=.03)
        for a, b in zip(r["offsets"], r["true_offsets"]): self.assertAlmostEqual(a, b, delta=.1)

    def test_encoder_both_directions(self):
        for kw in (dict(), dict(sign=-1), dict(swap=1)):
            with self.subTest(**kw):
                r = ch.run("detect_case", name="encoder", a=5, **kw); _, off, ratio, inv = r["result"][:4]; t = r["true"]
                self.assertEqual((round(ratio), int(inv)), (t["pp"], t["inverted"]))
                self.assertLess(abs((off - t["vesc_offset_deg"] + 180) % 360 - 180), .5)

    def test_detect_all(self):
        _, R, L, flux = ch.run("detect_case", name="detect_all", a=20)["result"][:4]
        self.assertAlmostEqual(R / .05, 1, delta=.02); self.assertAlmostEqual(L / 20e-6, 1, delta=.12); self.assertAlmostEqual(flux / .005, 1, delta=.02)
