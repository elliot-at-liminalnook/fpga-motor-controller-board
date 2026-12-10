#!/usr/bin/env python3
"""fpga/trial/rtl/safety.v (the block that decides whether the bridge may run) against a model and a list of rules.

Run:  python3 fpga/dual/tests/test_safety.py              (about a minute; exit 0 = all pass, 1 = a FAIL, 2 = not run)
      python3 fpga/dual/tests/test_safety.py --rtl /path/to/safety.v     another copy of the block
      python3 fpga/dual/tests/test_safety.py --seed 7                    other random inputs (the default is 1)
      python3 fpga/dual/tests/test_safety.py --no-planted                skip the planted faults
      python3 fpga/dual/tests/test_safety.py --work DIR                  keep the built programs and traces in DIR

Terms. A "clock" is one edge of the FPGA's clock. A "tick" is the one clock in each PWM period (50 us at 20 kHz)
on which safety.v acts; a "period" here means "from one tick to the next". The block is in one of three states:
OFF (every switch off), RUN (the current targets id_ref, iq_ref are the ones asked for, id_cmd, iq_cmd) and RAMP
(stopping: the targets step towards zero). "fast" is an input that says the motor turns faster than the battery
can hold by itself; while it is high RAMP does not ramp, it follows the targets asked for (the caller asks for
braking). A "latched" fault is a fault flag that stays set until somebody clears it. "Link" means the logic side:
logic_present says it has power, and a "heartbeat" is the pulse each of its regular messages makes.

Three kinds of check, each run on Verilator's build of the real file (safety_harness.cpp is the main loop):

1. THE MODEL. model() below is safety.v written again in Python, flip-flop for flip-flop. Random inputs are played
   into both and every output (state, run, id_ref, iq_ref, three fault flags) is compared on every clock.
   The model was written from the Verilog, so it shares the Verilog's idea of what is right. It catches a build or
   tool that does something else, and any later change to safety.v that this file does not know about.

2. THE RULES. check_rules() reads the same traces and knows nothing of the model. Each rule is one sentence of
   safety.v's header, or one asked for by the owner's review, turned into "whenever this is seen, that must
   follow", with the numbers worked by hand beside it (in RULES below). These are the checks that could show the
   design itself to be wrong.

3. DIRECTED CASES. Short runs with one answer each, worked by hand (in directed() below): how many periods a ramp
   takes, what happens when "fast" changes every period, when a lost heartbeat is noticed, and so on.

Every rule and every directed case has a planted fault: a copy of safety.v with one line changed (PLANTED below),
which the named check must FAIL on. A rule the real file fails needs none: it has shown it can fail.

Inputs. Each input has its own random timetable of habits (off, rare, half the time, on; "fast" also has "changes
every tick"), so that combinations nobody thought of turn up. Three sets of the block's numbers are used: its own
(TIMEOUT 200, RAMP_STEP 60, RAMP_MAX 2000, I_TRIP 15887, TRIP_N 3), and two small ones so that every timeout and
limit is reached thousands of times. The rules are checked with ticks at least 2 clocks apart (the block works its
comparisons out one clock early; on the board ticks are about 1,800 clocks apart). The model is also compared
with a tick on EVERY clock and with resets in mid-run, where the rules do not apply.

Not covered: the block inside channel_core.v (what "fast", run_req and the targets really do there: lessons 14
and 15); TRIP_N above 16 or below 2 (the counters are 4 bits); inputs that change within a clock; the first
clocks after power-up before any reset (Verilator starts every flip-flop at 0, the FPGA need not); timing and
fit. A rule checked on random inputs is checked only where the inputs went: the "seen" counts say how often.
"""
import argparse
import concurrent.futures
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RTL = ROOT / "fpga/trial/rtl/safety.v"
HARNESS = HERE / "safety_harness.cpp"
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"

OFF, RUN, RAMP = 0, 1, 2
CONFIGS = {
    "own":   dict(TIMEOUT=200, RAMP_STEP=60, RAMP_MAX=2000, I_TRIP=15887, TRIP_N=3),
    "small": dict(TIMEOUT=6, RAMP_STEP=60, RAMP_MAX=12, I_TRIP=15887, TRIP_N=3),
    "odd":   dict(TIMEOUT=3, RAMP_STEP=1000, RAMP_MAX=40, I_TRIP=1000, TRIP_N=2),
}
IN_T = np.dtype([("f", "u1"), ("pad", "u1"), ("ia", "<i2"), ("ib", "<i2"), ("ic", "<i2"), ("idc", "<i2"), ("iqc", "<i2")])
OUT_T = np.dtype([("id", "<i2"), ("iq", "<i2"), ("st", "u1"), ("fl", "u1")])
F_RST, F_TICK, F_HB, F_LP, F_RUN, F_CLR, F_FAST, F_BAD = 1, 2, 4, 8, 16, 32, 64, 128

# name: (what must hold, the hand working)
RULES = {
    "fault_cleared_only_in_OFF": ("a fault flag falls only on a clock with clear_fault high and the state OFF", ""),
    "OFF_held_by_fault": ("while any fault flag is set the state stays OFF", ""),
    "no_run_with_fault": ("never RUN or RAMP with fault_over or fault_sense set; never RUN with fault_link set "
                          "(RAMP with fault_link is the stop after a lost link, by design); run = (state is not OFF)", ""),
    "still_between_ticks": ("state and both targets change only on a tick; a fault flag rises only on a tick", ""),
    "start_only_when_allowed": ("OFF -> RUN only with run_req, logic_present two clocks ago, a heartbeat no more than "
                                "TIMEOUT ticks ago, and no fault; OFF never goes straight to RAMP; targets are 0 after a tick in OFF", ""),
    "starts_when_allowed": ("OFF with run_req, link alive (fewer than TIMEOUT ticks since a heartbeat) and no fault -> RUN at that tick", ""),
    "run_follows_command": ("after a tick in RUN (no trip) the targets are id_cmd, iq_cmd of that tick", ""),
    "run_goes_on": ("RUN with run_req and the link alive stays RUN; with the link alive and no run_req it goes to RAMP "
                    "with no fault; RUN never goes to OFF without a trip", ""),
    "heartbeat_timeout": ("RUN with TIMEOUT + 1 or more ticks since the last heartbeat -> RAMP and fault_link at that tick",
                          "quiet counts ticks from 0; at TIMEOUT 'alive' drops one clock later; the next tick sees it. "
                          "One tick of slack: a heartbeat that revives a dead link is seen one clock late, so the tick on the next clock is not counted"),
    "logic_loss": ("RUN with logic_present low two clocks before a tick -> RAMP and fault_link at that tick",
                   "two flip-flops in a row (lp) carry logic_present to where it is used"),
    "no_false_link_fault": ("fault_link rises only from RUN, and only with logic_present low two clocks ago or TIMEOUT or more ticks since a heartbeat", ""),
    "over_trip": ("TRIP_N ticks in a row with a current over I_TRIP (either sign) on the clock before the tick, all in RUN or RAMP "
                  "-> OFF, fault_over and zero targets at the TRIP_N-th", "over means x > I_TRIP or x < -I_TRIP: I_TRIP itself is not over"),
    "over_trip_strict": ("TRIP_N or more ticks in a row with a current over I_TRIP, the state not OFF at the last one -> OFF and fault_over at that tick",
                         "as over_trip, but the ticks in OFF before a start count too (the header: 'for TRIP_N periods in a row -> OFF at once')"),
    "sense_trip": ("TRIP_N ticks in a row with sense_bad, all in RUN or RAMP -> OFF, fault_sense and zero targets at the TRIP_N-th", ""),
    "no_false_trip": ("fault_over rises only at the TRIP_N-th or later over tick in a row; fault_sense only at the TRIP_N-th sense_bad tick in a row outside OFF", ""),
    "fast_holds_RAMP": ("a tick in RAMP with fast high (no trip): still RAMP, targets = id_cmd, iq_cmd", ""),
    "ramp_step": ("a tick in RAMP with fast low (no trip): each target moves towards zero by no more than RAMP_STEP and never past zero", ""),
    "ramp_ends": ("RAMP is left for OFF at the tick where both targets are already zero, and at the latest at the "
                  "(RAMP_MAX + 1)-th tick with fast low; RAMP never goes back to RUN",
                  "ramping counts fast-low ticks from 0 to RAMP_MAX; the comparison is seen at the next one: RAMP_MAX + 1 ticks, one more than the header says"),
    "ramp_not_cut_short": ("RAMP -> OFF without a trip only with both targets zero or at exactly the (RAMP_MAX + 1)-th fast-low tick",
                           "the ramp's clock must not run while fast is high"),
}
EVENTS = ["starts", "stops asked for", "links lost: heartbeat", "links lost: logic_present", "ramps ended at zero",
          "ramps ended by RAMP_MAX", "RAMP ticks with fast high", "RAMP ticks with fast low", "overcurrent trips",
          "sense trips", "fault flags cleared"]

SAT_LINE = r"hits <= ov \? \(\(&hits\) \? hits : hits \+ 1'b1\) : 4'd0;"   # the overcurrent count that stops at 15

# name: (pattern, replacement, what it is, the checks that must catch it)
PLANTED = {
    "clear_any": (r"if \(clear_fault && state == OFF\) begin", "if (clear_fault) begin",
                  "clear_fault clears the flags in any state", ["fault_cleared_only_in_OFF"]),
    "start_with_fault": (r"&& !fault_over && !fault_link && !fault_sense\) state <= RUN;", "&& !fault_over && !fault_sense) state <= RUN;",
                         "a start does not look at fault_link", ["OFF_held_by_fault", "D4 fault holds OFF"]),
    "trip_to_ramp": (r"state <= OFF; fault_over <= 1'b1;", "state <= RAMP; fault_over <= 1'b1;",
                     "an overcurrent trip ramps instead of switching off", ["no_run_with_fault", "over_trip"]),
    "heartbeat_ends_ramp": (r"if \(heartbeat\) begin quiet <= 0; seen <= 1'b1; end",
                            "if (heartbeat) begin quiet <= 0; seen <= 1'b1; if (state == RAMP) state <= OFF; end",
                            "a heartbeat in RAMP switches off between ticks", ["still_between_ticks"]),
    "start_no_link": (r"if \(run_req && link_ok && ", "if (run_req && ", "a start does not look at the link", ["start_only_when_allowed"]),
    "start_needs_slow": (r"if \(run_req && link_ok && ", "if (run_req && !fast && link_ok && ",
                         "a start is refused while fast is high", ["starts_when_allowed"]),
    "swapped_targets": (r"(RUN: begin\s+id_ref <= id_cmd; iq_ref <= )iq_cmd;", r"\1id_cmd;",
                        "in RUN iq_ref is given id_cmd", ["run_follows_command"]),
    "stop_inverted": (r"else if \(!run_req\) state <= RAMP;", "else if (run_req) state <= RAMP;",
                      "RUN ramps down when run_req is HIGH", ["run_goes_on"]),
    "timeout_late": (r"alive    <= seen && \(quiet != TIMEOUT\);", "alive    <= seen && (quiet != TIMEOUT + 2);",
                     "the heartbeat timeout is 2 ticks late", ["heartbeat_timeout", "D4 heartbeat silence"]),
    "logic_present_ignored": (r"wire link_ok = lp\[1\] && alive;", "wire link_ok = alive;",
                              "logic_present is not looked at", ["logic_loss"]),
    "stop_sets_link_fault": (r"else if \(!run_req\) state <= RAMP;", "else if (!run_req) begin state <= RAMP; fault_link <= 1'b1; end",
                             "an ordinary stop sets fault_link", ["no_false_link_fault"]),
    "negative_over_missed": (r"over = \(x > I_TRIP\) \|\| \(x < -I_TRIP\);", "over = (x > I_TRIP);",
                             "a current below -I_TRIP is not counted", ["over_trip", "over_trip_strict", "D5 overcurrent count"]),
    "sense_late": (r"bad_long <= \(bad >= TRIP_N - 1\);", "bad_long <= (bad >= TRIP_N);",
                   "the sense trip is one tick late", ["sense_trip", "D5 sense_bad count"]),
    "trip_early": (r"tripped  <= \(hits >= TRIP_N - 1\);", "tripped  <= (hits >= TRIP_N - 2);",
                   "the overcurrent trip is one tick early", ["no_false_trip", "D5 overcurrent count"]),
    "fast_ignored": (r"if \(fast\) begin id_ref <= id_cmd; iq_ref <= iq_cmd; end", "if (1'b0) begin id_ref <= id_cmd; iq_ref <= iq_cmd; end",
                     "fast does not hold the ramp", ["fast_holds_RAMP", "D3 fast held high", "D1 fast changes every tick"]),
    "step_61": (r"x - RAMP_STEP :", "x - RAMP_STEP - 1 :", "the ramp steps down by RAMP_STEP + 1", ["ramp_step", "D2 plain ramp"]),
    "no_ramp_end": (r"if \(at_zero \|\| ramp_end\) state <= OFF;", "if (at_zero) state <= OFF;",
                    "RAMP_MAX does not end the ramp", ["ramp_ends", "D1 fast changes every tick"]),
    "clock_runs_in_fast": (r"if \(fast\) begin id_ref <= id_cmd; iq_ref <= iq_cmd; end",
                           "if (fast) begin id_ref <= id_cmd; iq_ref <= iq_cmd; if (!ramp_end) ramping <= ramping + 1'b1; end",
                           "the ramp's clock runs while fast is high", ["ramp_not_cut_short", "D1 fast changes every tick", "D3 fast held high"]),
    # Only for a safety.v whose overcurrent count already stops at 15 (the change this test's first run proposed):
    "hits_wrap": (SAT_LINE, "hits <= ov ? hits + 1'b1 : 4'd0;",
                  "the overcurrent count wraps from 15 to 0", ["over_trip_strict", "D6 overcurrent before a start"]),
}


# ---------------------------------------------------------------- building and running
def build(rtl, cfg, out):
    """Verilator's build of one copy of safety.v with one set of numbers. Returns the program, or the error text."""
    p = CONFIGS[cfg]
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator"))
    exe = V / "bin/verilator" if (V / "bin/verilator").exists() else "verilator"
    g = [f"-G{k}={v}" for k, v in p.items() if k != "I_TRIP"] + [f"-GI_TRIP=16'sd{p['I_TRIP']}"]
    b = subprocess.run([str(exe), "--cc", "--exe", "--build", "-Wno-fatal", "-CFLAGS", "-O2", "--top-module", "safety",
                        "-Mdir", str(out), *g, str(rtl), str(HARNESS), "-o", "t"], env=env, capture_output=True, text=True)
    if b.returncode:
        return None, (b.stdout[-1500:] + b.stderr[-1500:])
    return out / "t", ""


def play(exe, stim, work, tag):
    a, b = work / f"{tag}.in", work / f"{tag}.out"
    stim.tofile(a)
    r = subprocess.run([str(exe), str(a), str(b)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"the simulation failed: {r.stderr[-500:]}")
    out = np.fromfile(b, dtype=OUT_T)
    a.unlink(); b.unlink()
    assert len(out) == len(stim) + 1
    return out


# ---------------------------------------------------------------- random inputs
def habits(rng, n, values, weights, lo, hi):
    """A value held for a random stretch (lo to hi places, short stretches as likely as long), then another."""
    out = np.empty(n)
    i = 0
    while i < n:
        ln = int(math.exp(rng.uniform(math.log(lo), math.log(hi))))
        out[i:i + ln] = rng.choice(values, p=weights)
        i += ln
    return out


def stimulus(seed, n, cfg, spaced):
    p = CONFIGS[cfg]
    rng = np.random.default_rng(seed)
    lo, hi = (200, 60000) if cfg == "own" else (10, 4000)
    it, step = p["I_TRIP"], p["RAMP_STEP"]
    s = np.zeros(n, dtype=IN_T)
    f = np.zeros(n, dtype=np.uint8)
    if spaced:                                   # ticks at least 2 clocks apart
        glo = habits(rng, n, [2, 3, 20], [0.6, 0.3, 0.1], lo, hi)
        gsp = habits(rng, n, [0, 4, 20], [0.6, 0.3, 0.1], lo, hi)
        gaps = (glo + np.floor(rng.random(n) * (gsp + 1))).astype(np.int64)
        pos = 3 + np.cumsum(gaps)
        tick = np.zeros(n, dtype=bool)
        tick[pos[pos < n]] = True
        rst = np.zeros(n, dtype=bool)
    else:                                        # any spacing, a tick on every clock included; resets in mid-run
        tick = rng.random(n) < habits(rng, n, [1.0, 0.5, 0.1], [0.4, 0.3, 0.3], lo, hi)
        rst = rng.random(n) < habits(rng, n, [0, 0.0005, 0.05], [0.8, 0.15, 0.05], lo, hi)
    hb = rng.random(n) < habits(rng, n, [0, 0.4 / p["TIMEOUT"], 0.05, 0.5], [0.25, 0.25, 0.3, 0.2], lo, hi)
    lp = rng.random(n) < habits(rng, n, [1, 0.999, 0.9, 0], [0.7, 0.15, 0.05, 0.1], lo, hi)
    run = rng.random(n) < habits(rng, n, [1, 0.99, 0.5, 0], [0.5, 0.2, 0.1, 0.2], lo, hi)
    clr = rng.random(n) < habits(rng, n, [0, 0.01, 0.2, 1], [0.4, 0.3, 0.2, 0.1], lo, hi)
    fh = habits(rng, n, [0, 1, 0.5, 0.05, 2], [0.35, 0.2, 0.15, 0.1, 0.2], lo, hi)
    fast = np.where(fh == 2, (np.cumsum(tick) & 1) == 1, rng.random(n) < fh)        # habit 2: changes at every tick
    bad = rng.random(n) < habits(rng, n, [0, 0.02, 0.5, 1], [0.6, 0.2, 0.1, 0.1], lo, hi)
    rst[:3] = True
    for a in (tick, hb, lp, run, clr, fast, bad):
        a[:3] = False
    for bit, a in ((F_RST, rst), (F_TICK, tick), (F_HB, hb), (F_LP, lp), (F_RUN, run), (F_CLR, clr), (F_FAST, fast), (F_BAD, bad)):
        f |= (a.astype(np.uint8) * bit)
    s["f"] = f
    # currents: small / right at the trip level / anything / one phase over on every clock / over on some clocks
    mode = habits(rng, n, [0, 1, 2, 3, 4], [0.55, 0.1, 0.1, 0.1, 0.15], lo, hi)
    small = rng.integers(-(it // 2), it // 2 + 1, (3, n))
    near = (it + rng.integers(-2, 3, (3, n))) * rng.choice([-1, 1], (3, n))
    full = rng.integers(-32768, 32768, (3, n))
    big = rng.choice([it + 1, 32767, -it - 1, -32768], n)
    which = rng.integers(0, 3, n)
    some = rng.random(n) < 0.3
    for k, name in enumerate(("ia", "ib", "ic")):
        steady = np.where(which == k, big, small[k])
        s[name] = np.select([mode == 0, mode == 1, mode == 2, mode == 3], [small[k], near[k], full[k], steady],
                            np.where(some, steady, small[k]))
    # targets asked for: held, changed now and then; special values, values a few steps from zero, anything
    special = np.array([0, 0, 1, -1, step - 1, step, step + 1, -step, -step - 1, 2 * step, -5 * step, 32767, -32768, 1000, -20000])
    for name in ("idc", "iqc"):
        change = rng.random(n) < habits(rng, n, [0, 0.001, 0.02, 0.3], [0.2, 0.3, 0.3, 0.2], lo, hi)
        kind = rng.random(n)
        val = np.where(kind < 0.5, rng.choice(special, n), np.where(kind < 0.75, rng.integers(-4 * step, 4 * step + 1, n),
                                                                    rng.integers(-32768, 32768, n)))
        val = np.clip(val, -32768, 32767)
        change[0] = True
        idx = np.maximum.accumulate(np.where(change, np.arange(n), 0))
        s[name] = val[idx]
    return s


def over_in(p, s):
    it = p["I_TRIP"]
    o = np.zeros(len(s), dtype=bool)
    for name in ("ia", "ib", "ic"):
        x = s[name].astype(np.int32)
        o |= (x > it) | (x < -it)
    return o


# ---------------------------------------------------------------- 1. the model: safety.v again, in Python
def model(p, s, sat=False):
    """Every flip-flop of safety.v, updated once per clock exactly as the Verilog does. Returns what the outputs
    were before each clock edge, and after the last (the same layout as the harness writes).
    sat: the overcurrent count stops at 15 (the change this test proposed) instead of wrapping to 0 (SAT_LINE)."""
    TIMEOUT, STEP, RAMP_MAX, TRIP_N = p["TIMEOUT"], p["RAMP_STEP"], p["RAMP_MAX"], p["TRIP_N"]
    n = len(s)
    F, OV, IDC, IQC = s["f"].tolist(), over_in(p, s).tolist(), s["idc"].tolist(), s["iqc"].tolist()
    ST, ID, IQ, FL = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    state = idr = iqr = quiet = seen = ramping = hits = bad = fo = fk = fs = 0
    lp0 = lp1 = alive = ramp_end = at_zero = ov = tripped = bad_long = idn = iqn = 0
    for i in range(n + 1):
        ST[i] = state; ID[i] = idr; IQ[i] = iqr; FL[i] = fo | (fk << 1) | (fs << 2) | (8 if state else 0)
        if i == n:
            break
        f = F[i]
        link_ok = lp1 and alive
        # the comparisons kept in flip-flops: each takes what the registers hold NOW, and is used a clock later
        n_alive = 1 if (seen and quiet != TIMEOUT) else 0
        n_ramp_end = 1 if ramping == RAMP_MAX else 0
        n_at_zero = 1 if (idr == 0 and iqr == 0) else 0
        n_tripped = 1 if hits >= TRIP_N - 1 else 0
        n_bad_long = 1 if bad >= TRIP_N - 1 else 0
        n_idn = idr - STEP if idr > STEP else idr + STEP if idr < -STEP else 0
        n_iqn = iqr - STEP if iqr > STEP else iqr + STEP if iqr < -STEP else 0
        if f & F_RST:
            state = idr = iqr = quiet = seen = ramping = hits = bad = fo = fk = fs = 0
        else:
            tick = f & F_TICK
            m_state, m_idr, m_iqr, m_quiet, m_seen, m_ramping, m_hits, m_bad = state, idr, iqr, quiet, seen, ramping, hits, bad
            m_fo, m_fk, m_fs = fo, fk, fs
            if f & F_HB:
                m_quiet, m_seen = 0, 1
            elif tick and alive:
                m_quiet = (quiet + 1) & 0xFFFF
            if (f & F_CLR) and state == OFF:
                m_fo = m_fk = m_fs = 0
            if tick:
                m_hits = (min(hits + 1, 15) if sat else (hits + 1) & 15) if ov else 0
                m_bad = ((bad + 1) & 15) if ((f & F_BAD) and state != OFF) else 0
                if state == OFF:
                    m_idr = m_iqr = m_ramping = 0
                    if (f & F_RUN) and link_ok and not (fo or fk or fs):
                        m_state = RUN
                elif state == RUN:
                    m_idr, m_iqr = IDC[i], IQC[i]
                    if not link_ok:
                        m_state, m_fk = RAMP, 1
                    elif not (f & F_RUN):
                        m_state = RAMP
                elif state == RAMP:
                    if f & F_FAST:
                        m_idr, m_iqr = IDC[i], IQC[i]
                    else:
                        m_idr, m_iqr = idn, iqn
                        if not ramp_end:
                            m_ramping = (ramping + 1) & 0xFFFF
                        if at_zero or ramp_end:
                            m_state = OFF
                else:
                    m_state = OFF
                if state != OFF and tripped and ov:
                    m_state, m_fo, m_idr, m_iqr = OFF, 1, 0, 0
                if state != OFF and bad_long and (f & F_BAD):
                    m_state, m_fs, m_idr, m_iqr = OFF, 1, 0, 0
            state, idr, iqr, quiet, seen, ramping, hits, bad = m_state, m_idr, m_iqr, m_quiet, m_seen, m_ramping, m_hits, m_bad
            fo, fk, fs = m_fo, m_fk, m_fs
        lp1, lp0 = lp0, (f >> 3) & 1
        ov, alive, ramp_end, at_zero, tripped, bad_long, idn, iqn = OV[i], n_alive, n_ramp_end, n_at_zero, n_tripped, n_bad_long, n_idn, n_iqn
    out = np.zeros(n + 1, dtype=OUT_T)
    out["st"], out["id"], out["iq"], out["fl"] = ST, ID, IQ, FL
    return out


def show(s, o, i, k0=4, k1=1):
    """The inputs and outputs around clock i, one line per clock, for a failure report."""
    lines = []
    for k in range(max(0, i - k0), min(len(s), i + k1 + 1)):
        f = int(s["f"][k])
        names = [nm for b, nm in ((1, "rst"), (2, "TICK"), (4, "heartbeat"), (8, "logic_present"), (16, "run_req"),
                                  (32, "clear_fault"), (64, "fast"), (128, "sense_bad")) if f & b]
        fl = int(o["fl"][k])
        lines.append(f"      clock {k}: state {'OFF RUN RAMP ?'.split()[int(o['st'][k])]:4s} id_ref {int(o['id'][k]):6d} iq_ref {int(o['iq'][k]):6d} "
                     f"faults over/link/sense {fl & 1}{(fl >> 1) & 1}{(fl >> 2) & 1} | in: {' '.join(names) or '-'}; "
                     f"i {int(s['ia'][k])},{int(s['ib'][k])},{int(s['ic'][k])}; cmd {int(s['idc'][k])},{int(s['iqc'][k])}")
    return "\n".join(lines)


def compare(s, o, m):
    """First clock where the build and the model differ, or None."""
    d = np.nonzero((o["st"] != m["st"]) | (o["id"] != m["id"]) | (o["iq"] != m["iq"]) | (o["fl"] != m["fl"]))[0]
    if len(d) == 0:
        return None
    i = int(d[0])
    return (i, f"      the model says, at clock {i}: state {int(m['st'][i])} id_ref {int(m['id'][i])} iq_ref {int(m['iq'][i])} "
               f"flags {int(m['fl'][i]) & 7}\n" + show(s, o, i))


# ---------------------------------------------------------------- 2. the rules, read off the trace
def check_rules(p, s, o):
    """Returns {rule: [times it applied, times it failed, first failing clock]} and the event counts."""
    TIMEOUT, STEP, RAMP_MAX, TRIP_N = p["TIMEOUT"], p["RAMP_STEP"], p["RAMP_MAX"], p["TRIP_N"]
    n = len(s)
    res = {k: [0, 0, None] for k in RULES}
    ev = dict.fromkeys(EVENTS, 0)

    def vec(name, applies, ok):
        bad = np.nonzero(applies & ~ok)[0]
        r = res[name]
        r[0] += int(applies.sum()); r[1] += len(bad)
        if len(bad) and r[2] is None:
            r[2] = int(bad[0])

    f = s["f"]
    st0, st1 = o["st"][:-1], o["st"][1:]
    fl0, fl1 = o["fl"][:-1], o["fl"][1:]
    tick = (f & F_TICK) != 0
    live = np.arange(n) >= 5
    for bit in (1, 2, 4):
        fall = ((fl0 & bit) != 0) & ((fl1 & bit) == 0) & live
        vec("fault_cleared_only_in_OFF", fall, ((f & F_CLR) != 0) & (st0 == OFF))
        ev["fault flags cleared"] += int(fall.sum())
        rise = ((fl0 & bit) == 0) & ((fl1 & bit) != 0) & live
        vec("still_between_ticks", rise, tick)
    vec("OFF_held_by_fault", (st0 == OFF) & ((fl0 & 7) != 0) & live, st1 == OFF)
    vec("no_run_with_fault", live, ~((st0 != OFF) & ((fl0 & 5) != 0)) & ~((st0 == RUN) & ((fl0 & 2) != 0))
        & (((fl0 & 8) != 0) == (st0 != OFF)) & (st0 <= 2))
    vec("still_between_ticks", ~tick & live, (st1 == st0) & (o["id"][1:] == o["id"][:-1]) & (o["iq"][1:] == o["iq"][:-1]))

    # ticks since the last heartbeat that the block can know of at clock i (one seen at clock i - 2 or before)
    hb = (f & F_HB) != 0
    last = np.maximum.accumulate(np.where(hb, np.arange(n), -1))
    before = np.concatenate([[0], np.cumsum(tick)])              # before[k] = ticks on clocks 0 .. k-1
    h = np.concatenate([[-1, -1], last[:-2]])
    Q = np.where(h >= 0, before[:n] - before[np.maximum(h, 0) + 1], 1 << 30).tolist()
    LP = np.concatenate([[False, False], (f[:-2] & F_LP) != 0]).tolist()
    OVP = np.concatenate([[False], over_in(p, s)[:-1]]).tolist()  # a current over the trip level on the clock before
    F, ST, ID, IQ, FL = f.tolist(), o["st"].tolist(), o["id"].tolist(), o["iq"].tolist(), o["fl"].tolist()
    IDC, IQC = s["idc"].tolist(), s["iqc"].tolist()

    def chk(name, ok, i):
        r = res[name]
        r[0] += 1
        if not ok:
            r[1] += 1
            if r[2] is None:
                r[2] = i

    def nearer(new, old):                         # one ramp step: towards zero, no more than STEP, not past zero
        return abs(new - old) <= STEP and abs(new) <= abs(old) and (new == 0 or (new > 0) == (old > 0))

    oc_any = oc_run = sc = low = 0
    for i in np.nonzero(tick & live)[0].tolist():
        fi, a, b, f0, f1 = F[i], ST[i], ST[i + 1], FL[i], FL[i + 1]
        zero1 = ID[i + 1] == 0 and IQ[i + 1] == 0
        follows = ID[i + 1] == IDC[i] and IQ[i + 1] == IQC[i]
        oc_any = oc_any + 1 if OVP[i] else 0
        oc_run = oc_run + 1 if (OVP[i] and a != OFF) else 0
        sc = sc + 1 if ((fi & F_BAD) and a != OFF) else 0
        rise_o, rise_k, rise_s = (f1 & 1) > (f0 & 1), (f1 & 2) > (f0 & 2), (f1 & 4) > (f0 & 4)
        if rise_o:
            chk("no_false_trip", a != OFF and oc_any >= TRIP_N, i); ev["overcurrent trips"] += 1
        if rise_s:
            chk("no_false_trip", a != OFF and sc >= TRIP_N, i); ev["sense trips"] += 1
        if oc_run >= TRIP_N:
            chk("over_trip", b == OFF and (f1 & 1) and zero1, i)
        if a != OFF and oc_any >= TRIP_N:
            chk("over_trip_strict", b == OFF and (f1 & 1), i)
        if sc >= TRIP_N:
            chk("sense_trip", b == OFF and (f1 & 4) and zero1, i)
        trip = rise_o or rise_s
        q, lpok, run_req = Q[i], LP[i], fi & F_RUN
        if a == OFF:
            chk("start_only_when_allowed", b != RAMP and zero1 and
                (b == OFF or (run_req and lpok and q <= TIMEOUT and not (f0 & 7))), i)
            if run_req and lpok and q < TIMEOUT and not (f0 & 7):
                chk("starts_when_allowed", b == RUN, i)
            if rise_k:
                chk("no_false_link_fault", False, i)
            ev["starts"] += b == RUN
        elif a == RUN:
            if rise_k:
                chk("no_false_link_fault", (not lpok) or q >= TIMEOUT, i)
            if not trip:
                chk("run_follows_command", follows, i)
                if q >= TIMEOUT + 1:
                    chk("heartbeat_timeout", b == RAMP and (f1 & 2), i)
                if not lpok:
                    chk("logic_loss", b == RAMP and (f1 & 2), i)
                if lpok and q < TIMEOUT:
                    chk("run_goes_on", (b == RUN if run_req else b == RAMP) and not rise_k, i)
                else:
                    chk("run_goes_on", b != OFF, i)
                if b == RAMP:
                    low = 0
                    if rise_k:
                        ev["links lost: heartbeat" if lpok else "links lost: logic_present"] += 1
                    else:
                        ev["stops asked for"] += 1
        elif a == RAMP:
            if rise_k:
                chk("no_false_link_fault", False, i)
            if not trip:
                if fi & F_FAST:
                    chk("fast_holds_RAMP", b == RAMP and follows, i); ev["RAMP ticks with fast high"] += 1
                else:
                    low += 1
                    ev["RAMP ticks with fast low"] += 1
                    was_zero = ID[i] == 0 and IQ[i] == 0
                    chk("ramp_step", nearer(ID[i + 1], ID[i]) and nearer(IQ[i + 1], IQ[i]), i)
                    if was_zero or low >= RAMP_MAX + 1:
                        chk("ramp_ends", b == OFF, i)
                    else:
                        chk("ramp_ends", b != RUN, i)
                    if b == OFF:
                        chk("ramp_not_cut_short", was_zero or low == RAMP_MAX + 1, i)
                        ev["ramps ended at zero" if was_zero else "ramps ended by RAMP_MAX"] += 1
    return res, ev


# ---------------------------------------------------------------- 3. directed cases, each with its answer by hand
GAP = 4                                           # clocks per period in the directed cases; the tick is the last


class Seq:
    def __init__(self):
        self.rows = [(F_RST, 0, 0, 0, 0, 0)] * 3
        self.ticks = []

    def period(self, k=1, hb=1, lp=1, run=1, clear=0, fast=0, bad=0, i=(0, 0, 0), cmd=(0, 0)):
        base = (F_LP * lp) | (F_RUN * run) | (F_CLR * clear) | (F_FAST * fast) | (F_BAD * bad)
        for _ in range(k):
            for c in range(GAP):
                self.rows.append((base | (F_HB * hb if c == 0 else 0) | (F_TICK if c == GAP - 1 else 0), *i, *cmd))
            self.ticks.append(len(self.rows) - 1)

    def play(self, exe, work, tag):
        s = np.zeros(len(self.rows), dtype=IN_T)
        a = np.array(self.rows, dtype=np.int64)
        s["f"], s["ia"], s["ib"], s["ic"], s["idc"], s["iqc"] = a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5]
        o = play(exe, s, work, tag)
        t = np.array(self.ticks)
        # at each tick: the state it found, and the state, targets and flags it left
        return dict(at=o["st"][t].tolist(), st=o["st"][t + 1].tolist(), id=o["id"][t + 1].tolist(), iq=o["iq"][t + 1].tolist(),
                    fl=(o["fl"][t + 1] & 7).tolist())


def ramp_ticks(p, x):
    """By hand: ticks spent in RAMP from targets (x, 0) with fast low. ceil(|x| / RAMP_STEP) ticks bring the target
    to zero, one more sees the zero and switches off; RAMP_MAX + 1 at most."""
    return min(math.ceil(abs(x) / p["RAMP_STEP"]) + 1, p["RAMP_MAX"] + 1)


def directed(cfg, exe, work, tag):
    p = CONFIGS[cfg]
    TIMEOUT, STEP, RAMP_MAX, TRIP_N, IT = p["TIMEOUT"], p["RAMP_STEP"], p["RAMP_MAX"], p["TRIP_N"], p["I_TRIP"]
    out = []                                      # (name, ok, text)

    # D1: fast changes at every tick. With targets that never reach zero the ramp is ended by its clock, which runs
    # only on the fast-low ticks: RAMP_MAX + 1 of them. Fast first: 2 x (RAMP_MAX + 1) ticks in RAMP. Low first: one fewer.
    # On a fast tick the targets are the ones asked for; on a low tick one RAMP_STEP nearer zero than that.
    cmd = (2 * STEP + 5, -(3 * STEP + 7))
    for first in (1, 0):
        q = Seq()
        q.period(4, cmd=cmd); q.period(1, run=0, cmd=cmd)
        k0 = len(q.ticks)
        for j in range(2 * (RAMP_MAX + 1) + 6):
            q.period(1, run=0, cmd=cmd, fast=(j + first) & 1)
        r = q.play(exe, work, tag)
        got = r["at"].count(RAMP)
        want = 2 * (RAMP_MAX + 1) - (0 if first else 1)
        okt = True
        for j in range(got):
            fast = (j + first) & 1
            exp = cmd if fast else (cmd[0] - STEP, cmd[1] + STEP)
            okt &= (r["id"][k0 + j], r["iq"][k0 + j]) == exp or (j == got - 1)
        ok = got == want and okt and r["st"][-1] == OFF and not any(r["fl"]) and r["at"][k0] == RAMP
        out.append(("D1 fast changes every tick", ok,
                    f"{'fast' if first else 'low'} first: {got} ticks in RAMP, by hand {want}; targets on the way "
                    f"{'as worked' if okt else 'NOT as worked'} ({cmd} on fast ticks, {(cmd[0] - STEP, cmd[1] + STEP)} on low ones)"))

    # D2: a plain ramp from (0, x), the command changed to rubbish during it. ramp_ticks() above.
    for x in sorted({7 * STEP + 13, 5 * (STEP + 1), 32767, -32768, 0, STEP, STEP + 1}):
        q = Seq()
        q.period(4, cmd=(0, x)); q.period(1, run=0, cmd=(0, x))
        k0 = len(q.ticks)
        q.period(ramp_ticks(p, x) + 6, run=0, cmd=(-12345, 23456))
        r = q.play(exe, work, tag)
        got, want = r["at"].count(RAMP), ramp_ticks(p, x)
        steps = [abs(b - a) for a, b in zip([x] + r["iq"][k0:k0 + got - 1], r["iq"][k0:k0 + got - 1])]
        ok = got == want and all(d <= STEP for d in steps) and r["st"][-1] == OFF and not any(r["fl"]) and all(v == 0 for v in r["id"][k0:])
        out.append(("D2 plain ramp", ok, f"from iq_ref {x}: {got} ticks in RAMP, by hand {want}; largest step {max(steps, default=0)}, RAMP_STEP {STEP}"))

    # D3: fast held high for 3 x (RAMP_MAX + 1) ticks: RAMP all the while, targets follow the command (changed half
    # way). Then fast low: the ramp takes as long as a fresh one from the last command, because its clock stood still.
    c1, c2 = (-3 * STEP, 9 * STEP + 1), (STEP // 2, -(6 * STEP + 2))
    q = Seq()
    q.period(4, cmd=c1); q.period(1, run=0, cmd=c1)
    k0 = len(q.ticks)
    hold = 3 * (RAMP_MAX + 1)
    q.period(hold // 2, run=0, fast=1, cmd=c1); q.period(hold - hold // 2, run=0, fast=1, cmd=c2)
    k1 = len(q.ticks)
    q.period(RAMP_MAX + 8, run=0, cmd=c2)
    r = q.play(exe, work, tag)
    held = all(a == RAMP for a in r["at"][k0:k1]) and r["st"][k1 - 1] == RAMP
    foll = all((r["id"][k], r["iq"][k]) == (c1 if k - k0 < hold // 2 else c2) for k in range(k0, k1))
    got, want = r["at"][k1:].count(RAMP), ramp_ticks(p, max(abs(c2[0]), abs(c2[1])))
    out.append(("D3 fast held high", held and foll and got == want and r["st"][-1] == OFF and not any(r["fl"]),
                f"{hold} ticks with fast high: {'RAMP throughout' if held else 'RAMP LEFT'}, targets "
                f"{'follow' if foll else 'DO NOT follow'} the command; then {got} ticks to OFF, by hand {want}"))

    # D4: the heartbeat stops. The last one is on the first clock of a period. RUN is found by the next TIMEOUT + 1
    # ticks (the count reaches TIMEOUT at the TIMEOUT-th, and the tick after sees it), then RAMP with fault_link.
    # With heartbeats and run_req back the block stays OFF until clear_fault, and runs at that period's tick.
    q = Seq()
    q.period(4, cmd=(0, 3 * STEP))
    k0 = len(q.ticks)
    q.period(TIMEOUT + 12, hb=0, cmd=(0, 3 * STEP))
    k1 = len(q.ticks)
    q.period(6, cmd=(0, 3 * STEP))
    k2 = len(q.ticks)
    q.period(1, clear=1, cmd=(0, 3 * STEP)); q.period(2, cmd=(0, 3 * STEP))
    r = q.play(exe, work, tag)
    got = r["at"][k0 - 1:k1].count(RUN)           # from the tick of the last heartbeat's own period on
    ok = got == TIMEOUT + 1 and r["st"][k0 - 1 + TIMEOUT] == RAMP and r["fl"][k0 - 1 + TIMEOUT] == 2
    out.append(("D4 heartbeat silence", ok, f"RUN found by {got} ticks after the last heartbeat, by hand {TIMEOUT + 1}; then "
                f"state {r['st'][k0 - 1 + TIMEOUT]} (2 = RAMP), flags {r['fl'][k0 - 1 + TIMEOUT]} (2 = fault_link)"))
    stays = all(v == OFF for v in r["st"][k1:k2]) and all(v == 2 for v in r["fl"][k1:k2])
    out.append(("D4 fault holds OFF", stays and r["st"][k2] == RUN and r["fl"][k2] == 0,
                f"6 periods with heartbeats and run_req: {'OFF, fault_link set' if stays else 'NOT held OFF'}; after clear_fault: "
                f"state {r['st'][k2]} (1 = RUN), flags {r['fl'][k2]}"))

    # D5: TRIP_N - 1 periods over the trip level change nothing; TRIP_N trip at the TRIP_N-th tick. The level itself
    # (I_TRIP and -I_TRIP) is not over. The same counts for sense_bad.
    txt, ok = [], True
    for val in (IT + 1, -IT - 1, 32767, -32768):
        for phase in range(3):
            i3 = tuple(val if k == phase else 0 for k in range(3))
            q = Seq()
            q.period(4, cmd=(STEP, STEP)); q.period(TRIP_N - 1, i=i3, cmd=(STEP, STEP)); q.period(3, cmd=(STEP, STEP))
            k0 = len(q.ticks)
            q.period(TRIP_N + 2, i=i3, cmd=(STEP, STEP))
            r = q.play(exe, work, tag)
            good = all(v == RUN for v in r["st"][:k0 + TRIP_N - 1]) and r["st"][k0 + TRIP_N - 1] == OFF and r["fl"][k0 + TRIP_N - 1] == 1 \
                and r["id"][k0 + TRIP_N - 1] == 0 and r["iq"][k0 + TRIP_N - 1] == 0
            ok &= good
            if not good:
                txt.append(f"{val} on phase {'abc'[phase]}: states {r['st'][4:]}")
    for val in (IT, -IT):
        q = Seq()
        q.period(4); q.period(20, i=(val, val, val))
        r = q.play(exe, work, tag)
        good = all(v == RUN for v in r["st"]) and not any(r["fl"])
        ok &= good
        if not good:
            txt.append(f"{val} (the level itself) tripped")
    out.append(("D5 overcurrent count", ok, f"{TRIP_N - 1} periods over: no trip; {TRIP_N}: OFF and fault_over at the {TRIP_N}-th; "
                f"+/-{IT} itself: none" + ("" if ok else " -- NOT SO: " + "; ".join(txt))))
    q = Seq()
    q.period(4); q.period(TRIP_N - 1, bad=1); q.period(3)
    k0 = len(q.ticks)
    q.period(TRIP_N + 2, bad=1)
    r = q.play(exe, work, tag)
    ok = all(v == RUN for v in r["st"][:k0 + TRIP_N - 1]) and r["st"][k0 + TRIP_N - 1] == OFF and r["fl"][k0 + TRIP_N - 1] == 4
    out.append(("D5 sense_bad count", ok, f"{TRIP_N - 1} periods of sense_bad: no trip; {TRIP_N}: state "
                f"{r['st'][k0 + TRIP_N - 1]} (0 = OFF), flags {r['fl'][k0 + TRIP_N - 1]} (4 = fault_sense) at the {TRIP_N}-th"))

    # D6: a current over the trip level for k periods in OFF (run_req low), then run_req with the current still
    # there. The start tick is one more over tick in OFF, so by the time RUN is first found there have been k + 1
    # in a row. By hand, RUN is found by max(1, TRIP_N - (k + 1)) ticks before the trip. For k >= TRIP_N - 2: one.
    wrong = []
    for k in range(0, 41):
        q = Seq()
        q.period(2, run=0); q.period(k, run=0, i=(0, IT + 1, 0)); q.period(TRIP_N + 4, i=(0, IT + 1, 0))
        r = q.play(exe, work, tag)
        got, want = r["at"].count(RUN), max(1, TRIP_N - (k + 1))
        if got != want or r["fl"][-1] != 1:
            wrong.append(f"k={k}: {got} (by hand {want})")
    out.append(("D6 overcurrent before a start", not wrong,
                "over the level for k = 0..40 periods in OFF, then a start: ticks in RUN before the trip "
                + ("as worked by hand for every k" if not wrong else "NOT as worked: " + "; ".join(wrong))))
    return out


# ---------------------------------------------------------------- jobs (each runs in its own process)
def job_random(exe, cfg, seed, n, spaced, work, tag, sat=False):
    p = CONFIGS[cfg]
    s = stimulus(seed, n, cfg, spaced)
    o = play(exe, s, work, tag)
    m = model(p, s, sat)
    r = dict(cfg=cfg, seed=seed, n=n, spaced=spaced, ticks=int(((s["f"] & F_TICK) != 0).sum()), diff=compare(s, o, m))
    if spaced:
        res, ev = check_rules(p, s, o)
        r["rules"] = {k: (v[0], v[1], None if v[2] is None else (v[2], show(s, o, v[2]))) for k, v in res.items()}
        r["events"] = ev
    else:                                         # for the note on ticks closer than 2 clocks
        f = s["f"]
        sel = ((f & F_TICK) != 0) & ((f & F_FAST) == 0) & ((f & F_RST) == 0) & (o["st"][:-1] == RAMP) & (o["st"][1:] != OFF)
        d = np.maximum(np.abs(o["id"][1:].astype(int) - o["id"][:-1]), np.abs(o["iq"][1:].astype(int) - o["iq"][:-1]))
        r["jump"] = int(d[sel].max()) if sel.any() else 0
    return r


def job_directed(exe, cfg, work, tag):
    return directed(cfg, exe, work, tag)


def job_planted(name, text, work, seed, sat=False):
    pat, rep, what, targets = PLANTED[name]
    new, k = re.subn(pat, rep, text)
    if k != 1:
        return dict(name=name, skipped=True)
    d = work / f"planted_{name}"
    d.mkdir(exist_ok=True)
    (d / "safety.v").write_text(new)
    exe, err = build(d / "safety.v", "small", d / "obj")
    if exe is None:
        return dict(name=name, error=err)
    r = job_random(exe, "small", seed, 400_000, True, d, "r", sat)
    dres = directed("small", exe, d, "d")
    failed = [k for k, v in r["rules"].items() if v[1]] + sorted({nm for nm, ok, _ in dres if not ok})
    return dict(name=name, skipped=False, failed=failed, model=r["diff"] is not None)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rtl", default=str(RTL))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--no-planted", action="store_true")
    ap.add_argument("--work")
    a = ap.parse_args()
    vexe = V / "bin/verilator" if (V / "bin/verilator").exists() else shutil.which("verilator")
    if not vexe:
        print("not run: Verilator is missing"); sys.exit(2)
    rtl = pathlib.Path(a.rtl)
    text = rtl.read_text()
    work = pathlib.Path(a.work) if a.work else pathlib.Path(tempfile.mkdtemp(prefix="safety_"))
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    fails = 0
    sat = re.search(SAT_LINE, text) is not None      # which of the two overcurrent counts this safety.v has; the model follows it

    def line(ok, msg):
        nonlocal fails
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {msg}")

    print(f"safety.v ({rtl}) against a model, {len(RULES)} rules and directed cases; seed {a.seed}")
    print(f"  the overcurrent count in this safety.v {'stops at 15' if sat else 'wraps from 15 to 0'}; the model does the same")
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(16, os.cpu_count() or 4)) as ex:
        builds = {c: ex.submit(build, rtl, c, work / f"obj_{c}") for c in CONFIGS}
        planted = {} if a.no_planted else {nm: ex.submit(job_planted, nm, text, work, a.seed, sat) for nm in PLANTED}
        exes = {}
        for c, fu in builds.items():
            exes[c], err = fu.result()
            if exes[c] is None:
                print(f"  FAIL  Verilator could not build safety.v ({c}):\n{err}"); sys.exit(1)
        jobs, k = [], 0
        plan = [("own", True, 4, 600_000), ("small", True, 4, 600_000), ("odd", True, 2, 600_000),
                ("own", False, 1, 500_000), ("small", False, 1, 500_000), ("odd", False, 1, 500_000)]
        for cfg, spaced, count, n in plan:
            for _ in range(count):
                jobs.append(ex.submit(job_random, exes[cfg], cfg, a.seed * 1000 + k, n, spaced, work, f"j{k}", sat))
                k += 1
        dj = {c: ex.submit(job_directed, exes[c], c, work, f"d_{c}") for c in CONFIGS}
        runs = [j.result() for j in jobs]
        dres = {c: fu.result() for c, fu in dj.items()}
        pres = {nm: fu.result() for nm, fu in planted.items()}

    # 1. the model
    print("\n1. The build against the model, every output on every clock")
    for cfg in CONFIGS:
        for spaced in (True, False):
            rs = [r for r in runs if r["cfg"] == cfg and r["spaced"] == spaced]
            bad = [r for r in rs if r["diff"]]
            kind = "ticks 2 or more clocks apart" if spaced else "ticks on any clock, resets in mid-run"
            line(not bad, f"{cfg:5s} {kind}: {sum(r['n'] for r in rs):,} clocks, {sum(r['ticks'] for r in rs):,} ticks, "
                 f"{len(bad)} of {len(rs)} runs differ")
            for r in bad[:1]:
                print(f"      first difference: seed {r['seed']}, clock {r['diff'][0]}\n{r['diff'][1]}")
    print(f"      in all {sum(r['ticks'] for r in runs):,} ticks; numbers: " + "; ".join(
        f"{c}: " + ", ".join(f"{k} {v}" for k, v in p.items()) for c, p in CONFIGS.items()))

    # 2. the rules
    print("\n2. The rules, on the runs with ticks 2 or more clocks apart ('seen' = times the rule applied)")
    sp = [r for r in runs if r["spaced"]]
    for name, (what, hand) in RULES.items():
        seen = sum(r["rules"][name][0] for r in sp)
        bad = sum(r["rules"][name][1] for r in sp)
        per = ", ".join(f"{c} {sum(r['rules'][name][0] for r in sp if r['cfg'] == c):,}" for c in CONFIGS)
        line(bad == 0 and seen > 0, f"{name}: {what}. Seen {seen:,} ({per}), broken {bad:,}" + ("" if seen else " -- NEVER SEEN"))
        if hand:
            print(f"        by hand: {hand}")
        if bad:
            r = next(r for r in sp if r["rules"][name][1])
            i, ctx = r["rules"][name][2]
            p = CONFIGS[r["cfg"]]
            print(f"      first: numbers '{r['cfg']}' ({', '.join(f'{k} {v}' for k, v in p.items())}), seed {r['seed']}, the tick at clock {i}:\n{ctx}")
    print("      how often each thing happened (own / small / odd):")
    for e in EVENTS:
        c = [sum(r["events"][e] for r in sp if r["cfg"] == cfg) for cfg in CONFIGS]
        line(c[1] > 0 and c[2] > 0, f"  {e}: {c[0]:,} / {c[1]:,} / {c[2]:,}" + ("" if c[1] and c[2] else " -- never, with the small numbers"))

    # 3. directed
    print("\n3. Directed cases, answers by hand")
    for cfg in CONFIGS:
        for name, ok, txt in dres[cfg]:
            line(ok, f"{name} [{cfg}]: {txt}")

    # the note on ticks closer together than the block allows
    j = max(r["jump"] for r in runs if not r["spaced"] and r["cfg"] == "own")
    print(f"\n  NOTE  with ticks on neighbouring clocks (never so on the board) a target in RAMP with fast low moved by up to {j:,} in "
          f"one tick (RAMP_STEP is {CONFIGS['own']['RAMP_STEP']}):\n        the step is worked out one clock early. The rules above are not claimed there; the model still agrees.")

    # planted faults
    if not a.no_planted:
        print("\n4. Planted faults: one line of safety.v changed; the named checks must fail (numbers 'small')")
        real_fail = {k for k in RULES if any(r["rules"][k][1] for r in sp)} | {nm for c in dres for nm, ok, _ in dres[c] if not ok}
        covered = set()
        for name, r in pres.items():
            what, targets = PLANTED[name][2], PLANTED[name][3]
            if r.get("skipped"):
                if name == "hits_wrap":
                    print("  ----  hits_wrap: not planted (it is for a safety.v whose overcurrent count stops at 15; this one's wraps)")
                else:
                    line(False, f"{name}: the line to change was not found in safety.v (the test needs bringing up to date)")
                continue
            if "error" in r:
                line(False, f"{name}: the changed copy did not build:\n{r['error']}"); continue
            missed = [t for t in targets if t not in r["failed"]]
            covered |= set(targets) - set(missed)
            line(not missed, f"{name} ({what}): caught by {', '.join(t for t in targets if t in r['failed']) or 'NOTHING NAMED'}"
                 + (f"; MISSED by {', '.join(missed)}" if missed else "")
                 + f"; the model {'differs too' if r['model'] else 'DOES NOT differ'}; also failing: "
                 + (", ".join(t for t in r["failed"] if t not in targets) or "nothing else"))
        allnames = list(RULES) + sorted({nm for nm, _, _ in dres["small"]})
        lacking = [nm for nm in allnames if nm not in covered and nm not in real_fail]
        line(not lacking, "every rule and directed case was failed by a planted fault, or by the real file"
             + (f" -- NOT: {', '.join(lacking)}" if lacking else ""))
        nomodel = [nm for nm, r in pres.items() if not r.get("skipped") and "error" not in r and not r["model"]]
        line(not nomodel, "the model differs from every planted fault" + (f" -- NOT from: {', '.join(nomodel)}" if nomodel else ""))

    print(f"\n{'FAIL' if fails else 'PASS'}: {fails} failing line(s); {time.time() - t0:.0f} s; work in {work}")
    if not a.work:
        shutil.rmtree(work, ignore_errors=True)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
