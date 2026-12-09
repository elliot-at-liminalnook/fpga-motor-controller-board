#!/usr/bin/env python3
"""What does every control input rest at when something is missing, dead or stuck?

Since 2026-11-28 the FPGA is on the battery side and drives the gate driver directly (../decisions.md, 30). Five
things can then go wrong without any signal being "sent", and for each this script works out, from the parts in
circuit.py alone, the level every control input ends up at, and fails if it is the wrong one:

  1. THE FPGA IS NOT DRIVING ITS PINS: it is loading its design, or its flash is blank. Since 2026-11-29 the FPGA is an
     ECP5, whose pins are then tri-stated with a pull-DOWN inside the chip, 30 uA at least and 150 uA at most (Lattice
     FPGA-DS-02012 v3.4, table 3.7 on pages 53 and 54, and page 93). (The iCE40 before it pulled them UP.)
  2. THE FPGA HAS HUNG with its pins stuck: nothing changes any more, so the watchdog is not fed.
  3. THE LOGIC SIDE HAS NO POWER (cable pulled, computer off), the battery side is alive.
  4. THE BATTERY SIDE HAS NO POWER, the logic side and the CAN bus are alive.
  5. THE CABLE IS MISSING but the logic side has power: the stop line is not driven.
  7. THE HARDWARE OVERCURRENT TRIP HAS FIRED (since 2026-11-29): the gate driver must be held off whatever the FPGA asks.
  6. A USB CABLE IS PLUGGED IN (since 2026-11-28 the board has a USB-C socket on the battery side, for writing the
     flash). The gate driver must then be held off, whatever else is true: the cable joins the battery's negative
     to the computer's ground.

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
  - A net an FPGA pin is on: when the FPGA is not driving, the pin is a pull-down of up to 150 uA. With only a resistor
    to ground, or nothing, the net is LOW. With a resistor R to a live supply it sits at (the supply's least, 3.22 V)
    - 150 uA x R, and counts as HIGH only if that is above the highest input-high level of the chips that read it:
    0.7 x 3.39 V = 2.37 V (ADS7038 SBAS979C p5, ADS1220 p8, ICM-42688-P p14; the gate driver needs only 1.5 V,
    SLVSDY6A p12). When the FPGA is driving, the level is the FPGA's business: "driven".
  - An OR gate (SN74LVC1G32): HIGH if either input is; the flip-flop of the overcurrent trip (SN74LVC1G74): Q_N is LOW
    once tripped, otherwise "undetermined" (its power-up state is not stated in its datasheet, SN74LVC1G74 p10).
  - A resistor between two signal nets passes the level along (the 1 kohm into the FPGA, the 10 kohm into the
    delay capacitor: in the end the capacitor reaches whatever feeds it).
  - Anything else with only resistors: to ground LOW, to a live supply HIGH, neither "floating", which fails.
  - One resistor to a live supply AND one to ground (a divider): the voltage is worked out, for the lowest the supply
    may be, and counts as HIGH only if it is above the highest threshold of the Schmitt inverter that reads it.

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

PULL_DOWN_MAX = 150e-6        # A, an ECP5 pin's own pull-down while it is configuring, most (FPGA-DS-02012 v3.4, p54, IPD)
RAIL_MIN = 3.22               # V, the least the 3.3 V regulator gives: 0.588 V reference (TLV62569 p4) x 553 / 100, less 1 % resistors
READS_HIGH_ABOVE = 0.7 * 3.39 # V: 0.7 x the most the rail gives (0.612 V reference x 5.53 x 1.0); see "How a level is derived"
READS_LOW_BELOW = 0.8         # V: DRV8353 logic inputs (SLVSDY6A page 12) and the SN74LVC2G08 at 3.3 V (SCES198N)
GROUNDS = {"GND", "GND_F"}
SUPPLY_OF = {"+3V3": "battery", "+1V1": "battery", "+2V5": "battery", "+12V": "battery", "+5V": "battery", "+5V_F": "logic", "+5V_USB": "usb", "+3V3_FT": "usb"}
# The lowest each supply may be, for dividers. 4.4 V: what a long or thin USB cable may leave of the computer's 5 V. That
# figure is from memory of the USB standard, which was not read: logged as unverified in ../datasheet-log.md.
SUPPLY_MIN = {"+5V_USB": 4.4}
# SN74LVC1G14, the highest its rising threshold can be (SCES218AA page 7): 1.87 V at a 3 V supply, 3.33 V at 5.5 V. At
# this board's 3.3 V (3.46 V at most) a straight line between the two gives 2.14 V.
SCHMITT_HIGH_ABOVE = 1.87 + (3.46 - 3.0) / (5.5 - 3.0) * (3.33 - 1.87)
STATES = {  # name: (which sides have power, is the FPGA driving, are edges reaching the watchdog, is the stop line driven high)
    "fpga_not_driving": ({"battery", "logic"}, False, False, True),
    "fpga_hung":        ({"battery", "logic"}, True, False, True),
    "logic_dead":       ({"battery"}, True, True, False),
    "battery_dead":     ({"logic"}, False, False, True),
    "cable_missing":    ({"battery", "logic"}, True, True, False),
    "usb_plugged":      ({"battery", "logic", "usb"}, True, True, True),
    "tripped":          ({"battery", "logic"}, True, True, True),
}

PARTS = [dict(ref=ref, lib=lib_id, value=value, nets=nets, note=note) for _, ref, lib_id, value, _, nets, _, note in circuit.PARTS]
for p in PARTS:
    p["names"] = {number: name for _, number, name, *_ in schlib.symbol_pins(circuit.symbol(p["lib"]), p["lib"].split(":")[1])}
    p["pin"] = {name: p["nets"].get(number) for number, name in p["names"].items()}
FPGA = next(p for p in PARTS if p["value"].startswith("LFE5U"))
FPGA_NETS = {n for n in FPGA["nets"].values() if n and n not in SUPPLY_OF and n not in GROUNDS and n != "+2V5_AUX"}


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
            if p["value"].startswith("SN74LVC1G08") and name == "Y":
                a, b = (resting(p["pin"][x], state, seen) for x in "AB")
                if "low" in (a[0], b[0]):
                    which = p["pin"]["A" if a[0] == "low" else "B"]
                    return "low", f"{p['ref']} AND gate: {which} is LOW ({(a if a[0] == 'low' else b)[1]})"
                if a[0] == b[0] == "high":
                    return "high", f"{p['ref']} AND gate: both inputs HIGH"
                return "driven", f"{p['ref']} AND gate: depends on {p['pin']['A']} and {p['pin']['B']}"
            if p["value"].startswith("SN74LVC1G32") and name == "Y":
                a, b = (resting(p["pin"][x], state, seen) for x in "AB")
                if "high" in (a[0], b[0]):
                    return "high", f"{p['ref']} OR gate: {p['pin']['A' if a[0] == 'high' else 'B']} is HIGH"
                if a[0] == b[0] == "low":
                    return "low", f"{p['ref']} OR gate: both inputs LOW ({a[1]}; {b[1]})"
                return "driven", f"{p['ref']} OR gate: depends on {p['pin']['A']} and {p['pin']['B']}"
            if p["value"].startswith("SN74LVC1G74") and name == "Q_N":
                if state == "tripped":
                    return "low", f"{p['ref']} trip latch: an overcurrent pulled PRE_N low, so Q_N is LOW until the FPGA clocks it"
                return "undetermined", f"{p['ref']} trip latch: armed or tripped, whichever it was left in (power-up state not stated)"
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
            return "low", f"{downs[0][2]}, and the FPGA's own pull-down"
        if ups and not downs:
            volts = RAIL_MIN - PULL_DOWN_MAX * min(x[1] for x in ups)
            return ("high" if volts > READS_HIGH_ABOVE else "floating",
                    f"{ups[0][2].split(' to ')[0]} up against the FPGA's pull-down: {RAIL_MIN} V - {PULL_DOWN_MAX * 1e6:.0f} uA x {ups[0][2].split(' ')[1]} = {volts:.2f} V, "
                    f"{'above' if volts > READS_HIGH_ABOVE else 'NOT above'} {READS_HIGH_ABOVE:.2f} V")
        if not pulls and not through:
            return "low", "only the FPGA's own pull-down holds it: no resistor"
    for other, p in through:
        level, why = resting(other, state, seen)
        if level != "floating":
            return level, f"through {p['ref']} {p['value']} from {other} ({why})"
    if len({level for level, _, _ in pulls}) == 1:
        return pulls[0][0], pulls[0][2]
    if len(pulls) == 2 and {level for level, _, _ in pulls} == {"low", "high"}:        # a divider
        up, down = (next(x for x in pulls if x[0] == level) for level in ("high", "low"))
        supply = up[2].split(" to ")[1]
        if supply in SUPPLY_MIN:
            volts = SUPPLY_MIN[supply] * down[1] / (up[1] + down[1])
            return ("high" if volts > SCHMITT_HIGH_ABOVE else "floating",
                    f"divider {up[2].split(' to ')[0]} over {down[2].split(' to ')[0]}: {SUPPLY_MIN[supply]} V x {down[1] / 1e3:g} / {(up[1] + down[1]) / 1e3:g} = {volts:.2f} V, "
                    f"{'above' if volts > SCHMITT_HIGH_ABOVE else 'NOT above'} the {SCHMITT_HIGH_ABOVE:.2f} V the inverter is sure to read as high")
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
       + [("DRV8353RS", f"IN{side}{p}", "high", "DRV page 30, table 1") for p in "ABC" for side in "HL"] \
       + [("ADS1220", "CS_N", "low", "ADS1220 p3"), ("ICM-42688-P", "AP_CS", "low", "ICM-42688-P p20"),
          ("UCC27524", "INA", "high", "UCC27524 p3: the brake resistor's switch"), ("UCC27524", "INB", "high", "UCC27524 p3: the holding brake's coil"),
          ("TPS2553", "EN", "high", "TPS2553 p4: the sensor supply")]
checked = 0
for value, pin, active, source in INPUTS:
    inactive = "high" if active == "low" else "low"
    for p, net in pin_net(value, pin):
        level, why = resting(net, "fpga_not_driving")
        checked += 1
        report(level == inactive, f"FPGA loading or blank: {p['ref']} {value} {pin} (active {active}, {source}) on {net} rests {level.upper()}"
               f"{'' if level == inactive else ', must be ' + inactive.upper()} ({why})")
report(checked == 15, f"{checked} control inputs found and checked (15 expected: 5 chip selects, enable, 6 switch commands, the two brake drivers, the sensor supply)")
by_hand = 3.22 - 150e-6 * 2.2e3
net = pin_net("ADS1220", "CS_N")[0][1]
level, why = resting(net, "fpga_not_driving")
report(abs(by_hand - 2.89) < 1e-3 and f"{by_hand:.2f} V" in why and level == "high",
       f"by hand: 3.22 V - 150 uA x 2.2 kohm = {by_hand:.2f} V on a chip select, above the 2.37 V its converter reads as high; worked out here: {why}")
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
# ---- 6. a USB cable is plugged in
level, why = resting(enable, "usb_plugged")
report(level == "low", f"USB cable plugged in, everything else saying run: ENABLE rests {level.upper()}, in hardware, whatever the FPGA does ({why})")
by_hand = 4.4 * 47 / 57
sense = next((p["nets"] for p in PARTS if p["note"] == "USB present, lower"), None)
level, why = resting(next(n for n in sense.values() if n not in GROUNDS), "usb_plugged") if sense else ("floating", "no such part")
report(sense and abs(by_hand - 3.628) < 1e-3 and f"{by_hand:.2f} V" in why and level == "high",
       f"by hand: a weak cable's 4.4 V x 47 / 57 = {by_hand:.2f} V on the inverter's input; worked out here: {why}")
gate = next(p for p in PARTS if p["note"] == "enable gates 2")
for state in ("fpga_hung", "cable_missing"):
    level, why = resting(gate["pin"]["2B"], state)
    report(level == "high", f"no USB cable ({state.replace('_', ' ')}): {gate['pin']['2B']} rests {level.upper()}, so the lock-out does not hold the bridge off by itself ({why})")
# ---- 7. the overcurrent trip has fired
level, why = resting(enable, "tripped")
report(level == "low", f"overcurrent trip latched, the FPGA and everything else saying run: ENABLE rests {level.upper()}, in hardware ({why})")
# (2026-12-06, audit 1.5: the trip now also holds the six switch commands low at the gate driver, through the trip gates,
# whatever the FPGA puts on its side of them)
held = []
for ph in "ABC":
    for side in "HL":
        part_, net = pin_net("DRV8353RS", f"IN{side}{ph}")[0]
        level, why = resting(net, "tripped")
        held.append((net, level, why))
report(all(level == "low" for _, level, _ in held),
       "trip latched, the FPGA driving its switch commands: all six of the gate driver's command pins rest LOW, in hardware ("
       + "; ".join(f"{net} {level.upper()}" for net, level, _ in held) + f"; e.g. {held[0][2]})")
print("        Not covered: the watchdog's output at power-up before its first edge (not stated in its datasheet); a supply while it")
print("        rises or falls; a USB cable whose 5 V is under 4.4 V; an FPGA that is alive and wrong. \"Ends LOW once the delay has run\" is the steady state, not a simulation.")
sys.exit(0 if ok else 1)
