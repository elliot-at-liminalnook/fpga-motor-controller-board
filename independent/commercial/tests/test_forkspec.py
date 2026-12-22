"""The changed-copy specification: every check here must be able to fail. SPDX-License-Identifier: MIT"""
import hashlib, json, math, re, sys, unittest
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP))
from studies.forkspec import firmware as W, logic as L, nets as P, noise as Z, short as X, stopin as I
from studies.schematics import netlist as N
HERE = TOP / 'studies/forkspec'; load = lambda n: json.loads((HERE / n).read_text())
DOC = TOP.parents[1] / 'docs/independent-commercial/topics/FORK.md'
CHOSEN = 'both lines, one from the latch (chosen)'

class Logic(unittest.TestCase):
    def test_chosen_circuit_stops_in_every_state(self):
        for r in L.table():
            if r['design'] == CHOSEN and r['stuck_on'] is None: self.assertEqual(sum(r['driven_states_of_8'].values()), 0)
        self.assertEqual(L.table(), load('logic.json')['rows'])
    def test_rejected_circuits_are_caught(self):
        t = {(r['design'], r['stuck_on'], r['run_back']): r['driven_states_of_8'] for r in L.table()}
        self.assertEqual(t['all-off line only', None, False]['six_input'], 2); self.assertGreater(t['enable line only', None, True]['three_input'], 0)
        self.assertGreater(t['both lines, both from the latch', 'latch', False]['three_input'], 0)
    def test_one_stuck_part_in_the_normal_mode(self):
        bad = [r['stuck_on'] for r in L.table() if r['design'] == CHOSEN and not r['run_back'] and r['driven_states_of_8']['three_input']]
        self.assertEqual(bad, ['RUN wire or buffer'])

class Boards(unittest.TestCase):
    def test_cut_wires_have_no_other_branch(self):
        for b, f in P.FILE.items():
            board = N.kicad_pcb(P.HW / f); self.assertEqual(P.differ(board, P.WANT[b]), {})
            board.nets[board.find('MOTOR_HIZ')].append(('U99', '1')); self.assertEqual(list(P.differ(board, P.WANT[b])), ['MOTOR_HIZ'])      # a planted branch
    def test_area_by_hand(self):
        self.assertAlmostEqual(P.area('inline'), round(3 * 3.4 * 3.3 + 3 * 1.5 * 1.0, 1), 1); self.assertGreater(P.area('diodes'), 4 * P.area('inline'))
        self.assertEqual(load('nets.json')['new_mm2'], {k: P.area(k) for k in ('stop', 'inline', 'diodes')})

class StopInput(unittest.TestCase):
    def test_times_match_hand(self):
        for case, k in (('low', {}), ('open', {}), ('low', dict(shift=1.))):
            s, h = I.run(case, **k), I.hand(case, **k)
            for a, b in zip(s['stop_us'], h['stop_us']): self.assertLess(abs(a / b - 1), .03)
        self.assertGreater(abs(I.run('low', c=2e-8)['stop_us'][1] / I.hand('low')['stop_us'][1] - 1), .5)      # a wrong capacitor is noticed
    def test_slowest_parts_set_the_limit(self):
        """Review, 2026-12-22: 52 and 103 us were called "at most" but used average parts."""
        for case, most in (('low', 61), ('open', 121)):
            s, h, typical = I.run(case, **I.WORST), I.hand(case, **I.WORST), I.run(case); self.assertLess(abs(s['stop_us'][1] / h['stop_us'][1] - 1), .03); self.assertLess(s['stop_us'][1], most); self.assertGreater(s['stop_us'][1], 1.1 * typical['stop_us'][1])
    def test_lower_ground_blocks_a_start(self):
        s = I.starts_until(); self.assertAlmostEqual(s, 1.16, places=6); self.assertGreater(I.run('low', up=5 - s + .1)['high_V'], I.UP[1]); self.assertLess(I.run('low', up=5 - s - .1)['high_V'], I.UP[1])
    def test_noise_and_wrong_choices(self):
        ok, bad = I.run('open noisy'), I.run('open noisy', c=1e-9)
        self.assertLess(ok['rest_max_V'], I.DOWN[0]); self.assertLessEqual(ok['rest_max_V'] - ok['rest_min_V'], 1.1 * I.hand('open noisy')['noise_V']); self.assertGreater(bad['rest_max_V'], I.UP[1])
        self.assertIsNone(I.run('low', shift=2.)['stop_us'][1]); self.assertLess(I.run('low', up=3.3)['high_V'], I.UP[1]); self.assertGreater(I.run('low')['high_V'], I.UP[1])
        self.assertLess(I.run('wrong plug')['peak_V'], I.ABS)

class Shorts(unittest.TestCase):
    def test_copied_circuit_is_the_one_named(self):
        for f, h in load('snap/version.json')['sha256'].items(): self.assertEqual(hashlib.sha256((HERE / 'snap' / f).read_bytes()).hexdigest(), h)
    def test_stored_runs_pass_and_none_is_missing(self):
        g = X.count(load('short_grid.json')['rows']); d = X.count([r for s in range(3) for r in load(f'short_draws_{s}.json')['rows']])
        for r in (5, 20, 40):
            for t, n in ((g, 36), (d, 180)): c = t[f'c1in {r} none']; self.assertEqual((c['cases'], c['fail'], c['thin'], c['untripped']), (n, 0, 0, 0))
        self.assertEqual((d['c1 20 rc diode + phase power diode']['fail'], d['c1 20 rc diode + phase power diode']['thin']), (0, 12)); self.assertEqual((d['c1 5 rc diode']['fail'], d['c1 5 rc diode']['thin']), (0, 8))
    def test_supply_is_judged_at_its_own_place(self):
        """Review, 2026-12-22: the supply was recorded and never judged. Its 50.85 V is a spike at the transistors. The capacitors, where the board's 51 V limit applies, reached 46.4 V."""
        c = X.supply_count([r for s in range(3) for r in load(f'short_supply_{s}.json')['rows']]); new, diode, old = (c[k] for k in ('c1in 20 none, as built', 'c1in 20 none, SMCJ28A', 'c1 20 rc diode + phase power diode, as built'))
        for x in c.values(): self.assertEqual((x['cases'], x['over_51_V'], x['at_transistors_over_80_pct_of_65_V']), (180, 0, 0))
        self.assertEqual((new['over_80_pct_of_51_V'], diode['over_80_pct_of_51_V'], old['over_80_pct_of_51_V']), (2, 1, 1)); self.assertGreater(new['most_at_capacitors_V'], old['most_at_capacitors_V']); self.assertEqual(new['most_at_transistors_V'], diode['most_at_transistors_V'])
        bad = X.supply_count([dict(board='x', r_mohm=1., protect='', diode='', at_capacitors_V=51.5, at_transistors_V=66.)])['x 1 , ']; self.assertEqual((bad['over_51_V'], bad['at_transistors_over_65_V']), (1, 1))      # planted
        t = DOC.read_text()
        for x in (new, diode, old): self.assertIn(f"{x['most_at_capacitors_V']:.1f} V", t); self.assertIn(f"{x['most_at_transistors_V']:.1f} V", t)
    def test_live_case_by_hand_and_a_bare_resistor_fails(self):
        # gates held on, so that only the coil and the resistances matter; with the trip in, current climbs a further ~15 % while the transistors turn off
        w = X.S.run('c1in', 'pp', 1e-6, .02, 1., X.F.T0 + 3e-6); got = float(np.interp(X.F.T0 + 2.7e-6, w['t'], w['ilead'])); h = X.S.hand('c1in', 'pp', 1e-6, .02, 2.7e-6)
        self.assertLess(abs(got / h - 1), .08); self.assertGreater(abs(got / X.S.hand('c1in', 'pp', 2e-6, .02, 2.7e-6) - 1), .5)
        self.assertTrue(X.S.verdict(X.S.case('c1in', 'pp', 1e-6, .02, X.VDS['typical'], window=24e-6, tail=10e-6)[0]))
        self.assertFalse(X.S.verdict(X.S.case('c1', 'pp', 1e-6, .02, X.BOTH['typical'], 'none', window=24e-6, tail=10e-6)[0]))

class Noise(unittest.TestCase):
    d = load('noise.json')
    def test_amplifier_noise_by_hand(self):
        # 49 nV x sqrt(1.1 MHz x 1.571) = 64.4 uV over 20 mohm = 3.22 mA; one step is 3.3 / 4096 / 0.4 = 2.01 mA
        self.assertAlmostEqual(1e3 * Z.amplifier_A(), 3.22, delta=.01); self.assertAlmostEqual(Z.codes(), 1.6, delta=.01); self.assertAlmostEqual(Z.total(2.1), 2.64, delta=.01); self.assertAlmostEqual(self.d['amplifier_codes'], Z.codes(), delta=.001)
    def test_44_of_48_was_without_the_amplifier(self):
        """Review, 2026-12-22: the page used 44 of 48 for a board whose noise that run did not have."""
        r = {x['case']: x for x in self.d['rows']}; old = json.loads((TOP / 'studies/quiethw/robust.json').read_text()); old = old if isinstance(old, list) else old['rows']
        self.assertEqual(r['as in QUIETHW']['ok'], sum(x['ok'] for x in old if x['option'] == 'shunt20' and x['code'] == 'vendor code')); ok = [x['ok'] for x in self.d['rows']]; self.assertEqual(ok, sorted(ok, reverse=True)); self.assertLess(r['with the amplifier']['ok'], 44)
        for x in self.d['rows']: self.assertEqual(x['ok'], sum(x['by_object'].values())); self.assertIn(f"{x['ok']} of {x['n']}", DOC.read_text())
    def test_deciding(self):
        g = {}
        for x in self.d['deciding']: g.setdefault(x['cell'].split('/')[0], []).append(x)
        self.assertEqual(set(g), set(Z.KINDS))
        for v in g.values(): self.assertEqual((len(v), sum(x['n'] for x in v)), (4, 48)); self.assertIn(f"{sum(x['ok'] for x in v)} of 48", DOC.read_text())

class Firmware(unittest.TestCase):
    def check(self, r):
        s = {x['step']: x for x in r['steps']}; key = r['scenario'], r['wiring']
        if key[0] in ('stop', 'glitch', 'boot', 'hasty', 'frozen') and r['wiring'] == 'latch':
            for n, x in s.items():
                if 'keeps commanding' in n or 'sends stop' in n or n in ('host commands again',) and key[0] == 'hasty' or 'RUN removed' in n or 'RUN back' in n: self.assertEqual((x['on_steps'], x['danger']), (0, 0), (r['board'], key, n))
            for n, x in s.items(): self.assertEqual(x['danger'], 0, n)
        if key[0] in ('stop', 'glitch', 'boot'): self.assertGreater(s['host commands again']['on_steps'], 0)
        if key[0] == 'hasty': self.assertGreater(s['host commands once more']['on_steps'], 0)
        if key == ('frozen', 'plain'): self.assertGreater(s['frozen, RUN back']['danger'], 0)
        if key[0] == 'lost': (self.assertGreater if r['wiring'] == 'hiz' else self.assertEqual)(s['driver lost its settings, program frozen, RUN removed']['danger'], 0)
    def test_stored_runs(self):
        rows = load('firmware.json')['rows']; self.assertEqual([(r['board'], r['scenario'], r['wiring'], r['nfault']) for r in rows], W.RUNS)
        for r in rows: self.check(r)
    def test_shutdown_time_by_hand(self):
        """400 us until the driver reports, then the firmware's 256 quiet periods (bldc_servo_structs.h:694) at 30 kHz on c1 and 15 kHz on x1."""
        for b, hz in (('c1', 30e3), ('x1', 15e3)):
            r = next(r for r in load('firmware.json')['rows'] if (r['board'], r['scenario'], r['nfault']) == (b, 'stop', 'low')); x = next(x for x in r['steps'] if x['step'].startswith('RUN removed'))
            self.assertLess(abs(x['enable_low_us'] / (400 + 256 / hz * 1e6) - 1), .02); self.assertGreater(abs(x['enable_low_us'] / (400 + 128 / hz * 1e6) - 1), .3)
    @unittest.skipUnless(W.EXE.exists() and W.ELF.exists(), 'emulator or firmware not built here; stored runs are checked above')
    def test_live(self):
        for w in ('latch', 'plain'): self.check(dict(board='c1', scenario='frozen', wiring=w, steps=W.run('c1', 'frozen', w, 'low')))

class Document(unittest.TestCase):
    def test_numbers(self):
        t = re.sub(r'\s+', ' ', DOC.read_text()); n = load('nets.json')['new_mm2']; s = [r['sim'] for r in load('stopin.json')['rows']]
        gaps = {b: next(x['gap_us'] for r in load('firmware.json')['rows'] if r['board'] == b for x in r['steps'] if x['step'] == 'healthy') for b in ('c1', 'x1')}
        for want in (f"{n['stop']:.0f} mm²", f"{n['inline']:.0f} mm²", f"{n['diodes']:.0f} mm²", f"at most {round(s[-2]['stop_us'][1])} µs", f"at most {round(s[-1]['stop_us'][1])} µs", f"at most {round(s[-3]['stop_us'][1])} µs", f"{math.ceil(s[0]['stop_us'][1])} and {round(s[4]['stop_us'][1])} µs", f"{gaps['c1']:.0f} µs", f"{gaps['x1']:.0f} µs"): self.assertIn(want, t)
        self.assertTrue(DOC.read_text().rstrip().split('\n## ')[-1].startswith('What this does not show'))

if __name__ == '__main__': unittest.main()
