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
        """The bent knee pushes 34 N.m through 15:1 with 0.083 N.m/A and 0.024 ohm (openstack's motor list): 27 A, 27 W of copper heat. With small capacitors, 0.1 mF a drive, six drives store 0.41 J down to 8 V and die after 15 ms. Within 15 %."""
        keep, R.CAP = R.CAP, 1e-4
        try:
            b = R.Bot('crouch', None); b.go(5.4); b.trace(1); b.strike(5.4, 'left_hip_yaw', 'frozen', 'carry'); b.go(5.405); nm = b.rows()['nm'][-1][:6]; m = R.S.MOTORS['M8325s']; watts = sum(1.5 * m['r'] * (x / R.RATIO / m['kt'])**2 for x in nm); t = 5.413
            while not b.state()['dead_branches'] and t < 5.45: t += 2e-4; b.go(t)
        finally: R.CAP = keep
        hand = 6 * .5 * 1e-4 * (37.8**2 - 64) / watts; self.assertAlmostEqual((t - 5.413) / hand, 1, delta=.15); self.assertGreater(H.branch(watts), .045)      # with the real 1.2 mF they outlive the 45 ms they must hold
    def test_exact_limits(self):
        """Clopper and Pearson, from tables: 0 of 10 allows 30.8 %, 10 of 10 at least 69.2 %, 22 of 24 is 73.0 to 99.0 %."""
        self.assertAlmostEqual(T.bound(0, 10)[1], .3085, 3); self.assertAlmostEqual(T.bound(10, 10)[0], .6915, 3); lo, hi = T.bound(22, 24); self.assertAlmostEqual(lo, .730, 2); self.assertAlmostEqual(hi, .990, 2)


    def test_a_braked_robot_falls_no_faster_than_its_height_allows(self):
        """All brakes closed adds no energy. A rigid pole tipping over spins at most at sqrt(2 m g h / I) = 4.7 per s, on top of what it had. The head point, 1.4 m up, then moves at most at 6.6 m/s. (With healthy joints still pushing, some falls were faster.)"""
        b = H.body(); top = math.sqrt(2 * b['m'] * H.G * b['h'] / b['forward']) * 1.4; heads = [r['head'] for r in T.load('final', 'confirmation') if r.get('rule') == 'all brake' and r['fell'] is not None]; self.assertGreater(len(heads), 20); self.assertLess(max(heads), top * 1.05); self.assertGreater(max(heads), .6 * top)
    def test_the_drive_model_breaks_down_only_after_a_fall(self): self.assertFalse([r for r in T.load('final', 'confirmation') if 'cut_short' in r and r['fell'] is None])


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
        b = R.Bot('stand', None); b.go(3.); b.strike(3., 'left_knee', 'frozen', 'settle', then='sink'); b.go(9., stop=True); self.assertGreater(b.state()['fell'], 0)
    def test_a_fast_hand_is_not_a_dropped_load(self):
        """Our first score called every hand going down faster than 1 m/s a dropped load. A healthy robot lowers its hands at 1.07 m/s, so that score was thrown out."""
        b = R.Bot('lift', None); b.go(2.45); b.trace(20); b.go(6.); r = b.rows(); self.assertLess(np.gradient(r['hl'], r['t']).min(), -1.)
    def test_braking_on_one_foot(self):
        b = R.Bot('step', None); t = air(b); b.go(t); b.strike(t, 'left_knee', 'frozen', 'brake'); self.assertFalse(b.go(t + 3, stop=True))
class Page(unittest.TestCase):
    def test_tables_are_the_saved_results(self): self.assertEqual(DOC.read_text(), T.fill(DOC.read_text()))
    def test_fresh_robots(self):
        for part, stream, n in (('final', 'confirmation', 40), ('wires', 'wiring', 40), ('kinds', 'extra', 40), ('after', 'extra', 40)): r = T.load(part, stream); self.assertEqual(len({x['u'] for x in r}), n); self.assertFalse([x for x in r if 'error' in x])
    def test_finding_first_limits_last_no_private_paths(self):
        t = DOC.read_text(); self.assertTrue(re.findall(r'^## (.*)', t, re.M)[-1].startswith('What this does not show'))
        for f in [DOC, *Path(R.__file__).parent.rglob('*.*')]:
            if f.suffix in ('.md', '.py', '.cpp', '.json'): self.assertNotIn('/ho' + 'me/', f.read_text(), f)


if __name__ == '__main__': unittest.main()
