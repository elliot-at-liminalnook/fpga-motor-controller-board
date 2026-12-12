#!/usr/bin/env python3
"""A randomised, self-checking test of the CAN registers, rtl/can_regs2.v, with the CAN FD controller
(../can/can_fd.v) under it.

How it works. Verilator turns the Verilog into C++ ("Verilator" is an open-source simulator for Verilog). The test
bench has what the board has: two can_regs2 sharing a single can_fd through can_pair, identifiers 0x100 and 0x110.
A separate can_fd plays the host. This file writes a script of frames and input changes from a fixed
seed, can_regs2_harness.cpp plays it and records every output change with its clock number, and the MODEL below
(a table of the registers written from the comment at the top of can_regs2.v, not from its code) says what the
record should have been. Every output of both channels is compared with the model at every clock on which
anything happened, so a frame that should be ignored and is not shows up as a change nobody asked for.

Every property has a PLANTED FAULT: a copy of the Verilog with one thing changed, which the test must fail on, in
the section that property belongs to. A check that cannot fail proves nothing.

What this does NOT cover:
  - the controller's own bit timing, error counters, bus-off, clock tolerance: ../can/check.py is for those.
    Here the host and the channels share one clock and the wire has no delay.
  - the host is another copy of can_fd.v, so a mistake both ends share would not show. Part 12 narrows that: it
    sends frames made by the Python reference encoder (which matches frames recorded from a commercial
    interface, ../can/reference_check.py) and compares a reply with it bit for bit. Only those few frames.
  - frames with 29-bit identifiers, classic CAN frames, remote frames: can_fd.v skips them, not tested here.
  - what the rest of the design does with the registers (channel_core.v, identify.v), or the values' meaning.
  - the test looks inside for two things only: each channel's state-machine step (to time an input change to
    the exact clock) and its controller's error flag.

Two reads of one channel sent back to back must both get replies. The second
read waits in the one-entry queue. A third simultaneous request is outside this test.

Run: python3 fpga/dual/tests/test_can_regs2.py        (exit 0 pass, 1 fail, 2 not run)
"""
import bisect
import concurrent.futures
import os
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REGS = ROOT / "fpga" / "dual" / "rtl" / "can_regs2.v"
CANFD = ROOT / "fpga" / "can" / "can_fd.v"
sys.path.insert(0, str(ROOT / "fpga" / "can"))
import canfd_ref as ref                                                             # noqa: E402

ID = [0x100, 0x110]                     # as dual_top.v: CAN_ID and CAN_ID + 16
SEEDS = [1, 2, 3]
DLC_LEN = ref.DLC_LEN
NBT = 36                                # clocks per bit at the slow rate (can_fd.v's default)

# can_regs2's ports: (name, bits)
INPUTS = [("rst", 1), ("ident_load", 1), ("ident_load_m", 1), ("ident_load_f", 1), ("ident_kff", 16),
          ("ident_pairs", 6), ("ident_offset", 13), ("ident_dir", 1), ("ident_kp", 16), ("ident_ki", 16),
          ("ident_dv", 16), ("ident_di", 16), ("ident_dvq", 16), ("ident_ds", 16), ("ident_tau", 16),
          ("ident_moved", 32), ("ident_flags", 9), ("vbus", 12), ("proof_word", 16), ("speed_guard_word", 16), ("pack_word",16), ("draw_limit",16), ("return_limit",16), ("measured_bus",16), ("budget", 16), ("effective_limit", 16), ("temp_board", 12), ("temp_motor", 12), ("speed", 16), ("position", 16), ("status", 16),
          ("id", 16), ("iq", 16), ("angle", 16)]
OUTPUTS = [("run_req", 1), ("clear_fault", 1), ("heartbeat", 1), ("iq_cmd", 16), ("id_cmd", 16), ("kp", 16),
           ("ki", 16), ("target", 16), ("g1", 16), ("g2", 16), ("aux", 16), ("pairs", 6), ("offset", 13), ("dir", 1),
           ("ident_start", 1), ("i_test", 16), ("kff", 16), ("batt_max", 16), ("regen_max", 16), ("i_max", 16), ("speed_max", 16)]
IN_BITS = dict(INPUTS)
PULSES = ("clear_fault", "heartbeat", "ident_start")        # outputs that last one clock

# ---------------------------------------------------------------------------------------------------------------
# THE MODEL: the registers, from the comment at the top of can_regs2.v.
RESET = {n: 0 for n, _ in OUTPUTS}
RESET.update(pairs=7, i_max=11916)      # "60 A after reset": 11916 is the value can_regs2.v gives; the scale is not checked here
WRITE = {1: ("iq_cmd", 0xFFFF), 2: ("id_cmd", 0xFFFF), 3: ("kp", 0xFFFF), 4: ("ki", 0xFFFF), 6: ("aux", 0xFFFF),
         7: ("target", 0xFFFF), 12: ("g1", 0xFFFF), 13: ("g2", 0xFFFF), 17: ("i_test", 0xFFFF), 18: ("pairs", 0x3F),
         19: ("offset", 0x1FFF), 20: ("dir", 1), 29: ("kff", 0xFFFF), 30: ("batt_max", 0xFFFF),
         31: ("regen_max", 0xFFFF), 32: ("i_max", 0xFFFF), 38: ("speed_max", 0xFFFF)}
READ_IN = {8: ("status", 0xFFFF), 9: ("id", 0xFFFF), 10: ("iq", 0xFFFF), 11: ("angle", 0xFFFF), 14: ("speed", 0xFFFF),
           15: ("position", 0xFFFF), 21: ("ident_dv", 0xFFFF), 22: ("ident_di", 0xFFFF), 23: ("ident_tau", 0xFFFF),
           24: ("ident_moved", 0xFFFF), 25: ("ident_dvq", 0xFFFF), 26: ("ident_ds", 0xFFFF),
           27: ("ident_flags", 0x1FF), 28: ("vbus", 0xFFF), 33: ("proof_word", 0xFFFF),
           34: ("temp_board", 0xFFF), 35: ("temp_motor", 0xFFF), 36: ("budget", 0xffff), 37: ("effective_limit", 0xffff), 39: ("speed_guard_word", 0xffff),
           40: ("pack_word",0xffff), 41: ("draw_limit",0xffff), 42: ("measured_bus",0xffff), 43: ("return_limit",0xffff)}
WRITABLE = sorted(WRITE)
LOADS = {"ident_load": [("kp", "ident_kp"), ("ki", "ident_ki")],                    # what each "load" input copies in
         "ident_load_f": [("kff", "ident_kff")],
         "ident_load_m": [("pairs", "ident_pairs"), ("offset", "ident_offset"), ("dir", "ident_dir")]}
LOAD_REGS = {"ident_load": [3, 4], "ident_load_f": [29], "ident_load_m": [18, 19, 20]}


def model_read(addr, out, inp):
    a = addr & 0x3F                     # six address bits; bit 6 of the byte is not looked at, bit 7 means "write"
    if a in WRITE:
        return out[WRITE[a][0]]
    if a in READ_IN:
        name, mask = READ_IN[a]
        return inp[name] & mask
    return 0                            # 0 (control), 5 (heartbeat), 16 (identify) and 44..63 read as 0


def model_write(addr, value, out, status):
    a = addr & 0x3F
    if (status & 0x14) == 0x14:
        if a==0 and not (value & 1):
            out["run_req"] = 0
        return
    if a == 0:
        out["run_req"] = value & 1
        out["clear_fault"] = (value >> 1) & 1
    elif a == 5:
        out["heartbeat"] = 1
    elif a == 16:
        out["ident_start"] = value & 1
    elif a == 38 and (out["run_req"] or status & 4):
        return
    elif a in WRITE:
        name, mask = WRITE[a]
        out[name] = value & mask


SECTIONS = [    # (name, what it shows, errors on the wire expected)
    ("reset_values", "reset from a random starting state: every register 0, pole pairs 7, winding limit 11916", False),
    ("registers", "every address 0-63 written and read back on both channels; bit 6 of the address byte ignored; "
                  "writes to read-only and unused addresses change nothing", False),
    ("inputs", "the read-only registers (8-11, 14, 15, 21-28) return the inputs, cut to their width", False),
    ("wrong_id", "frames with any other identifier are ignored (no change, no reply)", False),
    ("wrong_len", "frames of any length but 3 bytes are ignored (no change, no reply)", False),
    ("flight_write", "a write sent straight after a read: the write lands, the reply carries the value from before it", False),
    ("flight_held", "a reply carries the value at the clock the read was taken, whatever the input does after", False),
    ("flight_gap", "a write arriving at any moment while a reply is waiting or on the wire: both come through", False),
    ("b2b_reads", "two reads of one channel sent back to back: both are answered", False),
    ("two_nodes", "two channels on one wire: each answers only its own identifier, replies do not collide", False),
    ("pulses", "heartbeat, clear-faults and start-identify last exactly one clock, and only on their own write", False),
    ("reset_mid", "reset in mid-operation (idle, mid-frame, reply waiting, reply on the wire): reset values, "
                  "no stale reply, and the channel works afterwards", True),
    ("ident", "the identify 'load' inputs overwrite their registers; a CAN write on the same clock wins", False),
    ("enc_good", "frames from the Python reference encoder are obeyed, and a reply matches it bit for bit", False),
    ("enc_bad", "a frame with one checksum bit wrong is not obeyed", True),
    ("no_peer", "each reply needs a peer ACK and retries when that peer returns", True),
    ("soak", "everything above mixed at random", False),
]
ERRORS_OK = {n for n, _, e in SECTIONS if e}


def run_model(lines, injected):
    """Replay the harness's record against the model. Returns (failures, counts): failures is a list of
    (section, text); counts[section] = [frames delivered, frames acted on, replies checked]."""
    by_cycle = {}

    def at(c):
        return by_cycle.setdefault(c, [])

    high = {}
    for line in lines:
        w = line.split()
        c = int(w[1])
        at(c).append(w)
        if w[0] == "S6":
            at(c + 1)                                       # one clock later the one-clock outputs must be back at 0
        if w[0] == "I" and w[3] in ("ident_load", "ident_load_m", "ident_load_f"):
            key = (w[2], w[3])
            if int(w[4]):
                high.setdefault(key, c)
            elif key in high:
                for cc in range(high.pop(key), c):
                    at(cc)                                  # a held load input acts on every clock
    fails, counts = [], {}
    sec = "start"
    inp = [{n: 0 for n, _ in INPUTS} for _ in ID]
    out = [dict(RESET) for _ in ID]
    act = [{} for _ in ID]
    known = [False, False]
    pending = [[], []]                  # reads whose replies the host has not yet seen, oldest first: (address byte, value, clock)
    missing_ack = False
    host_rst = True                     # the host's controller starts in reset
    expect = [None, None]               # a frame this channel must act on: (first clock, last clock, the three bytes)
    last_error = -1
    release = [0, 0]                    # the clock each channel's reset was last let go
    frames, expect_hr, bus_c, bus_v, bitchecks = {}, [], [], [], []

    def fail(text, where=None):
        fails.append((where or sec, text))

    def count(i):
        counts.setdefault(sec, [0, 0, 0])[i] += 1

    def close_section():
        for ch in range(2):
            for p in pending[ch]:
                fail(f"ch{ch}: the read of address 0x{p[0]:02x} taken at clock {p[2]} was never answered")
            pending[ch] = []
        for e in expect_hr:
            fail(f"the host never received the injected frame {e}")
        expect_hr.clear()

    for c in sorted(by_cycle):
        evs = by_cycle[c]
        for ch in range(2):
            if expect[ch] and c > expect[ch][1]:
                fail(f"ch{ch}: a frame for it ({bytes(expect[ch][2]).hex()}) was delivered by clock {expect[ch][1] - 14} and never acted on")
                expect[ch] = None
        for w in evs:
            if w[0] == "SEC":
                close_section()
                sec = w[2]
            elif w[0] == "T":
                frames[int(w[2])] = (c, int(w[3], 16), int(w[4]), [] if w[6] == "-" else list(bytes.fromhex(w[6])))
            elif w[0] == "J":
                ident, dlc, data, good = injected[int(w[3])]
                n = int(w[2])
                if good:
                    expect_hr.append((ident, dlc, data))
                    count(0)
                    for ch in range(2):
                        if ident == ID[ch] and dlc == 3:
                            expect[ch] = (c + n - 80, c + n + 40, data)
                            if not data[0] & 0x80:
                                bitchecks.append((ch, c + n - NBT))
            elif w[0] == "I":
                inp[int(w[2])][w[3]] = int(w[4])
                if w[3] == "rst" and not int(w[4]):
                    release[int(w[2])] = c
            elif w[0] == "HRST":
                if sec == "no_peer" and not int(w[2]) and not missing_ack:
                    fail("reply did not report a missing ACK with the only peer in reset")
                missing_ack = False
                host_rst = bool(int(w[2]))
        # ---- this clock edge
        s6 = {int(w[2]) for w in evs if w[0] == "S6"}
        for ch in range(2):
            if inp[ch]["rst"]:
                # The state machine may happen to stand at step 6 on a reset clock (the starting state is random):
                # that is not an action. If a frame were obeyed during reset, the outputs below would show it.
                out[ch] = dict(RESET)
                pending[ch] = []
                expect[ch] = None
                known[ch] = True
                continue
            for p in PULSES:
                out[ch][p] = 0
            payload = None
            if ch in s6:
                if expect[ch] and expect[ch][0] <= c <= expect[ch][1]:
                    payload, expect[ch] = expect[ch][2], None
                    count(1)
                else:
                    fail(f"ch{ch}: acted on a frame at clock {c}, and no frame for it had been delivered")
            held = model_read(payload[0], out[ch], inp[ch]) if payload else 0       # a read sees the values before this edge
            for load, pairs in LOADS.items():
                if inp[ch][load]:
                    for reg, src in pairs:
                        out[ch][reg] = inp[ch][src] & ((1 << IN_BITS[src]) - 1)
            if payload:
                if payload[0] & 0x80:
                    model_write(payload[0], payload[1] << 8 | payload[2], out[ch], inp[ch]["status"])  # after the loads: the write wins
                else:
                    pending[ch].append((payload[0], held, c))               # every read is owed a reply, in order
        # ---- what the harness saw after this edge
        for w in evs:
            if w[0] == "HD":
                t, ident, dlc, data = frames[int(w[2])]
                count(0)
                for ch in range(2):
                    # There is one physical controller on the board. A
                    # reset before ACK now causes a real host retry. Keep
                    # rejecting partial frames. A fresh acknowledged copy
                    # requires a host error and time for another frame
                    # after reset, even with BRS (at least 38 slow bits).
                    retried = t < last_error < c and c-release[ch] >= 38*NBT
                    if ident == ID[ch] and dlc == 3 and not inp[ch]["rst"] and (release[ch] <= t or retried):
                        if expect[ch]:
                            fail(f"ch{ch}: two frames delivered before the first was acted on (clock {c})")
                        expect[ch] = (c + 1, c + 14, data)
            elif w[0] == "O":
                act[int(w[2])][w[3]] = int(w[4])
            elif w[0] == "B":
                bus_c.append(c)
                bus_v.append(int(w[2]))
            elif w[0] == "HE":
                last_error = c
                if sec not in ERRORS_OK and not host_rst:
                    fail(f"the host's controller found an error on the wire at clock {c}")
            elif w[0] == "NE" and sec == "no_peer" and host_rst:
                missing_ack = True
            elif w[0] == "NE" and sec not in ERRORS_OK and not inp[int(w[2])]["rst"]:
                fail(f"ch{w[2]}: its controller found an error on the wire at clock {c}")
            elif w[0] == "TIMEOUT":
                fail(f"timed out waiting ({w[2]}) at clock {c}")
        for ch in range(2):
            if known[ch]:
                for name, _ in OUTPUTS:
                    if act[ch].get(name) != out[ch][name]:
                        fail(f"ch{ch}: {name} is {act[ch].get(name)} at clock {c}, the model says {out[ch][name]}")
                        if name not in PULSES and name in act[ch]:
                            out[ch][name] = act[ch][name]                           # carry on from what is there
        for w in evs:
            if w[0] != "HR":
                continue
            got = (int(w[2], 16), int(w[3]), [] if w[4] == "-" else list(bytes.fromhex(w[4])))
            if got in expect_hr:
                expect_hr.remove(got)
                continue
            for ch in range(2):
                if pending[ch] and got[0] == ID[ch] + 1:
                    wants = [[p[0], p[1] >> 8, p[1] & 0xFF] for p in pending[ch]]
                    later = [k for k in range(1, len(wants)) if got[1] == 3 and got[2] == wants[k]]
                    if (got[1] != 3 or got[2] != wants[0]) and later:
                        for p in pending[ch][:later[0]]:                            # a later read's reply came instead
                            fail(f"ch{ch}: the read of address 0x{p[0]:02x} taken at clock {p[2]} was never answered: the reply "
                                 f"that came at clock {c} ({bytes(got[2]).hex()}) is the one to the read taken at clock "
                                 f"{pending[ch][later[0]][2]}, which arrived before the first reply had gone out")
                        del pending[ch][:later[0]]
                    want = [pending[ch][0][0], pending[ch][0][1] >> 8, pending[ch][0][1] & 0xFF]
                    if got[1] != 3 or got[2] != want:
                        fail(f"ch{ch}: the reply to the read taken at clock {pending[ch][0][2]} is {got[1]} bytes {bytes(got[2]).hex()}, "
                             f"the model says 3 bytes {bytes(want).hex()}")
                    count(2)
                    # bit for bit against the reference encoder, when this read came from it
                    for bc in [b for b in bitchecks if b[0] == ch]:
                        bitchecks.remove(bc)
                        i = bisect.bisect_left(bus_c, bc[1])
                        while i < len(bus_c) and bus_v[i] != 0:
                            i += 1
                        bits = [b for b, _ in ref.frame_bits(ID[ch] + 1, 3, want, brs=0, esi=0, ack=0)[0]]
                        if i == len(bus_c):
                            fail(f"ch{ch}: no reply seen on the wire")
                            break
                        seen = [bus_v[bisect.bisect_right(bus_c, bus_c[i] + NBT * k + NBT // 2) - 1] for k in range(len(bits))]
                        if seen != bits:
                            k = next(k for k in range(len(bits)) if seen[k] != bits[k])
                            fail(f"ch{ch}: the reply on the wire differs from the reference encoder's frame at bit {k} "
                                 f"(wire {seen[k]}, reference {bits[k]}), reply starting at clock {bus_c[i]}")
                    del pending[ch][0]
                    break
            else:
                fail(f"the host received a frame nobody should have sent at clock {c}: id 0x{got[0]:x}, {bytes(got[2]).hex() or 'no data'}")
    close_section()
    for ch in range(2):
        if expect[ch]:
            fail(f"ch{ch}: the last frame for it was never acted on")
    return fails, counts


# ---------------------------------------------------------------------------------------------------------------
# THE SCRIPT: what the host sends and what the inputs do, from a seed.
class Script:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.lines = []
        self.tag = 0
        self.injected = {}

    def add(self, *words):
        self.lines.append(" ".join(str(w) for w in words))

    def tx(self, ident, dlc, data, brs=None):
        self.tag += 1
        brs = self.r.randint(0, 1) if brs is None else brs
        self.add("tx", self.tag, f"{ident:x}", dlc, brs, bytes(data).hex() or "-")

    def done(self):
        self.add("waitdone", 60000)

    def quiet(self):
        self.add("quiet", 20 * NBT, 80000)

    def write(self, ch, addr, value, top=None):
        """A write frame. Bit 6 of the address byte is random unless given: the register must not care."""
        top = self.r.choice((0, 0x40)) if top is None else top
        self.tx(ID[ch], 3, [0x80 | top | addr, value >> 8, value & 0xFF])

    def read(self, ch, addr, top=None):
        top = self.r.choice((0, 0x40)) if top is None else top
        self.tx(ID[ch], 3, [top | addr, self.r.randrange(256), self.r.randrange(256)])

    def value(self):
        r = self.r
        return r.choice((0, 1, 2, 3, 0x7FFF, 0x8000, 0xFFFF, 0x00FF, 0xFF00)) if r.random() < 0.25 else r.randrange(65536)

    def set(self, ch, name, value):
        self.add("in", ch, name, value)

    def randomise_inputs(self, ch, extreme=False):
        for name, bits in INPUTS:
            if name != "rst" and not name.startswith("ident_load"):
                self.set(ch, name, (1 << bits) - 1 if extreme else self.r.getrandbits(bits))

    def reset(self, ch, clocks):
        self.set(ch, "rst", 1)
        self.add("tick", clocks)
        self.set(ch, "rst", 0)

    def fill(self, ch):
        for a in self.r.sample(WRITABLE, len(WRITABLE)):
            self.write(ch, a, self.r.randrange(1, 65536) | 1)
            self.done()
        self.write(ch, 0, 1)
        self.done()
        self.quiet()

    def inject(self, ident, dlc, data, brs, good=True):
        """A frame from the reference encoder, put on the wire level by level. good=False: one checksum bit wrong."""
        bits, _, _ = ref.frame_bits(ident, dlc, data, brs=brs, esi=0, ack=1)
        if not good:
            n_crc = 4 + (17 if DLC_LEN[dlc] <= 16 else 21)
            first = len(bits) - 10 - (n_crc + (n_crc + 3) // 4)     # where the checksum field starts
            # not a fixed stuff bit (every fifth, from the first) and not the bit before one, so only the checksum is wrong
            k = self.r.choice([i for i in range(6, n_crc + n_crc // 4) if i % 5 in (1, 2, 3)])
            bits[first + k] = (1 - bits[first + k][0], bits[first + k][1])
        self.tag += 1
        self.injected[self.tag] = (ident, dlc, list(data), good)
        self.add("inj", self.tag, "".join(str(b) for b in ref.samples(bits)))

    # ---- the sections
    def build(self):
        r = self.r
        self.add("sec", "reset_values")
        self.add("hrst", 1)
        for ch in range(2):
            self.set(ch, "rst", 1)
        self.add("tick", 4)
        self.add("hrst", 0)
        for ch in range(2):
            self.set(ch, "rst", 0)
        self.add("tick", 16 * NBT)
        self.quiet()

        self.add("sec", "registers")
        for ch in range(2):
            self.randomise_inputs(ch)
        for ch in range(2):
            for a in r.sample(range(64), 64):               # write one, read it straight back
                self.write(ch, a, self.value())
                self.done()
                self.read(ch, a)
                self.done()
                self.quiet()
        for rnd in range(2):                                # write them all, then read them all: one must not disturb another
            for ch in range(2):
                for a in r.sample(range(64), 64):
                    self.write(ch, a, self.value(), top=0x40 if rnd else 0)
                    self.done()
            for ch in range(2):
                for a in r.sample(range(64), 64):
                    self.read(ch, a, top=0 if rnd else 0x40)
                    self.done()
                    self.quiet()
        for ch in range(2):                                 # all ones into every address
            for a in range(64):
                self.write(ch, a, 0xFFFF)
                self.done()
            for a in WRITABLE:
                self.read(ch, a)
                self.done()
                self.quiet()

        self.add("sec", "inputs")
        for rnd in range(3):
            for ch in range(2):
                self.randomise_inputs(ch, extreme=(rnd == 1))
                for a in r.sample(sorted(READ_IN), len(READ_IN)):
                    self.read(ch, a)
                    self.done()
                    self.quiet()

        self.add("sec", "wrong_id")
        near = [ID[ch] ^ (1 << b) for ch in range(2) for b in range(11)] + [ID[0] + 1, ID[1] + 1, 0, 0x7FF, 0xFF, 0x10F]
        for i in range(70):
            ident = r.choice(near) if r.random() < 0.7 else r.randrange(0x800)
            if r.random() < 0.8:
                self.tx(ident, 3, [0x80 | r.choice(WRITABLE + [0, 5, 16]), r.randrange(256), r.randrange(256) | 3])
            else:
                self.tx(ident, 3, [r.choice(WRITABLE), 0, 0])
            self.done()
            self.quiet()

        self.add("sec", "wrong_len")
        for i in range(60):
            dlc = r.choice([d for d in range(16) if d != 3])
            data = [r.randrange(256) for _ in range(DLC_LEN[dlc])]
            if data:
                data[0] = (0x80 if r.random() < 0.8 else 0) | r.choice(WRITABLE + [0, 5, 16])
            if len(data) > 2:
                data[2] |= 3
            self.tx(ID[r.randrange(2)], dlc, data)
            self.done()
            self.quiet()

        self.add("sec", "flight_write")
        # With a common transmitter the first reply is already copied
        # into can_fd by the time any write can land. Occupy it with
        # channel 1, then let two lower IDs win arbitration. Channel 0
        # must hold 0x1234 in its own reply buffer across the overwrite.
        for op, args in [(self.write, (0, 1, 0x1234)), (self.read, (1, 1)),
                         (self.read, (0, 1)), (self.write, (0, 1, 0xabcd))]:
            op(*args)
            self.done()
        self.quiet()
        self.read(0, 1)
        self.done()
        self.quiet()
        for i in range(30):
            ch, a = r.randrange(2), r.choice(WRITABLE)
            self.read(ch, a)
            self.done()
            self.write(ch, a, self.value())                 # no gap: it beats the reply to the wire (lower identifier)
            self.done()
            self.quiet()

        self.add("sec", "flight_held")
        for i in range(40):
            ch, a = r.randrange(2), r.choice(sorted(READ_IN))
            self.read(ch, a)
            step, k = r.choice([(4, 0), (5, 0), (6, 0), (6, 1), (6, 2), (6, 3), (6, 40), (6, 400)])
            self.add("at", ch, step, k, 60000)              # (6, 0): the input changes on the very clock the read is taken
            self.set(ch, READ_IN[a][0], r.getrandbits(IN_BITS[READ_IN[a][0]]))
            self.done()
            self.quiet()

        self.add("sec", "flight_gap")
        for i in range(50):
            ch, a = r.randrange(2), r.choice(WRITABLE)
            self.read(ch, a)
            self.done()
            self.add("tick", r.choice((0, 1, 5, 9, 10, 11, 60, 100, 110, 120)) if r.random() < 0.5 else r.randrange(4500))
            self.write(ch if r.random() < 0.7 else 1 - ch, a if r.random() < 0.7 else r.choice(WRITABLE), self.value())
            self.done()
            self.quiet()

        self.add("sec", "b2b_reads")
        for i in range(10):
            ch = r.randrange(2)
            a, b = r.sample(WRITABLE, 2)
            self.read(ch, a)
            self.done()
            self.read(ch, b)
            self.done()
            self.quiet()

        self.add("sec", "two_nodes")
        for i in range(10):                                 # first reply already in the shared transmitter
            self.read(1, r.choice(WRITABLE))
            self.done()
            self.read(0, r.choice(WRITABLE))
            self.done()
            self.quiet()
        self.traffic(100, wrong=False)
        self.quiet()   # drain both independently buffered replies before the next section

        self.add("sec", "pulses")
        # A prior randomized read can leave BOTH status inputs in
        # autonomous mode. Explicitly exercise each pulse in live mode
        # and again when only a stop is accepted. Keep the randomized
        # traffic that follows in live mode.
        for ch in (0, 1):
            for status in (0, 0x14, 0):
                self.set(ch, "status", status)
                for address, word in [(5,0), (0,1), (16,0), (16,1), (0,2)]:
                    self.write(ch,address,word)
                    self.done()
            self.quiet()
        for i in range(60):
            ch = r.randrange(2)
            kind = r.randrange(6)
            if kind == 0:
                self.write(ch, 5, self.value())
            elif kind == 1:
                self.read(ch, r.choice((0, 5, 16)))
            elif kind == 2:
                self.write(ch, 0, r.randrange(4) | r.randrange(65536) & ~3)
            elif kind == 3:
                self.write(ch, 16, r.randrange(65536))
            elif kind == 4:
                self.write(ch, r.choice(WRITABLE + [8, 21, 33, 63]), self.value())
            else:
                self.write(ch, 5, 0)
            self.done()
            if kind == 1 or r.random() < 0.5:                # after a read, wait for its reply (b2b_reads is where that is not done)
                self.quiet()
        self.quiet()

        self.add("sec", "reset_mid")
        for i in range(16):
            ch = r.randrange(2)
            kind = i % 5
            self.fill(ch)
            if kind == 0:                                   # idle
                self.reset(ch, r.randint(1, 5))
            elif kind == 1:                                 # a load input held through the reset, and let go after it or before
                load = r.choice(sorted(LOADS))
                self.randomise_inputs(ch)
                self.set(ch, load, 1)
                self.add("tick", 2)
                self.set(ch, "rst", 1)
                self.add("tick", 2)
                if i % 2:
                    self.set(ch, load, 0)
                self.add("tick", 2)
                self.set(ch, "rst", 0)
                self.add("tick", 2)
                self.set(ch, load, 0)
            elif kind == 2:                                 # in the middle of a frame meant for it (host retries after a missed ACK)
                self.write(ch, r.choice(WRITABLE), 0x5A5B)
                self.add("tick", r.randint(200, 2000))
                self.reset(ch, r.randint(1, 5))
                self.done()
            elif kind == 3:                                 # a reply waiting to go
                self.read(ch, r.choice(WRITABLE))
                self.done()
                self.add("tick", r.randint(20, 80))
                self.reset(ch, r.randint(1, 5))
            else:                                           # a reply on the wire: it is cut short, the host sees an error
                self.read(ch, r.choice(WRITABLE))
                self.done()
                self.add("tick", r.randint(400, 1500))
                self.reset(ch, r.randint(1, 5))
            self.add("tick", 40 * NBT)
            self.quiet()
            a = r.choice(WRITABLE)                          # and it works afterwards
            self.write(ch, a, self.value())
            self.done()
            self.read(ch, a)
            self.done()
            self.quiet()

        self.add("sec", "ident")
        for i in range(90):
            ch = r.randrange(2)
            load = r.choice(sorted(LOADS))
            self.randomise_inputs(ch)
            kind = r.randrange(4)
            a = r.choice(LOAD_REGS[load])
            if kind == 0:                                   # on its own
                self.add("tick", r.randint(1, 50))
                self.set(ch, load, 1)
                self.add("tick", r.randint(1, 3))
                self.set(ch, load, 0)
            else:
                if kind == 1:                               # a write to one of its registers, around the same clock
                    self.write(ch, a, self.value())
                elif kind == 2:                             # a read of one of its registers
                    self.read(ch, a)
                else:                                       # a write to some other register
                    self.write(ch, r.choice([x for x in WRITABLE if x not in LOAD_REGS[load]]), self.value())
                step, k = r.choice([(4, 0), (5, 0), (6, 0), (6, 0), (6, 0), (6, 1), (6, 2)])
                self.add("at", ch, step, k, 60000)
                self.set(ch, load, 1)
                self.add("tick", r.choice((1, 1, 1, 2, 3)))
                self.set(ch, load, 0)
                self.done()
            self.quiet()
            self.read(ch, a)
            self.done()
            self.quiet()

        self.add("sec", "enc_good")
        self.add("buslog", 1)
        for i in range(24):
            ch = r.randrange(2)
            a = r.choice(WRITABLE)
            v = self.value()
            if i % 2:
                self.inject(ID[ch], 3, [a, v >> 8, v & 0xFF], brs=r.randint(0, 1))
            else:
                self.inject(ID[ch], 3, [0x80 | a, v >> 8, v & 0xFF], brs=r.randint(0, 1))
            self.add("tick", 8 * NBT)
            self.quiet()
        self.add("buslog", 0)

        self.add("sec", "enc_bad")
        for i in range(12):
            ch = r.randrange(2)
            v = r.randrange(65536) | 1
            self.inject(ID[ch], 3, [0x80 | r.choice(WRITABLE), v >> 8, v & 0xFF], brs=r.randint(0, 1), good=False)
            self.add("tick", 40 * NBT)
            self.quiet()

        self.add("sec", "no_peer")
        for ch in range(2):
            self.read(ch, 12)
            self.done()
            self.add("hrst", 1)
            self.add("tick", 155 * NBT)
            self.add("hrst", 0)
            self.add("tick", 300 * NBT)
            self.quiet()

        self.add("sec", "soak")
        self.traffic(250, wrong=True)
        self.quiet()
        return self

    def traffic(self, n, wrong):
        """Random frames to both channels, some back to back. One rule: no second read of a channel until the wire
        has gone quiet (b2b_reads is where that case is tried)."""
        r = self.r
        unread = [False, False]
        for i in range(n):
            ch = r.randrange(2)
            x = r.random()
            if wrong and x < 0.15:
                self.tx(r.choice([ID[ch] ^ (1 << r.randrange(11)), r.randrange(0x800)]) if r.random() < 0.5 else ID[ch],
                        r.choice([d for d in range(9) if d != 3]), [0x80 | r.choice(WRITABLE)] * 8)
                self.lines[-1] = self.fix_len(self.lines[-1])
            elif x < 0.55:
                self.write(ch, r.choice(WRITABLE + [0, 5, 16]) if r.random() < 0.9 else r.randrange(64), self.value())
            else:
                if unread[ch]:
                    self.done()
                    self.quiet()
                    unread = [False, False]
                self.read(ch, r.randrange(33) if r.random() < 0.9 else r.randrange(64))
                unread[ch] = True
            self.done()
            y = r.random()
            if y < 0.4:
                self.quiet()
                unread = [False, False]
            elif y < 0.7:
                self.add("tick", r.randrange(5000))
            if wrong and r.random() < 0.3:
                c2 = r.randrange(2)
                name, bits = r.choice([p for p in INPUTS if p[0] != "rst" and not p[0].startswith("ident_load")])
                self.set(c2, name, r.getrandbits(bits))
            if wrong and r.random() < 0.15:
                c2 = r.randrange(2)
                load = r.choice(sorted(LOADS))
                self.set(c2, load, 1)
                self.add("tick", r.randint(1, 2))
                self.set(c2, load, 0)

    @staticmethod
    def fix_len(line):
        w = line.split()
        n = DLC_LEN[int(w[3])]
        w[5] = (w[5] * 8)[:2 * n] or "-"
        return " ".join(w)


# ---------------------------------------------------------------------------------------------------------------
# PLANTED FAULTS: (name, file, text to find, text to put, the sections that must fail, what it is)
FAULTS = [
    ("silent_error", "regs", ".error(error));", ".error()); assign error = 0;", ["no_peer"],
     "missing ACK error indication suppressed"),
    ("read_mux", "regs", "5'd12: rd = g1;", "5'd12: rd = g2;", ["registers"], "reading gain 1 returns gain 2"),
    ("write_reg", "regs", "5'd31: regen_max <= value;", "5'd31: batt_max <= value;", ["registers"],
     "a write to the charging limit lands in the drawing limit"),
    ("five_bit_addr", "regs", "case (addr[5:0])", "case ({1'b0, addr[4:0]})", ["registers"],
     "the address cut to five bits (the fault of 2026-12-10: 32 taken for 0)"),
    ("seven_bit_addr", "regs", "case (addr[5:0])", "case (addr[6:0])", ["registers"],
     "bit 6 of the address byte looked at"),
    ("write_readonly", "regs", "default: ;", "default: aux <= value;", ["registers"],
     "a write to a read-only or unused address lands in the settings register"),
    ("read_only_mux", "regs", "5'd14: rd = speed;", "5'd14: rd = position;", ["inputs"], "reading speed returns position"),
    ("vbus_width", "regs", "rd = {4'd0, vbus};", "rd = {vbus, 4'd0};", ["inputs"], "the bus voltage code shifted up four bits"),
    ("id_low_bit", "regs", "rx_id == ID &&", "rx_id[10:1] == ID[10:1] &&", ["wrong_id"],
     "the identifier's lowest bit not compared (a channel obeys its own reply's identifier)"),
    ("any_len", "regs", "&& rx_dlc == 4'd3", "&& rx_dlc >= 4'd3", ["wrong_len"], "frames longer than 3 bytes obeyed"),
    ("short_len", "regs", "&& rx_dlc == 4'd3", "&& rx_dlc <= 4'd3", ["wrong_len"], "frames shorter than 3 bytes obeyed"),
    ("write_spoils_reply", "regs", "if (addr[7]) begin\n                    step <= 4'd0;",
     "if (addr[7]) begin\n                    step <= 4'd0; held[15:8] <= hi;",
     ["flight_write", "flight_gap"], "a write overwrites a byte of the reply that is waiting"),
    ("reply_not_held", "regs", "tx_wdata <= held[7:0];", "tx_wdata <= rd[7:0]; held[7:0] <= rd[7:0];", ["flight_held"],
     "the reply's low byte read two clocks after the high byte"),
    ("id_bit4", "regs", "rx_id == ID &&", "(rx_id | 11'h010) == (ID | 11'h010) &&", ["two_nodes"],
     "bit 4 of the identifier not compared: each channel obeys the other's frames"),
    ("same_reply_id", "regs", ".tx_id(id)", ".tx_id(11'h101)", ["two_nodes"],
     "both channels reply with identifier 0x101"),
    ("autonomous_reconnect", "regs", "if (status[4] && status[2]) begin", "if (1'b0) begin",
     ["pulses"], "autonomous control accepts live commands before stop"),
    ("heartbeat_value", "regs", "5'd5: heartbeat <= 1'b1;", "5'd5: heartbeat <= value[0];", ["pulses"],
     "the heartbeat depends on the value written"),
    ("heartbeat_sticks", "regs", "clear_fault <= 1'b0; heartbeat <= 1'b0; tx_req", "clear_fault <= 1'b0; tx_req", ["pulses"],
     "the heartbeat output never goes back to 0"),
    ("clear_fault_bit", "regs", "clear_fault <= value[1];", "clear_fault <= value[0];", ["pulses"],
     "clear-faults taken from bit 0"),
    ("ident_start_any", "regs", "5'd16: ident_start <= value[0];", "5'd16: ident_start <= 1'b1;", ["pulses"],
     "identify started by any write to 16, whatever the value"),
    ("reset_value", "regs", "i_max <= 16'sd11916;", "i_max <= 16'sd15093;", ["reset_values"],
     "the winding limit's reset value changed"),
    ("reset_pairs", "regs", "pairs <= 6'd7; offset", "pairs <= 6'd0; offset", ["reset_values"], "pole pairs 0 after reset"),
    ("not_reset", "regs", "i_test <= 0; kff <= 0;", "kff <= 0;", ["reset_values", "reset_mid"],
     "the identify test current not cleared by reset"),
    ("run_not_reset", "regs", "step <= 0; run_req <= 1'b0;", "step <= 0;", ["reset_mid"], "the run request survives a reset"),
    ("ident_swapped", "regs", "kp <= ident_kp; ki <= ident_ki;", "kp <= ident_ki; ki <= ident_kp;", ["ident"],
     "the two identified gains loaded the wrong way round"),
    ("ident_wrong_load", "regs", "if (ident_load_f && !rst)", "if (ident_load && !rst)", ["ident"],
     "the back-EMF constant loaded by the wrong input"),
    ("ident_beats_write", "regs", "5'd3: kp <= value;", "5'd3: if (!ident_load) kp <= value;", ["ident"],
     "the load wins over a CAN write on the same clock"),
    ("ident_offset_bits", "regs", "offset <= ident_offset;", "offset <= {1'b0, ident_offset[11:0]};", ["ident"],
     "the identified sensor offset loses its top bit"),
    ("reply_fast", "regs", ".tx_brs(1'b0)", ".tx_brs(1'b1)", ["enc_good"],
     "replies sent with the rate switch (the host still reads them; only the bit-for-bit comparison can tell)"),
    ("no_crc", "canfd", "if (b != crcsh[20]) crc_err <= 1'b1;", "", ["enc_bad"], "can_fd.v does not compare the checksum"),
]


def verilator():
    found = shutil.which("verilator")
    if found:
        return [found], {}
    home = pathlib.Path.home() / ".local" / "opt" / "arch-verilator" / "usr"
    if (home / "bin" / "verilator").exists():
        return [str(home / "bin" / "verilator")], {"VERILATOR_ROOT": str(home / "share" / "verilator")}
    return None, None


def write_bench(d):
    """can_regs2_tb.v and the table of port names the harness uses."""
    v = ["`default_nettype none", "// written by test_can_regs2.py",
         "module can_regs2_tb (", "    input  wire clk, inj, h_rst, h_req, h_brs, h_we,",
         "    input  wire [10:0] h_id, input wire [3:0] h_dlc, input wire [5:0] h_waddr, h_raddr, input wire [7:0] h_wdata,",
         "    output wire h_done, h_valid, h_err, bus, output wire [10:0] h_rid, output wire [3:0] h_rdlc, output wire [7:0] h_rdata,"]
    for ch in range(2):
        for n, b in INPUTS:
            v.append(f"    input  wire [{b - 1}:0] i{ch}_{n},")
        for n, b in OUTPUTS:
            v.append(f"    output wire [{b - 1}:0] o{ch}_{n},")
        v.append(f"    output wire [3:0] step{ch}, output wire nerr{ch}{',' if ch == 0 else ''}")
    v += [");", "    wire txb, txh;", "    assign bus = txb & txh & inj;      // any of them may pull the wire low",
          "    wire [8:0] tec; wire [7:0] rec; wire passive, busoff;",
          "    can_fd host (.clk(clk), .rst(h_rst), .can_rx(bus), .can_tx(txh), .tx_req(h_req), .tx_id(h_id), .tx_dlc(h_dlc),",
          "        .tx_brs(h_brs), .tx_we(h_we), .tx_waddr(h_waddr), .tx_wdata(h_wdata), .tx_done(h_done), .rx_valid(h_valid),",
          "        .rx_id(h_rid), .rx_dlc(h_rdlc), .rx_raddr(h_raddr), .rx_rdata(h_rdata), .tec(tec), .rec(rec),",
          "        .passive(passive), .busoff(busoff), .error(h_err));"]
    v += ["    wire frame, err; wire [1:0] requests, sent; wire [47:0] answers;",
          "    wire [3:0] indexes, length; wire [10:0] identifier; wire [7:0] received;",
          "    can_pair phy (.clk(clk), .rst(i0_rst || i1_rst), .can_rx(bus), .can_tx(txb),",
          "        .indexes(indexes), .requests(requests), .answers(answers), .sent(sent),",
          "        .frame(frame), .identifier(identifier), .length(length), .received(received), .error(err));"]
    for ch in range(2):
        ports = [".clk(clk)", ".can_rx(1'b1)", ".can_tx()", ".frame(frame)", f".sent(sent[{ch}])",
                 ".identifier(identifier)", ".length(length)", ".received(received)", f".index(indexes[{2*ch}+:2])",
                 f".reply(requests[{ch}])", f".answer(answers[{24*ch}+:24])"]
        ports += [f".{n}(i{ch}_{n})" for n, _ in INPUTS] + [f".{n}(o{ch}_{n})" for n, _ in OUTPUTS]
        v.append(f"    can_regs2 #(.ID(11'h{ID[ch]:x}), .SHARED(1)) u{ch} ({', '.join(ports)});")
        v.append(f"    assign step{ch} = u{ch}.step; assign nerr{ch} = err;")
    v.append("endmodule")
    (d / "can_regs2_tb.v").write_text("\n".join(v) + "\n")
    c = [f"static const int NIN = {len(INPUTS)}, NOUT = {len(OUTPUTS)};",
         "static const char *in_name[] = {" + ", ".join(f'"{n}"' for n, _ in INPUTS) + "};",
         "static const char *out_name[] = {" + ", ".join(f'"{n}"' for n, _ in OUTPUTS) + "};",
         "static void set_in(int ch, int f, uint32_t v) { switch (ch * NIN + f) {"]
    c += [f"    case {ch * len(INPUTS) + i}: top->i{ch}_{n} = v; break;" for ch in range(2) for i, (n, _) in enumerate(INPUTS)]
    c += ["} }", "static uint32_t get_out(int ch, int f) { switch (ch * NOUT + f) {"]
    c += [f"    case {ch * len(OUTPUTS) + i}: return top->o{ch}_{n};" for ch in range(2) for i, (n, _) in enumerate(OUTPUTS)]
    c += ["} return 0; }", "static int get_step(int ch) { return ch ? top->step1 : top->step0; }",
          "static int get_nerr(int ch) { return ch ? top->nerr1 : top->nerr0; }"]
    (d / "can_regs2_fields.inc").write_text("\n".join(c) + "\n")


def build(d, fault=None):
    """Build the simulator in folder d, from the real Verilog or from a copy with one fault planted."""
    d.mkdir(parents=True, exist_ok=True)
    src = {"regs": REGS.read_text(), "canfd": CANFD.read_text()}
    if fault:
        _, which, old, new, _, _ = fault
        if old not in src[which]:
            return None, f"the text to change was not found: {old!r}"
        src[which] = src[which].replace(old, new)
    (d / "can_regs2.v").write_text(src["regs"])
    (d / "can_fd.v").write_text(src["canfd"])
    write_bench(d)
    cmd, env = verilator()
    run = subprocess.run(
        cmd + ["--cc", "--exe", "--build", "-j", "2", "-O1", "--x-initial", "unique", "-Wno-fatal", "-Wno-WIDTH",
               "-Wno-CASEINCOMPLETE", "--top-module", "can_regs2_tb", "-Mdir", str(d / "obj"), "-CFLAGS", f"-O1 -I{d}",
               str(d / "can_regs2_tb.v"), str(d / "can_regs2.v"), str(d / "can_fd.v"), str(HERE / "can_regs2_harness.cpp")],
        env={**os.environ, **env}, capture_output=True, text=True)
    exe = d / "obj" / "Vcan_regs2_tb"
    if run.returncode or not exe.exists():
        return None, (run.stdout + run.stderr)[-3000:]
    return exe, ""


def simulate(exe, d, script, seed):
    (d / f"script{seed}.txt").write_text("\n".join(script.lines) + "\n")
    rec = d / f"record{seed}.txt"
    run = subprocess.run([str(exe), str(d / f"script{seed}.txt"), str(rec), f"+verilator+seed+{seed + 10}",
                          "+verilator+rand+reset+2"], capture_output=True, text=True, timeout=900)
    if run.returncode:
        return None, run.stderr[-2000:]
    return rec.read_text().splitlines(), ""


def planted(args):
    d, fault, lines, injected, seed = args
    exe, err = build(d, fault)
    if exe is None:
        return fault, None, err
    script = Script(seed)
    script.lines, script.injected = lines, injected
    try:
        record, err = simulate(exe, d, script, seed)
    except subprocess.TimeoutExpired:
        return fault, None, "the simulation did not end"
    if record is None:
        return fault, None, err
    fails, _ = run_model(record, injected)
    return fault, fails, ""


def main():
    t0 = time.time()
    cmd, _ = verilator()
    if cmd is None:
        print("not run: Verilator is not installed (`sudo pacman -S verilator`, or see sim/14_closed_loop/README.md)")
        return 2
    keep = os.environ.get("CAN_REGS2_BUILD")
    tmp = pathlib.Path(keep) if keep else pathlib.Path(tempfile.mkdtemp(prefix="can_regs2_"))
    ok = True
    try:
        print("can_regs2.v with can_fd.v under it: two channels (0x100, 0x110) and a host on one wire")
        scripts = {s: Script(s).build() for s in SEEDS}
        workers = max(2, min(8, (os.cpu_count() or 4) // 2))
        with concurrent.futures.ProcessPoolExecutor(workers) as pool:
            real = pool.submit(build, tmp / "real")
            s0 = SEEDS[0]
            jobs = [pool.submit(planted, (tmp / f"fault_{f[0]}", f, scripts[s0].lines, scripts[s0].injected, s0)) for f in FAULTS]
            exe, err = real.result()
            if exe is None:
                print("  FAIL  the simulator did not build:\n" + err)
                return 1
            sims = {s: pool.submit(simulate, exe, tmp / "real", scripts[s], s) for s in SEEDS}
            # ---- the real design
            all_fails, totals = {}, {}
            for s in SEEDS:
                record, err = sims[s].result()
                if record is None:
                    print(f"  FAIL  seed {s}: the simulation did not run: {err}")
                    return 1
                fails, counts = run_model(record, scripts[s].injected)
                for sec, text in fails:
                    all_fails.setdefault(sec, []).append(f"seed {s}: {text}")
                for sec, c in counts.items():
                    totals[sec] = [a + b for a, b in zip(totals.get(sec, [0, 0, 0]), c)]
            print(f"  seeds {SEEDS}; in brackets: frames delivered / frames a channel acted on / replies checked")
            for sec, text, _ in SECTIONS:
                bad = all_fails.pop(sec, [])
                c = totals.get(sec, [0, 0, 0])
                print(f"  {'FAIL' if bad else 'PASS'}  {text} [{c[0]} / {c[1]} / {c[2]}]")
                for b in bad[:6]:
                    print(f"          {b}")
                if len(bad) > 6:
                    print(f"          ... and {len(bad) - 6} more")
                ok &= not bad
            for sec, bad in all_fails.items():
                print(f"  FAIL  outside the sections ({sec}): {bad[0]}")
                ok = False
            # ---- the planted faults
            print(f"  planted faults (seed {s0}): each must fail in its own section")
            for job in jobs:
                fault, fails, err = job.result()
                name, _, _, _, targets, text = fault
                if fails is None:
                    print(f"  FAIL  planted fault not tried ({name}): {err}")
                    ok = False
                    continue
                hit = [f for f in fails if f[0] in targets]
                print(f"  {'PASS' if hit else 'FAIL'}  {'caught' if hit else 'NOT CAUGHT'}: {text} "
                      f"[{len(hit)} failures in {'/'.join(targets)}, {len(fails)} in all]")
                ok &= bool(hit)
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)
    print(f"{'PASS' if ok else 'FAIL'}  ({time.time() - t0:.0f} s)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
