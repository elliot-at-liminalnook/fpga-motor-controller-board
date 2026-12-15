from itertools import product
import math
import unittest

import numpy as np

from revc import zero_codes as m
from revc.held import Mismatch


class ZeroReads(unittest.TestCase):
    def test_single_negative_count(self):
        low = [[2048]*5 for _ in range(256)]
        low[-1][0] -= 1
        u = [g[0] for g in low]
        self.assertEqual(m.convert(u, 'integer'), -1)
        self.assertEqual(m.convert(u, 'fraction'), -1 / 256)
        self.assertEqual(m.m4zero.estimate(low), (-1./256, 0, 0, 0, 0))
        self.assertEqual(m.convert([4096-x for x in u], 'integer'), 0)
        for bad in (u[1:], u[:-1]+[4095], u[:-1]+[0]):
            with self.assertRaises(Mismatch):
                m.convert(bad, 'fraction')

    def test_all_integer_remainders(self):
        for n in range(256):
            x = [2047]*(256-n)+[2048]*n
            additional = m.convert(x, 'fraction')-m.convert(x, 'integer')
            self.assertEqual(additional, n/256)

    def test_full_triangle_spreads_quantization_evenly(self):
        self.assertEqual(m.readings(0, .5)[0], -1)
        np.testing.assert_array_equal(m.readings(0, .5)[1], [.125, .75, .125])
        for offset in np.linspace(-2.3, 2.3, 281):
            a, b = m.mean_variance(offset, .5)
            self.assertAlmostEqual(a, offset)
            self.assertAlmostEqual(b, .25)
        self.assertEqual(m.mean_variance(.49, 0), (0., 0.))
        with self.assertRaises(Mismatch):
            m.readings(0, 1.)

    def test_central_mass_by_multinomial(self):
        # Exactly k low and k high readings out of 256.
        p = math.fsum(math.comb(256, k)*math.comb(256-k, k) * .125**(2*k) *
                      .75**(256-2*k) for k in range(129))
        v = .5*(1.-p)
        # A nonzero result at 90 degrees requires at least one unequal trim.
        z, mass = m.distribution(90, (0.,)*3, .5, 'integer')
        self.assertAlmostEqual(mass[z != 0].sum(), 1.-v**3-(1.-v)**3, places=12)
        # At 0 degrees only B and C contribute.
        z, mass = m.distribution(0, (0.,)*3, .5, 'integer')
        self.assertAlmostEqual(mass[z != 0].sum(), 2.*v*(1.-v), places=12)

    def test_fractional_calibration_variance(self):
        for a, b in product(m.ANGLES, m.OFFSETS.values()):
            z, mass = m.distribution(a, b, .5, 'fraction')
            r, n = m.ANGLES[a]
            exact = sum(i*j for i, j in zip(r, b))/n
            self.assertAlmostEqual(z@mass, exact, places=11)
            self.assertAlmostEqual((z-exact)**2@mass, 2./3.*.25/256, places=11)

    def test_direction_and_resolution(self):
        finger = next(d for d in m.designs() if d.model == 'c1' and d.gain == 40)
        high = next(d for d in m.designs() if d.model == 'x1' and d.gain == 20)
        self.assertTrue(all(v['centered_no_change'] for v in m.examples(finger)))
        a = list(m.examples(high))
        self.assertAlmostEqual(a[0]['reading_mA'], -53.7109375, places=5)
        self.assertAlmostEqual(a[3]['reading_mA'], -53.7109375/256., places=6)
        self.assertAlmostEqual(a[1]['reading_mA'], 0.)
        self.assertNotEqual(a[1]['true_mA'], 0.)

    def test_known_common_offset_and_fixed_bias(self):
        custom = next(d for d in m.designs() if d.job == 'P' and d.model == 'custom')
        self.assertEqual((custom.groups, custom.update), (7, 20000))
        for name in m.METHODS:
            z = list(m.analyze(custom, 90, 'common', 0., name))
            self.assertAlmostEqual(z[1]['rms_bias_mA'], 0., places=8)
            self.assertEqual(z[1]['spread_50ms_mA'], 0.)
        # Synthetic test at rest with unchanged offsets and no random noise.
        low = next(d for d in m.designs() if d.model == 'c1' and d.gain == 20)
        for name in m.METHODS:
            x = list(m.analyze(low, 0, 'center', 0., name))
            self.assertEqual([v['mean_bias_mA'] for v in x], [5., 0., -5.])


@unittest.skipUnless((m.face.LOC/'moteus-tree.json').exists(), 'Needs original source')
class CalibrationChanges(unittest.TestCase):
    def test_source_mutations(self):
        files = m.face.inputs()
        m.audit(files)
        k = 'fw/bldc_servo.cc'
        for needle in ('kCalibrateCount = 256', 'calibrate_adc2_ / kCalibrateCount',
                       'status_.adc_cur3_raw - status_.adc_cur3_offset', 'uint32_t calibrate_adc1_'):
            self.assertIn(needle, files[k])
            with self.assertRaises(Mismatch):
                m.audit(files | {k: files[k].replace(needle, 'changed')})
