"""Robot bodies behind one small class. SPDX-License-Identifier: MIT. OUR SIMULATION.

    r = open('robot.urdf', floating=True, contact={'floor': True})
    r.reset(q0, base=[0, 0, .8, 0, 0, 0, 1]); r.step(50e-6, torque)

Any engine that offers the methods of `Robot` below can take its place: open(..., engine='bullet').
"""
import ctypes as C, hashlib, os, subprocess as sp
from pathlib import Path
import numpy as np
from . import urdf
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / 'build/openstack/robot'
# Contact. Every value is an ESTIMATE until a real foot or fingertip is measured. k N/m, b s/m, mu, kt N/m and ct N.s/m along the surface, end-stop spring and damper.
LAW = dict(k=2e4, b=1.5, mu=.8, kt=1e4, ct=30., stop_k=2000., stop_c=20.)
ORDER = 2                                                                   # 2: forces at mid-step, angle with the mean speed. 1: speed then angle, as SPEC 4.2 says; half the cost, first-order errors
_lib = []


def lib():
    if _lib: return _lib[0]
    src = (HERE / 'body.cpp').read_bytes(); so = WORK / f'body-{hashlib.sha256(src).hexdigest()[:12]}.so'
    if not so.exists():
        WORK.mkdir(parents=True, exist_ok=True); t = so.with_suffix(f'.{os.getpid()}.tmp')
        sp.run(['g++', '-std=c++17', '-O2', '-shared', '-fPIC', '-Wall', '-Wextra', '-Werror', '-Wno-misleading-indentation', str(HERE / 'body.cpp'), '-o', str(t)], check=True); t.rename(so)
    L = C.CDLL(str(so)); p, i, f = C.c_void_p, C.c_int, C.c_double; d = np.ctypeslib.ndpointer(np.float64, flags='C')
    for n, r, a in [('new', p, [i]), ('free', None, [p]), ('link', None, [p, i, i, i, d]), ('ball', None, [p, i, d, f]), ('box', None, [p, d, d]), ('law', None, [p, i, d]), ('q', C.POINTER(f), [p]), ('qd', C.POINTER(f), [p]), ('work', C.POINTER(f), [p]),
                    ('set', None, [p, d, d, d]), ('clear', None, [p]), ('get', None, [p, d]), ('step', i, [p, f, p, i]), ('push', None, [p, i, d, d]), ('accel', None, [p, d, d, d]), ('inverse', None, [p, d, d, i, d, d]), ('hits', i, [p, d, i]), ('sums', None, [p, d]), ('place', None, [p, i, d])]:
        z = getattr(L, 'rb_' + n); z.restype, z.argtypes = r, a
    _lib.append(L); return L


class Diverged(RuntimeError): pass


def force3(f):
    """A single number is newtons along world x (SPEC 4.8)."""
    a = np.array([f, 0, 0] if np.ndim(f) == 0 else f, float)
    if a.shape != (3,) or not np.all(np.isfinite(a)): raise ValueError('push: need one number or three')
    return a


class Robot:
    """`names`, `q`, `qd` cover the moving joints in URDF file order. q and qd are live, read-only views."""
    engine = 'own'; ignored = ()                                            # contact keys this engine does not obey; results must list them

    def __init__(self, path, floating=False, contact=None, order=ORDER):
        self.L, self.model, self.floating, self.order = lib(), urdf.read(path), floating, order; m = self.model; self.names, self.n = m.names, len(m.names); self.h = self.L.rb_new(floating)
        if floating and m.links[0].m <= 0: raise urdf.Refused('a free base needs mass')
        c = dict(contact or {}); floor, boxes = c.pop('floor', False), c.pop('boxes', []); self.law = LAW | c
        if set(self.law) != set(LAW): raise ValueError(f'unknown contact key {sorted(set(self.law) - set(LAW))}')
        for k, l in enumerate(m.links):
            self.L.rb_link(self.h, l.up, l.slide, m.names.index(l.joint) if l.joint else -1, np.concatenate([l.R.ravel(), l.p, l.axis, [l.m], l.c, l.I.ravel(), [l.lo, l.hi, l.damp, l.dry]]))
            for x, r in l.balls if contact is not None else (): self.L.rb_ball(self.h, k, np.array(x, float), r)
        for x, size in boxes: self.L.rb_box(self.h, np.array(x, float), np.array(size, float) / 2)
        self.L.rb_law(self.h, bool(floor), np.array([self.law[k] for k in LAW], float)); self.links = [l.name for l in m.links]
        see = lambda p, n: np.ctypeslib.as_array(p, (n,)) if n else np.zeros(0)
        self.q, self.qd, self._work = see(self.L.rb_q(self.h), self.n), see(self.L.rb_qd(self.h), self.n), see(self.L.rb_work(self.h), 4)
        for a in (self.q, self.qd, self._work): a.flags.writeable = False
        self.reset(np.zeros(self.n))

    def __del__(self):
        if getattr(self, 'h', None): self.L.rb_free(self.h); self.h = None

    def reset(self, q, qd=None, base=None, base_vel=None):
        """base: x y z, quaternion w last. base_vel: linear then angular, world axes. Clears pushes, contact memory and the energy books."""
        a = np.array(q, float); b = np.array([0, 0, 0, 0, 0, 0, 1.] if base is None else base, float); s = np.linalg.norm(b[3:7])
        if a.shape != (self.n,) or b.shape != (7,) or abs(s - 1) > 1e-6: raise ValueError('reset: need one angle per joint, and base = x y z + unit quaternion x y z w')
        b[3:7] /= s; self.L.rb_set(self.h, a, np.zeros(self.n) if qd is None else np.array(qd, float).reshape(self.n), np.concatenate([b, np.zeros(6) if base_vel is None else base_vel])); self.L.rb_clear(self.h)

    def step(self, h, tau):
        t = np.ascontiguousarray(tau, float)
        if t.shape != (self.n,): raise ValueError('step: need one torque per joint')
        if self.L.rb_step(self.h, h, t.ctypes.data, self.order): raise Diverged(f'speed ran away; largest safe step here is about {self.safe_step():.2g} s')

    def push(self, link, force, point=(0, 0, 0)):
        i, R, p = self.model.place[link]; self.L.rb_push(self.h, i, force3(force), p + R @ np.array(point, float).reshape(3))

    def accel(self, tau):
        """-> joint accelerations, base acceleration (linear, angular)."""
        a, b = np.zeros(self.n), np.zeros(6); self.L.rb_accel(self.h, np.array(tau, float), a, b); return a, b

    def inverse(self, q, qd, qdd, base_acc=None, contact=False):
        """Torque for a motion, bearing drag included, end stops not, at the robot's present base pose. self.wrench: moment and force the world must give the base. Restores the state."""
        q0, v0, b = self.q.copy(), self.qd.copy(), self.base(); t, w = np.zeros(self.n), np.zeros(6)
        self.L.rb_set(self.h, np.array(q, float), np.array(qd, float), b); self.L.rb_inverse(self.h, np.array(qdd, float), np.zeros(6) if base_acc is None else np.array(base_acc, float), contact, t, w); self.L.rb_set(self.h, q0, v0, b); self.wrench = w; return t

    def base(self): b = np.zeros(13); self.L.rb_get(self.h, b); return b

    def contacts(self): o = np.zeros((256, 7)); return o[:self.L.rb_hits(self.h, o, 256)].copy()

    def sums(self):
        o = np.zeros(12); self.L.rb_sums(self.h, o); return dict(kinetic=o[0], potential=o[1], momentum=o[2:5], turning=o[5:8], mass=o[8], com=o[9:12])

    def energy(self): s = self.sums(); return s['kinetic'] + s['potential']

    def books(self): return dict(zip(('joints', 'pushes', 'contact', 'bearings'), self._work.tolist()))   # work done on the robot since reset, J

    def where(self, link):
        """-> R, position, linear velocity of a URDF link's origin in the world."""
        i, R, p = self.model.place[link]; o = np.zeros(18); self.L.rb_place(self.h, i, o); A = o[3:12].reshape(3, 3); x = A @ p; return A @ R, o[:3] + x, o[15:18] + np.cross(o[12:15], x)

    def safe_step(self):
        """Longest step before contact can blow up: 2/w for the stiffest contact on the easiest-to-move link, treated as if cut free. Damping shortens it a little, so stay at half or less."""
        w = [0.]
        for l in self.model.links:
            for x, r in l.balls:
                d = np.asarray(x) - l.c; w.append(max(self.law['k'], self.law['kt']) * (1 / l.m + (d @ d) / np.linalg.eigvalsh(l.I)[0]))
        return 2 / max(w) ** .5 if max(w) else np.inf


def open(path, floating=False, contact=None, engine='own', **kw):
    if engine == 'own': return Robot(path, floating, contact, **kw)
    if engine == 'bullet': from .bullet import Bullet; return Bullet(path, floating, contact, **kw)
    raise ValueError(f'no adapter for engine "{engine}"')
