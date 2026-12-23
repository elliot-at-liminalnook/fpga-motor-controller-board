"""Checks of studies/robotstop: hand sums, planted faults, small cases kept from failures, and the numbers the page quotes. SPDX-License-Identifier: MIT.
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_robotstop      (from the repository's top folder)"""
import json, math, re, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies import robotstop as R
from independent.commercial.studies.robotstop import hand as H, study as T
DOC = Path(__file__).resolve().parents[3] / 'docs/independent-commercial/topics/ROBOTSTOP.md'


def air(b, n=2): a, z = b.moves[n][:2]; return R.REST0 + .5 * (a + z)               # a foot at the top of its step
class ByHand(unittest.TestCase):
    def test_a_statue_on_one_foot_falls_sideways_as_fast_as_by_hand(self):
        """All brakes closed on one foot: the lean grows as exp(k t), k = sqrt((m g h - floor stiffness) / inertia) = 2.8 per s. Within 15 %."""
        b = R.Bot('step', None); t = air(b); b.go(t - .01); b.trace(20); b.strike(t, 'left_hip_yaw', 'gentle', 'brake'); self.assertFalse(b.go(t + 3, stop=True)); r = b.rows(); i = r['t'] > t + .1
        x, v = r['t'][i], np.gradient(r['roll'][i], r['t'][i]); s = slice(len(x) // 6, len(x) // 2); got = np.polyfit(x[s], np.log(np.abs(v[s])), 1)[0]; self.assertAlmostEqual(got / H.statue(1, 'sideways')['grows'], 1, delta=.15)
    def test_a_statue_on_two_feet_stands_until_the_floor_is_too_soft(self):
        """By hand the floor and gears hold 588 N.m a radian against gravity's 317, and 249 on a floor four times softer. So the first stands and the second falls."""
        for k in (2e4, 5e3):
            b = R.Bot('stand', None, law=dict(k=k)); b.go(3.); b.strike(3., 'left_hip_yaw', 'gentle', 'brake'); up = b.go(10., stop=True); self.assertEqual(up, H.statue(2, 'forward', k)['stands'], k)
    def test_the_gap_before_the_brake_is_shorter_than_free_fall(self):
        """Nothing can fall faster than g x the time without torque."""
        b = R.Bot('crouch', None); t = 5.2; b.go(t); before = b.state(); b.strike(t, 'left_knee', 'frozen', 'carry'); b.go(t + .035); z = b.state(); g = H.gap(t1=.028); self.assertLess(z['body_down'], g['speed'] + .08); self.assertLess(before['z'] - z['z'], g['sinks'] + .08 * .035)
    def test_energy_on_a_cut_branch(self):
        """1/2 C V^2 of six drives down to 8 V is 4.9 J. At the watts really drawn that lasts as long as the simulation says, within 5 %."""
        self.assertAlmostEqual(H.branch(1.), 6 * .5 * 1.2e-3 * (37.8**2 - 64), delta=.01)
    def test_exact_limits(self):
        """Clopper and Pearson, from tables: 0 of 10 allows 30.8 %, 10 of 10 at least 69.2 %, 22 of 24 is 73.0 to 99.0 %."""
        self.assertAlmostEqual(T.bound(0, 10)[1], .3085, 3); self.assertAlmostEqual(T.bound(10, 10)[0], .6915, 3); lo, hi = T.bound(22, 24); self.assertAlmostEqual(lo, .730, 2); self.assertAlmostEqual(hi, .990, 2)


class Timing(unittest.TestCase):
    def test_stop_runs_as_the_virtual_joint_says(self):
        """Frozen program: reset at 3.5 ms, branch cut at 13 ms, brake at 90 % at the robot's own grip time."""
        b = R.Bot('stand', None); b.go(3.); b.trace(1); b.strike(3., 'left_knee', 'frozen', 'carry'); b.go(3.06); r = b.rows(); t = r['t'] - 3.; self.assertAlmostEqual(t[np.nonzero(r['cut'])[0][0]], .013, delta=2e-4); self.assertEqual(b.state()['out'], 6)
    def test_no_cut_leaves_the_neighbours_alone(self):
        b = R.Bot('stand', None); b.go(3.); b.strike(3., 'left_knee', 'frozen', 'carry', cut=False); b.go(3.1); self.assertEqual(b.state()['out'], 1)
    def test_same_robot_until_the_stop(self):
        """Every rule meets the same robot: bit for bit the same up to the stop."""
        b = R.Bot('step', ('development', 1)); b.go(4.); b.save(); o = []
        for p in R.POLICIES: b.back(); b.strike(4.2, 'left_knee', 'frozen', p); b.go(4.1999); o.append(b.q())
        for x in o[1:]: self.assertTrue(np.array_equal(o[0], x))


class Planted(unittest.TestCase):
    def test_a_knee_brake_that_does_not_grip(self):
        """With one leg's brakes dead and everything braked, a bent robot goes down. So the score can see a fall."""
        b = R.Bot('crouch', None); b.go(5.2)
        for j in range(12): b.L.rs_brake(b.b, j, 0., .02, .028)
        b.strike(5.2, 'left_knee', 'frozen', 'brake'); self.assertFalse(b.go(8., stop=True))
class Kept(unittest.TestCase):
    """Failures found on the way, cut down."""
    def test_a_locked_leg_cannot_crouch(self):
        """The idea 'sink into a crouch' fells a robot that has one locked leg, because that leg keeps its length."""
        b = R.Bot('stand', None); b.go(3.); b.strike(3., 'left_knee', 'frozen', 'settle', then='sink'); b.go(9.); self.assertGreater(b.state()['fell'], 0)
    def test_braking_on_one_foot(self):
        b = R.Bot('step', None); t = air(b); b.go(t); b.strike(t, 'left_knee', 'frozen', 'brake'); self.assertFalse(b.go(t + 3, stop=True))
if __name__ == '__main__': unittest.main()
