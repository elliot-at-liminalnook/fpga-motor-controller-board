"""Checks of studies/stepping: hand sums, planted faults, replay without a simulator, and the numbers the report quotes. SPDX-License-Identifier: MIT.
    bin/light python3 -B -m unittest independent.commercial.tests.test_stepping      (from the repository's top folder)"""
import ctypes as C, json, math, re, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies import stepping as S
from independent.commercial.studies.stepping import study as T
DOC = Path(__file__).resolve().parents[3] / 'docs/independent-commercial/topics/STEPPING.md'; RES = S.HERE / 'results'; G = 9.81
SHORT = dict(place=2, ahead=0)                                                     # two steps on the spot: about 8 s


def walk(u=('development', 1), run=True, **k):
    w = S.Walk(u, **k)
    if run: w.go()
    return w


class ByHand(unittest.TestCase):
    def test_plan_obeys_the_pendulum_equation(self):
        """c - (h/g) c'' = p, worked out again from the finished plan. Within 0.2 mm."""
        R, dt, _, h, _, _ = S.plan(); c, p = R[:, 48:50], R[:, 53:55]; a = (c[2:] - 2 * c[1:-1] + c[:-2]) / dt**2; self.assertLess(np.abs(c[1:-1] - h / G * a - p[1:-1]).max(), 2e-4)

    def test_planted_error_in_the_plan_is_seen(self):
        R, dt, _, h, _, _ = S.plan(); c, p = R[:, 48:50], R[:, 53:55]; a = (c[2:] - 2 * c[1:-1] + c[:-2]) / dt**2; self.assertGreater(np.abs(c[1:-1] - 1.1 * h / G * a - p[1:-1]).max(), 2e-3)

    def test_floor_carries_the_weight(self):
        """The floor's push summed over the walk = weight x time + mass x change of speed (nil). Within 0.5 %."""
        w = walk(None, steps=SHORT); z = w.state(); self.assertTrue(w.good(), z); self.assertAlmostEqual(z['impulse_z'] / (w.mass * G * z['t']), 1, delta=.005)

    def test_hip_roll_torque_standing_on_one_leg(self):
        """Mid step, the carrying hip holds up everything except the leg below it: sum of m g (y - y_hip). Trunk upright, nearly still, so 12 % is allowed for the slow sway and lean."""
        w = walk(None, run=False, steps=SHORT); w.trace(20); w.go(); r = w.rows(); a, b = w.moves[0][:2]; i = (r['s'] > a + .35 * (b - a)) & (r['s'] < a + .65 * (b - a)); L = w.body.model.links; Q = w.plan[int((a + b) / 2 / w.pdt)]
        pos, R = [], []                                                            # places of all parts in the plan's own pose
        for l in L:
            if l.up < 0: A, o = np.eye(3), np.zeros(3)
            else:
                q = Q[S.NAMES.index(l.joint)] if l.joint else 0.; x = np.asarray(l.axis); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); A = R[l.up] @ np.asarray(l.R) @ (np.eye(3) + math.sin(q) * K + (1 - math.cos(q)) * K @ K); o = pos[l.up] + R[l.up] @ np.asarray(l.p)
            R.append(A); pos.append(o)
        hip = next(k for k, l in enumerate(L) if l.joint == 'left_hip_roll'); below = {hip}
        for k, l in enumerate(L):
            if l.up in below: below.add(k)
        y = pos[hip][1]; hand = sum(l.m * G * (y - (pos[k] + R[k] @ np.asarray(l.c))[1]) for k, l in enumerate(L) if k not in below); got = abs(np.median(r['nm_left_hip_roll'][i])); self.assertAlmostEqual(got / abs(hand), 1, delta=.12, msg=f'{got} {hand}')

    def test_the_return_meter_can_read_more_than_nothing(self):
        """Slow steps return nothing. Quick high ones do, so the nil is a result and not a dead meter."""
        self.assertEqual(walk(('selection', 1), steps=SHORT).state()['leg_j'], 0.); self.assertGreater(walk(('selection', 1), steps=SHORT | dict(both=.5, one=.5, lift=.08)).state()['leg_j'], .05)


class Supply(unittest.TestCase):
    def test_power_is_heat_plus_shaft(self):
        """With no dead time, our sum (copper + switches + shaft) and joint.hpp's own supply current (volts x amps, plus the same switch loss, which it leaves out) must agree within 2 %."""
        old = S.joint
        try: S.joint = lambda *a, **k: old(*a, **k) | dict(bridge=dict(deadtime_s=0.)); z = walk(steps=SHORT).state(); self.assertAlmostEqual(z['book'] / (z['in_j'] - z['back_j']), 1, delta=.02)
        finally: S.joint = old
    def test_dead_time_is_not_a_load_on_the_battery(self):
        """Failure kept: joint.hpp charges the supply for the volts dead time takes away. With the bought drives that is nearly twice the true power."""
        z = walk(steps=SHORT).state(); self.assertGreater(z['book'] / (z['in_j'] - z['back_j']), 1.5)


class SensorsOnly(unittest.TestCase):
    def test_same_orders_with_no_simulator_attached(self):
        """The controller alone, fed the recorded sensor answers, gives the same orders to the last bit. So it used nothing else."""
        w = walk(run=False, steps=SHORT); w.L.st_talk(w.h, 1); w.go(6.); n = 24 * 3 + 6 + 24 * 5; a = w._get(w.L.st_said).reshape(-1, n); np_, parts, foot, shape, gains = w.model
        c = w.L.st_ctl(np_, parts, foot, shape, gains, w.hz, w.plan, len(w.plan), w.pdt, *w.drawn, w.marks, len(w.marks), 0, int(w.after)); o = np.zeros(120)
        for i, x in enumerate(a):
            w.L.st_ctl_step(c, x[:24].copy(), x[24:48].copy(), x[48:72].copy(), x[72:78].copy(), o); self.assertTrue(np.array_equal(o, x[78:]), i)
        w.L.st_ctl_free(c); self.assertGreater(len(a), 1400)

    def test_controller_source_names_no_truth(self): self.assertFalse(re.search(r'b\.o\b|\bbody\b|hits|fault\(', (S.HERE / 'walk.hpp').read_text().split('namespace wk')[1]))


class Walks(unittest.TestCase):
    def test_a_robot_never_used_for_tuning_takes_all_nine_steps(self):
        w = walk(('selection', 1)); z = w.state(); self.assertTrue(w.good(), z); self.assertGreater(z['cx'], .3); self.assertGreaterEqual(z['lands_l'] + z['lands_r'], 9)

    def test_planted_faults_make_it_fall(self):
        """The check can fail: a leg drive that lets go, balance feedback turned off, and a gear with no torque each bring it down."""
        w = walk(run=False, steps=SHORT); w.event(4., 'off', 'left_knee'); w.go(); self.assertFalse(w.good()); self.assertFalse(walk(gains=dict(k=-1., ki=0.)).good()); self.assertFalse(walk(steps=SHORT, amps=.4, tmax=.4).good())


class FailuresKept(unittest.TestCase):
    """Each one stopped the robot while this was being written."""
    def test_slow_tilt_filter_falls(self): self.assertFalse(walk(('development', 18), gains=dict(tau_u=4.)).good()); self.assertTrue(walk(('development', 18)).good())
    def test_package_position_limit_stops_a_walking_robot(self):
        """The package's 0.5 motor turns (0.26 rad at 12:1) is for standing. In a step it makes a drive stop itself (code 49)."""
        w = walk(('selection', 1), change={'servo.fault_position_error': .5}); self.assertFalse(w.good()); self.assertIn(49, w.joints()['trip'].astype(int)); self.assertTrue(walk(('selection', 1)).good())

    def test_falling_for_17_ms_while_the_drives_switch_on(self):
        """The body sensor reads almost nothing in free fall. Used as a plumb line there, it gave nonsense angles and the run blew up at 18 ms. The controller now waits until rest0 before it trusts it."""
        old = S.ready
        try: S.ready = lambda y: y; w = walk(run=False, steps=SHORT); w.L.st_talk(w.h, 1); w.go(.05); a = w._get(w.L.st_said).reshape(-1, 198); self.assertLess(a[:, 77].min(), .5 * G); w.go(); self.assertTrue(w.good())
        finally: S.ready = old


class Review(unittest.TestCase):
    """What the outside review of 2026-12-22 found missing. Each was modelled as perfect before."""
    def test_a_tilted_body_sensor_reads_tilted(self):
        """Failure kept: the program passed zeros here whatever the setting said. By hand: for the first 1.2 s the controller does not listen to this sensor, so both robots move alike, and a sensor tilted by e sees gravity G lean by e: e_y G forward and e_x G sideways."""
        d = []
        for m in (0., 1.): w = walk(run=False, steps=SHORT, imu=dict(mount=m * S.DEG)); w.L.st_talk(w.h, 1); w.go(1.2); a = w._get(w.L.st_said).reshape(-1, 198)[:, 75:78]; d.append(a[100:].mean(0) / G)
        got, want = np.abs(d[1] - d[0])[:2], np.abs(w.unit['mis'][[1, 0]]) * S.DEG; np.testing.assert_allclose(got, want, rtol=.05); self.assertGreater(want.max(), 5e-3)

    def test_the_joint_sensor_can_be_wrong(self):
        """One joint, by hand: first answer = true angle + bend(angle) + its own zero error. Zeroed in the starting pose, the bend there is gone."""
        for home in (False, True):
            w = walk(run=False, steps=SHORT, second=dict(own_zero=.01, bend=.02, home=home)); w.L.st_talk(w.h, 1); w.go(.003); q = w._get(w.L.st_said)[:24]; q0 = w.plan[0, :24]; u = w.unit; bend = .02 * (.8 * np.sin(q0 + u['ph1']) + .2 * np.sin(2 * q0 + u['ph2'])); np.testing.assert_allclose(q - q0, .01 * u['zero2'] + (0 if home else bend), atol=5e-4)

    def test_planted_sensor_errors_bring_it_down(self): self.assertFalse(walk(('selection', 1), spread=dict(zero=.06)).good()); self.assertFalse(walk(('selection', 1), imu=dict(mount=6 * S.DEG)).good())

    def test_floor_springs_by_hand(self):
        """The reviewer's sum: four corners 0.09 m from the middle resist a forward tilt with 4 k x^2. An unsteered robot needs m g h. At 20 kN/m 648 against about 310 N.m/rad, at 10 kN/m they are equal. But sideways, at 0.035 m, even 20 kN/m gives only 98, and the robot walks: steering from the body sensor makes up for it. So the scan, not this sum, sets the need."""
        w = walk(run=False, steps=SHORT); need = w.mass * G * w.height; self.assertAlmostEqual(need, 310, delta=15); self.assertAlmostEqual(4 * 2e4 * S.HALF[0]**2, 648, delta=1); self.assertLess(4 * 2e4 * S.HALF[1]**2, need / 3); f = saved('floor')['result']; self.assertGreater(f['moteus, 20 kN/m']['good'], 20); self.assertLess(f['moteus, 10 kN/m']['good'], 6)


def saved(n): return json.loads((RES / f'{n}.json').read_text())
class Report(unittest.TestCase):
    def test_results_come_from_this_code(self):
        for n in T.PARTS: self.assertIn(saved(n)['code'], (T.version(), T.FIRST), n)
        for n in ('confirm', 'dropconfirm', 'latch', 'retuned', *T.REVIEW): self.assertEqual(saved(n)['code'], T.version(), n)
        self.assertEqual(saved('confirm')['result'], saved('before/confirm')['result']); self.assertEqual(saved('before/confirm')['code'], T.FIRST)      # the added sensor errors, switched off, change nothing
    def test_robots_are_counted_once(self):
        for n in [*T.SCANS, *T.REVIEW]:
            for k, x in saved(n)['result'].items(): self.assertEqual(x['good'] + len(x['failed']), x['robots'], (n, k)); self.assertEqual(len(set(x['failed'])), len(x['failed']))
    def test_tables_in_the_report_are_the_saved_ones(self):
        t = DOC.read_text()
        for n in re.findall(r'<!-- table (\w+) -->', t):
            body = t.split(f'<!-- table {n} -->')[1].split('<!-- end -->')[0].strip(); self.assertEqual(body, T.markdown(n).strip(), n)
        self.assertGreaterEqual(t.count('<!-- table '), 5); self.assertIn('What this does not show', t.strip().split('\n## ')[-1])
    def test_the_reviews_numbers_in_the_prose(self):
        """These sentences are not in a table that `report` fills, so a rerun could leave them stale."""
        t = DOC.read_text(); q = saved('retuned')['result']; g = [q[f'sensor on the motor only, {k}']['good'] for k in ('settings as before', 'its own settings')]; s = [q[f'{k} kN/m, settings for a soft floor']['good'] for k in (10, 14, 20)]
        for x in (f"{saved('latch')['result']['one leg drive lets go']['up']} of 24 stayed up", f'from {g[0]} to {g[1]} finished', f'{s[0]}, {s[1]} and {s[2]} of 24 finished at 10, 14 and 20 kN/m', f'{g[1]} of 24 did'): self.assertIn(x, t)
        self.assertNotIn('@', t.split('## Terms')[0])
    def test_silent_drive_range_by_robot(self): x = saved('dropconfirm')['result']['hold where it is (10) | undo or finish, whichever is nearer']; self.assertEqual(x['up'], sum(int(v.split('/')[0]) for v in x['by_robot'].values())); self.assertIn(f"from {round(48 * x['worst_robot'])} to {round(48 * x['best_robot'])} of 48", DOC.read_text())
    def test_one_saved_robot_comes_out_the_same_again(self):
        x = saved('delay')['result']['0 ms']; r = T.one((('selection', 2), {})); self.assertEqual(r['good'], 2 not in x['failed'])


if __name__ == '__main__': unittest.main()
