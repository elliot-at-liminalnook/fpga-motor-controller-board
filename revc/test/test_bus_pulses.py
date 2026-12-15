import math
import unittest
from dataclasses import replace

import numpy as np
from revc.held import Mismatch
from revc import bus_pulses as bp, supply_trace as sp


class BusPulseTests(unittest.TestCase):
    def test_two_levels_by_hand(self):
        # For 1/2 a period exactly one top switch carries +10 A.
        # The other half is spent entirely in zero states.
        amps = np.array([[10.,-5.,-5.]])
        duty = np.array([[.75,.25,.25]])
        mean, variance, charge = bp.constant(amps,duty)
        self.assertAlmostEqual(mean.item(), 5.)
        self.assertAlmostEqual(variance.item(), 25.)
        self.assertAlmostEqual(charge.item(), 1.25)
        self.assertAlmostEqual(bp.constant(-amps,duty)[0].item(), -5.)
        self.assertAlmostEqual(bp.constant(-amps,duty)[1].item(), 25.)

    def test_stationary_comparison_uses_torque_angle(self):
        for rotor in (-360., -91., 0., 38., 90., 127., 180., 360., 384.):
            q = math.radians(sp.torque_bin(rotor))
            pos = math.radians(rotor)
            for leg in range(3):
                self.assertAlmostEqual(math.cos(q-leg*math.tau/3.), -math.sin(pos-leg*math.tau/3.))
        p = bp.Operating('H',8,23.2,60.,0.)
        dc, sq, _ = bp.periodic(p,360)
        old = sp.rms(dc[38],sq[38])
        now = sp.rms(dc[128],sq[128])
        self.assertGreater(abs(now-old),1.)
        with self.assertRaises(Mismatch):
            sp.rms(4.,15.)

    def test_nonproducing_rotation_can_still_heat_capacitor(self):
        p = bp.Operating('H',8,33.6,0.,12.)
        x = bp.measure(p,72)
        self.assertEqual(x['sorted_A'],0.)
        self.assertGreater(x['supply_A'],0.)
        self.assertGreater(x['capacitor_A'],0.)
        self.assertAlmostEqual(x['supply_A']*p.volts,x['conductor_extra_W'],places=7)
        off = bp.measure(replace(p,speed=0.),72)
        self.assertEqual(off['capacitor_A'],0.)

    def test_closed_form_and_regeneration(self):
        p = bp.Operating('H',8,23.2,30.,12.)
        for direction in (-1,1):
            x = bp.measure(replace(p,speed=direction*12.))
            self.assertAlmostEqual(x['formula_A'],x['sorted_A'],delta=.0001)
            self.assertGreater(direction*x['supply_A'],0.)
        self.assertAlmostEqual(bp.paper_rms(p),13.72468,places=4)
        self.assertAlmostEqual(bp.measure(p)['capacitor_A'],13.72938,places=4)

    def test_no_bus_saturation_credit(self):
        p = bp.Operating('H',12,22.04,40.,12.)
        self.assertGreater(bp.measure(p,72)['supply_A'],0.)
        for bad in (replace(p,volts=16.),replace(p,speed=18.),replace(p,current=-1.)):
            with self.assertRaises(Mismatch): bp.measure(bad,72)

    def test_independent_sampled_pulses(self):
        p = bp.Operating('arm',8,29.6,10.,5.)
        i,d = bp.command(p,12)
        t = np.abs(2.*((np.arange(65536)+.5)/65536.)-1.)
        drive = np.sum((t[:,None,None] < d)*i, axis=2)
        mean, variance, _ = bp.constant(i,d)
        np.testing.assert_allclose(drive.mean(axis=0),mean,atol=.0003)
        np.testing.assert_allclose(drive.var(axis=0),variance,atol=.003)
