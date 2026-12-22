"""Every check of the robot engine, against answers it did not produce. SPDX-License-Identifier: MIT. OUR SIMULATION.

    independent/commercial/bin/light python3 -B -m independent.commercial.openstack.robot.gates    # rewrites results.json
"""
import json, math, subprocess as sp, sys, time
from pathlib import Path
import numpy as np
from . import HERE, TOP, WORK, Robot, bullet, lib, make, open as open_robot, urdf
G, H = 9.81, 50e-6
FREE = ('quad12', 'robot24', 'robot48')
FLOOR = {'floor': True}


def temp(doc):
    """Write a one-off robot under build/ and return its path."""
    WORK.mkdir(parents=True, exist_ok=True); p = WORK / f'{doc.name}.urdf'; t = p.with_suffix('.tmp'); t.write_text(doc.text()); t.rename(p); return p

def rods(name, spec, lo=-1000., hi=1000.):
    """Chain of links along x, each lifted by a positive angle. spec: (length, mass, centre, inertia about it)."""
    d = make.Doc(name); d.link('stand', make.slab(5, (.2, .2, .1))); up, at = 'stand', (0, 0, 0)
    for k, (l, m, c, i) in enumerate(spec): d.link(f'l{k}', (m, np.array([c, 0, 0]), np.diag([.2 * i, i, i]))); d.joint(f'j{k}', up, f'l{k}', at, make.UP, lo, hi); up, at = f'l{k}', (l, 0, 0)
    return temp(d)

def block(name, size, m, r=.01, balls=None):
    """A free box with contact spheres at its lower corners (or given ones)."""
    x, y, z = np.array(size) / 2; d = make.Doc(name); d.link('box', make.slab(m, size), spheres=balls or [((a * (x - r), b * (y - r), -z + r), r) for a in (-1, 1) for b in (-1, 1)]); return temp(d)

def state(r, g, spin=3., near=None):
    """Random pose and speeds inside the joint limits."""
    q = np.array([g.uniform(max(-.6, l['lo']), min(.6, l['hi'])) for l in (r.model.limits[n] for n in r.names)]) if near is None else near; u = g.normal(size=4); u /= np.linalg.norm(u)
    return (q, g.uniform(-spin, spin, r.n)) + ((np.r_[g.normal(size=3), u], g.normal(size=6)) if r.floating else ())

def torque(r, g): return g.normal(size=r.n) * np.array([.01 if '_f' in n else 5. for n in r.names])
def rel(a, b): return float(np.linalg.norm(a - b) / np.linalg.norm(b))


# ---- other formulations ------------------------------------------------------------------------------------------
def two_link(q, qd, tau, a, b):
    """Textbook two-link arm, angle 0 level, up positive. a, b: (length, mass, centre, inertia)."""
    l, m1, c1, i1 = a; _, m2, c2, i2 = b; C, S = math.cos(q[1]), math.sin(q[1]); M = np.array([[i1 + i2 + m1 * c1**2 + m2 * (l * l + c2**2 + 2 * l * c2 * C), i2 + m2 * (c2**2 + l * c2 * C)], [0, i2 + m2 * c2**2]]); M[1, 0] = M[0, 1]; k = m2 * l * c2 * S
    g2 = m2 * c2 * G * math.cos(q[0] + q[1]); return np.linalg.solve(M, np.array(tau) - [-k * (2 * qd[0] * qd[1] + qd[1]**2) + (m1 * c1 + m2 * l) * G * math.cos(q[0]) + g2, k * qd[0]**2 + g2])

def loose(r, tau):
    """Newton's laws for every link on its own, with unknown joint forces, in one large linear system.
    No recursion, no joint-space mass matrix: it shares only the URDF reader and the pose of each link with the engine."""
    L = r.model.links; n = len(L); P = []; o = np.zeros(18)
    for k in range(n): r.L.rb_place(r.h, k, o); R = o[3:12].reshape(3, 3).copy(); w = o[12:15].copy(); P.append((o[:3].copy(), R, w, o[15:18].copy(), R @ L[k].c))
    N = 6 * n + 6 * (n - 1) + (n - 1) + (0 if r.floating else 6); A, b = np.zeros((N, N)), np.zeros(N); X = lambda v: np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); I3 = np.eye(3)
    ac, al, fo, mo, dd = (lambda k: slice(6 * k, 6 * k + 3)), (lambda k: slice(6 * k + 3, 6 * k + 6)), (lambda k: slice(6 * n + 6 * k - 6, 6 * n + 6 * k - 3)), (lambda k: slice(6 * n + 6 * k - 3, 6 * n + 6 * k)), (lambda k: 6 * n + 6 * (n - 1) + k - 1)
    for k, l in enumerate(L):                                               # m a = forces; I alpha + w x I w = moments about the centre of mass
        x, R, w, v, c = P[k]; I = R @ l.I @ R.T; A[ac(k), ac(k)] = l.m * I3; b[ac(k)] = [0, 0, -l.m * G]; A[al(k), al(k)] = I; b[al(k)] = -np.cross(w, I @ w)
        if k: A[ac(k), fo(k)] -= I3; A[al(k), fo(k)] -= X(-c); A[al(k), mo(k)] -= I3; u = l.up; A[ac(u), fo(k)] += I3; A[al(u), fo(k)] += X(x - P[u][0] - P[u][4]); A[al(u), mo(k)] += I3
    e = 6 * n
    for k in range(1, n):                                                   # the joint: same point, turning only about the axis (or sliding only along it)
        l = L[k]; u = l.up; x, R, w, v, c = P[k]; xp, Rp, wp, vp, cp = P[u]; a = Rp @ l.R @ l.axis; qi, qv = r.q[r.names.index(l.joint)], r.qd[r.names.index(l.joint)]; d = x - xp - cp; s = slice(e, e + 3)
        A[s, ac(k)] = I3; A[s, al(k)] = -X(-c); b[s] = -np.cross(w, np.cross(w, -c)) + np.cross(wp, np.cross(wp, d)); A[s, ac(u)] = -I3; A[s, al(u)] = X(d)
        if l.slide: A[s, dd(k)] = -a; b[s] += 2 * np.cross(wp, qv * a)
        s = slice(e + 3, e + 6); A[s, al(k)] = I3; A[s, al(u)] = -I3
        if not l.slide: A[s, dd(k)] = -a; b[s] = np.cross(wp, qv * a)
        A[e + 6, fo(k) if l.slide else mo(k)] = a; b[e + 6] = tau[r.names.index(l.joint)] - l.damp * qv; e += 7
    if not r.floating: A[e:e + 6, :6] = np.eye(6); A[:6, e:e + 6] = -np.eye(6)   # held still by an unknown push
    z = np.linalg.solve(A, b); return np.array([z[dd(next(k for k, l in enumerate(L) if l.joint == n_))] for n_ in r.names]), z[ac(0)] - np.cross(z[al(0)], P[0][4]) - np.cross(P[0][2], np.cross(P[0][2], P[0][4])), z[al(0)]

def capstone():
    """Accelerations from studies/capstone/arm.hpp, compiled as it stands."""
    s = WORK / 'capstone.cpp'; so = WORK / 'capstone.so'; WORK.mkdir(parents=True, exist_ok=True)
    s.write_text(f'#include "{TOP}/studies/capstone/arm.hpp"\nextern "C" void acc(int n, const double *p, const double *q, const double *v, const double *t, double *a) {{ Links L; L.n = n; for (int i = 0; i < n; ++i) {{ L.l[i] = p[i]; L.m[i] = p[n + i]; L.c[i] = p[2 * n + i]; L.I[i] = p[3 * n + i]; }} L.accel(q, v, t, 0, 0, a); }}\n')
    t = so.with_suffix(f'.{time.time_ns()}'); sp.run(['g++', '-std=c++17', '-O2', '-shared', '-fPIC', str(s), '-o', str(t)], check=True); t.rename(so); import ctypes as C
    f = C.CDLL(str(so)).acc; d = np.ctypeslib.ndpointer(np.float64); f.argtypes = [C.c_int, d, d, d, d, d]; f.restype = None; p = np.array([.35, .30, .10, 2.1, 1.2, .3, .225, .20, .05, .025, .012, .0008])
    def acc(q, v, t): a = np.zeros(3); f(3, p, np.array(q, float), np.array(v, float), np.array(t, float), a); return a
    return acc


# ---- G5: accelerations -------------------------------------------------------------------------------------------
def g5(units=20):
    g = np.random.default_rng(5); out = {}; A, B = (.35, 2.1, .225, .025), (.30, 1.2, .20, .012); r = Robot(rods('two', [A, B])); w = 0.
    for _ in range(units): q, v, t = g.uniform(-3, 3, 2), g.uniform(-8, 8, 2), g.normal(size=2) * 5; r.reset(q, v); w = max(w, rel(r.accel(t)[0], two_link(q, v, t, A, B)))
    out['two_link_closed_form'] = w; f, r, w = capstone(), Robot(make.path('arm3')), 0.
    for _ in range(units): q, v, t = g.uniform(-2.5, 2.5, 3), g.uniform(-8, 8, 3), g.normal(size=3) * 5; r.reset(q, v); w = max(w, rel(r.accel(t)[0], f(q, v, t)))
    out['arm3_capstone'] = w
    for n in make.ROBOTS:
        r = Robot(make.path(n), n in FREE); w = back = 0.
        for _ in range(units if r.n < 40 else 6):
            r.reset(*state(r, g)); t = torque(r, g); a, b = r.accel(t); x, bl, ba = loose(r, t); w = max(w, rel(np.r_[a, b], np.r_[x, bl, ba])); back = max(back, rel(np.r_[r.inverse(r.q, r.qd, a, b), r.wrench * r.floating], np.r_[t, np.zeros(6)]))
        out[n + '_loose_bodies'] = w; out[n + '_inverse_undoes_forward'] = back
    if bullet.available():
        for n in make.ROBOTS:
            r, b, w = Robot(make.path(n), n in FREE), open_robot(make.path(n), n in FREE, engine='bullet'), 0.
            for _ in range(units): s = state(r, g); t = torque(r, g); r.reset(*s); b.reset(*s); w = max(w, rel(np.concatenate(b.accel(t)), np.concatenate(r.accel(t))))
            out[n + '_bullet'] = w
    return out


# ---- motion against exact answers --------------------------------------------------------------------------------
def pendulum(order=2, h=H):
    """Period of a rod let go 90 degrees from the bottom. Exact: small-swing period / AGM(1, cos 45 degrees)."""
    l, m, c, i = .4, 1., .2, 1 * .16 / 12; r = Robot(rods('one', [(l, m, c, i)]), order=order); r.reset([0.]); t = 0.; z = np.zeros(1); down = []; E = r.energy()
    while len(down) < 2:
        a, v = r.q[0] + math.pi / 2, r.qd[0]; r.step(h, z); t += h; b = r.q[0] + math.pi / 2
        if a * b < 0: down.append(t - h * b / (b - a))
    x, y = 1., math.cos(math.pi / 4)
    for _ in range(8): x, y = (x + y) / 2, math.sqrt(x * y)
    T = 2 * math.pi * math.sqrt((i + m * c * c) / (m * G * c)) / x; return dict(period_s=2 * (down[1] - down[0]), exact_s=T, error=2 * (down[1] - down[0]) / T - 1, energy_drift_j=r.energy() - E)

def double_pendulum(order=2, h=H, T=2.):
    """Two links let go from level, against the textbook equations solved by a separate fourth-order method at the same step."""
    A, B = (.35, 2.1, .225, .025), (.30, 1.2, .20, .012); r = Robot(rods('two', [A, B]), order=order); r.reset([0, .5]); y = np.array([0, .5, 0, 0.]); f = lambda y: np.r_[y[2:], two_link(y[:2], y[2:], (0, 0), A, B)]; w = 0.; z = np.zeros(2); E = r.energy(); s = 4 if h <= 1e-4 else 1; k = h * s
    for i in range(round(T / k)):
        for _ in range(s): r.step(h, z)
        a = f(y); b = f(y + k / 2 * a); c = f(y + k / 2 * b); d = f(y + k * c); y = y + k / 6 * (a + 2 * b + 2 * c + d); w = max(w, float(np.abs(r.q - y[:2]).max()))
    return dict(angle_error_rad=w, energy_drift_j=r.energy() - E)

def bounce(b=1.5, v0=1.):
    """A ball meets the floor with gravity balanced out. Force k d (1 + b speed) gives b v0 - ln(1 + b v0) = -b v1 - ln(1 - b v1), whatever k and mass are."""
    r = Robot(block('ball', (.1, .1, .1), 1., balls=[((0, 0, 0), .05)]), True, FLOOR | dict(b=b)); r.reset([], base=[0, 0, .0501, 0, 0, 0, 1], base_vel=[0, 0, -v0, 0, 0, 0]); r.push('box', (0, 0, G)); z = np.zeros(0); peak = 0.
    for _ in range(2000): r.step(H, z); c = r.contacts(); peak = max(peak, c[0][6] if len(c) else 0)
    lhs = b * v0 - math.log(1 + b * v0); lo, hi = 0., v0
    for _ in range(80): m = (lo + hi) / 2; lo, hi = (m, hi) if -b * m - math.log(1 - b * m) < lhs else (lo, m)
    return dict(speed_out=float(r.base()[9]), exact=lo, error=float(r.base()[9]) / lo - 1, peak_n=float(peak), stiffness_only_peak_n=v0 * math.sqrt(2e4))

def slope(tilt_deg, mu=.5, T=.5):
    """A block on a slope, made by tilting gravity with a push. Holds below atan(mu); above it slides at g (sin - mu cos)."""
    a = math.radians(tilt_deg); m = 2.; r = Robot(block('block', (.2, .2, .05), m), True, FLOOR | dict(mu=mu)); r.reset([], base=[0, 0, .025, 0, 0, 0, 1]); r.push('box', (0, 0, m * G * (1 - math.cos(a)))); z = np.zeros(0)
    for _ in range(round(.2 / H)): r.step(H, z)
    r.push('box', (m * G * math.sin(a), 0, m * G * (1 - math.cos(a))), (0, 0, -.025)); v, x = r.base()[7], r.base()[0]; half = round(T / 2 / H)
    for _ in range(half): r.step(H, z)
    vm, xm = r.base()[7], r.base()[0]
    for _ in range(half): r.step(H, z)
    return dict(acc=float((r.base()[7] - vm) / (half * H)), exact=max(0., G * (math.sin(a) - mu * math.cos(a))), creep_m_s=float((r.base()[0] - xm) / (half * H)), moved_m=float(r.base()[0] - x))

def step_limit(times):
    """One sphere resting on the floor, kicked. Does the contact blow up at `times` x the step rb.safe_step() names?"""
    r = Robot(block('ball', (.1, .1, .1), 1., balls=[((0, 0, 0), .05)]), True, FLOOR | dict(b=0., ct=0., mu=0.)); h = times * r.safe_step(); d = G / r.law['k']; r.reset([], base=[0, 0, .05 - d, 0, 0, 0, 1], base_vel=[0, 0, 1e-4, 0, 0, 0]); top = 0.
    for _ in range(400): r.step(h, np.zeros(0)); top = max(top, abs(r.base()[2] - .05 + d))
    return top * math.sqrt(r.law['k'] / 1.) / 1e-4                            # swing relative to the undisturbed one: about 1 when stable


# ---- energy and momentum -----------------------------------------------------------------------------------------
def floating_books(name='robot24', order=2, h=H, T=.5):
    """Thrashing in free fall with inside torques only: momentum may change only by gravity, turning momentum about the centre of mass not at all."""
    g = np.random.default_rng(6); r = Robot(make.path(name), True, order=order); r.reset(make.stance(r.names), base=[0, 0, 2, 0, 0, 0, 1], base_vel=[.3, -.2, .5, .4, -.6, .3]); a = r.sums(); E = r.energy(); amp, w, ph = torque(r, g) * .6, g.uniform(5, 25, r.n), g.uniform(0, 6, r.n); used = 0.; spin = lambda s: s['turning'] - np.cross(s['com'], s['momentum']); most = 0.
    N = round(T / h)
    for k in range(N):
        u = amp * np.sin(w * (k + .5) * h + ph); v = r.qd.copy(); r.step(h, u); used += float(np.abs(u * (v + r.qd) / 2 * h).sum())
        if k % 50 == 0: most = max(most, float(np.abs(r.qd).max()))
    b = r.sums(); s = r.books(); drift = r.energy() - E - sum(s.values()); return dict(momentum_error=float(np.abs(b['momentum'] - a['momentum'] - [0, 0, -a['mass'] * G * N * h]).max()), turning_error=float(np.abs(spin(b) - spin(a)).max()), turning=float(np.linalg.norm(spin(a))), energy_error_j=drift, exchanged_j=used, relative=abs(drift) / used, top_joint_speed=most)

def land(name='robot24', order=2, h=H, drop=.3, T=.6):
    """Limp robot dropped flat-footed. Energy change must equal the work of contact and bearings; speed at touch-down is sqrt(2 g drop)."""
    r = Robot(make.path(name), True, FLOOR, order=order); q = make.stance(r.names); r.reset(q, base=[0, 0, 0, 0, 0, 0, 1]); low = min(r.where(l.name)[1][2] + (r.where(l.name)[0] @ x)[2] - rad for l in r.model.links for x, rad in l.balls); r.reset(q, base=[0, 0, drop - low, 0, 0, 0, 1]); E = r.energy(); z = np.zeros(r.n); v = None; worst = moved = 0.; peak = 0.
    for k in range(round(T / h)):
        before = r.sums()['momentum'][2] if v is None else 0; r.step(h, z)
        if v is None and len(r.contacts()): v = -before / r.sums()['mass']
        if k % 20 == 0: b = r.books(); worst = max(worst, abs(r.energy() - E - sum(b.values()))); peak = max(peak, float(r.contacts()[:, 6].sum()))
    b = r.books(); return dict(speed=v, exact=math.sqrt(2 * G * drop), energy_error_j=worst, exchanged_j=abs(b['contact']) + abs(b['bearings']), relative=worst / (abs(b['contact']) + abs(b['bearings'])), peak_contact_n=peak)

def gear_ring(order, h=H, J=.0008 + .3 * .05**2, k=1614.):
    """The real seam: a motor-side spring pushes the link, link angle run on at its last speed inside each step (SPEC 4.2).
    Exact answer for a clamped rotor: rings for ever. Hand figure: order 1 adds a damping ratio of w h / 4, order 2 adds none."""
    r = Robot(rods('wrist', [(.1, .3, .05, .0008)]), order=order); r.reset([-math.pi / 2]); rest = -math.pi / 2; w = math.sqrt(k / J); r.reset([rest], [.01 * w]); n = round(40 * 2 * math.pi / w / h); late = first = 0.; per = round(2 * math.pi / w / h)
    for i in range(n):
        r.step(h, np.array([-k * (r.q[0] + r.qd[0] * h / 2 - rest)])); a = abs(r.q[0] - rest)
        if i < per: first = max(first, a)
        if i >= n - per: late = max(late, a)
    return dict(hand_hz=w / 2 / math.pi, damping_ratio=math.log(first / late) / (2 * math.pi * 39), hand=w * h / 4 if order == 1 else 0.)


# ---- whole robots ------------------------------------------------------------------------------------------------
def gains(names):
    """Stiffness and damping per joint for standing with perfect torque. Chosen by hand for these robots; not drive settings."""
    f = lambda n: (.4, .002) if '_f' in n else (15, .15) if 'wrist' in n else (40, 1.) if any(k in n for k in ('sh_', 'elbow', 'neck')) else (60, 1.5) if 'front' in n or 'rear' in n else (400, 10.) if 'ankle' in n else (600, 15.); return np.array([f(n) for n in names]).T

def stand(name='robot24', engine='own', h=H, T=1.5, shove=20., contact=None):
    """Hold a crouch with perfect torque, take a 0.1 s sideways shove at 0.7 s, stay up. Floor force must average the weight."""
    r = open_robot(make.path(name), True, FLOOR | (contact or {}), engine); q0 = make.stance(r.names); top = r.links[0]; r.reset(q0, base=[0, 0, 0, 0, 0, 0, 1]); own = Robot(make.path(name), True); own.reset(q0, base=[0, 0, 0, 0, 0, 0, 1])
    low = min(own.where(l.name)[1][2] + (own.where(l.name)[0] @ x)[2] - rad for l in own.model.links for x, rad in l.balls); r.reset(q0, base=[0, 0, .001 - low, 0, 0, 0, 1]); kp, kd = gains(r.names); load = []; wall = 0.; high = tilt = 0.; trace = []; N = round(T / h); every = round(1e-3 / h)
    for k in range(N):
        t = k * h
        if k == round(.7 / h): r.push(top, (0, shove, 0))
        if k == round(.8 / h): r.push(top, (0, 0, 0))
        t0 = time.perf_counter(); r.step(h, kp * (q0 - r.q) - kd * r.qd); wall += time.perf_counter() - t0
        if k % every == 0:
            b = r.base(); up = 1 - 2 * (b[3]**2 + b[4]**2); tilt = max(tilt, math.degrees(math.acos(min(1, up)))); trace.append(b[:3].tolist())
            if .5 <= t < .7: load.append(r.contacts()[:, 6].sum())
    tr = np.array(trace); return dict(weight_n=float(own.sums()['mass'] * G), floor_n=float(np.mean(load)), tilt_deg=tilt, height_change_m=float(tr[-1, 2] - tr[0, 2]), sway_m=float(np.abs(tr[:, 1]).max()), final_xyz=tr[-1].tolist(), wall_s_per_s=wall / T)

def limb(h=H, T=1.):
    """arm3 swung by perfect torque: planned torque from inverse() plus a small spring. Returns tracking and the energy book."""
    r, m = Robot(make.path('arm3')), Robot(make.path('arm3')); q0 = np.array([.6, -1.2, .6]); A = np.array([.4, .5, .6]); w = 2 * math.pi; r.reset(q0, A * w); E = r.energy(); worst = used = 0.
    for k in range(round(T / h)):
        t = (k + .5) * h; q, v, a = q0 + A * math.sin(w * t), A * w * math.cos(w * t), -A * w * w * math.sin(w * t); u = m.inverse(q, v, a); s = r.qd.copy(); r.step(h, u); used += float(np.abs(u * (s + r.qd) / 2 * h).sum()); worst = max(worst, float(np.abs(r.q - (q0 + A * math.sin(w * (k + 1) * h))).max()))
    return dict(open_loop_error_rad=worst, energy_error_j=r.energy() - E - sum(r.books().values()), exchanged_j=used)

def foot_sink(k, engine='own'):
    """How far quad12's feet sink when standing. Hand answer for a spring floor: weight / 4 feet / k, on average."""
    r = open_robot(make.path('quad12'), True, FLOOR | dict(k=k), engine); q0 = make.stance(r.names); r.reset(q0, base=[0, 0, .35, 0, 0, 0, 1]); kp, kd = gains(r.names)
    for _ in range(16000): r.step(H, kp * (q0 - r.q) - kd * r.qd)
    feet = [n for n in r.names if n.endswith('knee')]; s = [.02 - (lambda p: p[1] + p[0] @ [0, 0, -.2])(r.where(n.replace('knee', 'shin')))[2] for n in feet]; return dict(mean_sink_m=float(np.mean(s)), hand_m=r.sums()['mass'] * G / 4 / k)

def speed(name, engine='own', T=.25):
    r = open_robot(make.path(name), name in FREE, FLOOR if name in FREE else None, engine); r.reset(make.stance(r.names), base=[0, 0, .9 if name != 'quad12' else .35, 0, 0, 0, 1] if name in FREE else None); z = np.zeros(r.n); t = time.process_time()
    for _ in range(round(T / H)): r.step(H, z)
    return (time.process_time() - t) / T


def main():
    out = dict(label='our simulation', made_by='bin/light python3 -B -m independent.commercial.openstack.robot.gates', step_s=H); run = lambda k, f, *a, **b: (out.__setitem__(k, f(*a, **b)), print(k, json.dumps(out[k]), flush=True))
    run('G5_relative_acceleration_error', g5)
    for o in (1, 2): run(f'pendulum_order{o}', pendulum, o); run(f'double_pendulum_order{o}', double_pendulum, o); run(f'G6_fall_order{o}', floating_books, 'robot24', o); run(f'G6_land_order{o}', land, 'robot24', o); run(f'gear_ring_order{o}', gear_ring, o)
    run('G6_land_quad12', land, 'quad12'); run('G6_land_robot48', land, 'robot48'); run('G6_land_half_step', land, 'robot24', 2, H / 2); run('G6_fall_half_step', floating_books, 'robot24', 2, H / 2)
    run('bounce', bounce); run('slope_20deg_holds', slope, 20, T=2.); run('slope_35deg_slides', slope, 35); run('step_limit_0.9', step_limit, .9); run('step_limit_1.1', step_limit, 1.1)
    run('limb_arm3', limb); run('stand_robot24', stand); run('stand_robot24_half_step', stand, 'robot24', 'own', H / 2)
    run('stand_robot24_stiff_floor', stand, contact=dict(k=3e5, kt=3e5, ct=100.)); run('foot_sink_soft', foot_sink, 2e3); run('foot_sink', foot_sink, 2e4)
    if bullet.available(): run('stand_robot24_bullet', stand, 'robot24', 'bullet'); run('foot_sink_soft_bullet', foot_sink, 2e3, 'bullet'); run('foot_sink_bullet', foot_sink, 2e4, 'bullet')
    run('cpu_s_per_simulated_s', lambda: {f'{n}_{e}': speed(n, e) for n in make.ROBOTS for e in (('own', 'bullet') if bullet.available() else ('own',))})
    (HERE / 'results.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__': main()
