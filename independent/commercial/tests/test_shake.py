"""The shake study: hand calculations, fits against the source studies, planted answers and the report's tables. SPDX-License-Identifier: MIT"""
import json, sys, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from studies.shake import by_hand as B, model as M, report as R, study as S
OUT = json.loads((M.HERE / 'results.json').read_text())


class Hand(unittest.TestCase):
    def test_finger_on_a_stock_drive_by_hand(self):
        """2.5 codes x 20.2 mA x (0.5 + 0.5 x 0.5) = 37.9 mA a reading. One fifth is slow, 40% of its power cancels: 37.9 x 0.2 x 0.775 = 5.87 mA.
        Fast rest: 37.9 x 0.980 x 0.775 = 28.8 mA, worth 28.8 / 9.70 = 2.96 slow. Together 6.57 mA."""
        slow, fast = M.noise(M.likely())['stock']; self.assertAlmostEqual(slow[0], 5.87, delta=.02); self.assertAlmostEqual(fast[0] / M.FIT['fast_per_slow'], 3.83, delta=.02)
        x = (5.87 ** 2 + 3.83 ** 2) ** .5; r = (x / 17.74) ** 2.2; quick = 70 * r / (1 + r); s = (x / 10.15) ** 2; slowloop = 100 * (1 - (1 - s / (1 + s)) * 66.89 / 81.70)
        t = np.log(.3 / .25) / np.log(4); points = (1 - t) * quick + t * slowloop + .7 * .2 / .64
        self.assertAlmostEqual(float(M.finger_points(slow, fast, np.array([.3]), np.array([.2]), np.array([1.]))[0]), points, delta=.1)
        wish = 15000 * .25 / 3 + 15000 * .15 / 3; hour = 25 + 300 / (15 * 52 / 12)      # 72 bench hours, 5 points free, useless at 50
        self.assertAlmostEqual(float(M.losses(M.likely())['finger'][0, 0]), wish + 15000 * (points - 5) / 45 + 72 * hour, delta=60)

    def test_custom_finger_work_by_hand(self):
        """Design 1,220 h x 0.9 + bench 490 h x 1.4 = 1,784 h, x 0.8 for fingers only, + 2.33 replacements x 100 h x 1.4 = 1,754 h. The bench every builder of a board needs adds 26 h. Cash 1,900 x 3.33 + 1,000 = 7,333."""
        h, usd, w = (float(np.ravel(x)[0]) for x in M.development(M.likely(), dict(finger='custom')))
        self.assertAlmostEqual(h, (1220 * .9 + 490 * 1.4) * .8 + (1 / .3 - 1) * 140 + 26, delta=1); self.assertAlmostEqual(usd, 7333, delta=2); self.assertAlmostEqual(w, 5 / .3, delta=.01)

    def test_revised_finger_board_by_hand(self):
        """A changed copy without its 60 firmware hours: design 200 h x 0.9 + bench 350 h x 1.4 = 670 h, x 0.8 for fingers only, x 0.75 for no stop input = 402 h.
        0.82 replacements x 100 h x 1.4 = 115 h, and the 72 h bench with a bought drive: 588 h. Cash 1,500 x 1.82 + 1,000 = 3,727. Wait 5 weeks x 1.82 = 9.1."""
        h, usd, w = (float(np.ravel(x)[0]) for x in M.development(M.likely(), dict(finger='sense'))); redo = 1 / .55 - 1
        self.assertAlmostEqual(h, 670 * .8 * .75 + redo * 140 + 72, delta=1); self.assertAlmostEqual(h, 588, delta=2); self.assertAlmostEqual(usd, 3727, delta=2); self.assertAlmostEqual(w, 5 / .55, delta=.01)

    def test_the_revised_board_and_the_changed_copy_pay_shared_work_once(self):
        v = M.draw(2000); f = lambda *p: M.development(v, dict(zip(M.CLASSES, p))); alone = f('sense', 'stock', 'stock')[0] - f('stock', 'stock', 'stock')[0]; joined = f('sense', 'fork', 'fork')[0] - f('stock', 'fork', 'fork')[0]
        self.assertLess(np.median(joined), .6 * np.median(alone))
        for a, b in zip(f('sense', 'fork', 'fork'), f('fork', 'fork', 'fork')): self.assertLess(np.max(np.abs(a - b)), 72 - 26 + 1e-6)      # only the bench with a bought drive differs

    def test_both_stop_boards_by_hand_and_none_twice(self):
        """STOPBOARD: logic 445 h, 545 with an expected replacement, branch 162 and 202, both 747. A bought drive: 747 + bench 72 + our firmware checks 150 x 0.9 = 954 h. Cash 900 x 1.5 + 1,300 x 1.55 + 194 = 3,559.
        Failure to catch: STOPBOARD's hours are already a beginner's, so the pace of 1.4 must not come on top."""
        d = json.loads((M.HERE.parent / 'stopspec/hours.json').read_text()); v = M.likely(); one = lambda b: float(M.stop_board(v, b)[0][0]); self.assertEqual([round(one(b)) for b in ('logic', 'branch')], [d[b]['with_expected_replacement'][1] for b in ('logic', 'branch')])
        f = lambda p: [float(np.ravel(x)[0]) for x in M.development(v, p)]; self.assertAlmostEqual(f(dict(arm='stock'))[0], 747 + 72 + 135, delta=1); self.assertAlmostEqual(f(dict(arm='stock'))[1], 3559, delta=1)
        for r, more in (('stock', 0), ('fork', 165 * 1.4), ('custom', 250 * 1.4)): self.assertAlmostEqual(f(dict(arm=r, leg=r))[0] - f(dict(arm=r))[0], more, delta=1e-6, msg=r)      # a second loaded class adds a version of an own drive, never a second pair of stop boards
        for a, b in (('stock', 'stock'), ('fork', 'fork'), ('custom', 'custom'), ('stock', 'custom')):
            with M.rules({'boards'}): old = f(dict(arm=a, leg=b))[0]
            self.assertAlmostEqual(f(dict(arm=a, leg=b))[0] - old, (545.1 - 442.5) * (.6 if 'stock' not in (a, b) else 1) + 202.1, delta=1)

    def test_one_whole_draw_by_hand(self):
        """by_hand.py types every constant in again and imports nothing from the model. Eight draws, two plans each, to the dollar. They must include a failed check, a failed reset line and a failed guard."""
        v = M.draw(400); x = M.losses(v)['robot']; one = lambda i: {k: float(a[i]) for k, a in v.items()}; seen = set()
        want = [i for i in range(400) if (k := (v['check_ok'][i], v['own_ok'][i], v['guard_ok'][i], v['reset_ok'][i])) not in seen and not seen.add(k)][:8]; self.assertGreater(len(want), 5)
        for i in want:
            for r in ('stock', 'custom'): got = float(x[M.PLANS.index((r,) * 3), i]); self.assertLess(abs(B.robot(one(i), r, M.FIT, M.BRAKE, M.ARM_SLOW) - got), 1, (i, r, got))

    def test_a_shared_design_is_paid_once(self):
        v = M.likely(); f = lambda p: float(np.ravel(M.development(v, p)[0])[0]); self.assertLess(f(dict(finger='custom', arm='custom', leg='custom')), .6 * (f(dict(finger='custom')) + f(dict(arm='custom')) + f(dict(leg='custom'))))

    def test_motor_heat_matches_the_package_bad_day(self):
        """PACKAGE: 0.43 expected, 0.02 on the bad day with 30% more resistance, twice the friction and 10% less torque."""
        v = M.likely(heat=1.3, friction=2.); self.assertAlmostEqual(float((M.common_heat(v)[0] + 1) * .9 - 1), .02, delta=.02); self.assertAlmostEqual(float(M.common_heat(M.likely())[0]), .43, delta=.001)


class Fits(unittest.TestCase):
    def test_noise_curve_against_showdown(self):
        self.assertLess(M.FIT['0.25']['worst_miss_points'], 3.5); self.assertLess(M.FIT['1.0']['worst_miss_points'], 3.5)

    def test_a_wrong_curve_would_be_caught(self):
        """Planted: moteus' step taken as 4.9 mA instead of 10.1 must spoil the fit."""
        old = json.loads(json.dumps(M.DATA['showdown']))
        try:
            for d in M.DATA['showdown'].values():
                if d['drive'] == 'moteus': d['mA'] *= 4.9 / 10.1
            self.assertGreater(M.fit_noise()['0.25']['worst_miss_points'], 6)
        finally: M.DATA['showdown'] = old

    def test_travel_against_watcher(self):
        """WATCHER.md, worst total past the plan with moteus, heavy joint. This is the old rule, kept for the replay."""
        with M.rules({'guard'}):
            for ms, mm in ((10, 47), (20, 67), (28, 97), (40, 153), (60, 250)):
                got = float(M.travel(M.likely(brake_ms=ms, notice=1., inertia=.00031), 'leg', 'stock')[0]); self.assertLess(abs(got / mm - 1), .16, (ms, got, mm))

    def test_travel_against_guard(self):
        """Distance off the plan in GUARD's own runs (off_path_mm), 20 ms brake, worst fault: heavy joint f 43.3, e 41.9, d 72.8 mm; arm f 24.6, d 34.2.
        Failure seen on 2026-12-22: we added GUARD's extra travel, which starts from a planned pause and mostly runs along the plan, to a healthy stop, and got 139 mm where the runs show 43."""
        for c, s in (('leg', 'third_heavy'), ('arm', 'third_arm')):      # straight from the source study, not from our copy
            runs = json.loads((M.HERE.parent / f'guard/results/{s}.json').read_text())['runs']
            for r, a, ok in (('stock', 'f', 1), ('fork', 'f', 1), ('stock', 'd', 0), ('custom', 'e' if c == 'leg' else 'f', 1)):
                want = max(x['off_path_mm'] for x in runs if x['arrangement'] == a)
                with M.rules({'live'}): got = float(M.travel(M.likely(brake_ms=20., notice=1., inertia=.00031, guard_ok=ok), c, r)[0])
                self.assertAlmostEqual(got, want, delta=.1, msg=(c, r, ok))
        old = 30.5 + max(x['extra_mm'] for x in json.loads((M.HERE.parent / 'guard/results/third_heavy.json').read_text())['runs'] if x['arrangement'] == 'f' and x['fault'] not in M.SHARED); self.assertGreater(old, 3 * 43.3)      # the mistake would be caught

    def test_travel_against_faultwire(self):
        """FAULTWIRE.md, other machines. Full voltage with the program alive, 20 ms, heavy joint: 83 mm without a current check, 38 with it, 37 on Revision E. On the arm 43.5 without the check; with it another fault, at 24.6, is worse."""
        with M.rules({'weak'}): f = lambda c, r, **k: float(M.travel(M.likely(brake_ms=20., notice=1., inertia=.00031, **k), c, r)[0]); rows = [(f(c, r, check_ok=ok), mm, (c, r, ok)) for c, r, ok, mm in (('leg', 'stock', 0, 82.7), ('leg', 'stock', 1, 43.3), ('leg', 'fork', 0, 82.7), ('leg', 'custom', 0, 41.9), ('arm', 'stock', 0, 43.5), ('arm', 'stock', 1, 24.6), ('arm', 'custom', 0, 24.6))]      # weaker outputs left out here
        for got, mm, what in rows: self.assertAlmostEqual(got, mm, delta=.1, msg=what)
        d = M.DATA['faultwire']['leg']; self.assertEqual([round(max(x['off_mm'] for x in d[k].values())) for k in ('alive_bought', 'alive_checked', 'alive_reve')], [83, 38, 37])
        for way, by in d['sweep'].items():      # other brake times: a healthy stop plus what the fault added at 20 ms, against runs we did not fit
            for ms, mm in by.items():
                if ms != '10': self.assertLess(abs((np.polyval(M.BRAKE, float(ms)) + (1 + .0036 * (float(ms) - 20)) * (by['20'] - np.polyval(M.BRAKE, 20.))) / mm - 1), .13, (way, ms))
        for by in M.DATA['faultwire']['arm']['sweep'].values(): self.assertLess(abs((M.ARM_SLOW * np.polyval(M.BRAKE, 60.) + 1.144 * (by['20'] - M.ARM_SHARE * np.polyval(M.BRAKE, 20.))) / by['60'] - 1), .13)

    def test_travel_against_currentcheck(self):
        """Weaker wrong output. Read from CURRENTCHECK's rows, heavy joint, 20 ms, distance off the plan: worst 128 mm on moteus with or without the check, 134 on Revision E, both at 30%. The arm from our own runs.
        Failure to catch: 137 and 139 mm in CURRENTCHECK.md start from a healthy stop. Set beside distances off the plan, or added to them, they would be wrong, as on 2026-12-22."""
        rows = json.loads((M.HERE.parent / 'currentcheck/results/partial.json').read_text())['rows']; heavy = {w: max(r['hand_mm'] for r in rows if r['gear'] == '8:1' and r['way'] == w and r['share']) for w in ('as sold', 'current check 2', 'Revision E')}
        arm = {w: max(r['hand_mm'] for r in json.loads((M.HERE / 'arm_weak.json').read_text())['rows'] if r['way'] == w and r['share']) for w in heavy}; self.assertEqual([round(x) for x in heavy.values()], [128, 128, 134])
        f = lambda c, r, **k: float(M.travel(M.likely(brake_ms=20., notice=1., inertia=.00031, **k), c, r)[0]); other = dict(leg=(82.7, 43.3, 41.9), arm=(43.5, 24.6, 24.6))      # worst of the faults without weak output, as in the two tests above
        for c, t in (('leg', heavy), ('arm', arm)):
            bare, moteus, reve = (max(a, b) for a, b in zip(t.values(), other[c]))
            for r, k, want in (('stock', {}, moteus), ('fork', {}, moteus), ('sense', dict(check_ok=0), bare), ('stock', dict(check_ok=0), bare), ('custom', {}, reve), ('custom', dict(check_ok=0), reve), ('custom', dict(own_ok=0), bare)): self.assertAlmostEqual(f(c, r, **k), want, delta=.1, msg=(c, r, k))
        extra = json.loads((M.HERE.parent / 'currentcheck/results/partial.json').read_text())['gears']['8:1']['current check 2']['0.3']['worst_extra_mm']; self.assertGreater(30.5 + extra, 1.25 * heavy['current check 2'])      # the old mistake would show

    def test_the_arm_runs_say_what_their_table_says(self):
        d = json.loads((M.HERE / 'arm_weak.json').read_text()); self.assertEqual(d['errors'], [])
        for w, t in d['ways'].items():
            for s, x in t.items():
                z = [r['hand_mm'] for r in d['rows'] if r['way'] == w and r['share'] == (None if s == 'healthy stop' else float(s))]; self.assertEqual((len(z), round(max(z), 1)), (60, x['worst_past_plan_mm']))
        old = [r['hand_mm'] for r in json.loads((M.HERE.parent / 'currentcheck/results/joint_arm_rows.json').read_text()) if r['way'] == 'as sold' and r['fault'] == 'full voltage reversed']; self.assertLess(abs(max(old) / d['ways']['as sold']['1']['worst_past_plan_mm'] - 1), .5)      # other machines, same fault
        self.assertLess(max(x['worst_past_plan_mm'] for w, t in d['ways'].items() for s, x in t.items() if s == 'healthy stop'), 25)

    def test_the_drives_tie_at_small_noise_as_in_fresh(self):
        """FRESH.md, newer settings, tendon finger: moteus 47 and Revision E 46 of 48. The first settings gave 36 and 46, and our curve must not contain that gap."""
        self.assertEqual((M.DATA['fresh']['moteus, newer settings'], M.DATA['fresh']['Revision E, newer settings']), ([47, 48], [46, 48]))
        a, b = (float(M.finger_points(np.array([0.]), np.array([.6 * step]), np.array([.25]), np.array([0.]), np.array([1.]))[0]) for step in (10.1, 4.9)); self.assertLess(abs(a - b), 100 / 48)

    def test_what_short_found(self):
        d = M.DATA['short']; self.assertEqual([d[k]['fails_limit'] for k in ('c1 20 mOhm bare', 'c1 20 mOhm, two small diodes', 'c1 20 mOhm, small diodes and power diode', 'Revision E 20 mOhm in the motor lead')], [34, 5, 0, 0])

    def test_runaways_against_the_fault_tree(self):
        """tree.py on 2026-12-22, 24 joints with the cheap steps: bare 0.0522, reset lead 0.0120, Revision E first build 0.0269."""
        v = M.likely()
        for r, w, want in (('stock', False, .0522), ('stock', True, .0120), ('custom', True, .0269)): self.assertLess(abs(float(np.ravel(M.runaways(v, r, w))[0]) / want - 1), .08, r)

    def test_hours_against_the_schedule_study(self):
        """SCHEDULE.md: 3,300 h against 1,000 h to a safe arm."""
        v = M.draw(20000); d = np.median(M.development(v, dict(arm='custom'))[0] - M.development(v, dict(arm='stock'))[0]); self.assertLess(abs(d / 2300 - 1), .25, d)


class Planted(unittest.TestCase):
    def test_a_known_flip_is_found(self):
        """Route A costs 1. Route B costs 2x with x even between 0 and 1.02. By hand B wins below 0.5, and knowing x saves about 0.25."""
        x = np.random.default_rng(1).random(40000) * 1.02; loss = np.stack([np.ones_like(x), 2 * x]); r = S.resolve(loss, x); self.assertAlmostEqual(r['flip'], .5, delta=.051); self.assertAlmostEqual(r['worth'], .245, delta=.02)

    def test_a_useless_unknown_never_flips(self):
        for k in OUT['resolve']['nothing (control)'].values(): self.assertEqual(k['flip'], 0)
        x = np.random.default_rng(2).random(40000); noise = np.random.default_rng(3).normal(size=(2, 40000)); self.assertEqual(S.resolve(noise + [[0], [.05]], x)['flip'], 0)

    def test_custom_can_win(self):
        """The model must be able to say 'build it'. Noisy c1, failed resistors, no working stop, and design work that costs nothing."""
        v = M.likely(codes=4.7, before=1, slow_share=.7, sense_ok=0, reset_ok=0, fix_ok=0, v_hand=80000, v_loaded=200000, hour_usd=0, month_usd=0, custom_first=.5, custom_robot=-500, fork_h=2.3, fork_robot=3000, fork_first=.25, w_open=60000, w_sim=0)
        self.assertEqual(M.PLANS[int(np.argmin(M.losses(v)['robot'][:, 0]))], ('custom',) * 3)

    def test_failed_resistors_leave_the_drive_as_noisy_as_before(self):
        n = M.noise(M.likely(sense_ok=0)); self.assertEqual(n['sense'][0][0], n['stock'][0][0]); self.assertAlmostEqual(float(M.noise(M.likely())['sense'][0][0]), n['stock'][0][0] / 10, places=6)

    def test_the_published_shares_come_back_under_the_old_rules(self):
        """The before column must be the study we published, not a new one."""
        old = json.loads((M.HERE / 'published.json').read_text()); now = OUT['changes']['published']
        for r in M.ROUTES: self.assertAlmostEqual(now['as_drawn']['share'][r], old['main']['robot']['best_with_hindsight'][r], places=9); self.assertAlmostEqual(now['free_time']['share'][r], old['own_reasons']['free_time_no_hurry']['share'][r], places=9)
        with M.rules(M.CHANGES): x = S.brief(M.draw(S.N, S.SEED))
        self.assertEqual(x['share'], now['as_drawn']['share']); self.assertFalse(M.OLD)

    def test_every_route_is_treated_alike(self):
        """Failures seen: the changed copy's fingers were quiet for certain while the revised c1 had a 60% chance, and Revision E alone got a smaller stop board."""
        v = M.draw(3000); n = M.noise(v); bad = v['sense_ok'] < .5; self.assertTrue(np.all(n['sense'][0] == n['fork'][0])); self.assertTrue(np.all(n['fork'][0][bad] == n['stock'][0][bad]))
        for c in ('arm', 'leg'): self.assertTrue(np.all(M.travel(v, c, 'fork') <= M.travel(v, c, 'stock')))
        # Until 2026-12-22 this said that a copy and Revision E never differ by 9 mm or more. That still holds where our checks and the current check work. Where only the current check fails, FAULTWIRE's runs differ by 41 mm on the leg and 19 on the arm, and so must we
        for c, mm in (('arm', 18.9), ('leg', 40.8)):
            gap = lambda **k: float((M.travel(M.likely(brake_ms=20., notice=1., inertia=.00031, **k), c, 'fork') - M.travel(M.likely(brake_ms=20., notice=1., inertia=.00031, **k), c, 'custom'))[0])
            with M.rules({'weak'}): self.assertLess(gap(), 9); self.assertAlmostEqual(gap(check_ok=0), mm, delta=.2)
            self.assertLess(abs(gap()), 9); self.assertAlmostEqual(gap(check_ok=0, own_ok=0), 0, delta=.1)      # with weaker outputs counted, and a doubt about both drives' own stops
        self.assertEqual([M.P['check_ok'][k] for k in ('low', 'likely', 'high')], [M.P['own_ok'][k] for k in ('low', 'likely', 'high')])
        self.assertEqual({r for r in M.ROUTES if M.OPEN[r] == M.OPEN['fork'] and M.SIM[r] == M.SIM['fork']}, {'sense', 'fork'})
        f = lambda r, **k: float(np.ravel(M.development(M.likely(**k), dict(arm=r))[0])[0])
        for r, same in (('stock', True), ('fork', False), ('custom', False)): self.assertEqual(f(r, custom_watch=.3) == f(r, custom_watch=1.), same, r)      # one smaller stop board for both own boards
        for r, same in (('stock', False), ('fork', False), ('custom', True)): self.assertEqual(f(r, addon_h=.4) == f(r, addon_h=2.7), same, r)

    def test_a_planted_cheap_board_would_win_fingers_back(self):
        """If the revised board cost almost nothing and surely worked, the model must say so."""
        v = M.draw(20000); one = np.ones(20000); s = S.brief(v | dict(sense_ok=one, fork_h=.02 * one, fork_usd=50 * one, fork_first=one, fork_robot=0 * one))['share']; self.assertLess(s['stock'], .7)

    def test_every_push_goes_against_us(self):
        """Failure seen: a dear false stop and a tight allowance were pushed the wrong way, which helped us. Each input's push must hurt us at least as much as either end of its range
        or its likely value. For the allowance and the brake a middle value hurts most, so the push goes there."""
        v = M.draw(20000); i, own = M.PLANS.index(('stock',) * 3), [M.PLANS.index((r,) * 3) for r in ('fork', 'custom')]
        def lead(k, end):
            old = M.P[k]['toward']; M.P[k]['toward'] = end
            try: x = M.losses(S.toward(v, [k], 1.))['robot'].mean(1); return min(x[j] - x[i] for j in own), sum(x[j] - x[i] for j in own)
            finally: M.P[k]['toward'] = old
        for k in S.JUDGED + S.OWNER + S.TESTS: self.assertLessEqual(lead(k, M.P[k]['toward'])[1], min(lead(k, e)[1] for e in ('low', 'high', 'likely')) + 60, k)

    def test_draws_stay_in_range_and_centre_on_the_likely_value(self):
        v = M.draw(20000)
        for k, r in M.P.items():
            lo, mid, hi = (float(r[c]) for c in ('low', 'likely', 'high')); self.assertTrue(lo <= mid <= hi, k)
            if r['shape'] == 'coin': self.assertAlmostEqual(v[k].mean(), (lo + mid + hi) / 3, delta=.02, msg=k)
            else: self.assertGreaterEqual(v[k].min(), lo - 1e-9, k); self.assertLessEqual(v[k].max(), hi * (1 + 1e-9) + 1e-9, k)


class Report(unittest.TestCase):
    def test_results_repeat_with_other_draws(self):
        s = S.summary(M.losses(M.draw(30000, 4)))['robot']['best_with_hindsight']
        for r in M.ROUTES: self.assertAlmostEqual(s[r], OUT['main']['robot']['best_with_hindsight'][r], delta=.012)

    def test_every_table_in_the_report_is_the_current_one(self):
        text = R.DOC.read_text()
        for k, t in R.tables(OUT).items():
            self.assertIn(f'<!-- {k} -->\n{t}\n<!-- end -->', text, k)
        self.assertIn('## What this does not show', text); self.assertIn('our judgement, not measured', text)

    def test_the_check_is_wired_in_although_it_changes_no_total(self):
        """Seen 2026-12-22: 'check works' and 'check fails' gave the same cost to the dollar. True, not a dead switch: the 30% output goes equally far with and without the check. With strong outputs only, the same switch must cost money."""
        c = OUT['cases']; f = lambda k: c[k]['as_drawn']['average_loss']['stock']; self.assertAlmostEqual(f('check_sure'), f('check_never'), delta=1); self.assertGreater(f('strong_never') - f('strong_sure'), 10000)
        for w in M.DATA['weak'].values(): self.assertEqual(max(w['bought'], key=lambda s: w['bought'][s]['off_mm']), max(w['checked'], key=lambda s: w['checked'][s]['off_mm']))

    def test_numbers_in_the_text(self):
        text = R.DOC.read_text(); free = OUT['own_reasons']['free_time_no_hurry']['average_loss']; paid = OUT['main']['robot']['average_loss']; self.assertIn(f"{len(M.INPUTS)} inputs", text)
        for r in M.ROUTES: self.assertIn(f"${round(free[r], -2):,.0f}", text); self.assertIn(f"${round(paid[r] / 1000):,.0f},000", text)
        arm = json.loads((M.HERE / 'arm_weak.json').read_text())['ways']
        for s, say in (('0.12', '12% of full voltage'), ('0.2', '20%'), ('0.3', '30%'), ('0.5', '50%'), ('0.7', '70%'), ('1', '100%')): self.assertIn(f"| {say} | " + ' | '.join(f"{arm[w][s]['worst_past_plan_mm']:.0f} mm" for w in ('as sold', 'current check 2', 'Revision E')) + ' |', text)

    def test_filling_a_table_keeps_the_text_between_tables(self):
        """Failure seen: with empty markers the first version swallowed everything up to the next table's end."""
        text = '<!-- a -->\n<!-- end -->\nkeep this\n<!-- b -->\n<!-- end -->\n'; self.assertEqual(R.fill(text, dict(a='1', b='2')), '<!-- a -->\n1\n<!-- end -->\nkeep this\n<!-- b -->\n2\n<!-- end -->\n')
        with self.assertRaises(ValueError): R.fill(text, dict(c='3'))

    def test_the_planted_old_table_would_fail(self):
        old = json.loads(json.dumps(OUT)); old['main']['robot']['best_with_hindsight']['custom'] = .5; self.assertNotIn(R.tables(old)['wins'], R.DOC.read_text())


if __name__ == '__main__': unittest.main()
