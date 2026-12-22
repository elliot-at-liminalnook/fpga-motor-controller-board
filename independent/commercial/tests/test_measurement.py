"""Fast checks for measurement/: planted answers, hand calculations, sample sizes, order and decision rule.

    bin/light python3 -B -m unittest tests.test_measurement      (from independent/commercial)
"""
import hashlib, io, itertools, json, math, re, sys, unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from measurement import fmt, plan, power, score as S, synth as Y

HERE = ROOT / 'measurement'
POWER, ORDER = (json.loads((HERE / f).read_text()) for f in ('power.json', 'order.json'))
DOC = (ROOT.parents[1] / 'docs/independent-commercial/MEASURE.md').read_text()


def one(test, **k): return S.score(Y.MAKE[test](**k))


class PlantedAnswers(unittest.TestCase):
    """The scorer must find numbers it was not told."""

    def test_every_test_survives_a_round_trip_through_a_file(self):
        small = {'noise': dict(enables=6, control_hz=5000)}
        for t in Y.MAKE:
            rec = Y.MAKE[t](**small.get(t, {})); a, b = S.score(rec), S.score(fmt.read(io.StringIO(fmt.write(rec))))
            self.assertEqual(a['verdicts'], b['verdicts'], t); self.assertNotIn('INVALID', b['verdicts'].values(), (t, b['problems'])); self.assertTrue(b['synthetic'])

    def test_noise(self):
        n = one('noise', seed=3, phase_a=.36)['numbers']
        self.assertAlmostEqual(n['phase_a'], .36, delta=.01)
        self.assertAlmostEqual(n['band_a'], .36 * math.sqrt(2 / 3 * 90 / 10000), delta=.008)          # 27.9 mA by hand
        # Hum along one direction. Averaging the two axes, as our first version did, would report 14 mA instead of 20.
        self.assertAlmostEqual(one('noise', seed=3, hum_a=.02)['numbers']['band_a'], math.hypot(.02, .0041), delta=.001)
        self.assertEqual(one('noise', phase_a=.36)['verdicts']['noise'], 'FAIL')

    def test_noise_formula_agrees_with_vendor_code_in_simulation(self):
        """evidence/moteus/current.json ran moteus firmware with 4.5 converter steps of noise. Our formula never saw it."""
        E = json.loads((ROOT / 'evidence/moteus/current.json').read_text())
        for b, code, hz in (('c1', .0201, 30000), ('n1', .0806, 20000), ('x1', .0806, 15000)):
            hand = 4.5 * code * math.sqrt(2 / 3 * 90 / (hz / 2)) * 1000
            self.assertAlmostEqual(E[f'{b} noise 4.5 codes, 0.5 A']['band_rms_ma'] / hand, 1, delta=.10)

    def test_friction(self):
        n = one('friction', seed=2)['numbers']
        self.assertAlmostEqual(n['k_nm_a'], .4, delta=.01); self.assertAlmostEqual(n['fixed_nm'], .37, delta=.05); self.assertAlmostEqual(n['per_load'], .088, delta=.015)
        self.assertAlmostEqual(n['left_after_model_nm'], .10, delta=.012)

    def test_a_smooth_gear_is_not_called_rough(self):
        """Our first version kept the readings taken while friction turned over after a reversal. It then said PASS for every
        gear, however smooth, which is the answer this study hoped for. This gear has almost nothing left after the model."""
        r = one('friction', left_nm=0.); self.assertEqual(r['verdicts']['hidden'], 'FAIL'); self.assertLess(r['numbers']['left_after_model_nm'], .006)

    def test_friction_on_a_plant_this_folder_did_not_write(self):
        """Stored run of real moteus firmware on the shared bench, with that bench's planetary gear planted."""
        s = S.score(fmt.read(HERE / 'examples/friction_bench.csv')); w = json.loads((HERE / 'from_bench.json').read_text())['planted']; n = s['numbers']
        self.assertAlmostEqual(n['k_nm_a'] / w['k_nm_a'], 1, delta=.05)
        self.assertAlmostEqual(n['band_at_top_nm'] / (w['fixed_nm'] + w['per_load'] * n['top_load_nm']), 1, delta=.08)
        self.assertAlmostEqual(n['fixed_nm'] / w['fixed_nm'], 1, delta=.12)

    def test_torque_loss_and_a_published_motor(self):
        for loss in (.0, .05, .2): self.assertAlmostEqual(one('torque', seed=4, loss=loss)['numbers']['loss'], loss, delta=.01)
        # Hsieh, Yeon and Herr, U8Lite, published measurement quoted in EVIDENCE-MOTORS.md: 21% lost at 50 A against 9.9 A
        i, t = np.array([9.9, 19.8, 29.7, 39.7, 49.7]), np.array([.786, 1.511, 2.149, 2.693, 3.140])
        a, c = np.linalg.lstsq(np.c_[i, i**3], t, rcond=None)[0]
        self.assertAlmostEqual(-c * 49.7**2 / a, 1 - (3.140 / 49.7) / (.786 / 9.9), delta=.03)

    def test_steps_says_who_is_to_blame(self):
        self.assertIn('force follows', one('steps')['numbers']['why'])
        self.assertIn('gears hide', one('steps', gear_gain=.3)['numbers']['why'])
        self.assertEqual(one('steps', drive_gain=.55)['verdicts']['drive_ok'], 'FAIL')
        r = one('steps', sd=.6); self.assertEqual(r['verdicts']['drive_ok'], 'UNCLEAR'); self.assertIn('cannot see a dead weight', r['numbers']['why'])

    def test_touch_latency_cut_heat(self):
        n = one('touch', extra=.015)['numbers']; self.assertAlmostEqual(n['high_extra_mean_n'], .015, delta=.002); self.assertAlmostEqual(n['low_extra_mean_n'], .0075, delta=.002); self.assertAlmostEqual(n['dose_high_a'], .12, delta=.003)
        self.assertAlmostEqual(one('latency', late=.03)['numbers']['late_share'], .03, delta=.002)
        self.assertEqual(one('latency', lost=.05)['verdicts']['fast'], 'FAIL')                        # a lost answer is a late answer
        n = one('cut', slow=1.6, back=.4, P=8.)['numbers']; self.assertAlmostEqual(n['ratio'], 1.6, delta=.08); self.assertAlmostEqual(n['run_on_s'], 1.6 * .0158 + .00046, delta=.0015); self.assertAlmostEqual(n['load_w'], 8, delta=.5); self.assertAlmostEqual(n['returned'], .4, delta=.04)
        n = one('heat', final=60.)['numbers']; self.assertAlmostEqual(n['final_c'], 60, delta=1); self.assertAlmostEqual(n['time_constant_s'], 700, delta=70)

    def test_a_short_heat_run_never_passes(self): self.assertEqual(one('heat', long=1.2)['verdicts']['cool'], 'UNCLEAR')


class HandCalculations(unittest.TestCase):
    def test_capacitor_run_on_time_and_safe_energy(self):
        # 2.2 mF from 12 V to 5.4 V at 6 W: 0.5*0.0022*(144-29.16)/6 = 21.05 ms. Room up to 30 V: 0.5*0.0022*(900-144) = 0.832 J
        self.assertAlmostEqual(one('cut', P=6.)['numbers']['expected_s'], .02105, delta=.0012)
        self.assertIn('0.832 J', S.score(Y.plant(Y.cut(), Y.FAULTS['cut']['unsafe energy']))['problems'][0])

    def test_version_3_changed_reasons_but_no_limit(self):
        # No recording exists. Version 3 only says that the 15 ms cut limit copies our own slowest card and misses the 7 to 11 ms of the blind check.
        old, new = (json.loads((HERE / n).read_text()) for n in ('limits_v2.json', 'limits.json')); strip = lambda d: {k: {a: b for a, b in v.items() if a != 'why'} for k, v in d.items() if k != '_about'}
        self.assertEqual(strip(old), strip(new)); self.assertEqual([k for k in strip(new) if old[k]['why'] != new[k]['why']], ['cut', 'freeze'])
        self.assertEqual(new['cut']['stop_s'], .015); self.assertIn('NOT a stop time shown to be good enough', new['cut']['why']); self.assertIn('7–11 ms', DOC)

    def test_limits(self):
        L = S.LIMITS
        self.assertAlmostEqual(L['torque']['loss'], 1 - 57.83 / 60, delta=.0005)
        self.assertAlmostEqual(math.sqrt(1 + 1 / L['friction']['ratio']**2), 1.05, delta=.001)
        self.assertAlmostEqual(L['latency']['late_s'], L['latency']['touch_s'] / 2); self.assertAlmostEqual(L['touch']['shift_n'], L['touch']['mean_n'] / 4); self.assertAlmostEqual(L['touch']['peak_shift_n'], L['touch']['band_n'] / 4); self.assertAlmostEqual(L['touch']['force_error_n'], L['touch']['mean_n'] / 4)
        self.assertEqual([L['heat']['max_c'][k] for k in ('moteus-x1', 'moteus-r5', 'moteus-n1')], [105 - 15, 85 - 15, 75 - 25])

    def test_exact_shares(self):
        self.assertAlmostEqual(S.share(0, 299)[1], 1 - .025**(1 / 299), delta=1e-9)
        self.assertGreaterEqual(S.share(36, 40)[0], .75); self.assertLess(S.share(35, 40)[0], .75)

    def test_stored_hand_numbers_are_current(self):
        now = json.loads(json.dumps(power.hand()))
        def same(a, b, k=''):
            if isinstance(a, dict): self.assertEqual(set(a), set(b), k); [same(a[x], b[x], x) for x in a]
            elif isinstance(a, list): [same(x, y, k) for x, y in zip(a, b)]
            else: self.assertAlmostEqual(a, b, places=6, msg=k)
        same(now, POWER['hand'])

    def test_five_milliampere_threshold_fits_vendor_code_in_simulation(self):
        """n1 and x1 passed 6 of 6 at 0.6 steps and 0 of 6 at 4.5. c1 passed at 4.5. The threshold must lie between."""
        h = POWER['hand']['phase noise at which 29 of 30 signs of a 5 mA step are right 90% of the time, converter steps']
        for b in ('n1', 'x1'): self.assertTrue(.6 < h[b] < 4.5)
        self.assertGreater(h['c1'], 4.5)


class ErrorRates(unittest.TestCase):
    def test_planned_sizes_have_power_and_few_false_passes(self):
        for name, (q, _, _, cases) in power.CASES.items():
            for case, (_, want) in cases.items():
                r = POWER[name]['cells'][case][str(power.PLANNED[name])]; self.assertEqual(r['INVALID'], 0, (name, case))
                if want is None: self.assertLessEqual(r['PASS'], .10, (name, case))
                else: self.assertGreaterEqual(r[want], .80, (name, case)); self.assertEqual(r[{'PASS': 'FAIL', 'FAIL': 'PASS'}[want]], 0, (name, case))

    def test_a_few_fresh_sessions_agree_with_the_table(self):
        for name in ('friction', 'latency', 'cut', 'freeze', 'heat'):
            for case, (settings, want) in power.CASES[name][3].items():
                if want: self.assertEqual(power.rates(name, power.PLANNED[name], settings, 3, seed=777)[want], 1, (name, case))


class OrderAndDecision(unittest.TestCase):
    MAIN = tuple(plan.PLAN['chances']); GOOD = {k: 'PASS' for k in MAIN}

    def test_no_reason_needs_every_job_done(self):
        """Every combination of the seven deciding verdicts. Our first rule said Buy for a drive that failed the 1 N hold."""
        n = 0
        for v in itertools.product(('PASS', 'FAIL', 'UNCLEAR'), repeat=len(self.MAIN)):
            d = dict(zip(self.MAIN, v)); c = plan.decide(d)['call']
            if c.startswith('No reason'): n += 1; self.assertEqual((d['touch.works'], d['latency.fast'], d['latency.reaction']), ('PASS',) * 3)
            if c.startswith('No reason for custom'): self.assertEqual(d['freeze.frozen'], 'PASS')
            if c.startswith('A reason'): self.assertIn('FAIL', v)
            self.assertNotIn('Buy', c)
        self.assertGreater(n, 0); self.assertEqual(plan.decide({})['call'], 'Not decided yet')

    def test_failed_job_that_worse_current_does_not_change_is_not_a_buy(self):
        d = plan.decide({**self.GOOD, 'touch.works': 'FAIL', 'noise.noise': 'FAIL'}); self.assertEqual(d['reasons'][plan.REASONS[0]], 'open'); self.assertEqual(d['call'], 'Not decided yet')
        r = one('touch', good=.3); self.assertEqual(r['verdicts'], {'works': 'FAIL', 'insensitive': 'UNCLEAR'})

    def test_protection_stays_open_without_a_frozen_run(self):
        d = {k: 'PASS' for k in self.MAIN if k != 'freeze.frozen'} | {'freeze.reset': 'PASS'}; self.assertEqual(plan.decide(d)['reasons'][plan.REASONS[2]], 'open'); self.assertIn('still open', plan.decide(d)['call'])

    def test_doubt_by_hand(self):
        """One open coin toss: only the frozen stop is unknown, and it splits the call in two."""
        sure = {'PASS': 1., 'FAIL': 0., 'UNCLEAR': 0.}; bad = {'PASS': 0., 'FAIL': 1., 'UNCLEAR': 0.}
        p = {}
        for k, (_, entry, size, good, ill, _) in plan.PLAN['chances'].items(): p.setdefault(entry, {'cells': {}})['cells'].update({good: {size: sure}, ill: {size: bad if k == 'freeze.frozen' else sure}})
        d = plan.Doubt(p, {'freeze.frozen': -.3}); self.assertAlmostEqual(d.left([]), 1, places=6); self.assertAlmostEqual(d.left(['freeze']), 0, places=6); self.assertAlmostEqual(d.left(['latency', 'touch']), 1, places=6)

    def test_only_tests_that_can_change_the_call_are_ranked_first(self):
        rows = plan.order(); self.assertEqual(rows, ORDER['order']); flags = [r['can_change_the_call'] for r in rows]; self.assertEqual(flags, sorted(flags, reverse=True))
        self.assertEqual({r['test'] for r in rows if not r['can_change_the_call']}, {'steps', 'friction', 'torque', 'heat'})
        for r in rows:
            if not r['can_change_the_call']: self.assertEqual(r['doubt_removed_bits'], 0); self.assertIn('use', plan.PLAN['tests'][r['test']])
        seen = []
        for r in rows: self.assertTrue(set(plan.PLAN['tests'][r['test']]['after']) <= set(seen)); seen.append(r['test'])
        self.assertEqual(rows[-1]['total_usd'], sum(k['usd'][1] for k in plan.PLAN['kit'].values()))
        self.assertEqual({k: list(plan.changes(k)) for k in plan.PLAN['chances']}, ORDER['changes_the_call'])

    def test_every_moving_test_includes_the_energy_parts(self):
        for t in plan.PLAN['tests']: self.assertEqual('energy' in plan.kit(t), t != 'noise', t)

    def test_results_from_two_drives_are_not_combined_and_synthetic_never_decides(self):
        a, b = one('latency'), one('cut'); self.assertIn('SYNTHETIC', plan.combine([a, b])['call'])
        b['unit_id'] = 'another'; self.assertIn('different drives', plan.combine([a, b])['call'])

    def test_the_call_names_the_lowest_voltage_tested(self):
        rows = [dict(test=t, drive='d', unit_id='u', limits_sha256='x', synthetic=False, bus_v=v, verdicts={k.split('.')[1]: 'PASS' for k in self.MAIN if k.startswith(t)}) for t, v in (('noise', 24), ('latency', 24), ('touch', 24), ('cut', 12), ('freeze', 12))]
        self.assertEqual(plan.combine(rows)['call'], 'No reason for custom hardware found on this small joint at 12 V')


class Report(unittest.TestCase):
    def test_report_names_the_limits_it_was_written_for(self): self.assertIn(hashlib.sha256((HERE / 'limits.json').read_bytes()).hexdigest()[:16], DOC)

    def test_report_table_matches_order(self):
        names = re.findall(r'^\| \d \| \*\*(\w+)\*\*', DOC, re.M); self.assertEqual(names, [r['test'] for r in ORDER['order']])
        for r in ORDER['order']: self.assertRegex(DOC, rf"\*\*{r['test']}\*\*.*\| \${r['added_usd']} \| {r['added_hours']:g} h \|")
        for k in ('equipment_usd', 'with_labour_usd'): self.assertIn(f"${ORDER['deciding_set']['likely'][k]:,}", DOC); self.assertIn(f"${ORDER['noise_alone'][k]:,}", DOC)

    def test_noise_comes_first_on_a_c1(self):
        """Failure seen: the plan bought an n1 and put noise fourth, while three finger studies wait for the c1's noise."""
        n, c = ORDER['noise_alone'], ORDER['noise_first_on_a_c1']; self.assertEqual((n['equipment_usd'] - c['equipment_usd'], n['hours']), (149 - 69, c['hours'])); self.assertEqual(c['with_labour_usd'], 298 + 45 * 12)
        self.assertIn(f"**${c['equipment_usd']} and {c['hours']:g} hours**", DOC); self.assertIn(f"${c['with_labour_usd']}", DOC); self.assertIn(f"${ORDER['deciding_set_on_a_c1']['equipment_usd']:,}", DOC)
        most = POWER['hand']['phase noise that just passes the band limit, converter steps']['c1']; self.assertAlmostEqual(most, 1 / (20.1 * math.sqrt(2 / 3 * 90 / 15000)), places=3); self.assertIn(f'below about {most:.1f} converter steps', DOC)

    def test_report_shopping_list_matches_plan(self):
        for k in [*plan.PLAN['kit'].values(), plan.PLAN['drive_c1']]: self.assertRegex(DOC, r'\| \$?{} \| \$?{} \| \$?{} \|'.format(*k['usd']), k['what'])

    def test_report_says_nothing_was_measured(self): self.assertIn('Nothing has been bought, powered, programmed or measured', DOC)


if __name__ == '__main__': unittest.main()
