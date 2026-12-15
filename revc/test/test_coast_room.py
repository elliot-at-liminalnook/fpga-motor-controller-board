import csv
from dataclasses import replace
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from revc import coast_room as m
from revc.held import Mismatch


class CoastRoom(unittest.TestCase):
    def test_step(self):
        p = m.Arrest('step', 40., 0., 0., 0.)
        # Kinetic energy and the work of the load must all enter the brake.
        self.assertAlmostEqual(p.reach(.18, 20., 10.), .5)
        self.assertAlmostEqual(p.inverse(.18, 20., .5), 10.)
        self.assertEqual(p.latest(.18, 20., .5, 10.), 0.)

    def test_upper_ramp(self):
        p = m.path()
        self.assertAlmostEqual(p.wait, .0255)
        self.assertAlmostEqual(p.rise, .015)
        self.assertAlmostEqual(p.brake, 37.8)
        self.assertAlmostEqual(p.reflected, .0035992)
        self.assertIsNone(p.inverse(.18, 17.28, math.radians(5.)))
        self.assertAlmostEqual(p.inverse(.18, 17.28, math.radians(15.)), .42710870)

    def test_braking_work_independent(self):
        # Direct velocity integration under time-varying sliding friction.
        p = m.path()
        inertia = .18 + p.reflected
        for v0 in (0., 2., 12.):
            q, v = 0., v0
            dt = 2.e-6
            for n in range(150000):
                mbr = p.brake * min(1., max(0., ((n+.5)*dt-p.wait)/p.rise))
                u = v + dt * (17.28 - mbr) / inertia
                q += .5 * dt * (v + max(0., u))
                v = u
                if u <= 0.:
                    break
            self.assertLessEqual(v, 0.)
            ref = m.support.arrest(inertia, 17.28, v0, p.brake, p.wait, p.rise)
            self.assertLess(abs(q-ref.angle), 2.e-8)
            bound = replace(p, slack=0.).reach(inertia, 17.28, .5*inertia*v0**2)
            self.assertGreater(bound, q)

    def test_early_stop_during_rise(self):
        p = m.Arrest('ramp', 30., 0., .05, .0)
        r = m.support.arrest(.2, 1., .07, p.brake, p.wait, p.rise)
        self.assertLess(r.time, p.rise)
        self.assertLessEqual(r.angle, p.reach(.2, 1., .1*.07**2))

    def test_latency(self):
        p = m.path()
        room = math.radians(15.)
        for energy in (.1, .4, .6):
            wait = p.latest(.18, 17.28, room, energy)
            self.assertAlmostEqual(replace(p, wait=wait).reach(.18, 17.28, energy), room)
        self.assertLess(p.latest(.18, 17.28, room, .6), p.wait)
        self.assertIsNone(p.latest(.18, 17.28, room, 100.))

    def test_tighter_clearance(self):
        for fixture in m.designs():
            p = replace(fixture, slack=0.)
            base = p.reach(.18, 17.28, .1)
            self.assertLess(base, fixture.reach(.18, 17.28, .1))
            self.assertLess(base, replace(p, wait=p.wait+.001).reach(.18, 17.28, .1))
            self.assertLess(base, p.reach(.18, 17.28, .2))

    def test_no_support(self):
        for torque in (0., 17.28):
            with self.assertRaises(Mismatch):
                replace(m.path(), brake=torque).reach(.18, 17.28, 0.)
        with self.assertRaises(Mismatch):
            m.path().reach(.18, 17.28, float('nan'))

    def test_tampered_trace(self):
        with TemporaryDirectory() as d:
            (Path(d)/'fixture.csv').write_text('frame,live\n1,3\n')
            with self.assertRaisesRegex(Mismatch, 'Trace hash'):
                list(m.snapshot('fixture', '0'*64, None, Path(d)))

    def test_earlier_case_with_fixed_delay(self):
        # Full waiting time with no brake, no torque ramp. Check the inverse
        # against the pre-existing one-way constant brake work inequality.
        p = m.Arrest('fixed', 55., .006, 0., math.radians(.15))
        angle = p.reach(.18, 17.28, .09*12**2)
        _, _, torque = m.support.catch_bound(.18, 17.28, 12., math.degrees(angle), 6., .15)
        self.assertAlmostEqual(torque, p.brake)

    def test_loaded_cuts(self):
        with (m.EVIDENCE / 'coast-room-cuts.csv').open() as f:
            g = [r for r in csv.DictReader(f)
                 if r['catch'] == '90x10_late' and r['event'] == 'power' and r['gear'] == '12']
        self.assertEqual(len(g), 6)
        for r in g:
            self.assertEqual(float(r['delay_room_15deg_ms']) < 0., 'gravity' in r['trial'])
            self.assertEqual(int(r['missed_15_deg']) > 0, 'gravity' in r['trial'])
