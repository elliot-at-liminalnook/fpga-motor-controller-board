"""quad_enc.v (the encoder counter) and ads7038_link.v (the link to the two converters), tried with random inputs.

What this is. Each module is built with Verilator and fed a long random input made here (fixed seeds, so every run
is the same). For every clock the answer is worked out here by a second, independent route, and the two are
compared. Each property is also tried against a PLANTED FAULT: a copy of the module with one line changed for the
worse, built the same way. The property must FAIL on that copy; if it does not, the check could never fail and
proves nothing, and this script says FAIL.

THE ENCODER (fpga/trial/rtl/quad_enc.v). An incremental encoder gives two square waves, A and B, a quarter step
apart ("quadrature"); which one leads tells the direction, and each edge of either is one count. A third wire, Z
(the "index"), pulses once a turn. The module passes each wire through two flip-flops before using it (a
"synchroniser": an edge that lands just as the clock ticks can leave the first flip-flop undecided for a moment,
and the second gives it a clock to settle). Checked here:
  * it follows legal quadrature in both directions at up to one edge per clock, with the answer two clocks late;
  * the count wraps 8191 -> 0 and 0 -> 8191 (also built with 1000 counts a turn, because 8192 is 2^13 and a
    13-bit counter wraps there by itself: at 8192 alone a missing wrap could not be seen);
  * edges that land within 1.5 ns of the clock edge, taken early or late at random, with a fixed delay on each
    wire and a random one on each edge;
  * a pulse shorter than one clock ("glitch") is either not seen, or moves the count by one for one clock only;
  * both wires changing in the same clock (not legal quadrature: the direction cannot be known) leaves the count
    where it was, and counting carries on from there;
  * the rising edge of Z sets the count to 0, once, however long Z stays high;
  * after a reset of three clocks or more the count is 0 and stays 0 until the wires move.
  By hand: the answer to "what should the count be" is the position the script itself walked, two clocks ago,
  modulo the counts per turn. No tolerance: every clock must match exactly.

THE CONVERTER LINK (fpga/dual/rtl/ads7038_link.v). The harness beside this file (quad_enc_adc_adc.cpp) holds a
model of the two ADS7038 converters, written from TI's data sheet SBAS979C (docs/datasheets/ads7038.pdf; pages in
brackets). The model writes down every pin change; this script measures the times and compares them with the data
sheet's limits AND with the figure worked by hand from the module's two constants (DIV = 4 clocks a bit, GAP = 22
clocks) at 36 MHz (one clock = 27.78 ns):
    conversion time tCONV, at most 600 ns [p7]            chip select high for GAP x 27.78 = 611.1 ns
    chip select high at least 200 ns, low at least 200 ns [p6]
    cycle time at least 1000 ns (1 MSPS) [p6]
    clock at most 60 MHz, period at least 16.67 ns [p6]   DIV x 27.78 = 111.1 ns (9 MHz)
    clock high and low each 0.45 to 0.55 of the period [p6]   2 clocks of 4 = 0.50
    tSU_CSCK, chip select low before the first rising clock edge, at least 3.5 ns [p6]   2 x 27.78 = 55.6 ns
    tD_CKCS, last falling clock edge before chip select rises, at least 6 ns [p6]        1 x 27.78 = 27.8 ns
    tSU_CKDI, data-in steady before the rising clock edge, at least 1.5 ns [p6]          55.6 ns
    tHT_CKDI, data-in steady after it, at least 2 ns [p6]                                55.6 ns
    tQT_ACQ and tD_CNVCAP, "quiet" times of 10 ns [p6]: read here as "no clock or data-in edge within 10 ns of
        chip select rising". The data sheet gives the two names and the figure but no drawing of them.
    data-out is good 16 ns after a falling clock edge (tD_CKDO) and 15 ns after chip select falls (tDEN_CSDO)
        [p7]; the link reads it 2 clocks after either, so the wires and the FPGA's pins may add up to
        2 x 27.78 - 16 = 39.6 ns. The script adds delay until readings go wrong and compares with that.
  and then what the frames say: the five set-up writes [p23, p30, p36-38], the order of the inputs (input 0 when
  "sample" arrives, input 1 one frame later [p26, figure 7-15]), the filter bits (bit 5 = current filter, bit 6 =
  phase filter, board/dual/circuit.py), every reading given out against the one the model sent, and "done" and
  "ready".

NOT COVERED:
  * A flip-flop that really stays undecided: a simulator has no such thing. "Badly timed" here means only that
    the edge is taken one clock early or late. How wide the risky window is for this FPGA is not known; 1.5 ns is
    an assumption.
  * The encoder itself is not chosen (questions.md, item 24): its real edge rates, noise and index width.
  * The data-out wires go into the link with no synchroniser; that is right only because the link's own clock
    decides when they change. The real delays of the board and the FPGA pins are not measured here, only how much
    there is room for.
  * What the converter does that the data sheet does not say, and the model therefore ASSUMES: that chip select
    may stay low with the clock stopped for most of a PWM period; that a 24-clock write frame also samples and
    converts; that a frame starting with 0 leaves the selected input alone. The rise and fall times of real
    pins. The 5 ms the converter needs after power-up before the first write [p7, tPU]: the link starts writing
    22 clocks after its reset ends, and whoever holds its reset must wait that long.
  * A reset in the middle of a frame cuts the frame short. The script checks that the link starts again
    cleanly, not what the converter makes of the cut frame.
  * ads7038_link.v's wiring into channel_core.v, and anything downstream of "done".

Run: python3 fpga/dual/tests/test_quad_enc_adc.py     (about a minute; exit 0 pass, 1 fail, 2 not run)
"""
import concurrent.futures
import os
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENC_V = ROOT / "fpga/trial/rtl/quad_enc.v"
ADC_V = ROOT / "fpga/dual/rtl/ads7038_link.v"
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
T = 1000.0 / 36.0                     # one clock, ns
DIV, GAP = 4, 22                      # ads7038_link.v's two constants, used for the hand figures
fails = 0


def line(ok, text):
    global fails
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {text}")


def verilator():
    exe = V / "bin/verilator"
    if exe.exists():
        return str(exe), dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator"))
    exe = shutil.which("verilator")
    return (exe, dict(os.environ)) if exe else (None, None)


CXX = ["g++", "-O1", "-std=gnu++17", "-DVM_COVERAGE=0", "-DVM_SC=0", "-DVM_TIMING=0", "-DVM_TRACE=0", "-DVM_TRACE_FST=0",
       "-DVM_TRACE_VCD=0", "-DVM_TRACE_SAIF=0"]


def build_runtime(job):
    """Verilator's own support code, compiled once and shared by every build below (it is most of the work)."""
    part, d, inc = job
    o = d / f"{part}.o"
    b = subprocess.run(CXX + [f"-I{inc}", f"-I{inc}/vltstd", "-c", f"{inc}/{part}.cpp", "-o", str(o)], capture_output=True, text=True)
    return o if b.returncode == 0 else None


def build(job):
    name, top, src, harness, params, d, exe, env, inc, runtime = job
    obj = d / f"obj_{name}"
    common = [exe, "--cc", "-Wno-fatal", "--x-initial", "unique", "--top-module", top, "-Mdir", str(obj), *params, str(src)]
    b = subprocess.run(common, env=env, capture_output=True, text=True)
    if b.returncode:
        return name, None, b.stdout[-1500:] + b.stderr[-1500:]
    if runtime:
        (obj / "all.cpp").write_text("".join(f'#include "{f}"\n' for f in sorted(obj.glob("V*.cpp")) + [harness]))
        c = subprocess.run(CXX + [f"-I{inc}", f"-I{inc}/vltstd", f"-I{obj}", str(obj / "all.cpp"), *map(str, runtime), "-pthread", "-o", str(obj / "t")],
                           capture_output=True, text=True)
        if c.returncode == 0:
            return name, obj / "t", ""
    # the slow way, by Verilator's own makefile, if the short cut did not work with this version
    b = subprocess.run(common + ["--exe", "--build", "-CFLAGS", "-O1", str(harness), "-o", "t"], env=env, capture_output=True, text=True)
    return name, (obj / "t" if b.returncode == 0 else None), (b.stdout[-1500:] + b.stderr[-1500:])


def mutate(src, edits):
    """A copy of the text with each (old, new) put in once. None if an 'old' is not there exactly once."""
    for old, new in edits:
        if src.count(old) != 1:
            return None
        src = src.replace(old, new)
    return src


# ============================================================ the encoder ============================================
def ab_of(p):
    q = p & 3
    return ((q == 1) | (q == 2)).astype(np.uint8), ((q == 2) | (q == 3)).astype(np.uint8)


def walk(rng, n, lead=12, fast_runs=True, min_gap=1):
    """A position for every clock: steps of -1, 0, +1. The first 'lead' clocks do not move."""
    steps = np.zeros(n, dtype=np.int64)
    i = lead
    if fast_runs:                                           # more than two turns each way at one edge per clock
        for length, sign in ((20000, 1), (41000, -1), (9000, 1)):
            steps[i:i + length] = sign
            i += length + int(rng.integers(0, 5))
    while i < n:
        length = int(rng.integers(50, 4000))
        prob = float(rng.choice([0.01, 0.1, 0.5, 0.9, 1.0]))
        bias = float(rng.choice([0.0, 0.5, 0.9, 1.0]))
        seg = min(length, n - i)
        s = (rng.random(seg) < prob) * np.where(rng.random(seg) < bias, 1, -1)
        if rng.random() < 0.5:
            s = -s
        steps[i:i + seg] = s
        i += seg
    if min_gap > 1:                                         # keep only steps at least min_gap clocks apart
        last = -min_gap
        for k in np.nonzero(steps)[0]:
            if k - last < min_gap:
                steps[k] = 0
            else:
                last = k
    return np.cumsum(steps)


def enc_bytes(a, b, z, rst):
    return (a | (b << 1) | (z << 2) | (rst << 3)).astype(np.uint8).tobytes()


def decode(a, b, z, rst, cpr):
    """What the count should be after each clock, from the sampled wires alone: a second, plain decoder.
    Order 00, 10, 11, 01 is forward. A sample taken at clock n shows in the count after clock n + 2."""
    q = np.array([0, 1, 3, 2])[a + 2 * b]                   # (a, b) -> place in the cycle
    out = np.zeros(len(a), dtype=np.int64)
    pos = 0
    for n in range(len(a)):
        if rst[n]:
            pos = 0
        elif n >= 3:
            if z[n - 2] and not z[n - 3]:
                pos = 0
            else:
                d = (q[n - 2] - q[n - 3]) & 3
                if d == 1:
                    pos = (pos + 1) % cpr
                elif d == 3:
                    pos = (pos - 1) % cpr
        out[n] = pos
    return out


def from_walk(p, cpr, lead_rst):
    """The count from the walked position itself: where the script was two clocks ago."""
    e = np.zeros(len(p), dtype=np.int64)
    e[2:] = (p[:-2] - p[0]) % cpr
    e[:lead_rst] = 0
    return e


def enc_scenarios(cpr):
    """name -> (stimulus bytes, wanted count per clock, extra facts for the report)."""
    sc = {}
    R = 6                                                   # clocks of reset at the start
    zeros = lambda n: np.zeros(n, dtype=np.uint8)
    rst0 = lambda n: np.concatenate([np.ones(R, dtype=np.uint8), zeros(n - R)])

    # 1. legal quadrature, both ways, up to one edge every clock, several turns
    rng = np.random.default_rng(101)
    n = 260000
    p = walk(rng, n)
    a, b = ab_of(p)
    sc["track"] = (enc_bytes(a, b, zeros(n), rst0(n)), from_walk(p, cpr, R),
                   f"{int(np.count_nonzero(np.diff(p)))} edges in {n} clocks, {int(np.count_nonzero(np.diff(np.sign(np.diff(p)[np.diff(p) != 0]))))} reversals, "
                   f"position from {int(p.min() - p[0])} to {int(p.max() - p[0])}")

    # 2. the wrap, seen on its own
    n = 6 * cpr + 400
    steps = np.zeros(n, dtype=np.int64)
    steps[12:12 + 2 * cpr + 37] = 1
    steps[12 + 2 * cpr + 40:12 + 2 * cpr + 40 + 3 * cpr + 91] = -1
    p = np.cumsum(steps)
    a, b = ab_of(p)
    want = from_walk(p, cpr, R)
    ups = int(np.count_nonzero((want[1:] == 0) & (want[:-1] == cpr - 1)))
    downs = int(np.count_nonzero((want[1:] == cpr - 1) & (want[:-1] == 0)))
    sc["wrap"] = (enc_bytes(a, b, zeros(n), rst0(n)), want, f"{ups} times {cpr - 1} -> 0, {downs} times 0 -> {cpr - 1}")

    # 3. edges that do not wait for the clock: random times, a delay on each wire, edges near the clock edge
    #    taken early or late at random
    rng = np.random.default_rng(303)
    n = 150000
    W, JIT = 1.5, 2.0                                       # ns: the risky window each side of the clock edge; jitter
    skew = (0.0, 3.0)                                       # ns: wire A, wire B
    gmin = T + 2 * W + JIT + abs(skew[0] - skew[1]) + 0.1   # closest two edges may be and still be told apart
    t, pos, times, dirs, wires = 20 * T, 0, [], [], []
    direction = 1
    while t < (n - 20) * T:
        mode = rng.random()
        count = int(rng.integers(20, 3000))
        if rng.random() < 0.3:
            direction = -direction
        for _ in range(count):
            gap = gmin * (1 + 0.2 * rng.random()) if mode < 0.5 else gmin * (1 + 30 * rng.random())
            t += gap
            if t >= (n - 20) * T:
                break
            if rng.random() < 0.02:
                direction = -direction
            # which wire moves for this step: forward out of an even place is A, out of an odd place is B
            wire = (pos & 1) if direction == 1 else ((pos - 1) & 1)
            times.append(t + skew[wire] + JIT * rng.random())
            dirs.append(direction)
            wires.append(wire)
            pos += direction
    times = np.array(times)
    dirs = np.array(dirs)
    phase = T * rng.random()
    k = np.ceil((times - phase) / T).astype(np.int64)       # the first clock edge at or after the edge
    before = phase + k * T - times                          # how long before that clock edge the wire moved
    late = (before < W) & (rng.random(len(k)) < 0.5)        # too close before it: may be missed until the next
    early = (before > T - W) & (rng.random(len(k)) < 0.5)   # just after the one before: may be caught by that one
    k = k + late - early
    assert np.all(np.diff(k) > 0), "two edges fell in one clock: the stimulus is not legal"
    st = np.zeros(n, dtype=np.int64)
    st[k] = dirs
    p = np.cumsum(st)
    a, b = ab_of(p)
    sc["async"] = (enc_bytes(a, b, zeros(n), rst0(n)), from_walk(p, cpr, R),
                   f"{len(k)} edges, closest {np.diff(times).min():.1f} ns apart ({1000 / gmin:.1f} million counts a second), "
                   f"{int(np.count_nonzero(late))} taken a clock late and {int(np.count_nonzero(early))} a clock early")

    # 4. glitches shorter than one clock, away from real edges
    rng = np.random.default_rng(404)
    n = 120000
    p = walk(rng, n, fast_runs=False, min_gap=10)
    a, b = ab_of(p)
    moved = np.zeros(n, dtype=bool)
    moved[1:] = np.diff(p) != 0
    near = np.convolve(moved, np.ones(9), mode="same") > 0   # within 4 clocks of a real edge
    clean = from_walk(p, cpr, R)
    seen, unseen, c = [], 0, 30
    while c < n - 30:
        c += int(rng.integers(6, 60))
        if c >= n - 30 or near[c - 1:c + 2].any():
            continue
        start, width = rng.random(), 0.05 + 0.9 * rng.random()   # in clocks, from clock edge c - 1
        if start + width > 1.0:                             # the pulse is still there at clock edge c: it is sampled
            wire = a if rng.random() < 0.5 else b
            wire[c] ^= 1
            seen.append(c)
        else:
            unseen += 1
    want = decode(a, b, zeros(n), rst0(n), cpr)
    seen = np.array(seen)
    diff = (want - clean) % cpr
    lasting = np.ones(n, dtype=bool)
    lasting[seen + 2] = False
    assert np.all(diff[lasting] == 0) and np.all((diff[seen + 2] == 1) | (diff[seen + 2] == cpr - 1)), "the script's own two answers disagree"
    sc["glitch"] = (enc_bytes(a, b, zeros(n), rst0(n)), want,
                    f"{len(seen) + unseen} pulses of 0.05 to 0.95 of a clock: {unseen} never sampled, {len(seen)} sampled once, "
                    "each of those moving the count by one for one clock")

    # 5. both wires in the same clock
    rng = np.random.default_rng(505)
    n = 120000
    p = walk(rng, n, fast_runs=False, min_gap=3)
    hits = np.sort(rng.choice(np.arange(40, n - 40), 1500, replace=False))
    jump = np.zeros(n, dtype=np.int64)
    jump[hits] = 2                                          # two quarter steps at once: the opposite corner
    p2 = p + np.cumsum(jump)
    a, b = ab_of(p2)
    q = a + 2 * b
    both = int(np.count_nonzero((q[1:] ^ q[:-1]) == 3))
    want = decode(a, b, zeros(n), rst0(n), cpr)
    sc["double"] = (enc_bytes(a, b, zeros(n), rst0(n)), want, f"{both} clocks with both wires changing, among {int(np.count_nonzero(np.diff(p)))} legal edges")

    # 6. the index
    rng = np.random.default_rng(606)
    n = 150000
    p = walk(rng, n, fast_runs=False)
    a, b = ab_of(p)
    z = zeros(n)
    c, rises, long_moving = 30, 0, 0
    while c < n - 400:
        c += int(rng.integers(3, 500))
        width = int(rng.choice([1, 1, 2, 3, 10, 50, 300]))
        if c + width >= n - 10:
            break
        z[c:c + width] = 1
        rises += 1
        long_moving += int(width >= 10 and p[c + width - 1] != p[c + 1])
        c += width + 1
    want = decode(a, b, z, rst0(n), cpr)
    sc["index"] = (enc_bytes(a, b, z, rst0(n)), want, f"{rises} index pulses of 1 to 300 clocks, {long_moving} of them long with the shaft moving meanwhile")
    return sc


def enc_reset_stim(seed, rst_len):
    rng = np.random.default_rng(7000 + seed)
    n = 600
    p = walk(rng, n, lead=rst_len + 25, fast_runs=False) + int(rng.integers(0, 4))
    a, b = ab_of(p)
    z = np.full(n, int(rng.integers(0, 2)), dtype=np.uint8)
    rst = np.zeros(n, dtype=np.uint8)
    rst[:rst_len] = 1
    want = np.zeros(n, dtype=np.int64)
    want[2:] = (p[:-2] - p[0]) % 8192
    return enc_bytes(a, b, z, rst), want


def run_enc(exe, d, tag, stim, seed=1):
    (d / f"{tag}.in").write_bytes(stim)
    subprocess.run([str(exe), str(d / f"{tag}.in"), str(d / f"{tag}.out"), str(seed)], check=True)
    raw = np.frombuffer((d / f"{tag}.out").read_bytes(), dtype=np.uint8).astype(np.int64)
    return raw[0::2] + 256 * raw[1::2]


def first_bad(got, want, stim):
    bad = np.nonzero(got != want)[0]
    if len(bad) == 0:
        return ""
    n = int(bad[0])
    s = np.frombuffer(stim, dtype=np.uint8)
    wires = " ".join(f"{(int(x) & 1)}{(int(x) >> 1) & 1}{(int(x) >> 2) & 1}" for x in s[max(0, n - 4):n + 1])
    return f"{len(bad)} clocks wrong; first at clock {n}: count {int(got[n])}, should be {int(want[n])}; a b z at clocks {max(0, n - 4)}..{n}: {wires}"


def enc_results(exe, exe1000, d, tag, sc, sc1000):
    """property -> (ok, text)"""
    res = {}
    for name in ("track", "async", "glitch", "double", "index"):
        stim, want, facts = sc[name]
        got = run_enc(exe, d, f"{tag}_{name}", stim)
        bad = first_bad(got, want, stim)
        res[name] = (bad == "", bad or facts)
    bad, facts = "", []
    for e, s in ((exe, sc), (exe1000, sc1000)):
        stim, want, f = s["wrap"]
        got = run_enc(e, d, f"{tag}_wrap", stim)
        bad = bad or first_bad(got, want, stim)
        facts.append(f)
    res["wrap"] = (bad == "", bad or "; with 1000 counts a turn: ".join(facts))
    bad = ""
    for seed in range(16):
        stim, want = enc_reset_stim(seed, 3)
        got = run_enc(exe, d, f"{tag}_rst", stim, seed)
        b = first_bad(got, want, stim)
        if b and not bad:
            bad = f"seed {seed}: {b}"
    res["reset"] = (bad == "", bad or "16 starts with random flip-flop contents and random wire levels, reset held 3 clocks")
    return res


ENC_PROPS = [
    ("track", "legal quadrature, both ways, up to one edge every clock (36 million counts a second), answer 2 clocks late"),
    ("wrap", "the count wraps at the end of a turn, both ways"),
    ("async", "edges at any time, a delay on each wire, edges near the clock edge taken early or late"),
    ("glitch", "a pulse shorter than a clock leaves no lasting error"),
    ("double", "both wires changing in one clock: the count stays, and counting carries on"),
    ("index", "the rising edge of Z sets the count to 0, once"),
    ("reset", "after a reset of 3 clocks the count is 0 and stays 0 until the wires move"),
]
ENC_MUTANTS = [      # name, what is planted, the property that must catch it, edits
    ("dir", "direction taken from the wrong pair of flip-flops (counts backwards)", "track",
     [("wire fwd  = sa[1] ^ sb[2];", "wire fwd  = sa[2] ^ sb[1];")]),
    ("lock", "a step in the clock after a step is ignored", "track",
     [("reg [2:0] sa, sb, sz;", "reg [2:0] sa, sb, sz; reg stepped; always @(posedge clk) stepped <= step_raw & ~stepped;"),
      ("wire step = sa[2] ^ sa[1] ^ sb[2] ^ sb[1];", "wire step_raw = sa[2] ^ sa[1] ^ sb[2] ^ sb[1]; wire step = step_raw & ~stepped;")]),
    ("lock2", "the same fault: a glitch's step back is the step that gets ignored", "glitch",
     [("reg [2:0] sa, sb, sz;", "reg [2:0] sa, sb, sz; reg stepped; always @(posedge clk) stepped <= step_raw & ~stepped;"),
      ("wire step = sa[2] ^ sa[1] ^ sb[2] ^ sb[1];", "wire step_raw = sa[2] ^ sa[1] ^ sb[2] ^ sb[1]; wire step = step_raw & ~stepped;")]),
    ("wrapup", "no wrap going up (cannot be seen at 8192 counts a turn, only at 1000)", "wrap",
     [("count <= (count == CPR - 1) ? 0 : count + 1'b1;", "count <= count + 1'b1;")]),
    ("wrapdn", "going down, 0 is followed by 8190", "wrap",
     [("(count == 0) ? CPR - 1 :", "(count == 0) ? CPR - 2 :")]),
    ("sync", "one synchroniser flip-flop taken out (the answer comes a clock early)", "async",
     [("wire step = sa[2] ^ sa[1] ^ sb[2] ^ sb[1];", "wire step = sa[1] ^ sa[0] ^ sb[1] ^ sb[0];"),
      ("wire fwd  = sa[1] ^ sb[2];", "wire fwd  = sa[0] ^ sb[1];")]),
    ("both", "a step is counted when both wires change", "double",
     [("wire step = sa[2] ^ sa[1] ^ sb[2] ^ sb[1];", "wire step = (sa[2] ^ sa[1]) | (sb[2] ^ sb[1]);")]),
    ("zlevel", "Z holds the count at 0 for as long as it is high", "index",
     [("else if (sz[1] && !sz[2]) count <= 0;", "else if (sz[1]) count <= 0;")]),
    ("znone", "Z is ignored", "index",
     [("else if (sz[1] && !sz[2]) count <= 0;", "else if (1'b0) count <= 0;")]),
    ("norst", "reset does not clear the count", "reset",
     [("if (rst) count <= 0;", "if (1'b0) count <= 0;")]),
]


# ============================================================ the converter link =====================================
def adc_stim(seed, n, resets=0):
    rnd = random.Random(seed * 7919 + 5)
    sample = bytearray(n)
    filt = bytearray(n)
    rst = bytearray(n)
    for i in range(4):
        rst[i] = 1
    busy = 2 * (GAP + 12 * DIV + 1) + 1                     # 143 clocks: the shortest period the link can keep up with
    t, f = 4, rnd.randrange(4)
    marks = [0]
    while t < n:
        r = rnd.random()
        if r < 0.55:
            period = rnd.randrange(150, 400)
        elif r < 0.70:
            period = rnd.randrange(3, 142)                  # too soon: the link is still busy and must ignore it
        elif r < 0.85:
            period = rnd.choice([busy - 1, busy, busy + 1])
        elif r < 0.95:
            period = 1800                                   # the board's PWM period
        else:
            period = 1                                      # two "sample" pulses in a row
        t += period
        if t >= n:
            break
        sample[t] = 1
        r = rnd.random()
        if r < 0.15:
            marks.append(rnd.randrange(max(t - period, 4), t + 1))
        elif r < 0.20:                                      # changed and changed back before the next sample
            m = rnd.randrange(max(t - period, 4), t + 1)
            marks.extend([m, min(m + rnd.randrange(1, 30), t)])
    marks = sorted(set(marks))
    values, back = {}, None
    for m in marks:
        f = rnd.choice([x for x in range(4) if x != f])
        values[m] = f
    cur = rnd.randrange(4)
    for i in range(n):
        cur = values.get(i, cur)
        filt[i] = cur
    for _ in range(resets):
        at = rnd.randrange(2000, n - 3000)
        for i in range(at, at + rnd.randrange(1, 6)):
            rst[i] = 1
    stim = bytes(sample[i] | (filt[i] << 1) | (rst[i] << 3) for i in range(n))
    return stim, sample, filt, rst


def run_adc(exe, d, tag, stim, seed, delay_ps=0):
    (d / f"{tag}.in").write_bytes(stim)
    subprocess.run([str(exe), str(d / f"{tag}.in"), str(d / f"{tag}.log"), str(seed), str(delay_ps)], check=True)
    return (d / f"{tag}.log").read_text().splitlines()


def adc_check(log, sample, filt, rst, label):
    """property -> list of things wrong (empty = holds); and a dictionary of measured figures."""
    n_clk = len(sample)
    bad = {k: [] for k, _ in ADC_PROPS if k != "margin"}
    meas = {}

    def note(key, text):
        if len(bad[key]) < 3:
            bad[key].append(f"{label}: {text}")
        elif len(bad[key]) == 3:
            bad[key].append("...")

    E, F, D, X, Rl, Vl = [], {}, {}, [], [], []
    for ln in log:
        w = ln.split()
        k, n = w[0], int(w[1])
        if k == "E":
            E.append((n, int(w[2]), int(w[3]), int(w[4])))
        elif k == "F":
            F[n] = dict(nclk=int(w[2]), sdi=int(w[3], 16), ch=int(w[4]), a=int(w[5]), b=int(w[6]))
        elif k == "D":
            D[n] = tuple(int(x) for x in w[2:6])
        elif k == "X":
            X.append(n)
        elif k == "R":
            Rl.append((n, int(w[2])))
        elif k == "V":
            Vl.append((n, " ".join(w[2:])))

    # ---- frames (the time chip select is low) from the pin changes alone
    frames, cur = [], None
    cs, sclk, mosi = E[0][1], E[0][2], E[0][3]
    last_rise = None
    highs, lows, cycles, periods, duty, su_cs, ckcs, su_di, ht_di = [], [], [], [], [], [], [], [], []
    for n, c, s, m in E[1:]:
        cut = bool(rst[n])                                  # a change forced by reset
        if cs and not c:
            if last_rise is not None:
                highs.append((n - last_rise[0], n))
            cur = dict(fall=n, rise=None, up=[], down=[], mosi=[n], cut=False)
            if s or sclk:
                note("cs_setup", f"clock high when chip select fell, clock {n}")
        if cur is not None and not cs and s != sclk:
            (cur["up"] if s else cur["down"]).append(n)
        if cs and c and s != sclk and not cut:
            note("cs_setup", f"clock moved with chip select high, clock {n}")
        if cur is not None and m != mosi:
            cur["mosi"].append(n)
        if not cs and c:
            cur["rise"], cur["cut"] = n, cut
            frames.append(cur)
            if not cut:
                lows.append((n - cur["fall"], n))
                if last_rise is not None and not last_rise[1]:
                    cycles.append((n - last_rise[0], n))
                if s != sclk or m != mosi:
                    note("quiet", f"clock or data-in changed in the same clock as chip select rose, clock {n}: 0 ns, 10 ns needed")
                if cur["down"]:
                    ckcs.append((n - cur["down"][-1], n))
                if cur["down"] and cur["down"][-1] == n:
                    pass
            last_rise = (n, cut)
            cur = None
        cs, sclk, mosi = c, s, m
    if cur is not None:
        frames.append(cur)
    for fr in frames:
        if fr["cut"]:
            continue
        up, down = fr["up"], fr["down"]
        if up:
            su_cs.append((up[0] - fr["fall"], fr["fall"]))
        for i in range(len(up) - 1):
            periods.append((up[i + 1] - up[i], up[i]))
            if i < len(down):
                duty.append(((down[i] - up[i]) / (up[i + 1] - up[i]), up[i]))
        ms = fr["mosi"]
        for u in up:
            su_di.append((u - max(x for x in ms if x <= u), u))
            later = [x for x in ms if x >= u and x != fr["fall"]]
            if later:
                ht_di.append((min(later) - u, u))

    def least(items, key, name, limit_ns, hand_clocks):
        if not items:
            note(key, f"{name}: nothing to measure")
            return
        v, at = min(items)
        meas[name] = v * T
        if v * T < limit_ns:
            note(key, f"{name} {v * T:.1f} ns at clock {at}, the data sheet needs {limit_ns} ns")
        if hand_clocks is not None and v != hand_clocks:
            note(key, f"{name} {v * T:.1f} ns at clock {at}, by hand {hand_clocks * T:.1f} ns")

    least(highs, "tconv", "chip select high", 600, GAP)
    least(lows, "cycle", "chip select low", 200, 12 * DIV + 1)
    least(cycles, "cycle", "cycle", 1000, GAP + 12 * DIV + 1)
    least(periods, "sclk", "clock period", 16.67, DIV)
    if periods and max(periods)[0] != DIV:
        note("sclk", f"longest clock period {max(periods)[0] * T:.1f} ns, by hand {DIV * T:.1f} ns")
    if duty:
        lo, hi = min(duty), max(duty)
        meas["duty"] = (lo[0], hi[0])
        if lo[0] < 0.45 or hi[0] > 0.55:
            note("sclk", f"clock high for {lo[0]:.2f} to {hi[0]:.2f} of its period (clock {lo[1]}), the data sheet allows 0.45 to 0.55")
    else:
        note("sclk", "no clock seen")
    least(su_cs, "cs_setup", "tSU_CSCK", 3.5, DIV // 2)
    least(ckcs, "ckcs", "tD_CKCS", 6, 1)
    least(su_di, "sdi", "tSU_CKDI", 1.5, DIV // 2)
    least(ht_di, "sdi", "tHT_CKDI", 2, DIV // 2)
    for n, text in Vl:
        if not rst[n]:
            note("model", f"clock {n}: {text}")

    # ---- what the frames say, one stretch between resets at a time
    edges = [i for i in range(1, n_clk) if rst[i] and not rst[i - 1]] + [n_clk]
    starts = [i + 1 for i in range(n_clk - 1) if rst[i] and not rst[i + 1]]
    allowed_x = {E[0][0]} | {i for i in range(n_clk) if rst[i]}
    want_d = {}
    rewrite_spans = []
    counts = dict(periods=0, rewrites=0, ignored=0, setups=0)
    samples_at = [i for i in range(n_clk) if sample[i]]
    ready_want = []
    import bisect
    for start in starts:
        end = min(e for e in edges if e >= start)
        fs = [fr for fr in frames if fr["fall"] >= start and (fr["rise"] is None or fr["rise"] <= end) and not fr["cut"]]
        fs = [fr for fr in fs if fr["fall"] < end]
        i = 0

        def get(i):
            fr = fs[i] if i < len(fs) else None
            if fr is None or fr["rise"] is None or fr["rise"] not in F:
                return fr, None
            return fr, F[fr["rise"]]

        ok = True
        written = None
        for k, word in enumerate((0x080560, 0x080760, 0x080960, None, 0x081002)):
            fr, f = get(i)
            if f is None:
                ok = False
                break
            if word is None:
                written = filt[fr["fall"]]
                word = 0x080B00 | (written << 5)
            if f["nclk"] != 24 or f["sdi"] != word:
                note("setup", f"set-up write {k + 1} at clock {fr['rise']}: {f['nclk']} clocks carrying {f['sdi']:06x}, should be 24 carrying {word:06x}")
                if k == 3:
                    note("filter", f"the filter setting at set-up, clock {fr['rise']}: {f['sdi']:06x} written, should be {word:06x}")
                ok = False
                break
            if k == 0 and fr["fall"] - (start - 1) != GAP:
                note("setup", f"first write starts {fr['fall'] - start + 1} clocks after reset, by hand {GAP}")
            i += 1
        if not ok:
            continue
        counts["setups"] += 1
        first_hold = True
        while True:
            fr, f = get(i)                                  # the frame that asks for input 0 and then waits
            if fr is None:
                break
            if len(fr["down"]) < 12:
                break                                       # cut off by the end of the stretch
            hold_from = fr["down"][11] + 2
            if first_hold:
                ready_want.append((start, fr["down"][11] + 1, end))
                first_hold = False
            j = bisect.bisect_left(samples_at, hold_from)
            nxt = samples_at[j] if j < len(samples_at) else None
            if nxt is None or nxt >= end:
                if fr["rise"] is not None and fr["rise"] < end:
                    note("instant", f"chip select rose at clock {fr['rise']} with no \"sample\"")
                break
            if fr["rise"] != nxt:
                note("instant", f"\"sample\" at clock {nxt} (link waiting since clock {hold_from}): chip select rose at clock {fr['rise']}, should be {nxt}")
                break
            if f is None:
                break
            n0 = nxt
            if f["nclk"] != 12 or f["sdi"] != 0x800 or f["ch"] != 0:
                note("sequence", f"frame before the sample at clock {n0}: {f['nclk']} clocks carrying {f['sdi']:03x}, input {f['ch']} sampled; should be 12, 800, input 0")
                break
            j2 = bisect.bisect_left(samples_at, n0 + 1)
            i += 1
            if filt[n0] != written:                         # this period is a write of the filter setting
                fr2, f2 = get(i)
                if fr2 is None or f2 is None:
                    break
                written = filt[fr2["fall"]]
                word = 0x080B00 | (written << 5)
                if f2["nclk"] != 24 or f2["sdi"] != word:
                    note("filter", f"filter changed, sample at clock {n0}: frame of {f2['nclk']} clocks carrying {f2['sdi']:06x}, should be 24 carrying {word:06x}")
                    break
                counts["rewrites"] += 1
                i += 1
                fr3, _ = get(i)
                span_end = fr3["rise"] if fr3 is not None and fr3["rise"] is not None else end
                rewrite_spans.append((n0, min(span_end, end)))
                continue
            fr1, f1 = get(i)                                # frame 1
            if fr1 is None or f1 is None:
                break
            if f1["nclk"] == 24:
                note("filter", f"sample at clock {n0}: the filter setting was written again though it had not changed")
                break
            if f1["nclk"] != 12 or f1["sdi"] != 0x880 or f1["ch"] != 1:
                note("sequence", f"frame 1 after the sample at clock {n0}: {f1['nclk']} clocks carrying {f1['sdi']:03x}, input {f1['ch']} sampled; should be 12, 880, input 1")
                break
            i += 1
            t_done = n0 + 2 * (GAP + 12 * DIV + 1)
            allowed_x.add(fr1["rise"])                      # A and B are given out here, C and the bus at "done"
            if t_done < end:
                want_d[t_done] = (f["a"], f["b"], f1["a"], f1["b"])
                allowed_x.add(t_done)
                counts["periods"] += 1
        # samples the link was too busy for are simply the ones not used above
    counts["ignored"] = len(samples_at) - counts["periods"] - counts["rewrites"]

    in_rewrite = lambda n: any(a < n <= b for a, b in rewrite_spans)
    for n in sorted(want_d):
        if n not in D:
            near = [m for m in D if abs(m - n) <= 4]
            if near:
                note("done", f"\"done\" at clock {near[0]}, by hand {n} ({2 * (GAP + 12 * DIV + 1)} clocks after \"sample\")")
            else:
                note("done", f"no \"done\" at clock {n} for the sample at clock {n - 2 * (GAP + 12 * DIV + 1)}")
        elif D[n] != want_d[n]:
            note("data", f"\"done\" at clock {n}: A B C bus = {D[n]}, the converters sent {want_d[n]}")
    for n in sorted(D):
        if n in want_d:
            continue
        if n - 1 in D or n + 1 in D and n + 1 not in want_d:
            note("done", f"\"done\" high for more than one clock at clock {n}")
        elif in_rewrite(n):
            note("rewrite", f"\"done\" at clock {n} in a period spent writing the filter setting; A B C bus = {D[n]}")
        elif any(abs(m - n) <= 4 for m in want_d):
            pass                                            # already reported as a late or early "done"
        else:
            note("done", f"\"done\" at clock {n} with no readings behind it")
    for n in X:
        if n not in allowed_x:
            if in_rewrite(n):
                note("rewrite", f"a reading changed at clock {n} in a period spent writing the filter setting")
            else:
                note("data", f"a reading changed at clock {n}, not at the end of a frame of results")
    # ready: low from reset, high one clock after the last clock of the first frame after set-up, and stays
    level = {}
    for n, v in Rl:
        level[n] = v
    changes = sorted(level)
    want_changes = []
    for start, up, end in ready_want:
        want_changes.append((up, 1))
    got_ups = [n for n in changes[1:] if level[n] == 1]
    got_downs = [n for n in changes[1:] if level[n] == 0]
    if level[changes[0]] != 0 and not rst[changes[0]]:
        pass
    if sorted(u for u, _ in want_changes) != got_ups:
        note("ready", f"\"ready\" rose at clocks {got_ups[:4]}, should be {[u for u, _ in want_changes][:4]}")
    for n in got_downs:
        if not rst[n]:
            note("ready", f"\"ready\" fell at clock {n} with no reset")
    meas["counts"] = counts
    return bad, meas


ADC_PROPS = [
    ("tconv", "chip select stays high for the conversion: at least 600 ns [p7]"),
    ("cycle", "chip select low at least 200 ns, one cycle at least 1000 ns [p6]"),
    ("sclk", "clock no faster than 60 MHz, high for 0.45 to 0.55 of its period [p6]"),
    ("cs_setup", "clock low when chip select falls, still while it is high, first rising edge at least 3.5 ns after [p6]"),
    ("ckcs", "last falling clock edge at least 6 ns before chip select rises [p6]"),
    ("quiet", "no clock or data-in edge within 10 ns of chip select rising [p6]"),
    ("sdi", "data-in steady 1.5 ns before and 2 ns after each rising clock edge [p6]"),
    ("margin", "data-out read correctly with up to 39 ns of extra delay, and not with 40"),
    ("setup", "the five set-up writes, in order, starting 22 clocks after reset [p23, p30, p36-38]"),
    ("instant", "chip select rises in the very clock \"sample\" is seen, and only then"),
    ("sequence", "input 0 is sampled at \"sample\", input 1 one frame later, input 0 asked for again [p26]"),
    ("filter", "a changed filter setting is written at the next sample: bit 5 current filter, bit 6 phase filter"),
    ("rewrite", "a period spent writing the filter setting gives no \"done\" and changes no reading"),
    ("data", "every reading given out is the one the converter sent, and readings change at no other time"),
    ("done", "\"done\" is one clock, 142 clocks (3.94 us) after \"sample\", once for each period of readings"),
    ("ready", "\"ready\" rises after set-up and the first frame, and falls only on reset"),
    ("model", "the converter model saw nothing it does not allow"),
]
SHIFT_UP = "if (div == DIV / 2 - 1) begin sclk <= 1'b1; sha <= {sha[10:0], miso_a}; shb <= {shb[10:0], miso_b}; end"
ADC_MUTANTS = [
    ("gap", "chip select high for 21 clocks (583 ns) instead of 22", "tconv", [("parameter GAP = 22", "parameter GAP = 21")]),
    ("gap7", "chip select high for 7 clocks and frame 1 cut to 6 bits: a cycle of 32 clocks, 889 ns", "cycle",
     [("parameter GAP = 22", "parameter GAP = 7"), ("bits <= 6'd12; out <= {5'b10001, 19'b0}", "bits <= 6'd6; out <= {5'b10001, 19'b0}")]),
    ("duty", "clock high for 3 clocks of 4", "sclk", [("if (div == DIV / 2 - 1) begin sclk <= 1'b1;", "if (div == 0) begin sclk <= 1'b1;")]),
    ("cssetup", "chip select falls in the same clock as the first rising clock edge", "cs_setup",
     [("div <= 0; cs_n <= 1'b0; state <= S_SHIFT;", "div <= 0; state <= S_SHIFT;"),
      (SHIFT_UP, SHIFT_UP[:-4] + " cs_n <= 1'b0; end")]),
    ("ckcs", "the last falling clock edge comes in the same clock as chip select rising", "ckcs",
     [("sclk <= 1'b0; div <= 0; bits <= bits - 1'b1;", "sclk <= (bits == 6'd1); div <= 0; bits <= bits - 1'b1;"),
      ("S_LATCH: begin\n                mosi <= 1'b0;", "S_LATCH: begin\n                mosi <= 1'b0; sclk <= 1'b0;")]),
    ("quiet", "data-in moves in the same clock as chip select rising", "quiet",
     [("S_LATCH: begin\n                mosi <= 1'b0;", "S_LATCH: begin\n                mosi <= 1'b1;")]),
    ("sdi", "data-in changes on the rising clock edge", "sdi", [(SHIFT_UP, SHIFT_UP[:-4] + " mosi <= out[22]; end")]),
    ("div2", "a bit of 2 clocks (18 MHz): data-out is read 1 clock after the falling edge", "margin", [("parameter DIV = 4", "parameter DIV = 2")]),
    ("setup", "the last set-up write asks for auto-sequence mode (01) instead of on-the-fly (10)", "setup",
     [("default: setup = 24'h08_10_02;", "default: setup = 24'h08_10_01;")]),
    ("late", "chip select rises one clock after \"sample\"", "instant",
     [("S_HOLD: if (sample) begin", "S_HOLD: if (sample) state <= 3'd4;\n            3'd4: begin")]),
    ("swap", "the two frames ask for the inputs the wrong way round", "sequence",
     [("bits <= 6'd12; out <= {5'b10001, 19'b0}", "bits <= 6'd12; out <= {5'b10000, 19'b0}"),
      ("bits <= 6'd12; out <= {5'b10000, 19'b0}; mosi <= 1'b1;\n                    end\n                end", "bits <= 6'd12; out <= {5'b10001, 19'b0}; mosi <= 1'b1;\n                    end\n                end")]),
    ("bits", "the filter setting written to bits 4 and 5 instead of 5 and 6", "filter",
     [("{16'h08_0B, 1'b0, f, 5'b0}", "{16'h08_0B, 2'b0, f, 4'b0}")]),
    ("nowrite", "a changed filter setting is never written", "filter", [("if (filt != filt_set) begin", "if (1'b0) begin")]),
    ("ab", "the readings of converters 1 and 2 swapped for A and B", "data", [("da <= sha; db <= shb;", "da <= shb; db <= sha;")]),
    ("order", "readings shifted in least significant bit first", "data",
     [("sha <= {sha[10:0], miso_a};", "sha <= {miso_a, sha[11:1]};")]),
    ("sticky", "\"done\" is never taken down again", "done", [("        done <= 1'b0;\n        if (rst) begin", "        if (rst) begin done <= 1'b0;")]),
    ("early", "\"done\" given for the first frame after set-up, which carries no readings", "done",
     [("if (ready) begin dc <= sha;", "if (1'b1) begin dc <= sha;")]),
    ("ready", "\"ready\" is high from reset", "ready", [("vbus <= 0; ready <= 1'b0;", "vbus <= 0; ready <= 1'b1;")]),
]
# The change proposed for the fault this test finds (see "rewrite"): the frame after any write is marked as carrying
# no result, with the spare value of "phase", so no new flip-flop is needed.
ADC_FIX = [
    ("if (init == 3'd4) phase <= 2'd1;", "if (init == 3'd4) phase <= 2'd3;"),
    ("end else begin rewrite <= 1'b0; phase <= 2'd1; end", "end else begin rewrite <= 1'b0; phase <= 2'd3; end"),
    ("if (ready) begin dc <= sha; vbus <= shb; done <= 1'b1; end", "if (phase == 2'd1) begin dc <= sha; vbus <= shb; done <= 1'b1; end"),
]


ADC_UNFIX = [(new, old) for old, new in ADC_FIX[2:]]


def adc_results(exe, d, tag, stims, margin_stim, delays=(0, 20, 39, 40, 45)):
    """property -> (ok, text); and the measured figures of the first run."""
    allbad = {k: [] for k, _ in ADC_PROPS}
    first = None
    totals = dict(periods=0, rewrites=0, ignored=0, setups=0)
    for seed, (stim, sample, filt, rst) in stims:
        log = run_adc(exe, d, f"{tag}_{seed}", stim, seed)
        bad, meas = adc_check(log, sample, filt, rst, f"seed {seed}")
        for k in bad:
            allbad[k] += bad[k]
        for k in totals:
            totals[k] += meas["counts"][k]
        first = first or meas
    # the delay the data-out wires can stand
    stim, sample, filt, rst = margin_stim
    worst_pass, least_fail = None, None
    for delay in delays:
        log = run_adc(exe, d, f"{tag}_m{delay}", stim, 77, delay * 1000)
        bad, _ = adc_check(log, sample, filt, rst, f"{delay} ns")
        good = not bad["data"]
        if good and least_fail is None:
            worst_pass = delay
        if not good and least_fail is None:
            least_fail = delay
    hand = (DIV // 2) * T - 16
    if worst_pass != 39 or least_fail != 40:
        allbad["margin"].append(f"readings right up to {worst_pass} ns of extra delay and first wrong at {least_fail} ns; by hand the limit is "
                                f"2 x {T:.2f} - 16 = {2 * T - 16:.1f} ns, so right at 39 and wrong at 40")
    first["margin"] = (worst_pass, least_fail, hand)
    first["totals"] = totals
    short = lambda v: "; ".join([x for x in v if x != "..."][:3]) + (" (and more)" if len(v) > 3 else "")
    return {k: (not v, short(v)) for k, v in allbad.items()}, first


def main():
    exe, env = verilator()
    if exe is None:
        print("not run: Verilator is not installed")
        return 2
    enc_src, adc_src = ENC_V.read_text(), ADC_V.read_text()
    with tempfile.TemporaryDirectory(prefix="quad_enc_adc_") as d:
        d = pathlib.Path(d)
        inc = pathlib.Path(env.get("VERILATOR_ROOT") or subprocess.run([exe, "--getenv", "VERILATOR_ROOT"], env=env, capture_output=True,
                                                                         text=True).stdout.strip()) / "include"
        workers = min(8, os.cpu_count() or 2)
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            runtime = list(pool.map(build_runtime, [("verilated", d, inc), ("verilated_threads", d, inc)]))
        runtime = None if None in runtime else runtime
        tail = (d, exe, env, inc, runtime)
        jobs = [("enc", "quad_enc", ENC_V, HERE / "quad_enc_adc_enc.cpp", [], *tail),
                ("enc1000", "quad_enc", ENC_V, HERE / "quad_enc_adc_enc.cpp", ["-GCPR=1000"], *tail),
                ("adc", "ads7038_link", ADC_V, HERE / "quad_enc_adc_adc.cpp", [], *tail)]
        unmade = []
        for name, what, prop, edits in ENC_MUTANTS:
            text = mutate(enc_src, edits)
            if text is None:
                unmade.append(f"encoder '{what}'")
                continue
            (d / f"me_{name}").mkdir()
            (d / f"me_{name}/quad_enc.v").write_text(text)
            jobs.append((f"me_{name}", "quad_enc", d / f"me_{name}/quad_enc.v", HERE / "quad_enc_adc_enc.cpp", [], *tail))
            if prop == "wrap":
                jobs.append((f"me_{name}_1000", "quad_enc", d / f"me_{name}/quad_enc.v", HERE / "quad_enc_adc_enc.cpp", ["-GCPR=1000"], *tail))
        fixed_already = mutate(adc_src, ADC_FIX) is None and mutate(adc_src, ADC_UNFIX) is not None
        for name, what, prop, edits in ADC_MUTANTS + [("FIX", "", "", ADC_UNFIX if fixed_already else ADC_FIX)]:
            text = mutate(adc_src, edits)
            if text is None:
                unmade.append(f"converter link '{what or 'the proposed fix'}'")
                continue
            (d / f"ma_{name}").mkdir()
            (d / f"ma_{name}/ads7038_link.v").write_text(text)
            jobs.append((f"ma_{name}", "ads7038_link", d / f"ma_{name}/ads7038_link.v", HERE / "quad_enc_adc_adc.cpp", [], *tail))
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            built = {name: (path, msg) for name, path, msg in pool.map(build, jobs)}
        for name in ("enc", "enc1000", "adc"):
            if built[name][0] is None:
                print(f"FAIL  {name} did not build\n{built[name][1]}")
                return 1

        # ------------------------------------------------------------------ the encoder
        print("quad_enc.v: the count against the position the script walked, every clock, no tolerance")
        sc, sc1000 = enc_scenarios(8192), {"wrap": enc_scenarios_wrap_only(1000)}
        res = enc_results(built["enc"][0], built["enc1000"][0], d, "enc", sc, sc1000)
        for key, text in ENC_PROPS:
            ok, detail = res[key]
            line(ok, f"{text}: {detail}")
        # two things measured and reported, not judged: the module makes no promise about them
        loss = enc_coincident(built["enc"][0], d)
        print(f"  NOTE  a one-clock pulse on one wire in the same clock as a real edge on the other: {loss[0]} of {loss[1]} such pulses left the count "
              f"wrong by 2 until the next index pulse (the module has no glitch filter)")
        short = 0
        for seed in range(16):
            stim, want = enc_reset_stim(seed, 2)
            short += bool(np.any(run_enc(built["enc"][0], d, "enc_rst2", stim, seed) != want))
        print(f"  NOTE  a reset of only 2 clocks: {short} of 16 random starts left the count wrong (the three flip-flops per wire are not reset)")
        print("quad_enc.v, planted faults: each must be caught by the property named")
        for name, what, prop, edits in ENC_MUTANTS:
            if f"me_{name}" not in built or built[f"me_{name}"][0] is None:
                line(False, f"planted fault could not be built: {what}")
                continue
            e1000 = built.get(f"me_{name}_1000", built["enc1000"])[0]
            if name == "wrapdn":
                e1000 = built["enc1000"][0]                 # judged at 8192 counts a turn alone
            r = enc_results(built[f"me_{name}"][0], e1000, d, f"me_{name}", sc, sc1000)
            caught = [k for k, _ in ENC_PROPS if not r[k][0]]
            line(prop in caught, f"{what}: must fail '{prop}'; failed {', '.join(caught) or 'nothing'}")

        # ------------------------------------------------------------------ the converter link
        print("ads7038_link.v against a model of two ADS7038 (SBAS979C), 36 MHz: measured, the data sheet's limit, and by hand")
        stims = [(s, adc_stim(s, 150000, resets=(6 if s == 4 else 0))) for s in (1, 2, 3, 4)]
        margin_stim = adc_stim(77, 40000)
        res, m = adc_results(built["adc"][0], d, "adc", stims, margin_stim)
        g = lambda k: m.get(k, float("nan"))
        figures = {
            "tconv": f"shortest {g('chip select high'):.1f} ns; by hand {GAP} x {T:.2f} = {GAP * T:.1f} ns",
            "cycle": f"low {g('chip select low'):.1f} ns, by hand {(12 * DIV + 1) * T:.1f}; cycle {g('cycle'):.1f} ns, by hand {(GAP + 12 * DIV + 1) * T:.1f}",
            "sclk": f"period {g('clock period'):.1f} ns ({1000 / g('clock period'):.1f} MHz), by hand {DIV} x {T:.2f} = {DIV * T:.1f}; high for "
                    f"{m.get('duty', (0, 0))[0]:.2f} to {m.get('duty', (0, 0))[1]:.2f}",
            "cs_setup": f"{g('tSU_CSCK'):.1f} ns, by hand {DIV // 2} x {T:.2f} = {DIV // 2 * T:.1f}",
            "ckcs": f"{g('tD_CKCS'):.1f} ns, by hand one clock, {T:.1f}",
            "quiet": "the nearest edge is the last falling clock edge, one clock (27.8 ns) before",
            "sdi": f"before {g('tSU_CKDI'):.1f} ns, after {g('tHT_CKDI'):.1f} ns; by hand {DIV // 2 * T:.1f} both",
            "margin": f"right at {m['margin'][0]} ns, wrong at {m['margin'][1]} ns; by hand 2 x {T:.2f} - 16 = {2 * T - 16:.1f} ns",
            "setup": f"{m['totals']['setups']} set-ups (seed 4 has 6 resets in mid-run)",
            "instant": f"{m['totals']['periods'] + m['totals']['rewrites']} samples taken; {m['totals']['ignored']} more came while the link was busy "
                       f"(less than {2 * (GAP + 12 * DIV + 1) + 1} clocks after the one before) and were ignored",
            "sequence": f"{m['totals']['periods']} periods of readings",
            "filter": f"{m['totals']['rewrites']} writes of a changed setting",
            "rewrite": f"{m['totals']['rewrites']} such periods",
            "data": f"{4 * m['totals']['periods']} readings",
            "done": f"{m['totals']['periods']} pulses",
            "ready": "",
            "model": "",
        }
        for key, text in ADC_PROPS:
            ok, detail = res[key]
            line(ok, f"{text}: {detail if not ok else figures[key]}".rstrip(": "))
        print("ads7038_link.v, planted faults: each must be caught by the property named")
        short_stims = stims[:1]
        for name, what, prop, edits in ADC_MUTANTS:
            if f"ma_{name}" not in built or built[f"ma_{name}"][0] is None:
                line(False, f"planted fault could not be built: {what}")
                continue
            r, _ = adc_results(built[f"ma_{name}"][0], d, f"ma_{name}", short_stims, margin_stim, delays=(39, 40))
            caught = [k for k, _ in ADC_PROPS if not r[k][0]]
            line(prop in caught, f"{what}: must fail '{prop}'; failed {', '.join(caught) or 'nothing'}")
        # 'rewrite' has no planted fault of its own if the module as it stands already fails it; then the copy
        # with the proposed change shows the property can also pass.
        if "ma_FIX" in built and built["ma_FIX"][0] is not None:
            r, _ = adc_results(built["ma_FIX"][0], d, "ma_FIX", stims, margin_stim)
            still = [k for k, _ in ADC_PROPS if not r[k][0]]
            if fixed_already:                               # the module has the change: the planted fault is the old code
                line("rewrite" in still, f"a period spent writing the filter setting ends in \"done\" (the module before the change of ADC_FIX): "
                                         f"must fail 'rewrite'; failed {', '.join(still) or 'nothing'}")
            else:                                           # the module as it stands IS the fault; show the property can pass
                line(not still, "a copy of the module with the change proposed for 'rewrite' (ADC_FIX in this script): "
                                + ("every property holds" if not still else "still fails " + ", ".join(still)))
        else:
            line(False, "no planted fault for 'rewrite': neither ADC_FIX nor its reverse fits the module's text any more")
        for u in unmade:
            line(False, f"planted fault could not be made, the module's text has changed: {u}")
    print("PASS" if not fails else f"FAIL: {fails} check(s)")
    return 1 if fails else 0


def enc_scenarios_wrap_only(cpr):
    R = 6
    n = 6 * cpr + 400
    steps = np.zeros(n, dtype=np.int64)
    steps[12:12 + 2 * cpr + 37] = 1
    steps[12 + 2 * cpr + 40:12 + 2 * cpr + 40 + 3 * cpr + 91] = -1
    p = np.cumsum(steps)
    a, b = ab_of(p)
    want = from_walk(p, cpr, R)
    ups = int(np.count_nonzero((want[1:] == 0) & (want[:-1] == cpr - 1)))
    downs = int(np.count_nonzero((want[1:] == cpr - 1) & (want[:-1] == 0)))
    rst = np.concatenate([np.ones(R, dtype=np.uint8), np.zeros(n - R, dtype=np.uint8)])
    return (enc_bytes(a, b, np.zeros(n, dtype=np.uint8), rst), want, f"{ups} times {cpr - 1} -> 0, {downs} times 0 -> {cpr - 1}")


def enc_coincident(exe, d):
    """Measured, not judged: a sampled one-clock pulse on one wire in the very clock the other wire has a real edge."""
    rng = np.random.default_rng(909)
    lost, tries = 0, 200
    for _ in range(1):
        n = tries * 40 + 40
        steps = np.zeros(n, dtype=np.int64)
        at = 20 + 40 * np.arange(tries)
        steps[at] = np.where(rng.random(tries) < 0.5, 1, -1)
        p = np.cumsum(steps)
        a, b = ab_of(p)
        clean = from_walk(p, 8192, 6)
        for k in at:
            # the wire that does NOT move at clock k gets the pulse
            if a[k] != a[k - 1]:
                b[k] ^= 1
            else:
                a[k] ^= 1
        rst = np.zeros(n, dtype=np.uint8)
        rst[:6] = 1
        got = run_enc(exe, d, "enc_coin", enc_bytes(a, b, np.zeros(n, dtype=np.uint8), rst))
        err = (got - clean) % 8192
        err = np.where(err > 4096, err - 8192, err)
        # the error just before each next event, less the error carried in
        e = err[at + 30]
        lost = int(np.count_nonzero(np.diff(np.concatenate([[0], e])) != 0))
    return lost, tries


if __name__ == "__main__":
    sys.exit(main())
