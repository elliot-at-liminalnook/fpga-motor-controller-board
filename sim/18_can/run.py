#!/usr/bin/env python3
"""Lesson 18: the CAN bus and the stop line, across the isolator.

board/dual/circuit.py, block 7, draws them: an isolator (ISO7763), a CAN driver chip (TCAN1044AV), protection diodes
(ESD2CAN24), a 120 ohm end-of-bus resistor behind a jumper, and the STOP LINE: one wire in the CAN cable that must be
held high for the board to run. Until this lesson nothing of the block was simulated. Every resistor and capacitor
value below is read from circuit.py when this script runs.

THE CIRCUIT WAS CHANGED AFTER THIS LESSON'S FIRST RUN (2026-12-10), and the lesson now models the changed circuit:
the stop line crosses the isolator upside down (a Schmitt inverter on the far side, a NOR gate on the battery side),
and the stop wire's Zener is replaced by a diode to the far side's 5 V with a bleed resistor. The circuit as it was
(the gates of 2026-12-09, the Zener) is kept here as a second model and run through the same cases: those lines pass
only when the old circuit still shows its fault, so the lesson is known to be able to fail.

Words. CAN has two wires, CANH and CANL. A "dominant" bit is the driver pulling them apart; a "recessive" bit is the
driver letting go, and the END-OF-BUS RESISTORS (120 ohm at each end, 60 ohm together) pulling them back to the same
voltage. "The far side" is the cable's side of the isolator; it is powered by the cable's own 5 V.

WHAT IS SIMULATED (ngspice):
  bus    the driver as the WEAKEST chip the datasheet allows (below), 5 m of cable as a 120 ohm delay line, a second
         node at the far end, and two, one or no end-of-bus resistors: levels, and how fast the bus lets go.
  stop   the stop line: the resistors and the diode drawn, the far-side Schmitt inverter, the isolator as its
         datasheet's truth table with its power-loss rule, and the NOR gate, each with its thresholds. Cases: the
         truth table; the cable pulled out while running; the cable's 5 V rising slowly with the stop wire low; the
         5 V wire broken with the stop wire held high; 24 V put on the stop wire by mistake.
By hand, from datasheet delays: the round trip of a bit against the bit times fpga/can/can_fd.v uses.

Documents (PDF pages; files in docs/datasheets, logged in board/datasheet-log.md):
  ISO = TI ISO776x, SLLSER1H    CAN = TI TCAN1044A-Q1, SLLSFJ3D    ESD = TI ESD2CAN24-Q1    BAS = onsemi BAS16LT1/D
  G14 = TI SN74LVC1G14, SCES218AA    NOR = TI SN74LVC1G02, SCES213Y    GW = Gowin DS1103 (GW5A data sheet)
  G08 = TI SN74LVC1G08, SCES217AA (the may-run gate RUN feeds; also the old circuit's AND gate)
  BK3 = TI TLV62569, SLVSDG1C (its PG pin is on RUN)    for the circuit as it was:  ZEN = onsemi BZX84C

THE MODELS:
  The CAN driver. TI gives no open model. The datasheet promises (CAN p6) at least 1.5 V between the wires into
    50 ohm and at least 1.4 V into 45 ohm. One voltage behind one resistance meets exactly those two rows: 4.2 V behind
    90 ohm (45 ohm in each wire). That is "the weakest chip". Each node also loads the bus: 45 kohm from each wire to
    2.5 V and 90 kohm between them at most (p7), 20 pF each wire, 10 pF between (p7), 5 pF for the diodes (ESD p6).
  A receiver reads dominant above 0.9 V and recessive below 0.5 V between the wires (CAN p7).
  The isolator (ISO p29 table 7-2): an output follows its input while the input's side has power; when that side has
    none, the output goes HIGH. Between 1.7 V and 2.25 V of supply the output is "undetermined" (note 1): each channel
    is given its own switch-over voltage, and the corners 1.7 and 2.25 V are both run. Input: high above 0.7 x its
    supply, low below 0.3 x (p13).
  The far-side Schmitt inverter, on the cable's 5 V: its input switches high at 3.33 V at most on 5.5 V and 2.74 V
    on 4.5 V, low at 1.87 and 1.41 V at least (G14 p7); taken as the worse share of its supply each way, 0.61 and
    0.31. It works from 1.65 V (p6); below that its output is taken as LOW, the reading that would ask to run.
    4.4 ns at 5 V (p8). NOR gate: 2 V and 0.8 V, 3.6 ns (NOR p4, p6).
  The clamp diode: the two forward voltages the datasheet gives as its most, 0.715 V at 1 mA and 0.855 V at 10 mA
    (BAS p2), fitted by one diode equation; 2 pF (p2). The inverter's input: 4.5 pF (G14 p7).
  The circuit as it was: Schmitt inverter 1.87 / 0.84 V on 3 V (G14 p7), AND gate 2 V and 0.8 V (G08 p5), the Zener
    as 5.1 V with 225 pF (ZEN p3).

ALLOWANCES, with no datasheet behind them: the cable is 5 m, 120 ohm, 5 ns a metre; the far side's chips are taken
to draw current in proportion to their supply voltage as it falls (a resistor that takes the datasheets' typical
8.5 mA at 5 V), and as drawing NOTHING in the two cases where that is the worse assumption (the 5 V wire broken,
and 24 V on the stop wire); whatever drives the stop wire at the other end is ideal; 5 pF on RUN for the regulator's PG
pin and the track (TI gives PG no capacitance).

NOT COVERED: radio noise and ground shifts between boards; more than two nodes; stubs; the oscillators' tolerance
(the bit-time sums assume exact clocks); a bus fault (a wire shorted); the far-side surge diode; anything about the
cable's other end; an isolator output that is LOW in its "undetermined" band while its input is high (each channel is
modelled as either following its input or giving its default, with its own switch-over voltage); the diode's leakage
(by hand only); more than 24 V on the stop wire; the power-good path itself (check.py part 13); a 2 Mbit/s partner
with another driver chip.
"""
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
ROOT = HERE / "../.."
sys.path.insert(0, str(ROOT / "board/dual"))
import circuit  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"      {text}")


def close(sim, hand, tol):
    return abs(sim - hand) <= tol * abs(hand)


def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


NOTES = {note_: value for _, _, _, value, _, _, _, note_ in circuit.PARTS}
v = lambda n: value_of(NOTES[n])

# ---------------------------------------------------------------- from circuit.py
R_TERM = v("end-of-bus resistor")
R_PD, R_SER = v("pull-down: stop if the stop wire is open"), v("stop line series resistor")
R_RX = v("into the module: CAN_RX")
R_BLEED = v("far side bleed resistor")
C_FAR = sum(value_of(value) for _, _, lib, value, _, nets, _, _ in circuit.PARTS if lib == "Device:C" and set(nets.values()) == {"+5V_F", "GND_F"})
nets_of = lambda note_: next(nets for *_, nets, _, n in circuit.PARTS if n == note_)
ISO_NETS = nets_of("the isolator")

# ---------------------------------------------------------------- from the FPGA's sources
src = (ROOT / "fpga/can/can_fd.v").read_text()
par = {k: int(x) for k, x in re.findall(r"parameter (\w+) = (\d+)", src)}
SYNC = int(re.search(r"localparam SYNC = (\d+)", src).group(1))
F_CLK = 36e6                                              # Hz: the comment beside those parameters in can_fd.v
TQ = 1 / F_CLK
TX_BRS = "tx_brs(1'b0)" not in (ROOT / "fpga/dual/rtl/can_regs2.v").read_text()

# ---------------------------------------------------------------- datasheet figures
VOD_50, VOD_45 = 1.5, 1.4                                 # V at least, into 50 and 45 ohm: CAN p6
CANH_DOM, CANL_DOM = (2.75, 4.5), (0.5, 2.25)             # V: CAN p6
V_DOM, V_REC = 0.9, 0.5                                   # V: receiver, CAN p7
RIN, RID, CI, CID = 45e3, 90e3, 20e-12, 10e-12            # at most: CAN p7
C_ESD = 5e-12                                             # at most, each wire: ESD p6
T_LOOP_TYP, T_LOOP_MAX = 125e-9, 210e-9                   # TXD to bus to RXD: CAN p8
T_BIT_BUS = (450e-9, 525e-9)                              # a 500 ns TXD bit as the SENDER's driver puts it on the bus: CAN p9 tBIT(BUS)
DT_REC = (-50e-9, 20e-9)                                  # what a RECEIVER may add to a 500 ns bus bit, tBIT(RXD) - tBIT(BUS): CAN p9 dtREC
# (CAN p9's tBIT(RXD), 410 to 540 ns, is one chip's own loop: its TXD through its own bus pins back to its own RXD,
# Figure 7-4 p12. When this board receives, the bus bit is the OTHER node's tBIT(BUS), and only dtREC is this chip's.
# Figure 7-4 also says which bit: the single RECESSIVE bit after five dominant ones.)
T_ISO_TYP, T_ISO_MAX, ISO_PWD = 12e-9, 18.5e-9, 5.9e-9    # ISO p20, the 3.3 V table (the slower of the two supplies')
ISO_UV = (1.7, 2.25)                                      # V: ISO p7 and p29 note 1
ISO_HI, ISO_LO = 0.7, 0.3                                 # x its supply: ISO p13
ISO_CI = 2e-12                                            # ISO p13
ISO_ICC = (2.4e-3 + 5.7e-3) / 2                           # A typical, inputs half high: ISO p14
CAN_ICC = 4.5e-3                                          # A typical, recessive: CAN p5
G14_UP_MOST, G14_DOWN_LEAST = {4.5: 2.74, 5.5: 3.33}, {4.5: 1.41, 5.5: 1.87}     # V at each supply: G14 p7
G14F_HI, G14F_LO = max(v_ / k for k, v_ in G14_UP_MOST.items()), min(v_ / k for k, v_ in G14_DOWN_LEAST.items())   # the worse share of the supply, each way
G14_MIN_VCC, G14_TPD5, G14_CI, G14_II, G14_VI_MOST = 1.65, 4.4e-9, 4.5e-12, 5e-6, 6.5    # G14 p6, p8, p7, p7, p5
NOR_HI, NOR_LO, NOR_TPD = 2.0, 0.8, 3.6e-9                # NOR p4, p6
BAS_VF, BAS_CAP, BAS_LEAK = ((1e-3, 0.715), (10e-3, 0.855)), 2e-12, 30e-6      # (A, V at most) twice; F; A at 25 V and 150 C: BAS p2
RAIL_MOST, RAIL_LIMIT = 5.5, 6.0                          # V: ISO p7 (the supply's range); ISO p6 and CAN p4 (the most either chip survives)
WRONG_PLUG = 24.0                                         # V: the wrong plug circuit.py plans for
# the circuit as it was until 2026-12-10, for the planted cases
G14_HI, G14_LO, G14_TPD = 1.87, 0.84, 4.6e-9              # G14 p7, p8 (on 3 V)
G08_HI, G08_LO, G08_TPD = 2.0, 0.8, 3.6e-9                # G08 p5, p6
Z_1MA_MIN, Z_ZZT, Z_CAP, Z_LEAK = 4.2, 480.0, 225e-12, 2e-6   # V at 1 mA at least; ohm at 1 mA at most; F; A at 2 V: ZEN p3
OLD_R_SER = 4.7e3                                         # ohm: the series resistor drawn with the Zener
FPGA_CIN, FPGA_VIH, FPGA_VIL = 8e-12, 2.0, 0.8            # GW p64 (C1, table 3-16, GW5A-25: at most); p71-72 (LVCMOS33, table 3-23, GW5A-25)
CABLE_M, CABLE_NS_M, CABLE_Z = 5.0, 5e-9, 120.0           # ALLOWANCES
TD = CABLE_M * CABLE_NS_M


def simulate(name, body, saved, tend, maxstep):
    cir = (f"* Lesson 18, {name}: written by run.py, do not edit\n.options method=gear reltol=1e-3\n" + body +
           f".control\ntran {maxstep} {tend} 0 {maxstep} uic\nset filetype=binary\nwrite {name}.raw {' '.join(saved)}\n.endc\n.end\n")
    (HERE / f"can_{name}.cir").write_text(cir)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(HERE / f"can_{name}.cir", tmp)
        subprocess.run(["ngspice", "-b", f"can_{name}.cir"], cwd=tmp, check=True, capture_output=True, timeout=300)
        raw = (pathlib.Path(tmp) / f"{name}.raw").read_bytes()
    head, data = raw.split(b"Binary:\n", 1)
    nvar = int(re.search(rb"No. Variables:\s*(\d+)", head).group(1))
    npts = int(re.search(rb"No. Points:\s*(\d+)", head).group(1))
    d = np.frombuffer(data, dtype=np.float64, count=nvar * npts).reshape(npts, nvar)
    return {n: d[:, i] for i, n in enumerate(["t"] + [re.sub(r"v\((.*)\)", r"\1", s).lower() for s in saved])}


def first(run, name, level, after=0.0, falling=False):
    x, t = run[name], run["t"]
    k = np.flatnonzero((t > after) & ((x < level) if falling else (x >= level)))
    return float(t[k[0]]) if len(k) else float("nan")


def at(run, name, t):
    return float(run[name][np.searchsorted(run["t"], t)])


print("Lesson 18: the CAN bus and the stop line")
note(f"from circuit.py: end-of-bus resistor {R_TERM:.0f} ohm; stop wire {R_PD / 1e3:.0f}k to ground and {R_SER / 1e3:.1f}k in series; {C_FAR * 1e6:.1f} uF on the far side's 5 V; "
     f"{R_RX / 1e3:.0f}k into the module's CAN_RX pin")

# ================================================================ 1. bus levels
RS = (VOD_50 / VOD_45 - 1) / (1 / 45 - VOD_50 / VOD_45 / 50)             # ohm: the two rows, solved for one source
VOC = VOD_50 * (50 + RS) / 50
T_DOM, T_REC = 200e-9, 2.2e-6


def bus(name, near, far, tend):
    node = lambda h, l: (f"R{h}i {h} mid {RIN}\nR{l}i {l} mid {RIN}\nR{h}d {h} {l} {RID}\nC{h} {h} 0 {CI + C_ESD}\nC{l} {l} 0 {CI + C_ESD}\nC{h}d {h} {l} {CID}\n")
    return simulate(name, f"Vtxd txd 0 PWL(0 1 {T_DOM} 1 {T_DOM + 5e-9} 0 {T_REC} 0 {T_REC + 5e-9} 1)\nBdom domt 0 V = v(txd) < 0.5 ? 1 : 0\nRdom domt dom 100\nCdom dom 0 10p ic=0\n"
                    f"Vmid mid 0 2.5\nVh vh 0 {2.5 + VOC / 2}\nVl vl 0 {2.5 - VOC / 2}\nSh vh h1 dom 0 DRV\nSl vl l1 dom 0 DRV\n.model DRV SW(vt=0.5 vh=0.1 ron={RS / 2} roff=1g)\n"
                    + node("h1", "l1") + node("h2", "l2") + f"T1 h1 l1 h2 l2 Z0={CABLE_Z} TD={TD}\n"
                    + (f"Rt1 h1 l1 {R_TERM}\n" if near else "") + (f"Rt2 h2 l2 {R_TERM}\n" if far else "")
                    + "Bd1 d1 0 V = v(h1) - v(l1)\nBd2 d2 0 V = v(h2) - v(l2)\n.ic v(h1)=2.5 v(l1)=2.5 v(h2)=2.5 v(l2)=2.5\n",
                    ["v(txd)", "v(h1)", "v(l1)", "v(d1)", "v(d2)"], tend, 0.5e-9)


print("1. Bus levels and edges: the weakest driver the datasheet allows, 5 m of cable, a second node at the far end")
note(f"the weakest driver: {VOD_50} V into 50 ohm and {VOD_45} V into 45 ohm (CAN p6) are met exactly by {VOC:.1f} V behind {RS:.0f} ohm")
both, one, none = bus("bus_both", True, True, 4e-6), bus("bus_one", True, False, 4e-6), bus("bus_none", False, False, 40e-6)
node_r = 1 / (1 / RID + 1 / (2 * RIN))                                    # ohm between the wires, one node
for name, run, rterm in (("both end-of-bus resistors (60 ohm)", both, R_TERM / 2), ("one (120 ohm)", one, R_TERM), ("none", none, None)):
    load = 1 / ((1 / rterm if rterm else 0) + 2 / node_r)
    hand = VOC * load / (load + RS)
    sim = at(run, "d2", T_REC - 20e-9)
    h, l = at(run, "h1", T_REC - 20e-9), at(run, "l1", T_REC - 20e-9)
    good = close(sim, hand, 0.02) and sim >= V_DOM
    if rterm == R_TERM / 2:
        good &= CANH_DOM[0] <= h <= CANH_DOM[1] and CANL_DOM[0] <= l <= CANL_DOM[1] and sim >= 1.5
    report(good, f"dominant, {name}: by hand {VOC:.1f} V x {load:.0f} / ({load:.0f} + {RS:.0f}) = {hand:.2f} V between the wires; simulated {sim:.2f} V (within 2 %), CANH {h:.2f} V, CANL {l:.2f} V. "
           f"A receiver needs {V_DOM} V" + ("; the standard's 1.5 V and the datasheet's ranges for each wire are met" if rterm == R_TERM / 2 else ""))
rec = at(both, "d2", 3.9e-6)
report(abs(rec) < 0.012, f"recessive, both resistors: {rec * 1e3:.1f} mV between the wires (a receiver needs under {V_REC * 1e3:.0f} mV; the chip itself is allowed -120 to 12 mV, CAN p6)")
c_all = TD / CABLE_Z + 2 * ((CI + C_ESD) / 2 + CID)
tau = c_all * node_r / 2
v0 = at(none, "d2", T_REC - 20e-9)
t_none_hand = tau * math.log(v0 / V_REC)
t_let_go = {k: first(r, "d2", V_REC, after=T_REC, falling=True) - T_REC for k, r in (("both", both), ("one", one), ("none", none))}
report(close(t_let_go["both"], TD, 0.3) and t_let_go["both"] < 0.1 * par["NBT"] * TQ,
       f"letting go, both resistors: the far end is under {V_REC} V {t_let_go['both'] * 1e9:.0f} ns after the driver lets go; by hand that is the cable's own delay, {TD * 1e9:.0f} ns (within 30 %)")
report(t_let_go["one"] < 0.1 * par["NBT"] * TQ,
       f"letting go, ONE resistor (the jumper fitted on this board only, the far end open): {t_let_go['one'] * 1e9:.0f} ns; the edge bounces off the open end once. Under a tenth of a "
       f"{par['NBT'] * TQ * 1e9:.0f} ns bit on this 5 m cable: works, but the levels are {at(one, 'd2', T_REC - 20e-9):.1f} V, not the standard's")
report(close(t_let_go["none"], t_none_hand, 0.15) and t_let_go["none"] > par["NBT"] * TQ,
       f"letting go, NO resistor: only the nodes' own {node_r / 2e3:.1f} kohm pulls the wires together, against {c_all * 1e12:.0f} pF of cable and pins: by hand {tau * 1e6:.1f} us x ln({v0:.1f} / {V_REC}) = "
       f"{t_none_hand * 1e6:.1f} us; simulated {t_let_go['none'] * 1e6:.1f} us (within 15 %). That is {t_let_go['none'] / (par['NBT'] * TQ):.0f} bit times: A BUS WITH NO END RESISTOR DOES NOT WORK, "
       f"as expected. This line passes when the simulation shows that; the jumper must be fitted on the last board")
t_rise = first(both, "d2", V_DOM, after=T_DOM) - T_DOM
note(f"going dominant, both resistors: the far end passes {V_DOM} V {t_rise * 1e9:.0f} ns after the driver starts (cable {TD * 1e9:.0f} ns and the 5 ns edge)")

# ================================================================ 2. timing
print("2. A bit's round trip against the bit times in fpga/can/can_fd.v (by hand, from datasheet delays)")
t_nom, t_sp = par["NBT"] * TQ, par["NSP"] * TQ
t_data, t_dsp = par["DBT"] * TQ, par["DSP"] * TQ
# The pin's RC, each edge. The FPGA switches at one level somewhere between its VIL and VIH (GW p71-72); which is not given.
# Rising to VIH is the slowest rise; falling to VIL the slowest fall (a recessive-to-dominant edge is a FALLING RXD).
tau_pin = R_RX * FPGA_CIN
t_pin_rise, t_pin_fall = tau_pin * math.log(3.3 / (3.3 - FPGA_VIH)), tau_pin * math.log(3.3 / FPGA_VIL)
t_pin = max(t_pin_rise, t_pin_fall)
# With one switching level Vt, a recessive bit (rising edge first, falling edge last) is lengthened by
# fall(Vt) - rise(Vt) = tau x ln((3.3 - Vt) / Vt): most at Vt = VIL, and negative (a shortening) at Vt = VIH.
rc_longer, rc_shorter = tau_pin * math.log((3.3 - FPGA_VIL) / FPGA_VIL), -tau_pin * math.log((3.3 - FPGA_VIH) / FPGA_VIH)
loop_max = 2 * T_ISO_MAX + T_LOOP_MAX + t_pin + SYNC * TQ
loop_typ = 2 * T_ISO_TYP + T_LOOP_TYP + t_pin + SYNC * TQ
note(f"one board's loop, FPGA pin out to FPGA logic in: isolator {T_ISO_MAX * 1e9:.1f} ns + driver chip, pin to bus to pin, {T_LOOP_MAX * 1e9:.0f} ns (CAN p8, into 60 ohm and 100 pF) + isolator "
     f"{T_ISO_MAX * 1e9:.1f} ns + {R_RX / 1e3:.0f} kohm into the pin's {FPGA_CIN * 1e12:.0f} pF, the slower edge: falling to {FPGA_VIL} V, {t_pin_fall * 1e9:.1f} ns (rising to {FPGA_VIH} V is "
     f"{t_pin_rise * 1e9:.1f} ns) + {SYNC} clocks of input flip-flops, {SYNC * TQ * 1e9:.1f} ns = {loop_max * 1e9:.0f} ns at the most ({loop_typ * 1e9:.0f} ns typical)")
cable_max = (t_sp - 2 * loop_max - TQ) / 2 / CABLE_NS_M
cable_typ = (t_sp - 2 * loop_typ - TQ) / 2 / CABLE_NS_M
report(cable_max > CABLE_M, f"{1 / t_nom / 1e6:.0f} Mbit/s, where two boards may talk at once and each must see the other before it samples, {t_sp * 1e9:.0f} ns into the bit ({par['NSP']} of "
       f"{par['NBT']} clocks): two loops, the cable there and back, and one clock of rounding must fit. With two worst-case boards the cable may be "
       f"({t_sp * 1e9:.0f} - 2 x {loop_max * 1e9:.0f} - {TQ * 1e9:.0f}) / 2 / 5 ns a metre = {cable_max:.0f} m; with typical ones {cable_typ:.0f} m. A partner that is not this board has its own loop")
own = t_dsp - loop_max
# RECEIVING from another of these boards. The receiver lines its bit clock up on recessive-to-dominant edges only
# (fpga/can/can_fd.v, edge_), and every such edge comes through the same chain with the same delay. So whatever
# lengthens or shortens a recessive bit moves its START, the dominant-to-recessive edge, against the bit clock.
# (a) a SHORT recessive bit starts late. Sampled t_dsp after where it should start (one clock of rounding the wrong way).
short_rec = 500e-9 - ISO_PWD + (T_BIT_BUS[0] - 500e-9) + DT_REC[0] - ISO_PWD - rc_shorter
rx_a = t_dsp - TQ - (500e-9 - short_rec)
# (b) a LONG recessive bit starts early: it cuts the END of the dominant bit before it, which must still be dominant
# at that bit's sample point (one clock of rounding late).
long_rec = 500e-9 + ISO_PWD + (T_BIT_BUS[1] - 500e-9) + DT_REC[1] + ISO_PWD + rc_longer
rx_b = 500e-9 - (long_rec - 500e-9) - (t_dsp + TQ)
rx = min(rx_a, rx_b)
report(own > 0 and rx > 0, f"{1 / t_data / 1e6:.0f} Mbit/s (the fast part of a CAN FD frame), sampled {t_dsp * 1e9:.0f} ns into the bit. SENDING: the board must see its own bit before it samples; "
       f"{t_dsp * 1e9:.0f} - {loop_max * 1e9:.0f} = {own * 1e9:.0f} ns to spare at the worst. RECEIVING from another of these boards, a 500 ns recessive bit after dominant ones (CAN p12 "
       f"Figure 7-4): its isolator {ISO_PWD * 1e9:.1f} ns (ISO p20), its driver's tBIT(BUS) {T_BIT_BUS[0] * 1e9:.0f} to {T_BIT_BUS[1] * 1e9:.0f} ns, this chip's dtREC {DT_REC[0] * 1e9:.0f} to "
       f"+{DT_REC[1] * 1e9:.0f} ns (CAN p9), this isolator {ISO_PWD * 1e9:.1f} ns, the pin's RC {-rc_shorter * 1e9:.1f} to +{rc_longer * 1e9:.1f} ns: the bit is {short_rec * 1e9:.0f} to "
       f"{long_rec * 1e9:.0f} ns, all of it at its START (the receiver keeps time from the other edge). (a) short, so late: {t_dsp * 1e9:.0f} - {TQ * 1e9:.0f} - {500 - short_rec * 1e9:.0f} = "
       f"{rx_a * 1e9:.0f} ns to spare; (b) long, so it cuts the dominant bit before it: {500 - (long_rec * 1e9 - 500):.0f} - ({t_dsp * 1e9:.0f} + {TQ * 1e9:.0f}) = {rx_b * 1e9:.0f} ns to spare. "
       f"No oscillator tolerance is counted; a partner with another driver chip has its own tBIT(BUS)")
note(f"the FPGA does {'send' if TX_BRS else 'NOT send'} the fast part today (tx_brs in fpga/dual/rtl/can_regs2.v), and can_fd.v has no \"transmitter delay compensation\"; "
     f"if fast sending is switched on, the {own * 1e9:.0f} ns above is all the room there is")

# ================================================================ 3. the stop line
print("3. The stop line: RUN = NOR(the stop line upside down through the isolator, \"the far side has no power\")")
INV, NORG, CLAMP = nets_of("stop line, far-side Schmitt inverter"), nets_of("run only if the stop line and the far side both say so (NOR)"), nets_of("stop line clamp to the far side's 5 V")
assert {"STOP_F", "STOP_ISO", "FAR_LOST", "GND_F"} <= set(ISO_NETS.values()) and "RUN_F" not in ISO_NETS.values(), "the stop line is not drawn as this lesson models it"
assert {"RUN_F", "STOP_F", "+5V_F", "GND_F"} <= set(INV.values()) and set(NORG.values()) == {"STOP_ISO", "FAR_LOST", "RUN_NOR", "+3V3", "GND"}, "the stop line's gates are not drawn as this lesson models them"
# SINCE THE AUDIT OF 2026-12-10 (finding 18) the NOR gate's output is RUN_NOR and reaches RUN through a resistor, so that
# the 3.3 V regulator's power-good pin (PG, an open drain) can hold RUN low while that rail is not good. The model has
# that resistor (read from circuit.py) and RUN's capacitance, and every stop-line line below measures RUN itself, at the
# may-run AND gate's input levels. With the 3.3 V rail good PG has let go. NOT SIMULATED: the power-good path
# itself (board/dual/check.py part 13, [18], works it by hand).
R_RUN = next(value_of(value) for _, _, lib, value, _, nets, _, _ in circuit.PARTS if lib == "Device:R" and set(nets.values()) == {"RUN_NOR", "RUN"})
ON_RUN = sorted(value for *_, value, _, nets, _, _ in circuit.PARTS if "RUN" in nets.values())
assert ON_RUN == ["10k", "SN74LVC1G08DBVR", "TLV62569PDDCR"], f"RUN carries other parts than this lesson models: {ON_RUN}"
G08_CI = 4e-12                                            # F at 3.3 V, TYPICAL (no maximum given): G08 p6
C_PG_TRACK = 5e-12                                        # F: ALLOWANCE for PG's drain (BK3 gives no capacitance) and the track
C_RUN = G08_CI + C_PG_TRACK
PG_LEAK = 0.01e-6                                         # A typical, at 5 V: BK3 (TI TLV62569, SLVSDG1C) p4; no maximum given
assert set(CLAMP.values()) == {"RUN_F", "+5V_F", None}, "the stop wire's clamp is not drawn as this lesson models it"
R_FAR = 5.0 / (ISO_ICC + CAN_ICC)                                         # ohm: ALLOWANCE, see the first lines
C_IN = BAS_CAP + G14_CI                                                   # F on RUN_F: the diode and the inverter's input
C_IN_OLD = Z_CAP + ISO_CI
BAS_N = (BAS_VF[1][1] - BAS_VF[0][1]) / math.log(BAS_VF[1][0] / BAS_VF[0][0]) / 0.025865       # one diode equation through the datasheet's two points
BAS_IS = BAS_VF[0][0] / math.exp(BAS_VF[0][1] / (BAS_N * 0.025865))
LN2 = math.log(2)


def schmitt(name, inp, hi, lo, supply=None):
    hi_, lo_ = (f"{hi}*v({supply})", f"{lo}*v({supply})") if supply else (hi, lo)
    return f"B{name} {name}t 0 V = v({inp}) > {hi_} ? 1 : (v({inp}) < {lo_} ? 0 : (v({name}) > 0.5 ? 1 : 0))\nR{name} {name}t {name} 100\nC{name} {name} 0 1p ic=0\n"


def delay(name, expr, out, seconds, ic=0):
    """A level that follows `expr` and passes half way `seconds` later."""
    return f"B{name} {name}t 0 V = {expr}\nR{name} {name}t {out} 1k\nC{name} {out} 0 {seconds / 1e3 / LN2} ic={ic}\n"


def stop(name, supply, plug, wire, uvb, uvc, tend, old=False, v5_wire=None, wire_volts=None, chips=True, one_way=False, step=None):
    """supply, plug, wire: PWL points for the cable's 5 V, whether the cable is in (1) or out (0), and the far end's
    stop output as a share of the cable's 5 V. uvb, uvc: the supply below which channel B, C gives its default.
    old: the circuit as it was until 2026-12-10 (RUN was then the AND gate's own output). v5_wire: PWL, the cable's
    5 V wire alone made (1) or broken (0). wire_volts: PWL, the stop wire driven to these volts whatever the 5 V is.
    chips: False if the far side's chips draw nothing. one_way: the cable's 5 V source cannot take current back."""
    pwl = lambda p: "PWL(" + " ".join(f"{t} {y}" for t, y in p) + ")"
    body = (f"Vsrc src0 0 {pwl(supply)}\n" + ("Dsrc src0 src ONEWAY\n.model ONEWAY D(n=0.01)\n" if one_way else "Rsrc src0 src 1m\n")
            + f"Vplug plug 0 {pwl(plug)}\nVv5w v5w 0 {pwl(v5_wire or plug)}\n"
            + (f"Vdrv drv 0 {pwl(wire_volts)}\n" if wire_volts else f"Vwire wire 0 {pwl(wire)}\nBdrv drv 0 V = v(src0) * v(wire)\n")
            + f"S1 src v5f v5w 0 PLUG\nS2 drv runin plug 0 PLUG\n.model PLUG SW(vt=0.5 vh=0.1 ron=1 roff=1g)\n"
            f"Cfar v5f 0 {C_FAR} ic={supply[0][1]}\n" + (f"Rfar v5f 0 {R_FAR}\n" if chips else "") + f"Rpd runin 0 {R_PD}\n")
    if old:     # the Zener to ground, the wire straight into the isolator, an inverter and an AND gate on the battery side
        body += (f"Rser runin runf {OLD_R_SER}\nDz 0 runf ZEN\n.model ZEN D(bv=5.1 ibv=5m rs=10)\nCz runf 0 {C_IN_OLD}\n"
                 + schmitt("inb", "runf", ISO_HI, ISO_LO, "v5f")
                 + delay("ob", f"v(v5f) < {uvb} ? 3.3 : (v(inb) > 0.5 ? 3.3 : 0)", "outb", T_ISO_MAX) + delay("oc", f"v(v5f) < {uvc} ? 3.3 : 0", "farlost", T_ISO_MAX)
                 + schmitt("fl", "farlost", G14_HI, G14_LO) + delay("fo", "v(fl) > 0.5 ? 0 : 3.3", "farok", G14_TPD)
                 + schmitt("ga", "outb", G08_HI, G08_LO) + schmitt("gb", "farok", G08_HI, G08_LO)
                 + delay("run", "(v(ga) > 0.5 && v(gb) > 0.5) ? 3.3 : 0", "run", G08_TPD))
    else:       # as drawn: the diode and the bleed resistor, the far-side inverter, the isolator, the NOR gate
        body += (f"Rser runin runf {R_SER}\nDc runf v5f BAS\n.model BAS D(is={BAS_IS} n={BAS_N})\nCin runf 0 {C_IN}\nRbleed v5f 0 {R_BLEED}\n"
                 + schmitt("inv", "runf", G14F_HI, G14F_LO, "v5f")
                 # STOP_F: the far side's supply when the inverter works and its input is low; else 0 V (without supply it is taken as low)
                 + delay("sf", f"(v(v5f) > {G14_MIN_VCC} && v(inv) < 0.5) ? v(v5f) : 0", "stopf", G14_TPD5)
                 + schmitt("inb", "stopf", ISO_HI, ISO_LO, "v5f")
                 + delay("ob", f"v(v5f) < {uvb} ? 3.3 : (v(inb) > 0.5 ? 3.3 : 0)", "outb", T_ISO_MAX, 3.3) + delay("oc", f"v(v5f) < {uvc} ? 3.3 : 0", "farlost", T_ISO_MAX)
                 + schmitt("ga", "outb", NOR_HI, NOR_LO) + schmitt("gb", "farlost", NOR_HI, NOR_LO)
                 + delay("nor", "(v(ga) < 0.5 && v(gb) < 0.5) ? 3.3 : 0", "runnor", NOR_TPD)
                 # RUN_NOR -- R_RUN -- RUN, with RUN's capacitance; the gate's output taken as stiff against R_RUN
                 + f"Bnorout norout 0 V = v(runnor)\nRrun norout run {R_RUN}\nCrun run 0 {C_RUN} ic=0\n")
    return simulate(name, body, ["v(v5f)", "v(runf)", "v(outb)", "v(farlost)", "v(run)"] + ([] if old else ["v(runnor)"]), tend, step or (2e-7 if tend > 2e-3 else 2e-9))


def high_time(run, after=0.0, level=G08_LO):
    """How long RUN is above the may-run AND gate's guaranteed low level (G08 p5): long enough that it MAY read "run"."""
    k = (run["t"][1:] > after) & (run["run"][1:] > level)
    return float(np.sum(np.diff(run["t"])[k]))


# the truth table: 2 ms in each state; the cable stays in and its 5 V is switched, so the far side loses power at once
ms = 1e-3
TABLE = ([(0, 5), (4 * ms, 5), (4.001 * ms, 0), (8 * ms, 0)], [(0, 1)], [(0, 1), (2 * ms, 1), (2.001 * ms, 0), (6 * ms, 0), (6.001 * ms, 1)], 2.0, 2.0, 8 * ms)
table = stop("table", *TABLE)
reads = lambda x: "run" if x > G08_HI else ("stop" if x < G08_LO else "UNDEFINED")    # at the may-run AND gate: G08 p5
got = [reads(at(table, "run", t * ms)) for t in (1.9, 3.9, 5.9, 7.9)]
want = ["run", "stop", "stop", "stop"]
report(got == want, f"the four cases, simulated, RUN read at the may-run gate ({G08_HI} V and {G08_LO} V, G08 p5) (far side powered, stop wire high -> RUN): " + ", ".join(
    f"({p}, {w}) -> {g}" for (p, w), g in zip((("yes", "high"), ("yes", "low"), ("no", "low"), ("no", "high")), got))
    + ". Only powered-and-high runs: as check.py part 7 works out by hand. (In the last case the stop wire's driver has no supply in this model either; "
      "a stop wire fed from elsewhere is the \"5 V wire broken\" case below)")

# the stop wire driven low, far side still powered
T0 = 20e-6
t_gates = G14_TPD5 + T_ISO_MAX + NOR_TPD
wire_open = stop("wire", [(0, 5)], [(0, 1)], [(0, 1), (T0, 1), (T0 + 1e-10, 0)], 2.0, 2.0, 22e-6, step=2e-10)
t_run_rc = R_RUN * C_RUN * math.log(3.3 / G08_LO)          # RUN_NOR to RUN: the resistor charging RUN's capacitance down to the AND gate's low level
note(f"RUN_NOR to RUN: {R_RUN / 1e3:g}k (circuit.py) into the may-run gate's {G08_CI * 1e12:.0f} pF (typical, G08 p6) and {C_PG_TRACK * 1e12:.0f} pF for the PG pin and the track (ALLOWANCE: BK3 gives "
     f"PG no capacitance), down to the gate's {G08_LO} V (G08 p5): {R_RUN / 1e3:g}k x {C_RUN * 1e12:.0f} pF x ln(3.3 / {G08_LO}) = {t_run_rc * 1e9:.0f} ns more, in both lines below. PG's leakage, "
     f"{PG_LEAK * 1e6:.2f} uA typical (BK3 p4), drops {PG_LEAK * R_RUN * 1e3:.1f} mV across it")
t_low = first(wire_open, "run", G08_LO, after=T0, falling=True) - T0
t_low_nor = first(wire_open, "runnor", 1.65, after=T0, falling=True) - T0
t_low_hand = R_SER * C_IN * math.log(1 / G14F_LO) + t_gates + t_run_rc
report(close(t_low, t_low_hand, 0.1), f"stop wire DRIVEN low: the wire's end at the inverter falls through {R_SER / 1e3:g}k with the diode's {BAS_CAP * 1e12:.0f} pF (BAS p2) and the inverter's "
       f"{G14_CI * 1e12:.1f} pF (G14 p7), and reads low at {G14F_LO:.2f} of the supply; then the inverter's {G14_TPD5 * 1e9:.1f} ns, the isolator's {T_ISO_MAX * 1e9:.1f} ns and the NOR gate's "
       f"{NOR_TPD * 1e9:.1f} ns, then RUN_NOR to RUN {t_run_rc * 1e9:.0f} ns: by hand {t_low_hand * 1e9:.0f} ns; simulated RUN is under {G08_LO} V {t_low * 1e9:.0f} ns later (within 10 %; "
       f"RUN_NOR itself is half way down at {t_low_nor * 1e9:.0f} ns). The tracks' own capacitance on the stop wire is not in it")

# the cable pulled out while running: every corner of the isolator's "undetermined" band
T1 = 0.2 * ms
CORNERS = [(b, c) for b in ISO_UV for c in ISO_UV]
PULLED = lambda b, c: ([(0, 5)], [(0, 1), (T1, 1), (T1 + 1e-7, 0)], [(0, 1)], b, c, 8 * ms)
SLOW_T = 20 * ms
SLOW = lambda b, c: ([(0, 0), (SLOW_T, 5)], [(0, 1)], [(0, 0)], b, c, SLOW_T)
pulled = {(b, c): stop(f"pulled_{i}", *PULLED(b, c)) for i, (b, c) in enumerate(CORNERS)}
tau_wire = (R_PD + R_SER) * C_IN
t_first_hand = tau_wire * math.log(1 / G14F_LO) + t_gates + t_run_rc
fine = stop("pulled_edge", [(0, 5)], [(0, 1), (T0, 1), (T0 + 1e-10, 0)], [(0, 1)], 1.7, 1.7, 22e-6, step=2e-10)
t_first = first(fine, "run", G08_LO, after=T0, falling=True) - T0
report(close(t_first, t_first_hand, 0.15), f"CABLE PULLED OUT while running: the stop wire falls through {R_PD / 1e3:g}k + {R_SER / 1e3:g}k with {C_IN * 1e12:.1f} pF, and the inverter reads low "
       f"at {G14F_LO:.2f} of its supply: by hand {tau_wire * 1e9:.0f} ns x ln(1 / {G14F_LO:.2f}) + {t_gates * 1e9:.1f} ns + {t_run_rc * 1e9:.0f} ns (RUN_NOR to RUN) = {t_first_hand * 1e9:.0f} ns; "
       f"simulated RUN is under {G08_LO} V {t_first * 1e9:.0f} ns after the plug leaves (within 15 %). It was 4.0 us with the Zener's 225 pF on the wire")
r_far_all = 1 / (1 / R_FAR + 1 / R_BLEED)
tau_far = r_far_all * C_FAR
note(f"then the far side's {C_FAR * 1e6:.1f} uF runs down through its chips (taken as {R_FAR:.0f} ohm: ALLOWANCE) and the {R_BLEED / 1e3:g}k bleed resistor: {tau_far * 1e3:.1f} ms x ln(5 / 2.25) = "
     f"{tau_far * math.log(5 / 2.25) * 1e3:.1f} ms to {ISO_UV[1]} V and {tau_far * math.log(5 / ISO_UV[0]) * 1e3:.1f} ms to {ISO_UV[0]} V. Between the two the isolator's outputs are \"undetermined\" (ISO p29 note 1)")
settle = T1 + 20 * (tau_wire * math.log(1 / G14F_LO) + t_gates + 1e-6)
again = {k: high_time(r, after=settle) for k, r in pulled.items()}
report(max(again.values()) == 0,
       f"AFTER THE CABLE IS OUT, RUN MUST STAY LOW, at every corner of the band (channel B, the stop line, and channel C, \"far side lost\", each giving its default from {ISO_UV[0]} or from "
       f"{ISO_UV[1]} V): RUN is high again for " + ", ".join(f"{again[k] * 1e3:.2f}" for k in CORNERS) + " ms. \"Run\" now needs an output of the isolator held LOW, which it does only "
       "with power and with the inverter saying so")

# the cable's 5 V rising slowly, the stop wire held low
slow = {(b, c): stop(f"slow_{i}", *SLOW(b, c)) for i, (b, c) in enumerate(CORNERS)}
wrong = {k: high_time(r) for k, r in slow.items()}
report(max(wrong.values()) == 0,
       f"THE CABLE'S 5 V RISING SLOWLY (0 to 5 V in {SLOW_T * 1e3:.0f} ms) WITH THE STOP WIRE LOW: RUN must never be high. At the four corners it is high for "
       + ", ".join(f"{wrong[k] * 1e3:.2f}" for k in CORNERS) + " ms")
rise_ok = stop("slow_high", [(0, 0), (SLOW_T, 5), (SLOW_T + 2 * ms, 5)], [(0, 1)], [(0, 1)], 2.25, 2.25, SLOW_T + 2 * ms)
report(at(rise_ok, "run", SLOW_T + 1.9 * ms) > G08_HI, f"and it still runs when it should: the cable's 5 V rising with the stop wire HIGH ends with RUN over {G08_HI} V "
       f"(first there at {first(rise_ok, 'run', G08_HI) * 1e3:.1f} ms, when the far side has passed {ISO_UV[1]} V)")

# the planted cases: the circuit as it was until 2026-12-10, through the same runs. There RUN was the AND gate's own
# output and is read at half its swing, as before: at 0.8 V the old model's start-up state shows a 5 ns blip at t = 0.
old_pulled = {k: high_time(stop(f"old_pulled_{i}", *PULLED(*k), old=True), after=T1 + 20 * ((R_PD + OLD_R_SER) * C_IN_OLD * math.log(1 / ISO_LO) + T_ISO_MAX + G08_TPD), level=1.65) for i, k in enumerate(CORNERS)}
old_slow = {k: high_time(stop(f"old_slow_{i}", *SLOW(*k), old=True), level=1.65) for i, k in enumerate(CORNERS)}
old_tau = R_FAR * (C_FAR - 100e-9)                     # the far side then had one 100 nF fewer and no bleed resistor
old_again_hand, old_wrong_hand = old_tau * math.log(ISO_UV[1] / ISO_UV[0]), SLOW_T * (ISO_UV[1] - ISO_UV[0]) / 5
worst, worst_s = max(old_pulled, key=old_pulled.get), max(old_slow, key=old_slow.get)
report(close(old_pulled[worst], old_again_hand, 0.1) and close(old_slow[worst_s], old_wrong_hand, 0.05) and worst == worst_s == (2.25, 1.7)
       and sum(v_ > 0 for v_ in old_pulled.values()) == 1 and sum(v_ > 0 for v_ in old_slow.values()) == 1,
       f"THE CHECK CAN FAIL (planted): the gates of 2026-12-09 (RUN = stop line AND NOT \"far side lost\") through the same eight runs. With channel B at its default from {worst[0]} V and "
       f"channel C following down to {worst[1]} V, RUN reads \"run\" for {old_pulled[worst] * 1e3:.2f} ms after the cable is pulled (by hand {R_FAR:.0f} ohm x {(C_FAR - 100e-9) * 1e6:.1f} uF x "
       f"ln(2.25 / 1.7) = {old_again_hand * 1e3:.2f} ms, within 10 %; the far side has {C_FAR * 1e6:.1f} uF since the inverter's capacitor joined it) and for {old_slow[worst_s] * 1e3:.2f} ms "
       f"while the 5 V rises with the stop wire low (by hand {old_wrong_hand * 1e3:.2f} ms, within 5 %). This line passes when the model shows that fault")

# the 5 V wire broken, the stop wire held high from elsewhere; the chips taken to draw nothing
tau_b = C_FAR / (1 / R_SER + 1 / R_BLEED)                                 # the far side's capacitors running down to the level the stop wire can hold
LONG = 8 * tau_b
broken = stop("v5_broken", [(0, 5)], [(0, 1)], None, 1.7, 1.7, LONG, v5_wire=[(0, 1), (T1, 1), (T1 + 1e-7, 0)], wire_volts=[(0, RAIL_MOST)], chips=False)
rail_hand = RAIL_MOST * R_BLEED / (R_SER + R_BLEED)
rail_sim = at(broken, "v5f", 0.99 * LONG)
t_stop_hand = tau_b * math.log((5 - rail_hand) / (ISO_UV[0] - rail_hand))
t_stop = first(broken, "run", G08_LO, after=T1, falling=True) - T1
report(rail_sim < rail_hand < ISO_UV[0] and rail_sim > 0.7 * rail_hand and t_stop < t_stop_hand and high_time(broken, after=T1 + t_stop_hand) == 0,
       f"THE CABLE'S 5 V WIRE BROKEN, THE STOP WIRE HELD AT {RAIL_MOST} V, the chips taken to draw nothing: the stop wire feeds the far side through the diode. By hand the bleed resistor holds "
       f"the rail to {RAIL_MOST} x {R_BLEED / 1e3:g} / ({R_SER / 1e3:g} + {R_BLEED / 1e3:g}) = {rail_hand:.2f} V at most (the diode's own drop left out); simulated it ends at {rail_sim:.2f} V "
       f"(between 0.7 of that and it), under the {ISO_UV[0]} V below which the isolator gives its default. RUN goes low {t_stop * 1e3:.1f} ms after the wire breaks and stays low; by hand "
       f"no later than {tau_b * 1e3:.1f} ms x ln(({5} - {rail_hand:.2f}) / ({ISO_UV[0]} - {rail_hand:.2f})) = {t_stop_hand * 1e3:.1f} ms, the time the far side's {C_FAR * 1e6:.1f} uF needs to run down "
       f"to {ISO_UV[0]} V. UNTIL THEN THE BOARD RUNS ON THE STOP WIRE'S WORD ALONE (the wire does say run); CAN is dead from the first moment, which the FPGA's own time-out sees. "
       f"With the chips drawing their typical current it is about {1 / (1 / R_FAR + 1 / R_BLEED + 1 / R_SER) * C_FAR * math.log(5 / ISO_UV[1]) * 1e3:.0f} ms. Before the change this case was \"not worked out\"")

# 24 V on the stop wire by mistake
plug_with = stop("plug24_with5", [(0, RAIL_MOST)], [(0, 1)], None, 2.0, 2.0, 4 * ms, wire_volts=[(0, RAIL_MOST), (1 * ms, RAIL_MOST), (1.001 * ms, WRONG_PLUG)], chips=False, one_way=True)
plug_without = stop("plug24_no5", [(0, 0)], [(0, 1)], None, 2.0, 2.0, LONG, v5_wire=[(0, 0)], wire_volts=[(0, 0), (1 * ms, 0), (1.001 * ms, WRONG_PLUG)], chips=False)
alone_hand = WRONG_PLUG * R_BLEED / (R_SER + R_BLEED)
into_hand, bleed_hand = (WRONG_PLUG - RAIL_MOST) / R_SER, RAIL_MOST / R_BLEED
w_rail, w_pin = float(plug_with["v5f"].max()), float(plug_with["runf"].max())
n_rail, n_pin = float(plug_without["v5f"].max()), float(plug_without["runf"].max())
report(into_hand < bleed_hand and w_rail < RAIL_MOST + 0.01 and w_pin < G14_VI_MOST and n_rail < alone_hand < RAIL_LIMIT and n_rail > 0.8 * alone_hand and n_pin < G14_VI_MOST,
       f"{WRONG_PLUG:.0f} V ON THE STOP WIRE BY MISTAKE, the far side's chips taken to draw nothing. With the cable's 5 V present at {RAIL_MOST} V from a source that cannot take current back: "
       f"by hand the diode brings ({WRONG_PLUG:.0f} - {RAIL_MOST}) / {R_SER / 1e3:g}k = {into_hand * 1e3:.2f} mA at most and the bleed resistor takes {bleed_hand * 1e3:.2f} mA, so the rail cannot rise; "
       f"simulated it stays at {w_rail:.2f} V and the inverter's input reaches {w_pin:.2f} V. With the cable's 5 V absent: by hand the two resistors put "
       f"{WRONG_PLUG:.0f} x {R_BLEED / 1e3:g} / ({R_SER / 1e3:g} + {R_BLEED / 1e3:g}) = {alone_hand:.2f} V on the rail at most; simulated {n_rail:.2f} V (between 0.8 of that and it), the input "
       f"{n_pin:.2f} V. The chips survive {RAIL_LIMIT:.0f} V (ISO p6, CAN p4) and the input {G14_VI_MOST} V (G14 p5). In the second case the far side is powered from the stop wire and RUN reads "
       f"\"{reads(at(plug_without, 'run', 0.99 * LONG)).upper()}\": a wrong plug of this kind is survived, not detected")

# the stop wire's levels at the inverter, by hand
print("4. The stop wire's levels against the inverter's input, by hand")
lift = (G14_II + BAS_LEAK) * (R_PD + R_SER)
report(lift < G14_DOWN_LEAST[4.5] / 1.5, f"open wire: the inverter's input current ({G14_II * 1e6:.0f} uA at most, G14 p7) and the diode's leakage ({BAS_LEAK * 1e6:.0f} uA at most, at 25 V and 150 C: BAS p2) "
       f"through {(R_PD + R_SER) / 1e3:g}k lift RUN_F {lift * 1e3:.0f} mV: under the {G14_DOWN_LEAST[4.5]} V that still reads low on a 4.5 V supply (asked: 1.5 times under)")
highs = {vcc: vcc - G14_II * R_SER for vcc in G14_UP_MOST}
report(all(highs[vcc] > 1.1 * G14_UP_MOST[vcc] for vcc in highs),
       "HIGH LEVEL: nothing loads the wire below its supply any more (the Zener is gone; the diode conducts only above the far side's 5 V). A stop wire driven to the cable's 5 V reaches the "
       "inverter less " + f"{G14_II * R_SER * 1e3:.0f} mV: " + ", ".join(f"{highs[vcc]:.2f} V on a {vcc} V supply, where the inverter switches high at {G14_UP_MOST[vcc]} V at most" for vcc in highs)
       + ". Asked for: 10 % above, as before. A stop wire driven from 3.3 V logic would NOT surely read high")
vcc = 5.5
i_avail = (vcc - Z_1MA_MIN) / OLD_R_SER
v_est = Z_1MA_MIN - (1e-3 - i_avail) * Z_ZZT
report(not v_est > 1.1 * ISO_HI * vcc,
       f"THE CHECK CAN FAIL (planted): the Zener drawn until 2026-12-10 (BZX84C5V1) may be as low as {Z_1MA_MIN} V at 1 mA (ZEN p3). Through {OLD_R_SER / 1e3:.1f}k a {vcc} V stop wire could give it only "
       f"{i_avail * 1e3:.2f} mA at that voltage, where the datasheet promises nothing. Going down its {Z_ZZT:.0f} ohm slope at 1 mA: {v_est:.2f} V on RUN_F, against the {ISO_HI * vcc:.2f} V the "
       f"isolator needed to read high on a {vcc} V supply: not 10 % above. This line passes when the same comparison refuses the old part")

# ================================================================ the plot
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
ax = axes[0][0]
for lab, r in (("both resistors", both), ("one", one), ("none", none)):
    k = r["t"] < 4e-6
    ax.plot(r["t"][k] * 1e6, r["d2"][k], label=lab)
ax.axhline(V_DOM, color="grey", linestyle=":"); ax.axhline(V_REC, color="grey", linestyle=":")
ax.set_title("Voltage between the bus wires at the far end, weakest driver", fontsize=9); ax.set_xlabel("time, us"); ax.set_ylabel("V"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[0][1]
ax.plot(none["t"] * 1e6, none["d2"]); ax.axhline(V_REC, color="grey", linestyle=":")
ax.set_title("No end resistor: the bus takes many bit times to let go", fontsize=9); ax.set_xlabel("time, us"); ax.set_ylabel("V"); ax.grid(alpha=0.3)
for ax, r, title in ((axes[1][0], pulled[worst], "Cable pulled out, the corner that failed before the change"), (axes[1][1], slow[worst_s], "Cable's 5 V rising slowly, stop wire LOW, the same corner")):
    for n, lab in (("v5f", "far side 5 V"), ("runf", "stop wire at the inverter"), ("outb", "isolator's stop output (high = stop)"), ("run", "RUN")):
        ax.plot(r["t"] * 1e3, r[n], label=lab)
    ax.axhspan(ISO_UV[0], ISO_UV[1], color="red", alpha=0.1)
    ax.set_title(title, fontsize=9); ax.set_xlabel("time, ms"); ax.set_ylabel("V"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(HERE / "can.png", dpi=110)
print("      plot: can.png")
sys.exit(0 if ok else 1)
