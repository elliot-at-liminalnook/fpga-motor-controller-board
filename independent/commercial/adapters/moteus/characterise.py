#!/usr/bin/env python3
"""Characterise the real moteus control code. SPDX-License-Identifier: MIT

    bin/light python3 adapters/moteus/characterise.py bandwidth|current|increments_c1|increments_n1|increments_x1|deadtime|deadtime_steps|thermal|impedance|encoder|faults|cogging|features
Controller: vendor code executed. Motor, bridge, sensors and noise: our
simulation. Results go to build/moteus/<name>.json. Nothing here is a measurement.
"""
import ctypes as ct, json, math, sys
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOP))
from bench import bm  # noqa: E402

BOARDS = {'c1': 'libmoteus', 'n1': 'libmoteus_n1', 'x1': 'libmoteus_x1'}
LSB = {'c1': 3.3 / 4096 / (.002 * 20), 'n1': 3.3 / 4096 / (.0005 * 20), 'x1': 3.3 / 4096 / (.0005 * 20)}  # A per code, gain 20
RATE = {'c1': 30000, 'n1': 20000, 'x1': 15000}
TAU = 2 * math.pi


# ---------------------------------------------------------------- direct access, no plant
class Board(ct.Structure):
    _fields_ = [('pwm_hz', ct.c_double), ('control_halves', ct.c_int), ('latch_halves', ct.c_int), ('sample_offset_s', ct.c_double), ('shunt_ohm', ct.c_double),
                ('csa_gain', ct.c_double), ('adc_vref', ct.c_double), ('csa_bias_v', ct.c_double), ('adc_bits', ct.c_int), ('current_channels', ct.c_int),
                ('vbus_scale', ct.c_double), ('deadtime_s', ct.c_double), ('max_duty', ct.c_double), ('low_side_sense', ct.c_int),
                ('sense_mask', ct.c_int), ('vphase_scale', ct.c_double)]
class Config(ct.Structure):
    _fields_ = [('pole_pairs', ct.c_int)] + [(k, ct.c_double) for k in 'r_ohm l_h kt_nm_a flux_wb vbus_nominal i_max_a v_max_v current_bw_hz'.split()] + [
        ('enc_cpr', ct.c_uint32), ('enc_sign', ct.c_int), ('enc_elec_offset_rad', ct.c_double), ('phase_swap', ct.c_int), ('kp_nm_rad', ct.c_double),
        ('kd_nm_s_rad', ct.c_double), ('watchdog_s', ct.c_double), ('adc_offset_code', ct.c_double * 3)]
class Obs(ct.Structure):
    _fields_ = [('seq', ct.c_uint32), ('adc_i', ct.c_int32 * 3), ('adc_vbus', ct.c_int32), ('enc', ct.c_uint32), ('enc_ok', ct.c_int), ('enc2', ct.c_uint32),
                ('enc2_ok', ct.c_int), ('aux', ct.c_int32), ('aux_ok', ct.c_int), ('temp_fet_c', ct.c_double), ('temp_motor_c', ct.c_double),
                ('adc_v', ct.c_int32 * 3), ('adc_v_ok', ct.c_int)]
class Cmd(ct.Structure):
    _fields_ = [('mode', ct.c_int)] + [(k, ct.c_double) for k in 'id_a iq_a torque_nm pos_rad vel_rad_s kp_nm_rad kd_nm_s_rad ff_nm max_torque_nm'.split()]
class Out(ct.Structure):
    _fields_ = [('duty', ct.c_double * 3), ('enable', ct.c_int), ('brake', ct.c_int), ('latch_halves', ct.c_int)]
class Tele(ct.Structure):
    _fields_ = [(k, ct.c_double) for k in 'id_a iq_a torque_nm pos_rad vel_rad_s vbus_v'.split()] + [('mode', ct.c_int), ('fault', ct.c_int), ('note', ct.c_char * 64)]
P = ct.POINTER
class Api(ct.Structure):
    _fields_ = [('abi', ct.c_uint32)] + [(k, ct.c_char_p) for k in ('name', 'code_status', 'source_commit', 'license')] + [
        ('board', ct.CFUNCTYPE(None, P(Board))), ('init', ct.CFUNCTYPE(ct.c_int, P(Board), P(Config))), ('command', ct.CFUNCTYPE(ct.c_int, P(Cmd))),
        ('step', ct.CFUNCTYPE(ct.c_int, P(Obs), P(Out))), ('telemetry', ct.CFUNCTYPE(None, P(Tele))), ('set_option', ct.CFUNCTYPE(ct.c_int, ct.c_char_p, ct.c_double))]
MODE = dict(stop=0, current=1, torque=2, position=3, impedance=4, velocity=5)


class Direct:
    """Drives one adapter with hand-made converter codes. No motor: open loop."""
    def __init__(self, board='c1', options=None, **cfg):
        self.lib = ct.CDLL(bm.adapter(BOARDS[board])); self.lib.bm_get_api.restype = P(Api); self.a = self.lib.bm_get_api().contents
        self.option('clear_settings', 0)
        for k, v in (options or {}).items():
            assert self.option(k, v) == 0, k
        self.b = Board(); self.a.board(ct.byref(self.b))
        c = Config(pole_pairs=7, r_ohm=.05, l_h=30e-6, flux_wb=.0026, vbus_nominal=24, enc_cpr=65536, enc_sign=1)
        for k, v in cfg.items():
            setattr(c, k, v)
        self.rc = self.a.init(ct.byref(self.b), ct.byref(c)); self.cpr = c.enc_cpr
        self.o, self.out, self.t = Obs(enc_ok=1, temp_fet_c=25, temp_motor_c=25), Out(), Tele()
        self.volts(24); self.codes(2048, 2048, 2048); self.dt = self.b.control_halves / 2 / self.b.pwm_hz
    def option(self, k, v): return self.a.set_option(k.encode(), float(v))
    def volts(self, v): self.o.adc_vbus = round(v / self.b.vbus_scale / 3.3 * 4096)
    def codes(self, *c): self.o.adc_i[:] = [int(x) for x in c]
    def angle(self, rev): self.o.enc = int((rev % 1) * self.cpr) % self.cpr
    def command(self, mode, **k): return self.a.command(ct.byref(Cmd(mode=MODE[mode], **k)))
    def step(self, n=1):
        for _ in range(n):
            self.a.step(ct.byref(self.o), ct.byref(self.out))
        self.a.telemetry(ct.byref(self.t)); return self.t
    @property
    def note(self): return dict(x.split('=') for x in self.t.note.decode().split())


def save(name, d):
    p = TOP / 'build' / 'moteus' / f'{name}.json'
    p.write_text(json.dumps(d, indent=1, default=float)); return d


# ---------------------------------------------------------------- experiments
def bandwidth():
    """Vendor firmware default, vendor tool default, vendor tool ceiling, and settings beyond it."""
    out = {}
    plans = {'c1': [(None, 100), (200, None), (1e9, None), (1e9, 2000)], 'n1': [(None, 100), (200, None), (1e9, None), (1e9, 1500)], 'x1': [(200, None), (1e9, None)]}
    for b, rows in plans.items():
        for want, force in rows:
            opt = {} if force is None else {'servo.pid_dq_hz': force}
            r = bm.bandwidth(BOARDS[b], 'mj5208', 3., amp=1., more={'config': {'current_bw_hz': want or 200}, 'options': opt})
            hz = force or min(want, RATE[b] / 30)
            out[f'{b} {hz:.0f} Hz'] = {k: r.get(k) for k in ('ok', 'why', 'bw_3db_hz', 'bw_90deg_hz', 'peak_gain', 'crossover_hz', 'phase_margin_deg')}
    # n1 board with the PWM rate the vendor also allows: 60 kHz carrier, 30 kHz control.
    r = bm.bandwidth(BOARDS['n1'], 'mj5208', 3., amp=1., more={'config': {'current_bw_hz': 1e9}, 'board': {'pwm_hz': 60000, 'control_halves': 4, 'latch_halves': 3}})
    out['n1 at 60 kHz PWM, 1000 Hz'] = {k: r.get(k) for k in ('ok', 'why', 'bw_3db_hz', 'bw_90deg_hz', 'peak_gain', 'crossover_hz', 'phase_margin_deg')}
    return save('bandwidth', out)


STREAM = 'development'   # never a fallback: a bad default here once opened 'confirmation' (README)


def unit(k, b, noise=None):
    d = bm.device(STREAM, k, 3.3 / (.04 if b == 'c1' else .01))
    if noise is not None:
        d['sense']['noise_codes'] = noise
    return d


# Vendor's own noise figure for its fixture: 0.36 A rms per phase, gain 20
# (fw/test/simulation_fixture.h:198-201). Board not named; 0.5 mohm shunts assumed.
VNOISE = .36 / LSB['n1']


def current(n=12):
    """Mean and 10-100 Hz error of the true q current over simulated units, dead time on."""
    out = {}
    for b in BOARDS:
        for noise in (.6, VNOISE):
            for iq in (0., .05, .5, 5.):
                rows = [bm.current(BOARDS[b], 'mj5208', iq, 0., settle=.06, more=unit(k, b, noise)) for k in range(n)]
                rows = [r for r in rows if r['ok'] and r['live']]
                e = np.array([r['error_a'] for r in rows]); w = np.array([r['band_a'] for r in rows])
                out[f'{b} noise {noise:.1f} codes, {iq} A'] = dict(units=len(rows), mean_abs_error_ma=1e3 * np.abs(e).mean(), worst_ma=1e3 * np.abs(e).max(), band_rms_ma=1e3 * np.median(w))
    return save('current', out)


def increments(b, n=3):
    """5 and 50 mA steps of the true mean current: 30 randomised pairs (bench screen), n units."""
    out = {}
    for noise in (.6, VNOISE):
        for d in (.005, .05):
            for base in (0., 2.):
                rs = [bm.increments(BOARDS[b], 'mj5208', base, d, more=unit(k, b, noise)) for k in range(n)]
                out[f'{b} noise {noise:.1f} codes, base {base} A, step {1e3 * d:.0f} mA'] = dict(
                    change_ma=[1e3 * r.get('mean_change_a', math.nan) for r in rs], ci95_ma=[1e3 * r.get('ci95_a', math.nan) for r in rs], signs=[r.get('signs') for r in rs], passed=[r.get('passed') for r in rs])
    return save(f'increments_{b}', out)
def increments_c1(): return increments('c1')
def increments_n1(): return increments('n1')
def increments_x1(): return increments('x1')


def encoder():
    """Open-loop frequency response of the vendor's position/speed filter, from encoder words only."""
    out = {}
    for hz in (100, 200, 400, 1000, 3000):
        d = Direct('c1', {'motor_position.sources.0.pll_filter_hz': hz}); rows = []
        for ratio in (.1, .2, .26, .5, 1., 1.5):
            f = ratio * hz; amp = min(.02, 3 / f); n = int(max(4 / f, 6 / hz) / d.dt); m = max(1, round(2 / f / d.dt)); sig = []
            for k in range(n + m):
                x = amp * math.sin(TAU * f * k * d.dt); d.angle(.5 + x); t = d.step()
                if k >= n: sig.append((k * d.dt, t.vel_rad_s / TAU, d.lib and t.pos_rad / TAU))
            q = np.array(sig); A = np.column_stack([np.sin(TAU * f * q[:, 0]), np.cos(TAU * f * q[:, 0]), np.ones(len(q))])
            v = np.linalg.lstsq(A, q[:, 1], rcond=None)[0]; rows.append((f, math.hypot(v[0], v[1]) / (amp * TAU * f)))
        r = np.array(rows); k = int(np.argmax(r[:, 1] < 2**-.5)); u = math.log(2**-.5 / r[k - 1, 1]) / math.log(r[k, 1] / r[k - 1, 1])
        out[f'filter {hz} Hz'] = dict(speed_3db_hz=r[k - 1, 0] * (r[k, 0] / r[k - 1, 0])**u, hand_hz=math.sqrt(math.sqrt(2) - 1) * hz / 2.48)
    return save('encoder', out)


def impedance():
    """Virtual spring and damper on a free 5208-class motor: static stiffness, then ring frequency and damping."""
    out = {}; J = bm.MOTORS['mj5208']['rotor_j']
    for b in BOARDS:
        for label, opt in (('tool default filter', {}), ('widest filter', {'motor_position.sources.0.pll_filter_hz': RATE[b] / 10})):
            for kp, zeta in ((1., .3), (5., .3), (20., .3)):
                kd = 2 * zeta * math.sqrt(kp * J); T = .1; base = {'t': 0, 'mode': 'impedance', 'pos_rad': 0, 'kp_nm_rad': kp, 'kd_nm_s_rad': kd}
                r = bm.run(bm.case(BOARDS[b], 'mj5208', free=True, duration=.5, more={'commands': [base], 'options': opt, 'motor': {'theta0_rad': 0},
                           'faults': [{'t': .1, 'type': 'ext_torque', 'value': T}, {'t': .35, 'type': 'ext_torque', 'value': T}], 'duration_s': .6}), trace=True)
                if not r.ok: out[f'{b} {label} kp {kp}'] = dict(error=r.err or 'refused'); continue
                t, th = r.tr['t'], r.tr['th']; end = th[(t > .3) & (t < .35)].mean(); end2 = th[t > .55].mean(); over = th[(t > .1) & (t < .35)].max() / end - 1
                z = -math.log(over) / math.hypot(math.pi, math.log(over)) if 0 < over < 1 else (0. if over >= 1 else 1.)
                out[f'{b} {label} kp {kp}'] = dict(asked_kp=kp, static_kp=T / (end2 - end), asked_zeta=zeta, zeta_seen=z, natural_hz=math.sqrt(kp / J) / TAU, fault=r['tele_fault'])
    return save('impedance', out)


def faults():
    """What each fault does: vendor status code, whether the bridge goes off, and how far the shaft travels."""
    out = {}; J = 1e-4
    hold = {'t': 0, 'mode': 'impedance', 'pos_rad': 0, 'kp_nm_rad': 2., 'kd_nm_s_rad': .02, 'ff_nm': 0}
    spin = {'t': 0, 'mode': 'velocity', 'vel_rad_s': 40.}; cur = {'t': 0, 'mode': 'current', 'iq_a': 2.}
    def one(name, cmd, fault, **more):
        c = bm.case(BOARDS['c1'], 'mj5208', free=True, duration=.6, more=bm.merge({'commands': [cmd] if isinstance(cmd, dict) else cmd, 'faults': [fault], 'mech': {'rotor_j': J, 'friction': {'viscous': 1e-4}}, 'config': {'watchdog_s': .02}}, more))
        r = bm.run(c, trace=True)
        if not r.ok: out[name] = dict(error=r.err or f"init {r.get('init')}"); return
        f = r['faults'][0]; out[name] = dict(code=r['tele_fault'], code_after_ms=None if r['tele_fault_t'] is None else 1e3 * (r['tele_fault_t'] - fault['t']), bridge_off_after_ms=None if r['disabled_t'] is None else 1e3 * (r['disabled_t'] - fault['t']),
                                             speed_end=r['speed_end'], iq_end=float(r.tr['iq'][-300:].mean()), travel_rad=f['travel_out_rad'], i_peak=r['i_peak_a'], vbus_max=r['vbus_max'])
    lost = {'t': .3, 'type': 'host_loss'}
    for m, n in ((0, 'stopped'), (10, 'decelerate, hold'), (12, 'zero velocity, default'), (15, 'brake')):
        one(f'host lost, timeout_mode {m} ({n})', spin, lost, options={'servo.timeout_mode': m})
    one('host lost in current mode', cur, lost); one('host lost in torque command', {'t': 0, 'mode': 'torque', 'torque_nm': .0546}, lost)
    one('encoder lost, frames flagged', spin, {'t': .3, 'type': 'enc_drop'}); one('encoder dead line, onboard driver', spin, {'t': .3, 'type': 'enc_drop'}, options={'encoder_fail': 1})
    one('encoder frozen', spin, {'t': .3, 'type': 'enc_freeze'}); one('encoder frozen, fault_velocity_error 3 rev/s set', spin, {'t': .3, 'type': 'enc_freeze'}, options={'servo.fault_velocity_error': 3})
    one('encoder jumps 0.2 rad', hold, {'t': .3, 'type': 'enc_jump', 'value': .2})
    one('current reading stuck at zero', spin, {'t': .3, 'type': 'adc_zero', 'ch': 0}); one('current reading stuck high', spin, {'t': .3, 'type': 'adc_stuck', 'ch': 0, 'value': 4095}, motor={'flux_half_a': 0})
    one('motor phase open', spin, {'t': .3, 'type': 'open_phase', 'ch': 0}); one('supply lost', spin, {'t': .3, 'type': 'bus_loss'}, bus={'c_f': 50e-6})
    one('supply refuses braking energy', [spin | {'vel_rad_s': 300.}, {'t': .3, 'mode': 'velocity', 'vel_rad_s': 0.}], {'t': .3, 'type': 'bus_refuse'}, options={'servo.default_accel_limit': 5000}, bus={'c_f': 200e-6})
    one('leads V and W swapped while running', spin, {'t': .3, 'type': 'lead_swap'})
    # Faults the shared runner has no name for: hand-made codes, no motor.
    def direct(name, act, **kw):
        d = Direct('c1', watchdog_s=1., **kw); d.command('current', iq_a=0.); d.step(1500); a = d.t.mode; act(d); n = 0
        while n < 9000 and d.t.fault == 0: d.step(1); n += 1
        first = d.t.fault; d.step(900); out[name] = dict(mode_before=a, code=first, code_after_ms=1e3 * n * d.dt if first else None, bridge_on_end=d.out.enable, note=d.t.note.decode())
    direct('gate driver fault pin', lambda d: d.option('driver_fault', 1)); direct('bus above 54 V', lambda d: d.volts(55)); direct('bus at 3.5 V', lambda d: d.volts(3.5))
    direct('FET sensor 80 C', lambda d: setattr(d.o, 'temp_fet_c', 80.))
    d = Direct('c1'); d.codes(2300, 2048, 2048); d.command('current', iq_a=0.); d.step(1500); out['offset 252 codes at enable'] = dict(code=d.t.fault, bridge_on_end=d.out.enable)
    return save('faults', out)


def cogging():
    """Run the vendor's table procedure on a cogging motor, then compare torque ripple with and without the table."""
    b, m = 'c1', 'mj5208'; cog = {'cogging': [[42, .01, .4], [84, .003, 1.1]], 'rotor_j': 5.6e-5}; poles = 14; w = TAU * 2 / poles
    gains = {'config': {'kp_nm_rad': 3., 'kd_nm_s_rad': .03}, 'options': {'servo.pid_position.ki': 20 * TAU, 'servo.pid_position.ilimit': .05}}
    acc = [[], []]
    for j, sg in enumerate((-1, 1)):
        # one electrical-symmetric 1/7 turn covers whole periods of both cogging orders; the tool sweeps a full turn
        r = bm.run(bm.case(BOARDS[b], m, free=True, duration=1.9, more=bm.merge({'mech': cog, 'commands': [{'t': 0, 'mode': 'velocity', 'vel_rad_s': sg * w}]}, gains)), trace={'t0': .5})
        if not r.ok: return save('cogging', dict(error=r.err))
        acc[j] = (r.tr['th'], r.tr['tele_iq'])
    N = 1024; part = N // 7
    tab = np.zeros(N); cnt = np.zeros(N)
    for th, iq in acc:
        for rep in range(7):   # shift by whole sevenths of a turn: the simulated motor repeats there
            i = (((th + rep * TAU / 7) / TAU % 1) * N).astype(int); np.add.at(tab, i, iq); np.add.at(cnt, i, 1)
    avg = tab / np.maximum(cnt, 1); scale = np.abs(avg).max() / 127
    table = {'motor.cogging_dq_scale': scale, **{f'motor.cogging_dq_comp.{i}': int(x / scale) for i, x in enumerate(avg)}}
    out = dict(empty_bins=int((cnt == 0).sum()), table_peak_a=float(np.abs(avg).max()), hand_peak_a=float(max(abs(-.01 * np.sin(42 * x + .4) - .003 * np.sin(84 * x + 1.1)) for x in np.linspace(0, TAU, 9999)) / bm.MOTORS[m]['kt_nm_a']))
    for mode, cmd in (('position-family torque command', {'mode': 'torque', 'torque_nm': .05}), ('current command', {'mode': 'current', 'iq_a': .05 / bm.MOTORS[m]['kt_nm_a']})):
        for name, opt in (('no table', {}), ('with table', table)):
            r = bm.run(bm.case(BOARDS[b], m, speed=2 * w, duration=.8, more={'mech': {**cog, 'mode': 'imposed'}, 'commands': [{'t': 0, **cmd}], 'options': opt}), trace={'t0': .1})
            out[f'{mode}, {name}: shaft torque ripple mNm rms'] = float(1e3 * np.std(r.tr['tout'])) if r.ok else r.err
    return save('cogging', out)


def features():
    """Presence tests of functions Revision E lists as reasons to exist."""
    out = {}; m = 'mj5208'
    kt = bm.MOTORS['P']['kt_nm_a']; base = 24 / math.sqrt(3) / (kt / 1.5)      # rad/s where back-EMF peak equals the largest phase voltage
    for on in (0, 1):
        r = bm.run(bm.case(BOARDS['c1'], 'P', free=True, duration=1.2, more={'commands': [{'t': 0, 'mode': 'velocity', 'vel_rad_s': 1.25 * base}], 'config': {'kd_nm_s_rad': 1e-3}, 'options': {'servo.fw.enable': on, 'servo.default_accel_limit': 400}, 'mech': {'friction': {'viscous': 1e-6}, 'rotor_j': 5e-6}}), trace=True)
        out[f'field weakening {on}'] = dict(speed_over_base=r['speed_end'] / base, id_end=float(r.tr['id'][-300:].mean()), fault=r['tele_fault']) if r.ok else dict(error=r.err)
    r = bm.run(bm.case(BOARDS['c1'], m, free=True, duration=.6, more={'commands': [{'t': 0, 'mode': 'position', 'pos_rad': 0}, {'t': .1, 'mode': 'position', 'pos_rad': 6.}], 'options': {'servo.default_accel_limit': 50, 'servo.default_velocity_limit': 5}, 'config': {'kp_nm_rad': 3, 'kd_nm_s_rad': .03}}), trace=True)
    s = r.tr['w']; k = (s > .2 * 5 * TAU) & (s < .8 * 5 * TAU) & (r.tr['t'] < .1 + .12); a = np.polyfit(r.tr['t'][k], s[k], 1)[0] / TAU
    out['trajectory, limits 50 rev/s2 and 5 rev/s'] = dict(accel_rev_s2=a, top_rev_s=s.max() / TAU, end_rad=r['theta_end'])
    for hot in (1, 0):
        r = bm.run(bm.case(BOARDS['c1'], m, iq=15., duration=.4, more={'options': {'servo.fet_junction_hot_start': hot}, 'windows': [{'t0': .05, 't1': .1}, {'t0': .35, 't1': .4}]}))
        out[f'15 A stall on c1, hot-start thermal model {hot}'] = dict(iq_50_100ms=r.win(0)['iq'], iq_350_400ms=r.win(1)['iq'], fault=r['tele_fault'])
    for src in (0, 1):                                      # 10:1 gear with 0.05 rad output backlash and a constant load
        opt = {'motor_position.rotor_to_output_ratio': .1, **({'output_encoder_cpr': 16384} if src else {})}
        r = bm.run(bm.case(BOARDS['c1'], m, free=True, duration=3., more={'commands': [{'t': 0, 'mode': 'position', 'pos_rad': 0}, {'t': .2, 'mode': 'position', 'pos_rad': .5}], 'options': {**opt, 'servo.default_accel_limit': 5, 'servo.pid_position.ki': 600, 'servo.pid_position.ilimit': 1.}, 'config': {'kp_nm_rad': 20, 'kd_nm_s_rad': .5},
            'encoder2': {'cpr': 16384}, 'mech': {'gear': {'ratio': 10, 'eff': 1, 'backlash_rad': .05, 'k_nm_rad': 2000, 'd_nm_s_rad': 1}, 'load': {'j': 5e-3, 'torque_nm': -.2, 'friction': {'viscous': .05}}}}))
        out[f"position from {'output' if src else 'motor'} encoder, 0.05 rad backlash"] = dict(output_error_mrad=1e3 * (r['theta_out_end'] - .5), fault=r['tele_fault']) if r.ok else dict(error=r.err)
    return save('features', out)


# Vendor's fitted loss constant is diode drop x dead time, per edge (fw/fet_thermal_model.h:180-183,
# values fw/moteus_hw.cc:567,494,653). Dividing by an ASSUMED 0.8 V drop gives an implied gap.
IMPLIED = {'c1': 1.849e-7 / .8, 'n1': 9.453e-8 / .8, 'x1': 7e-7 / .8}


def deadtime():
    """What dead time alone does, with ideal sensors; the firmware does not compensate it."""
    out = {}
    for b in BOARDS:
        for s in (0, 50e-9, IMPLIED[b]):
            for iq in (0., .5):
                r = bm.run(bm.case(BOARDS[b], 'mj5208', speed=5, iq=iq, duration=.41, more={'board': {'deadtime_s': s}, 'config': {'current_bw_hz': 200}}), trace={'t0': .05})
                q = r.tr['iq']; out[f'{b} {1e9 * s:.0f} ns, {iq} A, 5 rad/s'] = dict(iq_error_ma=1e3 * (q.mean() - iq), iq_ripple_rms_ma=1e3 * q.std())
    return save('deadtime', out)


def deadtime_steps():
    """5 mA steps and mean error again with the implied dead time, development units, quiet electronics."""
    out = {}
    for b in BOARDS:
        for base in (0., 2.):
            rs = [bm.increments(BOARDS[b], 'mj5208', base, .005, more=bm.merge(unit(k, b, .6), {'board': {'deadtime_s': IMPLIED[b]}})) for k in range(3)]
            out[f'{b} implied dead time, base {base} A, 5 mA'] = dict(change_ma=[1e3 * r.get('mean_change_a', math.nan) for r in rs], signs=[r.get('signs') for r in rs], passed=[r.get('passed') for r in rs])
        e = [bm.current(BOARDS[b], 'mj5208', .5, 0., settle=.06, more=bm.merge(unit(k, b, .6), {'board': {'deadtime_s': IMPLIED[b]}}))['error_a'] for k in range(12)]
        out[f'{b} implied dead time, 0.5 A mean error'] = dict(average_ma=1e3 * np.abs(e).mean(), worst_ma=1e3 * np.abs(e).max())
    return save('deadtime_steps', out)


def thermal():
    """How long the c1 firmware's cautious power-up FET estimate lasts with the board idle at 25 C."""
    d = Direct('c1'); out = {}
    for t in (1, 10, 30, 60, 90):
        while d.o.seq < t / d.dt: d.o.seq += 3000; d.step(3000)
        out[f'{t} s'] = d.note['junc']
    return save('thermal', out)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        for k, v in globals()[name]().items():
            print(k, {a: ([round(z, 4) if isinstance(z, float) else z for z in x] if isinstance(x, list) else round(x, 4) if isinstance(x, float) else x) for a, x in v.items()} if isinstance(v, dict) else v)
