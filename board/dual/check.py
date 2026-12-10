#!/usr/bin/env python3
"""Checks on the two-channel board, as far as it is drawn (circuit.py says how far). Run by `make check`.

  1, 2. schematic.py: KiCad's electrical rule check on the drawn schematic, and KiCad's netlist against circuit.py.
  3.    The two channels are the same circuit: channel 2's parts, values, footprints and nets are channel 1's with
        M1_ read as M2_. A part or a wire added to one channel only fails here.
  4.    No net of one channel reaches a part of the other.
  5.    The supplies carry their loads: circuit.LOADS is added up again and set against each regulator's rating, and
        the number of each part it counts is compared with the number drawn, so a part added without its load fails.
        NOT covered: the loads marked ASSUMED or allowance are taken as given, and 85 % efficiency is an allowance.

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
print("5. The supplies carry their loads")
drawn = {}
for _, _, lib, value, *_ in circuit.PARTS:
    for key in {lib.split(":")[1], value}:
        drawn[key] = drawn.get(key, 0) + 1
miscounted = [(what, n, drawn[what]) for rows in circuit.LOADS.values() for what, n, _, _ in rows if what in drawn and drawn[what] != n]
report(not miscounted, f"each part in the load sum is counted as often as it is drawn ({miscounted})" if miscounted else "each part in the load sum is counted as often as it is drawn")
ma33 = sum(n * each for _, n, each, _ in circuit.LOADS["+3V3"])
ma5 = sum(n * each for _, n, each, _ in circuit.LOADS["+5V"]) + ma33 * 3.3 / circuit.EFFICIENCY / 5
ma12 = ma5 * 5 / circuit.EFFICIENCY / 12
ripple12 = 12 * (1 - 12 / 75) / (300e3 * 68e-6) * 1e3
report(abs(ma33 - 140) < 1 and abs(ma5 - 1529) < 2 and abs(ma12 - 750) < 2, f"by hand 140, 1529 and 750 mA (circuit.py); added up again {ma33:.0f}, {ma5:.0f} and {ma12:.0f} mA (within 1, 2 and 2)")
report(ma33 < circuit.RATED["+3V3"] and ma5 < circuit.RATED["+5V"] and ma12 < circuit.RATED["+12V"],
       f"3.3 V {ma33:.0f} of {circuit.RATED['+3V3']:.0f} mA, 5 V {ma5:.0f} of {circuit.RATED['+5V']:.0f} mA, 12 V {ma12:.0f} of {circuit.RATED['+12V']:.0f} mA, "
       f"with both encoder cables shorted, the module ASSUMED and {circuit.EFFICIENCY:.0%} efficiency an allowance")
report(ma12 + ripple12 / 2 < circuit.PEAK_LIMIT_12V, f"12 V coil current peaks at {ma12:.0f} + {ripple12:.0f} / 2 = {ma12 + ripple12 / 2:.0f} mA, under the regulator's {circuit.PEAK_LIMIT_12V:.0f} mA least limit "
       f"(LM5164 p6): {circuit.PEAK_LIMIT_12V - ma12 - ripple12 / 2:.0f} mA to spare")
sys.exit(0 if ok else 1)
