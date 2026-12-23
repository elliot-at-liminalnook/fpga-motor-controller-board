"""One joint of the 24-joint robot is stopped by its protection. What should the other 23 do? SPDX-License-Identifier: MIT. OUR SIMULATION.

    from independent.commercial.studies import robotstop as R
    b = R.Bot('crouch', ('development', 1)); b.go(4.); b.strike(4., 'left_knee', 'frozen', policy='settle'); b.go(8.); b.state()

Included unchanged: studies/stepping (robot, drives, body sensor, balance and stepping controller; its plan for steps). New: tasks, how a stop runs in time, orders to the healthy joints, scores (plant.cpp)."""
import contextlib, ctypes as C, functools, hashlib, json, math, os, subprocess as sp
from pathlib import Path
import numpy as np
from .. import stepping as S
from ..stepping import G, HEAVY, LEG, ARM, NAMES, kind, rb, rm, twin, spec
HERE = Path(__file__).resolve().parent; WORK = S.TOP / 'build/robotstop'
RATIO = 15.                                                                         # the virtual joint's gear (joint/outside/PARTS.md)
SEEDS = dict(development=9101, selection=9102, confirmation=9103, wiring=9104, extra=9105, repeat=9106, crouching=9107, news=9108, bumps=9109)      # robots of this study only. The last four: the repair after review
KINDS = dict(gentle=0, frozen=1, limp=2); POLICIES = dict(carry=0, brake=1, hold=2, settle=3); STEPPING = dict(nearest=2, finish=3, undo=4)
# How a stop runs, s after the failure. joint/ and topics/STOPBOARD.md, "How a stop runs". frozen: brake coil off .2 ms, reset 3.5, supply branch cut 13 (joint/results/leg.json).
# limp: the drive lets go but keeps its health pulses; noticed after 12 ms. gentle: a planned stop or a false alarm: brake first, the drive holds for 45 ms more. These numbers are in plant.cpp, strike()
GRIP = (.0243, .0319); RISE = .006                                                  # brake torque reaches 90 % this long after its coil goes off, and starts RISE earlier (joint/outside/brake.py)
SHAFT_NM = 4.                                                                       # brake on a heavy joint's motor shaft, at least; up to 1.75 times (joint/outside/data.py, maker's B.8981.EN p. 15)
ARM_BRAKE = 14.                                                                     # N.m at an arm joint (topics/ROBOTPACK.md)
CAP = 1.2e-3                                                                        # F at each drive (joint/parts.py): what a cut branch lives on
HAND = 1.                                                                           # kg in each hand, known to the plan
ARMS = dict(rest=S.REST, up=np.array([-.45, .1, 0, -1.5, 0, 0, -.45, -.1, 0, -1.5, 0, 0]))   # up: the lift of ROBOTPACK.md, 1 kg held in front of the chest
STAND, LOW = .66, .54                                                               # ankle to hip-level height, m: knee bent 39 and 79 degrees


def branches(*groups):
    """One number per joint. groups: lists of joint names. Joints left out get a branch each."""
    o = [-1] * 24
    for k, g in enumerate(groups):
        for n in g: assert o[NAMES.index(n)] < 0, n; o[NAMES.index(n)] = k
    f = len(groups)
    for i in range(24):
        if o[i] < 0: o[i] = f; f += 1
    return o
def side(*js): return [[f'{s}_{j}' for j in js] for s in ('left', 'right')]
def pair(*js): return [f'{s}_{j}' for j in js for s in ('left', 'right')]
_arms = side(*ARM)
WIRING = {
    'a switch per joint': branches(),
    'one per limb': branches(*side(*LEG), *_arms),
    'hip and lower leg': branches(*side('hip_yaw', 'hip_roll', 'hip_pitch'), *side('knee', 'ankle_pitch', 'ankle_roll'), *_arms),
    'bend and roll': branches(*side('hip_yaw', 'hip_pitch', 'knee'), *side('hip_roll', 'ankle_pitch', 'ankle_roll'), *_arms),
    'knee with hip roll': branches(*side('hip_yaw', 'hip_roll', 'knee'), *side('hip_pitch', 'ankle_pitch', 'ankle_roll'), *_arms),
    'left with right': branches(pair('knee', 'hip_yaw'), pair('hip_pitch'), pair('hip_roll'), pair('ankle_pitch', 'ankle_roll'), *_arms),
    'both legs on one': branches(sum(side(*LEG), []), *_arms),
}


def unit(which):
    """What one robot hides: stepping's list, plus its brakes."""
    keep = dict(S.SEEDS)
    try: S.SEEDS.update(SEEDS); u = S.unit(which)
    finally: S.SEEDS.clear(); S.SEEDS.update(keep)
    g = np.random.default_rng([u['seed'], 31]); return u | dict(grip=g.uniform(*GRIP, 24) if which else np.full(24, .028), pull=g.uniform(1., 1.75, 24) if which else np.ones(24))


@functools.cache
def urdf(load=HAND):
    t = S.urdf_text()
    if load:                                                                        # the load is a ball fixed in each hand
        import re; m, c, I = rm.join(rm.slab(.3, (.03, .08, .12), (0, 0, -.07)), rm.ball(load, (0, 0, -.12), .04)); f = rm.fmt
        new = f'<inertial><origin xyz="{f(c)}"/><mass value="{f(m)}"/><inertia ixx="{f(I[0][0])}" ixy="{f(I[0][1])}" ixz="{f(I[0][2])}" iyy="{f(I[1][1])}" iyz="{f(I[1][2])}" izz="{f(I[2][2])}"/></inertial>'
        t, n = re.subn(r'(<link name="\w+_hand">\s*)<inertial>.*?</inertial>', lambda x: x[1] + new, t, flags=re.S); assert n == 2
    p = WORK / f'robot-{hashlib.sha256(t.encode()).hexdigest()[:10]}.urdf'; WORK.mkdir(parents=True, exist_ok=True)
    if not p.exists(): q = p.with_suffix(f'.{os.getpid()}'); q.write_text(t); q.rename(p)
    return p
@contextlib.contextmanager
def drawn_as(path):
    keep = S.urdf; S.urdf = lambda: path
    try: yield
    finally: S.urdf = keep


def poses(high, arms, feet=None, pdt=.002, load=HAND):
    """Plan rows for both feet on the floor: high (n) ankle-to-hip height, arms (n x 12), feet (2 x 3)."""
    n = len(high); feet = np.array([[0, .09, 0], [0, -.09, 0]]) if feet is None else np.asarray(feet, float); d = S.Drawing(urdf(load)); Q = np.zeros((n, 24)); Q[:, 12:] = arms; trunk = np.zeros((n, 3)); trunk[:, 2] = np.asarray(high) + S.SOLE + .05
    c = np.zeros((n, 2)) + feet[:, :2].mean(0) + [S.MID, 0]
    for _ in range(12):
        for f in (0, 1): Q[:, 6 * f:6 * f + 6] = S.leg(f, feet[f] + np.array([0, 0, S.SOLE]) - trunk)
        off = d.com(Q); trunk[:, :2] = c - off[:, :2]
    gr = lambda a: np.gradient(a, pdt, axis=0); F = np.repeat(feet[None], n, 0); one = np.ones((n, 1)); return np.ascontiguousarray(np.concatenate([Q, gr(Q), c, (trunk[:, 2] + off[:, 2])[:, None], gr(c), c, .5 * one, .35 * one, F[:, 0], 0 * F[:, 0], F[:, 1], 0 * F[:, 1]], 1))
def ramp(t, a, b, x, y): return x + (y - x) * S.soft((np.asarray(t) - a) / (b - a))
# task -> seconds, then height and arms over time. Every task starts after the 2.5 s in which the robot levels its body sensor
MOVE = dict(crouch=2., lift=1.2); REST0 = S.GAINS['rest1']; FIRST = .8
@functools.cache
def task(name, load=HAND):
    """rows, pdt, marks, height of the weight centre, foot moves, window of plan time in which the stop may strike."""
    pdt = .002
    if name == 'step':
        with drawn_as(urdf(load)): R, pdt, marks, h, _, moves = S._plan.__wrapped__(tuple(S.STEPS.items()))
        return R, pdt, marks, h, moves, (float(marks[1]), float(marks[-1]) - .3)
    d = MOVE.get(name, 2.); T = FIRST + 2 * d + .6 + 1.; t = np.arange(round(T / pdt) + 1) * pdt; there = ramp(t, FIRST, FIRST + d, 0., 1.) - ramp(t, FIRST + d + .6, FIRST + 2 * d + .6, 0., 1.)
    high = STAND + (LOW - STAND) * (there if name == 'crouch' else 0 * there); arm = ARMS['rest'] + (there if name == 'lift' else 0 * there)[:, None] * (ARMS['up'] - ARMS['rest']); R = poses(high, arm, load=load); return R, pdt, np.array([0., T]), float(R[0, 50]), [], (FIRST, FIRST + 2 * d + .6)


_lib = []
def lib():
    if _lib: return _lib[0]
    src = [HERE / 'plant.cpp', *S.SRC]; k = hashlib.sha256(b''.join(p.read_bytes() for p in src)).hexdigest()[:12]; so = WORK / f'plant-{k}.so'
    if not so.exists():
        WORK.mkdir(parents=True, exist_ok=True); t = so.with_suffix(f'.{os.getpid()}.tmp'); sp.run(['g++', '-std=c++17', '-O3', '-march=x86-64-v3', '-ffp-contract=off', '-shared', '-fPIC', '-Wall', '-Wextra', '-Wno-misleading-indentation', '-o', str(t), str(src[0])], check=True); t.rename(so)
    L = C.CDLL(str(so)); p, i, f = C.c_void_p, C.c_int, C.c_double; d = np.ctypeslib.ndpointer(np.float64, flags='C'); I = np.ctypeslib.ndpointer(np.int32, flags='C')
    n = S.lib().st_new; L.st_new.restype, L.st_new.argtypes = n.restype, n.argtypes; L.st_error.restype = C.c_char_p
    for n, r, a in [('new', p, [p, d, d, d, I, f, i]), ('free', None, [p]), ('save', None, [p]), ('back', None, [p]), ('strike', None, [p, f, i, i, i, i, I, i, f, i, f, f, f, f, f]), ('brake', None, [p, i, f, f, f]), ('run', i, [p, f, i]), ('plan', None, [p, d, i, i]), ('push', None, [p, f, f, d, f]), ('trace', None, [p, i]), ('rows', i, [p, p]), ('state', i, [p, p]), ('q', None, [p, d])]:
        z = getattr(L, 'rs_' + n); z.restype, z.argtypes = r, a
    _lib.append(L); return L


STATE = 't fell tilt tilt_max s rate heard out trips hand_v hand_down hand_sink body_v body_down foot_v work_j reach hit_v hit_t head_v leg_nm slipped low cx cy cz speed hand_v_late dead_branches gaveup lands_l lands_r t0 z mute'.split()
ROWS = 't s roll pitch x y z cx cy cz v fl fr lz rz hl hr cut'.split()


class Bot:
    """One robot at one task. Arguments that change the robot are those of stepping.Walk."""
    def __init__(self, what, unit_=None, load=HAND, ratio=RATIO, h=1e-4, gains=None, second=None, law=None, spread=None):
        L = self.L = lib(); self.b = None; u = self.unit = unit(unit_); self.what, self.load = what, load; self.plan, self.pdt, self.marks, self.height, self.moves, self.window = task(what, load); path = urdf(load); q0 = self.plan[0, :24].copy()
        J = [S.joint(n, 'moteus', ratio, u['fric'][i], u['lash'][i], u['stiff'][i]) for i, n in enumerate(NAMES)]; drawn = [S.joint(n, 'moteus', ratio) for n in NAMES]; r = rb.open(path, floating=True, contact=dict(floor=True, **(law or {}))); assert r.names == NAMES; nom = r.model.links; self.links = r.links
        parts = np.array([[l.up, NAMES.index(l.joint) if l.joint else -1, *l.R.ravel(), *l.p, *l.axis, l.m] for l in nom], float); cen = np.array([l.c for l in nom], float); foot = np.array([r.links.index(s + '_foot') for s in ('left', 'right')], np.int32)
        with drawn_as(path): r = S.Walk._real(self, r, u, None)
        d = S.Drawing(path); trunk = self.plan[0, 48:51] - d.com(q0[None])[0]; r.reset(q0, base=[*trunk[:2], trunk[2] - .001, 0, 0, 0, 1]); self.body = r; self.mass = r.sums()['mass']; x = S.GAINS | (gains or {}); m = S.IMU; l = S.LINKS['moteus']; e = S.ERR
        im = np.array([*(u['gyro'] * m['gyro_drift'] * m['warm_k']), *(u['acc'] * m['acc_drift'] * m['warm_k']), *(u['scale'][:3] * m['gyro_scale']), *(u['scale'][3:] * m['acc_scale']), *(u['mis'] * m['mount']), m['gyro_noise'], m['acc_noise_xy'], m['acc_noise_xy'], m['acc_noise_z'], m['gyro_hz'], m['acc_hz'], m['late_s'], 0., 0., .1])
        js = [json.dumps(S.ready(twin._joint(j, None))).encode() for j in J]; self.plan = np.ascontiguousarray(self.plan)
        a = L.st_new(r.h, (C.c_char_p * 24)(*js), len(nom), np.concatenate([parts.ravel(), cen.ravel()]), foot, np.array([-S.SOLE, S.MID, *S.HALF]), np.array([x[k] for k in S.GAINS]), self.plan, len(self.plan), self.pdt, np.array([j['gear']['k_nm_rad'] for j in drawn]), np.array([j['gear']['backlash_rad'] for j in drawn]), np.array([S.peak(j) for j in drawn]), self.marks, len(self.marks), 0,
                     im, np.array([l[k] for k in ('host_s', 'slot_s', 'fw_min_s', 'fw_max_s', 'loss', 'per_bus')]), np.array([float(e[k]) for k in S.ERR]), u['gain'], np.zeros(24) + u['off'], u['zero'], q0, h, l['hz'], u['seed'])
        if not a: raise RuntimeError(L.st_error().decode())
        self.nm = np.array([SHAFT_NM * ratio if kind(n) == 'heavy' else ARM_BRAKE for n in NAMES]) * u['pull']; hands = np.array([r.links.index(s + '_hand') for s in ('left', 'right')], np.int32)
        self.b = L.rs_new(a, self.nm, u['grip'] - RISE, u['grip'].copy(), hands, CAP, int(what == 'step')); self.after = None
    def __del__(self):
        if getattr(self, 'b', None): self.L.rs_free(self.b); self.b = None
    def go(self, until, stop=False):
        """Runs to `until`. The host lets the second part of a rule begin when the first is done (sink, lower the hands)."""
        while True:
            t = min(until, self.t + .02) if self.after else until; k = self.L.rs_run(self.b, t, int(stop))
            if k < 0: raise RuntimeError(self.L.st_error().decode())
            self.t = self.state()['t']
            if self.after and (z := self.state())['heard'] and z['rate'] == 0 and z['fell'] < 0: self._then(z['s'])
            if k or t >= until - 1e-9: return k == 0
    t = 0.
    def _then(self, s):
        """From where the plan stopped: 'sink' 0.12 m lower in a quarter of the speed of a fall from there, 'lower' the hands to the side, both in 2 s."""
        how, self.after = self.after, None; k = min(int(round(s / self.pdt)), len(self.plan) - 1); r = self.plan[k]; feet = np.array([r[57:60], r[63:66]]); d = S.Drawing(urdf(self.load)); high = r[50] - d.com(r[None, :24])[0][2] - S.SOLE - .05
        t = np.arange(round(3. / self.pdt) + 1) * self.pdt; w = ramp(t, 0, 2., 0., 1.); H = high + w * (min(high, LOW) - high if 'sink' in how else 0.); A = r[12:24] + w[:, None] * ((ARMS['rest'] - r[12:24]) if 'lower' in how else 0.); P = poses(H, A, feet, self.pdt, self.load); self.L.rs_plan(self.b, P, len(P), 0)
    def strike(self, t, joint, sort='frozen', policy='settle', how='nearest', wiring='one per limb', cut=True, giveup=0., then=None, reports=True, news=2e-3, slow=.3, haste=1., place=-1., lock=0.):
        """The stop. policy: what the healthy joints do. how: in a step, which way out. then: 'sink' or 'lower' once the plan has stopped. giveup: rad of felt tilt at which everything brakes. news: s until the robot computer hears. haste: how many times faster the foot comes down than in the plan. place: how far aside a foot is put, times the error (walk.hpp `place`). lock: s after the plan has stopped until every brake closes, 0 never."""
        self.L.rs_strike(self.b, t, NAMES.index(joint), KINDS[sort], POLICIES[policy], STEPPING[how], np.array(WIRING[wiring] if isinstance(wiring, str) else wiring, np.int32), int(cut), giveup, int(reports), news, slow, haste, place, lock); self.after = then
    def save(self): self.L.rs_save(self.b); self.kept = self.t
    def back(self): self.L.rs_back(self.b); self.t = self.kept; self.after = None
    def state(self): n = self.L.rs_state(self.b, None); assert n == len(STATE), n; o = np.zeros(n); self.L.rs_state(self.b, o.ctypes.data); return dict(zip(STATE, o.tolist()))
    def q(self): o = np.zeros(24); self.L.rs_q(self.b, o); return o
    def trace(self, every=50): self.L.rs_trace(self.b, every)
    def rows(self): n = self.L.rs_rows(self.b, None); o = np.zeros(max(1, n)); self.L.rs_rows(self.b, o.ctypes.data); a = o[:n].reshape(-1, len(ROWS) + 96); z = a[:, len(ROWS):].reshape(-1, 24, 4); return {k: a[:, i] for i, k in enumerate(ROWS)} | dict(q=z[:, :, 0], qd=z[:, :, 1], nm=z[:, :, 2], ask=z[:, :, 3])
    def push(self, t, js, angle=0., lasts=.1, high=.25): a = math.radians(angle); f = js / lasts; self.L.rs_push(self.b, t, lasts, np.array([f * math.cos(a), f * math.sin(a), 0.]), high)
def version(): return hashlib.sha256(b''.join((HERE / n).read_bytes() for n in ('plant.cpp', '__init__.py')) + b''.join(p.read_bytes() for p in S.SRC)).hexdigest()[:12]
