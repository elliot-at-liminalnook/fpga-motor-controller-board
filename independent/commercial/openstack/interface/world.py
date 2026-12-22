"""Everything a script must not see: simulated drives, bodies, wires and faults, advanced in small steps. SPDX-License-Identifier: MIT"""
import functools, heapq, math
import numpy as np
from ...studies.fleet import bus as fleet
from ...studies.fleet.frames import time_us
from . import load, standin
from .core import Frame

H = 50e-6                                          # exchange step between drives and robot, SPEC 4.2


@functools.cache
def wire_s(n): return 1e-6 * time_us(n)            # worst-case bit stuffing, 1 / 5 Mbit/s


def body(path, parts="standin", scene=None):
    """The robot in its scene (scene.py). Without a scene: a script's own model of it, bolted down and touching nothing."""
    if parts == "standin":
        if scene and any(scene.get(k) for k in ("floor", "free", "pad")): raise load.FileError("a floor, a pad or a free robot needs the shared robot: add --parts openstack")
        return standin.Robot(path)
    from .. import robot
    if scene is None: return robot.open(path)
    from .scene import Body
    return Body(path, scene)


class World:
    """One exchange step does what SPEC 4.2 lists, in that order."""
    def __init__(self, joints, robot_path, *, seed=1, bus="ideal", faults=(), trace_hz=1000., h=H, parts="standin", scene=None):
        make_twin = standin.Twin if parts == "standin" else standin.Shared
        self.joints, self.h, self.n, self.names = joints, h, 0, [j["name"] for j in joints]; q0 = np.array([j["q0_rad"] for j in joints])
        self.robot = body(robot_path, parts, scene or dict(floor=False, free=False, pad=[])); self.robot.reset(q0); self.felt = [] if hasattr(self.robot, "felt") else None
        if list(self.robot.names) != self.names: raise ValueError("robot and joint files list the joints in a different order")
        self.twin = make_twin(joints, seed, q0, self.robot.inverse(q0, 0 * q0, 0 * q0)); self.tau = np.zeros(len(joints)); self.by = {(j["bus"], j["id"]): i for i, j in enumerate(joints)}
        self.host = None if bus == "ideal" else fleet.HOSTS[bus]; self.free = {}; self.queue, self.inbox, self.count = [], [], 0; self.rng = np.random.default_rng([seed, 7]); self.drop = {}; self.silent = False
        self.plan = sorted([(f["t"], k, True, f) for k, f in enumerate(faults)] + [(f["until"], k, False, f) for k, f in enumerate(faults) if "until" in f], key=lambda x: x[:2]); self.every = max(1, round(1 / (trace_hz * h))); self.rows = []; self.peak = np.zeros(len(joints)); self._record()

    t = property(lambda s: s.n * s.h)

    def _wire(self, port, t, n):
        """One frame at a time per bus. -> when it has fully arrived."""
        if self.host is None: return t
        a = max(t, self.free.get(port, 0.)); self.free[port] = a + wire_s(n); return self.free[port]

    def _lost(self, port): return self.drop.get(port, 0.) > 0 and self.rng.random() < self.drop[port]

    def send(self, frames):
        t = self.t + (0 if self.host is None else self.host.send * 1e-6); ready = {}                      # each bus has its own adapter: they do not wait for each other
        for f in frames:
            if self.silent: continue
            a = self._wire(f.port, max(t, ready.get(f.port, 0.)), len(f.data)); ready[f.port] = a + (0 if self.host is None else self.host.gap * 1e-6)
            if not self._lost(f.port): self.count += 1; heapq.heappush(self.queue, (a, self.count, f))

    def poll(self):
        out = []
        while self.inbox and self.inbox[0][0] <= self.t + 1e-12: a, _, f = heapq.heappop(self.inbox); out.append((a, f))
        return out

    def _fault(self, f, on):
        k, target, v = f["type"], f["target"], f.get("value", 0.)
        if k == "silent": self.silent = on
        elif k in ("bus_lost", "frame_loss"): self.drop[int(target.split(":")[1])] = (1. if k == "bus_lost" else v) if on else 0.
        elif k == "push": self.robot.push(target, f["force_n"] if on else (0., 0., 0.), f.get("point_m", (0., 0., 0.)))
        elif k == "supply_cut" and target == "supply":
            for j in range(len(self.names)): self.twin.fault(j, k, on, v)
        else: self.twin.fault(self.names.index(target), k, on, v)

    def advance(self, until):
        while self.t < until - 1e-9:
            while self.plan and self.plan[0][0] <= self.t + 1e-9: _, _, on, f = self.plan.pop(0); self._fault(f, on)
            end = (self.n + 1) * self.h
            while self.queue and self.queue[0][0] < end:
                a, _, f = heapq.heappop(self.queue); j = self.by.get((f.port, f.id & 0x7f))
                if j is not None: self.twin.push(j, a, f.id, f.data)
            self.twin.advance(end, self.robot.q, self.robot.qd, self.tau); self.robot.step(self.h, self.tau); self.n += 1
            for j, t, i, d in self.twin.pop():
                p = self.joints[j]["bus"]; a = self._wire(p, t, len(d)) + (0 if self.host is None else self.host.recv * 1e-6)
                if not self._lost(p): self.count += 1; heapq.heappush(self.inbox, (a, self.count, Frame("canfd", d, i, False, p)))
            if self.n % self.every == 0: self._record()

    def _record(self):
        self.rows.append(np.column_stack([self.robot.q, self.robot.qd, self.twin.truth()]).copy())
        if self.felt is not None: self.felt.append(self.robot.felt())
    def truth(self):
        a = np.array(self.rows); t = np.arange(len(a)) * self.every * self.h; return t, {f"truth/{n}/{c}": a[:, i, k] for i, n in enumerate(self.names) for k, c in enumerate(["q_rad", "qd_rad_s", *standin.TRUTH])} | self._body()
    def _body(self):
        """Base and contact, SPEC 4.9. The stand-in robot has neither."""
        if self.felt is None: return {}
        from .scene import BODY
        b = np.array(self.felt); return {f"truth/body/{c}": b[:, i] for i, c in enumerate(BODY)}
    def limits(self):
        """What the short model says about its own trusted range, per joint at level "joint". Empty with the stand-ins, which do not watch themselves."""
        t = getattr(self.twin, "t", None); return t.limits_hit() if hasattr(t, "limits_hit") else {}
    def close(self): self.twin.close()
