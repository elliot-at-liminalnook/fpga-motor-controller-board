"""The same set of trials for ODrive v0.5.6 and SimpleFOC v2.4.0. SPDX-License-Identifier: MIT
run from independent/commercial:  bin/light python3 adapters/odrive/characterise.py odrive|simplefoc [part ...]
Parts: loop low wait steps steps_fast hold cogging faults setup. Output: adapters/<name>/results.json (merged part by part)."""
import hashlib, json, math, os, sys, tempfile
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(TOP))
from bench import bm

LIB = {'odrive': 'libodrive56', 'simplefoc': 'libsimplefoc'}
BASE = {   # maker-recommended settings, reasons in each README
    'odrive': lambda m: {'board': {'csa_gain': 80 if bm.MOTORS[m]['i_max_a'] <= 20 else 40}, 'config': {'current_bw_hz': 0}, 'options': {'bEMF_FF_enable': 1}},
    'simplefoc': lambda m: {'config': {'current_bw_hz': 0}}}
MOTORS = {'odrive': ['P', 'H', 'M83', 'mj5208'], 'simplefoc': ['P', 'mj5208', 'H']}
BW = {'odrive': [0, 440, 550, 660, 1100], 'simplefoc': [250, 500, 750, 1000]}   # 0 = maker default (1000 rad/s)
DEAD_ODRIVE = 20 / 168e6 + 50e-9 + 450e-9 * 18 / 150   # processor 119 ns + gate driver 104 ns, sources in adapters/odrive/README.md
KP = {'P': (.05, 1e-3), 'H': (4., .08), 'M83': (4., .08), 'mj5208': (.6, .012)}  # stiffness N m/rad, damping N m s/rad


def base(a, m, more=None):
    return bm.merge(BASE[a](m), more)


def span(a, m):
    return 3.3 / (.0005 * BASE['odrive'](m)['board']['csa_gain']) if a == 'odrive' else 3.3 / (.003 * 64 / 7)


def probed(a, c, **kw):
    """Run one case and also read what the vendor code calibrated or computed."""
    with tempfile.TemporaryDirectory() as d:
        k = a.upper() + '_PROBE_OUT'
        os.environ[k] = d + '/p.json'
        try:
            r = bm.run(c, **kw)
        finally:
            del os.environ[k]
        p = Path(d, 'p.json')
        return r, json.loads(p.read_text()) if p.exists() else {}


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items() if k not in ('hz', 'T', 'L', 'runs', 'result')}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (float, np.floating)):
        return float(f'{x:.5g}') if math.isfinite(x) else str(float(x))
    return int(x) if isinstance(x, np.integer) else x


def loop(a):
    out = {}
    for m in MOTORS[a]:
        for bw in BW[a]:
            for hz in ([None] if a == 'odrive' else [5000, 10000]):
                if hz and bw > .1 * hz:
                    continue
                mo = base(a, m, {'config': {'current_bw_hz': bw}, **({'options': {'loop_hz': hz}} if hz else {})})
                r = bm.bandwidth(LIB[a], m, bias=.2 * bm.MOTORS[m]['i_max_a'], more=mo)
                r['step'] = bm.step(LIB[a], m, 0, .3 * bm.MOTORS[m]['i_max_a'], more=mo)
                out[f'{m} bw={bw or "default"}' + (f' loop={hz}' if hz else '')] = r
    if a == 'odrive':      # the second feed-forward switch adds R*i as well: faster, but it rings
        mo = base(a, 'H', {'options': {'R_wL_FF_enable': 1}})
        out['H bw=default R_wL_FF on'] = {**bm.bandwidth(LIB[a], 'H', bias=12, more=mo), 'step': bm.step(LIB[a], 'H', 0, 18, more=mo)}
    if a == 'simplefoc':   # what a user gets who never calls tuneCurrentController
        mo = base(a, 'P', {'options': {'library_default_gains': 1}})
        out['P library default gains'] = {**bm.bandwidth(LIB[a], 'P', bias=1, more=mo), 'step': bm.step(LIB[a], 'P', 0, 1.5, more=mo)}
        mo = base(a, 'P', {'config': {'current_bw_hz': 1000, 'r_err': 1.72, 'l_err': .54}})   # what its own motor measurement returned, see `setup`
        out['P self-measured motor bw=1000 loop=10000'] = {**bm.bandwidth(LIB[a], 'P', bias=1, more=mo), 'step': bm.step(LIB[a], 'P', 0, 1.5, more=mo)}
    return out


def low(a, units=4):
    """Mean current error near zero with dead time on. Unit 0 is a perfect board."""
    out = {}
    for m in ('P', 'mj5208') if a == 'simplefoc' else ('P', 'H'):
        M = bm.MOTORS[m]
        f = M['fine_a']
        for w in (0, M['speeds'][1]):
            for iq in (0, f, 10 * f, .1 * M['i_max_a']):
                rows = []
                for u in range(units + 1):
                    mo = base(a, m, bm.device('development', u, span(a, m)) if u else None)
                    rows.append(bm.current(LIB[a], m, iq, w, more=mo))
                e = [x.get('error_a', math.nan) for x in rows]
                out[f'{m} speed={w} iq={iq:g}'] = dict(perfect_error_a=e[0], perfect_id_a=rows[0].get('id_a'), perfect_band_a=rows[0].get('band_a'), unit_errors_a=e[1:], limit_a=rows[0].get('limit_a'),
                                                       unit_pass=sum(bool(x.get('mean_pass')) for x in rows[1:]), unit_band_pass=sum(bool(x.get('band_pass')) for x in rows[1:]), units=units)
    return out


def wait(a):
    """How long a small request takes to become real current. With all legs switching together, dead time swallows
    the first volts; the loop's integrator has to climb through them first. No current flows until it has.
    Hand calculation: 4/3 * V * dead time * PWM rate / (2 pi bandwidth * R * request)."""
    out = {}
    for m in ('P', 'mj5208') if a == 'simplefoc' else ('P', 'H'):
        M = bm.MOTORS[m]
        R, f = M['r_ohm'] + M['path_ohm'], 25e3 if a == 'simplefoc' else 24e3
        for td in ((800e-9,) if a == 'simplefoc' else (DEAD_ODRIVE, 500e-9)):
            for bw in ((500, 1000) if a == 'simplefoc' else (0, 440)):
                d = bm.device('development', 1, span(a, m))
                d['motor']['theta_e0_rad'] = .705
                r = bm.run(bm.case(LIB[a], m, iq=M['fine_a'], duration=1.2, more=bm.merge(base(a, m, {'config': {'current_bw_hz': bw}, 'bridge': {'deadtime_s': td}, 'windows': [{'t0': 1., 't1': 1.2}]}), d)), trace=True)
                n = round(.01 * r['control_hz'])
                q = np.convolve(r.tr['iq'], np.ones(n) / n, 'same')
                k = int(np.argmax(q > M['fine_a'] / 2))
                out[f'{m} dead={td * 1e9:.0f}ns bw={bw or "default"}'] = dict(request_a=M['fine_a'], half_current_after_s=r.tr['t'][k] - (.01 if a == 'odrive' else 0), hand_s=4 / 3 * M['vbus'] * td * f / ((2 * math.pi * bw or 1000) * R * M['fine_a']),
                                                                                    error_after_1s_a=r.win()['iq'] - M['fine_a'])
    return out


def steps(a):
    out = {}
    for m in ('P', 'mj5208') if a == 'simplefoc' else ('P', 'H'):
        M = bm.MOTORS[m]
        for w in (0, M['speeds'][1]):
            for b in (0, .1 * M['i_max_a']):
                for d in sorted({.005, .05}):
                    for u in (0, 1):
                        mo = base(a, m, bm.device('development', u, span(a, m)) if u else None)
                        out[f'{m} speed={w} base={b:g} step={d * 1e3:g}mA unit={u}'] = bm.increments(LIB[a], m, b, d, w, more=mo)
    return out


def steps_fast(a):
    """Steps around zero again with a faster but still well damped loop (ODrive 440 Hz; SimpleFOC is already at 1 kHz)."""
    out = {}
    if a == 'odrive':
        for m, d in (('P', .005), ('H', .05)):
            for w in (0, bm.MOTORS[m]['speeds'][1]):
                for u, td in [(k, DEAD_ODRIVE) for k in range(7)] + [(1, 20 / 168e6), (2, 20 / 168e6)]:   # last two: what a shorter dead time would buy
                    more = base(a, m, bm.merge(bm.device('development', u, span(a, m)) if u else {}, {'config': {'current_bw_hz': 440}, 'bridge': {'deadtime_s': td}}))
                    out[f'{m} speed={w} base=0 step={d * 1e3:g}mA unit={u} bw=440 dead={td * 1e9:.0f}ns'] = bm.increments(LIB[a], m, 0, d, w, more=more)
    return out


def hold(a):
    """Stiffness: push on the shaft, divide by the deflection; compare with the gain asked for."""
    out = {}
    for m in ('P', 'mj5208') if a == 'simplefoc' else ('P', 'H'):
        kp, kd = KP[m]
        T = .3 * bm.MOTORS[m]['i_max_a'] * bm.MOTORS[m]['kt_nm_a']
        J = max(bm.MOTORS[m]['rotor_j'], kd * kd / kp / 4)  # damping ratio 1 at the requested gains
        for mode in ('impedance', 'position'):
            c = bm.case(LIB[a], m, free=True, duration=1.2, more=base(a, m, {
                'motor': {'theta0_rad': 1.}, 'mech': {'rotor_j': J}, 'config': {'kp_nm_rad': kp, 'kd_nm_s_rad': kd},
                'commands': [{'t': 0, 'mode': mode, 'pos_rad': 1., 'kp_nm_rad': kp, 'kd_nm_s_rad': kd}],
                'faults': [{'t': .5, 'type': 'ext_torque', 'value': T}]}))
            r = bm.run(c, trace=True)
            if not r.ok:
                out[f'{m} {mode}'] = dict(why=r.err)
                continue
            t, th = r.tr['t'], r.tr['th'] - 1.
            a0, a1 = th[(t > .4) & (t < .5)].mean(), th[t > 1.1].mean()
            out[f'{m} {mode}'] = dict(asked_nm_rad=kp, got_nm_rad=T / (a1 - a0), peak_over_final=float(th.max() / a1), hold_error_rad=a0, idle_ripple_rad=float(np.ptp(th[(t > .4) & (t < .5)])),
                                      after_ripple_rad=float(np.ptp(th[t > 1.1])), push_nm=T, inertia=J, live=r['disabled_t'] is None, fault=r['tele_fault'])
    return out


def cogging(a):
    """Slow turn (velocity mode) of a motor with torque bumps; ODrive with and without its learned map."""
    m, amp, w = 'H', .05, .5
    M = bm.MOTORS[m]
    cog = [[42, amp, .4], [84, .3 * amp, 1.1]]
    out = {'bump_nm': amp, 'speed_rad_s': w, 'map': 'made by the vendor routine' if a == 'odrive' else 'none in this library'}
    for name, opt in ((('no map', {}), ('learned map', {'run_anticogging_calibration': 1})) if a == 'odrive' else (('no map', {}),)):
        D = 4 if not opt else 420   # the maker's routine needs about 0.1 s for each of 3600 positions
        o = {'vel_integrator_bandwidth_hz': 10, **opt} if a == 'odrive' else {'velocity_integral': 10 * .4 / M['kt_nm_a']}
        c = bm.case(LIB[a], m, free=True, duration=D, more=base(a, m, {'mech': {'cogging': cog, 'rotor_j': 2e-3, 'friction': {'viscous': 1e-3}}, 'config': {'kp_nm_rad': 8., 'kd_nm_s_rad': .4, 'i_max_a': 20, 'watchdog_s': 0},
            'commands': [{'t': 0, 'mode': 'velocity', 'vel_rad_s': w}], 'options': o, 'host_hz': 100, 'trace': {}}))
        r, p = probed(a, c, trace={'t0': D - 3, 'decimate': 4}, timeout=600)
        if not r.ok:
            out[name] = dict(why=r.err)
            continue
        v, q = r.tr['w'], r.tr['torque']
        out[name] = dict(speed_mean=v.mean(), speed_rms_dev=v.std(), motor_torque_rms=q.std(), fault=r['tele_fault'], held_s=p.get('held_s'), cog_valid=p.get('cog_valid'), cog_index=p.get('cog_index'), wall_s=r['wall_s'], note=p.get('note'))
        if p.get('cog') and any(p['cog']):
            z = np.array(p['cog']); F = 2 * np.abs(np.fft.rfft(z)) / len(z)
            out[name].update(map_order42_nm=F[42], map_order84_nm=F[84], map_mean_nm=z.mean())
    return out


FAULTS = {   # name: fault
    'host stops talking': {'type': 'host_loss'}, 'encoder drops every word': {'type': 'enc_drop'}, 'encoder frozen, words still valid': {'type': 'enc_freeze'},
    'encoder jumps 0.5 rad': {'type': 'enc_jump', 'value': .5}, 'current reading stuck at zero (ch 1)': {'type': 'adc_zero', 'ch': 1}, 'current reading stuck high (ch 1)': {'type': 'adc_stuck', 'ch': 1, 'value': 4095},
    'one motor lead opens': {'type': 'open_phase', 'ch': 1}, 'two leads swapped live': {'type': 'lead_swap'}, 'supply disconnects': {'type': 'bus_loss'},
    'processor hangs, no watchdog': {'type': 'hang', 'value': 0}}


def faults(a):
    """Each fault twice: holding still against a load, and turning steadily. travel_rad is not meaningful
    once a drive lets go, because the steady load then spins the free shaft."""
    m = 'mj5208' if a == 'simplefoc' else 'H'
    M = bm.MOTORS[m]
    kp, kd = KP[m]
    J = max(M['rotor_j'], kd * kd / kp / 4)
    T = .1 * M['i_max_a'] * M['kt_nm_a']
    w = 20.
    out = {'motor': m, 'load_nm': T, 'speed_rad_s': w}
    for n, f in FAULTS.items():
        for how, cmd in (('holding', {'mode': 'impedance', 'pos_rad': 1., 'kp_nm_rad': kp, 'kd_nm_s_rad': kd}), ('turning', {'mode': 'velocity', 'vel_rad_s': w})):
            c = bm.case(LIB[a], m, free=True, duration=1.3, more=base(a, m, {'motor': {'theta0_rad': 1., 'flux_half_a': 0}, 'mech': {'rotor_j': J, 'friction': {'viscous': T / w}, 'load': {'torque_nm': T if how == 'holding' else 0}},
                'config': {'kp_nm_rad': kp, 'kd_nm_s_rad': kd, 'watchdog_s': .1}, 'commands': [{'t': 0, **cmd}], 'faults': [{'t': .5, **f}],
                'options': {'vel_integrator_bandwidth_hz': 10} if a == 'odrive' else {'velocity_integral': 10 * kd / M['kt_nm_a']}}))
            r, p = probed(a, c, trace=True)
            if not r.ok:
                out[f'{n} / {how}'] = dict(ok=False, why=r.err)
                continue
            t = r.tr['t']
            off = r['disabled_t']
            pre = r.tr['w'][(t > .4) & (t < .5)].mean()
            live = (t > .5) & (r.tr['enabled'] > 0)
            out[f'{n} / {how}'] = dict(ok=r.ok, off_after_s=None if off is None else off - .5, i_peak_after_a=float(r.tr['i_peak'][t > .5].max()), travel_while_driven_rad=float(np.abs(r.tr['th'][live] - np.interp(.5, t, r.tr['th'])).max()) if live.any() else 0.,
                                         speed_before=pre, max_speed_while_driven=float(np.abs(r.tr['w'][live]).max()) if live.any() else 0., reported_fault=r['tele_fault'], note=p.get('note'))
    # braking energy with a supply that cannot absorb it, and ODrive's default regeneration limit
    for n, o, refuse, w0 in (('braking, supply refuses energy', {}, 1, M['speeds'][3]), ('braking gently, shipped -10 mA regeneration limit', {'dc_max_negative_current_a': -.01}, 2, 20), ('arming at speed, shipped feed-forward off', {'bEMF_FF_enable': 0}, 0, M['speeds'][1])):
        if a == 'simplefoc' and o:
            continue
        iq = {0: 0, 1: -.3, 2: -.02}[refuse] * M['i_max_a']
        c = bm.case(LIB[a], m, speed=w0, duration=.5, more=base(a, m, {'motor': {'flux_half_a': 0}, 'commands': [{'t': 0, 'mode': 'current', 'iq_a': 0}, {'t': .05, 'mode': 'current', 'iq_a': iq}], 'bus': {'refuse_regen': int(refuse == 1)}, 'options': o}))
        r, p = probed(a, c)
        out[n] = dict(ok=r.ok, speed=w0, vbus_max=r.get('vbus_max'), off_at_s=r.get('disabled_t'), i_peak_a=r.get('i_peak_a'), reported_fault=r.get('tele_fault'), note=p.get('note'))
    return out


def setup(a):
    """The maker's own motor and encoder calibration, run against the simulated motor."""
    out = {}
    for m in ('P', 'mj5208') if a == 'simplefoc' else ('P', 'H'):
        M = bm.MOTORS[m]
        R, L = M['r_ohm'] + M['path_ohm'], M.get('l_h', M.get('lq_h'))
        J = max(M['rotor_j'], 2e-6)
        # Slightly damped free rotor. Calibration current/voltage small enough for the motor.
        o = {'run_full_calibration': 1, 'pre_calibrated': 0, 'calibration_current_a': .4 * M['i_max_a']} if a == 'odrive' else {'run_align': 1, 'run_characterise': 1, 'align_voltage_v': .4 * M['i_max_a'] * R + 4 / 3 * .02 * M['vbus']}  # second term: 800 ns dead time eats this much
        c = bm.case(LIB[a], m, free=True, duration=25 if a == 'odrive' else 30, more=base(a, m, {'mech': {'rotor_j': J, 'friction': {'viscous': J * 60, 'coulomb_nm': .01 * M['i_max_a'] * M['kt_nm_a']}},
            'config': {'watchdog_s': 0}, 'encoder': {'mount_rad': .9, 'sign': -1}, 'options': o, 'host_hz': 100}))
        r, p = probed(a, c, timeout=300)
        p.pop('cog', None)
        off = (.705 + M['pole_pairs'] * .9) % (2 * math.pi)     # bench rule: theta_e0 - sign*pp*mount
        z = p.get('zero')
        out[m] = dict(ok=r.ok, why=r.err, true_r=R, true_l=L, probe=p, wall_s=r.get('wall_s'), true_offset_rad=off, true_direction=-1)
        if a == 'odrive' and p:
            e = p['direction'] * p['phase_offset'] * 2 * math.pi * M['pole_pairs'] / 16384   # drive angle = dir*(count - offset)*...; its zero is 120 deg from the bench's (README)
            out[m].update(r_ratio=p['R'] / R, l_ratio=p['L'] / L, angle_error_rad=math.remainder(-e - off - 2 * math.pi / 3, 2 * math.pi))
        elif z is not None:
            out[m].update(r_ratio=p['r'] / R, l_ratio=p['lq'] / L, angle_error_rad=math.remainder(-z - off, 2 * math.pi))
    return out


PARTS = dict(loop=loop, low=low, wait=wait, steps=steps, steps_fast=steps_fast, hold=hold, cogging=cogging, faults=faults, setup=setup)
if __name__ == '__main__':
    a = sys.argv[1]
    f = TOP / 'adapters' / a / 'results.json'
    d = json.loads(f.read_text()) if f.exists() else {}
    for k in sys.argv[2:] or PARTS:
        d[k] = clean(PARTS[k](a))
        print(json.dumps({k: d[k]}, indent=1), flush=True)
    d['made_with'] = {'label': 'our simulation; the controller is vendor code executed', **{n: hashlib.sha256((TOP / 'bench' / n).read_bytes()).hexdigest()[:16] for n in ('runner.cpp', 'plant.hpp', 'motors.json', 'bm.py')},
                      'library': hashlib.sha256(Path(bm.adapter(LIB[a])).read_bytes()).hexdigest()[:16]}
    f.write_text(json.dumps(d, indent=1) + '\n')
