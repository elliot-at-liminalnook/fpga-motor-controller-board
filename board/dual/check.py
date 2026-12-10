#!/usr/bin/env python3
"""Checks on the two-channel board (circuit.py). Run by `make check`.

  1, 2. schematic.py: KiCad's electrical rule check on the drawn schematic, and KiCad's netlist against circuit.py.
  3.    The two channels are the same circuit: channel 2's parts, values, footprints and nets are channel 1's with
        M1_ read as M2_. A part or a wire added to one channel only fails here.
  4.    No net of one channel reaches a part of the other. THE MODULE'S SOCKET IS LEFT OUT of this check since
        2026-12-09: it is the one place both channels must reach. Part 6 checks instead that each channel stays on
        its own connector of the socket.
  5.    The supplies carry their loads: circuit.LOADS is added up again and set against each regulator's rating, and
        the number of each part it counts is compared with the number drawn, so a part added without its load fails.
        It also prints how much the module could draw before the tightest rail is full.
        NOT covered: the loads marked ALLOWANCE are taken as given (the module's current is one: no maker publishes
        it), and 85 % efficiency is an allowance.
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
        second time: the socket's 60 pads, their pitch, the rows' spacing, the pad size and where pins 1 and 2 are;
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
report(len(signals) == 41 and all(len(v) == 1 and v[0] in circuit.MODULE_IO for v in where.values()) and all(s in used_elsewhere for s in signals),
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
report(not missing and nets[("J1", 17)] == "MOD_READY" and nets[("J1", 25)] == "MOD_DONE" and nets[("J2", 13)] is None and "+3V3" not in {n for k in startup for n in k},
       f"the start-up resistors: READY and DONE pulled up, TCK down, TMS up, 4.7 kohm each, to the module's own 3.3 V; RECONFIG_N open ({missing})")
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
        found.add(level.get("RUN"))
    return found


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
       and {nor["A"], nor["B"]} == {iso["OUTB"], iso["OUTC"]} and nor["Y"] == "RUN" and nor["VCC"] == "+3V3" and iso["Vcc2"] == "+3V3" and {may_run["A"], may_run["B"]} == {"WDT_OK", "RUN"},
       "the inverter is on the far side's supply between the stop wire and the isolator's channel B; channel C's input is the far side's ground; the NOR gate, on 3.3 V, "
       "makes RUN from the two outputs; RUN still goes to the may-run gate with the watchdog, high = run")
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


made = subprocess.run([sys.executable, str(HERE / "footprints.py")], capture_output=True, text=True)
before = {f.name: f.read_text() for f in LIB.glob("*.kicad_mod")}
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
report({f.name: f.read_text() for f in LIB.glob("*.kicad_mod")} == before, "running footprints.py again changes nothing: the files are what the script writes")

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
report(E["fuse_V"] > E["bus_trip_V"], f"the fuse's {E['fuse_V']:.0f} V DC is over the bus's highest, the {E['bus_trip_V']} V trip (Bel p1)")
report(E["fuse_A"] > E["corner_both_A"] and E["fuse_A"] * E["fuse_hot_factor"] > E["corner_30_60_A"],
       f"the fuse carries the largest simulated battery current when cool ({E['corner_both_A']:.0f} A of {E['fuse_A']:.0f} A), and the 30 A + 60 A case when warm "
       f"({E['corner_30_60_A']} A of {E['fuse_A'] * E['fuse_hot_factor']:.0f} A at 60 C)")
old_fuse = 50.0     # the old board's, and what this board would have copied
report(not old_fuse * E["fuse_hot_factor"] > E["corner_one_A"], f"the same sum refuses the old board's {old_fuse:.0f} A fuse: one channel alone takes {E['corner_one_A']:.0f} A")
surge = 0.5 * E["bus_F"] * E["battery_V"] ** 2 / E["battery_ohm"]
report(surge < E["fuse_melt_A2s"] / 10, f"charging the bus capacitors is {surge:.0f} A2s (1/2 C V2 / R), under a tenth of the {E['fuse_melt_A2s']:.0f} A2s that melts the fuse (Bel p2)")
report(E["tvs_standoff_V"] > E["battery_V"] and E["tvs_breakdown_V"] > E["bus_trip_V"],
       f"the bus surge diode stands off {E['tvs_standoff_V']:.0f} V, over the battery's {E['battery_V']} V, and does not conduct below {E['tvs_breakdown_V']} V, over the {E['bus_trip_V']} V trip (Vishay p2)")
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
             f"a dead short at the battery's {E['battery_ohm']} ohm is {short:.0f} A; the fuse can break {E['fuse_breaks_A']:.0f} A. A battery with less resistance needs its own fuse (it should have one anyway)",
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
jumpers = {frozenset(pins.values()) for _, ref, lib, value, _, pins, _, _ in circuit.PARTS if lib == "Jumper:SolderJumper_2_Bridged"}
RX_NEEDS, RX_RI_LEAST = 0.2, 4e3            # V between the wires; ohm, an input at its lowest: AM26LV32E (SLLS849E) p5
SW_OHM, SW_ANSWERS, MODULE_LEAST = 0.085, 2e-6, 3.6       # ohm typical, s typical: TPS2553 (SLVS841G) p6, p7; V: Sipeed's specification 1.2
CRL_WATTS, LIMIT_MOST = 0.50, 0.610         # W: Bourns CRL p1 (CRL1206); A: circuit.LOADS, from TPS2553 p16 eq. 1


def idle(joined_by_ohms):
    """Volts between a pair's wires with nothing plugged in, the receiver's inputs at their lowest resistance.
    joined_by_ohms: the steady (DC) path across the pair through the jumper; None if a capacitor is in it."""
    gp, gn = 1 / 4.7e3 + 1 / RX_RI_LEAST, 2 / 4.7e3 + 1 / RX_RI_LEAST
    vp, rp, vn, rn = 3.3 / 4.7e3 / gp, 1 / gp, 3.3 / 4.7e3 / gn, 1 / gn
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
                   and resistors.get(frozenset(("+3V3", m(f"ENC_{x}P")))) == resistors.get(frozenset(("+3V3", m(f"ENC_{x}N")))) == resistors.get(frozenset((m(f"ENC_{x}N"), "GND"))) == "4.7k" for x in "ABZ")
    report(pairs_ok and idle(None) > 2 * RX_NEEDS, f"motor {n}: each of the three pairs has jumper, 120 ohm and 4.7 nF in a row across it and no steady path besides the 4.7 kohm bias; with nothing "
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
report(idle(120.0) < RX_NEEDS and 5 - dip(0.0, c5) < MODULE_LEAST,
       f"the same sums refuse the ports as drawn until 2026-12-10: a plain 120 ohm leaves {idle(120.0) * 1e3:.0f} mV between the wires, and with no series resistor the rail falls to {5 - dip(0.0, c5):.2f} V")

print("11. The module's pins and the socket's placement, against Sipeed's own file")
import compare_module  # noqa: E402

compared = compare_module.compare()
if compared is None:
    print(f"  SKIPPED  {compare_module.FILE.name} is not in docs/datasheets/sipeed_tang_primer_25k/ (out of git; compare_module.py says where it comes from). "
          "NOTHING WAS COMPARED: the pin table then rests on the comparison recorded in ../datasheet-log.md on 2026-12-10")
else:
    for passed, text in compared:
        report(passed, text)
sys.exit(0 if ok else 1)
