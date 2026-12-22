# SPDX-License-Identifier: MIT
"""Feetech / Waveshare ST3215 bus servo. Layout from the Waveshare protocol and memory-table pages (2026-12-21),
sign rule and addresses checked against the maker's FTServo_Python at 9e6e342f."""
import math, struct
from .core import *

READ, WRITE = 2, 3
MODE, PHASE, TORQUE_ON, ACC, TORQUE_LIMIT, PRESENT = 33, 18, 40, 41, 48, 56
TICK = 2 * math.pi / 4096


def packet(id, inst, params=b""):
    b = bytes((id, len(params) + 2, inst)) + params
    return b"\xff\xff" + b + bytes((~sum(b) & 0xff,))

def unpack(p):
    if len(p) < 6 or p[:2] != b"\xff\xff": raise BadFrame("header")
    if p[3] != len(p) - 4: raise BadFrame("length")
    if p[-1] != ~sum(p[2:-1]) & 0xff: raise BadFrame("checksum")
    return p[2], p[4], p[5:-1]

def signed(x, bit): return -(x & (1 << bit) - 1) if x >> bit & 1 else x
def tosign(x, bit): return -x | 1 << bit if x < 0 else x


class Feetech(Joint):
    """torque_per_amp is used only to report an estimate. The ceiling is a share of full motor voltage."""
    caps = Caps("Feetech ST3215", "uart", frozenset((Mode.POSITION, Mode.VELOCITY)), "duty", "none", 0.0065, False, False, False, True)

    def __init__(self, spec, need="light"):
        super().__init__(spec, need)
        self.stall, self.unit, self.zero_is_max = spec.extra["stall_torque"], None, True

    def _w(self, addr, data): return Frame("uart", packet(self.spec.id, WRITE, bytes((addr,)) + data), reply=True)
    def identify(self): return [Frame("uart", packet(self.spec.id, READ, bytes((PHASE, 1))), reply=True)]

    def _start(self, mode):
        if self.unit is None: raise Unsupported("send identify() first: the speed unit is a setting, 0.732 or 0.0146 rpm")
        if not self._speed(): raise Unsupported("velocity limit is below one speed step")
        if mode is Mode.VELOCITY and self.zero_is_max: raise Unsupported("this servo is set so that speed 0 means full speed; clear bit 3 of register 18")
        share = min(1000, math.floor(1000 * self.spec.limits.torque / self.stall))
        return [self._w(TORQUE_ON, b"\0"), self._w(MODE, bytes(({Mode.POSITION: 0, Mode.VELOCITY: 1}[mode],))),
                self._w(TORQUE_LIMIT, struct.pack("<H", share)),
                *(self._encode(self.here(), self.last.time) if mode is Mode.POSITION else ()), self._w(TORQUE_ON, b"\1")]

    def _speed(self): return math.floor(self.spec.limits.velocity * self.spec.gear / self.unit)

    def _encode(self, c, now):
        rate = lambda v: tosign(max(-32767, min(32767, round(self.rate(v) / self.unit))), 15)
        p = round(self.shaft(c.position) / TICK) + 2048
        if c.mode is Mode.POSITION and not 0 <= p <= 4095: raise Unsupported("outside the servo's one-turn default range")
        v = rate(c.velocity) if c.mode is Mode.VELOCITY else self._speed()
        return [self._w(ACC, struct.pack("<BHHH", 0, 0 if c.mode is Mode.VELOCITY else tosign(p, 15), 0, v))]

    def _off(self): return [self._w(TORQUE_ON, b"\0")]
    def poll(self): return [Frame("uart", packet(self.spec.id, READ, bytes((PRESENT, 15))), reply=True)]

    def _decode(self, f, now):
        id, err, d = unpack(f.data)
        if id != self.spec.id: return None
        if len(d) == 1: self.unit, self.zero_is_max = (0.0146 if d[0] & 4 else 0.732) * math.pi / 30, bool(d[0] & 8); return None
        if len(d) != 15: return None
        p, v, load, volts, temp, _, bits, _, _, i = struct.unpack("<HHHBBBBBHH", d); s = self.spec
        fault = (Fault.OVERTEMP if bits & 4 else Fault.OVERCURRENT if bits & 8 else Fault.OVERLOAD if bits & 32 else Fault.ENCODER if bits & 2
                 else Fault.VOLTAGE if bits & 1 else Fault.UNKNOWN if bits else Fault.NONE)
        amps = s.sign * signed(i, 15) * 0.0065
        return State(now, self.joint((signed(p, 15) - 2048) * TICK), None if self.unit is None else self.unrate(signed(v, 15) * self.unit),
                     amps * s.torque_per_amp, amps, volts / 10, float(temp), fault, bits)
