"""Shorts on the drives, and the branch fuses. SPDX-License-Identifier: MIT"""
import json, re, sys, unittest
from pathlib import Path
import numpy as np
BASE = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE))
from studies.short import branch as B, facts as F, report as P, spice as S
HERE = BASE / 'studies/short'; load = lambda n: json.loads((HERE / n).read_text())
DOC = BASE.parents[1] / 'docs/independent-commercial/topics/SHORT.md'


class Physics(unittest.TestCase):
    def test_slow_short_matches_the_coil_formula(self):
        w = S.run('c1', 'pp', 1e-6, .02, 1., F.T0 + 3e-6); got = np.interp(F.T0 + 2.7e-6, w['t'], w['ilead']); hand = S.hand('c1', 'pp', 1e-6, .02, 2.7e-6)
        self.assertLess(abs(got / hand - 1), .08); self.assertGreater(abs(got / S.hand('c1', 'pp', 2e-6, .02, 2.7e-6) - 1), .5)      # a wrong coil fails
    def test_stored_hand_checks(self):
        for r in load('normal.json')['hand']:
            with self.subTest(r['case']): self.assertLess(abs(r['sim_A'] / r['hand_A'] - 1), .10)
    def test_resistor_voltage_is_current_times_resistance(self):
        w = S.run('c1', 'pp', 1e-6, .02, 1., F.T0 + 3e-6); self.assertAlmostEqual(w['pb'][-1] / (w['ilead'][-1] * .02), 1, delta=.03)
    def test_trip_waits_for_the_whole_delay(self):
        t = np.arange(0, 5e-6, 1e-8); self.assertIsNone(S.first(t, (t > 1e-6) & (t < 2.9e-6), 2e-6)); self.assertAlmostEqual(S.first(t, t > 1e-6, 2e-6), 3e-6, delta=3e-8)


class Answers(unittest.TestCase):
    def setUp(self): self.r = P.rows(); self.s = load('summary.json')
    def test_grid_is_whole_and_one_row_repeats(self):
        self.assertEqual(len(self.r), 1556); want = P.pick(self.r, board='c1', fault='pv', lead_uH=1., r_mohm=20., protect='none', setting='c1_best', corner='late')[0]
        got, _ = S.case('c1', 'pv', 1e-6, .02, F.late('c1_best'), window=24e-6, tail=10e-6)
        self.assertAlmostEqual(got['pin_max'] / want['pin_max'], 1, delta=.02); self.assertAlmostEqual(got['off_us'] / want['off_us'], 1, delta=.02)
    def test_bare_20_mohm_fails_and_guarded_passes(self):
        g = lambda p: P.pick(self.r, board='c1', r_mohm=20., protect=p, setting='c1_best'); lead = [x for x in g('none') if x['fault'] in P.LEAD]
        self.assertEqual(sum(not S.verdict(x, 1, 'amplifier') for x in lead), 34); self.assertTrue(all(S.verdict(x, .8, 'amplifier') for x in g('rc diode'))); self.assertFalse(all(S.verdict(x, 1, 'amplifier') for x in g('power diode')))
    def test_the_network_alone_does_not_save_the_phase_pin(self):
        """Found by a reviewer: this study first scored the amplifier pins only and said 20 mohm 'passes every case'. The current of a short to ground comes back through the resistor and drags SHx past -5 V."""
        short = lambda r, p: S.case('c1', 'pg', 1e-7, r, F.SET['c1_best'], p, window=24e-6, tail=10e-6)[0]; x = short(.02, 'rc diode')
        self.assertTrue(S.verdict(x, .8, 'amplifier')); self.assertFalse(S.verdict(x)); self.assertAlmostEqual(x['sh_min'], -7.13, delta=.1); self.assertGreater(x['sh_low_s'], 1e-6)
        for p in ('rc diode + phase power diode', 'rc diode + phase pin clamp'): self.assertTrue(S.verdict(short(.02, p)), p)
        x = short(.01, 'rc diode'); self.assertTrue(S.verdict(x)); self.assertFalse(S.verdict(x, .8)); self.assertTrue(S.verdict(short(.002, 'none')))
        g = lambda p, r: [S.verdict(x) for x in P.pick(self.r, board='c1', protect=p, r_mohm=r, setting='c1_best') if x['fault'] in P.LEAD]
        self.assertEqual([(len(v), v.count(False)) for v in (g('rc diode', 20.), g('rc diode', 15.), g('rc diode', 10.), g('rc diode + phase power diode', 20.), g('rc diode + phase pin clamp', 20.))], [(36, 5), (36, 3), (36, 0), (36, 0), (36, 0)])
        self.assertTrue(all(S.verdict(x) for x in P.pick(self.r, board='reve_in')))                       # the resistor in the motor lead is out of this path
    def test_phase_power_diode_stays_under_its_surge_rating(self):
        """Diode current = lead + lower - upper transistor. Without the diode that must add to nothing. V10P10: 180 A for a 10 ms half sine (Vishay 89006 p. 1); ours lasts microseconds."""
        i = lambda p, l: (lambda w: float(np.abs(w['ilead'] - w['iha'] + w['ila'])[w['t'] > 3.6e-6].max()))(S.run('c1', 'pg', l, .02, 3.25e-6, 20e-6, p))
        self.assertLess(i('rc diode', 5e-8), .5); self.assertAlmostEqual(i('rc diode + phase power diode', 5e-8), 171, delta=5)
    def test_phase_voltage_by_hand(self):
        """0.5 uH to ground: the lead's current times resistor, source and body-diode resistance, plus 0.9 V."""
        x = S.case('c1', 'pg', 5e-7, .02, F.SET['c1_best'], 'rc diode')[0]; hand = S.hand_phase('c1', S.hand('c1', 'pg', 5e-7, .02, x['off_us'] * 1e-6), .02); self.assertLess(abs(x['sh_min'] / hand - 1), .12); self.assertGreater(abs(S.hand_phase('c1', x['lead_A'], .01) / x['sh_min'] - 1), .2)
    def test_pin_clamp_holds_the_upper_transistor_partly_on(self):
        """The price of the cheap clamp: the driver holds the gate at the clamped pin while the transistor's source is volts lower. Also: before the short, pin and phase agree (they did not when two nodes shared a name)."""
        a, b = (S.run('c1', 'pg', 1e-7, .02, 3.25e-6, 9e-6, p) for p in ('rc diode', 'rc diode + phase pin clamp')); at = lambda w: float(np.interp(4.5e-6, w['t'], w['iha'])); self.assertLess(at(a), 1.); self.assertGreater(at(b), 20.); self.assertAlmostEqual(b['sha'][0], b['a'][0], delta=.1)
    def test_all_guesses_at_once(self):
        d = self.s['draws']; f = lambda k: (d[k]['cases'], d[k]['fails_limit']); self.assertEqual({x['untripped'] for x in d.values()}, {0})
        self.assertEqual([f(k) for k in ('2.0 | none', '10.0 | rc diode', '20.0 | rc diode', '20.0 | rc diode + phase power diode', '20.0 | rc diode + phase pin clamp')], [(180, 0), (180, 14), (180, 25), (180, 0), (180, 0)])
        self.assertEqual(d['20.0 | rc diode']['fails_amplifier'], 0); self.assertGreater(d['20.0 | none']['fails_amplifier'], 150)
    def test_largest_bare_resistor(self):
        l = self.s['largest']; self.assertEqual(l['c1_best, bare, leads from 0.05 uH']['with_margin'], 2.); self.assertEqual(l['c1_best, bare, leads from 1 uH']['with_margin'], 7.); self.assertIsNone(l['c1_best, none, transistor failed']['printed_limit'])
        self.assertEqual(self.s, P.main())
    def test_sense_trip_is_blind_to_a_short_to_ground(self):
        """Current returns through ground, not through the resistor: only the transistor-voltage trip can act."""
        z = P.pick(self.r, board='c1', fault='pg', setting='c1_best', protect='none', r_mohm=20.); self.assertTrue(z)
        for x in z: self.assertEqual(x['by'], 'upper transistor voltage'); self.assertLess(x['pin_max'], .25); self.assertLess(x['pin_min'], -1.)
        w = S.run('c1', 'pg', 1e-6, .02, 1., F.T0 + 10e-6); self.assertIsNone(S.tripped(w, 'pg', dict(sen=.25, deg=2e-6, prop=0))[0])
    def test_guesses_do_not_flip_the_answers(self):
        d = load('doubt.json')['rows']; self.assertEqual(len(d), 66)
        self.assertTrue(all(x['amplifier_margin'] for x in d if x['protect'] == 'rc diode')); self.assertFalse(all(x['limit'] for x in d if x['protect'] == 'rc diode' and x['r_mohm'] == 20)); self.assertTrue(all(x['limit'] for x in d if x['protect'] == 'rc diode + phase power diode')); self.assertFalse(any(x['limit'] for x in d if x['r_mohm'] == 20 and x['protect'] == 'none'))
        two = [x for x in d if x['r_mohm'] == 2]; self.assertTrue(all(x['limit'] for x in two)); self.assertEqual(sum(not x['margin'] for x in two), 4)
    def test_no_false_trip_in_normal_use(self):
        n = load('normal.json')
        for x in n['legs']: self.assertLess(3 * max(x['sense_over_s'], x['upper_over_s'], x['lower_over_s']), x['shortest_delay_s'])
        self.assertGreater(min(x['transistor_low_A'] for x in n['levels']), 1.25 * 5); self.assertGreater(min(x['sense_low_A'] for x in n['levels']), 2 * 5)
    def test_short_bursts_are_seen_except_one(self):
        """Fear: a finger at rest gives 0.43 us bursts, shorter than the 2 us delay. The current keeps circulating, so the lower monitors still trip."""
        z = load('normal.json')['pulses']; self.assertEqual({(x['lead_uH'], x['r_mohm']) for x in z if x['trips_by'] is None}, {(2., 2.)})


class Branches(unittest.TestCase):
    def setUp(self): self.b = load('branch.json')
    def test_wrong_parts_are_refused(self):
        p = self.b['parts']
        self.assertTrue(all(p['Eaton JJN (class T)'].values())); self.assertFalse(any(p['Littelfuse MIDI 498 (old sheet)'].values())); self.assertFalse(p['Bel 0ACH']['0.02']); self.assertFalse(any(p['Sensata GV21'].values())); self.assertFalse(p['Sensata GV24']['0.01'])
        self.assertFalse(B.suits(B.FUSES['Eaton JJN (class T)'], B.FULL / .001))
    def test_fuse_and_switch_leave_normal_peaks_alone(self):
        for n, x in self.b['branches'].items():
            with self.subTest(n): self.assertGreater(x['trip_over_peak'], 1.5); self.assertGreater(x['fuse_100ms_current_over_peak'], 3); self.assertLess(x['burst_i2t'], .25 * x['melt_i2t_at_200ms']); self.assertGreater(x['fuse_melts_at_peak_after_s'], 300)
        self.assertLess(B.melt(15, B.draw('heavy', B.EMPTY)), .2)                 # planted: the finger fuse in a heavy branch blows within one burst
    def test_the_switch_chip_keeps_its_own_sense_pins(self):
        """Found by a reviewer: 1 mohm in the finger branch put 0.6 V across pins rated 0.3 V."""
        for x in sum(self.b['switch'].values(), []): self.assertLess(x['sense_pin_V'], .8 * B.SENSE_PIN_V)
        self.assertGreater(self.b['old_finger_sense']['sense_pin_V'], B.SENSE_PIN_V)
    def test_melt_curve(self): self.assertAlmostEqual(B.melt(60, 400), .01, delta=1e-4); self.assertAlmostEqual(B.melt(60, 800), .0025, delta=1e-5); self.assertAlmostEqual(B.melt(60, 250), .1, delta=1e-3)
    def test_heavy_branch_draw_by_hand(self):
        torque = .083 * 56.9 / (1 + (56.9 / 258)**2); self.assertAlmostEqual(B.draw('heavy', B.EMPTY), 2 * (torque * 14 * 12 + 1.5 * .024 * 1.3 * 56.9**2) / .95 / 24.795, delta=.01)
    def test_switch_peak(self):
        for x in [*sum(self.b['switch'].values(), []), self.b['bare_switch']]: self.assertLess(abs(x['sim_peak_A'] / x['hand_peak_A'] - 1), .03); self.assertLess(x['sim_peak_A'], self.b['transistor_limit_A']['four'] / 2)
        x = B.switch(180., .005, 5e-7); self.assertAlmostEqual(x['sim_peak_A'], self.b['switch']['heavy'][1]['sim_peak_A'], delta=3)
        self.assertGreater(B.switch(180., .005, 5e-7, late=20e-6)['sim_peak_A'], self.b['transistor_limit_A']['four'] / 2)      # planted: a slow switch breaks the limit above


class Report(unittest.TestCase):
    def test_numbers_in_the_report(self):
        t = ' '.join(DOC.read_text().split()); w = load('summary.json')['worst']; b = load('branch.json')
        a = w['c1 | c1_best | none | 20.0 | lead']; g = w['c1 | c1_best | rc diode | 20.0 | lead']; x = w['x1 | x1_sold | none | 0.5 | lead']; y = w['x1 | x1_best | none | 0.5 | lead']
        for s in (f"{a['fails_limit']} of 36", f"{a['pin_max']:.1f} V", f"−{-a['pin_min']:.1f} V", f"{-g['pin_min']:.2f} V", f"{a['fet_A']:.0f} A", f"{x['untripped']} of 36", f"{x['rail_V']:.0f} V", f"{y['fet_A']:.0f} A", f"{w['reve_low | c1_best | none | 5.0 | lead']['fails_limit']} of 36",
                  f"{b['branches']['heavy']['peak_A_all_joints']:.0f} A", f"{b['branches']['arm']['peak_A_all_joints']:.0f} A", f"{b['branches']['finger']['peak_A_all_joints']:.1f} A", f"{b['switch']['heavy'][0]['sim_peak_A']:.0f} A", f"{b['fault_A']['0.005'] / 1000:.1f} kA"):
            with self.subTest(s): self.assertIn(s, t)
        d = DOC.read_text(); n = lambda p, r: w[f'c1 | c1_best | {p} | {r}.0 | lead']; q = load('summary.json')['draws']; small, both = 'rc diode', 'rc diode + phase power diode'
        for r in (15, 20): v = [n(p, r)['fails_limit'] for p in ('none', small, both)]; self.assertIn('| ' + ' | '.join([f'{r} mΩ', *map(str, v)]) + ' |', d.replace('**', ''))
        self.assertIn(f"| 10 mΩ | {n('none', 10)['fails_limit']} | {n(small, 10)['fails_limit']} ({n(small, 10)['fails_margin']} lack margin) | {n(both, 10)['fails_limit']} |", d)
        for r, p, name in ((2, 'none', 'bare'), (10, small, 'small network'), (20, small, 'small network'), (10, both, 'small network and power diode'), (20, both, 'small network and power diode')):
            v = q[f'{r}.0 | {p}']; self.assertRegex(d.replace('**', ''), rf"\| {r} mΩ, {name} \| {v['fails_limit']}( of 180)? \| {v['fails_margin']} \| −{-v['sh_min']:.1f} V")
        for k, name in (('x1_sold', '700 mV, 500 mV, 4 µs'), ('x1_pack', '200 mV, 500 mV, 4 µs'), ('x1_best', '200 mV, 250 mV, 2 µs')): v = w[f'x1 | {k} | none | 0.5 | lead']; line = next(l for l in d.splitlines() if name in l); self.assertIn(f"{v['rail_V']:.0f} V", line); self.assertRegex(line.replace('**', ''), rf"\| {v['untripped']}( of 36)? \| {v['fails_limit']}\b")
        for k, r in (('arm', '117 to 150 A'), ('finger', '117 to 150 A')): self.assertEqual(f"{b['branches'][k]['switch_trips_A'][0]:.0f} to {b['branches'][k]['switch_trips_A'][1]:.0f} A", r); self.assertIn(r, t)
        self.assertRegex(DOC.read_text(), r'## What this does not show\n'); self.assertNotRegex(t, r'survives every short without')


if __name__ == '__main__': unittest.main()
