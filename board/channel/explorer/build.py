#!/usr/bin/env python3
"""Make the schematic explorer: one web page that shows the channel's blocks, their parts and how they join.

Run:  python3 board/channel/explorer/build.py
It reads ../circuit.py (the circuit itself: every part and the net on every pin) and page.html (the page's
layout and script), and writes schematic-explorer.html beside this file. Nothing is typed twice: the parts,
their values, their notes and their nets all come from circuit.py. Only the plain-language text for each block,
each supply rail and each kind of part is written here, in BLOCKS, RAILS and KINDS. That text is taken from the
comments in circuit.py; it states no datasheet figure that is not already there.

What the page does not show: where parts sit on the board, the tracks, or KiCad's drawn schematic
(kicad/channel.kicad_sch, a grid of parts with a label on every pin). It is a reading aid, not a check, and it
is not part of `make check`.
"""
import collections
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import circuit  # noqa: E402

# id -> (name, family, one line, paragraphs, [(term, meaning)])
# family: path = carries the motor's power; control; sensing; supply; link = talks to the outside
BLOCKS = {
    "entry": ("Battery entry", "path", "Lets the battery in safely, and can switch it off.",
              ["The battery's two wires arrive here. On the way to the rest of the board the current passes, in order: a fuse, a surge diode, "
               "a current-sense resistor and a switch MOSFET. In the negative wire a second MOSFET blocks a battery connected backwards.",
               "A controller chip (TPS48111) drives the switch. When the board turns on, it holds the switch half on for about 30 ms so the big "
               "capacitors fill gently, at about 1 A, instead of with a bang. It also trips the switch on too much current: after 1 ms at 75 A, "
               "and at once at 120 A.",
               "A push button turns the board on. The FPGA then holds it on (POWER_HOLD), and can let go to turn the board off."],
              [("Fuse", "A part that melts open if far too much current flows for too long. The last line of defence."),
               ("Surge diode", "A diode that stays off at normal voltage and conducts above about 64 V, to soak up short spikes."),
               ("Inrush", "The rush of current into empty capacitors at switch-on. The gentle start limits it."),
               ("Body diode", "Every MOSFET has a diode built in, from source to drain. Here it decides which way current can flow when the MOSFET is off.")]),
    "power": ("Power stage", "path", "Switches the battery onto the motor's three wires.",
              ["Three identical half-bridges, one for each motor wire (phase A, B and C). In each, a high-side MOSFET joins the battery supply "
               "(VBUS) to the phase node, and a low-side MOSFET joins the phase node to ground. Turning them on in turn, 20,000 times a second, "
               "sets the average voltage on that motor wire.",
               "Between each phase node and its motor wire sits a shunt: a very small resistor (0.5 milliohm) whose tiny voltage tells the "
               "sensing block how much current flows.",
               "Six large capacitors sit across the supply. They carry the pulsing part of the current the bridges draw, so the battery's long "
               "wires do not have to."],
              [("MOSFET", "A transistor used as a switch. A voltage on its gate pin turns the path between drain and source on or off."),
               ("Half-bridge", "Two switches in series between supply and ground, with the output taken from the middle."),
               ("Phase", "One of the motor's three wires."),
               ("Shunt", "A very small, accurate resistor. The voltage across it is the current times its resistance.")]),
    "chopper": ("Brake resistor and holding brake", "path", "Burns off braking energy, and releases a joint's spring brake.",
                ["When the motor brakes it pushes energy back, and the supply voltage rises. Above about 57 V a MOSFET joins an external "
                 "resistor across the supply and the energy turns to heat there. It switches off again below about 55 V.",
                 "This works without the FPGA: a comparator watches the supply voltage and decides by itself. The FPGA can also switch it.",
                 "The second half drives a holding brake: a spring brake on a joint that is released only while its coil has current. With the "
                 "FPGA not driving, the coil is off and the brake holds."],
                [("Chopper", "A switch that turns a brake resistor on and off to hold the supply voltage down."),
                 ("Comparator", "A chip that compares two voltages and says which is higher."),
                 ("Flyback diode", "A diode across a coil. It gives the coil's current a path when the switch opens, so the voltage does not spike.")]),
    "driver": ("Gate driver", "control", "Turns the FPGA's on/off commands into the strong signals the six MOSFETs need.",
               ["A MOSFET's gate needs more voltage and more current than a logic chip can give, and the high-side gates must be driven above "
                "the battery voltage. The DRV8353RS does this for all six bridge MOSFETs.",
                "The FPGA sends it six commands (INH and INL for phases A, B, C) and sets it up over a serial link (SPI). The driver only "
                "works while its ENABLE pin is high. That pin is the end of the enable chain in the FPGA block: several safety conditions "
                "must all hold.",
                "The chip also contains a regulator and current amplifiers. Neither is used on this board."],
               [("Gate", "The control pin of a MOSFET."),
                ("Charge pump", "A small circuit that uses capacitors to make a voltage higher than its supply."),
                ("SPI", "A simple serial link: clock, data in, data out, and a chip-select wire for each chip.")]),
    "sense": ("Sensing", "sensing", "Measures the motor's currents, voltages and temperature, and turns them into numbers.",
              ["Three amplifiers (INA240A1) each read one shunt in the power stage and make its tiny voltage 20 times larger: 10 mV for "
               "every amp.",
               "Resistor dividers scale each motor wire's voltage down to something a 3.3 V chip can read. Each reading passes through a "
               "filter whose extra capacitor the FPGA can switch in or out.",
               "Two converters (ADS7038) turn these voltages into numbers for the FPGA. They sample at the same instant, so a pair of "
               "readings always belongs together. A thermistor beside the MOSFETs reports their temperature."],
              [("ADC / converter", "Analog-to-digital converter: turns a voltage into a number."),
               ("Divider", "Two resistors in series. The voltage at their middle is a fixed fraction of the voltage across both."),
               ("Filter", "A resistor and capacitor that smooth out fast noise."),
               ("Thermistor", "A resistor whose value changes with temperature.")]),
    "trip": ("Overcurrent trip", "control", "Shuts the bridge off on a dangerous current, without relying on the FPGA.",
             ["Six comparators watch the three current readings, two for each phase: one for too far up, one for too far down. The limits "
              "are 80 A in either direction.",
              "If any one trips, a latch remembers it and pulls the gate driver's ENABLE low through the last gate of the enable chain. "
              "The bridge stays off until the FPGA resets the latch with the current back in range."],
             [("Latch / flip-flop", "A one-bit memory. Once set, it stays set until it is reset."),
              ("Open drain", "An output that can only pull its wire low. Several can share one wire: any of them can pull it down.")]),
    "fpga": ("FPGA and enable chain", "control", "The board's brain: times the switching, reads the sensors, runs the protection, talks CAN.",
             ["An FPGA (Lattice ECP5) is a chip whose logic is set by a design file. Here it will time the MOSFET switching, read the "
              "converters, run the current control loop and speak CAN FD. That design is not written yet.",
              "Around it: a flash memory that holds its design, a 12 MHz oscillator for its clock, many small capacitors at its supply "
              "pins, three status lights and a spare expansion header.",
              "The enable chain is a row of AND gates. The gate driver may run only while ALL of these hold: the FPGA asks for it; the "
              "watchdog is being fed; the stop line says run; the cable side is present; no USB cable is plugged in; no overcurrent trip. "
              "A watchdog is a timer the FPGA must keep restarting. If the FPGA stops, the timer runs out within about a millisecond.",
              "Resistors hold every important line at its safe level while the FPGA is blank, loading or unpowered."],
             [("FPGA", "Field-programmable gate array: a chip of logic blocks wired up by a design file loaded at power-on."),
              ("AND gate", "A logic chip whose output is high only while all its inputs are high."),
              ("Watchdog", "A timer that must be restarted again and again. If the restarts stop, it signals that something has hung."),
              ("Pull-up / pull-down", "A resistor to the supply or to ground that sets a wire's level when nothing is driving it."),
              ("Decoupling capacitor", "A small capacitor right beside a chip's supply pin. It supplies the short gulps of current the chip takes.")]),
    "supply": ("Supplies", "supply", "Makes the low voltages the chips need from the battery's 50 V.",
               ["A chain of regulators, each stepping the voltage down: battery supply to 12 V, 12 V to 5 V, then 5 V to 3.3 V and 1.1 V, "
                "and 3.3 V to 2.5 V.",
                "A switch-over chip picks the USB cable's 5 V when a cable is plugged in, and the board's own 5 V otherwise. So the logic "
                "can run from a cable alone, with no battery.",
                "The FPGA needs its supplies in a set order: 3.3 V first. The 3.3 V regulator's power-good output switches on the 1.1 V and "
                "2.5 V regulators.",
                "A last pair of chips makes the supply for the encoders and Hall sensors: 5 V or 3.3 V, chosen by the FPGA, with a current limit."],
               [("Regulator", "A circuit that makes a steady, lower voltage from a higher one."),
                ("Buck / switching regulator", "A regulator that switches rapidly and smooths the result with an inductor. It wastes little power."),
                ("Inductor", "A coil. It resists changes in current, which is what lets a switching regulator smooth its output."),
                ("Power good", "An output that says a regulator's voltage has reached its proper level.")]),
    "encoder": ("Position sensors", "sensing", "Reads where the motor and the joint are.",
                ["Two encoder ports, one meant for the motor and one for the joint. Each takes an incremental encoder (pulses A, B and Z) or "
                 "an absolute one that is read with a clock and a data line. Receiver chips turn each pair of wires into one logic signal "
                 "for the FPGA.",
                 "A third connector takes the motor's three Hall sensors and its thermistor. A fourth takes two limit switches, wired so "
                 "that a broken wire reads as \"at the limit\".",
                 "Small diodes at the connectors clamp static electricity from cables."],
                [("Encoder", "A sensor that reports how far a shaft has turned."),
                 ("Differential pair", "A signal sent on two wires as opposites. Noise hits both alike and cancels out."),
                 ("Hall sensor", "A sensor that detects a magnet. Three of them tell roughly where the motor's rotor is."),
                 ("ESD", "Electrostatic discharge: the spark of static from a hand or a cable.")]),
    "sensors": ("Force, motion, identity", "sensing", "A force sensor input, a motion sensor, and a chip with a unique number.",
                ["A 24-bit converter (ADS1220) reads a load cell: a strain-gauge bridge whose tiny signal changes with force.",
                 "A motion sensor (ICM-42688-P) has a gyroscope and an accelerometer, for balance.",
                 "An identity memory (24AA025E48) carries a unique number written at the factory, so the robot can tell its boards apart.",
                 "All three talk to the FPGA over serial links."],
                [("Load cell", "A metal part with strain gauges on it. It bends slightly under force, and its resistance changes."),
                 ("I2C", "A two-wire serial link (clock and data) that several chips can share.")]),
    "usb": ("USB", "link", "One cable powers the logic and loads the FPGA's design.",
            ["A USB-C socket and a bridge chip (FT232HQ). The bridge turns USB into JTAG, the four-wire port through which the FPGA's "
             "flash memory is written.",
             "The cable's 5 V can power the board's logic with no battery connected (through the switch-over in the supplies block).",
             "A lock-out keeps the motor off whenever a cable is plugged in: the cable's 5 V, through an inverter, takes away one of "
             "the enable chain's conditions. This is in hardware, whatever the FPGA does."],
            [("JTAG", "A four-wire port for testing and programming chips."),
             ("Ferrite bead", "A part that passes steady current and blocks radio-frequency noise."),
             ("Bridge chip", "A chip that translates between two kinds of link.")]),
    "isolation": ("Isolation", "link", "Passes signals between the battery side and the cable side with no electrical connection.",
                  ["The motor side of the board sits at the battery's voltages and noise. The CAN cable to the rest of the robot must "
                   "not share that. One isolator chip (ISO7763) carries three signals each way across a 3 mm gap in the board's copper.",
                   "What crosses: CAN data in both directions, the stop line (RUN), and a signal that tells the battery side when the "
                   "cable side has lost power (LOGIC_LOST).",
                   "If one side has no power, the isolator's outputs go high. Every signal is arranged so that high is the harmless level."],
                  [("Isolator", "A chip that passes a signal across a gap with no wire joining the two sides."),
                   ("Recessive", "The resting level of a CAN bus, when no one is sending.")]),
    "logic": ("CAN side", "link", "The cable to the rest of the robot: CAN bus, 5 V and a stop line.",
              ["Two identical connectors, wired pin to pin, so the cable can go on to the next board. Each carries 5 V and ground for "
               "this side's chips, the two CAN bus wires and the stop line.",
               "A CAN driver chip (TCAN1044AV) puts the FPGA's data onto the bus and reads it back. The stop line must be driven high "
               "to run: a broken or unplugged cable stops the bridge.",
               "A jumper fits the 120 ohm end-of-bus resistor on the last board of a cable only. A fourth connector is for a tool tip "
               "that is one more device on the same bus."],
              [("CAN", "A two-wire bus, made for vehicles, that many devices share. CAN FD is its faster version."),
               ("Termination", "A resistor at each end of a bus that stops signals from echoing.")]),
}

# net -> (plain name, what it is). Only nets that carry supply; everything else is a signal.
RAILS = {
    "BATT_P": ("Battery +", "The battery's positive wire, where it is soldered on."),
    "BATT_N": ("Battery −", "The battery's negative wire, before the reverse-battery MOSFET."),
    "BATT_F": ("Battery, after the fuse", "Battery positive once it has passed the fuse."),
    "VBUS": ("Bus supply", "The battery's voltage after the switch, up to 50.4 V. It feeds the power stage and the first regulator."),
    "+12V": ("12 V", "Made from the bus supply by the first regulator (LM5164). Feeds the 5 V regulator and the brake drivers."),
    "+5V_BUCK": ("5 V from the battery", "Made from 12 V by the second regulator (TPS62933)."),
    "+5V_USB": ("5 V from the USB cable", "The cable's 5 V after its ferrite bead."),
    "+5V": ("5 V", "Whichever of the two 5 V sources the switch-over chose. Feeds the 3.3 V and 1.1 V regulators."),
    "+3V3": ("3.3 V", "The main logic supply. Nearly every chip uses it."),
    "+1V1": ("1.1 V", "The FPGA's core supply."),
    "+2V5": ("2.5 V", "The FPGA's auxiliary supply, from a small regulator fed by 3.3 V."),
    "+2V5_AUX": ("2.5 V, filtered", "The 2.5 V after a ferrite bead, at the FPGA's pins."),
    "+3V3_OSC": ("3.3 V, filtered", "3.3 V after a ferrite bead, for the FPGA's oscillator."),
    "+3V3_FT": ("3.3 V from the USB bridge", "Made inside the USB bridge chip from the cable's 5 V, for its own pins."),
    "+V_SENS": ("Sensor supply", "5 V or 3.3 V for the encoders and Hall sensors, switched and current-limited."),
    "+5V_F": ("5 V, cable side", "Comes in on the CAN cable. Powers the chips on the far side of the isolation gap."),
    "GND": ("Ground", "The battery side's zero-volt reference. Every battery-side voltage is measured against it."),
    "GND_F": ("Ground, cable side", "The zero-volt reference on the far side of the isolation gap. It is not joined to the battery side's ground."),
}
RAIL_ORDER = ["BATT_P", "BATT_F", "VBUS", "+12V", "+5V_BUCK", "+5V_USB", "+5V", "+3V3", "+1V1", "+2V5", "+2V5_AUX", "+3V3_OSC", "+3V3_FT",
              "+V_SENS", "GND", "BATT_N", "+5V_F", "GND_F"]

# reference prefix -> (name, what such a part does). General descriptions, not any one part's figures.
KINDS = {
    "R": ("Resistor", "Limits current, or divides a voltage. Marked in ohms. Also used to hold a wire at a resting level (a pull-up or pull-down)."),
    "C": ("Capacitor", "Stores a little charge. Smooths a supply, filters noise, or sets a time together with a resistor. Marked in farads (n = billionths, u = millionths)."),
    "L": ("Inductor", "A coil that resists changes in current. The smoothing part of a switching regulator."),
    "FB": ("Ferrite bead", "Passes steady current and blocks radio-frequency noise. Keeps one chip's noise off another's supply."),
    "D": ("Diode or light", "Lets current flow one way only. Used here to clamp spikes and static, and as status lights (LEDs)."),
    "Q": ("MOSFET", "A transistor used as a switch: a voltage on its gate turns the path between drain and source on or off."),
    "U": ("Chip", "An integrated circuit: many transistors in one package doing one job, such as an amplifier, a regulator or a logic gate."),
    "J": ("Connector", "Where a wire or cable joins the board."),
    "JP": ("Solder jumper", "Two pads joined by a thin bridge of copper. Cutting it changes how the circuit is set up."),
    "Y": ("Oscillator", "Makes a steady clock signal that paces a chip."),
    "F": ("Fuse", "Melts open if far too much current flows."),
    "TH": ("Thermistor", "A resistor whose value changes with temperature."),
}

# where each block sits on the map: column 0 to 4, row 0 to 3
PLACE = {"entry": (1, 0), "chopper": (2, 0), "power": (3, 0), "supply": (1, 1), "trip": (2, 1), "driver": (3, 1), "sense": (4, 1),
         "usb": (0, 2), "isolation": (1, 2), "fpga": (2, 2), "encoder": (3, 2), "sensors": (4, 2), "logic": (1, 3)}
# the short name printed in each box of the map
SHORT = {"entry": "Battery entry", "chopper": "Brake resistor", "power": "Power stage", "supply": "Supplies", "trip": "Overcurrent trip",
         "driver": "Gate driver", "sense": "Sensing", "usb": "USB", "isolation": "Isolation", "fpga": "FPGA", "encoder": "Position sensors",
         "sensors": "Force, motion, ID", "logic": "CAN side"}


def kind(ref):
    return re.match(r"[A-Z]+", ref).group()


def main():
    parts, where = [], {}
    for group, ref, _, value, _, nets, datasheet, note in circuit.PARTS:
        if ref == "J6":                       # the USB socket is listed in circuit.py's FPGA group only to keep its name
            group = "usb"
        pins = collections.OrderedDict()
        for pin, net in nets.items():
            if net:
                pins.setdefault(net, []).append(pin)
        parts.append({"r": ref, "g": group, "k": kind(ref), "v": value, "n": note, "d": datasheet or "", "p": [[net, p] for net, p in pins.items()]})
        where[ref] = group
    unknown = {p["g"] for p in parts} ^ set(BLOCKS)
    if unknown:
        sys.exit(f"build.py: blocks in circuit.py and in BLOCKS differ: {sorted(unknown)}")
    if {p["k"] for p in parts} - set(KINDS):
        sys.exit(f"build.py: a kind of part with no description: {sorted({p['k'] for p in parts} - set(KINDS))}")
    on_net = collections.defaultdict(set)
    for p in parts:
        for net, _ in p["p"]:
            on_net[net].add(p["g"])
    rails = {n for n in on_net if n.startswith("+") or n in RAILS}
    missing = sorted(n for n in rails if n not in RAILS)
    if missing:
        sys.exit(f"build.py: supply nets with no description in RAILS: {missing}")
    links = collections.defaultdict(list)       # (block, block) -> signal nets they share
    for net, groups in sorted(on_net.items()):
        if net in rails:
            continue
        for a in groups:
            for b in groups:
                if a < b:
                    links[(a, b)].append(net)
    data = {
        "blocks": [{"id": k, "name": v[0], "family": v[1], "line": v[2], "text": v[3], "terms": v[4], "at": PLACE[k], "short": SHORT[k]} for k, v in BLOCKS.items()],
        "parts": parts,
        "rails": [{"net": n, "name": RAILS[n][0], "text": RAILS[n][1]} for n in RAIL_ORDER if n in on_net],
        "kinds": [{"k": k, "name": v[0], "text": v[1]} for k, v in KINDS.items()],
        "links": [{"a": a, "b": b, "nets": nets} for (a, b), nets in sorted(links.items())],
    }
    left_out = sorted(set(RAILS) & set(on_net) - set(RAIL_ORDER))
    if left_out:
        sys.exit(f"build.py: rails described but not in RAIL_ORDER: {left_out}")
    page = (HERE / "page.html").read_text()
    if page.count("/*DATA*/") != 1:
        sys.exit("build.py: page.html must contain /*DATA*/ exactly once")
    out = HERE / "schematic-explorer.html"
    body = page.replace("/*DATA*/", json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))
    # page.html holds only the page's content. Wrapped here into a whole document, so the file opens by itself in
    # any browser, offline (the fonts then fall back to the system's).
    out.write_text('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                   '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                   "<style>body{margin:0}[hidden]{display:none!important}</style>\n</head>\n<body>\n" + body + "\n</body>\n</html>\n")
    print(f"wrote {out.relative_to(HERE.parent.parent.parent)}: {len(parts)} parts in {len(BLOCKS)} blocks, {len(on_net)} nets "
          f"({len(rails)} supply), {len(links)} pairs of blocks joined by signals, {out.stat().st_size // 1024} kB")


if __name__ == "__main__":
    main()
