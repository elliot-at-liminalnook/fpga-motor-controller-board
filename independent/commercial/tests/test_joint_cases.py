"""Faults, healthy work and scores of the virtual joint, each with a hand calculation or a planted mistake. SPDX-License-Identifier: MIT
OUR SIMULATION. Everything here is about arithmetic and wiring, nothing about hardware."""
import copy, json, math, types, unittest
import numpy as np
from independent.commercial.joint import core
from independent.commercial.joint.cases import CASES, JOBS, KINDS, level1, play, report, scoring, work
from independent.commercial.joint.cases.contract import Cases, fake, fall, same_plant       # noqa: F401  run here
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Board, Fault, Report
from independent.commercial.joint.drives import split
J, G, N, H = data.J_LINK, data.G, data.RATIO, .4
READY = level1.TOP / 'build/joint/image/joint_x1.so'


def go(kind=None, value=0., part='drive', t=.19, job='short', drive=level1.image, m=None, end=None, **k):
    return play.run(JOBS[job], [m or data.heavy(conf=level1.CHECK)], faults=[Fault('x', t, part, kind, value=value)] if kind else [], drive=drive, end=end, **k)


class Lists(unittest.TestCase):
    def test_what_the_goal_asks_for_is_on_the_list(self):
        have = {(f.part, f.kind) for c in CASES.values() for f, _ in c.faults}
        for part, kinds in {'drive': 'enc_freeze enc_jump enc_noise phase_sensor_dead current_stuck current_scaled current_drift wrong_volts volts_share volts_believed hang clock_stop crash winding_hot gear_slip gear_broken health_broken health_stuck stage_ignores_off lead_cut mute', 'bus': 'lost late repeat wrong',
                            'supply': 'battery_lost sag clamp_dead battery_refuses', 'neighbour': 'power', 'brake': 'no_grip', 'board': 'processor_dead', 'host': 'silent'}.items():
            for k in kinds.split(): self.assertIn((part, k), have)
        self.assertGreaterEqual(sum(c.group == 'pairs' for c in CASES.values()), 15)

    def test_every_job_in_every_state(self): self.assertEqual({(s.job, s.state) for i in range(len(work.STATES)) for s in work.shifts(i)}, {(j, s) for j in work.WORK for s in work.STATES})

    def test_overload_by_hand(self):
        """Peak of a minimum-jerk move: 5.7735 x distance / time^2. 1 rad in 0.25 s: 92 rad/s2, under the drive's setting of 100. With the push it needs over 40 A but less than the 60 A the drive may use: near the ceiling. Friction and a machine's own errors then push it over, so a stop is right and 'overload' is not healthy work."""
        j = JOBS['overload']; ts = np.arange(.5, .8, 1e-4); a = np.array([j.plan(0, t)[2] for t in ts]); self.assertAlmostEqual(a.max(), 5.7735 / .0625, delta=.1); push = np.array([next((nm for t, _, nm in reversed(j.push) if t <= x), 0.) for x in ts])
        i = ((a * (J + data.J_ROTOR * N * N) + G * np.cos([j.plan(0, t)[0] for t in ts]) - push) / N / data.KT25).max(); self.assertTrue(40 < i < 60, i)


class Draws(unittest.TestCase):
    def test_moments_cover_the_whole_work_evenly(self):
        """8 machines, 8 equal parts of the work laid end to end: one each. And holding still, slow and fast all come up."""
        s = play.strikes('development', 8); span, a = {}, 0.
        for j in work.WORK: span[j] = a; a += JOBS[j].end - play.LAST - play.begins(j)
        self.assertEqual(sorted(int((span[x.job] + x.t - play.begins(x.job)) / a * 8) for x in s), list(range(8))); v = [abs(JOBS[x.job].plan(0, x.t)[1]) for x in play.strikes('development', 64)]; self.assertGreater(sum(x < .1 for x in v), 12); self.assertGreater(sum(x > 1.5 for x in v), 10); self.assertGreater(sum(.1 <= x <= 1.5 for x in v), 3)

    def test_the_few_for_level_0_move(self):
        """The first three moments for level 0 were all at rest, so the two levels were compared without any motion. Now fast, slow and still take turns, and they are moments of the big table."""
        for stream in ('development', 'selection'):
            m = play.mixed(stream, 3); v = [abs(JOBS[x.job].plan(0, x.t)[1]) for x in m]; self.assertTrue(v[0] > 1.5 > v[1] >= .1 > v[2], v); self.assertLessEqual(set(m), set(play.strikes(stream, 16)))

    def test_same_stream_same_strikes_other_stream_others(self): self.assertEqual(play.strikes('development', 5), play.strikes('development', 5)); self.assertNotEqual([x.t for x in play.strikes('development', 5)], [x.t for x in play.strikes('selection', 5)])

    def test_values_stay_in_their_range_with_both_signs(self):
        c = CASES['weak wrong voltage']; s = play.strikes('development', 1)[0]; v = [play.aim(c, play.replace(s, unit=i), 'development')[0].value for i in range(40)]; self.assertTrue(all(.05 <= abs(x) <= .3 for x in v)); self.assertTrue(min(v) < 0 < max(v))


@unittest.skipUnless(READY.exists(), 'python3 -B -m independent.commercial.joint.image.build')
class Strikes(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.free = go()

    def same(self, a, b, until):
        k = int((a.trace['t'] < until - 1e-9).sum())
        self.assertGreater(k, 700)
        for n in a.trace: np.testing.assert_array_equal(a.trace[n][:k], b.trace[n][:k], n)

    def test_nothing_shows_before_the_fault(self):
        """One fault of each way of planting: inside the drive, around the gear, on the bus, around the board, in the supply. Bit for bit the same until it strikes."""
        for p, k, v in (('drive', 'enc_noise', .01), ('drive', 'gear_slip', 5.), ('bus', 'late', .02), ('board', 'lines_stuck', 0.), ('supply', 'sag', 28.8)): self.same(self.free, go(k, v, p, end=.24), .19)

    def test_the_added_faults_change_nothing_by_themselves(self):
        from independent.commercial.joint.image import level1 as I
        self.same(self.free, go(drive=I.drive), 1.)

    def test_every_drive_fault_does_something(self):
        """A battery that 'sagged' without any change was our own mistake of 2026-12-22. So each fault must change what the joint does or what the wires show. Those that matter only in a stop are named here."""
        silent = {'guard_dead', 'stage_ignores_off', 'stop_stuck', 'reset_broken', 'health_stuck', 'winding_hot'}; value = dict(hang_full=1., enc_jump=.08, enc_noise=.02, current_scaled=.4, current_drift=100., wrong_volts=.5, volts_share=.2, volts_believed=.3, winding_hot=200., limit_lost=40., reads=4000., order_misread=math.tau, gear_slip=3.); seen = lambda r: (r.trace, r.recorder.rows())
        def edges(kind):
            with play.Rig(JOBS['short'], [data.heavy(conf=level1.CHECK)], drive=level1.host if kind == 'volts_believed' else level1.image, faults=[Fault('x', .13, 'drive', kind, value=value.get(kind, 0.))] if kind not in (None, 'as host') else []) as r:
                if kind == 'as host': r.drives[0].inner.close(); return
                out = []
                try:
                    while r.t < .165: r.step(); out.append((r.out[0].gear_nm, r.out[0].edge_t, bool(r.said[0] and r.said[0].t > .14), r.said[0].count if r.said[0] else 0))
                except RuntimeError: out.append('broke')
                return out
        a = edges(None)
        for k in KINDS['drive']:
            if k not in silent | {'volts_believed'}:
                with self.subTest(k): self.assertNotEqual(edges(k), a)

    def test_supply_and_message_faults_do_something(self):
        v = self.free.trace['branch_v'][766]; near = go('power', 1000., 'neighbour', end=.2).trace['branch_v'][766]; sag = go('sag', 28.8, 'supply', end=.2).trace['branch_v']; self.assertAlmostEqual(v - near, 1000 / v * .02, delta=.08); self.assertAlmostEqual(np.abs(sag[762:775] - 28.8).min(), 0., delta=.5)      # Row 766 is 1.5 ms after the fault. 1000 W / 37.8 V x 0.02 ohm = 0.53 V
        a = self.free.trace['j0.q']
        for k, v in (('lost', 1.), ('repeat', 0.), ('wrong', .05), ('late', .02)): r = go(k, v, 'bus', end=.26); self.assertTrue(r.stopped_t is not None or np.abs(r.trace['j0.q'] - a[:len(r.trace['j0.q'])]).max() * H > 1e-4, k)

    def test_a_broken_coupling_falls_freely(self):
        """Nothing holds the link: speed after 20 ms is G cos q / J x t = 17.28 x 0.995 / 0.18 x 0.020 = 1.91 rad/s downwards, whatever the drive does. 3 %."""
        r = go('gear_broken', t=.1, end=.12); T = r.trace; k = T['t'] >= .1 - 1e-9; dv = T['j0.qd'][k][-1] - T['j0.qd'][k][0]; self.assertAlmostEqual(dv / (-G * math.cos(.1) / J * (T['t'][-1] - T['t'][k][0])), 1., delta=.03)

    def test_a_slipping_gear_carries_just_its_limit(self):
        """8 N.m against 17.2: the link must accelerate with (17.2 - 8) / 0.18 = 51 rad/s2 while the gear slides. 5 %."""
        r = go('gear_slip', 8., t=.1, end=.13); T = r.trace; k = T['t'] >= .105; self.assertLessEqual(T['j0.gear'][T['t'] > .1003].max(), 8. + 1e-9); a = np.polyfit(T['t'][k], T['j0.qd'][k], 1)[0]; self.assertAlmostEqual(a / (-(G * math.cos(.1) - 8.) / J), 1., delta=.05)

    def test_a_wrong_voltage_drives_the_current_that_ohm_says(self):
        """2 % of full voltage and no dead time: 0.02 x 0.95 x V / sqrt(3) over the winding's resistance, near the current that holds the load, so the joint hardly moves. 6 %."""
        m = data.heavy(conf=level1.CHECK); m['joint']['bridge']['deadtime_s'] = 0.; q = m['joint']['motor']; want = .02 * .95 * 37.8 / math.sqrt(3) / (q['r_ohm'] + q['path_ohm']); r = go('wrong_volts', .02, t=.1, m=m, drive=level1.host, end=.106); self.assertAlmostEqual(r.trace['j0.iq_a'][-8:].mean() / want, 1., delta=.06)

    def test_the_first_answer_is_not_trusted(self):
        """core.Rig asks before the drive's program has read its angle. The answer 0 put the turn count one off for start angles near half a motor turn: the drive refused to move and the joint fell, unwatched. Here the first question comes 2 ms later."""
        r = play.healthy('development', 0, work.Shift('creep down', 'as built')); self.assertTrue(r['done'], r); self.assertFalse(r['stopped'], r); self.assertLess(r['unexplained_energy'], 1e-3)


@unittest.skipUnless(READY.exists(), 'python3 -B -m independent.commercial.joint.image.build')
class TheScoreCanFail(unittest.TestCase):
    @classmethod
    def setUpClass(cls): s = play.Strike(0, 'lower', 'as built', .75); cls.bay = play.Bay('development', s)

    def test_a_joint_that_nobody_stops_is_not_called_stopped(self): r = self.bay.play(CASES['frozen, stop board stuck at run']); self.assertEqual(r['outcome'], 'not stopped'); self.assertGreater(r['past_plan_mm'], 200); self.assertGreater(r['beyond_healthy_mm'], 200)

    def test_a_frozen_drive_is_stopped_and_the_layer_named(self): r = self.bay.play(CASES['drive program frozen']); self.assertEqual((r['outcome'], r['first'], r['phase']), ('stopped', 'health timer', 'fast')); self.assertLess(r['noticed_ms'], .5); self.assertTrue(5 < r['beyond_healthy_mm'] < 80, r); self.assertGreater(r['recorded_before_ms'], 400)

    def test_a_drive_that_cannot_do_a_fault_is_not_tested(self):
        class Refuses(level1.FaultyHost):
            def inject(self, kind, on=True, value=0.): raise KeyError(kind)
        b = copy.copy(self.bay); b.drive = lambda m: Refuses(m['joint'], seed=m['seed']); r = b.play(CASES['drive program frozen']); self.assertEqual(r['outcome'], 'not tested'); z = report.by_case([r])['drive program frozen']; self.assertIsNone(z['bad']); self.assertEqual(z['outcomes'], {'not tested': 1})

    def test_a_nervous_board_is_counted(self):
        """A board that stops for no reason at 0.4 s: one machine of one, so at least 5 % of machines (0.05 = exact limit for 1 of 1)."""
        class Nervous(play.Board):
            def step(self, h, x): return super().step(h, play.replace(x, stop_asked=x.t > .4))
        old, play.Board = play.Board, Nervous
        try: r = play.healthy('development', 0, work.Shift('hold', 'as built'))
        finally: play.Board = old
        self.assertTrue(r['stopped']); f = scoring.false_stops([r]); self.assertAlmostEqual(f['machines']['at_least'], .05); self.assertEqual(f['machines']['at_most'], 1.)


class Arithmetic(unittest.TestCase):
    def test_exact_limits_known_from_tables(self):
        """0 of 59 machines: at most 1 - 0.05^(1/59) = 4.95 %. 0 of 8: 31.2 %."""
        self.assertAlmostEqual(scoring.exact(0, 59)['at_most'], 1 - .05**(1 / 59), places=9); self.assertAlmostEqual(scoring.exact(0, 8)['at_most'], .3123, places=4); self.assertEqual(scoring.exact(8, 8)['at_most'], 1.)

    def test_machines_count_once_not_runs(self):
        """Ten machines, an hour each, one of them stopped 50 times: 1 of 10 machines, and the rate limit is -ln(1 - 0.394) = 0.50 an hour, not 50 / 10."""
        f = scoring.false_stops([dict(machine=i, stopped=i == 3, seconds=72.) for i in range(10) for _ in range(50)]); self.assertEqual((f['machines']['bad'], f['machines']['machines'], f['runs_stopped']), (1, 10, 50)); self.assertAlmostEqual(f['simulated_hours'], 10.); self.assertAlmostEqual(f['per_hour_at_most_95'], -math.log(1 - .39416), delta=1e-3)

    def test_the_other_way_is_beyond_too(self):
        """A healthy stop sinks 0.05 rad. The fault throws the hand UP by 0.03: 12 mm beyond, though it moved less than the healthy one."""
        flat = lambda t: 0 * t; a, h = fake(lambda t: np.clip((t - 1) * 3, 0, .03), flat), fake(lambda t: np.clip(-(t - 1) * 3, -.05, 0), flat); z = scoring.score(a, h); self.assertAlmostEqual(z['beyond_healthy_mm'], 12., delta=1e-6); self.assertAlmostEqual(z['past_plan_mm'], 12., delta=1e-6)

    def test_a_joint_held_up_by_its_motor_is_not_stopped(self): a = fake(lambda t: 0 * t, lambda t: 0 * t); self.assertTrue(scoring.score(a)['held']); a.trace['j0.gates'][:] = 1.; a.trace['j0.brake'][:] = 0.; self.assertFalse(scoring.score(a)['held'])

    def test_a_joint_that_falls_from_a_held_shaft_is_not_stopped(self): a = fake(lambda t: -np.clip(t - 1, 0, 9), lambda t: 0 * t); a.trace['j0.rotor_rad'][:] = 0.; self.assertFalse(scoring.score(a)['held'])

    def test_who_was_first(self):
        """The drive's own error ends the pulses, so it comes before the quiet wire, though the trace shows it later. A stop that everybody ordered is nobody's discovery."""
        a = fake(lambda t: 0 * t, lambda t: 0 * t); a.trace['j0.fault'] = 68. * (a.trace['t'] > 1.0005); a.trace['j0.gates'] = 1. * (a.trace['t'] < 1.0005); a.log = [(1.0002, 0, 'health wire quiet: brake'), (1.003, 0, 'reset')]; x = scoring.acts(a, 1.); self.assertEqual([y[1] for y in x], ['drive error check', 'health timer', 'watcher'])
        self.assertEqual(scoring.new([(50., 'watcher', 'reset'), (9., 'watcher', 'joint too fast')], [(51., 'watcher', 'reset')]), [(9., 'watcher', 'joint too fast')])

    def test_an_error_code_that_comes_with_the_next_answer(self):
        """At level 0 the error code is known only from the drive's next answer, 2 ms after it stopped itself. The first joined table therefore called the same stop 'drive watchdog' at level 0 and 'drive error check' at level 1."""
        a = fake(lambda t: 0 * t, lambda t: 0 * t); a.trace['j0.gates'] = 1. * (a.trace['t'] < 1.0005); a.trace['j0.fault'] = 75. * (a.trace['t'] > 1.0025); a.log = []; self.assertEqual([y[1:] for y in scoring.acts(a, 1.)], [('drive error check', 'error 75')])
        a.trace['j0.fault'][:] = math.nan; self.assertEqual(scoring.acts(a, 1.)[0][1], 'drive watchdog')

    def test_permission_is_not_the_watchdog(self):
        """Found by a reviewer: a silent robot computer was filed under 'error check' at level 1 and 'watchdog' at level 0, though the same permission ran out."""
        a = fake(lambda t: 0 * t, lambda t: 0 * t); a.trace['j0.gates'] = 1. * (a.trace['t'] < 1.0005); a.trace['j0.fault'] = 67. * (a.trace['t'] > 1.0005); a.log = []; a.codes = level1.drives.CODES; self.assertEqual(scoring.acts(a, 1.)[0][1:], ('permission', 'error 67'))

    def test_a_drive_that_has_not_begun_did_not_stop(self):
        """A fault from time zero: the transistors are still off then, and that was counted as 'the drive switched itself off'."""
        a = fake(lambda t: 0 * t, lambda t: 0 * t); a.log = []; a.trace['j0.fault'] = 0 * a.trace['t']; a.trace['j0.gates'] = 1. * (a.trace['t'] > .002); self.assertEqual(scoring.acts(a, 0.), []); a.trace['j0.gates'][500:] = 0.; self.assertEqual([round(x[0]) for x in scoring.acts(a, 0.)], [500])

    def test_a_limit_is_not_a_fault(self):
        """Codes of vendor/moteus/fw/error.h. 99 while running: the drive works on at its current limit. In fault mode, or below 96: a fault. Another maker's 200 and more stay faults."""
        self.assertEqual([split(10, 99), split(1, 99), split(10, 95), split(10, 96), split(10, 106), split(10, 107), split(10, 200), split(10, 0)], [(0, 99), (99, 0), (95, 0), (0, 96), (0, 106), (107, 0), (200, 0), (0, 0)])

    def test_three_questions_are_counted_apart(self):
        """Four runs by hand: one stopped by itself near, one far, one ordered stop that nobody noticed, one fall; and one refused."""
        r = lambda case, outcome, wrong=5., first='watcher': dict(case=case, outcome=outcome, wrong_mm=wrong, off_path_mm=9., first=first); z = report.three([r('drive program frozen', 'stopped'), r('battery lost', 'stopped', 26.), r('brake weak', 'stopped', first=None), r('gear slips', 'not stopped'), r('battery sags', 'not tested')])
        self.assertEqual([(z['itself'][k], z['ordered'][k], z['falls'][k]) for k in ('runs', 'stopped', 'near', 'noticed', 'refused')], [(2, 1, 1), (2, 1, 0), (1, 1, 0), (2, 0, 1), (1, 0, 0)])

    def test_outcomes(self): o = scoring.outcome; self.assertEqual([o(dict(held=h), d, off, a) for h, d, off, a in ((True, [1], 0, False), (False, [1], 0, False), (False, [], 9., False), (False, [], .1, False), (False, [], .1, True))], ['stopped', 'not stopped', 'missed', 'no effect', 'not stopped'])

    def test_published_tables_come_from_their_numbers(self):
        for f in sorted(report.OUT.glob('*.json')):
            if 'made' in (d := json.loads(f.read_text())):
                lay = d['made'].get('layers'); self.assertEqual((report.layer_table if lay else report.table)(d), f.with_suffix('.md').read_text()[:-1], f.name); self.assertEqual(report.tidy(json.loads(json.dumps((report.layer_summary if lay else report.summary)(d['faults'], d['healthy']), default=float))), d['summary'])


if __name__ == '__main__': unittest.main()
