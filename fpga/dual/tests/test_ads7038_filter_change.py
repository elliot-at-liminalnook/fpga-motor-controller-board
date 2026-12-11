#!/usr/bin/env python3
"""ads7038_link.v when the filter setting changes: does any reading land in the wrong register? (Audit 2026-12-10,
finding 24.)

WHAT THE LINK DOES. Each PWM period it reads the two converters in two frames: frame 1 gives phase A and phase B
(input 0, sampled together), frame 2 gives phase C and the bus voltage (input 1). Then it raises "done" for one
clock. When the host changes the filter setting (register 6, bits 1:0, "filt"), one period's frames are replaced by
a register write that sets the converters' spare pins (GPO_VALUE). The audit found that after that write one more
12-clock frame follows, carrying the result of input 0, and the link stored it as if it were frame 2: phase A in
the phase-C register (dc) and phase B in the bus-voltage register (vbus), and raised "done".

WHAT IS BUILT. rtl/ads7038_link.v as it is, under Verilator, with a model of the two converters
(ads7038_filter_change_harness.cpp; its header gives the datasheet pages). Every result the model sends is a LABEL:
which input was selected, which converter, and the number of the sample. So any word the link outputs says where
it came from.

THE RUN. 40 PWM periods of 50 us. filt changes at periods 10 (0 -> 1), 17 (1 -> 3), 18 (3 -> 2, the very next
period) and 30 (2 -> 0).

THE CHECKS.
  C1  dc and vbus NEVER hold a result of input 0, at any clock (the finding; the verifier's wording). Likewise
      da and db never hold a result of input 1.
  C2  every word is from the right converter: da and dc from converter 1, db and vbus from converter 2.
  C3  at every "done" the four words are a matched, fresh set: da and db from the sample taken at that period's
      "sample" (chip select rising at the top of the PWM counter), dc and vbus from the very next sample.
      EXCEPT in a period whose frames were replaced by a filter write: there the four words must be exactly the
      ones of the "done" before (not refreshed; ads7038_link.v's header says so).
  C4  exactly one "done" per PWM period after the first, filter-change periods included. Why a "done" is kept in
      that period: motion.v's speed (channel_core.v, "turn <= angle - angle_then" on every done) takes one done to
      be one period; a missing done would double one speed sample. The safety block's link watchdog would accept
      a missing one (it counts periods without a heartbeat), so that was not the reason.
  C5  each change of filt reaches the converters: a GPO_VALUE (register 0x0B) write with bit 5 = filt[0] and
      bit 6 = filt[1], in the period the change is seen.
  RIG the test's own plumbing: "ready" rose, every period got its "sample", frames were seen.

PLANTED FAULT. The fix is a flag ("skip") that stops frame 2's store in the period after a filter write. A copy of
the RTL with the flag's test taken out must fail C1 and C3: that is the audit's fault, put back.

NOT COVERED: the converters' real timing (no delays are modelled), what a register write does to the selected input
(the model assumes it is left alone; the link's header marks this NOT VERIFIED; with input 1 left selected, frame
"2" would still be data sampled at the wrong moment, which the fix also discards), and what the rest of
channel_core.v does with one stale period (the verifier read that: the loop and the sum check run once on the
previous period's numbers).

use: python3 test_ads7038_filter_change.py         exit 0 pass, 1 fail, 2 not run (no Verilator)
Builds in a temporary directory (set TMPDIR to choose where).
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
RTL = HERE.parent / "rtl" / "ads7038_link.v"
PERIODS = 40
CHANGES = {10: 1, 17: 3, 18: 2, 30: 0}
# (name, file text as it is, text planted, checks that must catch it)
MUTANTS = [
    ("no_skip", "if (ready && !skip) begin dc <= sha; vbus <= shb; end", "if (ready) begin dc <= sha; vbus <= shb; end",
     ("C1", "C3")),
]


def verilator():
    home = pathlib.Path.home() / ".local" / "opt" / "arch-verilator" / "usr"
    if (home / "bin" / "verilator").exists():
        return str(home / "bin" / "verilator"), {"VERILATOR_ROOT": str(home / "share" / "verilator")}
    found = shutil.which("verilator")
    return (found, {}) if found else (None, {})


def build(exe, env, d, text):
    d.mkdir(parents=True)
    (d / "ads7038_link.v").write_text(text)
    b = subprocess.run([exe, "--cc", "--exe", "--build", "-Wno-fatal", "-Wno-lint", "-Wno-style", "--top-module", "ads7038_link",
                        "-Mdir", str(d / "obj"), str(d / "ads7038_link.v"), str(HERE / "ads7038_filter_change_harness.cpp"), "-o", "t"],
                       env=dict(os.environ, **env), capture_output=True, text=True)
    if b.returncode:
        sys.exit(f"Verilator could not build {d.name}:\n{(b.stdout + b.stderr)[-3000:]}")
    return d / "obj" / "t"


def judge(log):
    """{check: [failure texts]} and some counts, from the harness's log."""
    bad = {k: [] for k in ("C1", "C2", "C3", "C4", "C5", "RIG")}
    S, F, W, D, X, ready = [], [], [], [], [], False
    for line in log.splitlines():
        w = line.split()
        if w[0] == "S":
            S.append((int(w[1]), int(w[2]), int(w[3])))
        elif w[0] == "F":
            F.append((int(w[1]), int(w[2]), int(w[3], 16), int(w[4]), int(w[5])))
        elif w[0] == "W":
            W.append((int(w[1]), int(w[2], 16), int(w[3], 16)))
        elif w[0] == "D":
            D.append((int(w[1]), *(int(x, 16) for x in w[2:6])))
        elif w[0] == "X":
            X.append((int(w[1]), *(int(x, 16) for x in w[2:6])))
        elif w[0] == "R":
            ready = True
    ch = lambda v: v & 1
    conv = lambda v: (v >> 1) & 1
    lab = lambda v: (v >> 4) & 127
    names = ("da", "db", "dc", "vbus")
    if not ready:
        bad["RIG"].append("ready never rose")
    if len(S) != PERIODS:
        bad["RIG"].append(f"{len(S)} samples given, {PERIODS} wanted")
    if len(F) < 2 * PERIODS:
        bad["RIG"].append(f"only {len(F)} chip-select rises seen")
    # C1, C2: every value any word ever held (0 is the reset value, not a reading)
    for n, *words in X:
        for name, v, want_ch, want_conv in zip(names, words, (0, 0, 1, 1), (0, 1, 0, 1)):
            if v == 0:
                continue
            if ch(v) != want_ch:
                bad["C1"].append(f"clock {n}: {name} = {v:03x}, a result of input {ch(v)} (sample {lab(v)}); it should only ever hold input {want_ch}")
            if conv(v) != want_conv:
                bad["C2"].append(f"clock {n}: {name} = {v:03x}, from converter {conv(v) + 1}")
    # which periods had their frames replaced by a filter write: those where filt changed
    starts = [s[0] for s in S] + [10 ** 12]
    filt_at = {p: f for _, p, f in S}
    changed = {p for p in range(1, PERIODS) if filt_at.get(p) != filt_at.get(p - 1)}
    rise_at = {f[0]: f for f in F}
    prev = None
    for k in range(PERIODS):
        lo, hi = starts[k], starts[k + 1]
        dones = [d for d in D if lo <= d[0] < hi]
        if k >= 1 and len(dones) != 1:
            bad["C4"].append(f"period {k}{' (filter changed)' if k in changed else ''}: {len(dones)} dones")
        # the sample taken at this period's "sample": chip select rises on the clock edge that sees it
        here = rise_at.get(lo)
        if here is None:
            bad["RIG"].append(f"period {k}: chip select did not rise on the clock edge that saw sample")
            continue
        for d in dones:
            words = d[1:]
            if k in changed:
                if prev is not None and words != prev:
                    bad["C3"].append(f"period {k} (filter changed): done with " + " ".join(f"{n}={v:03x}" for n, v in zip(names, words))
                                     + "; wanted the previous done's words unchanged: " + " ".join(f"{n}={v:03x}" for n, v in zip(names, prev)))
            else:
                want_ab, want_c = here[4] & 127, (here[4] + 1) & 127
                got = [lab(v) for v in words]
                if got != [want_ab, want_ab, want_c, want_c]:
                    bad["C3"].append(f"period {k}: done with samples {got}; wanted [{want_ab}, {want_ab}, {want_c}, {want_c}]")
            prev = words
    # C5
    for p in sorted(changed):
        lo, hi = starts[p], starts[p + 1]
        f = filt_at[p]
        want = ((f & 1) << 5) | ((f >> 1 & 1) << 6)
        if not [w for w in W if lo <= w[0] < hi and w[1] == 0x0B and w[2] == want]:
            bad["C5"].append(f"period {p}: filt became {f}, no GPO_VALUE write of {want:02x} in that period")
    return bad, len(D), len(W), len(changed)


def main():
    exe, env = verilator()
    if not exe:
        print("not run: Verilator is not installed")
        return 2
    args = [str(PERIODS)] + [f"{p}:{v}" for p, v in CHANGES.items()]
    fails = 0

    def report(ok, text):
        nonlocal fails
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {text}")

    with tempfile.TemporaryDirectory(prefix="ads7038_filter_") as tmp:
        tmp = pathlib.Path(tmp)
        text = RTL.read_text()
        real = build(exe, env, tmp / "real", text)
        log = subprocess.run([str(real)] + args, capture_output=True, text=True, timeout=120).stdout
        bad, nd, nw, nc = judge(log)
        print(f"1. ads7038_link.v as it is: {PERIODS} periods, filt changed {nc} times, {nd} dones, {nw} register writes")
        what = {"C1": "dc and vbus never hold a result of input 0; da and db never one of input 1",
                "C2": "da and dc from converter 1, db and vbus from converter 2",
                "C3": "each done: a matched fresh set (A, B from this period's sample, C and bus from the next); after a filter write, the set before, unchanged",
                "C4": "exactly one done per PWM period, filter-change periods included",
                "C5": "each change of filt reaches the converters as a GPO_VALUE write in that period",
                "RIG": "the test's own plumbing: ready, one sample per period, frames seen"}
        for k, t in what.items():
            report(not bad[k], f"{k}  {t}")
            for b in bad[k][:3]:
                print(f"          {b}")
        print("2. planted faults: each must be caught")
        for name, old, new, must in MUTANTS:
            if text.count(old) != 1:
                report(False, f"{name}: the line to change is not in ads7038_link.v exactly once: {old}")
                continue
            m = build(exe, env, tmp / name, text.replace(old, new))
            mbad, *_ = judge(subprocess.run([str(m)] + args, capture_output=True, text=True, timeout=120).stdout)
            caught = [c for c in must if mbad[c]]
            report(len(caught) == len(must), f"{name}: caught by {', '.join(caught) or 'nothing'} (wanted {', '.join(must)})"
                   + (f"; e.g. {mbad[must[0]][0]}" if mbad[must[0]] else ""))
    print("PASS" if not fails else f"FAIL: {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
