"""The leg of studies/wholeleg: its mechanics by hand, by balance and against openstack/robot; its runs; and the tables of topics/WHOLELEG.md. SPDX-License-Identifier: MIT
OUR SIMULATION. These tests are about arithmetic, wiring and book-keeping. None says how a real leg behaves."""
import math, types, unittest, unittest.mock
from dataclasses import replace
from pathlib import Path
import numpy as np
from independent.commercial.joint.host import EVERY
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Fault
from independent.commercial.openstack import robot as rb
from independent.commercial.studies.wholeleg import body as B, page as PG, rig as R, study as S
G = 9.81; TOP = Path(S.HERE).parents[1]; DOC = TOP.parents[1] / 'docs/independent-commercial/topics/WHOLELEG.md'
BEFORE = 'a7cbd62e1053cab5'      # study.py before its last repair


def fly(seed=3, held=False, lift=1.):
    g = np.random.default_rng(seed); l = B.Leg(B.shape(), g.uniform(-.8, .8, 3) + [0, 1., 0], held=True, lift=lift); l.g.held = int(held); l.g.q[2] = .2 * (not held); l.g.v[:] = list(g.uniform(-2, 2, 6) * (0 if held else 1)); l.g.v[3:] = list(g.uniform(-3, 3, 3)); l.set(); l.e0 = l.stored(); return l, g


class Mechanics(unittest.TestCase):
    def test_pendulum_by_hand(self):
        """Body held, knee and ankle frozen by making shin and foot almost weightless: the thigh is a plain pendulum. Exact period from 90 degrees: 4 K(sin 45) sqrt(I / (m g c)), with K from the arithmetic-geometric mean."""
        s = B.shape(); s = {**s, **{n: dict(m=1e-7, c=(0., -1e-6), I=1e-9) for n in ('shin', 'foot')}}; l = B.Leg(s, (math.pi / 2, 1.2, 0.), held=True, lift=2.); l.g.lo[:] = [-99.] * 4; l.g.hi[:] = [99.] * 4; t = 0.; h = 1e-4; was = l.q[0]; cross = []
        while len(cross) < 3:
            l.step(h, (0, 0, 0)); t += h
            if was * l.q[0] < 0: cross.append(t - h * l.q[0] / (l.q[0] - was))
            was = l.q[0]
        a, b = 1., math.cos(math.pi / 4)
        for _ in range(6): a, b = (a + b) / 2, math.sqrt(a * b)
        m, c, I = s['thigh']['m'], -s['thigh']['c'][1], s['thigh']['I']; self.assertAlmostEqual((cross[2] - cross[0]) / (2 * math.pi / a * math.sqrt((I + m * c * c) / (m * G * c))), 1., delta=1e-5)

    def test_energy_and_momentum(self):
        """In the air, end stops taken away, joints pushing: what the joints put in is what the leg gains, sideways momentum stays, downward momentum grows by weight x time, turning momentum about the centre of mass stays."""
        l, g = fly(lift=4.); l.g.lo[:], l.g.hi[:] = [-99.] * 4, [99.] * 4; a = l.sums(); T = .2; tau = g.uniform(-15, 15, 3) * [1, .3, .02]
        for _ in range(4000): l.step(5e-5, tau)
        b = l.sums(); M = a['mass']; spin = lambda x: x['turning'] - (x['cz'] * x['px'] - x['cx'] * x['pz']); moved = abs(l.work) + a['kinetic']; self.assertEqual(list(l.g.work)[1:3], [0., 0.])      # neither floor nor end stop was touched
        self.assertLess(abs(l.work - l.lost - (l.stored() - l.e0)) / moved, 1e-6); self.assertAlmostEqual(a['px'], b['px'], delta=1e-6 * M); self.assertAlmostEqual(b['pz'] - a['pz'], -M * G * T, delta=1e-6 * M); self.assertAlmostEqual(spin(a), spin(b), delta=1e-5)

    def test_end_stops_balance_better_with_smaller_steps(self):
        """Seen: a foot thrown into its end stop and the floor at 57 rad/s left 0.008 J of 50 J unexplained. It is the step, not a missing cause: 16 times smaller steps leave at least 20 times less."""
        left = []
        for n in (4, 64):
            l, g = fly(); l.SUB = n; tau = g.uniform(-15, 15, 3)
            for _ in range(4000): l.step(5e-5, tau)
            self.assertLess(l.g.work[2], -1.); left.append(abs(l.work - l.lost - (l.stored() - l.e0)))
        self.assertLess(left[0], .02); self.assertLess(left[1], left[0] / 20)

    def test_landing_balances(self):
        """Dropped 20 mm onto the floor with springs in its joints: energy in = energy out, and the floor's push over time = weight x time + change of momentum."""
        l = B.Leg(B.shape(), R.fold(.35), held=True, lift=.02); l.free(); q0 = np.array(l.q); a = l.sums(); push = 0.; h = 5e-5; n = 6000
        for _ in range(n):
            l.step(h, B.needed(l.shape, q0, np.zeros(3), True) - 400 * (np.array(l.q) - q0) - 15 * np.array(l.qd)); push += h * (l.g.load[0] + l.g.load[1])
        b = l.sums(); self.assertGreater(l.lost, 1.); self.assertLess(abs(l.work - l.lost - (l.stored() - l.e0)), 1e-5 * a['potential']); self.assertAlmostEqual(push, a['mass'] * G * n * h + b['pz'] - a['pz'], delta=2e-3 * push)      # the push is read once a step, the last of four

    def test_accelerations_against_the_robot_engine(self):
        """200 poses, half of them with the foot in the floor: our planar matrix against openstack/robot, which works recursively in 3D. The two share the floor's formula and nothing else."""
        r = B.RobotLeg(B.shape(), R.fold(.5)).r; g = np.random.default_rng(1); worst = 0.; touched = 0
        for k in range(200):
            l = B.Leg(B.shape(), g.uniform(-.7, .7, 3) + [0, .9, 0], held=True, lift=float(g.uniform(-.01, .01))); l.g.held = 0; l.g.q[2] = float(g.uniform(-.2, .2)); l.g.v[:] = list(g.uniform(-2, 2, 6)); q, v = l.g.q[:], l.g.v[:]; tau = g.uniform(-40, 40, 3); a = np.zeros(6); l.L.leg_accel(l.g, tau, a)
            r.reset(q[3:], v[3:], base=[q[0], 0, q[1], 0, math.sin(q[2] / 2), 0, math.cos(q[2] / 2)], base_vel=[v[0], 0, v[1], 0, v[2], 0]); j, b = r.accel(tau); touched += l.g.load[0] + l.g.load[1] > 0; x = np.array([b[0], b[2], b[4], *j]); worst = max(worst, float(np.abs(a - x).max() / (1 + np.abs(x).max())))
        self.assertGreater(touched, 40); self.assertLess(worst, 1e-8)

    def test_a_landing_against_the_robot_engine(self):
        """The same fall with springs in the joints, stepped by both for 0.3 s."""
        q0 = np.array(R.fold(.35)); a = B.Leg(B.shape(), q0); b = B.RobotLeg(B.shape(), q0); ff = a.rest.copy()
        for l in (a, b): l.g.q[1] += .02
        b.r.reset(q0, base=[a.g.q[0], 0, a.g.q[1], 0, math.sin(a.g.q[2] / 2), 0, math.cos(a.g.q[2] / 2)]); far = 0.
        for _ in range(6000):
            for l in (a, b): l.step(5e-5, ff - 400 * (np.array(l.q) - q0) - 15 * np.array(l.qd))
            far = max(far, abs(a.g.q[1] - b.g.q[1]), *np.abs(np.array(a.q) - b.q))
        self.assertLess(far, 2e-5)

    def test_holding_torque_by_hand(self):
        """Knee of a folded leg, foot flat: weight of the body x how far the hip is behind the knee, and of the thigh x its own distance."""
        s = B.shape(); a = .6; x = .35 * math.sin(a); hand = -G * (s['body']['m'] * (x - 0.) + s['thigh']['m'] * (x + s['thigh']['c'][1] * math.sin(a))); self.assertAlmostEqual(B.needed(s, R.fold(a), np.zeros(3), True)[1], hand, delta=1e-9 * abs(hand)); self.assertAlmostEqual(B.Leg(s, R.fold(a)).rest[1], hand, delta=.03 * abs(hand))      # on soft ground the leg leans a little

    def test_a_locked_leg_tips_over_its_heel(self):
        """Seen: with all three brakes closed the leg stood for a second, leaned 3 degrees, and was on its way over the heel. An early version called that standing. By hand a stiff leg on its heel needs the turning energy m g (sqrt(d^2 + z^2) - z),
        d from heel to centre of mass, z its height: a little less push must come back, a little more must fall. The joints here are springs of 8 kN.m/rad, so the leg is nearly one piece."""
        def go(k):
            l = B.Leg(B.shape(), R.fold(.5)); s = l.sums(); d = s['cx'] - s['sole_x'] + .06; z = s['cz'] - s['sole_z']; q0 = np.array(l.q); ff = l.rest.copy(); M = np.zeros((6, 6)); f = np.zeros(6); l.L.leg_mass(l.g, np.array(l.g.q[:]), np.zeros(6), M, f)
            u = np.array([-(l.g.q[1] - s['sole_z']), l.g.q[0] - (s['sole_x'] - .06), -1., 0, 0, 0]); w = k * math.sqrt(2 * s['mass'] * G * (math.hypot(d, z) - z) / (u @ M @ u)); l.g.v[:] = list(w * u); l.set()
            for _ in range(int(1.6 / 5e-5)):
                l.step(5e-5, ff - 8e3 * (np.array(l.q) - q0) - 20 * np.array(l.qd))
                if abs(l.g.q[2]) > .6: return True
            return False
        self.assertFalse(go(.85)); self.assertTrue(go(1.15))

    def test_a_slow_topple_is_not_called_standing(self):
        """One rule, and the run may not end before the whole window of that rule was quiet. The first round had a second rule, 'slow for 0.3 s', which passed legs that had just leaned 0.7 degrees."""
        r = dict(fell=False, error=None, reach_mm=-20., drift_deg=.1, sunk_mm=12.); self.assertEqual([PG.ended({**r, **x}) for x in ({}, dict(reach_mm=-75.), dict(drift_deg=.7), dict(error='x'), dict(fell=True))], ['stands', 'tipping', 'rocks', 'error', 'fell']); self.assertGreaterEqual(R.QUIET_S, .75)
        t = np.arange(0, 2, 1e-3); x = {'t': t, 'body.tilt': np.radians(np.where(t > 1.6, 2., 0.))}; self.assertAlmostEqual(S.drift(x), 2., delta=.05); self.assertLess(S.drift({**x, 'body.tilt': x['body.tilt'] * 0}), 1e-9)

    def test_a_rocking_leg_is_not_at_rest(self):
        """Seen: a locked leg rocks 7 degrees once in about 2 s. At the end of a swing it is slow for longer than 0.1 s, and the run was ended there as 'at rest'. By hand it is under STILL for 2 STILL / (A w^2), and w^2 = 8 / s^2: a swing over 1.8 degrees cannot be taken for rest."""
        self.assertLess(2 * R.STILL / (math.radians(1.8) * 8), R.QUIET_S)

    def test_distance_to_the_edge_by_hand(self):
        """Heel 60 mm behind, toe 120 mm in front of the ankle."""
        self.assertEqual([S.edge(np.array(c, float)) for c in ([0], [0, 100, 10], [-55, 100], [30, 130])], [60, 20, 5, -10])

    def test_a_leg_on_the_move_comes_to_rest_further_on(self):
        """Stiff leg as a pendulum on its foot: it comes to rest v sqrt(z / g) ahead of its centre of mass when it moves forward, and behind when it moves back."""
        l = B.Leg(B.shape(), R.fold(.5)); s = l.sums(); x = 1e3 * (s['cx'] - s['sole_x']); far = 1e3 * .2 * math.sqrt((s['cz'] - s['sole_z']) / G)
        for sign in (1, -1): l.g.v[0] = sign * .2; self.assertAlmostEqual(R.Rig.reach(types.SimpleNamespace(link=l)), x + sign * far, delta=.01 * far)

    def test_the_masses_come_from_the_robot(self):
        s = B.shape(); self.assertAlmostEqual(2 * sum(s[n]['m'] for n in ('body', 'thigh', 'shin', 'foot')), s['robot_kg'], places=6); self.assertAlmostEqual(s['robot_kg'], 43.52, delta=.01)

    def test_a_swinging_foot_clears_the_floor(self):
        j = R.JOBS['swing']; l = B.Leg(B.shape(), j.q0, True, j.lift); low = 9.
        for t in np.linspace(0, j.end, 111): l.g.q[3:] = [j.plan(i, t)[0] for i in range(3)]; x = l.sums(); low = min(low, *(B._joints(l.g)[3][1] - math.sin(x['sole_tilt']) * f + math.cos(x['sole_tilt']) * l.g.fz - l.g.r for f in l.g.fx))
        self.assertGreater(low, .04)

    def test_a_swinging_leg_never_expects_the_body(self):
        """Seen: a missing landing time made the robot computer load the swinging leg with the body's weight from the start, and the watcher stopped it."""
        for n, j in R.JOBS.items(): self.assertEqual([j.standing(t) for t in (0., .3, j.end)], [0., 0., 0.] if n == 'swing' else [0., 0., 1.] if n == 'step down' else [1., 1., 1.])


def rock(unit, bend, seconds=6., **gains):
    """The balance program on a leg whose joints are plain springs instead of drives, so that long standing is cheap. Swing of the body's lean in each second, degrees."""
    ms = R.machines(('development', unit)); q0 = np.array(R.fold(bend)); job = replace(R.JOBS['stand'], q0=list(q0)); l = B.Leg(ms[0]['shape'], q0); tilt = R.Tilt(ms[0]['seed']); host = R.LegHost(job, ms, [data.heavy() for _ in ms], B.shape(), tilt); ff = host.ahead(0, list(q0), np.zeros(3)); x = q0; k = 0; out = []
    with unittest.mock.patch.dict(R.BALANCE, gains):
        for n in range(int(seconds / 1e-4)):
            t = 1e-4 * n; tilt.sample(t, l.g.q[2])
            if t >= k * EVERY - 1e-9: k += 1; a, h = host.balance(t, list(q0), [(t, q) for q in l.q]); x = q0 + [h, 0, a]
            l.step(1e-4, ff + 320 * (x - l.q) - 6 * np.array(l.qd)); out.append(l.g.q[2])
    return np.degrees([np.ptp(out[i:i + 10000]) for i in range(0, len(out), 10000)])


class Balance(unittest.TestCase):
    def test_a_healthy_leg_does_not_rock_itself_over(self):
        """Seen: the first balance program had no damping of the leaning speed. Every job is under 1.5 s and passed, but a healthy leg's swings grew from 1 to 2 degrees in 5 s and would have ended in a fall, which would have been booked against whatever stop was being tried."""
        old = rock(1, .35, ankle_d=0., ankle_s=1., hip_s=.8); new = rock(1, .35); self.assertGreater(old[-1], 1.5 * old[1]); self.assertLess(new[-1], .15)

    def test_balance_goes_on_after_a_stop(self):
        """The whole case for braking one joint only rests on this. A body tipped forward 0.05 rad must move the ankle and hip orders, before a stop and after it, and the knee's not."""
        def orders(tilt, stopped):
            ms = R.machines(); q = R.fold(.5); h = R.LegHost(R.JOBS['stand'], ms, [data.heavy() for _ in ms], B.shape(), types.SimpleNamespace(old=tilt)); h.zero = [0.] * 3; h.k = 100; h.told = .1 if stopped else None
            return np.array([c['joint_rad'] for _, _, c in h.orders(.2, [None] * 3, [(.2, x) for x in q])])
        for stopped in (False, True): d = orders(.05, stopped) - orders(0., stopped); self.assertGreater(abs(d[0]), .02); self.assertGreater(abs(d[2]), .02); self.assertEqual(d[1], 0.)


class Whole(unittest.TestCase):
    """Real drives in the joints. Short, because each run costs seconds."""
    def test_a_copied_run_is_the_same_run(self):
        """study.py copies the process at the moment of the fault. The same fault given from the start must end bit for bit the same, and before the fault nothing may differ from a healthy run."""
        f = Fault('x', .12, 'drive', 'hang', joint=1); m = R.machines(('development', 900)); a = R.run('stand', m, end=.2, faults=[f], h=1e-4)
        with R.Rig(R.JOBS['stand'], m, h=1e-4) as g:
            while g.t < .12 - 1e-9: g.step()
            x = S.child(g, lambda r: r.strike(f), .2); early = g.trace.table()
        k = a.trace['t'] >= .12 - 1e-9; np.testing.assert_array_equal(a.trace['body.z'][k], x['body.z']); np.testing.assert_array_equal(a.trace['j1.q'][a.trace['t'] < .12 - 1e-9], early['j1.q'][early['t'] < .12 - 1e-9]); self.assertEqual(x['log'][0][1], 1); self.assertLess(x['log'][0][0] - .12, 2e-3)

    def test_both_bodies_and_both_steps_agree(self):
        """Our planar leg against openstack/robot under the same drives, and 100 us between exchanges against 50."""
        f = [Fault('x', .10, 'drive', 'hang', joint=1)]; go = lambda **k: R.run('stand', R.machines(), end=.17, faults=f, **k).trace; a, b, c = go(h=1e-4), go(h=1e-4, body=B.RobotLeg), go(h=5e-5); self.assertGreater(a['body.z'][0] - a['body.z'][-1], .004); self.assertAlmostEqual(a['body.z'][-1], b['body.z'][-1], delta=2e-5); self.assertAlmostEqual(a['body.z'][-1], c['body.z'][-1], delta=3e-4)

    def test_first_fall_by_hand(self):
        """Nobody turns the frozen knee and the brake grips only after about 20 ms. By hand the hip then sinks as a folding leg with the motor's inertia behind the gear: angle' ' = m g 2 l sin a / (4 l^2 m sin^2 a + 4 N^2 J)."""
        m = R.machines(); t0 = .10; r = R.run('stand', m, end=t0 + .018, faults=[Fault('x', t0, 'drive', 'hang', joint=1)], h=5e-5); T = r.trace; z = float(np.interp(t0, T['t'], T['body.z']) - T['body.z'][-1]); s = B.shape(); w = s['body']['m'] + s['thigh']['m'] * (1 + s['thigh']['c'][1] / .35) ** 0; a = .5; x = math.sin(a); acc = w * G * 2 * .35 * x / (4 * .35**2 * w * x * x + 4 * data.RATIO**2 * data.J_ROTOR)
        gear = 1 - (data.FRIC[0] + data.FRIC[1] * w * G * .35 * x) / (w * G * .35 * x); hand = 2 * .35 * x * .5 * acc * gear * (.018 - 2e-4)**2; self.assertAlmostEqual(z / hand, 1., delta=.35)


class Stops(unittest.TestCase):
    def test_each_stop_does_what_its_name_says(self):
        """The knee drive freezes. Today: the branch opens after 10 ms and all three brakes close. Cut later: hip and ankle stay open and the branch on until the wait is over, then the same. Never cut: that for ever, and no false 'switch did not open'. Let go: no brake holds anything."""
        f = Fault('x', .12, 'drive', 'hang', joint=1); seen = {}
        def go(r, stop): r.choose(stop); r.strike(f)
        with unittest.mock.patch.dict(R.STOPS, {'cut later': dict(wait=.05)}), R.Rig(R.JOBS['stand'], R.machines(('development', 900)), h=1e-4, tape=False) as g:
            while g.t < .12 - 1e-9: g.step()
            for s in ('as the joint', 'cut later', 'never cut', 'let go'): x = S.child(g, lambda r: go(r, s), .20); seen[s] = {w: t - .12 for t, i, w in reversed(x['log'])}, x['brake'], [i for t, i, w in x['log'] if w == 'branch cut: brake'], x['log']
        cut = lambda s: seen[s][0].get('supply cut'); self.assertLess(cut('as the joint'), .02); self.assertAlmostEqual(cut('cut later'), .053, delta=.003); self.assertIsNone(cut('never cut')); self.assertEqual([len(seen[s][2]) for s in ('as the joint', 'cut later', 'never cut')], [2, 2, 0])
        for s in seen: self.assertFalse([w for _, _, w in seen[s][3] if 'did not open' in w or 'contactor' in w], s)
        self.assertGreater(min(seen['as the joint'][1]), 1.); self.assertEqual([b > 1. for b in seen['never cut'][1]], [False, True, False]); self.assertEqual(seen['let go'][1], [0.] * 3)

    def test_a_stage_that_ignores_off_is_really_planted(self):
        """Seen: joint/cases/faults.py plants this fault with value 0, which joint/cases/more.cpp reads as 'not broken'. The drive switched off after 0.5 ms, and the first round concluded that the branch cut had nothing to do. With value 1 and a broken reset lead the motor pushes on until the branch opens."""
        def go(r, v, stop): r.choose(stop); [r.strike(Fault('x', .12, 'drive', k, joint=1, value=w)) for k, w in (('wrong_volts', -.2), ('stage_ignores_off', v), ('reset_broken', 0.))]
        with R.Rig(R.JOBS['stand'], R.machines(('development', 900)), h=1e-4, tape=False) as g:
            while g.t < .12 - 1e-9: g.step()
            a, b, c = (S.child(g, lambda r: go(r, v, s), .18) for v, s in ((0., 'never cut'), (1., 'never cut'), (1., 'as the joint')))
        self.assertEqual([x['gates'][1] for x in (a, b, c)], [0., 1., 0.]); self.assertLess(a['heat_j'][1], .1 * b['heat_j'][1]); self.assertEqual([f.value for f, _ in S.ALL[S.HELD_ON].faults if f.kind == 'stage_ignores_off'], [1.])

    def test_the_tilt_sensor_is_wrong_and_late(self):
        """Fixed error up to 5 mrad, another one for each leg, 1 mrad of noise, and a reading that is 2 to 4 ms old."""
        x = [R.Tilt(k) for k in range(20)]; off = [y.off for y in x]; self.assertGreater(max(off) - min(off), 5e-3); self.assertLessEqual(max(map(abs, off)), 5e-3); y = x[int(np.argmax(np.abs(off)))]; old = []
        for k in range(4001): y.sample(k * 1e-3, 0. if k < 4000 else 1.); old.append(y.old)
        self.assertAlmostEqual(np.mean(old[10:]), y.off, delta=1e-4); self.assertAlmostEqual(np.std(old[10:]), 1e-3, delta=1e-4); self.assertLess(abs(y.old), .1); self.assertGreater(y.new, .9)

    def test_the_robot_computer_does_not_know_the_floor(self):
        m = R.machines(('confirmation', 100)); d = m[0]['floor_m']; self.assertTrue(4e-3 < abs(d) <= R.FLOOR_M); j = R.JOBS['step down']
        with R.Rig(j, m, h=1e-4, tape=False) as g: self.assertAlmostEqual(g.link.sums()['sole_z'], j.lift + d, delta=1e-9); self.assertEqual(g.host.inner.job.lands_at, R.LAND)

    def test_a_false_stop_is_watched_until_it_ends(self):
        """Seen: the first round ended every healthy run 0.15 s after its job. This leg, stopped for no reason while landing, was written down as standing. It falls 1.3 s later."""
        r, = S.well(('confirmation', 10, 'step down', 0.), floor=False); self.assertTrue(r['stopped']); self.assertEqual(PG.ended(r), 'fell'); self.assertGreater(r['seconds'], 1.5)


class Page(unittest.TestCase):
    def test_every_table_comes_from_the_stored_results(self):
        t = DOC.read_text(); self.assertEqual(PG.fill(t, PG.table()), t)

    def test_the_results_belong_to_these_files(self):
        """Every table's result must have been made by the study files as they are now, or the page has to be made again. One exception, known by its checksum: study.py stopped with an error on a leg that was down before its fault. Three lines cured that after most runs were done; the next test replays a stored run.
        The joint's files may move on while it is being finished: then the page has to say so."""
        now = S.state_of(); me = 'studies/wholeleg/study.py'; mine = lambda x: {k: v if k != me or v != BEFORE else now[me] for k, v in x.items() if 'wholeleg' in k}; moved = set()
        for n in ('healthy', 'again', 'faults', 'load', 'drops'): d = PG.load(n); self.assertEqual(mine(d['files']), mine(now), n); moved |= {k for k in now if k != me and now[k] != d['files'].get(k)}
        if moved: self.assertIn('older files of the joint', DOC.read_text(), moved)

    def test_a_stored_run_comes_out_the_same(self):
        """Leg 108 again, healthy up to its moment, then switched off without a brake."""
        old, = [r for r in PG.load('faults')['rows'] if (r['leg'], r['stop'], r['joint'], r['case']) == (108, 'let go', 1, S.SHORT[0])]; job, t0 = S.moment('confirmation', 108); self.assertEqual([old['job'], old['t']], [job, t0])
        with R.Rig(R.JOBS[job], R.machines(('confirmation', 108)), h=S.STEP, tape=False) as g:
            while g.t < t0 - 1e-9: g.step()
            x = S.child(g, lambda r: (r.choose('let go'), r.strike(Fault('x', t0, 'drive', 'hang', joint=1))), t0 + 3)
        new = S.tidy(S.score(x, x, x, job, t0)); self.assertTrue(old['fell']); self.assertEqual({k: new[k] for k in ('fell_ms', 'edge_mm', 'reach_mm', 'peak_a', 'heat_j', 'log')}, {k: old[k] for k in ('fell_ms', 'edge_mm', 'reach_mm', 'peak_a', 'heat_j', 'log')})

    def test_no_run_ended_too_soon(self):
        for n in ('healthy', 'again'):
            for r in PG.load(n)['rows']:
                if r['stopped'] and not r['held'] and not r['fell']: self.assertTrue(r['seconds'] - r['stopped_at'] > S.WATCH - .01 or abs(r['drift_deg']) < .5, r)

    def test_nothing_is_missing(self):
        d = PG.load('faults'); ls = {r['leg'] for r in d['rows']}; self.assertEqual(len(ls), d['legs']); self.assertEqual(ls, set(range(100, 116))); self.assertEqual({r['leg'] for r in PG.load('healthy')['rows']}, set(range(100, 124)))
        for l in ls:
            x = [(r['case'], r['joint'], r['stop']) for r in d['rows'] if r['leg'] == l]
            if x[0][0] != 'run up': self.assertEqual({y for y in x if y[0] not in ('undisturbed', 'planned stop')}, {(c, j if c in S.EACH else None, w) for c, j, w in S.tries()})

    def test_the_drive_that_trips_the_branch_by_itself(self):
        """First round: 12 legs, knee frozen at full voltage, watchdog dead, reset lead broken. The branch trips by itself in under 1 ms, so the cut changes nothing. 4 fell."""
        x = PG.load('left_on')['rows']; a, b = ({r['leg']: r for r in x if r['stop'] == s} for s in ('as the joint', 'never cut')); self.assertEqual(len(a), 12)
        for l in a: self.assertLess(min(t for t, _, w in b[l]['log'] if w == 'branch voltage lost'), 1.); self.assertEqual([a[l][k] for k in ('fell_ms', 'edge_mm', 'reach_mm')], [b[l][k] for k in ('fell_ms', 'edge_mm', 'reach_mm')])
        self.assertEqual(sum(PG.ended(r) not in PG.UP for r in a.values()), 4)

    def test_numbers_in_the_text(self):
        """Facts the page states outside its tables. If a new run changes one, the text has to be written again."""
        self.assertEqual(PG.facts(), dict(
            hip={'legs': 12, 'further_from_the_edge_cut_later': 5, 'fell_today': [], 'fell_cut_later': []},
            knee={'legs': 12, 'further_from_the_edge_cut_later': 12, 'fell_today': [110, 114], 'fell_cut_later': []},
            ankle={'legs': 12, 'further_from_the_edge_cut_later': 8, 'fell_today': [110], 'fell_cut_later': [110]},
            standing_legs=12,
            spoiled=[],
            spoiled_fell=[],
            healthy_legs=24,
            stopped_legs=2,
            stopped_at_most=24,
            stopped_and_fell=[],
            fell_unstopped=[],
            why=[('swing', 'motor and joint angle disagree')],
            seconds=199,
            both_rounds={'legs': 48, 'stopped': 10, 'stopped_at_most': 33, 'landed_stopped': 5, 'fell': 4, 'fell_at_most': 18},
            first_round_wire=[3, 10],
            heavy_stopped={100: [137], 124: [132, 135, 137]},
            taken_for_a_stuck_clamp=[4, 2, 5],
            waits={0.3: [5, 3, 0], 1.0: [7, 1, 0], 2.0: [7, 1, 0]},
            heavy_saved_and_lost=[4, 2, 0, 0],
            again_landings=5,
            again_fell=[5, 7, 9, 10],
            again_fell_ms=[1473, 1602, 1899, 2031]))
        H = PG.load('healthy')['rows']; W = PG.load('well-confirmation')['rows']; self.assertEqual(sorted(round(r['most_track'], 3) for r in W if r['stopped'] and r['job'] == 'step down'), [.101, .101, .101, .101, .102]); self.assertEqual(sum(r['most_track'] > .098 for r in H if r['job'] == 'step down'), 3)
        self.assertEqual(sum(r['stopped'] and r['job'] == 'swing' and r['most_cross'] > .065 for r in H + W), 5); x = [r for r in PG.load('faults')['rows'] if r['case'] == S.HELD_ON and r['stop'] == 'never cut' and r['job'] != 'swing']; self.assertEqual(round(max(max(r['amps_end']) for r in x)), 33)


if __name__ == '__main__': unittest.main()
