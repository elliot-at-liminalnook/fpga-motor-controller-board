"""Many motors on one processor: emulated cost, hand calculations and arithmetic. Rebuilds the main image, so it takes some seconds.
SPDX-License-Identifier: MIT"""
import json, math, pathlib, sys, unittest
HERE = pathlib.Path(__file__).resolve().parents[1] / 'studies/multiaxis'
sys.path.insert(0, str(HERE))
import build as B, count as K, measure as M, study as S

NEED = B.missing() or K.missing()

@unittest.skipIf(NEED, NEED)
class Cycles(unittest.TestCase):
    """Built and executed again in both emulators."""
    @classmethod
    def setUpClass(cls):
        cls.saved = json.loads((HERE / 'cycles.json').read_text()); cls.image = B.build('t_m4', 'm4', ())
        m, cls.res = B.m4(cls.image); cls.cyc, cls.ins = M.rows(m, 1), M.rows(m, 2)
        m, cls.res2 = K.run(cls.image[0].read_bytes(), cls.image[1], cls.image[2]['mark'], 'm4'); cls.cnt = M.rows(m, 1)

    def test_known_answer(self):
        self.assertAlmostEqual(self.cyc['known answer (240)'], 100 + 10 * 14, delta=0.03 * 240)
        self.assertEqual(self.cnt['known answer (240)'], 110)

    def test_saved_cycles_reproduce(self):
        for name in ('joint step', 'brushed joint step'):
            for n, v in self.cyc[name].items(): self.assertAlmostEqual(v, self.saved['m4_cycles'][name][n], delta=0.01 * v, msg=f'{name} {n}')

    def test_two_emulators_agree(self):
        for n, v in self.ins['joint step'].items(): self.assertAlmostEqual(v, self.cnt['joint step'][n], delta=0.03 * v)
        self.assertEqual([self.res[k] for k in range(15)], [self.res2[k] for k in range(15)])

    def test_cost_grows_in_a_straight_line(self):
        f, m = S.line(self.cyc['joint step']); self.assertAlmostEqual(f + 16 * m, self.cyc['joint step']['16'], delta=0.02 * self.cyc['joint step']['16'])

class Stored(unittest.TestCase):
    """Needs no emulator: the stored record, and the same source on this PC. Kept apart from Cycles so that a fresh copy still runs it."""
    saved = json.loads((HERE / 'cycles.json').read_text())

    def test_same_answers_on_every_core(self):
        self.assertTrue(all(self.saved['count_results_equal'].values())); self.assertTrue(self.saved['host_equal'])

    @unittest.skipUnless((B.MOT / 'fw').exists(), 'vendor sources are not fetched: studies/fresh/setup.sh')
    def test_same_answers_on_the_pc(self):
        self.assertEqual(B.host()[0], dict(enumerate(self.saved['host'])))

    def test_flash_is_slower(self):
        a, b = self.saved['m4_cycles']['joint step']['8'], self.saved['m4_flash_cycles']['joint step']['8']; self.assertTrue(1.3 < b / a < 2.2, b / a)

    @unittest.skipUnless((B.MOT / 'fw').exists(), 'vendor sources are not fetched: studies/fresh/setup.sh')
    def test_loop_reaches_the_current(self):
        """Held motor: 0.3 A into 5.575 ohm needs 1.67 V."""
        t, d, q, on, v = B.host()[1][-1]
        self.assertAlmostEqual(q, 0.3, delta=0.01); self.assertAlmostEqual(d, 0, delta=0.01); self.assertEqual(on, 1); self.assertAlmostEqual(v, 0.3 * 5.575, delta=0.03 * 1.67)

class Missing(unittest.TestCase):
    def test_a_missing_tool_is_named(self):
        """Found on 2026-12-22: on a copy both paths led nowhere and the suite stopped with an error instead of saying what to fetch."""
        from unittest import mock
        nowhere = pathlib.Path('/nowhere')
        with mock.patch.object(B, 'GCC', nowhere): self.assertIn('emulator/README.md', B.missing())
        with mock.patch.object(K, 'PKG', nowhere), mock.patch.object(K, 'ROOT', nowhere): self.assertIn('count.py fetch', K.missing())
        self.assertNotRegex((HERE / 'build.py').read_text(), 'bazel/[0-9a-f]{32}')

class Borrowed(unittest.TestCase):
    def test_current_error_is_the_torque_studys_present_figure(self):
        """The torque sensor study moved from 0.074 to 0.075 N.m and this report kept the old value. 0.075 / 0.035 m = 2.1 N."""
        docs = HERE.parents[3] / 'docs/independent-commercial/topics'; row, = [l for l in (docs / 'TORQUECELL.md').read_text().splitlines() if l.startswith('| Finger, 0.14 N·m, geared servo |')]
        value = row.strip(' |').split('|')[-1].strip(); self.assertIn(f'found {value} of error when torque is judged from current', (docs / 'MULTIAXIS.md').read_text()); self.assertAlmostEqual(float(value.split()[0]) / .035, 2., delta=.2)

class Study(unittest.TestCase):
    def test_study_is_current(self): self.assertEqual(json.loads(json.dumps(S.study())), json.loads((HERE / 'study.json').read_text()))

    def test_ti_measurement(self):
        """7.41 us at 200 MHz is 1,482 cycles; four motors on one core use 29.6 of 62.5 us."""
        r = S.study(); self.assertEqual(r['ti_equivalent_cycles'], 1482); self.assertAlmostEqual(r['ti_four_axis_load'], 29.64 / 62.5, places=3)

    def test_capacity_by_hand(self):
        """170 MHz at 20 kHz is 8,500 cycles; 60% is 5,100; less 60 to enter; each motor about 453 + 60 plus about 98 fixed."""
        self.assertEqual(S.motors(170, 98, 453, 20e3), (5100 - 60 - 98) // 513); self.assertEqual(S.motors(170, 0, 1e9, 20e3), 0)

    def test_sensing_window(self):
        """90% duty at 20 kHz leaves 5 us, less 1.5 to settle: 7 readings of 0.5 us on five converters, three per motor."""
        s = S.sensing(); self.assertEqual(s['window_us'], 3.5); self.assertEqual(s['g4'], 7 * 5 // 3); self.assertEqual(s['rp'], int(3.5 // 2) // 3)

    def test_costs(self):
        c = S.costs(); self.assertAlmostEqual(c['moteus c1 per joint']['total'][1], 16 * 65, delta=1); self.assertAlmostEqual(c['XL330 servos']['total'][1], 16 * 27.49 + 72.23, delta=1)
        for v in c.values(): self.assertTrue(v['total'][0] <= v['total'][1] <= v['total'][2])
        for r in S.table(HERE / 'prices.csv'): self.assertTrue(r['source'] and r['seen'], r)

    def test_graph_reading(self):
        """Anchors read by eye from the maker's pictures: XC330-M288 ends at 0.59 N.m, 13.7 rev/min, 1.74 A; the XC330-T288 at 0.64 N.m."""
        g = S.graph('xc330-m288'); self.assertAlmostEqual(g[-1][0], .59, delta=.01); self.assertAlmostEqual(g[-1][1], 13.7, delta=.5); self.assertAlmostEqual(g[-1][2], 1.74, delta=.02)
        self.assertAlmostEqual(S.graph('xc330-t288')[-1][0], .64, delta=.01); self.assertIsNone(S.between(.70, g, 0, 1))
        for n in ('xc330-m288', 'xc330-t288', 'xc330-t181', 'xm335-t323', 'xm430-w350'):
            r = S.graph(n); self.assertTrue(all(a[0] < b[0] and a[1] > b[1] and a[2] < b[2] for a, b in zip(r, r[1:])), n)

    def test_straight_line_does_not_pass_xc330(self):
        """The failure the review found: 0.93 x (1 - 19.1/81) = 0.711 N.m looks like a pass, but the maker's graph gives about 0.55."""
        row = next(r for r in S.table(HERE / 'servos.csv') if r['servo'] == 'XC330-M288'); self.assertAlmostEqual(S.line_torque(row), .711, delta=.002)
        r = S.servos()['XC330-M288']; self.assertEqual(r['peak'], 'fails'); self.assertAlmostEqual(r['torque_at_needed_speed'], .55, delta=.01)
        self.assertAlmostEqual(r['torque_at_550mA_moving'], .19, delta=.01); self.assertAlmostEqual(r['amps_at_continuous'], .75, delta=.01)

    def test_sheets_without_graphs(self):
        """HLS3915M: 14.2 kg.cm is 1.393 N.m; x (1 - 19.1/100) = 1.127; 0.70 is 62% of that. Its current at 0.70: 0.26 + 1.24 x 0.503 = 0.88 A."""
        r = S.servos(); h = r['HLS3915M-C001']; self.assertAlmostEqual(h['line_torque'], 1.127, delta=.006); self.assertEqual(h['share_of_line_needed'], .62); self.assertEqual(h['amps_at_peak'], .88)
        self.assertNotEqual(h['peak'], 'meets'); self.assertEqual(r['XM430-W350']['peak'], 'meets')
        for x in S.table(HERE / 'servos.csv'):
            for kg, name, col in ((19.5, 'STS3215 7.4 V', 'stall_Nm'), (5, 'STS3215 7.4 V', 'rated_Nm'), (14.2, 'HLS3915M-C001', 'stall_Nm'), (4.5, 'HLS3915M-C001', 'rated_Nm'), (9.2, 'ST3215-C046 at 6 V', 'stall_Nm')):
                if x['servo'] == name: self.assertAlmostEqual(float(x[col]), kg * .0980665, delta=.001)

    def test_protection_limits(self):
        """Feetech sheets trip above 80% of stall or 2 A for 2 s. The C046 at 6 V is at 78%, or 86% for a unit 10% weak, and 2.1 A."""
        r = S.servos(); c = r['ST3215-C046 at 6 V']; self.assertEqual((c['peak_share_of_stall'], c['peak_share_of_weak_unit']), (.78, .86)); self.assertGreater(c['amps_at_peak'], 2)
        for k in ('STS3215 7.4 V', 'HLS3915M-C001'): self.assertLess(r[k]['peak_share_of_weak_unit'], .8)

    def test_price_and_torque_name_the_same_servo(self):
        items = ' '.join(r['item'] for r in S.table(HERE / 'prices.csv')); names = {r['servo'] for r in S.table(HERE / 'servos.csv')}
        for priced, sheet in (('STS3215 7.4 V', 'STS3215 7.4 V'), ('HLS3915M-C001', 'HLS3915M-C001'), ('XC330-M288', 'XC330-M288'), ('XM430-W350', 'XM430-W350'), ('XL330-M288', 'XL330-M288'), ('Pololu 3494', 'Pololu 3494 gearmotor')):
            self.assertIn(priced, items); self.assertIn(sheet, names)

    def test_simplefoc_waits_for_its_sensor(self):
        """48 bits at 400 kHz is 120 us. Four motors: 4 x (120 + 1,933/170) = 525 us, or 1.9 kHz. Four at 20 kHz without any sensor: 7,792 of 8,500 cycles."""
        s = S.simplefoc(); r = {x['sensor']: x for x in s['rows']}; self.assertEqual(r['I2C at 400 kHz']['wait_us'], 120); self.assertAlmostEqual(r['I2C at 400 kHz']['four_motor_loop_kHz'], 1.9, delta=.05)
        self.assertEqual(r['I2C at 400 kHz']['motors_at_10kHz'], 0); self.assertAlmostEqual(s['four_motors_at_20kHz_share_of_time'], 7792 / 8500, delta=.01)
        self.assertNotIn('SimpleFOC', {x['code'] for x in S.capacity()})

    def test_fast_switching_shrinks_the_window(self):
        """90% duty: 20 us x 0.1 - 1.5 = 0.5 us at 50 kHz, one reading each; 0.06 us at 64 kHz, none."""
        self.assertEqual([S.sensing(.9, 50e3)[k] for k in ('g4', 'h7', 'rp', 'c2')], [1, 0, 0, 0]); self.assertEqual([S.sensing(.9, 64e3)[k] for k in ('g4', 'h7', 'rp', 'c2')], [0] * 4)
        self.assertEqual([S.sensing(.6, 64e3)[k] for k in ('g4', 'h7', 'rp', 'c2')], [15, 8, 0, 9]); self.assertAlmostEqual(S.switching()['top_duty']['g4']['64'], 1 - 2.0 * .064, delta=.006)

    def test_containment(self):
        for r in S.containment(): self.assertGreaterEqual(r['processors'] * r['joints_lost'], 16)
        for k in S.KINDS: self.assertEqual(len({x for g in S.groups(k) for x in g}), 16)
        d = {r['layout']: r for r in S.containment()}; self.assertEqual(d['one processor per finger']['whole_fingers_left'], 3); self.assertEqual(d['one processor per joint position']['whole_fingers_left'], 0)

    def test_hang_by_hand(self):
        """Stuck brushless field with no loss of position: at most a quarter electrical turn to rest. Stuck brushed voltage: runs up to voltage over back-EMF constant."""
        for p in (1, 7): self.assertAlmostEqual(float(S.frozen('brushless', poles=p)['end_deg']), 90 / p / 16, delta=0.1)
        k = .0028 / .4; tau = 1.94e-8 * 11.15 / k**2; want = math.degrees(11.15 * .3 / k / 16 * (.2 - tau)); self.assertAlmostEqual(float(S.frozen('brushed')['end_deg']), want, delta=0.02 * want)

    def test_switching_off_lets_the_finger_run_on(self):
        """The failure the review found, at TI's 16:1. Hung and uncut: 7.6 degrees. Switches opened at 1 ms: 51. Windings joined at 1 ms: 1.8.
        Hand check of the coast: 0.3 A on 2.8/0.566 mN.m per ampere for 1 ms turns 1.94e-8 kg m2 at up to 76 rad/s, so at most 55 degrees in 0.2 s."""
        f = lambda **k: float(S.frozen('brushless', **k)['most_deg']); none, off, brake = f(), f(cut=.001), f(cut=.001, action='brake')
        self.assertAlmostEqual(none, 7.63, delta=.1); self.assertAlmostEqual(off, 50.9, delta=.6); self.assertAlmostEqual(brake, 1.8, delta=.1)
        self.assertLess(off, math.degrees(.3 * .0028 / (.4 * 2 ** .5) / 1.94e-8 * .001 * .2 / 16)); self.assertGreater(off, 5 * none)

    def test_other_starting_angles_go_further(self):
        """7.6 degrees was one starting angle, not the most."""
        self.assertGreater(float(S.frozen('brushless', angle=S.ANGLES)['most_deg'].max()), 10)

    def test_gear_ratio_can_do_the_job(self):
        self.assertLess(S.F['tmotor_t'] * S.F['tmotor_gear'], .05); self.assertGreaterEqual(round(S.F['tmotor_t'] * S.GEAR, 6), S.F['need_cont'])

if __name__ == '__main__': unittest.main()
