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
    def test_a_bump_past_the_hand_limit_fells_a_locked_robot(self):
        """By hand a bump from the front of more than 10.6 N.s puts the weight centre past the soles, whatever the joints do. 13 N.s must fell it and 5 must not."""
        self.assertAlmostEqual(H.bump('forward'), 10.6, delta=.1)
        for js, up in ((5., True), (13., False)): b = R.Bot('stand', None); b.go(3.); b.push(4., js, 180.); b.strike(3., 'left_hip_yaw', 'gentle', 'brake'); self.assertEqual(b.go(8., stop=True), up, js)


class Timing(unittest.TestCase):
    def test_stop_runs_as_the_virtual_joint_says(self):
        """Frozen program: reset at 3.5 ms, branch cut at 13 ms, brake at 90 % at the robot's own grip time."""
        b = R.Bot('stand', None); b.go(3.); b.trace(1); b.strike(3., 'left_knee', 'frozen', 'carry'); b.go(3.06); r = b.rows(); t = r['t'] - 3.; self.assertAlmostEqual(t[np.nonzero(r['cut'])[0][0]], .013, delta=2e-4); self.assertEqual(b.state()['out'], 6)
    def test_times_are_still_those_of_the_virtual_joint(self):
        """plant.cpp has brake 0.2 ms, reset 3.5 ms and cut 13 ms written in. If joint/ changes its stop, this fails. Its three joints cut at 12.5 to 13 ms."""
        for r in json.loads((R.HERE.parents[1] / 'joint/results/leg.json').read_text())['rows']:
            t = {what: ms for ms, j, what in r['log'] if j == 1}; self.assertEqual((t['health wire quiet: brake'], t['reset']), (.2, 3.5))
            if 'supply cut' in t: self.assertTrue(12.4 < t['supply cut'] < 13.1)
    def test_no_cut_leaves_the_neighbours_alone(self):
        b = R.Bot('stand', None); b.go(3.); b.strike(3., 'left_knee', 'frozen', 'carry', cut=False); b.go(3.1); self.assertEqual(b.state()['out'], 1)
    def test_same_robot_until_the_stop(self):
        """Every rule meets the same robot: bit for bit the same up to the stop."""
        b = R.Bot('step', ('development', 1)); b.go(4.); b.save(); o = []
        for p in R.POLICIES: b.back(); b.strike(4.2, 'left_knee', 'frozen', p); b.go(4.1999); o.append(b.q())
        for x in o[1:]: self.assertTrue(np.array_equal(o[0], x))


class TheRule(unittest.TestCase):
    """The recommended rule itself, on a walking robot. Added after a reviewer removed the rule and every test still passed."""
    def test_foot_down_plan_stopped_still_standing(self):
        b = R.Bot('step', None); t = air(b); b.go(t); b.trace(50); b.strike(t, 'left_knee', 'frozen', 'settle', wiring='a switch per joint'); self.assertTrue(b.go(t + 4, stop=True)); z, r = b.state(), b.rows()
        self.assertGreater(r['rz'][0] - r['lz'][0], .03); self.assertEqual(z['rate'], 0); self.assertLess(z['s'], b.marks[-1] - 5); self.assertLess(z['speed'], .02)      # the right foot was up; the plan stands still, long before its end
        for f, h in (('fl', 'lz'), ('fr', 'rz')): self.assertGreater(r[f][-1], 100, f); self.assertLess(abs(r[h][-1]), .005, h)                                          # each foot is on the floor and carries over 100 of 447 N
    def test_two_saved_robots_live(self):
        """Robots 9 and 10 of the confirmation set fall if the healthy joints carry on, and stand under the rule. Run again now, every saved number must come back."""
        saved = {(r['u'], r['rule']): r for r in T.load('final', 'confirmation') if r['task'] == 'step' and r.get('wiring') == 'a switch per joint'}
        for u in (9, 10):
            for r in T.robot((('confirmation', u), 'step', ('frozen',), ('carry on', 'settle'), ('a switch per joint',), 0, dict(lot=True))):
                s = saved[u, r['rule']]; self.assertEqual(r['fell'] is None, r['rule'] == 'settle')
                for k, v in r.items():
                    if isinstance(v, float): self.assertAlmostEqual(v, s[k], delta=.02 + .02 * abs(v), msg=(u, r['rule'], k))
                    else: self.assertEqual(v, s[k], (u, r['rule'], k))
    def test_hand_scores_against_the_traced_hands(self):
        """Hand travel and speed as scored, against the height of each hand written down at every step."""
        b = R.Bot('lift', None); b.go(4.6); b.trace(1); b.strike(4.6, 'left_knee', 'frozen', 'carry'); b.go(6.1); r, z = b.rows(), b.state(); down = max(r[h][0] - r[h].min() for h in ('hl', 'hr')); fast = max(-np.gradient(r[h], r['t']).min() for h in ('hl', 'hr'))
        self.assertGreater(down, .4); self.assertAlmostEqual(z['hand_sink'], down, delta=.002); self.assertAlmostEqual(z['hand_down'], fast, delta=.01); self.assertGreaterEqual(z['hand_v'], z['hand_down'])
    def test_nothing_stops_nothing_scored(self):
        """The comparison run without a stop: no brake closes and the plan goes on."""
        r = T.robot((('development', 1), 'step', ('none',), ('carry on',), ('one per limb',), 0, dict(lot=True)))[0]; self.assertIsNone(r['fell']); self.assertEqual((r['hv'], r['trips']), (0, 0))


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
    def test_a_locked_hip_can_crouch(self):
        """Our first page said no stopped robot can crouch. With only a hip joint stopped it can: the locked hip does not keep the leg long."""
        b = R.Bot('stand', None); b.go(3.); z = b.state()['z']; b.strike(3., 'left_hip_yaw', 'frozen', 'settle', then='sink', wiring='a switch per joint'); self.assertTrue(b.go(9., stop=True)); self.assertGreater(z - b.state()['z'], .1)
    def test_the_robot_computer_survives_a_fall(self):
        """stepping's program takes the root of the weight centre's height over the soles. Lying down with the feet up that is negative, and every order became NaN. The drives then broke down and 267 of 413 falls were cut short. Now the program counts as crashed and sends nothing more."""
        u = ('development', 1); t = T.moment(u, 'step', 0, 'air'); b = R.Bot('step', u); b.go(t - .004); b.strike(t, 'left_knee', 'frozen', 'carry'); b.go(t + 3); z = b.state(); self.assertGreater(z['fell'], 0); self.assertEqual(z['mute'], 1); self.assertTrue(np.isfinite(b.q()).all())
    def test_a_fast_hand_is_not_a_dropped_load(self):
        """Our first score called every hand going down faster than 1 m/s a dropped load. A healthy robot lowers its hands at 1.07 m/s, so that score was thrown out."""
        b = R.Bot('lift', None); b.go(2.45); b.trace(20); b.go(6.); r = b.rows(); self.assertLess(np.gradient(r['hl'], r['t']).min(), -1.)
    def test_braking_on_one_foot(self):
        b = R.Bot('step', None); t = air(b); b.go(t); b.strike(t, 'left_knee', 'frozen', 'brake'); self.assertFalse(b.go(t + 3, stop=True))
class Page(unittest.TestCase):
    def test_tables_are_the_saved_results(self): self.assertEqual(DOC.read_text(), T.fill(DOC.read_text()))
    def test_numbers_in_the_text(self):
        """The numbers that carry the advice, counted again from the saved runs."""
        t = DOC.read_text(); f = [r for r in T.both('final') if r.get('sound', True)]; weak = {(r['task'], r['u']) for r in T.both('control') if r.get('fell') is not None}
        def n(w=None, **k): x = [r for r in f if all(r[a] == b for a, b in k.items()) and (w is None or w(r))]; return f"{sum(r['fell'] is not None for r in x)} of {len(x)}"
        for s in (n(rule='settle', wiring='a switch per joint', task='step') + ' fell: one in each set', n(rule='settle', wiring='one per limb', task='step') + ' fell under the same rule', n(rule='all brake', wiring='one per limb', task='step') + ' fell. On a robot that is not stepping', n(lambda r: r['phase'] != 'air', rule='all brake', wiring='one per limb', task='step') + ' of those fell',
                  n(lambda r: r['task'] != 'step', rule='all brake', wiring='one per limb') + ' against ' + n(lambda r: r['task'] != 'step', rule='settle', wiring='one per limb').split()[0], n(lambda r: r['part'] not in ('knee', 'ankle_pitch'), rule='settle, crouch', wiring='a switch per joint') + ' fell, and that robot'): self.assertIn(s, t)
        self.assertEqual({(r['task'], r['u']) for r in f if r['rule'] == 'settle, crouch' and r['wiring'] == 'a switch per joint' and r['fell'] is not None and r['part'] not in ('knee', 'ankle_pitch')} - weak, set())
        a = [T.air(*g) for g in T.GROUPS]; k = [(sum(r['fell'] is not None for r in x), len(x)) for x in a]; self.assertIn(f'{sum(x for x, _ in k)} of {sum(y for _, y in k)}', t); [self.assertIn(f'{x} of {y}', t) for x, y in k]
        g = T.tally(T.load('bumps', 'bumps'), 'bump', 'rule', 'wiring'); self.assertEqual([g[10., r, w]['falls'] for r, w in (('all brake', 'one per limb'), ('settle', 'one per limb'), ('settle', 'a switch per joint'))], [50, 10, 2]); self.assertIn('50 of 96 felled a braked robot', t); self.assertIn('10 of 96, with only the bad joint cut 2 of 96', t)
        s = [r for g in T.GROUPS for r in T.load(*g) if r['task'] == 'step']; self.assertIn(f"{sum(r.get('sound') is False for r in s)} of {len({(i, r['u']) for i, g in enumerate(T.GROUPS) for r in T.load(*g) if r['task'] == 'step'})} stepping robots fell before", t)
    def test_fresh_robots(self):
        for part, stream, n in (('final', 'confirmation', 40), ('final', 'repeat', 40), ('control', 'confirmation', 40), ('control', 'repeat', 40), ('crouching', 'crouching', 24), ('news', 'news', 40), ('bumps', 'bumps', 24), ('wires', 'wiring', 40), ('kinds', 'extra', 40), ('after', 'extra', 40)): r = T.load(part, stream); self.assertEqual(len({x['u'] for x in r}), n); self.assertFalse([x for x in r if 'error' in x or part in ('final', 'crouching', 'news', 'bumps') and 'cut_short' in x])
    def test_finding_first_limits_last_no_private_paths(self):
        t = DOC.read_text(); self.assertTrue(re.findall(r'^## (.*)', t, re.M)[-1].startswith('What this does not show'))
        for f in [DOC, *Path(R.__file__).parent.rglob('*.*')]:
            if f.suffix in ('.md', '.py', '.cpp', '.json'): self.assertNotIn('/ho' + 'me/', f.read_text(), f)


if __name__ == '__main__': unittest.main()
