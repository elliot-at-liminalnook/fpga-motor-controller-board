"""A small open message layout for a joint drive on ordinary CAN (8 bytes a message). OURS. SPDX-License-Identifier: MIT

The interface to scripts is drivers.py. A drive may use any messages it likes behind it. This is one layout that carries everything
the interface asks for, for a drive whose own messages do not, or for a board of your own. Big-endian. Motor side, SI.

    id = kind * 256 + drive number                                                   step          range
    0x70 command   angle i24, flags u8, speed i16, extra torque i16                  2e-5 rad, 0.02 rad/s, 1e-4 N.m      +-168 rad, 655 rad/s, 3.3 N.m
    0x71 hold      stiffness u16, damping u16, torque limit u16, expiry u16          1e-3 N.m/rad, 2e-5 N.m.s/rad, 1e-4 N.m, 1 ms
    0x72 answer    angle i24, flags u8, speed i16, torque i16                        as command. One for every command or question
    0x73 slow      current i16, supply i16, temperature i16, 0, raw fault u8         0.01 A, 0.01 V, 0.1 degC. With every tenth answer

    flags in a command: bits 0-1 mark, bits 2-3: 0 stop, 1 hold, 2 only asking
    flags in an answer: bits 0-1 the mark of the message it answers, bits 2-3: 0 off, 1 holding, 2 expired, 3 fault
Rules: a stop clears an expiry or a fault, nothing else does. Between commands the target runs on at the commanded speed until the expiry."""
import math, struct
COMMAND, HOLD, ANSWER, SLOW = 0x70, 0x71, 0x72, 0x73
STOP, HOLDING, ASK = 0, 1, 2
OFF, ON, EXPIRED, FAULT = 0, 1, 2, 3


def _cap(x, most): return max(-most, min(most, round(x)))


def command(mode, mark, pos=0., vel=0., ff=0.): return _cap(pos / 2e-5, 0x7fffff).to_bytes(3, "big", signed=True) + bytes([mark | mode << 2]) + struct.pack(">hh", _cap(vel / .02, 32767), _cap(ff / 1e-4, 32767))
def hold(k, d, most, expiry_s): return struct.pack(">HHHH", *(max(0, min(65535, round(x))) for x in (k / 1e-3, d / 2e-5, most / 1e-4, expiry_s / 1e-3)))
def answer(mark, state, pos, vel, torque): return command(state, mark, pos, vel, torque)
def slow(iq, volts, temp, fault): return struct.pack(">hhhBB", _cap(iq * 100, 32767), _cap(volts * 100, 32767), _cap(temp * 10, 32767), 0, fault)


def read(kind, d):
    """-> dictionary in SI."""
    if len(d) != 8: raise ValueError("not 8 bytes")
    if kind in (COMMAND, ANSWER):
        v, t = struct.unpack(">hh", d[4:]); return dict(pos=int.from_bytes(d[:3], "big", signed=True) * 2e-5, mark=d[3] & 3, mode=d[3] >> 2 & 3, vel=v * .02, ff=t * 1e-4)
    if kind == HOLD: k, b, m, e = struct.unpack(">HHHH", d); return dict(k=k * 1e-3, d=b * 2e-5, most=m * 1e-4, expiry_s=e * 1e-3)
    if kind == SLOW: i, v, h, _, f = struct.unpack(">hhhBB", d); return dict(iq=i * .01, volts=v * .01, temp=h * .1, fault=f)
    raise ValueError(f"kind 0x{kind:x}")
