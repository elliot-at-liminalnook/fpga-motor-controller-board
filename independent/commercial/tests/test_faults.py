"""Fault study: physics limits, the stuck-switch model, the supervisor and the numbers quoted in PROTECTION.md.
SPDX-License-Identifier: MIT. Each test states its hand calculation. OUR SIMULATION, no measurements."""
import functools
import json
import math
import subprocess as sp
import tempfile
import unittest
from pathlib import Path
import numpy as np
from bench import bm
from studies.faults import defend as df, joints as jt, limits, matrix as mx

ROOT = Path(__file__).resolve().parents[1] / 'studies/faults'


@functools.lru_cache
def report(): return limits.report()


def setUpModule():
    bm.build(); df.library(); df.library('tap')


def spice_one_switch(J, w, turns=6):
    """The same circuit in ngspice: leg A shorted to ground, five body diodes, star winding with sine back-EMF."""
    p, R, L, V = J['pp'], J['r'], J['l'], J['vbus']; E = p * w * J['kt'] / 1.5 / p; f = p * w / 2 / math.pi; end = turns / f
    net = ['* one stuck switch', f'Vb bus 0 {V}', 'Va a 0 0', '.model d D(Is=1e-12 N=0.02 Rs=1e-5)']
    for x, ph in zip('abc', (0, 240, 120)):
        # e = -E sin(theta + ph), positive into the motor from the leg
        net += [f'R{x} {x} {x}1 {R}', f'L{x} {x}1 {x}2 {L} IC=0', f'E{x} {x}2 n {x}e 0 1', f'V{x}e {x}e 0 SIN(0 {-E} {f} 0 0 {ph})', f'Rs{x} {x}e 0 1e6']
        if x != 'a': net += [f'Vl{x} 0 {x}l {limits.VF}', f'Dl{x} {x}l {x} d', f'Vh{x} {x}h bus {limits.VF}', f'Dh{x} {x} {x}h d', f'Rz{x} {x} 0 1e5']
    net += ['Rn n 0 1e7', f'.tran {end / 4000} {end} 0 {end / 4000} UIC', '.control', 'run', 'wrdata o.txt i(La) i(Lb) i(Lc)', 'quit', '.endc', '.end']
    # diode drops: an ideal-ish diode (N=0.02 gives about 15 mV) in series with an 0.8 V source
    with tempfile.TemporaryDirectory(dir=df.BUILD) as d:
        Path(d, 'c.cir').write_text('\n'.join(net) + '\n'); q = sp.run(['ngspice', '-b', 'c.cir'], cwd=d, capture_output=True, text=True, timeout=60)
        a = np.loadtxt(Path(d, 'o.txt')) if Path(d, 'o.txt').exists() else None
    if a is None: raise RuntimeError(q.stdout[-500:] + q.stderr[-500:])
    t, i = a[:, 0], a[:, [1, 3, 5]]; k = t > end / 2; th = p * w * t
    lam = J['kt'] / 1.5 / p; tq = -p * lam * sum(i[:, n] * np.sin(th + a0) for n, a0 in enumerate((0, -2 * math.pi / 3, 2 * math.pi / 3)))
    return np.trapezoid(tq[k], t[k]) / (t[k][-1] - t[k][0]), np.abs(i).max()


class Physics(unittest.TestCase):
    def test_three_stuck_switches_match_the_formula(self):
        # All three low: textbook braking torque kt^2/1.5 x w R / (R^2 + (p w L)^2).
        J = jt.JOINTS['heavy']
        for w in (24., 96.):
            self.assertAlmostEqual(limits.one_switch(J, w, three=True, t_end=.08)['torque'] / -limits.short_brake(J, w), 1, delta=.02)

    def test_one_stuck_switch_matches_ngspice(self):
        J = jt.JOINTS['heavy']
        for w in (24., 96.):
            a, b = limits.one_switch(J, w, t_end=.12), spice_one_switch(J, w)
            self.assertAlmostEqual(a['torque'] / b[0], 1, delta=.05); self.assertAlmostEqual(a['peak_a'] / b[1], 1, delta=.05)

    def test_one_stuck_switch_does_nothing_when_slow(self):
        # No diode conducts until the line-to-line back-EMF passes one diode drop: sqrt(3) kt/1.5 w = 0.8 V, or 8.7 rad/s on the heavy rotor.
        J = jt.JOINTS['heavy']; w = .8 / (math.sqrt(3) * J['kt'] / 1.5)
        self.assertEqual(limits.one_switch(J, .95 * w, t_end=.1)['torque'], 0); self.assertLess(limits.one_switch(J, 1.3 * w, t_end=.1)['torque'], 0)

    def test_fall_matches_the_bench(self):
        # Heavy joint, gates off at rest and never caught: (17.28 - 0.41) N.m / 0.222 kg.m2 = 76 rad/s^2, 0.38 rad in 100 ms.
        J = jt.JOINTS['heavy']; c = jt.case('heavy', 'moteus set up', duration=.26, more={'faults': [{'t': .15, 'type': 'ext_off'}]}); r = bm.run(c, trace=True)
        t, x = r.tr['t'], r.tr['thl']; drop = np.interp(.15, t, x) - np.interp(.25, t, x)
        self.assertAlmostEqual(drop / (.5 * limits.free_fall(J) * .01), 1, delta=.03)

    def test_brake_travel_matches_the_bench(self):
        J = jt.JOINTS['heavy']; f = [{'t': .15, 'type': 'ext_off'}, {'t': .15, 'type': 'ext_brake', 'delay_s': .02}]
        r = bm.run(jt.case('heavy', 'moteus set up', duration=.4, more=bm.merge(df.braked(J), {'faults': f})), trace=True)
        x = r.tr['thl']; self.assertAlmostEqual(math.degrees(np.interp(.15, r.tr['t'], x) - x[-1]) / math.degrees(limits.fall(J, limits.BRAKE['heavy'], .02)[0]), 1, delta=.25)

    def test_supply_cut_energy_bound_holds(self):
        # After the cut only 1/2 C V^2 is left to push with. The bench must never beat it. Frozen at full voltage, finger in free air.
        J = jt.JOINTS['finger']; top = report()['finger']['after_supply_cut']['speed_from_rest_at_most_rad_s']
        for a in (0., 1.5, 3.):
            m = {'motor': {'theta_e0_rad': a}, 'faults': [{'t': .15, 'type': 'hang_full'}, {'t': .15, 'type': 'supply_cut', 'delay_s': 1e-6}]}
            r = bm.run(jt.case('finger', 'moteus stock', more=m)); self.assertTrue(r.ok, r.err); self.assertLess(r['speed_max_out'], top)

    def test_supply_limit_formula(self):
        # A stalled motor is a heater: V I = 1.5 R i^2. Finger at 0.654 A: 24 x 0.654 = 15.7 W, i = 5.35 A.
        J = jt.JOINTS['finger']; r = report()['finger']['supply_limit']
        self.assertAlmostEqual(1.5 * J['r'] * r['stalled_current_at_that_limit_a']**2, J['vbus'] * r['needed_for_normal_work_a'], places=6)
        self.assertLess(r['times_normal_peak'], 1.1)


class Runaway(unittest.TestCase):
    """Found by review: our first deadline (0.31 ms on a finger) let full current appear at once. The winding needs L / R = 2.5 ms to fill."""
    def test_current_at_once_gives_the_old_number(self):
        # Closed form with constant torque, against the integrator with inductance and back-EMF switched off. Down with a brake, and a finger up.
        for j, up in (('heavy', False), ('arm', False), ('finger', True)):
            J = jt.JOINTS[j]; g = .95 / math.sqrt(3); i = g * J['vbus'] / (J['r'] + 1.5 * g * g * J['r_src']); q = J['kt'] * J['gear'] * i
            a = limits.react(J, q if up else -q, math.radians(5), None if up else .02); self.assertAlmostEqual(limits.react_full(J, up, math.radians(5), lag=False) / a, 1, delta=.03)

    def test_deadline_matches_the_bench(self):
        # Cut at the calculated deadline: the bench must then move about 5 deg. Same planted program as the study (tap.c), moteus holding before it.
        for j, up in (('finger', True), ('arm', False), ('heavy', False)):
            J = jt.JOINTS[j]; cut = limits.react_full(J, up, math.radians(5)); no = df.NOWALL if j == 'finger' else {}
            with tempfile.TemporaryDirectory(dir=df.BUILD) as d:
                (c, b, t), = mx.build(j, 'moteus set up', False, {'type': 'ext_torque', 'value': 0.}, {}, bm.merge(df.braked(J), no), hold=.3)
                c = bm.merge(c, df.tap(c, d, 0, (t, 1. if up else -1.))); c['faults'] += [{'t': t, 'type': 'ext_off', 'delay_s': cut}, *([{'t': t, 'type': 'ext_brake', 'delay_s': cut + .02}] if J['load'] else [])]
                r = mx.run_set([(c, b, t)], J)[0]
            self.assertAlmostEqual(math.degrees(r['travel_rad']) / 5, 1, delta=.2, msg=j)

    def test_lowered_trip_closes_it_on_the_heavy_joint(self):
        # 208 A, the latest the lowered setting can act (resetstop/trip.json). Hand: the current passes it in L/R x ln(400 / (400 - 208)), under 0.6 ms, well inside 1.5 ms.
        t = json.loads((ROOT.parent / 'resetstop/trip.json').read_text())['heavy']['chosen_a'][1]
        w = df.layered('heavy', 'moteus set up', [dict(moving=False, hold=.3)], None, df.QUICK, df.HELD, wild=-1., trip_a=t)
        self.assertEqual(w['own_trips'], 1); self.assertLess(w['own_trip_s'], 6e-4); self.assertLess(math.degrees(w['out_rad']), 5); self.assertEqual(w['why'], ['drive reports a fault'])


class Frozen(unittest.TestCase):
    def test_frozen_output_holds_like_a_stepper(self):
        # A voltage vector that stops turning pulls the rotor to it and keeps it there: at most half an electrical turn, 180/7/8 = 3.2 deg here,
        # plus 0.33 deg gear play and 69 N.m / 1614 N.m/rad = 2.4 deg of wind-up is the most it can move from rest.
        w = df.layered('heavy', 'moteus stock', jt.spots('heavy', 'holding', ()), 'stuck at full voltage, reversed', None, link=None)
        top = limits.report_travel(jt.JOINTS['heavy']); self.assertGreater(math.degrees(w['out_rad']), 1.); self.assertLess(math.degrees(w['out_rad']), top)
        # The danger is heat. Hand current: 0.95 x 42 V / sqrt(3) over 44 mohm plus the source's share = 400 A. One simulated transistor then passes 175 C.
        self.assertAlmostEqual(w['i_peak_a'] / report()['heavy']['stuck_at_full_voltage']['with_source_resistance_a'], 1, delta=.12)
        self.assertLess(w['hot_s'], .02)

    def test_frozen_drive_holds_only_a_joint_at_rest(self):
        # Found by review: caught while lowering, the load drags the rotor past the frozen position again and again. A small frozen voltage is nearly a
        # shorted winding, whose steady sinking speed is the formula of short_brake: 2.4 rad/s on the arm.
        J = jt.JOINTS['arm']; still = df.layered('arm', 'moteus set up', [dict(moving=False, hold=.3)], 'frozen processor', None, link=None)
        self.assertLess(math.degrees(still['travel_rad']), .3)
        w = df.layered('arm', 'moteus set up', [dict(moving=True, sign=-1., frac=.5)], 'frozen processor', None, link=None, angles=2, after=.8)
        hand = report()['arm']['windings_shorted']['sinks_at_output_rad_s']; self.assertAlmostEqual(w['still_moving'] / hand, 1, delta=.3); self.assertGreater(math.degrees(w['out_rad']), 60)

    def test_silent_host(self):
        # moteus keeps position with its stored gains and no gravity term: sag = 16.9 N.m / 400 N.m/rad = 2.4 deg. Found as a failure: with the
        # default stored gains the joint sank until the error limits switched the drive off and it fell.
        w = df.layered('heavy', 'moteus set up', [dict(moving=False, hold=.3)], 'host silent', None, link=None)
        self.assertEqual(w['noticed'], 0); self.assertAlmostEqual(math.degrees(w['out_rad']), 2.4, delta=.4)

    def test_moteus_burns_returned_energy_in_the_motor(self):
        # Flux braking starts 3 V under max_voltage (bldc_servo_structs.h, flux_brake_margin_voltage), so the rail stays under max_voltage.
        J = jt.JOINTS['heavy']; f = {'faults': [{'t': jt.T0, 'type': 'bus_refuse'}]}
        a, b = (bm.run(jt.case('heavy', w, moving=True, sign=-1., duration=.45, more=f))['vbus_max'] for w in ('moteus set up', 'moteus stock'))
        self.assertLess(a, J['vbus'] + 8.); self.assertGreater(b, J['vbus'] + 10.)

    def test_all_ones_hides_only_next_to_angle_zero(self):
        # Found by review: at motor angle 0 the true word is 0, one count from 16383, so nothing seems to change. 0.4 rad away it is a jump of 0.064 turn.
        J = jt.JOINTS['arm']; f, ex = df.FAULTS['encoder reads all ones']
        for hold, code in ((0., 0), (.4, 50), (-.8, 50)):
            r = mx.run_set(mx.build('arm', 'moteus set up', False, f, ex, df.braked(J), hold=hold), J)[0]; self.assertEqual(r['code'], code, hold)
            if code: self.assertLess(r['code_s'], 1e-3)


class Lowering(unittest.TestCase):
    """Found by review: our first study only raised the joint, where gravity helps to stop it."""
    def test_brake_sets_the_travel(self):
        # Lowering at 6.25 rad/s, power gone at once: 20 ms of falling, then (37.8 + 0.4 - 17.3) N.m / 0.222 kg.m2 of braking = 26 deg.
        J = jt.JOINTS['heavy']; hand = report()['heavy']['stop_while_lowering']['travel_deg']; self.assertAlmostEqual(hand, 26.2, delta=.2)
        w = df.layered('heavy', 'moteus set up', [dict(moving=True, sign=-1., frac=.5)], df.SLIP, df.QUICK, df.HELD)
        self.assertAlmostEqual(math.degrees(w['travel_rad']) / hand, 1, delta=.15)

    def test_out_of_range_alone_hides_a_raising_fault(self):
        # A joint that stops, coasts back or reverses inside the range it was going to cover scores zero. So the study also reports travel after the fault.
        w = df.layered('heavy', 'moteus set up', [dict(moving=True, sign=1., frac=.5)], df.SLIP, df.QUICK, df.HELD)
        self.assertLess(math.degrees(w['out_rad']), .5); self.assertGreater(math.degrees(w['travel_rad']), 5); self.assertGreater(math.degrees(w['depart_rad']), 5)


class Supervised(unittest.TestCase):
    STILL = [dict(moving=False, hold=.3)]

    def test_messages_change_nothing_in_the_drive(self):
        with tempfile.TemporaryDirectory(dir=df.BUILD) as d:
            c = jt.case('arm', 'moteus set up', moving=True, sign=-1., duration=.3); a, b = bm.run(c), bm.run(bm.merge(c, df.tap(c, d, 0)))
        self.assertEqual((a['theta_end'], a['i_peak_a'], a['code_status']), (b['theta_end'], b['i_peak_a'], b['code_status']))

    def test_the_fault_code_travels_as_a_message(self):
        # The drive notices the slip within 0.2 ms. The next 1 ms poll carries it, and the reply is read 1 ms later: 1 to 3 ms in all.
        w = df.layered('heavy', 'moteus set up', self.STILL, df.SLIP, df.QUICK, df.HELD); self.assertEqual(w['why'], ['drive reports a fault']); self.assertTrue(.001 < w['trip_s'] < .0031, w['trip_s'])
        # Lose every reply from the fault on: the silence limit acts instead.
        w = df.layered('heavy', 'moteus set up', self.STILL, df.SLIP, df.QUICK, df.HELD, link=dict(block=(jt.T0 - 5e-4, 1.))); self.assertEqual(w['why'], ['no reply']); self.assertTrue(.007 < w['trip_s'] < .0101, w['trip_s'])

    def test_silence_limit(self):
        # A frozen drive stops answering. Newest reply is up to 1 ms old at the freeze, limit 8 ms, 1 ms clock: 7 to 10 ms.
        w = df.layered('heavy', 'moteus stock', self.STILL, 'frozen processor', df.QUICK, df.HELD); self.assertEqual(w['why'], ['no reply']); self.assertTrue(.007 < w['trip_s'] < .0101, w['trip_s'])
        # A healthy drive behind a bus blocked for 4 ms: 8 ms rides through, our first limit of 3 ms does not.
        block = dict(block=(jt.T0 + .02, 4e-3))
        for limit, trips in ((8e-3, 0), (3e-3, 1)):
            w = df.layered('heavy', 'moteus set up', self.STILL, 'host silent', df.QUICK, df.HELD, link=block, silent=limit, after=.05); self.assertEqual(w['tripped'], trips)

    def test_each_path_acts_at_its_own_time(self):
        with tempfile.TemporaryDirectory(dir=df.BUILD) as d:
            J = jt.JOINTS['heavy']; c = jt.case('heavy', 'moteus stock', duration=.3, more=bm.merge(df.braked(J), {'faults': [{'t': .15, 'type': 'hang'}]}))
            r = bm.run(bm.merge(c, df.supervisor(J, d, 0, False, False, (5e-3, 1e-6, .02)))); t, _ = df.log(d, 0)
        for key, late in (('ext_off_t', 5e-3), ('supply_cut_t', 1e-6), ('brake_t', .02)): self.assertAlmostEqual(r[key] - t, late, delta=5e-6)

    def test_reset_goes_before_the_supply(self):
        # Our first text said to cut the supply first. With 68 uF left beside a stuck drive the winding current then has nowhere to go: far above the 54 V limit.
        from studies.resetstop import motor
        c = {'bus': {'local_c_f': motor.CAP['heavy'] * motor.KEEP}}; v = {o: df.layered('heavy', 'moteus set up', self.STILL, 'stuck at full voltage', df.ORDERS[o], extra=c)['vbus_max'] for o in df.ORDERS}
        self.assertLess(v['reset first, supply 3 ms later'], 54); self.assertGreater(v['supply first, reset 3 ms later'], 54); self.assertGreater(v['both together'], 54)

    def test_frozen_encoder_at_rest_is_invisible(self):
        # Nothing the supervisor or the drive can measure has changed.
        w = df.layered('heavy', 'moteus set up', self.STILL, 'encoder frozen', df.QUICK, df.HELD); self.assertEqual((w['tripped'], w['noticed']), (0, 0)); self.assertLess(w['down_rad'], 2e-3)

    def test_planted_blind_supervisor(self):
        # Take every rule away: a freeze is no longer caught.
        w = df.layered('heavy', 'moteus stock', self.STILL, 'frozen processor', df.QUICK, df.HELD, off=df.RULES); self.assertEqual(w['tripped'], 0)

    def test_quoted_supervisor_and_watchdog_facts(self):
        v = Path(bm.TOP, 'vendor')
        if not v.exists(): self.skipTest('vendor sources absent')
        self.assertIn('IWDG_Enable();', (v / 'bldc/timeout.c').read_text())
        for tree in ('moteus/fw', 'mjlib/mjlib/micro', 'ODrive/Firmware/MotorControl', 'ODrive/Firmware/Board'):
            self.assertTrue((v / tree).is_dir(), tree)
            for f in (v / tree).rglob('*.[ch]*'):
                if f.is_file(): self.assertNotRegex(f.read_text(errors='replace'), r'IWDG->KR|IWDG_KR|IWDG_Enable|HAL_IWDG_Init', str(f))


if __name__ == '__main__':
    unittest.main()
