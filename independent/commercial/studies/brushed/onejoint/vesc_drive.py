# SPDX-License-Identifier: MIT
"""VESC over classic CAN, written from documentation/comm_can.md and comm/comm_can.c, commands.c at the pin.
A reimplementation of the message layout; no VESC code is copied."""
import math, struct
from .core import *

SET_CURRENT, SET_RPM, SET_POS, FILL, PROCESS, SHORT, STATUS, CONF_CURRENT = 1, 3, 4, 5, 7, 8, 9, 21
GET_SELECTIVE = 50
# FET temperature, average motor current, average iq, duty, electrical rpm, volts, fault, position. commands.c:397-447
FIELDS = ((0, "h", 1e1, "temp"), (2, "i", 1e2, "imotor"), (5, "i", 1e2, "iq"), (6, "h", 1e3, "duty"), (7, "i", 1.0, "erpm"), (8, "h", 1e1, "volts"), (15, "B", 1.0, "fault"), (16, "i", 1e6, "pos"))
MASK = sum(1 << b for b, *_ in FIELDS)
# Order of mc_fault_code in datatypes.h
FAULT = [Fault.NONE, Fault.VOLTAGE, Fault.VOLTAGE, Fault.DRIVER, Fault.OVERCURRENT, Fault.OVERTEMP, Fault.OVERTEMP, Fault.DRIVER, Fault.DRIVER,
         Fault.DRIVER, Fault.DRIVER, Fault.ENCODER, Fault.ENCODER, Fault.ENCODER, Fault.CONFIG, Fault.DRIVER, Fault.DRIVER, Fault.DRIVER,
         Fault.DRIVER, Fault.DRIVER, Fault.ENCODER, Fault.ENCODER, Fault.ENCODER, Fault.CONFIG, Fault.CONFIG, Fault.ENCODER, Fault.ENCODER,
         Fault.DRIVER, Fault.ENCODER, Fault.DRIVER, Fault.ENCODER, Fault.MOTION, Fault.MOTION, Fault.MOTION, Fault.CONFIG]


def crc16(b):
    c = 0
    for x in b:
        c ^= x << 8
        for _ in range(8): c = (c << 1 ^ 0x1021 if c & 0x8000 else c << 1) & 0xffff
    return c

def i32(x, scale): return struct.pack(">i", int(x * scale))      # the firmware truncates toward zero
def can(id, cmd, data, reply=False): return Frame("can", data, cmd << 8 | id, reply)


def pack(id, host, send, payload):
    """Split a longer VESC command into CAN frames, as comm_can_send_buffer does (payload under 256 bytes)."""
    if len(payload) <= 6: return [can(id, SHORT, bytes((host, send)) + payload, True)]
    out = [can(id, FILL, bytes((i,)) + payload[i:i + 7]) for i in range(0, len(payload), 7)]
    return out + [can(id, PROCESS, bytes((host, send)) + struct.pack(">HH", len(payload), crc16(payload)), True)]


def status1(data):
    """Periodic CAN_PACKET_STATUS: electrical rpm, amperes in 0.1 A steps, duty."""
    r, i, d = struct.unpack(">ihh", data); return r, i / 10, d / 1000


class Vesc(Joint):
    caps = Caps("VESC", "can", frozenset((Mode.TORQUE, Mode.POSITION, Mode.VELOCITY)), "current", "setup", 0.01, True, False, False, True)

    def __init__(self, spec, need="light"):
        super().__init__(spec, need)
        # Reply pieces do not name their sender, so each drive answers to its own host address.
        self.host, self.poles, self.buf = spec.extra.get("host", 128 + spec.id), spec.extra["pole_pairs"], {}
        self.brushed = spec.extra.get("brushed", False)
        ends = [x for x in (spec.limits.lo, spec.limits.hi) if math.isfinite(x)]
        if any(not 5 <= math.degrees(self.shaft(x)) <= 355 for x in ends): raise Unsupported("joint limits must lie inside the one turn this adapter reads, 5 deg clear of its ends")

    def _start(self, mode):
        """The current limit is sent here and holds in every mode. The link timeout is not: this protocol gives it only through a full
        settings write, so the builder must set it in VESC Tool and name 'timeout set' in accept."""
        if "timeout set" not in self.spec.accept: raise Unsupported("VESC link timeout must be set in VESC Tool, then accepted")
        a = self.spec.limits.torque / self.spec.torque_per_amp
        return [can(self.spec.id, CONF_CURRENT, i32(-a, 1e3) + i32(a, 1e3)), can(self.spec.id, SET_CURRENT, i32(0, 1))]

    def _encode(self, c, now):
        if c.mode is Mode.TORQUE: f = can(self.spec.id, SET_CURRENT, i32(self.amps(c.torque), 1e3))
        elif c.mode is Mode.VELOCITY: f = can(self.spec.id, SET_RPM, i32(self.rate(c.velocity) * 30 / math.pi * self.poles, 1))
        else:
            d = math.degrees(self.shaft(c.position))
            if not 0 <= d < 360: raise Unsupported(f"VESC position is one turn, 0 to 360 deg; asked {d:.1f}")
            # SET_POS carries no speed, and the drive turns the shorter way round (foc_math.c, utils_angle_difference), so it is walked there
            f = can(self.spec.id, SET_POS, i32(math.degrees(self.shaft(self.ramp(c.position, now))), 1e6))
        return [f]

    def _off(self): return [can(self.spec.id, SET_CURRENT, i32(0, 1))]
    def poll(self): return pack(self.spec.id, self.host, 0, bytes((GET_SELECTIVE,)) + struct.pack(">I", MASK))

    def _decode(self, f, now):
        cmd, to = f.id >> 8 & 0xff, f.id & 0xff
        if to != self.host or cmd not in (FILL, PROCESS, SHORT): return None
        if cmd == FILL: self.buf[f.data[0]] = f.data[1:]; return None
        if cmd == SHORT: src, p = f.data[0], f.data[2:]
        else:
            src, _, n, crc = struct.unpack(">BBHH", f.data)
            p = b"".join(self.buf[k] for k in sorted(self.buf)); self.buf = {}
            if len(p) != n or crc16(p) != crc: raise BadFrame("VESC length or CRC")
        if src != self.spec.id: return None
        if len(p) < 5 or p[0] != GET_SELECTIVE or struct.unpack(">I", p[1:5])[0] != MASK: return None
        fmt = ">" + "".join(x[1] for x in FIELDS)
        if len(p) != 5 + struct.calcsize(fmt): raise BadFrame("VESC reply size")
        v = {n: x / s for (_, _, s, n), x in zip(FIELDS, struct.unpack(fmt, p[5:]))}
        raw = int(v["fault"])
        # On a brushed motor iq is meaningless and the motor current is positive when driving, so the sign of the
        # torque comes from the duty, the maker's own rule in mcpwm_get_tot_current_directional.
        i = self.spec.sign * ((v["imotor"] if v["duty"] > 0 else -v["imotor"]) if self.brushed else v["iq"])
        return State(now, self.joint(math.radians(v["pos"])), self.unrate(v["erpm"] / self.poles * math.pi / 30), i * self.spec.torque_per_amp, i,
                     v["volts"], v["temp"], FAULT[raw] if raw < len(FAULT) else Fault.UNKNOWN, raw)
