#!/usr/bin/env python3
"""fpga/trial/rtl/pwm3.v and its deadtime module, with random inputs, every clock checked, and sums done by hand.

WHAT THE MODULE IS. pwm3.v makes the six on/off signals for the three legs of a motor's power stage. A "leg" is two
switches, a high one and a low one, between the supply and ground; if both are ever on together the supply is
shorted through them ("shoot-through"). So after one goes off there is a wait with both off, the "dead time",
before the other goes on. A counter runs 0 -> HALF -> 0, one "period"; a leg's high switch is wanted on while the
counter is below that leg's "compare value", so a larger compare value means on for longer (the "duty"). Two
one-clock pulses mark the period: "sample" when the counter is at the top, "valley" when it is back at 0.

WHAT IS CHECKED (the names are the ones printed). A clock is numbered n; "in" is what a rising clock edge sees.
  both_on     no leg ever has high and low on at the same clock.
  dead_min    whenever a switch goes on, the other switch of its leg has been off for at least DEAD clocks.
  dead_exact  with run steady, that gap is DEAD + 1 clocks exactly (so a dead time that is too LONG is seen too).
  min_off     a switch that went off stays off at least DEAD + 1 clocks: no short off-glitch.
  glitch_clk  no output changes at a falling clock edge or when an input changes: only at a rising edge. So no
              pulse, on or off, is ever shorter than one whole clock (27.8 ns at 36 MHz). That is the stated minimum.
  min_pulse   the shortest on-pulse in the steady sweep (compare value held still) is the one the hand sum gives
              (see below): 1 clock if DEAD is odd, 2 if even, on both sides.
  one_pulse   with run steady, a switch goes on at most once a period (high side counted sample to sample, low
              side valley to valley).
  run_off     if run was 0 at clock n-1, all six outputs are 0 at clock n: off at the next rising edge after the
              one that saw run low, whatever else is going on.
  reset_off   all outputs are 0 at any clock that saw reset.
  sv_period   valley is one clock long, exactly 2 x HALF clocks after the valley before (a reset counts as one).
  sv_place    sample is one clock long, exactly HALF clocks after each valley, and nowhere else.
  duty        the steady sweep: a compare value c held still, on-clocks per period counted, against the hand sum.
  latch       the same, but with other values on the compare inputs at every clock except the one a valley takes
              them at: the answer must not change (only that one clock's value counts).
  edges       the steady sweep: where the on-pulse sits. Against the hand sum, to the clock.
  model       all eight outputs, every clock, against a second description of the module written into the harness
              (a position counter and a "clock the dead time began at", not the RTL's registers).

THE HAND SUMS. The counter takes 0 once a period, HALF once, every value between twice. "Wanted on" is one
register behind the counter and the output one more register behind that; a switch goes off 1 clock after it stops
being wanted and on DEAD + 2 clocks after it starts (1 for the other to go off, DEAD + 1 of dead time).
  high wanted for   wh = 2c - 1 clocks  (c from 1 to HALF),    low wanted for   wl = 2(HALF - c) + 1
  on-time           high = wh - (DEAD + 1),  low = wl - (DEAD + 1)       -> duty = (2c - DEAD - 2) / (2 HALF)
  if wh < DEAD + 2  the high switch never comes on, and the low one is off DEAD + 1 clocks around the valley
  if wl < DEAD + 2  the low switch never comes on, and the high one is off DEAD + 1 clocks around the sample
  c = 0: low on all the time. c > HALF: high on all the time.
  high on from clock  valley + DEAD + 4 - c  to  valley + c + 1:  its middle is (DEAD + 5) / 2 clocks AFTER valley
  low  on from clock  sample + DEAD + 3 - (HALF - c)  to  sample + (HALF - c) + 2:  the same, after sample
When the compare value CHANGES at a valley from c1 to c2, the high pulse that straddles that valley has its first
half from c1 and its second from c2: wanted for c1 + c2 - 1 clocks, on for c1 + c2 - DEAD - 2. So it is not centred,
and with DEAD even a 1-clock high pulse can still happen across a change. The low pulse lies between two valleys
and is always from one value. (The "model" check covers the changing case at every clock.)
With HALF = 900, DEAD = 104 at 36 MHz: the period is 50 us (20 kHz), the dead time 105 clocks = 2.917 us, the duty is
c / 900 less 106 clocks (5.89 %), and "sample" is 54.5 clocks (1.514 us) before the middle of the low on-time.
The tolerance is zero: every count must match to the clock.

PLANTED FAULTS. Each property must also be able to fail: FAULTS below is a list of small changes to a copy of
pwm3.v (made in the temporary directory), each with the property it must trip.

NOT COVERED: anything outside pwm3.v (whether foc_core2.v's compare values keep the pulses sensible, what the
DRV8353 does with a 28 ns pulse, the FPGA's pin delays and skew between the six outputs, the gate driver's own
dead time); values of DEAD above 255 (the dead-time counter is 8 bits, and a larger DEAD is cut down with no
warning); HALF not above DEAD + 4; the state before the first reset; signals that are not clean 0 or 1.
The "model" check shares my reading of the RTL with the other checks, so it is not a second opinion on what the
module SHOULD do, only on whether it does what the comments and the hand sums say at every clock.

Run: python3 fpga/dual/tests/test_pwm3_deadtime.py     (about two minutes on a busy machine; exit 1 on a failure, 2 if not run)
PWM3_TEST_DIR=<dir> builds there and keeps it; --rtl <file> tests another copy of pwm3.v (no planted faults then).
"""
import concurrent.futures
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
RTL = HERE.parents[1] / "trial" / "rtl" / "pwm3.v"
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
SEEDS = [1, 2, 3]
# (HALF, W, DEAD, random clocks per seed): the board's own numbers, then small ones where every compare value is
# swept, with DEAD even, and with DEAD = 0
CONFIGS = [(900, 11, 104, 1_500_000), (900, 11, 15, 1_500_000), (37, 7, 4, 400_000), (20, 5, 0, 200_000)]
PROPS = ["both_on", "dead_min", "dead_exact", "min_off", "glitch_clk", "min_pulse", "one_pulse", "run_off", "reset_off",
         "sv_period", "sv_place", "duty", "latch", "edges", "model"]

A = "ha <= run && (cnt < ca); la <= run && !(cnt < ca);"
B = "hb <= run && (cnt < cb); lb <= run && !(cnt < cb);"
C = "hc <= run && (cnt < cc); lc <= run && !(cnt < cc);"
BLIP = "(cnt == HALF / 2 && !up)"
# (name, [(text to find, text to put instead), ...], the properties that must fail)
FAULTS = [
    ("low_side_not_through_dead_time", [(".want_h(ha && start_h[0]), .want_l(la && start_l[0]), .h(inh[0]), .l(inl[0]));",
                                         ".want_h(ha && start_h[0]), .want_l(la && start_l[0]), .h(inh[0]), .l());\n    assign inl[0] = la;")], ["both_on"]),
    ("dead_time_2_short_after_low", [("            l <= 1'b0; t <= DEAD;", "            l <= 1'b0; t <= DEAD - 2;")], ["dead_min", "min_off"]),
    ("dead_time_2_short_after_high", [("h <= 1'b0; t <= DEAD;", "h <= 1'b0; t <= DEAD - 2;")], ["dead_min", "min_off"]),
    ("dead_time_1_long_after_high", [("h <= 1'b0; t <= DEAD;", "h <= 1'b0; t <= DEAD + 1;")], ["dead_exact", "min_pulse"]),
    ("compare_off_by_one", [(A, A.replace("cnt < ca", "cnt <= ca"))], ["duty", "edges"]),
    ("run_does_not_gate_high", [("ha <= run && (cnt < ca);", "ha <= (cnt < ca);")], ["run_off"]),
    ("run_one_clock_late", [("reg ha, hb, hc, la, lb, lc;", "reg ha, hb, hc, la, lb, lc, run_q;"),
                            (C, "run_q <= run; hc <= run_q && (cnt < cc); lc <= run_q && !(cnt < cc);")], ["run_off"]),
    ("reset_leaves_switches", [("h <= 1'b0; l <= 1'b0; t <= DEAD;", "t <= DEAD;")], ["reset_off"]),
    ("period_2_short", [("if (cnt == 1) begin up <= 1'b1;", "if (cnt == 2) begin up <= 1'b1;")], ["sv_period"]),
    ("valley_2_long", [("valley <= 1'b0;\n", "valley <= 1'b0;\n        if (!rst && up && cnt == 0) valley <= 1'b1;\n")], ["sv_period"]),
    ("sample_2_early", [("up <= 1'b0; sample <= 1'b1;", "up <= 1'b0;"),
                        ("valley <= 1'b0;\n", "valley <= 1'b0;\n        if (!rst && up && cnt == HALF - 3) sample <= 1'b1;\n")], ["sv_place"]),
    ("sample_twice", [("valley <= 1'b0;\n", "valley <= 1'b0;\n        if (!rst && cnt == HALF - 1) sample <= 1'b1;\n")], ["sv_place"]),
    ("compare_taken_on_the_way_up", [("cnt <= cnt + 1'b1;", "cnt <= cnt + 1'b1; cb <= cmp_b;")], ["latch"]),
    ("compare_taken_a_clock_early", [("if (cnt == 1) begin up <= 1'b1; valley <= 1'b1; ca <= cmp_a;",
                                      "if (cnt == 2) ca <= cmp_a;\n            if (cnt == 1) begin up <= 1'b1; valley <= 1'b1;")], ["latch"]),
    ("extra_pulse", [(B, f"hb <= run && ((cnt < cb) ^ {BLIP}); lb <= run && !((cnt < cb) ^ {BLIP});")], ["one_pulse"]),
    ("half_clock_pulse", [(".h(inh[1]), .l(inl[1]));", ".h(hb_raw), .l(inl[1]));\n    assign inh[1] = hb_raw & ~(clk & cnt[0]);"),
                          ("deadtime #(.DEAD(DEAD)) db", "wire hb_raw;\n    deadtime #(.DEAD(DEAD)) db")], ["glitch_clk"]),
    ("output_follows_run_directly", [(".h(inh[2]), .l(inl[2]));", ".h(hc_raw), .l(inl[2]));\n    assign inh[2] = hc_raw & run;"),
                                     ("deadtime #(.DEAD(DEAD)) dc", "wire hc_raw;\n    deadtime #(.DEAD(DEAD)) dc")], ["glitch_clk"]),
    ("outputs_one_clock_late", [("reg ha, hb, hc, la, lb, lc;", "reg ha, hb, hc, la, lb, lc, pa, pb, pc, qa, qb, qc;"),
                                (A, "pa <= run && (cnt < ca); qa <= run && !(cnt < ca); ha <= pa; la <= qa;"),
                                (B, "pb <= run && (cnt < cb); qb <= run && !(cnt < cb); hb <= pb; lb <= qb;"),
                                (C, "pc <= run && (cnt < cc); qc <= run && !(cnt < cc); hc <= pc; lc <= qc;")], ["edges"]),
    ("dead_time_ignores_its_counter", [("end else if (t != 0) begin", "end else if (t != 0 && want_l) begin")], ["model", "dead_min"]),
]


def hand(c, half, dead):
    """On-clocks per period (high, low), and the on-pulse edges (high from valley, low from sample) or None."""
    if c == 0:
        return 0, 2 * half, None, None
    if c > half:
        return 2 * half, 0, None, None
    wh, wl = 2 * c - 1, 2 * (half - c) + 1
    if wh < dead + 2:
        return 0, 2 * half - (dead + 1), None, None
    if wl < dead + 2:
        return 2 * half - (dead + 1), 0, None, None
    return wh - (dead + 1), wl - (dead + 1), (dead + 4 - c, c + 2), (dead + 3 - (half - c), (half - c) + 3)


def seen(edge, half):
    """How a pulse with these edges shows in the harness's window, which is HALF clocks either side of the valley
    (or sample): (pulses, first on clock, first off clock). A pulse that runs past the window's end comes back in
    at its start, one period earlier, and so counts as two. That happens only when DEAD is 0 or 1."""
    r, f = edge
    return (1, r, f) if f <= half else (2, -half, f - 2 * half)


def build(d, rtl, cfg, exe):
    half, w, dead, _ = cfg
    d.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator")) if (V / "bin/verilator").exists() else dict(os.environ)
    b = subprocess.run([str(exe), "--cc", "--exe", "--build", "-Wno-fatal", "--top-module", "pwm3", f"-GHALF={half}", f"-GW={w}",
                        f"-GDEAD={dead}", "-Mdir", str(d), str(rtl), str(HERE / "pwm3_deadtime_harness.cpp"), "-o", "t"],
                       env=env, capture_output=True, text=True)
    return None if b.returncode == 0 else (b.stdout[-1500:] + b.stderr[-1500:])


def run(d, cfg, seed):
    """One run. Returns {property: [checks, fails]} and the lines that describe the first failures."""
    half, w, dead, nrandom = cfg
    r = subprocess.run([str(d / "t"), str(half), str(w), str(dead), str(seed), str(nrandom)], capture_output=True, text=True)
    res = {p: [0, 0] for p in PROPS}
    notes, shortest = [], {"high": 10 ** 9, "low": 10 ** 9}
    if r.returncode:
        notes.append(f"the simulation stopped with code {r.returncode}: {r.stderr[-300:]}")
        res["model"][1] += 1
    for line in r.stdout.splitlines():
        f = line.split()
        if f[0] == "C":
            res[f[1]][0] += int(f[2]); res[f[1]][1] += int(f[3])
        elif f[0] == "F":
            notes.append(line[2:])
        elif f[0] == "M":
            g, leg, c, onh, onl, nh, rh, fh, nl, rl, fl = map(int, f[1:])
            eh, el, edge_h, edge_l = hand(c, half, dead)
            p = "latch" if g else "duty"
            res[p][0] += 1
            if (onh, onl) != (eh, el):
                res[p][1] += 1
                if res[p][1] <= 3:
                    notes.append(f"{p} seed={seed} leg={leg} compare={c}: high on {onh} clocks a period, low {onl}; by hand {eh}, {el}")
            for side, cnt, r, f in (("high", nh, rh, fh), ("low", nl, rl, fl)):
                if cnt == 1 and (r, f) != (-half, half):    # one whole pulse inside the window, not "on all the time"
                    shortest[side] = min(shortest[side], f - r)
            if edge_h and not g:
                res["edges"][0] += 1
                if (nh, rh, fh, nl, rl, fl) != (*seen(edge_h, half), *seen(edge_l, half)):
                    res["edges"][1] += 1
                    if res["edges"][1] <= 3:
                        notes.append(f"edges seed={seed} leg={leg} compare={c}: high on from valley{rh:+d} to valley{fh - 1:+d} ({nh} pulse), "
                                     f"low from sample{rl:+d} to sample{fl - 1:+d} ({nl} pulse); by hand valley{edge_h[0]:+d} to "
                                     f"valley{edge_h[1] - 1:+d}, sample{edge_l[0]:+d} to sample{edge_l[1] - 1:+d}")
    want = 1 if dead % 2 else 2
    res["min_pulse"][0] += 2
    for side in ("high", "low"):
        got = shortest[side]
        if got != want:
            res["min_pulse"][1] += 1
            notes.append(f"min_pulse seed={seed}: the shortest {side}-side on-pulse in the sweep is {got} clocks; by hand {want}")
    return res, notes


def main():
    exe = V / "bin/verilator" if (V / "bin/verilator").exists() else shutil.which("verilator")
    if not exe:
        print("not run: Verilator is not installed"); return 2
    rtl, planted = RTL, True
    if "--rtl" in sys.argv:
        rtl, planted = pathlib.Path(sys.argv[sys.argv.index("--rtl") + 1]).resolve(), False
    keep = os.environ.get("PWM3_TEST_DIR")
    tmp = pathlib.Path(keep) if keep else pathlib.Path(tempfile.mkdtemp(prefix="pwm3_deadtime_"))
    tmp.mkdir(parents=True, exist_ok=True)
    text = rtl.read_text()
    fails = 0
    jobs = [(f"real{i}", rtl, cfg) for i, cfg in enumerate(CONFIGS)]
    broken = []
    if planted:
        for name, edits, _ in FAULTS:
            t = text
            for find, put in edits:
                if t.count(find) != 1:
                    broken.append(name)
                t = t.replace(find, put)
            (tmp / name).mkdir(exist_ok=True)
            (tmp / name / "pwm3.v").write_text(t)
            jobs.append((name, tmp / name / "pwm3.v", CONFIGS[0]))
    with concurrent.futures.ThreadPoolExecutor(max(1, min(8, os.cpu_count() or 1))) as pool:
        built = dict(zip([j[0] for j in jobs], pool.map(lambda j: build(tmp / j[0] / "obj", j[1], j[2], exe), jobs)))
        for i, cfg in enumerate(CONFIGS):
            half, w, dead, nrandom = cfg
            print(f"pwm3.v with HALF = {half}, W = {w}, DEAD = {dead}: a steady sweep, then {nrandom:,} random clocks, seeds {SEEDS}")
            if built[f"real{i}"]:
                print(f"  FAIL  it does not build:\n{built[f'real{i}']}"); fails += 1; continue
            total, notes = {p: [0, 0] for p in PROPS}, []
            for res, n in pool.map(lambda s: run(tmp / f"real{i}" / "obj", cfg, s), SEEDS):
                notes += n
                for p in PROPS:
                    total[p][0] += res[p][0]; total[p][1] += res[p][1]
            for p in PROPS:
                ok = total[p][1] == 0 and total[p][0] > 0
                fails += not ok
                print(f"  {'PASS' if ok else 'FAIL'}  {p:10s} {total[p][0]:>10,} checks, {total[p][1]:,} failed")
            for x in notes[:30]:
                print("          " + x)
        if planted:
            half, w, dead, nrandom = CONFIGS[0]
            print(f"planted faults: pwm3.v broken one way at a time (HALF = {half}, DEAD = {dead}, seed {SEEDS[0]}); the named check must fail")
            caught = {p: [] for p in PROPS}
            results = pool.map(lambda f: None if built[f[0]] else run(tmp / f[0] / "obj", CONFIGS[0], SEEDS[0]), FAULTS)
            for (name, _, must), r in zip(FAULTS, results):
                if name in broken:
                    print(f"  FAIL  planted {name}: the text to break is not in pwm3.v (once) any more"); fails += 1; continue
                if r is None:
                    print(f"  FAIL  planted {name}: the broken copy does not build:\n{built[name]}"); fails += 1; continue
                tripped = [p for p in PROPS if r[0][p][1]]
                for p in tripped:
                    caught[p].append(name)
                ok = all(p in tripped for p in must)
                fails += not ok
                print(f"  {'PASS' if ok else 'FAIL'}  planted {name}: must fail {', '.join(must)}; failed {', '.join(tripped) or 'NOTHING'}")
            for p in PROPS:
                named = [f[0] for f in FAULTS if p in f[2] and p in [q for q in PROPS if f[0] in caught[q]]]
                ok = bool(named)
                fails += not ok
                print(f"  {'PASS' if ok else 'FAIL'}  {p} can fail: {len(caught[p])} planted faults trip it, {len(named)} of them on purpose")
    if not keep:
        shutil.rmtree(tmp, ignore_errors=True)
    print("pwm3.v: every check passed and every planted fault was caught." if not fails else f"pwm3.v: {fails} LINES FAILED.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
