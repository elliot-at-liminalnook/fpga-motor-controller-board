"""Hand checks for the switching-frequency study. SPDX-License-Identifier: MIT
Every simulated number has a second route here and a stated tolerance. No motor or drive was measured by us.
Checks the arithmetic, not whether the motors, the core-loss estimate or the drive model are right for a real part."""
import json, math, shutil, subprocess, tempfile, unittest
from pathlib import Path
import numpy as np
import sys
TOP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOP))
from studies.ripple import ripple as r, run, highspeed, vendor
from bench import bm

M = r.MOTORS
RES = json.loads((r.HERE / 'results.json').read_text())
FAST = json.loads((r.HERE / 'highspeed.json').read_text())


def stock(motor, rpm, drive, bus=48., choke=False):
    return next(x for x in RES['ironless']['stock'] if (x['motor'], x['rpm'], x['drive'], x['bus'], x['choke']) == (motor, rpm, drive, bus, choke))


class Ripple(unittest.TestCase):
    def test_small_request_is_a_sawtooth(self):
        # request V << bus: flux error is a sawtooth of height V/(2f); phase rms = V/(2f)/sqrt(24), here in bus/f
        v = .002
        self.assertAlmostEqual(r.wave(v, 1.)['rms'] / (v / 2 / math.sqrt(24)), 1, delta=.01)

    def test_closed_form(self):
        # failure seen first: the scale recalled from memory was 2/sqrt(3) too large. 0.2% separates them.
        for m in (.05, .2, .4, .55):
            w = r.wave(m, 1.)['rms']
            self.assertAlmostEqual(w / r.ripple_closed(m, 1.), 1, delta=.002)
            self.assertGreater(abs(w / (r.ripple_closed(m, 1.) * 2 / math.sqrt(3)) - 1), .1)

    def test_ripple_voltage(self):
        for m in (.05, .3, .55):
            self.assertAlmostEqual(r.wave(m, 1.)['vrms'] / r.vripple_closed(m, 1.), 1, delta=.002)

    def test_request_beyond_the_bus_is_refused(self):
        with self.assertRaises(ValueError): r.wave(.6, 1.)

    def test_switched_winding_agrees(self):
        # exact R-L-EMF solution against the volt-second one; 5% because the latter ignores resistance
        for k, f in (('M8325s', 15e3), ('EC4pole30', 30e3), ('mj5208', 15e3)):
            m = M[k]; c = r.cycle(m, f, m['rpm'], m['i_cont']); v = abs(r.vneed(m, m['rpm'], m['i_cont'])[0])
            w = 3 * m['r'] * (r.wave(v, m['bus'])['rms'] * m['bus'] / f / m['l'])**2
            self.assertAlmostEqual(c['ripple_w'] / w, 1, delta=.05, msg=k)

    def test_resistance_caps_ripple_when_it_is_large(self):
        # kept counterexample: 8Y at 24 kHz, R/L = 85,000/s, so wave() overstates copper heat, by a quarter.
        # The first report's table used wave() here (34 W for 27 W). Every ironless number now uses cycle().
        m = M['STM51-8Y']; c = r.cycle(m, 24e3, 5000, 3.3); v = abs(r.vneed(m, 5000, 3.3)[0])
        w = 3 * m['r'] * (r.wave(v, 48)['rms'] * 48 / 24e3 / m['l'])**2
        self.assertTrue(1.15 < w / c['ripple_w'] < 1.4, w / c['ripple_w'])

    def test_scaling(self):
        m = M['M8325s']; a, b = (r.motor_ripple(m, f, 6.) for f in (15e3, 60e3))
        self.assertAlmostEqual(a['cu_w'] / b['cu_w'], 16, 6); self.assertAlmostEqual(a['fe_max_w'], b['fe_max_w'], 9)
        c = r.motor_ripple(m, 15e3, 6., l_ext=m['l'])      # doubling L quarters both losses in the motor
        self.assertAlmostEqual(a['cu_w'] / c['cu_w'], 4, 6); self.assertAlmostEqual(a['fe_w'] / c['fe_w'], 4, 6)
        t = r.motor_ripple(r.rewind(m, 2), 15e3, 6.)       # twice the turns: 2^4 / 2^2 for copper
        self.assertAlmostEqual(a['cu_w'] / t['cu_w'], 4, 6)

    def test_agrees_with_odrive_engineers_simulation(self):
        # discourse.odriverobotics.com/t/14735, 27 and 31 Oct 2026. These are SIMULATION outputs by an ODrive engineer
        # "near top speed", 4,000 rpm on ODrive, 48 V, 24 kHz. Not a measurement: the first report said it was.
        for k, le, amps, watts in (('STM51-4Y', 0, 6, 40), ('STM51-8Y', 0, 2, 20), ('STM51-8Y', 30e-6, .8, 3), ('STM51-8Y', 50e-6, .6, 1.5)):
            m = M[k]; w = run.exact(m, 24e3, 4000, m['i_cont'], 48., le)
            self.assertAlmostEqual(w / watts, 1, delta=.25, msg=(k, le)); self.assertAlmostEqual(math.sqrt(w / 3 / m['r']) / amps, 1, delta=.12, msg=(k, le))


class Ironless(unittest.TestCase):
    def test_rating_is_the_catalogues(self):
        # Alva SlimTorq catalogue rev 1.0, p. 10: 0.094 N.m unmounted, motor constant 0.0418 N.m/sqrt(W): 5.06 W.
        # The first report used 25 W and so 2.2 times the maker's torque. 25 W x 12.5 C/W would be 312 C.
        for k in ('STM51-4Y', 'STM51-8Y'):
            m = M[k]; self.assertAlmostEqual(r.budget(m), (.094 / .0418)**2, delta=.06); self.assertAlmostEqual(m['kt'] * m['i_cont'], .094, delta=.0002)
            self.assertAlmostEqual(math.sqrt(m['mounted_w'] / r.budget(m)), 2.23, delta=.01)

    def test_100_khz_does_not_rescue_top_speed_on_that_rating(self):
        m = M['STM51-4Y']
        self.assertAlmostEqual(run.exact(m, 100e3, 10000, m['i_cont']), 6.2, delta=.2)       # above the 5.02 W budget
        self.assertEqual(run.torque(m, 100e3, 10000, r.budget(m)), 0.)
        self.assertAlmostEqual(run.torque(m, 200e3, 10000, r.budget(m)), .078, delta=.002)
        self.assertAlmostEqual(run.torque(m, 24e3, 10000, r.budget(m), l_ext=33e-6), .072, delta=.002)

    def test_drive_limits_are_applied(self):
        for d in ('ODrive S1', 'ODrive Pro'): self.assertFalse(stock('STM51-4Y', 10000, d)['runs']); self.assertFalse(stock('STM51-8Y', 5000, d, choke=True)['runs'])
        self.assertEqual(stock('STM51-4Y', 10000, 'Denali')['f_khz'], 100.)                  # 78.1% of the bus at 200 kHz is under the 84% wanted
        self.assertEqual(stock('STM51-4Y', 10000, 'Capitan')['f_khz'], 200.)
        self.assertGreater(stock('STM51-8Y', 5000, 'moteus gain 5')['nm_rated'], .02)        # refutes "no moteus setting reaches 5,000 rpm"
        for g in (5, 10, 20):
            for bus in (48., 54.): self.assertEqual(stock('STM51-4Y', 10000, f'moteus gain {g}', bus)['nm_rated'], 0.)

    def test_request_beyond_the_bus_is_refused(self):
        with self.assertRaises(ValueError): r.cycle(M['STM51-4Y'], 24e3, 12500, 3.)


class LoopDelay(unittest.TestCase):
    def test_no_delay_limit_by_hand(self):
        # sampled fast, at standstill: a plain first-order lag, 1 - 2 pi bw T per cycle (slower than the winding's own 1 - RT/L)
        self.assertAlmostEqual(r.loop_radius(1e-3, 1., 0., 1e-5, 1, 100.), 1 - 2 * math.pi * 100 * 1e-5, delta=1e-4)

    def test_hand_model_brackets_the_real_loop(self):
        # Failure found in review: inductors cure the heat at 10,000 rpm, but moteus's loop then runs away.
        for f, halves, good, bad in ((25e3, 1, 8000, 10000), (30e3, 2, 6000, 8000)):
            n = r.unstable_rpm(M['STM51-4Y'], f, halves, 33e-6); self.assertTrue(good < n <= bad, (f, n))
            row = {x['rpm']: x for x in FAST['rows'] if (x['drive'], x['carrier_hz'], x['choke'], x['unit']) == ('moteus c1', f, True, 'ideal')}
            self.assertAlmostEqual(row[good]['extra_heat_w'] / row[good]['open_loop_ripple_w'], 1, delta=.1)
            self.assertTrue(not row[bad]['live'] or row[bad]['extra_heat_w'] > 20 * row[bad]['open_loop_ripple_w'])

    def test_stored_units(self):
        for x in FAST['rows']:
            if not x['choke'] or x['rpm'] not in (4000, 10000): continue
            if x['drive'] == 'VESC 6' and x['rpm'] == 10000:              # withdrawn: these passed the line below only with half the maker's delay
                self.assertTrue(x['live']); self.assertTrue(.68 < x['iq'] / x['asked_iq'] < .76); self.assertGreater(x['told_iq'] / x['asked_iq'], .99)
                self.assertTrue(1.6 < x['heat_over_rated'] < 1.8); self.assertTrue(.043 < x['torque_at_rated_heat_nm'] < .051)
            elif 'VESC' in x['drive'] or x['rpm'] == 4000: self.assertTrue(x['live']); self.assertGreater(x['iq'] / x['asked_iq'], .9); self.assertLess(x['extra_heat_w'], 1.7)
            else: self.assertFalse(x['live'])


    def test_vesc_delay_is_the_makers(self):
        # Failure found: 25 us of calculation cannot meet a load point 16.7 us after the reading. The next one is at 33.3 us.
        half = 1e6 / 60e3; need = math.ceil(25 / half); self.assertEqual(need, 2)
        for name, lib, st, sh, opt in highspeed.SETS:
            if name == 'VESC 6': self.assertEqual(opt['latch_halves'], need)
        for o in vendor.SET[1][4]: self.assertEqual(o.get('latch_halves', 1), math.ceil(25 / (1e6 / o['f_zv'])))

    def test_held_voltage_by_hand(self):
        # steady turn, small angle: the held voltage V = E + R*I is wrong by a sawtooth of V*w*t, so the average current is off by V*w*T^2/12/L when the
        # voltage loads at the reading, and by half that the other way when it loads midway
        w = 4000 * math.pi / 30 * 18; e = .03168 / 27 * w + .385 * 2.967; t = 1 / 30e3; l = 37.475e-6
        for d, k in ((t, -1 / 12), (t / 2, 1 / 24)): self.assertAlmostEqual(highspeed.held_voltage(4000, d, t, l)[1] / (k * e * w * t * t / l), 1, delta=.03)
        z = FAST['hand_model_true_mean_q_d_a']['10000']; x = next(r_ for r_ in FAST['rows'] if (r_['drive'], r_['rpm'], r_['choke'], r_['unit']) == ('VESC 6', 10000, True, 'ideal'))
        self.assertAlmostEqual(z['delay_33_3us'][1], -1.07, delta=.01); self.assertLess(x['id'], 2 * z['delay_33_3us'][1])   # right sign, too small: the document says so
        self.assertFalse(FAST['vesc_10000_rpm_with_inductors_and_no_dead_time']['live'])


class Recheck(unittest.TestCase):
    D = json.loads((r.HERE / 'recheck.json').read_text())
    DOC = (TOP.parents[1] / 'docs/independent-commercial/CONTROLLERS.md').read_text()

    def test_noise_steps_by_hand(self):
        # one step is 3.3 V / 4096 / (0.5 mohm x 40) = 40.3 mA; the maker's figures were read at gain 20, 80.6 mA
        for x in self.D['noise']: self.assertAlmostEqual(x['noise_ma'], x['codes'] * 3300 / 4096 / .0005 / 40, delta=.01 * x['noise_ma'])
        z = json.loads((TOP / 'external/drives/noise.json').read_text())['boards']['n1']
        self.assertAlmostEqual(z['quiet']['equal_phase_codes'], 2.06, delta=.01); self.assertAlmostEqual(z['at_zero']['equal_phase_codes'], 2.93, delta=.01); self.assertAlmostEqual(.36 / .0805664, 4.47, delta=.01)
        # wander of a held shaft grows in step with noise once noise dominates
        for b, lo, hi in (('n1', 2.93, 5.86), ('x1', 4.47, 8.94)):
            for m in ('M83', 'mj5208'):
                w = {x['codes']: x['wander_still_ma'] for x in self.D['noise'] if (x['board'], x['motor']) == (b, m)}; self.assertAlmostEqual(w[hi] / w[lo], 2, delta=.12)

    def test_document_quotes_the_stored_corrections(self):
        n = {(x['board'], x['motor'], x['codes']): x['inside_wander'] for x in self.D['noise']}
        for m in ('mj5208', 'M83'):
            self.assertIn(f"| n1 on {m} | {n['n1', m, .6]} | {n['n1', m, 2.06]}, or {n['n1', m, 2.93]} near zero current | {max(n['n1', m, 4.12], n['n1', m, 5.86])} |", self.DOC)
            self.assertIn(f"| x1 on {m} | {n['x1', m, .6]} | {n['x1', m, 4.47]} | {n['x1', m, 8.94]} |", self.DOC)
        self.assertEqual([x['passed'] for x in self.D['steps'] if x['motor'] == 'mj5208'], [6] * 8)
        self.assertEqual([x['passed'] for x in self.D['steps'] if x['motor'] == 'P'], [6, 6, 3, 2, 0, 6, 2, 0])
        v = {(x['board'], x['motor'], x['duty_loads_after'][:4]): x for x in self.D['vesc']}
        for name, b, m in (('VESC 6 on mj5208', 'vesc6', 'mj5208'), ('VESC 6 on M83', 'vesc6', 'M83'), ('VESC EDU on mj5208', 'edu', 'mj5208')):
            a, z = v[b, m, '16.7'], v[b, m, '33.3']; q = lambda k, f=',.0f': f'{a[k]:{f}} to {z[k]:{f}}'
            row = f"| {name} | {q('response_loaded_hz')} Hz | {a['lowest_margin_deg']:.0f} to {z['lowest_margin_deg']:.0f}° | {q('first_reaction_us')} µs | {z['dynamics_ok']} of 4, unchanged |"
            self.assertEqual(a['dynamics_ok'], z['dynamics_ok']); self.assertIn(row, self.DOC)

    def test_longer_delay_costs_margin_by_hand(self):
        # 16.7 us more between reading and duty turns the crossover tone by 360 x fc x 16.7 us. fc is about 1.5 kHz: 9 degrees
        v = {(x['board'], x['motor'], x['duty_loads_after'][:4]): x['lowest_margin_deg'] for x in self.D['vesc']}
        for b, m in (('vesc6', 'mj5208'), ('vesc6', 'M83'), ('edu', 'mj5208')): self.assertAlmostEqual(v[b, m, '16.7'] - v[b, m, '33.3'], 360 * 1500 / 60e3, delta=1.)


class Losses(unittest.TestCase):
    def test_core_resistance(self):
        # MAD 8318 at 10 turn/s: 2 pi x .001829 x 100 = 1.149 W; EMF peak 2 pi x 210 x .0692/31.5 = 2.899 V
        self.assertAlmostEqual(r.core_resistance(M['MAD8318']), 1.5 * 2.899**2 / 1.149, delta=.03)

    def test_skin_factor(self):
        self.assertAlmostEqual(r.skin(100.), 1, delta=.001)
        self.assertAlmostEqual(r.skin(1e8) / r.skin(4e8), 2, delta=.02)     # high rates: 1/sqrt(f)

    def test_core_trend_against_published_rings(self):
        # Tornello 2024, read off plots. Our method must not overstate, and must be within 2.3x.
        for k in list(RES['iron_check'])[:2]:
            for q in RES['iron_check'][k]['measured_over_predicted']: self.assertTrue(1 < q < 2.3, (k, q))

    def test_drive_loss_is_the_makers_code(self):
        # compiles the vendor header unchanged and compares; includes a 100 kHz point, outside the maker's fitted range
        with tempfile.TemporaryDirectory(dir=TOP / 'build') as d:
            subprocess.run([shutil.which('g++'), '-std=c++20', '-O1', '-I', str(TOP / 'vendor/moteus'), '-I', str(TOP / 'vendor/mjlib'),
                            str(r.HERE / 'fet_check.cc'), '-o', d + '/f'], check=True)
            for b in ('c1', 'n1', 'x1'):
                for f, i, t in ((15e3, 10, 100), (60e3, 20, 25), (100e3, 30, 100)):
                    on, w = subprocess.run([d + '/f', b, str(f), '37.8', str(i), str(t)], capture_output=True, text=True, check=True).stdout.split()
                    self.assertEqual(on, '1'); self.assertAlmostEqual(sum(r.drive_loss(b, f, 37.8, i, t)) / float(w), 1, 5)

    def test_drive_model_is_the_lower_of_the_makers_two(self):
        for x in RES['drive_check']: self.assertTrue(.55 < x['model_w'] / x['table_w'] < .9, x)


class Sampling(unittest.TestCase):
    def test_timing_error(self):
        # H, 192 rad/s: 1344 rad/s electrical x 7.619 mWb / 16 uH = 640 A/ms; 100 ns is 64 mA at any switching rate
        self.assertAlmostEqual(r.timing_error(M['H'], 192 * 30 / math.pi), .0640, delta=.0002)

    def test_centre_sample_error_falls_as_rate_squared(self):
        m = M['M8325s']; e = [(lambda c: c['sampled_iq'] - c['iq'])(r.cycle(m, f, 917, 40)) for f in (15e3, 60e3)]
        self.assertAlmostEqual(e[0] / e[1], 16, delta=1.5); self.assertAlmostEqual(e[0], -.018, delta=.002)

    def test_usable_bus(self):
        self.assertAlmostEqual(r.max_ratio(15e3), .91); self.assertAlmostEqual(r.max_ratio(60e3), .64)
        self.assertAlmostEqual(r.max_ratio(60e3, 10), .76); self.assertAlmostEqual(r.max_ratio(60e3, 5), .82)


class Stored(unittest.TestCase):
    def test_table_matches_code(self):
        for k, f, c in (('M8325s', 15e3, 'work'), ('MAD8318', 60e3, 'work'), ('EC4pole30', 30e3, 'work')):
            g = next(x for x in RES['grid'] if (x['motor'], x['case'], x['f_khz']) == (k, c, f / 1e3))
            p = run.point(M[k], f, M[k]['rpm'])
            for n in ('i_rms', 'cu_w', 'fe_w', 'drive_sw_w', 'torque_left_mid'): self.assertAlmostEqual(g[n], p[n], 9)

    def test_ironless_table_matches_code(self):
        d = stock('STM51-4Y', 10000, 'moteus gain 10'); e = run.stock(M['STM51-4Y'], 10000, 'moteus gain 10', 48.)
        self.assertEqual(d['f_khz'], 38.); self.assertAlmostEqual(d['ripple_w'], e['ripple_w'], 9)

    def test_best_rate_range(self):
        # the first report's "11-20 kHz" was one drive size, full current and our lower iron estimate
        b = RES['best']; k = lambda **q: [x['khz'] for x in b if all(x[a] == v for a, v in q.items())]
        self.assertEqual((min(k(load=1., iron=1)), max(k(load=1., iron=1))), (11., 22.)); self.assertEqual((min(k(load=1., iron=2)), max(k(load=1., iron=2))), (21., 33.))
        self.assertEqual((min(k(load=.5, iron=1)), max(k(load=.5, iron=1))), (17., 33.)); self.assertEqual((min(k(load=.5, iron=2)), max(k(load=.5, iron=2))), (28., 50.))
        self.assertLess(max(x['extra_w']['24'] for x in b), 3); self.assertLess(max(x['extra_w']['30'] for x in b if x['khz'] > 30), 1.3)

    def test_drag_changes_the_message(self):
        g = RES['rate_gain']['MAD8318']                                                      # 27 of 36 W goes in drag at 1,500 rpm
        self.assertAlmostEqual(r.base_iron(M['MAD8318'], 1500), 27.2, delta=.3)              # 2 pi 25 (.1272 + .001829 x 25)
        self.assertEqual(g['30 kHz']['nm_with_drag'], 0.); self.assertAlmostEqual(g['100 kHz']['nm_with_drag'] / g['60 kHz']['nm_with_drag'], 1.57, delta=.02)
        self.assertLess(g['100 kHz']['nm'] / g['60 kHz']['nm'], 1.04)


@unittest.skipUnless((TOP / 'build/moteus/libmoteus_x1.so').exists(), 'run adapters/moteus/build.sh')
class RealLoop(unittest.TestCase):
    def test_makers_loop_makes_the_same_ripple(self):
        # moteus x1 control code on the bench, motor H, 20 A, 96 rad/s: heat above that of the mean current
        m = M['H']; v = abs(r.vneed(m, 96 * 30 / math.pi, 20., r=.044)[0])
        for f in (15e3, 30e3):
            x = bm.run(bm.case('libmoteus_x1', 'H', speed=96., iq=20., duration=.2, more={
                'options': {'pwm_hz': f}, 'sense': {'noise_codes': 0}, 'encoder': {'cpr': 1 << 20}, 'windows': [{'t0': .08, 't1': .18}]}))
            self.assertTrue(x.ok, x.err); w = x.win()
            got = 1.5 * .039 * (w['i2'] - w['iq']**2 - w['id']**2)
            self.assertAlmostEqual(got / (3 * .039 * (r.wave(v, 42)['rms'] * 42 / f / 16e-6)**2), 1, delta=.08)

    @unittest.skipUnless((TOP / 'build/moteus/libmoteus.so').exists(), 'run adapters/moteus/build.sh')
    def test_moteus_runs_away_with_inductors_at_3000_hz(self):
        a = ('libmoteus', 'moteus_c1', .002, {'pwm_hz': 25e3, 'csa_gain': 10}, 33e-6)
        self.assertTrue(highspeed.one(*a, 8000)['live']); x = highspeed.one(*a, 10000); self.assertFalse(x['live']); self.assertEqual(x['fault'], 51)

    @unittest.skipUnless(highspeed.VESC.exists(), 'run studies/ripple/build_vesc.sh')
    def test_vesc_stays_on_but_loses_torque_with_inductors_at_3000_hz(self):
        a = (str(highspeed.VESC), 'vesc6', .0005, {'f_zv': 60e3, 'latch_halves': 2})
        x = highspeed.one(*a, 33e-6, 10000); self.assertTrue(x['live']); self.assertAlmostEqual(x['iq'], 2.17, delta=.05); self.assertAlmostEqual(x['id'], -2.73, delta=.05)
        x = highspeed.one(*a[:3], {'f_zv': 60e3}, 33e-6, 10000); self.assertAlmostEqual(x['iq'], 2.79, delta=.05)      # the delay we used first
        self.assertFalse(highspeed.one(*a, 0., 10000)['live'])                               # bare winding: over-current trip


if __name__ == '__main__': unittest.main()
