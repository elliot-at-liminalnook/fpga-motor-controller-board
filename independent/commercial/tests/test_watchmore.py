"""The extra rules of studies/watchmore. SPDX-License-Identifier: MIT
OUR SIMULATION and hand calculations. Nothing here says anything about hardware."""
import copy, json, math, unittest
import numpy as np
from independent.commercial.joint.cases import level1, play, work
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Fault
from independent.commercial.studies.watchmore import fit, numbers, offline, page, quick, rules as R, runs, study
READY = level1.TOP / 'build/joint/image/joint_x1.so'; BIG = unittest.skipUnless(READY.exists(), 'needs the level 1 library: python3 -B -m independent.commercial.joint.image.build')
N, G = data.RATIO, data.G; K = {n: i for i, n in enumerate(R.IN)}; RULE = {n: i for i, n in enumerate(R.RULES)}
GAP = dict(gap=2., gap_share=.3, gap_acc=.1, gap_sum=.05)


def still(ms, tau=G, force=G, volts=37.8, drive=37.8, ff=G):
    """Readings of a joint that stands still: an order and an answer every 2 ms. tau, force, ff: N.m at the joint."""
    x = np.zeros((ms, len(R.IN))); t = np.arange(ms) * 1e-3; x[:, K['t']] = t; x[:, K['armed']] = 1; x[:, K['volts']] = volts; x[:, K['force']] = force; x[:, K['force_age']] = 1e-3; x[::2, K['order_new']] = 1; x[:, K['order_t']] = t; x[:, K['order_ff']] = ff / N; x[:, K['order_n']] = np.arange(ms) // 2; x[1::2, K['reply_new']] = 1; x[:, K['mode']] = 10; x[:, K['tau']] = np.broadcast_to(tau, ms) / N; x[:, K['drive_v']] = drive
    return x


def when(x, name, c): f, _ = R.over(x, c); return int(f[RULE[name]])


class Rules(unittest.TestCase):
    def test_force_against_torque_by_hand(self):
        """The drive says 10 N.m, the sensor says 17.28. Room for friction 2 + 0.3 x 17.28 = 7.18, so 0.10 N.m too much: 0.05 N.m s take 0.5 s. At 5 N.m said, 5.10 too much: 9.8 ms. 4 ms for the window and the answers."""
        self.assertAlmostEqual(when(still(900, tau=10.), 'force and motor torque disagree', GAP), 510, delta=25); self.assertAlmostEqual(when(still(200, tau=5.), 'force and motor torque disagree', GAP), 10 + 11, delta=5)
        self.assertEqual(when(still(900, tau=10.2), 'force and motor torque disagree', GAP), -1)

    def test_a_rotor_that_speeds_up_is_no_fault(self):
        """100 rad/s2 at the joint need 0.128 x 100 = 12.8 N.m for the rotor alone. With the speed told, the balance closes. Without it the same numbers are a fault."""
        x = still(100, tau=G + data.J_ROTOR * N * N * 100., force=G); x[:, K['speed']] = N * 100. * x[:, K['t']]; self.assertEqual(when(x, 'force and motor torque disagree', dict(GAP, gap_acc=0.)), -1); x[:, K['speed']] = 0.; self.assertGreater(when(x, 'force and motor torque disagree', GAP), 0)

    def test_friction_only_takes(self):
        """6 N.m between motor and sensor: allowed (7.18) standing still, and when lifting if the motor gives more. Lifting with the motor giving LESS leaves only half the room."""
        for speed, tau, stops in ((0., G - 6, False), (1., G + 6, False), (1., G - 6, True), (-1., G - 6, False), (-1., G + 6, True)):
            x = still(200, tau=tau); x[:, K['speed']] = N * speed; self.assertEqual(when(x, 'force and motor torque disagree', dict(GAP, wrong_way=.5, still=.2)) >= 0, stops, (speed, tau))

    def test_a_dead_force_sensor_switches_its_rules_off(self):
        x = still(300, tau=0.); x[:, K['force']] = x[:, K['force_age']] = math.nan; self.assertEqual(when(x, 'force and motor torque disagree', GAP), -1)

    def test_volts_by_hand(self):
        """Wire cut at 0.1 s, 7 W out of 1.2 mF at 37.8 V: v^2 = 37.8^2 - 2 x 7 t / 1.2e-3, so 2.5 V are gone after 15.7 ms. Three answers in a row, 2 ms apart, at most: 15.7 to 22 ms."""
        x = still(200); t = np.maximum(0., x[:, 0] - .1); x[:, K['drive_v']] = np.sqrt(37.8**2 - 2 * 7 * t / 1.2e-3); i = when(x, 'drive volts are not the board volts', dict(volts=2.5, volts_n=3)); self.assertTrue(115.7 <= i <= 122, i)
        y = still(200); y[100:, K['volts']] = 30.; y[101:, K['drive_v']] = 30.; self.assertEqual(when(y, 'drive volts are not the board volts', dict(volts=2.5, volts_n=3)), -1)      # a sag that both see

    def test_orders_by_hand(self):
        """An order 0.05 rad away from where the last one led is caught in the same millisecond. A move at 4.7 rad/s and 40 rad/s2 is not: over 2 ms the mean of two speeds is exact to 40 x 0.002^2 = 0.0002 rad."""
        c = dict(jump=.004, same=2); x = still(200); x[100:, K['order_q']] = .05; self.assertEqual(when(x, 'order jumps', c), 100); x = still(100); t = x[:, 0]; x[:, K['order_q']] = 20 * t * t; x[:, K['order_v']] = 40 * t; self.assertEqual(R.over(x, c)[0].max(), -1)
        x = still(200); x[100:, K['order_n']] = 7; self.assertTrue(102 <= when(x, 'order number stands still', c) <= 104)

    def test_a_late_order_is_no_jump(self):
        """The reviewer's failure: the arm turns at 6.3 rad/s and order 50 comes 8 ms late, the queue behind it one a millisecond. By arrival it is 6.3 x 0.008 = 0.05 rad from where it should be, over the limit of 0.02. By its number it is just right. 0.05 rad really wrong is still found at once."""
        x = still(200); c = dict(jump=.02, same=2); cols = [K[k] for k in ('order_q', 'order_v', 'order_n')]; x[:, K['order_q']] = 6.3 * 2e-3 * x[:, K['order_n']]; x[:, K['order_v']] = 6.3; sent = x[::2][:, cols].copy()
        x[100:117, K['order_new']] = 0; x[100:108, cols] = sent[49]
        for k in range(9): x[108 + k, cols] = sent[50 + k]; x[108 + k, K['order_new']] = 1
        self.assertEqual(R.over(x, c)[0].max(), -1); x[108:, K['order_q']] += .05; self.assertEqual(when(x, 'order jumps', c), 108)

    def test_lost_old_and_missing_numbers(self):
        """Three orders lost: no alarm. One old order that turns up late: ignored. Two old ones in a row, a number that leaps 0.1 s ahead: alarm. No numbers at all: both order rules are off, the others still work."""
        c = dict(jump=.02, same=2); x = still(200); x[100:106, K['order_new']] = 0; self.assertEqual(R.over(x, c)[0].max(), -1)
        y = still(200); y[100, K['order_n']] = 47; y[100, K['order_q']] = 1.; self.assertEqual(R.over(y, c)[0].max(), -1); y[102, K['order_n']] = 48; self.assertEqual(when(y, 'order number stands still', c), 102)
        z = still(200); z[100:, K['order_n']] += 60; self.assertEqual(when(z, 'order jumps', c), 100); z = still(200, tau=G + 70); z[:, K['order_n']] = math.nan; z[100:, K['order_q']] = 1.; self.assertEqual(when(z, 'order jumps', c), -1); self.assertGreater(when(z, 'torque far from the plan', dict(c, torque=60., torque_n=1)), 0)

    def test_two_bad_voltage_answers_are_not_enough(self):
        x = still(200); x[100:104, K['drive_v']] = 30.; c = dict(volts=2.5, volts_n=3); self.assertEqual(when(x, 'drive volts are not the board volts', c), -1); x[104:106, K['drive_v']] = 30.; self.assertEqual(when(x, 'drive volts are not the board volts', c), 105)

    def test_torque_against_plan(self):
        x = still(200); x[100:, K['tau']] = (G + 61) / N; self.assertTrue(101 <= when(x, 'torque far from the plan', dict(torque=60., torque_n=2)) <= 104); x[100:, K['tau']] = (G + 59) / N; self.assertEqual(when(x, 'torque far from the plan', dict(torque=60., torque_n=2)), -1)

    def test_nothing_counts_before_the_board_trusts_the_joint(self):
        x = still(300, tau=0.); x[:200, K['armed']] = 0; self.assertGreaterEqual(when(x, 'force and motor torque disagree', GAP), 200)

    def test_a_rule_that_is_off_never_fires(self): self.assertEqual(R.over(still(300, tau=99., drive=0.), {})[0].max(), -1)


class Counting(unittest.TestCase):
    def test_replay_counts_a_stop(self):
        """A planted zero error of 9 N.m on a joint that stands still: 9 - (2.5 + 0.3 x 26) < 0, so quiet. With 0.1 of the load as room: 9 - 0.5 - 2.6 = 5.9 N.m too much, a stop in every draw."""
        row = dict(machine=1, stopped=False); x = still(400, force=G + 9.); c = dict(GAP, gap=.5, gap_share=.1); z = numbers.replay([(row, x)], c, times=5); self.assertEqual((z['stops'], z['machines_hit']), ({'force and motor torque disagree': 5}, [(1, 'force and motor torque disagree')])); self.assertEqual(numbers.replay([(row, still(400))], c, times=5)['stops'], {})


class Small(unittest.TestCase):
    def test_holding_by_hand(self):
        """Standing still the sensor shows G cos q, and the arm hangs below its order by (torque - feed-forward) / 400 N.m/rad plus the twist of the gear."""
        m = data.heavy(); p = quick.joint(m); p[quick.J.index('noise')] = p[quick.J.index('zero')] = p[quick.J.index('bend')] = 0.; p[quick.J.index('scale')] = 1.; z = quick.run(p, {}, .3, [], [], 1.5, rec=True)['rows'][-1]; self.assertAlmostEqual(z[K['force']], G * math.cos(z[K['ang']]), delta=.03); self.assertLess(abs(z[K['ang']] - .3), .03)

    @BIG
    def test_small_model_against_the_big_one(self):
        """The same machine and job, 0.3 s: force within 0.7 N.m rms, the drive's torque within 1.5. The small model is OUR MODEL. The big one executes the maker's control code."""
        with fit.fitted(None) as k: play.run(work.JOBS['short'], [data.heavy()])
        a = fit.readings(fit.used(k)); q0, mv, pu, end = quick.job('short'); b = quick.run(quick.joint(data.heavy()), {}, q0, mv, pu, end, rec=True)['rows']; n = min(len(a), len(b)); d = (a - b)[110:n]
        self.assertLess(np.sqrt(np.mean(d[:, K['force']]**2)), .7); self.assertLess(N * np.sqrt(np.mean(d[:, K['tau']]**2)), 1.5)

    def test_a_blind_current_sensor_is_found(self):
        """Readings at 40 %: to hold 17 N.m the drive believes 7. Found within 0.12 s while moving. The same machine without the fault is left alone."""
        m = data.heavy(); q = quick.job('there and back')
        self.assertLess(quick.run(quick.joint(m, reads=.4, since=.6), GAP, *q)['early'][RULE['force and motor torque disagree']], .72); self.assertEqual(quick.run(quick.joint(m), GAP, *q)['early'].max(), -1)


@BIG
class Fitted(unittest.TestCase):
    def go(self, faults=(), rules=None, **k):
        with fit.fitted(rules, **k) as made: r = play.run(work.JOBS['short'], [copy.deepcopy(data.heavy())], faults=list(faults))
        return r, fit.used(made)

    def test_without_rules_nothing_changes_and_until_an_alarm_nothing_changes(self):
        """Bit for bit. This is why a recorded run may be used to find out when a rule would have fired."""
        a = play.run(work.JOBS['short'], [data.heavy()]); b, _ = self.go(repaired=False); self.assertTrue(np.array_equal(a.trace['j0.q'], b.trace['j0.q']))
        f = [Fault('x', .19, 'drive', 'current_scaled', value=.35)]; c = dict(GAP, gap=1.); p, made = self.go(f); q, _ = self.go(f, c, warns=()); i = when(fit.readings(made), 'force and motor torque disagree', c); t = fit.readings(made)[i, 0]; k = p.trace['t'] <= t
        self.assertAlmostEqual(q.stopped_t, t, places=9); self.assertTrue(np.array_equal(p.trace['j0.q'][k], q.trace['j0.q'][k])); self.assertGreater(abs(p.trace['j0.q'][-1] - q.trace['j0.q'][-1]), 0.)

    def test_the_force_rule_only_warns(self):
        """The same fault with the board as recommended: a warning in `advice`, the run bit for bit as with today's board."""
        f = [Fault('x', .19, 'drive', 'current_scaled', value=.35)]; p, _ = self.go(f); q, b = self.go(f, dict(GAP, gap=1.)); self.assertIn('force and motor torque disagree', [a[2] for a in b.advice]); self.assertNotIn('force and motor torque disagree', [a[2] for a in b.log]); self.assertTrue(np.array_equal(p.trace['j0.q'], q.trace['j0.q']))

    def test_let_go_at_once_or_hold(self):
        """After an order jump the outputs are off within 1 ms. After the voltage alarm the drive still holds 5 ms later, because the brake has not gripped yet."""
        off = lambda r, ms: float(np.interp(r.stopped_t + 1e-3 * ms, r.trace['t'], r.trace['j0.gates'])) < .5
        r, b = self.go([Fault('x', .19, 'bus', 'wrong', value=.05)], dict(jump=.02)); self.assertIn('order jumps', [a[2] for a in b.log]); self.assertAlmostEqual(r.stopped_t, .19, delta=4e-3); self.assertTrue(off(r, 1.))
        r, b = self.go([Fault('x', .15, 'drive', 'lead_cut')], dict(volts=2.5, volts_n=3)); self.assertIn('drive volts are not the board volts', [a[2] for a in b.log]); self.assertFalse(off(r, 5.))

    def test_a_late_order_in_the_whole_joint(self):
        """Fast down, 6.25 rad/s at the peak. The order for 0.70 s comes 8 ms late. By arrival time that is a jump over 0.02 rad, so the first version of the rule would have let a healthy arm go. Now nothing stops it, and no other rule minds."""
        c = {k: v for k, v in numbers.chosen().items()}
        with fit.fitted(c, late=lambda n: .008 if n == 351 else 0.) as made: r = play.run(work.JOBS['fast down'], [data.heavy()], end=.74)
        x = fit.readings(fit.used(made)); o = x[x[:, K['order_new']] > 0]; gap = np.diff(o[:, K['order_t']]); v = o[:, K['order_v']]; by_arrival = abs(np.diff(o[:, K['order_q']]) - .5 * (v[1:] + v[:-1]) * gap)[-40:]
        self.assertGreater(by_arrival.max(), .02); self.assertGreater(gap[-40:].max(), .009); self.assertIsNone(r.stopped_t); self.assertEqual(R.over(x, c)[0].max(), -1)

    def test_a_counter_does_not_show_a_plan_that_stands_still(self):
        """The planner hangs, the sending loop goes on and counts. The rule is blind to that: number and angle must be written by the planner together."""
        r, b = self.go([Fault('x', .19, 'bus', 'plan_stuck')], dict(jump=.02, same=2)); x = fit.readings(b); o = x[(x[:, K['order_new']] > 0) & (x[:, 0] > .195)]; self.assertEqual(np.ptp(o[:, K['order_q']]), 0.); self.assertTrue(np.all(np.diff(o[:, K['order_n']]) == 1)); self.assertIsNone(r.stopped_t)

    def test_a_cut_wire_takes_no_current(self):
        """Found here: behind a cut wire the joint's supply went on charging the drive, and the board stopped for that current ("clamp on without cause"). Repaired, only the 12 W neighbour is left: 12 / 37.8 = 0.32 A."""
        f = [Fault('x', .1, 'drive', 'lead_cut')]; r, made = self.go(f); x = fit.readings(made); k = (x[:, 0] > .12) & (x[:, 0] < .13); self.assertAlmostEqual(np.mean(x[k, K['amps']]), 12 / 37.8, delta=.05); self.assertGreater(np.mean(x[k, K['volts']] - x[k, K['drive_v']]), 2.)

    def test_the_board_sees_only_readings(self):
        """The row handed to the rules holds what parts.BoardIn, the board's own pins and the bus carry. No fault, no true state."""
        self.assertEqual(len(R.IN), 20); self.assertFalse({'fault', 'cap_v', 'rotor_rad', 'q', 'plan'} & set(R.IN))


class Stored(unittest.TestCase):
    def test_tables_of_the_page_come_from_the_stored_results(self):
        text = page.PAGE.read_text()
        for name, table in page.tables().items(): self.assertIn(table, text, name)

    def test_machines_for_tuning_and_scoring_are_apart(self):
        """Development and confirmation use different random streams and machine numbers. The machines of the first scoring and of the reviewer are not used again after the order rule was changed."""
        d = json.loads((study.RESULTS / 'score.json').read_text()); used = {r['machine'] for r in page.load('first-score')['faults']} | set(range(7600, 7607)) | set(range(8000, 8028)); self.assertTrue(all(r['machine'] >= 7700 and r['machine'] not in used for r in d['faults'] + d['healthy'])); self.assertEqual(d['rules'], numbers.chosen()); self.assertEqual(json.loads((study.RESULTS / 'hours.json').read_text())['rules'], numbers.chosen())

    def test_numbers_in_the_text(self):
        """Every count in the lead comes from the stored rows. "Nobody noticed" and "nobody noticed and the hand left its path" are two numbers, and both are said."""
        t, q, w = page.totals(), page.quiet(), page.worse(); text = page.PAGE.read_text(); s = page.load('score')
        for x in (f"{t['silent'][0]} → {t['silent'][1]} of {t['runs']}", f"{t['missed'][0]} → {t['missed'][1]}", f"{q['stops']} of {q['runs']} runs noticed, as before", f"{q['left']} of {q['runs']} go unnoticed even so", f"{s['by_arrival']['stopped']} of {s['by_arrival']['machines']} healthy machines"): self.assertIn(x, text)
        self.assertEqual(q['stops'], q['today']); self.assertEqual((t['before_the_fault'], t['not_played']), (0, 0)); self.assertGreater(t['silent'][1], t['missed'][1])
        for case, unit, a, b in w['past'] + w['wrong']: self.assertIn(str(unit), text, (case, a, b))
        for name in page.unchanged(): self.assertIn(name, text)

    def test_unnoticed_is_counted_both_ways_by_hand(self):
        rows = page.load('score')['faults']; self.assertEqual(page.totals()['silent'][0], sum(r['today']['noticed_ms'] is None for r in rows)); self.assertEqual(page.totals()['missed'][0], sum(r['today']['noticed_ms'] is None and r['today']['off_path_mm'] >= 2. for r in rows))

    def test_the_scored_board_is_the_recommended_one(self):
        """The force rule never stops a joint in the scoring: no run is repeated because of it alone, and without a stop rule both sides are the same."""
        self.assertEqual(R.WARNS, (RULE['force and motor torque disagree'],))
        for r in page.load('score')['faults']:
            self.assertEqual(r['repeated'], bool(set(r['early']) - set(runs.WARN)))
            if not r['repeated']: self.assertEqual(r['today'], r['more'])

    def test_a_small_torque_of_its_own_is_left_to_the_motion_rules(self):
        """The rule compares with 60 N.m. The drive's own torque takes the place of the order's 17 N.m, so by hand +30 to +60 (at most 43 away from the order) and -30 (47 away) can never reach the limit alone."""
        for r in page.load('wild')['runs']:
            if -30 <= r['nm'] <= 60: self.assertEqual(r['today'], r['more'], r['nm'])

    def test_todays_false_stops_are_not_from_late_orders(self):
        r = page.load('ontime')['runs']; s = page.load('score')['healthy_summary']['today']; self.assertEqual(len({x['machine'] for x in r}), s['bad']); self.assertTrue(all(x['on_time'] == x['late'] for x in r)); self.assertIn(f"stopped {s['bad']} of these {s['machines']} healthy machines", page.PAGE.read_text())

    def test_voltage_in_half_volt_steps(self):
        z = page.load('dev')['volts_in_half_steps']; self.assertLess(z['half']['nearest_healthy'], .5); self.assertLess(max(abs(a - b) for a, b in zip(z['fine']['found_ms'], z['half']['found_ms'])), 4.1)

    def test_friction_by_hand(self):
        """Nominal 0.61 N.m + 11.9 % of the load. The limit starts at 2.5 N.m + 30 % and the wrong side has half of it: 1.25 + 15 %. At rest under 17.3 N.m friction may hide 0.61 + 2.05 = 2.7 N.m x its multiple, against 1.25 + 2.6 = 3.8 on that side: no warning can come below 1.4 times nominal, and the sums over time and the moves put it higher."""
        z = page.load('sweep')['total_friction']; self.assertGreater(z['lowest_warned'], 1.4); self.assertAlmostEqual(z['nominal_nm'], .6086, places=3); self.assertAlmostEqual(z['nominal_share'], .1189, places=3)

    def test_the_small_model_comes_as_close_as_the_big_one(self):
        for x in page.load('agree')['limits']: self.assertGreater(x['correlation'], .95); self.assertLess(abs(x['big_99'] - x['small_99']), .1); self.assertLess(abs(x['torque_big'] - x['torque_small']), .05)

    def test_replayed_hours_are_not_counted_as_machines(self):
        r = page.load('score')['replay']; self.assertEqual(r['machines'], 28); self.assertAlmostEqual(r['hours'], page.load('score')['healthy_summary']['hours'] * r['draws'], delta=.2)

    def test_counts_by_hand(self):
        d = json.loads((study.RESULTS / 'score.json').read_text()); h = d['healthy_summary']; self.assertEqual(h['new']['bad'], len({r['machine'] for r in d['healthy'] if set(r['new']) - set(runs.WARN)})); self.assertEqual(h['warned']['bad'], len({r['machine'] for r in d['healthy'] if set(r['new']) & set(runs.WARN)})); self.assertAlmostEqual(h['hours'], sum(r['seconds'] for r in d['healthy']) / 3600, places=6)


if __name__ == '__main__': unittest.main()
