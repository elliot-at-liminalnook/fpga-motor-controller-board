"""Reset-pin stop. Known answers, hand calculations beside simulations, and every mistake made on the way. SPDX-License-Identifier: MIT"""
import hashlib, json, shutil, sys, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP))
from studies.resetstop import can, electrical, firmware, motor, trace, trip
S = TOP / 'studies/resetstop'
load = lambda n: json.loads((S / n).read_text())
RAW = TOP / 'data/raw/schematics'


class Wires(unittest.TestCase):
    def setUp(self): self.n = load('nets.json')

    def test_reset_has_only_connector_capacitor_and_processor(self):
        for b, d in self.n.items():
            p = d['reset']['pads']; self.assertEqual(len(p), 3, (b, p)); self.assertEqual(d['reset']['copper_groups'], 1, b)
            pin = lambda x: x.split()[0].split('.')[1].split(':')[0]        # Eagle files give pin numbers only, so go by number
            self.assertEqual(sorted(('processor' if 'STM32G474' in x else 'capacitor' if x.endswith('0.1uF') else 'connector', pin(x)) for x in p if not x.endswith('0.1uF')), [('connector', '2'), ('processor', '7')], (b, p))
            self.assertEqual(sum(x.endswith('0.1uF') for x in p), 1, (b, p))

    # INLA, INLB, INLC pin numbers: DRV8353S from SLVSDY6A p. 7, DRV8323S from SLVSDJ3D p. 9
    INL = {b: ['35', '37', '39'] if b.startswith('c1') else ['33', '35', '37'] for b in trace.BOARDS}

    def test_all_off_reaches_three_inputs_and_nothing_else(self):
        for b, d in self.n.items():
            p = d['all_off']['pads']; self.assertEqual(sorted(x.split()[0].split('.')[1].split(':')[0] for x in p if 'DRV83' in x), self.INL[b], (b, p)); self.assertEqual(len(p), 4, (b, p)); self.assertEqual(d['all_off']['copper_groups'], 1, b)

    @unittest.skipUnless(shutil.which('kicad-cli') and trace.HW.exists(), 'kicad-cli or vendor files missing')
    def test_tracing_leaves_the_vendor_files_alone(self):
        """kicad-cli rewrote moteus_c1.kicad_prl, and x1 and r5, when first pointed at the vendor's own folder."""
        d = (trace.HW / trace.BOARDS['c1 r1.2'][1]); seen = lambda: {f: hashlib.sha256(f.read_bytes()).hexdigest() for f in d.parent.glob('*.kicad_*')}
        before = seen(); self.assertTrue(before); trace.schematic(d); self.assertEqual(before, seen())

    @unittest.skipUnless((trace.HW / trace.BOARDS['n1 r1.3'][0]).exists(), 'vendor files not fetched')
    def test_mirrored_part_lands_on_its_copper(self):
        """First version put bottom-side Eagle parts in the wrong place: n1 nets then looked cut in two."""
        parts, pins, metal = trace.eagle(trace.HW / trace.BOARDS['n1 r1.3'][0])
        for n in ('NRST', 'MOTOR_HIZ', 'MOTOR_ENABLE'): self.assertEqual(len(metal[trace.one(pins, n)].groups()), 1, n)


@unittest.skipUnless((RAW / 'drv8353.pdf.txt').exists(), 'data sheets not fetched')
class Papers(unittest.TestCase):
    def page(self, f, n, *want):
        t = (RAW / f'{f}.pdf.txt').read_text().split('\f')[n - 1]
        for w in want: self.assertIn(w, ' '.join(t.split()), (f, n))

    def test_quoted_pages(self):
        self.page('stm32g474', 72, 'pull-down on PB6 (UCPD1_CC1) is activated by high level on PA9')
        self.page('drv8353', 12, 'Input logic low current', '–5 5')
        self.page('drv8353', 16, 'VDS_LVL = 0101b 0.18 0.2 0.22', 'VDS_LVL = 1010b 0.63 0.7 0.77')
        self.page('drv8323', 17, 'VDS_LVL = 0011b 0.26', 'VDS_LVL = 1010b 0.94')
        # The review feared that the next switching edge would clear the trip. The register tables limit that to the retry mode, which moteus does not use.
        self.page('drv8353', 61, 'Active only when OCP_MODE = 01b')
        self.page('drv8323', 60, 'In retry OCP_MODE')
        self.page('drv8353', 62, '00b = Overcurrent causes a latched fault')
        self.page('rm0440', 102, 'not guaranteed if a device reset occurs during a flash memory operation')
        self.page('rm0440', 139, 'GPIO: standard GPIO pad functionality, only internal RESET possible')
        self.page('rm0440', 279, 'After a system reset, the HSI16')


class Electrical(unittest.TestCase):
    def test_hand_and_saved_simulation_agree(self):
        for k, c in load('electrical.json')['chain'].items():
            for q, h in c['hand'].items(): self.assertAlmostEqual(c['spice'][q] / h, 1, delta=.02, msg=(k, q))

    def test_live_chain_and_bounds(self):
        m = electrical.chain(electrical.CORNER['typical']); self.assertAlmostEqual(m['gates_off_s'] / electrical.hand(electrical.CORNER['typical'])['gates_off_s'], 1, delta=.02)
        d = load('electrical.json')['chain']; self.assertLess(d['fast']['spice']['gates_off_s'], m['gates_off_s']); self.assertLess(d['slow']['spice']['gates_off_s'], 50e-6)
        # Found in review: the slow corner left out the driver's own input current, so '3 to 35 us across part limits' was wrong.
        self.assertAlmostEqual(1e6 * d['slow, with data-sheet leakage']['spice']['gates_off_s'], 61.4, delta=.5)
        self.assertLess(electrical.CORNER['slow']['r_pd'], load('electrical.json')['pull_down_that_never_reaches_low_ohm']); self.assertLess(load('electrical.json')['pull_down_that_never_reaches_low_ohm'], 2e5, 'no upper limit can be promised')
        for k in d: self.assertLess(d[k]['spice']['all_off_low_s'], d[k]['spice']['enable_low_s'], 'all-off must fall before enable, DRV8323 p. 51')

    def test_unfiltered_local_transistor_trips_and_filter_cures_it(self):
        n = load('electrical.json')['noise']
        for k, v in n.items():
            tripped = v['lowest_reset_V'] < .7 * 3.3
            self.assertEqual(tripped, k.startswith('local |'), k)
        self.assertLess(electrical.noise('local', 50e-12, 2e-7, 10.)['lowest_reset_V'], 1.); self.assertGreater(electrical.noise('local', 50e-12, 2e-7, 10., True)['lowest_reset_V'], 3.)

    def test_filter_needs_a_transistor_that_does_not_switch_too_early(self):
        """Found in review: noise margin and delay were worked out for a 1.0 V threshold only. At 0.5 V the filter does not save it."""
        t = load('electrical.json')['threshold']
        for k, v in t.items(): self.assertEqual(v['lowest_reset_V'] < .7 * 3.3, k == '0.5 V', k); self.assertAlmostEqual(v['delay_spice_s'] / v['delay_hand_s'], 1, delta=.02, msg=k)
        self.assertAlmostEqual(1e6 * t['2.5 V']['delay_hand_s'], 18.2, delta=.1); self.assertLess(electrical.noise('local', 50e-12, 2e-7, 2., True, .5)['lowest_reset_V'], .5)


class Motor(unittest.TestCase):
    def setUp(self): self.m = load('motor.json')

    def test_supply_rise_matches_winding_energy(self):
        for j in ('finger', 'arm', 'heavy'):
            for n in ('driving', 'braking'):
                s, h = self.m[j][f'{n}, supply cut at the same moment']['bus_v'], self.m[j][f'{n}, hand']['bus_alone_v']; self.assertAlmostEqual(s / h, 1, delta=.05, msg=(j, n))

    def test_current_before_the_cut_is_the_limit(self):
        """First version read a trace row that averaged over the cut and reported 22 A for a 55 A case."""
        for j in ('finger', 'arm', 'heavy'):
            for n in ('driving', 'braking'): self.assertGreater(self.m[j][f'{n}, battery connected']['before_cut_a'], .9 * motor.jt.JOINTS[j]['i_max'])

    def test_order_matters(self):
        for j, limit in (('finger', 51), ('arm', 54), ('heavy', 54)):      # vendor docs/reference/hardware.md:17-21
            self.assertLess(self.m[j]['frozen at full voltage for 15 ms, at top speed, supply cut 3 ms later']['bus_v'], limit)
            a, b, c = (self.m[j][f'braking, {t}']['bus_v'] for t in ('battery connected', 'supply cut at the same moment', 'supply cut 1 ms later'))
            self.assertAlmostEqual(a, c, delta=.1); self.assertGreater(b, a + 10)
            f = self.m[j]['frozen at full voltage for 15 ms, at rest, supply cut at the same moment']; self.assertGreater(f['bus_v'], 100)
            self.assertGreater(motor.jt.JOINTS[j]['vbus'] * .95 / 3**.5 / motor.jt.JOINTS[j]['r'], f['before_cut_a'], 'more current than Ohm allows')

    def test_normal_current_limit_depends_on_the_capacitor_guess(self):
        """Found in review: 54.8 V and 57.2 V against 54 V flip with a small change in the guessed 40%. The stuck-drive cases do not."""
        for j, lim in motor.LIMIT.items():
            J, k = motor.jt.JOINTS[j], self.m[j]['share of capacitance where normal current reaches the limit']['share']; h = self.m[j]['braking, hand']
            push = J['kt'] * J['i_max'] * J['speed'] * J['gear'] * h['decay_s'] / 2; hand = 2 * (h['winding_mj'] / 1e3 + push) / (motor.CAP[j] * (lim**2 - J['vbus']**2)); self.assertAlmostEqual(k / hand, 1, delta=.15, msg=j)
        self.assertLess(self.m['arm']['share of capacitance where normal current reaches the limit']['share'], .45)
        for j, lim in motor.LIMIT.items():      # even with every capacitor at its full marked value
            J = motor.jt.JOINTS[j]; i = self.m[j]['frozen at full voltage for 15 ms, at rest, supply cut at the same moment']['before_cut_a']; self.assertGreater((J['vbus']**2 + 1.5 * J['l'] * i**2 / motor.CAP[j])**.5, lim, j)

    def test_same_load_for_stop_time_and_detection_time(self):
        """Found in review: 0.004 rad/s included gravity, the 2.6 rad/s beside it did not."""
        t = self.m['heavy']['travel']; a, b = (t[f'speed gained in {n} at the current limit, gravity helping, rad/s'] for n in ('15 us', '15 ms'))
        self.assertAlmostEqual(b / a, 1000, places=6); self.assertAlmostEqual(b, 3.80, delta=.01)

    def test_runaway_finger_does_not_stop_in_three_degrees(self):
        """Found in review: 3 degrees was a healthy finger at 2 rad/s, not the runaway the stop is for."""
        f = self.m['finger']; self.assertAlmostEqual(f['travel']['no brake']['deg'], 3.15, delta=.01); r = f['runaway']['15 ms']
        self.assertAlmostEqual(r['current limit']['speed_rad_s'], .02 * 5 * 10 / 5.5e-4 * .015, delta=.01); self.assertGreater(r['current limit']['coast_if_nothing_in_the_way_deg'], 500)
        for j in ('finger', 'arm'): r = self.m[j]['runaway']['15 ms']; self.assertAlmostEqual(r['current limit, bench']['speed_rad_s'] / r['current limit']['speed_rad_s'], 1, delta=.05, msg=j)

    @unittest.skipUnless((TOP / 'build/moteus/libmoteus_n1.so').exists() , 'moteus adapter not built')
    def test_live(self):
        r = motor.electrical('arm', -1, None); self.assertAlmostEqual(r['bus_v'], self.m['arm']['braking, battery connected']['bus_v'], delta=.2); self.assertEqual(r['left_after_500us_a'], 0)


class Firmware(unittest.TestCase):
    def test_reset_boots_stopped_and_loses_whole_turns(self):
        d = load('firmware.json')
        for b in ('c1', 'n1', 'x1'):
            r = {k: d[b][k][-1] for k in d['scenarios']}
            for k, x in r.items(): self.assertEqual(x['danger_steps'], 0, (b, k)); self.assertGreater(abs(x['before']['rev']), 3.1, (b, k))
            for k in ('silent', 'ask', 'frozen'): self.assertIsNone(r[k]['drive_ms'], (b, k)); self.assertLess(r[k]['moved_rev'], .05, (b, k))
            self.assertEqual(r['ask']['first_reply'][0], 0.); self.assertLess(r['ask']['first_reply'][1], 1)
            for k in ('same', 'glitch'):
                self.assertAlmostEqual(r[k]['after']['rev'] - r[k]['before']['rev'], 3.0, delta=.1, msg=(b, k)); self.assertAlmostEqual(r[k]['last_reply'][1], 3.2, delta=.01)

    @unittest.skipUnless(firmware.EXE.exists() and firmware.ELF.exists(), 'reset emulator not built: studies/resetstop/emu/cargo build --release --locked')
    def test_live_and_the_danger_counter_can_fire(self):
        """The counter read 0 in every saved run. Pretend the driver never leaves its power-up mode: it must then see danger."""
        ok, bad = firmware.run('c1', 'quick')[-1], firmware.run('c1', 'planted')[-1]
        self.assertEqual(ok['danger_steps'], 0); self.assertGreater(bad['danger_steps'], 0); self.assertIsNotNone(ok['drive_ms'])


class Trip(unittest.TestCase):
    """Found in review: the report called a fast current trip the best reason for custom hardware and missed that the stock trip level is a saved setting."""
    def setUp(self): self.t = load('trip.json')

    def test_levels_by_hand(self):
        a, b = trip.amps('heavy', 200); self.assertAlmostEqual(a, .18 / 2.22e-3); self.assertAlmostEqual(b, .22 / 1.06e-3); self.assertAlmostEqual(a, 81.1, delta=.1); self.assertAlmostEqual(b, 207.5, delta=.1)
        for j in ('finger', 'arm', 'heavy'): self.assertGreater(self.t[j]['chosen_a'][0], 1.2 * self.t[j]['normal_peak_a']); self.assertLess(self.t[j]['chosen_a'][1], self.t[j]['stuck_15ms_peak_a'])
        for j in ('finger', 'arm', 'heavy'): self.assertGreater(self.t[j]['default_a'][1], self.t[j]['stuck_15ms_peak_a'], 'at the default level the trip cannot be relied on')

    def test_lower_setting_stops_a_stuck_drive_at_every_angle(self):
        for j in ('finger', 'arm', 'heavy'):
            for tag in ('chosen, earliest', 'chosen, latest'):
                for w in ('at rest', 'at top speed'):
                    x = self.t[j][tag][w]; self.assertEqual(x['tripped'], x['of'], (j, tag, w)); self.assertEqual(x['left_a'], 0, (j, tag, w)); self.assertLess(x['bus_v'], motor.LIMIT[j]); self.assertLess(x['reached_s'], .004)
            h, b = (self.t[j]['from no current, at rest'][k] for k in ('hand', 'bench'))
            self.assertAlmostEqual(b['peak_a'] / h['off_a'], 1, delta=.03, msg=j); self.assertAlmostEqual(b['reached_s'] / h['worst_angle_s'], 1, delta=.15, msg=j)      # the rest is the supply sagging

    def test_setting_reaches_the_chip_and_survives_reset(self):
        for b, x in load('firmware.json')['trip_setting'].items():
            code = {'c1': 0b0011, 'n1': 0b0101, 'x1': 0b0101}[b]; self.assertEqual(x['set'][1] & 15, code); self.assertEqual(x['after_reset'], x['set'], b); self.assertNotEqual(x['default'][1] & 15, code)
            self.assertEqual(x['set'][1] >> 6 & 3, 0, 'latched mode'); self.assertEqual(x['fault'], 0, b); self.assertTrue(x['drives'], b)

    @unittest.skipUnless((TOP / 'build/moteus/libmoteus_x1.so').exists(), 'moteus adapter not built')
    def test_live(self):
        x = trip.stuck('heavy', trip.amps('heavy', 200)[1], angles=2, iq=0.); self.assertEqual(x['tripped'], 2); self.assertLess(x['peak_a'], 225)


class Bus(unittest.TestCase):
    def test_line_is_low_if_the_pull_down_turns_on(self):
        for k, v in load('can.json')['transmit_line'].items(): self.assertLess(v['V_worst'], .3 * 3.3, k)
        self.assertAlmostEqual(3.3 * can.RD / (can.RD + 5.5 / 200e-6), .516, delta=.001)


if __name__ == '__main__': unittest.main()
