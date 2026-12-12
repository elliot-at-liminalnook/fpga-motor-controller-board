"""Turns the board's description (board/dual/circuit.py) into the circuit the closed-loop simulation solves.

The point: the simulated board is not typed a second time. Every resistor, capacitor, MOSFET, amplifier, converter,
comparator and gate in the signal path is taken from circuit.PARTS, with its value and its nets. A part this file
has no model for stops the build, so a part added to the board cannot be silently left out of the simulation.

It writes build/board_gen.hpp: one C++ function that makes the same calls a person would make by hand
(b.R(...), b.fet(...), b.adc(...)). sim.cpp gives those calls their meaning.

WHAT IS LEFT OUT, each counted and printed by run.py:
  - decoupling capacitors between an ideal rail and ground (the 3.3 V rail is an ideal source here);
  - the gate driver's own supply pins and their capacitors (the driver is a behavioural model, not transistors);
  - pull resistors on a logic net that always has a driver in this simulation (the FPGA never lets go of a pin here);
  - whole blocks of the board that the rig stands in for (OUTSIDE, below): CAN and the stop line with their isolator,
    each channel's encoder port, the supplies, and the module's socket. The rig puts CAN frames and the encoders' signals straight on the
    FPGA's pins, drives RUN itself and has an ideal 3.3 V source, so nothing of those blocks is exercised. For the
    supplies that also leaves out of the simulated bus the 12 V regulator's two 2.2 uF input capacitors (4.4 uF beside
    39.6 uF of ceramics and 1.2 mF of bulk) and the regulators' own draw from the bus (about 0.2 A at most).
WHAT IS ADDED, because it is not on the board: the battery and its lead, the motors, and a fault switch across two
motor wires (the test rig). Their figures are in RIG below, each with where it comes from.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "board" / "dual"))
import circuit  # noqa: E402

# ---- figures that are not in circuit.py: the parts' behaviour, from their datasheets (PDF pages)
PART = {
    "fet_ron": 2.7e-3,        # ohm, IPB027N10N5 at VGS = 10 V, 100 A: 2.4 typical, 2.7 at most (Infineon Rev. 2.4, p4). The most is used.
    "fet_diode_v": 0.70,      # V  } the built-in diode as a knee and a slope through its one datasheet point,
    "fet_diode_r": 2.2e-3,    # ohm} 0.92 V at 100 A (p5). The 0.70 V knee is ASSUMED.
    "shunt": 0.5e-3,          # ohm, Bourns CSS2H-2512R-L500F (its value in circuit.py is read and compared with this)
    "amp_gain": 20.0,         # INA240A1 (SBOS662C p1)
    "amp_bw": 400e3,          # Hz, -3 dB, all gains (p5)
    "amp_slew": 2e6,          # V/s (p5)
    "amp_top": 0.05,          # V below its supply that the output can reach, typical (p5)
    "sw_ron": 7.5,            # ohm, SN74LVC1G66 on, typical at 3 V (SCES323R p7)
    "sw_on": 0.7, "sw_off": 0.3,      # of its supply: control input levels (p6)
    "gpo_r": 330.0,           # ohm: ADS7038 output, from "0.8 x AVDD at 2 mA" (SBAS979C p6): (0.2 x 3.3 V) / 2 mA, the weakest it may be
    "cmp_delay": 600e-9,      # s, LM339LV propagation delay, typical (SNOSDA4D p9)
    "cmp_ron": 37.5,          # ohm: its output low, 150 mV at 4 mA typical (p8)
    "drv_tpd": 200e-9,        # s, DRV8353 input to gate, typical (SLVSDY6A p12)
    "drv_wake": 1e-3,         # s, ENABLE high to outputs ready (p12)
    "drv_dead": 400e-9,       # configured dead time, DRV8353 p62. See drv8353_cfg.v W5.
                              # It does not matter here: the FPGA leaves 417 ns itself.
    "schmitt_up": 1.87, "schmitt_down": 1.0,   # V: SN74LVC1G14's rising threshold at 3 V, the most (SCES218 p7, as board/channel/circuit.py); falling ASSUMED
    "wdt_time": 1.0e-3,       # s, SN74LVC1G123 with 10 kohm and 100 nF: 1.0 to 1.1 ms (SCES586E p7). The shorter is used.
    "ntc": 10e3,              # ohm: the thermistors at 25 C
}
# ---- the test rig: what the board is connected to
RIG = {
    "battery": 50.4,          # V: 12 cells at 4.2 V (fpga/trial/check.py)
    "supply_r": 0.05,         # ohm, battery plus lead: assumed, as sim/09_bus_capacitors
    "lead_l": 2.59e-7,        # H: two 2.5 mm2 wires 0.3 m long, 6 mm apart: sim/09's hand formula
    "trace_l": 10e-9,         # H between the bulk capacitors and the bridges: assumed, as sim/09
    "esr_bulk": 0.022,        # ohm per can, TDK B40910 p9 at 100 kHz (sim/09)
    "esr_cer": 0.035,         # assumed ohm per 1.5 uF ceramic near 20 kHz (sim/09)
    "rail": 3.3,              # V: the 3.3 V rail, ideal. Supply dynamics checked separately.
    "motor_r": 0.039, "motor_l": 16e-6,      # ohm, H, phase to neutral: ODrive D5065 (docs/system-map.md)
    "short_r": 0.010,         # ohm } the fault: motor wires A and B joined at the far end of about a metre of cable.
    "short_l": 2e-6,          # H   } Both are choices. A short with no inductance at the board's own pads is NOT modelled:
                              #       the current would pass any trip level before a 2 us trip could act.
    "tvs_v": 71.2,            # V   } the bus surge diode, Vishay SMBJ58A (doc. 88392, 09-Jan-2024, p2, the row SMBJ58A), as the
    "tvs_r": 3.5,             # ohm } LEAST helpful diode that row allows: nothing until its highest breakdown voltage, 71.2 V,
                              #       then a straight line to its clamping point, 93.6 V at 6.4 A: (93.6 - 71.2) / 6.4. The earliest
                              #       it may conduct is 64.4 V. It is drawn in the "supply" group, left out below, so sim.cpp adds it
                              #       from these two figures. No run of lessons 14 to 16 reaches it (sim/21_faults is where it matters).
}
# Groups of circuit.PARTS that are left out whole, and what stands in for each. A part in one of these groups is NOT
# simulated, whatever it is: say so wherever a result of this simulation is quoted for one of them.
OUTSIDE = {**{f"test{n}": "unloaded low voltage probe pads" for n in range(3)}, "brake": "clamps open for worst-case tests, switching model in sim/25",
           "can": "CAN and the stop line, with their isolator (the rig drives RUN and the FPGA's CAN pin)",
           **{f"encoder{n}": "the encoder ports and their supply (the rig drives the FPGA's encoder pins)" for n in circuit.CHANNELS},
           "supply": "the supplies (the rig has an ideal 3.3 V source)",
           "socket": "the module's socket (the FPGA design is joined to the board's nets directly, whatever pin each is on)"}
DRIVER_OWN = {"VGLS", "CPL", "CPH", "VCP", "DVDD", "BUCK_VCC"}        # the gate driver's own supply pins


def value(text):
    """'41.2k' -> 41200.0, '2.2u 100V X7R' -> 2.2e-6, '2.2' -> 2.2."""
    found = re.match(r"([0-9.]+)([munpkM]?)\b", text)
    if not found:
        raise ValueError(f"no value in {text!r}")
    return float(found.group(1) + {"": "", "m": "e-3", "u": "e-6", "n": "e-9", "p": "e-12", "k": "e3", "M": "e6"}[found.group(2)])


def build():
    import schlib
    by_name = {}                 # ref -> {pin name: net}
    for group, ref, lib_id, val, fp, nets, ds, note in circuit.PARTS:
        pins = schlib.symbol_pins(circuit.symbol(lib_id), lib_id.split(":")[1])
        by_name[ref] = {name: nets.get(number) for _, number, name, *_ in pins}
    kind = {ref: lib_id.split(":")[1] for _, ref, lib_id, *_ in circuit.PARTS}
    LOGIC = {"SN74LVC2G08", "SN74LVC1G08", "SN74LVC1G14", "SN74LVC1G74", "SN74LVC1G123"}
    # A net is DIGITAL (a 0 or a 1 in the logic model) if a logic pin drives it. Nets that a logic pin only READS and
    # that have analog parts on them stay analog, and the reader applies its threshold: the trip line (comparators'
    # open drains with a pull-up) and the two filter-setting lines (a converter pin with a pull-down).
    digital = set()
    for ref, pins in by_name.items():
        k = kind[ref]
        if k in ("SN74LVC2G08",):
            digital |= {pins[p] for p in ("1A", "1B", "1Y", "2A", "2B", "2Y")}
        elif k == "SN74LVC1G08":
            digital |= {pins[p] for p in ("A", "B", "Y")}
        elif k == "SN74LVC1G14":
            digital.add(pins["Y"])
        elif k == "SN74LVC1G74":
            digital |= {pins[p] for p in ("CLK", "Q", "Q_N")}
        elif k == "SN74LVC1G123":
            digital |= {pins["B"], pins["Q"]}
        elif k == "DRV8353RS":
            digital |= {pins[p] for p in pins if re.fullmatch(r"IN[HL][ABC]|ENABLE|nFAULT|SDO|SDI|SCLK|nSCS", p)}
        elif k == "ADS7038":
            digital |= {pins[p] for p in ("SCLK", "SDI", "CS", "SDO")}
    digital -= {None, "GND", "+3V3"}
    # The gate-side veto has no digital driver. Its analog value is
    # set by the latch through the isolating resistor and local pull.
    digital -= {f"M{n}_TRIP_OK_G" for n in circuit.CHANNELS}
    out, left_out = [], {"decoupling on an ideal rail": 0, "the gate driver's own supplies": 0, "a pull resistor on a driven logic net": 0,
                         **{f"a block the rig stands in for: {what}": 0 for what in sorted(set(OUTSIDE.values()))}}
    left_out["supervised supply assumed valid unless rig injects rail fault"] = 0
    left_out["local resistor on switch driven digitally, sim/26"] = 0
    ceramics, bulk, watchdog_rc = [], 0, {}
    rail = {"+3V3"}

    def q(s):
        return '"' + s + '"'

    def sig(net):                # how a logic pin refers to a net
        if net in ("GND",):
            return 'b.lo()'
        if net in rail:
            return 'b.hi()'
        return f'b.dig({q(net)})' if net in digital else f'b.ana({q(net)})'

    alias = {}                   # the shunt's sense fingers are the same copper as its terminals
    for _, ref, lib_id, *_ in circuit.PARTS:
        if kind[ref] == "Shunt_Kelvin":
            alias[by_name[ref]["S+"]] = by_name[ref]["I+"]
            alias[by_name[ref]["S-"]] = by_name[ref]["I-"]

    def node(net):
        return q(alias.get(net, net))

    for group, ref, lib_id, val, fp, nets, ds, note in circuit.PARTS:
        k, pins = kind[ref], by_name[ref]
        if group=="monitor" and k!="SN74LVC1G08":
            left_out["supervised supply assumed valid unless rig injects rail fault"] += 1
        elif note.startswith("gate discharge "):
            left_out["local resistor on switch driven digitally, sim/26"] += 1
        elif group in OUTSIDE:
            left_out[f"a block the rig stands in for: {OUTSIDE[group]}"] += 1
        elif k in ("R", "C"):
            a, b = nets["1"], nets["2"]
            if {a, b} & DRIVER_OWN or any(n.split("_", 1)[-1] in DRIVER_OWN for n in (a, b)):
                left_out["the gate driver's own supplies"] += 1
            elif "WDT_RC" in (a, b):
                watchdog_rc[k] = value(val)
            elif k == "R" and note == "isolate enable input":
                assert a in digital and b not in digital
                out.append(f'b.logic_source({node(a)});')
                out.append(f'b.R({q(ref)}, {node(a)}, {node(b)}, {value(val)!r});')
            elif k == "R" and ({a, b} & digital):
                left_out["a pull resistor on a driven logic net"] += 1
            elif k == "C" and ({a, b} == {"+3V3", "GND"} or ({a,b}=={"+12V","GND"} and note=="CIN")):
                left_out["decoupling on an ideal rail"] += 1
            elif k == "C" and {a, b} == {"VBUS", "GND"}:
                ceramics.append(value(val))
            elif k == "R":
                out.append(f'b.R({q(ref)}, {node(a)}, {node(b)}, {value(val)!r});')
            else:
                out.append(f'b.C({q(ref)}, {node(a)}, {node(b)}, {value(val)!r});')
        elif k == "C_Polarized":
            assert {nets["1"], nets["2"]} == {"VBUS", "GND"} and abs(value(val) - 100e-6) < 1e-12
            bulk += 1
        elif k == "Thermistor_NTC":
            out.append(f'b.R({q(ref)}, {node(nets["1"])}, {node(nets["2"])}, {PART["ntc"]!r});')
        elif k == "Shunt_Kelvin":
            assert abs(value(val.split()[1]) - PART["shunt"]) < 1e-9, val
            out.append(f'b.R({q(ref)}, {node(pins["I+"])}, {node(pins["I-"])}, {PART["shunt"]!r});')
        elif k == "Q_NMOS_GDS":
            out.append(f'b.fet({q(ref)}, {q(pins["G"])}, {node(pins["D"])}, {node(pins["S"])});')
        elif k == "Conn_01x01":
            found = re.fullmatch(r"M(\d)_MOT_([ABC])", nets["1"])
            out.append(f'b.motor_wire({int(found.group(1)) - 1}, {"ABC".index(found.group(2))}, {node(nets["1"])});')
        elif k == "INA240":
            out.append(f'b.amp({q(ref)}, {node(pins["OUT"])}, {node(pins["IN+"])}, {node(pins["IN-"])}, {node(pins["REF1"])}, {node(pins["REF2"])}, {node(pins["VS"])});')
        elif k == "74LVC1G66":
            out.append(f'b.sw66({q(ref)}, {node(nets["1"])}, {node(nets["2"])}, {node(nets["4"])});')
        elif k == "ADS7038":
            ains = ", ".join(q(alias.get(pins[f"AIN{i}"], pins[f"AIN{i}"]) or "") for i in range(8))
            out.append(f'b.adc({q(ref)}, {sig(pins["SCLK"])}, {sig(pins["CS"])}, {sig(pins["SDI"])}, {q(pins["SDO"])}, {node(pins["AVDD"])}, {{{ains}}});')
        elif k == "DRV8353RS":
            ins = ", ".join(sig(pins[f"IN{s}{p}"]) for p in "ABC" for s in "HL")
            gates = ", ".join(q(pins[f"G{s}{p}"]) for p in "ABC" for s in "HL")
            serial = ", ".join(q(x) for x in (pins["nSCS"], pins["SCLK"], pins["SDI"], pins["SDO"], pins["nSCS"].replace("CS_DRV","CS_ADC")))
            out.append(f'b.drv({q(ref)}, {sig(pins["ENABLE"])}, {q(pins["nFAULT"])}, {{{ins}}}, {{{gates}}}, {{{serial}}});')
        elif k == "LM339LV":
            for i in range(1, 5):
                out.append(f'b.cmp({q(ref + "." + str(i))}, {node(pins[f"OUT{i}"])}, {node(pins[f"IN{i}+"])}, {node(pins[f"IN{i}-"])});')
        elif k == "SN74LVC2G08":
            for i in "12":
                out.append(f'b.and2({q(ref + "." + i)}, {q(pins[i + "Y"])}, {sig(pins[i + "A"])}, {sig(pins[i + "B"])});')
        elif k == "SN74LVC1G08":
            out.append(f'b.and2({q(ref)}, {q(pins["Y"])}, {sig(pins["A"])}, {sig(pins["B"])});')
        elif k == "SN74LVC1G14":
            out.append(f'b.inv({q(ref)}, {q(pins["Y"])}, {sig(pins["A"])});')
        elif k == "SN74LVC1G74":
            out.append(f'b.dff({q(ref)}, {sig(pins["CLK"])}, {sig(pins["D"])}, {sig(pins["PRE_N"])}, {sig(pins["CLR_N"])}, {q(pins["Q"])}, {q(pins["Q_N"])});')
        elif k == "SN74LVC1G123":
            assert pins["A"] == "GND" and pins["CLR"] == "+3V3"
            out.append(f'b.oneshot({q(ref)}, {sig(pins["B"])}, {q(pins["Q"])}, WDT_TIME);')
        else:
            raise SystemExit(f"netlist.py has no model for {ref}, a {lib_id}: the simulation would leave it out. Add one.")
    if not (abs(watchdog_rc.get("R", 0) - 10e3) < 1 and abs(watchdog_rc.get("C", 0) - 100e-9) < 1e-12):
        raise SystemExit(f"the watchdog's resistor and capacitor are {watchdog_rc}: its time is only known for 10 kohm and 100 nF")
    # ---- the bus capacitors, lumped, and the rig
    n_large = sum(1 for c in ceramics if c > 1e-6)
    rig = [
        # Two external 10 kΩ thermistors at nominal room temperature.
        *[f'b.R("motor_ntc{n}", "M{n}_TEMP_MOTOR_IN", "GND", 10000.);' for n in circuit.CHANNELS],
        f'b.V("rail", "+3V3", "GND", {RIG["rail"]!r});',
        f'b.Cesr("ceramics", "VBUS", "GND", {sum(ceramics)!r}, {RIG["esr_cer"] / n_large!r});',
        f'b.L("trace", "VBUS", "VBUS_BULK", {RIG["trace_l"]!r});',
        f'b.Cesr("bulk", "VBUS_BULK", "GND", {bulk * 100e-6!r}, {RIG["esr_bulk"] / bulk!r});',
        f'b.V("battery", "BATT", "GND", {RIG["battery"]!r});',
        f'b.R("supply_r", "BATT", "LEAD", {RIG["supply_r"]!r});',
        f'b.L("lead", "LEAD", "VBUS", {RIG["lead_l"]!r});',
    ]
    consts = "\n".join(f"static const double {name.upper()} = {v!r};" for name, v in {**PART, **RIG}.items())
    text = ("// Written by netlist.py from board/dual/circuit.py. Do not edit.\n" + consts +
            "\ntemplate <class B> static void build_board(B& b) {\n    " + "\n    ".join(rig + out) + "\n}\n")
    counts = {"parts on the board": len(circuit.PARTS), "calls made": len(out), "ceramics on the bus, lumped": len(ceramics), "bulk capacitors, lumped": bulk, **left_out}
    return text, counts, sorted(digital)


if __name__ == "__main__":
    text, counts, digital = build()
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build" / "board_gen.hpp").write_text(text)
    print(counts)
    print(len(digital), "logic nets")
