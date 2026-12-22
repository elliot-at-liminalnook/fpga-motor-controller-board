"""Hand calculations and failure cases for the moteus adapter. SPDX-License-Identifier: MIT
Needs adapters/moteus/build.sh. Controller code is the vendor's; the motor is simulated."""
import json, math, unittest
from pathlib import Path
import sys
TOP = Path(__file__).resolve().parents[1]
RE = json.loads((TOP / 'adapters/moteus/recheck.json').read_text())
README = (TOP / 'adapters/moteus/README.md').read_text()
sys.path.insert(0, str(TOP / 'adapters' / 'moteus'))
import characterise as ch
from characterise import bm, Direct, BOARDS, LSB, TAU


def live(d):
    d.command('current'); d.step(1500); return d


@unittest.skipUnless((TOP / 'build/moteus/libmoteus.so').exists(), 'run adapters/moteus/build.sh')
class Moteus(unittest.TestCase):
    def test_board_constants(self):
        for b, pwm, latch, duty in (('c1', 30000, 2, .91), ('n1', 20000, 1, .94), ('x1', 15000, 1, .955)):
            x = Direct(b).b   # largest duty by hand: 1 - 1.5 us amplifier settling / half period
            self.assertEqual((x.pwm_hz, x.latch_halves, x.control_halves), (pwm, latch, 2)); self.assertAlmostEqual(x.max_duty, duty, 9)
        self.assertAlmostEqual(LSB['c1'], .020142, 6); self.assertAlmostEqual(LSB['n1'], .080566, 6)

    def test_codes_become_amperes_in_the_right_phase(self):
        # +30 codes on U, -15 on V and W at electrical angle 0 is a pure d current of 30 codes
        d = live(Direct('c1')); d.codes(2078, 2033, 2033); t = d.step()
        self.assertAlmostEqual(t.id_a, 30 * LSB['c1'], 3); self.assertAlmostEqual(t.iq_a, 0, 3)
        d.codes(2048, 2078, 2018); t = d.step()          # +V, -W at angle 0 is +q: 2/sqrt(3) x 30 codes
        self.assertAlmostEqual(t.iq_a, 30 * LSB['c1'] * 2 / math.sqrt(3), 3); self.assertAlmostEqual(t.id_a, 0, 3)

    def test_offset_calibration_truncates(self):
        # U sits at 2048.75 codes. The vendor stores a whole number, so 0.75 code stays: d = 2/3 x 0.75 code
        d = Direct('c1'); d.command('current'); s = []
        for k in range(3000):
            d.codes(2049 if k % 4 else 2048, 2048, 2048); t = d.step()
            if k >= 2000: s.append(t.id_a)
        self.assertAlmostEqual(sum(s) / len(s), 2 / 3 * .75 * LSB['c1'], 4)

    def test_loop_gain_crosses_at_the_configured_bandwidth(self):
        r = bm.bandwidth(BOARDS['c1'], 'mj5208', 3., amp=1., freqs=(100, 200, 300, 450), more={'config': {'current_bw_hz': 200}})
        self.assertAlmostEqual(r['crossover_hz'] / 200, 1, delta=.05)
        # 200 Hz integrator-shaped loop, delay 2 half periods + half a hold = 50 us: 90 - 3.6 degrees
        self.assertAlmostEqual(r['phase_margin_deg'], 86.4, delta=2)

    def test_tool_ceiling_is_one_thirtieth_of_control_rate(self):
        r = bm.bandwidth(BOARDS['n1'], 'mj5208', 3., amp=1., freqs=(300, 450, 600, 800, 1000), more={'config': {'current_bw_hz': 5000}})
        self.assertAlmostEqual(r['crossover_hz'] / (20000 / 30), 1, delta=.06)

    def test_noise_reaches_current_as_calculated(self):
        # white phase noise s: q noise s*sqrt(2/3); 10-100 Hz holds 90 of 10,000 Hz; the loop follows it there
        r = bm.current(BOARDS['n1'], 'mj5208', 0., settle=.06, more={'sense': {'noise_codes': 4.47}, 'windows': [{'t0': .06, 't1': .16}]})
        hand = 4.47 * LSB['n1'] * math.sqrt(2 / 3) * math.sqrt(90 / 10000)
        self.assertAlmostEqual(r['band_a'] / hand, 1, delta=.45)   # one 100 ms window holds only ~10 independent bins

    def test_speed_estimate_is_a_quarter_of_the_filter_setting(self):
        for hz in (200, 1000):       # w_n = 2 pi f / 2.48; critically damped speed output is 3 dB down at 0.6436 w_n
            d = Direct('c1', {'motor_position.sources.0.pll_filter_hz': hz}); f = .6436 * hz / 2.48; a = b = 0; n = int(8 / hz / d.dt); m = round(4 / f / d.dt)
            for k in range(n + m):
                x = TAU * f * k * d.dt; d.angle(.5 + .01 * math.sin(x)); v = d.step().vel_rad_s / TAU
                if k >= n: a += v * math.sin(x); b += v * math.cos(x)
            self.assertAlmostEqual(2 * math.hypot(a, b) / m / (.01 * TAU * f), .7071, delta=.03)

    def test_settings_survive_a_second_init(self):
        # failure seen: the second device in a process silently ran on tool defaults, or aborted
        for hz in (100, 1000):
            d = Direct('c1', {'motor_position.sources.0.pll_filter_hz': hz})
            for k in range(60): d.angle(.5 + .001 * k * d.dt * 1000); v = d.step().vel_rad_s
            (self.assertLess if hz == 100 else self.assertGreater)(v / TAU, .5)

    def test_wiring_and_encoder_direction(self):
        for sign in (1, -1):
            for swap in (0, 1):
                r = bm.current(BOARDS['c1'], 'mj5208', 2., 20., more={'encoder': {'sign': sign, 'mount_rad': .4}, 'wiring': {'swap_vw': swap}})
                self.assertTrue(r['live']); self.assertAlmostEqual(r['iq'], 2, delta=.01); self.assertGreater(r['torque_nm'], .05)

    def test_virtual_spring(self):
        rows = [bm.run(bm.case(BOARDS['c1'], 'mj5208', free=True, duration=.5, more={'commands': [{'t': 0, 'mode': 'impedance', 'kp_nm_rad': 5, 'kd_nm_s_rad': .03}],
                'faults': [{'t': .1, 'type': 'ext_torque', 'value': q}]}))['theta_end'] for q in (.05, .15)]
        self.assertAlmostEqual(.1 / (rows[1] - rows[0]) / 5, 1, delta=.03)

    def lost(self, cmd, opt=None, kind='host_loss'):
        return bm.run(bm.case(BOARDS['c1'], 'mj5208', free=True, duration=.6, more={'commands': [{'t': 0, **cmd}], 'options': opt or {}, 'faults': [{'t': .3, 'type': kind}],
                      'mech': {'rotor_j': 1e-4, 'friction': {'viscous': 1e-4}}, 'config': {'watchdog_s': .02}}))

    def test_current_mode_has_no_watchdog(self):
        r = self.lost({'mode': 'current', 'iq_a': 2.}); self.assertIsNone(r['disabled_t']); self.assertGreater(r['speed_end'], 200)

    def test_default_timeout_coasts_after_the_documented_torque_command(self):
        # zero-velocity timeout reuses the command's kd_scale (bldc_servo_control.h:1274), and that recipe sends 0
        coast = self.lost({'mode': 'torque', 'torque_nm': .0546}); self.assertGreater(coast['speed_end'], 90)
        self.assertLess(abs(self.lost({'mode': 'torque', 'torque_nm': .0546}, {'servo.timeout_mode': 15})['speed_end']), 2)
        self.assertLess(abs(self.lost({'mode': 'velocity', 'vel_rad_s': 40.})['speed_end']), .1)

    def test_frozen_encoder_needs_an_optional_limit(self):
        spin = {'mode': 'velocity', 'vel_rad_s': 40.}
        self.assertEqual(self.lost(spin, kind='enc_freeze')['tele_fault'], 0)
        self.assertEqual(self.lost(spin, {'servo.fault_velocity_error': 3}, 'enc_freeze')['tele_fault'], 50)
        r = self.lost(spin, kind='enc_drop'); self.assertEqual(r['tele_fault'], 43); self.assertAlmostEqual(r['tele_fault_t'] - .3, .2, delta=.002)

    def test_encoder_limits_do_nothing_in_current_mode(self):
        # correction: we once wrote that two settings caught every moving-encoder fault. Both checks sit in the position routine.
        both = {'servo.fault_position_error': .05, 'servo.fault_velocity_error': 3}
        self.assertEqual(self.lost({'mode': 'velocity', 'vel_rad_s': 40.}, both, 'enc_freeze')['tele_fault'], 50)
        self.assertEqual(self.lost({'mode': 'current', 'iq_a': 2.}, both, 'enc_freeze')['tele_fault'], 0)

    def test_dead_current_channel_triples_the_current(self):
        # U reads zero: the loop sees q x 1/3 at the worst angle, so it drives 3 times the request. Hand 15 A for 5 A; half reading 1.5 times.
        for g, k in ((0, 3), (.5, 1.5)):
            r = bm.run(bm.case(BOARDS['c1'], 'mj5208', duration=.6, more={'commands': [{'t': 0, 'mode': 'current', 'iq_a': 5}], 'faults': [{'t': .3, 'type': 'gain_step', 'ch': 0, 'value': g}], 'mech': {'speed_rad_s': 5.}}), trace=True)
            self.assertAlmostEqual(max(map(math.hypot, r.tr['id'], r.tr['iq'])), 5 * k, delta=.3); self.assertEqual(r['tele_fault'], 0)

    def test_hang_leaves_the_last_duty_on(self):
        # frozen voltage over resistance: (w ke + i R) / R, i from the 0.1 Nm load. No fault, bridge stays on.
        w = 10 * TAU; kt = .0273026; R = .052; hand = (w * kt / 1.5 + (.1 + 1e-4 * w) / kt * R) / R
        r = bm.run(bm.case(BOARDS['c1'], 'mj5208', duration=.6, more={'commands': [{'t': 0, 'mode': 'velocity', 'vel_rad_s': w}], 'faults': [{'t': .3, 'type': 'hang'}], 'config': {'watchdog_s': .02},
                   'mech': {'mode': 'free', 'rotor_j': 1e-4, 'friction': {'viscous': 1e-4}, 'load': {'torque_nm': -.1}}}), trace=True)
        end = [math.hypot(a, b) for a, b in zip(r.tr['id'][-200:], r.tr['iq'][-200:])]
        self.assertAlmostEqual(sum(end) / 200, hand, delta=.7); self.assertIsNone(r['disabled_t'])

    def test_current_slew_limit_holds_down_large_swings(self):
        # correction: we blamed a flat curve. A tone of A amperes needs 2 pi f A; 5 A at 1000 Hz asks 31,400 A/s against a 10,000 A/s default.
        gain = [bm.bandwidth(BOARDS['n1'], 'mj5208', 6., amp=5., span=.08, settle=.04, freqs=(400, 1000), more={'config': {'current_bw_hz': 1e9}, 'options': o})['bw_3db_hz'] for o in ({}, {'servo.max_current_desired_rate': 0})]
        self.assertGreater(gain[0], 10000 / (TAU * 5)); self.assertLess(gain[0], 800); self.assertFalse(gain[1] and gain[1] < 1000)

    def test_shorter_current_mode_delay(self):
        # one half period less: phase margin rises by 360 x crossover / 60 kHz = 6.2 degrees; raw current mode at this commit makes the 2833-cycle load point
        d = RE['delay']['c1, 1000 Hz, 1.0 A swing, duty after one half period']; s = RE['slew']['c1, 1.0 A swing on 3 A, limit on']
        self.assertAlmostEqual(d['phase_margin_deg'] - s['phase_margin_deg'], 360 * s['crossover_hz'] / 60000, delta=.5)
        half = RE['images']['half period at 30 kHz']; self.assertLess(RE['images']['c1, pinned, current mode'][1], half)
        self.assertGreater(RE['images']['c1, release 1.2.1, current mode'][0] - 105, half); self.assertGreater(RE['images']['c1, pinned, position mode'][0] - 105, half)

    def test_wander_at_measured_noise_by_hand(self):
        for b, codes, half in (('n1', 2.06, 10000), ('n1', 2.93, 10000), ('x1', 4.47, 7500), ('c1', 2.06, 15000)):
            x = RE['noise'][f'{b}, {codes:.2f} codes']; hand = 1e3 * codes * LSB[b] * math.sqrt(2 / 3 * 90 / half)
            self.assertAlmostEqual(x['wander_ma'] / hand, 1, delta=.12, msg=b); self.assertEqual(x['units'], 24)

    def test_headline_uses_measured_noise(self):
        # correction: the page led with an assumed 0.6 code. The n1 plot shows 2.06 to 2.93; at that level 5 mA steps fail.
        rows = [r for r in json.loads((TOP / 'external/drives/replay.json').read_text()) if r['step_a'] == .005 and r['noise_codes'] > 1]
        n1 = [r for r in rows if r['board'] == 'n1']; x1 = [r for r in rows if r['board'] == 'x1']
        self.assertEqual((sum(r['passed'] for r in n1), sum(r['units'] for r in n1)), (1, 24)); self.assertEqual((sum(r['passed'] for r in x1), sum(r['units'] for r in x1)), (0, 6))
        c1 = [p for k, v in json.loads((TOP / 'evidence/moteus/increments_c1.json').read_text()).items() if k.endswith('step 5 mA') for p in v['passed']]
        self.assertEqual((sum(c1) + sum(r['passed'] for r in RE['steps'].values()), len(c1) + sum(r['of'] for r in RE['steps'].values())), (21, 24))
        head = README.split('Nothing here was measured')[0]
        for t in ('n1 passed 1 of 24 trials', 'x1 passed 0 of 6', 'passed 21 of 24', 'Nobody has published c1'): self.assertIn(t, ' '.join(head.split()))
        self.assertNotIn('0.6 code', head)

    def test_hard_faults(self):
        for code, act in ((33, lambda d: d.option('driver_fault', 1)), (34, lambda d: d.volts(55)), (40, lambda d: d.volts(3.5))):
            d = live(Direct('c1')); self.assertEqual(d.out.enable, 1); act(d); self.assertEqual(d.step(2).fault, code); d.step(400); self.assertEqual(d.out.enable, 0); d.option('driver_fault', 0)
        d = Direct('c1'); d.codes(2300, 2048, 2048); self.assertEqual(live(d).t.fault, 32)

    def test_cogging_table_is_position_family_only(self):
        d = Direct('c1', {'motor.cogging_dq_scale': .01, **{f'motor.cogging_dq_comp.{i}': 50 for i in range(1024)}})
        d.command('torque'); d.step(1500); self.assertAlmostEqual(float(d.note['cog'].rstrip('A')), .5, 3)
        d.command('stop'); d.step(600); d.command('current'); d.step(1500); self.assertEqual(float(d.note['cog'].rstrip('A')), 0)

    def test_exploration_uses_development_units_only(self):
        # failure seen: a fallback silently picked the confirmation stream
        self.assertEqual(ch.unit(3, 'c1'), bm.device('development', 3, 3.3 / .04)); self.assertNotEqual(ch.unit(3, 'c1'), bm.device('selection', 3, 3.3 / .04))

    def test_refusals(self):
        d = Direct('c1'); self.assertEqual(d.option('nonsense', 1), -1); self.assertEqual(d.option('servo.no_such_key', 1), -1)
        self.assertNotEqual(Direct('c1', vbus_nominal=60).rc, 0); d.option('clear_settings', 0)


if __name__ == '__main__':
    unittest.main()
