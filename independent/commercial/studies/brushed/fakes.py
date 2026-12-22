# SPDX-License-Identifier: MIT
"""Stand-in drives that read and answer real bytes, so one script can be run over all four. Our simulation,
written from the same documents as the adapters: it checks the plumbing, not the vendors' firmware."""
import math, struct
from .onejoint.core import Frame
from .onejoint import dynamixel_drive as dx, feetech_drive as ft, vesc_drive as vx

T = 2 * math.pi
FAST = 50.0      # rad/s: what a drive does when nobody gave it a speed limit


class Shaft:
    """Ideal drive shaft: J=0.01 kg.m2 plus drag. Position mode moves at a set speed."""
    def __init__(s): s.q = s.v = 0.0; s.mode = "off"; s.goal = s.vmax = s.tau = 0.0; s.temp = 30.0; s.t = 0.0; s.heard = 0.0; s.hot = False; s.push = 0.0; s.most = math.inf      # most: torque it would reach if held still
    def step(s, dt):
        s.t += dt; s.guard(); p = s.push if s.mode == "torque" else 0.0; s.tau_out = p
        if s.mode == "pos": e = s.goal - s.q; s.v = max(-s.vmax, min(s.vmax, e / dt))
        elif s.mode == "vel": s.v = s.goal
        elif s.mode == "torque": s.v += dt * (p - 0.02 * s.v) / 0.01
        else: s.v *= 0.9
        s.q += s.v * dt
    def guard(s): pass


class FakeMoteus(Shaft):
    """Decodes sub-frames by docs/protocol/can.md. Default 0.1 s command timeout (mode 11)."""
    def __init__(s, id): super().__init__(); s.id = id; s.m = 0; s.dog = 0.1
    def guard(s):
        if s.m == 10 and s.t - s.heard > s.dog: s.m, s.mode = 11, "off"
    def feed(s, f):
        d, i, w, ask = f.data, 0, {}, []; assert f.bus == "canfd" and f.id & 0x7f == s.id
        while i < len(d):
            k = d[i]; i += 1
            if k == 0x50: continue
            n = k & 3
            if not n: n = d[i]; i += 1
            r = d[i]; i += 1; kind = k & 0x1c; size, fmt = {0: (1, "b"), 4: (2, "h"), 8: (4, "i"), 12: (4, "f")}[kind & 0xc]
            for j in range(n):
                if kind & 0x10: ask.append((r + j, fmt))
                else: w[r + j] = struct.unpack_from("<" + fmt, d, i)[0]; i += size
        if 0 in w:
            s.m = w[0]; s.heard = s.t
            if s.m == 10:
                kp, pos, ff, cap = w.get(0x23, 1), w.get(0x20, math.nan), w.get(0x22, 0), w.get(0x25, math.inf); s.dog = w.get(0x27, 0.1); s.most = cap
                if kp == 0: s.mode, s.push = "torque", max(-cap, min(cap, ff))
                elif math.isnan(pos): s.mode, s.goal = "vel", w.get(0x21, 0) * T
                else: s.mode, s.goal, s.vmax = "pos", pos * T, w.get(0x28, FAST / T) * T
            else: s.mode = "off"
        if s.hot: s.m, s.mode = 1, "off"
        val = {0: s.m, 1: s.q / T, 2: s.v / T, 3: s.push if s.mode == "torque" else 0, 4: 0.0, 13: 24.0, 14: s.temp, 15: 38 if s.hot else 0}
        out = b"".join(bytes((0x20 | {"b": 0, "h": 4, "i": 8, "f": 12}[fm] | 1, r)) + struct.pack("<" + fm, int(val.get(r, 0)) if fm != "f" else val.get(r, 0.0)) for r, fm in ask)
        return [Frame("canfd", out, s.id << 8)] if out else []


class FakeVesc(Shaft):
    """Link timeout releases the motor, 0.5 s as shipped (comm_can.md). Position goes the shorter way round (foc_math.c)."""
    def __init__(s, id, poles, kt, dog=0.5): super().__init__(); s.id, s.poles, s.kt, s.cap, s.dog = id, poles, kt, 60.0, dog; s.most = 60 * kt
    def guard(s):
        if s.t - s.heard > s.dog: s.mode = "off"
    def feed(s, f):
        cmd, d = f.id >> 8 & 255, f.data; assert f.bus == "can" and len(d) <= 8
        num = lambda sc: struct.unpack(">i", d[:4])[0] / sc
        if cmd in (1, 3, 4): s.heard = s.t
        if cmd == 1: i = num(1e3); s.mode, s.push = ("off", 0.0) if abs(i) < 0.05 else ("torque", max(-s.cap, min(s.cap, i)) * s.kt)
        elif cmd == 3: s.mode, s.goal = "vel", num(1) / s.poles * math.pi / 30
        elif cmd == 4: s.mode, s.goal, s.vmax = "pos", s.q + math.remainder(math.radians(num(1e6)) - s.q, T), FAST
        elif cmd == 21: s.cap = struct.unpack(">ii", d)[1] / 1e3; s.most = s.cap * s.kt
        if s.hot: s.mode = "off"
        if cmd != vx.SHORT: return []
        assert d[2] == vx.GET_SELECTIVE
        i = s.push / s.kt if s.mode == "torque" else 0.0
        val = dict(temp=s.temp, imotor=abs(i), iq=i, duty=0.1, erpm=s.v * 30 / math.pi * s.poles, volts=24.0, fault=5 if s.hot else 0, pos=math.degrees(s.q) % 360)
        p = d[2:7] + b"".join(struct.pack(">" + c, int(val[n] * k)) for _, c, k, n in vx.FIELDS)
        return vx.pack(d[0], s.id, 1, p)


class FakeDynamixel(Shaft):
    def __init__(s, id, kt): super().__init__(); s.id, s.kt = id, kt; s.r = bytearray(256); s.r[11] = 3; s.r[100:102] = b"\x75\x03"
    def guard(s):
        w = s.r[98]
        if 0 < w < 128 and s.t - s.heard > w * 0.02: s.r[98], s.mode, s.v = 0xff, "off", 0.0
    def feed(s, f):
        id, inst, b = dx.unpack(f.data); s.heard = s.t; a = struct.unpack("<H", b[:2])[0]; err = 0; out = b""; r = s.r
        g = lambda ad, c: struct.unpack_from("<" + c, r, ad)[0]
        if inst == dx.WRITE:
            if a == 11 and r[64]: err = 7
            elif r[98] == 0xff and a in range(100, 120): err = 4          # goals read-only after a link timeout: Data Range Error
            else:
                r[a:a + len(b) - 2] = b[2:]
                if a == 11: r[100:102] = b"\x75\x03"          # a mode change resets Goal PWM to its limit
                on = r[64] and not s.hot
                s.mode = {0: "torque", 1: "vel", 5: "pos"}.get(r[11], "off") if on else "off"
                s.push = g(102, "h") / 1000 * s.kt; s.most = g(100, "h") / 885 * 0.60
                if r[11] == 1: s.goal = g(104, "i") * dx.RPM
                else: s.goal, s.vmax = (g(116, "i") - 2048) * dx.TICK, FAST      # the worse reading of the manual: profile velocity ignored in mode 5
        else:
            r[70] = 4 if s.hot else 0
            struct.pack_into("<hii", r, 126, round(s.push / s.kt * 1000) if s.mode == "torque" else 0, round(s.v / dx.RPM), round(s.q / dx.TICK) + 2048)
            struct.pack_into("<HB", r, 144, 50, int(s.temp)); n = struct.unpack("<H", b[2:4])[0]; out = bytes(r[a:a + n])
        return [Frame("uart", dx.packet(id, dx.STATUS, bytes((err | (0x80 if s.hot else 0),)) + out))]


class FakeFeetech(Shaft):
    """No link timeout is documented for this servo, so none is modelled."""
    def __init__(s, id, phase=4): super().__init__(); s.id = id; s.r = bytearray(128); s.r[18] = phase; s.r[48:50] = b"\xe8\x03"
    def feed(s, f):
        id, inst, b = ft.unpack(f.data); a, r = b[0], s.r; g = lambda ad: struct.unpack_from("<H", r, ad)[0]; unit = (0.0146 if r[18] & 4 else 0.732) * math.pi / 30
        if inst == ft.WRITE:
            r[a:a + len(b) - 1] = b[1:]; s.mode = {0: "pos", 1: "vel"}.get(r[33], "off") if r[40] and not s.hot else "off"
            s.most = g(48) / 1000 * 2.94
            if r[33] == 1: s.goal = ft.signed(g(46), 15) * unit if g(46) or not r[18] & 8 else FAST      # bit 3: speed 0 means full speed
            else: s.goal, s.vmax = (ft.signed(g(42), 15) - 2048) * ft.TICK, g(46) * unit
            out = b""
        else:
            r[56:71] = struct.pack("<HHHBBBBBHH", ft.tosign(round(s.q / ft.TICK) + 2048, 15), ft.tosign(round(s.v / unit), 15), 0, 120, int(s.temp), 0, 4 if s.hot else 0, 0, 0, 0)
            out = bytes(r[a:a + b[1]])
        body = bytes((id, len(out) + 2, 0)) + out
        return [Frame("uart", b"\xff\xff" + body + bytes((~sum(body) & 255,)))]
