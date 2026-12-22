"""Writes the [conf] settings of joints.toml into a drive, reads every one back and refuses a mismatch. SPDX-License-Identifier: MIT

Uses the maker's text channel inside ordinary CAN FD frames, built by the maker's library, over any Link (interface/live.py).
The settings live in the drive's working memory: they are gone after a power cut, and so is any mistake. This file has no
'save' on purpose. Checked against the maker's real firmware in our processor model, never against a drive."""
import math
from ..interface.core import Frame
from ..interface.drive import library, pad


class Mismatch(Exception): "The drive does not hold what the file asks for. Do not switch it on."


class Text:
    """One drive's text channel. Lines go out in pieces of at most 48 bytes; answers are collected by asking."""
    def __init__(self, link, id, port=0, step=.001): self.l, self.id, self.port, self.step, self.m = link, id, port, step, library(); self.c = self.m.Controller(id=id); self.buf = b""
    def _send(self, cmd, reply): self.l.send([Frame("canfd", pad(cmd.data), self.id | (0x8000 if reply else 0), reply, self.port)])

    def say(self, line, wait=.2):
        """Send one line, return the first line that comes back."""
        d = line.encode("ascii") + b"\n"; self.buf = b""
        for i in range(0, len(d), 48): self._send(self.c.make_diagnostic_write(data=d[i:i + 48], channel=1), False)
        end = self.l.now() + wait
        while b"\n" not in self.buf:
            if self.l.now() > end: raise Mismatch(f"drive {self.id}: no answer to '{line}' within {wait} s")
            self._send(self.c.make_diagnostic_read(max_length=48, channel=1), True); self.l.wait_until(self.l.now() + self.step)
            for _, f in self.l.poll():
                if f.port == self.port and f.id >> 8 & 0x7f == self.id: self.buf += self.m.moteus.parse_diagnostic_message(f, 1) or b""
        return self.buf.split(b"\n")[0].strip().decode("ascii", "replace")


def same(a, b): return math.isfinite(a) and abs(a - b) <= 1e-6 + 2e-6 * abs(b)                  # the drive prints 6 decimals


def read(t, names):
    out = {}
    for k in names:
        a = t.say(f"conf get {k}")
        try: out[k] = float(a)
        except ValueError: raise Mismatch(f"{k}: the drive answered '{a}'")
    return out


def apply(link, joint, also=None):
    """Switch the drive off, write, read back twice. -> {name: value the drive reports}. Raises Mismatch, and leaves the drive off."""
    t = Text(link, joint["id"], joint.get("bus", 0)); want = {**joint["conf"], **(also or {})}
    for k, v in want.items():
        if any(c.isspace() for c in k) or not math.isfinite(v): raise Mismatch(f"'{k}' = {v}: not a setting name and a number")
    a = t.say("d stop")
    if a != "OK": raise Mismatch(f"drive {joint['id']} did not accept 'stop': {a}")
    for k, v in want.items():
        a = t.say(f"conf set {k} {v:.9g}")
        if a != "OK": raise Mismatch(f"{k}: the drive answered '{a}'. Is the name right for this firmware?")
    got = read(t, want); bad = {k: (want[k], got[k]) for k in want if not same(got[k], want[k])}              # read after ALL writes: one setting may change another
    if bad: raise Mismatch("; ".join(f"{k}: asked {a:g}, drive holds {b:g}" for k, (a, b) in bad.items()))
    return got
