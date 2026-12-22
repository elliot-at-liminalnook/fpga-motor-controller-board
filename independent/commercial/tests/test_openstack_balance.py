"""Standing with a body sensor: sensor against its data sheet, physics against hand calculations, controller fed by sensors only. SPDX-License-Identifier: MIT
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_openstack_balance      (from the repository root)"""
import json, math, unittest
import numpy as np
from independent.commercial.openstack import balance as B, robot, twin
from independent.commercial.openstack.balance import hand, study
from independent.commercial.openstack.interface import scene
STIFF_GEAR = dict(k_nm_rad=3e4, backlash_rad=0., d_nm_s_rad=2.); HARD = dict(k=2e5, kt=1e5, b=.3, ct=60.)
SMOOTH = dict(fric_fixed_nm=0., fric_load=0., backlash_rad=0.)


def frozen(angle, edge, shoves):
    """Every joint clamped, stiff gears, hard floor: the robot as one block. For each shove: does it go over the pushed edge?
    Coming back, it may still fall the other way: rocked onto its toes by 4.5 N.s it returns and goes over its heels, whose edge is nearer."""
    s = B.Stand('stiff', h=1e-4, ideal_drive=STIFF_GEAR, body=HARD, events=[(0., 'brake', None, 50.)]); s.settle(); s.trace(20); s.L.bl_save(s.h); c, n = math.cos(math.radians(angle)), math.sin(math.radians(angle)); ans = []
    for m in shoves:
        s.shove(m, angle, quick=False, after=1.5); r = s.rows(); out = c * (r['cx'] - r['fx']) + n * (r['cy'] - r['fy']); v = c * r['vx'] + n * r['vy']; back = np.flatnonzero((r['t'] > B.PUSH_T + B.PUSH_S) & (v < 0)); over = np.flatnonzero(out > edge + .03); ans.append(bool(len(over) and (not len(back) or over[0] < back[0])))
    return ans


class Physics(unittest.TestCase):
    def test_drawing_matches_simulated_robot(self):
        s = B.Stand('stiff'); d = hand.drawing(); z = s.state(); self.assertAlmostEqual(d['m'], s.mass, 9); self.assertAlmostEqual(d['h'], z['cz'], 9); self.assertAlmostEqual(d['x'], z['cx'], 9)

    def test_tipping_forwards_and_sideways(self):
        """A frozen robot goes over an edge at the shove one equation gives, within -8 and +3 %. (Halving gave 6.13, 3.50 and 6.79 against 6.45, 3.66 and 7.12 N.s by hand; the floor and the toe balls give a little.)"""
        d = hand.drawing(); high = d['trunk'] + B.HIGH
        for angle, edge, axis in ((0, .12 - d['x'], 1), (180, .06 + d['x'], 1), (90, .125, 0)): x = hand.rigid(edge, axis, high); self.assertEqual(frozen(angle, edge + (abs(d['x']) if angle != 90 else 0), (.92 * x, 1.03 * x)), [False, True], (angle, x))

    def test_books(self):
        """Energy: what the joints, the shove, the floor and the bearings put in is what the robot has. Momentum: floor push + shove - weight."""
        s = B.Stand('balance', h=5e-5); a = s.state(); self.assertTrue(s.shove(3., 0., quick=False)); z = s.state(); E = lambda x: x['kinetic'] + x['potential']; put = sum(z['w_' + k] for k in ('joint', 'push', 'contact', 'bearing')); self.assertLess(abs(E(z) - E(a) - put), 1e-3); self.assertGreater(z['w_push'], .3)
        for k, v, extra in (('jx', 'vx', 3.), ('jy', 'vy', 0.), ('jz', 'vz', -s.mass * B.G * z['t'])): self.assertLess(abs(z[k] + extra - s.mass * z[v]), 2e-3)

    def test_half_step_and_early_stop(self):
        """Half the time step and running every trial to the end move the largest shove by less than the search step."""
        a = B.Stand('balance', h=1e-4); x = a.largest(0, 3., 5., .125); b = B.Stand('balance', h=5e-5); self.assertTrue(b.shove(x - .06)); self.assertFalse(b.shove(x + .19)); self.assertTrue(a.shove(x - .06, quick=False)); self.assertFalse(a.shove(x + .19, quick=False))
        for k, up in ((.5, True), (1.5, False)): self.assertEqual(a.shove(k * x, 0), up, k)

    def test_same_as_the_shared_parts(self):
        """This program's own loop against the environment's Python classes, stiff joints, message by message."""
        s = B.Stand('stiff', link=B.DIRECT, h=1e-4); s.run(.25); js = B._files(); q0 = np.array([j['q0_rad'] for j in js]); r = scene.Body(B.ROBOT / 'robot.urdf', dict(floor=True, free=True, pad=[])); r.reset(q0); t = twin.Twin(js, 1); tau = np.zeros(24)
        for n in range(2500):
            if n % 20 == 0:
                for j in range(24): t.command(j, n * 1e-4, dict(mode='position', pos_rad=9 * q0[j], vel_rad_s=0., ff_nm=0., kp_scale=1., kd_scale=1., max_torque_nm=6 / 9, timeout_s=.1))
            t.advance((n + 1) * 1e-4, r.q, r.qd, tau); r.step(1e-4, tau)
        a, z = r.sums()['com'], s.state(); t.close()
        for i, k in enumerate(('cx', 'cy', 'cz')): self.assertLess(abs(a[i] - z[k]), 1e-6)


class Sensor(unittest.TestCase):
    def test_noise_against_data_sheet(self):
        """Same motion with and without noise. A two-stage filter passes the noise of 1.11 x its corner. The data sheet's own pair, 0.014 deg/s per root hertz and 0.1 deg/s in 47 Hz, agrees with this kind of sum."""
        def heard(imu): s = B.Stand('stiff', 1000., imu=imu); s.talk(); s.run(3.); return s.said()
        a, b = heard({}), heard(dict(gyro_noise=0., acc_noise_xy=0., acc_noise_z=0.)); g = np.std((a['gyro'] - b['gyro'])[50:]) / B.DEG; z = np.std((a['acc'] - b['acc'])[50:, 2]) / B.G
        self.assertLess(abs(g / (.014 * math.sqrt(1.11 * 230)) - 1), .06); self.assertLess(abs(z / (190e-6 * math.sqrt(1.11 * 230)) - 1), .06); self.assertLess(abs(.014 * math.sqrt(47) / .1 - 1), .06)

    def test_offsets_and_age(self):
        """Never-zeroed offsets reach the controller at their data-sheet size, and a reading is late by its age plus the filter's sqrt(2)/(2 pi f)."""
        def heard(imu): s = B.Stand('stiff', 2000., imu=B.PERFECT | imu, unit_=('development', 1)); s.talk(); s.run(.5); return s.said()['gyro'][:, 1]
        u = B.unit(('development', 1))['gyro'][1]; a = heard({}); b = heard(dict(gyro_zero=B.DEG, levelled=False)); self.assertAlmostEqual(np.mean(b[200:] - a[200:]), u * B.DEG, 5)
        c = heard(dict(late_s=1e-3, gyro_hz=230.))
        best = min((np.std(np.interp(np.arange(300, 900) - k / 10, np.arange(len(a)), a) - c[300:900]), k / 10 * .5) for k in range(0, 80)); want = 1. + 1e3 * math.sqrt(2) / (2 * math.pi * 230) - 1e3 * math.sqrt(2) / (2 * math.pi * 900); self.assertLess(abs(best[1] - want), .26)


class Control(unittest.TestCase):
    def test_sees_only_sensors(self):
        """Replay: the controller alone, given only the recorded drive answers and body-sensor readings, asks for exactly the same."""
        s = B.Stand('balance', unit_=('development', 1)); s.talk(); s.shove(3., 30.); t = s.said(); c = B.Controller(); self.assertGreater(len(t['q']), 700)
        for k in range(len(t['q'])): o = c.step(t['q'][k], t['qd'][k], t['gyro'][k], t['acc'][k]); self.assertTrue(np.allclose(o, t['ask'][k], atol=1e-12))

    def test_reaches_the_no_step_limit(self):
        """Clean joints, clean sensor, instant messages, pushed at the weight centre, trunk not swung, ankles held to 6 N.m each: 90 to 103 % of what physics allows an ideal, instant controller. By hand the shove may use up what is left between
        the ankles' reach and the capture point the robot has just before it. Shoved soon after balance comes on, the robot still drifts and the room left differs: found when this test failed."""
        d = hand.drawing(); w = math.sqrt(B.G / d['h'])
        for when in (21.4, 24.):                                             # perfect gears rock for a long time: zero the gyro late
            s = B.Stand('balance', gains=dict(kh=0., rest0=20., rest1=21.), imu=B.PERFECT, link=B.DIRECT, ideal_drive=SMOOTH, push_t=when); s.settle(); z = s.state(); left = 12 / d['m'] / B.G - z['cx'] - z['vx'] / w; best = hand.capture(left); x = s.largest(0, 2., 5., .06, high=d['h'] - d['trunk'])
            print(f'  shove at {when} s: {left * 1e3:.0f} mm left, limit {best:.2f}, reached {x:.2f} N.s'); self.assertGreater(x, .9 * best); self.assertLess(x, 1.03 * best)

    def test_planted_faults_are_caught(self):
        """The shove test must be able to say no: joints that answer 80 ms late, or a limp robot, fall."""
        self.assertFalse(B.Stand('balance', err=dict(late=.08)).shove(2.5)); s = B.Stand('balance', events=[(5., 'off', None, 0.)], push_t=5.); self.assertTrue(s.run(8.)); z = s.state(); self.assertGreater(z['t'], 5.15); self.assertLess(z['kinetic'], s.mass * B.G * (.79 - z['cz']))

    def test_same_stance_removes_most_of_the_backward_gain(self):
        """Found by a reviewer: balance stands about 15 mm ahead of the ankles, the stiff robot about 6 mm behind, so the first comparison mixed stance with feedback. Leaned to the same place the stiff robot survives a backward shove
        that fells it as drawn, and balance still survives one that fells the leaned robot."""
        u = ('confirmation', 13); lean = [x['lean_mm'] for x in json.loads((B.HERE / 'results.json').read_text())['parts']['stance'] if x['unit'][1] == 13 and x['when'] == 6.][0]; when = dict(push_t=6.)
        a, b, c = B.Stand('stiff', unit_=u, **when), B.Stand('stiff', unit_=u, lean_m=lean / 1e3, **when), B.Stand('balance', unit_=u, **when); x, y, z = (study.ahead(s) for s in (a, b, c)); self.assertLess(abs(y - z), 1e-3); self.assertLess(x, z - .015)
        self.assertFalse(a.shove(2.75, 180)); self.assertTrue(b.shove(2.75, 180)); self.assertFalse(b.shove(3.25, 180)); self.assertTrue(c.shove(3.25, 180))

    def test_a_late_drive_hurts_our_program(self):
        """A defect of our balance program, not repaired: 2 ms more delay wakes a buzz in the gears. When a filter cures it, this test must be turned round."""
        f = lambda late: B.Stand('balance', unit_=('confirmation', 15), push_t=6., h=5e-5, err=dict(late=late)).shove(3., 0); self.assertTrue(f(0.)); self.assertFalse(f(2e-3))

    def test_a_weak_brake_is_not_a_brake(self):
        """Whole robot braked after a slipped knee sensor, 6 N.m joints: 7 N.m holds, 2 N.m does not."""
        f = lambda grip: study.loss('left_knee', 'whole robot braked', ('confirmation', 13), 'jump', .45, grip=grip)['down']; self.assertEqual((f(7.), f(2.)), (0, 1))

    def test_wrong_joint_zeros_reach_the_controller(self):
        """They were drawn for every robot and never used. The first answer of each joint must be off by exactly its own error, and the true robot must then stand elsewhere."""
        u = ('confirmation', 14); f = lambda z: (lambda s: (s.talk(), s.run(.5), s.said()['q'][0], s.state()['cx']))(B.Stand('stiff', unit_=u, zero=z)); a, b = f(0.), f(.0175); np.testing.assert_allclose(b[2] - a[2], .0175 * B.unit(u)['zero'], atol=1e-4); self.assertGreater(abs(b[3] - a[3]), 1e-3)

    def test_stands_without_a_push(self):
        """Found late, by standing longer than a shove trial: with 20 K of gyro drift left in, five of six development robots leaned over by themselves within 40 s. The tilt filter dropped the accelerometer
        whenever the two disagreed, so it could never recover. `slow` very long gives that old filter back; zeroing the gyro at 0.3 s, while the stiff robot still rocks, plants the wrong zero."""
        s = B.Stand('balance', unit_=('development', 4)); s.trace(200); self.assertFalse(s.run(16.)); r = s.rows(); self.assertLess(np.ptp(r['cx'][r['t'] > 8.]), .01); bad = dict(rest0=.3, rest1=.6, tau_u=4.)
        self.assertTrue(B.Stand('balance', unit_=('development', 2), gains=bad | dict(slow=1e9, kb=0.)).run(16.)); self.assertFalse(B.Stand('balance', unit_=('development', 2), gains=bad).run(16.))


class Report(unittest.TestCase):
    def test_every_table_row_is_from_the_saved_results(self):
        from independent.commercial.openstack.balance import tables
        doc = (B.TOP.parents[1] / 'docs/independent-commercial/topics/BALANCE.md').read_text()
        r = json.loads((B.HERE / 'results.json').read_text()); self.assertEqual(r['gains'], B.GAINS)
        for name, rows in tables.tables(r).items():
            for x in rows: self.assertIn(x, doc, name)

    def test_climb_finds_the_first_fall(self):
        """A shove that fails below one that works must count as a failure."""
        class Fake(B.Stand):
            def __init__(self): self.h = None
            def shove(self, x, angle, **k): return x < 1.9 or 2.4 < x < 3.1
        self.assertEqual(Fake().climb(0), 1.75)


if __name__ == '__main__': unittest.main()
