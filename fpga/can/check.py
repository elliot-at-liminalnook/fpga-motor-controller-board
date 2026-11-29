#!/usr/bin/env python3
"""Trial CAN FD controller (can_fd.v): does it send and receive correctly, and does it fit the FPGA with the motor logic?

Three kinds of check, each printed as PASS or FAIL:
  1. Against our own reference encoder (canfd_ref.py): every frame the controller sends is compared bit for bit,
     stuff bits and CRC included. Same author as the Verilog, so this proves the two agree, not that both are right.
  2. Against sigrok's CAN decoder (libsigrokdecode, somebody else's code, from Ubuntu): it reads the same recorded
     bus and must find the same identifier, length and data bytes. Its own source says its CRC check is not written
     ("return True # TODO"), so it does NOT confirm the CRC, the stuff count or the fixed stuff bits.
  3. Behaviour: a second controller receives every frame; arbitration; an injected error; a node alone on the bus.
Then the build: logic cells and clock speed alone, and added to the motor logic's (../trial).

Whether the frame format is the RIGHT one is not settled here: that is reference_check.py's job, which compares
the encoder and the controller with frames recorded from somebody else's equipment. See README.md.

usage: check.py [--rtl FILE] [--skip-build]
"""
import os
import random
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import canfd_ref as ref

RTL = sys.argv[sys.argv.index("--rtl") + 1] if "--rtl" in sys.argv else os.path.join(HERE, "can_fd.v")
SKIP_BUILD = "--skip-build" in sys.argv
CAP = ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=2500M", "-p", "MemorySwapMax=0"]
CLK = 36e6
T = 1e12 / CLK                      # one clock, in the simulator's picoseconds
NBT, NSP, DBT, DSP = 36, 29, 18, 13
TRIAL_CELLS, CELLS_TOTAL = 2608, 5280      # the motor logic alone (../trial/check.py, 2026-11-28); the iCE40UP5K

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


# ---- the frames to send: every length, awkward data, both with and without the rate switch
random.seed(20261128)
frames = []
for dlc in range(16):
    frames.append((random.randrange(0x7F0), dlc, 1, [random.randrange(256) for _ in range(ref.DLC_LEN[dlc])]))
for ident, dlc, fill in ((0x000, 8, 0x00), (0x7EF, 8, 0xFF), (0x555, 15, 0x00), (0x2AA, 15, 0xFF), (0x0F0, 10, 0xAA), (0x70F, 13, 0x0F)):
    frames.append((ident, dlc, 1, [fill] * ref.DLC_LEN[dlc]))                 # long runs: the most stuff bits
for dlc in (0, 5, 11, 15):
    frames.append((random.randrange(0x7F0), dlc, 0, [random.randrange(256) for _ in range(ref.DLC_LEN[dlc])]))   # no rate switch
for _ in range(14):
    dlc = random.randrange(16)
    frames.append((random.randrange(0x7F0), dlc, random.randrange(2), [random.randrange(256) for _ in range(ref.DLC_LEN[dlc])]))

work = tempfile.mkdtemp(prefix="fpga_can_")
import atexit, shutil  # noqa: E401,E402
atexit.register(shutil.rmtree, work, True)     # /tmp is held in memory on this machine: leave nothing behind
with open(os.path.join(work, "frames.hex"), "w") as f:
    for ident, dlc, brs, data in frames:
        f.write(" ".join(f"{x:04x}" for x in [ident, dlc, brs] + data + [0] * (64 - len(data))) + "\n")
vvp = os.path.join(work, "tb.vvp")
subprocess.run(["iverilog", "-g2005", "-o", vvp, f"-Ptb.NF={len(frames)}", os.path.join(HERE, "tb_can.v"), RTL], check=True)
subprocess.run(CAP + ["vvp", "-n", vvp], cwd=work, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
edges, events, marks = [], [], {}
for line in open(os.path.join(work, "can.log")):
    w = line.split()
    if w[0] == "BUS":
        if w[2] in "01":
            edges.append((int(w[1]), int(w[2])))
        else:
            edges.append((int(w[1]), None))
    elif w[0] == "MARK":
        marks[w[1]] = int(w[2])
    else:
        events.append(w)
print("Trial CAN FD controller, part 1: frames sent, against the reference encoder and sigrok's decoder")
report("timed_out" not in marks and "end" in marks, "the simulation ran to its end")
report(all(v is not None for _, v in edges), "the bus was never at an unknown level")
if "end" not in marks or not all(v is not None for _, v in edges):
    print("TRIAL CAN CHECKS FAILED."); sys.exit(1)


def level_at(t, _cache={"i": 0}):
    """The bus level at time t (calls come in rising order of t within a frame; a simple search is enough)."""
    lo, hi = 0, len(edges) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if edges[mid][0] <= t:
            lo = mid
        else:
            hi = mid - 1
    return edges[lo][1]


t0, t1 = marks["frames"], marks["arbitration"]
starts = []                                                   # the start bit of each frame: first falling edge after a long quiet
quiet_from = t0
for (t, v), (tn, vn) in zip(edges, edges[1:] + [(marks["end"], 1)]):
    if t0 <= t < t1 and v == 0 and t - quiet_from > 9 * NBT * T:
        starts.append(t)
    if v == 1:
        quiet_from = t
    elif t >= t0:
        quiet_from = max(quiet_from, t)                       # dominant: not quiet
        quiet_from = tn
report(len(starts) == len(frames), f"frames seen on the bus: {len(starts)} of the {len(frames)} asked for, one start bit each (none sent twice)")
wrong_bits = wrong_frames = total_bits = stuff_total = 0
for start, (ident, dlc, brs, data) in zip(starts, frames):
    bits, count, value = ref.frame_bits(ident, dlc, data, brs=brs, ack=0)
    stuff_total += count
    width = {"n": NBT, "d": DBT, "up": NSP + (DBT - DSP), "down": DSP + (NBT - NSP)}
    centre = {"n": NBT / 2, "d": DBT / 2, "up": NSP / 2, "down": DSP / 2}
    at, bad = 0, 0
    for bit, speed in bits:
        bad += level_at(start + (at + centre[speed]) * T) != bit
        at += width[speed]
    total_bits += len(bits); wrong_bits += bad; wrong_frames += bad > 0
report(wrong_bits == 0, f"bit for bit against the reference encoder: {wrong_bits} wrong bits in {total_bits} ({wrong_frames} of {len(frames)} frames differ); "
       f"{stuff_total} stuff bits among them, all 16 lengths, with and without the rate switch")

# ---- sigrok: one byte per clock of the same recording
raw = bytearray()
t, i, lvl = t0, 0, 1
while edges[i][0] <= t0:
    lvl = edges[i][1]; i += 1
n_samples = int((t1 - t0) / T)
for s in range(n_samples):
    ts = t0 + s * T
    while i < len(edges) and edges[i][0] <= ts:
        lvl = edges[i][1]; i += 1
    raw.append(lvl)
capture = os.path.join(work, "bus.bin")
open(capture, "wb").write(raw)
out = subprocess.run(["sigrok-cli", "-i", capture, "-I", f"binary:numchannels=1:samplerate={int(CLK)}", "-P",
                      f"can:can_rx=0:nominal_bitrate=1000000:fast_bitrate=2000000:sample_point={100 * NSP / NBT:.1f}", "-A", "can"],
                     capture_output=True, text=True, timeout=600).stdout
seen, cur = [], None
for line in out.splitlines():
    m = re.search(r"Identifier: \d+ \(0x([0-9a-f]+)\)", line)
    if m:
        cur = {"id": int(m.group(1), 16), "dlc": None, "data": []}; seen.append(cur)
    m = re.search(r"Data length code: (\d+)", line)
    if m and cur:
        cur["dlc"] = int(m.group(1))
    m = re.search(r"Data byte \d+: 0x([0-9a-f]+)", line)
    if m and cur:
        cur["data"].append(int(m.group(1), 16))
same = sum(1 for s, (ident, dlc, brs, data) in zip(seen, frames) if s["id"] == ident and s["dlc"] == dlc and s["data"] == data)
report(len(seen) == len(frames) and same == len(frames), f"sigrok's CAN decoder reads the same identifier, length code and data bytes: {same} of {len(frames)} frames "
       f"(it found {len(seen)}). It does not check the CRC field")
fd_flag = len(re.findall(r"Flexible data format: 1|FDF: 1", out))
print(f"        sigrok output: {len(out.splitlines())} lines; it marks {fd_flag} frames as CAN FD")

# ---- behaviour
print("Trial CAN FD controller, part 2: two controllers on one bus")
rx_b = [(int(w[3], 16), int(w[4]), [int(x, 16) for x in w[5:]]) for w in events if w[:2] == ["RX", "B"] and t0 <= int(w[2]) < t1]
report(rx_b == [(i, d, data) for i, d, b, data in frames], f"the second controller (its clock 0.3 % slow) received all {len(frames)} frames with the right identifier, length and bytes: {len(rx_b)} received")
cnt = {w[1]: [int(x) for x in w[3:]] for w in events if w[0] == "CNT"}
errs = lambda who, a, b: sum(1 for w in events if w[0] == "ERR" and w[1] == who and a <= int(w[2]) < b)
report(cnt["frames"][:4] == [0, 0, 0, 0] and errs("A", t0, t1) + errs("B", t0, t1) == 0, f"no error was raised and all four error counters are 0 after them: {cnt['frames'][:4]}")
ta, te = marks["arbitration"], marks["error"]
order = [(w[0], w[1]) for w in events if w[0] in ("TXDONE",) and ta <= int(w[2]) < te]
rx_arb = [(w[1], int(w[3], 16)) for w in events if w[0] == "RX" and ta <= int(w[2]) < te]
report(order == [("TXDONE", "B"), ("TXDONE", "A")] and rx_arb == [("A", 0x122), ("B", 0x123)] and errs("A", ta, te) + errs("B", ta, te) == 0,
       f"both ask at once: the lower identifier (0x122, B) goes first, the loser (0x123, A) receives it and then sends by itself, with no error: {order}, received {rx_arb}")
tl = marks["alone"]
done_err = [w for w in events if w[0] == "TXDONE" and te <= int(w[2]) < tl]
rx_err = [w for w in events if w[:2] == ["RX", "B"] and te <= int(w[2]) < tl]
report(errs("A", te, tl) >= 1 and errs("B", te, tl) >= 1 and len(done_err) == 1 and len(rx_err) == 1 and rx_err[0][5:] == ["ff"] * 8,
       f"the bus forced dominant for two bit times mid-frame: both controllers raise an error ({errs('A', te, tl)} and {errs('B', te, tl)}), the frame is sent again and arrives once, intact")
# by hand: the sender adds 8 for the error and takes 1 off for the frame that then succeeds; the receiver adds 1 and takes 1 off
report(cnt["error"][:4] == [8 * errs("A", te, tl) - 1, 0, 0, 0], f"error counters after that: by hand sender 8 x {errs('A', te, tl)} - 1 = {8 * errs('A', te, tl) - 1}, receiver 1 - 1 = 0; counted {cnt['error'][:4]}")
alone_errs = errs("A", tl, marks["end"])
# by hand: each missing acknowledge adds 8 until the counter reaches 128 or more ("error passive"); after that a
# missing acknowledge adds nothing, so a node alone never climbs to 256 (bus-off) and shuts itself out.
start_at = cnt["error"][0]
stops_at = start_at + 8 * -(-(128 - start_at) // 8)
report(cnt["alone"][0] == stops_at and cnt["alone"][4] == 1 and cnt["alone"][5] == 0 and alone_errs > 20,
       f"alone on the bus (nobody acknowledges): it keeps trying ({alone_errs} times); by hand its counter climbs {start_at} + 8 + 8 ... and stops at the first value of 128 or more, {stops_at}; "
       f"counted {cnt['alone'][0]}, error passive {cnt['alone'][4]}, bus-off {cnt['alone'][5]}")
tx_again = [w for w in events if w[0] == "TXDONE" and int(w[2]) > tl]
report(len(tx_again) == 1 and cnt["rejoined"][0] == stops_at - 1, f"when the other controller comes back the waiting frame goes through: sent {len(tx_again)}, counter {cnt['rejoined'][0]} ({stops_at} - 1)")

# ---------------------------------------------------------------------------------------------------------------
if not SKIP_BUILD:
    print("Trial CAN FD controller, part 3: does it fit the iCE40UP5K beside the motor logic?")
    build = os.path.join(work, "build"); os.makedirs(build)
    subprocess.run(CAP + ["yosys", "-q", "-l", f"{build}/yosys.log", "-p", f"read_verilog {RTL} {os.path.join(HERE, 'can_fit.v')}; synth_ice40 -top can_fit -json {build}/can.json"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    bad = [x for x in open(f"{build}/yosys.log") if re.search("implicitly declared|out of bounds|is assigned in a block", x)]
    report(not bad, f"yosys: no warning of the kinds that mean a mistake: {len(bad)}")
    speeds, used = [], {}
    for seed in (1, 2, 3, 4):
        log = f"{build}/seed{seed}.log"
        subprocess.run(CAP + ["nextpnr-ice40", "--up5k", "--package", "sg48", "--json", f"{build}/can.json", "--freq", str(CLK / 1e6),
                              "--seed", str(seed), "--timing-allow-fail", "-l", log, "-q"], check=True, stderr=subprocess.DEVNULL)
        text = open(log).read()
        speeds.append(float(re.findall(r"Max frequency for clock[^:]*: ([0-9.]+) MHz", text)[-1]))
        for kind, a, b in re.findall(r"(ICESTORM_LC|ICESTORM_RAM):\s+(\d+)/\s*(\d+)", text):
            used[kind] = (int(a), int(b))
    lc = used["ICESTORM_LC"][0]
    print(f"        the controller alone (in can_fit.v's wrapper): {lc} logic cells ({100 * lc / CELLS_TOTAL:.0f} % of the chip), {used['ICESTORM_RAM'][0]} memory blocks")
    both = TRIAL_CELLS + lc
    report(both <= 0.8 * CELLS_TOTAL, f"with the motor logic: {TRIAL_CELLS} + {lc} = {both} of {CELLS_TOTAL} logic cells ({100 * both / CELLS_TOTAL:.0f} %), at most 80 % allowed. "
           "A sum of two separate builds, not one build of both; the glue between them is not in it")
    report(min(speeds) >= 1.1 * CLK / 1e6, f"fastest clock on four placements: {', '.join(f'{s:.1f}' for s in speeds)} MHz; all at least {1.1 * CLK / 1e6:.1f} MHz ({CLK / 1e6:.0f} MHz plus 10 %)")

print("All trial CAN checks passed." if ok else "TRIAL CAN CHECKS FAILED.")
sys.exit(0 if ok else 1)
