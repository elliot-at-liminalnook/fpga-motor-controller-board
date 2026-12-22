"""The same class with Bullet 3.25 underneath: proof that the engine can be swapped, and our outside check.
SPDX-License-Identifier: MIT (Bullet itself: Zlib). Get Bullet with ./fetch.sh.

Bullet reads the URDF with its own parser and solves motion and contact with its own code. Energy, inverse and centre of
mass come from our own model moved to Bullet's state, so those three are NOT an outside check.
Only `mu` of our contact numbers takes effect on a jointed robot. On a single free body `k` works too.
"""
import importlib.util, sys
import numpy as np
from . import Robot, TOP, LAW, Diverged, force3
ROOT = TOP / 'data/raw/openstack-robot/root/usr/lib'
_p = []


def available(): return any(ROOT.glob('python3*/site-packages/pybullet.cpython-%d%d-*' % sys.version_info[:2]))


def load():
    if _p: return _p[0]
    # The module is self-contained. Loading the package's shared libBullet files beside it broke it: single against double precision.
    site = next(ROOT.glob('python3*/site-packages'))
    s = importlib.util.spec_from_file_location('pybullet', next(site.glob('pybullet.cpython-*'))); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); _p.append(m); return m


class Bullet:
    engine = 'bullet'; ignored = 'k b kt ct stop_k stop_c'.split()          # a jointed robot's feet stay rigid whatever stiffness we set (gates.foot_sink)

    def __init__(self, path, floating=False, contact=None):
        p = self.p = load(); c = dict(contact or {}); floor, boxes = c.pop('floor', False), c.pop('boxes', []); self.law = law = LAW | c; self.own = Robot(path, floating, None); self.names, self.n, self.floating, self.links = self.own.names, self.own.n, floating, self.own.links
        self.c = p.connect(p.DIRECT); k = dict(physicsClientId=self.c); self.k = k; p.setGravity(0, 0, -9.81, **k); p.setPhysicsEngineParameter(numSolverIterations=200, **k)
        self.b = p.loadURDF(str(path), useFixedBase=not floating, flags=p.URDF_USE_INERTIA_FROM_FILE, **k); info = [p.getJointInfo(self.b, i, **k) for i in range(p.getNumJoints(self.b, **k))]
        ids = {i[1].decode(): i[0] for i in info}; self.j = [ids[n] for n in self.names]; self.at = {i[12].decode(): i[0] for i in info}; self.at[p.getBodyInfo(self.b, **k)[0].decode()] = -1; self.back = {v: self.links.index(n) if n in self.links else -1 for n, v in self.at.items()}
        d = p.getDynamicsInfo(self.b, -1, **k); self.inert = p.invertTransform(d[3], d[4]); self.com = d[3], d[4]
        for l in range(-1, len(info)): p.changeDynamics(self.b, l, linearDamping=0, angularDamping=0, maxJointVelocity=1e5, lateralFriction=law['mu'], contactStiffness=law['k'], contactDamping=60., **k); p.setCollisionFilterGroupMask(self.b, l, 1, 2 if contact is not None else 0, **k)
        if self.j: p.setJointMotorControlArray(self.b, self.j, p.VELOCITY_CONTROL, forces=[0] * self.n, **k)
        shapes = ([(p.createCollisionShape(p.GEOM_PLANE, **k), (0, 0, 0))] if floor else []) + [(p.createCollisionShape(p.GEOM_BOX, halfExtents=(np.array(s) / 2).tolist(), **k), x) for x, s in boxes]
        for s, x in shapes: g = p.createMultiBody(0, s, basePosition=x, **k); p.changeDynamics(g, -1, lateralFriction=1, contactStiffness=1e9, contactDamping=60., **k); p.setCollisionFilterGroupMask(g, -1, 2, 1, **k)
        self.q, self.qd, self.pushes, self.h = np.zeros(self.n), np.zeros(self.n), {}, None; self.reset(np.zeros(self.n))

    def __del__(self):
        if hasattr(self, 'c'): self.p.disconnect(self.c)

    def _read(self):
        s = self.p.getJointStates(self.b, self.j, **self.k) or (); self.q[:] = [x[0] for x in s]; self.qd[:] = [x[1] for x in s]

    def reset(self, q, qd=None, base=None, base_vel=None):
        p, k = self.p, self.k; b = [0, 0, 0, 0, 0, 0, 1.] if base is None else list(base); v = np.zeros(6) if base_vel is None else np.array(base_vel, float); x, o = p.multiplyTransforms(b[:3], b[3:7], *self.com); p.resetBasePositionAndOrientation(self.b, x, o, **k)
        if self.floating: p.resetBaseVelocity(self.b, (v[:3] + np.cross(v[3:], np.array(x) - b[:3])).tolist(), v[3:].tolist(), **k)
        for j, a, w in zip(self.j, q, np.zeros(self.n) if qd is None else qd): p.resetJointState(self.b, j, float(a), float(w), **k)
        self.pushes = {}; self._read()

    def step(self, h, tau):
        p, k = self.p, self.k
        if h != self.h: p.setTimeStep(h, **k); self.h = h
        if self.n: p.setJointMotorControlArray(self.b, self.j, p.TORQUE_CONTROL, forces=np.asarray(tau, float).tolist(), **k)
        for link, (f, x) in self.pushes.items(): R, o, _ = self.where(link); p.applyExternalForce(self.b, self.at[link], f, (o + R @ x).tolist(), p.WORLD_FRAME, **k)
        p.stepSimulation(**k); self._read()
        if not np.all(np.abs(self.qd) < 1e5): raise Diverged('bullet')

    def push(self, link, force, point=(0, 0, 0)): self.pushes[link] = force3(force).tolist(), np.array(point, float)
    def accel(self, tau, h=1e-3):
        """From one step's change of speed, then put back. Speeds only, so the step size does not matter."""
        s = self.p.saveState(**self.k); v, b = self.qd.copy(), self.base(); self.step(h, tau); a = (self.qd - v) / h, (self.base()[7:] - b[7:]) / h; self.p.restoreState(s, **self.k); self.p.removeState(s, **self.k); self._read(); return a
    def base(self):
        p, k = self.p, self.k; x, o = p.getBasePositionAndOrientation(self.b, **k); v, w = p.getBaseVelocity(self.b, **k); y, r = p.multiplyTransforms(x, o, *self.inert); return np.concatenate([y, r, np.array(v) + np.cross(w, np.array(y) - x), w])
    def contacts(self):
        o = [[self.back[c[3]], *c[5], *(c[9] * np.array(c[7]) + c[10] * np.array(c[11]) + c[12] * np.array(c[13]))] for c in self.p.getContactPoints(bodyA=self.b, **self.k) if c[2] != self.b]; return np.array(o).reshape(-1, 7)
    def _own(self): b = self.base(); self.own.reset(self.q, self.qd, b[:7], b[7:]); return self.own
    def where(self, link): return self._own().where(link)
    def sums(self): return self._own().sums()
    def energy(self): return self._own().energy()
    def inverse(self, *a, **k): return self._own().inverse(*a, **k)
