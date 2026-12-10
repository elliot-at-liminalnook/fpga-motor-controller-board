#!/usr/bin/env python3
"""fpga/can/can_fd.v (the CAN FD controller) against the CAN rules, frame by frame and clock by clock.

Run:  python3 fpga/dual/tests/test_can_fd.py            (1 to 2 minutes; exit 0 = all pass, 1 = a FAIL, 2 = not run)
      python3 fpga/dual/tests/test_can_fd.py --only tx_no_ack --seed 7     one property, another seed
      python3 fpga/dual/tests/test_can_fd.py --rtl /path/to/can_fd.v      another copy of the controller
      python3 fpga/dual/tests/test_can_fd.py --no-planted                 skip the planted faults and the proposed fix

How it works. Verilator turns can_fd.v into a program (can_fd_harness.cpp is its main loop) holding two copies of
the controller, "node 0" and "node 1", on one bus with a "tester". This script is the tester: it plays frames onto
the bus, acknowledges, holds the bus, or shows one node a level that is not the bus's, and it reads back every
change of each node's can_tx, every tx_done, rx_valid and error pulse, and every change of the error counters.

Terms. Dominant = 0, recessive = 1; dominant wins on the bus. A "bit time" is 36 clocks at the slow rate and 18 at
the fast one (the controller's defaults: 1 and 2 Mbit/s from 36 MHz). A "stuff bit" is the opposite bit a sender
adds after five equal bits. The "ACK slot" is the one bit a receiver pulls dominant to say the frame was good.
An "error flag" is six dominant bits a node sends when it sees a rule broken ("active"); a node whose error
counters have passed 127 is "error passive" and sends six recessive bits instead. After a flag come eight
recessive bits (the "error delimiter") and three more (the "intermission") before the next frame.
TEC and REC are the transmit and receive error counters. At TEC 256 a node is "bus-off" and must stay silent.

Where the expected answers come from.
  * The bits of a good frame: fpga/can/canfd_ref.py, the encoder that reproduces 270 frames recorded from a
    commercial interface (fpga/can/reference_check.py). This script has its own encoder only so that it knows which
    bit is which (stuff bit, CRC bit, ...) and can spoil one; every good frame it builds is compared with
    canfd_ref's, and the script stops if they differ.
  * The error rules (what counts as an error, when the flag starts, how the counters move, passive, bus-off,
    recovery, the suspended transmission, the overload conditions, joining a busy bus): the fault confinement rules
    of the CAN specification (Bosch CAN 2.0 part B sections 6 to 8, carried into ISO 11898-1), WRITTEN FROM MEMORY. Neither
    text was read for this test: ISO 11898-1 is not free and nothing was downloaded. canfd_ref.py holds no error
    rules at all. Each rule is stated beside its check, by hand, with the number it leads to.

Every property has at least one planted fault: a copy of can_fd.v with one line changed, which the named check
must FAIL on. Lines the real controller fails have no planted fault (they already show they can fail). For those
the opposite is shown instead: can_fd_proposed_fix.patch (beside this file; a PROPOSAL, not applied to fpga/can) is
put on a copy of can_fd.v, and every line must PASS on that copy. So each failing line is seen both to fail and to
pass. If the patch no longer fits can_fd.v (because can_fd.v was changed), that part says so and is left out.

Not covered: a second clock (both nodes and the tester share one clock, and the bus has no delay; the 0.3 % slow
clock and real edges are in fpga/can/check.py and reference_check.py); other bit timings than the defaults; frames
with 29-bit identifiers and classic CAN frames (the controller skips them by design); transmitter delay
compensation; overload frames beyond the two conditions checked; the two exceptions to "a sender adds 8" other
than the missing-ACK one; the sender's count of dominant bits after its own flag; bit errors inside an error flag;
a node let out of reset inside a frame at the slow rate only, or inside the last 15 slow bit times of a frame.
The planted faults are tried against the controller as it is; lines that only the patched copy passes (bus-off
recovery, the suspended transmission, the receive counter's + 8 rules, joining) have no planted fault of their own.
"""
import argparse
import concurrent.futures
import os
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RTL = ROOT / "fpga/can/can_fd.v"
sys.path.insert(0, str(ROOT / "fpga/can"))
import canfd_ref  # noqa: E402

V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
NBT, NSP, DBT, DSP = 36, 29, 18, 13
WIDTH = {"n": NBT, "d": DBT, "up": NSP + (DBT - DSP), "down": DSP + (NBT - NSP)}
LEN = [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64]
LATE = 4          # a node answering the tester may be this many clocks behind it (2 input flip-flops, 1 to see the
                  # edge, 1 output flip-flop); measured: 1. A node sending by itself is checked to the clock.
FLAG = 6 * NBT


# ---------------------------------------------------------------- the simulation
class Sim:
    def __init__(self, exe):
        self.p = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.T = [[(0, 1)], [(0, 1)]]           # can_tx changes: (cycle, level)
        self.D, self.V, self.E = [[], []], [[], []], [[], []]
        self.C = [[(0, 0, 0, 0, 0)], [(0, 0, 0, 0, 0)]]   # (cycle, tec, rec, passive, busoff)
        self.now = 4
        self.grid = 6                           # frames from the tester start a whole number of bit times from here

    def cmd(self, s):
        self.p.stdin.write(s + "\n"); self.p.stdin.flush()
        out = []
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("the simulation stopped")
            line = line.strip()
            if line == ".":
                return out
            out.append(line)

    def run(self, n, stop=0):
        reason = 0
        if n <= 0:
            return 0
        for line in self.cmd(f"r {n} {stop}"):
            f = line.split()
            if f[0] == "R":
                self.now, reason = int(f[1]), int(f[2]); continue
            i, c = int(f[1]), int(f[2])
            if f[0] == "T": self.T[i].append((c, int(f[3])))
            elif f[0] == "D": self.D[i].append(c)
            elif f[0] == "V": self.V[i].append((c, int(f[3]), int(f[4])))
            elif f[0] == "E": self.E[i].append(c)
            elif f[0] == "C": self.C[i].append((c, int(f[3]), int(f[4]), int(f[5]), int(f[6])))
        return reason

    def run_to(self, t, stop=0): return self.run(t - self.now, stop)
    def rst(self, i, v): self.cmd(f"s {i} {v}")

    def write(self, i, data):
        if data:
            self.cmd(f"w {i} 0 " + " ".join("%02x" % b for b in data)); self.now += len(data)

    def req(self, i, fr): self.cmd(f"q {i} {fr.ident} {fr.dlc} {fr.brs}")

    def play(self, t0, levels):
        assert t0 >= self.now, (t0, self.now)
        runs = []
        for lv in levels:
            if runs and runs[-1][0] == lv: runs[-1][1] += 1
            else: runs.append([lv, 1])
        self.cmd(f"p {t0} " + " ".join(f"{a} {b}" for a, b in runs))

    def ovr(self, mask, t0, n, lvl):
        assert t0 >= self.now
        self.cmd(f"o {mask} {t0} {n} {lvl}")

    def read(self, i, n):
        if n == 0:
            return []
        r = self.cmd(f"d {i} {n}"); self.now += n
        return [int(x, 16) for x in r[0].split()[1:]]

    def cnt(self, i): return self.C[i][-1][1:]
    def tec(self, i=0): return self.C[i][-1][1]
    def rec(self, i=0): return self.C[i][-1][2]
    def passive(self, i=0): return self.C[i][-1][3]
    def busoff(self, i=0): return self.C[i][-1][4]

    def trans(self, i, a, b):
        """node i's can_tx over cycles a .. b-1 as [(a, level at a), (cycle, new level), ...]"""
        lvl, out = 1, []
        for c, lv in self.T[i]:
            if c <= a: lvl = lv
            elif c < b: out.append((c, lv))
        return [(a, lvl)] + out

    def dominant(self, i, a, b):
        """the stretches of cycles in a .. b-1 where node i drives dominant: [(start, length)]"""
        tr = self.trans(i, a, b) + [(b, 1)]
        return [(tr[k][0], tr[k + 1][0] - tr[k][0]) for k in range(len(tr) - 1) if tr[k][1] == 0]

    def next_start(self):
        """the next cycle, at least 2 away, that is a whole number of bit times from the last frame's start: the
        phase at which an idle node's own bit clock is known to be harmless (see rx_frames/phase for the others)"""
        return self.grid + -(-(self.now + 2 - self.grid) // NBT) * NBT

    def fresh(self, i=0):
        """reset node i and let it join the bus again"""
        self.cmd(f"s {i} 1"); self.run(4); self.cmd(f"s {i} 0")
        self.grid = self.now + 2
        self.run(14 * NBT)
        self.C[i].append((self.now, 0, 0, 0, 0))

    def close(self):
        try:
            self.p.stdin.close(); self.p.wait(timeout=5)
        except Exception:
            self.p.kill()


def boot(exe, nodes=1):
    s = Sim(exe)
    for i in range(nodes):
        s.rst(i, 0)
    s.run(14 * NBT)                             # a node joins after 11 recessive bits
    return s


def trans_of(levels, t0):
    out = [(t0, levels[0])]
    for k in range(1, len(levels)):
        if levels[k] != levels[k - 1]:
            out.append((t0 + k, levels[k]))
    return out


def wave_diff(s, i, a, levels):
    """None if node i's can_tx over a .. a+len(levels)-1 is exactly levels, else words saying where it first differs"""
    want, got = trans_of(levels, a), s.trans(i, a, a + len(levels))
    if want == got:
        return None
    for w, g in zip(want, got):
        if w != g:
            c = min(w[0], g[0])
            return f"at cycle {c} ({c - a} clocks = {(c - a) / NBT:.2f} slow bit times in) wanted can_tx -> {w[1]} at {w[0]}, got -> {g[1]} at {g[0]}"
    w, g = (want + [None])[len(got)] if len(want) > len(got) else None, (got + [None])[len(want)] if len(got) > len(want) else None
    return f"wanted a change {w} that did not come" if w else f"got a change {g} that was not wanted"


# ---------------------------------------------------------------- frames
def crc_of(bits, poly, width):
    reg = 1 << (width - 1)
    for b in bits:
        top = reg >> (width - 1)
        reg = (reg << 1) & ((1 << width) - 1)
        if top ^ b:
            reg ^= poly
    return reg


class Fr:
    """One frame: .bits = [(bit, speed, kind)], .starts = the clock each bit begins at (from the start bit).
    crc_xor spoils the CRC; sc_xor spoils the 4-bit stuff count (the CRC is then worked out over the spoiled count,
    so only the count is wrong)."""
    def __init__(self, ident, dlc, data, brs, esi=0, crc_xor=0, sc_xor=0):
        self.ident, self.dlc, self.data, self.brs, self.esi = ident, dlc, list(data), brs, esi
        n = LEN[dlc]
        assert len(data) == n
        body = [(0, "sof")] + [((ident >> i) & 1, "id") for i in range(10, -1, -1)]
        body += [(0, "rrs"), (0, "ide"), (1, "fdf"), (0, "res"), (brs, "brs"), (esi, "esi")]
        body += [((dlc >> i) & 1, "dlc") for i in (3, 2, 1, 0)] + [((x >> i) & 1, "data") for x in data for i in range(7, -1, -1)]
        out, run, last, count = [], 0, None, 0
        for i, (b, k) in enumerate(body):
            out.append((b, k))
            run = run + 1 if b == last else 1
            last = b
            if run == 5 and i != len(body) - 1:
                out.append((1 - b, "stuff")); last = 1 - b; run = 1; count += 1
        self.tail_run = run                      # equal bits at the very end of the data (5 = a stuff bit "owed")
        self.stuff = count
        gray = (count % 8) ^ ((count % 8) >> 1)
        sc = [(gray >> 2) & 1, (gray >> 1) & 1, gray & 1]
        sc.append(sc[0] ^ sc[1] ^ sc[2])
        sc = [b ^ ((sc_xor >> (3 - i)) & 1) for i, b in enumerate(sc)]
        width, poly = (17, 0x1685B) if n <= 16 else (21, 0x102899)
        self.crc = crc_of([b for b, _ in out] + sc, poly, width) ^ crc_xor
        payload = [(b, "sc") for b in sc] + [((self.crc >> i) & 1, "crc") for i in range(width - 1, -1, -1)]
        prev = out[-1][0]
        for i, (b, k) in enumerate(payload):
            if i % 4 == 0:
                out.append((1 - prev, "fsb")); prev = 1 - prev
            out.append((b, k)); prev = b
        out += [(1, "cdel"), (1, "ack"), (1, "adel")] + [(1, "eof")] * 7
        at_brs = [k for _, k in out].index("brs")
        self.bits = []
        for i, (b, k) in enumerate(out):
            sp = "n"
            if brs and i == at_brs: sp = "up"
            elif brs and k == "cdel": sp = "down"
            elif brs and at_brs < i and k not in ("ack", "adel", "eof"): sp = "d"
            self.bits.append((b, sp, k))
        self.starts = [0]
        for _, sp, _ in self.bits:
            self.starts.append(self.starts[-1] + WIDTH[sp])
        self.n = self.starts[-1]
        nb = len(self.bits)
        self.i_cdel, self.i_ack, self.i_adel, self.i_eof = nb - 10, nb - 9, nb - 8, nb - 7
        if not crc_xor and not sc_xor:           # a good frame must be canfd_ref's frame, bit for bit
            ref, rc, rv = canfd_ref.frame_bits(ident, dlc, list(data), brs=brs, esi=esi, ack=1)
            if [(b, sp) for b, sp, _ in self.bits] != ref or rc != count or rv != self.crc:
                raise AssertionError(f"this script's encoder and canfd_ref.py differ for id {ident:#x} dlc {dlc} brs {brs}")

    def levels(self, ack=1, upto=None):
        out = []
        for j, (b, sp, k) in enumerate(self.bits[:upto]):
            out += [ack if k == "ack" else b] * WIDTH[sp]
        return out

    def where(self, *kinds): return [j for j, (_, _, k) in enumerate(self.bits) if k in kinds]
    def sample(self, j): return self.starts[j] + (NSP if self.bits[j][1] in ("n", "up") else DSP)
    def name(self): return f"id {self.ident:#05x} dlc {self.dlc} brs {self.brs}"


STYLES = ["rand", "rand", "rand", "zeros", "ones", "runs", "runs", "alt"]
RUNS = [0x00, 0xFF, 0x0F, 0xF0, 0x1F, 0xE0, 0x07, 0xF8, 0x83, 0x7C, 0x3E, 0xC1]


def rand_frame(rng, dlc=None, brs=None, esi=0, ident=None, style=None):
    dlc = rng.randrange(16) if dlc is None else dlc
    brs = rng.randrange(2) if brs is None else brs
    style = style or rng.choice(STYLES)
    n = LEN[dlc]
    data = {"rand": lambda: [rng.randrange(256) for _ in range(n)], "zeros": lambda: [0] * n, "ones": lambda: [255] * n,
            "runs": lambda: [rng.choice(RUNS) for _ in range(n)], "alt": lambda: [0x55 if rng.randrange(2) else 0xAA] * n}[style]()
    if ident is None:
        ident = rng.choice([rng.randrange(2048)] * 4 + [0x000, 0x7FF, 0x7C0, 0x01F, 0x555, 0x041])
    return Fr(ident, dlc, data, brs, esi)


class Out:
    """collects one PASS/FAIL line per key; the first failure under a key is the one reported"""
    def __init__(self): self.keys, self.bad, self.note = [], {}, {}
    def key(self, k, text):
        self.keys.append(k); self.note[k] = text
    def fail(self, k, why):
        self.bad.setdefault(k, why)
    def check(self, k, ok, why):
        if not ok: self.fail(k, why)
        return ok
    def lines(self):
        return [(k not in self.bad, k, self.note[k] + (("  FIRST FAILURE: " + self.bad[k]) if k in self.bad else "")) for k in self.keys]


def send_good(s, fr, t0):
    """the tester sends fr from cycle t0; returns words if node 0 does not take it exactly as it should"""
    nv, ne = len(s.V[0]), len(s.E[0])
    s.play(t0, fr.levels())
    s.grid = t0
    s.run_to(t0 + fr.n)
    if len(s.V[0]) != nv + 1:
        return f"{fr.name()} at cycle {t0}: {len(s.V[0]) - nv} rx_valid pulses, wanted 1"
    if s.V[0][-1][1:] != (fr.ident, fr.dlc):
        return f"{fr.name()} at cycle {t0}: rx_id/rx_dlc {s.V[0][-1][1]:#x}/{s.V[0][-1][2]}"
    got = s.read(0, LEN[fr.dlc])
    if got != fr.data:
        k = [a != b for a, b in zip(got, fr.data)].index(True)
        return f"{fr.name()} at cycle {t0}: byte {k} read {got[k]:#04x}, sent {fr.data[k]:#04x}"
    if len(s.E[0]) != ne:
        return f"{fr.name()} at cycle {t0}: error pulsed at cycle {s.E[0][-1]}"
    dom, a = s.dominant(0, t0, t0 + fr.n), t0 + fr.starts[fr.i_ack]
    if len(dom) != 1 or not (a <= dom[0][0] <= a + LATE) or dom[0][1] != NBT:
        return f"{fr.name()} at cycle {t0}: node drove dominant at {dom}, wanted only the ACK slot ({a}..{a + LATE}, {NBT} clocks)"
    return None


def expect_flag(s, lo, hi, until, active=True):
    """node 0 must start an error flag (six dominant bit times) between cycles lo and hi and drive nothing else from
    lo to until. Returns (flag start or None, words if wrong)."""
    s.run_to(until)
    dom = s.dominant(0, lo, until)
    if not active:
        return (lo, None) if not dom else (None, f"drove dominant at {dom} though error passive")
    if len(dom) != 1 or not (lo <= dom[0][0] <= hi) or dom[0][1] != FLAG:
        return (dom[0][0] if dom else None), (f"wanted one error flag of {FLAG} clocks (6 bit times) starting in cycles {lo}..{hi}, node drove dominant "
                                              f"at {[(a, f'{n} clocks = {n / NBT:.2f} bit times') for a, n in dom]}")
    return dom[0][0], None


# ---------------------------------------------------------------- properties
def p_tx_bits(exe, seed):
    """A frame the node sends is canfd_ref's frame, clock for clock, and is reported done once."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    N, bits, stuff, dlcs, counts, tails, ids = 100, 0, 0, set(), set(), 0, set()
    o.key("bits", "")
    o.key("done", "each frame gives one tx_done, no error pulse, and leaves both counters at 0")
    for k in range(N):
        fr = rand_frame(rng, dlc=k % 16 if k < 32 else None, brs=(k // 16) % 2 if k < 32 else None)
        if k == 40: fr = Fr(0x000, 1, [0x00], 1)      # ends on five equal bits: no stuff bit follows the data, a fixed one does
        if k == 41: fr = Fr(0x7FF, 1, [0xFF], 0)
        if k == 42: fr = Fr(0x555, 2, [0xAA, 0xE0], 1)
        s.write(0, fr.data); s.req(0, fr)
        if not s.run(3 * NBT, 1):
            o.fail("bits", f"frame {k} ({fr.name()}): no start bit within 3 bit times of tx_req"); break
        t0 = s.now
        s.play(t0 + fr.starts[fr.i_ack], [0] * NBT)
        s.run_to(t0 + fr.n + 3 * NBT)
        d = wave_diff(s, 0, t0, fr.levels())
        if d: o.fail("bits", f"seed {seed} frame {k} ({fr.name()}, start bit at cycle {t0}): {d}")
        o.check("done", len(s.D[0]) == k + 1 and not s.E[0] and s.cnt(0) == (0, 0, 0, 0),
                f"seed {seed} frame {k} ({fr.name()}): {len(s.D[0])} tx_done so far, errors at {s.E[0][:3]}, counters {s.cnt(0)}")
        bits += len(fr.bits); stuff += fr.stuff; dlcs.add((fr.dlc, fr.brs)); counts.add(fr.stuff % 8); tails += fr.tail_run == 5
    full = len(dlcs) == 32 and len(counts) == 8 and tails >= 1
    o.note["bits"] = (f"{N} random frames sent (seed {seed}): 0 clocks differ from canfd_ref.py over {bits} bits; all 16 lengths "
                      f"with and without the rate switch {'seen' if len(dlcs) == 32 else 'NOT ALL SEEN'}, {stuff} stuff bits, stuff counts "
                      f"mod 8 seen: {sorted(counts)}, frames ending on five equal bits: {tails}")
    o.check("bits", full, "the frames did not cover what the line says")
    s.close()
    return o.lines()


def p_rx_frames(exe, seed):
    """A good frame from the tester is taken in whole, acknowledged in the ACK slot only, and counted as no error.
    Gaps between frames go down to the least allowed: 3 bit times, and 2 (a start bit in the third intermission bit)."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    N, nxt, gaps = 100, 0, {}
    o.key("frames", "")
    for k in range(N):
        fr = rand_frame(rng, dlc=k % 16 if k < 32 else None, brs=(k // 16) % 2 if k < 32 else None)
        gap = rng.choice([2, 3, 3, 4, rng.randrange(5, 30)]) if k else 3
        gaps[min(gap, 5)] = gaps.get(min(gap, 5), 0) + 1
        t0 = max(s.now + 1, nxt + gap * NBT)
        why = send_good(s, fr, t0)
        if why: o.fail("frames", f"seed {seed} frame {k}, {gap} bit times after the last: {why}")
        nxt = t0 + fr.n
    o.check("frames", s.cnt(0) == (0, 0, 0, 0), f"counters ended at {s.cnt(0)}")
    o.key("phase", "36 good frames, each after a reset and 14 idle bit times, one starting at each of the 36 clocks of the idle node's own bit time "
                   "(other nodes' clocks are not in step with it, so every one happens): each is taken and acknowledged")
    lost = []
    for ph in range(NBT):
        s.fresh()                               # the node's bit clock starts from its reset, so the 36 cases are 36 different phases
        t0 = s.next_start() + ph
        fr = rand_frame(rng, dlc=rng.randrange(5))
        grid = s.grid
        why = send_good(s, fr, t0)
        if why: lost.append(f"case {ph} (reset let go at cycle {grid - 2}, start bit at cycle {t0}: {why})")
        s.run_to(t0 + fr.n + 3 * NBT)
    o.check("phase", not lost, f"seed {seed}: {len(lost)} of 36 lost: " + "; ".join(lost))
    o.note["frames"] = (f"{N} random frames received (seed {seed}): identifier, length and every byte right, one ACK of {NBT} clocks "
                        f"in the slot, no error; gaps of 2 / 3 / 4 / more bit times: {gaps.get(2, 0)} / {gaps.get(3, 0)} / {gaps.get(4, 0)} / {gaps.get(5, 0)}")
    s.close()
    return o.lines()


def spoiled_rx(s, o, key, rng, seed, k, fr, levels, lo, hi, what, rec_was=0, follow=True, ack_ok=False):
    """play a spoiled frame; want: no rx_valid, no ACK, one error pulse, an error flag starting in lo..hi (clocks from
    the start bit), REC + 1; then a good frame 11 bit times after the flag (8 delimiter + 3 intermission) is taken"""
    t0 = s.next_start()
    nv, ne = len(s.V[0]), len(s.E[0])
    s.play(t0, levels)
    s.grid = t0
    f, why = expect_flag(s, t0 + lo, t0 + hi + LATE, t0 + hi + LATE + FLAG + 2 * NBT)
    tag = f"seed {seed} case {k} ({fr.name()}, start bit at cycle {t0}, {what})"
    if why: o.fail(key, f"{tag}: {why}")
    f = f or t0 + hi
    early = s.dominant(0, t0, t0 + lo)
    if ack_ok:
        early = [d for d in early if not (0 <= d[0] - t0 - fr.starts[fr.i_ack] <= LATE and d[1] == NBT)]
    o.check(key, not early, f"{tag}: node drove dominant at {early} before the flag (an ACK it should not give?)")
    o.check(key, len(s.V[0]) == nv, f"{tag}: rx_valid pulsed for a spoiled frame")
    o.check(key, len(s.E[0]) == ne + 1, f"{tag}: {len(s.E[0]) - ne} error pulses, wanted 1")
    o.check(key, s.rec() == rec_was + 1 and s.tec() == 0, f"{tag}: REC {s.rec()} TEC {s.tec()}, by hand REC {rec_was} + 1 = {rec_was + 1}, TEC 0")
    if follow:
        good = rand_frame(rng)
        why = send_good(s, good, max(f + FLAG + 11 * NBT, s.now + 1))
        if why: o.fail(key, f"{tag}: the good frame 11 bit times after the flag: {why}")
        o.check(key, s.rec() == rec_was, f"{tag}: REC {s.rec()} after the good frame, by hand {rec_was + 1} - 1 = {rec_was}")
        s.run(4 * NBT)
    return f


def p_rx_crc(exe, seed):
    """A frame whose CRC, or whose stuff count, is wrong: no ACK from this node; its error flag starts in the bit after
    the ACK delimiter; REC + 1; nothing is handed on. (Rule: a CRC error's flag follows the ACK delimiter.)"""
    rng, s, o = random.Random(seed), boot(exe), Out()
    o.key("crc", f"24 frames with a wrong CRC (seed {seed}; half of them acknowledged by another node): not acknowledged, "
                 "flag in the bit after the ACK delimiter, REC 0 -> 1, no rx_valid; the next good frame is taken and REC is 0 again")
    o.key("count", f"12 frames with a wrong stuff count or parity but a CRC that fits it (seed {seed}): rejected the same way")
    for k in range(36):
        g = rand_frame(rng)
        width = 17 if LEN[g.dlc] <= 16 else 21
        if k < 24:
            x = rng.randrange(1, 1 << width) if k % 2 else 1 << rng.randrange(width)
            fr, key, what = Fr(g.ident, g.dlc, g.data, g.brs, crc_xor=x), "crc", f"CRC xor {x:#x}"
        else:
            x = rng.randrange(1, 16)
            fr, key, what = Fr(g.ident, g.dlc, g.data, g.brs, sc_xor=x), "count", f"stuff count field xor {x:#x}"
        other = k % 4 < 2
        at = fr.starts[fr.i_eof]
        spoiled_rx(s, o, key, rng, seed, k, fr, fr.levels(ack=0 if other else 1), at, at, what + (", ACK from another node" if other else ", no ACK at all"))
    s.close()
    return o.lines()


def p_rx_stuff(exe, seed):
    """Six equal bits where a stuff bit should be: the error flag starts with the next bit, REC + 1."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    n_slow = n_fast = 0
    o.key("stuff", "")
    o.key("stuff_fast", "")
    for k in range(40):
        while True:
            fr = rand_frame(rng, style=rng.choice(["runs", "zeros", "ones", "rand"]), brs=k % 2)
            js = [j for j in fr.where("stuff") if (fr.bits[j][1] == "d") == (k % 4 == 1)]
            if js: break
        j = rng.choice(js)
        lv = fr.levels(upto=j) + [1 - fr.bits[j][0]] * WIDTH[fr.bits[j][1]]
        if fr.bits[j][1] == "n":
            lo = hi = fr.starts[j + 1]; n_slow += 1; key = "stuff"
        else:                                   # at the fast rate the node goes back to slow bits: the flag may start up
            lo, hi = fr.sample(j), fr.starts[j] + NBT; n_fast += 1; key = "stuff_fast"   # to one slow bit time after the bad bit began
        spoiled_rx(s, o, key, rng, seed, k, fr, lv, lo, hi, f"stuff bit {j} sent equal to the five before it, then silence")
    o.note["stuff"] = (f"{n_slow} frames cut short by a stuff error at the slow rate (seed {seed}): one error pulse, a flag of 6 dominant bit times "
                       "from the next bit, REC 0 -> 1, no rx_valid; the next good frame is taken")
    o.note["stuff_fast"] = (f"{n_fast} more with the stuff error at the fast rate: the same, the flag (6 slow bit times) starting within one slow bit time")
    s.close()
    return o.lines()


def p_rx_form(exe, seed):
    """Bits that have a fixed value and do not have it ("form errors"), as the node receives."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    o.key("fsb", f"frames with a fixed stuff bit equal to the bit before it, at the slow rate (seed {seed}): a flag of 6 bit times from the next bit, REC + 1, no rx_valid")
    o.key("fsb_fast", "the same with the bad fixed stuff bit at the fast rate: the flag (6 slow bit times) starts within one slow bit time")
    o.key("cdel", "12 frames with a dominant CRC delimiter: flag from the next bit, REC + 1, no rx_valid")
    o.key("ack2", "12 frames whose ACK lasts two bit times (CAN FD allows it): taken as good, no error")
    o.key("ack3", "12 frames with three dominant bit times from the ACK slot on (the ACK delimiter is missing): flag from the next bit, REC + 1, no rx_valid")
    o.key("eof", "12 frames with one of the first six end-of-frame bits dominant: flag from the next bit, REC + 1, no rx_valid")
    for k in range(60):
        fr, kind = rand_frame(rng, brs=(k // 5) % 2), ["fsb", "cdel", "ack2", "ack3", "eof"][k % 5]
        if kind == "fsb":
            j = rng.choice(fr.where("fsb"))
            lv = fr.levels(upto=j) + [1 - fr.bits[j][0]] * WIDTH[fr.bits[j][1]]
            lo, hi = (fr.starts[j + 1], fr.starts[j + 1]) if fr.bits[j][1] == "n" else (fr.sample(j), fr.starts[j] + NBT)
            spoiled_rx(s, o, "fsb" if fr.bits[j][1] == "n" else "fsb_fast", rng, seed, k, fr, lv, lo, hi, f"fixed stuff bit {j} inverted, then silence")
        elif kind == "cdel":
            lv = fr.levels(upto=fr.i_cdel) + [0] * WIDTH[fr.bits[fr.i_cdel][1]]
            spoiled_rx(s, o, kind, rng, seed, k, fr, lv, fr.starts[fr.i_ack], fr.starts[fr.i_ack], "CRC delimiter dominant, then silence")
        elif kind == "ack2":
            t0 = s.next_start()
            nv, ne = len(s.V[0]), len(s.E[0])
            s.play(t0, fr.levels(upto=fr.i_ack) + [0] * (2 * NBT) + [1] * (8 * NBT))
            s.grid = t0
            s.run_to(t0 + fr.n + NBT)
            got = s.read(0, LEN[fr.dlc])
            o.check(kind, len(s.V[0]) == nv + 1 and len(s.E[0]) == ne and got == fr.data and s.cnt(0) == (0, 0, 0, 0),
                    f"seed {seed} case {k} ({fr.name()}, start bit at cycle {t0}): {len(s.V[0]) - nv} rx_valid, {len(s.E[0]) - ne} error pulses, counters {s.cnt(0)}, bytes {'right' if got == fr.data else 'wrong'}")
            s.run(4 * NBT)
        elif kind == "ack3":
            lv = fr.levels(upto=fr.i_ack) + [0] * (3 * NBT)
            at = fr.starts[fr.i_ack] + 3 * NBT
            spoiled_rx(s, o, kind, rng, seed, k, fr, lv, at, at, "ACK slot and the two bits after it dominant, then silence", ack_ok=True)
        else:
            e = rng.randrange(6)
            lv = fr.levels(ack=0, upto=fr.i_eof + e) + [0] * NBT
            at = fr.starts[fr.i_eof + e + 1]
            t0 = s.next_start()
            nv, ne = len(s.V[0]), len(s.E[0])
            s.play(t0, lv)
            s.grid = t0
            s.run_to(t0 + at + LATE + FLAG + 2 * NBT)
            dom = s.dominant(0, t0 + fr.starts[fr.i_adel] + LATE + 1, s.now)
            tag = f"seed {seed} case {k} ({fr.name()}, start bit at cycle {t0}, end-of-frame bit {e + 1} dominant)"
            o.check(kind, len(dom) == 1 and t0 + at <= dom[0][0] <= t0 + at + LATE and dom[0][1] == FLAG,
                    f"{tag}: wanted one flag of {FLAG} clocks at {t0 + at}..{t0 + at + LATE}, node drove dominant at {dom}")
            o.check(kind, len(s.V[0]) == nv and len(s.E[0]) == ne + 1 and s.rec() == 1,
                    f"{tag}: {len(s.V[0]) - nv} rx_valid (wanted 0), {len(s.E[0]) - ne} error pulses (wanted 1), REC {s.rec()} (by hand 0 + 1)")
            good = rand_frame(rng)
            why = send_good(s, good, (dom[0][0] if dom else t0 + at) + FLAG + 11 * NBT)
            if why: o.fail(kind, f"{tag}: the good frame after it: {why}")
            o.check(kind, s.rec() == 0, f"{tag}: REC {s.rec()} after the good frame, by hand 1 - 1 = 0")
            s.run(4 * NBT)
    s.close()
    return o.lines()


def p_rx_overload(exe, seed):
    """Two places where a dominant bit is NOT an error for a receiver but an "overload condition": the last (7th)
    end-of-frame bit, and the first two intermission bits. Rule: the receiver keeps the frame (it was valid one bit
    earlier), leaves REC alone, and answers with an overload flag (six dominant bits, like an error flag but counted
    as nothing). The controller's header lists overload frames as left out."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    o.key("eof7", f"8 frames with the 7th end-of-frame bit dominant (seed {seed}): the frame is still handed on (rx_valid, bytes right) and REC stays 0")
    o.key("ifs", "8 frames followed by one dominant bit in the first or second intermission bit: REC stays 0 and no error pulse")
    for k in range(16):
        fr = rand_frame(rng)
        t0 = s.next_start()
        nv, ne = len(s.V[0]), len(s.E[0])
        if k % 2 == 0:
            s.play(t0, fr.levels(ack=1, upto=fr.i_eof + 6) + [0] * NBT)
            s.run_to(t0 + fr.n + 2)
            ok = len(s.V[0]) == nv + 1
            got = s.read(0, LEN[fr.dlc]) if ok else None
            s.run(30 * NBT)
            o.check("eof7", ok and got == fr.data and s.rec() == 0 and len(s.E[0]) == ne,
                    f"seed {seed} case {k} ({fr.name()}, start bit at cycle {t0}, bus dominant for cycles {t0 + fr.starts[-2]}..{t0 + fr.n - 1}): "
                    f"{len(s.V[0]) - nv} rx_valid (wanted 1), {len(s.E[0]) - ne} error pulses (wanted 0), REC {s.rec()} (wanted 0)")
        else:
            b = rng.randrange(2)
            s.play(t0, fr.levels() + [1] * (b * NBT) + [0] * NBT)
            s.run_to(t0 + fr.n + 40 * NBT)
            o.check("ifs", s.rec() == 0 and len(s.E[0]) == ne,
                    f"seed {seed} case {k} ({fr.name()}, start bit at cycle {t0}, bus dominant for intermission bit {b + 1}, cycles "
                    f"{t0 + fr.n + b * NBT}..{t0 + fr.n + (b + 1) * NBT - 1}): {len(s.E[0]) - ne} error pulses (wanted 0), REC {s.rec()} (wanted 0)")
        s.fresh()                               # start each case clean
    s.close()
    return o.lines()


def tx_with_error(s, fr, j, t0, active=True, last=False):
    """node 0 is sending fr from t0 and is shown the opposite of bit j. Returns (flag start, None) for the flag start
    that fits what the node did, or (None, words). The flag may start: at the slow rate, with the next bit, or up to
    4 clocks later (a recessive bit shown dominant is an edge the node did not make, and it moves its bit clock by one
    clock onto it); at the fast rate, within one slow bit time of the bad bit's start (the node drops to slow bits).
    last: this error takes the node bus-off, so it may let go of the bus at once, any time after the bad bit's sample
    point, and must drive nothing after that."""
    b, sp, _ = fr.bits[j]
    s.ovr(1, t0 + fr.starts[j], WIDTH[sp], 1 - b)
    if last:
        smp = fr.sample(j)
        s.run_to(t0 + fr.starts[j + 1] + FLAG + 2 * NBT)
        why = wave_diff(s, 0, t0, fr.levels()[:smp])
        dom = [d for d in s.dominant(0, t0 + smp, s.now) if d[0] != t0 + smp or d[0] + d[1] > t0 + fr.starts[j + 1]]
        if why or dom:
            return None, why or f"going bus-off, the node drove dominant at {dom} after the bad bit's sample point at cycle {t0 + smp}"
        return t0 + fr.starts[j + 1], None
    cands = list(range(fr.starts[j + 1], fr.starts[j + 1] + LATE + 1)) if sp == "n" else list(range(fr.starts[j + 1], fr.starts[j] + NBT + LATE + 1))
    s.run_to(t0 + cands[-1] + FLAG + 2 * NBT)
    why = None
    for f in cands:
        want = fr.levels(upto=j + 1) + [b] * (f - fr.starts[j + 1]) + [0 if active else 1] * FLAG + [1] * (cands[-1] - f + 2 * NBT)
        w = wave_diff(s, 0, t0, want)
        if not w:
            return t0 + f, None
        why = why or w
    dom = s.dominant(0, t0 + fr.starts[j + 1], s.now)
    return None, (f"after the bad bit (it ends at cycle {t0 + fr.starts[j + 1]}) the node drove dominant at "
                  f"{[(a, f'{n} clocks = {n / NBT:.2f} bit times') for a, n in dom]}; wanted {'a flag of ' + str(FLAG) + ' clocks' if active else 'nothing'} "
                  f"starting in {t0 + cands[0]}..{t0 + cands[-1]}" + ("" if sp != "n" else f" ({why})"))


def p_tx_bit_error(exe, seed):
    """The sender reads back a bit that is not the one it sent (a "bit error"), anywhere after the identifier:
    flag from the next bit, TEC + 8, and the frame goes out again 17 bit times after the flag began
    (6 flag + 8 delimiter + 3 intermission). A good frame takes 1 off: by hand 8 - 1 = 7 a round."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    kinds, n = {}, {"flag": 0, "flag_fast": 0, "idbit": 0}
    o.key("flag", "")
    o.key("flag_fast", "")
    o.key("tec", "TEC goes up 8 at each of those errors and down 1 when the frame then gets through: by hand + 8 - 1 = + 7 a round, never a different step")
    o.key("again", "after each flag the frame goes out again exactly 17 bit times after the flag began (6 + 8 + 3), clock for clock canfd_ref's frame, one tx_done")
    o.key("idbit", "6 frames where a dominant identifier bit is read back recessive: an error (flag from the next bit, TEC + 8), not a lost arbitration")
    picks = ["data", "crc", "stuff", "fsb", "sc", "dlc", "esi", "brs", "ide", "data", "crc", "data", "fdf", "res"]
    for k in range(34):
        idcase = k >= 28
        fr = rand_frame(rng, ident=rng.randrange(0x400) if idcase else None, brs=k % 2, dlc=rng.randrange(1, 16))
        if idcase:
            j = rng.choice([j for j in fr.where("id") if fr.bits[j][0] == 0])
        else:
            j = rng.choice(fr.where(picks[k // 2]) or fr.where("crc"))
        fast = fr.bits[j][1] != "n"
        key = "idbit" if idcase else "flag_fast" if fast else "flag"
        n[key] += 1
        kinds[fr.bits[j][2]] = 1
        if s.tec() > 90: s.fresh()
        tec0, nd, ne = s.tec(), len(s.D[0]), len(s.E[0])
        s.write(0, fr.data); s.req(0, fr)
        if not s.run(3 * NBT, 1):
            o.fail(key, f"case {k}: no start bit"); s.fresh(); continue
        t0 = s.now
        tag = f"seed {seed} case {k} ({fr.name()}, start bit at cycle {t0}, bit {j} ({fr.bits[j][2]}, sent {fr.bits[j][0]}) shown inverted over cycles {t0 + fr.starts[j]}..{t0 + fr.starts[j + 1] - 1})"
        f, why = tx_with_error(s, fr, j, t0)
        if why:
            o.fail(key, f"{tag}: {why}"); s.fresh(); continue
        o.check(key, len(s.E[0]) == ne + 1, f"{tag}: {len(s.E[0]) - ne} error pulses, wanted 1")
        o.check("idbit" if idcase else "tec", s.tec() == tec0 + 8, f"{tag}: TEC {s.tec()} after the error, by hand {tec0} + 8 = {tec0 + 8}")
        t1 = f + 17 * NBT
        s.play(t1 + fr.starts[fr.i_ack], [0] * NBT)
        s.run_to(t1 + fr.n + 3 * NBT)
        why = wave_diff(s, 0, f + FLAG, [1] * (11 * NBT) + fr.levels())
        o.check("again", not why and len(s.D[0]) == nd + 1, f"{tag}: after the flag at {f}: {why}; {len(s.D[0]) - nd} tx_done")
        o.check("idbit" if idcase else "tec", s.tec() == tec0 + 7 and s.rec() == 0, f"{tag}: TEC {s.tec()} REC {s.rec()} after the resend, by hand {tec0} + 8 - 1 = {tec0 + 7} and 0")
        if why: s.fresh()
    o.note["flag"] = (f"{n['flag']} frames with one bit read back wrong at the slow rate (seed {seed}; the kinds of bit spoiled over both rates: {', '.join(sorted(kinds))}): "
                      "the frame stops there, one error pulse, and an active error flag of 6 bit times starts with the next bit")
    o.note["flag_fast"] = f"{n['flag_fast']} more with the bad bit at the fast rate: the same, the flag (6 slow bit times) starting within one slow bit time"
    s.close()
    return o.lines()


def p_tx_no_ack(exe, seed):
    """Nobody acknowledges. Rules: the flag starts in the ACK delimiter; TEC + 8 each time, so 16 tries reach 128 =
    error passive. The error that takes a node to error passive still gets an ACTIVE flag. From then on: the frame's
    ESI bit is 1, the flag is six RECESSIVE bits, TEC does not move (the missing-ACK exception, so a node alone never
    goes bus-off), and before each new try the node waits 8 more bit times ("suspend transmission"). When the frame
    is acknowledged at last: TEC 127, error active again."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    fr = rand_frame(rng, dlc=rng.randrange(1, 9))
    fp = Fr(fr.ident, fr.dlc, fr.data, fr.brs, esi=1)
    adel = fr.starts[fr.i_adel]
    o.key("active", f"alone on the bus, {fr.name()} (seed {seed}): 16 tries, each canfd_ref's frame up to the ACK slot, the first 15 followed by an active flag "
                    "from the ACK delimiter, tries 2 to 16 exactly 17 bit times after the one before (6 + 8 + 3), TEC 8, 16, ... 128 = 16 x 8, error passive at 128 and not before")
    o.key("turn", "the 16th error, the one that takes TEC to 128, still gets an ACTIVE flag (6 dominant bit times)")
    o.key("passive", "8 more tries while error passive: the frame now has ESI = 1, nothing dominant follows it, TEC stays 128, never bus-off")
    o.key("suspend", "while error passive each new try starts 25 bit times after the ACK slot (6 + 8 + 3 + 8 suspended), not 17")
    o.key("leave", "then acknowledged: one tx_done, TEC 128 - 1 = 127, error active again; the next frame has ESI = 0 and leaves TEC 126")
    s.write(0, fr.data); s.req(0, fr)
    t0 = None
    for m in range(16):
        if not s.run(3 * NBT if m == 0 else 20 * NBT, 1):
            o.fail("active", f"try {m + 1}: no start bit"); break
        o.check("active", t0 is None or s.now == t0 + adel + 17 * NBT, f"try {m + 1}: start bit at cycle {s.now}, wanted {t0 and t0 + adel + 17 * NBT}")
        t0 = s.now
        o.check("active", s.passive() == 0, f"try {m + 1} at cycle {t0}: already error passive at TEC {s.tec()}")
        s.run_to(t0 + adel + FLAG + NBT)
        why = wave_diff(s, 0, t0, fr.levels(upto=fr.i_adel))
        o.check("active", not why, f"try {m + 1}, start bit at cycle {t0}: {why}")
        dom = s.dominant(0, t0 + adel, s.now)
        o.check("turn" if m == 15 else "active", dom == [(t0 + adel, FLAG)],
                f"try {m + 1}, start bit at cycle {t0}, TEC {s.tec()}: after the ACK slot the node drove dominant at {dom}, wanted {[(t0 + adel, FLAG)]}")
        o.check("active", s.tec() == 8 * (m + 1), f"try {m + 1} at cycle {t0}: TEC {s.tec()}, by hand {8 * (m + 1)}")
    o.check("active", s.passive() == 1 and s.busoff() == 0, f"after 16 tries: passive {s.passive()}, busoff {s.busoff()}, TEC {s.tec()}")
    if "active" in o.bad:
        for k in ("passive", "suspend", "leave"): o.fail(k, "not reached: the active part failed")
        s.close()
        return o.lines()
    for m in range(8):
        if not s.run(40 * NBT, 1):
            o.fail("passive", f"passive try {m + 1}: no start bit within 40 bit times"); break
        gap = (s.now - (t0 + adel)) / NBT
        o.check("suspend", gap == 25, f"passive try {m + 1}: start bit at cycle {s.now}, {gap:.2f} bit times after the ACK slot of the try before ended at cycle {t0 + adel}; by hand 6 + 8 + 3 + 8 = 25")
        t0, adel = s.now, fp.starts[fp.i_adel]      # ESI = 1 can move a stuff bit: this frame's own ACK slot from here on
        s.run_to(t0 + adel + FLAG + NBT)
        why = wave_diff(s, 0, t0, fp.levels(upto=fp.i_adel) + [1] * (FLAG + NBT))
        o.check("passive", not why, f"passive try {m + 1}, start bit at cycle {t0}: {why}")
        o.check("passive", s.cnt(0) == (128, 0, 1, 0), f"passive try {m + 1} at cycle {t0}: counters (TEC, REC, passive, busoff) {s.cnt(0)}, wanted (128, 0, 1, 0)")
    if s.run(40 * NBT, 1):
        t0, nd = s.now, len(s.D[0])
        s.play(t0 + fp.starts[fp.i_ack], [0] * NBT)
        s.run_to(t0 + fp.n + 3 * NBT)
        why = wave_diff(s, 0, t0, fp.levels())
        o.check("leave", not why and len(s.D[0]) == nd + 1 and s.cnt(0) == (127, 0, 0, 0),
                f"acknowledged try at cycle {t0}: {why}; {len(s.D[0]) - nd} tx_done; counters {s.cnt(0)}, wanted (127, 0, 0, 0)")
        f2 = rand_frame(rng)
        s.write(0, f2.data); s.req(0, f2)
        if s.run(3 * NBT, 1):
            t0 = s.now
            s.play(t0 + f2.starts[f2.i_ack], [0] * NBT)
            s.run_to(t0 + f2.n + 3 * NBT)
            why = wave_diff(s, 0, t0, f2.levels())
            o.check("leave", not why and s.cnt(0) == (126, 0, 0, 0), f"the frame after, at cycle {t0}: {why}; counters {s.cnt(0)}, wanted (126, 0, 0, 0)")
        else:
            o.fail("leave", "the frame after: no start bit")
    else:
        o.fail("leave", "no further try within 40 bit times")
    s.close()
    return o.lines()


def p_bus_off(exe, seed):
    """Every try meets a bit error. Rules: TEC + 8 each, so error passive after 16 (128) and bus-off after 32 (256).
    While passive the flag is recessive (the 16th error's flag is still active). Bus-off: the node sends nothing at
    all, not even an ACK. It comes back, with both counters 0, after seeing 11 recessive bits in a row 128 times
    (1,408 quiet bit times if nothing else is sent meanwhile)."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    fr = rand_frame(rng, dlc=rng.randrange(2, 9), brs=0)
    fp = Fr(fr.ident, fr.dlc, fr.data, 0, esi=1)
    o.key("to_passive", f"{fr.name()} (seed {seed}), a data bit read back wrong on every try: 15 active flags, TEC 8, 16, ... 128 after 16 errors, error passive at 128 and not before")
    o.key("turn", "the 16th error, the one that takes TEC to 128, still gets an ACTIVE flag")
    o.key("passive_flag", "tries 17 to 32: ESI = 1, the frame stops at the bad bit and nothing dominant follows (a passive flag), TEC still + 8 each: 136 ... 256")
    o.key("busoff", "bus-off is raised at TEC 256 (after the 32nd error) and not before")
    o.key("silent", "bus-off: no start bit in 60 bit times though the frame is still waiting, and no ACK for another node's good frame")
    o.key("recover", "after 11 recessive bits in a row have been seen 128 times since bus-off (another node's frame in between starts the run of 11 again, not the count of 128): "
                     "bus-off is dropped then and not before, TEC and REC are 0, and a frame asked for then is sent, clock for clock, and reported done")
    s.write(0, fr.data); s.req(0, fr)
    for m in range(32):
        key = "to_passive" if m < 16 else "passive_flag"
        if not s.run((3 if m == 0 else 45) * NBT, 1):
            o.fail(key, f"try {m + 1}: no start bit (TEC {s.tec()})"); break
        t0 = s.now
        f = fr if m < 16 else fp
        j = rng.choice(f.where("data"))
        o.check("busoff", s.busoff() == 0, f"try {m + 1}: bus-off already at TEC {s.tec()}")
        o.check("to_passive", s.passive() == (m >= 16), f"try {m + 1} at cycle {t0}: passive = {s.passive()} at TEC {s.tec()}")
        _, why = tx_with_error(s, f, j, t0, active=m < 16, last=m == 31)
        if why and m == 15:
            o.fail("turn", f"try 16, start bit at cycle {t0}, data bit {j} shown inverted over cycles {t0 + f.starts[j]}..{t0 + f.starts[j + 1] - 1}: {why}")
        else:
            o.check(key, not why, f"try {m + 1}, start bit at cycle {t0}, data bit {j} shown inverted: {why}")
        o.check(key, s.tec() == 8 * (m + 1), f"try {m + 1} at cycle {t0}: TEC {s.tec()}, by hand {8 * (m + 1)}")
    done = not (set(o.bad) & {"to_passive", "passive_flag"})
    o.check("busoff", done and s.cnt(0)[0] == 256 and s.busoff() == 1, f"after 32 errors: counters (TEC, REC, passive, busoff) {s.cnt(0)}")
    if "busoff" in o.bad:
        for k in ("silent", "recover"): o.fail(k, "not reached: the node did not go bus-off as wanted")
        s.close()
        return o.lines()
    a, off_at = s.now, s.C[0][-1][0]
    s.run(60 * NBT)
    g = rand_frame(rng)
    t0 = s.now + 2
    s.play(t0, g.levels())
    s.run_to(t0 + g.n)
    # By hand, when the node may come back. The bus was quiet from bus-off to g's start bit: q1 bit times, so
    # q1 // 11 runs of 11 are already counted (the node's bit clock is not in step with this sum, so q1 is taken
    # 2 bit times either way). No run of 11 fits inside g before its last dominant bit; the rest are counted from there.
    lv = g.levels()
    last_dom = t0 + max(i for i, x in enumerate(lv) if x == 0) + 1
    q1 = (t0 - off_at) / NBT
    back_at = sorted({last_dom + (128 - int((q1 + d) // 11)) * 11 * NBT for d in (-2, 0, 2)})
    dom = s.dominant(0, a, s.now)
    o.check("silent", not dom, f"node drove dominant at {dom[:3]} while bus-off (it went bus-off at cycle {off_at})")
    a = s.now
    s.run((128 * 11 + 30) * NBT, 32)
    if o.check("recover", s.busoff() == 0, f"still bus-off at cycle {s.now}, {(s.now - a) / NBT:.0f} quiet bit times after the last frame on the bus ended at cycle {a}; "
                                           f"counters (TEC, REC, passive, busoff) {s.cnt(0)}; it went bus-off at cycle {off_at}"):
        o.check("recover", any(abs(s.now - x) <= 2 * NBT for x in back_at),
                f"came back at cycle {s.now}; by hand at {' or '.join(map(str, back_at))} (2 bit times either way): bus-off at {off_at}, quiet for {q1:.1f} bit times "
                f"= {int(q1 // 11)} runs of 11, another node's frame over {t0}..{t0 + g.n - 1} with its last dominant bit ending at {last_dom}, then the rest of the 128 runs")
        o.check("recover", s.cnt(0) == (0, 0, 0, 0), f"counters {s.cnt(0)} on coming back, wanted all 0")
        # The frame that was waiting may or may not still be sent (the rules leave that to the controller). If it
        # is, it must be the whole frame with ESI = 0 again (the node is error active), and be reported done.
        if s.run(3 * NBT, 1):
            t0, nd = s.now, len(s.D[0])
            s.play(t0 + fr.starts[fr.i_ack], [0] * NBT)
            s.run_to(t0 + fr.n + 4 * NBT)
            why = wave_diff(s, 0, t0, fr.levels())
            o.check("recover", not why and len(s.D[0]) == nd + 1, f"the frame that was waiting, sent on coming back (start bit at {t0}): {why}; {len(s.D[0]) - nd} tx_done")
        nd = len(s.D[0])
        h = rand_frame(rng)
        s.write(0, h.data); s.req(0, h)
        if s.run(3 * NBT, 1):
            t0 = s.now
            s.play(t0 + h.starts[h.i_ack], [0] * NBT)
            s.run_to(t0 + h.n + 3 * NBT)
            why = wave_diff(s, 0, t0, h.levels())
            o.check("recover", not why and len(s.D[0]) == nd + 1, f"the frame asked for after coming back ({h.name()}, start bit at {t0}): {why}; {len(s.D[0]) - nd} tx_done")
        else:
            o.fail("recover", f"the frame asked for after coming back ({h.name()}): no start bit")
    s.close()
    return o.lines()


def p_arbitration(exe, seed):
    """Two senders start in the same clock. Rule: bit by bit through the identifier, a node that sends recessive and
    reads dominant has lost: it stops sending at once, with no error, receives the winner's frame (and acknowledges
    it), and sends its own 3 bit times after the winner's frame ends."""
    rng, s, o = random.Random(seed), boot(exe, 2), Out()
    o.key("lose", f"20 times the tester starts with the node, with a lower identifier (seed {seed}): the node's can_tx is its own frame up to the "
                  "losing bit and recessive after, it takes and acknowledges the tester's frame, no error, counters 0, then sends its own from 3 bit times after, clock for clock")
    o.key("win", "20 times with a higher identifier: the node's frame is canfd_ref's clock for clock, one tx_done, no error")
    o.key("two", "16 times both controllers are asked in the same clock: the lower identifier goes first, each takes the other's frame with every byte right, no error, counters 0")
    for k in range(40):
        lose = k % 2 == 0
        while True:
            a = rand_frame(rng)
            bit = rng.randrange(11)
            if ((a.ident >> bit) & 1) == (1 if lose else 0): break
        ident = (a.ident ^ (1 << bit)) & ~((1 << bit) - 1) | rng.randrange(1 << bit)
        b = rand_frame(rng, ident=ident)
        jd = [x != y for x, y in zip(a.bits, b.bits)].index(True)
        assert a.bits[jd][2] == "id" and a.bits[jd][0] == (1 if lose else 0)
        nd, nv, ne = len(s.D[0]), len(s.V[0]), len(s.E[0])
        s.write(0, a.data); s.req(0, a)
        key = "lose" if lose else "win"
        if not s.run(3 * NBT, 1):
            o.fail(key, f"case {k}: no start bit"); continue
        t0 = s.now
        tag = f"seed {seed} case {k} (node: {a.name()}; tester: {b.name()}; both start at cycle {t0}; they differ at bit {jd})"
        if lose:
            s.play(t0, b.levels())
            s.run_to(t0 + b.n)
            dom = s.dominant(0, t0 + a.starts[jd], t0 + b.n)
            ack = t0 + b.starts[b.i_ack]
            o.check(key, not wave_diff(s, 0, t0, a.levels(upto=jd)), f"{tag}: before the losing bit: {wave_diff(s, 0, t0, a.levels(upto=jd))}")
            o.check(key, len(dom) == 1 and ack <= dom[0][0] <= ack + LATE and dom[0][1] == NBT, f"{tag}: after losing, the node drove dominant at {dom}; wanted only the ACK at {ack}..{ack + LATE}")
            got = s.read(0, LEN[b.dlc])
            o.check(key, len(s.V[0]) == nv + 1 and s.V[0][-1][1:] == (b.ident, b.dlc) and got == b.data, f"{tag}: the tester's frame was not taken whole ({len(s.V[0]) - nv} rx_valid)")
            if not s.run_to(t0 + b.n + 3 * NBT + LATE + 2, 1):
                o.fail(key, f"{tag}: no start bit by {LATE} clocks after 3 bit times from the end of the tester's frame at {t0 + b.n}"); s.run(60 * NBT); continue
            t1 = s.now
            o.check(key, t1 >= t0 + b.n + 3 * NBT, f"{tag}: own start bit at {t1}, before the 3 bit times were up at {t0 + b.n + 3 * NBT}")
        else:
            s.play(t0, b.levels(upto=jd))
            t1 = t0
        s.play(t1 + a.starts[a.i_ack], [0] * NBT)
        s.run_to(t1 + a.n + 3 * NBT)
        why = wave_diff(s, 0, t1, a.levels())
        o.check(key, not why, f"{tag}: the node's own frame from cycle {t1}: {why}")
        o.check(key, len(s.D[0]) == nd + 1 and len(s.E[0]) == ne and s.cnt(0) == (0, 0, 0, 0), f"{tag}: {len(s.D[0]) - nd} tx_done, {len(s.E[0]) - ne} error pulses, counters {s.cnt(0)}")
    for k in range(16):
        while True:
            a, b = rand_frame(rng), rand_frame(rng)
            if a.ident != b.ident: break
        fr = [a, b]
        first = 0 if a.ident < b.ident else 1
        nd, nv = [len(s.D[0]), len(s.D[1])], [len(s.V[0]), len(s.V[1])]
        tag = f"seed {seed} case {k} (node 0: {a.name()}; node 1: {b.name()}; asked at cycle {s.now + 128})"
        s.write(0, a.data + [0] * (64 - len(a.data)))
        s.cmd("w 1 0 " + " ".join("%02x" % x for x in b.data + [0] * (64 - len(b.data))))
        s.now += 64
        s.req(0, a); s.req(1, b)
        got, order, lim = {}, [], s.now + a.n + b.n + 20 * NBT
        while s.now < lim and len(got) < 2:
            if s.run_to(lim, 4):
                for i in (0, 1):
                    if len(s.V[i]) > nv[i] + (i in got):
                        got[i] = (s.V[i][-1][1:], s.read(i, LEN[s.V[i][-1][2]])); order.append(i)
        s.run(5 * NBT)
        o.check("two", order == [1 - first, first], f"{tag}: frames arrived at nodes {order}, wanted {[1 - first, first]} (node {first} has the lower identifier)")
        for i in (0, 1):
            w = fr[1 - i]
            o.check("two", got.get(i) == ((w.ident, w.dlc), w.data), f"{tag}: node {i} did not take the other's frame whole")
            o.check("two", len(s.D[i]) == nd[i] + 1 and not s.E[i] and s.cnt(i) == (0, 0, 0, 0), f"{tag}: node {i}: {len(s.D[i]) - nd[i]} tx_done, errors at {s.E[i][:2]}, counters {s.cnt(i)}")
    s.close()
    return o.lines()


def p_back_to_back(exe, seed):
    """Frames with nothing between them but the 3 intermission bits."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    o.key("tx_gap", f"30 frames, each asked for as the one before is reported done (seed {seed}): every start bit 3 bit times (and at most 4 clocks: the tester's ACK edge moves the node's bit clock by 1) after the last frame ended, every frame canfd_ref's clock for clock")
    o.key("after_rx", "20 frames asked for while the tester's frame is on the bus: the tester's frame is taken, and the node's start bit comes 3 bit times after it ends")
    o.key("join", "20 times the tester starts its next frame in the third intermission bit while the node has a frame waiting: the node sends no start bit of its own, "
                  "joins with its identifier from the next bit, wins (its identifier is lower), and its frame is right to the clock")
    end = None
    for k in range(30):
        fr = rand_frame(rng)
        s.write(0, fr.data); s.req(0, fr)
        if not s.run(4 * NBT, 1):
            o.fail("tx_gap", f"frame {k}: no start bit"); break
        t0 = s.now
        o.check("tx_gap", end is None or 0 <= t0 - (end + 3 * NBT) <= LATE, f"seed {seed} frame {k} ({fr.name()}): start bit at cycle {t0}, the last frame ended at {end}: {(t0 - (end or 0)) / NBT:.2f} bit times, wanted 3 (and up to {LATE} clocks)")
        s.play(t0 + fr.starts[fr.i_ack], [0] * NBT)
        s.run_to(t0 + fr.n + 2 * NBT, 2)                         # stops at tx_done, in the 7th end-of-frame bit
        end = t0 + fr.n
        o.check("tx_gap", len(s.D[0]) == k + 1 and s.now < end, f"seed {seed} frame {k} ({fr.name()}, start bit at {t0}): tx_done count {len(s.D[0])}, at cycle {s.now}")
        why = wave_diff(s, 0, t0, fr.levels(upto=fr.i_eof + 6))
        o.check("tx_gap", not why, f"seed {seed} frame {k} ({fr.name()}, start bit at {t0}): {why}")
    s.run_to((end or s.now) + 6 * NBT)
    s.grid = end or s.grid
    for k in range(20):
        b, a = rand_frame(rng), rand_frame(rng)
        t0 = s.next_start()
        nd = len(s.D[0])
        s.play(t0, b.levels())
        s.grid = t0
        s.run_to(t0 + rng.randrange(NBT, b.n - 80))
        s.write(0, a.data); s.req(0, a)
        tag = f"seed {seed} case {k} (tester: {b.name()} from cycle {t0}; node: {a.name()} asked at cycle {s.now})"
        s.run_to(t0 + b.n)
        got = s.read(0, LEN[b.dlc])
        dom, ack = s.dominant(0, t0, t0 + b.n), t0 + b.starts[b.i_ack]
        o.check("after_rx", s.V[0] and s.V[0][-1][1:] == (b.ident, b.dlc) and got == b.data and len(dom) == 1 and ack <= dom[0][0] <= ack + LATE,
                f"{tag}: the tester's frame was not taken and acknowledged as it should be (node drove dominant at {dom})")
        if not s.run_to(t0 + b.n + 3 * NBT + LATE + 2, 1):
            o.fail("after_rx", f"{tag}: no start bit within {LATE} clocks of 3 bit times after the tester's frame ended at {t0 + b.n}"); s.run(80 * NBT); continue
        t1 = s.now
        o.check("after_rx", t1 >= t0 + b.n + 3 * NBT, f"{tag}: start bit at {t1}, before 3 bit times were up")
        s.play(t1 + a.starts[a.i_ack], [0] * NBT)
        s.run_to(t1 + a.n + 4 * NBT)
        why = wave_diff(s, 0, t1, a.levels())
        o.check("after_rx", not why and len(s.D[0]) == nd + 1 and s.cnt(0) == (0, 0, 0, 0), f"{tag}: own frame from {t1}: {why}; {len(s.D[0]) - nd} tx_done; counters {s.cnt(0)}")
    for k in range(20):
        b1 = rand_frame(rng)
        while True:
            a = rand_frame(rng)
            zeros = [i for i in range(11) if not (a.ident >> i) & 1]
            if zeros: break
        bit = rng.choice(zeros)
        b2 = rand_frame(rng, ident=(a.ident | (1 << bit)) & ~((1 << bit) - 1) | rng.randrange(1 << bit))
        jd = [x != y for x, y in zip(a.bits, b2.bits)].index(True)
        t0 = s.next_start()
        nd, ne = len(s.D[0]), len(s.E[0])
        s.play(t0, b1.levels())
        s.grid = t0
        s.run_to(t0 + b1.n - 5 * NBT)
        s.write(0, a.data); s.req(0, a)
        t1 = t0 + b1.n + 2 * NBT                                  # the tester's start bit, in the third intermission bit
        s.play(t1, b2.levels(upto=jd))
        s.play(t1 + a.starts[a.i_ack], [0] * (NBT + LATE))
        s.run_to(t1 + a.n + 4 * NBT)
        tag = f"seed {seed} case {k} (node: {a.name()}, asked during the tester's frame; tester's next start bit at cycle {t1}, {b2.name()})"
        fits = [d for d in range(LATE + 1) if not wave_diff(s, 0, t1, [1] * (NBT + d) + a.levels()[NBT:a.starts[a.i_ack]] + [1] * (10 * NBT))]
        why = wave_diff(s, 0, t1, [1] * (NBT + 1) + a.levels()[NBT:a.starts[a.i_ack]] + [1] * (10 * NBT))
        o.check("join", fits, f"{tag}: the node's can_tx from {t1} is not its frame less the start bit, 0 to {LATE} clocks late: with 1 clock, {why}")
        o.check("join", len(s.D[0]) == nd + 1 and len(s.E[0]) == ne and s.cnt(0) == (0, 0, 0, 0), f"{tag}: {len(s.D[0]) - nd} tx_done, {len(s.E[0]) - ne} error pulses, counters {s.cnt(0)}")
        s.run(4 * NBT)
    s.close()
    return o.lines()


def p_rx_ack_bit(exe, seed):
    """The node sends its ACK (dominant) and reads back recessive: a bit error. Rule: a node sending dominant that
    reads recessive has a bit error wherever it is in the frame; a receiver's count only goes down after it "sent
    its ACK successfully". So: an error flag from the next bit, REC + 1, and the frame is not handed on."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    o.key("ack_bit", f"10 good frames where the node is shown recessive during its own ACK (seed {seed}): one error pulse, REC 0 -> 1, no rx_valid")
    for k in range(10):
        fr = rand_frame(rng)
        t0 = s.next_start()
        nv, ne = len(s.V[0]), len(s.E[0])
        s.play(t0, fr.levels())
        s.ovr(1, t0 + fr.starts[fr.i_ack], NBT, 1)
        s.run_to(t0 + fr.n + 20 * NBT)
        o.check("ack_bit", len(s.V[0]) == nv and len(s.E[0]) == ne + 1 and s.rec() == 1,
                f"seed {seed} case {k} ({fr.name()}, start bit at cycle {t0}, node 0's can_rx held at 1 over cycles {t0 + fr.starts[fr.i_ack]}..{t0 + fr.starts[fr.i_adel] - 1} "
                f"while its can_tx is 0): {len(s.V[0]) - nv} rx_valid (wanted 0), {len(s.E[0]) - ne} error pulses (wanted 1), REC {s.rec()} (wanted 1)")
        s.fresh()
    s.close()
    return o.lines()


def p_join(exe, seed):
    """A node that comes out of reset while a frame is on the bus. Rule: it may take no part (no ACK, no error flag)
    until it has seen 11 recessive bits in a row, and from then on it must. The danger is the fast part of a frame:
    a node that does not know a frame is running reads it at the slow rate, one sample every two fast bits, and
    data like 0x55 (fast bits 0, 1, 0, 1, ...) then looks like one long run of recessive bits. (Rule, from memory of
    ISO 11898-1:2015: a CAN FD node starts its count of 11 again at every recessive-to-dominant edge, for this reason.)"""
    rng, s, o = random.Random(seed), boot(exe), Out()
    o.key("silent", f"24 times the node's reset is let go at a random clock inside another node's frame (seed {seed}; rate switch on, half with data 0x55 / 0xAA): "
                    "it drives nothing dominant and raises no error or rx_valid before the frame has ended, and its counters stay 0")
    o.key("next", "and each time the next good frame, starting 3 bit times after that one ended (the 11 recessive bits are just up), is taken and acknowledged")
    for k in range(24):
        fr = rand_frame(rng, dlc=rng.randrange(10, 16), brs=1, style="alt" if k % 2 == 0 else None)
        s.run(4 * NBT)
        t0 = s.next_start()
        s.play(t0, fr.levels(ack=0))
        tr = t0 + rng.randrange(NBT, fr.starts[fr.i_cdel] - 30 * DBT)
        s.run_to(tr - 4)
        s.rst(0, 1); s.run(4); s.rst(0, 0)
        s.C[0].append((s.now, 0, 0, 0, 0))
        nv, ne = len(s.V[0]), len(s.E[0])
        s.run_to(t0 + fr.n)
        dom = s.dominant(0, tr, s.now)
        tag = f"seed {seed} case {k} ({fr.name()}, data {fr.data[0]:#04x} {fr.data[1]:#04x} ..., start bit at cycle {t0}, frame ends at {t0 + fr.n}; node's reset let go at cycle {tr})"
        o.check("silent", not dom and len(s.E[0]) == ne and len(s.V[0]) == nv and s.cnt(0) == (0, 0, 0, 0),
                f"{tag}: node drove dominant at {[(a, f'{n} clocks') for a, n in dom]}, error pulses at {s.E[0][ne:]}, {len(s.V[0]) - nv} rx_valid, counters {s.cnt(0)}")
        if dom or len(s.E[0]) != ne:
            s.fresh(); continue
        why = send_good(s, rand_frame(rng), t0 + fr.n + 3 * NBT)
        if why: o.fail("next", f"{tag}: {why}")
        if s.cnt(0) != (0, 0, 0, 0): s.fresh()
    s.close()
    return o.lines()


def stuff_error(s, extra=0):
    """the shortest spoiled frame: a start bit and five more dominant bits (identifier 0 with its stuff bit left out);
    the tester then holds the bus dominant for extra bit times beyond the node's own flag. Returns (start bit,
    the cycle the bus goes recessive)."""
    t0 = s.next_start()
    s.grid = t0
    s.play(t0, [0] * (6 * NBT + (FLAG + LATE + extra * NBT if extra else 0)))
    end = t0 + 6 * NBT + FLAG + LATE + extra * NBT
    s.run_to(end)
    return t0, end


def p_rec_rules(exe, seed):
    """The receive counter's other rules. (1) If the bus is still dominant in the first bit after this node's own
    error flag, it was the first to see the error: REC + 8 on top of the 1. (2) Each 8 further dominant bits: + 8.
    (3) REC 128 = error passive; the error that takes it there still gets an active flag; after that a receiver's
    flag is recessive. (4) A good frame received with REC above 127 sets it to between 119 and 127, so one good
    frame ends error passive."""
    rng, s, o = random.Random(seed), boot(exe), Out()
    o.key("first", "a stuff error, then the bus held dominant 2 bit times past the node's flag (as other nodes' flags do): REC 0 + 1 + 8 = 9; and the next good frame is taken (REC 8)")
    o.key("more", "the same with the bus held dominant 18 bit times past the flag: REC 1 + 8 + 8 + 8 = 25 (the first bit, then two full runs of 8 more)")
    o.key("to_passive", "128 stuff errors in a row, nothing dominant after each flag: REC 1, 2, ... 128, the first 127 flags active, error passive at 128 and not before, TEC 0")
    o.key("turn", "the 128th error, the one that takes REC to 128, still gets an ACTIVE flag")
    o.key("passive_flag", "the 129th error, now passive: one error pulse, REC 129, and the node drives nothing dominant (a passive flag); it still acknowledges a good frame")
    o.key("back", "that good frame, received with REC above 127, sets REC to between 119 and 127: error active again after one good frame")
    t0, end = stuff_error(s, extra=2)
    o.check("first", s.rec() == 9, f"seed {seed}: bus dominant over cycles {t0}..{end - 1} (the node's flag ran {s.dominant(0, t0, end)}): REC {s.rec()} at cycle {s.now}; by hand 1 + 8 = 9")
    was = s.rec()
    why = send_good(s, rand_frame(rng), end + 11 * NBT)
    o.check("first", not why and s.rec() == max(was - 1, 0), f"the good frame 11 bit times after the bus went recessive at {end}: {why}; REC {s.rec()}, by hand {was} - 1")
    s.fresh()
    t0, end = stuff_error(s, extra=18)
    o.check("more", s.rec() == 25, f"seed {seed}: bus dominant over cycles {t0}..{end - 1} (the node's flag ran {s.dominant(0, t0, end)}): REC {s.rec()} at cycle {s.now}; by hand 1 + 8 + 8 + 8 = 25")
    s.fresh()
    for m in range(128):
        o.check("to_passive", s.passive() == 0, f"error {m + 1}: passive already at REC {s.rec()}")
        t0 = s.next_start()
        s.grid = t0
        s.play(t0, [0] * (6 * NBT))
        s.run_to(t0 + 6 * NBT + FLAG + 11 * NBT)
        dom = s.dominant(0, t0, s.now)
        o.check("turn" if m == 127 else "to_passive", len(dom) == 1 and dom[0][1] == FLAG,
                f"error {m + 1}, start bit at cycle {t0}, six dominant bits then silence: node drove dominant at {dom}, wanted one active flag of {FLAG} clocks")
        o.check("to_passive", s.cnt(0)[:2] == (0, m + 1), f"error {m + 1} at cycle {t0}: (TEC, REC) {s.cnt(0)[:2]}, wanted (0, {m + 1})")
    s.run(2)
    o.check("to_passive", s.passive() == 1, f"REC {s.rec()} but passive = {s.passive()}")
    t0, ne = s.next_start(), len(s.E[0])
    s.grid = t0
    s.play(t0, [0] * (6 * NBT))
    s.run_to(t0 + 6 * NBT + FLAG + 11 * NBT)
    dom = s.dominant(0, t0, s.now)
    o.check("passive_flag", not dom and s.rec() == 129 and len(s.E[0]) == ne + 1, f"129th error at cycle {t0}: drove dominant at {dom}, REC {s.rec()}, {len(s.E[0]) - ne} error pulses")
    why = send_good(s, rand_frame(rng), s.next_start())
    o.check("passive_flag", not why, f"the good frame after it: {why}")
    s.run(2)
    o.check("back", 119 <= s.rec() <= 127 and s.passive() == 0, f"seed {seed}: after one good frame received at REC 129 (it ended at cycle {s.now - 2}): REC {s.rec()}, passive {s.passive()}; wanted REC 119..127 and passive 0")
    s.close()
    return o.lines()


def p_soak(exe, seed):
    """Two controllers trade random frames: one at a time, both asked together, or one asked while the other sends."""
    rng, s, o = random.Random(seed), boot(exe, 2), Out()
    N, sent = 60, 0
    o.key("soak", "")
    for k in range(N):
        mode = rng.randrange(4)
        while True:
            fr = [rand_frame(rng), rand_frame(rng)]
            if fr[0].ident != fr[1].ident: break
        who = [0] if mode == 0 else [1] if mode == 1 else [0, 1]
        nd, nv = [len(s.D[0]), len(s.D[1])], [len(s.V[0]), len(s.V[1])]
        for i in who:
            s.cmd(f"w {i} 0 " + " ".join("%02x" % x for x in fr[i].data + [0] * (64 - len(fr[i].data)))); s.now += 64
        tag = f"seed {seed} round {k} (mode {mode}; node 0: {fr[0].name()}; node 1: {fr[1].name()}; from cycle {s.now})"
        if mode == 3:
            s.req(0, fr[0]); s.run(rng.randrange(1, fr[0].n)); s.req(1, fr[1])
        else:
            for i in who: s.req(i, fr[i])
        got, lim = {}, s.now + fr[0].n + fr[1].n + 20 * NBT
        while s.now < lim and len(got) < len(who):
            if s.run_to(lim, 4):
                for i in (0, 1):
                    if len(s.V[i]) > nv[i] and i not in got:
                        got[i] = (s.V[i][-1][1:], s.read(i, LEN[s.V[i][-1][2]]))
        s.run(5 * NBT)
        for i in who:
            sent += 1
            o.check("soak", got.get(1 - i) == ((fr[i].ident, fr[i].dlc), fr[i].data), f"{tag}: node {1 - i} did not take node {i}'s frame whole")
            o.check("soak", len(s.D[i]) == nd[i] + 1, f"{tag}: node {i} gave {len(s.D[i]) - nd[i]} tx_done, wanted 1")
        for i in (0, 1):
            o.check("soak", len(s.V[i]) - nv[i] == ((1 - i) in who), f"{tag}: node {i} gave {len(s.V[i]) - nv[i]} rx_valid")
            o.check("soak", not s.E[i] and s.cnt(i) == (0, 0, 0, 0), f"{tag}: node {i}: error pulses at {s.E[i][:2]}, counters {s.cnt(i)}")
    o.note["soak"] = f"{N} rounds between two controllers (seed {seed}), {sent} frames: each arrives once with every byte right, one tx_done each, no error pulse, all counters 0"
    s.close()
    return o.lines()


PROPS = [("tx_bits", p_tx_bits, 11), ("rx_frames", p_rx_frames, 12), ("rx_crc", p_rx_crc, 13), ("rx_stuff", p_rx_stuff, 14),
         ("rx_form", p_rx_form, 15), ("tx_bit_error", p_tx_bit_error, 16), ("tx_no_ack", p_tx_no_ack, 17), ("bus_off", p_bus_off, 18),
         ("arbitration", p_arbitration, 19), ("back_to_back", p_back_to_back, 20), ("soak", p_soak, 21),
         ("rx_overload", p_rx_overload, 22), ("rx_ack_bit", p_rx_ack_bit, 23), ("rec_rules", p_rec_rules, 24),
         ("join", p_join, 27)]

# planted faults: (name, text to find in can_fd.v, text to put instead, property, key of the line that must FAIL)
FAULTS = [
    ("crc17_polynomial", "POLY17 = 17'h1685B", "POLY17 = 17'h1685A", "tx_bits", "bits"),
    ("crc21_polynomial", "POLY21 = 21'h102899", "POLY21 = 21'h102898", "tx_bits", "bits"),
    ("stuff_count_not_gray", "wire [2:0]  gray = stuff_cnt ^ (stuff_cnt >> 1);", "wire [2:0]  gray = stuff_cnt;", "tx_bits", "bits"),
    ("stuff_count_parity_odd", "sc = {gray, ^gray};", "sc = {gray, ~^gray};", "tx_bits", "bits"),
    ("stuff_bit_after_the_data", "if (byte_i + 1'b1 == len) begin st <= CRCF; stuff_now <= 1'b0; end", "if (byte_i + 1'b1 == len) begin st <= CRCF; end", "tx_bits", "bits"),
    ("tx_done_twice", "if (txing) begin tx_done <= 1'b1; pending <= 1'b0;", "if (txing) begin tx_done <= 1'b1; pending <= 1'b1;", "tx_bits", "done"),
    ("received_bit_order", "rx_wdata <= {rbyte[6:0], b};", "rx_wdata <= {b, rbyte[6:0]};", "rx_frames", "frames"),
    ("ack_one_bit_late", "ACK:             can_tx <= (txing || crc_err) ? 1'b1 : 1'b0;\n                EFLAG:", "ADEL:            can_tx <= (txing || crc_err) ? 1'b1 : 1'b0;\n                EFLAG:", "rx_frames", "frames"),
    ("start_in_third_gap_bit_missed", "if (!b) begin sof = 1'b1; txing <= pending && !busoff; end\n                    else if (n == 6'd2) st <= IDLE;", "if (!b && n != 6'd2) begin sof = 1'b1; txing <= pending && !busoff; end\n                    else if (n == 6'd2) st <= IDLE;", "rx_frames", "frames"),
    ("crc_not_checked", "if (b != crcsh[20]) crc_err <= 1'b1;", "", "rx_crc", "crc"),
    ("crc_error_still_acknowledged", "ACK:             can_tx <= (txing || crc_err) ? 1'b1 : 1'b0;", "ACK:             can_tx <= txing ? 1'b1 : 1'b0;", "rx_crc", "crc"),
    ("stuff_count_not_checked", "if (b != sc[2'd3 - k[1:0]]) crc_err <= 1'b1;", "", "rx_crc", "count"),
    ("stuff_error_not_seen", "if (b == last) e = 1'b1;\n                        if (mine_differs) e = 1'b1;", "if (mine_differs) e = 1'b1;", "rx_stuff", "stuff"),
    ("receiver_error_adds_2", "else if (rec != 8'hff) rec <= rec + 1'b1;", "else if (rec != 8'hff) rec <= rec + 2'd2;", "rx_stuff", "stuff"),
    ("error_flag_five_bits", "EFLAG:  begin if (n == 6'd5) st <= EWAIT;", "EFLAG:  begin if (n == 6'd4) st <= EWAIT;", "rx_stuff", "stuff"),
    ("fixed_stuff_bit_not_checked", "if (b == last) e = 1'b1;                                // a fixed stuff bit", "// a fixed stuff bit", "rx_form", "fsb"),
    ("crc_delimiter_not_checked", "CDEL: begin fast <= 1'b0; if (!b) e = 1'b1; else st <= ACK; end", "CDEL: begin fast <= 1'b0; st <= ACK; end", "rx_form", "cdel"),
    ("ack_of_two_bits_refused", "if (!b) begin if (ack_ext) e = 1'b1; else ack_ext <= 1'b1; end", "if (!b) begin e = 1'b1; end", "rx_form", "ack2"),
    ("ack_of_any_length", "if (!b) begin if (ack_ext) e = 1'b1; else ack_ext <= 1'b1; end", "if (!b) begin ack_ext <= 1'b1; end", "rx_form", "ack3"),
    ("end_of_frame_not_checked", "EOF: begin\n                    if (!b) e = 1'b1;\n                    else if (n == 6'd6)", "EOF: begin\n                    if (n == 6'd6)", "rx_form", "eof"),
    ("data_bit_error_not_seen", "rbyte <= {rbyte[6:0], b};\n                            if (mine_differs) e = 1'b1;", "rbyte <= {rbyte[6:0], b};", "tx_bit_error", "flag"),
    ("sender_error_adds_1", "tec <= tec + 9'd8;", "tec <= tec + 9'd1;", "tx_bit_error", "tec"),
    ("no_minus_1_after_success", "if (tec != 0) tec <= tec - 1'b1;", "", "tx_bit_error", "tec"),
    ("delimiter_seven_bits", "else if (n == 6'd7) begin st <= IFS; n <= 0; end", "else if (n == 6'd6) begin st <= IFS; n <= 0; end", "tx_bit_error", "again"),
    ("identifier_bit_error_is_lost_arbitration", "if (n <= 6'd11 && can_tx) txing <= 1'b0;", "if (n <= 6'd11) txing <= 1'b0;", "tx_bit_error", "idbit"),
    ("missing_ack_accepted", "ACK:  begin if (txing && b) begin e = 1'b1; e_ack = 1'b1; end else st <= ADEL; end", "ACK:  st <= ADEL;", "tx_no_ack", "active"),
    ("passive_at_129", "passive <= (tec >= 9'd128)", "passive <= (tec > 9'd128)", "tx_no_ack", "active"),
    ("alone_goes_bus_off", "if (!(passive && e_ack_r) && !busoff) tec", "if (!busoff) tec", "tx_no_ack", "passive"),
    ("esi_always_0", "1'b0, p_brs, passive, p_dlc}", "1'b0, p_brs, 1'b0, p_dlc}", "tx_no_ack", "passive"),
    ("passive_node_sends_active_flag", "EFLAG:           can_tx <= passive;", "EFLAG:           can_tx <= 1'b0;", "tx_no_ack", "passive"),
    ("passive_latched", "passive <= (tec >= 9'd128) || (rec >= 8'd128);", "passive <= passive || (tec >= 9'd128) || (rec >= 8'd128);", "tx_no_ack", "leave"),
    ("passive_at_tec_120", "passive <= (tec >= 9'd128)", "passive <= (tec >= 9'd120)", "bus_off", "to_passive"),
    ("passive_sender_error_not_counted", "if (!(passive && e_ack_r) && !busoff) tec", "if (!passive && !busoff) tec", "bus_off", "passive_flag"),
    ("never_bus_off", "busoff <= tec[8];", "busoff <= 1'b0;", "bus_off", "busoff"),
    ("bus_off_node_still_acknowledges", "if (busoff) begin st <= IDLE; txing <= 1'b0; can_tx <= 1'b1; end", "", "bus_off", "silent"),
    ("arbitration_ignored", "if (n <= 6'd11 && can_tx) txing <= 1'b0;", "if (1'b0) txing <= 1'b0;", "arbitration", "lose"),
    ("loser_does_not_resend", "if (!b) begin sof = 1'b1; txing <= pending && !busoff; end", "if (!b) begin sof = 1'b1; txing <= pending && !busoff; end\n                    else if (n == 6'd2 && pending) st <= SKIP;", "arbitration", "lose"),
    ("sender_resyncs_on_its_own_edges", "if (can_tx && tq > SYNC) tq", "if (tq > SYNC) tq", "arbitration", "win"),
    ("loser_overwrites_what_it_received", "rx_we <= 1'b1; rx_waddr <= byte_i[5:0];", "rx_we <= 1'b1; rx_waddr <= byte_i[5:0] ^ {5'd0, pending};", "arbitration", "two"),
    ("gap_of_four_bits", "else if (n == 6'd2) st <= IDLE;", "else if (n == 6'd3) st <= IDLE;", "back_to_back", "tx_gap"),
    ("request_during_a_frame_lost", "if (tx_req) begin pending <= 1'b1;", "if (tx_req && (st == IDLE || st == IFS || st == EOF)) begin pending <= 1'b1;", "back_to_back", "after_rx"),
    ("does_not_join_a_start_in_the_gap", "if (!b) begin sof = 1'b1; txing <= pending && !busoff; end", "if (!b) begin sof = 1'b1; txing <= 1'b0; end", "back_to_back", "join"),
    ("received_length_from_sender", "rx_id <= rh[19:9]; rx_dlc <= dlc_now;", "rx_id <= rh[19:9]; rx_dlc <= pending ? p_dlc : dlc_now;", "soak", "soak"),
    ("passive_at_rec_129", "(rec >= 8'd128)", "(rec > 8'd128)", "rec_rules", "to_passive"),
    ("passive_receiver_sends_active_flag", "EFLAG:           can_tx <= passive;", "EFLAG:           can_tx <= 1'b0;", "rec_rules", "passive_flag"),
]


# ---------------------------------------------------------------- building and running
def build(rtl, mdir, base=None):
    """Verilator -> a program. With base (an earlier build of another copy of the controller), the parts that do not
    depend on the controller's insides are taken from it instead of compiled again: Verilator's own library always,
    and the compiled can_fd_harness.cpp when the header it was compiled against (the controller's ports) comes out
    the same. Only the controller itself is compiled again: about 1 s of processor time instead of 9."""
    exe = V / "bin/verilator" if (V / "bin/verilator").exists() else shutil.which("verilator")
    env = dict(os.environ)
    if (V / "bin/verilator").exists():
        env["VERILATOR_ROOT"] = str(V / "share/verilator")
    cmd = [str(exe), "--cc", "--exe", "-Wno-fatal", "-CFLAGS", "-O1", "--top-module", "can_fd", "-Mdir", str(mdir),
           str(rtl), str(HERE / "can_fd_harness.cpp"), "-o", "t"]
    mdir = pathlib.Path(mdir)
    if not base:
        b = subprocess.run(cmd + ["--build"], env=env, capture_output=True, text=True)
    else:
        shutil.copytree(base, mdir, copy_function=shutil.copy2)
        (mdir / "t").unlink()
        b = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if not b.returncode:
            old = ["verilated.o", "verilated_threads.o"]
            if (mdir / "Vcan_fd.h").read_text() == (pathlib.Path(base) / "Vcan_fd.h").read_text():
                old.append("can_fd_harness.o")
            b = subprocess.run(["make", "-C", str(mdir), "-f", "Vcan_fd.mk"] + [x for o in old for x in ("-o", o)] + ["t"],
                               env=env, capture_output=True, text=True)
    if b.returncode or not (mdir / "t").exists():
        raise RuntimeError("Verilator failed:\n" + b.stdout[-1500:] + b.stderr[-1500:])
    return mdir / "t"


def run_prop(exe, name, seed):
    fn = {n: f for n, f, _ in PROPS}[name]
    t = time.time()
    try:
        lines = fn(exe, seed)
    except Exception:
        lines = [(False, "*", "the check itself stopped: " + traceback.format_exc(limit=3).strip().splitlines()[-1] + " | " + " / ".join(x.strip() for x in traceback.format_exc(limit=4).splitlines()[-4:-1]))]
    return name, lines, time.time() - t


def run_fault(args):
    tmp, base, rtl_text, k, seed_off = args
    name, find, put, prop, key = FAULTS[k]
    if find not in rtl_text:
        return name, False, "the text to break is not in can_fd.v any more"
    d = pathlib.Path(tmp) / f"m{k}"
    d.mkdir()
    (d / "can_fd.v").write_text(rtl_text.replace(find, put, 1))
    try:
        exe = build(d / "can_fd.v", d / "obj", base)
    except RuntimeError as e:
        return name, False, "the broken copy did not build: " + str(e)[-300:]
    seed = {n: s for n, _, s in PROPS}[prop] + seed_off
    _, lines, _ = run_prop(exe, prop, seed)
    hit = [text for ok, kk, text in lines if not ok and kk in (key, "*")]
    if hit:
        why = hit[0].split("FIRST FAILURE: ")[-1]
        return name, True, f"{prop}/{key} fails on it ({why[:150]})"
    return name, False, f"{prop}/{key} did NOT fail on it"


def run_fixed(args):
    """the properties again, on a copy of the controller with can_fd_proposed_fix.patch put on"""
    tmp, base, rtl, names, seed_off = args
    d = pathlib.Path(tmp) / "fixed"
    d.mkdir()
    if not shutil.which("patch"):
        return None, "the 'patch' program is not installed"
    r = subprocess.run(["patch", "-s", "-o", str(d / "can_fd.v"), str(rtl), str(HERE / "can_fd_proposed_fix.patch")], capture_output=True, text=True)
    if r.returncode:
        return None, "can_fd_proposed_fix.patch does not fit this can_fd.v any more"
    try:
        exe = build(d / "can_fd.v", d / "obj", base)
    except RuntimeError as e:
        return None, "the patched copy did not build: " + str(e)[-300:]
    seeds = {n: s for n, _, s in PROPS}
    return [run_prop(exe, n, seeds[n] + seed_off) for n in names], None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rtl", default=str(RTL))
    ap.add_argument("--only", action="append")
    ap.add_argument("--seed", type=int, default=0, help="added to every property's fixed seed")
    ap.add_argument("--no-planted", action="store_true")
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 2))
    a = ap.parse_args()
    if not ((V / "bin/verilator").exists() or shutil.which("verilator")):
        print("not run: Verilator is not installed"); sys.exit(2)
    t_all = time.time()
    rtl_text = pathlib.Path(a.rtl).read_text()
    fails = 0
    with tempfile.TemporaryDirectory(prefix="can_fd_test_") as tmp:
        try:
            exe = build(a.rtl, pathlib.Path(tmp) / "obj")
        except RuntimeError as e:
            print(f"  FAIL  can_fd.v does not build: {e}"); sys.exit(1)
        props = [(n, s + a.seed) for n, _, s in PROPS if not a.only or n in a.only]
        faults = [k for k, f in enumerate(FAULTS) if (not a.only or f[3] in a.only)] if not a.no_planted else []
        with concurrent.futures.ProcessPoolExecutor(a.jobs) as pool:
            jobs = [pool.submit(run_prop, exe, n, s) for n, s in props]
            fjobs = [pool.submit(run_fault, (tmp, str(pathlib.Path(tmp) / "obj"), rtl_text, k, a.seed)) for k in faults]
            xjob = None if a.no_planted else pool.submit(run_fixed, (tmp, str(pathlib.Path(tmp) / "obj"), a.rtl, [n for n, _ in props], a.seed))
            failed = []
            print(f"can_fd.v ({a.rtl}) against canfd_ref.py and the CAN error rules; the tester is this script")
            for j in jobs:
                name, lines, took = j.result()
                for ok, key, text in lines:
                    fails += not ok
                    if not ok: failed.append((name, key))
                    print(f"  {'PASS' if ok else 'FAIL'}  {name}/{key}: {text}")
            if fjobs:
                print("planted faults: one line of a copy of can_fd.v changed; the named check must fail on it")
            for j in fjobs:
                name, ok, text = j.result()
                fails += not ok
                print(f"  {'PASS' if ok else 'FAIL'}  planted {name}: {text}")
            if xjob:
                res, why = xjob.result()
                print("the proposed fix: can_fd_proposed_fix.patch on a copy of can_fd.v; every line must pass on it")
                if res is None:
                    print(f"  ----  not run: {why}")
                else:
                    got = {(name, key): (ok, text) for name, lines, _ in res for ok, key, text in lines}
                    for nk in failed:                               # the lines that fail above: seen to pass here
                        ok, text = got.get(nk, (False, "no such line in the run on the patched copy"))
                        fails += not ok
                        print(f"  {'PASS' if ok else 'FAIL'}  fixed {nk[0]}/{nk[1]}: " + ("passes on the patched copy" if ok else "still fails on the patched copy: " + text.split("FIRST FAILURE: ")[-1]))
                    rest = [(nk, v[1]) for nk, v in got.items() if not v[0] and nk not in failed]
                    fails += len(rest)
                    for nk, text in rest:
                        print(f"  FAIL  fixed {nk[0]}/{nk[1]}: passes on can_fd.v but FAILS on the patched copy: " + text.split("FIRST FAILURE: ")[-1])
                    if not rest:
                        print(f"  PASS  fixed, all the rest: the other {len(got) - len(failed)} lines pass on the patched copy too")
    print(f"{'FAILED: ' + str(fails) + ' line(s)' if fails else 'all passed'} in {time.time() - t_all:.0f} s")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
