# SPDX-License-Identifier: Apache-2.0
"""moteus, using the maker's own Python library (vendor/moteus, pinned) to build and parse frames."""
import math, sys, types
from pathlib import Path
from .core import *

VENDOR = Path(__file__).resolve().parents[3] / "vendor/moteus/lib/python"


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
         50: Fault.MOTION, 51: Fault.OVERTEMP, 52: Fault.OVERTEMP}


class Moteus(Joint):
    caps = Caps("moteus", "canfd", frozenset((Mode.TORQUE, Mode.POSITION, Mode.VELOCITY)), "torque", "command", None,
                True, True, True, True, feedforward=True)      # current_step None: float replies are requested

    def __init__(self, spec, need="light"):
        super().__init__(spec, need)
        self.m = library(); q = self.m.QueryResolution()
        q.position = q.velocity = q.torque = q.q_current = q.voltage = q.temperature = self.m.F32
        self.c = self.m.Controller(id=spec.id, query_resolution=q)

    def _frame(self, r):
        return Frame("canfd", bytes(r.data), (0x8000 if r.reply_required else 0) | r.source << 8 | r.destination, r.reply_required)

    def _start(self, mode): return [self._frame(self.c.make_stop(query=True))]     # also clears an old fault

    def _encode(self, c, now):
        l, g = self.spec.limits, self.spec.gear
        k = dict(maximum_torque=l.torque / g, watchdog_timeout=l.timeout, query=True)
        if c.mode is Mode.POSITION:
            k.update(position=self.shaft(c.position) / T, velocity=self.rate(c.velocity) / T, feedforward_torque=self.spec.sign * c.torque / g, kp_scale=c.stiffness, kd_scale=1.0,
                     velocity_limit=l.velocity * g / T)       # without it the drive goes to the target at once (registers.md 0x020)
        elif c.mode is Mode.VELOCITY: k.update(position=math.nan, velocity=self.rate(c.velocity) / T)
        else: k.update(position=math.nan, velocity=0.0, kp_scale=0.0, kd_scale=0.0, ilimit_scale=0.0, feedforward_torque=self.spec.sign * c.torque / g)
        return [self._frame(self.c.make_position(**k))]

    def _off(self): return [self._frame(self.c.make_stop(query=True))]
    def poll(self): return [self._frame(self.c.make_query())]

    def _decode(self, f, now):
        if (f.id >> 8) & 0x7f != self.spec.id: return None
        try: v = self.m.moteus.parse_reply(f.data)
        except Exception as e: raise BadFrame(str(e))
        R = self.m.Register
        if R.MODE not in v: raise BadFrame("no mode in reply")
        mode, code = int(v[R.MODE]), int(v.get(R.FAULT, 0))
        fault = Fault.TIMEOUT if mode == 11 else FAULT.get(code, Fault.UNKNOWN) if mode == 1 else Fault.NONE
        val = lambda r, h: None if r not in v or not math.isfinite(v[r]) else h(v[r])
        s = self.spec
        return State(now, val(R.POSITION, lambda x: self.joint(x * T)), val(R.VELOCITY, lambda x: self.unrate(x * T)),
                     val(R.TORQUE, lambda x: s.sign * x * s.gear), val(R.Q_CURRENT, lambda x: s.sign * x),
                     val(R.VOLTAGE, float), val(R.TEMPERATURE, float), fault, code)
