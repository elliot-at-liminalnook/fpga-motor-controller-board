import math
import unittest

import numpy as np

from revc.held import Mismatch
from .. import GF
from ..cogging import coefficients, torque, simulation_map
from ..detent import (K, R, Readhead, calibration_turns, directly, fields, folds,
                      learn, phase, sample, start_condition)
from ..snap import solve


class MagnetTests(unittest.TestCase):
    def test_fourier_direction_and_scale(self):
        t = phase(2048)
        y = .002*np.cos(28*t)-.0017*np.sin(3*t)
        gradient = -.056*np.sin(28*t)-.0051*np.cos(3*t)
        c = coefficients(y+.013, 64)
        self.assertEqual(c[0], 0.)
        self.assertAlmostEqual(c[3], .0017j)
        self.assertAlmostEqual(c[28], .002)
        np.testing.assert_allclose(directly(c, t), y, atol=1.e-15)
        np.testing.assert_allclose(torque(c, len(t), d=1), gradient, atol=1.e-14)
        np.testing.assert_allclose(sample(y, t-8*math.tau), y, atol=1.e-14)
        with self.assertRaises(Mismatch):
            coefficients(y, len(t)//2)

    def test_sensor_causality(self):
        # Eliminate the independent third harmonic by comparing at identical
        # past positions. A sample must point back by speed times delay.
        sensor = Readhead(sigma_deg=0., us=100.)
        direction = 4.5
        a = np.array([0., 1.2, -3.])
        np.testing.assert_allclose(sensor.measure(a, direction, 0.),
                                   sensor.measure(a-direction*.0001, 0., 0.))

    def test_measured_currents_identify_sign(self):
        # A different synthetic motor has no GL30 rotor harmonics.
        a = phase(4096)
        m = .003*np.sin(11*a)
        fwd = np.column_stack([a, (.001-m)/K])
        rev = np.column_stack([a, (-.001-m)/K])[::-1]
        fit = learn([fwd, rev], 48)
        np.testing.assert_allclose(K*directly(fit, a), -m, atol=1.e-15)
        with self.assertRaises(Mismatch):
            learn([rev], 48)
        with self.assertRaises(Mismatch):
            learn([fwd[500:], rev], 48)
        rev[0, 1] = np.nan
        with self.assertRaises(Mismatch):
            learn([rev, fwd], 48)

    def test_ratio_squared_alters_stability(self):
        s = simulation_map()
        angles = phase(720)
        empty = fields(s*0.)
        _, k0 = start_condition(empty, angles, 1., .1)
        _, k1 = start_condition(fields(s), angles, 1., .1)
        _, k4 = start_condition(fields(s), angles, 4., .1)
        np.testing.assert_allclose((k1-k0)*16., k4-k0, atol=1.e-11)
        self.assertGreater(k1.min(), 0.)
        self.assertLess(k4.min(), 0.)
        for r in folds(s*0., "null", 4., .1, total=16):
            self.assertAlmostEqual(r["max_step_gf"], 1.)
            self.assertEqual(r["off_by_half"], 0)
        # With a step smaller than the preload, this calculated maximum
        # cannot be a fall to zero unless the magnetic term does work.
        unload, load = folds(s, "raw", 4., .1, grid=1024)
        self.assertAlmostEqual(unload["max_step_gf"]*GF, .1, places=8)
        self.assertGreater(load["max_step_gf"], 55.)
        self.assertGreater(load["jump_5gf"], 20)

    def test_energy_and_initial_force(self):
        s = simulation_map()
        fit = learn(calibration_turns(s, Readhead(), 1337))
        t, ideal, _, _, _, _ = solve(s, change=0.)
        np.testing.assert_allclose(ideal, .1, atol=1.e-10)
        for c in (None, fit):
            t, pad, v, work, loss, balance = solve(s, compensation=c)
            self.assertAlmostEqual(pad[0], .1)
            self.assertLess(max(abs(balance)), 1.e-9)
            self.assertGreater(loss[-1], 0.)
            self.assertTrue(np.all(np.diff(loss) > -1.e-14))
            if c is None:
                self.assertGreater((pad[-1]-.1)/GF, 60.)
            else:
                self.assertLess((pad.max()-.1)/GF, 1.03)

    def test_energy_without_drive_change(self):
        # Nonmagnetic undamped motion from zero velocity. The area swept
        # by the pad law equals drive work at each displacement extremum.
        s = simulation_map()*0.
        t, f, v, w, d, balance = solve(s, drag=0., start=.17, ratio=1.)
        x = .00157*f**.4
        energy = f*x/3.5+.5*(.01+2.42e-6/R**2)*v**2
        np.testing.assert_allclose(w, (x-x[0])*(.17+GF), atol=5.e-13)
        np.testing.assert_allclose(energy-energy[0], w, atol=1.e-11)
        self.assertEqual(d.max(), 0.)
