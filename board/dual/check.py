#!/usr/bin/env python3
"""Checks on the two-channel board, as far as it is drawn (circuit.py says how far). Run by `make check`.

  1, 2. schematic.py: KiCad's electrical rule check on the drawn schematic, and KiCad's netlist against circuit.py.
  3.    The two channels are the same circuit: channel 2's parts, values, footprints and nets are channel 1's with
        M1_ read as M2_. A part or a wire added to one channel only fails here.
  4.    No net of one channel reaches a part of the other.

What this does NOT check: that the circuit works, or is complete. It is not complete: the nets in circuit.WAITING
have nothing driving them yet, and nothing here has been compared with ../channel/blocks.py's sums.
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import circuit  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def one(n):
    """Channel n's parts with its own net names made neutral: (group, lib, value, footprint, nets by pin)."""
    return [(g[:-1], lib, value.replace(f"MOTOR {n} ", "MOTOR "), fp, tuple(sorted((pin, net.replace(f"M{n}_", "M_") if net else None) for pin, net in nets.items())))
            for g, _, lib, value, fp, nets, _, _ in circuit.PARTS if g.endswith(str(n))]       # ("system", the board's own, ends in neither)


run = subprocess.run([sys.executable, str(HERE / "schematic.py")], capture_output=True, text=True)
print("\n".join(line for line in run.stdout.splitlines() if "Debug" not in line))
report(run.returncode == 0, "schematic.py: the rule check and the round trip")
print("3. The two channels are the same circuit")
a, b = one(1), one(2)
report(a == b and len(a) > 0, f"{len(a)} parts in channel 1, {len(b)} in channel 2, the same part for part and pin for pin")
print("4. No net of one channel reaches the other")
crossed = [(ref, net) for g, ref, _, _, _, nets, _, _ in circuit.PARTS for net in nets.values()
           if net and net.startswith("M") and net[1:2].isdigit() and net[2:3] == "_" and net[1] != g[-1]]      # (a board part on a channel's net fails too)
report(not crossed, f"none ({crossed[:4]})" if crossed else "none")
sys.exit(0 if ok else 1)
