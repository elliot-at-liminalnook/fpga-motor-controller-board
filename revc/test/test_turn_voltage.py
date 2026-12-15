import unittest
from dataclasses import replace
import math
import numpy as np

from revc import turn_voltage as c
from revc.held import Mismatch


class TurnVoltage(unittest.TestCase):
    def test_timer_setup(self):
        for d in c.zero.designs():
            self.assertEqual(c.timer(d)[0], {'x1':5666,'n1':4250,'c1':2833,'custom':1400}[d.model])
            self.assertAlmostEqual(c.timer(d)[1]/c.timer(d)[2], c.sw.schedule(d).repeats)

    def test_endpoints_and_common_voltage(self):
        for m in (1, 3):
            for angle in (.5, -.5, .1, -.001, 1.e-10, 0.):
                x = np.linspace(-.39, .39, 100)
                old = np.column_stack((np.full(100, .11), x+.5, np.full(100, .89)))
                d = c.shape(old, angle, m, 'exact')
                self.assertLess(np.max(abs(d[:,0]+d[:,2]-1.)), 1.e-14)
                field = np.zeros_like(d)
                for j in range(m):
                    field += d/m*np.sinc(angle*d/(m*math.tau))*math.cos(angle*((j+.5)/m-.5))
                np.testing.assert_allclose(field-field[:,0:1], old-old[:,0:1], atol=1.e-14)
                np.testing.assert_allclose(c.shape(old, -angle, m, 'exact'), d, atol=1.e-15)

    def test_corrected_guard(self):
        for m in (1, 3):
            cap = c.width_cap(.84, .15, m)
            self.assertLess(cap, .84)
            old = np.array([[.5-.5*cap, .6, .5+.5*cap]])
            d = c.shape(old, .15, m, 'exact')
            self.assertAlmostEqual(d[0,0], .08)
            self.assertAlmostEqual(d[0,2], .92)
        with self.assertRaises(Mismatch):
            c.shape(np.array([[.2,.3,.9]]), .01, 3)
        with self.assertRaises(Mismatch):
            c.width_cap(.84, .6, 1)

    def test_full_turn_or_stationary_dead_zone(self):
        for d in c.zero.designs():
            if d.gain == 40:
                continue
            axis = c.sw.motor(d, 10 if d.job == 'P' else 12)
            p = c.wc.Point(axis, 37.8, c.timer(d)[2], d.small*.001, 0.)
            v = p.amps*p.z
            result = c.threshold_voltage(d, p, v, 'none')
            if d.model in ('c1', 'custom'):
                self.assertEqual(result, 0.)
            else:
                # A switch from the count below midscale to midscale once
                # per half-turn has first harmonic 2/pi times the step.
                self.assertAlmostEqual(result.real, 2.*p.v/(math.pi*c.timer(d)[0]))
            self.assertEqual(c.threshold_voltage(d,p,0.j,'none'), 0.j)

    def test_nontrivial_angles_and_both_signs(self):
        d = next(v for v in c.zero.designs() if v.model == 'custom' and v.job == 'H')
        p = c.wc.Point(c.sw.motor(d,12), 37.8, 20000, .05, -12.)
        for v in (p.request, -.023+.003j, -3.5+1.j, -8.2j):
            for method in ('none', 'second'):
                exact = c.threshold_voltage(d,p,v,method)
                grid = c.direct_average(d,p,v,method,131072)
                self.assertLess(abs(exact-grid), 1.5e-5)
                self.assertAlmostEqual(c.threshold_voltage(d,p,-v,method), -exact)
                self.assertAlmostEqual((exact/v).imag, 0.)

    def test_insufficient_voltage_stays_infeasible(self):
        d = next(v for v in c.zero.designs() if v.model == 'custom' and v.job == 'H')
        p = c.wc.Point(c.sw.motor(d,12), 10., 20000, 40., 24.)
        for row in c.evaluate(d,p,1):
            self.assertEqual(row['status'], 'voltage')
            self.assertIsNone(row['miss'])
            self.assertIsNone(row['real_mA'])
        p = replace(p, v=abs(p.request)*math.sqrt(3.)/(p.axis.util-.00001))
        rows = {r['mode']:r for r in c.evaluate(d,p,1)}
        self.assertEqual(rows['plain']['status'], 'modeled')
        self.assertEqual(rows['inverse']['status'], 'guard')

    def test_resolution_matters(self):
        d = next(v for v in c.zero.designs() if v.model == 'custom' and v.job == 'H')
        p = c.wc.Point(c.sw.motor(d,12), 37.8, 20000, .05, 12.)
        rows = {r['mode']:r for r in c.evaluate(d,p,1)}
        self.assertLess(abs(rows['polynomial']['q_bias_mA']), .01)
        self.assertGreater(abs(rows['correct_timer']['q_bias_mA']), 15.)
        self.assertTrue(rows['timer']['miss'])
        self.assertFalse(rows['correct_timer']['miss'])
        self.assertGreater(abs(rows['timer']['grid_q_mA']-rows['timer']['real_mA']), 10.)
