"""What a test script holds: bot. It sends and receives frames through a link and knows nothing else. SPDX-License-Identifier: MIT

Refusals, each of which ends the run and stops every drive:
  Stale       the last reply is older than the joint's time-out, or never came
  DriveFault  the drive reported a fault, timed out, or stopped by itself
  Refused     the target jumps further than the speed limit allows in one cycle, or lies outside the joint's range
"""
import collections, math
from . import units
from .core import BadFrame, Command, Fault, Limits, Mode, Spec, State
from .drive import Moteus


class Halt(Exception): word = "error"
class Stale(Halt): word = "stale"
class DriveFault(Halt): word = "fault"
class Refused(Halt): word = "refused"
class Aborted(Halt): word = "aborted"


class Old:
    """What bot[name] gives when the last answer is too old. Its numbers cannot be read: that raises Stale."""
    fault, raw_fault, mode = Fault.TIMEOUT, None, None
    def __init__(self, name, time, age): self.name, self.time, self.age = name, time, age
    def __getattr__(self, k): raise Stale(f"{self.name}: last answer is {self.age:.3f} s old, too old to read its {k}")


START_S = .5                                       # longest wait for every drive to answer and switch on. Our choice


class Bot:
    def __init__(self, joints, link, hz, model=None):
        self._link, self.dt, self.model, self.names = link, 1 / hz, model, [j["name"] for j in joints]; self._t0 = link.now(); self.t = 0.; self._span = self.dt; self._d, self._j = {}, {j["name"]: j for j in joints}
        for j in joints:
            l = j["limits"]; g = j["gear"]["ratio"]
            s = Spec(j["id"], Limits(l["torque_nm"], l["velocity_rad_s"], l["lo_rad"], l["hi_rad"], l["timeout_s"]), torque_per_amp=g * j["motor"]["kt_nm_a"], gear=g, sign=j["sign"], accept=frozenset(("velocity limit", "joint limit")))      # in torque mode only this program, not the drive, holds these two
            self._d[j["name"]] = Moteus(s, port=j["bus"])
        self._by = {(j["bus"], j["id"]): j["name"] for j in joints}; self._asked = {n: collections.deque() for n in self.names}; self._new, self._aim, self._up = {}, {}, set(); self._homed = False; self._n = 0
        self.ended = None; self.clamped = collections.Counter(); self.bad_frames = 0; self.lost = collections.Counter()

    # --- for scripts
    def __getitem__(self, name):
        """Last reply received. .time is when its REQUEST left, so the age can only be over-stated. Too old reads as fault TIMEOUT."""
        d = self._d[name]; s = d.last
        return s if s is not None and self.age(name) <= d.spec.limits.timeout + 1e-9 else Old(name, -math.inf if s is None else s.time, self.age(name))

    @property
    def now(self): return self._t0 + self.t

    def last_ask(self, name):
        """The target in force, or the present angle if none was sent."""
        a = self._aim.get(name); return self[name].position if a is None else a

    def age(self, name): s = self._d[name].last; return math.inf if s is None else self.now - s.time

    def start(self, mode="position"):
        """Wait for every drive, take the declared starting angle as true, switch on where each joint stands."""
        if mode != "position": raise ValueError("only position mode is offered: it is the one with a command time-out")
        t = self.t
        while any(self._d[n].last is None for n in self.names):
            if self.t - t > START_S: raise Stale("no reply from " + ", ".join(n for n in self.names if self._d[n].last is None))
            yield
        for n in self.names:
            d, s = self._d[n], self._d[n].last
            if not self._homed: d.spec.zero += s.position - self._j[n]["q0_rad"]; s.position = self._j[n]["q0_rad"]
            self._new[n] = d.start(Mode.POSITION)
        self._homed = True; self._aim = {}; yield
        t = self.t
        while len(self._up) < len(self.names):
            if self.t - t > START_S: raise DriveFault("did not switch on: " + ", ".join(sorted(set(self.names) - self._up)))
            for n in self.names: self.command(n, self._d[n].last.position if n not in self._aim else self._aim[n])
            yield

    def command(self, name, position=None, velocity=0., torque=0., stiffness=1., damping=1.):
        """Next target, sent when the script yields. Angles in rad, or deg(...). Torque only: stiffness=0, damping=0."""
        if name not in self._d: raise KeyError(f"no joint '{name}'. There are: {' '.join(self.names)}")
        d = self._d[name]; l = d.spec.limits; s = self[name]; v, tau = units.si(velocity, "rad_s", f"{name} velocity"), units.si(torque, "nm", f"{name} torque"); ks, kd = units.si(stiffness, "plain", "stiffness"), units.si(damping, "plain", "damping")
        if not self._homed: raise Refused("call 'yield from bot.start()' first")
        if ks < 0 or kd < 0: raise Refused(f"{name}: negative stiffness or damping")
        if s.fault is Fault.TIMEOUT and (d.last is None or self.age(name) > l.timeout + 1e-9): raise Stale(f"{name}: last answer is {self.age(name):.3f} s old, limit {l.timeout} s")
        if s.fault is not Fault.NONE: raise DriveFault(f"{name}: drive reports {s.fault.value}, code {s.raw_fault}, mode {s.mode}")
        if name in self._up and s.mode == 0: raise DriveFault(f"{name}: drive is switched off although nobody stopped it. Did it restart?")
        only = not ks and not kd
        if position is None and not only: raise Refused(f"{name}: a position is needed unless stiffness and damping are 0")
        q = s.position if only and position is None else units.si(position, "rad", f"{name} position")
        if not only:
            was = self._aim.get(name, s.position); step, most = abs(q - was), l.velocity * self._span * 1.001 + 1e-9; hint = f" {q:g} rad is {math.degrees(q):.0f} degrees; for {q:g} degrees write deg({q:g})." if abs(q) > math.pi / 2 and abs(math.radians(q)) < l.hi - l.lo else ""
            if not l.lo - 1e-9 <= q <= l.hi + 1e-9: raise Refused(f"{name}: target {q:.4g} rad is outside {l.lo}..{l.hi}.{hint}")
            if step > most: raise Refused(f"{name}: target jumps {step:.4g} rad in {"one cycle" if self._span < 1.5 * self.dt else f"{self._span * 1000:.3g} ms"}, the speed limit allows {most:.4g}.{hint}")
        self._aim[name] = q; self.clamped[name] += abs(v) > l.velocity or abs(tau) > l.torque
        self._new[name] = d.command(Command(Mode.TORQUE if only else Mode.POSITION, q, v, tau, ks, kd), self.now)

    def abort(self, why): raise Aborted(why)

    def stop(self, *names):
        for n in names or self.names: self._new[n] = self._d[n].stop(); self._up.discard(n)

    # --- for run.py
    def _tick(self):
        t = self._link.now() - self._t0; self._span = min(max(t - self.t, self.dt), 10 * self.dt); self.t = t      # a late wake-up allows a longer step, up to 10 cycles (our choice)
        for when, f in self._link.poll():
            n = self._by.get((f.port, f.id >> 8 & 0x7f))
            if n is None: self.bad_frames += 1; continue
            d, q, old = self._d[n], self._asked[n], self._d[n].last
            try: s = d.receive(f, when)
            except BadFrame: s = None
            if s is None or s.position is None or s.velocity is None: self.bad_frames += 1; d.last = old; continue
            if all(x[1] != s.tag for x in q): self.bad_frames += 1; d.last = old; continue    # an answer to nothing we asked, or a second copy
            while q[0][1] != s.tag: q.popleft(); self.lost[n] += 1                          # one drive answers in order, so that request was never answered
            s.time = q.popleft()[0]
            if s.mode == 10: self._up.add(n)

    def _row(self):
        out = []
        for n in self.names:
            s, a = self[n], self._aim.get(n, math.nan); f = -1 if isinstance(s, Old) else {Fault.NONE: 0, Fault.TIMEOUT: 11}.get(s.fault, s.raw_fault or -2); g = lambda x: math.nan if x is None else x      # -1: too old. 11: the drive's own time-out mode
            if isinstance(s, Old): s = State(s.time)
            out.append([a, *(g(x) for x in (s.position if self._homed else None, s.velocity, s.torque, s.current, s.volts)), f, self.age(n)])
        return out

    def _flush(self):
        """Every joint is asked every cycle. One that got no command is only asked, so its drive times out as it would if the script had died."""
        fs = []
        for n in self.names:
            d = self._d[n]; frames = self._new.pop(n, None) or d.poll()
            fs += frames; q = self._asked[n]; q.append((self.now, d.tag)); used = {x[1] for x in q}
            d.tag = next((k for k in ((d.tag + i) % 4 for i in (1, 2, 3)) if k not in used), d.tag)      # never reuse a mark that may still be answered. With all four open, repeat the newest: its answers count as the oldest
        self._link.send(fs); self._n += 1
SEEN = "ask_rad q_rad qd_rad_s torque_nm iq_a bus_v fault age_s".split()
