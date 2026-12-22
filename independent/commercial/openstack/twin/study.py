"""When may the short model (level 2) stand in for the maker's code on the switched bench (level 1)? SPDX-License-Identifier: MIT
usage, from the repository root:  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.twin.study STREAM UNITS [name ...]
STREAM: nominal, development, selection or confirmation. Level 1 traces are cached under build/, level 2 always reruns.

Pass limits come from SPEC.md gates G2 and G4, fixed before any result: joint angle 1 mrad RMS, peak gear torque 10 %, contact
impulse 5 %, same event after a fault and time to the drive's own fault within 20 %. OUR SIMULATION; level 1 executes vendor code."""
import copy, hashlib, json, math, sys, time
import numpy as np
from independent.commercial.bench import bm
from . import HERE, OUT, TOP, BOARDS, arm, example, fitted, build
LIMIT = dict(angle_mrad=1., peak=.10, impulse=.05, fault_time=.20)
QUIET = {'servo.pid_position.kp': 40., 'servo.pid_position.kd': .15}
SPAN = {'moteus_n1': 330., 'moteus_x1': 330., 'moteus_c1': 82.5}                # amperes of converter range, adapters/moteus/README.md
HEAVY = dict(pole_pairs=7, r_ohm=.039, path_ohm=.005, l_h=16e-6, kt_nm_a=.08, rotor_j=3.125e-4, i_max_a=60., vbus=36.)


def S(why, *, T=.6, drive='moteus_n1', motor='mj5208', gear='planetary', conf=None, set=None, motor_set=None, v=None, thermal=None, ambient=25., link=None, ref=None, host=None, events=(), r_bus=.05, held_out=False, group='motion', fault_t=None, tmax=4.):
    return dict(why=why, group=group, r_bus=r_bus, held_out=held_out, T=T, joint=dict(drive=drive, motor=motor, gear=gear, conf={**QUIET, **(conf or {})}, set=set, motor_set=motor_set, v=v, thermal=thermal, ambient_c=ambient), link=link or {}, ref=ref, host=host or {}, events=list(events), fault_t=fault_t, tmax=tmax)


R = {'swing': ('swing', .3, 1.), 'fast': ('swing', .25, 3.), 'creep': ('swing', .005, 1.), 'hold': ('hold',), 'reach': ('move', [(.1, .3, 0., .9)]), 'sprint': ('move', [(.1, .12, 0., 1.2)]), 'steps': ('move', [(.1, .02, 0., .02), (.25, .02, .02, 0.), (.4, .02, 0., .02)]), 'into': ('move', [(.1, .3, 0., .35)]), 'cruise': ('move', [(.05, .6, 0., 2.)])}
def ramp(top): return lambda t: (.5 * 150 * t * t if t < top / 150 else top * (t - top / 300), min(top, 150 * t), 150. * (t < top / 150))      # joint side, rad/s at 150 rad/s2
def ref(r): return dict(swing=arm.swing, hold=arm.hold, move=arm.minjerk, ramp=ramp)[r[0]](*r[1:])
def wander(seed, n=6, amp=.5, top=6.):
    """Random smooth motion: n sines up to `top` Hz, amplitudes falling with frequency, starting at rest."""
    g = np.random.default_rng(seed); f = np.sort(g.uniform(.3, top, n)); a = amp * g.uniform(.4, 1, n) * np.minimum(1, (.8 / f)**1.5); s = g.choice([-1, 1], n); w = 2 * math.pi * f
    return lambda t: (float((s * a * (1 - np.cos(w * t))).sum()), float((s * a * w * np.sin(w * t)).sum()), float((s * a * w * w * np.cos(w * t)).sum()))
WALL = dict(wall=.2, wall_k=400., wall_c=2.)
JUMP = .45; F = .35
SHOULDER = dict(drive='moteus_x1', motor='H', motor_set=HEAVY, v=36., set=dict(ratio=8., k_nm_rad=21762.), conf={'servo.pid_position.kp': 88., 'servo.pid_position.kd': 1.18, 'servo.pid_dq_hz': 500., 'motor_position.sources.0.pll_filter_hz': 500.}, link=dict(j=.35, gravity=12.), tmax=40.)

SCEN = {
    'swing': S('slow swing, 0.3 rad', T=1.1, ref=R['swing']),
    'fast_swing': S('3 Hz swing', ref=R['fast'], tmax=8.),
    'saturated_swing': S('the same with only 4 N.m allowed: the target runs away from the arm', ref=R['fast']),
    'free_start': S('slow swing, arm free to fall while the drive switches on', T=1.1, ref=R['swing'], link=dict(free_t=0.)),
    'creep': S('10 mrad back and forth inside the friction band', T=1.1, ref=R['creep']),
    'small_steps': S('20 mrad steps', ref=R['steps']),
    'reach': S('0.9 rad in 0.3 s', ref=R['reach']),
    'sprint': S('1.2 rad in 0.12 s: beyond the motor, voltage and torque limits reached', ref=R['sprint'], tmax=8.),
    'no_friction': S('swing on a friction-free cable gear', gear='cable', set=dict(ratio=9.), T=1.1, ref=R['swing']),
    'stiff_gear': S('reach, gear 13 times stiffer', set=dict(k_nm_rad=21762.), ref=R['reach']),
    'top_speed': S('light link told to go faster than the motor can', gear='cable', set=dict(ratio=9., fric_load=0.), ref=('ramp', 90.), T=.9, tmax=3., link=dict(j=.004, gravity=0.)),
    'soft_gear': S('reach, printed-gear stiffness', set=dict(k_nm_rad=243.), ref=R['reach']),
    'big_play': S('reach, three times the play', set=dict(backlash_rad=.0173), ref=R['reach']),
    'cogging': S('slow swing with 10 mN.m of cogging', motor_set=dict(cogging=[[42, .01, 0.]]), T=1.1, ref=R['swing']),
    'heavy_load': S('swing with 6 N.m of gravity', group='load', link=dict(j=.06, gravity=6.), ref=R['swing'], T=1.1, tmax=12.),
    'load_step': S('2.5 N.m pushed on while holding', group='load', ref=R['hold'], events=[(.2, 'load', 1, 2.5), (.4, 'load', 1, 0.)]),
    'overload': S('push beyond the torque limit: the arm gives way', group='load', ref=R['hold'], tmax=3., events=[(.2, 'load', 1, -4.), (.3, 'load', 1, 0.)]),
    'low_supply': S('reach on a sagging 14 V supply', group='load', v=14., ref=R['reach'], tmax=8.),
    'heavy_joint': S('shoulder-size joint on the x1 board', group='board', ref=R['swing'], T=1.1, **SHOULDER),
    'c1_board': S('reach on the c1 board', group='board', drive='moteus_c1', ref=R['reach']),
    'fast_loops': S('reach, current loop 600 Hz, speed filter 600 Hz', group='settings', conf={'servo.pid_dq_hz': 600., 'motor_position.sources.0.pll_filter_hz': 600.}, ref=R['reach']),
    'soft_gains': S('reach with a tenth of the stiffness', group='settings', conf={'servo.pid_position.kp': 4., 'servo.pid_position.kd': .05}, ref=R['reach']),
    'ring': S('damping 0.6 with slow loops, no friction or play: the hidden shaking', group='settings', gear='cable', set=dict(ratio=9., fric_load=0., d_nm_s_rad=1.), conf={'servo.pid_position.kd': .6}, link=dict(damp=0.), ref=R['swing'], T=1.1),
    'ring_real_gear': S('the same with real friction and play', group='settings', conf={'servo.pid_position.kd': .6}, ref=R['swing'], T=1.1),
    'hot': S('swing at 45 C, winding starting at 110 C, magnet weaker by 0.12 %/K', group='temperature', ambient=45., thermal=dict(winding0_c=110., case0_c=80.), motor_set=dict(tc_flux=-.0012), link=dict(j=.06, gravity=4.), ref=R['swing'], T=1.1, tmax=12.),
    'hot_board': S('the same on a 60 C board: the drive cuts its own current and the arm sinks', group='temperature', ambient=60., thermal=dict(winding0_c=110., case0_c=80.), motor_set=dict(tc_flux=-.0012), link=dict(j=.06, gravity=4.), ref=R['swing'], T=1.1, tmax=12.),
    'heating': S('winding with 50 times less heat capacity: resistance climbs during the run', group='temperature', thermal=dict(c_wind=.6), link=dict(j=.06, gravity=6.), ref=R['swing'], T=1.1, tmax=14.),
    'knife_edge': S('8 N.m of gravity against a drive that can hold 8.0', group='load', link=dict(j=.06, gravity=8.), ref=R['swing'], T=1.1, tmax=14.),
    'touch': S('soft arrival at a padded wall', group='contact', link=WALL, ref=R['into']),
    'hit': S('fast arrival at the same wall', group='contact', link=WALL, ref=R['reach']),
    'hard_hit': S('fast arrival at a wall ten times stiffer', group='contact', link=dict(WALL, wall_k=4000., wall_c=4.), ref=R['reach']),
    'late': S('commands 3 ms old plus up to 2 ms of jitter, one in ten lost', group='bus', ref=R['reach'], host=dict(late=.003, jitter=.002, loss=.1)),
    'slow_host': S('commands at 100 Hz', group='bus', ref=R['reach'], host=dict(hz=100.)),
    'enc_jump': S('encoder slips 0.45 rad on the rotor', group='fault', ref=R['cruise'], events=[(F, 'enc_jump', 1, JUMP)], fault_t=F, T=.7),
    'enc_jump_guard': S('the same with the speed and position guards on', group='fault', conf={'servo.fault_velocity_error': 9., 'servo.fault_position_error': .12}, ref=R['cruise'], events=[(F, 'enc_jump', 1, JUMP)], fault_t=F, T=.7),
    'enc_freeze': S('encoder value frozen', group='fault', ref=R['cruise'], events=[(F, 'enc_freeze', 1, 0.)], fault_t=F, T=.7),
    'enc_freeze_guard': S('the same with the guards on', group='fault', conf={'servo.fault_velocity_error': 9., 'servo.fault_position_error': .12}, ref=R['cruise'], events=[(F, 'enc_freeze', 1, 0.)], fault_t=F, T=.7),
    'hang': S('processor frozen, last outputs stay on', group='fault', ref=R['cruise'], events=[(F, 'hang', 1, 0.)], fault_t=F, T=.7),
    'gate_off': S('external stop: all transistors off', group='fault', ref=R['cruise'], events=[(F, 'gate_off', 1, 0.)], fault_t=F, T=.7),
    'supply_cut': S('supply disconnected while moving', group='fault', ref=R['cruise'], events=[(F, 'supply_cut', 1, 0.)], fault_t=F, T=.7),
    'silent': S('robot computer stops, factory time-out (damping only)', group='fault', ref=R['cruise'], host=dict(stop=F), fault_t=F + .1, T=.8),
    'silent_hold': S('robot computer stops, time-out set to hold position', group='fault', conf={'servo.timeout_mode': 10}, ref=R['cruise'], host=dict(stop=F), fault_t=F + .1, T=.8),
    'silent_brake': S('robot computer stops, time-out set to short the windings', group='fault', conf={'servo.timeout_mode': 15}, ref=R['cruise'], host=dict(stop=F), fault_t=F + .1, T=.8),
    'finger': S('friction-free tendon finger, 20 mN.m motor, soft gains', group='small', drive='moteus_c1', motor='P', gear='tendon', set=dict(fric_fixed_nm=0., fric_load=0.), conf={'servo.pid_position.kp': .3, 'servo.pid_position.kd': .003, 'servo.pid_dq_hz': 600., 'motor_position.sources.0.pll_filter_hz': 600.}, link=dict(j=2e-5, damp=1e-5, gravity=.005), ref=('swing', .2, 1.), T=1.1, tmax=.5),
}


# Written after level 2 was frozen and first run on confirmation units: nothing in the model was adjusted to them.
H = dict(held_out=True); SCEN |= {
    'random': S('random motion, six sines up to 6 Hz, different for every unit', ref=('random',), T=1.1, tmax=8., **H),
    'random_load': S('random motion with loads pushed on and off', group='load', ref=('random',), T=1.1, tmax=8., events=[(.3, 'load', 1, 2.), (.5, 'load', 1, -2.), (.8, 'load', 1, 0.)], **H),
    'big_sag': S('reach on a 0.5 ohm supply lead, as a long thin cable', group='load', ref=R['reach'], tmax=8., r_bus=.5, link=dict(j=.06, gravity=4.), **H),
    'harmonic': S('ratio 100 strain-wave gear, 1 kg.m2 link', group='gear', gear='harmonic', ref=('swing', .15, 1.), T=1.1, tmax=70., link=dict(j=1., gravity=10.), conf={'servo.pid_position.kp': 1., 'servo.pid_position.kd': .01}, **H),
    'hobby_gear': S('hobby-servo gear, ratio 272, half the load lost, 0.02 N.m/A motor on c1', group='gear', gear='spur_servo', motor='P', drive='moteus_c1', ref=('swing', .1, 1.), T=1.1, tmax=4., link=dict(j=.01, gravity=.5), conf={'servo.pid_position.kp': .5, 'servo.pid_position.kd': .005}, **H),
    'gimbal_motor': S('20 pole-pair motor on x1 with a capstan gear', group='board', drive='moteus_x1', motor='M83', gear='capstan', ref=R['reach'], tmax=15., link=dict(j=.05, gravity=4.), conf={'servo.pid_dq_hz': 500., 'motor_position.sources.0.pll_filter_hz': 500.}, **H),
    'saturating': S('magnet flux halved at 40 A, torque per ampere falling by a quarter at 24 A', group='load', motor_set=dict(flux_half_a=40.), link=dict(j=.06, gravity=4.), ref=R['swing'], T=1.1, tmax=8., **H),
    'cold': S('-10 C', group='temperature', ambient=-10., ref=R['reach'], **H),
    'slam': S('1.2 rad in 0.12 s into a wall of 40 kN.m/rad', group='contact', ref=R['sprint'], tmax=8., link=dict(wall=.3, wall_k=4e4, wall_c=8.), **H),
    'tiny_current': S('friction-free gear carrying 0.02 N.m: under 0.2 A', group='small', gear='cable', set=dict(ratio=9., fric_load=0.), link=dict(j=.0005, damp=.0005, gravity=.02), ref=('swing', .2, 1.), T=1.1, **H),
    'old_10ms': S('commands 10 ms old', group='bus', ref=R['reach'], host=dict(late=.01), **H),
    'pause': S('commands pause for 150 ms, longer than the 100 ms time-out, then come back', group='bus', ref=R['swing'], T=.8, host=dict(gap=(.4, .55)), **H),
    'small_slip': S('encoder slips 0.1 rad on the rotor', group='fault', ref=R['cruise'], events=[(F, 'enc_jump', 1, .1)], fault_t=F, T=.7, **H),
    'overspeed_off': S('all transistors off while a load spins the motor past its no-load speed', group='fault', ref=R['cruise'], tmax=4., v=14., events=[(F, 'gate_off', 1, 0.), (F, 'load', 1, 12.)], fault_t=F, T=.6, **H),
}


def unit(stream, i, board):
    """One imperfect joint. Electronics: bench.bm.device (sensor zero, gain, noise, encoder error, set-up errors). Gear: friction and stiffness 50-150 %, play 30-150 %, as studies/capstone. Our estimates."""
    if stream == 'nominal': return {}, (1., 1., 1.), 1
    d = bm.device(stream, 40 + i, SPAN[board]); g = np.random.default_rng([bm.SEEDS[stream], i, 4242]); return d, (float(g.uniform(.5, 1.5)), float(g.uniform(.3, 1.5)), float(g.uniform(.5, 1.5))), d.pop('seed')


def make(name, stream='nominal', i=0):
    i += 4 * (stream == 'confirmation')      # confirmation units 0-3 were used up on an earlier version of the model, see README.md
    s = SCEN[name]; d, (fr, la, k), seed = unit(stream, i, s['joint']['drive']); a = copy.deepcopy(s['joint']); j = example(name, dev=d, **a); g = j['gear']; j['bus_supply']['r_ohm'] = s['r_bus']
    for x, f in (('fric_fixed_nm', fr), ('fric_load', fr), ('backlash_rad', la), ('k_nm_rad', k)):
        if x in g: g[x] *= f
    lk = arm.link(**{**dict(j=.02, damp=.02, gravity=1., free_t=.07), **s['link']}); h = dict(s['host']); gap = h.pop('gap', None); f = ref(s['ref']) if s['ref'][0] != 'random' else wander([i, 77, sum(map(ord, stream))]); w = 1e-5 / (g['ratio'] or 1)
    c = arm.stream(f, s['T'], gravity=lk['gravity'], inertia=lk['j'], tmax=s['tmax'], late=h.pop('late', 2e-4) + 1.3e-5, seed=i + 1, **h); c = c if gap is None else c[(c[:, 0] < gap[0]) | (c[:, 0] > gap[1])]; return j, lk, c, s, seed


def level1(name, stream, i):
    j, lk, c, s, seed = make(name, stream, i); key = hashlib.sha256(json.dumps([j, lk, s['T'], s['events'], seed, c.tolist(), (HERE / 'twin.cpp').read_text(), (TOP / 'studies/capstone/joint.hpp').read_text(), (bm.HERE / 'plant.hpp').read_text(), bm.STAGES], default=str, sort_keys=True).encode()).hexdigest()[:20]
    p = OUT / 'ref' / f'{name}-{stream}{i}-{key}.npz'; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        z = np.load(p); return dict(zip(arm.COLS, z['a'].astype(float))) | {'wall_s': float(z['w'])}
    t = time.process_time(); r = arm.run(j, lk, c, s['T'], level='switch', events=s['events'], seed=seed); w = time.process_time() - t; np.savez_compressed(p, a=np.array([r[k] for k in arm.COLS], 'f4'), w=w); return r | {'wall_s': w}


# The fault register also carries limit notices, codes from 96 (vendor fw/error.h). Only mode 1 is a fault.
def event(r, t0):
    m = r['t'] > t0; f = r['told_fault'][m] * (r['told_mode'][m] == 1); n = np.argmax(f > 0) if (f > 0).any() else None; end = r['t'] > r['t'][-1] - .05; v = abs(r['qd'][end]).mean(); q = r['q'][m]
    return dict(code=int(f[n]) if n is not None else 0, after_ms=round(1e3 * float(r['t'][m][n] - t0), 2) if n is not None else None, ends='off' if r['enabled'][-1] < .5 else 'moving' if v > .5 else 'holding', travel_rad=float(abs(q - q[0]).max()))


def ripple(r, k='motor_nm', t0=.4):
    """Strongest frequency and RMS of everything above 20 Hz: the swing itself is left out."""
    x = r[k][r['t'] > t0]; n = len(x); w = np.hanning(n); X = abs(np.fft.rfft((x - x.mean()) * w)); f = np.fft.rfftfreq(n, r['t'][1] - r['t'][0]); X[f < 20] = 0; return float(f[X.argmax()]), float(np.sqrt(2 * (X**2).sum() / n / (w**2).sum()))


def score(a, b, s, t0=.1):
    """a: level 1, b: level 2."""
    end = s['fault_t'] or 9e9; m = (a['t'] > t0) & (a['t'] < end); rel = lambda x, y: float(abs(y - x) / max(abs(x), 1e-9)); d = b['q'] - a['q']; o = dict(angle_mrad=1e3 * float(np.sqrt((d[m]**2).mean())), angle_max_mrad=1e3 * float(abs(d[m]).max()), torque_nm=float(np.sqrt(((b['tau'] - a['tau'])[m]**2).mean())), peak1_nm=float(abs(a['tau'][m]).max()), peak=rel(abs(a['tau'][m]).max(), abs(b['tau'][m]).max()),
             mean_nm=float(abs(b['tau'][m].mean() - a['tau'][m].mean())), iq_a=float(np.sqrt(((b['iq_a'] - a['iq_a'])[m]**2).mean())), iq1_rms_a=float(np.sqrt((a['iq_a'][m]**2).mean())), warned=b['limited']); p = o['angle_mrad'] <= LIMIT['angle_mrad'] and o['peak'] <= LIMIT['peak']
    if a['wall'].max() > 0: o['impulse'] = rel(a['wall'].sum(), b['wall'].sum()); o['wall_peak'] = rel(a['wall'].max(), b['wall'].max()); p = p and o['impulse'] <= LIMIT['impulse']
    if s['fault_t']:
        x, y = event(a, end), event(b, end); o['event1'], o['event2'] = x, y; same = x['code'] == y['code'] and x['ends'] == y['ends']; same = same and (x['after_ms'] is None or abs(y['after_ms'] - x['after_ms']) <= max(.2, LIMIT['fault_time'] * x['after_ms'])); o['travel'] = rel(x['travel_rad'], y['travel_rad']); o['same_event'] = same; p = p and same
    o['ripple1'], o['ripple2'] = ripple(a), ripple(b); o['passed'] = bool(p); return o


def one(name, stream, i, fit=None):
    j, lk, c, s, seed = make(name, stream, i); a = level1(name, stream, i); t = time.process_time(); b = arm.run(j, lk, c, s['T'], level='joint', events=s['events'], fit=fit); w = time.process_time() - t; return score(a, b, s) | dict(name=name, stream=stream, unit=i, level1_s=a['wall_s'] / s['T'], level2_s=w / s['T'])


def line(o):
    e = f" | {o['event1']['code']}@{o['event1']['after_ms']} {o['event1']['ends']} {o['event1']['travel_rad']:.2f} rad vs {o['event2']['code']}@{o['event2']['after_ms']} {o['event2']['ends']} {o['event2']['travel_rad']:.2f}" if 'event1' in o else ''
    return f"{'pass' if o['passed'] else 'FAIL'} {o['name']:17s}{o['unit']} angle {o['angle_mrad']:.2f}/{o['angle_max_mrad']:.1f} mrad, peak {o['peak1_nm']:.2f} N.m {100 * o['peak']:.1f} %, torque {o['torque_nm']:.3f}, iq {o['iq_a']:.2f} of {o['iq1_rms_a']:.1f} A" + (f", impulse {100 * o['impulse']:.1f} %, wall peak {100 * o['wall_peak']:.1f} %" if 'impulse' in o else '') + f", ripple {o['ripple1'][0]:.0f}/{o['ripple2'][0]:.0f} Hz" + e


def model():
    """Fingerprint of what level 2 computes with. Results in validity.json belong to one of these."""
    return hashlib.sha256(b''.join((HERE / f).read_bytes() for f in ('joint.hpp', 'twin.cpp', 'fit.json'))).hexdigest()


def saved(name, value=None):
    """Tracked results, one file, one entry per study and scenario."""
    p = HERE / 'validity.json'; d = json.loads(p.read_text()) if p.exists() else dict(label='level 1: vendor code executed on our simulated motor. level 2: our simulation. No hardware, no measurements', limits=LIMIT, command='bin/light python3 -B -m independent.commercial.openstack.twin.study save STREAM UNITS [name ...], then steps, unknown')
    if value is not None and d.setdefault('model', model()) != model(): raise SystemExit('validity.json belongs to another version of the model: move it away and run every study again')
    if value is not None: d.setdefault(name[0], {})[name[1]] = value; p.write_text(json.dumps(d, indent=1, default=float) + '\n')
    return d


def short(o):
    """What a table needs, four significant digits."""
    r = lambda x: float(f'{x:.4g}') if isinstance(x, float) else {k: r(v) for k, v in x.items()} if isinstance(x, dict) else [r(v) for v in x] if isinstance(x, (list, tuple)) else x
    return r({k: v for k, v in o.items() if k not in ('name', 'stream')})


def steps(name, level='joint'):
    """G8: half and twice the exchange step, nominal unit. Same score as between levels."""
    j, lk, c, s, seed = make(name); q = {h: arm.run(j, lk, c, s['T'], level=level, seed=seed, events=s['events'], h=h * 1e-6, every=round(100 / h)) for h in (25, 50, 100)}; o = {}
    for h in (50, 100): x = score(q[25], q[h], s); o[f'{h}_us'] = {k: x[k] for k in ('angle_mrad', 'peak', 'impulse', 'same_event', 'passed') if k in x}
    return o


def unknown(name, n):
    """The other error: level 2 given the parts list, compared with units whose friction, play, stiffness and electronics differ from it."""
    j, lk, _, s, _ = make(name); o = []
    for i in range(n):
        c = make(name, 'confirmation', i)[2]; b = arm.run(j, lk, c, s['T'], level='joint', events=s['events'])      # the unit's own commands: `random` differs per unit
        o.append({k: v for k, v in score(level1(name, 'confirmation', i), b, s).items() if k in ('angle_mrad', 'peak', 'impulse', 'same_event', 'passed', 'travel')})
    return o


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'names': print(*(k for k in SCEN if len(a) < 2 or SCEN[k]['held_out'] == (a[1] == 'held_out')))
    elif a[0] == 'steps':
        for x in ('swing', 'load_step', 'hit') if len(a) == 1 else (): r = steps(x, 'switch'); saved(('steps_level_switch', x), short(r)); print('switch', x, json.dumps(short(r)), flush=True)
        for x in a[1:] or SCEN: r = steps(x); saved(('steps', x), short(r)); print(x, json.dumps(short(r)), flush=True)
    elif a[0] == 'unknown':
        for x in a[2:]: r = unknown(x, int(a[1])); saved(('unknown', x), [short(o) for o in r]); print(x, 'angle', [round(o['angle_mrad'], 2) for o in r], 'peak', [round(o['peak'], 3) for o in r], flush=True)
    else:
        keep = a[0] == 'save'; a = a[keep:]
        for x in a[2:] or SCEN:
            r = []
            for i in range(int(a[1])):
                try: r.append(one(x, a[0], i))
                except RuntimeError as e: r.append(dict(unit=i, passed=False, no_reference=str(e)))      # the vendor-code run itself failed: nothing to compare with
            for o in r: print(line(o) if 'name' in o else f'NONE {x} {o}', flush=True)
            if keep: saved((a[0], x), dict(why=SCEN[x]['why'], group=SCEN[x]['group'], held_out=SCEN[x]['held_out'], units=[short(o) for o in r]))
