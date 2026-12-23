"""The careful handover and the holders after the gears (studies/holdarm). OUR SIMULATION around the maker's executed drive program. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_holdarm
Hand sums, the failures we met while building it, and that the page's tables come from the stored rows. It does not repeat the scoring runs."""
import copy, json, math, types, unittest, unittest.mock
import numpy as np
from independent.commercial.joint.cases import level1, play, work
from independent.commercial.joint.image import level1 as image
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Fault
from independent.commercial.studies.holdarm import compare, hold, parts, report, study
T0 = .2
READY = image.library('x1').exists(); GEAR = parts.WAYS[study.GEAR]; FULL = dict(way=GEAR, unit=dict(nm=60., grip_s=.028, k=1600., play=.015, drag=.61))


def go(faults=(), t=T0, end=.47, stop=True, job='hold', way=None, unit=None, **k): return hold.run(work.JOBS[job], [data.heavy()], end, way=way, unit=unit, faults=[Fault(n, a, p, n, value=v) for n, p, a, v in faults], stop_at=t if stop else None, **k)
def mm(r, t=T0): q = r.trace['j0.q']; return 400 * float(np.abs(q[r.trace['t'] >= t] - np.interp(t, r.trace['t'], q)).max())
words = lambda r: ' | '.join(w for _, _, w in r.log)


class Sums(unittest.TestCase):
    def test_drop_by_hand(self):
        """A level arm lets go: the small model against the hand sum. The hand sum keeps gravity constant, so 12 %."""
        w = dict(parts.brake(30., 1., spread=(40., 40.), strong=1.), k=(1e5, 1e5)); a = dict(q=np.zeros(1), v=np.zeros(1), load=np.array([parts.G]), j=np.array([parts.J]), slip=np.zeros(1), low=np.zeros(1), n=1); x = compare.fall(a, w)
        seen = compare.FAST / (parts.G / parts.J) + compare.LATE; self.assertAlmostEqual(1e-3 * x['seen'][0], seen, delta=2e-4); hand = parts.drop(30., .040, seen); self.assertLess(abs(x['mm'][0] / (400 * hand) - 1), .12, (x['mm'][0], 400 * hand)); self.assertTrue(x['still'][0])

    def test_a_slow_brake_loses_to_a_fast_one(self):
        self.assertGreater(parts.drop(30., .100, .02), 2.5 * parts.drop(27.5, .025, .02)); self.assertEqual(parts.drop(15., .02, .02), math.inf)      # too weak: never stops

    def test_slide(self):
        k, play_ = 2000., .02; x, f = compare.slide(0., -.01 - 10 / k, 0., k, play_, 0., 30., 1e-4); self.assertAlmostEqual(float(f), 10.); self.assertEqual(float(x), 0.)      # under its limit: a spring
        x, f = compare.slide(0., -.1, 0., k, play_, 0., 30., 1e-4); self.assertAlmostEqual(float(f), 30.); self.assertAlmostEqual(float(x), -.1 + .01 + 30 / k)                    # over it: slips and keeps 30
        self.assertEqual(float(compare.slide(0., -.005, 0., k, play_, 0., 30., 1e-4)[1]), 0.)                                                                                     # inside its play

    def test_weights_and_energy(self):
        w = parts.counterweight(.8, .15); self.assertAlmostEqual(w['kg'] * 9.81 * .15, .8 * parts.G, 6); self.assertAlmostEqual(w['kg'], 9.39, 1); self.assertAlmostEqual(parts.stop_energy(.5, -.62), 17.28 * (math.sin(.5) + math.sin(.62)), 6); self.assertAlmostEqual(parts.knock(5., 3000.), 116.2, delta=.1)

    def test_moments_belong_to_the_key(self):
        """joint/ draws other jobs and moments when the number of machines changes. Rows were once kept by machine number only, and two sizes of set got mixed."""
        a, b = (study.strikes('development', n, 0) for n in (4, 8)); self.assertTrue(any((x.job, x.t) != (y.job, y.t) for x, y in zip(a, b)))
        for f in report.R.glob('hold-*.jsonl'): self.assertTrue(all(len(json.loads(l)['key']) == 4 for l in f.read_text().splitlines()), f.name)

    def test_at_rest(self):
        """An arm that still rings about its place stays. One that sinks slowly, or falls, does not. A limit on speed once called 109 of 300 ringing arms fallen."""
        t = np.arange(0, .6, 1e-3); ring = -.05 * (1 - np.exp(-t / .1) * np.cos(80 * t)); self.assertTrue(study.at_rest(t, ring, 0.)); self.assertFalse(study.at_rest(t, -.05 * t, 0.)); self.assertFalse(study.at_rest(t, -48 * t * t, 0.))      # 0.05 rad/s sinks 2 mm in 0.1 s

    def test_a_stop_nobody_obeys_is_not_a_fall(self):
        """Ordered stop, stop board stuck at 'run', old board: the arm carries on. That is neither held nor fallen."""
        self.assertIn('carries on', report.BAD); self.assertNotIn('works on', report.BAD)

    def test_stopped_before_its_order(self):
        """Confirmation machine 307 of the first round was stopped before the planned stop was even ordered, and its row said 'held'."""
        self.assertEqual(study.stopped_before([(.1, 0, 'started'), (.6, 0, 'joint off its path')], .9), 'joint off its path'); self.assertIsNone(study.stopped_before([(.1, 0, 'started'), (.9, 0, 'planned stop: brake')], .9))
        self.assertFalse([r for r in report.rows('all') if r['outcome'] == 'stopped early' and r['why'].startswith('planned stop')])      # our own order, 15 ms before the fault, was once taken for a false stop

    def test_held_means_within_the_line(self):
        """The page says a held arm went at most 100 mm further."""
        for w in ('hold', 'all', 'during'): self.assertFalse([r['key'] for r in report.rows(w) if r['outcome'] == 'held' and r['beyond_mm'] > study.FELL_MM])

    def test_settling_is_not_falling(self):
        """Development machine 44: the drive let go 0.25 s after the order, the arm sank 4 mm onto the second holder, and a run cut off 0.1 s later called that a fall."""
        self.assertGreaterEqual(study.WATCH_S - (hold.SET['wait_s'] + hold.SET['ramp_s'] + .02), .3); t = np.arange(0, .7, 1e-3); q = np.where(t < .25, 0., -.01 * (1 - np.exp(-(t - .25) / .03))); self.assertTrue(study.at_rest(t, q, 0.)); k = t < .36; self.assertFalse(study.at_rest(t[k], q[k], 0.))

    def test_a_finished_move_is_not_a_fall(self):
        """A weak sensor fault nobody noticed: the hand was 8 mm off its path and ended its planned move of 391 mm. That was called a fall. An arm that really left its path stays one."""
        r = dict(outcome='falls', log=[], powered=True, off_path_mm=8.); self.assertEqual(report.label(dict(r))['outcome'], 'missed'); self.assertEqual(report.label(dict(r, off_path_mm=728.))['outcome'], 'falls'); self.assertEqual(report.label(dict(r, outcome='held', case='one current sensor drifts'))['outcome'], 'missed'); self.assertEqual(report.label(dict(r, outcome='held', case='stop board stuck at run'))['outcome'], 'held'); self.assertEqual(report.label(dict(r, log=[[20., 'reset']]))['outcome'], 'falls')

    def test_sink_onto_a_good_holder(self):
        """Play and give of a good holder let the arm sink a little when it takes over. The first version took that for a failure and cut the branch."""
        w = parts.WAYS; self.assertAlmostEqual(parts.sink(w['second gear with its own brake']), .030 + 1.3 * 17.28 / 807, 4); self.assertAlmostEqual(parts.sink(w['brake on a 5:1 belt, mayr Lean 80']), 1.3 * 17.28 / 4800, 5)

    def test_never_exactly_no_limit(self):
        """The bench's adapter takes a torque limit of 0 as 'none given': the drive then pushed again at the end of the ramp."""
        from independent.commercial.joint.host import Host
        h = hold.HoldHost.dress(Host(work.JOBS['hold'], [data.heavy()], [data.heavy()]), []); h.zero = [0.]; h.ramp = [(0., 1.2)]; h.place = [0.]; out = []
        for k in range(120): h.k = k; out += [c['max_torque_nm'] for _, _, c in h.orders(k * 2e-3, [None], [None])]
        self.assertGreater(min(out), 0.); self.assertLess(out[-1], .01 * 1.2); self.assertEqual(sorted(out, reverse=True), out)


@unittest.skipUnless(READY, 'the joint\'s firmware library is not built: python3 -B -m independent.commercial.joint.image.build')
class Handover(unittest.TestCase):
    def test_a_good_brake_gets_the_arm(self):
        r = go(end=.55); self.assertEqual(r.states, ['let go']); self.assertLess(mm(r), 1.); self.assertEqual(r.trace['j0.gates'][-1], 0.); self.assertNotIn('ignores', words(r))      # the first version was judged too early by the old rule 'drive ignores the stop wire'

    def test_a_dead_brake_does_not(self):
        """How fast the board sees it, by hand: the limit falls by the held torque in 0.1 s, so the missing torque grows evenly and the arm sinks as t^3."""
        r = go([('no_grip', 'brake', .1, 0.)], end=.53); self.assertEqual(r.states, ['keep']); self.assertLess(mm(r), 12.); self.assertEqual(r.trace['j0.gates'][-1], 1.); seen = next(t for t, _, w in r.log if 'sinks' in w) - T0 - hold.SET['wait_s']
        load = parts.G * math.cos(.3); jt = parts.J + data.J_ROTOR * 225; t = (6 * hold.SET['motor'] * jt * hold.SET['ramp_s'] / load) ** (1 / 3); rub = data.FRIC[0] + data.FRIC[1] * load; low, high = t + .0023, t + .0023 + hold.SET['ramp_s'] * rub / load + .004
        self.assertTrue(low <= seen <= high, (low, seen, high))      # without and with the gear's friction, order and answer 2.3 ms, a few ms of reading

    def test_the_second_holder_takes_over(self):
        """The motor's brake is dead. The arm sinks a little, the drive takes it back, the holder after the gears closes and gets the arm. Nothing is cut."""
        for n in ('second gear with its own brake', 'brake on a 5:1 belt, mayr Lean 80'):
            w = parts.WAYS[n]; r = go([('no_grip', 'brake', .1, 0.)], end=.85, way=w, unit=hold.draw(w, 'development', 0)); self.assertEqual(r.states, ['let go'], words(r)); self.assertEqual(r.trace['j0.gates'][-1], 0.); self.assertLess(mm(r), 400 * (hold.SET['arm'] + parts.sink(w)) + 8.); self.assertNotIn('cut', words(r))

    def test_two_dead_holders_are_not_called_good(self):
        """Neither brake closes. With room for the second holder's play the ramp ended before the arm had sunk that far, and the board said 'the arm stays' on 3 of 5 development machines. It must keep the drive and call for help."""
        w = GEAR; r = go([('no_grip', 'brake', .1, 0.), ('holder_dead', 'board', .1, 0.)], end=1., way=w, unit=hold.draw(w, 'development', 0)); self.assertEqual(r.states, ['keep'], words(r)); self.assertEqual(r.trace['j0.gates'][-1], 1.); self.assertLess(mm(r), 60.)

    def test_a_ringing_arm_is_not_a_sinking_arm(self):
        """Development machines 1, 5 and 7: a good brake, and the arm rings on its gear. The first versions gave up, and cut the branch of the neighbours too."""
        for s in [study.strikes('development', 8, 0)[u] for u in (1, 5, 7)]: r = study.Bay('development', s).go(study.NEW, stop=s.t, end=s.t + .4); self.assertEqual(r.states, ['let go'], words(r)); self.assertNotIn('cut', words(r))

    def test_a_person_and_a_fast_arm(self):
        """Development machines 12 and 22 of 24: somebody lifts the arm during the ramp; the arm was fast and lies behind its last order. Both are healthy."""
        for u, n in ((12, study.NEW), (22, study.LATE), (22, study.PICK)): s = study.strikes('development', 24, 0)[u]; r = study.Bay('development', s).go(n, stop=s.t, end=s.t + .4); self.assertEqual(r.states, ['let go'], words(r))

    def off_after(self, r, t):
        """s from t until the drive's outputs are off for good."""
        T, on = r.trace['t'], r.trace['j0.gates'] > .5; self.assertFalse(on[-1], words(r)); return float(T[on].max()) - t if T[on].max() > t else 0.

    def test_a_wild_drive_beside_a_second_holder(self):
        """The brake is dead, the second holder has the arm, then the drive loses its current limit. In the first version only the 180 ms limit of the ramp ended that, after 210 ms."""
        for early in (True, False): r = go([('no_grip', 'brake', .1, 0.), ('limit_lost', 'drive', T0 + .24, 40.)], end=.62, **FULL, early=early); self.assertLess(self.off_after(r, T0 + .24), .060, words(r)); self.assertLess(mm(r), 60.)

    # ---- one test for each rule of the handover: a changed rule must turn one of them red
    def test_a_mute_drive_loses_its_permission(self):
        """Answers stop inside the ramp. By hand: the last answer is up to 2 ms old, 8 ms of patience, 1 ms of steps."""
        r = go([('mute', 'drive', T0 + .22, 0.)], end=.50); self.assertEqual(r.states, ['gave up']); self.assertIn('answers', words(r)); self.assertLess(self.off_after(r, T0 + .22), .012)

    def test_a_dead_angle_sensor_ends_it(self):
        r = go([('dead', 'angle', T0 + .10, 0.)], end=.45); self.assertEqual(r.states, ['gave up'], words(r)); self.assertLess(self.off_after(r, T0 + .10), .010)

    def test_the_handovers_own_rules(self):
        """A reported fault and a missing angle, shown to the handover alone. In a whole run the old board's rules often act first, so a run cannot tell whether these two still work."""
        for what in ('fault', 'angle', 'nothing'):
            with hold.Rig(work.JOBS['hold'], [data.heavy()], stop_at=T0) as r:
                r.run(T0 + .10); b = r.sb; s = b.j[0]; self.assertEqual(b.state, ['closed']); s.reply = copy.copy(s.reply); x = types.SimpleNamespace(angle=[None if what == 'angle' else (r.t, r.link.q[0])])
                if what == 'fault': object.__setattr__(s.reply, 'fault', 33)
                b.watch(r.t, 0, s, x); self.assertEqual(b.state, ['closed' if what == 'nothing' else 'gave up']); self.assertEqual(s.cmd.reset, what != 'nothing'); self.assertEqual(any({'fault': 'drive reports a fault', 'angle': 'angle sensor'}.get(what, '-') in w for _, _, w in b.log), what != 'nothing')

    def test_more_torque_than_allowed(self):
        """Late in the ramp the drive says it still gives 2 N.m at the motor, 30 at the joint, while the motor stands still. After 10 ms the handover ends."""
        with hold.Rig(work.JOBS['hold'], [data.heavy()], stop_at=T0) as r:
            r.run(T0 + .25); b = r.sb; s = b.j[0]; self.assertEqual(b.state, ['ramp']); seen = []
            for k in range(30):
                s.reply = copy.copy(s.reply); object.__setattr__(s.reply, 'torque_nm', 2.); s.pulse = t = r.t + 1e-3 * k; b.watch(t, 0, s, types.SimpleNamespace(angle=[(t, r.link.q[0])])); seen.append(b.state[0])
                if seen[-1] != 'ramp': break
            self.assertEqual(seen[-1], 'gave up'); self.assertIn('more torque than it may', b.log[-1][2] + b.log[-2][2]); self.assertAlmostEqual(len(seen), 1e3 * hold.SET['excess_s'] + 2, delta=2)

    def test_a_drive_that_pushes_is_seen(self):
        """The motor moves the way its torque grew: the drive is the cause. The other way round somebody else pushes."""
        b = hold.HoldBoard; h = dict(m0=0., tau0=1.); R = lambda tau: type('R', (), dict(torque_nm=tau)); self.assertTrue(b.pushes(b, h, .01, R(2.), .004)); self.assertTrue(b.pushes(b, h, -.01, R(.2), .004)); self.assertFalse(b.pushes(b, h, .01, R(.2), .004)); self.assertFalse(b.pushes(b, h, .003, R(2.), .004))
        r = go([('no_grip', 'brake', .1, 0.), ('order_misread', 'drive', T0 + .10, 1.)], end=.45); self.assertIn('pushes', words(r)); self.assertLess(self.off_after(r, T0 + .10), .040)

    def test_the_second_key(self):
        """The stop board is stuck at 'run'. Only the robot computer's permission can close the second holder, and it must stop its own plan."""
        r = go([('lines_stuck', 'board', T0 - .05, 0.), ('gear_broken', 'drive', T0 + .15, 0.)], end=.75, **FULL); self.assertIsNotNone(r.told); self.assertLess(mm(r), 40.); r = go([('lines_stuck', 'board', T0 - .05, 0.), ('gear_broken', 'drive', T0 + .15, 0.), ('permit_stuck', 'board', .1, 0.)], end=.75, **FULL); self.assertGreater(mm(r), 100.)

    def test_how_fast_the_second_holder_must_be(self):
        """Coupling broken at rest, no stop ordered. By hand (parts.drop, noticed as in compare.py) plus its play and give: within 35 %. A brake three times slower goes outside."""
        def far(grip): r = go([('gear_broken', 'drive', T0, 0.)], stop=False, end=.65, way=GEAR, unit=dict(FULL['unit'], grip_s=grip)); q = r.trace['j0.q']; return 400 * float(q[r.trace['t'] <= T0].max() - q.min())
        load = parts.G * math.cos(.3); seen = compare.FAST / (load / (parts.J + GEAR['j'])) + compare.LATE; hand = lambda g: 400 * (parts.drop(60., g, seen) + FULL['unit']['play'] / 2 + load / FULL['unit']['k']); a, b = far(.028), far(.084)
        self.assertLess(abs(a / hand(.028) - 1), .35, (a, hand(.028))); self.assertGreater(b, 1.35 * hand(.028), (b, hand(.028)))

    def test_a_coupling_that_breaks_inside_the_handover(self):
        """The reviewer's case: 7 of 16 arms fell with our first version, because the second brake stayed open for the whole handover. The 20 machines of the page: 6 fell."""
        for w, hand in ((.03, True), (.24, True), (.12, False)): self.assertLess(mm(go([('gear_broken', 'drive', T0 + w, 0.)], end=.70, handover=hand, **FULL)), 30.)
        self.assertGreater(mm(go([('gear_broken', 'drive', T0 + .03, 0.)], end=.75, early=False, **FULL)), 80.)

    def test_a_dead_motor_brake_is_named(self):
        """With both brakes closed the arm stays, but the motor turns under the falling torque: the board must say so, or the dead brake stays hidden."""
        r = go([('no_grip', 'brake', .1, 0.)], end=.75, **FULL); self.assertEqual(r.states, ['let go']); self.assertIn('motor brake slips', words(r)); self.assertIn('the arm stays', words(go(end=.55, **FULL)))

    def test_a_hanging_arm_tests_no_brake(self):
        """Almost straight down the gear's friction holds the arm. A dead brake passed as good."""
        for f in ([], [('no_grip', 'brake', .1, 0.)]): r = go(f, end=.55, job='hold hanging'); self.assertIn('load too small to test the brake', words(r)); self.assertNotIn('the arm stays', words(r))

    def test_a_brake_that_dies_later(self):
        """KNOWN LIMIT, not a wish: one brake, and it lets go after the handover. Nothing takes the load back. With the second gear the arm stays."""
        f = [('no_grip', 'brake', T0 + .33, 0.)]; self.assertGreater(mm(go(f, end=.85)), 300.); self.assertLess(mm(go(f, end=.85, **FULL)), 30.)

    def test_a_push_while_the_drive_holds(self):
        """KNOWN LIMIT, not a wish. One dead brake, the drive has taken the arm back, and a person pushing down lets go: our rule 'the drive pushes the arm away' blames the drive and the arm falls. Confirmation machine 1007; 3 of the page's 20."""
        s = next(x for x in study.strikes('confirmation', 20, 1000) if x.unit == 1007); r = study.Bay('confirmation', s).go(study.NEW, play.aim(study.CASES['brake does not grip'], s, 'confirmation'), s.t + .05, end=s.t + .45); self.assertIn('the drive keeps it', words(r)); self.assertEqual(r.states, ['gave up']); self.assertIn('the drive pushes the arm away', words(r))

    def test_hard_work_with_the_second_gear(self):
        """Cold and hard work, confirmation machine 800 (used up by the review): the second gear's friction made the arm lag 40 mm and the old rule 'off its path' cut the supply. Now the robot computer adds that friction to its orders.
        It does not save every machine: number 307 lags 39.4 mm WITHOUT a second gear and still stops with one. The limit itself is too tight there."""
        j = work.JOBS['hard work']; real = hold.HoldHost.dress.__func__; m = play.machine('confirmation', 800, 'cold, battery full'); u = hold.draw(GEAR, 'confirmation', 800, 'cold, battery full')
        for drag, stopped in ((GEAR['drag'], False), (0., True)):
            with unittest.mock.patch.object(hold.HoldHost, 'dress', classmethod(lambda cls, *a: real(cls, *a[:4], drag))): r = hold.run(j, [m], .8, way=GEAR, unit=u)
            self.assertEqual(r.stopped_t is not None, stopped, words(r))

    def test_other_stops_are_untouched(self):
        a, b = (go([('hang', 'drive', T0, 0.)], stop=False, end=.32, handover=h) for h in (False, True)); self.assertTrue(np.array_equal(a.trace['j0.q'], b.trace['j0.q'])); self.assertEqual(a.log, b.log)

    def test_a_drive_that_breaks_while_it_keeps_the_arm(self):
        """The hold for help must not keep a faulty drive powered."""
        r = go([('no_grip', 'brake', .1, 0.), ('enc_freeze', 'drive', .5, 0.), ('wrong_volts', 'drive', .5, 1.)], end=.55); t = r.trace['t']; off = t[(t > .5) & (r.trace['j0.gates'] < .5)]; self.assertTrue(len(off)); self.assertLess(off[0] - .5, .025)


class Page(unittest.TestCase):
    def test_tables_come_from_the_stored_rows(self):
        page = report.PAGE.read_text()
        for name, text in report.tables().items(): self.assertIn(text, page, f'table {name}: python3 -B -m independent.commercial.studies.holdarm.report')

    def test_small_model_against_the_full_joint(self):
        """compare.py has no drive and no gear. Its middle drop for a broken coupling must be within 35 % of the full joint's."""
        d = json.loads((report.R / 'compare.json').read_text())['ways'][study.GEAR]['coupling broken']['middle_mm']; v = [r['beyond_mm'] for r in report.of(report.rows('hold'), study.TWO, ('coupling broken',))]; self.assertGreaterEqual(len(v), 8); self.assertLess(abs(d / float(np.median(v)) - 1), .35, (d, np.median(v)))

    def test_nothing_is_left_out_of_the_headline(self):
        """The first page said 'eight faults' and had taken out the ninth, the worst one. Every holding fault must be in the count, on the same machines for both boards."""
        v = report.rows('hold'); a, b = (report.of(v, w, study.HOLDING) for w in (study.OLD, study.TWO)); self.assertEqual({(r['case'], r['machine']) for r in a}, {(r['case'], r['machine']) for r in b} | {(r['case'], r['machine']) for r in v if r['way'] == study.TWO and r['outcome'] in report.SKIP}); self.assertEqual({r['case'] for r in b}, set(study.HOLDING)); self.assertIn(f'to {report.bad(b)} of {len(b)}', report.short())

    def test_masses_carry_their_fittings(self):
        """By hand: a steel disc 33 x 25 mm is 21.4 cm3 or 0.168 kg, a 90 x 90 x 8 mm aluminium plate 64.8 cm3 or 0.175 kg. Belts, gears and direct brakes all get some."""
        self.assertAlmostEqual(report.FIT['shaft'], .168, delta=.001); self.assertAlmostEqual(report.FIT['plate'], .175, delta=.001); self.assertAlmostEqual(report.fittings(study.GEAR), .168 + .175 + .134 + .15, delta=.002)
        for n in parts.WAYS: self.assertEqual(report.fittings(n) > 0, 'brake' in n or n.startswith(('ratchet', 'end stops')), n)

    def test_scoring_machines_are_new(self):
        """joint/ used 0 to 27, our first round 300 to 323, the review 700 to 715, 800 to 815 and 900 to 911. Rows of different programs must not share a page."""
        used = {*range(28), *range(300, 324), *range(700, 716), *range(800, 816), *range(900, 912)}; all_ = {w: report.rows(w) for w in ('hold', 'during', 'stops', 'work', 'hard', 'all')}
        for w, v in all_.items(): self.assertTrue(v, w); self.assertFalse({r['machine'] for r in v} & used, w); self.assertEqual(len({json.dumps(r['key']) for r in v}), len(v), w)
        self.assertEqual(len({(r['joint'], r['ours']) for v in all_.values() for r in v}), 1); self.assertEqual({r['ours'] for v in all_.values() for r in v}, {study.mine()}, 'hold.py or parts.py changed after scoring: score again on new machines')

    def test_numbers_in_the_text(self):
        """Numbers that stand in sentences and not in a generated table."""
        page = report.PAGE.read_text(); v = [r for r in report.rows('during') if r['group'] == 'drive']; off = lambda w: max(r['off_ms'] for r in v if r['way'] == w); self.assertTrue(270 < off(study.NEW) < 300 and off(study.TWO) < 50)      # 'close to 0.3 s', 'under 0.05 s'
        h = [r for r in report.of(report.rows('hold'), study.TWO, ('brake does not grip',))]; self.assertIn(f"sinks up to {max(r['beyond_mm'] for r in h):.0f} mm", page); d = [r for r in report.rows('first/hard-before-final-joint', 'development') if r['way'] == study.OLD]; self.assertIn(f"it stopped {sum(r['stopped'] for r in d)} of {len(d)} development", page)
        self.assertIn(f"at most {100 * report.exact(0, 20)['at_most']:.0f} %".replace('at most ', ''), page); self.assertIn('caught all ten', page); self.assertEqual((report.R.parent / 'mutants.py').read_text().split('names = ')[0].count("':("), 10)

    def test_moments_are_spread(self):
        """Faults during a stop come at random moments of the whole handover, not at three chosen ones."""
        v = [r['into_ms'] for r in report.rows('during') if r['case'] != study.LATER]; self.assertTrue(0 <= min(v) < 30 and 250 < max(v) <= 280); self.assertLess(abs(np.mean(v) - 140), 30)


if __name__ == '__main__': unittest.main()
