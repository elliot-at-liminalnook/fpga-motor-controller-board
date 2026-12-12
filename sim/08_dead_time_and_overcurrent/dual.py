#!/usr/bin/env python3
"""Lesson 08 again, for the TWO-CHANNEL board: dead time, shoot-through and the gate driver's own overcurrent trip.

Lesson 08 (run.py, README.md) was worked for the single-channel board. Its claim: the gate driver keeps the two
MOSFETs of a pair from conducting together and shuts the bridge down on a short circuit, BUT ONLY WITH THE RIGHT
SETTINGS, and its settings at power-up are wrong, so "firmware must write four registers before it enables the bridge".

This script asks whether that holds for the two-channel board AS DRAWN AND AS CODED TODAY. It reads
  board/dual/circuit.py     the MOSFET, the shunt, the driver's pins, the trip's resistors, the bus capacitors, the trip voltage;
  fpga/dual/rtl/dual_top.v  the PWM's half period and dead time in clocks, and what the FPGA does with the driver's chip select;
  fpga/dual/tang25k.sdc     the clock those are counted in;
when it runs, redoes the lesson's hand sums with them, and simulates one whole hand-over of a half-bridge (low side
off, the wait, high side on) where the lesson simulated the second half only. It fails (exit code 1) if a hand
figure and the simulation differ by more than the tolerance printed beside them, or if a design rule of the lesson
is broken by the board as it is.

WORDS. A "half-bridge" is two MOSFETs in series across the battery; the point between them is the "phase node".
"Dead time" is the wait between telling one off and the other on. The "bump" is the voltage the rising phase node
pushes onto the gate that should stay off. "IDRIVE" is the current the driver pushes into (IDRIVEP) or pulls out of
(IDRIVEN) a gate. "VDS" is the voltage across a MOSFET that is on: current x its on-resistance.

Documents (PDF pages; the files are in docs/datasheets):
  DRV = TI DRV8353RS, SLVSDY6A.   FET = Infineon IPB027N10N5, Rev. 2.4.   AMP = TI INA240, SBOS662C.
The tables of DRV and FET used here were read again for this script on 2026-12-10. Three readings OFF DRAWN CURVES are
the lesson's and were NOT read again: on-resistance against temperature (FET p8, diagram 9), threshold against
temperature (p8, diagram 10), and the charge to threshold (p9, diagram 14).

NOT COVERED: see DUAL.md. In short: nothing is measured; the board's stray inductance; the body diode's stored
charge; the driver's own handshake and its own dead time (the simulation has the FPGA's wait only); a short inside
the bridge; how the driver's dead time adds to the FPGA's (the datasheet does not say).
"""
import math
import pathlib
import re
import subprocess
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT / "board/dual"), str(ROOT / "board/channel")]
import circuit  # noqa: E402
import schlib  # noqa: E402

ok = True


def report(passed, text):
    """One PASS/FAIL line for a rule worked out by hand."""
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def compare(name, sim, hand, tol, unit):
    """One PASS/FAIL line: simulated value against hand value."""
    global ok
    diff = abs(sim - hand) / abs(hand)
    ok &= diff <= tol
    print(f"  {'PASS' if diff <= tol else 'FAIL'}  {name:50s} sim {sim:8.3f}  hand {hand:8.3f} {unit:3s} diff {diff:5.1%}  tol {tol:4.0%}")


def note(text):
    print(f"        {text}")


def number(text):
    """'18.7k' -> 18700.0, '1n' -> 1e-9, '0.5m' -> 0.0005, '100u' -> 1e-4."""
    m = re.fullmatch(r"([0-9.]+)([munpkM]?)", text)
    return float(m.group(1)) * {"": 1, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "k": 1e3, "M": 1e6}[m.group(2)]


# ================================================================= what the board is, read from its own files
print("The board as drawn and as coded (read now from board/dual/circuit.py and fpga/dual)")
PARTS = circuit.PARTS  # (group, ref, lib_id, value, footprint, {pin number: net}, datasheet, note)
fets = [p for p in PARTS if p[2] == "Transistor_FET:Q_NMOS_GDS" and p[0].startswith("power")]
drvs = [p for p in PARTS if p[3].startswith("DRV8353RS")]
shunts = [p for p in PARTS if p[2] == "channel:Shunt_Kelvin"]
amps = [p for p in PARTS if p[2] == "channel:INA240"]
bulk = [p for p in PARTS if p[7].startswith("bulk capacitor")]
report(len(fets) == 12 and {p[3] for p in fets} == {"IPB027N10N5"}, f"{len(fets)} bridge MOSFETs, all {sorted({p[3] for p in fets})}: the FET figures below are that part's")
report(len(drvs) == 2, f"{len(drvs)} gate drivers, DRV8353RS (the 'S' is the version set by serial registers; it has no setting pins)")
R_SHUNT = number(shunts[0][3].split()[1])
report(len(shunts) == 6 and len({p[3] for p in shunts}) == 1, f"{len(shunts)} shunts of {R_SHUNT * 1e3:g} milliohm, each between a phase node and its motor wire")
report(len(amps) == 6 and {p[3][:8] for p in amps} == {"INA240A1"}, f"{len(amps)} current amplifiers, all INA240A1: gain 20 (AMP p1, p5)")
AMP_GAIN = 20.0
C_BUS = sum(number(p[3].split()[0]) for p in bulk)
report(len(bulk) == 12 and abs(C_BUS - circuit.ENTRY["bus_F"]) < 1e-9, f"{len(bulk)} bulk capacitors on the one bus both channels share: {C_BUS * 1e6:.0f} uF")
V_FULL, V_TRIP, V_LOW = circuit.ENTRY["battery_V"], circuit.ENTRY["bus_trip_V"], 36.0
note(f"bus: {V_LOW:g} V (battery low, the task's figure), {V_FULL} V (full), and the board's over-voltage trip at {V_TRIP} V (circuit.py, ENTRY)")

# the driver's pins, by name
drv_pins = {name: drvs[0][5].get(num) for _, num, name, *_ in schlib.symbol_pins(circuit.symbol("channel:DRV8353RS"), "DRV8353RS")}
sp_grounded = all(drv_pins[f"SP{p}"] == "GND" and drv_pins[f"SN{p}"] == "GND" for p in "ABC")
report(sp_grounded, "the driver's shunt inputs SPx and SNx are all on GND: its shunt-based trip sees 0 V and can never fire (as the lesson found)")
cs_net = drv_pins["nSCS"]
cs_pull = [p for p in PARTS if p[2] == "Device:R" and set(p[5].values()) == {"+3V3", cs_net}]
report(len(cs_pull) == 1, f"the driver's chip select ({cs_net}) has a {cs_pull[0][3] if cs_pull else '?'} pull-up: not selected unless the FPGA pulls it low")
note(f"its serial pins are wired: SCLK {drv_pins['SCLK']}, SDI {drv_pins['SDI']}, SDO {drv_pins['SDO']} (shared with the converters), so the FPGA CAN write its registers")

# the board's own trip: two thresholds from a three-resistor divider across 3.3 V, about the amplifier's 1.65 V middle
rt = {k: number(next(p[3] for p in PARTS if p[7] == f"trip thresholds, {k}")) for k in ("top", "middle", "bottom")}
I_TRIP = 3.3 * (rt["middle"] / 2) / sum(rt.values()) / (AMP_GAIN * R_SHUNT)
# worst case, by hand: every resistor 1 % (ASSUMED: circuit.py gives them no tolerance), the shunt 1 % (its value says so), the amplifier's gain 0.2 % (AMP p1)
worst = max(3.3 * ((rt["middle"] * b + rt["bottom"] * c) / (rt["top"] * a + rt["middle"] * b + rt["bottom"] * c) - 0.5)
            for a in (0.99, 1.01) for b in (0.99, 1.01) for c in (0.99, 1.01))
I_TRIP_MOST = worst / (AMP_GAIN * 0.998 * R_SHUNT * 0.99)
note(f"the board's own overcurrent trip: 3.3 V x {rt['middle'] / 2e3:g}k / {sum(rt.values()) / 1e3:g}k = {I_TRIP * AMP_GAIN * R_SHUNT:.3f} V from the middle, / (20 x {R_SHUNT * 1e3:g} mohm) = {I_TRIP:.1f} A")
note(f"  with every resistor 1 % out the worst way (1 % is ASSUMED), the shunt 1 % low and the gain 0.2 % low: {I_TRIP_MOST:.1f} A. The amplifier's offset is not counted")
r_f = number(next(p[3] for p in PARTS if p[7] == "current filter"))
c_f = number(next(p[3] for p in PARTS if p[7] == "always in: fast setting").split()[0])      # "1n 50V C0G" since decisions.md 42 c
I_HELD = 76.0   # A, the largest current sim/15_limits held (its README; not re-run here)

# the FPGA: the dead time it adds, and whether it writes the driver's registers
top = (ROOT / "fpga/dual/rtl/dual_top.v").read_text()
HALF, DEAD = (int(re.search(rf"parameter {k} = (\d+)", top).group(1)) for k in ("HALF", "DEAD"))
F_CLK = 1e9 / float(re.search(r"-name clk36 -period ([0-9.]+)", (ROOT / "fpga/dual/tang25k.sdc").read_text()).group(1))
F_CLK = round(F_CLK / 1e5) * 1e5    # the file gives 27.777 ns, which is 36 MHz to its last digit
F_PWM, T_DEAD = F_CLK / (2 * HALF), DEAD / F_CLK
note(f"FPGA: {F_CLK / 1e6:g} MHz clock, half period {HALF} clocks -> {F_PWM / 1e3:g} kHz PWM; dead time {DEAD} clocks = {T_DEAD * 1e9:.0f} ns (dual_top.v)")
never_selected = re.search(r"assign\s+cs_drv_n\s*=\s*2'b11\s*;", top) is not None
if not never_selected:
    report(False, "dual_top.v no longer holds cs_drv_n high: read the words it writes and put them in AS_BUILT below; this script assumed the reset values")

# ================================================================= the two datasheets
# ---- FET, IPB027N10N5 Rev. 2.4 (tables read 2026-12-10)
QG, QG_MAX, QGD, QGS = 112e-9, 139e-9, 23e-9, 37e-9          # p4 table 6, at 50 V and 100 A
CISS, CISS_MAX, CRSS = 7920e-12, 10300e-12, 53e-12             # p4 table 5, at 50 V
QOSS = 142e-9                                                  # p4 table 6
VTH_MIN, VTH_TYP = 2.2, 3.0                                    # p4 table 4, 25 C
RG_TYP, RG_MAX = 1.2, 1.8                                      # p4 table 4, the resistance inside the gate
RDS_TYP, RDS_MAX = 2.4e-3, 2.7e-3                              # p4 table 4, 10 V gate, 100 A, 25 C
VSD, I_TEST = 0.92, 100.0                                      # p5 table 7: the body diode's drop at 100 A
IDM, VDS_RATED, TJ_MAX = 664.0, 100.0, 175.0                   # p3 table 2 (pulsed drain current, 25 C case); p4; p3
QGTH = QGS * VTH_TYP / 4.6                                     # THE LESSON'S READING of p9 diagram 14 (4.6 V plateau, p4): not a table figure
HOT_175 = 2.11                                                 # THE LESSON'S READING of p8 diagram 9, "max" curve: on-resistance at 175 C / at 25 C
VTH_TYP_175 = 1.45                                             # THE LESSON'S READING of p8 diagram 10: typical threshold at 175 C
VTH_MIN_175 = VTH_MIN * VTH_TYP_175 / VTH_TYP                  # the lesson's own scaling of the minimum: assumption, no reference
VTH_MIN_125 = VTH_MIN * 2.12 / VTH_TYP                         # the same at 125 C (the lesson reads 2.12 V typical there)
# ---- DRV, SLVSDY6A (tables read 2026-12-10)
IDRIVEP = [50, 50, 100, 150, 300, 350, 400, 450, 550, 600, 650, 700, 850, 900, 950, 1000]             # mA by code, p13
IDRIVEN = [100, 100, 200, 300, 600, 700, 800, 900, 1100, 1200, 1300, 1400, 1700, 1800, 1900, 2000]    # mA by code, p14
ISTRONG, ROFF = 2.0, 150e3                                     # p14: pull-down on the gate opposite the one switching; always-there resistor
TDRIVE, TDEAD, OCP_DEG = [500, 1000, 2000, 4000], [50, 100, 200, 400], [1, 2, 4, 8]    # ns, ns (p13); us (p16)
VGS_HS, VGS_LS = 10.5, 11.0                                    # p13, typical, VM 15 V or more
IVCP = 25e-3                                                   # p13: what the high-side pump and the low-side regulator can each give
VDS_LVL = [(0.048, 0.06, 0.072), (0.056, 0.07, 0.084), (0.064, 0.08, 0.096), (0.072, 0.09, 0.108), (0.085, 0.1, 0.115), (0.18, 0.2, 0.22),
           (0.27, 0.3, 0.33), (0.36, 0.4, 0.44), (0.45, 0.5, 0.55), (0.54, 0.6, 0.66), (0.63, 0.7, 0.77), (0.72, 0.8, 0.88), (0.81, 0.9, 0.99),
           (0.9, 1.0, 1.1), (1.35, 1.5, 1.65), (1.8, 2.0, 2.2)]                                         # V (min, typ, max) by code, p16
T_PD = 200e-9                                                  # p12: input edge to gate, typical
L_MOTOR = 2 * 16e-6                                            # H, two windings in series: the motor of sim/14_closed_loop (netlist.py, "motor_l")
L_STRAY = 10e-9                                                # H, the board's loop. ASSUMED, as in the lesson: no layout figure exists

# The settings. RESET is what the driver has after ENABLE goes high (DRV p60 to p62). The picture of register 0x05 on p62
# and the table under it DISAGREE on two fields; both readings are carried, "a" the picture's, "b" the table's.
RESET = dict(name="as built: the driver's reset values", P=15, N=15, TDRIVE=3, DEAD=1, MODE=1, ACT=0, VDS=(13, 9), DEG=(1, 2))
LESSON = dict(name="the lesson's words (0x343, 0x643, 0x328)", P=4, N=3, TDRIVE=2, DEAD=3, MODE=0, ACT=1, VDS=(8, 8), DEG=(2, 2))
PROPOSED = dict(name="proposed for this board (0x343, 0x643, 0x329)", P=4, N=3, TDRIVE=2, DEAD=3, MODE=0, ACT=1, VDS=(9, 9), DEG=(2, 2))
AS_BUILT = RESET

# ---- the simple MOSFET of the simulation: the lesson's, three capacitors and a square-law channel
CGS, CGD = CISS - CRSS, QGD / 50.0
CDS = QOSS / 50.0 - CGD
CG = CGS + CGD
KP = 2 * I_TEST / ((QGS - QGTH) / CISS) ** 2                   # so that 100 A needs Qgs on the gate
VT = 0.025865
DIODE_IS = I_TEST * math.exp(-VSD / VT)                        # 0.92 V at 100 A
QG_FULL, QG_FULL_MAX = QG + CISS * (VGS_LS - 10.0), QG_MAX + CISS_MAX * (VGS_LS - 10.0)
R_HOLD = 0.025                                                 # ohm: how the model draws the 2 A pull-down (2 A at 50 mV). Not a datasheet figure


def rules(s, enforce):
    """The lesson's hand rules for one set of settings. enforce: count a broken rule as a failure of this script."""
    say = report if enforce else (lambda good, text: print(f"  {'pass' if good else 'BREAKS'}  {text}"))
    i_p, i_n = IDRIVEP[s["P"]] / 1e3, IDRIVEN[s["N"]] / 1e3
    print(f"  {s['name']}: IDRIVEP {i_p * 1e3:.0f} mA, IDRIVEN {i_n * 1e3:.0f} mA, TDRIVE {TDRIVE[s['TDRIVE']]} ns, driver's own dead time {TDEAD[s['DEAD']]} ns")
    note(f"edge: Qgd / IDRIVEP = {QGD / i_p * 1e9:.0f} ns, {V_FULL / (QGD / i_p) / 1e9:.2f} V/ns at {V_FULL} V and {V_TRIP / (QGD / i_p) / 1e9:.2f} V/ns at {V_TRIP} V")
    bump = i_p * RG_MAX
    say(bump <= VTH_MIN / 2, f"bump on the gate held off, worst gate resistance: {i_p:.2f} A x {RG_MAX} ohm = {bump:.2f} V <= half the lowest cold threshold, {VTH_MIN / 2:.2f} V")
    say(bump <= VTH_MIN_175, f"the same {bump:.2f} V <= the lowest threshold estimated at 175 C, {VTH_MIN_175:.2f} V")
    if bump > VTH_MIN_175:
        note(f"by a straight line between the 25 C figure ({VTH_MIN} V) and the 125 C estimate ({VTH_MIN_125:.2f} V), {bump:.2f} V is over the lowest threshold above about "
             f"{25 + 100 * (VTH_MIN - bump) / (VTH_MIN - VTH_MIN_125):.0f} C: a warm MOSFET with the worst gate resistance and the lowest threshold could conduct for a moment at each edge")
    say(i_p <= ISTRONG / 2 + 1e-9, f"current pushed into the held-off gate {i_p:.2f} A <= half the pull-down's {ISTRONG:.0f} A")
    t_full = QG_FULL_MAX / i_p
    say(TDRIVE[s["TDRIVE"]] >= 2 * t_full * 1e9, f"TDRIVE {TDRIVE[s['TDRIVE']]} ns >= twice the {t_full * 1e9:.0f} ns the gate takes to charge (most charge)")
    t_tail = QGS / i_n
    say(T_DEAD >= 2 * t_tail, f"the FPGA's dead time {T_DEAD * 1e9:.0f} ns >= twice the {t_tail * 1e9:.0f} ns to empty a gate of {I_TEST:.0f} A's worth of charge (the lesson's rule)")
    t_th = (QG_FULL_MAX - QGTH) / i_n
    note(f"a full gate (most charge) is below threshold {t_th * 1e9:.0f} ns after it is told off: the FPGA's {T_DEAD * 1e9:.0f} ns covers that {T_DEAD / t_th:.1f} times"
         + ("" if T_DEAD >= 2 * t_th else ". UNDER TWICE: here the driver's own handshake and dead time are what is relied on"))
    i_supply = 3 * QG_FULL_MAX * F_PWM
    say(i_supply <= IVCP, f"gate supply: 3 x {QG_FULL_MAX * 1e9:.0f} nC x {F_PWM / 1e3:g} kHz = {i_supply * 1e3:.1f} mA <= {IVCP * 1e3:.0f} mA (DRV eq. 12, p68). Each channel has its own driver: two channels change nothing")
    # turn-off spike: the lesson's hand method, the board's largest current and highest bus
    t_fall = CISS * math.sqrt(2 * I_TRIP / KP) / i_n
    spike = L_STRAY * I_TRIP / t_fall
    print(f"  {'INFO' if V_TRIP + spike <= VDS_RATED else 'FINDING'}  turn-off: {I_TRIP:.0f} A falls in {t_fall * 1e9:.0f} ns, {I_TRIP / t_fall / 1e9:.1f} A/ns, x {L_STRAY * 1e9:.0f} nH (ASSUMED) = {spike:.0f} V of spike: "
          f"{V_FULL + spike:.0f} V at {V_FULL} V, {V_TRIP + spike:.0f} V at the {V_TRIP} V trip, on a {VDS_RATED:.0f} V part")
    return i_p, i_n


def vds_rules(s, enforce):
    say = report if enforce else (lambda good, text: print(f"  {'pass' if good else 'BREAKS'}  {text}"))
    r_hot = RDS_MAX * HOT_175
    for tag, code, deg in zip("ab", s["VDS"], s["DEG"]) if s["VDS"][0] != s["VDS"][1] else [("", s["VDS"][0], s["DEG"][0])]:
        lo, typ, hi = VDS_LVL[code]
        which = {"a": " (the picture's reset value, p62)", "b": " (the table's reset value, p62)", "": ""}[tag]
        early, late = lo / r_hot, hi / RDS_TYP
        rise = V_TRIP / L_MOTOR * OCP_DEG[deg] * 1e-6
        say(early >= MUST_CLEAR, f"VDS_LVL {typ} V{which}: earliest trip {lo} V / {r_hot * 1e3:.2f} mohm (175 C, most) = {early:.1f} A >= the {MUST_CLEAR:.1f} A it must leave to the board's own trip"
            f" (margin {early / MUST_CLEAR - 1:+.0%})")
        say(late + rise <= IDM, f"VDS_LVL {typ} V{which}: latest trip {hi} V / {RDS_TYP * 1e3} mohm (cold, typical) = {late:.0f} A, + {rise:.0f} A in the {OCP_DEG[deg]} us deglitch = {late + rise:.0f} A"
            f" <= the MOSFET's {IDM:.0f} A pulse rating")
    mode = {0: "latched: the bridge stays off until the fault is cleared", 1: "retry: the driver tries again by itself after 8 ms, or at the next PWM edge (CBC = 1 at reset, p61)"}[s["MODE"]]
    note(f"on a trip: {mode}; {'all three half-bridges are' if s['ACT'] else 'ONLY the half-bridge with the fault is'} shut down (OCP_ACT = {s['ACT']}, p59)")


# ================================================================= Part A, by hand
print()
print("Part A: gate drive and dead time, by hand")
print(f"  Gate charge (FET p4): {QGTH * 1e9:.1f} nC to threshold, {QGS * 1e9:.0f} nC to carry {I_TEST:.0f} A, {QGD * 1e9:.0f} nC while the voltage swings; to the driver's {VGS_LS:.0f} V: {QG_FULL * 1e9:.0f} nC typical, {QG_FULL_MAX * 1e9:.0f} nC most")
report(not never_selected, "THE FPGA WRITES THE DRIVER'S REGISTERS before it enables the bridge (lesson 08: 'firmware must write four registers')"
       + (": NO. dual_top.v has 'assign cs_drv_n = 2'b11;' (chip select never used), so the driver runs on its reset values" if never_selected else ""))
note("and ONCE IS NOT ENOUGH: 'In sleep mode all the device registers will reset to their default values' (DRV p53), and the driver sleeps whenever")
note(f"its ENABLE pin ({drv_pins['ENABLE']}) is low for 1 ms (p12). That pin goes low on every stop and every trip. The words must be written after EVERY enable.")
I_P, I_N = rules(AS_BUILT, enforce=True)
print("  For comparison (not counted as this script's failures unless marked):")
rules(LESSON, enforce=False)
I_P2, I_N2 = IDRIVEP[PROPOSED["P"]] / 1e3, IDRIVEN[PROPOSED["N"]] / 1e3

# dead time: what it costs, by the lesson's formula, at this board's current
print("  What the dead time costs at this board's largest held current:")
for label, t in ((f"the FPGA's {T_DEAD * 1e9:.0f} ns alone", T_DEAD), (f"if the driver's 400 ns setting is ADDED after its handshake (a gate at {I_N2 * 1e3:.0f} mA is empty after about {QG_FULL / I_N2 * 1e9:.0f} ns)", QG_FULL / I_N2 + 400e-9)):
    note(f"{label}: body diode {VSD} V x {I_HELD:.0f} A x 2 x {t * 1e9:.0f} ns x {F_PWM / 1e3:g} kHz = {VSD * I_HELD * 2 * t * F_PWM:.2f} W per half-bridge; {2 * t * F_PWM:.1%} of each period is dead")
note("which of the two is true is NOT in the datasheet (it says only that a digital dead time 'can be inserted', p36). sim/15_limits counts 1.7 %.")

# ================================================================= Part A, simulated
print()
print("Part A: one hand-over, simulated (low side told off, the FPGA's dead time, high side told on)")
print(f"  Model: Cgs {CGS * 1e12:.0f} pF, Cgd {CGD * 1e12:.0f} pF, Cds {CDS * 1e12:.0f} pF, threshold {VTH_TYP} V, strength {KP:.1f} A/V^2, gate resistance {RG_TYP} ohm (typical), diode {VSD} V at {I_TEST:.0f} A")
T0 = 20e-9
NETLIST = """* Lesson 08, two-channel board: one hand-over of one half-bridge. WRITTEN BY dual.py: change it there.
* {title}
* The motor current leaves the phase node. The low-side MOSFET is on and carries it (backwards). At t0 the FPGA tells
* it off; the driver pulls its gate down with a fixed current. After the FPGA's dead time (t1) the high side is told
* on and its gate is charged with a fixed current, while the driver's 2 A pull-down holds the low-side gate.
* The MOSFET is the lesson's three-capacitor model (IPB027N10N5, Rev. 2.4, p4 and p5). NOT in here: the driver's own
* handshake and dead time, the diode's stored charge, any stray inductance.
.param vbus = {vbus}
.param iload = {iload}
.param idrvp = {idrvp}
.param idrvn = {idrvn}
.param ihold = {ihold}
.param t0 = {t0}
.param t1 = {t1}
.param vdrv = {vdrv}
.param vgls = {vgls}
.param rhold = {rhold}
Vbus  bus 0 {{vbus}}
Iload ph  0 {{iload}}
* --- high side: drain = bus, source = ph
M1   bus ghi ph ph CHANNEL
Cgs1 ghi ph  {cgs}
Cgd1 ghi bus {cgd}
Cds1 bus ph  {cds}
Rg1  gh  ghi {rgi}
D1   ph  bus BODY
* --- low side: drain = ph, source = ground. Vch and Vdi are ammeters (0 V): channel and body diode apart
M2   ph  gli sch sch CHANNEL
Vch  sch 0   0
Cgs2 gli 0   {cgs}
Cgd2 gli ph  {cgd}
Cds2 ph  0   {cds}
Rg2  gl  gli {rgi}
Vdi  0   dan 0
D2   dan ph  BODY
* Is: the simulator's MOSFET has a diode of its own from body to drain; it is made negligible so that BODY is the only one
.model CHANNEL NMOS(level=1 Vto={vth} Kp={kp} Is=1e-30)
.model BODY D(Is={dis})
* --- high-side driver: holds the gate at the phase node until t1, then sources idrvp up to vdrv
Bhs ph gh I = time > {{t1}} ? {{idrvp}} * tanh(({{vdrv}} - v(gh,ph)) / 0.1) : -v(gh,ph) / {{rhold}}
Roff1 gh ph 150k
* --- low-side driver: on (vgls) until t0; then sinks idrvn until the gate is empty; from t1 the strong pull-down
Bls gl 0 I = time < {{t0}} ? (v(gl) - {{vgls}}) / 0.01 : (time < {{t1}} ? {{idrvn}} * tanh(v(gl) / 0.1) : {{ihold}} * tanh(v(gl) / ({{ihold}} * {{rhold}} + 1n)))
Roff2 gl 0 150k
.options abstol=1n
.tran 0.02n {tend} 0 0.02n
.control
run
wrdata edge.dat v(ph) v(gli) v(ghi,ph) i(Vch) i(Vdi)
.endc
.end
"""


def simulate(title, vbus, iload, i_p, i_n, hold=True, keep=None):
    t1 = T0 + T_DEAD
    text = NETLIST.format(title=title, vbus=vbus, iload=iload, idrvp=i_p, idrvn=i_n, ihold=ISTRONG if hold else 0.0, t0=T0, t1=t1, vdrv=VGS_HS, vgls=VGS_LS, rhold=R_HOLD,
                          cgs=CGS, cgd=CGD, cds=CDS, rgi=RG_TYP, vth=VTH_TYP, kp=KP, dis=DIODE_IS, tend=t1 + 700e-9)
    if keep:
        (HERE / keep).write_text(text)
    with tempfile.TemporaryDirectory() as tmp:
        (pathlib.Path(tmp) / "edge.cir").write_text(text)
        subprocess.run(["ngspice", "-b", "edge.cir"], cwd=tmp, check=True, capture_output=True, timeout=100)
        d = np.loadtxt(pathlib.Path(tmp) / "edge.dat")
    return dict(t=d[:, 0], ph=d[:, 1], gl=d[:, 3], gh=d[:, 5], ich=d[:, 7], idi=d[:, 9], t1=t1)


TOL_FAST, TOL_SLOW, TOL_BUMP, TOL_GAP, TOL_HEAT = 0.10, 0.05, 0.10, 0.05, 0.05
CASES = [  # label, bus, load, settings, hold, checked
    ("as built (1000 / 2000 mA), full battery", V_FULL, I_HELD, (I_P, I_N), True),
    (f"as built (1000 / 2000 mA), bus at its {V_TRIP} V trip", V_TRIP, I_HELD, (I_P, I_N), True),
    ("proposed (300 / 300 mA), full battery", V_FULL, I_HELD, (I_P2, I_N2), True),
    (f"proposed (300 / 300 mA), bus at its {V_TRIP} V trip", V_TRIP, I_HELD, (I_P2, I_N2), True),
    (f"proposed, battery low ({V_LOW:g} V), driver NOT holding (150 kohm only)", V_LOW, I_HELD, (I_P2, I_N2), False),
]
fig, axes = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
results = {}
for n, (label, vbus, iload, (i_p, i_n), hold) in enumerate(CASES):
    s = simulate(label, vbus, iload, i_p, i_n, hold, keep="dual_handover.cir" if n == 0 else None)
    t, t1 = s["t"], s["t1"]
    print(f"{label}, {iload:.0f} A")
    # ---- by hand
    v_f = VT * math.log(iload / DIODE_IS)                       # the body diode's drop at this current
    swing = vbus + v_f
    t_slew = CGD * swing / i_p                                  # all the gate current goes into Cgd
    r = RG_TYP + R_HOLD
    bump = i_p * r * (1 - math.exp(-t_slew / (r * CG))) if hold else swing * CGD / CG
    t_off = CG * (VGS_LS - VTH_TYP) / i_n                       # low-side gate from 11 V down to threshold: no voltage swing, so no Qgd
    t_on = CG * VTH_TYP / i_p                                   # high-side gate up to threshold
    gap = T_DEAD - t_off + t_on                                 # both below threshold for this long
    t_cur = CG * math.sqrt(2 * iload / KP) / i_p                # high side from threshold to carrying the load: current rises as time squared
    heat = v_f * iload * (gap + 2 / 3 * t_cur)                  # joules in the low-side body diode for this one edge
    # ---- from the simulation
    after = t >= t1
    lo, hi = s["ph"][after][0] + 0.1 * (s["ph"][-1] - s["ph"][after][0]), s["ph"][after][0] + 0.9 * (s["ph"][-1] - s["ph"][after][0])
    t_sim = (t[np.argmax(after & (s["ph"] > hi))] - t[np.argmax(after & (s["ph"] > lo))]) / 0.8
    t_ls = t[np.argmax((t >= T0) & (s["gl"] < VTH_TYP))]
    t_hs = t[np.argmax(after & (s["gh"] > VTH_TYP))]
    heat_sim = np.trapezoid(s["idi"] * -s["ph"], t) if hasattr(np, "trapezoid") else np.trapz(s["idi"] * -s["ph"], t)
    tol = TOL_FAST if i_p > 0.5 else TOL_SLOW
    compare("phase node rise time, 10-90 % scaled to full", t_sim * 1e9, t_slew * 1e9, tol, "ns")
    compare("bump on the low-side gate", s["gl"][after].max(), bump, TOL_BUMP, "V")
    compare("time with both gates below threshold", (t_hs - t_ls) * 1e9, gap * 1e9, TOL_GAP, "ns")
    compare("heat in the low-side body diode, this edge", heat_sim * 1e6, heat * 1e6, TOL_HEAT, "uJ")
    shoot = s["ich"][after].max()
    report(shoot < 1.0, f"current through the low-side channel after the high side is told on: {shoot:.2f} A at most (under 1 A: no shoot-through in the model)")
    results[label] = dict(rise=t_sim, bump=s["gl"][after].max(), gap=t_hs - t_ls, heat=heat_sim, slew=swing / t_sim)
    axes[0].plot(t * 1e9, s["ph"], label=label)
    axes[1].plot(t * 1e9, s["gl"], label=label)
    axes[2].plot(t * 1e9, s["gh"], label=label)
# one more, shown and not compared: what the hold is for at the highest bus
s = simulate("proposed, bus at its trip, driver not holding", V_TRIP, I_HELD, I_P2, I_N2, hold=False)
div = (V_TRIP + VT * math.log(I_HELD / DIODE_IS)) * CGD / CG
print(f"  INFO  with the driver NOT holding at {V_TRIP} V the capacitor divider alone would lift the off gate to {div:.2f} V, above the typical {VTH_TYP} V threshold: "
      f"in the model the low side then conducts {s['ich'][s['t'] >= s['t1']].max():.0f} A for a moment (gate peak {s['gl'][s['t'] >= s['t1']].max():.2f} V). The driver's hold is what prevents it.")
axes[0].set(ylabel="phase node (V)", title=f"One hand-over at {I_HELD:.0f} A: low side off at 20 ns, high side on {T_DEAD * 1e9:.0f} ns later")
axes[1].axhline(VTH_MIN, ls="--", c="gray")
axes[1].text(340, VTH_MIN + 0.15, f"lowest threshold, {VTH_MIN} V (cold)", color="gray", fontsize=8)
axes[1].axhline(VTH_MIN_175, ls=":", c="gray")
axes[1].text(660, VTH_MIN_175 + 0.15, f"estimated lowest at 175 C, {VTH_MIN_175:.2f} V", color="gray", fontsize=8)
axes[1].set(ylabel="low-side gate (V)", ylim=(-0.5, 11.5))
axes[2].axhline(VTH_TYP, ls="--", c="gray")
axes[2].set(ylabel="high-side gate (V)", xlabel="time (ns)", xlim=(0, (T0 + T_DEAD) * 1e9 + 450))
axes[1].legend(fontsize=7, loc="upper right")
fig.tight_layout()
fig.savefig(HERE / "dual_handover.png", dpi=100)
plt.close(fig)

# ================================================================= Part B
print()
print("Part B: the driver's own overcurrent trip against this board's currents (arithmetic only)")
T_TRIP = r_f * c_f + 600e-9 + T_PD     # filter's time constant (circuit.py) + the comparator's typical delay (LM339LV p1) + the driver's (DRV p12)
MUST_CLEAR = I_TRIP_MOST + V_TRIP / L_MOTOR * T_TRIP
print(f"  This board has its own trip, on the shunts: {I_TRIP:.1f} A, {I_TRIP_MOST:.1f} A at worst. The current goes on rising for about {T_TRIP * 1e6:.1f} us before the gates act:")
print(f"  {V_TRIP} V / {L_MOTOR * 1e6:.0f} uH x {T_TRIP * 1e6:.1f} us = {V_TRIP / L_MOTOR * T_TRIP:.1f} A. So a MOSFET can carry {MUST_CLEAR:.1f} A in ordinary running, and the driver's trip must not act below that,")
print(f"  hot or cold: it is the second net, behind the board's own (features.md, 'Keep separate trip'). The lesson's figure for the old board was 66 A.")
print(f"  On-resistance (FET p4, p8): {RDS_TYP * 1e3} mohm typical cold, {RDS_MAX * 1e3} most cold, x {HOT_175} = {RDS_MAX * HOT_175 * 1e3:.2f} most at 175 C")
vds_rules(AS_BUILT, enforce=True)
print("  For comparison:")
print(f"  {LESSON['name']}")
vds_rules(LESSON, enforce=False)
rules(PROPOSED, enforce=True)
vds_rules(PROPOSED, enforce=True)
print(f"  FINDING  the driver's trip is still a short-circuit trip, not a current limit: at 0.6 V it acts between {VDS_LVL[9][0] / (RDS_MAX * HOT_175):.0f} A (hot) and {VDS_LVL[9][2] / RDS_TYP:.0f} A (cold).")
print(f"           The {I_TRIP:.0f} A limit is the board's own trip and the FPGA's. What only the driver's trip can see is a short INSIDE the bridge")
print("           (both MOSFETs of a pair on, or a phase node shorted to the bus or to ground on the bridge side of the shunt): the shunts are in the motor wires.")
print(f"  The bus behind such a short: {C_BUS * 1e6:.0f} uF at up to {V_TRIP} V holds {0.5 * C_BUS * V_TRIP ** 2:.2f} J, and the battery adds {V_FULL} V / {circuit.ENTRY['battery_ohm']} ohm = {V_FULL / circuit.ENTRY['battery_ohm']:.0f} A."
      " Whether a MOSFET lives through the deglitch time of such a short is NOT worked out.")

# ================================================================= the words
print()
print("Registers the FPGA would have to write after EVERY enable, for this board (11-bit words; DRV p59 to p63)")
s = PROPOSED
w3 = 0b011 << 8 | s["P"] << 4 | s["N"]
w4 = 1 << 10 | s["TDRIVE"] << 8 | s["P"] << 4 | s["N"]
w5 = s["DEAD"] << 8 | s["MODE"] << 6 | s["DEG"][0] << 4 | s["VDS"][0]
w6 = 0b0_1_0_10_1_000_11
print(f"  0x02 Driver Control  0x{s['ACT'] << 10:03X}  OCP_ACT=1 (a trip stops all three half-bridges), six separate commands")
print(f"  0x03 Gate Drive HS   0x{w3:03X}  unlocked, IDRIVEP 300 mA, IDRIVEN 300 mA")
print(f"  0x04 Gate Drive LS   0x{w4:03X}  CBC=1, TDRIVE 2000 ns, IDRIVEP 300 mA, IDRIVEN 300 mA")
print(f"  0x05 OCP Control     0x{w5:03X}  dead time 400 ns, latched, deglitch 4 us, VDS_LVL 0.6 V   <- the lesson's 0x328 (0.5 V) with the level one step up")
print(f"  0x06 CSA Control     0x{w6:03X}  the reset word with DIS_SEN=1 (the shunt trip can see nothing)")
report((w3, w4, w5, w6) == (0x343, 0x643, 0x329, 0x2A3), "the words above, put together bit by bit by this script, are 0x343, 0x643, 0x329, 0x2A3")

print()
print("ALL PASS" if ok else "SOMETHING FAILED: the two-channel board, as coded today, does not meet lesson 08. See DUAL.md for the change proposed.")
sys.exit(0 if ok else 1)
