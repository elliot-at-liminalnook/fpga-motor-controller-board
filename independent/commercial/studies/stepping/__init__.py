"""The 24-joint robot takes steps, from its own sensors only. SPDX-License-Identifier: MIT. OUR SIMULATION.

    from independent.commercial.studies import stepping
    w = stepping.Walk(unit=('development', 1)); w.go(); w.report()

Included unchanged: openstack/robot (bodies, floor), openstack/twin/joint.hpp (our short model of the maker's control law, motor, gear). Motors: studies/gearing/catalog.py.
Settings: studies/package/spec.py. COPIES holds what was copied from files that others were still editing."""
import ctypes as C, functools, hashlib, json, math, os, subprocess as sp, sys
from pathlib import Path
import numpy as np
from ...openstack import robot as rb, twin
from ...openstack.robot import make as rm
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/stepping'; G = 9.81; DEG = math.pi / 180
for p in (str(TOP), str(TOP / 'studies/gearing')):
    if p not in sys.path: sys.path.insert(0, p)
from catalog import FRAME, MOTORS                                                  # noqa: E402
import front as gf                                                                 # noqa: E402
from studies.package import spec, supply                                           # noqa: E402
COPIES = {'studies/robotpack/pack.py': ('cd6ff15fe27e1e9b', 'robot with the recommended parts, joint()'), 'openstack/balance/controller.hpp': ('1812e3426c6c9c80', 'tilt filter, kinematics, statics'),
          'openstack/balance/balance.cpp': ('bb8623dceddef771', 'body sensor, message delays'), 'openstack/balance/__init__.py': ('40c00fdea8e28cc9', 'sensor and spread numbers'), 'studies/legratio/parts.py': ('88d5dfaa42bc48b4', 'two-stage gear friction')}      # first 16 of sha256, read 2026-12-22 09:40 UTC
LEG = 'hip_yaw hip_roll hip_pitch knee ankle_pitch ankle_roll'.split(); ARM = 'sh_pitch sh_roll sh_yaw elbow wrist_pitch wrist_roll'.split()
NAMES = [f'{s}_{j}' for g in (LEG, ARM) for s in ('left', 'right') for j in g]
HEAVY = ('hip_roll', 'hip_pitch', 'knee', 'ankle_pitch')
MASS = {'heavy': MOTORS['M8325s']['mass'] + FRAME['mass'] + .08 + .30, 'arm': MOTORS['be8108']['mass'] + FRAME['mass'] + .05 + .10}
SOLE = .06; MID = .03; HALF = (.09, .035); HIP = .09; THIGH = .35                    # ankle to sole; middle of the sole ahead of the ankle; half length and width between the contact spheres' centres
TWO = dict(fix=.4057 * 1.5, load=.0965 + .0204 * 1.0965)
REST = np.array([.15, .1, 0, -.4, 0, 0, .15, -.1, 0, -.4, 0, 0])
# Body sensor: Bosch BMI088, BST-BMI088-DS000-19 rev 1.9, pp. 9-11, 16, 39, as read by BALANCE.md. Its "typical" offsets are used as 1 sigma. warm_k: degrees since the zero was set
IMU = dict(gyro_scale=.01, acc_scale=.005, mount=.0, gyro_noise=.014 * DEG, acc_noise_xy=160e-6 * G, acc_noise_z=190e-6 * G, gyro_hz=230., acc_hz=230., late_s=1e-3, warm_k=20., acc_drift=.0002 * G, gyro_drift=.015 * DEG)
# hz: messages a second. Bought: FLEET.md, six moteus on a USB adapter. Revision E: its own targets, EVALUATION.md at e77d0b5 lines 29-31 (1 kHz an axis, 5 us spread, sample to new voltage 50 us). host_s: our estimate for both
LINKS = {'moteus': dict(hz=250., host_s=.2e-3, slot_s=.7e-3, fw_min_s=179e-6, fw_max_s=432e-6, loss=0., per_bus=6), 'reve': dict(hz=1000., host_s=.2e-3, slot_s=5e-6, fw_min_s=50e-6, fw_max_s=100e-6, loss=0., per_bus=6)}
ERR = dict(amps=0., noise=0., late=0., after_gear=1., after_noise=1e-4)
# The sensor after the gear. own_zero: None: it shares the motor side's zero error (spread zero, 3 mrad), as in every table before the review. A number: its own error, 1 sigma, rad.
# bend: how crooked it reads over a turn, peak rad. home: the zero was set in the starting pose. AS5047P DS000324 p. 9: up to 0.8 degrees (14 mrad) at best magnet placement at 25 C, 1.2 with the magnet 0.5 mm off and over temperature
SECOND = dict(own_zero=None, bend=0., home=False)
GAINS = dict(rest0=1.3, rest1=2.5, tau_u=1, kb=0.004, slow=1, gate=0.025, vf=3.4, k=1.36, ki=0.328, kis=0.03, Kt=165, Kd=29.6, Mmax=35.4, lean=0.8, ks=0.0665, kd=0.142, ks_ank=0.0315, kd_ank=0.269, ksw=1, kdw=1, edge=0.00675, twist=1, aim=1, soft=0.00558, place=0.5, vlp=2, Kz=4790, Dz=1170, measure=1)      # found on development robots 1-26, see tune.py and STEPPING.md
SPREAD = dict(fric=(.5, 1.5), lash=(.3, 1.5), stiff=(.5, 1.5), mass=.05, shift=.005, zero=.003, gain=.03, off=.0)
SEEDS = dict(development=7101, selection=7102, confirmation=7103, review=7104)      # review: 24 robots first used on 2026-12-22 after the outside review
KIND = dict(off=0, short=1, brake=2, hung=3, bus=4)


def kind(name): return 'heavy' if any(name.endswith('_' + h) for h in HEAVY) else 'arm'


# ---- robot and joints, copied from studies/robotpack/pack.py ----------------------------------------------------------
def urdf_text(scale=1.):
    """robot24 of openstack/robot/make.py with the recommended motors, gears, drives and brakes. scale: multiplies those part masses."""
    m = lambda j: MASS[kind('_' + j)] * scale; d = rm.Doc('stepping'); d.link('trunk', rm.slab(12, (.18, .28, .45), (0, 0, .25)), spheres=[((0, 0, .5), .1)]); X, Y, Z = rm.X, rm.Y, rm.Z; rod, ball, slab = rm.rod, rm.ball, rm.slab
    for s, y in (('left', 1), ('right', -1)):
        n = lambda x: f'{s}_{x}'
        d.link(n('hip_a'), ball(m('hip_roll'), (0, 0, -.03))); d.joint(n('hip_yaw'), 'trunk', n('hip_a'), (0, .09 * y, 0), Z, -1, 1)
        d.link(n('hip_b'), ball(m('hip_pitch'), (0, 0, 0))); d.joint(n('hip_roll'), n('hip_a'), n('hip_b'), (0, 0, -.05), X, -.8, .8)
        d.link(n('thigh'), rod(1.4, (0, 0, -.35)), ball(m('knee'), (0, 0, -.33))); d.joint(n('hip_pitch'), n('hip_b'), n('thigh'), (0, 0, 0), Y)
        d.link(n('shin'), rod(.9, (0, 0, -.35)), ball(m('ankle_pitch'), (0, 0, -.31))); d.joint(n('knee'), n('thigh'), n('shin'), (0, 0, -.35), Y, -.05, 2.4)
        d.link(n('ankle'), ball(m('ankle_roll'), (0, 0, 0))); d.joint(n('ankle_pitch'), n('shin'), n('ankle'), (0, 0, -.35), Y, -1.2, 1.2)
        d.link(n('foot'), slab(.5, (.2, .09, .03), (.03, 0, -.04)), spheres=[((x, z, -.04), .02) for x in (-.06, .12) for z in (-.035, .035)]); d.joint(n('ankle_roll'), n('ankle'), n('foot'), (0, 0, 0), X, -.6, .6)
    for s, y in (('left', 1), ('right', -1)):
        n = lambda x: f'{s}_{x}'
        d.link(n('sh_a'), ball(m('sh_roll'), (0, .02 * y, 0))); d.joint(n('sh_pitch'), 'trunk', n('sh_a'), (0, .16 * y, .42), Y, -3, 3)
        d.link(n('sh_b'), ball(m('sh_yaw'), (0, 0, 0))); d.joint(n('sh_roll'), n('sh_a'), n('sh_b'), (0, .05 * y, 0), X, -2.5, 2.5)
        d.link(n('upper'), rod(.6, (0, 0, -.27)), ball(m('elbow'), (0, 0, -.25))); d.joint(n('sh_yaw'), n('sh_b'), n('upper'), (0, 0, 0), Z)
        d.link(n('fore'), rod(.4, (0, 0, -.22)), ball(m('wrist_pitch'), (0, 0, -.2))); d.joint(n('elbow'), n('upper'), n('fore'), (0, 0, -.27), Y, -2.4, .05)
        d.link(n('wrist'), ball(m('wrist_roll'), (0, 0, 0), .03)); d.joint(n('wrist_pitch'), n('fore'), n('wrist'), (0, 0, -.22), Y, -1.4, 1.4)
        d.link(n('hand'), slab(.3, (.03, .08, .12), (0, 0, -.07)), spheres=[((0, 0, -.12), .03)]); d.joint(n('wrist_roll'), n('wrist'), n('hand'), (0, 0, 0), X, -1.4, 1.4)
    return d.text()


@functools.cache
def urdf():
    t = urdf_text(); p = WORK / f'robot-{hashlib.sha256(t.encode()).hexdigest()[:10]}.urdf'; WORK.mkdir(parents=True, exist_ok=True)
    if not p.exists(): q = p.with_suffix(f'.{os.getpid()}'); q.write_text(t); q.rename(p)
    return p


def half(m, at):
    if m['sat'][0] == 'half': return m['sat'][1]
    k = m['kt'] * at / gf.torque(m, at) - 1; return at / math.sqrt(k) if k > 1e-9 else 0.


STOPS = (.6, 15.)      # rad and rad/s at the joint: how far a joint may leave its plan before its drive stops itself. OUR CHOICE. At 6 rad/s an ankle crossing its play stopped the drive and the robot fell (test_stepping)
STIFF = {'hip_yaw': 100., 'hip_roll': 400., 'hip_pitch': 400., 'knee': 400., 'ankle_pitch': 400., 'ankle_roll': 100.}      # N.m/rad at the joint, the package's (spec.KP). Same joint stiffness at every gear ratio
def joint(name, who='moteus', ratio=12., fric=1., lash=1., stiff=1., amps=None, change=None):
    """One joint for openstack/twin. ratio: heavy joints' gear; arm joints keep 14:1. who 'reve': Revision E's published targets on the same motor, gear and position law."""
    k = kind(name); c = dict(spec.JOINT[k]); c['ratio'] = ratio if k == 'heavy' else c['ratio']; N = c['ratio']; m = MOTORS[c['motor']]; st = {a: v[0] for a, v in spec.settings(k).items()}; s = name.split('_', 1)[1]
    kj = STIFF.get(s, spec.KP[k]); Jt = {'heavy': .18, 'arm': .045}[k] + (m['j'] + FRAME['j1']) * N**2; kp = kj / N**2; st['servo.pid_position.kp'] = kp * math.tau; st['servo.pid_position.kd'] = 1.4 * math.sqrt(kp * Jt / N**2) * math.tau
    st['servo.max_current_A'] = amps or c['i_max']; turn = N / math.tau; st['servo.fault_position_error'] = STOPS[0] * turn; st['servo.fault_velocity_error'] = STOPS[1] * turn; st['servo.default_accel_limit'] = 100. * turn
    if who == 'reve': st['servo.pid_dq_hz'] = 1100.
    conf = {a: st[a] for a in ('servo.pid_position.kp', 'servo.pid_position.kd', 'servo.pid_position.ki', 'servo.pid_dq_hz', 'servo.max_current_A', 'servo.max_voltage', 'servo.fault_position_error', 'servo.fault_velocity_error', 'servo.timeout_mode', 'servo.default_accel_limit', 'servo.pwm_rate_hz')} | (change or {})
    pe = supply.R_ON[c['board']] + supply.SENSE; rth = m['rth']; bridge = dict(deadtime_s=50e-9) if who == 'reve' else {}; f0, f1 = (TWO['fix'], TWO['load']) if k == 'heavy' and N > 10 else (FRAME['fix'], FRAME['load'])
    return dict(name=name, drive='moteus_' + c['board'], level='joint', sign=1, motor=dict(pole_pairs=m['pp'], r_ohm=m['r'], l_h=(m['ld'] + m['lq']) / 2, ld_h=m['ld'], lq_h=m['lq'], kt_nm_a=m['kt'], rotor_j=m['j'] + FRAME['j1'], path_ohm=pe, flux_half_a=half(m, c['i_max']), coulomb_nm=m['d0'], viscous=m['d1'] / math.tau),
                gear=dict(ratio=N, k_nm_rad=FRAME['k'] * stiff, backlash_rad=FRAME['play'] * lash, fric_fixed_nm=f0 * fric, fric_load=f1 * fric), conf=conf, encoder=dict(cpr=16384), bridge=bridge, sense={}, config={}, bus_supply=dict(v=spec.FULL, r_ohm=.05, c_f=470e-6), ambient_c=25., thermal=dict(c_wind=255 * m['mass'], r_wc=.3, r_ca=rth - .3, c_case=600 * m['mass']), limits=dict(timeout_s=.05))


# ---- the plan: made once, before the first step, from the drawing ----------------------------------------------------
class Drawing:
    """Positions of the weight centre for many poses at once, trunk upright."""
    def __init__(self, path): self.L = rb.open(path, floating=True, contact=dict(floor=True)).model.links; self.mass = sum(l.m for l in self.L); self.iq = [NAMES.index(l.joint) if l.joint else -1 for l in self.L]
    def com(self, Q):
        n = len(Q); R, p = [], []; c = np.zeros((n, 3))
        for l, i in zip(self.L, self.iq):
            if l.up < 0: A, o = np.broadcast_to(np.eye(3), (n, 3, 3)), np.zeros((n, 3))
            else: a = l.axis; K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); s, k = np.sin(Q[:, i])[:, None, None], (1 - np.cos(Q[:, i]))[:, None, None]; A = R[l.up] @ (l.R @ (np.eye(3) + s * K + k * (K @ K))); o = p[l.up] + R[l.up] @ l.p
            R.append(A); p.append(o); c += l.m * (o + A @ l.c)
        return c / self.mass


def leg(side, d):
    """Angles that put the ankle at d (rows, from the trunk's origin) with the sole flat."""
    d = d - np.array([0, HIP if side == 0 else -HIP, -.05]); L = np.hypot(d[:, 1], d[:, 2]); D = np.minimum(np.hypot(d[:, 0], L), 2 * THIGH * .9995); r = np.arctan2(d[:, 1], -d[:, 2]); k = 2 * np.arccos(D / (2 * THIGH)); t = np.arctan2(-d[:, 0], L) - k / 2
    return np.stack([0 * r, r, t, k, -(t + k), -r], 1)


def soft(u): u = np.clip(u, 0, 1); return u**3 * (10 - 15 * u + 6 * u * u)


STEPS = dict(place=4, ahead=4, length=0.1, both=0.911, one=0.959, lift=0.04, wide=0.09, inside=0.015, height=0.66, first=1.2, last=1.2)
@functools.lru_cache(maxsize=32)
def _plan(key):
    x = dict(key); pdt = .002; n = x['place'] + x['ahead'] + (1 if x['ahead'] else 0); feet = np.array([[0, x['wide']], [0, -x['wide']]], float); t = x['first'] * .25; seg = []; marks = [0.]
    P = [(0., np.array([MID, 0.]))]; moves = []; pos = feet.copy()                   # push point: corners of a path; foot moves: start, end, foot, from, to
    hold = lambda f: pos[f] + np.array([MID, -x['inside'] * (1 if f == 0 else -1)]); loads = [(0., .5)]; P.append((t, P[-1][1])); loads.append((t, .5)); band = []
    for i in range(n):
        s = i % 2; f = 1 - s; first = i == 0; T = x['first'] * .75 if first else x['both']; t1 = t + T; band.append((t, t1, first)); P.append((t1, hold(s))); loads.append((t1, 1. if s == 0 else 0.)); t2 = t1 + x['one']; to = pos[f].copy()
        if i >= x['place']: k = i - x['place']; to[0] = pos[s][0] + (x['length'] if k < x['ahead'] else 0.)
        moves.append((t1, t2, f, pos[f].copy(), to)); P.append((t2, hold(s))); loads.append((t2, loads[-1][1])); pos[f] = to; t = t2; marks.append(t1 - T / 2 if not first else t1 - T)
    t1 = t + x['last']; band.append((t, t1, False)); P.append((t1, np.array([pos[:, 0].mean() + MID, 0.]))); loads.append((t1, .5)); marks.append(t1); T = t1 + .8; m = round(T / pdt) + 1; tt = np.arange(m) * pdt
    def path(c, v):
        o = np.empty((m, *np.shape(v[0]))); o[:] = v[-1]
        for (a, b, p, q) in zip(c, c[1:], v, v[1:]): i = (tt >= a) & (tt < b); u = soft((tt[i] - a) / max(b - a, 1e-9)); o[i] = np.asarray(p) + (u[:, None] if np.ndim(p) else u) * (np.asarray(q) - np.asarray(p))
        return o
    p = path([a for a, _ in P], [b for _, b in P]); wl = path([a for a, _ in loads], [b for _, b in loads]); bd = np.zeros(m)
    for a, b, first in band: i = (tt >= a) & (tt < b); u = (tt[i] - a) / (b - a); bd[i] = np.where(u < .5, 1. if first else np.minimum(1, 4 * u), np.minimum(1, 4 * (1 - u))) * .35
    bd[tt < band[0][0]] = .35; bd[tt >= band[-1][1]] = .35; i = (tt >= band[-1][0] + .5 * x['last']) & (tt < band[-1][1]); bd[i] = .35
    F = np.zeros((m, 2, 3)); F[:, 0, :2] = feet[0]; F[:, 1, :2] = feet[1]
    for a, b, f, z0, z1 in moves:
        i = (tt >= a) & (tt < b); u = (tt[i] - a) / (b - a); go = soft((u - .15) / .6)[:, None]; F[i, f, :2] = z0 + go * (z1 - z0); F[tt >= b, f, :2] = z1; up = soft(u / .4) * (1 - soft((u - .5) / .5)); F[i, f, 2] = x['lift'] * up
    # weight centre: c - (h/g) c'' = p, solved over the whole plan with c = p at both ends (Thomas algorithm). h: height of the weight centre above the sole
    d = Drawing(urdf()); c0 = None; Q = np.zeros((m, 24)); Q[:, 12:] = REST; trunk = np.zeros((m, 3)); trunk[:, 2] = x['height'] + SOLE + .05
    h = x['height'] + SOLE
    for it in range(7):
        r = (h / G) / pdt**2; A = np.full(m, 1 + 2 * r); y = p.copy(); A[0] = A[-1] = 1.; cc = np.zeros(m)
        cc[0] = 0.
        for i in range(1, m - 1): w = A[i] + r * cc[i - 1]; cc[i] = -r / w; y[i] = (y[i] + r * y[i - 1]) / w
        for i in range(m - 2, 0, -1): y[i] -= cc[i] * y[i + 1]
        for _ in range(3):
            for f in (0, 1): Q[:, 6 * f:6 * f + 6] = leg(f, F[:, f] + np.array([0, 0, SOLE]) - trunk)
            off = d.com(Q); trunk[:, :2] = y - off[:, :2]
        h1 = float(np.mean(trunk[:, 2] + off[:, 2]))
        if abs(h1 - h) < 1e-4: break
        h = h1
    grad = lambda a: np.gradient(a, pdt, axis=0); vF = grad(F); R = np.concatenate([Q, grad(Q), y, (trunk[:, 2] + off[:, 2])[:, None], grad(y), p, wl[:, None], bd[:, None], F[:, 0], vF[:, 0], F[:, 1], vF[:, 1]], 1); return np.ascontiguousarray(R), pdt, np.array(marks), h, d.mass, moves
def plan(**k):
    if set(k) - set(STEPS): raise ValueError(f'unknown step setting {set(k) - set(STEPS)}')
    return _plan(tuple((STEPS | k).items()))


# ---- the compiled runner ---------------------------------------------------------------------------------------------
_lib = []
SRC = [HERE / 'step.cpp', HERE / 'walk.hpp', TOP / 'openstack/robot/body.cpp', TOP / 'openstack/twin/joint.hpp', TOP / 'bench/plant.hpp', TOP / 'bench/json.hpp']
def lib():
    if _lib: return _lib[0]
    k = hashlib.sha256(b''.join(p.read_bytes() for p in SRC)).hexdigest()[:12]; so = WORK / f'step-{k}.so'
    if not so.exists():
        WORK.mkdir(parents=True, exist_ok=True); t = so.with_suffix(f'.{os.getpid()}.tmp'); sp.run(['g++', '-std=c++17', '-O3', '-march=x86-64-v3', '-ffp-contract=off', '-shared', '-fPIC', '-Wall', '-Wextra', '-Wno-misleading-indentation', '-o', str(t), str(SRC[0])], check=True); t.rename(so)
    L = C.CDLL(str(so)); p, i, f = C.c_void_p, C.c_int, C.c_double; d = np.ctypeslib.ndpointer(np.float64, flags='C'); I = np.ctypeslib.ndpointer(np.int32, flags='C'); ctl = [i, d, I, d, d, f, d, i, f, d, d, d, d, i, i, i]
    for n, r, a in [('error', C.c_char_p, []), ('gains', i, []), ('new', p, [p, C.POINTER(C.c_char_p), i, d, I, d, d, d, i, f, d, d, d, d, i, i, d, d, d, d, d, d, d, f, f, C.c_ulong]), ('free', None, [p]), ('run', i, [p, f]), ('event', None, [p, f, i, i, f]), ('second', None, [p, d, d, d, d, d, i]), ('push', None, [p, f, f, d, f]), ('save', None, [p]), ('back', None, [p]), ('rule', None, [p, i]), ('trace', None, [p, i]), ('rows', i, [p, p]),
                    ('talk', None, [p, i]), ('said', i, [p, p]), ('watts', i, [p, p]), ('lands', i, [p, p]), ('state', None, [p, d]), ('joints', None, [p, d]), ('ctl', p, ctl), ('ctl_free', None, [p]), ('ctl_step', None, [p, d, d, d, d, d])]:
        z = getattr(L, 'st_' + n); z.restype, z.argtypes = r, a
    assert L.st_gains() == len(GAINS); _lib.append(L); return L


STATE = 't fell tilt tilt_max cx cy cz vx vy lx ly lz rx ry rz lands_l lands_r fz_l fz_r ex ey back_j in_j back_w impulse_z s noticed gone fz leg_w leg_j book one_w'.split()
ROWS = 't s roll pitch roll_est pitch_est cx cy cz vx vy cx_est cy_est vx_est vy_est cx_plan cy_plan vx_plan vy_plan px_plan py_plan px_ask py_ask px py ex ey share share_plan fl fr lx ly lz rx ry rz lz_plan rz_plan watts mx my'.split() + [f'{a}_{j}' for j in NAMES[:12] for a in ('q', 'ask', 'nm', 'ff')]
JOINT = 'nm nm_land amps capped_s trip q winding_c rms'.split()


def unit(which, spread=None):
    """What one robot hides from its controller. None: exactly as drawn."""
    s = SPREAD | (spread or {}); g = np.random.default_rng([SEEDS[which[0]], which[1]]) if which else None; n = lambda k: g.normal(size=k) if which else np.zeros(k); z = lambda a, k: g.uniform(*a, k) if which else np.ones(k)
    return dict(fric=z(s['fric'], 24), lash=z(s['lash'], 24), stiff=z(s['stiff'], 24), mass=1 + s['mass'] * n(25), shift=s['shift'] * n(75).reshape(25, 3), zero=s['zero'] * n(24), gain=s['gain'] * n(24), off=s['off'] * n(24), gyro=n(3), acc=n(3), scale=n(6), mis=n(3), zero2=n(24), ph1=z((-3.14, 3.14), 24), ph2=z((-3.14, 3.14), 24), seed=1000 * SEEDS[which[0]] + which[1] if which else 1)


class Walk:
    """One robot and one plan. steps, gains, err, imu, link: changes to the tables above. who: 'moteus' or 'reve'. gear: dict of joint() arguments for the leg."""
    def __init__(self, unit_=None, who='moteus', steps=None, gains=None, imu=None, link=None, err=None, ratio=12., amps=1., hz=None, law=None, rule=0, h=1e-4, spread=None, scale=None, tmax=1., change=None, extra=None, second=None):
        L = self.L = lib(); u = self.unit = unit(unit_, spread)
        for k, v in (scale or {}).items(): u[k] = u[k] * v                          # e.g. dict(lash=2.) doubles every gear's play
        self.ratio = ratio; self.h = None; self.plan, self.pdt, self.marks, self.height, self.mass_drawn, self.moves = plan(**(steps or {})); q0 = self.plan[0, :24].copy(); J = [joint(n, who, ratio, u['fric'][i], u['lash'][i], u['stiff'][i], amps * spec.JOINT[kind(n)]['i_max'], change) for i, n in enumerate(NAMES)]
        drawn = [joint(n, who, ratio) for n in NAMES]; r = rb.open(urdf(), floating=True, contact=dict(floor=True, **(law or {}))); assert r.names == NAMES; nominal = r.model.links; self.links = r.links
        parts = np.array([[l.up, NAMES.index(l.joint) if l.joint else -1, *l.R.ravel(), *l.p, *l.axis, l.m] for l in nominal], float); cen = np.array([l.c for l in nominal], float); foot = np.array([r.links.index(s + '_foot') for s in ('left', 'right')], np.int32)
        r = self._real(r, u, extra); d = Drawing(urdf()); trunk = self.plan[0, 48:51] - d.com(q0[None])[0]; weight = r.model.links; r.reset(q0, base=[*trunk[:2], trunk[2] - .001, 0, 0, 0, 1]); self.body = r; self.mass = r.sums()['mass']; self.J = J
        x = GAINS | (gains or {}); assert set(x) == set(GAINS), set(x) - set(GAINS); m = IMU | (imu or {}); l = dict(LINKS[who]) | (link or {}); self.hz = float(hz or l.pop('hz')); l.pop('hz', None); e = ERR | (err or {}); assert set(e) == set(ERR)
        im = np.array([*(u['gyro'] * m['gyro_drift'] * m['warm_k']), *(u['acc'] * m['acc_drift'] * m['warm_k']), *(u['scale'][:3] * m['gyro_scale']), *(u['scale'][3:] * m['acc_scale']), *(u['mis'] * m['mount']), m['gyro_noise'], m['acc_noise_xy'], m['acc_noise_xy'], m['acc_noise_z'], m['gyro_hz'], m['acc_hz'], m['late_s'], 0., 0., .1])
        self.lim = np.array([tmax * peak(j) for j in drawn]); self.model = (len(nominal), np.concatenate([parts.ravel(), cen.ravel()]), foot, np.array([-SOLE, MID, *HALF]), np.array([x[k] for k in GAINS])); self.drawn = (np.array([j['gear']['k_nm_rad'] for j in drawn]), np.array([j['gear']['backlash_rad'] for j in drawn]), self.lim); self.rule = rule; self.after = bool(e['after_gear'])
        js = [json.dumps(ready(twin._joint(j, None))).encode() for j in J]
        self.h = L.st_new(r.h, (C.c_char_p * 24)(*js), *self.model, self.plan, len(self.plan), self.pdt, *self.drawn, self.marks, len(self.marks), rule, im, np.array([l[k] for k in ('host_s', 'slot_s', 'fw_min_s', 'fw_max_s', 'loss', 'per_bus')]), np.array([float(e[k]) for k in ERR]), u['gain'], np.zeros(24) + u['off'], u['zero'], q0, h, self.hz, u['seed'])
        if not self.h: raise RuntimeError(L.st_error().decode())
        o = SECOND | (second or {}); assert set(o) == set(SECOND)
        if o['own_zero'] is not None or o['bend']: L.st_second(self.h, u['zero'] if o['own_zero'] is None else o['own_zero'] * u['zero2'], np.full(24, float(o['bend'])), u['ph1'], u['ph2'], q0, int(o['home']))
        self.T = x['rest1'] + len(self.plan) * self.pdt

    def _real(self, r, u, extra):
        for i, l in enumerate(r.model.links): l.m *= u['mass'][i]; l.I = np.asarray(l.I) * u['mass'][i]; l.c = np.asarray(l.c, float) + u['shift'][i] * (np.linalg.norm(l.c) > .02)
        n = object.__new__(rb.Robot); model = r.model; keep = rb.urdf.read
        try: rb.urdf.read = lambda p: model; rb.Robot.__init__(n, urdf(), True, r.law | dict(floor=True))
        finally: rb.urdf.read = keep
        return n

    def __del__(self):
        if getattr(self, 'h', None): self.L.st_free(self.h); self.h = None
    def go(self, until=None):
        k = self.L.st_run(self.h, until or self.T)
        if k < 0: raise RuntimeError(self.L.st_error().decode())
        return k == 0
    def state(self): o = np.zeros(len(STATE)); self.L.st_state(self.h, o); return dict(zip(STATE, o.tolist()))
    def joints(self): o = np.zeros(24 * len(JOINT)); self.L.st_joints(self.h, o); return {k: o.reshape(24, -1)[:, i].copy() for i, k in enumerate(JOINT)}
    def _get(self, f): n = f(self.h, None); o = np.zeros(max(1, n)); f(self.h, o.ctypes.data); return o[:n]
    def rows(self): a = self._get(self.L.st_rows).reshape(-1, len(ROWS)); return {k: a[:, i] for i, k in enumerate(ROWS)}
    def watts(self): return self._get(self.L.st_watts)
    def lands(self): n = self.L.st_lands(self.h, None); o = np.zeros(2 * max(1, n)); self.L.st_lands(self.h, o.ctypes.data); return o[:2 * n].reshape(-1, 2)
    def trace(self, every=50): self.L.st_trace(self.h, every)
    def event(self, t, kind, joint, value=0.): self.L.st_event(self.h, t, KIND.get(kind, kind), NAMES.index(joint), value)
    def good(self):
        """Up at the end, each foot landed at least as often as planned (a foot may bounce), nothing tripped."""
        s = self.state(); return s['fell'] < 0 and s['lands_l'] >= sum(m[2] == 0 for m in self.moves) and s['lands_r'] >= sum(m[2] == 1 for m in self.moves) and not self.joints()['trip'].any() and s['tilt'] < .15


def peak(j):
    """Largest joint torque the drive's current limit allows: motor torque with saturation, times the gear."""
    a, h = j['conf']['servo.max_current_A'], j['motor']['flux_half_a']; return j['motor']['kt_nm_a'] * a * j['gear']['ratio']


def ready(y): y['fit']['enable_s'] = 0.; return y                                  # the drives are already on when the run starts: otherwise the robot falls for 17 ms
