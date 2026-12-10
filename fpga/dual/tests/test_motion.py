#!/usr/bin/env python3
"""fpga/dual/rtl/motion.v (the speed and position loops) against a model of it, clock by clock, and against rules.

Run:  python3 fpga/dual/tests/test_motion.py                 (about two minutes; exit 0 = all pass, 1 = a FAIL, 2 = not run)
      python3 fpga/dual/tests/test_motion.py --seed 7        other random runs (the default seed is 1)
      python3 fpga/dual/tests/test_motion.py --rtl /path/to/motion.v      another copy of the module
      python3 fpga/dual/tests/test_motion.py --no-planted    skip the planted faults
      python3 fpga/dual/tests/test_motion.py --mode-unlatched  for a motion.v from before 2026-12-10 that read the
                                                             mode again at the end of the update

This extends fpga/dual/test_motion.py, which has seven cases worked by hand with the motor still.

Terms. motion.v is the "outer loop": from where the motor is (the encoder's count, 8192 to a turn) and where or how
fast it should be, it works out the torque-making current to ask for, iq_out. A "tick" is one PWM period. The loop
"updates" once every 20 ticks (1 ms). The "limit" is the largest current it may ask for. The "integrator" (integ
in the code) is the running sum that speed mode adds to, so that a small lasting error still gets corrected.
"Wind-up" is that sum growing while the answer is already at the limit: it then takes as long again to empty, and
the speed overshoots. "Hold" is the input that says the bridge is off; the sum must be zero then.
"dir" (since 2026-12-10, audit finding 5): 1 means the sensor counts backwards; each step of the count is then taken
the other way. The sum keeps its 256ths since the same day (audit finding 26): g2 x error / 256 is no longer rounded
down at every update; what is left over (0 to 255 256ths, inside the module) goes into the next update's product.

What is checked, on the real motion.v:
  model     A model of the module written here in Python, one step per clock, must give the same iq_out, position,
            speed and integrator after EVERY clock, for random targets, limits (0, negative and -32768 among
            them), gains, modes changed mid-run, hold going on and off, resets, and an encoder that turns both
            ways, reverses and wraps at 8192. One random run has dir = 1 throughout, the stress run changes it.
  position  position = the true travel of the shaft (taken the other way when dir = 1), modulo 2^32. The encoder count is made from a "true" position
            kept here as a plain integer, so this does not lean on the model. One run turns the shaft through more
            than 2^32 counts (524,288 turns) and goes back and forth across the place where 32 bits wrap.
  speed     at each update, speed = position now - position at the last update (low 16 bits).
  limit     in speed and position mode iq_out is never larger than the limit's size, once the limit and the mode
            have been steady for one update. In torque mode (and mode 3) iq_out is the limit register itself.
  formula   at each update whose inputs are steady, iq_out and the integrator are what the formulas in motion.v's
            header give, worked here once per update from the inputs and the position (not clock by clock). The
            sum's step may be g2 x error / 256 rounded down or up: which one depends on the 256ths kept inside.
  wind-up   at an update where the answer is past the limit and the error pushes it further, the integrator
            does not change.
  hold      at an update with hold on, the integrator is zero afterwards.
  hand      short cases with answers worked by hand, each beside its case below.
  one mode  an update uses ONE mode from start to finish (the error and the formula belong to the same mode).

Every rule has a planted fault: a copy of motion.v with one line changed, which the named check must FAIL on.
That shows the check can fail. The copies are made in a temporary directory; motion.v itself is not touched.

Not covered:
  * Ticks closer than 80 clocks per update. The rules are checked with ticks 4 to 9 clocks apart (80 to 180 clocks
    per update; an update takes 67). One run has ticks 1 to 6 clocks apart, which restarts updates half way; there
    only the model is compared. On the board a tick is a PWM period, thousands of clocks.
  * Whether the loop is stable or well tuned on a motor (lessons 14 and 15), and what channel_core.v does with
    iq_out afterwards.
  * EVERY, CPR and W other than the defaults (20, 8192, 13).
  * A step of exactly half a turn (4096 counts in one clock): the true direction cannot be known. The model is
    compared there (the module takes it as forwards if the count went up); the "position" rule is not.
  * The model was written from reading motion.v. A misreading shared by both would not show in "model"; the
    position, speed, formula and hand checks are the guard against that.
  * Between updates: after the limit is lowered, iq_out stays above it until the next update (up to 1 ms). The
    script prints how long that was in these runs; it is not judged.
"""
import argparse
import concurrent.futures
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RTL = ROOT / "fpga/dual/rtl/motion.v"
HARNESS = HERE / "motion_harness.cpp"
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"

EVERY, CPR = 20, 8192
DONE = 70              # clocks from an update's tick to its answer: 1 + 3 x 22 + 1 = 68, and two to spare
ST = np.dtype([("flags", "u1"), ("count", "<u2"), ("target", "<i2"), ("limit", "<i2"), ("g1", "<i2"), ("g2", "<i2")])
OUT = np.dtype([("iq", "<i2"), ("speed", "<i2"), ("pos", "<i4"), ("integ", "<i4")])
CHECKS = ["model", "position", "speed", "limit", "formula", "wind-up", "hold"]


def s32(x):
    return ((x + 0x80000000) & 0xFFFFFFFF) - 0x80000000


def s16(x):
    return ((x + 0x8000) & 0xFFFF) - 0x8000


def sat20(x):
    return 524287 if x > 524287 else -524288 if x < -524288 else x


def size_of(limit):
    """The limit's size, as motion.v takes it: -32768 has no positive twin in 16 bits and counts as 32767."""
    return 32767 if limit == -32768 else -limit if limit < 0 else limit


def clamp(x, lim):
    return lim if x > lim else -lim if x < -lim else x


# ---------------------------------------------------------------------------------------------------------------
# The model: motion.v, one step per clock. Plain Python integers, so nothing overflows unless it is told to.
# ---------------------------------------------------------------------------------------------------------------
def model(st, latched=True):
    """What motion.v shows after each clock for the inputs in st. latched: the mode is kept at the update's tick
    (motion.v since 2026-12-10); False: read again 67 clocks later (motion.v before)."""
    N = len(st)
    flags, count = st["flags"].tolist(), st["count"].tolist()
    target, limit, g1, g2 = st["target"].tolist(), st["limit"].tolist(), st["g1"].tolist(), st["g2"].tolist()
    o_iq, o_sp, o_pos, o_int = [0] * N, [0] * N, [0] * N, [0] * N
    last = n = position = pos_then = speed = integ = iq = phase = 0
    err = mv = k = acc = mc = p_term = d_term = i_inc = mode_u = 0
    rem = frac = 0
    half = CPR // 2
    for c in range(N):
        f = flags[c]
        if f & 4:                                           # rst
            last = n = position = pos_then = speed = integ = iq = phase = 0
            err = mv = k = acc = mc = p_term = d_term = i_inc = mode_u = 0
            rem = frac = 0
            continue                                        # the outputs are already 0 in the lists
        mode = (f >> 3) & 3
        cnt = count[c]
        raw = cnt - last
        step = raw - CPR if raw > half else raw + CPR if raw < -half else raw
        if f & 32:                                          # dir: the count runs backwards
            step = -step
        if phase:
            if phase <= 3:
                if k != 21:                                 # the serial multiplier: one bit of mb a clock
                    if k == 0:
                        acc = rem if phase == 3 else 0      # the sum's 256ths go into the third product
                        mc = g1[c] if phase == 1 else g2[c]
                    else:
                        mb = mv if phase == 2 else err
                        if (mb >> (k - 1)) & 1:
                            acc = acc - mc if k == 20 else acc + mc     # the top bit weighs -2^19
                        mc <<= 1                            # never past 36 bits while it is still used
                    k += 1
                elif phase == 1:
                    p_term = acc >> 4; phase = 2; k = 0
                elif phase == 2:
                    d_term = acc >> 4; phase = 3; k = 0
                else:
                    i_inc = acc >> 8; frac = acc & 255; phase = 4; k = 0
            else:                                           # phase 4: the update
                phase = 0
                m = mode_u if latched else mode
                lim = size_of(limit[c])
                if m == 1:
                    s = p_term + integ
                    if (s > lim and err > 0) or (s < -lim and err < 0):
                        part = integ                        # "stuck": the sum is left alone
                        keep = rem
                    else:
                        part = clamp(integ + i_inc, lim)
                        keep = frac
                    iq = clamp(p_term + part, lim)
                    integ = 0 if f & 2 else part            # hold
                    rem = 0 if f & 2 else keep
                elif m == 2:
                    integ = rem = 0
                    iq = clamp(p_term - d_term, lim)
                else:
                    integ = rem = 0
                    iq = limit[c]
        if f & 1:                                           # tick
            if n == EVERY - 1:
                n = 0
                moved = s32(position - pos_then)
                speed = s16(moved)
                err = sat20(s32(target[c] - (position if mode == 2 else moved)))
                mv = sat20(moved)
                pos_then = position
                phase = 1; k = 0; mode_u = mode
            else:
                n += 1
            if mode == 0:
                iq = limit[c]
        last = cnt
        position = s32(position + step)
        o_iq[c] = iq; o_sp[c] = speed; o_pos[c] = position; o_int[c] = integ
    out = np.zeros(N, OUT)
    out["iq"], out["speed"], out["pos"], out["integ"] = o_iq, o_sp, o_pos, o_int
    return out


# ---------------------------------------------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------------------------------------------
def pack(tick, hold, rst, mode, count, target, limit, g1, g2, dirn=None):
    st = np.zeros(len(tick), ST)
    dirn = np.zeros(len(tick), bool) if dirn is None else dirn
    st["flags"] = (tick.astype(np.uint8) | (hold.astype(np.uint8) << 1) | (rst.astype(np.uint8) << 2)
                   | (mode.astype(np.uint8) << 3) | (dirn.astype(np.uint8) << 5))
    st["count"], st["target"], st["limit"], st["g1"], st["g2"] = count, target, limit, g1, g2
    return st


def piecewise(rng, N, mean_len, draw):
    """A signal that keeps a value for a random number of clocks (mean_len on average), then draws another."""
    lens = rng.geometric(1.0 / mean_len, size=int(N / mean_len * 1.5) + 20)
    while lens.sum() < N:
        lens = np.concatenate([lens, rng.geometric(1.0 / mean_len, size=len(lens))])
    return np.repeat(draw(len(lens)), lens)[:N]


def draw16(rng, special, small):
    """16-bit values: a third from the list of awkward ones, a third small, a third anything."""
    def f(n):
        kind = rng.integers(0, 3, n)
        return np.where(kind == 0, rng.choice(special, n),
                        np.where(kind == 1, rng.integers(-small, small + 1, n), rng.integers(-32768, 32768, n)))
    return f


def ticks(rng, N, gmin, gmax):
    t = np.zeros(N, bool)
    at = np.cumsum(rng.integers(gmin, gmax + 1, N // gmin + 2))
    t[at[at < N]] = True
    return t


def controls(rng, N, mean):
    """Everything but the encoder, changing at random clocks. mean: average clocks a value is kept."""
    target = piecewise(rng, N, mean, draw16(rng, [0, 1, -1, 100, -100, 32767, -32768, -32767], 400))
    limit = piecewise(rng, N, mean * 2, draw16(rng, [0, -32768, 32767, 1, -1, 1000, -1000, -32767], 3000))
    g1 = piecewise(rng, N, mean * 2, draw16(rng, [0, 16, 1, -1, 256, 32767, -32768, 4], 64))
    g2 = piecewise(rng, N, mean * 2, draw16(rng, [0, 256, 1, -1, 16, 32767, -32768, 64], 512))
    mode = piecewise(rng, N, mean * 2, lambda n: rng.choice([0, 1, 2, 3], n, p=[0.15, 0.45, 0.3, 0.1]))
    hold = piecewise(rng, N, mean * 2, lambda n: rng.random(n) < 0.25)
    rst = np.zeros(N, bool)
    rst[:2] = True
    for at in rng.integers(1000, N, max(1, N // 150000)):
        rst[at:at + int(rng.integers(1, 4))] = True
    return target, limit, g1, g2, mode, hold, rst


def travel(rng, N, v):
    """A true shaft position for each clock, from a speed v in counts per clock; never more than 4095 a clock."""
    x = np.floor(np.cumsum(v)).astype(np.int64)
    jitter = piecewise(rng, N, 2000, lambda n: rng.random(n) < 0.3) * rng.integers(-1, 2, N)
    dx = np.clip(np.diff(x, prepend=0) + jitter, -4095, 4095)
    return np.cumsum(dx)


def run_random(seed, N=400_000, backwards=False):
    rng = np.random.default_rng(seed)
    def speeds(n):
        kind = rng.choice(5, n, p=[0.25, 0.15, 0.35, 0.15, 0.10])
        top = np.array([0.0, 0.1, 3.0, 60.0, 4095.0])[kind]
        return rng.uniform(-1, 1, n) * top
    x = travel(rng, N, piecewise(rng, N, 3000, speeds))
    target, limit, g1, g2, mode, hold, rst = controls(rng, N, 700)
    return dict(st=pack(ticks(rng, N, 4, 9), hold, rst, mode, x & (CPR - 1), target, limit, g1, g2, np.full(N, backwards)),
                x=x, gmax=9, sign=-1 if backwards else 1)


def run_wrap(seed):
    """Through 2^31 counts, back and forth across it, and on past 2^32 in all."""
    rng = np.random.default_rng(seed)
    parts = [np.full(524_000, 4095.0)]                                  # to 1.7 million counts short of 2^31
    # back and forth over 2^31, steered so that every seed crosses it: head for the far side at a random speed, in
    # pieces of random length, and turn round once at least 200,000 counts past it
    at, side, mid = 524_000 * 4095 - 2**31, 1, []
    while sum(len(m) for m in mid) < 80_000:
        m = np.full(int(rng.integers(50, 400)), side * rng.uniform(1000, 4095))
        mid.append(m)
        at += m.sum()
        if at * side > 200_000:
            side = -side
    while at < 200_000:                                                 # and end on the far side, to go on from
        mid.append(np.full(100, 4095.0))
        at += 409_500
    parts.append(np.concatenate(mid))
    parts.append(np.full(530_000, 4095.0))                              # round to zero again and past it
    parts.append(piecewise(rng, 40_000, 300, lambda n: rng.uniform(-4095, 4095, n)))
    parts.append(np.full(120_000, -4095.0))
    v = np.concatenate(parts)
    N = len(v)
    x = travel(rng, N, v)
    target, limit, g1, g2, mode, hold, rst = controls(rng, N, 700)
    rst[2:] = False                                                     # no reset: the position must get there
    return dict(st=pack(ticks(rng, N, 4, 9), hold, rst, mode, x & (CPR - 1), target, limit, g1, g2), x=x, gmax=9)


def run_stress(seed, N=200_000):
    """Model only: ticks too close for an update to finish, an encoder that jumps anywhere, inputs changing fast."""
    rng = np.random.default_rng(seed)
    x = travel(rng, N, piecewise(rng, N, 500, lambda n: rng.uniform(-200, 200, n)))
    count = x & (CPR - 1)
    noisy = piecewise(rng, N, 3000, lambda n: rng.random(n) < 0.3)
    count = np.where(noisy, rng.integers(0, CPR, N), count)
    halfturn = piecewise(rng, N, 5000, lambda n: rng.random(n) < 0.1)   # steps of exactly half a turn, both ways
    count = np.where(halfturn, (np.arange(N) % 2) * 4096 + 17, count)
    target, limit, g1, g2, mode, hold, rst = controls(rng, N, 40)
    dirn = piecewise(rng, N, 5000, lambda n: rng.random(n) < 0.5)
    return dict(st=pack(ticks(rng, N, 1, 6), hold, rst, mode, count, target, limit, g1, g2, dirn), x=None, gmax=None)


# ---------------------------------------------------------------------------------------------------------------
# The cases worked by hand. Each block starts with a reset; ticks are 10 clocks apart, so update j has its tick
# at clock U(j) = 201 + 200 j of the block and its answer is in by U(j) + 70.
# ---------------------------------------------------------------------------------------------------------------
def U(j):
    return 201 + 200 * j


def block(N, mode, target, limit, g1, g2):
    b = dict(tick=np.zeros(N, bool), hold=np.zeros(N, bool), rst=np.zeros(N, bool), dir=np.zeros(N, bool), mode=np.full(N, mode),
             count=np.zeros(N, int), target=np.full(N, target), limit=np.full(N, limit), g1=np.full(N, g1),
             g2=np.full(N, g2))
    b["rst"][:2] = True
    b["tick"][11::10] = True
    return b


def hand_cases():
    """[(name, block, [(clock in the block, signal, by hand, the working)], group)]"""
    cases = []
    # The limit's size. Position mode, motor still at 0: iq_out = clamp(g1 x target / 16, limit's size).
    for target, g1, limit, want, why in [
            (100, 16, 1000, 100, "16 x 100 / 16"),
            (-100, 16, 1000, -100, "16 x -100 / 16"),
            (101, 8, 1000, 50, "808 / 16 = 50.5, rounded down"),
            (-101, 8, 1000, -51, "-808 / 16 = -50.5, rounded down"),
            (30000, 32767, 1000, 1000, "far over, held at the limit"),
            (30000, 32767, -1000, 1000, "a negative limit counts by its size"),
            (-30000, 32767, -1000, -1000, "and the same the other way"),
            (30000, 32767, 0, 0, "a limit of 0 allows nothing"),
            (30000, 32767, -32768, 32767, "-32768 is taken as 32767"),
            (-30000, 32767, -32768, -32767, "and the same the other way"),
            (-30000, 32767, -1, -1, "a limit of -1 allows -1")]:
        b = block(U(0) + 80, 2, target, limit, g1, 0)
        cases.append((f"position mode, still, target {target}, g1 {g1}, limit {limit}", b,
                      [(U(0) + DONE, "iq", want, why)], "hand"))
    # Speed mode with both extremes: error = -32768 - 0, g1 = -32768: 2^30 / 16, far over the limit.
    b = block(U(0) + 80, 1, -32768, 32767, -32768, 0)
    cases.append(("speed mode, still, target -32768, g1 -32768, limit 32767", b,
                  [(U(0) + DONE, "iq", 32767, "-32768 x -32768 / 16 = 2^26, held at the limit")], "hand"))
    # Wind-up. Speed mode, still, g1 = 16, g2 = 256, limit 500, target 1000 for 30 updates: g1 x 1000 / 16 = 1000
    # is over the limit and the error pushes further, so the sum must stay 0. Then target -10: p = -10, the sum
    # gets 256 x -10 / 256 = -10, iq_out = -20. (With wind-up the sum would have been 500 and iq_out 480.)
    b = block(U(31) + 80, 1, 1000, 500, 16, 256)
    b["target"][U(29) + 100:] = -10
    cases.append(("wind-up: speed mode, still, target 1000 for 30 updates, limit 500, then target -10", b,
                  [(U(29) + DONE, "iq", 500, "held at the limit"), (U(29) + DONE, "integ", 0, "the sum was not added to"),
                   (U(30) + DONE, "integ", -10, "256 x -10 / 256"), (U(30) + DONE, "iq", -20, "-10 - 10")], "hand"))
    # Hold. Speed mode, still, g1 = 0, g2 = 256, target 100, limit 10000: the sum gains 100 an update, 1000 after
    # ten. Hold on over three updates: the sum is 0. Hold off: 100 after the first update.
    b = block(U(13) + 80, 1, 100, 10000, 0, 256)
    b["hold"][U(9) + 100:U(12) + 100] = True
    cases.append(("hold: speed mode, still, g2 256, target 100; hold on over updates 10 to 12", b,
                  [(U(9) + DONE, "integ", 1000, "10 x 100"), (U(9) + DONE, "iq", 1000, "the sum alone, g1 = 0"),
                   (U(12) + DONE, "integ", 0, "hold"), (U(13) + DONE, "integ", 100, "one update after hold"),
                   (U(13) + DONE, "iq", 100, "the sum alone")], "hand"))
    # One mode per update. The shaft is taken to 5000 counts and stops. Position mode, target 0, g1 = 1,
    # g2 = 256, limit 1000: iq_out = 1 x (0 - 5000) / 16 = -313 (rounded down). Then the host changes to speed
    # mode (the target, 0, now means "stand still"). The motor IS still: the error is 0, so by hand iq_out = 0 and
    # the sum = 0, whenever the change arrives. "after": the change arrives 100 clocks after an update's tick,
    # when that update is over. "during": it arrives 30 clocks after the tick, while the update is being worked out.
    for name, at in [("after", 100), ("during", 30)]:
        b = block(U(7) + 80, 2, 0, 1000, 1, 256)
        b["count"][2:102] = 50 * np.arange(1, 101)
        b["count"][102:] = 5000
        b["mode"][U(3) + at:] = 1
        cases.append((f"one mode: position mode at 5000 counts, then speed mode {at} clocks after a tick ({name} an update)", b,
                      [(U(1) + DONE, "iq", -313, "position mode: -5000 / 16, rounded down"),
                       (U(3) + DONE, "integ", 0, "speed mode, still, target 0: nothing to add") if name == "during" else
                       (U(4) + DONE, "integ", 0, "speed mode, still, target 0: nothing to add"),
                       (U(6) + DONE, "integ", 0, "and still 0 three updates on"),
                       (U(6) + DONE, "iq", 0, "no error, no current")], "one mode" if name == "during" else "hand"))
    # The sum keeps its 256ths (audit finding 26). Speed mode, still, g1 = 0, g2 = 32, limit 30000, target +1 (and
    # -1) for 1000 updates: by hand the sum is 32 x 1000 / 256 = +125 (and -125). Before: 0 and -1000.
    for target, want in ((1, 125), (-1, -125)):
        b = block(U(1000) + 80, 1, target, 30000, 0, 32)
        cases.append((f"the sum keeps its 256ths: speed mode, still, g2 32, target {target} for 1000 updates", b,
                      [(U(999) + DONE, "integ", want, f"32 x {target} x 1000 / 256")], "hand"))
    # dir = 1 (audit finding 5). Position mode, g1 = 16, target 0; the count falls to 8192 - 500 (500 backwards): by
    # hand position = +500 and iq_out = 16 x (0 - 500) / 16 = -500.
    b = block(U(2) + 80, 2, 0, 1000, 16, 0)
    b["count"][2:102] = (8192 - 5 * np.arange(1, 101)) % 8192
    b["count"][102:] = 8192 - 500
    b["dir"] = np.ones(len(b["tick"]), bool)
    cases.append(("dir = 1: position mode, the count falls by 500", b,
                  [(U(1) + DONE, "iq", -500, "16 x (0 - 500) / 16: back towards 0")], "hand"))
    return cases


def run_hand():
    cases = hand_cases()
    offs, at = [], 0
    for _, b, _, _ in cases:
        offs.append(at)
        at += len(b["tick"])
    cat = {k: np.concatenate([b[k] for _, b, _, _ in cases]) for k in cases[0][1]}
    st = pack(cat["tick"], cat["hold"], cat["rst"], cat["mode"], cat["count"], cat["target"], cat["limit"],
              cat["g1"], cat["g2"], cat["dir"])
    points = [(name, off + c, sig, want, why, group) for (name, _, pts, group), off in zip(cases, offs)
              for c, sig, want, why in pts]
    return dict(st=st, x=None, gmax=None, points=points)


# ---------------------------------------------------------------------------------------------------------------
# The rules, each worked from the inputs and the module's outputs alone (not from the model)
# ---------------------------------------------------------------------------------------------------------------
def describe(st, c):
    f = int(st["flags"][c])
    return (f"clock {c}: mode {(f >> 3) & 3}, hold {(f >> 1) & 1}, count {int(st['count'][c])}, target {int(st['target'][c])}, "
            f"limit {int(st['limit'][c])}, g1 {int(st['g1'][c])}, g2 {int(st['g2'][c])}")


def check_model(st, out, ref):
    bad = np.zeros(len(st), bool)
    for f in OUT.names:
        bad |= out[f] != ref[f]
    n = int(bad.sum())
    first = None
    if n:
        c = int(np.flatnonzero(bad)[0])
        first = describe(st, c) + "; " + ", ".join(
            f"{f} {int(out[f][c])} (model {int(ref[f][c])})" for f in OUT.names if out[f][c] != ref[f][c])
    return [n, len(st), first]


def check_position(st, out, x, sign=1):
    """position = true travel since the reset, modulo 2^32. After a reset the module believes the count was 0, so
    its first step is the shortest way from 0 to the count it sees."""
    N = len(st)
    idx = np.arange(N)
    rst = (st["flags"] & 4) != 0
    r = np.maximum.accumulate(np.where(rst, idx, -1))                   # the last reset clock
    first = np.minimum(r + 1, N - 1)                                    # the first clock after it
    c0 = st["count"][first].astype(np.int64)
    start = np.where(c0 > CPR // 2, c0 - CPR, c0)
    want = np.where(rst, 0, sign * (start + x - x[first]))
    want32 = ((want + 2**31) % 2**32 - 2**31).astype(np.int64)
    bad = out["pos"].astype(np.int64) != want32
    crossings = int(np.count_nonzero(np.diff((want + 2**31) // 2**32)))  # times the true position passed the wrap
    n = int(bad.sum())
    msg = None
    if n:
        c = int(np.flatnonzero(bad)[0])
        msg = describe(st, c) + f"; position {int(out['pos'][c])}, true travel {int(want[c])} = {int(want32[c])} in 32 bits"
    return [n, N, msg], crossings, int(want.max()) - int(want.min())


def check_limit(st, out, gmax):
    N = len(st)
    idx = np.arange(N)
    mode = (st["flags"] >> 3) & 3
    limit = st["limit"].astype(np.int64)
    size = np.where(limit == -32768, 32767, np.abs(limit))
    change = (st["flags"] & 4) != 0
    change[1:] |= (mode[1:] != mode[:-1]) | (limit[1:] != limit[:-1])
    change[0] = True
    steady = idx - np.maximum.accumulate(np.where(change, idx, 0)) >= EVERY * gmax + DONE
    iq = out["iq"].astype(np.int64)
    loop = (mode == 1) | (mode == 2)
    bad = steady & np.where(loop, np.abs(iq) > size, iq != limit)
    n = int(bad.sum())
    msg = None
    if n:
        c = int(np.flatnonzero(bad)[0])
        msg = describe(st, c) + f"; iq_out {int(iq[c])}, the limit's size {int(size[c])}"
    over = loop & (np.abs(iq) > size) & ~steady                         # not judged: the limit was just lowered
    longest = 0
    if over.any():
        edges = np.flatnonzero(np.diff(np.concatenate([[0], over.astype(np.int8), [0]])))
        longest = int((edges[1::2] - edges[::2]).max())
    at_limit = int(np.count_nonzero(steady & loop & (np.abs(iq) == size) & (size > 0)))
    return [n, int(steady.sum()), msg], at_limit, longest


def check_updates(st, out):
    """Once per update: speed, the formulas of motion.v's header, no wind-up, hold."""
    N = len(st)
    idx = np.arange(N)
    flags = st["flags"]
    rst = (flags & 4) != 0
    inputs = np.stack([flags & 0x1E, st["target"], st["limit"], st["g1"], st["g2"]]).astype(np.int64)
    change = np.ones(N, bool)
    change[1:] = (inputs[:, 1:] != inputs[:, :-1]).any(axis=0)
    lastchg = np.maximum.accumulate(np.where(change, idx, 0)).tolist()
    nticks = np.cumsum((flags & 1) != 0).tolist()
    fl, tg, lm = flags.tolist(), st["target"].tolist(), st["limit"].tolist()
    g1, g2 = st["g1"].tolist(), st["g2"].tolist()
    pos, spd, iq, integ = out["pos"].tolist(), out["speed"].tolist(), out["iq"].tolist(), out["integ"].tolist()
    res = {k: [0, 0, None] for k in ("speed", "formula", "wind-up", "hold")}

    def fail(key, c, text):
        res[key][0] += 1
        if res[key][2] is None:
            res[key][2] = "update at " + describe(st, c) + "; " + text
    n = pos_then = 0
    for c in np.flatnonzero(((flags & 1) != 0) | rst).tolist():
        if fl[c] & 4:
            n = pos_then = 0
            continue
        if n != EVERY - 1:
            n += 1
            continue
        n = 0
        before = pos[c - 1]                                 # the position the update's tick saw
        moved = s32(before - pos_then)
        pos_then = before
        res["speed"][1] += 1
        if spd[c] != s16(moved):
            fail("speed", c, f"speed {spd[c]}, moved {moved} counts since the last update")
        d = c + DONE
        if d >= N or lastchg[d] > c or nticks[d] - nticks[c] >= EVERY:
            continue                                        # an input changed during the update: not judged here
        mode, hold = (fl[c] >> 3) & 3, fl[c] & 2
        lim = size_of(lm[c])
        old = integ[c]
        if mode == 1:
            e = sat20(s32(tg[c] - moved))
            p, inc = (g1[c] * e) >> 4, (g2[c] * e) >> 8
            pushing = (p + old > lim and e > 0) or (p + old < -lim and e < 0)
            # the kept 256ths may round this update's step up by one: either answer is the formula's
            parts = [old] if pushing else [clamp(old + inc, lim), clamp(old + inc + 1, lim)]
            part = parts[0]
            want_iqs = [clamp(p + x, lim) for x in parts]
            want_iq = want_iqs[0]
            work = f"error {e}, g1 x error / 16 = {p}, g2 x error / 256 = {inc}, the sum before {old}"
            if hold:
                res["hold"][1] += 1
                if integ[d] != 0:
                    fail("hold", c, f"the sum is {integ[d]} after an update with hold on ({work})")
            elif pushing:
                res["wind-up"][1] += 1
                if integ[d] != old:
                    fail("wind-up", c, f"the sum went from {old} to {integ[d]} with the answer past the limit ({work})")
            else:
                res["formula"][1] += 1
                if integ[d] not in parts:
                    fail("formula", c, f"the sum is {integ[d]}, by the formula {' or '.join(map(str, parts))} ({work})")
        elif mode == 2:
            e = sat20(s32(tg[c] - before))
            p, dd = (g1[c] * e) >> 4, (g2[c] * sat20(moved)) >> 4
            want_iq = clamp(p - dd, lim)
            work = f"error {e}, g1 x error / 16 = {p}, g2 x speed / 16 = {dd}"
        else:
            want_iq = lm[c]
            work = "torque mode: the limit register itself"
        if mode != 1:
            want_iqs = [want_iq]
        res["formula"][1] += 1
        if iq[d] not in want_iqs:
            fail("formula", c, f"iq_out {iq[d]}, by the formula {' or '.join(map(str, want_iqs))} ({work})")
        if mode != 1 and integ[d] != 0:
            fail("formula", c, f"the sum is {integ[d]} outside speed mode")
    return res


# ---------------------------------------------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------------------------------------------
def make_run(spec):
    kind, seed = spec
    return {"random": run_random, "backwards": lambda s: run_random(s, backwards=True), "wrap": run_wrap, "stress": run_stress,
            "hand": lambda s: run_hand()}[kind](seed)


def prepare(args):
    """In a worker: make one run's inputs, work the model, keep both on disk."""
    spec, work, latched = args
    run = make_run(spec)
    name = f"{spec[0]}{spec[1]}"
    run["st"].tofile(f"{work}/{name}.in")
    model(run["st"], latched).tofile(f"{work}/{name}.ref")
    return name


def judge(args):
    """In a worker: one copy of the module on one run. Returns {check: [failures, things checked, first failure]}."""
    spec, work, exe, tag = args
    run = make_run(spec)
    name = f"{spec[0]}{spec[1]}"
    st = run["st"]
    outf = f"{work}/{name}.{tag}.out"
    r = subprocess.run([exe, f"{work}/{name}.in", outf], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"the simulation of {tag} stopped: {r.stderr[-500:]}")
    out = np.fromfile(outf, OUT)
    os.unlink(outf)
    ref = np.fromfile(f"{work}/{name}.ref", OUT)
    where = f"run {spec[0]}, seed {spec[1]}, "
    res, notes = {"model": check_model(st, out, ref)}, {}
    if run["x"] is not None:
        res["position"], notes["crossings"], notes["span"] = check_position(st, out, run["x"], run.get("sign", 1))
        res["limit"], notes["at_limit"], notes["lag"] = check_limit(st, out, run["gmax"])
        res.update(check_updates(st, out))
    for v in res.values():
        if v[2]:
            v[2] = where + v[2]
    points = []
    for pname, c, sig, want, why, group in run.get("points", []):
        points.append((pname, c, sig, want, why, group, int(out[sig][c])))
    return spec, tag, res, notes, points


PLANTED = [
    # (check that must fail, what the fault is, the line as it is, the line with the fault)
    ("limit", "speed mode's answer is not held within the limit",
     "iq_out <= clamp(p_term + (stuck ? integ : i_lim), lim);", "iq_out <= p_term + (stuck ? integ : i_lim);"),
    ("limit", "a limit of -32768 is negated in 16 bits (the fault of 2026-12-09, put back)",
     "(limit == -16'sd32768) ? 16'sd32767 : (limit < 0) ? -limit : limit;", "(limit < 0) ? -limit : limit;"),
    ("wind-up", "the sum is added to even when the answer is past the limit",
     "integ <= hold ? 32'sd0 : stuck ? integ : i_lim;", "integ <= hold ? 32'sd0 : i_lim;"),
    ("hold", "hold does not empty the sum",
     "integ <= hold ? 32'sd0 : stuck ? integ : i_lim;", "integ <= stuck ? integ : i_lim;"),
    ("position", "the top bit of position never changes (31 bits, not 32)",
     "position <= position + step;", "position[30:0] <= position[30:0] + {{17{step[W]}}, step};"),
    ("position", "the shortest way round is one count out",
     "(raw > CPR / 2) ? raw - CPR", "(raw > CPR / 2 + 1) ? raw - CPR"),
    ("speed", "the position kept for the next update includes this clock's step",
     "pos_then <= position;", "pos_then <= position + step;"),
    ("formula", "the position error is cut to 20 bits instead of being held there",
     "err <= sat20(err_now);", "err <= err_now[19:0];"),
    ("formula", "the multiplier adds the top bit of the error instead of taking it off",
     "acc <= (k == 5'd20) ? acc - mc : acc + mc;", "acc <= acc + mc;"),
    ("formula", "the sum is widened without its sign (the fault of 2026-12-09, put back)",
     "iq_out <= clamp(p_term + (stuck ? integ : i_lim), lim);",
     "iq_out <= clamp(p_term + (stuck ? integ : {16'd0, i_lim}), lim);"),
    ("model", "the integral gain is divided by 128, not 256",
     "i_inc <= prod >>> 8;", "i_inc <= prod >>> 7;"),
    ("position", "dir is ignored (audit finding 5, put back)",
     "wire signed [W:0] step = dir ? -step0 : step0;", "wire signed [W:0] step = step0;"),
    ("model", "the sum's 256ths are dropped (audit finding 26, put back)",
     "rem <= hold ? 8'd0 : stuck ? rem : frac;", "rem <= 8'd0;"),
    ("model", "the mode is read again at the end of the update (the fault of 2026-12-10, put back)",
     "case (mode_u)", "case (mode)"),
]


def build(src, d, verilator):
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator")) if (V / "bin/verilator").exists() else None
    b = subprocess.run([str(verilator), "--cc", "--exe", "--build", "-Wno-fatal", "--public-flat-rw", "-CFLAGS", "-O1",
                        "--top-module", "motion", "-Mdir", str(d), str(src), str(HARNESS), "-o", "t"],
                       env=env, capture_output=True, text=True)
    if b.returncode:
        raise RuntimeError(f"Verilator could not build {src}:\n{b.stdout[-1500:]}\n{b.stderr[-1500:]}")
    return str(d / "t")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rtl", default=str(RTL))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--no-planted", action="store_true")
    ap.add_argument("--mode-unlatched", action="store_true",
                    help="the model reads the mode again at the end of the update, as motion.v did before 2026-12-10")
    ap.add_argument("--work", help="a directory to build in and keep (default: a temporary one, removed)")
    a = ap.parse_args()
    verilator = V / "bin/verilator" if (V / "bin/verilator").exists() else shutil.which("verilator")
    if not verilator:
        print("not run: Verilator is not installed")
        return 2
    t0 = time.time()
    tmp = None
    if a.work:
        work = pathlib.Path(a.work)
        work.mkdir(parents=True, exist_ok=True)
    else:
        tmp = tempfile.TemporaryDirectory(prefix="motion_")
        work = pathlib.Path(tmp.name)
    text = pathlib.Path(a.rtl).read_text()
    planted = [] if a.no_planted else PLANTED
    sources = [("real", pathlib.Path(a.rtl))]
    for i, (_, _, old, new) in enumerate(planted):
        if text.count(old) != 1:
            print(f"not run: the line for planted fault {i} is not in {a.rtl} exactly once: {old}")
            return 2
        (work / f"p{i}").mkdir(exist_ok=True)
        (work / f"p{i}/motion.v").write_text(text.replace(old, new))
        sources.append((f"p{i}", work / f"p{i}/motion.v"))
    s = a.seed
    specs = [("random", s), ("random", s + 1), ("backwards", s + 2), ("wrap", s), ("stress", s), ("hand", 0)]
    fails = 0
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as pool, \
            concurrent.futures.ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as threads:
        builds = {tag: threads.submit(build, src, work / f"obj_{tag}", verilator) for tag, src in sources}
        list(pool.map(prepare, [(sp, str(work), not a.mode_unlatched) for sp in specs]))
        exes = {tag: f.result() for tag, f in builds.items()}
        jobs = [(sp, str(work), exes[tag], tag) for tag, _ in sources for sp in specs]
        results = list(pool.map(judge, jobs))

    def gather(tag):
        tot = {k: [0, 0, None] for k in CHECKS}
        notes = dict(crossings=0, span=0, at_limit=0, lag=0)
        points = []
        for spec, t, res, nt, pts in results:
            if t != tag:
                continue
            for k, (n, cov, first) in res.items():
                tot[k][0] += n
                tot[k][1] += cov
                tot[k][2] = tot[k][2] or first
            if spec[0] == "wrap":
                notes["crossings"], notes["span"] = nt["crossings"], nt["span"]
            notes["at_limit"] += nt.get("at_limit", 0)
            notes["lag"] = max(notes["lag"], nt.get("lag", 0))
            points += pts
        return tot, notes, points

    tot, notes, points = gather("real")
    clocks = tot["model"][1]
    print(f"motion.v ({a.rtl}), seed {a.seed}, {clocks:,} clocks: three random runs, one through the 32-bit wrap, "
          f"one with ticks too close, and the cases by hand" + (" [model: mode read again at the end of the update]" if a.mode_unlatched else ""))
    what = {
        "model": "iq_out, position, speed and the sum equal the model's after every clock",
        "position": "position = the true travel of the shaft, modulo 2^32",
        "speed": "speed = position now - position at the last update",
        "limit": "iq_out within the limit's size (speed, position); = the limit register (torque)",
        "formula": "iq_out and the sum as the header's formulas give, once per steady update",
        "wind-up": "the sum does not move while the answer is past the limit and pushed further",
        "hold": "the sum is zero after an update with hold on",
    }
    unit = {"model": "clocks", "position": "clocks", "speed": "updates", "limit": "steady clocks",
            "formula": "answers", "wind-up": "updates", "hold": "updates"}
    for k in CHECKS:
        n, cov, first = tot[k]
        ok = n == 0 and cov > 0
        fails += not ok
        extra = ""
        if k == "position":
            extra = f"; {notes['span']:,} counts end to end, {notes['crossings']} passes over the wrap"
            if notes["crossings"] < 3 or notes["span"] <= 2**32:
                ok = False
                fails += 1
                extra += " -- THE RUN DID NOT REACH THE WRAP"
        if k == "limit":
            extra = f"; at the limit on {notes['at_limit']:,} of them"
        print(f"  {'PASS' if ok else 'FAIL'}  {k:8s} {what[k]}: {n} wrong of {cov:,} {unit[k]}{extra}")
        if first:
            print(f"          first: {first}")
        if cov == 0:
            print("          nothing was checked: the runs never got there")
    print(f"        (not judged: after the limit was lowered iq_out stayed above it for up to {notes['lag']} clocks, "
          f"until the next update; the runs' updates are at most {EVERY * 9 + DONE} clocks apart)")
    print("  the cases by hand:")
    shown = None
    for pname, c, sig, want, why, group, got in points:
        if pname != shown:
            print(f"    {pname}")
            shown = pname
        ok = got == want
        fails += not ok
        label = {"iq": "iq_out", "integ": "the sum"}[sig]
        print(f"      {'PASS' if ok else 'FAIL'}  {'one mode' if group == 'one mode' else 'hand    '} clock {c}: {label} {got}, by hand {want} ({why})")
    if planted:
        print("  planted faults (a copy of motion.v with one line changed; the named check must fail on it):")
    for i, (check, title, _, _) in enumerate(planted):
        ptot, _, ppoints = gather(f"p{i}")
        caught = ptot[check][0] > 0
        others = [k for k in CHECKS if k != check and ptot[k][0] > 0]
        if any(got != want and rgot == want for (_, _, _, want, _, _, got), (_, _, _, _, _, _, rgot) in zip(ppoints, points)):
            others.append("hand")                           # a case by hand that the real module passes
        fails += not caught
        print(f"    {'PASS' if caught else 'FAIL'}  {check:8s} {title}: {ptot[check][0]:,} wrong of {ptot[check][1]:,}"
              + (f" (also seen by: {', '.join(others)})" if others else "")
              + ("" if caught else " -- NOT CAUGHT"))
    print(f"{'FAIL' if fails else 'PASS'}: {fails} failing line(s); {time.time() - t0:.0f} s")
    if tmp:
        tmp.cleanup()
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
