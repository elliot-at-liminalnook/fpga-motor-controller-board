#!/usr/bin/env python3
"""The control and protection faults of the audit of 2026-12-10 (board/reviews/audit-2026-12-10.md), each as a
small case with an answer worked by hand, run on the real channel_core.v (and motion.v alone for finding 26).

Run:  python3 fpga/dual/tests/test_protection_audit.py            (a few minutes; exit 0 = all pass, 1 = a FAIL)
      python3 fpga/dual/tests/test_protection_audit.py --rtl DIR  another copy of fpga/ (with dual/rtl and trial/rtl)
      python3 fpga/dual/tests/test_protection_audit.py --only F3a,F8b

Written before the fixes (the project's rule: a failure seen becomes a case that fails first). Every case printed
FAIL on the RTL of the baseline commit; the output of that run is quoted in the commit message.

Terms. A "period" is one PWM period, 50 us (1,800 clocks at 36 MHz); channel_core acts once a period. Currents are
Q15 of 165 A (amps(a) below): 70 A = 13,902. The state is 0 OFF, 1 RUN, 2 RAMP (stopping). "No motor": every
phase reads zero current whatever the bridge does (a motor unplugged, phase leads open, a dead bridge). "Perfect
motor": the currents read are exactly the loop's own targets. The encoder is a stand-in moved at a set rate.

The stand-ins (protection_audit_harness.cpp) are not a motor: nothing here turns a rotor because of a current.
Closed-loop versions of findings 3 and 5 are in sim/15_limits, part 7.

Not covered here: findings 0/7 (the stop line read back) and 9/10 (the gate driver's registers), which are not
done; the board's hardware trip; anything about timing or fit.
"""
import argparse
import concurrent.futures
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
BUILD = ROOT / "fpga" / "dual" / "build" / "protection_audit"

FS = 165.0
PERIOD = 1800


def amps(a):
    return int(round(a / FS * 32768))


KP, KI = 2335, 2277                 # the current loop's gains of lessons 14 and 15
I_MAX = amps(70)                    # standalone fixture writes 13,902, above the Rev A ceiling
WAKE, ZERO = 24, 40                 # channel_core.v: periods of wake hold, then of zero measurement (ZERO_SKIP 8 + 32)
RAMP_STEP, TIMEOUT = 60, 200
N_LONG = 40000                      # channel_core.v (new): 2 s of periods, the most a brake-first hold or a stall may last
I_STILL = 4096                      # channel_core.v (new): bits 15:12 of iq_ref not all alike, 20.6 A
FW_ROOM = 1024                      # channel_core.v (new): field weakening's floor is i_max - 1,024 (5.2 A), room to brake
NEG_MAX = -I_MAX                    # symmetric two's complement limit, no extra negative step

START = f"""reset
set kp {KP}
set ki {KI}
set pairs 7
set i_max {I_MAX}
set hb 50
"""


def go(extra=""):
    """Run asked for; wait out the wake hold and the zero measurement."""
    return extra + "set run_req 1\nuntil state 1 400\nper 80\n"


CASES = {}


def case(name, finding, title):
    def deco(f):
        CASES[name] = (finding, title, f)
        return f
    return deco


def sh(out, tag):
    for line in out:
        if line.startswith(f"S {tag} "):
            return {k: int(v) for k, v in (kv.split("=") for kv in line.split()[2:])}
    return None


def waited(out, k):
    u = [line.split() for line in out if line.startswith("U ")]
    return (int(u[k][1]), u[k][2] == "1") if k < len(u) else (None, False)


# ---------------------------------------------------------------------------------------------------------------- 3
@case("F3a", 3, "no motor, field weakening 40 A, 15 A asked, then the host stops: the bridge must switch off")
def f3a():
    s = START + "set amps 0\n" + f"set aux {40 << 8}\nset iq_cmd {amps(15)}\n" + go() + "per 2000\nshow before\nset run_req 0\nuntil state 0 3000\nper 2\nshow after\n"
    # By hand: with no current flowing the d voltage saturates and the field-weakening sum sits at its floor,
    # -40 A x 198 = -7,920. The rotor is still, so "fast" (which now needs the rotor to turn) is low: the ordinary ramp
    # runs from -7,920 towards 0 at 60 a period, 132 periods, plus a period or two for the state to be seen: OFF after
    # 134 periods (allowed 130 to 140). Before the fix the state stayed at RAMP for ever ('fast' held it).
    def judge(out):
        n, ok = waited(out, 1)
        a = sh(out, "after")
        good = ok and 130 <= n <= 140 and a["fpga_en"] == 0 and a["gates"] == 0
        return good, f"OFF {n} periods after the stop (by hand 134, allowed 130 to 140), enable {a['fpga_en']}, gates {a['gates']}" if ok else f"still state {a['state']} after 3000 periods (enable {a['fpga_en']}): the stop never switched the bridge off"
    return s, judge


@case("F3b", 3, "no motor, field weakening 40 A, the heartbeat stops: the bridge must switch off")
def f3b():
    s = START + "set amps 0\n" + f"set aux {40 << 8}\nset iq_cmd {amps(15)}\n" + go() + "per 2000\nset hb 0\nuntil state 0 3000\nshow after\n"
    # By hand: the link counts as lost TIMEOUT = 200 periods after the last heartbeat (sent every 50, so 150 to 200
    # periods after they stop), then the 134-period ramp: OFF 284 to 336 periods after the last one is sent.
    def judge(out):
        n, ok = waited(out, 1)
        a = sh(out, "after")
        good = ok and 280 <= n <= 340
        return good, (f"OFF {n} periods after the heartbeats stopped (by hand 284 to 336)" if ok else
                      f"still state {a['state']} 3000 periods after the heartbeats stopped")
    return s, judge


@case("F3c", 3, "currents cannot follow but the encoder turns (field weakening held by speed): RAMP must end by the backstop, with a fault bit")
def f3c():
    s = (START + "set amps 0\n" + f"set aux {40 << 8}\nset iq_cmd {amps(15)}\nset rate 20\n" + go() + "per 500\nshow before\nset run_req 0\n"
         + f"until state 0 {N_LONG + 2000}\nper 2\nshow after\nset clear_fault 1\nper 1\nset clear_fault 0\nper 3\nshow cleared\n")
    # By hand: 20 counts a period x 7 pole pairs x 8 = an angle step of 1,120 a period, above the 256 that counts as
    # turning, so "fast" stays high in RAMP; the backstop ends RAMP after N_LONG = 40,000 periods (2 s): OFF after
    # 40,000 to 40,003 periods. Status bit 12 (brake-first hold ran out) is set, and a clear-faults in OFF clears it.
    def judge(out):
        n, ok = waited(out, 1)
        a, c = sh(out, "after"), sh(out, "cleared")
        bit = (a["status"] >> 12) & 1
        good = ok and N_LONG - 2 <= n <= N_LONG + 4 and bit == 1 and ((c["status"] >> 12) & 1) == 0
        return good, (f"OFF {n} periods after the stop (by hand {N_LONG} to {N_LONG + 3}); status bit 12 {bit}, after clear-faults {(c['status'] >> 12) & 1}"
                      if ok else f"still state {a['state']} {N_LONG + 2000} periods after the stop: RAMP never ends")
    return s, judge


# ---------------------------------------------------------------------------------------------------------------- C_LATE
@case("CL", "C_LATE", "phase C is read C_LATE / 256 of a period after A and B: C_LATE must match the link's own frame")
def c_late():
    s = START + "per 20\nshow end\n"
    # By hand (ads7038_link.v): chip select high 22 clocks, 12 bits of 4 clocks, 1 clock to latch = 71 clocks after A and
    # B; 71 / 1800 x 256 = 10.1, so C_LATE = 10. The harness measures the 71 from the converter frames themselves.
    def judge(out):
        e = sh(out, "end")
        want = round(e["cdelay"] / PERIOD * 256)
        good = e["cdelay"] == 71 and C_LATE_NOW[0] == want
        return good, f"phase C sampled {e['cdelay']} clocks after A and B (by hand 71) = {e['cdelay'] / PERIOD * 256:.1f} / 256; C_LATE is {C_LATE_NOW[0]} (by hand {want})"
    return s, judge


C_LATE_NOW = [None]


# ---------------------------------------------------------------------------------------------------------------- 4
@case("F4a", 4, "d-axis current asked (register 2) over the winding limit: held to i_max")
def f4a():
    s = START + f"set amps 1\nset id_cmd {amps(-82.5)}\nset iq_cmd {amps(10)}\n" + go() + "per 100\nshow end\n"
    # By hand: the d current is clipped to -i_max = -13,902 (i_max is 13,902 here: amps(70)); then no torque
    # current is left (iq_lim = 0).
    def judge(out):
        e = sh(out, "end")
        good = e["id_ref"] == NEG_MAX and e["iq_ref"] == 0 and e["state"] == 1
        return good, f"id_ref {e['id_ref']} (by hand {NEG_MAX}), iq_ref {e['iq_ref']} (by hand 0), state {e['state']}"
    return s, judge


@case("F4b", 4, "field weakening's maximum (80 A) above i_max (70 A): its floor is held 5.2 A under i_max")
def f4b():
    s = START + f"set amps 0\nset aux {80 << 8}\nset iq_cmd {amps(10)}\n" + go() + "per 2000\nshow end\n"
    # By hand: the floor is min(80 x 198, i_max - 1,024) = min(15,840, 13,902 - 1,024) = 12,878; the sum sits on it
    # with no current flowing.
    want = min(80 * 198, I_MAX - FW_ROOM)
    def judge(out):
        e = sh(out, "end")
        good = e["id_fw"] == -want and abs(e["id_ref"]) <= I_MAX + 1
        return good, f"id_fw {e['id_fw']} (by hand {-want}), id_ref {e['id_ref']} (|id_ref| at most {I_MAX})"
    return s, judge


@case("F4c", 4, "identification's currents over i_max are held to it (d over: no torque current; q alone: i_max)")
def f4c():
    s = (START + f"set amps 1\nset ident_active 1\nset ident_id {amps(-100)}\nset ident_iq {amps(100)}\n" + go() + "per 100\nshow both\n"
         + f"set ident_id 0\nper 100\nshow q\n")
    # By hand: ident_id = -100 A is clipped to -13,902, which leaves no torque current; with ident_id = 0 the torque
    # current is clipped to i_max, 13,902.
    def judge(out):
        b, q = sh(out, "both"), sh(out, "q")
        good = b["id_ref"] == NEG_MAX and b["iq_ref"] == 0 and q["iq_ref"] == I_MAX and q["id_ref"] == 0
        return good, f"d over: id_ref {b['id_ref']}, iq_ref {b['iq_ref']} (by hand {NEG_MAX}, 0); q alone: iq_ref {q['iq_ref']} (by hand {I_MAX})"
    return s, judge


@case("F4d", 4, "identification's test current (register 21) over i_max: identify.v is given i_max")
def f4d():
    s = START + f"set i_test {amps(100)}\nper 2\nshow a\nset i_test {amps(30)}\nper 2\nshow b\nset i_test -500\nper 2\nshow c\n"
    def judge(out):
        a, b, c = sh(out, "a"), sh(out, "b"), sh(out, "c")
        if a is None or "ident_i_test" not in a:
            return False, "channel_core.v has no ident_i_test output: identify.v gets the host's i_test unlimited (dual_top.v)"
        good = a["ident_i_test"] == I_MAX and b["ident_i_test"] == amps(30) and c["ident_i_test"] == 0
        return good, f"100 A asked: {a['ident_i_test']} (by hand {I_MAX}); 30 A: {b['ident_i_test']} (by hand {amps(30)}); negative: {c['ident_i_test']} (by hand 0)"
    return s, judge


# ---------------------------------------------------------------------------------------------------------------- 5
@case("F5a", 5, "sensor counting backwards (dir = 1), speed mode: speed counts the way the windings turn")
def f5a():
    s = (START + f"set amps 1\nset dir 1\nset g1 16\nset g2 0\nset target 100\nset iq_cmd {amps(30)}\nset aux 4\nset rate -5\n" + go()
         + "per 200\nshow end\n")
    # By hand: the raw count falls 5 a period, 100 per 1 ms update; with dir = 1 that is +100 the windings' way,
    # equal to the target, so the error and the answer are 0 (within one count of jitter: |iq_want| <= 16).
    # Before the fix: speed -100, error +200, iq_want = 16 x 200 / 16 = 200 and growing with the motor's answer.
    def judge(out):
        e = sh(out, "end")
        good = abs(e["speed"] - 100) <= 1 and abs(e["iq_want"]) <= 16
        return good, f"speed {e['speed']} (by hand +100), iq_want {e['iq_want']} (by hand 0, within 16)"
    return s, judge


@case("F5b", 5, "sensor counting backwards (dir = 1), position mode: moved 500 the windings' way, it pulls back")
def f5b():
    s = (START + f"set amps 1\nset dir 1\nset g1 16\nset g2 0\nset target 0\nset iq_cmd {amps(30)}\nset aux 8\n" + go()
         + "set rate -5\nper 100\nset rate 0\nper 60\nshow end\n")
    # By hand: the raw count fell 500: position = +500 the windings' way; iq = 16 x (0 - 500) / 16 = -500 (negative:
    # back towards 0). Before the fix: position -500 and iq +500, pushing further away.
    def judge(out):
        e = sh(out, "end")
        good = abs(e["position"] - 500) <= 1 and abs(e["iq_want"] + 500) <= 16
        return good, f"position {e['position']} (by hand +500), iq_want {e['iq_want']} (by hand -500)"
    return s, judge


@case("F5c", 5, "dir = 1 while identification runs: motion counts the raw way (identify.v measures dir from it)")
def f5c():
    s = (START + f"set amps 1\nset dir 1\nset ident_active 1\nset g1 0\nset g2 0\nset aux 8\n" + go()
         + "set rate -5\nper 100\nset rate 0\nper 30\nshow end\n")
    def judge(out):
        e = sh(out, "end")
        good = abs(e["position"] + 500) <= 1
        return good, f"position {e['position']} (by hand -500: the raw count, so that identify.v's dir does not flip on a second run)"
    return s, judge


# ---------------------------------------------------------------------------------------------------------------- 6
@case("F6", 6, "the encoder's Z pulse in mid-run: the count, the angle and the position do not jump; a status bit says Z was seen")
def f6():
    s = (START + "set amps 1\nset pos 500\nset zat 1000\nset zw 4\nset rate 2\n" + f"set iq_cmd {amps(5)}\n" + go()
         + "show before\nper 300\nshow after\n")
    # By hand: the stand-in passes Z at 1,000 counts of its own position. count, position and the stand-in's position
    # must all move by the same number of counts between the two looks (+-1 for the clock the look falls on).
    def judge(out):
        b, a = sh(out, "before"), sh(out, "after")
        moved = a["pos"] - b["pos"]
        dc = (a["count"] - b["count"]) % 8192
        dp = a["position"] - b["position"]
        z = (a["status"] >> 14) & 1
        crossed = b["pos"] < 1000 <= a["pos"]
        good = crossed and abs(dc - moved) <= 1 and abs(dp - moved) <= 1 and z == 1
        return good, f"Z passed: {crossed}; moved {moved}: count {dc}, position {dp} (by hand both {moved}); status bit 14 (Z seen) {z}"
    return s, judge


# ---------------------------------------------------------------------------------------------------------------- 8
@case("F8a", 8, "gate driver fault (nFAULT low) in RUN: OFF at once, latched; no restart until clear-faults")
def f8a():
    s = (START + f"set amps 1\nset iq_cmd {amps(10)}\n" + go() + "per 100\nset nfault 0\nuntil state 0 50\nshow off\nper 10\nset nfault 1\n"
         + "per 400\nshow later\nset clear_fault 1\nper 1\nset clear_fault 0\nuntil state 1 400\nshow again\n")
    # By hand: nFAULT passes two flip-flops, the latch sets on the next clock, and the safety block acts at the next
    # period: OFF within 1 period (allowed 2). 400 periods later, with run still asked for and nFAULT high again, still
    # OFF with status bit 11 set. After clear-faults: RUN again.
    def judge(out):
        n, ok = waited(out, 1)
        o, l, g = sh(out, "off"), sh(out, "later"), sh(out, "again")
        good = ok and n <= 2 and l["state"] == 0 and (l["status"] >> 11) & 1 == 1 and g["state"] == 1 and (g["status"] >> 11) & 1 == 0
        return good, (f"OFF {n} periods after nFAULT fell (allowed 2); 400 periods after it rose again: state {l['state']} (by hand 0), "
                      f"status bit 11 {(l['status'] >> 11) & 1}; after clear-faults: state {g['state']}, bit 11 {(g['status'] >> 11) & 1}")
    return s, judge


@case("F8b", 8, "gate driver fault with field weakening at work and the rotor turning: OFF at once, not a RAMP that never ends")
def f8b():
    s = (START + f"set amps 0\nset aux {40 << 8}\nset iq_cmd {amps(15)}\nset rate 20\n" + go() + "per 500\nset nfault 0\nuntil state 0 3000\nshow off\n")
    def judge(out):
        n, ok = waited(out, 1)
        o = sh(out, "off")
        return ok and n <= 2, (f"OFF {n} periods after nFAULT fell (allowed 2)" if ok else f"state {o['state']}, enable {o['fpga_en']} 3000 periods after nFAULT fell")
    return s, judge


@case("F8c", 8, "nFAULT low during the 1.2 ms wake hold is ignored (a precaution: the datasheet is silent on nFAULT during tWAKE)")
def f8c():
    s = (START + f"set amps 1\nset iq_cmd {amps(10)}\nset run_req 1\nuntil state 1 400\nper 3\nset nfault 0\nper 5\nset nfault 1\nper 100\nshow end\n")
    def judge(out):
        e = sh(out, "end")
        good = e["state"] == 1 and e["awake"] == 1 and (e["status"] >> 11) & 1 == 0
        return good, f"state {e['state']}, awake {e['awake']}, status bit 11 {(e['status'] >> 11) & 1} (by hand 1, 1, 0)"
    return s, judge


# ---------------------------------------------------------------------------------------------------------------- 23
@case("F23a", 23, "field weakening at work in RUN, the host writes aux[15:8] = 0: the d current must not step")
def f23a():
    s = (START + f"set amps 0\nset aux {30 << 8}\nset iq_cmd {amps(10)}\nset rate 20\n" + go() + "per 2000\nshow before\nset aux 0\nper 10\nshow after\n")
    def judge(out):
        b, a = sh(out, "before"), sh(out, "after")
        good = b["id_fw"] == -30 * 198 and a["id_fw"] == b["id_fw"]
        return good, f"id_fw {b['id_fw']} before (by hand -5,940), {a['id_fw']} 10 periods after the write (by hand unchanged)"
    return s, judge


@case("F23b", 23, "field weakening at work, the host stops and then writes aux[15:8] = 0: the brake-first hold goes on")
def f23b():
    s = (START + f"set amps 0\nset aux {30 << 8}\nset iq_cmd {amps(10)}\nset rate 20\n" + go() + "per 2000\nset run_req 0\nper 5\nset aux 0\nper 1000\nshow end\n")
    def judge(out):
        e = sh(out, "end")
        good = e["state"] == 2 and e["id_fw"] == -30 * 198
        return good, f"1,000 periods after the write: state {e['state']} (by hand 2, still braking), id_fw {e['id_fw']} (by hand -5,940)"
    return s, judge


# ---------------------------------------------------------------------------------------------------------------- 27
SPEED = f"set amps 1\nset g1 2470\nset g2 1976\nset target 261\nset aux 4\nset rate 0\n"


@case("F27a", 27, "dead encoder, speed mode, 30 A limit: the current goes to the limit with nothing moving; a fault must stop it")
def f27a():
    s = START + SPEED + f"set iq_cmd {amps(30)}\nset run_req 1\nuntil state 1 400\nuntil state 0 {N_LONG + 2000}\nshow end\n"
    # By hand: the speed loop sees 0 against 261 and asks for the 30 A limit (above I_STILL, 20.6 A) within the first
    # updates after the wake hold and zero measurement (64 periods) and the current slew (1 period at 8 A a period).
    # With no count change for N_LONG = 40,000 periods after that: OFF after about 40,070 periods (allowed 40,000 to
    # 40,200), status bit 13 (current with the sensor still) set.
    def judge(out):
        n, ok = waited(out, 1)
        e = sh(out, "end")
        bit = (e["status"] >> 13) & 1
        good = ok and N_LONG <= n <= N_LONG + 200 and bit == 1
        return good, (f"OFF {n} periods after the start (by hand about {N_LONG + 70}), status bit 13 {bit}" if ok else
                      f"state {e['state']} {N_LONG + 2000} periods on, iq_ref {e['iq_ref']}: held at the limit with nothing moving, no fault")
    return s, judge


@case("F27b", 27, "dead encoder but the limit is 15 A (under I_STILL): no fault (the heat it allows is bounded by I_STILL)")
def f27b():
    s = START + SPEED + f"set iq_cmd {amps(15)}\n" + go() + f"per {N_LONG + 2000}\nshow end\n"
    def judge(out):
        e = sh(out, "end")
        return e["state"] == 1, f"state {e['state']} after {N_LONG + 2000} periods at {e['iq_ref']} (15 A)"
    return s, judge


@case("F27c", 27, "a motor turning slowly (one count every 20 periods) at 30 A: no fault")
def f27c():
    s = START + SPEED.replace("set rate 0", "set rate 0.05") + f"set iq_cmd {amps(30)}\n" + go() + f"per {N_LONG + 2000}\nshow end\n"
    def judge(out):
        e = sh(out, "end")
        return e["state"] == 1, f"state {e['state']} after {N_LONG + 2000} periods, iq_ref {e['iq_ref']}"
    return s, judge


# ---------------------------------------------------------------------------------------------------------------- 26
MOTION_MAIN = r"""
#include "Vmotion.h"
#include <cstdio>
#include <cstdlib>
int main(int argc, char **argv) {
    Vmotion t;
    auto step = [&]() { t.clk = 0; t.eval(); t.clk = 1; t.eval(); };
    t.rst = 1; step(); step(); t.rst = 0;
    t.mode = 1; t.target = atoi(argv[1]); t.limit = 30000; t.g1 = 0; t.g2 = atoi(argv[2]); t.hold = 0; t.count = 0;
    int updates = atoi(argv[3]);
    for (int p = 0; p < 20 * updates + 1; p++) for (int c = 0; c < 100; c++) { t.tick = (c == 0); step(); }
    printf("%d\n", (int)(short)t.iq_out);
}
"""
MOTION_26 = [(1, 32, 1000, 125), (-1, 32, 1000, -125), (3, 100, 1000, 1171), (-3, 100, 1000, -1172)]
# By hand: g1 = 0, so iq_out is the sum alone: floor(target x g2 x updates / 256). 32 x 1000 / 256 = 125;
# 300,000 / 256 = 1171.9 -> 1171, and -1171.9 -> -1172 (rounded towards minus infinity once, at the end, not each update).
# Before the fix each update's g2 x error / 256 was rounded down: +1 gave 0 and -1 gave -1,000.


MOTION_MODE_MAIN = r"""
#include "Vmotion.h"
#include <cstdio>
#include <cstdlib>
// The test_motion.py hand case "one mode ... during an update": position mode, the shaft taken to 5,000 counts,
// target 0, g1 1, g2 256, limit 1000; ticks every 10 clocks, an update every 200 (the first tick at clock 11).
// The host changes to speed mode at clock argv[1] (831: 30 clocks after update 3's tick, while it is worked out).
int main(int argc, char **argv) {
    Vmotion t;
    long change = atol(argv[1]);
    for (long c = 0; c < 1500; c++) {
        t.rst = c < 2; t.tick = (c >= 11 && (c - 11) % 10 == 0);
        t.count = (c < 2) ? 0 : (c < 102) ? 50 * (c - 1) : 5000;
        t.mode = (c >= change) ? 1 : 2; t.target = 0; t.limit = 1000; t.g1 = 1; t.g2 = 256; t.hold = 0;
        t.clk = 0; t.eval(); t.clk = 1; t.eval();
    }
    printf("%d\n", (int)(short)t.iq_out);
}
"""

SAFETY_MAIN = r"""
#include "Vsafety.h"
#include <cstdio>
#include <cstdlib>
// safety.v with its own numbers: a phase reads over I_TRIP (20,000 > 15,887) for argv[1] ticks in OFF, then run is
// asked for with the current still over. Prints the ticks spent in RUN or RAMP before the over-current trip.
int main(int argc, char **argv) {
    Vsafety t;
    int k = atoi(argv[1]);
    auto tick = [&](int on) { for (int c = 0; c < 20; c++) { t.tick = on && c == 0; t.clk = 0; t.eval(); t.clk = 1; t.eval(); } };
    t.rst = 1; tick(0); t.rst = 0; t.logic_present = 1; t.heartbeat = 1; tick(0); t.heartbeat = 0;
    t.ia = 0; t.ib = 0; t.ic = 0; t.run_req = 0;
    for (int i = 0; i < 5; i++) tick(1);
    t.ia = 20000;
    for (int i = 0; i < k; i++) tick(1);
    t.run_req = 1;
    int n = 0;
    for (int i = 0; i < 40; i++) { t.heartbeat = 1; tick(1); t.heartbeat = 0; if (t.fault_over) break; if (t.state) n++; }
    printf("%d %d\n", n, (int)t.fault_over);
}
"""


def build(name, files, main, top, defines, out):
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator"))
    exe = V / "bin/verilator" if (V / "bin/verilator").exists() else shutil.which("verilator")
    cmd = [str(exe), "--cc", "--exe", "--build", "-j", "8", "-Wno-fatal", "--public-flat-rw", "-O3", "-CFLAGS", "-O2",
           "--top-module", top, "-Mdir", str(out / f"obj_{name}"), *[f"-D{d}" for d in defines], "-CFLAGS", " ".join(f"-D{d}" for d in defines) or "-O2",
           *map(str, files), str(main), "-o", "t"]
    b = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if b.returncode:
        raise SystemExit(f"Verilator could not build {name}:\n{b.stdout[-2000:]}\n{b.stderr[-2000:]}")
    return out / f"obj_{name}" / "t"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rtl", default=str(ROOT / "fpga"))
    ap.add_argument("--only", default="")
    ap.add_argument("--work", default=str(BUILD))
    a = ap.parse_args()
    fpga = pathlib.Path(a.rtl)
    work = pathlib.Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    dual, trial = fpga / "dual" / "rtl", fpga / "trial" / "rtl"
    files = [dual / f for f in ("channel_core.v", "drv8353_cfg.v", "ads7038_link.v", "motion.v", "foc_core2.v", "mul_dsp.v")] + [trial / f for f in ("pwm3.v", "quad_enc.v", "safety.v")]
    shutil.copy(trial / "sin1024.hex", work / "sin1024.hex")
    core_text, motion_text = (dual / "channel_core.v").read_text(), (dual / "motion.v").read_text()
    defines = (["HAS_ITEST"] if re.search(r"\bident_i_test\b", core_text) else [])
    (work / "motion_main.cpp").write_text(MOTION_MAIN)
    (work / "motion_mode_main.cpp").write_text(MOTION_MODE_MAIN)
    (work / "safety_main.cpp").write_text(SAFETY_MAIN)
    C_LATE_NOW[0] = int(re.search(r"C_LATE\s*=\s*8'sd(\d+)", core_text).group(1))
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        fc = pool.submit(build, "core", files, HERE / "protection_audit_harness.cpp", "channel_core", defines, work)
        fm = pool.submit(build, "motion", [dual / "motion.v"], work / "motion_main.cpp", "motion", [], work)
        fmm = pool.submit(build, "motion_mode", [dual / "motion.v"], work / "motion_mode_main.cpp", "motion", [], work)
        fs = pool.submit(build, "safety", [trial / "safety.v"], work / "safety_main.cpp", "safety", [], work)
        core, mot, motm, saf = fc.result(), fm.result(), fmm.result(), fs.result()

    only = [x for x in a.only.split(",") if x]
    names = [n for n in CASES if not only or n in only]
    jobs = {}

    def play(name):
        script, judge = CASES[name][2]()
        p = work / f"{name}.script"
        p.write_text(script)
        r = subprocess.run([str(core), str(p)], cwd=work, capture_output=True, text=True)
        if r.returncode:
            return False, f"the harness stopped: {r.stderr[-400:]}"
        return judge(r.stdout.splitlines())

    def play_motion(args):
        target, g2, updates, want = args
        r = subprocess.run([str(mot), str(target), str(g2), str(updates)], capture_output=True, text=True)
        got = int(r.stdout.strip())
        return got == want, f"g2 {g2}, error held at {target} for {updates} updates: the sum {got}, by hand {want}"

    fails = 0
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 4) as pool:
        for n in names:
            jobs[n] = pool.submit(play, n)
        m26 = [pool.submit(play_motion, c) for c in MOTION_26] if not only or "F26" in only else []
        extra = not only or "X" in only
        mm = [pool.submit(subprocess.run, [str(motm), str(at)], capture_output=True, text=True) for at in (831, 901)] if extra else []
        ss = [pool.submit(subprocess.run, [str(saf), str(k)], capture_output=True, text=True) for k in range(0, 41)] if extra else []
        print(f"The audit of 2026-12-10, control and protection findings, on {fpga}")
        last = None
        for n in names:
            finding, title, _ = CASES[n]
            if finding != last:
                print(f"finding {finding}")
                last = finding
            good, text = jobs[n].result()
            fails += not good
            print(f"  {'PASS' if good else 'FAIL'}  {n} {title}: {text}")
        if m26:
            print("finding 26 (motion.v alone, speed mode, motor still, g1 = 0)")
            for f in m26:
                good, text = f.result()
                fails += not good
                print(f"  {'PASS' if good else 'FAIL'}  F26 the speed loop's sum keeps its fraction: {text}")
        if extra:
            print("later reports (2026-12-10): motion.v's mode within one update; safety.v's over-current count in OFF")
            got = [int(f.result().stdout) for f in mm]
            good = got == [0, 0]
            fails += not good
            # By hand: the motor is still and the speed target 0, so the speed formula has nothing to add: iq_out 0,
            # whether the change lands during update 3 (clock 831) or after it (901). Before: -1,000 for 831 (the
            # position error, -5,000, fed to the speed formula and held at the 1,000 limit).
            print(f"  {'PASS' if good else 'FAIL'}  M1 a mode change during an update uses one mode for it: iq_out {got[0]} (change 30 clocks after the tick), "
                  f"{got[1]} (after the update); by hand 0 and 0")
            res = [tuple(map(int, f.result().stdout.split())) for f in ss]
            # By hand: TRIP_N = 3 ticks in a row over the level trip, and the ticks in OFF before the start count
            # (safety.v's header: "for TRIP_N periods in a row -> OFF at once"). With k >= 2 of them already seen in
            # OFF, the first tick in RUN trips: 1 tick in RUN. (k = 0, 1: 3 - k.)
            bad = [(k, n) for k, (n, tripped) in enumerate(res) if not tripped or n != (3 - k if k < 2 else 1)]
            good = not bad
            fails += not good
            print(f"  {'PASS' if good else 'FAIL'}  S1 over the trip level for k = 0..40 ticks in OFF, then a start: ticks in RUN before the trip, by hand 3, 2, then 1"
                  + ("" if good else f"; NOT SO for (k, ticks): {bad}"))
    print(f"{'FAIL' if fails else 'PASS'}: {fails} failing case(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
