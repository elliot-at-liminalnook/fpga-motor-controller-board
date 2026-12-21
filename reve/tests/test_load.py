"""Independent spot checks on torque, energy, thermal trim and market screening."""
import csv
from math import hypot, sqrt
import unittest

from reve.lab import lift, reduction as grid


class Work(unittest.TestCase):
    def test_energy(self):
        a=grid.Job(9,40,8,'nominal')
        z=lift.screen(a,15000,0)
        self.assertAlmostEqual(z['accel_A'],37.28/(.9*8*.08))
        self.assertAlmostEqual(z['motor_work_J'],(17.28*.72+.5*.2*144)/.9)
        self.assertEqual(z['under_60'],0)
        t=lift.screen(grid.Job(9,40,12,'combined'),15000,.1)
        self.assertAlmostEqual(t['accel_A'],56.25)
        self.assertAlmostEqual(t['hold_A'],25.)
        self.assertAlmostEqual(t['J_total_kg_m2'],.225)

    def test_steady(self):
        for ratio,expected in [(8,60),(12,40)]:
            x=grid.kinematics(grid.Job(9,40,ratio,'nominal'),15000)
            self.assertAlmostEqual(x['pulse_A'],expected)
            self.assertAlmostEqual(x['transfer_W'],460.8+1.5*(.039+grid.LEAD)*expected**2)
            v=ratio*x['voltage_rad_s']
            rms=hypot(.000112*v*expected,(.042+grid.LEAD)*expected+v*.16/3)
            self.assertAlmostEqual(rms,24.795*.91/sqrt(3),places=4)
            self.assertEqual(x['rotor_reflected_x'],(ratio/8)**2)

    def test_hot_rotor(self):
        r=grid.evaluate(grid.Job(9,40,8,'nominal'),15000)
        self.assertEqual((r['motion'], r['full'], r['both']),(1,0,0))
        self.assertLess(r['end_A'],50)
        s=grid.evaluate(grid.Job(9,40,8.5,'nominal'),15000)
        self.assertEqual((s['full'],s['both']),(1,1))
        self.assertLess(s['pulse_hot_C'],125)
        with self.assertRaises(ValueError):
            grid.Job(9,40,8,'fantasy')

    def test_limits_separate(self):
        with (grid.EVIDENCE/'lift.csv').open() as f:
            rows={float(z['seconds']):z for z in csv.DictReader(f)
                  if z['ratio']=='12.0' and z['test']=='combined' and
                  z['rotor_share']=='0.1' and z['hz']=='15000'}
        self.assertEqual(rows[.24]['all_pass'],'1')
        self.assertEqual(rows[2.]['warm_pass'],'0')
        self.assertAlmostEqual(float(rows[2.]['ceiling_ms']),797,delta=1)
