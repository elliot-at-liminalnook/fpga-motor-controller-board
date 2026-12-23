"""The careful handover and the holders after the gears (studies/holdarm). OUR SIMULATION around the maker's executed drive program. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_holdarm
Hand sums, the failures we met while building it, and that the page's tables come from the stored rows. It does not repeat the scoring runs."""
import json, math, unittest
import numpy as np
from independent.commercial.joint.cases import level1, play, work
from independent.commercial.joint.image import level1 as image
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Fault
from independent.commercial.studies.holdarm import compare, hold, parts, report, study
T0 = .2
READY = image.library('x1').exists()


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
        w = parts.WAYS['second gear with its own brake']; r = go([('no_grip', 'brake', .1, 0.), ('holder_dead', 'board', .1, 0.)], end=1., way=w, unit=hold.draw(w, 'development', 0)); self.assertEqual(r.states, ['keep'], words(r)); self.assertEqual(r.trace['j0.gates'][-1], 1.); self.assertLess(mm(r), 60.)

    def test_a_ringing_arm_is_not_a_sinking_arm(self):
        """Development machines 1, 5 and 7: a good brake, and the arm rings on its gear. The first versions gave up, and cut the branch of the neighbours too."""
        for s in [study.strikes('development', 8, 0)[u] for u in (1, 5, 7)]: r = study.Bay('development', s).go(study.NEW, stop=s.t, end=s.t + .4); self.assertEqual(r.states, ['let go'], words(r)); self.assertNotIn('cut', words(r))

    def test_a_person_and_a_fast_arm(self):
        """Development machines 12 and 22 of 24: somebody lifts the arm during the ramp; the arm was fast and lies behind its last order. Both are healthy."""
        for u, n in ((12, study.NEW), (22, study.PICK)): s = study.strikes('development', 24, 0)[u]; r = study.Bay('development', s).go(n, stop=s.t, end=s.t + .4); self.assertEqual(r.states, ['let go'], words(r))

    def test_a_wild_drive_beside_a_second_holder(self):
        """Development machine 2 of 3: the brake is dead, the second holder closes, then the drive loses its current limit. Only the 180 ms limit of the ramp ended it, after 210 ms."""
        s = study.strikes('development', 3, 0)[2]; row = study.window(study.Bay('development', s), only=('current limit lost and wild orders', .32))[0]; self.assertLess(row[study.PICK]['off_ms'], 60., row[study.PICK]['log']); self.assertEqual(row[study.PICK]['outcome'], 'held')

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
        d = json.loads((report.R / 'compare.json').read_text())['ways'][study.PICK]['coupling broken']['middle_mm']; v = [r['beyond_mm'] for r in report.rows('hold') if r['way'] == study.PICK and r['case'] == 'coupling broken']; self.assertGreaterEqual(len(v), 8); self.assertLess(abs(d / float(np.median(v)) - 1), .35, (d, np.median(v)))

    def test_the_stopped_healthy_run_is_not_the_second_gear(self):
        d = json.loads((report.R / 'work-same-run-both-boards.json').read_text())['rows']; self.assertEqual([(r['way'], r['stopped']) for r in d], [(study.OLD, True), (study.PICK, True)]); self.assertEqual({(r['machine'], r['job']) for r in d}, {(r['machine'], r['job']) for r in report.rows('work') if r['stopped']})

    def test_scoring_machines_are_new(self):
        rows = report.rows('hold', 'confirmation'); self.assertTrue(rows); self.assertGreaterEqual(min(r['machine'] for r in rows), 300)      # joint/ used 0 to 27
        self.assertEqual(len({(r['joint'], r['ours']) for r in rows}), 1, 'rows of different programs in one table')


if __name__ == '__main__': unittest.main()
