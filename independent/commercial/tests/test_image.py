"""Checks of studies/image: one moteus image with every addition. SPDX-License-Identifier: Apache-2.0

    bin/light python3 -B -m unittest tests.test_image -v

The stored results are checked against hand calculations written beside them. The two live tests need build/image
(studies/image/README.md) and are skipped without it.
"""
import json, os, pathlib, re, subprocess, sys, unittest
B = pathlib.Path(__file__).resolve().parents[1]; S = B / 'studies/image'; R = S / 'results'; W = B / 'build/image'
sys.path.insert(0, str(S))
import patchset
load = lambda n: json.loads((R / f'{n}.json').read_text())
KT = 8.3 / 304                      # Nm per peak phase ampere of the simulated motor, 7 pole pairs
DEFAULT_STEP = {'moteus-c1': 170e6 / 30000, 'moteus-n1': 170e6 / 20000, 'moteus-x1': 170e6 / 15000}


def rows(name, **k): return [r for r in load(name)['rows'] if all(r.get(a) == b for a, b in k.items())]


class Patches(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.marked = patchset.master()

    def test_nothing_chosen_is_the_vendor(self):
        self.assertEqual(patchset.tree((), self.marked), patchset.read(patchset.VENDOR))

    def test_series_applies_in_order_and_gives_the_full_tree(self):
        import shutil, tempfile
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(patchset.VENDOR, d + '/fw', symlinks=True)
            for p in sorted((S / 'patches').glob('*.patch')):
                r = subprocess.run(['patch', '-p1', '--fuzz=0', '-i', str(p)], cwd=d, text=True, capture_output=True); self.assertEqual(r.returncode, 0, r.stdout)
            got = patchset.read(pathlib.Path(d, 'fw'))
        self.assertEqual(got, patchset.tree(patchset.FULL, self.marked))
        self.assertEqual(patchset.FULL[-1], 'SUPERVISOR')           # so that the finger board can use all but the last
        for n, t in got.items(): self.assertNotIn('MOTEUS_EXT_', t, n)

    def test_series_is_current(self):
        for name, text in patchset.series(self.marked): self.assertEqual((S / 'patches' / name).read_text(), text, name)

    def test_licence(self):
        for p in (S / 'patches').glob('*.patch'): self.assertIn('Apache-2.0', p.read_text().split('\n---\n')[0], p.name)
        for n, t in patchset.tree(patchset.FULL, self.marked).items():
            if n.startswith('ext_'): self.assertIn('Licensed under the Apache License, Version 2.0', t, n); self.assertIn('not part of the vendor firmware', t, n)

    def test_a_marker_left_open_is_refused(self):
        with self.assertRaises(AssertionError): patchset.resolve('#if MOTEUS_EXT_COUNTER\nx\n', ('COUNTER',))


class Size(unittest.TestCase):
    def test_simple_merge_cannot_fit(self):
        """Bytes of the 32 kB fast memory: stock, plus what the earlier studies measured for each part, plus the counter."""
        six = json.loads((B / 'firmware/results/size.json').read_text())['variants']; dog = json.loads((B / 'studies/watchdog/results/clean.json').read_text())
        s = load('size'); counter = s['counter']['fast_memory'] - s['stock']['fast_memory']
        need = six['all']['ccm'] + dog['watchdog']['ccm'] - dog['stock']['ccm'] + counter
        self.assertGreater(need, 32768); over = load('first_merge')['overflow_bytes']
        self.assertAlmostEqual(32768 + over, need, delta=150)       # the linker's figure; the longer record passes more values

    def test_it_fits(self):
        s = load('size')['full']; self.assertEqual(len(s['additions']), 8)
        self.assertLessEqual(s['fast_memory'], 32768); self.assertEqual(s['fast_memory_left'], 32768 - s['fast_memory']); self.assertGreater(s['bank1_left'], 0)
        self.assertEqual(s['control_interrupt_reaches_bank2'], [])

    def test_nothing_chosen_builds_the_same_size(self):
        s = load('size'); self.assertEqual({k: s['none'][k] for k in ('program', 'fast_memory', 'static_ram')}, {k: s['stock'][k] for k in ('program', 'fast_memory', 'static_ram')})

    def test_record_memory(self):
        t = patchset.tree(patchset.FULL, patchset.master())['ext_recorder.h']; n = lambda k: float(re.search(k + r' = ([\d.]+)', t)[1])
        self.assertEqual(n('kSamples') / n('kRateHz'), .7); self.assertEqual(n('kSamples') * 20, 14000)
        self.assertLessEqual(14000, 16384); self.assertGreater(2 * 700 * 16, 16384)     # one record of 700 fits; two do not, even without the voltages


class Results(unittest.TestCase):
    def test_no_run_failed(self):
        for p in R.glob('*.json'):
            d = json.loads(p.read_text())
            if 'rows' in d: self.assertFalse([r for r in d['rows'] if r['kind'] == 'error'], p.name)

    def test_results_are_of_this_image(self):
        want = load('size')
        for p in R.glob('*.json'):
            for i, h in json.loads(p.read_text()).get('images', {}).items(): self.assertEqual(h, want[i]['sha256'], (p.name, i))

    def test_step_time(self):
        for r in rows('timing', image='full'):
            if r['kind'] == 'timing':
                self.assertAlmostEqual(r['period_cycles'], DEFAULT_STEP[r['board']], delta=2); self.assertTrue(r['mode_ok'], r['mode_name']); self.assertLess(r['isr_cycles']['max'], r['period_cycles'])

    def test_replies(self):
        for b in ('moteus-n1', 'moteus-x1'):
            for w in ('counter', 'lease and clock'):
                r, = rows('asked', image='full', board=b, what=w); self.assertEqual((r['queries'], r['late'], r['resets'], r['mode'], r['fault']), (500, 0, 0, 10, 0))
        for r in rows('asked', image='full', what='counter'): self.assertEqual(r['reply_bytes'], 24)       # 3 + 8 and 2 + 3 bytes asked for before, 7 for the count: 23, so 24

    def test_finger_board_at_30_khz_is_overloaded(self):
        """Kept failure: all additions on, c1 at its default 30 kHz. One notch slower and nothing is late."""
        r, = rows('asked', image='full', board='moteus-c1', period_cycles=5666, on='torque,reflex,recorder,supervisor,deadtime,sync', what='counter'); self.assertGreater(r['late'], 400)
        self.assertEqual(len(rows('asked', kind='queue full')), 1)
        # Hand calculation: the share of time left to the main loop, times 170,000 cycles in a millisecond. A query every
        # millisecond needs about 31,000: the image with everything switched off has just that, and is late now and then.
        six = 'torque,reflex,recorder,supervisor,deadtime,sync'; five = 'torque,reflex,recorder,deadtime,sync'
        def left(image, on): return 170000 * [r for r in rows('timing', image=image, board='moteus-c1', on=on) if r.get('mode_name', '').startswith('jerk')][0]['background_fraction']
        self.assertLess(left('full', six), 28000); self.assertAlmostEqual(left('full', ''), 31600, delta=1000); self.assertGreater(left('nocheck', five), 38000)
        r, = rows('asked', image='full', board='moteus-c1', on='', what='counter'); self.assertTrue(0 < r['late'] < 100)
        for r in rows('asked', board='moteus-c1'):
            if r.get('image') == 'nocheck' or r.get('period_cycles') in (6800, 8500): self.assertEqual((r['queries'], r['late'], r['fault'], r['mode']), (500, 0, 0, 10))
        # Switching the check off by its settings does not help: it goes on calculating.
        r, = rows('asked', image='full', on=five); self.assertGreater(r['late'], 400)

    def test_whole_list_does_not_stop_a_good_motor(self):
        """Found by a reviewer: listing the settings to the end stopped a holding motor on every board, because our limit for a
        silent main loop was 5 ms. Our own test had read 3 kB of 78 kB. `fivems` is the same image with that first limit.
        Hand calculation: moteus formats settings 2,048 bytes at a time (fw/moteus.cc, micro_output_buffer). The time to do it goes as
        one over the main loop's share of the processor, so c1 at 30 kHz (23% left, timing.json) needs 41 / 23 times what n1 needs."""
        bad = rows('listing', image='fivems'); self.assertEqual(len(bad), 5)
        for r in bad: self.assertEqual((r['mode'], r['fault']), (1, 64), (r['board'], r['pwm_arg'])); self.assertGreater(r['longest_main_gap_ms'], 5); self.assertGreater(r['bytes'], 70000)
        over = [r for r in rows('listing', image='full') if r['hard'] and r['pwm_arg'] == 30000]; self.assertEqual([r['unfinished'] for r in over], [1])     # c1 at 30 kHz in its most demanding mode: too busy to finish the list at all
        good = [r for r in rows('listing') if r['image'] != 'fivems' and r not in over]; self.assertEqual(len(good), 22)
        for r in good: self.assertEqual((r['mode'], r['fault'], r['resets'], r['unfinished'], r['outputs_low_during']), (10, 0, 0, 0, None), r)
        gap = [r['longest_main_gap_ms'] for r in good if r['longest_main_gap_ms']]; limit = float(re.search(r'kMainFaultS = ([\d.]+)f', patchset.tree(patchset.FULL, patchset.master())['ext_watchdog.h'])[1]) * 1e3
        self.assertEqual(limit, 30); usable = [r['longest_main_gap_ms'] for r in good if r['longest_main_gap_ms'] and not (r['image'] == 'full' and r['pwm_arg'] == 30000)]
        self.assertLess(max(usable), limit / 1.8); self.assertLess(max(gap), limit)
        share = {b: [t for t in rows('timing', image='full', board=b, on='torque,reflex,recorder,supervisor,deadtime,sync') if t.get('mode_name') == 'position hold'][0]['background_fraction'] for b in ('moteus-c1', 'moteus-n1')}
        g = {b: next(r['longest_main_gap_ms'] for r in rows('listing', image='full', board=b, pwm_arg=p, lines='conf enumerate', command_us=1000, hard=False)) for b, p in (('moteus-c1', 30000), ('moteus-n1', 0))}
        self.assertAlmostEqual(g['moteus-c1'] / g['moteus-n1'] / (share['moteus-n1'] / share['moteus-c1']), 1, delta=.3)

    def test_overload_depends_on_the_way_of_driving(self):
        """The full image on c1 at 30 kHz fails in field weakening with jerk limits, and keeps up when it holds or follows torque."""
        got = {(r['image'], r['pwm_arg'], r['how']): r for r in rows('modes')}; self.assertEqual(len(got), 20)
        for how in ('hold', 'torque'): self.assertEqual((got['full', 30000, how]['late'], got['full', 30000, how]['fault']), (0, 0))
        self.assertGreater(got['full', 30000, 'field weakening']['late'], 800)
        for (i, p, how), r in got.items():
            if (i, p) != ('full', 30000): self.assertEqual(r['late'], 0, (i, p, how))

    def test_message_rate(self):
        """Hand calculation for torque commands: a message costs m cycles of main loop. The share left at hold, times the time between
        messages, must exceed that. The full image at 30 kHz has .231 x 42,500 = 9,800 cycles in 0.25 ms and needs more."""
        got = {(r['image'], r['board'][-2:], r['pwm_arg'], r['every_us'], r['what']): r for r in rows('rate')}; self.assertEqual(len(got), 36)
        full = got['full', 'c1', 30000, 250, 'reply']; self.assertGreater(full['late'], 1500); self.assertGreater(full['most_waiting'], 3)
        self.assertLess(got['stock', 'c1', 20000, 250, 'reply']['late'], .03 * 2000); self.assertEqual(got['stock', 'c1', 30000, 500, 'reply']['late'], 0)
        for how in ('stock', 'full'): self.assertGreater(got[how, 'c1', 25000 if how == 'full' else 30000, 250, 'reply']['late'], 100)        # so a 0.25 ms loop cannot be taken for granted

    def test_every_addition_does_its_job(self):
        """Timed commands, friction and dead-time correction, in the merged image with everything on."""
        for r in rows('function', kind='sync', case='equal clocks'):
            step = [k for k in rows('listing', image='full', board=r['board']) if r['pwm_arg'] == k['pwm_arg']][0]['period_cycles'] / 170
            self.assertEqual(r["not_seen"], 0); self.assertLess(max(-r["a_minus_b_us"]["min"], r["a_minus_b_us"]["max"]), step + 14)      # each acts at the next control step after its time, and writes its output 3,000 to 5,400 cycles into it: 14 us of spread
        for b in ('moteus-c1', 'moteus-n1', 'moteus-x1'):
            f = {r['compensation']: r['rms_rev'] for r in rows('function', kind='friction', board=b)}; self.assertLess(f['exact'], .45 * f['none'], b)
            d = {(r['compensated_ns'], r['band_A']): r['ripple_rms_Nm'] for r in rows('function', kind='deadtime', board=b) if r['dead_ns'] > 1}; self.assertLess(d[400, .1], .4 * d[0, .1], b)

    def test_longest_step_with_a_command_waiting(self):
        """A timed command waiting and a record being made at once, in the most demanding mode: the step still ends in time."""
        for r in rows('busy'): self.assertLess(r['isr_cycles_max'], r['period_cycles'], r['board']); self.assertTrue(r['late'] == 0 or r['pwm_arg'] == 30000, r)

    def test_images_are_of_these_patches(self):
        """The hash of the source tree was taken as the compiler was started. It must be that of today's patches."""
        import build
        for name in build.IMAGES: self.assertEqual(load('size')[name]['source_sha256'], build.source_hash(build.source(name)), name)
        t = build.source('full'); t['moteus.cc'] += ' '; self.assertNotEqual(build.source_hash(t), load('size')['full']['source_sha256'])

    def test_both_ways_out_work(self):
        r = rows('finger'); self.assertEqual({(x['image'], x['pwm_arg']) for x in r}, {('full', 25000), ('nocheck', 30000)})
        for x in r:
            if x['kind'] == 'save': self.assertEqual((x['mode'], x['fault'], x['kp']), (10, 0, '6.5'))
            if x['kind'] == 'stuck': self.assertTrue(200 - 2 * 40 < x['off_us'] < 242)
            if x['kind'] == 'clock': self.assertLess(x['off_us'], 1090)
            if x['kind'] == 'reflex' and x['case'] == 'force': self.assertEqual((x['trips'], x['stayed_off_despite_host']), (60, 60)); self.assertLess(x['duty_write_us']['max'], 2 * x['period_us'])
            if x['kind'] == 'record': self.assertEqual((x['samples'], x['frames']), (700, 234))

    def test_freeze(self):
        """All off within 200 us, less or more one control step, of a stop which the timer sees."""
        for r in rows('freeze', image='full', kind='stuck'):
            step = DEFAULT_STEP[r['board']] / 170
            if r['case'] in ('main loop, interrupts off', 'control interrupt', 'timer interrupt', 'core lockup', 'control interrupt disabled'):
                self.assertGreater(r['off_us'], 200 - 2 * step); self.assertLess(r['off_us'], 200 + step + 2)
            if r['case'] == 'main loop': self.assertTrue(30000 < r['off_us'] < 45000, r['off_us'])
            if r['case'] in ('hard fault', 'assertion'): self.assertLess(r['off_us'], step + 5)       # at once, or after a control step already begun
            self.assertIsNone(r['on_again_us'])
        for r in rows('freeze', image='full', kind='clock'): self.assertLess(r['off_us'], 1085 + 5)         # 8 x 4 / 29.5 kHz
        r, = rows('freeze', image='stock', case='control interrupt disabled'); self.assertIsNone(r['off_us']); self.assertTrue(r['still_answers'])

    def test_counter(self):
        for r in rows('counter', image='counter'):
            per_ms = 170000 / r['period_cycles']; h = r['steps_between_healthy_replies']
            self.assertAlmostEqual(h['p50'], per_ms, delta=1.01); self.assertGreater(h['min'], 0); self.assertEqual((r['wrong'], r['still'], r['resets']), (0, 20, 0))
            # The next reply may still show steps from before the stop, the one after cannot: 1 to 2 ms, 50 us of jitter, and the reply.
            self.assertGreater(r['noticed_after_us']['min'], 900); self.assertLess(r['noticed_after_us']['max'], 2000 + 50 + 300)

    def test_record(self):
        volts = 3 * 2 * 3.14159265 * KT / 1.5                     # 2/3 of torque per ampere is volts per rad/s, peak phase
        for r in rows('record', case='fault'):
            self.assertEqual((r['samples'], r['before'], r['consecutive'], r['missed'], r['wrong_clear_refused'], r['cleared'], r['status_during']), (700, 300, True, 1, True, True, 0))
            self.assertEqual(r['frames'], -(-700 // 3)); self.assertLess(r['worst_position_error_rev'], .002); self.assertLess(r['worst_speed_error_rev_s'], .2); self.assertLess(r['worst_current_error_A'], .5)
            self.assertAlmostEqual(r['q_V_at_3_rev_s'], volts, delta=.03)
        for r in rows('record', case='asked while holding'): self.assertEqual((r['cause'], r['samples'], r['mode'], r['fault']), (199, 700, 10, 0))
        still = {r['on']: r['moved_while_reading_rev'] for r in rows('record', case='asked while holding', board='moteus-c1')}
        # Reading does not move the motor. The friction correction does, a little: it is the one addition with which it moves.
        self.assertLess(still['reflex,recorder,supervisor,deadtime,sync'], 1e-4); self.assertGreater(still['torque'], 1e-3)

    def test_trip_register(self):
        """DRV8323 and DRV8353 register 5: the level in bits 0-3, 4 us in bits 4-5, latched shutdown in 6-7 (fw/drv8323.cc:400-406)."""
        table = {'moteus-c1': ([60, 130, 200, 260, 310, 450, 530, 600, 680, 750, 940], 1), 'moteus-n1': ([60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700], 2)}; table['moteus-x1'] = table['moteus-n1']
        seen = rows('trip'); self.assertEqual(len(seen), 24)
        for r in seen:
            levels, filt = table[r['board']]; self.assertEqual(r['register_5'], filt << 4 | levels.index(int(r['vds_lvl_mv'])), r)
            low = 260 if r['board'] == 'moteus-c1' else 200
            if r['case'] in ('set to the lower level', 'saved, restarted'): self.assertEqual(r['vds_lvl_mv'], low)
        for p in (S / 'settings').glob('*.cfg'): self.assertIn(p.read_text().split()[-1], '260' if p.stem == 'c1' else '200')

    def test_saving(self):
        for r in rows('save', image='full', kind='save'): self.assertEqual((r['resets'], r['fault'], r['kp'], r['timeout'], r['program_unchanged'], r['writes_with_data_cache_on'], r['stalls']), ([], 0, '6.5', '0.65', True, 0, 0), r['board'])
        for r in rows('save', kind='keep'): self.assertEqual(r['before'], r['after']); self.assertEqual((r['mode'], r['fault'], r['resets_during_save']), (10, 0, 0))

    def test_changing_a_default_loses_the_group(self):
        for r in rows('save', kind='update_from'):
            self.assertEqual((r['kp'], r['timeout'], r['poles']), ('7.25', '0.75', '14'))
            self.assertEqual(r['tdrive_ns'], '1000' if r['image'] == 'lowtrip' else '2000')      # 1000 is the default, 2000 was saved

    def test_reflex(self):
        for r in rows('reflex', case='force'):
            step = DEFAULT_STEP[r['board']] / 170
            self.assertEqual((r['n'], r['trips'], r['stayed_off_despite_host'], r['duty_write_us']['n']), (60, 60, 60, 60)); self.assertLess(r['duty_write_us']['max'], 2 * step)
        for r in rows('reflex', case='lease'): self.assertAlmostEqual(r['half_torque_at_ms'], 20, delta=.4)

    def test_switched_off_behaves_as_stock(self):
        """Same modes, faults and reply lengths. The motion is the stock one with commands acting a fraction of a millisecond later.

        The delay is read off at a steady 2 turns/s and must be what the slower replies say. Everything else must follow from it:
        in 0.24 ms the motor covers delay x speed, and changes speed by delay x acceleration (torque / inertia, both from the stock run).
        """
        LATE = {'moteus-c1': 3e-4, 'moteus-n1': 1e-4, 'moteus-x1': 1e-4}
        def far(a, b, to=555): return [max(abs(x[i] - y[i]) for x, y in zip(a['pos_vel_ipk_torque'][:to], b['pos_vel_ipk_torque'][:to])) for i in range(4)]
        def lag(s, f): return sum(x[0] - y[0] for x, y in zip(s['pos_vel_ipk_torque'][200:250], f['pos_vel_ipk_torque'][200:250])) / 50 / 2.0      # s
        for b in DEFAULT_STEP:
            stock, full = (sorted(rows('script', image=i, board=b, on=''), key=lambda r: r['shift']) for i in ('stock', 'full'))
            for f in full:
                self.assertEqual((f['mode'], f['fault']), (stock[0]['mode'], stock[0]['fault'])); self.assertEqual(f['replies'], stock[0]['replies'])
                late = max(lag(s, f) for s in stock); d = min((far(f, s) for s in stock), key=lambda d: d[0]); self.assertLess(late, LATE[b], b); self.assertGreater(late, -2e-5, b)
                p = stock[0]['pos_vel_ipk_torque'][:555]; fast = max(abs(x[1]) for x in p); push = max(abs(y[1] - x[1]) for x, y in zip(p, p[1:])) * 1000      # turns/s, turns/s^2
                slip = max(late, 2e-5) * push * 2                                                    # speed lost while load and command disagree
                self.assertLess(d[1], slip + .02, b); self.assertLess(d[0], max(late, 2e-5) * fast + slip * .1 + 2e-4, b)       # 100 ms of free running
        # The same check notices an addition which is switched on.
        s, = rows('script', image='stock', board='moteus-c1', shift=0); t, = rows('script', on='torque'); self.assertGreater(far(s, t)[0], 1e-2)

    def test_settings_of_the_vendor_are_all_there(self):
        a, b = (rows('settings', image=i)[0]['lines'] for i in ('stock', 'full')); self.assertGreater(len(a), 300); mine = [l for l in b if l not in a]
        self.assertFalse([l for l in a if l not in b]); self.assertTrue(mine and all(l.startswith('ext_') for l in mine), mine[:3])

    def test_no_false_trip(self):
        for r in rows('nuisance', kind='nuisance'): self.assertEqual(r['resets'], 0, r['case']); self.assertLess(r['feed_gap_us'], 200, r['case'])


@unittest.skipUnless((W / 'emu-target/release/image').exists() and (W / 'full.elf').exists(), 'build/image is missing')
class Live(unittest.TestCase):
    def run_image(self, image, on, *a, board=('c1', '30000')):
        p = f"{load('size')[image].get('g_ext_watchdog', 0):x}"
        r = subprocess.run([W / 'emu-target/release/image', W / f'{image}.elf', *board, p, *map(str, a)], text=True, capture_output=True, check=True, env={**os.environ, 'ON': on})
        return [json.loads(l) for l in r.stdout.splitlines() if l.startswith('{')]

    def test_counter_and_guard(self):
        a, = self.run_image('counter', '', 'counter', 1); self.assertEqual((a['still'], a['wrong']), (1, 0))
        b, = self.run_image('full', '', 'stuck', 'control interrupt', .5, 0, .002, 3, 1); self.assertTrue(130 < b['off_us'] < 236)

    def test_whole_list_now(self):
        """Run now on x1: the first image drops a holding motor when its settings are listed, the present one does not."""
        for image, end in (('fivems', (1, 64)), ('full', (10, 0))): a, = [r for r in self.run_image(image, '', 'listing', 1000, 'conf enumerate', board=('x1', '0')) if r['kind'] == 'listing']; self.assertEqual((a['mode'], a['fault']), end, image)


if __name__ == '__main__': unittest.main()
