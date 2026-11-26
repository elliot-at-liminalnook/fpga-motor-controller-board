#!/usr/bin/env python3
"""What does every control input rest at when one side of the board has no power?

The board has two sides joined only by three isolator chips: the FPGA's side
(supply +3V3_F) and the power side (supply +3V3). Either can be dead while
the other is alive: the FPGA board unplugged, or the battery not connected.
Nothing is then telling the control inputs what to do, so each one rests at
whatever the parts on the board make it. This script works that resting
level out from circuit.py and fails if it is the wrong one.

Two terms. An input is "active low" when LOW is the level that makes it act
(a chip select written CS or nSCS: low means "you are selected"), and
"active high" when HIGH does. The "inactive" level is the other one: the
level at which the input asks for nothing. That is what a dead side must give.

How a resting level is derived, from the parts alone:
  - If an isolator output drives the net, and the isolator's INPUT side is the
    dead one, the output goes to the part's default: HIGH for ISO776x, LOW for
    ISO776xF (TI SLLSER1H, table 7-2, page 29). Which side a pin is on comes
    from its number: 1 to 8 are side 1, 9 to 16 are side 2 (pages 3 and 4).
  - A resistor to a supply or to ground on the same net does NOT change that.
    An isolator output is driven: it holds its level through about 20 ohms
    (figure 7-3, page 29), and a 10 kOhm resistor cannot pull against it.
  - If no isolator drives the net, a resistor to a live supply makes it HIGH
    and a resistor to ground makes it LOW. With neither, it is "floating":
    nothing on the board sets it, and that fails.
  - If the isolator's OUTPUT side is the dead one, the datasheet says only
    "undetermined", and so does this script.

Run with no argument it checks circuit.py beside it. Given the path of
another circuit.py it checks that one instead:  python3 failsafe.py /path/to/circuit.py

Not covered: the moments while a supply is rising or falling (the isolator's
outputs are undetermined between 1.7 and 2.25 V, note 1 on page 29); an FPGA
that is powered and drives a wrong level; a broken wire on the power side;
and the driver chip's own 100 kOhm pull-downs (DRV page 12), which are inside
the chip and not in circuit.py. Only what the parts in circuit.py decide.
"""
import pathlib
import re
import sys

if len(sys.argv) > 1:
    sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve().parent))
else:
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
import circuit  # noqa: E402
import schlib  # noqa: E402

FPGA_SUPPLY, POWER_SUPPLY = "+3V3_F", "+3V3"
GROUNDS = {"GND", "GND_F"}

# Every control input on the board's chips, with the level that makes it act and where that was read.
# DRV = TI SLVSDY6A, ADC = TI SBAS979C, SW = TI SCES323R. Page numbers are PDF pages.
# (part value, pin name, active level, what the inactive level means, source)
INPUTS = [
    ("DRV8353RS", "nSCS", "low", "driver not selected: it lets go of the shared data line",
     "DRV page 9: 'A logic low on this pin enables serial interface communication'; page 18: SDO high impedance 10 ns after nSCS goes high"),
    ("ADS7038", "CS", "low", "converter not selected: it lets go of the shared data line",
     "ADC page 3, table 5-1: 'active low... SDO goes hi-Z when CS is high'"),
    ("DRV8353RS", "ENABLE", "high", "driver asleep, every MOSFET off", "DRV page 53"),
] + [("DRV8353RS", f"IN{side}{p}", "high", "that MOSFET off", "DRV page 30, table 1 (6x PWM mode: INHx and INLx both low gives both gates low)")
     for p in "ABC" for side in "HL"]
# The six SN74LVC1G66 switches have an active-high control pin too (SW page 3), but either position is a
# safe one (a slower or a faster filter), so they are not held to a level here.

# Outputs towards the FPGA, and what the FPGA must read when the POWER side is dead.
TO_FPGA = [
    ("nFAULT_F", "low", "the FPGA reads 'fault' (nFAULT is low during a fault, DRV page 9)"),
]

PARTS = [dict(ref=ref, lib=lib_id, value=value, nets=nets) for _, ref, lib_id, value, _, nets, _, _ in circuit.PARTS]
for p in PARTS:
    p["names"] = {number: name for _, number, name, *_ in schlib.symbol_pins(circuit.symbol(p["lib"]), p["lib"].split(":")[1])}


def isolator_default(value):
    """'low' for an F part, 'high' for one without, None if this is not one of the isolators."""
    m = re.fullmatch(r"ISO776\d(F?)(DW|DBQ)", value)
    return None if not m else ("low" if m.group(1) else "high")


def resting(net, dead):
    """(level, reason) for a net when the supply rail `dead` has no power."""
    for p in PARTS:
        default = isolator_default(p["value"])
        if default is None:
            continue
        for number, name in p["names"].items():
            if p["nets"].get(number) != net or not name.startswith("OUT"):
                continue
            supply = {"1": p["nets"]["1"], "2": p["nets"]["16"]}            # pin 1 is VCC1, pin 16 is VCC2
            out_side = "1" if int(number) <= 8 else "2"
            in_side = "2" if out_side == "1" else "1"
            if supply[out_side] == dead:
                return "undetermined", f"{p['ref']} {p['value']} pin {number}: its output side has no power"
            if supply[in_side] == dead:
                return default, f"{p['ref']} {p['value']} pin {number}: input side dead, default {default.upper()}"
            return "driven", f"{p['ref']} {p['value']} pin {number}: both sides powered"
    pulls = set()
    for p in PARTS:
        if p["lib"] == "Device:R" and net in p["nets"].values():
            other = next(n for n in p["nets"].values() if n != net)
            if other in GROUNDS:
                pulls.add(("low", f"{p['ref']} {p['value']} to {other}"))
            elif other in (FPGA_SUPPLY, POWER_SUPPLY) and other != dead:
                pulls.add(("high", f"{p['ref']} {p['value']} to {other}"))
    if len({level for level, _ in pulls}) == 1:
        level, why = sorted(pulls)[0]
        return level, f"no isolator drives it; {why}"
    return "floating", "nothing on the board sets it"


def report(passed, text):
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")
    return bool(passed)


ok = True
checked = 0
for value, pin, active, meaning, source in INPUTS:
    inactive = "high" if active == "low" else "low"
    for p in PARTS:
        if p["value"] != value:
            continue
        for number, name in p["names"].items():
            if name != pin:
                continue
            net = p["nets"][number]
            level, why = resting(net, FPGA_SUPPLY)
            checked += 1
            ok &= report(level == inactive, f"FPGA side unpowered: {p['ref']} {value} {pin} (active {active}) on {net} rests {level.upper()}"
                         f"{'' if level == inactive else ', must be ' + inactive.upper()} ({why})")
            if level != inactive:
                print(f"        the inactive level means: {meaning}. Source: {source}")
ok &= report(checked == 10, f"{checked} control inputs found and checked (10 expected: 3 chip selects, enable, 6 switch commands)")
for net, wanted, meaning in TO_FPGA:
    level, why = resting(net, POWER_SUPPLY)
    ok &= report(level == wanted, f"power side unpowered: {net} rests {level.upper()}, so {meaning} ({why})"
                 if level == wanted else f"power side unpowered: {net} rests {level.upper()}, must be {wanted.upper()} ({why})")
level, why = resting("MISO_F", POWER_SUPPLY)
print(f"        power side unpowered: MISO_F rests {level.upper()} ({why}). Not a pass or fail: the FPGA reads all ones")
print("        or all zeros, which is not valid data either way. It must trust nFAULT_F, not the data line, to know.")
sys.exit(0 if ok else 1)
