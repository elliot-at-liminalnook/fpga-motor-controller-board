"""Protection owned by the harness, interface rules, gears and saturation. SPDX-License-Identifier: MIT
Each test states its hand calculation. OUR SIMULATION, no measurements."""
import json
import math
import subprocess as sp
import unittest
import numpy as np
from bench import bm
from tests.test_bench_node import mutant

J = 3.125e-4


def setUpModule():
    bm.build()


def go(more, *, iq=10, speed=20, duration=.06, exe=None, trace=True, **kw):
    return bm.run(bm.case('smoke', 'H', iq=iq, speed=speed, duration=duration, more=more, **kw), trace=trace, exe=exe)


class CutOff(unittest.TestCase):
    def test_ext_off_overrides_a_hung_controller(self):
        # Frozen controller, gates forced off 4 ms after the request. Current dies: L i / (V + 2 Vf) is a few us.
        r = go({'faults': [{'t': .03, 'type': 'hang'}, {'t': .03, 'type': 'ext_off', 'delay_s': .004}]})
        self.assertAlmostEqual(r['ext_off_t'], .034, delta=2e-5)
        self.assertIsNone(r['disabled_t'])  # the controller never did it
        self.assertEqual(r['gates_off_t'], r['ext_off_t'])
        self.assertGreater(abs(r.tr['iq'][r.tr['t'] < .0339][-1]), 1)
        self.assertLess(np.abs(r.tr['iq'][r.tr['t'] > .0342]).max(), 1e-9)

    def test_ext_off_does_not_stop_a_generating_motor(self):
        # Above V + 2 Vf line EMF the diodes conduct with every gate off. 1.03 x that speed still brakes.
        w = 1.03 * (42 + 1.6) / (math.sqrt(3) * .08 / 1.5)
        r = go({'faults': [{'t': .01, 'type': 'ext_off'}], 'bus': {'stiff': True}, 'windows': [{'t0': .03, 't1': .05}]}, speed=w, iq=0)
        self.assertLess(r.win()['torque'], -1e-3)

    def test_planted_cut_off_bugs(self):
        # 1: the controller's later edges reach the gates again. 2: the source is never disconnected.
        exe = mutant('cut-off-leaks', 'if (!en || sto) continue;', 'if (!en) continue;')
        r = go({'faults': [{'t': .03, 'type': 'ext_off'}]}, exe=exe)
        self.assertGreater(np.abs(r.tr['iq'][r.tr['t'] > .035]).max(), 1)
        exe = mutant('supply-stays', 'P.bus.open = true; if (local_c', 'if (local_c')
        v = [go({'faults': [{'t': .03, 'type': 'supply_cut'}]}, speed=96, exe=e).tr['vbus'][-1] for e in (None, exe)]
        self.assertGreater(v[1] - v[0], 2)  # 84 W for 30 ms from 1 mF empties it

    def test_ext_off_release(self):
        r = go({'faults': [{'t': .02, 'until': .03, 'type': 'ext_off'}]})
        self.assertLess(np.abs(r.tr['iq'][(r.tr['t'] > .021) & (r.tr['t'] < .0299)]).max(), 1e-9)
        self.assertAlmostEqual(r.tr['iq'][-1], 10, delta=.3)

    def test_supply_cut_leaves_local_capacitance(self):
        # Rotor at 96 rad/s driven from outside, -10 A: the motor charges what is left. Power balance:
        # C dV^2/2 = -(T w + 1.5 R i^2) t, with 200 uF left of 1 mF.
        r = go({'faults': [{'t': .03, 'type': 'supply_cut'}], 'bus': {'local_c_f': 2e-4}}, iq=-10, speed=96, duration=.032)
        k = r.tr['t'] >= .0301
        e = -np.sum(r.tr['torque'][k] * r.tr['w'][k] + 1.5 * .044 * (r.tr['iq'][k]**2 + r.tr['id'][k]**2)) / 30000
        v0, v1 = r.tr['vbus'][k][0], r.tr['vbus'][-1]
        self.assertAlmostEqual(.5 * 2e-4 * (v1**2 - v0**2) / e, 1, delta=.05)
        self.assertLess(abs(r['energy']['bus_residual_j']), 2e-3)

    def test_brake(self):
        # Coasting rotor, 0.05 N.m brake engages after 10 ms: travel = w0 td + J w0^2 / 2 T.
        c = bm.case('smoke', 'H', free=True, speed=20, duration=.25, more={'mech': {'brake': {'torque_nm': .05}}, 'faults': [{'t': .02, 'type': 'ext_brake', 'delay_s': .01}]})
        r = bm.run(c)
        self.assertAlmostEqual(r['brake_t'], .03, delta=2e-5)
        self.assertAlmostEqual(r['theta_end'], 20 * .03 + J * 400 / .1, delta=.02)

    def test_output_brake_holds_through_the_gear(self):
        # 5 N.m on the output, 8 N.m brake at the output: it holds. A 4 N.m brake does not.
        for T, holds in ((8, True), (4, False)):
            m = bm.merge(bm.joint('planetary', .05, load_nm=5., rotor_j=J), {'mech': {'brake': {'torque_nm': T, 'side': 'output'}}, 'faults': [{'t': 0, 'type': 'ext_brake'}]})
            r = bm.run(bm.case('smoke', 'H', free=True, duration=.4, more=m))
            self.assertTrue(r.ok, r.err)
            self.assertEqual(abs(r['theta_out_end']) < .02, holds)


class Clamp(unittest.TestCase):
    REGEN = {'bus': {'refuse_regen': True, 'c_f': 1e-3, 'clamp': {'on_v': 48, 'off_v': 46, 'r_ohm': 2., 'delay_s': 2e-4}}}

    def test_threshold_hysteresis_energy(self):
        r = go(self.REGEN, iq=-10, speed=96, duration=.1)
        k = r['clamp']
        # P returned = -(T w + 1.5 R i^2) = 70 W; the resistor takes 1150 W, so it cycles.
        self.assertGreater(k['count'], 5)
        self.assertAlmostEqual(k['peak_w'], r['vbus_max']**2 / 2, delta=1)
        # Overshoot past 48 V in 200 us of reaction: P t / (C V) = 0.3 V.
        P = -np.mean(r.tr['torque'][-500:] * r.tr['w'][-500:] + 1.5 * .044 * r.tr['iq'][-500:]**2)
        self.assertAlmostEqual(r['vbus_max'], 48 + P * 2e-4 / (1e-3 * 48), delta=.05)
        # The same 200 us at switch-off lets it fall below 46 V, until the 42 V source holds it. On time per cycle, with
        # x = V^2 decaying to P r with time constant r C / 2: 1 ms x ln((48.3^2 - 2P) / (42^2 - 2P)) = 0.30 ms.
        self.assertAlmostEqual(r.tr['vbus'][r.tr['t'] > .05].min(), 42, delta=.2)
        self.assertAlmostEqual(k['on_s'] / k['count'] / (1e-3 * math.log((48.29**2 - 2 * P) / (42**2 - 2 * P))), 1, delta=.05)
        self.assertLess(abs(r['energy']['bus_residual_j']), 1e-4)

    def test_no_clamp_overshoots(self):
        r = go({'bus': {'refuse_regen': True}}, iq=-10, speed=96, duration=.1)
        self.assertGreater(r['vbus_max'], 60)

    def test_planted_missing_delay(self):
        exe = mutant('clamp-delay', 't - u * h + cl.delay', 't - u * h')
        a, b = (go(self.REGEN, iq=-10, speed=96, duration=.1, exe=e)['vbus_max'] for e in (None, exe))
        self.assertGreater(a - b, .2)


class Supervisor(unittest.TestCase):
    RULE = {'signal': 'speed', 'above': 30, 'action': 'ext_off', 'delay_s': 1e-3}

    def runaway(self, sup, **more):
        # Hung output, free rotor pushed by 0.5 N.m: speed = 0.5 t / J, 30 rad/s after 18.75 ms.
        return go({'faults': [{'t': 0, 'type': 'hang'}, {'t': .01, 'type': 'ext_torque', 'value': .5}], 'supervisor': {'rate_hz': 1000, 'speed_window_s': 2e-3, 'encoder': {'cpr': 16384}, **sup}, **more}, iq=None, speed=0, free=True, duration=.05)

    def test_speed_rule_time(self):
        # Mean speed over 2 ms lags 1 ms; one evaluation period; 1 ms action delay: 0.01 + 0.01875 + 1..2 ms + 1 ms.
        r = self.runaway({'rules': [self.RULE]})
        self.assertAlmostEqual(r['ext_off_t'], .01 + 30 * J / .5 + .0025, delta=.0008)
        self.assertAlmostEqual(r['supervisor']['rule_fired_t'][0] + 1e-3, r['ext_off_t'], delta=1e-9)

    def test_shared_object_does_the_same(self):
        so = bm.OUT / 'sup.so'
        sp.run(['gcc', '-shared', '-fPIC', '-O2', f'-I{bm.HERE}', str(bm.TOP / 'tests/bench_sup.c'), '-o', str(so)], check=True)
        a, b = self.runaway({'rules': [self.RULE]}), self.runaway({'so': str(so)})
        self.assertTrue(b.ok, b.err)
        self.assertAlmostEqual(a['ext_off_t'], b['ext_off_t'], delta=1e-9)

    def test_heartbeat_catches_a_hang_but_not_a_frozen_encoder(self):
        s = {'supervisor': {'rate_hz': 2000, 'rules': [{'signal': 'heartbeat_age_s', 'above': 5e-3, 'action': 'ext_off'}]}}
        r = go({'faults': [{'t': .03, 'type': 'hang'}], **s})
        self.assertAlmostEqual(r['ext_off_t'], .0355, delta=6e-4)
        self.assertIsNone(go({'faults': [{'t': .03, 'type': 'enc_freeze'}], **s})['ext_off_t'])

    def test_bus_and_supply_rules(self):
        reg = {'bus': {'refuse_regen': True}, 'supervisor': {'rate_hz': 1e4, 'rules': [{'signal': 'vbus', 'above': 50, 'action': 'ext_off'}]}}
        r = go(reg, iq=-10, speed=96)
        self.assertLess(r['vbus_max'], 50.3)
        # Supply current at 10 A, 96 rad/s: (0.8 x 96 + 1.5 x 0.044 x 100) / 42 = 1.99 A.
        for lim, cut in ((1.9, True), (2.1, False)):
            r = go({'supervisor': {'t0': .02, 'rules': [{'signal': 'supply_a', 'above': lim, 'for_s': 5e-3, 'action': 'supply_cut'}]}}, speed=96)
            self.assertEqual(r['supply_cut_t'] is not None, cut, lim)

    def test_planted_rule_bug(self):
        exe = mutant('rule-delay', 'request(u.act, t + u.delay)', 'request(u.act, t)')
        a = self.runaway({'rules': [self.RULE]})['ext_off_t']
        r = go({'faults': [{'t': 0, 'type': 'hang'}, {'t': .01, 'type': 'ext_torque', 'value': .5}], 'supervisor': {'rate_hz': 1000, 'speed_window_s': 2e-3, 'rules': [self.RULE]}}, iq=None, speed=0, free=True, duration=.05, exe=exe)
        self.assertAlmostEqual(a - r['ext_off_t'], 1e-3, delta=1e-6)

    def test_own_encoder_can_fail(self):
        # A frozen supervisor encoder reads zero speed: no trip.
        r = go({'faults': [{'t': 0, 'type': 'hang'}, {'t': .01, 'type': 'ext_torque', 'value': .5}, {'t': .005, 'type': 'sup_enc_freeze'}], 'supervisor': {'rules': [self.RULE]}}, iq=None, speed=0, free=True, duration=.05)
        self.assertIsNone(r['ext_off_t'])

    def test_supervisor_without_trip_changes_nothing(self):
        a, b = go({}), go({'supervisor': {'rate_hz': 1000, 'rules': [self.RULE]}})
        np.testing.assert_allclose(a.tr['iq'], b.tr['iq'], atol=1e-6)

    def test_bad_rule_refused(self):
        self.assertIn('supervisor rule', self.runaway({'rules': [{'signal': 'true_angle', 'above': 1, 'action': 'ext_off'}]}).err)


class Hang(unittest.TestCase):
    def test_waits_for_the_angle(self):
        # 20 rad/s, 7 pole pairs: electrical angle 2.0 rad next passes after (2.0 - 0.705 - 140 x 0.03 mod 2 pi) / 140.
        r = go({'faults': [{'t': .03, 'type': 'hang', 'at_elec_rad': 2.0}]})
        want = .03 + ((2.0 - .705 - 140 * .03) % (2 * math.pi)) / 140
        self.assertAlmostEqual(r['faults'][0]['at'], want, delta=2.5e-5)

    def test_full_output_at_rest(self):
        # 0.95 V/sqrt(3) = 23.0 V at 90 degrees on H: heads for 23/0.044 = 520 A. After 0.1 ms:
        # V/R (1 - exp(-t R/L)) = 126 A.
        r = go({'faults': [{'t': .02, 'type': 'hang_full'}], 'bus': {'stiff': True}}, iq=0, speed=0, duration=.0201)
        self.assertAlmostEqual(r['i_peak_a'] / (.95 * 42 / math.sqrt(3) / .044 * (1 - math.exp(-1e-4 * .044 / 16e-6))), 1, delta=.12)

    def test_frozen_field_travel_is_bounded(self):
        # A frozen voltage is a fixed field: from the worst angle the rotor swings at most one electrical turn
        # (2 pi / 7) with friction to stop it, and never runs away.
        c = bm.case('smoke', 'H', free=True, duration=.25, iq=5, more={'mech': {'friction': {'viscous': 5e-3}, 'load': {'friction': {'coulomb_nm': .3}}}})
        w = bm.worst_hang(c, .1, n=4)
        self.assertTrue(w['ok'], w)
        self.assertLess(w['worst']['travel_rad'], 2 * math.pi / 7)


class Interface(unittest.TestCase):
    def test_options_come_before_board(self):
        # libvesc derives its PWM rate from f_zv: 20 kHz zero vectors give 10 kHz PWM, one update per half period.
        r = bm.run(bm.case('libvesc', 'H', iq=5, duration=.02, more={'options': {'f_zv': 20000}}))
        self.assertTrue(r.ok, r.err)
        self.assertAlmostEqual(r['control_hz'], 20000, delta=20)
        r = bm.run(bm.case('libmoteus', 'mj5208', iq=1, duration=.02, more={'options': {'board': 3}}))
        self.assertAlmostEqual(r['control_hz'], 15000, delta=1)  # x1 default, bldc_servo_structs.h:505-511

    def test_ctypes_mirrors_match_the_header(self):
        # Two scripts copy these structs by hand. A size mismatch once crashed them.
        d = bm.OUT / 'sizes'
        src = '#include <stdio.h>\n#include "bm_api.h"\nint main(void){printf("[%zu,%zu,%zu,%zu]",sizeof(bm_board),sizeof(bm_config),sizeof(bm_obs),sizeof(bm_out));return 0;}'
        sp.run(['gcc', f'-I{bm.HERE}', '-x', 'c', '-', '-o', str(d)], input=src, text=True, check=True)
        want = json.loads(sp.check_output([str(d)]))
        code = ('import ctypes,sys;sys.path.insert(0,"adapters/moteus");import characterise as m;sys.path.insert(0,"adapters/vesc");import vesc as v;'
                'print([ctypes.sizeof(x) for x in (m.Board,m.Config,m.Obs,m.Out)],[ctypes.sizeof(x) for x in (v.Board,v.Config)])')
        got = sp.check_output(['python3', '-B', '-c', code], text=True, cwd=bm.TOP).strip()
        self.assertEqual(got, f'{want} {want[:2]}')

    def test_dropped_word_options(self):
        # A dead encoder from 30 ms: the word is the last good one, all ones, zero or random. Flag 0 unless silent.
        words = {}
        for w in ('last', 'ones', 'zero', 'random'):
            r = go({'encoder': {'drop_word': w}, 'faults': [{'t': .03, 'type': 'enc_drop'}], 'options': {'show_enc': 1}})
            self.assertTrue(r.ok, r.err)
            k = r.tr['t'] > .031
            self.assertTrue((r.tr['tele_iq'][k] == 0).all())
            words[w] = r.tr['tele_id'][k]
        before = r.tr['tele_id'][r.tr['t'] < .0299][-1]
        self.assertLess(abs(words['last'] - before).max(), 8)  # 1.7 counts per update until the fault
        self.assertEqual(np.ptp(words['last']), 0)
        self.assertTrue((words['ones'] == 16383).all() and (words['zero'] == 0).all())
        self.assertGreater(np.ptp(words['random']), 10000)
        self.assertGreater(np.ptp(words['random'][:50]), 5000)
        r = go({'encoder': {'drop_word': 'ones', 'drop_silent': 1}, 'faults': [{'t': .03, 'type': 'enc_drop'}], 'options': {'show_enc': 1}})
        self.assertTrue((r.tr['tele_iq'] == 1).all())

    def test_planted_word_leak(self):
        # The first bench handed the controller the fresh word on a dropped frame. Put that back: the word keeps moving.
        exe = mutant('word-leak', 'out = bad == 0 ? good', 'out = bad == 0 ? word')
        r = go({'faults': [{'t': .03, 'type': 'enc_drop'}], 'options': {'show_enc': 1}}, exe=exe)
        self.assertGreater(np.ptp(r.tr['tele_id'][r.tr['t'] > .031]), 100)

    def test_phase_voltage_codes(self):
        # Coasting at 100 rad/s: line voltages follow the EMF, lowest lead at zero. Peak of (highest - lowest)
        # is sqrt(3) x 0.08/1.5 x 100 = 9.24 V. Without a divider the flag is 0.
        base = {'options': {'show_volts': 1}, 'board': {'vphase_scale': 20}}
        r = go(base, iq=None, speed=100, duration=.05)
        v = r.tr['tele_iq'] * 3.3 / 4096 * 20
        self.assertAlmostEqual(v.max(), 9.24, delta=.05)
        self.assertGreaterEqual(v.min(), 0)
        self.assertTrue((go({'options': {'show_volts': 1}}, iq=None, speed=100).tr['tele_iq'] == -1).all())

    def test_unsensed_lead_reads_zero(self):
        r = go({'board': {'sense_mask': 6}, 'options': {'show_adc0': 1}}, iq=None)
        self.assertEqual(np.abs(r.tr['tele_iq']).max(), 0)
        self.assertGreater(go({'options': {'show_adc0': 1}}, iq=None).tr['tele_iq'].min(), 2000)

    def test_per_update_latch(self):
        # The output asks for one half period instead of two: 16.7 us less delay, 360 fc x 16.7 us more margin.
        a, b = bm.bandwidth('smoke', 'H'), bm.bandwidth('smoke', 'H', more={'options': {'latch': 1}})
        self.assertAlmostEqual(b['phase_margin_deg'] - a['phase_margin_deg'], 360 * a['crossover_hz'] / 60000, delta=1.5)


class Gears(unittest.TestCase):
    def steady(self, T, w=5., name='planetary', exe=None, **gear):
        """Output turning at w against load T (N.m); friction = motor torque x ratio - output torque."""
        N = bm.JOINTS[name]['gear']['ratio']
        m = bm.merge(bm.joint(name, 50., load_nm=-T, rotor_j=J, damping=.3, **gear), {'mech': {'speed_rad_s': w * N}, 'windows': [{'t0': .2, 't1': .5}]})
        f = (bm.JOINTS[name]['gear']['fric_fixed_nm'] + bm.JOINTS[name]['gear']['fric_load'] * abs(T)) * math.copysign(1, w)
        r = bm.run(bm.case('smoke', 'H', free=True, iq=(T + f) / N / .08, duration=.5, more=m), exe=exe)
        return N * r.win()['torque'] - r.win()['tout'], f, r

    def test_ak80_9_friction(self):
        # Published loss: 0.37 N.m + 8.8% of ideal torque. At 8.64 N.m output that is 1.239 N.m.
        got, f, r = self.steady(8.64)
        self.assertAlmostEqual(f, (8.64 + .37) / .912 - 8.64, delta=2e-3)
        self.assertAlmostEqual(got, 1.239, delta=.03)

    def test_lowering_helps(self):
        got, f, _ = self.steady(8.64, w=-5.)
        self.assertAlmostEqual(got, -1.239, delta=.03)

    def test_direction_memory(self):
        # At rest after moving up, friction keeps its last sign: any motor torque within the band leaves the load still.
        # Load 4 N.m, friction 0.4057 + 0.0965 x 4 = 0.79. Motor 4.5 N.m equivalent (inside 3.2 to 4.8) holds, 5.5 does not.
        for eq, holds in ((4.5, True), (3.5, True), (5.5, False), (2.6, False)):
            m = bm.merge(bm.joint('planetary', .05, load_nm=-4., rotor_j=J, damping=.3, backlash_rad=0), {'commands': [{'t': 0, 'mode': 'current', 'iq_a': 4 / 9 / .08}, {'t': .1, 'mode': 'current', 'iq_a': eq / 9 / .08}]})
            r = bm.run(bm.case('smoke', 'H', free=True, duration=.6, more=m), trace=True)
            self.assertTrue(r.ok, r.err)
            self.assertEqual(abs(r.tr['wl'][-1]) < .02, holds, (eq, r.tr['wl'][-1]))

    def test_stiffness(self):
        # Motor against a locked output: twist = T / k. 4 N.m on 1614 N.m/rad, minus friction 0.79 at most.
        m = bm.joint('cable', 1e4, rotor_j=J, damping=1.)
        r = bm.run(bm.case('smoke', 'H', free=True, iq=4 / 6 / .08, duration=.5, more=bm.merge(m, {'mech': {'friction': {'viscous': .02}}})), trace=True)
        self.assertAlmostEqual((r.tr['th'][-1] / 6 - r.tr['thl'][-1]) * 1614, 4, delta=.06)

    def test_ripple(self):
        # 0.93 N.m amplitude, 36 per output turn, at 1 rad/s. The rotor and gear spring resonate at
        # sqrt(1614 / (81 J)) = 252 rad/s, so at 36 rad/s the output sees 1.86 N.m peak to peak x 1/(1 - (36/252)^2) = 1.90,
        # less the load-proportional friction that rises with it: / 1.0965 = 1.73.
        m = bm.merge(bm.joint('planetary_ripple', 50., load_nm=-4., rotor_j=J, damping=.3), {'mech': {'speed_rad_s': 9.}})
        c = bm.case('smoke', 'H', free=True, iq=(4 + .4057 + .386) / 9 / .08, duration=.6, more=m)
        def span(exe=None, c=c):
            r = bm.run(c, trace=True, exe=exe)
            return float(np.ptp(r.tr['tout'][r.tr['t'] > .3]))
        self.assertAlmostEqual(span(), 1.73, delta=.03)
        self.assertLess(span(c=bm.merge(c, {'mech': {'gear': {'ripple': []}}})), .1)
        self.assertLess(span(mutant('ripple-scale', 'ripple(b, g) / me.N', 'ripple(b, g) / me.N / me.N')), .5)

    def test_every_preset_runs(self):
        for k in bm.JOINTS:
            r = bm.run(bm.case('smoke', 'H', free=True, iq=.5, duration=.05, more=bm.joint(k, .05, rotor_j=J)))
            self.assertTrue(r.ok, (k, r.err))

    def test_planted_friction_bug(self):
        exe = mutant('gear-friction', 'me.f1 * std::fabs(g)) / me.N', 'me.f1 * std::fabs(g))')
        got, f, _ = self.steady(8.64, exe=exe)
        self.assertGreater(abs(got - f), .3)


class Saturation(unittest.TestCase):
    CURVE = [[20, 1.], [40, .88], [57.83, .772]]  # mj5208, external/motors/results.json

    def torque(self, iq, name='mj5208', speed=0., exe=None, **more):
        r = bm.run(bm.case('smoke', name, iq=iq, speed=speed, duration=.03, more=bm.merge({'config': {'i_max_a': 400}, 'board': {'shunt_ohm': .0002}, 'motor': {'tc_r': 0}, 'windows': [{'t0': .02, 't1': .03}]}, more)), exe=exe)
        self.assertTrue(r.ok, r.err)
        return r

    def test_torque_curve(self):
        kt = bm.MOTORS['mj5208']['kt_nm_a']
        for iq, keep in ((10, 1.), (40, .88), (50, (40 * .88 + (57.83 * .772 - 40 * .88) * 10 / 17.83) / 50)):
            w = self.torque(iq, 'mj5208', 50., motor={'flux_half_a': None, 'torque_curve': self.CURVE}).win()
            self.assertAlmostEqual(w['torque'] / (w['iq'] * kt * keep), 1, delta=.01)

    def test_curve_keeps_energy(self):
        r = self.torque(40, 'mj5208', 100., motor={'flux_half_a': None, 'torque_curve': self.CURVE})
        self.assertLess(abs(r['energy']['elec_residual_rel']), 1e-6)

    def test_above_200_a_reports(self):
        # Used to abort when d current grew at high load. Now it finishes and says how often the model was cut back.
        r = self.torque(0, options={'open_vq': 0., 'open_vd': 12.})
        self.assertGreater(r['i_peak_a'], 200)
        self.assertGreater(r['model_limit'], 0)
        self.assertEqual(self.torque(20)['model_limit'], 0)

    def test_planted_curve_ignored(self):
        exe = mutant('torque-curve', 'g = m.kept(s[1]);', 'g = 1;')
        w = self.torque(40, 'mj5208', 50., exe=exe, motor={'flux_half_a': None, 'torque_curve': self.CURVE}).win()
        self.assertGreater(w['torque'] / (w['iq'] * bm.MOTORS['mj5208']['kt_nm_a'] * .88), 1.1)

    def test_both_models_refused(self):
        self.assertIn('not both', bm.run(bm.case('smoke', 'mj5208', iq=1, more={'motor': {'torque_curve': self.CURVE}})).err)


if __name__ == '__main__':
    unittest.main()
