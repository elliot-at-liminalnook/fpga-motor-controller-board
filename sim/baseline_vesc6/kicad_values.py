#!/usr/bin/env python3
"""Pull part values and wiring out of the KiCad schematic.

This is the link between the KiCad file and the circuit file. It asks
KiCad for the schematic's netlist (the list of every part and what each
pin connects to), then:

  1. checks that the parts the simulation relies on are wired the way the
     simulation assumes, and
  2. writes their values to kicad_values.inc, which power_stage.cir reads.

Change a resistor in KiCad and the simulation follows.
"""
import collections
import pathlib
import re
import subprocess
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).parent
SCHEMATIC = HERE / "kicad" / "VESC6_OPEN_HARDWARE.kicad_sch"
OUT = HERE / "out"
INC = HERE / "kicad_values.inc"

# Values the simulation uses. "same" means every listed part must have the
# same value; "sum" means they are in parallel and their values add.
VALUES = {
    "r_shunt": (["R32", "R29", "R24"], "same", "phase current shunts, ohms"),
    "r_gate": (["R33", "R34", "R30", "R31", "R25", "R26"], "same", "gate resistors, ohms (not used by this model)"),
    "r_div_top": (["R17", "R19", "R21", "R15"], "same", "voltage divider, upper resistor, ohms"),
    "r_div_bot": (["R18", "R20", "R22", "R16"], "same", "voltage divider, lower resistor, ohms"),
    "r_cfilt": (["R35", "R36", "R37"], "same", "current signal filter resistor, ohms"),
    "c_cfilt": (["C29", "C30", "C45"], "same", "current signal filter capacitor, farads"),
    "c_cfilt_slow": (["C71", "C72", "C73"], "same", "extra current filter capacitor, switched in for the slow setting, farads"),
    "c_pfilt": (["C65", "C66", "C67"], "same", "phase voltage filter capacitor, switched, farads"),
    "c_bulk": (["C48", "C49", "C50", "C51"], "sum", "bulk bus capacitors in parallel, farads"),
    "c_ceramic": (["C26", "C27", "C37", "C39", "C40", "C41", "C43", "C44"], "sum", "ceramic bus capacitors in parallel, farads"),
}

# One row per phase: the parts that make up that phase's leg and sensing.
PHASES = {
    #     high  low   shunt  amp   conn   top    bot    filtR  filtC
    "A": ("Q5", "Q6", "R32", "U7", "P10", "R17", "R18", "R35", "C29"),
    "B": ("Q3", "Q4", "R29", "U6", "P9", "R19", "R20", "R36", "C30"),
    "C": ("Q1", "Q2", "R24", "U5", "P8", "R21", "R22", "R37", "C45"),
}

# The switchable filters added by changes/01_switchable_filters.py.
FILTERS = {
    #     phase filter: switch, capacitor   current filter: switch, capacitor
    "A": ("U11", "C65", "U14", "C71"),
    "B": ("U12", "C66", "U15", "C72"),
    "C": ("U13", "C67", "U16", "C73"),
}
SWITCH_DECOUPLING = ["C68", "C69", "C70", "C74", "C75", "C76"]
# Which microcontroller pin drives each filter control line: (U1 pin number, port name).
FILTER_CONTROL = {"PHASE_FILTER": ("2", "PC13"), "CURR_FILTER": ("54", "PD2")}

PREFIX = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "": 1.0, "r": 1.0, "k": 1e3, "M": 1e6}


def parse_value(text):
    """Turn a schematic value such as '2k2', '0.0005R' or '4.7u_100v' into a number."""
    s = text.split("_")[0].strip()
    m = re.fullmatch(r"(\d+)([pnumkMrR])(\d+)", s)  # 2k2 means 2.2k
    if m:
        return float(f"{m[1]}.{m[3]}") * PREFIX[m[2] if m[2] in "M" else m[2].lower()]
    m = re.fullmatch(r"([\d.]+)([pnumkM]?)[RrFf]?", s)
    if not m:
        raise ValueError(f"cannot read value {text!r}")
    return float(m[1]) * PREFIX[m[2]]


def load_netlist():
    OUT.mkdir(exist_ok=True)
    xml = OUT / "netlist.xml"
    subprocess.run(
        ["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", str(xml), str(SCHEMATIC)],
        check=True, capture_output=True, timeout=120,
    )
    root = ET.parse(xml).getroot()
    values = {c.get("ref"): c.findtext("value") for c in root.find("components")}
    pins = collections.defaultdict(dict)       # part -> pin number -> net name
    functions = collections.defaultdict(dict)  # part -> pin number -> the pin's name on its symbol
    for net in root.find("nets"):
        for node in net.findall("node"):
            pins[node.get("ref")][node.get("pin")] = net.get("name")
            functions[node.get("ref")][node.get("pin")] = node.get("pinfunction") or ""
    return values, pins, functions


def wiring_checks(pins, functions):
    """Yield (description, passed) for each wiring fact the simulation assumes."""

    def nets(ref):
        return set(pins[ref].values())

    def between(ref, a, b):
        return nets(ref) == {a, b}

    for ph, (qh, ql, rs, amp, conn, rt, rb, rf, cf) in PHASES.items():
        sw = f"/DRV8301/SH_{ph}"
        motor = pins[conn]["1"]
        yield f"phase {ph}: {qh} switches the bus to the switch node", {"SUPPLY", sw} <= nets(qh)
        yield f"phase {ph}: {ql} switches the switch node to ground", {sw, "GND"} <= nets(ql)
        yield f"phase {ph}: shunt {rs} sits between switch node and motor connector {conn}", between(rs, sw, motor)
        yield f"phase {ph}: amplifier {amp} input + is on the switch-node side of the shunt", pins[amp]["8"] == sw
        yield f"phase {ph}: amplifier {amp} input - is on the motor side of the shunt", pins[amp]["1"] == motor
        yield f"phase {ph}: amplifier {amp} reference pins are split, one to supply and one to ground", {pins[amp]["3"], pins[amp]["7"]} == {"GND", "VCC"}
        yield f"phase {ph}: filter {rf} then {cf} follows the amplifier output", (
            between(rf, f"/power/C_{ph}", f"/power/CURR_{ph}") and between(cf, f"/power/CURR_{ph}", "GND") and pins[amp]["5"] == f"/power/C_{ph}"
        )
        yield f"phase {ph}: divider {rt} over {rb} reads the switch node", (
            between(rt, sw, f"/DRV8301/SENS_{ph}") and between(rb, f"/DRV8301/SENS_{ph}", "GND")
        )
    yield "bus: divider R15 over R16 reads the supply", (
        between("R15", "SUPPLY", "/DRV8301/SENS_SUPPLY") and between("R16", "/DRV8301/SENS_SUPPLY", "GND")
    )
    for ref in VALUES["c_bulk"][0] + VALUES["c_ceramic"][0]:
        yield f"bus: capacitor {ref} is across the supply", between(ref, "SUPPLY", "GND")

    # Switchable filters. Switch pins: 1 and 2 are the two ends of the switch,
    # 4 is the control input, 5 is supply and 3 is ground (see datasheet-log.md).
    def supplied(ref):
        return pins[ref]["5"] == "VCC" and pins[ref]["3"] == "GND"

    for ph, (psw, pcap, csw, ccap) in FILTERS.items():
        sens, curr = f"/DRV8301/SENS_{ph}", f"/power/CURR_{ph}"
        mid = pins[psw]["1"]
        yield f"phase {ph}: filter capacitor {pcap} runs from the divider to switch {psw} pin 1", (
            between(pcap, sens, mid) and mid not in (sens, "GND", "VCC")
        )
        yield f"phase {ph}: switch {psw} pin 2 goes to ground", pins[psw]["2"] == "GND"
        yield f"phase {ph}: switch {psw} control pin 4 is on PHASE_FILTER", pins[psw]["4"] == "PHASE_FILTER"
        yield f"phase {ph}: switch {psw} is supplied, pin 5 on the logic supply and pin 3 on ground", supplied(psw)
        mid = pins[csw]["2"]
        yield f"phase {ph}: switch {csw} pin 1 is on the filtered current signal", pins[csw]["1"] == curr
        yield f"phase {ph}: filter capacitor {ccap} runs from switch {csw} pin 2 to ground", (
            between(ccap, mid, "GND") and mid not in (curr, "GND", "VCC")
        )
        yield f"phase {ph}: switch {csw} control pin 4 is on CURR_FILTER", pins[csw]["4"] == "CURR_FILTER"
        yield f"phase {ph}: switch {csw} is supplied, pin 5 on the logic supply and pin 3 on ground", supplied(csw)
    for ref in SWITCH_DECOUPLING:
        yield f"switch supply: decoupling capacitor {ref} is across the logic supply", between(ref, "VCC", "GND")
    for net, (pin, port) in FILTER_CONTROL.items():
        yield f"{net} is driven by microcontroller pin {pin}, named {port} on its symbol", (
            pins["U1"][pin] == net and functions["U1"][pin].startswith(port)
        )


def extract():
    """Return (params, checks). params maps name -> (number, refs, note)."""
    values, pins, functions = load_netlist()
    params = {}
    for name, (refs, how, note) in VALUES.items():
        numbers = [parse_value(values[r]) for r in refs]
        if how == "same":
            if len(set(numbers)) != 1:
                raise ValueError(f"{name}: expected equal values, got {dict(zip(refs, numbers))}")
            params[name] = (numbers[0], refs, note)
        else:
            params[name] = (sum(numbers), refs, note)
    return params, list(wiring_checks(pins, functions))


def write_inc(params):
    lines = [
        "* GENERATED by kicad_values.py from kicad/VESC6_OPEN_HARDWARE.kicad_sch.",
        "* Do not edit by hand. Change the schematic and run run.py again.",
    ]
    for name, (number, refs, note) in params.items():
        lines.append(f".param {name:10s} = {number:<12.6g} ; {note}. From {', '.join(refs)}")
    INC.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    params, checks = extract()
    write_inc(params)
    print(INC.read_text())
    for text, passed in checks:
        print(f"{'PASS' if passed else 'FAIL'}  {text}")
