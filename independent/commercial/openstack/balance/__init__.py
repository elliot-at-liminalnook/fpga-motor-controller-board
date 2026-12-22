"""Standing on two feet with a simulated body sensor. SPDX-License-Identifier: MIT. OUR SIMULATION.

    from independent.commercial.openstack import balance
    s = balance.Stand(mode='balance', hz=500, unit=('development', 1)); s.shove(4., angle=0.)      # -> True if it stays up
The controller (controller.hpp) is handed drive answers and body-sensor readings only."""
import ctypes as C, functools, hashlib, json, math, os, subprocess as sp
from pathlib import Path
import numpy as np
from .. import robot, twin
from ..interface import load
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/openstack/balance'; ROBOT = HERE.parent / 'demo/robots/stand24'
DEG = math.pi / 180; G = 9.81
# Body sensor: Bosch BMI088, data sheet BST-BMI088-DS000-19 rev 1.9, pages 9-11, 16 and 39. It is the chip on the open pi3hat board (mjbots/pi3hat fw/bmi088.h at dcd58f7).
# "typ" zero offsets are used as one standard deviation, our reading. late_s: age of the sample when the host reads it, our estimate; the filter adds about 1 ms more.
IMU = dict(gyro_zero=1 * DEG, acc_zero=.020 * G, gyro_scale=.01, acc_scale=.005, mount=.5 * DEG, gyro_noise=.014 * DEG, acc_noise_xy=160e-6 * G, acc_noise_z=190e-6 * G, gyro_hz=230., acc_hz=230., late_s=1e-3,
           levelled=True, warm_k=20., acc_drift=.0002 * G, gyro_drift=.015 * DEG)                   # levelled: both zero offsets removed once, at rest and level, at 25 C, so only temperature drift x warm_k is left
PERFECT = dict(gyro_zero=0., acc_zero=0., gyro_scale=0., acc_scale=0., mount=0., gyro_noise=0., acc_noise_xy=0., acc_noise_z=0., late_s=0., gyro_hz=900., acc_hz=900., acc_drift=0., gyro_drift=0.)
# Messages: docs/independent-commercial/FLEET.md, 24 drives on four USB adapters: drives of one bus spread over about 0.7 ms, firmware acts after 179 to 432 us. host_s: our estimate.
LINK = dict(host_s=.2e-3, slot_s=.7e-3, fw_min_s=179e-6, fw_max_s=432e-6, loss=0., per_bus=6)
DIRECT = dict(host_s=0., slot_s=0., fw_min_s=0., fw_max_s=0., loss=0., per_bus=6)
ERR = dict(gain=0., off=0., noise=0., late=0.)                               # drive torque: share (1 sigma), N.m (1 sigma), N.m rms per message, extra seconds
GAINS = dict(on=1., tau_u=4., k=.93, kh=1., Kt=28., Kd=7.4, Mmax=4., lean=.8, ks=.27, kd=.56, ks_ank=.06, kd_ank=.42, pmax=.075, edge=.007, x0=.015, y0=0., tmax=6., rest0=3., rest1=4., blend=.2, kb=.004, slow=1., vf=2.5, gate=.025, ki=.9)      # tune.py, development robots only
ROWS = 't roll pitch roll_est pitch_est cx cy cz vx vy cx_est cy_est vx_est vy_est px_ask py_ask px py fz ankle_nm fx fy xi_x xi_y mx my'.split()
STATE = 't down t_touch v_touch tilt tilt_max cx cy cz vx vy vz jx jy jz kinetic potential w_joint w_push w_contact w_bearing fx fy bz'.split()
KIND = dict(off=0, short=1, brake=2, hung=3, jump=4, frozen=5, hold=6)
PUSH_T, PUSH_S, AFTER, HIGH = 6., .1, 2.5, .22                              # a shove starts at 6 s (stiff joints until 4 s, still enough from 3 s to zero the gyro; then balance comes on and the robot settles again), lasts 0.1 s, at the trunk's own centre of mass; judged 2.5 s later. The robot sways a little all the time, so the moment of the shove matters: study.py tries several
_lib = []


def lib():
    if _lib: return _lib[0]
    src = [HERE / 'balance.cpp', HERE / 'controller.hpp', robot.HERE / 'body.cpp', twin.HERE / 'joint.hpp', TOP / 'bench/plant.hpp', TOP / 'bench/json.hpp']; k = hashlib.sha256(b''.join(p.read_bytes() for p in src)).hexdigest()[:12]; so = WORK / f'balance-{k}.so'
    if not so.exists():
        WORK.mkdir(parents=True, exist_ok=True); t = so.with_suffix(f'.{os.getpid()}.tmp'); sp.run(['g++', '-std=c++17', '-O3', '-march=x86-64-v3', '-ffp-contract=off', '-shared', '-fPIC', '-Wall', '-Wextra', '-Wno-misleading-indentation', '-o', str(t), str(src[0])], check=True); t.rename(so)
    L = C.CDLL(str(so)); p, i, f = C.c_void_p, C.c_int, C.c_double; d = np.ctypeslib.ndpointer(np.float64, flags='C')
    for n, r, a in [('error', C.c_char_p, []), ('new', p, [p, i, C.POINTER(C.c_char_p), i, d, d, d, np.ctypeslib.ndpointer(np.int32), d, d, d, d, d, f, f, C.c_ulong, i, d]), ('free', None, [p]), ('run', i, [p, f, i]), ('zero', None, [p, d]), ('save', None, [p]), ('back', None, [p]), ('push', None, [p, f, f, d, f]), ('event', None, [p, f, i, i, f]), ('aim', None, [p, f, f]), ('trace', None, [p, i]), ('rows', i, [p, p, i]), ('state', None, [p, d]), ('ctl', p, [i, i, d, d, d, np.ctypeslib.ndpointer(np.int32), d, d, f]), ('ctl_free', None, [p]), ('ctl_step', None, [p, d, d, d, d]), ('talk', None, [p, i]), ('said', i, [p, p])]:
        z = getattr(L, 'bl_' + n); z.restype, z.argtypes = r, a
    _lib.append(L); return L


@functools.cache
def _files(): return load.robot(ROBOT)


SEEDS = dict(development=9301, selection=9302, confirmation=9303)


def unit(which):
    """Hidden differences of one robot: joints, body and sensor. Spreads are our estimates; the controller always believes the drawing. None: exactly as drawn, with a middling sensor."""
    g = np.random.default_rng([SEEDS[which[0]], which[1]]) if which else None; n = lambda k: g.normal(size=k) if which else np.zeros(k); z = lambda lo, hi, k: g.uniform(lo, hi, k) if which else np.ones(k)
    return dict(fric=z(.5, 1.5, 24), lash=z(.3, 1.5, 24), stiff=z(.5, 1.5, 24), mass=1 + .05 * n(25), shift=.005 * n(75).reshape(25, 3), zero=n(24), gyro=n(3) if which else np.array([1., 1, 1]) / 3**.5, acc=n(3) if which else np.array([1., 1, 1]) / 3**.5, scale=n(6), mount=n(3), seed=1000 * SEEDS[which[0]] + which[1] if which else 1)


class Stand:
    """One robot, one controller, one shove at a time. lean_m: start with the weight this far forward, by the ankles. After settle() every shove starts from the same saved moment."""
    def __init__(self, mode='balance', hz=500., unit_=None, gains=None, imu=None, link=None, err=None, stiff=1., h=100e-6, lean_m=0., events=(), ideal_drive=None, body=None, push_t=PUSH_T, zero=0.):
        # zero: how wrongly each joint's zero angle was set, rad, 1 sigma. 0 in every table but its own: a review found that this error was drawn and never used
        self.push_t = push_t
        L = self.L = lib(); u = unit(unit_); js = [dict(j, gear=dict(j['gear'])) for j in _files()]; q0 = np.array([j['q0_rad'] for j in js]); self.names = [j['name'] for j in js]; self.h = None
        for i, j in enumerate(js):
            a = j['gear']; a['fric_fixed_nm'] *= u['fric'][i]; a['fric_load'] *= u['fric'][i]; a['backlash_rad'] *= u['lash'][i]; a['k_nm_rad'] *= u['stiff'][i]; j['encoder'] = dict(cpr=16384, mount_rad=0.)
            if ideal_drive: a.update(ideal_drive)
        lean = lean_m / .79; q0 = q0 - lean * np.array(['ankle_pitch' in n for n in self.names]); r = robot.open(ROBOT / 'robot.urdf', floating=True, contact=dict(floor=True, **(body or {}))); nominal = r.model.links; r.reset(q0); low = min((lambda w: w[1][2] + (w[0] @ x)[2] - rad)(r.where(l.name)) for l in r.model.links for x, rad in l.balls)
        parts = np.array([[l.up, r.names.index(l.joint) if l.joint else -1, *l.R.ravel(), *l.p, *l.axis, l.m] for l in nominal], float); mid = np.array([l.c for l in nominal], float); foot = np.array([r.links.index(s + '_foot') for s in ('left', 'right')], np.int32)
        r = self._real(r, u); r.reset(q0, base=[0, 0, -low, *(np.sin([0, lean / 2, 0])), math.cos(lean / 2)]); self.body = r; self.mass = r.sums()['mass']
        mark = np.array([0 if not ('hip' in n or 'knee' in n or 'ankle' in n) else 2.5 if 'ankle_roll' in n else 2 if 'ankle' in n else .5 if 'hip_roll' in n else 1 for n in self.names], float); x = GAINS | (gains or {}); x['on'] = float(mode == 'balance')
        if set(x) != set(GAINS): raise ValueError(f'unknown gain {sorted(set(x) - set(GAINS))}')
        self.gains = x; self._model = (np.concatenate([parts.ravel(), mid.ravel()]), q0, mark, foot, np.array([-.06, .12, .035, -.06]), np.array([x[k] for k in GAINS])); self.hz = float(hz); m = IMU | (imu or {}); acc = u['acc'] * (m['acc_drift'] * m['warm_k'] if m['levelled'] else m['acc_zero'])
        im = np.array([*(u['gyro'] * (m['gyro_drift'] * m['warm_k'] if m['levelled'] else m['gyro_zero'])), *acc, *(u['scale'][:3] * m['gyro_scale']), *(u['scale'][3:] * m['acc_scale']), *(u['mount'] * (0 if m['levelled'] else m['mount'])), m['gyro_noise'], m['acc_noise_xy'], m['acc_noise_xy'], m['acc_noise_z'], m['gyro_hz'], m['acc_hz'], m['late_s'], 0., 0., .1])
        l = LINK | (link or {}); e = ERR | (err or {}); f = twin.fitted(); js_ = []
        for j in js:
            y = twin._joint(j, None)
            if stiff != 1: y['conf']['servo.pid_position.kp'] *= stiff; y['conf']['servo.pid_position.kd'] *= stiff**.5
            js_.append(json.dumps(y).encode())
        ev = np.array([[a, KIND[k], -1 if j is None else self.names.index(j), v] for a, k, j, v in events], float).reshape(-1, 4)
        self.h = L.bl_new(r.h, len(js), (C.c_char_p * len(js))(*js_), len(nominal), *self._model, im,
                          np.array([l[k] for k in LINK]), np.array([e[k] for k in ERR]), h, float(hz), u['seed'], len(ev), np.ascontiguousarray(ev))
        if not self.h: raise RuntimeError(L.bl_error().decode())
        if zero: L.bl_zero(self.h, np.ascontiguousarray(zero * u['zero'], float))
        self.settled = False

    def _real(self, r, u):
        """The same robot with slightly wrong masses and centres, unknown to the controller."""
        for i, l in enumerate(r.model.links): l.m *= u['mass'][i]; l.I = np.asarray(l.I) * u['mass'][i]; l.c = np.asarray(l.c, float) + u['shift'][i] * (np.linalg.norm(l.c) > .02)
        n = object.__new__(robot.Robot); path = r.model; keep = robot.urdf.read
        try: robot.urdf.read = lambda p: path; robot.Robot.__init__(n, ROBOT / 'robot.urdf', True, r.law | dict(floor=True))
        finally: robot.urdf.read = keep
        return n

    def __del__(self):
        if getattr(self, 'h', None): self.L.bl_free(self.h); self.h = None

    def run(self, until, stop=True):
        k = self.L.bl_run(self.h, until, stop)
        if k < 0: raise RuntimeError(self.L.bl_error().decode())
        return k

    def state(self): o = np.zeros(len(STATE)); self.L.bl_state(self.h, o); return dict(zip(STATE, o.tolist()))
    def trace(self, every=40): self.L.bl_trace(self.h, every)
    def rows(self): n = self.L.bl_rows(self.h, None, 0); o = np.zeros(n); self.L.bl_rows(self.h, o.ctypes.data, n); a = o.reshape(-1, len(ROWS)); return {k: a[:, i] for i, k in enumerate(ROWS)}
    def event(self, t, kind, joint=None, value=0.): self.L.bl_event(self.h, t, KIND[kind], -1 if joint is None else self.names.index(joint), value)
    def talk(self, on=True): self.L.bl_talk(self.h, on)
    def said(self):
        """Every message cycle: what the controller was given and what it asked for."""
        n = self.L.bl_said(self.h, None); o = np.zeros(n); self.L.bl_said(self.h, o.ctypes.data); k = len(self.names); a = o.reshape(-1, 6 * k + 6); return dict(q=a[:, :k], qd=a[:, k:2 * k], gyro=a[:, 2 * k:2 * k + 3], acc=a[:, 2 * k + 3:2 * k + 6], ask=a[:, 2 * k + 6:].reshape(len(a), k, 4))
    def aim(self, x0, y0): self.L.bl_aim(self.h, x0, y0)

    def settle(self):
        if not self.settled: self.fine = not self.run(self.push_t); self.L.bl_save(self.h); self.settled = True
        return self.fine

    def shove(self, js, angle=0., high=HIGH, lasts=PUSH_S, after=AFTER, quick=True):
        """js N.s sideways push on the trunk, angle in degrees from straight ahead, 90 to its left. True: on its feet and at rest at the end. quick: stop as soon as the answer is clear (balance.cpp, bl_run)."""
        if not self.settle(): return False
        self.L.bl_back(self.h); a = angle * DEG; f = js / lasts; self.L.bl_push(self.h, self.push_t, lasts, np.array([f * math.cos(a), f * math.sin(a), 0.]), high)
        if self.run(self.push_t + lasts + after, 2 if quick else 1): return False
        s = self.state(); return s['tilt'] < .25 and math.hypot(s['vx'], s['vy']) < .15

    def largest(self, angle=0., lo=0., hi=8., tol=.1, **k):
        """Largest shove survived, by halving. It assumes a bigger shove is never easier, which is false for stiff joints: use climb() for a safety claim."""
        if not self.settle() or not self.shove(lo, angle, **k): return -1.
        while hi - lo > tol + 1e-9:
            m = .5 * (lo + hi)
            if self.shove(m, angle, **k): lo = m
            else: hi = m
        return lo

    def climb(self, angle=0., step=.25, top=8., **k):
        """Every shove from `step` up in equal steps until the first fall. -> the last one before it. A robot rocked forwards can fall backwards, so a medium shove can be worse than a big one."""
        x = 0.
        while x < top and self.shove(x + step, angle, **k): x += step
        return x


class Controller:
    """The balance controller by itself, for a script: it holds no simulator. step() takes the drives' last joint angles and speeds and the body sensor's rate and acceleration
    (trunk axes, x forward, z up) and returns, per joint: target angle, extra torque in N.m, share of the drive's stiffness, share of its damping."""
    def __init__(self, gains=None, hz=500.): s = Stand('balance', hz, gains=gains); self.names, self.L, self.n = s.names, s.L, len(s.names); self.h = s.L.bl_ctl(self.n, s._model[0].size // 21, *s._model, float(hz))
    def step(self, q, qd, gyro, acc): o = np.zeros((self.n, 4)); self.L.bl_ctl_step(self.h, np.array(q, float), np.array(qd, float), np.array([*gyro, *acc], float), o); return o
    def __del__(self):
        if getattr(self, 'h', None): self.L.bl_ctl_free(self.h); self.h = None
