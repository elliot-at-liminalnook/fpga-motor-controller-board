"""The final parts on the 24-joint robot, with new rules for a slipped sensor, a lost leg bus and soft gears. SPDX-License-Identifier: MIT. OUR SIMULATION.

COPY of studies/robotpack/pack.py, sha256 cd6ff15f, taken 2026-12-22 so that later changes there cannot move the numbers here. Changed: Rules (new), the load may
differ between the hands, `stiff_min` (robots whose heavy gears passed a check at purchase), more faults, plant.cpp and joint.hpp are our copies in this folder.
Bodies: openstack/robot. Card: card.c, our copy of studies/watcher/watcher.c with one change. Settings and parts: studies/package. Motors: studies/gearing/catalog.py. No file there is changed.
"""
import copy, ctypes as C, functools, hashlib, json, math, os, subprocess as sp, sys
from pathlib import Path
import numpy as np
from ...openstack import robot as rb, twin
from ...openstack.robot import make as rm
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/recover'; G = 9.81
for p in (str(TOP), str(TOP / 'studies/gearing')):
    if p not in sys.path: sys.path.insert(0, p)
from catalog import FRAME, MOTORS                                                  # noqa: E402
import front as gf                                                                 # noqa: E402
from studies.package import spec, supply                                           # noqa: E402
from studies.regen import bus as regen                                             # noqa: E402
LEG = 'hip_yaw hip_roll hip_pitch knee ankle_pitch ankle_roll'.split(); ARM = 'sh_pitch sh_roll sh_yaw elbow wrist_pitch wrist_roll'.split()
NAMES = [f'{s}_{j}' for g in (LEG, ARM) for s in ('left', 'right') for j in g]; LIMB = [i // 6 for i in range(24)]      # one message bus of six drives, one stop card and one supply branch per limb
HEAVY = ('hip_roll', 'hip_pitch', 'knee', 'ankle_pitch')                            # OUR CHOICE: the eight joints that carry the robot. The package's sums also have eight heavy joints
# kg. Motors: catalog.py (maker). Gear .45: FRAME, a guess. Drive with fan .08 / .05: catalog.py. Brake .30 / .10: ESTIMATES, no data sheet read
MASS = {'heavy': MOTORS['M8325s']['mass'] + FRAME['mass'] + .08 + .30, 'arm': MOTORS['be8108']['mass'] + FRAME['mass'] + .05 + .10}
LINK = dict(host_s=.2e-3, slot_s=.7e-3, fw_min_s=179e-6, fw_max_s=432e-6, loss=0.)   # FLEET.md: six drives a bus at 250 Hz. host_s: our estimate
SOLE = .06; COP = .03                                                               # ankle to sole; middle of the foot ahead of the ankle (robot/make.py)
KIND = dict(off=0, short=1, hung=2, jump=3, frozen=4, bus=5, open=6, clamp=7, limp=8, stop=9, ownjump=10, ownfrozen=11)
J_ = 'nm a err err_rms rad_s back_w pa pb pc over_s a_mean mode fault off q qd motor'.split(); S_ = 't down tilt tilt_max slip x y z why_t rate speed'.split(); B_ = 'battery_j in_j out_j clamp_w battery_a_max battery_a_min seconds'.split(); K_ = 'top low clamp_j diode_j a_peak a_1ms a_back_1ms a_rms now'.split()
WHY = 'ok track fast over cross silent drive volts amps sensor limit host'.split(); WKIND = 'none hold grip now'.split()


def kind(name, heavy=HEAVY): return 'heavy' if any(name.endswith('_' + h) for h in heavy) else 'arm'


# ---- the robot -------------------------------------------------------------------------------------------------------
def urdf_text(parts=True, load=0., heavy=HEAVY, right=None):
    """robot24 of openstack/robot/make.py. parts: each joint's motor ball weighs what the recommended motor, gear, drive and brake weigh. load: kg held in each hand, or in the left one if right is given."""
    loads = dict(left=load, right=load if right is None else right)
    def m(limb_joint, drawn): return MASS[kind('_' + limb_joint, heavy)] if parts else drawn
    d = rm.Doc('robotpack'); d.link('trunk', rm.slab(12, (.18, .28, .45), (0, 0, .25)), spheres=[((0, 0, .5), .1)]); X, Y, Z = rm.X, rm.Y, rm.Z; rod, ball, slab = rm.rod, rm.ball, rm.slab
    for s, y in (('left', 1), ('right', -1)):                                       # a ball stands for the NEXT joint's motor and gearbox, as in make.py; hip yaw and shoulder pitch motors are part of the 12 kg trunk
        n = lambda x: f'{s}_{x}'
        d.link(n('hip_a'), ball(m('hip_roll', .6), (0, 0, -.03))); d.joint(n('hip_yaw'), 'trunk', n('hip_a'), (0, .09 * y, 0), Z, -1, 1)
        d.link(n('hip_b'), ball(m('hip_pitch', .8), (0, 0, 0))); d.joint(n('hip_roll'), n('hip_a'), n('hip_b'), (0, 0, -.05), X, -.8, .8)
        d.link(n('thigh'), rod(1.4, (0, 0, -.35)), ball(m('knee', .9), (0, 0, -.33))); d.joint(n('hip_pitch'), n('hip_b'), n('thigh'), (0, 0, 0), Y)
        d.link(n('shin'), rod(.9, (0, 0, -.35)), ball(m('ankle_pitch', .4), (0, 0, -.31))); d.joint(n('knee'), n('thigh'), n('shin'), (0, 0, -.35), Y, -.05, 2.4)
        d.link(n('ankle'), ball(m('ankle_roll', .3), (0, 0, 0))); d.joint(n('ankle_pitch'), n('shin'), n('ankle'), (0, 0, -.35), Y, -1.2, 1.2)
        d.link(n('foot'), slab(.5, (.2, .09, .03), (.03, 0, -.04)), spheres=[((x, z, -.04), .02) for x in (-.06, .12) for z in (-.035, .035)]); d.joint(n('ankle_roll'), n('ankle'), n('foot'), (0, 0, 0), X, -.6, .6)
    for s, y in (('left', 1), ('right', -1)):
        n = lambda x: f'{s}_{x}'
        d.link(n('sh_a'), ball(m('sh_roll', .5), (0, .02 * y, 0))); d.joint(n('sh_pitch'), 'trunk', n('sh_a'), (0, .16 * y, .42), Y, -3, 3)
        d.link(n('sh_b'), ball(m('sh_yaw', .5), (0, 0, 0))); d.joint(n('sh_roll'), n('sh_a'), n('sh_b'), (0, .05 * y, 0), X, -2.5, 2.5)
        d.link(n('upper'), rod(.6, (0, 0, -.27)), ball(m('elbow', .5), (0, 0, -.25))); d.joint(n('sh_yaw'), n('sh_b'), n('upper'), (0, 0, 0), Z)
        d.link(n('fore'), rod(.4, (0, 0, -.22)), ball(m('wrist_pitch', .25), (0, 0, -.2))); d.joint(n('elbow'), n('upper'), n('fore'), (0, 0, -.27), Y, -2.4, .05)
        d.link(n('wrist'), ball(m('wrist_roll', .15), (0, 0, 0), .03)); d.joint(n('wrist_pitch'), n('fore'), n('wrist'), (0, 0, -.22), Y, -1.4, 1.4)
        hand = [slab(.3, (.03, .08, .12), (0, 0, -.07))] + ([ball(loads[s], (0, 0, -.12), .04)] if loads[s] else []); d.link(n('hand'), *hand, spheres=[((0, 0, -.12), .03)]); d.joint(n('wrist_roll'), n('wrist'), n('hand'), (0, 0, 0), X, -1.4, 1.4)
    return d.text()


@functools.cache
def urdf(parts=True, load=0., heavy=HEAVY, right=None):
    t = urdf_text(parts, load, heavy, right); p = WORK / f'robot-{hashlib.sha256(t.encode()).hexdigest()[:10]}.urdf'; WORK.mkdir(parents=True, exist_ok=True)
    if not p.exists(): q = p.with_suffix(f'.{os.getpid()}'); q.write_text(t); q.rename(p)
    return p


def half(m, at):                                                                    # one-number saturation with the catalogue's torque at `at` amperes, as studies/package/runs.py
    if m['sat'][0] == 'half': return m['sat'][1]
    k = m['kt'] * at / gf.torque(m, at) - 1; return at / math.sqrt(k) if k > 1e-9 else 0.


TWO = dict(fix=.4057 * 1.5, load=.0965 + .0204 * 1.0965)                             # studies/legratio/parts.py 'two-stage planetary', copied 2026-12-22 08:30 UTC
def at(ratio, kp): return kp * (spec.JOINT['heavy']['ratio'] / ratio)**2             # the settings count in motor turns: this keeps the same N.m/rad at the joint
def joint(name, heavy=HEAVY, fric=1., lash=1., stiff=1., change=None, ratio=None, kp=None, stages=1, tired=False):
    """One joint in the form openstack/twin wants, with the package's settings (studies/package/settings.csv).
    ratio: the gear really fitted. kp: N.m/rad at a 14:1 joint; use at(ratio, kp) for another. stages: 2 takes the two-stage friction of studies/legratio/parts.py. tired: the package's bad day, motor 10% weak, 30% more resistance, twice the friction."""
    k = kind(name, heavy); c = dict(spec.JOINT[k]); c['ratio'] = ratio or c['ratio']; m = MOTORS[c['motor']]; st = {a: v[0] for a, v in spec.settings(k).items()}
    f0, f1 = (FRAME['fix'], FRAME['load']) if stages == 1 else (TWO['fix'], TWO['load']); fric = fric * (2. if tired else 1.); m = dict(m, r=m['r'] * 1.3, kt=m['kt'] * .9) if tired else m
    if kp: a = kp / spec.KP[k]; st['servo.pid_position.kp'] *= a; st['servo.pid_position.kd'] *= math.sqrt(a)
    conf = {a: st[a] for a in ('servo.pid_position.kp', 'servo.pid_position.kd', 'servo.pid_position.ki', 'servo.pid_dq_hz', 'servo.max_current_A', 'servo.max_voltage', 'servo.fault_position_error', 'servo.fault_velocity_error', 'servo.timeout_mode', 'servo.default_accel_limit', 'servo.pwm_rate_hz')} | (change or {}); pe = supply.R_ON[c['board']] + supply.SENSE; rth = m['rth']
    j = dict(name=name, drive='moteus_' + c['board'], level='joint', sign=1, motor=dict(pole_pairs=m['pp'], r_ohm=m['r'], l_h=(m['ld'] + m['lq']) / 2, ld_h=m['ld'], lq_h=m['lq'], kt_nm_a=m['kt'], rotor_j=m['j'] + FRAME['j1'], path_ohm=pe, flux_half_a=half(m, c['i_max']), coulomb_nm=m['d0'], viscous=m['d1'] / math.tau),
             gear=dict(ratio=c['ratio'], k_nm_rad=FRAME['k'] * stiff, backlash_rad=FRAME['play'] * lash, fric_fixed_nm=f0 * fric, fric_load=f1 * fric), conf=conf, encoder=dict(cpr=16384), bridge={}, sense={}, config={}, bus_supply=dict(v=spec.FULL, r_ohm=.05, c_f=470e-6), ambient_c=40., thermal=dict(c_wind=255 * m['mass'], r_wc=.3, r_ca=rth - .3, c_case=600 * m['mass']), limits=dict(timeout_s=.05))
    return j


# ---- where the robot stands: poses, weight centre, torques ------------------------------------------------------------
class Body:
    """The planner's idea of the robot: exactly as drawn. Positions from the robot file; torques from openstack/robot's inverse()."""
    def __init__(self, path, fixed=False):
        self.r = rb.open(path, floating=not fixed, contact=dict(floor=not fixed)); self.L = self.r.model.links; self.names = self.r.names; assert self.names == NAMES; self.mass = sum(l.m for l in self.L); self.iq = [self.names.index(l.joint) if l.joint else -1 for l in self.L]; self.li = [l.name for l in self.L]; self.fixed = fixed

    def frames(self, q):
        R, p = [], []
        for l, i in zip(self.L, self.iq):
            if l.up < 0: R.append(np.eye(3)); p.append(np.zeros(3)); continue
            a = l.axis; K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); R.append(R[l.up] @ l.R @ (np.eye(3) + math.sin(q[i]) * K + (1 - math.cos(q[i])) * K @ K)); p.append(p[l.up] + R[l.up] @ l.p)
        return R, p

    def com(self, q): R, p = self.frames(q); return sum(l.m * (o + A @ l.c) for l, A, o in zip(self.L, R, p)) / self.mass, p[self.li.index('left_foot')]

    def legs(self, arms, bend, x0=COP):
        """Trunk upright, feet flat, weight centre x0 ahead of the ankles. bend: half the knee angle."""
        q = np.zeros(24); q[12:] = arms; lo, hi = -.4, .4
        for _ in range(22):
            m = .5 * (lo + hi); q[[2, 8]] = -(bend + m); q[[3, 9]] = 2 * bend; q[[4, 10]] = -(bend - m); c, f = self.com(q)
            if c[0] - f[0] > x0: lo = m
            else: hi = m
        if self.lean: self.sideways(q)
        return q                                                                    # more m swings the thighs forward, so the feet move ahead and the weight centre falls back

    lean = False
    def off_middle(self, q): R, p = self.frames(q); return float((sum(l.m * (o + A @ l.c) for l, A, o in zip(self.L, R, p)) / self.mass)[1] - .5 * (p[self.li.index('left_foot')][1] + p[self.li.index('right_foot')][1]))
    def sideways(self, q):
        """Lean both legs by the same small angle, trunk and feet level, until the weight centre is midway between the feet. Changes q."""
        for _ in range(3): d = self.off_middle(q); e = q.copy(); e[[1, 7]] += 1e-3; e[[5, 11]] -= 1e-3; k = (self.off_middle(e) - d) / 1e-3; q[[1, 7]] -= d / k; q[[5, 11]] += d / k

    def torques(self, q, qd, qdd, acc):
        """Joint torque at the gear output for a motion with both feet flat, the floor's push shared equally. acc: acceleration of the trunk (3)."""
        r = self.r; t = r.inverse(q, qd, qdd, np.array([*acc, 0, 0, 0.])); 
        if self.fixed: return t
        M, F = r.wrench[:3], r.wrench[3:]; R, p = self.frames(q); f = [self.li.index(s + '_foot') for s in ('left', 'right')]; z = p[f[0]][2] - SOLE; x = (z * F[0] - M[1]) / F[2]; t = t.copy()      # moment about the trunk: z Fx - x Fz = My
        for k in f:
            at = np.array([x, p[k][1], z]); i = k
            while self.L[i].up >= 0: t[self.iq[i]] -= (R[i] @ self.L[i].axis) @ np.cross(at - p[i], F / 2); i = self.L[i].up
        return t


def jerk(u): u = np.clip(u, 0, 1); return u**3 * (10 - 15 * u + 6 * u * u)


def make_plan(body, fn, T, grid=.01, x0=COP):
    """fn(t) -> (bend of the legs, 12 arm angles), or 24 joint angles for a held trunk. Returns rows of (angle, speed, extra torque) every millisecond, and the planned peak torques."""
    from scipy.interpolate import CubicSpline
    n = round(T / grid) + 1; tt = np.arange(n) * grid; Q = np.array([fn(t) if body.fixed else body.legs(fn(t)[1], fn(t)[0], x0) for t in tt]); s = CubicSpline(tt, Q, bc_type='clamped'); V, A = s(tt, 1), s(tt, 2)
    if body.fixed: acc = np.zeros((n, 3))
    else: P = np.array([-body.com(q)[1] for q in Q]); acc = CubicSpline(tt, P, bc_type='clamped')(tt, 2)
    F = np.array([body.torques(q, v, a, c) for q, v, a, c in zip(Q, V, A, acc)]); ms = np.arange(round(T * 1000) + 1) * 1e-3; out = np.stack([s(ms), s(ms, 1), np.stack([np.interp(ms, tt, F[:, j]) for j in range(24)], 1)], 2); return out, F


REST = np.array([.15, .1, 0, -.4, 0, 0, .15, -.1, 0, -.4, 0, 0])                     # arms: slightly bent, hands clear of the legs
def arms(sh, el, wr=0., spread=.1): return np.array([sh, spread, 0, el, wr, 0, sh, -spread, 0, el, wr, 0], float)


# ---- the compiled runner ----------------------------------------------------------------------------------------------
class Lim(C.Structure): _fields_ = [(k, C.c_float) for k in 'track fast over cross lo hi'.split()]
class Cfg(C.Structure): _fields_ = [(k, C.c_int) for k in 'joints track_n fast_n over_n cross_n sensor_n volts_n amps_n'.split()] + [('tick_s', C.c_float), ('coast_s', C.c_float), ('silent_n', C.c_int)] + [(k, C.c_float) for k in 'host_s volts amps grip_s cut_s'.split()] + [('always_cut', C.c_int), ('calm_s', C.c_float), ('settle_s', C.c_float), ('j', Lim * 6)]
_lib = []


def lib():
    if _lib: return _lib[0]
    src = [HERE / 'plant.cpp', TOP / 'openstack/robot/body.cpp', HERE / 'joint.hpp', TOP / 'bench/plant.hpp', TOP / 'bench/json.hpp', HERE / 'card.c', HERE / 'watcher.h']; k = hashlib.sha256(b''.join(p.read_bytes() for p in src)).hexdigest()[:12]; so = WORK / f'plant-{k}.so'
    if not so.exists():
        WORK.mkdir(parents=True, exist_ok=True); t = so.with_suffix(f'.{os.getpid()}.tmp'); o = so.with_suffix(f'.{os.getpid()}.o'); sp.run(['gcc', '-std=c99', '-O2', '-fPIC', '-c', str(src[5]), '-o', str(o)], check=True)
        sp.run(['g++', '-std=c++17', '-O3', '-march=x86-64-v3', '-ffp-contract=off', '-shared', '-fPIC', '-Wall', '-Wextra', '-Wno-misleading-indentation', '-Wno-missing-field-initializers', '-o', str(t), str(src[0]), str(o)], check=True); o.unlink(); t.rename(so)
    L = C.CDLL(str(so)); p, i, f = C.c_void_p, C.c_int, C.c_double; d = np.ctypeslib.ndpointer(np.float64, flags='C'); I = np.ctypeslib.ndpointer(np.int32, flags='C')
    for n, r, a in [('error', C.c_char_p, []), ('new', p, [p, i, C.POINTER(C.c_char_p), I, d, d, d, d, p, I, f, f, C.c_ulong, i, i, f]), ('free', None, [p]), ('plan', None, [p, d, i, f, i]), ('event', None, [p, f, i, i, f]), ('push', None, [p, f, f, d, f]), ('run', i, [p, f, i]), ('zero', None, [p]), ('believe', None, [p, d, d, d]), ('rules', None, [p, d, d]), ('seen', None, [p, d]), ('save', None, [p]), ('back', None, [p]), ('trace', None, [p, i]), ('rows', C.c_long, [p, p]), ('joint', None, [p, i, d]), ('bus', None, [p, d]), ('state', None, [p, d]), ('watch', None, [p, i, d]), ('bus_only', None, [d, d, f, f, d]), ('cfg_size', i, [])]:
        z = getattr(L, 'rp_' + n); z.restype, z.argtypes = r, a
    assert L.rp_cfg_size() == C.sizeof(Cfg); _lib.append(L); return L


def supply_of(limb=LIMB, heavy=HEAVY, volts=spec.FULL, clamp=spec.CLAMP_OHM, extra=0., tvs=8, warm=85., ohm=.03, dead=()):
    """The four branches. Wiring, battery and capacitor shares: studies/regen/bus.py. clamp ohms, thresholds, diodes: studies/package. extra: farads added at each branch (WATCHER.md suggests 1 mF)."""
    full = spec.FULL; keep = regen.KEEP[full]; name, lo, hi, vc, ic, k = regen.TVS[full]; own = regen.TVS_BOARD['x1']
    row = [volts, ohm, 1e-6, 100e-6, .012, 1e-6, spec.CLAMP_ON, spec.CLAMP_OFF, spec.CLAMP_DELAY, hi * (1 + k / 100 * (warm - 25)), (vc - hi) / ic, own[2], (own[3] - own[2]) / own[4]]      # 100 uF on the main node: our estimate, there are no finger boards here
    for b in range(4): js = [n for n, l in zip(NAMES, limb) if l == b]; row += [sum(regen.NOMINAL_C['x1' if kind(n, heavy) == 'heavy' else 'n1'] for n in js) * keep + extra, 0. if b in dead else clamp, float(tvs * len(js)), float(len(js))]
    return np.array(row)


LIMITS = json.loads((TOP / 'studies/watcher/results/limits.json').read_text())['chosen']
def watch_cfg(names, heavy=HEAVY, limits=None, coast=.02, gentle=0):
    """studies/watcher's chosen limits: its heavy joint's for the x1 joints, its elbow's for the n1 joints. The calmer rule is on. Branch: 60 A, the stop card's design (ARCHITECTURE.md), 46.8 V as there."""
    c = Cfg(6, 2, 2, 2, 2, 5, 2, 3, 1e-3, coast, 3, .25, spec.FULL + 9, 60., .02, 5e-3, 2 * gentle, .04, .1)
    for i, n in enumerate(names):
        h = kind(n, heavy) == 'heavy'; L = {k: (LIMITS['heavy'][k][0] if h else LIMITS['arm'][k][1]) for k in ('track', 'fast', 'over', 'cross')} | ((limits or {}).get('heavy' if h else 'arm', {})); c.j[i] = Lim(L['track'], L['fast'], L['over'], L['cross'], -3.5, 3.5)
    return c


SEEDS = dict(development=81, selection=82, confirmation=83, selection2=84, second=85)                          # not the robots of ROBOTPACK.md (71 to 73)
def unit(which, stiff_min=.5):
    """Hidden differences of one robot, unknown to the planner. Spreads are ESTIMATES, the ones studies/watcher uses."""
    if which is None: return dict(fric=np.ones(24), lash=np.ones(24), stiff=np.ones(24), mass=np.ones(25), r=np.ones(24), v=np.zeros(24), seed=1)
    g = np.random.default_rng([SEEDS[which[0]], which[1]]); return dict(fric=g.uniform(.5, 1.5, 24), lash=g.uniform(.3, 1.5, 24), stiff=np.maximum(g.uniform(.5, 1.5, 24), 0.) if stiff_min <= .5 else g.uniform(stiff_min, 1.5, 24), mass=1 + .03 * g.standard_normal(25), r=g.uniform(.75, 1.1, 24), v=g.uniform(-.15, .15, 24), seed=1000 * SEEDS[which[0]] + which[1])


def zero_error(seed): g = np.random.default_rng([seed, 19]); a, m = g.uniform(0, math.tau, 24), g.uniform(0, 1, 24); return np.stack([m * np.cos(a), m * np.sin(a)])


# What the robot does about trouble. The defaults are the rules ROBOTPACK.md ends with.
#   timeout  s without a command before a drive slows down by itself (servo.default_timeout_s)      keepff  it then keeps the last extra torque (one changed line in the maker's code)
#   jump     a step of the motor's angle sensor that no motor could make, rad at the rotor: the drive takes it out again and reports it. 0: off      own  the same for the card's sensor, rad at the joint
#   lost     replies missing on a whole limb before the host acts; do: 0 the old way, 1 close every brake, 2 the other limbs follow the path the lost drives take by themselves, 3 the same, then brakes
#   slow     rad/s2 at the joint with which a drive slows down after the timeout, knee and the other joints      onslip  1: stop the plan gently after a corrected slip, 0: carry on
#   vote     rad, electrical: the drive believes the voltage of its turning motor over its angle sensor when they differ by more. 0: off
#   gentle   1: when the two angle sensors disagree, brake first and reset the drive when the brakes grip. 0: reset at once
#   vote2    the lower limit once a slip has been seen, 0: a third of vote     hold  s the disagreement must last
#   zero     HIDDEN, not a rule: how wrong this robot's current sensors are at zero, A at most, any direction
#   steer    1/s: the host slowly corrects each heavy joint's command by the angle the card sees behind the gear, at most 0.05 rad
#   trim     share of the expected gear twist that the host adds to every command
RULES = dict(vote2=0., hold=1e-3, zero=0., timeout=.05, jump=0., own=0., lost=3, do=0, onslip=0, vote=0., vmin=.25, keepff=0, gentle=0, steer=0., slow=(100., 100.), trim=0.)


class Run:
    """One robot, one plan. After start() the first plan point is held for 1 s, then the plan runs; t = 0 is the start of the plan."""
    def __init__(self, plan, body, *, parts=True, load=0., heavy=HEAVY, unit_=None, fixed=False, bus=None, limb=None, watch=True, react=1, hz=250., link=None, settle=1., loop=False, drop=0., joints=None, limits=None, brake_s=.02, h=50e-6, trace=0, floor=None, brakes=True, twist=None, believe=None, lined_up=None, rules=None, stiff_min=.5, right=None, slip_s=0., coast=None):
        L = self.L = lib(); u = unit(unit_, stiff_min); R = RULES | (rules or {}); self.h = None; self.heavy = heavy; self.settle = settle; joints = joints or {}; js = [joint(n, heavy, u['fric'][i], u['lash'][i], u['stiff'][i], **{**joints.get('all', {}), **joints.get(kind(n, heavy), {}), **joints.get(n.split('_', 1)[1], {})}) for i, n in enumerate(NAMES)]; self.ratio = [j['gear']['ratio'] for j in js]
        r = rb.open(urdf(parts, load, heavy, right), floating=not fixed, contact=dict(floor=not fixed, **(floor or {}))); q0 = plan[0, :, 0]; nominal = r.model.links
        if unit_: r = self._real(r, u, fixed)
        base = [0, 0, 0 if not fixed else 1.2, 0, 0, 0, 1.]
        if not fixed: r.reset(q0); w = r.where('left_foot'); base[2] = -(w[1][2] - SOLE) - .0005 + drop
        r.reset(q0, base=base); self.body = r; self.mass = r.sums()['mass'] if not fixed else sum(l.m for l in r.model.links); limb = np.array(limb or LIMB, np.int32); self.limb = limb
        cf = (Cfg * 4)(*[watch_cfg(NAMES[6 * k:6 * k + 6], heavy, limits, coast or .02, R['gentle']) for k in range(4)]) if watch else None; self.watching = watch
        k = LINK | (link or {}); foot = np.array([r.links.index(s + '_foot') for s in ('left', 'right')], np.int32); br = np.array([spec.JOINT[kind(n, heavy)]['brake_nm'] for n in NAMES]) * (np.array([brakes[kind(n, heavy)] for n in NAMES]) if isinstance(brakes, dict) else brakes)
        self.h = L.rp_new(r.h, 24, (C.c_char_p * 24)(*[json.dumps(twin._joint(j, None)).encode() for j in js]), limb, br, np.ascontiguousarray(q0), supply_of(limb, heavy) if bus is None else bus, np.array([k[x] for x in LINK]), cf, foot, h, float(hz), u['seed'], int(fixed), react, brake_s)
        if not self.h: raise RuntimeError(L.rp_error().decode())
        hold = np.repeat(plan[:1], round(settle * 1000), 0).copy(); hold[:, :, 1] = 0; self.plan = np.ascontiguousarray(np.concatenate([hold, plan]) if not loop else plan); 
        if loop: self.plan = np.ascontiguousarray(plan); self.settle = 0.
        self.k = [j['gear']['k_nm_rad'] for j in js]; e = np.random.default_rng([u['seed'], 9]).uniform(.9, 1.1, 24); known = 1 / (np.array(self.k) * e)      # each gear's softness as measured once, within 10% (ESTIMATE)
        if R['trim']: self.plan = self.plan.copy(); b = R['trim'] * self.plan[:, :, 2] * known; self.plan[:, :, 0] += b; self.plan[:, :, 1] += np.gradient(b, 1e-3, axis=0)
        L.rp_plan(self.h, self.plan, len(self.plan), 1e-3, int(loop))
        # twist: None, the watcher's rule as it is. 'catalogue': it takes off the twist of the gear as listed. 'measured': of this robot's own gears, each known within 10% (ESTIMATE).
        # believe: {joint: ratio} where the host is wrong about a gear. lined_up: joint angles at which motor and joint counts were matched, default joint zero
        soft = np.zeros(24) if not twist else np.full(24, 1 / FRAME['k']) if twist == 'catalogue' else known
        L.rp_believe(self.h, np.array([(believe or {}).get(n, r) for n, r in zip(NAMES, self.ratio)], float), np.zeros(24) if lined_up is None else np.ascontiguousarray(lined_up, float), soft)
        L.rp_rules(self.h, np.array([R['timeout'], R['jump'], R['own'], R['lost'], R['do'], R['onslip'], R['keepff'], slip_s, R['vote'], R['vmin'], R['steer'], R['vote2'], R['hold']], float), np.concatenate([[R['slow'][0 if n.endswith('knee') else 1] for n in NAMES], u['r'], u['v'], *R['zero'] * zero_error(u['seed'])]).astype(float))
        if trace: L.rp_trace(self.h, trace)

    def _real(self, r, u, fixed):
        for i, l in enumerate(r.model.links): l.m *= u['mass'][i]; l.I = np.asarray(l.I) * u['mass'][i]
        n = object.__new__(rb.Robot); path = r.model; keep = rb.urdf.read
        try: rb.urdf.read = lambda p: path; rb.Robot.__init__(n, 'x', not fixed, r.law | dict(floor=not fixed))
        finally: rb.urdf.read = keep
        return n
    def __del__(self):
        if getattr(self, 'h', None): self.L.rp_free(self.h); self.h = None
    def event(self, t, k, what=0, value=0.): self.L.rp_event(self.h, t + self.settle, KIND[k], NAMES.index(what) if isinstance(what, str) else what, value)      # add events in time order
    def push(self, t, js, angle=0., lasts=.1, high=.25): a = math.radians(angle); f = js / lasts; self.L.rp_push(self.h, t + self.settle, lasts, np.array([f * math.cos(a), f * math.sin(a), 0.]), high)
    def go(self, until, stop=False):
        k = self.L.rp_run(self.h, until + self.settle, int(stop))
        if k < 0: raise RuntimeError(self.L.rp_error().decode())
        return k
    def noticed(self): o = np.zeros(122); self.L.rp_seen(self.h, o); return dict(mean=dict(zip(NAMES, o[74:98].tolist())), mean_s=dict(zip(NAMES, o[98:].tolist())), top=float(o[50:74].max()), top_joint=NAMES[int(o[50:74].argmax())], lost_t=o[0] - self.settle if o[0] >= 0 else None, slip_t=o[1] - self.settle if o[1] >= 0 else None, drive={n: float(o[2 + 2 * i]) for i, n in enumerate(NAMES) if o[2 + 2 * i]}, card={n: float(o[3 + 2 * i]) for i, n in enumerate(NAMES) if o[3 + 2 * i]})
    def zero(self): self.L.rp_zero(self.h)
    def save(self): self.L.rp_save(self.h)
    def back(self): self.L.rp_back(self.h)
    def rows(self):
        n = self.L.rp_rows(self.h, None); o = np.zeros(n); self.L.rp_rows(self.h, o.ctypes.data); a = o.reshape(-1, 11 + 8 + 24 * 5); d = {k: a[:, i] for i, k in enumerate('t x y z tilt cx cy cz fz v_main a_battery'.split())}; d['t'] = d['t'] - self.settle; d['v'] = a[:, 11:15]; d['i'] = a[:, 15:19]; z = a[:, 19:].reshape(-1, 24, 5); return d | {k: z[:, :, i] for i, k in enumerate(('q', 'ref', 'a', 'nm', 'w'))}
    def joints(self): o = np.zeros(len(J_)); out = {}; [(self.L.rp_joint(self.h, i, o), out.update({n: dict(zip(J_, o.tolist()))})) for i, n in enumerate(NAMES)]; return out
    def state(self): o = np.zeros(len(S_)); self.L.rp_state(self.h, o); s = dict(zip(S_, o.tolist())); s['t'] -= self.settle; s['down'] -= self.settle if s['down'] >= 0 else 0; return s
    def supply(self): o = np.zeros(7 + 36); self.L.rp_bus(self.h, o); return dict(zip(B_, o[:7].tolist())) | {k: o[7:].reshape(4, 9)[:, i].tolist() for i, k in enumerate(K_)}
    def watcher(self):
        out = []
        for k in range(4):
            o = np.zeros(37); self.L.rp_watch(self.h, k, o); out.append(dict(kind=WKIND[int(o[0])], why=WHY[int(o[1])], joint=NAMES[6 * k + int(o[2])] if o[2] >= 0 else '-', t=o[3] - self.settle if o[3] >= 0 else None, reset=[NAMES[6 * k + j] for j in range(6) if int(o[5]) >> j & 1], cut=bool(o[6]), seen=o[7:].reshape(6, 5).tolist()))
        return out
