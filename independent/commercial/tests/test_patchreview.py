"""Hazards of our own firmware additions. SPDX-License-Identifier: Apache-2.0

The headers are compiled and run here; the emulator results are read from results/, with a hand calculation for each number.
"""
import json, math, pathlib, re, subprocess, sys, tempfile, unittest
BASE = pathlib.Path(__file__).resolve().parents[1]; HERE = BASE / 'studies/patchreview'; sys.path.insert(0, str(HERE))
import hosts  # noqa: E402
EMU = json.loads((HERE / 'results/emulator.json').read_text()); BUILD = json.loads((HERE / 'results/build.json').read_text())
last = lambda rep, case: rep[case][-1]
RUNNING = lambda x: x['mode'] == 10 and x['fault'] == 0 and x['gates_on']


class Headers(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.old = hosts.run(hosts.SHIPPED); cls.new = hosts.run(hosts.FIXED)

    def test_a_trip_during_rearming_was_lost(self):
        self.assertEqual((self.old['race_trips'], self.old['race_stopped']), (1, 0)); self.assertEqual((self.new['race_trips'], self.new['race_stopped']), (1, 1))

    def test_a_counting_host_cut_the_retreat_short(self):
        self.assertEqual((self.old['retreat_first_A'], self.old['retreat_after_next_frame_A']), (-3, 7)); self.assertEqual(self.new['retreat_after_next_frame_A'], -3)

    def test_a_retreat_lasts_as_long_as_asked(self):
        """Found by a review: the first fix refused the new permission during a retreat, so a 50 ms retreat still ended with the 20 ms permission already held."""
        step = 1e3 / 30000
        for k in ('retreat_counting_host_ms', 'retreat_repeating_host_ms'): self.assertAlmostEqual(self.new[k], 50, delta=2 * step)
        self.assertAlmostEqual(self.old['retreat_repeating_host_ms'], 20, delta=2 * step); self.assertAlmostEqual(self.old['retreat_counting_host_ms'], 1, delta=2 * step)
        self.assertAlmostEqual(self.new['retreat_host_gone_ms'], 20, delta=2 * step)  # meant so: no computer, no torque

    def test_a_retreat_without_permission_is_refused(self):
        self.assertEqual((self.old['retreat_without_permission_before_A'], self.old['retreat_without_permission_at_trip_A']), (7, 0))  # ran, and then did not retreat
        self.assertEqual(self.new['retreat_without_permission_before_A'], 0)

    def test_a_force_input_which_cannot_work(self):
        for k in ('pin9_current_A', 'no_limit_current_A'): self.assertEqual((self.old[k], self.new[k]), (7, 0), k)

    def test_two_close_clock_frames(self):
        rate = -30 / 90  # 30 us late in the 90 us between the frames
        self.assertAlmostEqual(self.old['clock_rate'], rate, 4); self.assertAlmostEqual(self.old['due_ms'], 50 / (1 + rate), 1)
        self.assertIsNone(self.new['due_ms'])
        # and a sound clock, 1 % fast, is still followed
        self.assertAlmostEqual(self.new['good_clock_rate'], 1 / 1.01 - 1, 5)

    def test_too_much_friction_correction_drives_the_joint(self):
        by_hand = 1 + 5 * (0.15 - 0.10) / 0.01 / (2 * math.pi)
        self.assertAlmostEqual(self.new['friction_too_big_rev_s'], by_hand, delta=0.02 * by_hand); self.assertEqual(self.new['friction_too_small_rev_s'], 0)

    def test_the_self_test_fails_a_good_fine_sensor(self):
        self.assertEqual((self.old['probe_14_bit'], self.old['probe_17_bit']), (0, 3)); self.assertNotIn('probe_17_bit', self.new)

    def test_dead_time_correction_is_a_negative_resistance(self):
        self.assertAlmostEqual(self.new['deadtime_ohm'], 400e-9 * 30000 * 24 / 0.5, 4)

    def test_removing_a_fix_brings_the_hazard_back(self):
        def undo(old, new):
            def change(name, text):
                if name != 'ext_reflex.h': return text
                self.assertEqual(text.count(old), 1, old); return text.replace(old, new)
            return hosts.run(hosts.FIXED, change)
        self.assertEqual(undo('(fresh && !(retreat_left_s_ > 0.0f))', 'fresh')['retreat_after_next_frame_A'], 7)
        self.assertLess(undo('    lease_s_ = static_cast', '    if (cause_ == kNone) lease_s_ = static_cast')['retreat_counting_host_ms'], 21)
        self.assertEqual(undo('!config.require_lease', 'false')['retreat_without_permission_before_A'], 7)


class Emulator(unittest.TestCase):
    old, new, first = EMU['as shipped'], EMU['with fixes'], EMU['first']

    def test_the_stop_wire(self):
        for rep in (self.old, self.new, self.first): self.assertEqual((last(rep, 'stop')['mode'], last(rep, 'stop')['fault']), (1, 66))
        dead = last(self.old, 'stopset'); self.assertTrue(RUNNING(dead)); self.assertEqual(dead['stop_pin_mode'], 3)
        for rep in (self.new, self.first):
            self.assertTrue(RUNNING(rep['stopset'][0])); self.assertEqual((last(rep, 'stopset')['mode'], last(rep, 'stopset')['fault']), (1, 66)); self.assertFalse(last(rep, 'stopset')['gates_on'])

    def test_the_health_wire_when_permission_ends(self):
        steps = 0.020 * 30000
        holding, gone, back = self.old['lease']
        for x in (holding, gone, back): self.assertTrue(RUNNING(x)); self.assertAlmostEqual(x['health_changes_in_20ms'], steps, delta=2)
        # 0.1 Nm on the simulated rotor of 5.6e-5 kg m2, free from 20 ms after the last permission to 50 ms
        fall = 0.5 * 0.1 / 5.6e-5 * 0.030 ** 2 / (2 * math.pi); self.assertAlmostEqual(gone['moved_rev'], fall, delta=0.1 * fall)
        self.assertGreater(back['peak_phase_A'], 5 * holding['peak_phase_A'])
        for x in self.new['lease'][1:]: self.assertEqual((x['mode'], x['fault'], x['gates_on'], x['health_changes_in_20ms']), (1, 67, False, 0))
        self.assertTrue(RUNNING(last(self.old, 'trip'))); self.assertEqual(last(self.new, 'trip')['fault'], 67)

    def test_the_motor_image_with_the_current_check(self):
        """The file an owner would load. Too much current is fault 68 there: test_currentcheck.py, `combined`."""
        rep = EMU['motor and check']; self.assertEqual(rep['groups'][0]['count'], 16); self.assertEqual((last(rep, 'stop')['mode'], last(rep, 'stop')['fault']), (1, 66)); self.assertEqual((last(rep, 'trip')['fault'], last(rep, 'trip')['gates_on']), (67, False))
        for x in rep['lease'][1:]: self.assertEqual((x['mode'], x['fault'], x['gates_on'], x['health_changes_in_20ms']), (1, 67, False, 0))
        built = json.loads((BASE / 'studies/currentcheck/results/build.json').read_text()); self.assertEqual(EMU['programs']['motor and check'], built['motor+check']['sha256']); self.assertEqual((built['first+check']['fast_memory_left'], built['motor+check']['fast_memory_left']), (1872, 32))

    def test_a_stop_with_a_time(self):
        self.assertTrue(RUNNING(self.old['timed'][1])); self.assertEqual((self.new['timed'][1]['mode'], self.new['timed'][1]['gates_on']), (0, False)); self.assertEqual(self.old['timed'][2]['mode'], 0)

    def test_a_save(self):
        # two erases and 512 writes at the longest times of the data sheet, then the text and the control interrupt
        least = 2 * 24.47 + 512 * 0.08335
        for rep in (self.old, self.new):
            for ms in (20, 150): self.assertGreater(last(rep, f'save {ms}')['longest_unread_frame_ms'], least); self.assertLess(last(rep, f'save {ms}')['longest_unread_frame_ms'], 150)
            self.assertLess(abs(last(rep, 'save 150')['moved_rev']), 0.001)
        self.assertGreater(last(self.old, 'save 20')['moved_rev'], 0.5); self.assertEqual(last(self.new, 'save 20')['fault'], 67)

    def test_settings_groups(self):
        added = [g for p in hosts.SHIPPED for g in re.findall(r'^\+.*Register\("(ext_\w+)"', p.read_text(), re.M)]
        self.assertEqual(len(added), 5); self.assertEqual(self.old['groups'][0]['count'], 11 + len(added)); self.assertEqual(self.old['groups'][0]['count'], 16)
        limit = int(re.search(r'kMaxSize = (\d+)', (BASE / 'vendor/mjlib/mjlib/micro/persistent_config.cc').read_text())[1]); self.assertEqual(limit, 16)
        self.assertIn('assertion failed', EMU['seventeen groups']['groups'][0]['error']); self.assertLess(self.new['groups'][0]['count'], limit)

    def test_settings_after_new_firmware(self):
        kept = {(s['old'], s['new']): all(float(k['saved']) == float(k['after']) for k in s['settings']) for s in EMU['settings']}
        self.assertEqual({k for k, v in kept.items() if not v}, {('stock', 'oversample'), ('oversample', 'stock'), ('health only', 'first')})
        self.assertIn(('first', 'stock'), kept); lost = next(s for s in EMU['settings'] if s['new'] == 'oversample'); self.assertEqual([k['after'] for k in lost['settings']], ['100', '500', '0.25'])

    def test_results_belong_to_these_builds(self):
        self.assertEqual(EMU['programs']['with fixes'], BUILD['motor']['sha256']); self.assertEqual(EMU['programs']['first'], BUILD['first']['sha256'])
        import hashlib
        now = {f'{p.parent.parent.name}/{p.name} {hashlib.sha256(p.read_bytes()).hexdigest()[:12]}' for p in hosts.FIXED}
        self.assertEqual(now, set(BUILD['motor']['patches']))


class Speed(unittest.TestCase):
    def test_every_file_to_load_is_fast_enough_and_stops(self):
        rep = json.loads((HERE / 'results/regression.json').read_text()); built = json.loads((BASE / 'studies/currentcheck/results/build.json').read_text()); page = (BASE.parents[1] / 'docs/independent-commercial/topics/PATCHREVIEW.md').read_text(); self.assertNotIn('@@', page)
        self.assertEqual(rep['programs'], {'first': BUILD['first']['sha256'], 'motor': BUILD['motor']['sha256'], 'first+check': built['first+check']['sha256'], 'motor+check': built['motor+check']['sha256']})
        for n, name in (('first', 'first'), ('motor', 'motor'), ('first+check', 'first-and-check'), ('motor+check', 'motor-and-check')):
            for b, hz in (('c1', 30000), ('n1', 20000)):
                t = rep['timing_cycles'][f'{n}.{b}']; self.assertAlmostEqual(t['period'], 170e6 / hz, delta=1); self.assertLess(t['worst'], t['period']); stops = rep['stops'][f'{n}.{b}']; self.assertEqual((stops['stayed_off'], stops['ran_again_after_a_stop']), (6, 6)); self.assertLess(max(stops['off_us']), 3 * 1e6 / hz)
            self.assertIn(f"{rep['timing_cycles'][n + '.c1']['worst']:,.0f} with `{name}`", page)


class Patches(unittest.TestCase):
    def test_the_combined_files_fit_exactly(self):
        for name, parts in (('first', hosts.FIRST), ('motor', hosts.FIXED), ('first-and-check', hosts.FIRST + [hosts.CHECK]), ('motor-and-check', hosts.FIXED + [hosts.CHECK])):
            with tempfile.TemporaryDirectory(prefix='patchreview-') as d:
                d = pathlib.Path(d); a = hosts.tree(d / 'a', []); b = hosts.tree(d / 'b', parts)
                r = subprocess.run(['patch', '-p1', '-F0', '--no-backup-if-mismatch', '-i', str(HERE / 'combined' / f'{name}.patch')], cwd=a, capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stdout)
                self.assertEqual(subprocess.run(['diff', '-r', a, b], capture_output=True, text=True).stdout, ''); self.assertNotIn('oversample', (d / 'a/fw/bldc_servo.cc').read_text())

    def test_numbers_do_not_collide_with_the_maker(self):
        up = json.loads((HERE / 'results/upstream.json').read_text()); text = (HERE / 'combined/motor-and-check.patch').read_text()
        ours = [int(x, 16) for x in re.findall(r'^\+.*case (0x[0-9a-f]+): ', text, re.M)]; self.assertGreater(len(ours), 10); self.assertGreater(min(ours), int(up['highest_register'], 16))
        vendor = (BASE / 'vendor/moteus/fw/moteus_controller.cc').read_text(); self.assertLess(max(int(x, 16) for x in re.findall(r'^  k\w+ = (0x[0-9a-f]+),', vendor, re.M)), min(ours))
        faults = [int(x) for x in re.findall(r'^\+  kExt\w+ = (\d+),', text, re.M)]; self.assertEqual(len(faults), len(set(faults))); self.assertTrue(all(up['highest_hard_fault'] < f < up['limit_codes_from'] for f in faults), faults)

    def test_no_addition_changes_a_settings_group_of_the_maker(self):
        """A new key in a group of the maker makes the drive forget that whole group. The planted case is our own oversample patch."""
        def offends(p): return bool(re.search(r'^\+\s+a->Visit', ''.join(part for part in re.split(r'^--- ', p.read_text(), flags=re.M) if not re.match(r'\S*(/dev/null|ext_)', part)), re.M))
        self.assertEqual([p.name for p in hosts.FIXED + [hosts.CHECK] if offends(p)], []); self.assertTrue(offends(BASE / 'studies/quietfw/oversample.patch'))


if __name__ == '__main__': unittest.main()
