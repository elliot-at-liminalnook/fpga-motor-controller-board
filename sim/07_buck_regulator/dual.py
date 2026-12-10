#!/usr/bin/env python3
"""Lesson 07 asked again of the TWO-CHANNEL board (board/dual/circuit.py).

Lesson 07 studied the 3.3 V regulator INSIDE the gate driver chip (the DRV8353RS's built-in LM5008A): does it see
enough ripple at its feedback pin, what does the board draw from it, and at what frequency does it then switch?

On the two-channel board that regulator is not used. There are two gate drivers, so two of these regulators, and both
are switched off by a wire. The rails come from a separate chain instead (lesson 17):
    battery bus -> 12 V (LM5164) -> 5 V (TPS62933) -> 3.3 V (TLV62569).
So this script does what is left of the lesson:

  1. THE REGULATOR THAT WAS CUT. Reads both gate drivers' regulator pins from circuit.py and checks each against the
     datasheet: is it really off, is every pin inside its rating, and what does it still draw from the battery?
  2. COULD IT HAVE STAYED? The lesson's own circuit, with this board's load, by the lesson's own formulas. By hand.
  3. THE LESSON'S QUESTION, ASKED OF ITS SUCCESSOR. Lesson 07's regulator was of the "constant on-time" kind: no
     clock; each time the feedback pin falls to a reference the switch closes for a fixed time. Such a regulator
     needs "ripple" (a small saw-tooth) at its feedback pin, and its frequency falls when the load is light. Those
     were the lesson's two subjects. One regulator of that kind is left on this board, the 12 V one (LM5164), the
     first step from the battery. Lesson 17 ran it at the worst load only. Here it is run as lesson 07 ran its own:
     heavy load and light, battery empty, full and at the over-voltage trip, each figure by hand first.
  4. THE DATASHEET'S RULES for that regulator's ripple network, with the simulated figures.
  5. THE BUS IS NOT STEADY ON THIS BOARD. Two motor bridges pull current from it in pulses. One run with a ripple on
     the bus, to see what reaches the 12 V rail.

Lines printed:
  PASS / FAIL   a simulated figure against its hand figure (tolerance on the line), or the circuit as drawn against
                a datasheet rule. Any FAIL makes the script exit with code 1.
  (no mark)     for information.

Every part value is read from board/dual/circuit.py when this runs. Datasheet figures are typed here with their pages
(PDF pages; files in docs/datasheets):
  DRV  = TI DRV8353, SLVSDY6A        BK12 = TI LM5164, SNVSAU4D        SRR = Bourns SRR1208

THE MODEL of the 12 V regulator is NOT TI's. It is the one lesson 17 uses, written out again: a comparator ("switch on
when the feedback pin is at or below 1.2 V", BK12 p10), an on-timer (RON / (2.5 x VIN) microseconds, p12 eq. 11), an
off-timer (50 ns at least, p13), two switches (0.725 and 0.33 ohm, p5), and "diode emulation": the lower switch opens
when the coil current reaches zero (p11, p13). Around it, the parts circuit.py draws.

NOT COVERED (DUAL.md says more): nothing is measured, no board exists. Typical datasheet values, no tolerances. The
chip's sleep between far-apart pulses and its 9 us wake-up (BK12 p15). Its current limit (no run reaches it). The
capacitors' loss of capacitance with voltage. The real ripple on the bus (an allowance is used). Start-up (lesson 17).
"""
import concurrent.futures
import math
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BOARD = HERE / "../../board/dual"
sys.path.insert(0, str(HERE / "../../board/channel"))
sys.path.insert(0, str(BOARD))
import circuit  # noqa: E402

ok = True
counts = {"PASS": 0, "FAIL": 0}


def report(passed, text):
    """One checked line. Sets the exit code."""
    global ok
    ok &= bool(passed)
    counts["PASS" if passed else "FAIL"] += 1
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def line(name, sim, hand, tol, unit):
    """One simulation-against-hand line, in lesson 07's form."""
    err = abs(sim - hand) / abs(hand)
    report(err <= tol, f"{name:30s} sim {sim:9.3f}  hand {hand:9.3f} {unit:4s} diff {err:5.1%}  (tolerance {tol:.1%})")


def note(text):
    print(f"        {text}")


def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


# ---------------------------------------------------------------- the circuit's values, from circuit.py
# PARTS rows are (group, ref, lib_id, value, footprint, {pin number: net}, datasheet, note).
NOTES = {n: value for _, _, _, value, _, _, _, n in circuit.PARTS}
v = lambda n: value_of(NOTES[n])  # noqa: E731
DRIVERS = [(ref, nets, n) for _, ref, _, value, _, nets, _, n in circuit.PARTS if value.startswith("DRV8353RS")]
REGS = [value for _, _, _, value, _, _, _, n in circuit.PARTS if n == "12 V regulator"]

RON = v("12 V regulator on-time")
R_TOP, R_BOT = v("12 V feedback, upper"), v("12 V feedback, lower")
RA, CA, CB = v("12 V ripple injection, resistor"), v("12 V ripple injection, capacitor"), v("12 V ripple injection, coupling")
m = re.search(r"\s([\d.]+)u\s+([\d.]+)A", NOTES["12 V regulator inductor"])
L, L_HEAT = float(m.group(1)) * 1e-6, float(m.group(2))
C12 = sum(value_of(value) for _, _, lib, value, _, nets, _, _ in circuit.PARTS if lib == "Device:C" and set(nets.values()) == {"+12V", "GND"})
ETA = circuit.EFFICIENCY                                # an ALLOWANCE in circuit.py, for each regulator
I12_WORST = circuit.BY_HAND["+12V"] * 1e-3              # A: both encoder cables shorted (circuit.py's own sum)
LOAD33 = sum(n * each for _, n, each, _ in circuit.LOADS["+3V3"]) * 1e-3
LOAD33_CHIPS = sum(n * each for what, n, each, _ in circuit.LOADS["+3V3"] if "module" not in what and "FPGA" not in what) * 1e-3
MODULE = next(n * each for what, n, each, _ in circuit.LOADS["+5V"] if "module" in what) * 1e-3     # A at 5 V: ALLOWANCE in circuit.py
ENC_PORTS = next(n for what, n, _, _ in circuit.LOADS["+5V"] if what == "TPS2553")
ENC_NORMAL = 0.05                                       # A each: circuit.py's guess ("two encoders drawing 50 mA each")
# The FPGA's STANDING current is in a comment of circuit.py, not in its tables (Gowin DS1103 table 3-19: about 45 mW,
# 11 mA from 5 V). If that comment changes, this figure must be read again.
MODULE_STANDING = 0.011
STANDING_TEXT = "11 mA from 5 V at 85 %" in (BOARD / "circuit.py").read_text()
V_EMPTY, V_FULL, V_TRIP = 36.0, circuit.ENTRY["battery_V"], circuit.ENTRY["bus_trip_V"]     # 36 V = 3.0 V a cell: assumed, as lesson 07
V_NOMINAL = 12 * 3.7                                    # 12 cells at 3.7 V

# ---------------------------------------------------------------- datasheet figures, typical unless marked
# The 12 V regulator, BK12:
VREF = 1.2                          # V, feedback reference (p5)
RHS, RLS = 0.725, 0.33              # ohm, upper and lower switch (p5)
TOFF_MIN, TON_MIN = 50e-9, 50e-9    # s (p13; p4)
PEAK_MIN = circuit.PEAK_LIMIT_12V * 1e-3                # A, the peak limit at least (p6)
PEAK_MOST = circuit.PEAK_LIMIT_12V_MOST * 1e-3          # A, at most (p6)
SATURATES = circuit.COIL_12V_SATURATES * 1e-3           # A (SRR p1, typical)
FB_RIPPLE_LEAST, FB_RIPPLE_USUAL = 12e-3, 20e-3         # V: "20mV ... at typical operating conditions, while ensuring a 12mV minimum ... at minimum VIN" (p19)
SLEEP_AFTER, WAKE = 15e-6, 9e-6     # s: idle longer than this and the chip sleeps; it takes this long to wake (p11, p15)
DCR = 0.135                         # ohm, the coil's resistance at most (SRR p1)
assert "SRR1208-680YL" in NOTES["12 V regulator inductor"], "the 12 V coil is no longer the one whose resistance is typed here"
ESR = 0.003                         # ohm: ALLOWANCE for the output capacitors' own resistance, as lesson 17
C_SW = 100e-12                      # F: ALLOWANCE for the stray capacitance of the switch node, as lesson 17
# The regulator inside the gate driver, DRV:
DRV_PIN = {"SW": "42", "VIN": "43", "VCC": "44", "BST": "45", "RCL": "46", "RT/SD": "47", "FB": "48"}   # RGZ package, DRV8353RS (p8, p9)
SD_THRESHOLD_LEAST = 0.4            # V: below this the regulator is off for certain (p17, "Remote shutdown threshold", least)
VIN_MOST, VIN_ABS = 95.0, 100.0     # V: recommended (p11) and absolute most (p10)
IN_PIN_ABS = (-0.3, 7.0)            # V: FB, RCL, RT/SD (p10)
VCC_CAP_LEAST = 0.47e-6             # F: "must be a minimum of 0.47 uF" (p48); the pin table asks 0.47 uF, 16 V (p9)
I_OFF, I_OFF_MOST = 110e-6, 176e-6  # A from VIN when shut down, typical and most, given at VIN = 48 V (p17)
I_RUNNING = 550e-6                  # A from VIN when running, typical (p17)
DRV_THETA = 24.7                    # C/W, junction to air, RGZ package (p11)
DRV_BUCK_RATED = 0.35               # A (p21 and p46: "350-mA buck regulator")

VOUT = VREF * (R_TOP + R_BOT) / R_BOT       # the divider's figure, before the ripple's small lift
SHARE = R_BOT / (R_TOP + R_BOT)             # how much of the rail the feedback pin sees
R_PAR = R_TOP * R_BOT / (R_TOP + R_BOT)     # the divider as the feedback pin's own load
FSW = VOUT * 2500 / (RON / 1e3) * 1e3       # Hz, BK12 p10 eq. 1

# ================================================================ 0. what is drawn
print("0. What board/dual/circuit.py draws")
report(len(DRIVERS) == len(circuit.CHANNELS) == 2, f"{len(DRIVERS)} gate drivers (DRV8353RS), one for each motor: {', '.join(ref for ref, _, _ in DRIVERS)}. Each has lesson 07's regulator inside")
report(REGS == ["LM5164DDAR"], f"the 12 V regulator is {REGS}: the one constant on-time regulator in use on this board (the 5 V and 3.3 V ones work by a clock and by a timed off period: lesson 17)")
note(f"its parts: on-time resistor {RON / 1e3:g} k, coil {L * 1e6:g} uH, output capacitors {C12 * 1e6:g} uF, divider {R_TOP / 1e3:g} k over {R_BOT / 1e3:g} k,")
note(f"ripple network {RA / 1e3:g} k and {CA * 1e9:g} nF, joined to the feedback pin through {CB * 1e12:g} pF")
report(STANDING_TEXT, "circuit.py still gives the FPGA's standing current as 11 mA from 5 V (a comment; used below for the lightest load)")

# ================================================================ 1. the regulator that was cut
print("\n1. Lesson 07's regulator on this board: switched off, twice")
for ref, nets, what in DRIVERS:
    pin = {name: nets[number] for name, number in DRV_PIN.items()}
    report(pin["RT/SD"] == "GND", f"{ref} ({what}): RT/SD is joined to {pin['RT/SD']}. \"The LM5008A can be remotely disabled by taking the RT/SD pin to ground\" (DRV p49); "
           f"off for certain below {SD_THRESHOLD_LEAST} V (p17). So it never switches, whatever the other pins do")
    report(pin["VIN"] == "VBUS" and V_TRIP < VIN_MOST, f"{ref}: VIN is on {pin['VIN']}. The bus trips at {V_TRIP} V; the pin is recommended to {VIN_MOST:.0f} V (p11) and stands {VIN_ABS:.0f} V (p10)")
    report(pin["FB"] == "GND" and pin["RCL"] == "GND" and IN_PIN_ABS[0] <= 0 <= IN_PIN_ABS[1],
           f"{ref}: FB and RCL are on GND, inside their {IN_PIN_ABS[0]} to {IN_PIN_ABS[1]:.0f} V rating (p10). The datasheet does not say what to do with them on an unused regulator: no reference, design decision")
    report(pin["SW"] is None and pin["BST"] is None, f"{ref}: SW and BST are left open (no coil, no diode, no boot capacitor). Nothing can drive them with the switch held off. No reference, design decision")
    vcc_caps = [value_of(value) for _, _, lib, value, _, cn, _, _ in circuit.PARTS if lib == "Device:C" and set(cn.values()) == {pin["VCC"], "GND"}]
    report(len(vcc_caps) == 1 and vcc_caps[0] >= VCC_CAP_LEAST * 0.999, f"{ref}: VCC (the regulator's own 7 V supply) has {sum(vcc_caps) * 1e9:.0f} nF to GND; the least asked is {VCC_CAP_LEAST * 1e9:.0f} nF (p48, p9). "
           f"It is exactly the least, with nothing to spare for the capacitor's tolerance: see DUAL.md")
p_typ, p_most = V_FULL * I_OFF, V_TRIP * I_OFF_MOST
note(f"what it still costs, by hand: shut down, each draws {I_OFF * 1e6:.0f} uA from the bus, {I_OFF_MOST * 1e6:.0f} uA at most (p17, given at 48 V).")
note(f"At {V_FULL} V that is {p_typ * 1e3:.1f} mW a chip; at the trip, {V_TRIP} V and the most, {p_most * 1e3:.1f} mW, which warms the chip {p_most * DRV_THETA:.2f} C ({DRV_THETA} C/W, p11).")
note(f"Both together: {len(DRIVERS) * I_OFF * 1e6:.0f} uA, {len(DRIVERS) * p_typ * 1e3:.0f} mW. Running, each would draw {I_RUNNING * 1e6:.0f} uA before any load (p17).")
report(len(DRIVERS) * I_OFF_MOST < 1e-3 and p_most * DRV_THETA < 1.0, f"the two dormant regulators together draw under 1 mA ({len(DRIVERS) * I_OFF_MOST * 1e6:.0f} uA at most) and warm their chips by under 1 C")

# ================================================================ 2. could it have stayed?
print("\n2. Could lesson 07's regulator have fed this board? By hand, with the lesson's own circuit and formulas")
SUFFIX = {"k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12}
OLD = {name: float(number) * SUFFIX.get(suffix, 1) for name, number, suffix in
       re.findall(r"^\.param\s+(\w+)\s*=\s*([-\d.e]+)([kmunp]?)\b", (HERE / "buck_cot.cir").read_text(), re.M)}
old_vout = OLD["vref"] * (OLD["rfb1"] + OLD["rfb2"]) / OLD["rfb1"]
old_ripple = (V_FULL - old_vout) * OLD["kton"] * OLD["rt"] / V_FULL / OLD["lout"]
old_rail = old_vout - (LOAD33 - old_ripple / 2) * OLD["r3"]
I5_WORST = circuit.BY_HAND["+5V"] * 1e-3
note(f"the 3.3 V rail then carried {OLD['iboard'] * 1e3:.0f} mA (lesson 07). This board's carries {LOAD33 * 1e3:.0f} mA, {LOAD33 / OLD['iboard']:.0f} times as much (circuit.py's own sum).")
note(f"One such regulator is a {DRV_BUCK_RATED * 1e3:.0f} mA part (DRV p21), so the current alone would fit. But its {OLD['r3']:g} ohm ripple resistor is in the way of the load:")
note(f"the rail would sit at {old_vout:.2f} V - ({LOAD33 * 1e3:.0f} mA - half the {old_ripple * 1e3:.0f} mA ripple) x {OLD['r3']:g} ohm = {old_rail:.2f} V (the lesson's \"output voltage\" formula).")
note(f"And this board has a 5 V rail too, {I5_WORST:.2f} A at its worst for the encoders and the FPGA module, which a {DRV_BUCK_RATED * 1e3:.0f} mA regulator cannot make at any setting.")
report(I5_WORST * 5.0 > DRV_BUCK_RATED * 5.0 * len(DRIVERS), f"so the cut was needed, not a matter of taste: the 5 V rail's worst load, {I5_WORST * 5:.1f} W, is more than both built-in regulators "
       f"could give even set to 5 V ({len(DRIVERS)} x {DRV_BUCK_RATED * 5:.2f} W)")

# ================================================================ 3. the successor, by hand and simulated
I5_NORMAL = ENC_PORTS * ENC_NORMAL + MODULE + LOAD33 * 3.3 / ETA / 5.0
I12_NORMAL = I5_NORMAL * 5.0 / ETA / 12.0
I5_QUIET = MODULE_STANDING + LOAD33_CHIPS * 3.3 / ETA / 5.0
I12_QUIET = I5_QUIET * 5.0 / ETA / 12.0
I_DIV = VOUT / (R_TOP + R_BOT)              # the divider's own current, drawn from the rail


def on_time(vin):
    return RON / 1e3 / (vin * 2.5) * 1e-6   # s, BK12 p12 eq. 11


def hand_heavy(vin, i_load):
    """Hand figures when the coil current never reaches zero."""
    ton = on_time(vin)
    i = i_load + I_DIV
    v12, ripple = VOUT, 0.0
    for _ in range(3):
        ripple = (vin - i * (RHS + DCR) - v12) * ton / L
        # the saw-tooth the 453 k and 3.3 nF make from the switch node, plus the part of the rail's own ripple that is
        # in step with it (the coil's ripple current through the capacitors' resistance); the 56 pF passes both
        fb_ripple = (vin - i * RHS - v12) * ton / (RA * CA) + ripple * ESR
        # the comparator holds the LOWEST point of the feedback pin at 1.2 V; the average sits half the ripple above
        v12 = (VREF + fb_ripple / 2) / SHARE
    # in balance the coil's average voltage is zero:  duty x (vin - upper drop) = v12 + coil drop + (1 - duty) x lower drop
    duty = (v12 + i * (DCR + RLS)) / (vin - i * (RHS - RLS))
    freq = duty / ton
    # the capacitors' own ripple, and the little their resistance adds to it (worked out in DUAL.md)
    v_pp = ripple / (8 * freq * C12) + ESR**2 * C12 * ripple * freq / 2 * (1 / duty + 1 / (1 - duty))
    return {"on-time (ns)": ton * 1e9, "pulse rate (kHz)": freq / 1e3, "coil ripple (mA)": ripple * 1e3, "coil peak (mA)": (i + ripple / 2) * 1e3,
            "feedback pin ripple (mV)": fb_ripple * 1e3, "12 V ripple (mV)": v_pp * 1e3, "12 V average (V)": v12}


def hand_light(vin, i_load, n=1, c=None):
    """Hand figures when the coil current falls to zero between pulses: each pulse is one triangle of current, then
    nothing until the load has drained the capacitors back to the threshold (lesson 07's light-load sum).
    n is how many pulses come together in a bunch (1: one at a time); c the rail's capacitance if not circuit.py's."""
    c = c or C12
    ton = on_time(vin)
    i = i_load + I_DIV
    # While nothing switches the rail falls steadily, by i / C volts a second. The 56 pF passes that fall to the
    # feedback pin whole, where the divider passes only a share of it, so the pin reads a little LOW and the chip
    # fires a little early: the rail's lowest point sits this much above the divider's figure.
    v_low = VOUT + (1 - SHARE) / SHARE * (i / c) * CB * R_PAR
    v12, ipk, charge, v_pp = v_low, 0.0, 0.0, 0.0
    for _ in range(3):
        ipk = (vin - v12) * ton / L
        ipk = (vin - v12 - ipk / 2 * (RHS + DCR)) * ton / L
        tfall = ipk * L / (v12 + ipk / 2 * (RLS + DCR))
        charge = ipk / 2 * (ton + tfall)                # coulombs in one pulse
        # the capacitors charge only while the coil current exceeds the load: that part of each triangle. Between two
        # pulses of one bunch the current dips under the load for a moment, which gives a little back.
        x = i / ipk
        v_pp = charge * (n * (1 - x) ** 2 - (n - 1) * x**2) / c
        v12 = v_low + v_pp / 2
    freq = i / charge                                   # pulses a second, however they are bunched
    return {"on-time (ns)": ton * 1e9, "pulse rate (kHz)": freq / 1e3, "coil peak (mA)": ipk * 1e3,
            "12 V ripple (mV)": v_pp * 1e3, "12 V average (V)": v12, "idle (us)": (n / freq - n * (ton + tfall)) * 1e6}


def boundary(vin):
    """The load below which the coil current reaches zero: half the ripple current (BK12 p11, p15)."""
    return (vin - VOUT) * on_time(vin) / L / 2


# the load at which the pulses come at the motors' own 20 kHz, by hand (turning the light-load sum round)
PWM = 20e3
i20 = 0.02
for _ in range(20):
    i20 *= PWM / (hand_light(V_FULL, i20)["pulse rate (kHz)"] * 1e3)

BUS_RIPPLE, BUS_RIPPLE_HZ = 4.0, 40e3       # V peak to peak, Hz: an ALLOWANCE (lesson 09 found 1.9 V at 40 kHz for ONE bridge; two share this bus)

C_DOWN = 0.8                                # the rail's capacitors at 80 % of their printed value, for one run (see part 5)

#        label, battery V, load A, kind, capacitance on the rail
CASES = [
    ("battery empty, worst load", V_EMPTY, I12_WORST, "heavy", C12),
    ("battery full, worst load", V_FULL, I12_WORST, "heavy", C12),
    ("at the trip, worst load", V_TRIP, I12_WORST, "heavy", C12),
    ("battery empty, normal load", V_EMPTY, I12_NORMAL, "heavy", C12),
    ("battery full, normal load", V_FULL, I12_NORMAL, "edge", C12),
    ("battery empty, quiet board", V_EMPTY, I12_QUIET, "light", C12),
    ("battery full, quiet board", V_FULL, I12_QUIET, "light", C12),
    ("battery full, 20 kHz load", V_FULL, i20, "light", C12),
    ("battery full, quiet board, capacitors 20 % down", V_FULL, I12_QUIET, "light", C12 * C_DOWN),
    ("battery full, worst load, bus ripple", V_FULL, I12_WORST, "ripple", C12),
]


def latch(name, set_, reset, start=0):
    return (f"B{name} {name}t 0 V = ({set_}) ? 1 : (({reset}) ? 0 : (v({name}) > 0.5 ? 1 : 0))\n"
            f"R{name} {name}t {name} 100\nC{name} {name} 0 10p ic={start}\n")


def netlist(label, vin, i_load, kind, farads):
    """The 12 V regulator alone, a steady load on its rail. Lesson 17's model of the chip, written out again."""
    light = kind == "light"
    hand = hand_light(vin, i_load, c=farads) if light else hand_heavy(vin, i_load)
    period = 1e3 / hand["pulse rate (kHz)"]             # us
    keep = 1.0e-3 if light else 0.5e-3                  # s recorded
    settle = 0.5e-3
    source = f"sin({vin} {BUS_RIPPLE / 2} {BUS_RIPPLE_HZ})" if kind == "ripple" else f"{vin}"
    v0 = hand["12 V average (V)"] - (hand["12 V ripple (mV)"] / 2e3 if light else 0)
    return f"""* Lesson 07 on the two-channel board: the 12 V regulator (LM5164), {label}. Written by dual.py; do not edit.
* NOT TI's model. Each piece follows one sentence of the LM5164 datasheet (SNVSAU4D); the pages are in dual.py.
* battery {vin} V, load {i_load * 1e3:.1f} mA, hand figure for the pulse rate {1e3 / period:.1f} kHz
.model DBODY D(is=1n n=1.5 rs=0.05)
Vbus vbus 0 {source}
* the upper switch follows its command about 5 ns late; the lower one closes only once the upper is open,
* and opens again when the coil current reaches zero ("diode emulation")
Bqh qht 0 V = v(q) > 0.5 ? 1 : 0
Rqh qht qh 100
Cqh qh 0 60p ic=0
Shs vbus sw qh 0 SWH
.model SWH SW(vt=0.5 vh=0.1 ron={RHS} roff=10meg)
Sls sw 0 ql 0 SWL
.model SWL SW(vt=0.5 vh=0.1 ron={RLS} roff=10meg)
Dls 0 sw DBODY
Csw sw 0 {C_SW} ic={v0 if light else 0:.4f}
{latch("zc", "v(q) < 0.5 && i(Vi) < 0", "v(q) > 0.5", 1 if light else 0)}Bql qlt 0 V = (v(q) < 0.5 && v(qh) < 0.2 && v(zc) < 0.5) ? 1 : 0
Rql qlt ql 100
Cql ql 0 30p ic=0
Vi sw sw2 0
L1 sw2 lx {L} ic={0 if light else i_load}
Rdcr lx v12 {DCR}
Rdamp sw v12 100k
Cout v12 cx {farads} ic={v0:.4f}
Resr cx 0 {ESR}
* the feedback divider and the ripple network, as circuit.py draws them
Rtop v12 fb {R_TOP}
Rbot fb 0 {R_BOT}
Rra sw ra {RA}
Cra ra v12 {CA} ic={i_load * DCR:.4f}
Crb ra fb {CB}
* on-timer: 1 V after RON / (2.5 x VIN) microseconds. Off-timer: 1 V after {TOFF_MIN * 1e9:.0f} ns.
Bton 0 ton I = v(q) > 0.5 ? v(vbus) * 2.5 / {RON / 1e3} * 1m : -v(ton) / 10
Cton ton 0 1n ic=0
Btoff 0 toff I = v(q) < 0.5 ? {1e-9 / TOFF_MIN} * min(1, max(0, (2 - v(toff)) * 10)) : -v(toff) / 10
Ctoff toff 0 1n ic=2
{latch("q", f"v(q) < 0.5 && v(fb) < {VREF} && v(toff) > 1", "v(ton) > 1")}Iload v12 0 {i_load}
.options reltol=2e-3 abstol=1u vntol=10u method=gear
* steps of 2 ns at most, {on_time(vin) / 2e-9:.0f} inside the on-time; only the last {keep * 1e3:g} ms is kept, on a 2 ns grid
.control
set wr_singlescale
tran 2n {settle + keep} {settle} 2n uic
linearize
wrdata out.dat v(q) v(fb) v(v12) i(Vi) v(vbus)
.endc
.end
"""


def simulate(case):
    label = case[0]
    folder = TMP / re.sub(r"\W+", "_", label)
    folder.mkdir()
    (folder / "run.cir").write_text(netlist(*case))
    subprocess.run(["ngspice", "-b", "run.cir"], cwd=folder, check=True, capture_output=True, timeout=110)
    return np.loadtxt(folder / "out.dat").T


def measure(data):
    t, q, fb, v12, il, _ = data
    on = q > 0.5
    rising = np.flatnonzero(~on[:-1] & on[1:])
    gaps = np.diff(t[rising])
    # A BUNCH is a run of pulses with only short gaps between them. Where every gap is alike, each pulse is its own bunch.
    long_gap = math.sqrt(gaps.min() * gaps.max()) if gaps.max() > 1.5 * gaps.min() else 0.0
    starts = np.concatenate(([0], np.flatnonzero(gaps > long_gap) + 1))     # which pulses begin a bunch
    first, last = rising[starts[0]], rising[starts[-1]]                     # a whole number of bunches
    periods = starts[-1] - starts[0]
    bunches = len(starts) - 1
    w = slice(first, last)
    cycles = list(zip(rising[:-1], rising[1:]))
    # the feedback pin when the coil current first comes back to zero after a bunch's first pulse: how far above 1.2 V
    k = rising[starts[0]] + np.flatnonzero(~on[rising[starts[0]] + 1:])[0] + 1
    zero = np.flatnonzero(il[k:] <= 0)
    margin = (fb[k + zero[0]] - VREF) * 1e3 if len(zero) else float("nan")
    return {
        "on-time (ns)": on[w].sum() * (t[1] - t[0]) / periods * 1e9,
        "pulse rate (kHz)": periods / (t[last] - t[first]) / 1e3,
        "coil ripple (mA)": float(np.median([np.ptp(il[a:b]) for a, b in cycles])) * 1e3,
        "coil peak (mA)": il[w].max() * 1e3,
        "feedback pin ripple (mV)": float(np.median([np.ptp(fb[a:b]) for a, b in cycles])) * 1e3,
        "12 V ripple (mV)": float(np.median([np.ptp(v12[a:b]) for a, b in zip(rising[starts[:-1]], rising[starts[1:]])])) * 1e3,     # of one bunch, the middle one
        "12 V average (V)": v12[w].mean(),
        "pulses in a bunch": periods / bunches,
        "margin (mV)": margin,
    }, il[w].min(), periods


# Tolerances. 2 % unless a reason is given in DUAL.md.
TOL = {"on-time (ns)": 0.02, "pulse rate (kHz)": 0.02, "coil ripple (mA)": 0.02, "coil peak (mA)": 0.02,
       "feedback pin ripple (mV)": 0.02, "12 V ripple (mV)": 0.03, "12 V average (V)": 0.005}

print("\n3. The lesson's question asked of the 12 V regulator: simulation against hand calculation")
note(f"loads on the 12 V rail, from circuit.py's tables (each regulator taken as {ETA:.0%} efficient, circuit.py's allowance):")
note(f"  worst   {I12_WORST * 1e3:5.0f} mA   both encoder cables shorted (circuit.py's own sum)")
note(f"  normal  {I12_NORMAL * 1e3:5.0f} mA   {ENC_PORTS} encoders at {ENC_NORMAL * 1e3:.0f} mA, the module at its {MODULE * 1e3:.0f} mA allowance, the 3.3 V rail at its {LOAD33 * 1e3:.0f} mA")
note(f"  quiet   {I12_QUIET * 1e3:5.0f} mA   no encoder plugged in, the FPGA standing ({MODULE_STANDING * 1e3:.0f} mA at 5 V), the 3.3 V chips at their datasheets' most ({LOAD33_CHIPS * 1e3:.0f} mA)")
note(f"  20 kHz  {i20 * 1e3:5.1f} mA   the load at which, by hand, the pulses come at the motors' own {PWM / 1e3:.0f} kHz: {i20 * 12.1:.2f} W")
note(f"the coil current reaches zero between pulses below half its ripple (BK12 p11, p15): {boundary(V_EMPTY) * 1e3:.0f} mA at {V_EMPTY:g} V, {boundary(V_FULL) * 1e3:.0f} mA at {V_FULL} V, {boundary(V_TRIP) * 1e3:.0f} mA at {V_TRIP} V")

TMP = pathlib.Path(tempfile.mkdtemp(prefix="lesson07_dual_"))
try:
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(CASES)) as pool:
        raw = list(pool.map(simulate, CASES))
    shutil.copy(TMP / "battery_full_quiet_board" / "run.cir", HERE / "dual_lm5164_quiet.cir")
    shutil.copy(TMP / "battery_full_worst_load" / "run.cir", HERE / "dual_lm5164_worst.cir")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

results, traces = {}, {}
for case, data in zip(CASES, raw):
    label, vin, i_load, kind, farads = case
    got, il_min, periods = measure(data)
    results[label], traces[label] = got, data
    if kind == "ripple":
        continue
    reaches_zero = il_min < 2e-3
    bunch = got["pulses in a bunch"]
    expected = hand_light(vin, i_load, n=round(bunch), c=farads) if kind == "light" else hand_heavy(vin, i_load)
    print(f"{label} ({vin:g} V, {i_load * 1e3:.1f} mA): {periods} pulses measured; coil current {'falls to zero' if reaches_zero else 'never reaches zero'} between pulses")
    if kind == "edge":
        # within a few per cent of the boundary the two hand sums differ by more than either differs from the simulation
        gap = abs(hand_light(vin, i_load)["pulse rate (kHz)"] / expected["pulse rate (kHz)"] - 1)
        report(abs(i_load / boundary(vin) - 1) < 0.10, f"this load is within 10 % of the boundary ({boundary(vin) * 1e3:.0f} mA): which side the real chip is on cannot be said. "
               f"The two hand sums give {expected['pulse rate (kHz)']:.0f} and {hand_light(vin, i_load)['pulse rate (kHz)']:.0f} kHz, {gap:.1%} apart; the heavy-load sum is used, at twice the usual tolerance")
        for name in ("pulse rate (kHz)", "coil peak (mA)", "12 V average (V)"):
            line(name, got[name], expected[name], 2 * TOL[name], name.split("(")[1].rstrip(")"))
        continue
    report(reaches_zero == (kind == "light"), f"the hand calculation assumed the coil current {'falls to zero' if kind == 'light' else 'never reaches zero'}")
    if kind == "light":
        # How many pulses come together is TAKEN FROM THE SIMULATION, not worked out by hand: see part 5.
        report(abs(bunch - round(bunch)) < 0.01, f"the pulses come in bunches of {bunch:.2f}, the same every time (taken from the simulation; the hand figures below are for bunches of {round(bunch)})")
    for name in expected:
        if name in TOL:
            line(name, got[name], expected[name], TOL[name], name.split("(")[1].rstrip(")"))
    if kind == "light":
        idle = expected["idle (us)"]
        note(f"by hand nothing switches for {idle:.0f} us of each {round(bunch) * 1e3 / expected['pulse rate (kHz)']:.0f} us: {'longer than' if idle > SLEEP_AFTER * 1e6 else 'shorter than'} the {SLEEP_AFTER * 1e6:.0f} us after which the real chip sleeps"
             f" (BK12 p15). Waking takes {WAKE * 1e6:.0f} us, in which the rail falls {(i_load + I_DIV) * WAKE / farads * 1e3:.1f} mV more. Not in the model")

# ================================================================ 4. the datasheet's rules
print("\n4. The 12 V regulator's ripple network against the datasheet's rules")
ca_least = 10 / (300e3 * R_PAR)             # BK12 p19 eq. 24, with TI's round 300 kHz
report(abs(ca_least - 742e-12) / 742e-12 < 0.01, f"equation 24 as typed here gives a least CA of {ca_least * 1e12:.0f} pF; TI's own text says 742 pF for these resistors (BK12 p19)  (tolerance 1.0%)")
report(CA >= ca_least, f"CA is {CA * 1e9:g} nF, at least {ca_least * 1e12:.0f} pF asked (BK12 p19 eq. 24)")
fb = {vin: (vin - VOUT) * on_time(vin) / (RA * CA) for vin in (V_EMPTY, V_NOMINAL, 48.0, V_FULL, V_TRIP)}
report(abs(fb[48.0] - FB_RIPPLE_USUAL) / FB_RIPPLE_USUAL < 0.02, f"equation 25 as typed here gives {fb[48.0] * 1e3:.1f} mV at TI's own 48 V; TI's text says 20 mV for these values (BK12 p19)  (tolerance 2.0%)")
sim_fb = results["battery empty, worst load"]["feedback pin ripple (mV)"]
report(fb[V_EMPTY] >= FB_RIPPLE_LEAST and sim_fb >= FB_RIPPLE_LEAST * 1e3,
       f"ripple at the feedback pin with the battery empty ({V_EMPTY:g} V, where it is smallest): {fb[V_EMPTY] * 1e3:.1f} mV by TI's formula, {sim_fb:.1f} mV simulated; "
       f"\"a 12mV minimum ripple voltage on FB at minimum VIN\" is asked (BK12 p19). {fb[V_EMPTY] / FB_RIPPLE_LEAST:.1f} times the least")
note(f"by the same formula: {fb[V_NOMINAL] * 1e3:.1f} mV at {V_NOMINAL:.1f} V (12 cells at 3.7 V), {fb[V_FULL] * 1e3:.1f} mV at {V_FULL} V, {fb[V_TRIP] * 1e3:.1f} mV at {V_TRIP} V. TI recommends 20 mV \"at typical")
note(f"operating conditions\" (p19): this board's typical is {V_NOMINAL:.1f} V, where it is {fb[V_NOMINAL] * 1e3:.1f} mV, {1 - fb[V_NOMINAL] / FB_RIPPLE_USUAL:.0%} short. TI's own example uses these same")
note("values from 15 V up (p16), so this is inside what TI itself shows. A 432 k resistor in place of the 453 k would give")
note(f"{fb[V_NOMINAL] * 453 / 432 * 1e3:.1f} mV at {V_NOMINAL:.1f} V. Not needed; the owner's choice.")
ton_trip = on_time(V_TRIP)
report(ton_trip > 5 * TON_MIN, f"shortest on-time, at the trip: {ton_trip * 1e9:.0f} ns, {ton_trip / TON_MIN:.0f} times the chip's {TON_MIN * 1e9:.0f} ns least (BK12 p4, p12)")
peak = max(results[c[0]]["coil peak (mA)"] for c in CASES) / 1e3
report(peak < PEAK_MIN, f"highest coil peak in any run {peak * 1e3:.0f} mA; the chip's limit is {PEAK_MIN} A at least (BK12 p6). No run touches it")
report(SATURATES > PEAK_MOST and L_HEAT > I12_WORST, f"the coil saturates at {SATURATES} A (typical), above the limit's {PEAK_MOST} A at most; it is rated {L_HEAT} A for heating against {I12_WORST:.2f} A. "
       f"(Lesson 07's finding 1, asked here; lesson 17 found and fixed the same fault on this coil)")
note("lesson 07's finding 2 (the resistor that sets the pause after an overload) has no counterpart: this chip has no such")
note("resistor. After its limit trips it waits until the coil current has fallen below a second, lower limit (BK12 p12).")

# ================================================================ 5. frequency against load
print("\n5. Lesson 07's finding 3 on this board: the frequency follows the load")
f_quiet = results["battery full, quiet board"]["pulse rate (kHz)"]
f_20 = results["battery full, 20 kHz load"]["pulse rate (kHz)"]
note(f"heavy load: {results['battery full, worst load']['pulse rate (kHz)']:.0f} kHz simulated; TI's own formula gives {FSW / 1e3:.0f} kHz (BK12 p10 eq. 1), which leaves out the switches' and coil's resistance.")
note(f"quiet board ({I12_QUIET * 1e3:.0f} mA): {f_quiet:.0f} kHz. The rail's ripple GROWS as the load falls: {results['battery full, quiet board']['12 V ripple (mV)']:.0f} mV, against "
     f"{results['battery full, worst load']['12 V ripple (mV)']:.0f} mV at the worst load.")
line("pulse rate at the 20 kHz load", f_20, PWM / 1e3, TOL["pulse rate (kHz)"], "kHz")
quiet, down = results["battery full, quiet board"], results["battery full, quiet board, capacitors 20 % down"]
n_quiet, n_down = quiet["pulses in a bunch"], down["pulses in a bunch"]
note(f"IN BUNCHES OR ONE AT A TIME? With the capacitors as printed ({C12 * 1e6:.1f} uF) the model fires its pulses in bunches of {n_quiet:.0f}: the bunches come at {f_quiet / n_quiet:.0f} kHz")
note(f"and the rail's ripple is {quiet['12 V ripple (mV)']:.0f} mV. With the capacitors 20 % down ({C12 * C_DOWN * 1e6:.1f} uF) it fires in bunches of {n_down:.0f}: {down['pulse rate (kHz)'] / n_down:.0f} kHz, {down['12 V ripple (mV)']:.0f} mV.")
ring = VOUT * math.sqrt(L * C_SW) / (RA * CA)
note(f"What decides it: when one pulse's current has run out, the feedback pin is {quiet['margin (mV)']:.2f} mV above its 1.2 V threshold in the first case and {down['margin (mV)']:.2f} mV in the second.")
note(f"Then the switch node rings (the coil against the node's stray capacitance, {1 / (2 * math.pi * math.sqrt(L * C_SW)) / 1e6:.1f} MHz), and the ripple network passes that to the pin: by hand")
note(f"{VOUT:.1f} V x sqrt({L * 1e6:g} uH x {C_SW * 1e12:g} pF) / ({RA / 1e3:g} k x {CA * 1e9:g} nF) = {ring * 1e3:.2f} mV each way. {quiet['margin (mV)']:.2f} mV is inside that, so a second pulse fires; {down['margin (mV)']:.2f} mV is not.")
note(f"The {C_SW * 1e12:g} pF is an allowance and a ceramic capacitor holds less than its printed value with 12 V across it (how much less: not read).")
note("So the real chip may do either, or mix them. The pulse rate and the rail's average are the same in both; the ripple and its frequency are not.")
note(f"The pulses come at the motors' {PWM / 1e3:.0f} kHz at {i20 * 1e3:.1f} mA; bunches of two would come at {PWM / 1e3:.0f} kHz at {2 * i20 * 1e3:.0f} mA. The quiet board's {I12_QUIET * 1e3:.0f} mA is {I12_QUIET / i20:.1f} and {I12_QUIET / i20 / 2:.1f} times those,")
note("and it rests on datasheet MOST figures and an efficiency allowance: the real quiet load is lower. So with no encoder plugged in, this")
note("regulator's ripple can sit near the motors' switching frequency. Nothing on the board runs from 12 V but the 5 V regulator. To be measured.")

# ================================================================ 6. a bus that is not steady
print(f"\n6. The 12 V rail with {BUS_RIPPLE:g} V of ripple on the bus at {BUS_RIPPLE_HZ / 1e3:.0f} kHz (an allowance: see DUAL.md)")
t, q, fbv, v12, il, vbus = traces["battery full, worst load, bus ripple"]
n = int(round((t[-1] - t[0]) * BUS_RIPPLE_HZ)) - 1          # whole periods of the bus ripple
keep = t < t[0] + n / BUS_RIPPLE_HZ
phase = 2 * math.pi * BUS_RIPPLE_HZ * t[keep]
tone = 2 * abs(np.mean((v12[keep] - v12[keep].mean()) * np.exp(-1j * phase))) * 2   # peak to peak of the 40 kHz part
bus_seen = 2 * abs(np.mean((vbus[keep] - vbus[keep].mean()) * np.exp(-1j * phase))) * 2
# By hand: the on-time follows the bus within one pulse, so each pulse is as if the bus stood still at its value then.
# The rail's average at each end of the swing, from the heavy-load sum; the swing between them is what gets through.
# What changes with the bus is the size of the saw-tooth on the feedback pin, and with it how far the pin's average
# sits above its lowest point (half the saw-tooth). The rail must move to make that up. How much the pin feels a
# move of the rail depends on how fast the move is: slowly, only the divider's share; at 40 kHz the 56 pF passes
# a good part of the rest as well.
hi, lo = hand_heavy(V_FULL + BUS_RIPPLE / 2, I12_WORST), hand_heavy(V_FULL - BUS_RIPPLE / 2, I12_WORST)
shift = abs(hi["feedback pin ripple (mV)"] - lo["feedback pin ripple (mV)"]) / 2 * 1e-3
jwt = 2j * math.pi * BUS_RIPPLE_HZ * CB * R_PAR
feel = abs(SHARE + (1 - SHARE) * jwt / (1 + jwt))
tone_hand = shift / feel
report(abs(bus_seen - BUS_RIPPLE) / BUS_RIPPLE < 0.01, f"the bus in this run does carry {bus_seen:.2f} V peak to peak at {BUS_RIPPLE_HZ / 1e3:.0f} kHz (the measuring sum, tried on a known figure)  (tolerance 1.0%)")
line("12 V average, bus ripple", float(v12[keep].mean()), hand_heavy(V_FULL, I12_WORST)["12 V average (V)"], TOL["12 V average (V)"], "V")
TONE_TOL = 0.25
err = abs(tone - tone_hand) / tone_hand
report(err <= TONE_TOL, f"the part of the bus ripple that reaches the 12 V rail: by hand {shift * 1e3:.2f} mV at the feedback pin / {feel:.2f} (the pin feels {feel:.2f} of a {BUS_RIPPLE_HZ / 1e3:.0f} kHz move of the rail, "
       f"{SHARE:.3f} of a slow one) = {tone_hand * 1e3:.2f} mV peak to peak; simulated {tone * 1e3:.2f} mV, diff {err:.0%} (tolerance {TONE_TOL:.0%}: the hand sum treats the pulses, "
       f"{FSW / BUS_RIPPLE_HZ:.0f} to a ripple period, as a smooth control). {BUS_RIPPLE:g} V in, {tone * 1e3:.1f} mV out: {BUS_RIPPLE / tone:.0f} times smaller")
rr = results["battery full, worst load, bus ripple"]
note(f"pulse rate with the ripple {rr['pulse rate (kHz)']:.0f} kHz, without {results['battery full, worst load']['pulse rate (kHz)']:.0f} kHz; coil peak {rr['coil peak (mA)']:.0f} mA against {results['battery full, worst load']['coil peak (mA)']:.0f} mA.")

# ---------------------------------------------------------------- the picture
fig, axes = plt.subplots(2, 2, figsize=(11, 7.5), sharex="col")
for col, (label, span) in enumerate([("battery full, worst load", 20e-6), ("battery full, quiet board", 80e-6)]):
    t, q, fbv, v12, il, _ = traces[label]
    start = np.flatnonzero((q[:-1] < 0.5) & (q[1:] >= 0.5))[0] - 500
    sel = slice(start, start + int(span / (t[1] - t[0])))
    us = (t[sel] - t[sel][0]) * 1e6
    top, bottom = axes[0][col], axes[1][col]
    top.plot(us, il[sel] * 1e3, c="tab:blue")
    top.axhline(0, c="gray", lw=0.5)
    load = {c[0]: c[2] for c in CASES}[label]
    top.set(ylabel="coil current (mA)", title=f"{label} ({load * 1e3:.0f} mA): {results[label]['pulse rate (kHz)']:.0f} kHz")
    bottom.plot(us, fbv[sel], c="tab:red", label="feedback pin")
    bottom.axhline(VREF, ls="--", c="gray", label="1.2 V: fire a pulse at this")
    bottom.plot(us, v12[sel] * SHARE, c="tab:green", label="12 V rail, scaled as the divider does")
    bottom.set(xlabel="time (us)", ylabel="volts at the feedback pin")
    bottom.legend(fontsize="small", loc="center right")
fig.suptitle("The two-channel board's 12 V regulator (LM5164): one pulse of fixed length each time the feedback pin falls to 1.2 V.\n"
             "The saw-tooth on the pin is made by the 453 k and 3.3 nF, not by the rail. On a quiet board the pulses are far apart (here in pairs).")
fig.tight_layout()
fig.savefig(HERE / "dual_buck_regulator.png", dpi=100)

print(f"\n{counts['PASS']} PASS, {counts['FAIL']} FAIL.")
print("All checks passed." if ok else "A check FAILED.")
sys.exit(0 if ok else 1)
