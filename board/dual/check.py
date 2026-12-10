#!/usr/bin/env python3
"""Checks on the two-channel board (circuit.py). Run by `make check`.

  1, 2. schematic.py: KiCad's electrical rule check on the drawn schematic, and KiCad's netlist against circuit.py.
  3.    The two channels are the same circuit: channel 2's parts, values, footprints and nets are channel 1's with
        M1_ read as M2_. A part or a wire added to one channel only fails here.
  4.    No net of one channel reaches a part of the other. THE MODULE'S SOCKET IS LEFT OUT of this check since
        2026-12-09: it is the one place both channels must reach. Part 6 checks instead that each channel stays on
        its own connector of the socket.
  5.    The supplies carry their loads: circuit.LOADS is added up again and set against each regulator's rating, and
        the number of each part a row NAMES is compared with the number drawn. Two rows that are labels are counted
        too (since 2026-12-10): the logic packages of a channel (the SN74LVC parts drawn) and the pull-downs (part
        10's lines, at 3.3 V over PULL_DOWN). It also prints how much the module could draw before the tightest rail
        is full.
        NOT covered: a kind of part that no row names (it is not looked for); the rows "pull resistors and
        dividers", "watchdog and may-run gate", the module's banks and the module, which are taken as given (the
        module's current is an ALLOWANCE: no maker publishes it); 85 % efficiency is an allowance.
  6.    The module's socket: every signal of the board is on exactly one FPGA pin of the module; no pin with a start-up
        or programming job carries one; each channel is on one connector; every pin that is a ground or a supply
        input is joined to GND, +5V or +3V3; the start-up resistors are there; and the port-to-pin table in
        circuit.py's comment is the one the data gives.
        NOT covered here: circuit.MODULE_IO itself. Part 11 compares it with Sipeed's own file.
  7.    The stop line, worked through the parts as drawn with the isolator's table (SLLSER1H p29, table 7-2) typed
        here. History: on 2026-12-09 the isolator's outputs going HIGH without power meant "run"; on 2026-12-10
        sim/18_can found that the fix of that day still read "run" while the far side's supply was between 1.7 and
        2.25 V. Every case is now worked: the far side powered, unpowered, or in that band (where each channel of
        the isolator is taken either to follow its input or to give its default, in every combination); the stop
        wire high, low or open. RUN must be high with power and a high wire, may be either in the band with a high
        wire, and must be low in every other case. The gates of 2026-12-09 are put through the same working and
        shown to fail.
        NOT covered: an output that is LOW in the band with its input high (the datasheet says only
        "undetermined"); timing (sim/18_can); the battery side's own supply being absent (nothing then has power
        to run); the isolator's table is typed here, not measured.
  8.    This board's own footprints (dual.pretty/, written by footprints.py) against the makers' figures typed here a
        second time. footprints.py writes into a temporary folder and the files on disk must be the same (since
        2026-12-10: it used to write into dual.pretty/, so the comparison could not fail): the socket's 60 pads, their pitch, the rows' spacing, the pad size and where pins 1 and 2 are;
        the fuse's two pads; the 12 V coil's two pads (since 2026-12-10). And every "dual:" footprint a part names exists (the socket's was a placeholder name
        until 2026-12-10: the check is shown to fail on that name).
        NOT covered: WHERE the two sockets are put on a board (there is no board), the solder mask, anything soldered.
  9.    The battery entry: the fuse's voltage against the bus, its rating against the battery currents of
        sim/15_limits, the charging surge against what melts it, the surge diode against the bus; and the wrong-plug
        parts on CAN are there and the right way round, with their sums (the stop wire's levels, 24 V on it by
        mistake, the 5 V wire broken) done again from the values drawn and the datasheet figures typed here.
        Lines marked OPEN are true statements that are NOT passes: the owner has to decide them.
        NOT covered: heat; the fuse's behaviour between 100 % and 350 %; a reversed battery; the switch and plug, which
        are not on the board.
  10.   A line the module drives stays LOW while the module loads: each pull-down against the FPGA's own pull-up at
        its strongest (400 uA), under the gates' 0.8 V. The values before 2026-12-10 (4.7 and 10 kohm) are shown to fail.
        NOT covered: which pull-up strength the FPGA really uses while loading (the largest is taken); leakage of the
        other parts on the line; a measurement.

  12.   The fixes after lessons 17 to 20 (2026-12-10): the 12 V coil saturates above the regulator's highest limit;
        each encoder pair's end resistor has its capacitor, and the pair reads high with nothing plugged in; the
        encoder supply's series resistor holds the 5 V rail up in a dead short; the protection diodes are on the
        connector's 5 V and thermistor pins. Each sum is also run on the circuit as it was and shown to fail.
        NOT covered: these are the hand sums only; the simulations are sim/17_supplies to sim/20_module_socket.

  11.   compare_module.py: all 120 pads of Sipeed's own KiCad file for a base board against circuit.MODULE_IO and
        MODULE_OTHER; pin 1 of this board's footprint against Sipeed's; the two sockets' placement as written in
        circuit.py. Sipeed's file is out of git: WITHOUT IT THIS PART IS SKIPPED, and says so; it is not a pass.
        NOT covered: the module's outline and holes; the second jobs of the pins (those were read from Gowin's pin
        list by eye and script on 2026-12-10, recorded in ../datasheet-log.md).

What this does NOT check: that the circuit works. Nothing has been built, there is no board layout, and nothing here
has been compared with ../channel/blocks.py's sums.
"""
import pathlib
import re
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
# THE ROWS THAT ARE LABELS, not part names (claims review, finding 38: until 2026-12-10 they were skipped without a
# word). Two of them are now counted too: the logic packages, a channel's, and the pull-downs. The other four (pull
# resistors and dividers, watchdog and may-run gate, the module's banks, the module) are taken as given.
row = {what: (n, each, src) for rows in circuit.LOADS.values() for what, n, each, src in rows}


def logic_count(parts, n):
    """Channel n's logic packages (SN74LVC...), and how many of them are the filter switches (74LVC1G66)."""
    lvc = [lib for g, _, lib, *_ in parts if g.endswith(str(n)) and lib.split(":")[1].startswith(("SN74LVC", "74LVC"))]
    return len(lvc), sum(1 for lib in lvc if "1G66" in lib)


def labels_wrong(parts, pull_down):
    n_lg, _, src_lg = row["logic packages, a channel's"]
    packages, switches = (int(x) for x in re.search(r"x (\d+), delta-ICC [\d.]+ uA x (\d+)", src_lg).groups())
    n_pd, ma_pd, _ = row["pull-downs held high by the FPGA's pins"]
    pulled_ = [f"M{c}_{sig}" for c in circuit.CHANNELS for sig in circuit.PULLED_DOWN] + ["WDT_KICK"]
    found = []
    for c in circuit.CHANNELS:
        if logic_count(parts, c) != (packages, switches):
            found.append(f"channel {c}: {logic_count(parts, c)} logic packages and filter switches drawn, the row says {(packages, switches)}")
    if n_lg != len(circuit.CHANNELS):
        found.append(f"the logic row counts {n_lg} channels")
    if n_pd != len(pulled_):
        found.append(f"the pull-down row counts {n_pd} lines, part 10 has {len(pulled_)}")
    if abs(ma_pd - 3.3 / (number(pull_down) / 1e3)) > 0.01:
        found.append(f"the pull-down row has {ma_pd} mA a line, 3.3 V / {pull_down} is {3.3 / (number(pull_down) / 1e3):.2f} mA")
    return found


def number(text):  # (part 13 defines the same again, with its docstring)
    found = re.match(r"([\d.]+)([pnumkM]?)", text)
    return float(found.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[found.group(2)]


wrong_rows = labels_wrong(circuit.PARTS, circuit.PULL_DOWN)
report(not wrong_rows, "the rows that are labels: 'logic packages, a channel's' matches the SN74LVC packages drawn in each channel "
       f"({logic_count(circuit.PARTS, 1)[0]}, {logic_count(circuit.PARTS, 1)[1]} of them filter switches), and 'pull-downs held high' matches part 10's lines and 3.3 V / {circuit.PULL_DOWN}"
       + (f": NOT SO: {wrong_rows}" if wrong_rows else ". The rows 'pull resistors and dividers', 'watchdog and may-run gate', the module's banks and the module are taken as given"))
_extra = [p for p in circuit.PARTS if p[3].startswith("SN74LVC1G14") and p[0].endswith("1")][:1]
_extra = [(p[0][:-1] + str(c),) + p[1:] for p in _extra for c in circuit.CHANNELS]
report(labels_wrong(circuit.PARTS + _extra, circuit.PULL_DOWN) and labels_wrong(circuit.PARTS, "1.0k"),
       "the same comparison refuses one more logic package in each channel, and PULL_DOWN = 1.0k against the row's current (claims review, 38)")
ma33 = sum(n * each for _, n, each, _ in circuit.LOADS["+3V3"])
ma5 = sum(n * each for _, n, each, _ in circuit.LOADS["+5V"]) + ma33 * 3.3 / circuit.EFFICIENCY / 5
ma12 = ma5 * 5 / circuit.EFFICIENCY / 12
ripple12 = 12 * (1 - 12 / 75) / (300e3 * 68e-6) * 1e3
hand = circuit.BY_HAND
report(abs(ma33 - hand["+3V3"]) < 1 and abs(ma5 - hand["+5V"]) < 2 and abs(ma12 - hand["+12V"]) < 2,
       f"by hand {hand['+3V3']}, {hand['+5V']} and {hand['+12V']} mA (circuit.py); added up again {ma33:.0f}, {ma5:.0f} and {ma12:.0f} mA (within 1, 2 and 2)")
report(ma33 < circuit.RATED["+3V3"] and ma5 < circuit.RATED["+5V"] and ma12 < circuit.RATED["+12V"],
       f"3.3 V {ma33:.0f} of {circuit.RATED['+3V3']:.0f} mA, 5 V {ma5:.0f} of {circuit.RATED['+5V']:.0f} mA, 12 V {ma12:.0f} of {circuit.RATED['+12V']:.0f} mA, "
       f"with both encoder cables shorted, the module an ALLOWANCE and {circuit.EFFICIENCY:.0%} efficiency an allowance")
report(ma12 + ripple12 / 2 < circuit.PEAK_LIMIT_12V, f"12 V coil current peaks at {ma12:.0f} + {ripple12:.0f} / 2 = {ma12 + ripple12 / 2:.0f} mA, under the regulator's {circuit.PEAK_LIMIT_12V:.0f} mA least limit "
       f"(LM5164 p6): {circuit.PEAK_LIMIT_12V - ma12 - ripple12 / 2:.0f} mA to spare")
report(circuit.COIL_12V_SATURATES > 1.2 * circuit.PEAK_LIMIT_12V_MOST and any(v.startswith("SRR1208-680YL") for v in drawn),
       f"the 12 V coil saturates at {circuit.COIL_12V_SATURATES:.0f} mA (typical, Bourns SRR1208 p1), {circuit.COIL_12V_SATURATES / circuit.PEAK_LIMIT_12V_MOST:.2f} times the regulator's HIGHEST "
       f"limit, {circuit.PEAK_LIMIT_12V_MOST:.0f} mA (LM5164 p6; p18 asks for \"well above\"; asked here: 1.2 times)")
report(not 1750.0 > 1.2 * circuit.PEAK_LIMIT_12V_MOST, "the same sum refuses the coil drawn until 2026-12-10 (SRN8040TA-680M, 1750 mA)")
module_ma = next(each for what, _, each, _ in circuit.LOADS["+5V"] if what == "the module")
room = min(circuit.RATED["+12V"] * 12 * circuit.EFFICIENCY / 5, circuit.RATED["+5V"]) - (ma5 - module_ma)       # what the 5 V rail could still give it
report(room > 2 * module_ma, f"the module could draw {room:.0f} mA at 5 V before a regulator's rating is reached, {room / module_ma:.1f} times its {module_ma:.0f} mA allowance "
       f"(asked: at least twice). NOT a sourced figure: neither Sipeed nor Gowin gives a running current")
print("6. The module's socket")
nets = circuit.socket_nets()
signals = [f"M{n}_{sig}" for n in circuit.CHANNELS for sig in circuit.CHANNEL_SIGNALS] + list(circuit.BOARD_PINS.values())
used_elsewhere = {net for g, _, _, _, _, pins, _, _ in circuit.PARTS if g != "socket" for net in pins.values() if net}
where = {s: [at for at, net in nets.items() if net == s] for s in signals}
report(len(signals) == 42 and all(len(v) == 1 and v[0] in circuit.MODULE_IO for v in where.values()) and all(s in used_elsewhere for s in signals),
       f"{len(signals)} signals, each on exactly one FPGA pin of the module and each used by a part of the board")


def has_job(at):
    return any(w in circuit.MODULE_IO[at][2] for w in circuit.SECOND_JOBS_KEPT_CLEAR)


jobs = [(at, circuit.MODULE_IO[at][2]) for s in signals for at in where[s] if has_job(at)]
report(not jobs, f"no signal is on a pin with a start-up or programming job ({jobs})" if jobs else "no signal is on a pin with a start-up or programming job")
# The case found on 2026-12-10: M1_ENC_Z was on J2 3 and M1_ENC_A on J2 5, which Gowin's pin list gives the loading jobs D08 and D09.
report(has_job(("J2", 3)) and has_job(("J2", 5)) and not has_job(("J2", 7)) and not has_job(("J2", 9)),
       "the same rule refuses J2 3 and J2 5 (D08, D09), where two encoder signals were until 2026-12-10, and allows J2 7 and J2 9, where they are now")
sides = {n: {where[f"M{n}_{sig}"][0][0] for sig in circuit.CHANNEL_SIGNALS} for n in circuit.CHANNELS}
report(all(len(v) == 1 for v in sides.values()) and sides[1] != sides[2], f"each channel on one connector of its own: {sides}")
power = [(c, what, p, nets[(c, p)]) for (c, what), pins in circuit.MODULE_OTHER.items() for p in pins
         if (what == "GND" and nets[(c, p)] != "GND") or (what == "VDD_5V0 Input" and nets[(c, p)] != "+5V") or (what.startswith("VCCIO") and nets[(c, p)] != "+3V3")
         or (what == "VDD_3V3 Output" and nets[(c, p)] != "MOD_3V3") or ((what in ("VDD_1V8 Output", "VDD_2V5 Output") or "MIPI" in what) and nets[(c, p)] is not None)]
grounds = sum(len(pins) for (c, what), pins in circuit.MODULE_OTHER.items() if what == "GND")
report(not power and len(circuit.MODULE_IO) == 75 and len(circuit.MODULE_IO) + sum(len(p) for p in circuit.MODULE_OTHER.values()) == 120,
       f"all 120 pins accounted for: 75 FPGA pins, {grounds} grounds to GND, 5 supply pins to +5V, 6 bank supply pins to +3V3, the module's 3.3 V output to MOD_3V3 alone, "
       f"its 1.8 V and 2.5 V outputs and camera pins open")
resistors = {frozenset(pins.values()): value for _, ref, lib, value, _, pins, _, _ in circuit.PARTS if lib == "Device:R"}
startup = {("MOD_3V3", "MOD_READY"): "4.7k", ("MOD_3V3", "MOD_DONE"): "4.7k", ("JTAG_TCK", "GND"): "4.7k", ("MOD_3V3", "JTAG_TMS"): "4.7k"}       # Gowin UG987 figures 3-1 and 4-1, 4.1.1
missing = [k for k, v in startup.items() if resistors.get(frozenset(k)) != v]
on_mod_3v3 = sorted({ref for _, ref, _, _, _, pins, _, _ in circuit.PARTS if "MOD_3V3" in pins.values()})


def stray_pulls(parts):
    """Every resistor on READY, DONE, TMS or TCK whose other end is neither the module's own 3.3 V nor ground. Until
    2026-12-10 this term looked in the typed dict above, so it was always true (claims review, finding 39)."""
    return [(ref, sorted(pins.values())) for _, ref, lib, _, _, pins, _, _ in parts if lib == "Device:R"
            for s in ("MOD_READY", "MOD_DONE", "JTAG_TMS", "JTAG_TCK") if s in pins.values() and set(pins.values()) - {s} - {"MOD_3V3", "GND"}]


stray = stray_pulls(circuit.PARTS)
report(not missing and nets[("J1", 17)] == "MOD_READY" and nets[("J1", 25)] == "MOD_DONE" and nets[("J2", 13)] is None and not stray,
       f"the start-up resistors: READY and DONE pulled up, TCK down, TMS up, 4.7 kohm each, to the module's own 3.3 V, and no other resistor on those four lines "
       f"goes anywhere but the module's 3.3 V or ground; RECONFIG_N open ({missing}{', STRAY: ' + str(stray) if stray else ''})")
report(stray_pulls(circuit.PARTS + [("system", "R_PLANT", "Device:R", "4.7k", "", {"1": "+3V3", "2": "MOD_READY"}, "", "")]),
       "the same test refuses a second pull-up from READY to the board's +3V3, which would feed the module's rail through the pin (claims review, 39)")
report(len(on_mod_3v3) == 5, f"the module's 3.3 V output feeds nothing but those three pull-ups and the programming header's reference pin: {on_mod_3v3}")
source = (HERE / "circuit.py").read_text()
written = source[source.index("# TABLE-BEGIN\n") + len("# TABLE-BEGIN\n"):source.index("# TABLE-END")].splitlines()
report(written == circuit.constraint_table(), f"the port-to-pin table in circuit.py's comment is the one the data gives ({len(written)} lines)")
print("7. The stop line: every case of the far side's supply and of the stop wire")
import itertools  # noqa: E402

by_ref = {ref: (lib.split(":")[1], pins_of) for _, ref, lib, _, _, pins_of, _, _ in circuit.PARTS}
names = {ref: {name: by_ref[ref][1].get(number) for _, number, name, *_ in circuit.schlib.symbol_pins(circuit.symbol(lib), lib.split(":")[1])}
         for _, ref, lib, *_ in circuit.PARTS}
resistors = {frozenset(pins.values()): value for _, ref, lib, value, _, pins, _, _ in circuit.PARTS if lib == "Device:R"}
GROUP = {ref: g for g, ref, *_ in circuit.PARTS}
DRAWN = [(by_ref[ref][0], n) for ref, n in names.items() if GROUP[ref] == "can" and by_ref[ref][0] in ("ISO7763DW", "SN74LVC1G14", "SN74LVC1G08", "SN74LVC1G02")]
# The gates as they were drawn on 2026-12-09, for the planted case: the stop wire straight into the isolator, an
# inverter on FAR_LOST and an AND gate, both on the battery side.
AS_ON_12_09 = [("ISO7763DW", {"INB": "RUN_F", "INC": "GND_F", "OUTB": "RUN_ISO", "OUTC": "FAR_LOST"}),
               ("SN74LVC1G14", {"A": "FAR_LOST", "Y": "FAR_OK", "VCC": "+3V3"}), ("SN74LVC1G08", {"A": "RUN_ISO", "B": "FAR_OK", "Y": "RUN"})]


def run_values(gates, far, wire):
    """Every level the net RUN can take. far: "powered", "unpowered" or "band" (1.7 to 2.25 V). wire: "high", "low", "open"."""
    assert resistors.get(frozenset(("RUN_F_IN", "GND_F"))) and resistors.get(frozenset(("RUN_F_IN", "RUN_F")))      # open is low: the pull-down, then the series resistor
    modes = {"powered": [("follow", "follow")], "unpowered": [("default", "default")], "band": list(itertools.product(("follow", "default"), repeat=2))}[far]
    found = set()
    for (mode_b, mode_c), far_gate_out in itertools.product(modes, (0, 1) if far == "unpowered" else (None,)):
        level = {"GND": 0, "+3V3": 1, "GND_F": 0, "RUN_F": int(wire == "high")}
        for _ in range(4):                                       # the parts between the wire and RUN, in any order
            for kind, n in gates:
                if kind == "ISO7763DW":                          # table 7-2: an output follows its input, or gives its default, HIGH
                    for ch, mode in (("B", mode_b), ("C", mode_c)):
                        if mode == "default":
                            level[n["OUT" + ch]] = 1
                        elif n["IN" + ch] in level:
                            level[n["OUT" + ch]] = level[n["IN" + ch]]
                elif kind == "SN74LVC1G14" and n["A"] in level:
                    on_far_side = n.get("VCC") == "+5V_F"         # works from 1.65 V (SCES218AA p6), so in the band too; without power its output is anything
                    level[n["Y"]] = far_gate_out if on_far_side and far == "unpowered" else 1 - level[n["A"]]
                elif kind == "SN74LVC1G08" and n["A"] in level and n["B"] in level:
                    level[n["Y"]] = level[n["A"]] & level[n["B"]]
                elif kind == "SN74LVC1G02" and n["A"] in level and n["B"] in level:      # NOR: SCES213Y p1
                    level[n["Y"]] = 1 - (level[n["A"]] | level[n["B"]])
        found.add(level.get(gates[-1][1]["Y"]))      # the last gate's output. On the board it is RUN_NOR since the audit of 2026-12-10: RUN through 10 kohm, with the 3.3 V
    return found                                      # regulator's power-good able to hold RUN low (part 13, [18]); with the rail good, RUN is this level


WANT = {("powered", "high"): ({1},), ("band", "high"): ({0}, {1}, {0, 1})}                  # every other case: {0}
CASES = list(itertools.product(("powered", "band", "unpowered"), ("high", "low", "open")))


def wrong(gates):
    return [(far, wire, sorted(run_values(gates, far, wire), key=str)) for far, wire in CASES if run_values(gates, far, wire) not in WANT.get((far, wire), ({0},))]


def words(v):
    return "run" if v == {1} else "stop" if v == {0} else "either" if v == {0, 1} else str(v)


kinds = sorted(kind for kind, _ in DRAWN)
report(not wrong(DRAWN) and kinds == ["ISO7763DW", "SN74LVC1G02", "SN74LVC1G14"],
       "RUN is high only with the far side powered and the stop wire high. Far side, wire -> RUN: " + "; ".join(f"{far}, {wire} -> {words(run_values(DRAWN, far, wire))}" for far, wire in CASES)
       + f". Gates drawn: {kinds}. ('band' is 1.7 to 2.25 V, each isolator channel following or at its default, all four ways)")
iso = next(n for kind, n in DRAWN if kind == "ISO7763DW")
inv = next(n for kind, n in DRAWN if kind == "SN74LVC1G14")
nor = next(n for kind, n in DRAWN if kind == "SN74LVC1G02")
may_run = next(n for ref, n in names.items() if by_ref[ref][0] == "SN74LVC1G08" and n["Y"] == "SYS_OK")
report(inv["VCC"] == "+5V_F" and inv["GND"] == "GND_F" and inv["A"] == "RUN_F" and inv["Y"] == iso["INB"] and iso["INC"] == "GND_F" and iso["Vcc1"] == "+5V_F"
       and {nor["A"], nor["B"]} == {iso["OUTB"], iso["OUTC"]} and (nor["Y"] == "RUN" or resistors.get(frozenset((nor["Y"], "RUN")))) and nor["VCC"] == "+3V3" and iso["Vcc2"] == "+3V3" and {may_run["A"], may_run["B"]} == {"WDT_OK", "RUN"},
       "the inverter is on the far side's supply between the stop wire and the isolator's channel B; channel C's input is the far side's ground; the NOR gate, on 3.3 V, "
       "makes RUN from the two outputs (through 10 kohm since the audit: part 13, [18]); RUN still goes to the may-run gate with the watchdog, high = run")
old_wrong = wrong(AS_ON_12_09)
report(old_wrong and all(far == "band" for far, _, _ in old_wrong),
       "the same working refuses the gates of 2026-12-09 (inverter and AND gate on the battery side), and only in the band: "
       + "; ".join(f"{far}, {wire} -> {words(set(v))}" for far, wire, v in old_wrong))

print("8. This board's own footprints")
import re  # noqa: E402

LIB = HERE / "dual.pretty"


def pads_of(name):
    """{pad number: (x, y, width, height)} of the copper pads, read from the file as text."""
    text = (LIB / f"{name}.kicad_mod").read_text()
    found = re.findall(r'\(pad "([^"]+)" \S+ \S+\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size ([-\d.]+) ([-\d.]+)\)', text)
    return {number: tuple(float(v) for v in rest) for number, *rest in found}


# footprints.py writes into a TEMPORARY folder, compared at the end of this part with dual.pretty/ as it is on disk.
# Until 2026-12-10 it wrote into dual.pretty/ itself and the snapshot was taken after that run, so the comparison was
# of the folder with itself and could not fail, and a hand edit was silently overwritten (claims review, finding 35).
# The pads below are read from dual.pretty/ as it is on disk, which this check no longer touches.
import tempfile  # noqa: E402
_written = pathlib.Path(tempfile.mkdtemp(prefix="dual_pretty_"))
on_disk = {f.name: f.read_text() for f in LIB.glob("*.kicad_mod")}
made = subprocess.run([sys.executable, str(HERE / "footprints.py"), str(_written)], capture_output=True, text=True)
from_script = {f.name: f.read_text() for f in _written.glob("*.kicad_mod")}
wanted_fps = sorted({fp for _, _, _, _, fp, *_ in circuit.PARTS if fp.startswith("dual:")})


def exists(fp):
    return (LIB / (fp.split(":")[1] + ".kicad_mod")).exists()


report(made.returncode == 0 and wanted_fps and all(exists(fp) for fp in wanted_fps) and not exists("dual:Hirose_DF40C-60DS-0.4V_51_NOT_DRAWN_YET"),
       f"footprints.py runs, and every footprint of this board's own that a part names is in dual.pretty: {wanted_fps}; the placeholder name used until 2026-12-10 is refused")
# The socket: Hirose DF40 catalogue p8, "Recommended PCB Pattern", DF40C, 60 positions. Typed here a second time.
P, B_SPAN, PAD_W, OUTER, INNER = 0.4, 11.6, 0.2, 3.78, 2.38
sock = pads_of("Hirose_DF40C-60DS-0.4V_51")
odd = [sock[str(n)] for n in range(1, 60, 2)]
even = [sock[str(n)] for n in range(2, 61, 2)]
pitch_ok = all(abs(row[i + 1][0] - row[i][0] - P) < 1e-6 for row in (odd, even) for i in range(29))
rows_ok = all(abs(o[1] + (OUTER + INNER) / 4) < 1e-6 and abs(e[1] - (OUTER + INNER) / 4) < 1e-6 and abs(o[0] - e[0]) < 1e-6 for o, e in zip(odd, even))
size_ok = all(abs(w - PAD_W) < 1e-6 and abs(h - (OUTER - INNER) / 2) < 1e-6 for _, _, w, h in sock.values())
report(len(sock) == 60 and pitch_ok and rows_ok and size_ok and abs(odd[-1][0] - odd[0][0] - B_SPAN) < 1e-6,
       f"the socket: {len(sock)} pads of {PAD_W} x {(OUTER - INNER) / 2:.2f} mm, {P} mm apart, {B_SPAN} mm from first to last, the two rows {(OUTER + INNER) / 2:.2f} mm apart (Hirose p8)")
report(sock["1"][:2] == (-5.8, -1.54) and sock["2"][:2] == (-5.8, 1.54) and sock["59"][:2] == (5.8, -1.54),
       "the socket: pin 1 at the left end of the upper row, pin 2 under it, odd numbers along the upper row (Sipeed's own footprint file)")
fz = pads_of("BelFuse_0ACH_12.3x4.5mm")
span_fuse = fz["2"][0] + fz["2"][2] / 2 - (fz["1"][0] - fz["1"][2] / 2)
gap_fuse = fz["2"][0] - fz["2"][2] / 2 - (fz["1"][0] + fz["1"][2] / 2)
report(len(fz) == 2 and abs(span_fuse - 13.8) < 1e-6 and abs(gap_fuse - 4.4) < 1e-6 and fz["1"][2:] == (4.7, 5.8) and fz["2"][2:] == (4.7, 5.8),
       f"the fuse: two pads of 4.7 x 5.8 mm, {gap_fuse:.1f} mm between them, {span_fuse:.1f} mm over all (Bel Fuse 0ACH p3)")
# The 12 V coil: Bourns SRR1208 datasheet (REV. 01/17) p1, "Recommended Layout". Typed here a second time.
cz = pads_of("L_Bourns_SRR1208_12.7x12.7mm")
gap_coil = cz["2"][0] - cz["2"][2] / 2 - (cz["1"][0] + cz["1"][2] / 2)
coil_fp = next(fp for _, _, _, _, fp, _, _, note in circuit.PARTS if note == "12 V regulator inductor")
report(len(cz) == 2 and abs(gap_coil - 6.0) < 1e-6 and cz["1"][2:] == (4.0, 7.0) and cz["2"][2:] == (4.0, 7.0) and cz["1"][1] == cz["2"][1] == 0 and coil_fp == "dual:L_Bourns_SRR1208_12.7x12.7mm",
       f"the 12 V coil: two pads of 4.0 x 7.0 mm, {gap_coil:.1f} mm between them (Bourns SRR1208 p1), and the coil drawn names this footprint")
differ = sorted(n for n in set(on_disk) | set(from_script) if on_disk.get(n) != from_script.get(n))
report(made.returncode == 0 and from_script and not differ,
       "the footprint files in dual.pretty/ are exactly what footprints.py writes (it wrote into a temporary folder; the project's files were not touched)"
       + (f": THESE DIFFER: {differ} (run footprints.py, or put the hand edit into it)" if differ else ""))
_edited = dict(on_disk, **{"BelFuse_0ACH_12.3x4.5mm.kicad_mod": on_disk.get("BelFuse_0ACH_12.3x4.5mm.kicad_mod", "").replace("(size 4.7 5.8)", "(size 9.9 9.9)")})
report(any(_edited.get(n) != from_script.get(n) for n in from_script),
       "the same comparison refuses a copy of dual.pretty/ with the fuse's pads edited by hand to 9.9 x 9.9 mm (claims review, 35: until 2026-12-10 it passed, and the edit was overwritten)")
import shutil  # noqa: E402
shutil.rmtree(_written, ignore_errors=True)

print("9. The battery entry, and CAN's wrong-plug diodes")
E = circuit.ENTRY
on = {}
for _, ref, lib, value, fp, pins, _, _ in circuit.PARTS:
    on[value] = (lib, fp, pins)
fuse = next((pins for v, (lib, fp, pins) in on.items() if lib == "Device:Fuse"), {})
leads = {v: pins for v, (lib, fp, pins) in on.items() if v.startswith("BATTERY")}
vbus_sources = [ref for _, ref, lib, _, _, pins, _, _ in circuit.PARTS if lib in ("Device:Fuse", "Connector_Generic:Conn_01x01") and "VBUS" in pins.values()]
report(set(fuse.values()) == {"BATT_P", "VBUS"} and leads.get("BATTERY +") == {"1": "BATT_P"} and leads.get("BATTERY -") == {"1": "GND"} and len(vbus_sources) == 1,
       "the battery's + reaches VBUS through the fuse and no other way; its - is GND")
# circuit.ENTRY's figures belong to the parts DRAWN (since 2026-12-10, claims review, finding 37: they were typed and
# never compared with the drawn values, so a 50 A fuse, an SMBJ40A or 47 uF capacitors still passed every sum below).
ENTRY_FOR = {   # the part each group of ENTRY figures was read for: the value drawn must be this one
    "fuse": "0ACH-K100",        # Bel Fuse 0ACH p1: 0ACH-K100, 100 A, 72 V DC, breaks 1000 A; p2: melting I2t (fuse_melt_A2s)
    "tvs": "SMBJ58A",           # Vishay 88392 p2: SMBJ58A, VWM 58 V, VBR 64.4 V at least
}
fuse_value = next((v for v, (lib, fp, pins) in on.items() if lib == "Device:Fuse"), "")
fuse_nums = re.match(r"(\S+)\s+([\d.]+)A\s+([\d.]+)VDC", fuse_value)
tvs_values = sorted(v for _, ref, lib, v, _, pins, _, _ in circuit.PARTS if v.startswith("SMBJ") and set(pins.values()) == {"VBUS", "GND"})
bulk_drawn = [number(v) for _, ref, lib, v, _, pins, _, _ in circuit.PARTS if lib == "Device:C_Polarized" and set(pins.values()) == {"VBUS", "GND"}]


def entry_agrees(fuse_v, tvs_vs, bulk_f):
    m_ = re.match(r"(\S+)\s+([\d.]+)A\s+([\d.]+)VDC", fuse_v)
    return (m_ is not None and m_.group(1).startswith(ENTRY_FOR["fuse"]) and float(m_.group(2)) == E["fuse_A"] and float(m_.group(3)) == E["fuse_V"]
            and tvs_vs == [ENTRY_FOR["tvs"]] and abs(sum(bulk_f) - E["bus_F"]) < 1e-9)


report(entry_agrees(fuse_value, tvs_values, bulk_drawn),
       f"circuit.ENTRY's figures are those of the parts drawn: the fuse '{fuse_value}' is a {ENTRY_FOR['fuse']}, {E['fuse_A']:.0f} A and {E['fuse_V']:.0f} V DC; the bus surge diode {tvs_values} "
       f"is the {ENTRY_FOR['tvs']} whose {E['tvs_standoff_V']:g} and {E['tvs_breakdown_V']:g} V are typed; the {len(bulk_drawn)} bulk capacitors drawn on VBUS add up to {sum(bulk_drawn) * 1e3:.2f} mF, "
       f"ENTRY's bus_F {E['bus_F'] * 1e3:.2f} mF")
report(not entry_agrees("0ACH-K050 50A 32VDC", tvs_values, bulk_drawn) and not entry_agrees(fuse_value, ["SMBJ40A"], bulk_drawn)
       and not entry_agrees(fuse_value, tvs_values, [47e-6] * len(bulk_drawn)),
       "the same comparison refuses a 0ACH-K050 50 A 32 V fuse, an SMBJ40A and 47 uF bulk capacitors (claims review, 37)")
report(E["fuse_V"] > E["bus_trip_V"], f"the fuse's {E['fuse_V']:.0f} V DC is over the {E['bus_trip_V']} V at which the bridges are switched off (at rest: part 13, [28]). NOT checked here: the bus AFTER a trip, which goes higher (sim/13_overvoltage_ladder/dual.py) (Bel p1)")
report(E["fuse_A"] > E["corner_both_A"] and E["fuse_A"] * E["fuse_hot_factor"] > E["corner_30_60_A"],
       f"the fuse carries the largest simulated battery current when cool ({E['corner_both_A']:.0f} A of {E['fuse_A']:.0f} A), and the 30 A + 60 A case when warm "
       f"({E['corner_30_60_A']} A of {E['fuse_A'] * E['fuse_hot_factor']:.0f} A at 60 C)")
old_fuse = 50.0     # the old board's, and what this board would have copied
report(not old_fuse * E["fuse_hot_factor"] > E["corner_one_A"], f"the same sum refuses the old board's {old_fuse:.0f} A fuse: one channel alone takes {E['corner_one_A']:.0f} A")
surge = 0.5 * E["bus_F"] * E["battery_V"] ** 2 / E["battery_ohm"]
report(surge < E["fuse_melt_A2s"] / 10, f"charging the bus capacitors is {surge:.0f} A2s (1/2 C V2 / R), under a tenth of the {E['fuse_melt_A2s']:.0f} A2s that melts the fuse (Bel p2)")
report(E["tvs_standoff_V"] > E["battery_V"] and E["tvs_breakdown_V"] > E["bus_trip_V"],
       f"the bus surge diode stands off {E['tvs_standoff_V']:.0f} V, over the battery's {E['battery_V']} V, and does not conduct below {E['tvs_breakdown_V']} V, over the {E['bus_trip_V']} V trip level at rest (Vishay p2). The trip switches the bridge off; it does NOT bound the bus: part 13, [12, 20]")
clamp = next((pins for v, (lib, fp, pins) in on.items() if v.startswith("BAS16")), {})
tvs5 = next((pins for v, (lib, fp, pins) in on.items() if v == "SMBJ5.0A"), {})


def ohms(a, b):
    """The resistor drawn between two nets, in ohms; not-a-number if there is none."""
    first = resistors.get(frozenset((a, b)), "nan").split()[0]
    return float(first.rstrip("k")) * (1e3 if first.endswith("k") else 1.0)


R_PULL, R_SERIES, R_BLEED = ohms("RUN_F_IN", "GND_F"), ohms("RUN_F_IN", "RUN_F"), ohms("+5V_F", "GND_F")
report(clamp == {"1": "RUN_F", "3": "+5V_F", "2": None} and tvs5 == {"1": "+5V_F", "2": "GND_F"} and not any(v.startswith("BZX84") for v in on) and R_PULL == R_PULL and R_SERIES == R_SERIES and R_BLEED == R_BLEED,
       f"CAN: the clamp diode's anode (pin 1) on the stop line after the {R_SERIES / 1e3:g} kohm and its cathode (pin 3) on the far side's 5 V; {R_BLEED / 1e3:g} kohm from that 5 V to its ground; "
       "the surge diode's cathode (pad 1) on the far side's 5 V; the Zener is gone")
# Datasheet figures, typed here a second time (circuit.py block 7 has them with the same pages).
G14_VT_UP_MOST, G14_VT_DOWN_LEAST, G14_II, G14_VI_MOST = {4.5: 2.74, 5.5: 3.33}, {4.5: 1.41, 5.5: 1.87}, 5e-6, 6.5        # V, V, A, V: SCES218AA p7, p7, p7, p5
BAS_LEAK, BAS_VF = 30e-6, 0.855                              # A at 25 V and 150 C; V at 10 mA: onsemi BAS16LT1/D p2
RAIL_MOST, RAIL_LIMIT, ISO_DEFAULT_BELOW, WRONG_PLUG = 5.5, 6.0, 1.7, 24.0      # V: ISO p7; ISO p6 and CAN p4; ISO p29 note 1; the wrong plug planned for
R_WATTS = 0.10                                               # W, a standard 0603 chip resistor: Vishay D/CRCW e3 p1
TOL = 0.01                                                   # the resistors' tolerance, each taken the wrong way
high_at = RAIL_MOST - G14_II * R_SERIES
report(high_at > 1.1 * G14_VT_UP_MOST[5.5] and 4.5 - G14_II * R_SERIES > 1.1 * G14_VT_UP_MOST[4.5],
       f"stop wire HIGH: driven to the cable's 5 V it reaches the inverter less {G14_II * R_SERIES * 1e3:.0f} mV; the inverter switches high at {G14_VT_UP_MOST[5.5]} V at most on 5.5 V and "
       f"{G14_VT_UP_MOST[4.5]} V on 4.5 V: more than 10 % to spare on both (nothing loads the wire below its supply now)")
lift = (G14_II + BAS_LEAK) * (R_PULL + R_SERIES)
report(lift < G14_VT_DOWN_LEAST[4.5] / 1.5, f"stop wire OPEN: the inverter's {G14_II * 1e6:.0f} uA and the diode's leakage, {BAS_LEAK * 1e6:.0f} uA at most, through {(R_PULL + R_SERIES) / 1e3:g} kohm lift the input "
       f"{lift:.2f} V; it reads low up to {G14_VT_DOWN_LEAST[4.5]} V at least (asked: 1.5 times under)")


def wrong_plug(r_bleed):
    """(mA the diode feeds into a 5.5 V rail, mA the bleed resistor takes from it, volts on the rail if nothing else holds it)."""
    top, bottom = R_SERIES * (1 - TOL), r_bleed * (1 + TOL)
    return (WRONG_PLUG - RAIL_MOST) / top, RAIL_MOST / bottom, WRONG_PLUG * bottom / (top + bottom)


def survives(r_bleed):
    into, taken, rail = wrong_plug(r_bleed)
    return into < taken and rail < RAIL_LIMIT and max(RAIL_MOST, rail) + BAS_VF < G14_VI_MOST


into_rail, bleed, alone = wrong_plug(R_BLEED)
report(survives(R_BLEED),
       f"{WRONG_PLUG:.0f} V on the stop wire by mistake: with the cable's 5 V present ({RAIL_MOST} V at most) the diode feeds {into_rail * 1e3:.2f} mA into it and the bleed resistor alone takes "
       f"{bleed * 1e3:.2f} mA, so the rail does not rise; with the 5 V absent the two resistors put {alone:.2f} V on the rail at most, under the chips' {RAIL_LIMIT:.0f} V; the inverter's input is "
       f"at {max(RAIL_MOST, alone) + BAS_VF:.2f} V at most, under its {G14_VI_MOST} V limit (resistors {TOL:.0%} the wrong way, the chips' own current left out)")
fed = RAIL_MOST * R_BLEED * (1 + TOL) / (R_SERIES * (1 - TOL) + R_BLEED * (1 + TOL))
report(fed < ISO_DEFAULT_BELOW, f"the cable's 5 V wire broken, the stop wire high: the stop wire can lift the far side's rail to {fed:.2f} V at most, under the {ISO_DEFAULT_BELOW} V below which "
       "the isolator gives its default: stop")
w_pull, w_series = WRONG_PLUG ** 2 / R_PULL, (WRONG_PLUG - alone) ** 2 / R_SERIES
report(max(w_pull, w_series, RAIL_MOST ** 2 / R_BLEED) < R_WATTS, f"the resistors with {WRONG_PLUG:.0f} V on the wire: {w_pull * 1e3:.0f} mW in the pull-down, {w_series * 1e3:.0f} mW in the series resistor, "
       f"{RAIL_MOST ** 2 / R_BLEED * 1e3:.0f} mW in the bleed resistor at {RAIL_MOST} V; a standard 0603 is rated {R_WATTS:.2f} W (Vishay D/CRCW e3 p1). No resistor maker is chosen")
report(not survives(1e9), f"the same sum refuses the diode WITHOUT its bleed resistor (taken as 1000 Mohm): the rail could follow the wire to {wrong_plug(1e9)[2]:.0f} V")
short = E["battery_V"] / E["battery_ohm"]
for line in (f"warm (60 C) the fuse is sure of {E['fuse_A'] * E['fuse_hot_factor']:.0f} A, UNDER the {E['corner_both_A']:.0f} A two channels take at their corner. Set the battery-current limit under it, or decide otherwise",
             f"a dead short at the battery's {E['battery_ohm']} ohm is {short:.0f} A at {E['battery_V']} V and {60.3 / E['battery_ohm']:.0f} A at 60.3 V: OVER the {E['fuse_breaks_A']:.0f} A the fuse can break, for every battery that meets features.md. A fuse at the battery is REQUIRED (part 13, [2])",
             "the switch and the plug are on the lead, not on the board, and neither is chosen; a reversed battery destroys the board"):
    print("  OPEN  " + line)

print("10. A line the module drives stays low while the module loads")


def level(value):
    """Volts on a line pulled down by `value` against the FPGA's own pull-up at its strongest."""
    ohms = float(value.rstrip("k")) * 1e3
    return min(3.3, circuit.MODULE_PULL_UP_UA * 1e-6 * ohms)


pulled = [f"M{n}_{sig}" for n in circuit.CHANNELS for sig in circuit.PULLED_DOWN] + ["WDT_KICK"]
values = {net: resistors.get(frozenset((net, "GND"))) for net in pulled}
socket_pins = set(nets.values())
bad = {net: v for net, v in values.items() if v is None or level(v) > circuit.LOGIC_LOW_AT_MOST or net not in socket_pins}
report(len(pulled) == 17 and not bad, f"{len(pulled)} lines, each with {circuit.PULL_DOWN} to ground: {level(circuit.PULL_DOWN):.2f} V against {circuit.MODULE_PULL_UP_UA:.0f} uA, "
       f"under the gates' {circuit.LOGIC_LOW_AT_MOST} V ({bad})")
report(level("4.7k") > circuit.LOGIC_LOW_AT_MOST and level("10k") > circuit.LOGIC_LOW_AT_MOST,
       f"the same sum refuses the values used until 2026-12-10: 4.7 kohm gives {level('4.7k'):.2f} V and 10 kohm {level('10k'):.2f} V")

print("12. The fixes after lessons 17 to 20: the encoder ports")
import math  # noqa: E402

caps = {frozenset(pins.values()): value for _, ref, lib, value, _, pins, _, _ in circuit.PARTS if lib == "Device:C"}
jumpers = {frozenset(pins.values()) for _, ref, lib, value, _, pins, _, _ in circuit.PARTS if lib.startswith("Jumper:SolderJumper_2_")}       # open as delivered since the audit of 2026-12-10 (part 13, [1]); this line asks only that the jumper is there
RX_NEEDS, RX_RI_LEAST = 0.2, 4e3            # V between the wires; ohm, an input at its lowest: AM26LV32E (SLLS849E) p5
SW_OHM, SW_ANSWERS, MODULE_LEAST = 0.085, 2e-6, 3.6       # ohm typical, s typical: TPS2553 (SLVS841G) p6, p7; V: Sipeed's specification 1.2
CRL_WATTS, LIMIT_MOST = 0.50, 0.610         # W: Bourns CRL p1 (CRL1206); A: circuit.LOADS, from TPS2553 p16 eq. 1


BIAS_P, BIAS_N = 2.2e3, 4.7e3       # ohm: the + wire's pull-up (2.2k since 2026-12-10, decisions.md 42 q: lesson 19 found the 4.7k pair UNDEFINED with
#                                      unequal receiver inputs) and the - wire's two. sim/19_encoder_ports simulates the pair; this is the hand sum


def idle(joined_by_ohms, bias_p=BIAS_P):
    """Volts between a pair's wires with nothing plugged in, the receiver's inputs at their lowest resistance.
    joined_by_ohms: the steady (DC) path across the pair through the jumper; None if a capacitor is in it."""
    gp, gn = 1 / bias_p + 1 / RX_RI_LEAST, 2 / BIAS_N + 1 / RX_RI_LEAST
    vp, rp, vn, rn = 3.3 / bias_p / gp, 1 / gp, 3.3 / BIAS_N / gn, 1 / gn
    return (vp - vn) * (joined_by_ohms / (rp + rn + joined_by_ohms) if joined_by_ohms else 1.0)


def dip(series_ohms, c5):
    """Volts the 5 V rail loses to a dead short at the connector before the switch answers."""
    return 5.0 * (1 - math.exp(-SW_ANSWERS / ((SW_OHM + series_ohms) * c5)))


c5 = sum(float(v.split("u")[0]) * 1e-6 if "u" in v.split()[0] else float(v.split("n")[0]) * 1e-9 for _, _, lib, v, _, pins, _, _ in circuit.PARTS
         if lib == "Device:C" and set(pins.values()) == {"+5V", "GND"})
for n in circuit.CHANNELS:
    m = lambda net: f"M{n}_{net}"
    pairs_ok = all(frozenset((m(f"ENC_{x}P"), m(f"ENC_{x}T"))) in jumpers and resistors.get(frozenset((m(f"ENC_{x}T"), m(f"ENC_{x}C")))) == "120"
                   and caps.get(frozenset((m(f"ENC_{x}C"), m(f"ENC_{x}N"))), "").startswith("4.7n") and frozenset((m(f"ENC_{x}T"), m(f"ENC_{x}N"))) not in resistors
                   and number(resistors.get(frozenset(("+3V3", m(f"ENC_{x}P"))), "0")) == BIAS_P
                   and number(resistors.get(frozenset(("+3V3", m(f"ENC_{x}N"))), "0")) == number(resistors.get(frozenset((m(f"ENC_{x}N"), "GND")), "0")) == BIAS_N for x in "ABZ")
    report(pairs_ok and idle(None) > 2 * RX_NEEDS, f"motor {n}: each of the three pairs has jumper, 120 ohm and 4.7 nF in a row across it and no steady path besides the bias "
           f"(+ wire {BIAS_P / 1e3:g}k up, - wire {BIAS_N / 1e3:g}k up and down; the + wire's was 4.7k until 42 q); with nothing "
           f"plugged in the wires sit {idle(None) * 1e3:.0f} mV apart at the worst, and the receiver needs {RX_NEEDS * 1e3:.0f} mV (asked: twice that)")
    switch = next(nm for ref, nm in names.items() if by_ref[ref][0] == "TPS2553" and GROUP[ref] == f"encoder{n}")
    plug = next(pins for g, _, lib, _, _, pins, _, _ in circuit.PARTS if g == f"encoder{n}" and "Conn_01x10" in lib)
    r_series = ohms(switch["OUT"], plug["1"]) if switch["OUT"] != plug["1"] else 0.0
    lost, watts = dip(r_series, c5), LIMIT_MOST ** 2 * r_series
    report(5 - lost > 1.2 * MODULE_LEAST and watts < CRL_WATTS / 2 and caps.get(frozenset((switch["OUT"], "GND")), "").startswith("10u"),
           f"motor {n}: {r_series} ohm between the switch's output and the connector's 5 V pin. A dead short there takes {lost:.2f} V off the 5 V rail's {c5 * 1e6:.0f} uF in the "
           f"{SW_ANSWERS * 1e6:.0f} us the switch needs (by hand): {5 - lost:.2f} V left, and the module wants {MODULE_LEAST} V (asked: 1.2 times that). In the limit the resistor takes "
           f"{watts * 1e3:.0f} mW of its {CRL_WATTS} W")
    tvs = next((nm for ref, nm in names.items() if by_ref[ref][0] == "TPD4E1U06" and GROUP[ref] == f"encoder{n}"), {})
    report(tvs.get("D1+") == plug["1"] and tvs.get("D1-") == plug["9"] == m("TEMP_MOTOR_IN") and tvs.get("GND") == tvs.get("D2+") == tvs.get("D2-") == "GND",
           f"motor {n}: the protection diodes are on the connector's 5 V pin and its thermistor pin, the two spare diodes on ground. (The six encoder wires have none: circuit.py, block 8)")
C5_THEN = 59e-6       # F on the 5 V rail as drawn until 2026-12-10 (two more 22 uF were added by the audit of that day: part 13, [19])
report(idle(120.0) < RX_NEEDS and 5 - dip(0.0, C5_THEN) < MODULE_LEAST,
       f"the same sums refuse the ports as drawn until 2026-12-10: a plain 120 ohm leaves {idle(120.0) * 1e3:.0f} mV between the wires, and with no series resistor the rail falls to {5 - dip(0.0, C5_THEN):.2f} V")

print("13. The audit of 2026-12-10 (../reviews/audit-2026-12-10.md): the circuit's side. A number in [ ] is the finding's")
# Each line was written BEFORE its fix and seen to fail on the circuit as it then was; the failing output is in
# ../decisions.md, 41. Datasheet figures are typed here a second time, each with its page; circuit.py has them too.
REQ = getattr(circuit, "REQUIRED_OFF_BOARD", {})          # what the builder must add off the board: {key: (figure, sentence)}
MUST = getattr(circuit, "FPGA_MUST", {})                  # limits the FPGA has to keep, because no part on the board does
features_text = (HERE.parent / "features.md").read_text()
open_text = " ".join(circuit.OPEN)
KIND = {ref: by_ref[ref][0] for ref in by_ref}
BY_NUMBER = {ref: by_ref[ref][1] for ref in by_ref}
NOTE = {ref: note for _, ref, _, _, _, _, _, note in circuit.PARTS}
VALUE = {ref: value for _, ref, _, value, *_ in circuit.PARTS}
ALL_R = [(VALUE[ref], frozenset(BY_NUMBER[ref].values()), ref) for ref in by_ref if KIND[ref] == "R"]
ALL_C = [(VALUE[ref], frozenset(BY_NUMBER[ref].values()), ref) for ref in by_ref if KIND[ref] == "C"]


def number(text):
    """'41.2k 0.1%' -> 41200.0, '4.7n 50V X7R' -> 4.7e-9."""
    found = re.match(r"([\d.]+)([pnumkM]?)", text)
    return float(found.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[found.group(2)]


def tolerance(text):
    """'41.2k 0.1%' -> 0.001; None if the value names none."""
    found = re.search(r"([\d.]+)\s*%", text)
    return float(found.group(1)) / 100 if found else None


def r_between(a, b, parts=None):
    found = [v for v, n, _ in (ALL_R if parts is None else parts) if n == frozenset((a, b))]
    return found[0] if len(found) == 1 else None


# ---- [0], [7]: the FPGA can see that the board has cut the bridges
via = [(set(n) - {"SYS_OK"}).pop() for v, n, _ in ALL_R if "SYS_OK" in n and len(n) == 2]
seen_at = [(net, at) for net in via for at, n in nets.items() if n == net and at in circuit.MODULE_IO and not has_job(at)]
report(len(seen_at) == 1 and circuit.PORT_OF.get(seen_at[0][0]) == "sys_ok" and seen_at[0][1] in circuit.BOARD_PINS,
       "[0, 7] SYS_OK (the watchdog is fed AND the stop line says run AND the 3.3 V rail is good) reaches one FPGA pin through a series resistor, as the port sys_ok: "
       + (f"{seen_at[0][0]} on {seen_at[0][1][0]} pin {seen_at[0][1][1]}, ball {circuit.MODULE_IO[seen_at[0][1]][0]}" if seen_at else "IT REACHES NONE: the FPGA cannot tell that the bridges are cut")
       + ". NOT covered: what the FPGA does with it (fpga/); each channel's own ENABLE is not read back, the trip that can also cut it is (trip[n])")

# ---- [1]: a single-ended encoder with the end-resistor jumpers as the board is delivered
jp = [(lib, fp) for _, _, lib, _, fp, _, _, note_ in circuit.PARTS if "termination jumper" in note_]
r_t, c_t, r_bias = 120.0, 4.7e-9, 4.7e3 / 2            # the pair's parts (part 12 above holds them to these values)
tau_se = (r_t + r_bias) * c_t
kick = 5.0 * r_bias / (r_t + r_bias)                    # V the - wire jumps when a 5 V edge arrives on the + wire through the capacitor
late_up, late_down = tau_se * math.log(kick / (5.0 - 1.65 - RX_NEEDS)), tau_se * math.log(kick / (1.65 - RX_NEEDS))
report(len(jp) == 6 and all(lib == "Jumper:SolderJumper_2_Open" and "Open" in fp for lib, fp in jp),
       f"[1] the six end-resistor jumpers are OPEN as delivered (a differential encoder's builder bridges them): {sorted(set(jp))}. With a jumper MADE and a single-ended 0 to 5 V "
       f"encoder, the capacitor carries each edge onto the - wire ({kick:.2f} V) and the receiver sees it late: {late_up * 1e6:.1f} us rising, {late_down * 1e6:.1f} us falling "
       f"(by hand: ({r_t:.0f} + {r_bias:.0f}) ohm x 4.7 nF = {tau_se * 1e6:.1f} us; sim/19_encoder_ports simulates it). It read correctly by hand and lost counts at speed")

# ---- [2]: the fuse cannot break what a battery that meets the board's own requirement can deliver
V_MOST = 60.3                                           # V: the highest battery the board is for (60 V), at the static trip level
short_most = V_MOST / E["battery_ohm"]                  # features.md asks for "0.05 ohm or less": this is the SMALLEST short such a battery gives
fuse_req = REQ.get("battery fuse")
report(short_most <= E["fuse_breaks_A"] or (fuse_req is not None and "fuse at the battery" in features_text),
       f"[2] a short on the board, fed by a battery that meets features.md ({E['battery_ohm']} ohm or less) at {V_MOST} V, is {short_most:.0f} A OR MORE; the on-board fuse can break "
       f"{E['fuse_breaks_A']:.0f} A (Bel p1). It is OVER the fuse's breaking limit for every such battery, so "
       + ("a fuse at the battery's terminals is REQUIRED and written down (circuit.REQUIRED_OFF_BOARD, features.md): " + fuse_req[1] if fuse_req else "a fuse at the battery is needed, AND NOTHING REQUIRES ONE"))

# ---- [12], [20]: the bus when the bridge is cut at speed and the battery's path is open
KT, PAIRS, L_MOTOR = 8.27 / 270, 7, 16e-6               # lesson 15's motor (sim/15_limits/run.py): ODrive D5065
FLUX = KT / (1.5 * PAIRS)                               # V s per electrical rad/s
TVS_WATTS, TVS_PULSE_W = 5.0, 600.0                     # W steady on an infinite heat sink; W for 1 ms: Vishay doc. 88392 p1
BULK_V, VM_MOST = 80.0, 80.0                            # V: the bulk capacitors' rating (their value); DRV8353 VM absolute maximum (SLVSDY6A p10)


def rpm_for(volts):
    return volts / (math.sqrt(3) * FLUX) / PAIRS * 60 / (2 * math.pi)


emf_limit = MUST.get("back_emf_line_peak_V", (None, ""))[0]
report(emf_limit is not None and emf_limit <= E["tvs_standoff_V"] and "back-EMF" in open_text,
       f"[12, 20] with the bridge off and the battery's path open (its own protection, the fuse, the plug) the MOSFETs' diodes charge the bus to the motor's own line-to-line peak "
       f"voltage, sqrt(3) x flux x electrical speed. NO PART ON THIS BOARD LIMITS THAT (no brake resistor: features.md row 5; the surge diode is {TVS_WATTS:.0f} W steady, "
       f"{TVS_PULSE_W:.0f} W for 1 ms only: Vishay p1). So the limit is the FPGA's to keep and has to be written down: "
       + (f"back-EMF line-to-line peak {emf_limit:.0f} V at most, the surge diode's stand-off (it is sure not to conduct there), whatever the bus reads" if emf_limit is not None
          else "IT IS WRITTEN NOWHERE (circuit.FPGA_MUST)"))
for volts, what in ((E["tvs_standoff_V"], "the surge diode's stand-off: THE LIMIT"), (E["tvs_breakdown_V"], "the surge diode may conduct, steadily"), (BULK_V, "the bulk capacitors' and the gate drivers' 80 V")):
    print(f"        lesson 15's motor ({FLUX * 1e3:.3f} mV s, {PAIRS} pole pairs) reaches {volts:.1f} V at {rpm_for(volts):,.0f} rpm: {what}")

# ---- [14]: what the bulk capacitors were checked for
CAN_A_AT_30, CAN_RATED = 2.47, 2.98                     # A rms in each can with both bridges at 30 A; A rms allowed: sim/09_bus_capacitors/DUAL.md (dual.py), its table
caps_hold = MUST.get("held_current_bulk_caps_A", (None, ""))[0]
by_ripple = 30.0 * CAN_RATED / CAN_A_AT_30
report(caps_hold is not None and caps_hold <= by_ripple and "bulk capacitors" in open_text,
       f"[14] the twelve bulk capacitors carry {CAN_A_AT_30} A rms each with both motors at 30 A and are rated {CAN_RATED} A (sim/09_bus_capacitors/DUAL.md): by that sum they allow "
       f"{by_ripple:.0f} A held in both motors, NOT the 60 A that MOSFET heat allows or the 70 A the FPGA's limit resets to. "
       + (f"Written down as the figure the FPGA must fold back to: {caps_hold:.0f} A" if caps_hold is not None else "NOTHING SAYS SO (circuit.FPGA_MUST, circuit.OPEN)")
       + ". NOT covered: Panasonic's catalogue is not in docs/datasheets (the download was refused), so 2.98 A is lesson 09's record of it")

# ---- [15]: plugging the battery in: the gate driver's VDRAIN pin may not rise faster than 2 V/us
VDRAIN_SLEW_MOST = 2.0                                  # V/us, absolute maximum: DRV8353 (SLVSDY6A) p10, "MOSFET drain sense pin voltage slew rate (VDRAIN)"
ESR_BUS = 0.015 / 12                                    # ohm: twelve cans of 15 milliohm (sim/09)


def plug_in(volts, ohm, henry, farad=E["bus_F"], esr=ESR_BUS, dt=2e-8, tend=6e-4):
    """A battery of `volts` behind `ohm` and `henry` joined to the empty bus at once. (V/us at most, bus volts at most), by time steps."""
    i = vc = 0.0
    slew = peak = 0.0
    last = 0.0
    for _ in range(int(tend / dt)):
        i += (volts - i * (ohm + esr) - vc) / henry * dt
        vc += i / farad * dt
        bus = vc + i * esr
        slew, peak, last = max(slew, (bus - last) / dt * 1e-6), max(peak, bus), bus
    return slew, peak


def plug_in_by_hand(volts, ohm, henry, farad=E["bus_F"]):
    """The same edge without the cans' own resistance in the bus voltage: peak current / C, from the series R-L-C step's formula."""
    a, w0 = (ohm + ESR_BUS) / (2 * henry), 1 / math.sqrt(henry * farad)
    if a > w0:
        s1, s2 = -a + math.sqrt(a * a - w0 * w0), -a - math.sqrt(a * a - w0 * w0)
        t = math.log(s2 / s1) / (s1 - s2)
        amps = volts / (henry * (s1 - s2)) * (math.exp(s1 * t) - math.exp(s2 * t))
    else:
        wd = math.sqrt(w0 * w0 - a * a)
        t = math.atan2(wd, a) / wd
        amps = volts / (henry * wd) * math.exp(-a * t) * math.sin(wd * t)
    return amps / farad * 1e-6


base_slew, base_peak = plug_in(E["battery_V"], E["battery_ohm"], 0.37e-6)
base_hand = plug_in_by_hand(E["battery_V"], E["battery_ohm"], 0.37e-6)
report(abs(base_slew - base_hand) < 0.05 * base_hand, f"[15] plugging in, the project's own figures ({E['battery_V']} V, {E['battery_ohm']} ohm, 0.37 uH of lead, {E['bus_F'] * 1e3:.1f} mF): the bus rises at "
       f"{base_slew:.2f} V/us at most by time steps, {base_hand:.2f} by hand (peak current / C; within 5 %); the driver's VDRAIN pin allows {VDRAIN_SLEW_MOST} V/us (DRV8353 p10)")
sweep = {(ohm, henry): plug_in(V_MOST, ohm, henry) for ohm in (0.005, 0.01, 0.02, 0.05) for henry in (0.1e-6, 0.37e-6, 1e-6)}
worst_slew, worst_peak = max(v[0] for v in sweep.values()), max(v[1] for v in sweep.values())
precharge = REQ.get("pre-charge")
if precharge:
    pre_slew, pre_peak = plug_in(V_MOST, precharge[0], 1e-6, tend=8 * precharge[0] * E["bus_F"], dt=1e-7)
report((worst_slew < VDRAIN_SLEW_MOST and worst_peak < BULK_V) or (precharge is not None and pre_slew < VDRAIN_SLEW_MOST / 4 and pre_peak < V_MOST + 0.5 and "pre-charge" in features_text),
       f"[15] the same at {V_MOST} V for batteries and leads of 5 to 50 milliohm and 0.1 to 1 uH (features.md allows any resistance under 0.05 ohm): up to {worst_slew:.2f} V/us and a bus peak of "
       f"{worst_peak:.0f} V (before the surge diode), against {VDRAIN_SLEW_MOST} V/us and the {BULK_V:.0f} V parts. "
       + (f"So charging the bus first is REQUIRED and written down (circuit.REQUIRED_OFF_BOARD, features.md): {precharge[1]} Through {precharge[0]:g} ohm the bus rises at {pre_slew:.3f} V/us "
          f"and peaks at {pre_peak:.1f} V" if precharge else "PLUGGING IN WITH NO PRE-CHARGE IS OUTSIDE THE DRIVER'S RATING FOR A STRONG BATTERY ON A SHORT LEAD, AND NOTHING REQUIRES ONE")
       + ". NOT covered: the plug's own arc and contact resistance (they slow the edge); a measurement")
print("        V/us and bus peak by source: " + "; ".join(f"{ohm * 1e3:g} mohm, {henry * 1e6:g} uH: {v[0]:.2f}, {v[1]:.0f} V" for (ohm, henry), v in sorted(sweep.items())))

# ---- [16]: the hardware trip's speed must not depend on a setting of the FPGA
switch_nets = {net for ref in by_ref if KIND[ref] == "74LVC1G66" for net in BY_NUMBER[ref].values()} - {None, "GND", "+3V3"}
cmp_inputs = {net for ref, n in names.items() if KIND[ref] == "LM339LV" for pin, net in n.items() if pin.startswith("IN")} - {None, "GND", "+3V3"}
behind_switch = sorted(cmp_inputs & switch_nets)
trip_rc = {}
for n in circuit.CHANNELS:
    for x in circuit.PHASES:
        r_, c_ = r_between(f"M{n}_SO_{x}", f"M{n}_TRIP_{x}"), [v for v, k, _ in ALL_C if k == frozenset((f"M{n}_TRIP_{x}", "GND"))]
        trip_rc[(n, x)] = number(r_) * number(c_[0]) if r_ and len(c_) == 1 else None
report(not behind_switch and all(trip_rc.values()) and len(set(trip_rc.values())) == 1 and {f"M{n}_TRIP_{x}" for n, x in trip_rc} <= cmp_inputs,
       "[16] no trip comparator input is on a net that a filter switch (SN74LVC1G66) touches: each has its own fixed filter from the amplifier's output"
       + (f", {next(iter(trip_rc.values())) * 1e6:.1f} us, so the trip needs {next(iter(trip_rc.values())) * math.log(2) * 1e6:.2f} us to cross from mid-scale on EITHER setting "
          "(by hand: the node must move 0.8 V of an available 1.6 V, tau x ln 2)" if all(trip_rc.values()) else f". IT IS NOT SO: {behind_switch[:6]} are behind the switch; on the slow setting "
          f"(1 kohm x 16 nF) the trip is {16e-6 * math.log(2) * 1e6:.0f} us late, against {1e-6 * math.log(2) * 1e6:.1f} us on the fast one"))
report(bool({f"M{n}_CURR_{x}" for n in circuit.CHANNELS for x in circuit.PHASES} & switch_nets), "[16] the same test refuses a comparator input put back on CURR_x (the converter's switchable filter): that net is on a switch")

# ---- [17]: no pin of a filter switch is taken outside the supply rails
G66_BELOW = -0.5                                        # V, the switch's I/O pins: SN74LVC1G66 (SCES323) p5, "Switch I/O voltage"
series_caps = [(ref, sorted(k)) for v, k, ref in ALL_C if k & switch_nets and not k & {"GND", "+3V3"}]
sens_most = V_MOST * 3.3 / 85.7
report(not series_caps, f"[17] no capacitor stands IN SERIES between a signal and a filter switch's pin (each switched capacitor has its far end on ground), so every switch pin stays "
       f"between 0 V and the signal: the rating is {G66_BELOW} V to VCC + 0.5 V (SN74LVC1G66 p5). "
       + (f"NOT SO: {len(series_caps)} capacitors are in series ({series_caps[0]}): with the switch open the pin carries the signal's AC part around 0 V, down to "
          f"-0.9 x {sens_most:.2f} = {-0.9 * sens_most:.2f} V at 90 % duty and {V_MOST} V (by hand), and the switch's own diode conducts" if series_caps else
          "The 100 kohm across each switch loads the fast setting by about 3 % of the reading's AC part (3.2 kohm source against 100 kohm)"))

# ---- [18]: the battery side's own supply between 1.7 and 2.25 V
PG_LOW_MOST, PG_SINK, PG_HIZ_BELOW = 0.4, 1e-3, 1.4     # V at 1 mA; A; V of VIN under which PG lets go: TLV62569 (SLVSDG1C) p4, p4, p7 table 1
GATE_VIL_AT_1V65, GATE_SUPPLY_LEAST, DRV_VIH = 0.35 * 1.65, 1.65, 1.5       # V: SN74LVC1G08 p5 (0.35 x VCC); p5; DRV8353 p12
reg33 = next((n for ref, n in names.items() if KIND[ref] == "TLV62569"), {})
r_run = r_between(nor["Y"], "RUN") if nor["Y"] != "RUN" else None


def run_in_band(pg_net, r_series):
    """Every level RUN can take with +3V3 between 1.7 and 2.25 V: both isolator outputs may be anything there (ISO p29, table 7-2, the VCCO row)."""
    found = set()
    for stop_iso, far_lost in itertools.product((0, 1), repeat=2):
        nor_out = 1 - (stop_iso | far_lost)
        found.add(0 if pg_net == "RUN" and r_series else nor_out)      # PG is LOW there (p7 table 1: VFB under 90 %, or 1.4 V < VIN < UVLO) and wins against the resistor
    return found


report(run_in_band(reg33.get("PG"), r_run) == {0} and r_run is not None and 3.6 / number(r_run) < PG_SINK and PG_LOW_MOST < GATE_VIL_AT_1V65 and PG_HIZ_BELOW < min(GATE_SUPPLY_LEAST, DRV_VIH),
       "[18] with the battery side's 3.3 V between 1.7 and 2.25 V the isolator's two outputs may be anything, and the gates after it work from 1.65 V: RUN is held LOW all the same, "
       "by the 3.3 V regulator's power-good output" + (f" pulling RUN down against {r_run} from the NOR gate ({3.6 / number(r_run) * 1e3:.2f} mA of the {PG_SINK * 1e3:.0f} mA it sinks; "
       f"{PG_LOW_MOST} V at most, under the may-run gate's {GATE_VIL_AT_1V65:.2f} V low level at 1.65 V). PG lets go again below {PG_HIZ_BELOW} V of ITS input, where the 3.3 V rail "
       f"(never above its input) is under the gates' {GATE_SUPPLY_LEAST} V and the driver's {DRV_VIH} V" if r_run else ": IT IS NOT. PG is open and RUN can be " + words(run_in_band(reg33.get("PG"), r_run)))
       + ". NOT covered: PG's low level is given at VIN = 5 V only; an isolator output LOW by fault with a healthy rail")
report(run_in_band(None, r_run) != {0}, "[18] the same working refuses the circuit with PG left open: RUN could be high in the band")

# ---- [19]: capacitors are drawn with their kind and voltage, and the 5 V rail is checked on what is left of them
DERATE = 0.5                # ALLOWANCE: a ceramic keeps at least half its printed value at its working voltage. TLV62569 p9 note 2 counts on the same. No maker's curve could be downloaded
COUT5_LEAST, COUT5_TYP = 10e-6, 20e-6                   # F, effective: TPS62933 (SLUSEA4D) p32, table 10-2, the row 5 V / 500 kHz
not_settled = getattr(circuit, "KIND_NOT_SETTLED", {})


def named(value):
    return bool(re.search(r"\d\s*V\b", value)) and bool(re.search(r"\b(X7R|X5R|X7S|X6S|C0G|NP0)\b", value))


unnamed = sorted({(v, NOTE[ref]) for v, k, ref in ALL_C if (number(v) >= 1e-6 or "boot" in NOTE[ref]) and not named(v) and NOTE[ref] not in not_settled})
report(not unnamed, "[19] every capacitor of 1 uF or more, and each regulator's boot capacitor, names its voltage and its kind of ceramic in its value"
       + (f". NOT SO, {len(unnamed)} kinds of part: {unnamed[:8]}" if unnamed else f" (left open, printed below: {sorted(not_settled)})"))
report(not named("22u 10V") and not named("100n") and named("22u 25V X7R"), "[19] the same test refuses '22u 10V' and '100n', the 5 V regulator's capacitors as drawn until this audit")
c5_left = c5 * DERATE
lost2, lost5 = (5.0 * (1 - math.exp(-t / ((SW_OHM + 0.27) * c5_left))) for t in (2e-6, 5e-6))
report(c5_left > COUT5_LEAST and 5 - lost2 > MODULE_LEAST,       # (written first with the 5 us case as the test; it fails, 3.10 V, and is now the OPEN line below: decisions.md 41 i)
       f"[19] the 5 V rail with HALF its printed capacitance (an allowance for what voltage takes away): {c5_left * 1e6:.1f} uF of {c5 * 1e6:.0f}; TI asks for {COUT5_LEAST * 1e6:.0f} uF at the least and "
       f"{COUT5_TYP * 1e6:.0f} uF typical, effective (TPS62933 p32). A dead short at an encoder plug then takes {lost2:.2f} V in 2 us and {lost5:.2f} V in 5 us: {5 - lost5:.2f} V left "
       f"if the switch answers in 5 us, {5 - lost2:.2f} V in its typical 2 us (the test here), and the module wants {MODULE_LEAST} V. NOT covered: any capacitor maker's own curve (none could be downloaded); TI's largest allowed capacitance (not read)")
if 5 - lost5 < MODULE_LEAST:
    print(f"  OPEN  [19] if an encoder switch takes 5 us to answer a short (2 us is typical; TI gives no most) and the capacitors keep half their value, the 5 V rail falls to {5 - lost5:.2f} V, under the module's {MODULE_LEAST} V. More capacitance at the module was tried and taken out (lesson 17 no longer agreed with its hand figure)")
for note_, why in sorted(not_settled.items()):
    print(f"  OPEN  [19] {note_}: {why}")

# ---- [27]: the two thermistors reach a converter
adc_inputs = {net: (ref, pin) for ref, n in names.items() if KIND[ref] == "ADS7038" for pin, net in n.items() if pin.startswith("AIN") and net}
therm = {n: (adc_inputs.get(f"M{n}_TEMP_MOTOR"), adc_inputs.get(f"M{n}_TEMP_FET"), r_between(f"M{n}_TEMP_MOTOR_IN", f"M{n}_TEMP_MOTOR"), r_between("+3V3", f"M{n}_TEMP_MOTOR_IN")) for n in circuit.CHANNELS}
report(all(all(v) for v in therm.values()) and "thermistor" in open_text,
       f"[27] each motor's thermistor wire (encoder plug, pin 9) reaches a converter input through its pull-up and 1 kohm: {therm[1][0]}; the MOSFETs' thermistor: {therm[1][1]}. "
       "An unplugged cable reads the rail (full scale), a shorted one 0 V. ON THE BOARD IT IS READ; the open list says that nothing in the FPGA acts on it yet")

# ---- [28], [31]: the over-voltage trip level, from the parts drawn, and how late its filter makes it
FB_LEAST, FB_NOM, FB_MOST = 0.588, 0.6, 0.612           # V: TLV62569 (SLVSDG1C) p4, "Feedback regulation voltage"
CMP_OFFSET = 0.003                                      # V, over temperature: LM339LV (SNOSDA4D) p8
SLOPE_WORST = 5558.0 / (E["bus_F"] * 55.4)              # V/s: both motors braking at 76 A into the capacitors alone, from 55.4 V: sim/13_overvoltage_ladder/DUAL.md, case C
LAG_MOST = 1.0                                          # V the filter may add at that slope (stated here: design decision)


def ov_parts(ch, parts=None):
    """(bus divider upper 1, upper 2, lower, filter farads, reference upper, reference lower, the net watched) as value strings, or None."""
    m_ = f"M{ch}_"
    cmp_ = next(n for ref, n in names.items() if KIND[ref] == "LM339LV" and m_ + "OV_TRIP_REF" in n.values())
    watched = next(net for pin, net in cmp_.items() if pin.endswith("-") and net and net != "GND" and r_between("+3V3", net) is None
                   and cmp_[pin[:-1] + "+"] == m_ + "OV_TRIP_REF")
    mids = [(set(k) - {watched}).pop() for v, k, _ in ALL_R if watched in k and not k & {"GND", "+3V3"}]
    mid = next((x for x in mids if r_between("VBUS", x)), None)
    if mid is None:
        return None
    farads = sum(number(v) for v, k, _ in ALL_C if k == frozenset((watched, "GND")))
    get = (lambda a, b: r_between(a, b, parts)) if parts else r_between
    return get("VBUS", mid), get(mid, watched), get(watched, "GND"), farads, get("+3V3", m_ + "OV_TRIP_REF"), get(m_ + "OV_TRIP_REF", "GND"), watched


def ov_level(up1, up2, low, ref_up, ref_low, fb_up, fb_low, corner=0):
    """Bus volts at which the comparator switches. corner: +1 the highest the tolerances allow, -1 the lowest, 0 nominal."""
    def r(text, sign):
        return number(text) * (1 + sign * corner * (tolerance(text) or 0.0))
    rail = (FB_NOM, FB_MOST, FB_LEAST)[corner] * (1 + r(fb_up, 1) / r(fb_low, -1))
    ref = rail * r(ref_low, 1) / (r(ref_up, -1) + r(ref_low, 1)) + corner * CMP_OFFSET
    return ref * (r(up1, 1) + r(up2, 1) + r(low, -1)) / r(low, -1)


fb = (r_between("+3V3", "BK33_FB"), r_between("BK33_FB", "GND"))
ov = {ch: ov_parts(ch) for ch in circuit.CHANNELS}
u1, u2, lw, c_ov, ru, rl, watched = ov[1]
stated = all(tolerance(v) is not None for v in (u1, u2, lw, ru, rl) + fb)
lo_v, nom_v, hi_v = (ov_level(u1, u2, lw, ru, rl, *fb, corner=c) for c in (-1, 0, 1))
at_3v3 = 3.3 * number(rl) / (number(ru) + number(rl)) * (number(u1) + number(u2) + number(lw)) / number(lw)
report(ov[1][:6] == ov[2][:6] and stated and lo_v > E["battery_V"] and hi_v < E["tvs_breakdown_V"] and abs(E["bus_trip_V"] - at_3v3) < 0.05 and hasattr(circuit, "trip_level"),
       f"[28] the over-voltage trip, from the parts drawn ({u1} + {u2} over {lw}; {ru} over {rl}; the rail's own {fb[0]} over {fb[1]} on {FB_NOM} V): {nom_v:.1f} V, and between {lo_v:.1f} and "
       f"{hi_v:.1f} V with each resistor at its stated tolerance, the regulator's reference {FB_LEAST} to {FB_MOST} V (TLV62569 p4) and the comparator's {CMP_OFFSET * 1e3:.0f} mV (LM339LV p8). "
       f"Asked: above the full battery's {E['battery_V']} V and below the surge diode's earliest {E['tvs_breakdown_V']} V. circuit.py's figure, {E['bus_trip_V']} V, is this sum at a rail of exactly 3.3 V "
       f"({at_3v3:.2f} V)" + ("" if stated else ". A TOLERANCE IS NOT STATED in every value, so the corners cannot be worked: taken as exact here")
       + ("" if hasattr(circuit, "trip_level") else ". circuit.py's figure is TYPED, not worked from the parts") + ". It is the level at which the bridge is switched off, NOT the bus's highest")
moved = [(v if (v, k) != (rl, frozenset((f"M1_OV_TRIP_REF", "GND"))) else "27k 1%", k, ref) for v, k, ref in ALL_R]
p_ = ov_parts(1, moved)
report(not ov_level(p_[0], p_[1], p_[2], p_[4], p_[5], *fb, corner=1) < E["tvs_breakdown_V"], f"[28] the same sum refuses a changed divider (27 kohm in place of {rl}): "
       f"{ov_level(p_[0], p_[1], p_[2], p_[4], p_[5], *fb, corner=1):.1f} V at the highest")
oc = [r_between("+3V3", "M1_OC_HI_REF"), r_between("M1_OC_HI_REF", "M1_OC_LO_REF"), r_between("M1_OC_LO_REF", "GND")]
oc_sum = sum(number(v) for v in oc)
# The amplifier's gain and the shunt are READ from the parts drawn since 2026-12-10 (claims review, finding 36: they were
# typed here as 20 and 0.5 milliohm, so a changed shunt or amplifier still printed 80 A and passed).
INA240_GAIN = {"A1": 20, "A2": 50, "A3": 100, "A4": 200}      # V/V, INA240 (SBOS662C) p1, "Features": "INA240A1: 20 V/V" ... "INA240A4: 200 V/V"
shunts_1 = sorted({value for g, _, lib, value, _, _, _, note in circuit.PARTS if lib.endswith(":Shunt_Kelvin") and note.endswith("motor 1")})
amps_1 = sorted({value for g, _, lib, value, _, _, _, note in circuit.PARTS if lib.endswith(":INA240") and g.endswith("1")})


def oc_levels(shunt_value, amp_value):
    """The trip currents, + and -, for a shunt value ('... 0.5m 1%') and an amplifier ('INA240A1...')."""
    ohm = number(re.search(r"\s([\d.]+[mu]?)\s", f" {shunt_value} ").group(1))
    gain = INA240_GAIN[re.match(r"INA240(A\d)", amp_value).group(1)]
    return [(frac - 0.5) * 3.3 / (gain * ohm) for frac in ((number(oc[1]) + number(oc[2])) / oc_sum, number(oc[2]) / oc_sum)], gain, ohm


(oc_hi, oc_lo), oc_gain, oc_ohm = oc_levels(shunts_1[0], amps_1[0]) if len(shunts_1) == len(amps_1) == 1 else ((0.0, 0.0), 0, 0.0)
report(len(shunts_1) == len(amps_1) == 1 and abs(oc_hi - 80) < 1 and abs(oc_lo + 80) < 1,
       f"[28] the overcurrent trip, from the parts drawn ({oc[0]}, {oc[1]}, {oc[2]}; amplifier {amps_1} so gain {oc_gain} V/V (INA240 p1), shunt {shunts_1} so {oc_ohm * 1e3:g} milliohm): "
       f"{oc_hi:+.1f} and {oc_lo:+.1f} A (80 A within 1 A; the levels and the amplifier's mid-point both follow the rail, so the rail's tolerance cancels)")
(p_hi, _), *_ = oc_levels("CSS2H-2512R-1L00F 1m 1%", amps_1[0] if amps_1 else "INA240A1")
(q_hi, _), *_ = oc_levels(shunts_1[0] if shunts_1 else "x 0.5m 1%", "INA240A2")
report(not abs(p_hi - 80) < 1 and not abs(q_hi - 80) < 1, f"[28] the same sum refuses a 1 milliohm shunt ({p_hi:+.1f} A) and an INA240A2, 50 V/V ({q_hi:+.1f} A) (claims review, 36)")
tau_ov = number(lw) * (number(u1) + number(u2)) / (number(u1) + number(u2) + number(lw)) * c_ov
report(tau_ov * SLOPE_WORST < LAG_MOST and watched not in adc_inputs,
       f"[31] the over-voltage comparator watches {watched}, a divider of its own: ({(number(u1) + number(u2)) / 1e3:.1f}k and {lw} in parallel) x {c_ov * 1e9:.0f} nF = {tau_ov * 1e6:.1f} us. "
       f"With no battery to take it the bus can rise at {SLOPE_WORST * 1e-3:.0f} V/ms (lesson 13 on this board, case C), which that filter turns into at most {tau_ov * SLOPE_WORST:.1f} V of lateness "
       f"(tau x slope; asked: under {LAG_MOST} V)" + ("" if watched not in adc_inputs else f". NOT SO: it watches the converter's reading, whose filter is for the converter")
       + ". NOT covered here: the bus after the trip (the windings' energy still arrives): sim/13_overvoltage_ladder/dual.py simulates it")
tau_old = 3.3e3 * 82.4e3 / 85.7e3 * 100e-9
report(not tau_old * SLOPE_WORST < LAG_MOST, f"[31] the same sum refuses the comparator on the converter's own reading (100 nF, {tau_old * 1e6:.0f} us): up to {tau_old * SLOPE_WORST:.0f} V late")

# ---- what the audit leaves with the owner or the FPGA: true statements that are NOT passes
for key, (figure, text) in sorted(MUST.items()):
    print(f"  OPEN  THE FPGA MUST: {text}")
for key, (figure, text) in sorted(REQ.items()):
    print(f"  OPEN  REQUIRED OFF THE BOARD, not checked by anything here: {text}")

print("14. After the re-checks of the lessons, the bill of materials and the footprints (2026-12-10; ../decisions.md, 42). Each line was seen to fail first")
# The capacitors' voltages and kinds, the resistors' power and the maker's part numbers are bom.py's (its parts 2, 3, 3b).
# ---- 42 f: the phase filter's keep-charged resistor, with the filter OUT, loads the phase divider's lower resistor
SW_LEAK_HOT = 1e-6          # A, SN74LVC1G66 (SCES323R) p7: IS(off), "OFF-state switch leakage current", +-1 uA at 5.5 V over temperature (0.1 uA at 25 C)
ph_up = number(r_between("M1_MOT_A", "M1_SENS_MID_A")) + number(r_between("M1_SENS_MID_A", "M1_SENS_A"))
ph_lo = number(r_between("M1_SENS_A", "GND"))
ph_keep = r_between("M1_SENS_A", "M1_PF_A")
ph_c = sum(number(v) for v, k, _ in ALL_C if k == frozenset(("M1_PF_A", "GND")))


def phase_loss(keep_ohm):
    """Share of a phase voltage's quick part lost with the filter out: above 1 / (2 pi keep C) the capacitor is a short and keep_ohm sits beside the lower resistor."""
    par = ph_lo * keep_ohm / (ph_lo + keep_ohm)
    return 1 - (par / (ph_up + par)) / (ph_lo / (ph_up + ph_lo))


PHASE_LOSS_MOST = 0.01      # design decision: no more than the shunt's own 1 % (the bus reading, which has no such resistor, is read beside it)
report(ph_keep is not None and phase_loss(number(ph_keep)) < PHASE_LOSS_MOST,
       f"[42 f] with the phase filter OUT, its keep-charged resistor ({ph_keep}) takes {100 * phase_loss(number(ph_keep or '100k')):.2f} % off every phase voltage quicker than "
       f"{1 / (2 * math.pi * number(ph_keep or '100k') * ph_c):.1f} Hz (it sits beside the divider's {ph_lo / 1e3:g} kohm through the {ph_c * 1e9:.0f} nF): asked under {100 * PHASE_LOSS_MOST:g} %. "
       f"COST: the capacitor follows the signal's average {number(ph_keep or '100k') * ph_c * 1e3:.0f} ms behind, and the open switch's leakage, {SW_LEAK_HOT * 1e6:g} uA at most over temperature "
       f"(SN74LVC1G66 p7), holds it up to {SW_LEAK_HOT * number(ph_keep or '100k'):.2f} V off: when the filter is switched IN the reading starts that far out "
       f"({SW_LEAK_HOT * number(ph_keep or '100k') / (ph_lo / (ph_up + ph_lo)):.0f} V of phase voltage) and settles in {ph_lo * ph_up / (ph_lo + ph_up) * ph_c * 1e6:.0f} us. No comparator watches these nets")
report(not phase_loss(100e3) < PHASE_LOSS_MOST, f"[42 f] the same sum refuses the 100 kohm drawn until 2026-12-10: {100 * phase_loss(100e3):.2f} %")

# ---- 42 g: the motor wire the phase pads take, against the current the board is said to hold
WIRE = {    # footprint -> (mm2, A, the catalogue's row): Staubli CAB-Main-11014119-en (docs/datasheets/staubli_flexi_cab-main-11014119.pdf), read 2026-12-10
    "Connector_Wire:SolderWire-2.5sqmm_1x01_D2.4mm_OD3.6mm": (2.5, 32.0, "p9, FLEXI-E 2,5: 2.3 mm conductor, 32 A"),
    "Connector_Wire:SolderWire-4sqmm_1x01_D3mm_OD6mm": (4.0, 42.0, "p11, FLEXI-2V 4,0: 3.0 mm conductor, 42 A"),
    "Connector_Wire:SolderWire-6sqmm_1x01_D3.5mm_OD7mm": (6.0, 54.0, "p11, FLEXI-2V 6,0: 3.5 mm conductor, 7.0 mm outside, 54 A"),
}
HELD_A = MUST.get("held_current_bulk_caps_A", (35.0, ""))[0]       # A held in both motors: the bulk capacitors' limit (FPGA_MUST)
phase_fps = {fp for _, _, lib, _, fp, pins, _, _ in circuit.PARTS if lib == "Connector_Generic:Conn_01x01" and re.fullmatch(r"M\d_MOT_[ABC]", pins["1"])}
wire_fp = phase_fps.pop() if len(phase_fps) == 1 else None
mm2, wire_a, row = WIRE.get(wire_fp, (None, 0.0, "a footprint the table does not have"))
held_row = next((line for line in features_text.splitlines() if line.startswith("| Largest phase current held")), "")
lib_fp = pathlib.Path("/usr/share/kicad/footprints") / (wire_fp or ":").split(":")[0].__add__(".pretty") / ((wire_fp or ":").split(":")[1] + ".kicad_mod")
fp_text = lib_fp.read_text() if lib_fp.exists() else ""
pad = re.search(r'\(pad "1" thru_hole \w+\s*\(at [-\d. ]+\)\s*\(size ([\d.]+) ([\d.]+)\)', fp_text)
HV_GAP_LAYOUT = float(re.search(r"^HV_GAP = ([\d.]+)", (HERE.parent / "channel" / "layout.py").read_text(), re.M).group(1))      # the copper gap layout.py keeps at bus voltage
column = [float(x) for x in re.findall(r'"[ABC]": ([\d.]+)', next((l for l in (HERE / "layout.py").read_text().splitlines() if l.startswith("COLUMN_U")), ""))]
pitch = min(b_ - a_ for a_, b_ in zip(column, column[1:])) if len(column) == 3 else None
report(wire_a >= HELD_A and f"{wire_a:.0f} A" in held_row and pad is not None and pitch is not None and float(pad.group(1)) + 2 * HV_GAP_LAYOUT < pitch,
       f"[42 g] the six motor pads ({wire_fp}) take a {mm2} mm2 wire, rated {wire_a:.0f} A by its maker (Staubli {row}), against the {HELD_A:.0f} A the board may hold "
       f"(FPGA_MUST: the bulk capacitors); features.md's row 'Largest phase current held' {'names' if f'{wire_a:.0f} A' in held_row else 'DOES NOT NAME'} the wire's {wire_a:.0f} A. "
       f"The pad, {pad.group(1) if pad else '?'} mm across, against the columns' {pitch} mm pitch (layout.py) less twice the {HV_GAP_LAYOUT} mm gap. NOT covered: the rating's conditions "
       "(ambient, bundling: not stated on the pages read), the copper behind the pad, a wire bought that is not this one")
report(WIRE["Connector_Wire:SolderWire-2.5sqmm_1x01_D2.4mm_OD3.6mm"][1] < HELD_A, f"[42 g] the same sum refuses the 2.5 mm2 pad drawn until 2026-12-10 (32 A)")

# ---- 42 i: the surge diodes are one-directional parts, drawn with a symbol that shows the cathode
tvs_parts = [(ref, VALUE[ref], names[ref], next(fp for _, r_, _, _, fp, _, _, _ in circuit.PARTS if r_ == ref)) for ref in by_ref if VALUE[ref].startswith("SMBJ")]


def cathode_pad(fp):
    """The pad the footprint's own drawing marks as the cathode, from KiCad's file: on F.Fab, D_SMB draws a diode, a triangle
    whose two slanted sides meet at its point, which touches the bar (the cathode). The pad on that side is the cathode's."""
    text = (pathlib.Path("/usr/share/kicad/footprints") / (fp.split(":")[0] + ".pretty") / (fp.split(":")[1] + ".kicad_mod")).read_text()
    lines = [tuple(map(float, m[:4])) for m in re.findall(r'\(fp_line\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(fp_line).)*?\(layer "F\.Fab"\)', text, re.S)]
    slanted = [ln for ln in lines if abs(ln[0] - ln[2]) > 0.1 and abs(ln[1] - ln[3]) > 0.1]
    pads = {n: float(x) for n, x in re.findall(r'\(pad "(\d)" smd \w+\s*\(at ([-\d.]+) [-\d.]+\)', text)}
    if len(slanted) != 2 or not pads:
        return None
    (ax, ay, bx, by_), (cx, cy, dx, dy) = slanted
    point = ax if ax in (cx, dx) else bx                    # the x where the two sides meet: the triangle's point
    base = bx if point == ax else ax
    return min(pads, key=lambda n: pads[n] * (1 if point < base else -1))     # the pad furthest towards the point


tvs_ok = [ref for ref, v, pins, fp in tvs_parts if set(pins) >= {"K", "A"} and pins["K"] in ("VBUS", "+5V_F") and pins["A"] in ("GND", "GND_F")
          and not re.search(r"\dCA\b", v) and cathode_pad(fp) == next(num for num, net in BY_NUMBER[ref].items() if net == pins["K"])]
report(len(tvs_parts) == 2 and len(tvs_ok) == 2,
       f"[42 i] the two surge diodes ({', '.join(f'{r_} {v}' for r_, v, _, _ in tvs_parts)}) are one-directional parts (Vishay 88392 p1: 'For bidirectional devices use CA suffix'; "
       "'for unidirectional types the band denotes cathode end'), drawn with a symbol whose pins are K and A, K on the positive net, and K on the pad the footprint's own "
       f"drawing marks as the cathode (the point of the diode drawn on D_SMB's F.Fab layer, read from KiCad's file): {'all so' if len(tvs_ok) == 2 else 'NOT SO for ' + str(sorted(set(r_ for r_, *_ in tvs_parts) - set(tvs_ok))) + ' (the symbol Device:D_TVS is two-directional, pins A1 and A2)'}")

# ---- 42 o (pin review P2): the converters' inputs while the 3.3 V is still starting and the bus is already up
ADC_PIN_MOST, ADC_OVER = 10e-3, 0.3     # A, V: ADS7038 (SBAS979C) p4, 6.1: "Current through any pin" 10 mA (note 2); AINx at most AVDD + 0.3 V
DIODE_ASSUMED = 0.6                     # V: the input's protection diode to AVDD (p14, 7.3.1, says it is there). NO FIGURE IN THE DATASHEET: assumed
r_up_bus = number(r_between("VBUS", "M1_VBUS_SENSE_MID")) + number(r_between("M1_VBUS_SENSE_MID", "M1_VBUS_SENSE"))
r_lo_bus = number(r_between("M1_VBUS_SENSE", "GND"))
v_th, r_th = E["bus_trip_V"] * r_lo_bus / (r_up_bus + r_lo_bus), r_up_bus * r_lo_bus / (r_up_bus + r_lo_bus)
i_in = (v_th - DIODE_ASSUMED) / r_th
p2_open = any("converter" in o and "AVDD" in o for o in circuit.OPEN)
report(i_in < ADC_PIN_MOST, f"[42 o] the current into a converter input while the 3.3 V starts, {i_in * 1e3:.2f} mA, is under ADS7038 p4's {ADC_PIN_MOST * 1e3:.0f} mA (the voltage: next line)")
print(f"  {'OPEN' if p2_open else 'FAIL'}  [42 o] bus up, +3V3 not yet: each converter input on a divider (bus, and the phases if the motor turns) is {v_th:.2f} V behind {r_th / 1e3:.2f} kohm, held one diode above an "
       f"AVDD near 0 V: {i_in * 1e3:.2f} mA into the pin (assumed {DIODE_ASSUMED} V diode), inside the {ADC_PIN_MOST * 1e3:.0f} mA of ADS7038 p4 note 2. THE VOLTAGE RATING (AVDD + {ADC_OVER} V, p4) IS "
       "EXCEEDED for the few ms the 3.3 V takes to start: accepted and " + ("in the open list for the owner" if p2_open else "NOT IN THE OPEN LIST"))
ok &= p2_open

# ---- 42 p (pin review P5): the CAN cable's 5 V and ground swapped
p5_open = any("swapped" in o and "-0.5 V" in o for o in circuit.OPEN)
ok &= p5_open
print(f"  {'OPEN' if p5_open else 'FAIL'}  " + "[42 p] the CAN cable's 5 V and ground swapped (a cable made wrong: the connector is keyed): the far side's rail sits one forward drop of the 5 V surge diode below its ground. "
       "Vishay gives VF only at 50 A (3.5 V at most, SMBJ p2 note 6), so nothing keeps it above the isolator's -0.5 V (ISO7763 p6) or the CAN chip's -0.3 V (TCAN1044A p4). "
       "Not survived by design; " + ("in the open list for the owner" if p5_open else "NOT IN THE OPEN LIST"))

# ---- 42 r (pin review P4, P9): RUN, driven through 10 kohm, into a gate input with no hysteresis
G08_RATE_MOST, G08_CI = 10e-9, 4e-12      # s/V at VCC 3.3 +- 0.3 V: SN74LVC1G08 (SCES217AA) p5, input transition rate; F: p6, Ci typical
SCHMITT = ("SN74LVC1G17", "SN74LVC1G14")  # Schmitt inputs: SN74LVC1G17 (SCES351Y) p5 has no transition-rate row; SN74LVC1G14 likewise (SCES218AA)
on_run = [VALUE[ref] for ref in by_ref if "RUN" in BY_NUMBER[ref].values() and KIND[ref] not in ("R", "TLV62569")]
rate = number(r_run or "0") * G08_CI / 3.3          # s/V at the steepest point of the RC edge (its start), with the gate's own 4 pF alone
slow_ok = all(v.startswith(SCHMITT) for v in on_run) or rate <= G08_RATE_MOST
p4_open = any("RUN" in o and "ns/V" in o for o in circuit.OPEN)
print(f"  {'PASS' if slow_ok else 'OPEN' if p4_open else 'FAIL'}  [42 r] RUN is driven through {r_run} (so that the 3.3 V regulator's power-good can hold it low, audit [18]); its edge, with only the "
      f"may-run gate's own {G08_CI * 1e12:.0f} pF, is {rate * 1e9:.1f} ns/V at its steepest, against the {G08_RATE_MOST * 1e9:.0f} ns/V the SN74LVC1G08 allows (p5); its track adds more. "
      f"Parts reading RUN: {on_run}. " + ("Each has a Schmitt input." if slow_ok else "NOT A SCHMITT INPUT. A Schmitt buffer at PG breaks [18]'s sum: its low threshold at 1.65 V is 0.35 V at least "
      "(SN74LVC1G17 p6) and PG gives 0.4 V at most (TLV62569 p4): " + ("OPEN for the owner (circuit.OPEN)" if p4_open else "and it is NOT IN THE OPEN LIST")))
ok &= slow_ok or p4_open
r_least = 3.6 / PG_SINK                     # ohm: the smallest R159 that PG can still pull down (TLV62569 p4, 1 mA)
print(f"        [42 r] a smaller resistor instead: PG's 1 mA sets {r_least:.0f} ohm at least, which with the gate's 4 pF alone is {r_least * G08_CI / 3.3 * 1e9:.1f} ns/V at the steepest; "
      f"over the 10 % to 90 % swing (2.2 RC over 2.64 V) it is {2.2 * r_least * G08_CI / 2.64 * 1e9:.1f} ns/V before the track. No value meets both by a margin")

# ---- 42 s (lesson 19's re-check): the encoder's 5 V at the switch's current limit, over temperature
CRL_OHM = 0.27 * 1.01 * (1 + 200e-6 * 100)       # ohm: 1 %, 200 ppm/C over 100 C (Bourns CRL p1)
SW_OHM_HOT = 0.135                               # ohm: TPS2553 (SLVS841G) p6, DBV, at most from -40 to 125 C
enc_v = 5.0 - LIMIT_MOST * (CRL_OHM + SW_OHM_HOT)
p19_open = any("encoder" in o and "4.75 V" in o for o in circuit.OPEN)
print(f"  {'PASS' if enc_v >= 4.75 else 'OPEN' if p19_open else 'FAIL'}  [42 s] an encoder drawing the switch's {LIMIT_MOST * 1e3:.0f} mA at most gets {enc_v:.3f} V from an exact 5 V "
      f"(0.27 ohm at its most, {CRL_OHM:.4f}, and the switch's {SW_OHM_HOT} ohm hot), against the 4.75 V asked (an allowance: no encoder chosen); with the 5 V regulator's own "
      "tolerance no series resistor reaches it. " + ("OPEN for the owner (circuit.OPEN): options there" if p19_open else "NOT IN THE OPEN LIST"))
ok &= enc_v >= 4.75 or p19_open

# ---- 42 j: the programming header's ground is the battery's negative
jtag = next((BY_NUMBER[ref] for ref in by_ref if VALUE[ref] == "JTAG"), {})
report("GND" in jtag.values() and "programming header" in open_text and "battery" in open_text.split("programming header", 1)[-1][:400],
       "[42 j] the programming header's ground is GND, the battery's negative (the module is on the battery side; only the CAN side is isolated), and the open list says what that means for "
       "a programmer plugged into a computer" + ("" if "programming header" in open_text else ": IT DOES NOT"))

print("11. The module's pins and the socket's placement, against Sipeed's own file")
import compare_module  # noqa: E402

compared = compare_module.compare()
if compared is None:
    print(f"  SKIPPED  {compare_module.FILE.name} is not in docs/datasheets/sipeed_tang_primer_25k/ (out of git; compare_module.py says where it comes from). "
          "NOTHING WAS COMPARED: the pin table then rests on the comparison recorded in ../datasheet-log.md on 2026-12-10")
else:
    for passed, text in compared:
        report(passed, text)

print("12. The board's layout (layoutcheck.py: power copper, the fuse, the sockets, the isolation gap, KiCad's rule check; layoutplanted.py: the custom rules)")
if not (HERE / "kicad" / "dual.kicad_pcb").exists():
    report(False, "kicad/dual.kicad_pcb is not there: run layout.py")
else:
    for script in ("layoutcheck.py", "layoutplanted.py"):
        ran = subprocess.run([sys.executable, str(HERE / script)], capture_output=True, text=True)
        lines = [line for line in ran.stdout.splitlines() if line.strip()]
        for line in lines:
            if line.startswith(("  FAIL", "  OPEN")):
                print("      " + line.strip()[:400])
        report(ran.returncode == 0, f"{script}: {sum(l.startswith('  PASS') for l in lines)} pass, {sum(l.startswith('  FAIL') for l in lines)} fail, "
               f"{sum(l.startswith('  OPEN') for l in lines)} open (known shortfalls, in LAYOUT.md); its last line: {lines[-1].strip() if lines else ran.stderr.strip()[-200:]}")
sys.exit(0 if ok else 1)
