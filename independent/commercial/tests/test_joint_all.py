"""The published numbers of the joined joint: tables come from their stored runs, the prediction is unchanged, an edited one is refused. SPDX-License-Identifier: MIT"""
import collections, copy, json, math, re, unittest
from independent.commercial.joint import predict
from independent.commercial.joint.cases import backups, layers, level1, play, report, work
from independent.commercial.joint.cases.faults import CASES, LEVEL0
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Fault


class Published(unittest.TestCase):
    def test_level_tables_come_from_their_numbers(self):
        for f in report.OUT.glob('levels-*.json'): d = json.loads(f.read_text()); self.assertEqual(report.levels_table(d) + '\n', f.with_suffix('.md').read_text(), f.name); self.assertTrue(all(r['same_values'] for r in d['rows']), 'both levels must get the same faults')

    def test_every_table_of_the_page_comes_from_the_stored_runs(self):
        """The page is filled by report.py `blocks()`. Doing it again must change nothing."""
        page = report.PAGE.read_text(); self.assertEqual(report.fill(page), page)

    def test_the_headline_counts(self):
        """The three numbers a reader remembers, counted here without report.py's own functions."""
        F = [r for f in ('level1', 'believed') for r in json.loads((report.OUT / f'{f}-confirmation.json').read_text())['faults'] if r['outcome'] != 'not tested']; falls = {'gear slips', 'coupling broken', 'brake does not grip', 'frozen, stop board stuck at run', 'frozen, brake does not grip', 'gear slips, joint angle sensor frozen'}; self.assertLessEqual(falls, {r['case'] for r in F})
        asked = {n for n, c in CASES.items() if not math.isnan(c.ask_stop)}; n = lambda v, o: sum(r['outcome'] == o for r in v); page = report.PAGE.read_text(); a = [r for r in F if r['case'] not in falls | asked]; b = [r for r in F if r['case'] in asked - falls]; c = [r for r in F if r['case'] in falls]
        self.assertEqual(len(F), len(a) + len(b) + len(c)); self.assertEqual(len({(r['case'], r['machine']) for r in F}), len(F), 'no run counted twice')
        fast = [r for r in json.loads((report.OUT / 'fastest-confirmation.json').read_text())['faults'] if r['case'] not in falls | asked]; near = lambda v: sum(r['outcome'] == 'stopped' and r['wrong_mm'] <= 25 for r in v); self.assertIn(f"{n(fast, 'stopped')} of {len(fast)} runs stopped, but only {near(fast)} within 25 mm. At random moments the same faults gave {near([r for r in F if r['case'] in {q['case'] for q in fast}])}", page)
        self.assertIn(f"in {n(a, 'stopped'):,} of {len(a):,} runs.", page); self.assertIn(f"In {sum(r['outcome'] == 'stopped' and r['wrong_mm'] <= 25 for r in a):,} of those", page); self.assertIn(f"{n(a, 'missed')} runs went unnoticed, {n(a, 'not stopped')} were noticed but not stopped, and {n(a, 'no effect')} had no visible effect", page); self.assertIn(f"{n(b, 'stopped')} of {len(b)} stops still worked", page); self.assertIn(f"{len(c) - n(c, 'stopped')} of {len(c)} such runs", page)

    def test_numbers_in_the_text(self):
        """Numbers in sentences and hand-written tables, against the stored rows they come from."""
        page = report.PAGE.read_text(); get = lambda f: json.loads((report.OUT.parents[1] / f).read_text()); has = lambda s: self.assertIn(s, page)
        h = get('cases/results/level1-confirmation.json')['healthy']; self.assertEqual((len(h), len({r['machine'] for r in h}), len({r['job'] for r in h})), (392, 28, 14)); has(f"392 runs, {sum(r['seconds'] for r in h) / 3600:.3f} simulated hours"); has(f"stopped on {len({r['machine'] for r in h if r['stopped']})} of 28 machines")
        lim = get('image/results/limit.json')['rows']; has(f"by {max(r['off_plan_mm'] for r in lim if r['old'] and r['level'] == 0):.0f} mm at level 0"); has(f"{max(r['off_plan_mm'] for r in lim if not r['old']):.0f} mm behind the plan at most"); self.assertFalse(any(r['stopped'] for r in lim if not r['old'])); self.assertTrue(all(r['stopped'] for r in lim if r['old']))
        b = {(r['layer'], r['taken']): r for r in get('cases/results/backups.json')['rows']}; w = [b["drive's own watchdog", x]['moved_mm'] for x in (False, True)]; has(f'falls {w[0]:.0f} mm, against {w[1]:.0f} mm without'); has(f"with about {b['supply cut', True]['late_a']:.0f} A"); self.assertIsNone(b['supply cut', True]['push_ended_ms'])
        m = get('cases/results/layers-moving-selection.json'); w = m['summary']; relay = 'both boards, but a plain relay on the health wire feeds the brake'; has(f"{w['both boards']['worse']} of {w['both boards']['runs']} runs turned bad. With a plain relay on the health wire in their place, {w[relay]['worse']} did"); o = {(r['off'], r['machine']): r['outcome'] for r in m['faults'] if r['case'] == 'wrong orders, heard by all'}; good = [u for k, u in o if k == 'nothing' and o[k, u] != 'spoiled']; self.assertEqual((len(good), sum(o['nothing', u] == 'stopped' and o[relay, u] == 'missed' for u in good)), (7, 4)); self.assertEqual({r['machine'] for r in m['faults'] if r['off'] == 'nothing' and r['outcome'] == 'spoiled'}, {11})
        L = {(r['board'], r['also']): r for r in get('results/leg.json')['rows'] if r['t'] == .75}
        for name, k in (('First version', 'first version'), ('Corrected', 'corrected')): r, d = L[k, ''], L[k, 'clamp dead']; has(f"| {name} | {r['frozen_beyond_mm']:.0f} mm | {r['healthy_beyond_mm']:.0f} mm | {d['peak_v']:.1f} V | {'dropped' if r['contactor_dropped'] else 'stays'} |")
        has(f"the branch reached {L['corrected', 'clamp dead, battery refuses']['peak_v']:.1f} V")
        z = get('results/prediction-replay.json'); self.assertEqual((z['prediction'], [r['same'] for r in z['rows']]), (json.loads(predict.FILE.read_text())['checksum'], [True] * 3)); has('three of the 40 machines')
        for q in json.loads(predict.FILE.read_text())['predictions'].values(): self.assertRegex(page, r'(?m)^\| [^|]+ \| ' + r' \| '.join(self.near(q[k]) for k in ('low', 'middle', 'high')) + r' \|$')

    def near(self, x): return '(?:' + '|'.join(re.escape(f'{x:.{n}f}') for n in (0, 1, 2)) + ')'

    def test_the_energy_account_closes_in_every_run(self):
        """A cut supply wire once left 1.4 J without an owner and nobody looked. Gear faults take energy out by their nature: the wrapper that lets the gear slip is a loss without an account. By hand: the clock cannot place a switch-off better than one step, so the account may miss 50 us of the highest power, plus 1 % of the energy moved for the small steps of the motor model."""
        n = 0
        for f in ('level1-confirmation', 'fastest-confirmation', 'layers-moving-selection'):
            for r in json.loads((report.OUT / f'{f}.json').read_text())['faults']:
                e = r.get('unexplained_j')
                if e and not {'gear slips', 'coupling broken'} & {x.strip() for x in r['case'].split(',')}: self.assertLess(max(map(abs, e)), 50e-6 * r['peak_a'] * r['peak_v'] + .01 * r['moved_j'] + .01, (f, r['case'], r['machine'], e)); n += 1
        self.assertGreater(n, 1000)

    def test_a_repaired_table_says_so(self):
        """Tables of which only a part was run again name the reason, and rows drawn at random were replayed."""
        for f in report.OUT.glob('*.json'):
            m = json.loads(f.read_text()); m = m.get('made', {}) if isinstance(m, dict) else {}
            if 'patched' in m: self.assertGreater(m['patched']['replayed'], 0, f.name); self.assertIn('digit for digit', f.with_suffix('.md').read_text())

    def test_chosen_lists_name_real_faults(self): self.assertLessEqual({*LEVEL0, *layers.CASES}, set(CASES))

    def test_table_of_quiet_layers_comes_from_its_numbers(self): d = json.loads((report.OUT / 'backups.json').read_text()); self.assertEqual(backups.table(d), (report.OUT / 'backups.md').read_text())

    def test_only_the_supply_cut_ends_this_push(self):
        """Output stage ignores "off" and the reset lead is broken: with the cut the motor lets go, without it the motor pushes against the closed brake for ever. Power by hand, rotor held: what is left of 15 % of full voltage after the dead time, 1.5 V^2/R, within 10 %."""
        faults = [Fault(k, .75, p, k, value=v) for p, k, v in backups.PLAN['supply cut'][1]]
        def go(off): m = data.heavy(); m['board'] = dict(off=off); return m['joint'], play.run(work.JOBS['lower'], [m], drive=level1.image, faults=faults, end=1.2).trace
        _, T = go(()); self.assertLess(T['j0.gates'][T['t'] > .80].max(), .5)
        j, T = go(('cut',)); k = T['t'] > 1.; self.assertGreater(T['j0.gates'][T['t'] > .75].min(), .5); self.assertLess(abs(T['j0.rotor_rad_s'][k]).max(), .5)
        volts = T['j0.cap_v'][k].mean(); left = .15 * .95 * volts / math.sqrt(3) - 4 / math.pi * 875e-9 * 20e3 * volts; hand = 1.5 * left ** 2 / (j['motor']['r_ohm'] + j['motor']['path_ohm']); sim = ((T['batt_a'][k] - T['neigh_a'][k]) * T['branch_v'][k]).mean(); self.assertAlmostEqual(sim / hand, 1, delta=.1)      # 875 ns: openstack/twin BOARDS, moteus_x1

    @unittest.skipUnless(predict.FILE.exists(), 'no prediction made yet')
    def test_prediction_is_unchanged_and_an_edit_shows(self):
        """The file is locked by a checksum over all of it. One digit changed must be refused."""
        d = json.loads(predict.FILE.read_text()); self.assertEqual(predict.total(d), d['checksum']); e = copy.deepcopy(d); e['predictions']['frozen_mm']['high'] += 1; self.assertNotEqual(predict.total(e), d['checksum']); self.assertEqual(d['stopped_for_nothing'], [])


if __name__ == '__main__': unittest.main()
