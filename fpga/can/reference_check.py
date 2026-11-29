#!/usr/bin/env python3
"""Checks our CAN FD frame encoder (canfd_ref.py) against frames recorded by somebody else.

The recordings are the "reference test data sets" of the CTU CAN FD IP core (Czech Technical University and
successors, github.com/Logic-Design-Services/CTU-CAN-FD): each entry is a frame (identifier, length, data) and the
bus levels with their durations in nanoseconds, at 500 kbit/s with the data at 2 Mbit/s, sampled at 80 %.

Why this matters: canfd_ref.py and can_fd.v share an author. check.py shows they agree with each other; this
shows the encoder agrees with an outside source, down to the stuff bits, the stuff count and the CRC.

The data set is NOT in this project: the core's licence allows non-commercial use only, and this project means to
be freely usable. Fetch it yourself (the owner allowed the download on 2026-11-28) and pass its path:
  https://raw.githubusercontent.com/Logic-Design-Services/CTU-CAN-FD/a910013b6e6b52f055b945eec266600cb517ddf4/test/main_tb/reference_test_data_sets/reference_data_set_1.vhd
  sha256 4439665642957c68b95fd0597df7072f123f472a63f53f2e6d670dacef428426
Nothing from the core is copied here: only its recordings are read, as data.

Part 2 plays the same recordings into the controller itself (can_fd.v, in simulation) as a receiver.

Not covered: frames with 29-bit identifiers and classic CAN frames in the set (our controller does not do those);
the controller as a SENDER against outside equipment (that rests on check.py: controller = encoder, bit for bit);
error handling.

usage: reference_check.py PATH_TO_reference_data_set_N.vhd [--plant polynomial|gray|switch] [--rtl FILE]
"""
import hashlib
import re
import sys

import canfd_ref as ref

EXPECTED = "4439665642957c68b95fd0597df7072f123f472a63f53f2e6d670dacef428426"
NBT, NSP, DBT, DSP = 2000, 1600, 500, 400          # ns: 500 kbit/s and 2 Mbit/s, sampled at 80 %
PLANT = sys.argv[sys.argv.index("--plant") + 1] if "--plant" in sys.argv else None
if PLANT == "polynomial":
    ref.POLY17 ^= 2
if PLANT == "switch":
    DSP = 250                                        # the rate switches at the wrong instant inside the BRS bit
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


path = sys.argv[1]
blob = open(path, "rb").read()
digest = hashlib.sha256(blob).hexdigest()
print("CAN FD frame encoder against recorded reference frames")
report(digest == EXPECTED, f"the data set is the file this was written against (sha256 {digest[:16]}...)")
text = blob.decode()
items = re.findall(r"frame_format => '(.)', ident_type => '(.)', rtr => '(.)', brs => '(.)', data_length => (\d+), esi => '(.)'"
                   r".*?dlc => \"(\d+)\", identifier =>\s*(\d+),\s*data => \((.*?)\)\s*\),\s*seq =>\s*\((.*?)OTHERS", text, re.S)
used = wrong_frames = wrong_bits = total_bits = stuff = 0
played, expected, flags = [], [], []
lengths, with_brs, late = set(), 0, 0
for fmt, ext, rtr, brs, n, esi, dlc, ident, data, seq in items:
    if fmt != "1" or ext != "0":
        continue                                     # classic CAN, or a 29-bit identifier
    n, dlc, brs, esi = int(n), int(dlc, 2), int(brs), int(esi)
    data = [int(x, 16) for x in re.findall(r'x"([0-9a-f]{2})"', data)][:n]
    data += [0] * (n - len(data))
    runs = [(int(a), int(b)) for a, b in re.findall(r"\('(.)', (\d+) ns\)", seq)]
    assert runs[0][0] == 1 and runs[1][0] == 0       # idle, then the start bit
    bits, count, value = ref.frame_bits(int(ident), dlc, data, brs=brs, esi=esi, ack=0)
    if PLANT == "gray":                              # planted: flip one stuff-count bit
        k = len(bits) - 10 - (27 if n <= 16 else 32) + 2
        bits[k] = (1 - bits[k][0], bits[k][1])
    # Compare run by run. A "run" is a stretch of the bus at one level. The recording's clock is about 0.5 % off
    # ours, so times are not compared from the start of the frame (they would drift apart); each run's length is
    # compared by itself, which is also how a real receiver stays in step: it lines up again on every edge.
    # Allowed: 120 ns or 1.5 % of the run, whichever is more. A fast bit is 500 ns, so one bit too many or too few,
    # or a rate switch at the wrong instant, is far outside that.
    width = {"n": NBT, "d": DBT, "up": NSP + (DBT - DSP), "down": DSP + (NBT - NSP)}
    ours = []
    for bit, speed in bits[:-8]:                     # up to and including the ACK slot; what follows is idle bus
        if ours and ours[-1][0] == bit:
            ours[-1][1] += width[speed]
        else:
            ours.append([bit, width[speed]])
    theirs = runs[1:len(ours) + 1]
    bad = sum(1 for (b1, d1), (b2, d2) in zip(ours, theirs) if b1 != b2 or abs(d1 - d2) > max(120, 0.015 * d1))
    bad += abs(len(ours) - len(runs[1:-1]))          # the recording ends with one long idle run
    late = max([late] + [abs(d1 - d2) for (b1, d1), (b2, d2) in zip(ours, theirs) if b1 == b2 and bad == 0])
    played.append(runs); expected.append((int(ident), dlc, data)); flags.append((brs, esi, count))
    used += 1; total_bits += len(bits); wrong_bits += bad; wrong_frames += bad > 0; stuff += count
    lengths.add(n); with_brs += brs
report(used >= 200, f"CAN FD frames with 11-bit identifiers in the set: {used} of {len(items)} entries ({with_brs} with the rate switch; data lengths {sorted(lengths)})")
report(wrong_bits == 0, f"our encoder against the recordings, run by run from the start bit to the ACK slot: {wrong_frames} of {used} frames differ ({wrong_bits} runs wrong); "
       f"{total_bits} bits in all, {stuff} stuff bits among them")
print(f"        the worst difference in the length of any one run: {late} ns (allowed 120 ns or 1.5 %)")

# ---- part 2: the recordings played into the controller itself (can_fd.v), as a receiver
import os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
RTL = sys.argv[sys.argv.index("--rtl") + 1] if "--rtl" in sys.argv else os.path.join(HERE, "can_fd.v")
print("The controller (can_fd.v) receiving the recorded frames")
work = tempfile.mkdtemp(prefix="fpga_can_ref_")
import atexit, shutil  # noqa: E401,E402
atexit.register(shutil.rmtree, work, True)     # /tmp is held in memory on this machine: leave nothing behind
with open(os.path.join(work, "runs.txt"), "w") as f:
    f.write(f"{len(played)}\n")
    for runs in played:
        runs = [(runs[0][0], 60000)] + runs[1:-1] + [(runs[-1][0], 60000)]      # the long idle stretches cut to 60 us
        f.write(f"{len(runs)} " + " ".join(f"{a} {b}" for a, b in runs) + "\n")
vvp = os.path.join(work, "tb.vvp")
subprocess.run(["iverilog", "-g2005", "-o", vvp, os.path.join(HERE, "tb_ref.v"), RTL], check=True)
subprocess.run(["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=1500M", "-p", "MemorySwapMax=0", "vvp", "-n", vvp],
               cwd=work, check=True, stdout=subprocess.DEVNULL, timeout=1800)
got, end, bad_frames = {}, None, set()
n = -1
for line in open(os.path.join(work, "ref.log")):
    w = line.split()
    if w[0] == "FRAME":
        n = int(w[1])
    elif w[0] == "RX":
        got.setdefault(n, []).append((int(w[1], 16), int(w[2]), [int(x, 16) for x in w[3:]]))
    elif w[0] == "ERR":
        bad_frames.add(int(w[1]))
    else:
        end = [int(x) for x in w[1:]]
right = sum(1 for i, e in enumerate(expected) if got.get(i) == [e])
report(right == len(expected), f"frames accepted, once each, with the right identifier, length and data bytes: {right} of {len(expected)}")
report(end and end[0] == len(expected) and end[1] == 0 and end[2] == 0,
       f"it acknowledged each one and raised no error: {end[0] if end else '?'} acknowledges, {end[1] if end else '?'} errors, receive error counter {end[2] if end else '?'}")
if bad_frames and "--why" in sys.argv:
    for i in sorted(bad_frames)[:12]:
        print("        error in frame", i, expected[i][:2], "brs", flags[i], "got", got.get(i))
print("Reference check passed." if ok else "REFERENCE CHECK FAILED.")
sys.exit(0 if ok else 1)
