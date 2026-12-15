"""Check multi-pulse means independently on a piecewise switched winding."""
import cmath
import math
import unittest
import numpy as np

from revc import sample_window as s
from revc.held import Mismatch


def direct(p, d, direction, y, angle):
    """Split physical leg voltages at every edge and integrate inside each segment."""
    v = direction*p.amps*p.z+p.emf
    phase = np.array([cmath.exp(1j*(angle-j*math.tau/3)) for j in range(3)])
    x = (v*phase).real/p.v
    duty = .5+x-(min(x)+max(x))*.5
    high_center = d.model != 'custom'
    m = d.switching//d.update
    span = duty if high_center else 1.-duty
    mark = {0., 1.}
    for j in range(m):
        for u in span:
            mark.update(((j+.5-.5*u)/m, (j+.5+.5*u)/m))
    start = 0.
    total = 0.j
    nodes, weight = np.polynomial.legendre.leggauss(6)
    for end in sorted(mark)[1:]:
        center = .5*(end+start)
        high = (abs((center*m)%1.-.5)<.5*span) == high_center
        target = p.v/p.axis.Rs*(high-np.mean(high))
        for w, r in zip(weight, nodes):
            t = center+.5*(end-start)*r
            field = phase*cmath.exp(1j*p.step*(t-.5))
            i = target+(y-target)*math.exp(-p.a*(t-start))-np.real(field*p.emf/p.z)
            total += w*(end-start)*np.vdot(field, i)/3.
        y = target+(y-target)*math.exp(-p.a*(end-start))
        start = end
    return total


def observe(f):
    return s.estimate(f.mid, f.width, f.previous, f.clock,
        [f.sample(t) for t in f.clock.times], f.p.axis.Rs, f.p.inductance, f.p.v, f.p.hz, f.p.step)


class Reader(unittest.TestCase):
    def test_direct_regions_and_nonperiodic_state(self):
        for d, p, k in s.points():
            if k != -1 or d.gain == 40 or p.factor != 1. or p.speed < 0.:
                continue
            f = s.Frame.make(p, s.schedule(d), k, 27)
            # The observer may not rely on a steady initial current.
            f.y += [1.7, -2.2, .5]
            result = observe(f)
            for j in (0, 1, 9, 16, 25):
                expected = direct(p, d, k, f.y[j], j*math.tau/27.)
                self.assertLess(abs(expected-result[j]), 1.e-9, (d, j))

    def test_previous_cycle_is_required(self):
        d = next(u for u in s.zero.designs() if u.model == 'custom' and u.job == 'H')
        p = s.wc.Point(s.motor(d,12), 37.8, 20000, .05, 12.)
        f = s.Frame.make(p, s.schedule(d))
        actual = [f.sample(t) for t in f.clock.times]
        wrong = s.estimate(f.mid, f.width, f.width, f.clock, actual,
                           p.axis.Rs, p.inductance, p.v, p.hz, p.step)
        self.assertGreater(abs(wrong-observe(f)).max(), .005)

    def test_projection_weights(self):
        for d in s.zero.designs():
            t = s.schedule(d).times
            for z in (.012, .05+.11j, .3-.17j):
                w = s.weights(z, t)
                self.assertLess(abs(w.sum()-1), 1.e-11)
                self.assertLess(abs(w@np.exp(-np.array(t)*z) + np.expm1(-z)/z), 1.e-11)

    def test_schedule_matches_active_readers(self):
        for d in s.zero.designs():
            clock = s.schedule(d)
            if d.model != 'custom':
                self.assertEqual(clock.times, (0., 1.))
                continue
            offset = 1680 if d.job == 'P' else 2068
            # Last physical sample in a 168 MHz window, before subtracting delay.
            lag = (1./(2.*math.pi*1.1e6)+(35. if d.job=='P' else 14.)*1.e-9+5/168.e6)
            ticks = np.array(clock.times)*8400 + lag*168.e6
            self.assertAlmostEqual(ticks[-1], 6120 if d.job == 'P' else 5632)
            self.assertAlmostEqual(ticks[0], 4200/d.groups-offset)
            self.assertAlmostEqual(np.mean(clock.times), clock.angle)

    def test_one_carrier_matches_previous_solve(self):
        for d in s.zero.designs():
            if d.model == 'custom' or d.gain == 40:
                continue
            p = s.wc.Point(s.motor(d, 10 if d.job == 'P' else 12), 37.8, d.update,
                           d.small/1000., 2. if d.job == 'P' else 12.)
            f = s.Frame.make(p, s.schedule(d))
            obs = s.cm.signals(p, 243)
            np.testing.assert_allclose(f.y, obs[2], atol=1.e-10)
            np.testing.assert_allclose(observe(f), s.cm.truth(p, obs), atol=2.e-10)
            self.assertLess(abs(f.truth()-s.cm.truth(p, obs).mean()), 2.e-10)

    def test_actual_sign_conflict(self):
        d = next(u for u in s.zero.designs() if u.model == 'x1' and u.gain == 20)
        p = s.wc.Point(s.motor(d, 12), 37.8, 15000, .05, 12.)
        f = s.Frame.make(p, s.schedule(d))
        row = s.evaluate(d, f, 'centered')
        self.assertLess(row['raw_mA'], -25)
        self.assertGreater(row['actual_mA'], 27)
        self.assertGreater(row['estimate_mA'], 26)
        self.assertEqual(s.evaluate(d, f, 'combined')['wrong_sign'], 1)

    def test_invalid_measurements(self):
        with self.assertRaises(Mismatch):
            s.Schedule(1, 1, (0., 0.), 0.)
        with self.assertRaises(Mismatch):
            s.weights(.05, [0., 0.])
        with self.assertRaises(Mismatch):
            s.estimate(None, None, None, s.Schedule(1, 1, (0., 1.), 0.), [], 1., 1., 1., 1., 0.)
