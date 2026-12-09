#!/usr/bin/env python3
"""The full-feature blocks' sums (2026-11-29): are the levels, thresholds, currents and times right?

Each line works a figure out from the parts in circuit.py alone, beside a hand calculation typed here, and fails if
the two differ or a limit from a datasheet is passed. Five blocks (../decisions.md, 33):

  1. THE BATTERY ENTRY: the fuse, the reverse-battery MOSFET's gate, what the board draws when "off", the gentle start,
     the switch controller's two trips and its current monitor, the power button's levels.
  2. THE SUPPLIES: each regulator's output from its divider, the 12 V regulator's timing and inductor current, the
     order of the FPGA's rails, the sensor supply's current limit, and the loads against each regulator.
  3. THE BRAKE RESISTOR'S SWITCH: the bus voltages at which the comparator turns it on and off.
  4. THE HARDWARE OVERCURRENT TRIP: its thresholds in amps, and the pull-up on the joined comparator outputs.
  5. THE SENSOR INPUTS: an encoder receiver's bias, the Hall, limit and force inputs' filters.
  6. THE FPGA'S BANKS: every ball another chip drives is on a bank that may be driven while the core is not yet up.
  7. THE AUDIT'S FIXES (2026-12-06): the over-voltage trip and what it leaves room for, the voltage readings' range, the
     sensor lines into the FPGA, the USB bridge's oscillator, the converters' reference, the current reading's range,
     the stop line, the fuse's heat.

Since the audit of 2026-12-06 (../reviews/full-audit-2026-12-06.md) the lines work from the CIRCUIT, not from a copy of
the hand sum's own formula: the power button's levels are solved with every resistor that hangs on its wires, and the
lines that guard a pin look for whatever else is joined to that pin. Section 7 holds the sums for that audit's fixes.
Two of them have a simulation as well: sim/12_power_on (the button and the hold gate) and sim/13_overvoltage_ladder.

These are sums from datasheet figures, not simulations. Where each figure was read is beside it (PDF pages; the
documents are in ../datasheet-log.md, "The full-feature blocks"). Run with no argument it checks circuit.py beside it.

Not covered: anything switching (the regulators' loops, the comparator's speed against a real fault, the gentle start
as the MOSFET heats); the supply currents marked "allowance", which are this project's guesses with no datasheet behind
them (the FPGA's working current needs Lattice's closed power calculator); a real battery's short-circuit current.
"""
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve().parent if len(sys.argv) > 1 else pathlib.Path(__file__).parent))
import circuit  # noqa: E402

PARTS = [dict(ref=ref, lib=lib_id, value=value, nets=nets, note=note) for _, ref, lib_id, value, _, nets, _, note in circuit.PARTS]
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def value_of(text):
    """'4.7k' -> 4700, '100n' -> 1e-7, '2.2u 100V' -> 2.2e-6, '0.5m' -> 5e-4."""
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


def part(note):
    found = [p for p in PARTS if p["note"] == note]
    if len(found) != 1:
        raise SystemExit(f"  FAIL  {len(found)} parts with the note {note!r} in circuit.py (1 expected)")
    return found[0]


def v(note):
    return value_of(part(note)["value"])


def between(note, a, b):
    """True if the part with this note joins nets a and b (either way round)."""
    return set(part(note)["nets"].values()) == {a, b}


def parallel(*rs):
    return 1 / sum(1 / r for r in rs)


def pin_kinds(q):
    """{pin number: (name, electrical type)} of a part, from its symbol."""
    import schlib
    return {number: (name, rest[-1]) for _, number, name, *rest in schlib.symbol_pins(circuit.symbol(q["lib"]), q["lib"].split(":")[1])}


def on_net(net):
    """[(part, pin number, pin name, type)] of everything joined to a net."""
    out = []
    for q in PARTS:
        kinds = None
        for number, n in q["nets"].items():
            if n == net:
                kinds = kinds or pin_kinds(q)
                out.append((q, number, *kinds.get(number, ("?", "?"))))
    return out


def pushers(net):
    """Pins that DRIVE a net both ways (an "output" in the symbol: push-pull), as 'R12.Y'."""
    return [f"{q['ref']}.{name}" for q, _, name, kind in on_net(net) if kind == "output"]


def solve(nodes, resistors, fixed):
    """Voltages of a resistor network. resistors: [(a, b, ohms)]; fixed: {node: volts}. Plain nodal analysis."""
    import numpy
    free = [n for n in nodes if n not in fixed]
    g = numpy.zeros((len(free), len(free)))
    i = numpy.zeros(len(free))
    for a, b, r in resistors:
        for x, y in ((a, b), (b, a)):
            if x in fixed:
                continue
            k = free.index(x)
            g[k, k] += 1 / r
            if y in fixed:
                i[k] += fixed[y] / r
            else:
                g[k, free.index(y)] -= 1 / r
    return {**fixed, **dict(zip(free, numpy.linalg.solve(g, i)))}


ZENER = {"BZX84-C15": (13.8, 15.6), "BZX84-C5V1": (4.8, 5.4)}      # working voltage at 5 mA, least and most (Nexperia BZX84 series p6, p5)

# ================================================================ 1. the battery entry
print("1. The battery entry")
FUSE_DERATE = 0.75          # Littelfuse 456SDE p2 note 1: "the standard derating of 25% for continuous operation"
FUSE_HOT = -0.045           # p2 re-rating curve at 60 C, read by eye
FUSE_CURVE_STARTS = 67.0    # A: where the 50 A part's opening curve begins at the top of the chart (p2, read by eye)
fuse = part("battery fuse")
rating = float(re.search(r"(\d+)A", fuse["value"]).group(1))
allowed = rating * FUSE_DERATE * (1 + FUSE_HOT)
hand = 50 * 0.75 * 0.955
report(abs(allowed - hand) < 0.01 and allowed >= 30 and FUSE_CURVE_STARTS > 60 and rating == 50,
       f"fuse: by hand 50 A x 0.75 x 0.955 = {hand:.1f} A all day at 60 C; from the part ({fuse['value']}) {allowed:.1f} A, against the 30 A asked for; "
       f"60 A is under the {FUSE_CURVE_STARTS:.0f} A where its opening curve starts, so a few seconds of it do not open it")

VGS_MAX, VGS_SPEC = 20.0, 6.0   # IPB027N10N5 (the reverse MOSFET since 2026-11-30): +-20 V (Rev. 2.4 p3); RDS(on) is specified at 6 V and 10 V (p4)
up, down = v("reverse MOSFET gate, upper"), v("reverse MOSFET gate, lower")
ratio = down / (up + down)
# Until 2026-12-06 this line stopped at 75 V and passed. The wire can go higher: to the 93.6 V the surge diode clamps a
# 6.5 A surge at (Littelfuse SMBJ p3), where the divider alone gives 23.2 V (audit 1.2). So the line now goes to the
# surge diode's own figure, read from the part fitted, and asks what holds the gate there: a Zener diode from the gate
# to the source, found by what is joined to the gate's net, not by name.
TVS_CLAMP = {"SMBJ58A": 93.6, "SMBJ5.0A": 9.2}     # V at the rated surge current (Littelfuse SMBJ p3)
TVS_START = {"SMBJ58A": (64.4, 71.2), "SMBJ5.0A": (6.40, 7.00)}     # V at which it starts to conduct, least and most (same table)
surge = TVS_CLAMP.get(part("input surge diode")["value"], float("inf"))
gate_net = part("reverse-battery MOSFET")["nets"]["1"]            # pin 1 is the gate (Infineon Rev. 2.4 p1)
clamps = [ZENER[q["value"]] for q, _, name, _ in on_net(gate_net) if q["value"] in ZENER and name == "K"
          and "GND" in q["nets"].values()]                        # a Zener with its cathode on the gate and its anode on the source (ground)
gate_at = lambda volts: min([volts * ratio] + [c[1] for c in clamps])
hand = (36 * 330 / 1330, 93.6 * 330 / 1330)
report(abs(36 * ratio - hand[0]) < 0.01 and abs(surge * ratio - hand[1]) < 0.01 and gate_at(36) >= VGS_SPEC and gate_at(surge) < VGS_MAX,
       f"reverse-battery MOSFET's gate: by hand 36 V x 330 / 1330 = {hand[0]:.1f} V; at the {surge} V the surge diode clamps at, the divider alone "
       f"would give 93.6 x 330 / 1330 = {hand[1]:.1f} V, over the {VGS_MAX:.0f} V limit; "
       + (f"a Zener diode on the gate holds it to {clamps[0][1]} V at most (it starts at {clamps[0][0]} V, so above "
          f"{clamps[0][0] / ratio:.0f} V on the wire); from the parts {gate_at(36):.1f} V at 36 V and {gate_at(surge):.1f} V at {surge} V: at least the "
          f"{VGS_SPEC:.0f} V its on-resistance is given at, under its {VGS_MAX:.0f} V limit" if clamps else "NOTHING CLAMPS THE GATE"))
if clamps:
    z_amps = (surge - clamps[0][0]) / up
    report(abs(z_amps - (93.6 - 13.8) / 1e6) < 1e-7 and z_amps * clamps[0][1] < 0.25,
           f"the gate's Zener diode: by hand (93.6 - 13.8 V) / 1 Mohm = {(93.6 - 13.8):.0f} uA at the clamp level; from the parts {z_amps * 1e6:.0f} uA, "
           f"{z_amps * clamps[0][1] * 1e3:.1f} mW of its 250 mW (BZX84 p4)")

SHDN_MAX = 5.36e-6           # TPS4811 shutdown current at EN = 0 V, most, -40 to 125 C (SLUSEE5E p8)
drain = 50.4 / (up + down) + SHDN_MAX
hand = 50.4 / 1.33e6 + 5.36e-6
report(abs(drain - hand) < 1e-9 and drain < 100e-6,
       f"drawn from a full battery with the board off: by hand 50.4 V / 1.33 Mohm + 5.36 uA = {hand * 1e6:.1f} uA; from the parts {drain * 1e6:.1f} uA, "
       f"under 100 uA (a 10 Ah battery would take over 10 years to empty: design limit, no reference)")

bus_c = sum(value_of(p["value"]) for p in PARTS if p["lib"] in ("Device:C", "Device:C_Polarized") and set(p["nets"].values()) == {"VBUS", "GND"})
r1, c1 = v("gentle start, gate resistor"), v("gentle start, gate capacitor")
inrush = 0.63 * 12 * bus_c / (r1 * c1)                     # SLUSEE5E p20 eq. 3, V(BST-SRC) = 12 V
# What each MOSFET may carry held (DC) at 50 V, by its safe-area graph, read by eye. The battery switch is looked up by
# its value in circuit.py, so a swap of that part is judged against the new part's graph.
SOA_DC_AT_50V = {"CSD19536KTT": 2.6,    # A (SLPS540C p6 figure 4-10): the switch until 2026-11-30
                 "IPB027N10N5": 0.3,    # A (Infineon Rev. 2.4 p6 diagram 3): the bridge's part, too weak here (decisions.md, 34)
                 "IPB020N10N5LF": 5.1}  # A (Infineon Rev. 2.1 p6 diagram 3, read off the page at 300 dpi): the switch since 2026-11-30
switch = part("battery switch")["value"]
SOA_DC = SOA_DC_AT_50V.get(switch, 0.0)    # a part not in the table has not been read: fail
hand = 0.63 * 12 * 629.9e-6 / (100e3 * 47e-9)      # 6 x 100 uF + 6 x 2.2 + 10 + 0.1 + 2.2 + 2 x 2.2 uF
report(abs(inrush - hand) / hand < 0.02 and inrush < SOA_DC,
       f"gentle start: by hand 0.63 x 12 V x 630 uF / (100 kohm x 47 nF) = {hand:.2f} A into the bus capacitors; from the parts ({bus_c * 1e6:.0f} uF on VBUS) "
       f"{inrush:.2f} A for about {bus_c * 50.4 / inrush * 1e3:.0f} ms, under the {SOA_DC} A the battery switch ({switch}) may carry held at 50 V (ceramics counted at their full value)")
# The bootstrap capacitor that drives the switch's gate: at least the gate charge over 1 V (SLUSEE5E p31 eq. 20).
QG_SWITCH = {"CSD19536KTT": 153e-9,     # C, most (SLPS540C p3)
             "IPB020N10N5LF": 195e-9}   # C, typical: Infineon gives no maximum (Rev. 2.1 p4, at 50 V and 180 A)
cbst = v("CBST, gate drive")
need = QG_SWITCH.get(switch, float("inf")) / 1.0
report(cbst >= need and abs(195e-9 / 1.0 - 195e-9) < 1e-12,
       f"switch gate drive: by hand 195 nC / 1 V = 195 nF at least (TI's eq. 20); fitted {cbst * 1e9:.0f} nF for the {switch}'s "
       f"{QG_SWITCH.get(switch, float('nan')) * 1e9:.0f} nC (its value at the capacitor's DC bias not counted)")

RSNS = value_of(part("battery current shunt")["value"].split()[1])
rset, riwrn, riscp = v("RSET, shunt to CS+"), v("RIWRN: timed trip at 75 A"), v("RISCP: instant trip at 120 A")
i_oc = 11.9 * rset / (riwrn * RSNS)                        # SLUSEE5E p30 eq. 16, offset left out
i_sc = [i * (riscp + 464) / RSNS for i in (13.7e-6, 15.6e-6, 17.6e-6)]   # eq. 17; I(ISCP) 13.7 / 15.6 / 17.6 uA (p9)
t_oc = v("CTMR: 1 ms before a timed trip") * 1.2 / 82e-6    # eq. 7
report(abs(i_oc - 11.9 * 100 / (31.6e3 * 0.5e-3)) < 0.01 and 60 < i_oc < min(i_sc) and abs(t_oc - 68e-9 * 1.2 / 82e-6) < 1e-6,
       f"battery switch trips: by hand 11.9 x 100 / (31.6 kohm x 0.5 milliohm) = {11.9 * 100 / 15.8:.1f} A after 68 nF x 1.2 V / 82 uA = {68e-9 * 1.2 / 82e-6 * 1e3:.2f} ms, "
       f"and at once at 15.6 uA x 3864 / 0.5 milliohm = 120.6 A; from the parts {i_oc:.1f} A after {t_oc * 1e3:.2f} ms, and at once at {i_sc[0]:.0f} to {i_sc[2]:.0f} A: "
       f"above the 60 A peak, the timed trip below the instant one")
imon = 0.9 * 60 * RSNS * v("RIMON: 2.4 V at 60 A") / rset      # eq. 12
report(abs(imon - 0.9 * 0.03 * 8870 / 100) < 1e-3 and 0.9 * 75 * RSNS * v("RIMON: 2.4 V at 60 A") / rset < 3.2,
       f"battery current monitor: by hand 0.9 x 30 mV x 8.87 kohm / 100 ohm = {0.9 * 0.03 * 8870 / 100:.2f} V at 60 A; from the parts {imon:.2f} V; "
       f"{imon * 75 / 60:.2f} V at the 75 A trip, inside the converter's 0 to 3.2 V (its supply, ADS7038)")

# THE POWER BUTTON. Until 2026-12-06 this line took one divider on its own ("47 / (47 + 620 + 47)"). The circuit has two
# dividers on the button's lower wire, which load each other, and the old figure was 7 % high (audit 3). Now every
# resistor joined to the button's wires and to ON_REQ is found from circuit.py and the network is solved; the hand sum
# beside it is worked the long way, from the two branches in parallel.
def button_network(battery):
    """Voltages with the button pressed and nothing else driving: every plain resistor reachable from BTN_HI."""
    todo, seen, rs = ["BTN_HI"], set(), []
    while todo:
        net = todo.pop()
        if net in seen or net in ("GND", "BATT_F"):
            continue
        seen.add(net)
        for q, *_ in on_net(net):
            if q["lib"] == "Device:R" and q["ref"] not in {r[3] for r in rs}:
                a, b = q["nets"]["1"], q["nets"]["2"]
                rs.append((a, b, value_of(q["value"]), q["ref"]))
                todo += [a, b]
            elif q["value"] == "POWER BUTTON":
                todo += [n for n in q["nets"].values() if n]
    joined = [(("BTN_HI" if a == "BTN_LO" else a), ("BTN_HI" if b == "BTN_LO" else b), r) for a, b, r, _ in rs]     # pressed: the two wires are one
    volts = solve(sorted({n for a, b, _ in joined for n in (a, b)}), joined, {"BATT_F": battery, "GND": 0.0})
    return volts, len(rs)


INP_HIGH, EN_MEANT, EN_LIMIT = 2.0, 15.0, 20.0   # TPS4811: INP reads high from 2.0 V at most (SLUSEE5E p9); EN/UVLO is meant for up to 15 V and limited to 20 V (p7)
SCHMITT_HIGH, INV_MEANT, INV_LIMIT = 2.14, 5.5, 6.5   # SN74LVC1G14: rising threshold at a 3.46 V rail, most (failsafe.py); input meant for 5.5 V (SCES218 p6), limit 6.5 V (p5)
low, n_rs = button_network(36.0)
high, _ = button_network(75.0)
top, _ = button_network(surge)
branch_on, branch_sense = 300 + 47, 560 + 47                     # kohm: each divider from the button's lower wire to ground
both = branch_on * branch_sense / (branch_on + branch_sense)
hand_on, hand_sense = both / (47 + both) * 47 / branch_on, both / (47 + both) * 47 / branch_sense
report(abs(low["ON_REQ"] / 36 - hand_on) < 2e-4 and low["ON_REQ"] > 1.5 * INP_HIGH and high["ON_REQ"] < EN_MEANT and top["ON_REQ"] < EN_LIMIT,
       f"power button, ON_REQ: by hand the two dividers together are 347 x 607 / 954 = {both:.1f} kohm, so {both:.1f} / (47 + {both:.1f}) x 47 / 347 = "
       f"{hand_on:.4f} of the battery; solved from the {n_rs} resistors on the button's wires {low['ON_REQ'] / 36:.4f}: {low['ON_REQ']:.2f} V at 36 V "
       f"(INP reads high from {INP_HIGH} V at most; half as much again asked for, against the pull-down inside INP that TI gives no figure for), "
       f"{high['ON_REQ']:.2f} V at 75 V and {top['ON_REQ']:.2f} V at the surge diode's {surge} V (EN/UVLO is meant for {EN_MEANT:.0f} V, limit {EN_LIMIT:.0f} V)")
report(abs(low["BTN_DIV"] / 36 - hand_sense) < 2e-4 and low["BTN_DIV"] > SCHMITT_HIGH and high["BTN_DIV"] < INV_MEANT and top["BTN_DIV"] < INV_LIMIT,
       f"power button, read by the FPGA: by hand {both:.1f} / (47 + {both:.1f}) x 47 / 607 = {hand_sense:.4f}; solved {low['BTN_DIV'] / 36:.4f}: {low['BTN_DIV']:.2f} V at 36 V, "
       f"above the inverter's {SCHMITT_HIGH} V; {high['BTN_DIV']:.2f} V at 75 V, under the {INV_MEANT} V its input is meant for; {top['BTN_DIV']:.2f} V at {surge} V, "
       f"under its {INV_LIMIT} V limit")
# WHAT ELSE DRIVES ON_REQ. A push-pull output on this net pulls it to ground whenever that output is low: that was the
# fault of audit 1.1 (the hold gate, joined straight to it, switched the board off as soon as 3.3 V came up). The hold
# gate must reach ON_REQ through a diode, anode at the gate.
VF_MOST = 0.715                # V, BAS16 at 1 mA and 25 C, most (Nexperia BAS16 series p6); the 47 kohm draws far less, so the drop is less
drives = pushers("ON_REQ")
diodes = [q for q, _, name, _ in on_net("ON_REQ") if q["value"] == "BAS16" and name == "K"]
gate_side = [pushers(q["nets"]["1"]) for q in diodes]            # pin 1 is the anode (BAS16 p2)
held = 3.22 - VF_MOST
report(not drives and len(diodes) == 1 and gate_side[0] and abs(held - (3.22 - 0.715)) < 1e-9 and held > INP_HIGH,
       f"power hold: nothing drives ON_REQ low ({'push-pull output on it: ' + ', '.join(drives) if drives else 'no push-pull output is on it'}); "
       f"the hold gate ({', '.join(gate_side[0]) if diodes and gate_side[0] else 'NOT FOUND'}) reaches it through one diode, so it can only raise it: "
       f"by hand 3.22 V (the rail's least) - 0.715 V (the diode's most) = {held:.2f} V; above INP's {INP_HIGH} V. sim/12_power_on runs the whole start")

# ================================================================ 2. the supplies
print("2. The supplies")
def divider_out(vref, upper, lower):
    return vref * (1 + v(upper) / v(lower))


v12 = divider_out(1.2, "12 V feedback, upper", "12 V feedback, lower")           # LM5164 VREF 1.181 / 1.2 / 1.218 V (p5)
v5 = divider_out(0.8, "5 V feedback, upper", "5 V feedback, lower")              # TPS62933 VFB 0.8 V (p6)
v33 = divider_out(0.6, "3.3 V feedback, upper", "3.3 V feedback, lower")         # TLV62569 VFB 0.588 / 0.6 / 0.612 V (p4)
v11 = divider_out(0.6, "1.1 V feedback, upper", "1.1 V feedback, lower")
v11_range = (v11 * 0.588 / 0.6, v11 * 0.612 / 0.6)
hand = (1.2 * (1 + 453 / 49.9), 0.8 * (1 + 53.6 / 10.2), 0.6 * (1 + 4.53), 0.6 * (1 + 100 / 120))
report(all(abs(a - b) < 1e-3 for a, b in zip((v12, v5, v33, v11), hand)) and 1.045 <= v11_range[0] and v11_range[1] <= 1.155,
       f"regulator outputs: by hand 1.2 x (1 + 453/49.9) = {hand[0]:.2f} V, 0.8 x (1 + 53.6/10.2) = {hand[1]:.3f} V, 0.6 x 5.53 = {hand[2]:.3f} V, "
       f"0.6 x (1 + 100/120) = {hand[3]:.3f} V; from the parts the same; the core rail with its reference's spread is {v11_range[0]:.3f} to {v11_range[1]:.3f} V, "
       f"inside the ECP5's 1.045 to 1.155 V (FPGA-DS-02012 p51)")

ron = v("12 V regulator on-time")
f_sw = 12 * 2500 / (ron / 1e3) * 1e3                       # LM5164 p12 eq. 12 (kOhm, kHz)
t_on = (ron / 1e3) / (75 * 2.5) * 1e-6                    # p12 eq. 11 (us), at 75 V
L12 = value_of(part("12 V regulator inductor")["value"].split()[1])
ripple = 12 / (f_sw * L12) * (1 - 12 / 75)                # p18 eq. 18
LOAD12 = 0.60                                             # A, the most the 12 V rail is planned for: see the load sum below
peak = LOAD12 + ripple / 2
report(abs(f_sw - 300e3) < 1 and t_on > 50e-9 and peak < 1.25 and peak < 1.75,
       f"12 V regulator: by hand 12 x 2500 / 100 kohm = 300 kHz, on-time at 75 V 100 / (75 x 2.5) = {100 / 187.5 * 1e3:.0f} ns (50 ns least, LM5164 p4); ripple "
       f"12 / (300 kHz x 68 uH) x (1 - 12/75) = {12 / (300e3 * 68e-6) * (1 - 12 / 75):.2f} A, so {LOAD12} A of load peaks at {peak:.2f} A: under its 1.25 A lowest "
       f"current limit (p6) and the inductor's 1.75 A saturation (Bourns SRN8040TA p1); from the parts {f_sw / 1e3:.0f} kHz, {t_on * 1e9:.0f} ns, {ripple:.2f} A")

# The loads (A). "allowance": this project's guess, no datasheet figure. The FPGA's working current comes only from
# Lattice's power calculator, which is not open source (FPGA-DS-02012 p54): 0.4 A is allowed on the core for it.
CORE = [("ECP5-45F core, static, typical", 0.116, "FPGA-DS-02012 p54 table 3.8"), ("ECP5 core, working: allowance", 0.40, "allowance")]
AUX = [("ECP5-45F VCCAUX, typical", 0.017, "p54"), ("allowance", 0.033, "allowance")]
RAIL33 = [("everything on 3.3 V before 2026-11-29", 0.091, "fpga/README.md step 3, this project's estimate"),
          ("ECP5 I/O banks: allowance", 0.050, "allowance"), ("2 x AM26LV32E receivers, most", 0.034, "AM26LV32E p5"),
          ("AM26LV31E, two drivers into 100 ohm: allowance", 0.040, "allowance"), ("ADS1220 and its bridge (350 ohm: allowance)", 0.011, "ADS1220 p8, allowance"),
          ("2 x LM339LV, ICM-42688-P, logic, pull-ups: allowance", 0.010, "allowance"), ("2.5 V regulator's input", 0.050, "= the VCCAUX row above")]
SENSORS = 0.61                                            # A, the sensor switch's current limit, most (TPS2553 p16 eq. 1, 47.5 kohm)
i11, i25, i33 = (sum(x[1] for x in rows) for rows in (CORE, AUX, RAIL33))
EFF = 0.85                                                # every switching regulator: allowance (no curve read at these loads)
p5 = (1.1 * i11 + 3.3 * i33) / EFF + 5.0 * SENSORS       # what the 5 V rail delivers, sensors at their limit on 5 V
i12 = p5 / EFF / 12 + 0.02                                # plus the gate drivers: allowance
report(i11 < 2.0 and i33 < 2.0 and i25 < 0.3 and p5 / 5 < 2.5 and i12 < LOAD12,
       f"loads: 1.1 V {i11 * 1e3:.0f} mA (regulator 2 A, TLV62569 p4), 3.3 V {i33 * 1e3:.0f} mA (2 A), 2.5 V {i25 * 1e3:.0f} mA (300 mA, TLV733P p5), 5 V {p5 / 5 * 1e3:.0f} mA "
       f"with the sensors at their 610 mA limit (the 5 V switch-over passes 2.5 A at most, TPS2116 p4), 12 V {i12 * 1e3:.0f} mA (planned {LOAD12 * 1e3:.0f} mA); "
       f"{EFF:.0%} efficiency and several loads are allowances")
usb_draw = ((1.1 * i11 + 3.3 * i33) / EFF) / 5
report(usb_draw < 0.5,
       f"on the USB cable alone, sensors off: {usb_draw * 1e3:.0f} mA from the computer's 5 V, under the 500 mA the bridge asks for (FT232H p47)")

PG_RISE = 0.95                                            # TLV62569 PG goes high above 95 % of the set voltage (p4)
FLASH_VIH = 0.7 * 3.6                                     # W25Q32JV input high, 0.7 x VCC (rev. I p61), at its highest VCC
report(between("pull-up: 3.3 V power good", "+3V3", "PG_3V3") and part("1.1 V regulator")["nets"] and "PG_3V3" in part("1.1 V regulator")["nets"].values()
       and "PG_3V3" in part("2.5 V regulator")["nets"].values() and PG_RISE * 3.22 > FLASH_VIH,
       f"order: the 1.1 V and 2.5 V regulators start on PG_3V3, which rises once 3.3 V passes 95 %: at least 0.95 x 3.22 = {0.95 * 3.22:.2f} V, above the "
       f"flash's {FLASH_VIH:.2f} V input-high level, as the ECP5 asks (FPGA-DS-02012 p52 section 3.5)")
mux = v("5 V switch-over threshold, upper") / v("5 V switch-over threshold, lower") + 1
report(abs(mux * 0.92 - 3.68) < 0.01 and abs(mux * 1.08 - 4.32) < 0.01,
       f"5 V switch-over: the cable is chosen above 4 x 0.92 to 1.08 V = 3.68 to 4.32 V (TPS2116 p6); from the parts {mux * 0.92:.2f} to {mux * 1.08:.2f} V")
r_ilim = v("sensor supply current limit") / 1e3
ilim = (25230 / r_ilim ** 1.016, 23950 / r_ilim ** 0.977, 22980 / r_ilim ** 0.94)      # TPS2553 p16, eq. 1 to 3 (mA, kohm)
report(abs(ilim[0] - 499) < 2 and ilim[0] > 2 * 200,
       f"sensor supply limit: by hand 25230 / 47.5^1.016 = 499 mA at least; from the part {ilim[0]:.0f} / {ilim[1]:.0f} / {ilim[2]:.0f} mA; two encoders of 200 mA "
       f"each fit (200 mA: allowance)")

# ================================================================ 3. the brake resistor's switch
print("3. The brake resistor's switch")
k = v("bus over-voltage divider, lower") / (v("bus over-voltage divider, upper 1") + v("bus over-voltage divider, upper 2") + v("bus over-voltage divider, lower"))
g1, g2 = 1 / v("over-voltage reference, upper"), 1 / v("over-voltage reference, lower")
gf = 1 / (v("over-voltage hysteresis") + v("pull-up: over-voltage comparator"))      # output high: the feedback goes to 3.3 V through the pull-up
gf_low = 1 / v("over-voltage hysteresis")                                              # output low: to ground
levels = []
for rail in (3.22, 3.3, 3.39):
    on = rail * (g1 + gf) / (g1 + g2 + gf) / k
    off = rail * g1 / (g1 + g2 + gf_low) / k
    levels.append((on, off))
hand_on = 3.3 * (1 / 10 + 1 / 290) / (1 / 10 + 1 / 10.5 + 1 / 290) * 334 / 10
hand_off = 3.3 * (1 / 10) / (1 / 10 + 1 / 10.5 + 1 / 280) * 334 / 10
TVS_LEAST, DRV_VM, FULL = TVS_START.get(part("input surge diode")["value"], (0, 0))[0], 75.0, 50.4   # the surge diode's least starting voltage (Littelfuse SMBJ p3), from the part fitted; DRV8353 VM (SLVSDY6A p11); 12 x 4.2 V
report(abs(levels[1][0] - hand_on) < 0.01 and abs(levels[1][1] - hand_off) < 0.01 and levels[2][0] < TVS_LEAST and min(l[1] for l in levels) > FULL + 2,
       f"chopper: by hand on above 3.3 V x (1/10 + 1/290) / (1/10 + 1/10.5 + 1/290) x 334/10 = {hand_on:.1f} V, off below {hand_off:.1f} V; from the parts "
       f"{levels[1][0]:.1f} / {levels[1][1]:.1f} V, and {levels[0][0]:.1f} to {levels[2][0]:.1f} V on as the 3.3 V rail ranges 3.22 to 3.39 V: under the surge diode's "
       f"{TVS_LEAST} V and the gate driver's {DRV_VM:.0f} V, off at least 2 V above a full battery's {FULL} V (resistor tolerances not included)")
r_on = 2.7e-3                                              # IPB027N10N5 RDS(on), most, 10 V (Rev. 2.4 p4); the chopper MOSFET since 2026-11-30
amps = levels[2][0] / 4.0
report(amps ** 2 * r_on < 1.0,
       f"chopper MOSFET with a 4 ohm resistor (an example; the resistor is not chosen): {levels[2][0]:.1f} V / 4 ohm = {amps:.1f} A, "
       f"{amps ** 2 * r_on:.2f} W in the MOSFET while on (2.7 milliohm, IPB027N10N5 p4), under 1 W")

# ================================================================ 4. the hardware overcurrent trip
print("4. The hardware overcurrent trip")
top, mid, bot = v("trip thresholds, top"), v("trip thresholds, middle"), v("trip thresholds, bottom")
hi, lo = 3.3 * (mid + bot) / (top + mid + bot), 3.3 * bot / (top + mid + bot)
GAIN = 20 * 0.5e-3                                        # V/A: INA240A1 gain 20 (SBOS662C p3) on 0.5 milliohm
amps_hi, amps_lo = (hi - 1.65) / GAIN, (lo - 1.65) / GAIN
report(abs(hi - 3.3 * 28.7 / 38.7) < 1e-3 and abs(lo - 3.3 * 10 / 38.7) < 1e-3 and 60 < amps_hi < 120 and -120 < amps_lo < -60,
       f"trip levels: by hand 3.3 x 28.7 / 38.7 = {3.3 * 28.7 / 38.7:.3f} V and 3.3 x 10 / 38.7 = {3.3 * 10 / 38.7:.3f} V; from the parts {hi:.3f} / {lo:.3f} V, which is "
       f"{amps_hi:+.0f} / {amps_lo:+.0f} A about the amplifiers' 1.65 V middle at 10 mV/A: beyond the 60 A peak, inside the battery switch's 120 A instant trip")
pull = v("pull-up: overcurrent line")
report(3.3 / pull <= 1e-3 + 1e-9,
       f"the joined comparator outputs: 3.3 V / {pull / 1e3:g} kohm = {3.3 / pull * 1e3:.2f} mA through the one that pulls low, within the 0.1 to 1 mA TI recommends (LM339LV p19)")
tau = value_of(next(p["value"] for p in PARTS if p["note"] == "current filter")) * value_of(next(p["value"] for p in PARTS if p["note"] == "always in: fast setting"))
# FROM THE FAULT TO THE GATE. Until 2026-12-06 this line stopped at the comparator: the trip then acted only on the
# gate driver's ENABLE pin, for which TI gives nothing faster than "up to 1 ms to sleep" (SLVSDY6A p12, tSLEEP), so the
# sum had no end (audit 1.5). The trip now also takes the six switch commands low through AND gates (circuit.py,
# "THE TRIP GATES"), and the chain can be added up to the driver's output. Every DRV8353 command pin is checked to be
# fed by such a gate, with TRIP_OK on its other input.
T_CMP, T_INV, T_LATCH, T_AND, T_DRV = 0.45e-6, 4.6e-9, 5.9e-9, 4.7e-9, 200e-9
# comparator at 5 mV overdrive (LM339LV p16, read by eye); SN74LVC1G14 most at 3.3 V (SCES218 p1); SN74LVC1G74 most at 3.3 V
# (its datasheet p1: its general figure; PRE to Q is not given apart); SN74LVC2G08 most at 3.3 V (SCES198 p1); DRV8353 command
# to gate output, typical, no maximum given (SLVSDY6A p12, tPD)
drv = next(q for q in PARTS if q["value"] == "DRV8353RS")
commands = {name: q_net for number, q_net in drv["nets"].items() for name, _ in [pin_kinds(drv)[number]] if name.startswith(("INH", "INL"))}
gated = {}
for name, net in commands.items():
    feeders = [q for q, _, pin, kind in on_net(net) if kind == "output"]
    gated[name] = any(q["value"].startswith("SN74LVC2G08") and "TRIP_OK" in q["nets"].values() for q in feeders)
chain = tau + T_CMP + 2 * T_INV + T_LATCH + T_AND + T_DRV
hand = 1.0e-6 + 0.45e-6 + 2 * 4.6e-9 + 5.9e-9 + 4.7e-9 + 200e-9
report(tau <= 2e-6 and all(gated.values()) and len(gated) == 6 and abs(chain - hand) < 1e-9 and chain < 3e-6,
       f"from a fault to the gate driver's output: by hand 1.0 us (1 kohm and 1 nF) + 0.45 us (comparator) + 2 x 4.6 ns (inverters) + 5.9 ns (latch) "
       f"+ 4.7 ns (trip gate) + 200 ns (driver, typical) = {hand * 1e6:.2f} us; from the parts {chain * 1e6:.2f} us, under 3 us (design limit, no reference); "
       f"all six of the driver's command pins are fed through a trip gate" + ("" if all(gated.values()) else ": NOT " + ", ".join(k for k, g in gated.items() if not g))
       + ". With the slow filter setting the first term is 16 us. Then the MOSFET's own turn-off, which lesson 08 covers")

# ================================================================ 5. the sensor inputs
print("5. The sensor inputs")
up, n_up, n_down = v("encoder 1 A bias, +"), v("encoder 1 A bias, - upper"), v("encoder 1 A bias, - lower")
minus = 3.3 * n_down / (n_up + n_down)
report(abs(minus - 1.65) < 1e-3 and 3.3 - minus > 0.2 and 0 - minus < -0.2 and v("encoder 1 A termination") == 120,
       f"encoder input, jumper cut (single-ended): - held at 3.3 x 4.7 / 9.4 = {minus:.2f} V, so + at 3.3 V or 0 V is {3.3 - minus:+.2f} or {-minus:+.2f} V across the "
       f"receiver, beyond its +-0.2 V thresholds (AM26LV32E p5); jumper made: 120 ohm across, for a differential encoder")
hall = v("Hall A series") * v("Hall A filter")
lim = v("limit 1 series") * v("limit 1 filter")
report(abs(hall - 1e-6) < 1e-9 and abs(lim - 10e-6) < 1e-9 and 3.3 / v("Hall A pull-up") < 1e-3,
       f"Hall and limit inputs: 1 kohm x 1 nF = {hall * 1e6:.0f} us and 1 kohm x 10 nF = {lim * 1e6:.0f} us of filtering; a Hall sensor's output sinks "
       f"3.3 V / 4.7 kohm = {3.3 / v('Hall A pull-up') * 1e3:.2f} mA")
rs, cd, cc = v("bridge signal +, series"), v("bridge signal filter, across"), v("bridge signal filter, +")
f_diff = 1 / (2 * math.pi * 2 * rs * (cd + cc / 2))
report(abs(f_diff - 1 / (2 * math.pi * 2e3 * 10.5e-9)) < 1 and f_diff > 1e3,
       f"force bridge filter: by hand 1 / (2 pi x 2 kohm x 10.5 nF) = {1 / (2 * math.pi * 2e3 * 10.5e-9) / 1e3:.1f} kHz across the pair; from the parts "
       f"{f_diff / 1e3:.1f} kHz, well above the converter's slow rates")
# ================================================================ 6. the FPGA's banks
print("6. The FPGA's banks")
import csv                                                  # noqa: E402
import schlib                                               # noqa: E402
BANK = {row[0]: row[2] for row in csv.reader(open(pathlib.Path(circuit.__file__).parent / "pins/LFE5U-25F-BG256-banks.csv"))
        if row and not row[0].startswith("#") and row[0] != "ball"}
DRIVES = {"output", "open_collector", "tri_state", "bidirectional"}
fpga = next(p for p in PARTS if p["value"].startswith("LFE5U"))
drivers = {}
for q in PARTS:
    if q is fpga:
        continue
    pins = schlib.symbol_pins(circuit.symbol(q["lib"]), q["lib"].split(":")[1])
    for _, number, name, *rest in pins:
        net = q["nets"].get(number)
        if net and (rest[-1] in DRIVES or (q["lib"].startswith("Connector") and q["lib"] != "Connector:TestPoint")):   # (a test point is a bare pad, not a source)
            drivers.setdefault(net, []).append(f"{q['ref']}.{name}")
wrong, checked = [], 0
for ball, net in fpga["nets"].items():
    if net in drivers and net not in ("GND", "+3V3", "+1V1", "+2V5_AUX"):
        checked += 1
        if BANK.get(ball) not in ("0", "1", "8", "40"):
            wrong.append(f"{net} on {ball} (bank {BANK.get(ball)}, driven by {drivers[net][0]})")
# By hand, from FPGA_BALLS: 30 inputs in rows A, B and C, less the five that arrive through a series resistor (two limit
# switches, the isolator's three), whose FPGA-side nets carry no driver; plus the flash's data out (bank 8) and S_MOSI
# (the motion sensor's pin on it may drive): 30 - 5 + 2 = 27. (24 until 2026-12-06: the three Hall lines then came
# through a series resistor too; each now has a Schmitt inverter's output on its ball.)
hand = 27
report(not wrong and checked == hand,
       f"every FPGA ball another chip drives is in bank 0, 1 or 8, which may be driven before the core is up (FPGA-DS-02012 p52 section 3.6): "
       f"{checked} such balls (by hand from FPGA_BALLS: 30 - 5 + 2 = {hand}; those behind a series resistor, JTAG's three among them, carry no "
       f"driver on the FPGA's side)" + (f"; NOT: {'; '.join(wrong)}" if wrong else ""))

# ================================================================ 7. the audit's fixes (2026-12-06)
print("7. The audit's fixes (2026-12-06)")
import itertools                                           # noqa: E402

# ---- 7a. the hardware over-voltage trip and the ladder that keeps VBUS under 80 V
ov_up1, ov_up2, ov_low = v("bus over-voltage divider, upper 1"), v("bus over-voltage divider, upper 2"), v("bus over-voltage divider, lower")
t_up, t_low = v("over-voltage trip level, upper"), v("over-voltage trip level, lower")
c_up, c_low, c_hyst, c_pull = v("over-voltage reference, upper"), v("over-voltage reference, lower"), v("over-voltage hysteresis"), v("pull-up: over-voltage comparator")
trip_nominal = 3.3 * t_low / (t_up + t_low) * (ov_up1 + ov_up2 + ov_low) / ov_low
TOL = 0.01                                                 # every resistor here is a 1 % part (../bom.md)
trip_range, chop_range, order = [], [], []
for rail in (3.22, 3.39):
    for e in itertools.product((1 - TOL, 1 + TOL), repeat=9):
        kk = ov_low * e[2] / (ov_up1 * e[0] + ov_up2 * e[1] + ov_low * e[2])
        trip = rail * t_low * e[4] / (t_up * e[3] + t_low * e[4]) / kk
        a, b, c = 1 / (c_up * e[5]), 1 / (c_low * e[6]), 1 / (c_hyst * e[7] + c_pull * e[8])
        chop = rail * (a + c) / (a + b + c) / kk
        trip_range.append(trip); chop_range.append(chop); order.append(trip / chop)
trip_min, trip_max = min(trip_range), max(trip_range)
hand = 3.3 * 12.1 / 22.1 * 334 / 10
hand_max = hand * 3.39 / 3.3 * 1.03                        # the rail's most, and about 3 % from five resistors of 1 %
cmp = [q for q in PARTS if q["value"].startswith("LM339LV") and "OV_TRIP_REF" in q["nets"].values()]
kinds = pin_kinds(cmp[0]) if cmp else {}
wired = False
for n in "1234":
    pins = {name: cmp[0]["nets"][number] for number, (name, _) in kinds.items()} if cmp else {}
    if pins.get(f"IN{n}+") == part("over-voltage trip level, upper")["nets"]["2"] and pins.get(f"IN{n}-") == part("bus over-voltage divider, lower")["nets"]["1"]:
        wired = pins.get(f"OUT{n}") in part("pull-up: overcurrent line")["nets"].values()
report(wired and abs(trip_nominal - hand) < 0.05 and abs(trip_max - hand_max) < 0.5 and min(order) > 1.0 and trip_max < TVS_LEAST and trip_min > FULL + 5,
       f"hardware over-voltage trip: by hand 3.3 V x 12.1 / 22.1 x 334 / 10 = {hand:.1f} V, at most {hand:.1f} x 3.39 / 3.3 x 1.03 = {hand_max:.1f} V; from the parts "
       f"{trip_nominal:.1f} V, {trip_min:.1f} to {trip_max:.1f} V over the rail's range and every 1 % resistor at its worst (512 cases a rail): always above the "
       f"brake resistor's switch-on level (by {100 * (min(order) - 1):.1f} % at least: both hang on the same rail and the same divider), under the "
       f"{TVS_LEAST} V at which the surge diode may start, and {trip_min - FULL:.1f} V above a full battery; its comparator's output is joined to the overcurrent line")
V_LIMIT = 80.0                                             # DRV8353 VM, absolute maximum (SLVSDY6A p10); the bulk capacitors' rating (EEHZS1K101UP, ../bom.md)
cans = sum(value_of(q["value"]) for q in PARTS if q["lib"] == "Device:C_Polarized" and set(q["nets"].values()) == {"VBUS", "GND"})
room = 0.5 * cans * (V_LIMIT ** 2 - trip_max ** 2)
TRIP_AMPS = 80.0
l_most = 2 * room / (1.5 * TRIP_AMPS ** 2)                 # a three-phase winding at a peak current I holds 3/2 x L x I^2 / 2 ... see below
hand_room = 0.5 * 600e-6 * (80 ** 2 - 64 ** 2)
report(abs(room - hand_room) / hand_room < 0.05 and room > 0.5,
       f"what the trip leaves room for: by hand 600 uF / 2 x (80^2 - 64^2) = {hand_room:.2f} J between the trip's highest level and {V_LIMIT:.0f} V; from the parts "
       f"({cans * 1e6:.0f} uF of cans, the ceramics not counted) {room:.2f} J. A motor's windings at the {TRIP_AMPS:.0f} A trip level hold 3/4 x L x I^2 "
       f"(three phases, L per phase): {room:.2f} J is a motor of up to {l_most * 1e6:.0f} uH per phase. The surge diode then takes the rest "
       f"(sim/13_overvoltage_ladder). NOT COVERED: a larger motor, or one spun past the speed at which its own voltage exceeds the bus")

# ---- 7b. the voltage dividers read to 80 V and beyond
R_0603_MAX = 75.0                                          # V across an 0603 resistor (Vishay doc 20035 p2; ../bom.md)
def chain(top, bottom):
    """The resistors from net `top` down to the reading net `bottom` (two in series), and the one from there to ground."""
    first = next(q for q in PARTS if q["lib"] == "Device:R" and top in q["nets"].values() and q["note"].startswith(("phase voltage divider", "bus voltage divider")))
    mid = next(n for n in first["nets"].values() if n != top)
    second = next(q for q in PARTS if q["lib"] == "Device:R" and q is not first and mid in q["nets"].values())
    low = next(q for q in PARTS if q["lib"] == "Device:R" and set(q["nets"].values()) == {bottom, "GND"})
    return [value_of(first["value"]), value_of(second["value"])], value_of(low["value"]), set(second["nets"].values()) == {mid, bottom}
dividers = {"bus": chain("VBUS", "VBUS_SENSE"), **{f"phase {ph}": chain(f"MOT_{ph}", f"SENS_{ph}") for ph in circuit.PHASES}}
full = {k: 3.22 * (sum(u) + l) / l for k, (u, l, _) in dividers.items()}
across = {k: max(V_LIMIT * r / (sum(u) + l) for r in u) for k, (u, l, _) in dividers.items()}
hand = (3.22 * 85.7 / 3.3, 80 * 41.2 / 85.7)
report(all(joined for *_, joined in dividers.values()) and all(abs(f - hand[0]) < 0.1 for f in full.values()) and min(full.values()) > V_LIMIT
       and all(abs(a - hand[1]) < 0.1 for a in across.values()) and max(across.values()) < R_0603_MAX,
       f"voltage readings: by hand full scale is 3.22 V x 85.7 / 3.3 = {hand[0]:.1f} V at the rail's least, and each upper resistor has 80 x 41.2 / 85.7 = "
       f"{hand[1]:.1f} V across it at {V_LIMIT:.0f} V; from the parts {min(full.values()):.1f} V on all four dividers (the bus and three phases), "
       f"{max(across.values()):.1f} V: full scale above the {V_LIMIT:.0f} V the bus parts are rated for (it was 59.3 V), under the {R_0603_MAX:.0f} V an 0603 resistor may carry")

# ---- 7c. no connector pin beside the sensor supply reaches an FPGA ball through resistors alone
SUPPLIES = {"GND", "GND_F", "+3V3", "+5V", "+V_SENS", "+5V_F", "VBUS", "+3V3_ADC", "BRIDGE_EXC"}
balls = {net: ball for ball, net in fpga["nets"].items() if net and net not in SUPPLIES}
exposed = []
for q in PARTS:
    if not q["lib"].startswith("Connector") or "+V_SENS" not in q["nets"].values():
        continue
    for start in set(q["nets"].values()) - SUPPLIES - {None}:
        todo, seen = [start], set()
        while todo:
            net = todo.pop()
            if net in seen or net in SUPPLIES:
                continue
            seen.add(net)
            if net in balls:
                exposed.append(f"{q['value']} pin on {start} reaches FPGA ball {balls[net]} ({net})")
            todo += [n for r, *_ in on_net(net) if r["lib"] == "Device:R" for n in r["nets"].values()]
inverters = [q for q in PARTS if q["value"].startswith("SN74LVC1G14") and any(n and n.startswith("HALL_") and n.endswith("_F") for n in q["nets"].values())]
SENSOR_MOST = 5.25                                         # V: the sensor supply at its highest, taken as USB's upper limit (allowance; the 5 V regulator sets 5.0 V)
report(not exposed and len(inverters) == 3 and SENSOR_MOST < INV_MEANT and all(n in balls for q in inverters for n in q["nets"].values() if n and n.endswith("_N")),
       f"sensor lines and the FPGA: a sensor on the {SENSOR_MOST} V supply can put that on its line; the FPGA's pins may not pass 3.63 V (FPGA-DS-02012 p51). "
       f"No pin of a connector that carries the sensor supply reaches an FPGA ball through resistors alone"
       + (": NOT SO: " + "; ".join(exposed) if exposed else "") + f"; the three Hall lines each pass an inverter whose input is meant for {INV_MEANT} V (SCES218 p6)")

# ---- 7d. the bridge's oscillator is silent unless the cable powers the board
osc = part("12 MHz oscillator, bridge")
tri = next(net for number, net in osc["nets"].items() if pin_kinds(osc)[number][0] == "Tri-state")
mux = part("5 V switch-over")
mux_pins = {name: mux["nets"].get(number) for number, (name, _) in pin_kinds(mux).items()}
pull = [q for q, *_ in on_net(tri) if q["lib"] == "Device:R" and "+3V3" in q["nets"].values()]
ST_LOW, TRI_OFF = 0.1, 0.3 * 3.22                           # TPS2116 ST low at 1 mA, most (SLVSFG1A p6); the oscillator's output is off at 0.3 x Vdd or less (ECS-2520MV p1)
amps = 3.39 / value_of(pull[0]["value"]) if pull else float("inf")
report(tri == mux_pins["ST"] and mux_pins["VIN1"] == "+5V_USB" and len(pull) == 1 and amps <= 1e-3 and ST_LOW < TRI_OFF and not pushers(tri),
       f"USB bridge's oscillator: its output-enable pad is the 5 V switch-over's status pin, which is low unless the cable's 5 V is the input in use "
       f"(TPS2116 p11): on battery the oscillator's output is off and nothing drives the unpowered bridge. Pull-up 3.39 V / 10 kohm = {amps * 1e3:.2f} mA, "
       f"within the 1 mA the pin's {ST_LOW} V low level is given at; {ST_LOW} V is under the {TRI_OFF:.2f} V (0.3 x Vdd) that switches the output off")

# ---- 7e. the converters' reference filter
r_ref = v("converter reference filter")
c_ref = sum(value_of(q["value"]) for q in PARTS if q["lib"] == "Device:C" and set(q["nets"].values()) == {"+3V3_ADC", "GND"})
adcs = [q for q in PARTS if q["value"] == "ADS7038"]
on_filtered = all("+3V3_ADC" in [net for number, net in q["nets"].items() if pin_kinds(q)[number][0] == "AVDD"] for q in adcs)
I_AVDD = 550e-6                                            # A each, most, at full rate (SBAS979C p6)
drop, corner = len(adcs) * I_AVDD * r_ref, 1 / (2 * math.pi * r_ref * c_ref)
report(on_filtered and abs(drop - 2 * 550e-6 * 2.2) < 1e-6 and drop < 3e-3 and abs(corner - 1 / (2 * math.pi * 2.2 * 2e-6)) < 100 and corner < 1.5e6 / 20,
       f"converters' reference (their AVDD pins): by hand 2 x 0.55 mA x 2.2 ohm = {2 * 0.55 * 2.2:.2f} mV lost and 1 / (2 pi x 2.2 ohm x 2 uF) = "
       f"{1 / (2 * math.pi * 2.2 * 2e-6) / 1e3:.0f} kHz; from the parts {drop * 1e3:.2f} mV and {corner / 1e3:.0f} kHz: the 3.3 V regulator's 1.5 MHz ripple "
       f"arrives {math.hypot(1, 1.5e6 / corner):.0f} times smaller. The {drop * 1e3:.1f} mV shifts the zero-current reading by {drop / 2 / GAIN:.2f} A, which the firmware's zeroing takes out")

# ---- 7f. why the current reading uses a fifth of the converter's range
SWING_HIGH, SWING_LOW = 3.22 - 0.2, 0.010                  # INA240 output: to within 0.2 V of its supply and 10 mV of ground, worst (SBOS662 p5)
step = 3.3 / 4096 / GAIN
fits = SWING_LOW < lo * 3.22 / 3.3 and hi * 3.22 / 3.3 < SWING_HIGH
next_gain = 50 * 0.5e-3                                    # the INA240A2, the next gain made (SBOS662 p1)
fits_next = 1.65 + amps_hi * next_gain < SWING_HIGH
report(abs(step - 3.3 / 4096 / 0.01) < 1e-9 and fits and not fits_next,
       f"current reading: by hand 3.3 V / 4096 / 10 mV per A = {3.3 / 4096 / 0.01 * 1e3:.0f} mA a step, +-165 A full scale. The trip levels ({lo:.2f} and {hi:.2f} V for "
       f"-+{amps_hi:.0f} A) must lie inside the amplifier's output swing ({SWING_LOW * 1e3:.0f} mV to {SWING_HIGH:.2f} V), and they do; with the next gain made "
       f"(50, INA240A2) the {amps_hi:.0f} A level would need {1.65 + amps_hi * next_gain:.2f} V, which the amplifier cannot reach. So gain 20 on 0.5 milliohm "
       f"stays: the range is set by the trip, not copied. Finer steps come from the converter's own averaging (SBAS979C p1), in firmware")

# ---- 7g. the stop line against a wrong plug
r_stop = v("stop line series resistor")
z_stop = ZENER[part("stop line clamp")["value"]]
keyed = all("JST_GH" in fp for _, _, _, value, fp, *_ in circuit.PARTS if value.startswith("CAN ") and value[4:].isdigit())
WRONG = 24.0
i_wrong, p_wrong = (WRONG - z_stop[0]) / r_stop, (WRONG - z_stop[0]) ** 2 / r_stop
report(keyed and z_stop[1] <= 5.0 + 0.5 and p_wrong < 0.1 and not pushers("RUN_F"),
       f"CAN connectors: both keyed (JST GH), so a plug cannot go in turned round. Stop line with {WRONG:.0f} V on it by mistake: by hand (24 - 4.8 V) / 4.7 kohm = "
       f"{(24 - 4.8) / 4.7:.1f} mA and {(24 - 4.8) ** 2 / 4700 * 1e3:.0f} mW in the resistor; from the parts {i_wrong * 1e3:.1f} mA, {p_wrong * 1e3:.0f} mW of its 100 mW; "
       f"the Zener holds the isolator's input to {z_stop[1]} V at most, within 0.5 V of its 5 V supply (SLLSER1H p6). NOT COVERED: the battery's 50 V on that pin "
       f"({(50.4 - z_stop[0]) ** 2 / r_stop * 1e3:.0f} mW in the resistor), and a steady wrong voltage on the 5 V pin")

# ---- 7h. the fuse's heat (its copper is measured by powerpaths.py)
FUSE_COLD, FUSE_DROP = 1.05e-3, 0.115                      # ohm cold; V across it at its rated 50 A (Littelfuse 456SDE p1)
cold, hot = 30 ** 2 * FUSE_COLD, (30 / 50) ** 2 * 50 * FUSE_DROP
report(abs(cold - 0.945) < 1e-3 and abs(hot - 2.07) < 0.01,
       f"fuse heat at 30 A: by hand 30^2 x 1.05 milliohm = {0.9 * 1.05:.2f} W cold, and (30/50)^2 x 50 A x 115 mV = {0.36 * 5.75:.2f} W taking its hot voltage drop; "
       f"from the figures {cold:.2f} and {hot:.2f} W. Littelfuse gives the 50 A rating on 25 mm of 6 oz copper, or wherever the body stays under 90 C (p3): "
       f"this board has neither, so powerpaths.py estimates the body's temperature from the copper and vias actually there")

print("        Not covered: switching behaviour of any regulator; the FPGA's real current (only allowed for); resistor tolerances in the")
print("        chopper's levels; a battery's short-circuit current against the fuse's 600 A breaking rating.")
sys.exit(0 if ok else 1)
