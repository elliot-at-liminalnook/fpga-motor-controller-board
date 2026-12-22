"""Fast checks for studies/schedule. Every figure the model produces is held to arithmetic written here.

    bin/light python3 -B -m unittest tests.test_schedule      (from independent/commercial)
"""
import csv, json, math, re, sys, tomllib, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from studies.schedule import history as h, model as m
SAVED = json.loads((ROOT / 'studies/schedule/results.json').read_text()); DOC = ROOT.parents[1] / 'docs/independent-commercial/topics/SCHEDULE.md'
N = m.likely(); L = dict(N, counts=m.OLD); price = lambda k: m.PRICE[k][1]; p = lambda k: float(m.P[k]['likely'])


class Worker(unittest.TestCase):
    def test_deliveries_overlap_but_work_does_not(self):
        # A: 2 work + 5 wait. B: 3 work, starts at 2, ends at 5. C needs both, so it starts at 7 and ends at 8.
        self.assertEqual(m.schedule([('A', 2, 5, []), ('B', 3, 0, []), ('C', 1, 0, ['A', 'B'])]), {'A': 7, 'B': 5, 'C': 8})
    def test_an_order_never_waits_behind_work(self):
        # Found by the certified-arm hand check: a zero-hour order used to queue behind 4 weeks of work.
        self.assertEqual(m.schedule([('work', 4, 0, []), ('order', 0, 3, [])]), {'order': 3, 'work': 4})
    def test_a_loop_is_refused(self):
        with self.assertRaises(ValueError): m.schedule([('A', 1, 0, ['B']), ('B', 1, 0, ['A'])])


class ByHandNow(unittest.TestCase):
    """The corrected count: practice first, both stop boards for everyone, our firmware on open drives. N holds likely values, no replacements."""
    def test_moteus_arm(self):
        first = 60/15 + 2 + 12/15 + 2 + 15/15; self.assertAlmostEqual(m.route('moteus', N)['first'], first * 12/52)
        # bench 41.5, firmware 150 at 0.9, logic board 445, branch board 162, arm 120, two-joint work 100 at 1.4. Branch design covers the logic board's 5-week delivery, so nothing waits
        work = 41.5 + 135 + (214 + 90 + 141) + (79 + 31 + 52) + 120 + 140; self.assertAlmostEqual(work, 1043.5); self.assertAlmostEqual(m.route('moteus', N)['arm'], (first + work/15) * 12/52); self.assertAlmostEqual(m.route('moteus', N)['arm_hours'], 60 + 12 + 15 + work)
    def test_revision_e_arm(self):
        first = 60/15 + 620*.9/15 + 5 + 90*1.4/15; self.assertAlmostEqual(m.route('custom', N)['first'], first * 12/52)
        work = 400*1.4 + 600*.9 + .6*445 + 162 + 120 + 140; self.assertAlmostEqual(m.route('custom', N)['arm'], (first + work/15) * 12/52)
    def test_every_route_pays_for_both_boards_and_practice(self):
        for k in m.ROUTES:
            T, C = [], []; share = .6 if k in ('custom', 'fork', 'certified') else 1.; m.outside_stop(N, T, C, k, [], None); self.assertAlmostEqual(sum(t[1] for t in T), 445*share + 162, msg=k); self.assertEqual(sum(c for _, c in C), 900 + 1300)
            self.assertAlmostEqual(m.route(k, N)['hours'] - m.route(k, dict(N, counts=m.ALL - {'practice'}))['hours'], 60, msg=k)
            self.assertAlmostEqual(m.route(k, N)['hours'] - m.route(k, dict(N, counts=m.ALL - {'firmware'}))['hours'], 135 if k in ('moteus', 'hybrid', 'fork') else 0, msg=k)
    def test_a_replaced_stop_board_costs_what_stopboard_says(self):
        once = m.board_hours(N, 'stop'); again = m.board_hours(dict(N, u_stop=np.array([0.] + [1.]*7)), 'stop'); self.assertAlmostEqual(once, 445); self.assertAlmostEqual(again, 445*1.45)
        self.assertAlmostEqual(m.board_hours(dict(N, u_card=np.array([0.] + [1.]*7)), 'card'), 162*1.45)
    def test_board_hours_are_the_ones_in_stopboard(self):
        rows = list(csv.DictReader((ROOT / 'studies/stopspec/hours.csv').read_text().splitlines()))
        for b in ('logic', 'branch'):
            for part, end in (('design', ''), ('bringup', '_up'), ('test', '_test')):
                for x in ('low', 'likely', 'high'): self.assertEqual(float(m.P[f'h_{b}{end}'][x]), sum(float(r[f'{part}_{x}']) for r in rows if r['board'] == b))
    def test_shares_and_firmware_hours_match_their_sources(self):
        shake = {r['name']: r for r in csv.DictReader((ROOT / 'studies/shake/params.csv').read_text().splitlines(), delimiter='|')}; ladder = tomllib.loads((ROOT / 'openstack/path/ladder.toml').read_text())['stage']; at = {x['id']: x for x in ladder}
        same = lambda k, want: self.assertEqual([float(m.P[k][x]) for x in ('low', 'likely', 'high')], [float(w) for w in want], k)
        same('custom_watch', [shake['custom_watch'][x] for x in ('low', 'likely', 'high')]); same('h_practice', at['simulate']['hours']); same('h_addon', at['firmware']['hours']); same('usd_addon', at['firmware']['usd'])
    def test_first_shares_add_up(self):
        f = dict(a=dict(arm=np.array([1., 2., np.inf, 3.])), b=dict(arm=np.array([2., 2., np.inf, 1.]))); self.assertEqual(m.share_first(f, 'arm', ('a', 'b')), {'a': .375, 'b': .375})      # one tie, one trial nobody finishes
        for p in SAVED['by_weekly_hours'].values():
            for x in p['share_first'].values(): self.assertAlmostEqual(sum(x.values()), 1, delta=.03)
    def test_the_published_numbers_come_back(self):
        """The replaced count is kept, not lost: 19 and 53 months, 1,042 and 3,303 hours."""
        o = SAVED['replaced_2026_12_22']['routes']; self.assertEqual((o['moteus']['months_to_tested_arm'], o['custom']['months_to_tested_arm']), ([12.9, 18.7, 34.8], [38.4, 53.4, 77.2])); self.assertEqual((o['moteus']['hours_to_tested_arm'][1], o['custom']['hours_to_tested_arm'][1]), (1042, 3303))
        R = m.run(fixed=dict(counts=m.OLD), names=('moteus',)); self.assertEqual(m.band(R['moteus']['arm']), [12.9, 18.7, 34.8])
    def test_drives_with_their_own_stop_do_not_wait_for_the_reset_line(self):
        v = dict(N, u_need=np.array([1., 1., 0., 1.]), u_fix=np.ones(3))
        for k, dead in (('moteus', True), ('fork', False), ('custom', False), ('certified', False), ('hybrid', False)): self.assertEqual(math.isinf(m.route(k, v)['arm']), dead, k)


class ByHand(unittest.TestCase):
    """The count first published, kept so that the replaced numbers can still be checked."""
    def test_first_joint_with_moteus(self):
        # 2 weeks delivery, 12 h with the bare drive, 2 weeks delivery, 15 h for soldering, energy parts, motor and rig, at 15 h a week
        self.assertAlmostEqual(m.route('moteus', L)['first'], (2 + 12/15 + 2 + 15/15) * 12/52, places=9)
    def test_stop_input_alone(self):
        weeks = 2 + 12/15 + 2 + 15/15                               # first joint. The arm parts are then ordered: 3 weeks
        bench = (p('h_bench') - 4 - 3) / 15                          # bench work of 41.5 h fills 2.77 of those 3 weeks
        build = 3 + p('h_arm')/15                                    # 8 weeks of building, during which the certified drives arrive
        self.assertLess(bench, 3)
        got = m.route('bare_sto', L)['arm']; self.assertAlmostEqual(got, (weeks + build + (p('h_sto') + p('h_soft'))*1.4/15) * 12/52, places=9)
    def test_custom_first_joint(self):
        # board order: 620 design hours at 0.9, then 5 weeks, then 90 h bring-up at 1.4. The bench is ready long before
        self.assertAlmostEqual(m.route('custom', L)['first'], ((400 + 220)*0.9/15 + 5 + 90*1.4/15) * 12/52, delta=0.02 * 12)
    def test_two_redos_cost_what_they_should(self):
        a, b = (dict(L, u_spin=np.array(u + [1.0]*6)) for u in ([1.0, 1.0], [0.0, 0.0])); x, y = m.route('custom', a), m.route('custom', b)
        self.assertEqual((x['motor_respins'], y['motor_respins']), (0, 2)); self.assertAlmostEqual(y['cash'] - x['cash'], 2 * 1900); self.assertAlmostEqual(y['hours'] - x['hours'], 2 * (60 + 40) * 1.4)
    def test_learning_cash(self):
        self.assertAlmostEqual(m.route('moteus', L)['learn_cash'], 149 + 39 + 80 + 35 + 50 + 25)
        self.assertAlmostEqual(m.route('actuators', L)['learn_cash'], 145 + 39 + 80 + 35 + 50 + 30 + 45)
        self.assertAlmostEqual(m.route('custom', L)['learn_cash'], 39 + 80 + 35 + 50 + 80 + 30 + 70 + 45 + 380 + 45 + 1900)
    def test_mean_respins_follow_the_geometric_rule(self):
        rng = np.random.default_rng(3); got = np.mean([m.spins(0.6, rng.random(m.MAX_SPINS)) for _ in range(20000)])
        self.assertAlmostEqual(got, sum(0.6**k for k in range(1, m.MAX_SPINS + 1)), delta=0.05)
    def test_random_draws_average_to_the_hand_mean(self):
        t = lambda k: sum(float(m.P[k][x]) for x in ('low', 'likely', 'high')) / 3; got = m.run(3000, 5, dict(hours_week=15., counts=m.OLD), ('moteus',))['moteus']['first'].mean()
        self.assertAlmostEqual(got, (2*t('w_drive') + 27/15) * 12/52, delta=0.03)
    def test_chance_custom_is_needed(self):
        sensing, reaction, stop = .5*.5*.5, 1 - .7*.7, .8*.2; self.assertAlmostEqual(m.p_need()[0], 1 - .9*(1 - .15*sensing)*(1 - .15*reaction)*(1 - .15*stop), places=9)


class ReviewFindings(unittest.TestCase):
    """Each of these failed in the version an independent reviewer attacked on 2026-12-21."""
    def trial(self, **k): return dict(L, **k)
    def test_a_certified_drive_still_pays_for_something_to_notice_the_fault(self):
        # was: a stop input wired to nothing counted as a safe arm, 9 months. Watcher board: 123 design hours at 0.9, 43 + 94 bench hours at 1.4
        a, b = m.route('certified', L), m.route('bare_sto', L); self.assertAlmostEqual(a['hours'] - b['hours'], 123*.9 + (43 + 94)*1.4); self.assertAlmostEqual(a['arm_cash'] - b['arm_cash'], 900 - 170); self.assertGreater(a['arm'], b['arm'])
        self.assertNotIn('bare_sto', m.ROUTES)
    def test_certified_price_is_the_drive_fast_enough_for_the_arm(self):
        # was: EUR 316 Nanotec, up to 50 ms. MARKET.md allows the arm 6.9 ms in all
        r = m.P['usd_sto']; self.assertEqual((float(r['low']), float(r['likely']), float(r['high'])), m.PRICE['everest'])
    def test_headline_hours_are_the_hours_it_names(self):
        # was: "about 15 hours a week" above results drawn from 8-15-30, whose middle is 17
        rng = np.random.default_rng(1); self.assertAlmostEqual(np.median([m.draw(rng)['hours_week'] for _ in range(20000)]), 30 - math.sqrt(22*15/2), delta=0.15)
        self.assertEqual(SAVED['hours_week'], 15); at15 = SAVED['sweep_median_months_first_arm_24']['hours_week']['15']
        for k in ('moteus', 'custom'): self.assertEqual(at15[k][1], SAVED['routes'][k]['months_to_tested_arm'][1])
    def test_hours_really_charged(self):
        # was: only the likely values were tied to the 2,500 h estimate. By hand: triangular means, times mean multipliers, plus mean replacements
        t = lambda *ks: sum(sum(float(m.P[k][x]) for x in ('low', 'likely', 'high')) / 3 for k in ks); rng = np.random.default_rng(4)
        hand = t('h_custom', 'h_custom_fw', 'h_custom_fw2')*t('paper') + t('h_custom_up', 'h_custom_test', 'h_custom_more')*t('learner'); V = [m.draw(rng) for _ in range(6000)]
        n = np.mean([sum(v['q_custom']**k for k in range(1, m.MAX_SPINS + 1)) for v in V]); hand += n * t('h_respin', 'h_respin_up') * t('learner')
        self.assertAlmostEqual(np.mean([m.charged(v, m.CUSTOM_H, 'q_custom', 'u_spin') for v in V]) / hand, 1, delta=0.03)
        o = SAVED['own_board_hours']; self.assertGreater(o['custom']['ratio_at_middle'], 1.4); self.assertAlmostEqual(o['custom']['ratio_at_middle'], o['logic']['ratio_at_middle'], delta=0.2)
    def test_a_failed_stop_is_fixed_before_the_arm(self):
        # was: the fix came after the arm was called safe
        need, works = np.array([1., 1., 0., 1.]), np.zeros(3); a, b = m.route('moteus', L), m.route('moteus', self.trial(u_need=need, u_fix=works))
        self.assertAlmostEqual(b['hours'] - a['hours'], 60*1.4); 
        ready, board = 5.8 + 41.5/15, (123*.9/15, 5, (43 + 94)*1.4/15); soft = 100*1.4/15
        # without the fix: design, then 8 weeks of arm building covers the 5-week delivery, then bring-up, tests and two-joint checks
        self.assertAlmostEqual(a['arm'], (ready + board[0] + 8 + board[2] + soft) * 12/52)
        # with it: 5.6 weeks of work. During the 3-week wait for parts the 8-week arm build starts and is not broken off, so the board's delivery no longer overlaps
        self.assertAlmostEqual(b['arm'], (ready + 60*1.4/15 + 8 + sum(board) + soft) * 12/52)
    def test_a_stop_that_cannot_be_fixed_is_not_a_tested_arm(self):
        v = self.trial(u_need=np.array([1., 1., 0., 1.]), u_fix=np.ones(3)); self.assertTrue(math.isinf(m.route('moteus', v)['arm'])); self.assertTrue(math.isinf(m.route('fork', v)['arm']))
        h = m.route('hybrid', v); self.assertTrue(h['triggered']); self.assertTrue(math.isfinite(h['arm'])); self.assertGreater(h['arm'], m.route('hybrid', L)['arm'])
        self.assertTrue(math.isfinite(m.route('certified', v)['arm']))
    def test_only_first_boards_old_enough_are_counted(self):
        # was: pi3hat r4, ODrive v3.0 and a six-week-old moteus r5 all counted as first boards
        x = {r['line']: r for r in h.rows('lines.csv')}; self.assertFalse(h.counted(x['ODrive v3.0'])); self.assertFalse(h.counted(x['moteus r5'])); self.assertTrue(h.counted(x['mjbots pi3 hat r1']))
        for r in x.values(): self.assertFalse(h.counted(r) and re.search(r' r[2-9]', r['line']), r['line'])
    def test_break_even_compares_the_same_trials(self):
        # was: trials that needed custom were compared with different trials that did not
        a, b = (m.route('hybrid', self.trial(force=x)) for x in (1, 0)); self.assertEqual((a['triggered'], b['triggered']), (True, False)); self.assertEqual(a['arm'], b['arm'])


class TiesToOtherStudies(unittest.TestCase):
    def test_gates_match_the_measurement_plan(self):
        g = m.gates(); self.assertEqual((g[0]['cash']['likely'], g[0]['hours'], g[1]['cash']['likely'], g[1]['hours']), (378, 12, 1168, 68.5))
        self.assertAlmostEqual(p('h_bench'), 68.5 - m.kit(m.MOVE)[1])
    def test_hours_add_up_to_earlier_estimates(self):
        s = lambda *k: sum(p(x) for x in k); redo = lambda q: p(q)/(1 - p(q)) * s('h_respin', 'h_respin_up')      # every board carries its replacements inside its estimate
        d = json.loads((ROOT / 'studies/mincustom/designs.json').read_text())['options']
        self.assertAlmostEqual(s(*m.STOP_H) + redo('q_stop'), d['A + clamp']['engineering_hours'][1]); self.assertAlmostEqual(s(*m.CARD_H) + redo('q_card'), price('h_super'), delta=1)
        self.assertAlmostEqual((s('h_custom', 'h_custom_fw', 'h_custom_up', 'h_custom_test', 'h_custom_fw2', 'h_custom_more') + redo('q_custom')) / price('h_custom'), 1, delta=0.1)
        self.assertAlmostEqual((s('h_fork', 'h_fork_fw', 'h_fork_up', 'h_fork_test', 'h_fork_more') + redo('q_fork')) / (d['C + hub + clamp']['engineering_hours'][1] - 360), 1, delta=0.1)
    def test_every_parameter_is_ordered_and_labelled(self):
        for k, r in m.P.items():
            self.assertLessEqual(float(r['low']), float(r['likely']), k); self.assertLessEqual(float(r['likely']), float(r['high']), k); self.assertTrue(r['basis'] and r['label'], k)


class History(unittest.TestCase):
    def test_gap_and_counts(self):
        r = h.report(); self.assertEqual(r['gaps'][0]['days'], 26 + 21); self.assertEqual(r['first_board_respun'], {'all': [6, 8], 'new_design': [4, 4], 'derived': [2, 4]}); self.assertEqual(r['project']['boards_built'], 0)
    def test_gap_never_crosses_two_products(self):
        self.assertEqual(h.gaps([dict(line='a', rev='1', date='2020-01-01'), dict(line='b', rev='1', date='2020-02-01')]), [])
    @unittest.skipUnless(h.RAW.exists(), 'commit history not cloned')
    def test_dates_match_the_clones(self): self.assertEqual(h.verify(), [])
    def test_model_gap_is_near_the_observed_one(self):
        self.assertAlmostEqual(m.rework_gap(40) / h.report()['median_gap_weeks'], 1, delta=0.25)


class Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.R, cls.S, cls.C = m.everything()
    def test_saved_results_are_current(self): self.assertEqual(json.loads(json.dumps(dict(self.S))), SAVED['routes']); self.assertEqual(json.loads(json.dumps(self.C)), SAVED['comparison'])
    def test_hybrid_equals_moteus_until_the_arm(self):
        ok = np.isfinite(self.R['moteus']['arm']); self.assertGreater(ok.mean(), 0.95)
        for f in ('first', 'arm', 'learn_cash', 'arm_cash'): np.testing.assert_allclose(self.R['hybrid'][f][ok], self.R['moteus'][f][ok])
    def test_more_time_helps(self):
        a = [np.median(m.run(300, 9, dict(hours_week=x), ('custom',))['custom']['all24']) for x in (8., 15., 30.)]; self.assertTrue(a[0] > a[1] > a[2])
    @unittest.skipUnless(DOC.exists(), 'report not written')
    def test_report_tables_match(self):
        text = DOC.read_text()
        for t in m.rows(SAVED['routes']):
            for row in t: self.assertIn(row, text)
        for row in m.pace_rows(SAVED['by_weekly_hours']) + m.share_rows(SAVED['by_weekly_hours']): self.assertIn(row, text)


if __name__ == '__main__': unittest.main()
