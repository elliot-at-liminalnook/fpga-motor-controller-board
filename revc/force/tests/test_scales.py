import math
import unittest
import numpy as np

from revc.held import Mismatch
from ..scales import (Elastic, INDEX, HARD, GEAR, CELLS, GF, PATHS, ballistic,
                      sensor_budget, levers, contact_rows)


class ScaleTests(unittest.TestCase):
    def test_nonlinear_energy(self):
        # Integrate F(x) directly. Include changing load-sharing paths.
        for path in PATHS:
            for f in (.01, .23, 4.):
                energy = 0.
                for pad in path:
                    step = pad.x(f) / 4096
                    energy += step*sum(pad.force((i+.5)*step) for i in range(4096))
                    self.assertAlmostEqual(pad.force(pad.x(f)), f)
                    self.assertEqual(pad.force(-.05), 0.)
                    self.assertTrue(math.isclose(
                        pad.compliance(f),
                        (pad.x(f+1e-7)-pad.x(f-1e-7))*5.e6, rel_tol=1e-7))
                result = ballistic(path, f, .05)
                self.assertTrue(math.isclose(.025*result**2, energy, rel_tol=1.e-7))

    def test_jaw(self):
        # Linear reference m*v^2 = F^2/k.
        self.assertAlmostEqual(ballistic([HARD], 1., .1), .01)
        self.assertAlmostEqual(ballistic([HARD, HARD], 1., .1), .01*math.sqrt(2))
        self.assertAlmostEqual(INDEX.x(1.), .00157)
        self.assertAlmostEqual(GEAR.x(GF), .035*.035*GF/(.000045*(350*math.pi)**2))
        with self.assertRaises(Mismatch):
            Elastic("bad", 1., -.2)
        with self.assertRaises(Mismatch):
            INDEX.x(-.001)
        with self.assertRaises(Mismatch):
            ballistic([HARD], 1., 0.)

    def test_ranges(self):
        cells = {c.name: sensor_budget(c, 5.) for c in CELLS}
        cheap = cells["3133_0"]
        self.assertEqual(cheap["zero_shift_2C_gf"], 1.)
        self.assertEqual(cheap["adc_rms_gf"], .37)
        self.assertEqual(cheap["samples_3sigma_pair_025gf"], 40)
        self.assertAlmostEqual(cheap["adc_INL_max_gf"], 10*2*5/128)
        self.assertEqual(cells["3132_0"]["hysteresis_gf"], .39)
        self.assertEqual(cells["TAL221_500"]["bridge_uV_per_gf"], 7.)
        self.assertIsNone(cells["FRC4125_0"]["zero_gf_C"])
        self.assertIsNone(cells["FSH03874"]["adc_rms_low_sens_gf"])
        with self.assertRaises(Mismatch):
            sensor_budget(CELLS[0], 6.)

    def test_torque_observability(self):
        rows = [r for r in levers() if r["lever_mm"] == 35. and r["load_N"] == 4.]
        r, = rows
        # A calibrated moment giving 4 N at 35 mm is equally consistent
        # with 3.889 N at 36 mm or a 4.118 N force at 34 mm.
        self.assertAlmostEqual(r["inferred_gf_per_mm"], (.036*4/.035-4)/GF, places=6)
        self.assertAlmostEqual(r["centre_error_um_per_gf"], 1e3/r["inferred_gf_per_mm"], places=5)
        self.assertTrue(np.isclose(r["P_rotor_reflected_g"]+r["P_load_g"], .5/.035**2))
        self.assertAlmostEqual(4*math.cos(
            math.radians(r["angle_error_deg_per_gf"])), 4-GF)
        self.assertIn(0, {r["within_human_fit"] for r in contact_rows()})
        self.assertEqual(sum(r["within_human_fit"] == 1 for r in contact_rows()), 21)
