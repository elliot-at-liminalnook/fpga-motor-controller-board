# SPDX-License-Identifier: Apache-2.0
"""moteus frames, built and read by the maker's own Python library (vendor/moteus, pinned). No port is opened here.
Copied once from studies/brushed/onejoint/moteus_drive.py. Changes: damping, the drive's trajectory limits off (SPEC 4.5), and a tag.
Named drive.py, not moteus.py, so it can never hide the maker's package of that name."""
import math, sys, types
from pathlib import Path
from .core import *

VENDOR = Path(__file__).resolve().parents[2] / "vendor/moteus/lib/python"


class _NoSerial(types.ModuleType):
    """Stands in for pyserial when it is not installed. Constants read as None; no port can be opened."""
    __path__ = []
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        return Exception if n.endswith("Exception") else None


def library():
    try: import serial.tools.list_ports  # noqa
    except ImportError:
        for n in ("serial", "serial.tools", "serial.tools.list_ports"): sys.modules[n] = _NoSerial(n)
        sys.modules["serial"].tools = sys.modules["serial.tools"]
        sys.modules["serial.tools"].list_ports = sys.modules["serial.tools.list_ports"]
    try: import importlib_metadata  # noqa
    except ImportError:
        import importlib.metadata; sys.modules["importlib_metadata"] = importlib.metadata      # same module, standard library
    if str(VENDOR) not in sys.path: sys.path.insert(0, str(VENDOR))
    import moteus
    return moteus

T = 2 * math.pi
FAULT = {32: Fault.ENCODER, 33: Fault.DRIVER, 34: Fault.VOLTAGE, 35: Fault.ENCODER, 36: Fault.CONFIG, 37: Fault.DRIVER,
         38: Fault.OVERTEMP, 39: Fault.MOTION, 40: Fault.VOLTAGE, 41: Fault.CONFIG, 42: Fault.ENCODER, 43: Fault.ENCODER,
         44: Fault.DRIVER, 45: Fault.CONFIG, 46: Fault.DRIVER, 47: Fault.CONFIG, 48: Fault.CONFIG, 49: Fault.MOTION,
         50: Fault.MOTION, 51: Fault.OVERTEMP, 52: Fault.OVERTEMP}      # docs/protocol/registers.md, 0x00f


def pad(d):
    """CAN FD carries only certain lengths. 0x50 is the maker's filler byte."""
    n = next(x for x in (0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64) if x >= len(d)); return bytes(d) + b"\x50" * (n - len(d))


class Moteus(Joint):
    """tag, 0 to 3: which of two spare registers (0x00b, 0x00c) a request asks for. The reply shows the same choice, so the
    host can tell WHICH request a reply answers. The frames carry no time stamp and no counter that could do it."""
    caps = Caps("moteus", "canfd", frozenset((Mode.TORQUE, Mode.POSITION, Mode.VELOCITY)), "torque", "command", None,
                True, True, True, True, feedforward=True)      # current_step None: float replies are requested

    def __init__(self, spec, port=0, need="light"):
        super().__init__(spec, need); self.m = m = library(); self.port, self.tag = port, 0; self.q = []
        for k in range(4):
            q = m.QueryResolution(); q.position = q.velocity = q.torque = q.q_current = q.voltage = q.temperature = m.F32
            if k & 1: q.trajectory_complete = m.INT8
            if k & 2: q.home_state = m.INT8
            self.q.append(q)
        self.c = m.Controller(id=spec.id)

    def _ask(self): return dict(query_override=self.q[self.tag])
    def _frame(self, r):
        return Frame("canfd", pad(r.data), (0x8000 if r.reply_required else 0) | r.source << 8 | r.destination, r.reply_required, self.port)

    def _start(self, mode): return self._off()                                      # stop also clears an old fault
    def _off(self): return [self._frame(self.c.make_stop(query=True, **self._ask()))]
    def poll(self): return [self._frame(self.c.make_query(**self._ask()))]

    def _encode(self, c, now):
        l, g, s = self.spec.limits, self.spec.gear, self.spec.sign
        k = dict(position=math.nan, velocity=self.rate(c.velocity) / T, feedforward_torque=s * c.torque / g, kp_scale=c.stiffness, kd_scale=c.damping,
                 maximum_torque=l.torque / g, watchdog_timeout=l.timeout, velocity_limit=-1.0, accel_limit=-1.0, query=True)
        if c.mode is Mode.POSITION: k["position"] = self.shaft(c.position) / T
        elif c.mode is Mode.TORQUE: k.update(velocity=0.0, kp_scale=0.0, kd_scale=0.0, ilimit_scale=0.0)
        return [self._frame(self.c.make_position(**k, **self._ask()))]

    def _decode(self, f, now):
        if (f.id >> 8) & 0x7f != self.spec.id or f.port != self.port: return None
        try: v = self.m.moteus.parse_reply(f.data)
        except Exception as e: raise BadFrame(str(e))
        R = self.m.Register
        if R.MODE not in v: raise BadFrame("no mode in reply")
        mode, code = int(v[R.MODE]), int(v.get(R.FAULT, 0)); s = self.spec
        fault = Fault.TIMEOUT if mode == 11 else FAULT.get(code, Fault.UNKNOWN) if mode == 1 else Fault.NONE
        val = lambda r, h: None if r not in v or not math.isfinite(v[r]) else h(v[r])
        return State(now, val(R.POSITION, lambda x: self.joint(x * T)), val(R.VELOCITY, lambda x: self.unrate(x * T)),
                     val(R.TORQUE, lambda x: s.sign * x * s.gear), val(R.Q_CURRENT, lambda x: s.sign * x),
                     val(R.VOLTAGE, float), val(R.TEMPERATURE, float), fault, code, mode, int(0x00b in v) + 2 * int(0x00c in v))
