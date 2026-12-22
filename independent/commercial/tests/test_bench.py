"""Hand calculations against the bench. SPDX-License-Identifier: MIT
Each test states its formula and tolerance. OUR SIMULATION, no measurements."""
import math
import unittest
import numpy as np
from bench import bm

STIFF = {'bus': {'stiff': True}}


def setUpModule():
    bm.build()


def openloop(vq, motor='H', speed=0., duration=.05, more=None, vd=0.):
    """Fixed voltage in the rotor frame from the smoke adapter, ideal edges."""
    base = {'options': {'open_vq': vq, 'open_vd': vd}, 'bus': {'stiff': True}, 'motor': {'tc_r': 0}, 'bridge': {'rds_tc': 0}}
    return bm.case('smoke', motor, speed=speed, iq=0, duration=duration, more=bm.merge(base, more))


class Electrical(unittest.TestCase):
    def test_lr_step(self):
        # i(t) = V/R (1 - exp(-t R/L)), R = 39 + 5 mohm, L = 16 uH, from the first applied period.
        r = bm.run(openloop(.2), trace=True)
        t, y = r.tr['t'], r.tr['iq']
        k = int(np.argmax(r.tr['enabled'] > 0))
        R, L, T = .044, 16e-6, 1 / 30000
        tau = L / R
        n = np.arange(60)
        a, b = n * T, (n + 1) * T
        want = .2 / R * (1 - tau / T * (np.exp(-a / tau) - np.exp(-b / tau)))
        self.assertLess(np.abs(y[k:k + 60] - want).max(), .012 * .2 / R)  # pulses are not centred DC: ripple phase
        self.assertAlmostEqual(y[-1], .2 / R, delta=2e-3 * .2 / R)

    def test_ripple(self):
        # q axis on phase A: two pulses per period. pp = (2/3) V D (1-D) (T/2) / L, D = 1.5 v/V.
        # Straight-line ripple: error is of order (T/2)/(L/R) = 4.6%, second order at the peak.
        v, V, T = 2.8, 42., 1 / 30000
        r = bm.run(openloop(v, duration=.02, more={'motor': {'theta_e0_rad': -math.pi / 2}}), trace=True)
        D = 1.5 * v / V
        pp = 2 / 3 * V * D * (1 - D) * T / 2 / 16e-6
        got = 2 * (r.tr['i_peak'][-1] - r.tr['iq'][-1])
        self.assertAlmostEqual(got / pp, 1, delta=.02)

    def test_dead_time_voltage(self):
        # +A, -B, -C large currents: per-leg loss s*(V+2Vf)*td/T, minus the channel drop it replaces.
        # Space vector (4/3) of it along A.
        v, V, td, T, Vf = 3., 42., 300e-9, 1 / 30000, .8
        mk = lambda d: openloop(v, duration=.02, more={'motor': {'theta_e0_rad': -math.pi / 2, 'r_ohm': .195}, 'bridge': {'deadtime_s': d, 'vf_v': Vf, 'rd_ohm': 0}})
        i0, i1 = (bm.run(mk(d), trace=True).tr['iq'][-1] for d in (0., td))
        # During 2 td of each period the diode (Vf) replaces r_on: add back r_on*i.
        want = (4 / 3) * (V + 2 * Vf) * td / T / .2
        want -= .005 * i1 * 2 * td / T / .2
        self.assertAlmostEqual((i0 - i1) / want, 1, delta=.02)

    def test_zero_current_clamp(self):
        # At rest from zero current, two legs switching less than one dead time apart never drive the
        # winding: 1.5 vq < 2 V td / T with q on phase A. 42 V, 400 ns, 30 kHz: vq < 0.672 V.
        for vq, flows in ((.65, False), (.69, True)):
            r = bm.run(openloop(vq, more={'bridge': {'deadtime_s': 400e-9}, 'motor': {'theta_e0_rad': -math.pi / 2}}))
            self.assertEqual(r['i_peak_a'] > 1e-6, flows)
        # Same command with ideal edges: V/R.
        r = bm.run(openloop(.3, more={'windows': [{'t0': .03, 't1': .05}]}))
        self.assertAlmostEqual(r.win()['iq'], .3 / .044, delta=.02)

    def test_minimum_pulse(self):
        # q on phase A, v = 0.6 V: duties 0.95, 0.05, 0.05. The 1.67 us pulses vanish under a 2 us
        # minimum, giving duties 1, 0, 0. Current rises by 1/0.9.
        mk = lambda p: openloop(.6 * 42, duration=.004, more={'motor': {'r_ohm': 5., 'theta_e0_rad': -math.pi / 2}, 'bridge': {'min_pulse_s': p}})
        a, b = (bm.run(mk(p), trace=True).tr['iq'][-1] for p in (0., 2e-6))
        self.assertAlmostEqual(b / a, 1 / .9, delta=1e-3)

    def test_body_diode_rectifier_threshold(self):
        # Disabled: no current until line EMF sqrt(3)*Kt/1.5*w exceeds V + 2 Vf. H at 42 V: 472 rad/s.
        w = (42 + 1.6) / (math.sqrt(3) * .08 / 1.5)
        for f, flows in ((.99, False), (1.03, True)):
            r = bm.run(bm.case('smoke', 'H', speed=f * w, duration=.05, more={**STIFF, 'windows': [{'t0': .03, 't1': .05}]}))
            self.assertEqual(r['i_peak_a'] > 1e-6, flows)
            if flows:
                self.assertLess(r.win()['torque'], -1e-3)  # generating brakes the rotor
                self.assertLess(r.win()['p_bridge'], 0)

    def test_energy_closes(self):
        # Electrical ledger with everything switched on. Tolerance 1e-6 of energy handled.
        more = {'motor': {'ld_h': 14e-6, 'lq_h': 20e-6, 'l_half_a': 80, 'flux_half_a': 500, 'emf_harm': [.03, .02, .01, .01], 'l_h': None},
                'bridge': {'deadtime_s': 3e-7, 'prop_on_s': [9e-8, 1.1e-7, 1.2e-7]}, 'bus': {'esr_ohm': .01}}
        r = bm.run(bm.case('smoke', 'H', speed=96, iq=30, duration=.1, more=more))
        self.assertTrue(r.ok, r.err)
        self.assertLess(abs(r['energy']['elec_residual_rel']), 1e-6)
        self.assertLess(abs(r['energy']['bus_residual_j']), 1e-4 * abs(r['energy']['bridge_in_j']))

    def test_impossible_saturation_refused(self):
        # Reciprocity: flux falling with iq is also a mutual inductance, at most 0.65*flux/k.
        # H at k = 150 A gives 33 uH against a 16 uH winding. This once diverged; it must be named.
        r = bm.run(bm.case('smoke', 'H', speed=96, iq=30, duration=.02, more={'motor': {'flux_half_a': 150}}))
        self.assertIn('non-passive winding', r.err)

    def test_refused_regen_raises_bus(self):
        # Charge balance: the capacitor must hold every joule the bridge returns.
        r = bm.run(bm.case('smoke', 'H', speed=96, iq=-10, duration=.03, more={'bus': {'refuse_regen': True, 'c_f': 1e-3}}))
        e = r['energy']
        self.assertGreater(r['vbus_max'], 45)
        self.assertAlmostEqual(-e['bridge_in_j'] + e['source_j'], .5e-3 * (r['vbus_max']**2 - 42**2), delta=.02 * abs(e['bridge_in_j']))

    def test_heat(self):
        # Winding node alone, short time: dT = 1.5 R i^2 t / C.
        r = bm.run(bm.case('smoke', 'H', iq=40, duration=.2, more={'motor': {'tc_r': 0}, 'thermal': {'c_wind': 30, 'r_wc': 1e6}}))
        self.assertAlmostEqual(r['t_wind_c'] - 25, 1.5 * .039 * 1600 * .2 / 30, delta=.01)


class Mechanical(unittest.TestCase):
    def free(self, **mech):
        J = mech.pop('rotor_j', 3.125e-4)
        return bm.case('smoke', 'H', free=True, duration=mech.pop('duration', .3), more={'mech': {'rotor_j': J, **mech}})

    def test_viscous_coast(self):
        # w = w0 exp(-b t / J). Below the diode threshold no current flows.
        r = bm.run(self.free(speed_rad_s=100, friction={'viscous': 1e-3}))
        self.assertAlmostEqual(r['speed_end'], 100 * math.exp(-1e-3 * .3 / 3.125e-4), delta=1e-3)

    def test_coulomb_stop(self):
        # Constant friction: travel = J w0^2 / (2 Tf).
        r = bm.run(self.free(speed_rad_s=20, friction={'coulomb_nm': .05}, duration=.2))
        self.assertAlmostEqual(r['theta_end'], 3.125e-4 * 400 / .1, delta=.01)
        self.assertLess(abs(r['speed_end']), .05)

    def test_stiction_holds_then_slips(self):
        # The load arrives suddenly on a spring with damping ratio 0.3, so the peak is 1.37 T.
        # 0.030 -> 0.041 holds. 0.045 -> 0.062 breaks loose although 0.045 is below static friction.
        for T, slips in ((.030, False), (.045, True), (.056, True)):
            r = bm.run(self.free(friction={'coulomb_nm': .04, 'static_nm': .05}, load={'torque_nm': T}))
            self.assertEqual(r['theta_end'] > .02, slips)

    def test_back_emf_speed_limit(self):
        # Unloaded, the smoke loop runs out of voltage: w = Vmax / flux_mech, Vmax = (0.95-0.5)*2/sqrt3*V.
        c = bm.case('smoke', 'H', free=True, iq=3, duration=1.2, more={'bus': {'stiff': True}, 'mech': {'rotor_j': 1e-4}})
        r = bm.run(c)
        self.assertAlmostEqual(r['speed_end'] / (.9 / math.sqrt(3) * 42 / (.08 / 1.5)), 1, delta=.02)

    def test_gear_output_torque(self):
        # Steady driving through the gear: Tout = eta N Tm. Load inertia large, constant opposing load balances.
        N, eta, T = 8, .9, .8
        m = {'rotor_j': 3.125e-4, 'speed_rad_s': 40, 'gear': {'ratio': N, 'eff': eta, 'k_nm_rad': 22000, 'd_nm_s_rad': 25}, 'load': {'j': 50., 'torque_nm': -N * eta * T}}
        r = bm.run(bm.case('smoke', 'H', free=True, iq=T / .08, duration=.3, more={'mech': m, 'windows': [{'t0': .15, 't1': .3}]}))
        self.assertAlmostEqual(r.win()['tout'], N * eta * T, delta=.01 * N * eta * T)

    def test_wall_force(self):
        # Static push: F = T N / arm (ideal gear). Indentation force only, no pull.
        m = {'rotor_j': 1e-4, 'friction': {'viscous': 5e-3}, 'gear': {'ratio': 8, 'k_nm_rad': 20000, 'd_nm_s_rad': 30},
             'load': {'j': .02, 'friction': {'viscous': .5}, 'wall': {'pos_rad': .01, 'k_n_m': 25000, 'c_n_s_m': 100, 'arm_m': .2}}}
        r = bm.run(bm.case('smoke', 'H', free=True, iq=5, duration=.6, more={'mech': m, 'bus': {'stiff': True}}), trace=True)
        self.assertAlmostEqual(r.tr['force'][-1], .4 * 8 / .2, delta=.2)
        self.assertGreaterEqual(r['force_peak_n'], r.tr['force'][-1])

    def test_impact_force(self):
        # Free rotor striking an undamped wall: peak force = w0 sqrt(k J) at a 1 m arm.
        r = bm.run(self.free(speed_rad_s=10, duration=.05, load={'wall': {'pos_rad': .1, 'k_n_m': 50}}))
        self.assertAlmostEqual(r['force_peak_n'], 10 * math.sqrt(50 * 3.125e-4), delta=2e-3)
        self.assertAlmostEqual(r['contact_t'], .01, delta=4e-5)

    def test_backlash(self):
        # The rotor crosses the whole gap before the load moves: load angle = rotor/N - gap/2 when pushed.
        m = {'rotor_j': 1e-4, 'friction': {'viscous': 5e-3}, 'gear': {'ratio': 8, 'k_nm_rad': 20000, 'd_nm_s_rad': 30, 'backlash_rad': .01},
             'load': {'j': .02, 'friction': {'viscous': .5}}}
        r = bm.run(bm.case('smoke', 'H', free=True, iq=2, duration=.3, more={'mech': m, 'bus': {'stiff': True}}), trace=True)
        k = int(np.argmax(r.tr['thl'] > 1e-6))
        self.assertAlmostEqual(r.tr['th'][k] / 8, .005, delta=4e-4)
        self.assertAlmostEqual(r.tr['th'][-1] / 8 - r.tr['thl'][-1], .005, delta=2e-4)

    def test_cogging_averages_out(self):
        r = bm.run(bm.case('smoke', 'H', speed=2 * math.pi * 10, iq=5, duration=.2, more={'mech': {'cogging': [[84, .02, 0]]}, 'windows': [{'t0': .1, 't1': .2}]}), trace=True)
        w = r.win()
        self.assertAlmostEqual(w['tout'], w['torque'], delta=2e-4)
        self.assertGreater(np.ptp(r.tr['tout'][3000:]), .03)


class Sensing(unittest.TestCase):
    def test_offset_calibration_and_gain(self):
        # A constant offset is removed. A +2% gain on every channel gives -1.96% current.
        c = bm.case('smoke', 'H', iq=20, duration=.15, more={'sense': {'offset_a': [.3, -.2, .1], 'noise_codes': 1.}, 'windows': [{'t0': .1, 't1': .15}]})
        self.assertAlmostEqual(bm.run(c).win()['iq'], 20, delta=.03)
        c = bm.merge(c, {'sense': {'gain_err': .02}})
        self.assertAlmostEqual(bm.run(c).win()['iq'], 20 / 1.02, delta=.03)

    def test_low_side_window(self):
        # Low-side sensing at the valley sees the phase; at the peak it reads zero and control is lost.
        good = bm.case('smoke', 'H', iq=10, duration=.05, more={'board': {'low_side_sense': 1}, 'windows': [{'t0': .03, 't1': .05}]})
        self.assertAlmostEqual(bm.run(good).win()['iq'], 10, delta=.1)
        bad = bm.merge(good, {'board': {'sample_offset_s': .25 / 30000}, 'motor': {'r_ohm': .3}, 'options': {'open_vq': 12.}})
        r = bm.run(bad, trace=True)
        self.assertGreater(r.win()['iq'], 30)
        self.assertLess(abs(r.tr['tele_iq'][-1]), .7 * r.win()['iq'])

    def test_clipping(self):
        # Codes stop at +/-165 A per phase, so the Clarke sum cannot exceed 4/3 of that.
        r = bm.run(openloop(4., duration=.02, more={'motor': {'r_ohm': .009}}), trace=True)
        self.assertGreater(r.tr['iq'][-1], 250)
        self.assertLess(abs(r.tr['tele_iq'][-1]), 4 / 3 * 165)

    def test_force_sensor_and_output_encoder(self):
        # Wall held against constant force. Code = N / 0.01, delayed 2 ms; output word = thl * cpr / 2 pi.
        m = {'rotor_j': 1e-3, 'friction': {'viscous': .5}, 'load': {'wall': {'pos_rad': .02, 'k_n_m': 25000, 'c_n_s_m': 1000, 'arm_m': .1}}}
        mk = lambda d: bm.run(bm.case('smoke', 'H', free=True, iq=10, duration=.1, more={'mech': m, 'options': {'show_optional': 1}, 'aux': {'n_per_code': .01, 'delay_s': d}, 'encoder2': {'cpr': 65536}}), trace=True)
        a, b = mk(0), mk(.002)
        self.assertAlmostEqual(a.tr['tele_id'][-1] * .01, a.tr['force'][-1], delta=.02)
        self.assertAlmostEqual(a.tr['force'][-1], .8 / .1, delta=.1)
        self.assertAlmostEqual(a.tr['tele_iq'][-1], a.tr['thl'][-1] * 65536 / (2 * math.pi), delta=2)
        first = [r.tr['t'][int(np.argmax(r.tr['tele_id'] > 50))] for r in (a, b)]
        self.assertAlmostEqual(first[1] - first[0], .002, delta=1e-4)

    def test_encoder_latency(self):
        # Constant speed: a late word looks like a negative angle error w p tau.
        mk = lambda tau: bm.run(bm.case('smoke', 'H', speed=100, iq=10, duration=.05, more={'encoder': {'latency_s': tau}, 'windows': [{'t0': .03, 't1': .05}]})).win()
        a, b = mk(0), mk(5e-4)
        self.assertAlmostEqual(b['torque'] / a['torque'], math.cos(7 * 100 * 5e-4), delta=.004)

    def test_encoder_offset_costs_cosine(self):
        # Misaligned by d electrical radians: torque falls by cos d.
        mk = lambda d: bm.case('smoke', 'H', iq=10, duration=.05, more={'config': {'elec_offset_err_rad': d}, 'windows': [{'t0': .03, 't1': .05}]})
        a, b = bm.run(mk(0)).win(), bm.run(mk(.4)).win()
        self.assertAlmostEqual(b['torque'] / a['torque'], math.cos(.4), delta=.003)

    def test_swapped_leads(self):
        w = [{'t0': .03, 't1': .05}]
        ok = bm.run(bm.case('smoke', 'H', iq=5, speed=50, duration=.05, more={'wiring': {'swap_vw': True}, 'windows': w}))
        self.assertAlmostEqual(ok.win()['iq'], 5, delta=.05)
        bad = bm.run(bm.case('smoke', 'H', iq=5, speed=50, duration=.05, more={'wiring': {'swap_vw': True}, 'config': {'phase_swap': 0}, 'windows': w}))
        self.assertGreater(abs(bad.win()['iq'] - 5), 1)


class Faults(unittest.TestCase):
    def go(self, f, **more):
        return bm.run(bm.case('smoke', 'H', iq=10, speed=20, duration=.06, more={'faults': [{'t': .03, **f}], **more}), trace=True)

    def test_each_fault_does_something(self):
        base = self.go({'type': 'ext_torque', 'value': 0.})
        for f in ({'type': 'adc_stuck', 'ch': 1, 'value': 3000}, {'type': 'adc_zero', 'ch': 0}, {'type': 'gain_step', 'ch': 2, 'value': .5}, {'type': 'enc_freeze'},
                  {'type': 'enc_jump', 'value': .1}, {'type': 'lead_swap'}, {'type': 'open_phase', 'ch': 1}, {'type': 'hang'}):
            r = self.go(f)
            self.assertTrue(r.ok, (f, r.err))
            k = r.tr['t'] < .0299
            np.testing.assert_array_equal(r.tr['iq'][k], base.tr['iq'][k], err_msg=str(f))  # nothing leaks before the fault
            self.assertGreater(np.abs(r.tr['iq'] - base.tr['iq'])[~k].max(), .2, f)

    def test_undithered_converter_has_a_dead_zone(self):
        # Without noise, integral control rests anywhere inside one 80 mA code.
        r = bm.run(bm.case('smoke', 'H', iq=20, duration=.15, more={'windows': [{'t0': .1, 't1': .15}]}))
        self.assertLess(abs(r.win()['iq'] - 20), .081)

    def test_bus_loss(self):
        # The capacitor alone feeds the load: 1/2 C (V0^2 - V^2) = energy drawn after the fault.
        r = self.go({'type': 'bus_loss'})
        k = r.tr['t'] >= .03
        v0, v1 = r.tr['vbus'][k][0], r.tr['vbus'][-1]
        drawn = np.sum(r.tr['torque'][k] * r.tr['w'][k] + 1.5 * .044 * (r.tr['iq'][k]**2 + r.tr['id'][k]**2)) / 30000
        self.assertAlmostEqual(.5e-3 * (v0**2 - v1**2) / drawn, 1, delta=.02)

    def test_open_phase_current_is_zero(self):
        r = self.go({'type': 'open_phase', 'ch': 0})
        the = 7 * r.tr['th'] + .705
        # Interval means only, so allow the rotation within one 33 us update.
        ia = r.tr['id'] * np.cos(the) - r.tr['iq'] * np.sin(the)
        self.assertLess(np.abs(ia[-300:]).max(), .02 * np.abs(r.tr['iq'][-300:]).max() + .05)

    def test_host_loss_and_hang(self):
        r = self.go({'type': 'host_loss'}, config={'watchdog_s': .01})
        self.assertAlmostEqual(r['disabled_t'], .04, delta=.0012)
        self.assertIsNone(self.go({'type': 'hang'})['disabled_t'])  # duties free-run
        self.assertAlmostEqual(self.go({'type': 'hang', 'value': .005})['disabled_t'], .035, delta=1e-4)

    def test_external_torque_latency(self):
        # Torque step on a free rotor. Response cannot precede sample + latch (one 33 us period).
        mk = lambda v: bm.case('smoke', 'H', free=True, iq=0, duration=.04, more={'faults': [{'t': .02, 'type': 'ext_torque', 'value': v}], 'sense': {'noise_codes': .5}, 'mech': {'rotor_j': 1e-5}})
        x = bm.first_response(mk(1.), .02, twin=mk(0.))
        self.assertGreater(x['latency_s'], 3e-5)
        self.assertLess(x['latency_s'], 1e-3)

    def test_unknown_key_and_unknown_fault_refused(self):
        self.assertIn('unused case keys', bm.run(bm.case('smoke', 'H', iq=1, more={'motor': {'r_ohms': 1}})).err)
        self.assertIn('fault', bm.run(bm.case('smoke', 'H', iq=1, more={'faults': [{'t': 0, 'type': 'gremlin'}]})).err)


class Metrics(unittest.TestCase):
    def test_band_rms_known(self):
        t = np.arange(2000) / 20000
        x = 3 + .2 * np.sin(2 * np.pi * 50 * t) + .5 * np.sin(2 * np.pi * 300 * t)
        self.assertAlmostEqual(bm.band_rms(x, 1 / 20000), .2 / math.sqrt(2), places=9)

    def test_student_constant(self):
        from scipy.stats import t
        self.assertAlmostEqual(bm.T975_29, t.ppf(.975, 29), places=8)

    def test_margin_matches_delay(self):
        # PI with R/L cancellation: L = wc/s * exp(-s Td). Crossover = wc, margin = 90 - 360 fc Td.
        # Td = one period of latency + half a period of hold = 50 us.
        b = bm.bandwidth('smoke', 'H', more={'board': {'adc_bits': 16}})
        self.assertAlmostEqual(b['crossover_hz'] / 1100, 1, delta=.06)
        self.assertAlmostEqual(b['phase_margin_deg'], 90 - 360 * b['crossover_hz'] * 50e-6, delta=2.5)

    def test_streams_are_separate_and_repeatable(self):
        d = [bm.device(s, 3, 100) for s in bm.SEEDS]
        self.assertEqual(len({x['seed'] for x in d}), 3)
        self.assertEqual(d[0], bm.device('development', 3, 100))
        import json, subprocess as sp
        reve = json.loads(sp.check_output(['git', 'show', 'b4a964611aa18faf94900b588df1fafdd03a2535:reve/reference/contract.json'], text=True, cwd=bm.TOP.parents[1]))
        self.assertFalse(set(bm.SEEDS.values()) & set(reve['seed_family'].values()))

    def test_speed(self):
        r = bm.run(bm.case('smoke', 'H', speed=96, iq=10, duration=1., more={'bridge': {'deadtime_s': 3e-7}, 'sense': {'noise_codes': .6, 'bandwidth_hz': 400000}}))
        self.assertLess(r['wall_s'], 2.)


if __name__ == '__main__':
    unittest.main()
