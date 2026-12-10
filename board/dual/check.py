#!/usr/bin/env python3
"""Checks on the two-channel board, as far as it is drawn (circuit.py says how far). Run by `make check`.

  1, 2. schematic.py: KiCad's electrical rule check on the drawn schematic, and KiCad's netlist against circuit.py.
  3.    The two channels are the same circuit: channel 2's parts, values, footprints and nets are channel 1's with
        M1_ read as M2_. A part or a wire added to one channel only fails here.
  4.    No net of one channel reaches a part of the other. THE MODULE'S SOCKET IS LEFT OUT of this check since
        2026-12-09: it is the one place both channels must reach. Part 6 checks instead that each channel stays on
        its own connector of the socket.
  5.    The supplies carry their loads: circuit.LOADS is added up again and set against each regulator's rating, and
        the number of each part it counts is compared with the number drawn, so a part added without its load fails.
        NOT covered: the loads marked ASSUMED or allowance are taken as given, and 85 % efficiency is an allowance.
  6.    The module's socket: every signal of the board is on exactly one FPGA pin of the module; no pin with a start-up
        or programming job carries one; each channel is on one connector; every pin the specification calls a ground
        or a supply input is joined to GND, +5V or +3V3; and the port-to-pin table in circuit.py's comment is the one
        the data gives. NOT covered: whether circuit.MODULE_IO is the module's real pinout (it is taken from a
        distributor's copy of Sipeed's specification), and which pad of a socket is pin 1.
  7.    The stop line with the cable's side unpowered. The case that failed on 2026-12-09: the isolator's outputs
        go HIGH when its input side has no power, and HIGH on the stop line meant "run". The four cases (far side
        powered or not, stop line high or low) are worked through the parts as drawn, with the isolator's table
        (SLLSER1H p29, table 7-2): RUN must be high in exactly one of them. As first drawn, two were high.
        NOT covered: a far-side supply between 1.7 and 2.25 V, where the datasheet calls the outputs undetermined;
        timing; and the isolator's table is typed here, not measured.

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
           if net and net.startswith("M") and net[1:2].isdigit() and net[2:3] == "_" and net[1] != g[-1] and g != "socket"]      # (any other board part on a channel's net fails too)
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
report(abs(ma33 - 143) < 1 and abs(ma5 - 1531) < 2 and abs(ma12 - 751) < 2, f"by hand 143, 1531 and 751 mA (circuit.py); added up again {ma33:.0f}, {ma5:.0f} and {ma12:.0f} mA (within 1, 2 and 2)")
report(ma33 < circuit.RATED["+3V3"] and ma5 < circuit.RATED["+5V"] and ma12 < circuit.RATED["+12V"],
       f"3.3 V {ma33:.0f} of {circuit.RATED['+3V3']:.0f} mA, 5 V {ma5:.0f} of {circuit.RATED['+5V']:.0f} mA, 12 V {ma12:.0f} of {circuit.RATED['+12V']:.0f} mA, "
       f"with both encoder cables shorted, the module ASSUMED and {circuit.EFFICIENCY:.0%} efficiency an allowance")
report(ma12 + ripple12 / 2 < circuit.PEAK_LIMIT_12V, f"12 V coil current peaks at {ma12:.0f} + {ripple12:.0f} / 2 = {ma12 + ripple12 / 2:.0f} mA, under the regulator's {circuit.PEAK_LIMIT_12V:.0f} mA least limit "
       f"(LM5164 p6): {circuit.PEAK_LIMIT_12V - ma12 - ripple12 / 2:.0f} mA to spare")
print("6. The module's socket")
nets = circuit.socket_nets()
signals = [f"M{n}_{sig}" for n in circuit.CHANNELS for sig in circuit.CHANNEL_SIGNALS] + list(circuit.BOARD_PINS.values())
used_elsewhere = {net for g, _, _, _, _, pins, _, _ in circuit.PARTS if g != "socket" for net in pins.values() if net}
where = {s: [at for at, net in nets.items() if net == s] for s in signals}
report(len(signals) == 41 and all(len(v) == 1 and v[0] in circuit.MODULE_IO for v in where.values()) and all(s in used_elsewhere for s in signals),
       f"{len(signals)} signals, each on exactly one FPGA pin of the module and each used by a part of the board")
jobs = [(at, circuit.MODULE_IO[at][2]) for s in signals for at in where[s] if any(w in circuit.MODULE_IO[at][2] for w in circuit.SECOND_JOBS_KEPT_CLEAR)]
report(not jobs, f"no signal is on a pin with a start-up or programming job ({jobs})" if jobs else "no signal is on a pin with a start-up or programming job")
sides = {n: {where[f"M{n}_{sig}"][0][0] for sig in circuit.CHANNEL_SIGNALS} for n in circuit.CHANNELS}
report(all(len(v) == 1 for v in sides.values()) and sides[1] != sides[2], f"each channel on one connector of its own: {sides}")
power = [(c, what, p, nets[(c, p)]) for (c, what), pins in circuit.MODULE_OTHER.items() for p in pins
         if (what == "GND" and nets[(c, p)] != "GND") or (what == "VDD_5V0 Input" and nets[(c, p)] != "+5V") or (what.startswith("VCCIO") and nets[(c, p)] != "+3V3")
         or (("Output" in what or "MIPI" in what) and nets[(c, p)] is not None)]
grounds = sum(len(pins) for (c, what), pins in circuit.MODULE_OTHER.items() if what == "GND")
report(not power and len(circuit.MODULE_IO) == 75 and len(circuit.MODULE_IO) + sum(len(p) for p in circuit.MODULE_OTHER.values()) == 120,
       f"all 120 pins accounted for: 75 FPGA pins, {grounds} grounds to GND, 5 supply pins to +5V, 6 bank supply pins to +3V3, the module's own outputs and camera pins open")
source = (HERE / "circuit.py").read_text()
written = source[source.index("# TABLE-BEGIN\n") + len("# TABLE-BEGIN\n"):source.index("# TABLE-END")].splitlines()
report(written == circuit.constraint_table(), f"the port-to-pin table in circuit.py's comment is the one the data gives ({len(written)} lines)")
print("7. The stop line with the cable's side unpowered")
by_ref = {ref: (lib.split(":")[1], pins_of) for _, ref, lib, _, _, pins_of, _, _ in circuit.PARTS}
names = {ref: {name: by_ref[ref][1].get(number) for _, number, name, *_ in circuit.schlib.symbol_pins(circuit.symbol(lib), lib.split(":")[1])}
         for _, ref, lib, *_ in circuit.PARTS}


def run_level(far_powered, stop_wire_high):
    """The level of the net RUN, worked from the parts: the isolator by its table, then whatever gates drive RUN."""
    level = {"GND": 0, "+3V3": 1, "GND_F": 0}
    iso = next(n for ref, n in names.items() if by_ref[ref][0] == "ISO7763DW")
    level[iso["INB"]] = int(stop_wire_high)
    for ch in "ABC":                                         # table 7-2: powered, the output follows the input; unpowered, HIGH
        if iso["OUT" + ch]:
            level[iso["OUT" + ch]] = level.get(iso["IN" + ch], 1) if far_powered else 1
    for _ in range(4):                                       # the gates between the isolator and RUN, in any order
        for ref, n in names.items():
            kind = by_ref[ref][0]
            if kind == "SN74LVC1G14" and n["A"] in level:
                level[n["Y"]] = 1 - level[n["A"]]
            elif kind == "SN74LVC1G08" and n["A"] in level and n["B"] in level:
                level[n["Y"]] = level[n["A"]] & level[n["B"]]
    return level.get("RUN")


cases = {(far, stop): run_level(far, stop) for far in (True, False) for stop in (True, False)}
report(cases == {(True, True): 1, (True, False): 0, (False, True): 0, (False, False): 0},
       "RUN is high only with the far side powered AND the stop line high: " + ", ".join(
           f"far side {'powered' if far else 'UNPOWERED'}, stop line {'high' if stop else 'low'}: RUN {'high' if v else 'low' if v == 0 else v}" for (far, stop), v in cases.items()))
sys.exit(0 if ok else 1)
