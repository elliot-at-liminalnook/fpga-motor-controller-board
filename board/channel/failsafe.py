#!/usr/bin/env python3
"""What does every control input rest at when something is missing, dead or stuck?

Since 2026-11-28 the FPGA is on the battery side and drives the gate driver directly (../decisions.md, 30). Five
things can then go wrong without any signal being "sent", and for each this script works out, from the parts in
circuit.py alone, the level every control input ends up at, and fails if it is the wrong one:

  1. THE FPGA IS NOT DRIVING ITS PINS: it is loading its design, or its flash is blank. Each pin is then pulled
     high inside the chip, by up to 128 uA (Lattice FPGA-DS-02008 v2.4, page 32).
  2. THE FPGA HAS HUNG with its pins stuck: nothing changes any more, so the watchdog is not fed.
  3. THE LOGIC SIDE HAS NO POWER (cable pulled, computer off), the battery side is alive.
  4. THE BATTERY SIDE HAS NO POWER, the logic side and the CAN bus are alive.
  5. THE CABLE IS MISSING but the logic side has power: the stop line is not driven.

Two terms. An input is "active low" when LOW is the level that makes it act (a chip select: low means "you are
selected"), and "active high" when HIGH does. The "inactive" level is the other one.

How a level is derived:
  - Ground is LOW; a supply that has power is HIGH.
  - An isolator output (TI SLLSER1H, table 7-2, page 29): if its INPUT side has no power it goes to the part's
    default, HIGH for ISO776x and LOW for ISO776xF; if its own side has no power it is "undetermined"; otherwise it
    follows its input. Pins 1 to 8 are side 1, 9 to 16 side 2 (page 5).
  - An AND gate (SN74LVC2G08) is LOW if either input is LOW and HIGH if both are HIGH. An inverter (SN74LVC1G14)
    turns one into the other.
  - The watchdog's output (SN74LVC1G123) is LOW when no edge reaches it; otherwise it is "running", neither.
  - A net an FPGA pin is on: when the FPGA is not driving, the pin is a 128 uA pull-up. With a resistor to ground
    the net sits at 128 uA x R, and counts as LOW only if that is under what the receiving chip reads as low
    (0.8 V for the gate driver, TI SLVSDY6A page 12, and for the AND gate, SCES198N). With a resistor to a live
    supply it is HIGH. When the FPGA is driving, the level is the FPGA's business: "driven".
  - A resistor between two signal nets passes the level along (the 1 kohm into the FPGA, the 10 kohm into the
    delay capacitor: in the end the capacitor reaches whatever feeds it).
  - Anything else with only resistors: to ground LOW, to a live supply HIGH, neither "floating", which fails.

Run with no argument it checks circuit.py beside it. Given the path of another circuit.py it checks that one.

Not covered: the moments while a supply is rising or falling; an FPGA that is alive and drives a wrong level
(that is what the watchdog and the stop line are for, and the FPGA's own checks in ../../fpga); the gate driver's
own 100 kohm pull-downs (inside the chip, not in circuit.py); the watchdog's output at power-up before its first
edge, which its datasheet does not state; a part that fails.
"""
import math
import pathlib
import re
import sys

if len(sys.argv) > 1:
    sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve().parent))
else:
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
import circuit  # noqa: E402
import schlib  # noqa: E402

PULL_UP_MAX = 128e-6          # A, an iCE40UP5K pin's own pull-up at 3.3 V, most (Lattice FPGA-DS-02008 v2.4, page 32)
READS_LOW_BELOW = 0.8         # V: DRV8353 logic inputs (SLVSDY6A page 12) and the SN74LVC2G08 at 3.3 V (SCES198N)
GROUNDS = {"GND", "GND_F"}
SUPPLY_OF = {"+3V3": "battery", "+3V3_FPGA": "battery", "+1V2": "battery", "+5V_F": "logic"}
STATES = {  # name: (which sides have power, is the FPGA driving, are edges reaching the watchdog, is the stop line driven high)
    "fpga_not_driving": ({"battery", "logic"}, False, False, True),
    "fpga_hung":        ({"battery", "logic"}, True, False, True),
    "logic_dead":       ({"battery"}, True, True, False),
    "battery_dead":     ({"logic"}, False, False, True),
    "cable_missing":    ({"battery", "logic"}, True, True, False),
}

PARTS = [dict(ref=ref, lib=lib_id, value=value, nets=nets, note=note) for _, ref, lib_id, value, _, nets, _, note in circuit.PARTS]
for p in PARTS:
    p["names"] = {number: name for _, number, name, *_ in schlib.symbol_pins(circuit.symbol(p["lib"]), p["lib"].split(":")[1])}
    p["pin"] = {name: p["nets"].get(number) for number, name in p["names"].items()}
FPGA = next(p for p in PARTS if p["value"].startswith("ICE40"))
FPGA_NETS = {n for n in FPGA["nets"].values() if n and n not in SUPPLY_OF and n not in GROUNDS and n != "VCCPLL"}


def ohms(value):
    m = re.match(r"([\d.]+)([kM]?)", value)
    return float(m.group(1)) * {"": 1, "k": 1e3, "M": 1e6}[m.group(2)]


def farads(value):
    m = re.match(r"([\d.]+)([pnu])", value)
    return float(m.group(1)) * {"p": 1e-12, "n": 1e-9, "u": 1e-6}[m.group(2)]


def resting(net, state, seen=()):
    """(level, reason). level is 'low', 'high', 'driven', 'running', 'undetermined' or 'floating'."""
    alive, fpga_drives, edges, stop_line_driven = STATES[state]
    if net in seen:
        return "floating", "a loop"
    seen = seen + (net,)
    if net in GROUNDS:
        return "low", "ground"
    if net in SUPPLY_OF:
        return ("high", "a live supply") if SUPPLY_OF[net] in alive else ("low", "a supply with no power")
    if net == "RUN_F" and stop_line_driven and "logic" in alive:
        return "high", "the stop line says run"
    for p in PARTS:
        for number, name in p["names"].items():
            if p["nets"].get(number) != net:
                continue
            m = re.fullmatch(r"ISO776\d(F?)(DW|DBQ)", p["value"])
            if m and name.startswith("OUT"):
                out_side = "1" if int(number) <= 8 else "2"
                side = {"1": SUPPLY_OF[p["pin"]["Vcc1"]], "2": SUPPLY_OF[p["pin"]["Vcc2"]]}
                if side[out_side] not in alive:
                    return "undetermined", f"{p['ref']} {p['value']} pin {number}: its own side has no power"
                if side["2" if out_side == "1" else "1"] not in alive:
                    default = "low" if m.group(1) else "high"
                    return default, f"{p['ref']} {p['value']} pin {number}: input side dead, default {default.upper()}"
                level, why = resting(p["pin"]["IN" + name[3:]], state, seen)
                return level, f"{p['ref']} passes on {p['pin']['IN' + name[3:]]} ({why})"
            if p["value"].startswith("SN74LVC2G08") and name in ("1Y", "2Y"):
                a, b = (resting(p["pin"][name[0] + x], state, seen) for x in "AB")
                if "low" in (a[0], b[0]):
                    low = a if a[0] == "low" else b
                    which = p["pin"][name[0] + ("A" if a[0] == "low" else "B")]
                    return "low", f"{p['ref']} AND gate: {which} is LOW ({low[1]})"
                if a[0] == b[0] == "high":
                    return "high", f"{p['ref']} AND gate: both inputs HIGH"
                return "driven", f"{p['ref']} AND gate: depends on {p['pin'][name[0] + 'A']} and {p['pin'][name[0] + 'B']}"
            if p["value"].startswith("SN74LVC1G14") and name == "Y":
                level, why = resting(p["pin"]["A"], state, seen)
                flip = {"low": "high", "high": "low"}.get(level, level)
                return flip, f"{p['ref']} inverts {p['pin']['A']} ({why})"
            if p["value"].startswith("SN74LVC1G123") and name == "Q":
                if "battery" not in alive:
                    return "undetermined", "the watchdog has no power"
                return ("running", "the watchdog is being fed") if edges else ("low", f"{p['ref']} watchdog: no edge reaches it, its time runs out")
            if p["value"].startswith("TCAN") and name == "RXD":
                return ("high", "the CAN driver reports a quiet bus") if "logic" in alive else ("undetermined", "the CAN driver has no power")
    pulls, through = [], []
    for p in PARTS:
        if p["lib"] == "Device:R" and net in p["nets"].values():
            other = next(n for n in p["nets"].values() if n != net)
            if other in GROUNDS:
                pulls.append(("low", ohms(p["value"]), f"{p['ref']} {p['value']} to {other}"))
            elif other in SUPPLY_OF:
                if SUPPLY_OF[other] in alive:
                    pulls.append(("high", ohms(p["value"]), f"{p['ref']} {p['value']} to {other}"))
            else:
                through.append((other, p))
    on_fpga = net in FPGA_NETS
    if on_fpga and fpga_drives and "battery" in alive:
        return "driven", "the FPGA drives it"
    if on_fpga and "battery" in alive:
        downs = [x for x in pulls if x[0] == "low"]
        ups = [x for x in pulls if x[0] == "high"]
        if downs and not ups:
            volts = PULL_UP_MAX * min(x[1] for x in downs)
            return ("low" if volts < READS_LOW_BELOW else "high",
                    f"FPGA pull-up {PULL_UP_MAX * 1e6:.0f} uA x {downs[0][2].split(' to ')[0]} = {volts:.2f} V, {'under' if volts < READS_LOW_BELOW else 'NOT under'} {READS_LOW_BELOW} V")
        if ups and not downs:
            return "high", f"{ups[0][2]}, and the FPGA's own pull-up"
        if not pulls and not through:
            return "high", "only the FPGA's own pull-up holds it: no resistor"
    for other, p in through:
        level, why = resting(other, state, seen)
        if level != "floating":
            return level, f"through {p['ref']} {p['value']} from {other} ({why})"
    if len({level for level, _, _ in pulls}) == 1:
        return pulls[0][0], pulls[0][2]
    return "floating", "nothing on the board sets it"


ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def pin_net(value, pin):
    return [(p, p["pin"][pin]) for p in PARTS if p["value"].startswith(value) and pin in p["pin"]]


# ---- 1. the FPGA is not driving
# (part, pin, active level, source for the level)
INPUTS = [("DRV8353RS", "nSCS", "low", "DRV page 9"), ("ADS7038", "CS", "low", "ADC page 3, table 5-1"), ("DRV8353RS", "ENABLE", "high", "DRV page 53")] \
       + [("DRV8353RS", f"IN{side}{p}", "high", "DRV page 30, table 1") for p in "ABC" for side in "HL"]
checked = 0
for value, pin, active, source in INPUTS:
    inactive = "high" if active == "low" else "low"
    for p, net in pin_net(value, pin):
        level, why = resting(net, "fpga_not_driving")
        checked += 1
        report(level == inactive, f"FPGA loading or blank: {p['ref']} {value} {pin} (active {active}, {source}) on {net} rests {level.upper()}"
               f"{'' if level == inactive else ', must be ' + inactive.upper()} ({why})")
report(checked == 10, f"{checked} control inputs found and checked (10 expected: 3 chip selects, enable, 6 switch commands)")
by_hand = 128e-6 * 4.7e3
net = pin_net("DRV8353RS", "INHA")[0][1]
level, why = resting(net, "fpga_not_driving")
report(abs(by_hand - 0.6016) < 1e-4 and f"{by_hand:.2f} V" in why, f"by hand: 128 uA x 4.7 kohm = {by_hand:.2f} V on a switch command, under the {READS_LOW_BELOW} V the gate driver reads as low; worked out here: {why}")
# ---- 2. the FPGA has hung
enable = pin_net("DRV8353RS", "ENABLE")[0][1]
level, why = resting(enable, "fpga_hung")
report(level == "low", f"FPGA hung, pins stuck: the gate driver's ENABLE ({enable}) rests {level.upper()} ({why})")
wdt_r = next(p for p in PARTS if p["note"] == "watchdog time, resistor")
wdt_c = next(p for p in PARTS if p["note"] == "watchdog time, capacitor")
report(ohms(wdt_r["value"]) == 10e3 and abs(farads(wdt_c["value"]) - 100e-9) < 1e-12,
       f"the watchdog's time: {wdt_r['value']} and {wdt_c['value']}, the pair its datasheet gives 1.0 to 1.1 ms for (SCES586E page 7); the FPGA feeds it every 0.1 ms")
# ---- 3. the logic side has no power
for value, pin, want, meaning in (("ISO7763", "OUTB", "high", "the bridge is NOT stopped at once: the FPGA ramps the current down first"),
                                  ("ISO7763", "OUTC", "high", "the FPGA and the enable chain are told"),
                                  ("ISO7763", "OUTA", "high", "the FPGA sees a quiet CAN bus")):
    p, net = pin_net(value, pin)[0]
    level, why = resting(net, "logic_dead")
    report(level == want, f"logic side dead: {net} rests {level.upper()}, so {meaning} ({why})" if level == want
           else f"logic side dead: {net} rests {level.upper()}, must be {want.upper()} ({why})")
level, why = resting(enable, "logic_dead")
report(level == "low", f"logic side dead: ENABLE ends {level.upper()} once the delay has run, whatever the FPGA does ({why})")
r = next(p for p in PARTS if p["note"] == "logic-lost delay, resistor")
c = next(p for p in PARTS if p["note"] == "logic-lost delay, capacitor")
tau = ohms(r["value"]) * farads(c["value"])
low, high = (tau * math.log(3.3 / (3.3 - vt)) for vt in (1.5, 1.87))            # SN74LVC1G14 rising threshold at 3 V, SCES218AA page 7
hand = (22e-3 * math.log(3.3 / 1.8), 22e-3 * math.log(3.3 / 1.43))
report(abs(low - hand[0]) < 1e-4 and abs(high - hand[1]) < 1e-4 and 0.010 <= low and high <= 0.025,
       f"the delay before that: by hand 22 ms x ln(3.3 / 1.8) = {hand[0] * 1e3:.0f} ms to 22 ms x ln(3.3 / 1.43) = {hand[1] * 1e3:.0f} ms; "
       f"from the parts ({r['value']}, {c['value']}): {low * 1e3:.0f} to {high * 1e3:.0f} ms, inside the 10 to 25 ms allowed (a placeholder: design decision)")
# ---- 4. the battery side has no power
p, net = pin_net("ISO7763", "OUTD")[0]
level, why = resting(net, "battery_dead")
report(level == "high", f"battery side dead: {net} rests {level.upper()}" + (", which is \"recessive\": this channel leaves the CAN bus alone" if level == "high" else ", must be HIGH") + f" ({why})")
# ---- 5. the cable is missing
level, why = resting(enable, "cable_missing")
report(level == "low", f"stop line not driven (cable missing or broken): ENABLE rests {level.upper()}, in hardware, whatever the FPGA does ({why})")
level, why = resting(enable, "fpga_not_driving")
print("        Not covered: the watchdog's output at power-up before its first edge (not stated in its datasheet); a supply while it")
print("        rises or falls; an FPGA that is alive and wrong. \"Ends LOW once the delay has run\" is the steady state, not a simulation.")
sys.exit(0 if ok else 1)
