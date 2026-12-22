# SPDX-License-Identifier: MIT
"""Dynamixel Protocol 2.0, X-series control table (XL330-M288-T e-Manual page, read 2026-12-21).
That page says the XL330 measures current at its supply input, not in the motor. So no torque is reported, torque mode has to be
accepted by name, and the torque ceiling is Goal PWM(100), a share of full voltage that acts in every mode."""
import math, struct
from .core import *

READ, WRITE, STATUS = 2, 3, 0x55
MODE, HW_ERROR, TORQUE_ON, WATCHDOG, PWM, GOAL, PRESENT = 11, 70, 64, 98, 100, 102, 126
TICK, RPM = 2 * math.pi / 4096, 0.229 * math.pi / 30
OPERATING = {Mode.TORQUE: 0, Mode.VELOCITY: 1, Mode.POSITION: 5}   # 5 is position with a current ceiling


def crc16(b):
    c = 0
    for x in b:
        c ^= x << 8
        for _ in range(8): c = (c << 1 ^ 0x8005 if c & 0x8000 else c << 1) & 0xffff
    return c

def packet(id, inst, params=b""):
    body = bytes((inst,)) + params
    body = body.replace(b"\xff\xff\xfd", b"\xff\xff\xfd\xfd")       # byte stuffing
    p = b"\xff\xff\xfd\x00" + bytes((id,)) + struct.pack("<H", len(body) + 2) + body
    return p + struct.pack("<H", crc16(p))

def unpack(p):
    if len(p) < 10 or p[:4] != b"\xff\xff\xfd\x00": raise BadFrame("header")
    if struct.unpack("<H", p[5:7])[0] != len(p) - 7: raise BadFrame("length")
    if struct.unpack("<H", p[-2:])[0] != crc16(p[:-2]): raise BadFrame("CRC")
    b = p[7:-2].replace(b"\xff\xff\xfd\xfd", b"\xff\xff\xfd")
    return p[4], b[0], b[1:]

def read(id, addr, n): return packet(id, READ, struct.pack("<HH", addr, n))
def write(id, addr, data): return packet(id, WRITE, struct.pack("<H", addr) + data)


class Dynamixel(Joint):
    caps = Caps("Dynamixel XL330", "uart", frozenset((Mode.TORQUE, Mode.POSITION, Mode.VELOCITY)), "duty", "setup", 0.001, False, True, False, True,
                unheld=((Mode.TORQUE, "torque accuracy"),))

    def __init__(self, spec, need="light"):
        super().__init__(spec, need)
        if spec.limits.timeout < 0.020: raise Unsupported("the shortest link timeout is 20 ms")
        self.speed = math.floor(spec.limits.velocity * spec.gear / RPM)
        if not self.speed: raise Unsupported("velocity limit is below one speed step, and zero means no limit")
        self.cap = spec.extra.get("current_limit", 1.75)
        self.share = min(885, math.floor(885 * spec.limits.torque / spec.extra.get("stall_torque", 0.60)))      # 0.60 N.m at 6 V, the highest listed

    def _w(self, addr, data): return Frame("uart", write(self.spec.id, addr, data), reply=True)
    def _ma(self, tau): return round(max(-self.cap, min(self.cap, self.amps(tau))) * 1000)

    def _start(self, mode):
        """Mode lives in memory that is locked while torque is on, so torque goes off first."""
        t = min(127, math.floor(self.spec.limits.timeout / 0.020))      # never longer than asked
        return [self._w(TORQUE_ON, b"\0"), self._w(MODE, bytes((OPERATING[mode],))), self._w(WATCHDOG, b"\0"),
                self._w(PWM, struct.pack("<h", self.share)),      # after the mode, which resets it
                *(self._encode(self.here(), self.last.time) if mode is Mode.POSITION else ()), self._w(TORQUE_ON, b"\1"), self._w(WATCHDOG, bytes((t,)))]

    def _encode(self, c, now):
        if c.mode is Mode.TORQUE: return [self._w(GOAL, struct.pack("<h", self._ma(c.torque)))]
        if c.mode is Mode.VELOCITY: return [self._w(GOAL + 2, struct.pack("<i", round(self.rate(c.velocity) / RPM)))]
        # goal current, goal velocity, profile acceleration, profile velocity, goal position in one write
        # The manual contradicts itself on whether profile velocity acts in mode 5, so the target is also walked there.
        p = round(self.shaft(self.ramp(c.position, now)) / TICK) + 2048; i = abs(self._ma(self.spec.limits.torque))
        return [self._w(GOAL, struct.pack("<hiiii", i, 0, 0, self.speed, p))]

    def _off(self): return [self._w(TORQUE_ON, b"\0")]
    def poll(self): return [Frame("uart", read(self.spec.id, HW_ERROR, 1), reply=True), Frame("uart", read(self.spec.id, WATCHDOG, 1), reply=True),
                            Frame("uart", read(self.spec.id, PRESENT, 21), reply=True)]

    def _decode(self, f, now):
        id, inst, b = unpack(f.data)
        if id != self.spec.id or inst != STATUS: return None
        err, d = b[0], b[1:]
        if err & 0x7f: raise BadFrame(f"drive refused the packet, error {err & 0x7f}")
        if len(d) == 1:                                            # the two one-byte reads arrive in the order polled
            self.ones = getattr(self, "ones", []) + [d[0]]; return None
        if len(d) != 21: return None
        ones, self.ones = getattr(self, "ones", []), []
        i, v, p = struct.unpack("<hii", d[:10]); volts, temp = struct.unpack("<hB", d[18:21]); s = self.spec
        if len(ones) != 2: fault = Fault.UNKNOWN if not err & 0x80 else Fault.OVERLOAD; hw = None
        else:
            hw, dog = ones
            fault = (Fault.OVERTEMP if hw & 4 else Fault.DRIVER if hw & 16 else Fault.OVERLOAD if hw & 32 else Fault.VOLTAGE if hw & 1
                     else Fault.UNKNOWN if hw else Fault.TIMEOUT if dog == 0xff else Fault.NONE)
        amps = s.sign * i / 1000
        return State(now, self.joint((p - 2048) * TICK), self.unrate(v * RPM), None, amps, volts / 10, float(temp), fault, hw)
