"""The leg's mechanics: numbers, our planar model, and the same leg inside openstack/robot. OUR SIMULATION. SPDX-License-Identifier: MIT

Hip pitch, knee, ankle pitch: the three joints of robot24 (openstack/robot/make.py) that carry weight when a leg folds. Hip roll, hip yaw and ankle roll turn about other axes, do not shorten the leg, and are locked here.
Masses: studies/robotpack puts the recommended motors, gears, drives and brakes into robot24: 43.5 kg. Two legs share what sits above the hip pitch joints, so one leg carries half of it."""
import copy, ctypes as C, functools, hashlib, math, os, subprocess as sp
from pathlib import Path
import numpy as np
from ...openstack import robot as rb
from ...openstack.robot import make as rm, urdf
from ..robotpack import pack
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/wholeleg'; JOINTS = ('hip', 'knee', 'ankle'); L = 4; U = 6; G = 9.81
P = np.ctypeslib.ndpointer(np.float64, flags='C')
_ = C.c_double; F4 = _ * 4; F2 = _ * 2


class S(C.Structure):              # leg.c, struct leg
    _fields_ = [('m', F4), ('cx', F4), ('cz', F4), ('I', F4), ('px', F4), ('pz', F4), ('fx', F2), *((n, _) for n in ('fz', 'r', 'k', 'b', 'mu', 'kt', 'ct')), ('lo', F4), ('hi', F4), ('sk', _), ('sc', _), ('q', _ * U), ('v', _ * U), ('s', F2), ('held', C.c_int), ('work', F4), ('load', F2), ('fric', F2)]


@functools.cache
def lib():
    src = (HERE / 'leg.c').read_bytes(); so = WORK / f'leg-{hashlib.sha256(src).hexdigest()[:12]}.so'
    if not so.exists(): WORK.mkdir(parents=True, exist_ok=True); t = so.with_suffix(f'.{os.getpid()}'); sp.run(['gcc', '-std=c99', '-O2', '-Wall', '-Wextra', '-Werror', '-ffp-contract=off', '-shared', '-fPIC', str(HERE / 'leg.c'), '-o', str(t), '-lm'], check=True); os.replace(t, so)
    l = C.CDLL(str(so)); p = C.POINTER(S); l.leg_step.argtypes = [p, _, C.c_int, P, P]; l.leg_step.restype = C.c_int
    for n, a in (('sums', [p, P]), ('mass', [p, P, P, P, P]), ('accel', [p, P, P])): f = getattr(l, 'leg_' + n); f.argtypes, f.restype = a, None
    if l.leg_size() != C.sizeof(S): raise RuntimeError('leg.c and body.py disagree about the struct')
    return l


@functools.cache
def shape(share=.5):
    """The nominal leg, read out of robotpack's robot file: dict of link -> mass, centre (x, z) and inertia about y through it, in the link's own axes. share: how much of all that sits above the hip pitch joints this leg carries."""
    m = urdf.read(pack.urdf()); at = {}
    for i, l in enumerate(m.links): at[i] = l.p + (at[l.up] if l.up >= 0 else 0)      # every joint at zero: no link is turned
    legs = {n: m.place[f'left_{n}'][0] for n in ('thigh', 'shin', 'ankle', 'foot')}; other = {m.place[f'right_{n}'][0] for n in legs}; hip = at[legs['thigh']]
    up = [(l.m, at[i] + l.c - hip, l.I) for i, l in enumerate(m.links) if i not in legs.values() and i not in other]; b = functools.reduce(urdf.join, up); f = functools.reduce(urdf.join, [(m.links[legs[n]].m, m.links[legs[n]].c + at[legs[n]] - at[legs['ankle']], m.links[legs[n]].I) for n in ('ankle', 'foot')])
    one = lambda t, k=1.: dict(m=k * t[0], c=(float(t[1][0]), float(t[1][2])), I=k * float(t[2][1][1])); two = lambda n: one((m.links[legs[n]].m, m.links[legs[n]].c, m.links[legs[n]].I)); d = lambda a, b: (float((at[legs[b]] - at[legs[a]])[0]), float((at[legs[b]] - at[legs[a]])[2]))
    return dict(body=one(b, share), thigh=two('thigh'), shin=two('shin'), foot=one(f), knee_at=d('thigh', 'shin'), ankle_at=d('shin', 'ankle'), heel_toe=(-.06, .12), ball_z=-.04, ball_r=.02, robot_kg=sum(l.m for l in m.links))


def vary(s, g):
    """A leg that differs from what the robot computer believes: masses 3 % one sigma as joint/outside/data.py, the body's centre up to 15 mm to either side. ESTIMATES."""
    s = copy.deepcopy(s)
    for n in ('body', 'thigh', 'shin', 'foot'): k = 1 + .03 * float(g.standard_normal()); s[n]['m'] *= k; s[n]['I'] *= k
    s['body']['c'] = (s['body']['c'][0] + float(g.uniform(-.015, .015)), s['body']['c'][1]); return s


class Fell(Exception): pass


class Leg:
    """Takes the place of joint/load.py Link: q, qd, qdd of the three joints and step(h, torques). `held`: something else carries the body (the other leg), which then cannot move."""
    SUB = 4                                                            # steps of leg.c in one exchange step; test_the_step_is_small_enough
    def __init__(self, s, q0, held=False, lift=0., n_law=None):
        g = self.g = S(); self.L = lib(); self.shape = s; law = {**rb.LAW, **(n_law or {})}
        for i, n in enumerate(('body', 'thigh', 'shin', 'foot')): g.m[i], g.I[i], (g.cx[i], g.cz[i]) = s[n]['m'], s[n]['I'], s[n]['c']
        for i, n in ((2, 'knee_at'), (3, 'ankle_at')): g.px[i], g.pz[i] = s[n]
        g.fx[0], g.fx[1] = s['heel_toe']; g.fz, g.r = s['ball_z'], s['ball_r']; g.k, g.b, g.mu, g.kt, g.ct, g.sk, g.sc = 2 * law['k'], law['b'], law['mu'], 2 * law['kt'], 2 * law['ct'], law['stop_k'], law['stop_c']      # two balls side by side at heel and toe
        for i, (lo, hi) in enumerate(((-9, 9), (-2., 2.), (-.05, 2.4), (-1.2, 1.2))): g.lo[i], g.hi[i] = lo, hi
        self.push = [0.] * 3; self.lost = self.pushed = 0.; self.turn = np.zeros(3); self.qdd = [0.] * 3; self.o = np.zeros(13); self.place(q0, held, lift); self.set()

    def set(self): g = self.g; self.q, self.qd = list(g.q[3:]), list(g.v[3:]); self.work = self.g.work[0] - self.pushed; self.lost = -(g.work[1] + g.work[2])
    def sums(self): self.L.leg_sums(self.g, self.o); return dict(zip('kinetic potential px pz turning mass cx cz hip_x hip_z sole_x sole_z sole_tilt'.split(), self.o.tolist()))

    def place(self, q0, held=False, lift=0.):
        """held: body upright, sole `lift` above the floor; a lift over 0.5 is the height of the hip itself. Otherwise the body rests on the floor's springs with its joints locked at q0, found by Newton's method on height and tilt. Remembers the torque each joint must then give."""
        g = self.g; g.held = int(held); g.q[:] = [0, 0, 0, *q0]; g.v[:] = [0] * U; g.s[:] = [0, 0]; z = self.sums()['sole_z']; g.q[1] = lift if lift > .5 else lift - z
        if not held:
            def out(y): g.q[1], g.q[2] = y; f = self.force(); return f[1:3]
            y = np.array([g.q[1] - self.sums()['mass'] * G / (2 * g.k), -sum(q0)])
            for _ in range(40):
                f = out(y); J = np.array([(out(y + d) - out(y - d)) / 2e-7 for d in (np.array([1e-7, 0]), np.array([0, 1e-7]))]).T; e = np.linalg.solve(J, -f); y = y + np.clip(e, -.01, .01)
                if abs(e).max() < 1e-13: break
            if abs(out(y)).max() > 1e-6: raise ValueError('this pose cannot stand: its centre of mass is not over the foot')
        self.rest = -self.force()[3:]; self.e0 = self.stored()

    def force(self):
        """What pushes on each unknown at rest, before the joints give any torque."""
        g = self.g; M, f = np.zeros((U, U)), np.zeros(U); self.L.leg_mass(g, np.array(g.q[:]), np.zeros(U), M, f)
        if g.held: return f
        a = np.zeros(U); self.L.leg_accel(g, np.zeros(3), a); return M @ a

    def gravity(self, i): return -float(self.rest[i])                    # core.Rig places each drive so that its gear already carries this
    def stored(self): s = self.sums(); return s['kinetic'] + s['potential']
    def free(self): self.g.held = 0

    def step(self, h, tau):
        t = np.array(tau, float) + self.push; v0 = self.qd
        if self.L.leg_step(self.g, h, self.SUB, t, self.turn): raise Fell('the leg flew apart')
        self.pushed += float(np.dot(self.push, self.turn)); self.set(); self.qdd = [(b - a) / h for a, b in zip(v0, self.qd)]

    def truth(self): g = self.g; s = self.sums(); return {'body.x': g.q[0], 'body.z': g.q[1], 'body.tilt': g.q[2], 'toe.x': s['sole_x'], 'toe.z': s['sole_z'], 'foot.tilt': s['sole_tilt'], 'floor': g.load[0] + g.load[1], 'heel': g.load[0], 'toe': g.load[1], 'com.x': s['cx'], 'com.z': s['cz']}


def needed(s, q, qdd, standing, weight=1.):
    """The robot computer's own sum: joint torques for a pose and acceleration, foot flat and still on the floor (standing) or body held. weight: share of gravity, 0 while the whole leg falls freely."""
    leg = _model(id(s), s); M, f, x = np.zeros((U, U)), np.zeros(U), np.array([0, 0, -sum(q) if standing else 0., *q], float); leg.L.leg_mass(leg.g, x, np.zeros(U), M, f); T = np.zeros((U, 3)); T[3:] = np.eye(3)
    if standing:                                                         # foot still: the body has to move with the joints. x' = sum v_j (z - z_j), z' = -sum v_j (x - x_j), all three speeds of the foot zero
        g = leg.g; g.q[:] = list(x); p = _joints(g); foot = p[3]; A = np.array([[1, 0, foot[1] - p[0][1]], [0, 1, -(foot[0] - p[0][0])], [0, 0, 1]]); B = np.array([[foot[1] - p[k][1] for k in (1, 2, 3)], [-(foot[0] - p[k][0]) for k in (1, 2, 3)], [1, 1, 1]]); T[:3] = -np.linalg.solve(A, B)
    return T.T @ (M @ T @ np.asarray(qdd, float) - weight * f)


def pose(s, tilt, q): leg = _model(id(s), s); leg.g.q[:] = [0, 0, tilt, *q]; leg.g.v[:] = [0] * U; return leg.sums()
_kept = {}
def _model(k, s):
    if k not in _kept: _kept[k] = Leg(s, (0., 0., 0.), held=True); _kept[k].same = s
    return _kept[k]
def _joints(g):
    p, a = [np.array(g.q[:2])], g.q[2]
    for i in range(1, L): c, s = math.cos(a), math.sin(a); p.append(p[-1] + [c * g.px[i] + s * g.pz[i], -s * g.px[i] + c * g.pz[i]]); a += g.q[2 + i]
    return p


def text(s):
    """The same leg as a robot file (URDF), for openstack/robot."""
    d = rm.Doc('one_leg'); one = lambda n: (s[n]['m'], np.array([s[n]['c'][0], 0, s[n]['c'][1]]), s[n]['I'] * np.eye(3)); d.link('body', one('body')); d.link('thigh', one('thigh')); d.joint('hip', 'body', 'thigh', (0, 0, 0), rm.Y); d.link('shin', one('shin')); d.joint('knee', 'thigh', 'shin', (s['knee_at'][0], 0, s['knee_at'][1]), rm.Y, -.05, 2.4)
    d.link('foot', one('foot'), spheres=[((x, y, s['ball_z']), s['ball_r']) for x in s['heel_toe'] for y in (-.035, .035)]); d.joint('ankle', 'shin', 'foot', (s['ankle_at'][0], 0, s['ankle_at'][1]), rm.Y, -1.2, 1.2); return d.text()


class RobotLeg(Leg):
    """The same leg stepped by openstack/robot instead: 3D, recursive, any robot file. This is the door to a whole robot. The body cannot be held here, so it plays only the jobs that stand."""
    def place(self, q0, held=False, lift=0.):
        if held: raise ValueError('openstack/robot has no body that is held and then let go')
        super().place(q0, held, lift); t = text(self.shape); p = WORK / f'leg-{hashlib.sha256(t.encode()).hexdigest()[:10]}.urdf'
        if not p.exists(): q = p.with_suffix(f'.{os.getpid()}'); q.write_text(t); os.replace(q, p)
        g = self.g; self.r = rb.open(p, floating=True, contact={'floor': True}); self.r.reset(q0, base=[g.q[0], 0, g.q[1], 0, math.sin(g.q[2] / 2), 0, math.cos(g.q[2] / 2)])
    def step(self, h, tau):
        t = np.array(tau, float) + self.push; v0, a = self.qd, self.r.q.copy(); self.r.step(h, t); g, b = self.g, self.r.base(); g.q[:] = [b[0], b[2], 2 * math.atan2(b[4], b[6]), *self.r.q]; g.v[:] = [b[7], b[9], b[11], *self.r.qd]
        w = self.r.books(); g.work[:] = [w['joints'], w['contact'], w['bearings'], 0]; self.pushed += float(np.dot(self.push, self.r.q - a)); self.set(); self.qdd = [(y - x) / h for x, y in zip(v0, self.qd)]
