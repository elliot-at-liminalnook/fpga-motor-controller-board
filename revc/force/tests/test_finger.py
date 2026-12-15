import math
import unittest

import numpy as np

from revc.held import Mismatch
from .. import GF
from ..detent import K, R, directly
from ..cogging import simulation_map
from ..finger import (DT, WORLD, LOOP, balance, schedule,
                      maps, run)


class FingerTests(unittest.TestCase):
    def test_spring_and_inertia_without_dissipation(self):
        # Contact spring at the surface, no initial velocity.
        u = schedule(.07, target=.1)
        mass = .010+2.42e-6*(4/.035)**2
        time = (np.arange(len(u))+1)*DT
        x = .1/1000*(1-np.cos(time*np.sqrt(1000/mass)))
        previous = 1.
        for refine in (1, 2, 4):
            w = dict(magnet=0., pad=.001, power=1., viscous=0., refine=refine)
            a = run(u, w, dict(drive=0))
            err = np.max(abs(a.x-x))
            self.assertLess(err, 1.e-10)
            self.assertLess(err, .27*previous)
            previous = err
            self.assertLess(max(abs(balance(a))), 3.e-12)

    def test_initial_kinetic_energy(self):
        # A perfect rebound without braking must attain the analytical
        # contact energy independently of the numerical time increment.
        for speed in (.001, .01, .1):
            # Slowest rebound lasts about .245 s for this nonlinear contact.
            u = schedule(.3)
            w = dict(magnet=0., v0=speed, viscous=0.)
            a = run(u, w, dict(drive=0))
            mass = .010+2.42e-6*(4/.035)**2
            peak = (3.5*mass*.5*speed**2/.00157)**(1/1.4)
            self.assertTrue(math.isclose(max(a.peak), peak, rel_tol=2.e-6))
            self.assertTrue(math.isclose(a.v[-1], -speed, rel_tol=2.e-6))

    def test_drive_energy_and_current(self):
        # At the U-axis electrical reference the first positive q voltage
        # has phase U near zero and phase V positive. Compare q with the
        # analytic RL charge, ignoring motion by using a very heavy load.
        u = schedule(.02, target=2.)
        w = dict(magnet=0., sigma_deg=0., shape_deg=0., third_deg=0.,
                 dither=0., load_mass=1.e7)
        for drive in (1, 2):
            a = run(u, w, dict(drive=drive))
            bus, r, ind = WORLD["bus"], WORLD["r"]+WORLD["feed"], WORLD["l"]
            voltage = bus*(a.pv[0]-a.pw[0])/math.sqrt(3.)
            self.assertGreater(voltage, 0.)
            self.assertAlmostEqual(a.pu[0], .5, delta=1/1400.)
            alpha = DT*r/ind
            mean = voltage/r*(1+math.expm1(-alpha)/alpha)
            self.assertAlmostEqual(a.q[0], mean, delta=1.e-9)
            self.assertLess(max(abs(balance(a))), 1.e-10)
            self.assertAlmostEqual(np.mean(a.q[-75:]), 2./LOOP["factor"], delta=.0015)
            self.assertEqual(a.digital[-1], 0.)

    def test_separation_and_latency(self):
        # A false signal enters through the bridge. With feedback disabled,
        # neither the requested force nor the true trajectory may change.
        w = dict(noise_uV=0., magnet=0.)
        live = run(schedule(.04, target=.1, fault=.005), w)
        base = run(schedule(.04, target=.1), w)
        np.testing.assert_array_equal(live.request, base.request)
        np.testing.assert_array_equal(live.actual, base.actual)
        self.assertTrue(np.all(live.sensed[:4]==0.))
        self.assertGreater(live.sensed[4], 0.)
        self.assertEqual(live.witness[-1], 287)
        self.assertAlmostEqual((live.sensed-base.sensed)[-50:].mean(), .005, delta=2.e-5)
        self.assertAlmostEqual((live.estimated-base.estimated)[-50:].mean(), .005, delta=2.e-5)
        self.assertFalse(np.array_equal(live.actual, live.estimated))

    def test_frozen_start_and_magnetic_jump(self):
        theta = np.deg2rad(296.)
        x = .00157*.1**.4
        scale = 4./R
        start = .1-directly(simulation_map(),theta)*scale
        world = dict(x0=x, theta=theta-x*scale, i0=start/(K*scale), kt=K)
        ctrl = dict(kt=K, factor=K*scale, drive=0)
        a = run(schedule(.25, target=start), world, ctrl)
        self.assertLess(max(abs(a.actual-.1)), 1.e-6)
        b = run(schedule(.25, target=start+GF), world, ctrl)
        self.assertAlmostEqual((b.actual[-1]-.1)/GF, 62.00249, delta=.001)
        self.assertLess(max(abs(balance(b))), 2.e-9)

    def test_latency_and_common_gain_failure(self):
        u = schedule(.035, target=1.)
        w = dict(magnet=0.)
        c = run(u, w, dict(delay=3))
        self.assertTrue(np.all(c.amps[:3]==0.))
        self.assertGreater(c.amps[3], 0.)
        bad = run(u, w|dict(adc_gain=.50))
        self.assertNotEqual(bad.digital[-1], 0.)
        shared = run(u, w|dict(adc_gain=.50, witness_gain=.50))
        self.assertEqual(shared.digital[-1], 0.)
        self.assertGreater(shared.actual.max(), 2.)
        self.assertTrue(np.all(bad.digital[np.argmax(bad.digital>0.):]>0.))

    def test_keep_the_failed_force_servo(self):
        # This proportional and integral loop looks fine at critical
        # damping. In a lightly damped finger it loses contact repeatedly.
        u = schedule(.3, target=.1)
        c = dict(cog=1., command=1, push=.5, integrate=25.)
        a = run(u, dict(theta=math.radians(.12), viscous=.2), c)
        b = run(u, dict(theta=math.radians(.12), viscous=8.), c)
        self.assertGreater(max(a.actual), 1.)
        self.assertGreater(max(abs(a.x)), .005)
        self.assertLess(max(b.actual), .16)
        self.assertEqual(a.digital[-1], 0.)

    def test_reject_malformed_input(self):
        u = schedule(.01)
        with self.assertRaises(Mismatch):
            schedule(.015, trick=2)
        with self.assertRaises(Mismatch):
            run(u, dict(sensor="world"))
        with self.assertRaises(Mismatch):
            run(u, loop=dict(samples=0.))
        with self.assertRaises(Mismatch):
            run(u, loop=dict(advance=-1))
        with self.assertRaises(Mismatch):
            run(u, lookup=maps()[:2])
        with self.assertRaises(Mismatch):
            run(u, dict(x0=np.nan))
        with self.assertRaises(Mismatch):
            run(u, dict(seed=1.e20))
