"""The drive's side of the frames, for simulated drives that are not running the maker's firmware. SPDX-License-Identifier: MIT

Layout from vendor/moteus/docs/protocol/can.md and registers.md, then compared byte for byte with the real firmware's replies
(tests/test_openstack_interface_drives.py). Only what our own host sends is understood. Anything else raises BadFrame."""
import math, struct
from .core import BadFrame
from .drive import pad

T = 2 * math.pi
SIZE = {0: "b", 4: "h", 8: "i", 12: "f"}
WRITES = {0x00: "mode", 0x20: "pos", 0x21: "vel", 0x22: "ff", 0x23: "kp", 0x24: "kd", 0x25: "max", 0x27: "timeout", 0x28: "vlim", 0x29: "alim", 0x2b: "ilimit"}
READS = {0: "mode", 1: "pos", 2: "vel", 3: "torque", 4: "iq", 0xb: "done", 0xc: "home", 0xd: "volts", 0xe: "temp", 0xf: "fault"}


def decode(d):
    """-> (what was written, by name, in the maker's units; what was asked for: [(type, first register, count, long form)])"""
    w, ask, i = {}, [], 0
    try:
        while i < len(d):
            k = d[i]; i += 1
            if k == 0x50: continue                                                      # filler
            if k & 0xf0 not in (0x00, 0x10): raise BadFrame(f"subframe 0x{k:02x} is not one our host sends")
            n, long = k & 3, not k & 3
            if long: n = d[i]; i += 1
            r = d[i]; i += 1; f = SIZE[k & 0xc]
            for x in range(r, r + n):
                if x not in (READS if k & 0x10 else WRITES): raise BadFrame(f"register 0x{x:03x} is outside the set we answer")
            if k & 0x10:
                if f != ("f" if r in (1, 0xd) else "b"): raise BadFrame("only float32 values and int8 states are answered")
                ask.append((k & 0xc, r, n, long)); continue
            for x in range(r, r + n):
                v = struct.unpack_from("<" + f, d, i)[0]; i += struct.calcsize(f)
                if f != ("b" if x == 0 else "f"): raise BadFrame("commands must be float32")
                w[WRITES[x]] = v
    except (IndexError, struct.error): raise BadFrame("frame ends early")
    return w, ask


def encode(ask, v):
    out = b""
    for t, r, n, long in ask:
        out += bytes((0x20 | t, n, r) if long else (0x20 | t | n, r)) + b"".join(struct.pack("<" + SIZE[t], v[READS[x]] if t == 12 else int(v[READS[x]])) for x in range(r, r + n))
    return pad(out)


class Regs:
    """Adds push() and pop() to a simulated drive that offers command() and report() (SPEC 4.3).
    reply_s: request to reply. act_s: request to the drive's next control step seeing it. Both from the emulator, see twin.py."""
    def __init__(self, part, joints, reply_s, act_s):
        self.part, self.js, self.reply_s, self.act_s, self.due = part, joints, reply_s, act_s, []
        self.fault, self.truth, self.close = part.fault, part.truth, part.close
    def push(self, j, t, id, data):
        if id & 0x7f != self.js[j]["id"]: return
        w, ask = decode(data)
        if w:
            m = w.get("mode")
            if m == 0: c = dict(mode="stop")
            elif m == 10:
                if "pos" not in w: raise BadFrame("a position command without a position")
                lim = w.get("timeout", 0.) or .1; own = self.js[j]["limits"]["timeout_s"]; lim = own if abs(lim - own) < 1e-6 else lim      # undo float32 rounding
                c = dict(mode="position", pos_rad=w["pos"] * T, vel_rad_s=w.get("vel", 0.) * T, ff_nm=w.get("ff", 0.), kp_scale=w.get("kp", 1.), kd_scale=w.get("kd", 1.), max_torque_nm=w.get("max", math.nan), timeout_s=lim)
                if w.get("vlim", 0.) >= 0 or w.get("alim", 0.) >= 0: raise BadFrame("the drive's own trajectory limits are not modelled; send -1 (SPEC 4.5)")
            else: raise BadFrame(f"mode {m} is not one our host sends")
            self.part.command(j, t + self.act_s[j], c)
        if ask and id & 0x8000: self.due.append((t + self.reply_s[j], j, id >> 8 & 0x7f, ask))
    def advance(self, t_end, q, qd, tau): self.now = t_end; self.part.advance(t_end, q, qd, tau)
    def pop(self):
        out, keep = [], []
        for x in self.due:
            if x[0] > self.now + 1e-12: keep.append(x); continue
            t, j, host, ask = x; r = self.part.report(j)
            if r is None: continue                                                      # a hung or unpowered drive says nothing
            v = dict(mode=r["mode"], pos=r["pos_rad"] / T, vel=r["vel_rad_s"] / T, torque=r["torque_nm"], iq=r["iq_a"], done=0, home=1, volts=r["bus_v"], temp=r["fet_c"], fault=r["fault"])
            out.append((t, j, self.js[j]["id"] << 8 | host, encode(ask, v)))
        self.due = keep; return [(j, t, i, d) for t, j, i, d in out]
