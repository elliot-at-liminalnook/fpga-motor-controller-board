"""Quiet current reading: hand calculations, the firmware change, and planted faults.
    bin/light python3 -B -m unittest tests.test_quietfw      (from independent/commercial, about 25 s; needs studies/quietfw/build.sh for the live half)
SPDX-License-Identifier: MIT"""
import json, math, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT.parents[1])]
from independent.commercial.studies.quietfw import budget as N, patch_fw as P

HERE = N.HERE; W = json.loads((HERE / 'wander.json').read_text())['rows']; B = json.loads((HERE / 'budget.json').read_text()); RES = json.loads((HERE / 'results.json').read_text())
live = all((ROOT / 'build/quietfw' / f).exists() for f in ('front_c1.so', 'front_reve.so', 'moteus_c1.so'))


class Hand(unittest.TestCase):
    def test_code_sizes(self):
        for b, g, ma in (('c1', 20, 20.142), ('c1', 40, 10.071), ('n1', 20, 80.566), ('reve', 50, 4.883)): self.assertAlmostEqual(N.parts(b, g)['ma_per_code'], ma, delta=.001)
    def test_converter_noise(self): self.assertAlmostEqual(N.ADC, 1448.15 / 2317.4, delta=.001)        # 67.3 dB below a full-scale sine
    def test_amplifier_noise(self):
        # 40 nV/rtHz x 20 x sqrt(1.571 x 500 kHz) = 0.709 mV = 0.88 code of 0.806 mV, if bandwidth is 10 MHz / gain
        self.assertAlmostEqual(N.parts('c1', 20, rule='unity')['amp'], 40e-9 * 20 * 886.2 / 805.66e-6, delta=.002)
        # 1% in 600 ns is 4.605 time constants: 130.3 ns, 1.2216 MHz, and 1.375 codes. Same page of the same data sheet, 2.4 times the bandwidth
        self.assertAlmostEqual(N.parts('c1', 20)['amp'], 40e-9 * 20 * math.sqrt(math.pi / 2 * 1.2216e6) / 805.66e-6, delta=.002)
        self.assertAlmostEqual(N.bandwidth('c1', 20) / N.bandwidth('c1', 20, 'unity'), 2.443, delta=.002)
    def test_low_row_is_a_range(self):
        # Review: 22-30 mA at gain 20, 14-21 at gain 40, 6.0-6.6 after 16 readings
        for g, rule, ma in ((20, 'unity', 21.7), (20, 'settling', 30.4), (40, 'unity', 14.0), (40, 'settling', 20.6)): self.assertAlmostEqual(N.averaged(N.model('c1', g, 'low', rule=rule), 1, 1e-6) * N.parts('c1', g)['ma_per_code'], ma, delta=.1)
        for rule, ma in (('unity', 6.0), ('settling', 6.6)): self.assertAlmostEqual(N.averaged(N.model('c1', 40, 'low', rule=rule), 16, N.CONV()) * 10.071, ma, delta=.1)
    def test_noise_before_the_amplifier_is_equal_volts_on_every_board(self):
        # Review: Revision E used to be exempt. 1 code on a c1 at gain 20 is 40.3 uV at the resistor; at gain 50 and 1.2207 mV per code that is 1.65 codes.
        e = lambda b, g: N.model(b, g, 'middle', 'cycle', 'before')['cyc'] / N.excess('middle'); self.assertAlmostEqual(e('c1', 20), 1, places=9); self.assertAlmostEqual(e('c1', 40), 2, places=9); self.assertAlmostEqual(e('reve', 50), 1.65, places=9); self.assertAlmostEqual(e('c1 20 mOhm', 40), 2, places=9)
    def test_method_underpredicts_the_makers_boards(self):
        # a negative result, kept: parts alone give 60-75% of the quiet channels and under a third of the bad one
        # n1 and r4.11 carry a DRV8353, which settles in 1,000 ns at gain 20, not the c1's DRV8323 (600 ns)
        for b in ('n1', 'r4.11'): self.assertAlmostEqual(B['check'][f'{b}, settling']['40'], 1.24, delta=.01); self.assertAlmostEqual(B['check'][f'{b}, unity']['40'], 1.08, delta=.01)
        self.assertLess(1.24, .77 * 1.64); self.assertLess(1.24, .3 * 4.2)
    def test_levels_match_the_makers_totals(self):
        for lv, total in (('middle', 2.06), ('high', 4.5)):
            for kind in ('cycle', 'conversion'): self.assertAlmostEqual(N.averaged(N.model('n1', 20, lv, kind), 1, 1e-6), total, delta=.005)
    def test_averaging_law(self):
        m = dict(adc=2., amp=0, tau=1e-9, cyc=0); self.assertAlmostEqual(N.averaged(m, 16, 1e-6), .5, places=9)
        m = dict(adc=0, amp=0, tau=1e-9, cyc=2.); self.assertAlmostEqual(N.averaged(m, 16, 1e-6), 2., places=9)
        m = dict(adc=0, amp=2., tau=1., cyc=0); self.assertAlmostEqual(N.averaged(m, 16, 1e-6), 2., delta=1e-3)      # readings closer than the amplifier's memory are repeats
    def test_locked_shaft_against_hand(self):
        # White noise through a first-order loop, plus the slow part, which passes whole. Within 25%, always on the low side:
        # the hand loop has no delay, while the real loops do and peak a little. Below 1.5 mA the encoder's own steps show, so skip.
        from independent.commercial.studies.quietfw import study as S
        seen = 0
        for r in W:
            if r['noise'] == 'none': continue
            b, g, n, _, _ = S.OPTIONS[r['option']]; m = N.model(b, g, *r['noise'].split()); white = N.averaged(m, n, N.RCONV if b == 'reve' else N.CONV(), 25 if b == 'reve' else None) * m['ma_per_code']
            h = math.hypot(N.true_current(white, r['bandwidth_hz'], 2e4 if b == 'reve' else 3e4), N.slow_current(m, r['bandwidth_hz']))
            if h < 1.5: continue
            seen += 1; self.assertLess(abs(r['rms'] / h - 1), .25, (r, h))
        self.assertGreaterEqual(seen, 18)
    def test_duty_and_time_cost(self):
        r = {x['n']: x for x in B['oversample']}; self.assertAlmostEqual(r[16]['us'], 16 * 15 / 42.5, delta=1e-9)
        self.assertAlmostEqual(r[16]['usable voltage at 30000'], 1 - 4 * 6.247e-6 * 3e4, delta=.001); self.assertLess(r[32]['usable voltage at 30000'], 0)
    def test_first_run_is_paired_and_unretouched(self):
        units = {}
        for r in RES['rows']:
            self.assertEqual(r['ok'], sum(r['per'])); self.assertTrue(all(u >= 100 for u in r['units'])); units.setdefault(r['cell'].rsplit('/', 1)[0], set()).add(tuple(r['units']))
        self.assertTrue(all(len(v) == 1 for v in units.values()))


class Equal(unittest.TestCase):
    """equal.json: the comparison both reports quote."""
    def test_same_search_for_every_drive(self):
        # Review: the first run tried six settings for a quiet c1, four for Revision E and one for the c1 as sold
        from independent.commercial.studies.quietfw import equal as E
        groups = {}
        for k, c in E.CELLS.items():
            if 'fixed' not in c: groups.setdefault(k.rsplit('/', 1)[0], []).append((c['task'], c['joint'], c['noise'], c['units'], c['objects'], c['dev']))
        self.assertTrue(all(all(z == v[0] for z in v) for v in groups.values())); self.assertTrue(all(c['units'][0] >= 400 for c in E.CELLS.values()))
        self.assertTrue(any(g['kp'] for g in E.LAWS))
    def test_rows_complete(self):
        from independent.commercial.studies.quietfw import equal as E
        r = E.rows(); self.assertEqual({(z['cell'], z['object_n_per_m']) for z in r}, {(k, h or 2500.) for k, c in E.CELLS.items() for h in c['objects']})
        self.assertTrue(all(z['ok'] == sum(z['per']) and z['n'] == len(z['per']) == len(z['units']) for z in r))
    def test_tables_in_both_reports_match(self):
        from independent.commercial.studies.quietfw import equal as E
        for d in E.DOCS: t = d.read_text(); self.assertEqual(t, E.fill(t), d.name)
    def test_first_run_counts_kept(self):
        """The withdrawn counts stay on file so the correction can be followed."""
        ok = {r['cell']: r['ok'] for r in RES['rows']}; o = ('moteus c1 as in TASKS.md', 'c1, quiet settings only', 'c1, quiet settings + 16 averaged', 'Revision E')
        self.assertEqual([ok[f'force/cable/high cycle/{d}'] for d in o], [0, 0, 0, 4]); self.assertEqual([ok[f'force/cable/middle cycle/{d}'] for d in o], [0, 2, 11, 9])


class Patch(unittest.TestCase):
    def test_applies_once_and_vendor_is_untouched(self):
        a = (P.SRC / 'fw/bldc_servo.cc').read_text(); b = P.edit(a, P.SERVO); self.assertNotEqual(a, b); self.assertNotIn('adc_cur_oversample', a)
        r = subprocess.run(['git', '-C', str(P.SRC), 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True); self.assertEqual(r.stdout, '')
    def test_planted_drift_is_refused(self):
        with self.assertRaises(SystemExit): P.edit('text the maker has since changed', P.STRUCTS)
        with self.assertRaises(SystemExit): P.edit(P.STRUCTS[0][0] * 2, P.STRUCTS[:1])


    def test_converter_settings_written_only_while_enabled_and_stopped(self):
        """RM0440 21.4.10. Review: the patch used to write them before EnableAdc, while the converter was still powered down."""
        b = P.edit((P.SRC / 'fw/bldc_servo.cc').read_text(), P.SERVO); at = lambda t, k=0: b.index(t, k)
        first = at('->CFGR2 = '); self.assertGreater(first, b.rindex('EnableAdc(ms_timer_')); stop = at('ADC_CR_ADSTP'); again = at('adc->CR |= ADC_CR_ADSTART'); self.assertTrue(stop < first < again)
        self.assertNotIn('->CFGR2 = ', b[again:]); check = at('adc->CFGR2 != want'); self.assertTrue(first < check < again); self.assertIn('if (adc_setup_bad_ ||', b)


@unittest.skipUnless(live, 'run studies/quietfw/build.sh')
class Live(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from independent.commercial.studies.quietfw import study; cls.S = study
    def test_same_mean_current_with_and_without_oversampling(self):
        # Ampere scale and zero both change with the count; a wrong shift would show as a factor of 2 or 16.
        one, many = (self.S.wander(o, ('middle', 'conversion'), 200, secs=.15) for o in ('c1, quiet settings only', 'c1, quiet settings + 16 averaged'))
        self.assertLess(abs(one['mean'] - 100), 8); self.assertLess(abs(many['mean'] - 100), 5)
    def test_32_uses_the_shift(self):
        S = self.S; S.OPTIONS['tmp'] = ('c1', 40, 32, (200,), False)
        try:
            f = S.fragment; S.fragment = lambda *a, **k: S.bm.merge(f(*a, **k), {'options': {'q_max_duty': .6}}); r = None
            try: r = S.wander('tmp', ('low', 'cycle'), 200, secs=.1)
            except RuntimeError: pass
            finally: S.fragment = f
            # at 30 kHz the 11.9 us window leaves less than half the period: the drive cannot make a voltage, and must not pretend to
            self.assertTrue(r is None or abs(r['mean'] - 100) > 20, r)
        finally: del S.OPTIONS['tmp']
    def test_averaging_helps_fast_noise_only(self):
        w = lambda o, k: self.S.wander(o, ('high', k), 1100, secs=.15)['rms']; q = 'c1, quiet settings + 16 averaged'
        self.assertLess(w(q, 'conversion'), .6 * w(q, 'cycle'))
    def test_slow_tone_passes_straight_through(self):
        # 20 mA RMS at 40 Hz on each lead, a third of a turn apart, is a steady vector: 20 mA RMS of real current per axis. Averaging firmware must not hide it.
        q = 'c1, quiet settings + 16 averaged'; a, b = (self.S.wander(q, ('low', 'cycle'), 1100, secs=.3, tone_ma=t)['below100'] for t in (0., 20.)); self.assertAlmostEqual(math.sqrt(b**2 - a**2), 20, delta=2)
    def test_stronger_force_loop_rescues_high_noise(self):
        """Known answer from the review: at high noise the published settings fail and the stronger loop passes, on the same c1, noise and unit."""
        from independent.commercial.studies.quietfw import equal as E
        weak, strong = ([E.run(E.G40, E.HIGH, 'force', 'cable', 'confirmation', i, g, w)['ok'] for i in (100, 101, 102, 103)] for g, w in ((dict(dgain=.25, fv=200., igain=.12, kp=0), 1100), (dict(dgain=2, fv=1000., igain=1, kp=6), 1100)))
        self.assertEqual(weak, [0] * 4); self.assertGreaterEqual(sum(strong), 3)
    def test_equal_unit_repeats(self):
        from independent.commercial.studies.quietfw import equal as E
        for name in ('cable/middle repeats/' + E.R20, 'cable/middle repeats/' + E.REVE):
            z = next(q for q in E.rows() if q['cell'] == name); c = E.CELLS[name]; a = E.run(c['drive'], c['noise'], c['task'], c['joint'], 'confirmation', z['units'][0], z['law'], z['bandwidth_hz'], **c['kw']); self.assertEqual(a['ok'], z['per'][0]); self.assertAlmostEqual(a['err'], z['err'][0], delta=2e-3)
    def test_recorded_units_repeat(self):
        S = self.S
        for cell in ('force/cable/middle cycle/c1, quiet settings + 16 averaged', 'force/cable/middle cycle/Revision E'):
            r = next(x for x in RES['rows'] if x['cell'] == cell); c = S.CELLS[cell]; again = S.run(c['opt'], c['noise'], 'force', 'cable', 'confirmation', r['units'][0], r['gains'], r['bandwidth_hz'])
            self.assertEqual(int(again['ok']), r['per'][0]); self.assertAlmostEqual(again['err'], r['err'][0], delta=1e-3)
    def test_planted_wrong_scale_is_seen(self):
        S = self.S; f = S.fragment; q = 'c1, quiet settings + 16 averaged'
        S.fragment = lambda *a, **k: S.bm.merge(f(*a, **k), {'options': {'q_n': 8.}})          # the board sums 8 while the firmware expects 16
        try:
            with self.assertRaises((RuntimeError, AssertionError)): r = S.wander(q, None, 200, secs=.1); self.assertLess(abs(r['mean'] - 100), 8)
        finally: S.fragment = f


if __name__ == '__main__': unittest.main()
