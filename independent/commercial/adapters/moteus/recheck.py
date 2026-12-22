#!/usr/bin/env python3
"""Numbers behind the corrected README rows. SPDX-License-Identifier: MIT

    bin/light python3 adapters/moteus/recheck.py noise|steps|slew|delay|zero|channel|hang|limits|bus|images   # one section of recheck.json

Vendor code executed on our simulated motor, 'development' units only. 'images' runs the firmware
images in the vendor's emulator instead (build and downloads: emulator/README.md). Nothing here is a measurement.
"""
import json, math, re, subprocess, sys
from pathlib import Path
import numpy as np
from characterise import BOARDS, TAU, TOP, bm, unit
OUT = Path(__file__).resolve().parent / 'recheck.json'
# Converter codes RMS per phase. n1: external/drives/noise.json, equal-phase values, away from and at zero current.
# x1: the vendor's 0.36 A (fw/test/simulation_fixture.h:194-201, rig named at fw/test/simulation_test.cc:1312-1313). c1: unmeasured.
N1, N1_ZERO, X1 = 2.06, 2.93, .36 / (3.3 / 4096 / .01)
CELLS = [('n1', N1), ('n1', N1_ZERO), ('x1', X1), ('c1', N1), ('c1', N1_ZERO), ('c1', X1), ('n1', .6), ('x1', .6), ('c1', .6)]
TONES = (60, 100, 160, 250, 400, 700, 1000, 1300, 1700, 2100, 2500, 3000)


def noise(n=24):
    """Steady error and 10-100 Hz wander of true current at 0.5 A."""
    out = {}
    for b, codes in CELLS:
        r = [bm.current(BOARDS[b], 'mj5208', .5, 0., settle=.06, more=unit(k, b, codes)) for k in range(n)]
        assert all(x['ok'] and x['live'] for x in r)
        e = 1e3 * np.array([x['error_a'] for x in r])
        out[f'{b}, {codes:.2f} codes'] = dict(units=n, mean_abs_ma=np.abs(e).mean(), rms_ma=math.sqrt((e**2).mean()), worst_ma=np.abs(e).max(), wander_ma=1e3 * float(np.median([x['band_a'] for x in r])))
    return out


def steps(n=3):
    """5 mA steps on c1 at the noise measured on n1. The n1 and x1 rows are in external/drives/replay.json."""
    out = {}
    for codes in (N1, N1_ZERO):
        for base in (0., 2.):
            r = [bm.increments(BOARDS['c1'], 'mj5208', base, .005, more=unit(k, 'c1', codes)) for k in range(n)]
            out[f'c1, {codes:.2f} codes, base {base:.0f} A, 5 mA'] = dict(passed=sum(x['passed'] for x in r), of=n, change_ma=[1e3 * x['mean_change_a'] for x in r], signs=[x['signs'] for x in r])
    return out


def sweep(b, bias, amp, hz, options=None, more=None):
    r = bm.bandwidth(BOARDS[b], 'mj5208', bias, amp=amp, span=.08, settle=.04, freqs=TONES, more=bm.merge({'config': {'current_bw_hz': hz}, 'options': options or {}}, more))
    return {k: r[k] for k in ('bw_3db_hz', 'crossover_hz', 'phase_margin_deg')}


def slew():
    off = {'servo.max_current_desired_rate': 0}
    return {f'{b}, {a} A swing on {bias:.0f} A, limit {"off" if o else "on"}': sweep(b, bias, a, 1e9, o) for b, bias, a in (('c1', 3., 1.), ('c1', 3., .3), ('n1', 6., 5.)) for o in ({}, off)}


def delay():
    return {f'c1, 1000 Hz, {a} A swing, duty after one half period': sweep('c1', 3., a, 1e9, {'latch_halves_current_mode': 1}) for a in (1., .3)}


def zero():
    s = bm.merge({'sense': {'noise_codes': .6}}, bm.stage('moteus_c1'))
    return {f'c1, 200 Hz, {a} A swing on {bias:.0f} A, 50 ns dead time': sweep('c1', bias, a, 200, None, s) for bias, a in ((0., 2.), (0., .3), (3., 1.))}


def one(b, cmd, fault, dur=.6, options=None, **more):
    r = bm.run(bm.case(BOARDS[b], 'mj5208', duration=dur, more=bm.merge({'commands': cmd if isinstance(cmd, list) else [cmd], 'faults': fault if isinstance(fault, list) else [fault], 'options': options or {}, 'config': {'watchdog_s': .02}}, more)), trace=True)
    assert r.ok, r.err
    amp = np.hypot(r.tr['id'], r.tr['iq']); ms = lambda t: None if t is None else 1e3 * (t - .3)
    return r, dict(fault=r['tele_fault'], fault_after_ms=ms(r['tele_fault_t']), bridge_off_after_ms=ms(r['disabled_t']), peak_a=float(amp.max()), end_a=float(amp[-200:].mean()), bus_peak_v=r['vbus_max'])


FREE = {'mode': 'free', 'rotor_j': 1e-4, 'friction': {'viscous': 1e-4}}
SPIN = lambda w: {'t': 0, 'mode': 'velocity', 'vel_rad_s': w}


def channel():
    """One current channel reads zero or half. Shaft turned slowly so every angle is met."""
    return {f'c1, 5 A asked, channel x{g}': one('c1', {'t': 0, 'mode': 'current', 'iq_a': 5}, {'t': .3, 'type': 'gain_step', 'ch': 0, 'value': g}, mech={'speed_rad_s': 5.})[1] for g in (0, .5)}


def hang():
    """Processor stops, timers keep the last duty. 0.1 Nm opposes the motion."""
    return {f'c1, from {rev} rev/s': one('c1', SPIN(rev * TAU), {'t': .3, 'type': 'hang'}, mech={**FREE, 'load': {'torque_nm': -.1}})[1] for rev in (2, 10)}


def limits():
    """fault_position_error 0.05 rev and fault_velocity_error 3 rev/s both set."""
    o = {'servo.fault_position_error': .05, 'servo.fault_velocity_error': 3}; out = {}
    for n, f in (('frozen', {'t': .3, 'type': 'enc_freeze'}), ('half-turn slip', {'t': .3, 'type': 'enc_jump', 'value': math.pi / 7})):
        for m, c in (('velocity command', SPIN(40.)), ('current mode', {'t': 0, 'mode': 'current', 'iq_a': 2})):
            out[f'c1, {n}, {m}'] = one('c1', c, f, options=o, mech=FREE)[1]
    for b in BOARDS:
        r, d = one(b, SPIN(0.), [{'t': .3, 'type': 'enc_freeze'}, {'t': .35, 'type': 'ext_torque', 'value': .05}], dur=1.35, options={**o, 'servo.fault_position_error': .1, 'servo.fault_velocity_error': 2}, mech=FREE)
        out[f'{b}, frozen at rest, then 0.05 Nm push'] = {**d, 'turned_rev': float((r.tr['th'][-1] - r.tr['th'][0]) / TAU)}
    return out


def bus():
    """Stop from 300 rad/s into a supply that cannot absorb energy, 200 uF."""
    c = [SPIN(300.), {'t': .3, 'mode': 'velocity', 'vel_rad_s': 0.}]
    return {f'c1, {a} rev/s2': one('c1', c, {'t': .3, 'type': 'bus_refuse'}, options={'servo.default_accel_limit': a}, mech=FREE, bus={'c_f': 200e-6})[1] for a in (5000, 50)}


def images():
    """final_timer, processor cycles from sample to the end of the control step. The duty write comes 91 to 105 cycles earlier in emulator/results/timing.jsonl."""
    fw = {'pinned': TOP / 'build/firmware/moteus.elf', 'release 1.2.1': next((TOP / 'data/raw/moteus').glob('moteus-fw-1.2.1*.elf'))}; out = {'half period at 30 kHz': 170e6 / 60000}
    for n, f in fw.items():
        for m, c in (('current mode', 'd dq 0 1'), ('position mode', 'd pos nan 0 nan')):
            t = subprocess.check_output([TOP / 'build/firmware/vendor-emulator', '--board=c1', '--motor', f, '300', 'conf set motor.poles 14', 'conf set motor.resistance_ohm 0.047', 'conf set motor.inductance_d_H 2.86e-5',
                                         'conf set motor.inductance_q_H 2.86e-5', 'conf set motor.Kv 304', c, '1500'], text=True)
            out[f'c1, {n}, {m}'] = [int(x) for x in re.findall(r'final_timer: min=(\d+) max=(\d+)', t)[-1]]
    return out


if __name__ == '__main__':
    for s in sys.argv[1:]:
        new = globals()[s](); print(s, json.dumps(new, indent=1), flush=True)
        d = json.loads(OUT.read_text()) if OUT.exists() else {}; d[s] = new      # read late: sections may run side by side
        OUT.write_text(json.dumps(dict(sorted(d.items())), indent=1, default=float) + '\n')
