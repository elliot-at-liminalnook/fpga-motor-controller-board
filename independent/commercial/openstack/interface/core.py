# SPDX-License-Identifier: MIT
# One-time copy of studies/brushed/onejoint/core.py (2026-12-22). Changes: damping in Command, port in Frame, mode and tag in State.
"""One joint interface over unlike drives. Units at this boundary are always SI, at the joint:
rad, rad/s, N.m, A, V, degC, s. Anything a drive cannot do is refused or None, never faked. A limit that nothing enforces
in a mode stops start() until the builder names it in Spec.accept."""
import enum, math
from dataclasses import dataclass, field


class Mode(enum.Enum):
    OFF = "off"; TORQUE = "torque"; POSITION = "position"; VELOCITY = "velocity"


class Fault(enum.Enum):
    NONE = "none"; TIMEOUT = "timeout"; OVERTEMP = "overtemp"; VOLTAGE = "voltage"; OVERCURRENT = "overcurrent"
    ENCODER = "encoder"; DRIVER = "driver"; OVERLOAD = "overload"; CONFIG = "config"; MOTION = "motion"; UNKNOWN = "unknown"


class Unsupported(Exception): "The drive has no honest equivalent of this request."
class BadFrame(Exception): "Checksum, length or format error."


@dataclass(frozen=True)
class Frame:
    """One bus message. bus is 'canfd', 'can' or 'uart'. id is None on a UART."""
    bus: str; data: bytes; id: int | None = None; reply: bool = False; port: int = 0


@dataclass(frozen=True)
class Caps:
    """What the drive's own documents say it can do. None means not documented."""
    name: str; bus: str; modes: frozenset
    torque_ceiling: str          # what the ceiling limits: 'torque', 'current' or 'duty' (a share of full voltage)
    timeout: str                 # 'command', 'setup' or 'none': where the drive's own link timeout is set
    current_step: float | None   # smallest current change in the feedback message, A
    live_mode_change: bool; multiturn: bool; stiffness: bool; reports_fault: bool
    feedforward: bool = False    # accepts a velocity and torque beside a position target
    unheld: tuple = ()           # (mode, limit) pairs that neither the drive nor this module enforces


@dataclass
class Limits:
    torque: float; velocity: float; lo: float = -math.inf; hi: float = math.inf; timeout: float = 0.1


@dataclass
class Spec:
    """gear: drive-shaft turns per joint turn. torque_per_amp: joint N.m per ampere. accept: gaps the
    builder has knowingly accepted, by name."""
    id: int; limits: Limits; torque_per_amp: float; gear: float = 1.0; sign: int = 1; zero: float = 0.0
    accept: frozenset = frozenset(); extra: dict = field(default_factory=dict)


@dataclass
class Command:
    mode: Mode; position: float = 0.0; velocity: float = 0.0; torque: float = 0.0; stiffness: float = 1.0; damping: float = 1.0


@dataclass
class State:
    time: float; position: float | None = None; velocity: float | None = None; torque: float | None = None
    current: float | None = None; volts: float | None = None; temp: float | None = None
    fault: Fault = Fault.UNKNOWN; raw_fault: int | None = None; mode: int | None = None; tag: int = 0


NEEDS = {   # what a joint class asks of a drive, checked before any frame is sent
    "loaded": ("torque mode", "torque ceiling", "link timeout", "fault report"),
    "light": ("position mode", "fault report"),
}


def gaps(caps, need):
    has = {"torque mode": Mode.TORQUE in caps.modes, "position mode": Mode.POSITION in caps.modes,
           "torque ceiling": caps.torque_ceiling in ("torque", "current"),
           "link timeout": caps.timeout != "none", "fault report": caps.reports_fault,
           "stiffness": caps.stiffness, "multiturn": caps.multiturn}
    return [n for n in NEEDS[need] if not has[n]]


class Joint:
    """Subclasses supply caps, _start, _encode, _off, poll and _decode in drive-shaft units."""
    caps: Caps

    def __init__(self, spec, need="light"):
        miss = [g for g in gaps(self.caps, need) if g not in spec.accept]
        if miss: raise Unsupported(f"{self.caps.name} lacks {', '.join(miss)} for a {need} joint")
        l = spec.limits
        if not (l.torque > 0 and l.velocity > 0 and l.hi > l.lo and l.timeout > 0 and spec.gear > 0 and spec.torque_per_amp > 0 and spec.sign in (1, -1)):
            raise ValueError("bad limits")
        self.spec, self.mode, self.last, self.aim = spec, Mode.OFF, None, None

    # joint <-> drive shaft
    def shaft(self, q): return self.spec.sign * (q + self.spec.zero) * self.spec.gear
    def joint(self, s): return self.spec.sign * s / self.spec.gear - self.spec.zero
    def rate(self, v): return self.spec.sign * v * self.spec.gear
    def unrate(self, s): return self.spec.sign * s / self.spec.gear
    def amps(self, tau): return self.spec.sign * tau / self.spec.torque_per_amp

    def unheld(self, mode):
        """Limits that would not be enforced in this mode. In torque mode the host only takes away torque that pushes
        further out, so a moving joint can still coast past. With no link timeout, a lost link leaves the last speed running."""
        l = self.spec.limits; bounded = math.isfinite(l.lo) or math.isfinite(l.hi)
        out = {n for m, n in self.caps.unheld if m is mode}
        if mode is Mode.TORQUE: out |= {"velocity limit", "joint limit"} if bounded else {"velocity limit"}
        if mode is Mode.VELOCITY and bounded and self.caps.timeout == "none": out.add("joint limit")
        return sorted(out - self.spec.accept)

    def _allow(self, mode):
        if mode not in self.caps.modes: raise Unsupported(f"{self.caps.name} has no {mode.value} mode")
        miss = self.unheld(mode)
        if miss: raise Unsupported(f"{self.caps.name} in {mode.value} mode does not hold the {', '.join(miss)}")

    def _room(self, now):
        """Fastest speed allowed (down, up): the joint may not reach a limit before the link timeout could stop it."""
        l, s = self.spec.limits, self.last
        if s is None or s.position is None or s.velocity is None or now - s.time > l.timeout: raise Unsupported("needs a fresh position reading; poll first")
        q = s.position + s.velocity * (now - s.time)
        return tuple(min(l.velocity, max(0.0, d / l.timeout)) for d in (q - l.lo, l.hi - q))

    def ramp(self, q, now):
        """For drives without a trustworthy speed limit on a position target. The target walks at the velocity limit and never
        leads the last reading by more than a quarter turn of the drive shaft."""
        l, near = self.spec.limits, math.pi / 2 / self.spec.gear
        self._room(now); at, then = self.aim or (self.last.position, now)
        step = l.velocity * min(max(now - then, 0.0), l.timeout); at += max(-step, min(step, q - at))
        at = max(self.last.position - near, min(self.last.position + near, at)); self.aim = (at, now)
        return at

    def start(self, mode):
        """Set limits, link timeout and mode, then enable. Returns the frames to send."""
        if mode is Mode.OFF: raise ValueError("start needs a moving mode; use stop")
        self._allow(mode)
        if mode is Mode.POSITION and self.last is None: raise Unsupported("poll once first, so the joint is enabled where it stands")
        self.aim = None; frames = self._start(mode); self.mode = mode
        return frames

    def here(self): return Command(Mode.POSITION, position=self.last.position)

    def command(self, c, now):
        """Clamp to the limits, then encode. now is on the same clock as receive. Raises rather than send a non-finite number."""
        if c.mode is Mode.OFF: return self.stop()
        if not all(math.isfinite(x) for x in (c.position, c.velocity, c.torque, c.stiffness, c.damping)): raise ValueError("not finite")
        if self.mode is Mode.OFF: raise Unsupported("call start first")
        if c.mode is not self.mode:
            self._allow(c.mode)
            if not self.caps.live_mode_change: raise Unsupported(f"{self.caps.name} must stop before changing mode")
            self.mode, self.aim = c.mode, None
        if (c.stiffness, c.damping) != (1.0, 1.0) and not self.caps.stiffness: raise Unsupported(f"{self.caps.name} has no per-command stiffness")
        l, clip = self.spec.limits, lambda x, a, b: min(max(x, a), b)
        q, v, tau = clip(c.position, l.lo, l.hi), clip(c.velocity, -l.velocity, l.velocity), clip(c.torque, -l.torque, l.torque)
        if c.mode is Mode.POSITION:
            if (v or tau) and not self.caps.feedforward: raise Unsupported(f"{self.caps.name} takes no velocity or torque beside a position")
            v = clip(v, (l.lo - q) / l.timeout, (l.hi - q) / l.timeout)      # the target itself moves on at v until the timeout
        elif c.mode is Mode.TORQUE or math.isfinite(l.lo) or math.isfinite(l.hi):
            down, up = self._room(now)
            if c.mode is Mode.VELOCITY: v = clip(v, -down, up)
            elif tau > 0 and self.last.velocity >= up or tau < 0 and self.last.velocity <= -down: tau = 0.0
        return self._encode(Command(c.mode, q, v, tau, c.stiffness, c.damping), now)

    def stop(self):
        self.mode = Mode.OFF
        return self._off()

    def receive(self, frame, now):
        """Returns a State when a complete reply has arrived, else None. A bad frame never becomes a State."""
        s = self._decode(frame, now)
        if s is not None: self.last = s
        return s

    def health(self, now):
        """Host-side view. Silence is a fault, whatever the drive last said."""
        if self.last is None or now - self.last.time > self.spec.limits.timeout: return Fault.TIMEOUT
        return self.last.fault
