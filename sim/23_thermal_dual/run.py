#!/usr/bin/env python3
"""Lesson 23: the heat of the whole two-channel board, both channels at once.

Lesson 06 (and its dual.py) follows ONE MOSFET to a frame that is simply taken to be at 50 C. This lesson asks what
lesson 06 could not: when twelve MOSFETs, six shunts, two gate drivers, three regulators, the clamp control and the copper all
heat ONE board, where does the heat go, how hot does the board itself get, and what must be bolted to it?

Words. The JUNCTION is the working silicon inside a MOSFET; its temperature is what is limited (175 C by the
datasheet, 125 C by our own rule). A THERMAL RESISTANCE, in C/W, says how many degrees a path warms for each watt
pushed through it. A HEAT STORE (J/C) is how many joules warm a thing by one degree; it sets how long warming takes.
The TAB is the MOSFET's metal back, soldered to the board. An ISLAND is the patch of copper on the board's back
under one MOSFET, joined to the tab by 90 small plated holes (VIAS). A HEATSINK is a block of metal pressed on the
board's back through a soft insulating PAD; SINK-TO-AIR is the resistance from that metal to the air round it.
BARE means no heatsink and no fan: the board loses heat only to still air from its two faces.

What is in it:
  0. The board's own figures, read from its files when this runs.
  1. The heat of every part at lesson 15's operating points (30, 60, 70 A, and with field-weakening current
     added), both channels turning. Each MOSFET figure by a formula AND by laying one PWM period out in 1 ns steps
     at 360 angles of a turn (tolerance 0.5 %).
  2. The gate driver's own heat (TI's equations 26 to 28) against its limits; the regulators (lesson 17's sums);
     the shunts, copper and bus capacitors.
  3. WITH A HEATSINK: a network of 38 nodes (12 MOSFETs x 3, the sink, the air), stepped through time with numpy,
     against a hand calculation of where it settles (0.1 %), with the on-resistance following temperature (0.5 %).
  4. BARE: the board as a sheet of copper losing heat to still air, solved on a 1 mm grid. The solver is first
     checked against two cases with exact answers (1 %, 2 %) and its time-stepping against a third (1 %).
  5. How long 70 A may last starting from 60 C: hand formula against the stepped network (5 %).
  6. The current both channels hold together for as long as wanted, for a range of sink-to-air resistances.
  7. What the layout and the mechanical design must achieve, as numbers.

Lines are PASS, FAIL or OPEN. OPEN is a shortfall that is measured and written down, which this script cannot
settle: it is never printed as a pass and it does not fail the run. README.md has each, and what is not covered.
"""
import math
import pathlib
import re
import sys

sys.dont_write_bytecode = True

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.sparse import diags, identity
from scipy.sparse.linalg import splu

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent

# ---- MOSFET: Infineon IPB027N10N5, Final Data Sheet Rev. 2.4, 2017-07-11 (docs/datasheets/ipb027n10n5.pdf)
FET = "IPB027N10N5"
R_ON_25 = 2.7e-3  # ohm at most, 10 V on the gate, 100 A                                 [p4, table 4]
THETA_JC = 0.6  # C/W junction to case, at most (typical 0.4)                            [p3, table 3]
THETA_JA_6CM2 = 40.0  # C/W junction to still air, on 6 cm2 of 70 um copper, board upright  [p3, table 3, note 3]
T_J_MAX = 175.0  # C                                                                      [p3, table 2]
Q_G_TYP, Q_G_MAX = 112e-9, 139e-9  # C, total gate charge, 0 to 10 V                     [p4, table 6]
Q_SW_TYP, Q_GD_TYP, Q_GD_MAX = 36e-9, 23e-9, 34e-9  # C                                  [p4, table 6]
Q_SW = Q_SW_TYP + (Q_GD_MAX - Q_GD_TYP)  # 47 nC: as sim/06_heat_path/dual.py            [no reference for the sum, design decision]
Q_RR, Q_OSS = 332e-9, 189e-9  # C at most: the diode's stored charge; the output charge  [p5 table 7; p4 table 6]
V_DIODE = 1.2  # V at most across the body diode, 100 A, 25 C (typical 0.92)             [p5, table 7]
# On-resistance against temperature: the "max" line of diagram 9, p8, as sim/06_heat_path/run.py read it off the
# drawn page (2.70, 3.47, 4.45, 5.04, 5.69 mOhm). Reading with a ruler, not data from Infineon.
R_ON_CURVE = ((25.0, 1.0), (75.0, 1.29), (125.0, 1.65), (150.0, 1.87), (175.0, 2.11))
R_ON_HOT = 1.65  # the factor at 125 C, our limit
# ---- Gate driver: TI DRV8353RS, SLVSDY6A (docs/datasheets/drv8353.pdf)
I_GATE_RESET = (1.0, 2.0)  # A on, off: IDRIVEP_x and IDRIVEN_x after reset              [p60 table 15, p61 table 16]
I_GATE_CFG = (0.55, 0.1)  # A: what fpga/dual/rtl/drv8353_cfg.v writes (W3 = 0x380, W4 = 0x380)
I_VM_TYP, I_VM_MAX = 8.5e-3, 13e-3  # A the driver draws for itself at 48 V              [p12, IVM]
I_GATE_AVG_MAX = 25e-3  # A average, each of the charge pump and the low-side regulator   [p11, IGATE_HS, IGATE_LS]
DRV_PSI_JB = 7.1  # C/W junction to board, the 48-pin RGZ package ("DRV835xR")            [p11, 7.4: psi-JB]
DRV_THETA_JA = 24.7  # C/W junction to air on TI's test board, the same column            [p11, 7.4]
DRV_TJ_MAX, DRV_WARN_MIN, DRV_SHUT_MIN = 150.0, 130.0, 150.0  # C: operating limit; warning and shutdown, earliest   [p11 TJ; p16 TOTW, TOTSD]
# ---- Shunt: Bourns CSS2H-2512, REV. 01/26 (docs/datasheets/bourns_css2h-2512.pdf)
SHUNT_RATED = 6.0  # W for the 0.5 mOhm part, its terminals at 70 C                       [p1, "Power Rating @70 C", note 1]
# External pack fuse losses are outside the board, see sim/24.
# TI p12 lists VDRAIN as a separate operating current, not explicit in
# equations 26-28. Count the maximum as extra dissipation conservatively.
I_DRAIN = 4e-3
I_GS = 3 * 12. / 99000  # three high-side pull-downs at 100% duty (lesson 26)
# ---- TDK B40910, lesson 09 dual, aligned counter stress comparison.
# 3.2 A at 100 kHz times engineering factor 0.8, equal sharing only.
CAP_ESR, CAP_RATED_A = 22e-3, 2.56
CAP_A_PER_A = 2.54 / 30.0  # aligned, no lead assistance
# ---- Regulators: lesson 17's figures (sim/17_supplies/run.py: the lines "ETA12, ETA5, ETA33" and "THETA12")
ETA12, ETA5, ETA33 = 0.91, 0.95, 0.95  # read by eye there from TI's curves
REG_RISE_WORST = 32.0  # C the hottest regulator (12 V) runs above the air round it at the worst load (lesson 17, part 9)
REG_TJ_MAX = 150.0
ENC_NORMAL = 0.05  # A each encoder draws: circuit.py's guess, as lesson 17
# Rev A Q filled metal at 100 C. Worst upper and wire path of one
# phase is 1.628 mOhm (M1 C). Round up. The shunt is added separately.
R_PHASE_COPPER = 1.65e-3
# Q battery supply + return at equal currents, (.439 + .441) mOhm
# rounded up. Excludes post contact and pack wiring. See fields/TRIALS.md.
R_ENTRY_COPPER = .90e-3
# ---- The path under a MOSFET, as sim/06_heat_path. NO DATASHEET OR MEASUREMENT behind any of these.
K_COPPER = 390.0  # W/m/K                                                                 [physical constant]
N_VIAS, VIA_DRILL, PLATING, BOARD_THICK = 90, 0.3e-3, 25e-6, 1.6e-3  # the first two as laid out (dual.py measures them); plating ASSUMED
PAD_THICK, PAD_K = 0.5e-3, 3.0  # m, W/m/K: the soft insulating pad                       [assumed, typical]
ISLAND = 12e-3 * 13.5e-3  # m2 of back copper counted against the pad for one MOSFET      [no reference, design decision, as lesson 06]
HEAT_PER_VOLUME = 2.0e6  # J/m3/C, package and glass-epoxy                                [assumed, as lesson 06]
COPPER_HEAT = 3.45e6  # J/m3/C                                                            [physical constant]
ALUMINIUM_HEAT = 2.43e6  # J/m3/C: 900 J/kg/C x 2700 kg/m3                                [physical constant]
C_PACKAGE = 10.06e-3 * 8.98e-3 * 4.44e-3 * HEAT_PER_VOLUME  # J/C, the D2PAK's body       [FET p10]
C_BOARD_TAB = 9.40e-3 * 10.80e-3 * 1.6e-3 * HEAT_PER_VOLUME  # J/C, the board under a tab [FET p10]
# ---- This lesson's own assumptions. NOTHING specifies a heatsink, a fan or the air: these are stated, not known.
T_AIR = 40.0  # C, the air round the board (inside a robot on a warm day)                 [assumed]
T_J_LIMIT = 125.0  # C, our own limit                                                     [design decision, as lesson 06]
T_SOAK = 60.0  # C: where a burst starts, everything at this temperature                  [the task's figure]
SINK_RANGE = (0.1, 0.25, 0.5, 1.0, 2.0)  # C/W sink to air: a fan-blown finned block ... a plain plate in still air   [range, no part chosen]
SINK_PLATE = 5e-3  # m: the example sink's thickness, a plate the size of the board       [assumed, for the heat store only]
H_AIR = (6.0, 10.0, 14.0)  # W/m2/C from a face to still air, convection and radiation together   [assumed, typical range]
COVER = (0.5, 0.7, 1.0)  # the share of each copper layer that is unbroken copper         [assumed range]
OTHER_SPREAD = True  # the other parts' heat goes into the sink (or board) as well: nothing else takes it away
# ---- The operating points: sim/15_limits/README.md. (name, amplitude in the winding, torque current)
I_FW = 30.0  # A of field-weakening current, the figure lesson 15 calls safe with its motor
POINTS = (("30 A", 30.0, 30.0), ("60 A", 60.0, 60.0), ("70 A", 70.0, 70.0),
          ("30 A + 30 A field weakening", math.hypot(30.0, I_FW), 30.0), ("60 A + 30 A field weakening", math.hypot(60.0, I_FW), 60.0),
          ("70 A in all, 30 A of it field weakening", 70.0, math.sqrt(70.0**2 - I_FW**2)))
BATTERY_PER_PHASE_A = 47.0 / 60.0  # battery amps a channel takes at its corner speed, per amp of torque current (lesson 15: 47 A at 60 A)
# ---- Tolerances
TOL_SUM, TOL_STEADY, TOL_FOLLOW, TOL_TIME = 0.005, 0.001, 0.005, 0.02
TOL_FIELD_EXACT, TOL_FIELD_FIN = 0.01, 0.02

ok, opens = True, []


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def still_open(text):
    opens.append(text)
    print(f"  OPEN  {text}")


def note(text):
    print(f"        {text}")


def check(name, sim, hand, tolerance, unit):
    err = abs(sim - hand) / abs(hand)
    report(err < tolerance, f"{name:66s} sim {sim:9.3f}  hand {hand:9.3f} {unit:4s} diff {err:6.2%}  (tolerance {tolerance:.1%})")


# ================================================================ 0. the board's own figures
print("Lesson 23: the heat of the whole two-channel board")
print("0. What the board is, read from its files")
sys.path.insert(0, str(ROOT / "board" / "channel"))
sys.path.insert(0, str(ROOT / "board" / "dual"))
try:
    import circuit  # noqa: E402   (board/dual/circuit.py)

    fets = [ref for group, ref, _, value, _, _, _, _ in circuit.PARTS if value == FET and group.startswith("power")]
    shunts = [value for _, _, _, value, _, _, _, n_ in circuit.PARTS if n_.startswith("shunt ")]
    drivers = [pins for _, _, _, value, _, pins, _, n_ in circuit.PARTS if n_.startswith("gate driver")]
    bulk = [1 for _, _, _, value, _, _, _, n_ in circuit.PARTS if n_.startswith("bulk capacitor") or n_=="CVM2"]
    fuse = [p for p in circuit.PARTS if p[2] == "Device:Fuse"]
    aux12 = .001 * sum(count * ma for _,count,ma,_ in circuit.LOADS["+12V"])
    clamp_fets = [p for p in circuit.PARTS if p[0]=="brake" and p[3]==FET]
    R_SHUNT = float(re.search(r"\s([\d.]+)m\s", shunts[0]).group(1)) * 1e-3
    V_BUS, V_TRIP = circuit.ENTRY["battery_V"], circuit.ENTRY["bus_trip_V"]
    single_supply = all(d["5"]==d["6"]=="VBUS" and d["43"]=="+12V" for d in drivers)
    load33 = sum(n * each for _, n, each, _ in circuit.LOADS["+3V3"]) * 1e-3
    module5 = next(n * each for what, n, each, _ in circuit.LOADS["+5V"] if "module" in what) * 1e-3
    enc_limit, enc_ports = next((each * 1e-3, n) for what, n, each, _ in circuit.LOADS["+5V"] if what == "TPS2553")
    report(len(fets) == 12 and len(shunts) == 6 and len(drivers) == 2 and len(bulk) == 14 and not fuse and len(clamp_fets)==4 and circuit.ENTRY["fuse_part"]=="10NH1GBAT80B",
           f"circuit.py: {len(fets)} MOSFETs {FET}, {len(shunts)} shunts of {R_SHUNT * 1e3:.1f} mOhm, {len(drivers)} gate drivers, {len(bulk)} bus capacitors, external pack fuse, {len(clamp_fets)} clamp devices off; battery {V_BUS} V, trip {V_TRIP} V")
    report(single_supply, "circuit.py: each gate driver's VM and VDRAIN on VBUS, unused buck VIN on +12V: TI's 'single supply' arrangement, the hot one (DRV p70). Part 2 works out what that costs")
except Exception as e:  # another agent may be part-way through an edit
    report(False, f"board/dual/circuit.py could not be read ({type(e).__name__}: {e}); the figures below are this script's copies of 2026-12-10, NOT what is drawn")
    aux12 = .0265
    R_SHUNT, V_BUS, V_TRIP, load33, module5, enc_limit, enc_ports = 0.5e-3, 50.4, 60.3, 0.18, 0.2, 0.61, 2

top = (ROOT / "fpga" / "dual" / "rtl" / "dual_top.v").read_text()
m_half, m_dead, m_clk = (re.search(p, top) for p in (r"parameter HALF = (\d+)", r"parameter DEAD = (\d+)", r"clk is taken as (\d+) MHz"))
if m_half and m_dead and m_clk:
    CLOCK = float(m_clk.group(1)) * 1e6
    F_PWM, T_DEAD = CLOCK / (2 * int(m_half.group(1))), int(m_dead.group(1)) / CLOCK
    report(abs(F_PWM - 20e3) < 1 and abs(T_DEAD - 2889e-9) < 1e-9, f"dual_top.v: PWM {F_PWM / 1e3:.1f} kHz, dead time {T_DEAD * 1e9:.0f} ns")
else:
    F_PWM, T_DEAD = 20e3, 15 / 36e6
    report(False, "dual_top.v no longer gives HALF, DEAD and the clock where this script looks; 20 kHz and 417 ns are taken")
sys.path.insert(0, str(ROOT / "fpga/dual"))
from driver_settings import read_words
driver_words = read_words()
writes_driver = driver_words[1:3] == (0x380, 0x380)
I_GATE = I_GATE_CFG if writes_driver else I_GATE_RESET
I_GATE_OTHER = I_GATE_RESET if writes_driver else I_GATE_CFG
if writes_driver:
    note(f"dual_top.v now uses drv8353_cfg.v: the gate drive is taken as what that writes, {I_GATE[0]} A on and {I_GATE[1]} A off. CHECK the words it writes if they have changed.")
else:
    note(f"dual_top.v still holds the gate drivers' chip selects high: they run on their reset values, {I_GATE[0]:.0f} A on and {I_GATE[1]:.0f} A off (DRV p60, p61).")
    note(f"fpga/dual/rtl/drv8353_cfg.v exists and would set {I_GATE_OTHER[0]} A and {I_GATE_OTHER[1]} A; it is not joined up. EVERY table below is given for both.")
try:
    R_MOTOR = float(re.search(r"^R_MOTOR, .* = ([\d.]+),", (ROOT / "sim" / "15_limits" / "run.py").read_text(), re.M).group(1))
except Exception:
    R_MOTOR = 0.039
    report(False, "sim/15_limits/run.py no longer gives R_MOTOR where this script looks; 39 mOhm is taken")
try:
    _argv, sys.argv = sys.argv, sys.argv[:1]
    import layout as L  # noqa: E402   (board/dual/layout.py: its constants; it writes nothing when imported)

    sys.argv = _argv
    BOARD_W, BOARD_H, STACK = L.W * 1e-3, L.H * 1e-3, dict(L.STACK)
    FET_XY = [(L.TILE_X[n] + u, y) for n in (1, 2) for u in L.COLUMN_U.values() for y in (L.Y_HIGH, L.Y_LOW)]
    SHUNT_XY = [(L.TILE_X[n] + u, L.Y_SHUNT) for n in (1, 2) for u in L.COLUMN_U.values()]
    DRIVER_XY = [(L.TILE_X[n] + L.DRIVER_U, L.DRIVER_V) for n in (1, 2)]
    CAP_XY = [(L.TILE_X[n] + u, L.Y_BULK) for n in (1, 2) for u in L.BULK_U]
    ENTRY_XY = [(L.SEAM_X + 9., 33.)]
    LOGIC_XY = [(L.LEFT / 2, 30.0), (L.MODULE[0], L.MODULE[1])]  # the supplies' strip; the module
    report(abs(BOARD_W - 0.300) < 1e-6 and abs(BOARD_H - 0.146) < 1e-6 and abs(sum(STACK.values()) - 210e-6) < 1e-9,
           f"layout.py: the board is {BOARD_W * 1e3:.0f} x {BOARD_H * 1e3:.0f} mm, copper {' + '.join(f'{t * 1e6:.0f}' for t in STACK.values())} um = {sum(STACK.values()) * 1e6:.0f} um on four layers")
except Exception as e:
    sys.argv = sys.argv[:1]
    report(False, f"board/dual/layout.py could not be read ({type(e).__name__}: {e}); the bare-board part uses this script's copy of 2026-12-10")
    BOARD_W, BOARD_H, STACK = 0.300, 0.146, {"F.Cu": 70e-6, "In1.Cu": 35e-6, "In2.Cu": 35e-6, "B.Cu": 70e-6}
    FET_XY = [(x0 + u, y) for x0 in (22.0, 114.0) for u in (6.5, 18.5, 30.5) for y in (50.75, 34.0)]
    SHUNT_XY = [(x0 + u, 20.0) for x0 in (22.0, 114.0) for u in (6.5, 18.5, 30.5)]
    DRIVER_XY, CAP_XY = [(x0 + 51.5, 34.0) for x0 in (22.0, 114.0)], [(x0 + 6.45 + 10.9 * i, 70.3) for x0 in (22.0, 114.0) for i in range(6)]
    ENTRY_XY, LOGIC_XY = [(98.0, 17.8)], [(11.0, 30.0), (103.0, 93.0)]
note("No heatsink, fan, frame or air temperature is specified anywhere in board/ or sim/. Everything about them below is a stated assumption or a range.")


# ================================================================ 1. the heat in a MOSFET
def r_on_factor(t_j):
    pts = R_ON_CURVE
    for (t0, f0), (t1, f1) in zip(pts, pts[1:]):
        if t_j <= t1 or (t1, f1) == pts[-1]:
            return f0 + (f1 - f0) * (t_j - t0) / (t1 - t0)


DEAD_SHARE = 2 * T_DEAD * F_PWM  # the share of each period a diode conducts: two dead times


def fet_parts(amps, gate, v_bus=None):
    """(a, b): watts in one MOSFET with the motor turning are a x (on-resistance factor) + b. A sine wave of this
    amplitude; each MOSFET of a pair is the hard-switched one for half the turn, so each takes half the pair's heat.
    a: conduction. b: the two edges (half of V x I for the time the gate takes: Qsw / gate current), the charges
    V x (Qrr + Qoss) once a period, and the diode through the dead times."""
    v_bus = V_BUS if v_bus is None else v_bus
    mean = 2 * amps / math.pi  # the average size of a sine wave
    a = (amps**2 / 2) * R_ON_25 * (1 - DEAD_SHARE) / 2
    b = (0.5 * v_bus * mean * (Q_SW / gate[0] + Q_SW / gate[1]) * F_PWM + v_bus * (Q_RR + Q_OSS) * F_PWM + V_DIODE * mean * DEAD_SHARE) / 2
    return a, b


def fet_turning(amps, gate, factor=R_ON_HOT, v_bus=None):
    a, b = fet_parts(amps, gate, v_bus)
    return a * factor + b


def still_share(amps):
    """Held still, one winding carrying it all: the share of each period that winding's node is high (dual.py)."""
    return min(1.0, 0.5 + 0.75 * amps * (R_MOTOR + R_SHUNT + R_ON_25 * R_ON_HOT) / V_BUS)


def fet_still(amps, share, gate, factor=R_ON_HOT):
    """(hard-switched MOSFET, its partner), watts: a steady current, the hard one conducting `share` of each period."""
    hard = amps**2 * R_ON_25 * factor * share + 0.5 * V_BUS * amps * (Q_SW / gate[0] + Q_SW / gate[1]) * F_PWM + V_BUS * (Q_RR + Q_OSS) * F_PWM
    partner = amps**2 * R_ON_25 * factor * max(0.0, 1 - share - DEAD_SHARE) + V_DIODE * amps * min(DEAD_SHARE, 1 - share)
    return hard, partner


def period_sum(amps, node_high, gate, factor, step=1e-9):
    """The 'simulation' of part 1: one PWM period in 1 ns steps as the FPGA's dead-time rule makes it, current OUT of
    the pair (amps >= 0). Returns (high side, low side) watts averaged over the period. The high side is switched on
    T_DEAD after its command; with current flowing out the node is low through both dead times (the low side's diode
    carries it), so for the node to be high `node_high` of the period the high side conducts exactly that long."""
    period = 1 / F_PWM
    t = np.arange(0.0, period, step) + step / 2
    on_from, on_to = T_DEAD, T_DEAD + node_high * period
    high_on = (t >= on_from) & (t < on_to)
    low_on = (t >= on_to + T_DEAD) | (t < 0)  # the low side comes on one dead time after the high side goes off ...
    diode = ~high_on & ~low_on  # ... and the diode has the rest: the two dead times
    r = R_ON_25 * factor
    p_high = np.where(high_on, amps**2 * r, 0.0)
    p_low = np.where(low_on, amps**2 * r, 0.0) + np.where(diode, V_DIODE * amps, 0.0)
    t_on, t_off = Q_SW / gate[0], Q_SW / gate[1]
    p_high = p_high + np.where((t >= on_from) & (t < on_from + t_on), 0.5 * V_BUS * amps, 0.0) + np.where((t >= on_to - t_off) & (t < on_to), 0.5 * V_BUS * amps, 0.0)
    return (p_high.sum() * step + V_BUS * (Q_RR + Q_OSS)) * F_PWM, p_low.sum() * step * F_PWM


def cycle_sum(amps, gate, factor, modulation=0.9, lag=math.radians(25), n=360):
    """One MOSFET (the high side) over one electrical turn: at each of n angles the winding's current is a steady
    amps x sin(angle - lag) and the node is high for 0.5 + 0.5 x modulation x sin(angle) of the period."""
    total = 0.0
    for k in range(n):
        angle = 2 * math.pi * (k + 0.5) / n
        i, node = amps * math.sin(angle - lag), 0.5 + 0.5 * modulation * math.sin(angle)
        if i >= 0:
            total += period_sum(i, node - DEAD_SHARE / 2, gate, factor)[0]
        else:  # current into the pair: the high side is the partner, and by symmetry it is the 'low side' of the mirror case
            total += period_sum(-i, 1 - node - DEAD_SHARE / 2, gate, factor)[1]
    return total / n


print(f"1. Heat in one MOSFET, motor turning, {V_BUS} V, {F_PWM / 1e3:.0f} kHz, on-resistance at its 125 C value ({R_ON_25 * R_ON_HOT * 1e3:.2f} mOhm)")
for label, gate in ((f"gate drive {I_GATE[0]:g} A on / {I_GATE[1]:g} A off (as it is)", I_GATE), (f"gate drive {I_GATE_OTHER[0]:g} / {I_GATE_OTHER[1]:g} A (the other setting)", I_GATE_OTHER)):
    for amps in (30.0, 70.0):
        check(f"{amps:.0f} A, {label}", cycle_sum(amps, gate, R_ON_HOT), fet_turning(amps, gate), TOL_SUM, "W")
hand_60 = (60**2 / 2 * 2.7e-3 * 1.65 * (1 - 2 * 2889e-9 * 20e3) + 0.5 * 50.4 * (2 * 60 / math.pi) * (47e-9 / 1 + 47e-9 / 2) * 20e3 + 50.4 * 521e-9 * 20e3 + 1.2 * (2 * 60 / math.pi) * 2 * 2889e-9 * 20e3) / 2
if I_GATE == I_GATE_RESET and abs(V_BUS - 50.4) < 1e-9:
    report(abs(fet_turning(60.0, I_GATE) - hand_60) < 0.01, f"60 A typed out in full: (1800 x 4.455 mOhm x 0.983 + 0.5 x 50.4 x 38.2 x 70.5 nC x 20 kHz + 50.4 x 521 nC x 20 kHz + 1.2 x 38.2 x 0.0167) / 2 = {hand_60:.2f} W; the function gives {fet_turning(60.0, I_GATE):.2f}")
note("What these test: the sums (a share, a dead time counted twice, 'each takes half'). Both sides use the same datasheet figures: a wrong figure passes.")
print("   One MOSFET, by cause (W):   conduction   edges   charges   diode   total  | all twelve")
for name, amps, _ in POINTS:
    for tag, gate in (("as is ", I_GATE), ("other ", I_GATE_OTHER)):
        mean = 2 * amps / math.pi
        cond = amps**2 / 2 * R_ON_25 * R_ON_HOT * (1 - DEAD_SHARE) / 2
        edge = 0.5 * V_BUS * mean * (Q_SW / gate[0] + Q_SW / gate[1]) * F_PWM / 2
        chg, dio = V_BUS * (Q_RR + Q_OSS) * F_PWM / 2, V_DIODE * mean * DEAD_SHARE / 2
        note(f"{name:40s} {tag} {gate[0]:.1f} and {gate[1]:.1f} A  {cond:6.2f}  {edge:6.2f}  {chg:6.2f}  {dio:6.2f}  {cond + edge + chg + dio:6.2f}  | {12 * (cond + edge + chg + dio):6.1f}")

# ================================================================ 2. everything else that makes heat
print("2. The other parts' heat")
i_gate_avg_typ, i_gate_avg_max = 3 * Q_G_TYP * F_PWM, 3 * Q_G_MAX * F_PWM  # DRV p68 eq. 11, "sinusoidal": three MOSFETs each side switching


def driver_heat(v, i_avg, i_vm):
    """TI's equations 26, 27, 28 (DRV p70), VM = VDRAIN = v, the buck unused (its RT/SD pin is on ground)."""
    return i_avg * (v + v) + i_avg * v + (i_vm + I_DRAIN + 2*I_GS) * v


P_DRV, P_DRV_TYP, P_DRV_TRIP = driver_heat(V_BUS, i_gate_avg_max, I_VM_MAX), driver_heat(V_BUS, i_gate_avg_typ, I_VM_TYP), driver_heat(V_TRIP, i_gate_avg_max, I_VM_MAX)
hand_drv = 3 * 139e-9 * 20e3 * 3 * 50.4 + (13e-3+4e-3+6*12./99000) * 50.4
report(abs(P_DRV - hand_drv) < 1e-6 and (abs(hand_drv - 2.1545) < 0.002 or abs(V_BUS - 50.4) > 1e-9),
       f"one gate driver at {V_BUS} V: gate current 3 x {Q_G_MAX * 1e9:.0f} nC x {F_PWM / 1e3:.0f} kHz = {i_gate_avg_max * 1e3:.2f} mA each side; charge pump {i_gate_avg_max * 2 * V_BUS:.2f} W + low-side regulator "
       f"{i_gate_avg_max * V_BUS:.2f} W + VM, VDRAIN and gate pull-down budget {(I_VM_MAX+I_DRAIN+2*I_GS) * V_BUS:.2f} W = {P_DRV:.2f} W (typical figures: {P_DRV_TYP:.2f} W; at the {V_TRIP} V trip: {P_DRV_TRIP:.2f} W)")
report(i_gate_avg_max + 3*12.5/99000 < I_GATE_AVG_MAX, f"gate current {i_gate_avg_max * 1e3:.2f} mA is under the {I_GATE_AVG_MAX * 1e3:.0f} mA each supply can give (DRV p11): {i_gate_avg_max / I_GATE_AVG_MAX:.0%} of it")
note(f"This does not depend on the motor's current, only on switching: {2 * P_DRV:.1f} W from the two drivers whenever the bridges run. On 12 V instead of the battery (TI's 'dual supply', p76)")
note(f"the same sums give {driver_heat(0, 0, 0) + i_gate_avg_max * (12 + V_BUS) + i_gate_avg_max * 12 + I_VM_MAX * 12 + I_DRAIN * V_BUS + I_GS * (V_BUS + 12):.2f} W each. The board does not do this: VM is on VBUS (part 0).")
drv_board_limit, drv_board_warn = DRV_TJ_MAX - P_DRV_TRIP * DRV_PSI_JB, DRV_WARN_MIN - P_DRV_TRIP * DRV_PSI_JB
note(f"Its junction runs {P_DRV * DRV_PSI_JB:.0f} C over the board under it ({DRV_PSI_JB} C/W, p11; {P_DRV_TRIP * DRV_PSI_JB:.0f} C at the trip voltage). So the board under a driver must stay under "
     f"{drv_board_limit:.0f} C for its {DRV_TJ_MAX:.0f} C limit, and under {drv_board_warn:.0f} C to be sure its own warning ({DRV_WARN_MIN:.0f} C at the earliest, p16) stays quiet.")
note(f"On TI's test board in open air ({DRV_THETA_JA} C/W) it would be {P_DRV * DRV_THETA_JA:.0f} C over the air by itself. Our board is warmed by the MOSFETs as well: parts 3 and 4.")

i5_normal = enc_ports * ENC_NORMAL + module5 + load33 * 3.3 / ETA33 / 5.0
i5_worst = enc_ports * enc_limit + module5 + load33 * 3.3 / ETA33 / 5.0
P_LOGIC, P_LOGIC_WORST = i5_normal * 5.0 / ETA5 / ETA12, i5_worst * 5.0 / ETA5 / ETA12
P_LOGIC += aux12 * 12. / ETA12
P_LOGIC_WORST += aux12 * 12. / ETA12
hand_logic = .0265 * 12 / .91 + (2 * 0.05 + 0.2 + 0.18 * 3.3 / 0.95 / 5.0) * 5.0 / 0.95 / 0.91
report(abs(P_LOGIC - hand_logic) / hand_logic < 0.05, f"regulators with auxiliary budget {aux12*1e3:.1f} mA x 12 V / {ETA12} + ({enc_ports} x {ENC_NORMAL} + {module5} + {load33:.3f} x 3.3 / {ETA33} / 5) A x 5 V / {ETA5} / {ETA12} = {P_LOGIC:.2f} W "
       f"(by hand with lesson 17's round figures {hand_logic:.2f} W, within 5 %). All of it is counted as heat on the board; with both encoder cables shorted it is {P_LOGIC_WORST:.1f} W")
reg_board_limit = REG_TJ_MAX - REG_RISE_WORST
note(f"Lesson 17: the 12 V regulator's junction runs {REG_RISE_WORST:.0f} C over its surroundings at the worst load. So the board there must stay under {reg_board_limit:.0f} C for its {REG_TJ_MAX:.0f} C limit.")


def others(amps, torque_amps, n_channels=2):
    """Watts from everything but the MOSFETs, both channels turning at this current: a dict by cause."""
    i_batt = BATTERY_PER_PHASE_A * torque_amps  # one channel's battery current, at its corner speed (the most it takes)
    return {
        "shunts": n_channels * 3 * amps**2 / 2 * R_SHUNT,
        "phase copper": n_channels * 3 * amps**2 / 2 * R_PHASE_COPPER,
        "battery copper": (n_channels * i_batt) ** 2 * R_ENTRY_COPPER,
        "bus capacitors": n_channels * 6 * (CAP_A_PER_A * amps) ** 2 * CAP_ESR,
        "gate drivers": n_channels * P_DRV,
        "regulators and logic": P_LOGIC,
    }


hand_others_60 = 6 * 1800 * 0.5e-3 + 6 * 1800 * 1.65e-3 + 94**2 * 0.90e-3 + 12 * 5.08**2 * 0.022 + 2 * hand_drv + P_LOGIC
report(abs(sum(others(60.0, 60.0).values()) - hand_others_60) < 0.05, f"both channels at 60 A, everything but the MOSFETs, typed out: 5.4 (shunts) + 17.8 (phase copper) + 8.0 (battery copper) + 6.8 (capacitors) "
       f"+ {2 * hand_drv:.1f} (drivers) + {P_LOGIC:.1f} (logic) = {hand_others_60:.1f} W; the function gives {sum(others(60.0, 60.0).values()):.1f}")
print("   The whole board, both channels turning (W):   MOSFETs  shunts  phase Cu  batt Cu  caps  drivers  logic | total")
TOTALS = {}
for name, amps, torque in POINTS:
    for tag, gate in (("as is", I_GATE), ("other", I_GATE_OTHER)):
        o = others(amps, torque)
        f12 = 12 * fet_turning(amps, gate)
        TOTALS[name, tag] = (f12, o)
        note(f"{name:40s} {tag} {f12:7.1f} {o['shunts']:6.1f} {o['phase copper']:8.1f} {o['battery copper']:8.1f} {o['bus capacitors']:5.1f} {o['gate drivers']:7.1f} {o['regulators and logic']:6.1f} | {f12 + sum(o.values()):6.1f}")
note("Field weakening adds heat through the winding's current alone: 30 A beside 30 A is 42.4 A in the winding, beside 60 A it is 67.1 A. The battery current follows the torque current.")
i_cap_limit = CAP_RATED_A / CAP_A_PER_A
still_open(f"aligned-carrier stress model from lesson 09 dual, capacitors within assumed ripple limit ({CAP_RATED_A} A each) only up to {i_cap_limit:.0f} A of phase current: {CAP_A_PER_A * 60:.2f} A each at 60 A, {CAP_A_PER_A * 70:.2f} A at 70 A. "
           "The programmed quarter-period offset reduces matched-load ripple. Verify unequal operation, can sharing and ESR versus frequency.")
shunt_70 = 70.0**2 / 2 * R_SHUNT
note(f"A shunt at 70 A turning makes {shunt_70:.2f} W ({70.0**2 * R_SHUNT:.2f} W held still, loaded winding) of the {SHUNT_RATED:.0f} W it is rated for WITH ITS TERMINALS AT 70 C (Bourns p1). Parts 3 and 4 give the board's temperature: over 70 C in most cases.")

# ================================================================ 3. with a heatsink: the network
print("3. With a heatsink on the back: junction -> tab -> 90 holes -> island -> pad -> sink -> air")
wall = math.pi * ((VIA_DRILL / 2) ** 2 - (VIA_DRILL / 2 - PLATING) ** 2)
R_VIAS = BOARD_THICK / (K_COPPER * wall) / N_VIAS
R_PAD = PAD_THICK / (PAD_K * ISLAND)
R_LOCAL = THETA_JC + R_VIAS + R_PAD
report(abs(R_VIAS - 2.11) < 0.01 and abs(R_PAD - 1.03) < 0.01 and abs(R_LOCAL - 3.74) < 0.01,
       f"one MOSFET to the sink: {THETA_JC} (junction to tab, FET p3) + 1.6 mm / (390 x 0.0216 mm2) / 90 = {R_VIAS:.2f} (holes) + 0.5 mm / (3 x 162 mm2) = {R_PAD:.2f} (pad) = {R_LOCAL:.2f} C/W: lesson 06's path")
C_ISLAND = ISLAND * STACK["B.Cu"] * COPPER_HEAT
C_SINK = BOARD_W * BOARD_H * SINK_PLATE * ALUMINIUM_HEAT
note(f"The sink is one piece of metal at one temperature, shared by all twelve; its heat store is taken as an aluminium plate {BOARD_W * 1e3:.0f} x {BOARD_H * 1e3:.0f} x {SINK_PLATE * 1e3:.0f} mm: {C_SINK:.0f} J/C (an example: no sink is chosen).")
note("All the other parts' heat is put into the sink too. Nothing else carries it away, so in the end it must leave by the same road.")


class Network:
    """12 MOSFETs, each tab -> mid-board -> island, then a link to the common node (the sink, or the bare board).
    The junction has no store of its own: it sits (watts x 0.6 C/W) above its tab at every moment. That is too fast
    for bursts under a second (lesson 06's dual.py brackets it); every time here is far longer."""

    def __init__(self, r_link, r_common, c_common, t_air=T_AIR):
        self.n = 12 * 3 + 1
        self.r_common, self.t_air = r_common, t_air
        g = np.zeros((self.n, self.n))
        c = np.zeros(self.n)
        m = self.n - 1

        def join(a, b, r):
            g[a, a] += 1 / r
            g[b, b] += 1 / r
            g[a, b] -= 1 / r
            g[b, a] -= 1 / r

        for k in range(12):
            tab, mid, isl = 3 * k, 3 * k + 1, 3 * k + 2
            join(tab, mid, R_VIAS / 2)
            join(mid, isl, R_VIAS / 2)
            join(isl, m, r_link)
            c[tab], c[mid], c[isl] = C_PACKAGE, C_BOARD_TAB, C_ISLAND
        g[m, m] += 1 / r_common
        c[m] = c_common
        self.g, self.c, self.m = g, c, m

    def run(self, fet_watts, other_watts, t_end, t_start=None, stop_at=None, dt=0.05):
        """Stepped through time (implicit Euler, numpy). fet_watts(junction temperatures) -> 12 watts. Returns
        (times, hottest junction, common node). The heat is worked out from the temperatures at the start of a step."""
        temp = np.full(self.n, self.t_air if t_start is None else t_start, dtype=float)
        tabs = np.arange(12) * 3
        times, hot, common = [0.0], [], []
        p = fet_watts(temp[tabs])
        for _ in range(4):  # the junction's own rise over the tab settles the heat it makes
            p = fet_watts(temp[tabs] + p * THETA_JC)
        hot.append(float(np.max(temp[tabs] + p * THETA_JC)))
        common.append(float(temp[self.m]))
        t, lhs_dt, lu = 0.0, None, None
        while t < t_end:
            step = dt if t < 60.0 else max(dt, t / 200.0)  # short steps while the small stores fill, longer ones after
            if step != lhs_dt:
                lu, lhs_dt = np.linalg.inv(np.diag(self.c / step) + self.g), step
            rhs = self.c / step * temp
            rhs[tabs] += p
            rhs[self.m] += other_watts + self.t_air / self.r_common
            temp = lu @ rhs
            t += step
            for _ in range(3):
                p = fet_watts(temp[tabs] + p * THETA_JC)
            times.append(t)
            hot.append(float(np.max(temp[tabs] + p * THETA_JC)))
            common.append(float(temp[self.m]))
            if stop_at is not None and hot[-1] >= stop_at:
                break
        return np.array(times), np.array(hot), np.array(common)


def same(watts):
    return lambda t_j: np.full(12, watts)


def follows(amps, gate):
    a, b = fet_parts(amps, gate)
    return lambda t_j: a * np.array([r_on_factor(x) for x in t_j]) + b


def steady_hand(amps, torque, gate, r_link, r_common, follow, t_air=T_AIR):
    """By hand, all twelve alike: junction = air + (12 P + others) x common + P x (0.6 + holes + link). With the
    on-resistance following temperature P depends on the junction, so the line is repeated until it stops moving."""
    a, b = fet_parts(amps, gate)
    p_other = sum(others(amps, torque).values())
    t_j = T_J_LIMIT
    for _ in range(200 if follow else 1):
        p = a * (r_on_factor(min(t_j, 400.0)) if follow else R_ON_HOT) + b
        t_new = t_air + (12 * p + p_other) * r_common + p * (THETA_JC + R_VIAS + r_link)
        if abs(t_new - t_j) < 1e-9:
            break
        t_j = t_new
    return t_j, p, t_air + (12 * p + p_other) * r_common


for r_sa in (0.25, 1.0):
    net = Network(R_PAD, r_sa, C_SINK)
    for name, amps, torque in (POINTS[0], POINTS[2]):
        p_other = sum(others(amps, torque).values())
        _, hot, _ = net.run(same(fet_turning(amps, I_GATE)), p_other, 40 * r_sa * C_SINK)
        check(f"{name}, sink {r_sa} C/W to air: junction, resistance at its 125 C value", hot[-1], steady_hand(amps, torque, I_GATE, R_PAD, r_sa, False)[0], TOL_STEADY, "C")
net = Network(R_PAD, 0.25, C_SINK)
for name, amps, torque in (POINTS[0], POINTS[1]):
    _, hot, _ = net.run(follows(amps, I_GATE), sum(others(amps, torque).values()), 40 * 0.25 * C_SINK)
    check(f"{name}, sink 0.25 C/W: junction, resistance following temperature", hot[-1], steady_hand(amps, torque, I_GATE, R_PAD, 0.25, True)[0], TOL_FOLLOW, "C")
note("The first four lines test that the network is joined up as the hand sum says (twelve side by side, one shared sink). The last two test a fixed point")
note("found by repeating one line of arithmetic against a network stepped until it stops moving: two methods, the same figures.")
print(f"   Where it settles, both channels turning, air {T_AIR:.0f} C, on-resistance following temperature. Junction (sink) in C; 'over' = past {T_J_LIMIT:.0f} C; 'runs away' = no steady point under 400 C")
SETTLED = {}
for tag, gate in (("as is", I_GATE), ("other", I_GATE_OTHER)):
    note(f"gate drive {gate[0]:g} A on / {gate[1]:g} A off ({tag}):" + "".join(f"   sink {r:4.2f} C/W" for r in SINK_RANGE))
    for name, amps, torque in POINTS:
        cells = []
        for r_sa in SINK_RANGE:
            t_j, p, t_sink = steady_hand(amps, torque, gate, R_PAD, r_sa, True)
            SETTLED[name, tag, r_sa] = (t_j, t_sink)
            cells.append("   runs away    " if t_j > 399 else f"  {t_j:4.0f} ({t_sink:3.0f}){' over' if t_j > T_J_LIMIT else '     '}")
        note(f"  {name:40s}" + "".join(cells))

# ================================================================ 4. bare: the board as a sheet
print("4. Bare: no heatsink, no fan. The board as a sheet of copper losing heat to still air from both faces")


class Sheet:
    """The board on a 1 mm grid. Heat runs sideways in the copper (k x thickness x cover), leaves from both faces
    (2 x h), and is stored in the glass-epoxy and copper. Edges lose nothing. Solved with scipy's sparse solver."""

    def __init__(self, width, height, kt, h, c_area, d=1e-3):
        self.nx, self.ny, self.d, self.h, self.c_area = round(width / d), round(height / d), d, h, c_area
        nx, ny = self.nx, self.ny
        idx = np.arange(nx * ny).reshape(ny, nx)
        main = np.full(nx * ny, 2 * h * d * d)
        rows, cols, vals = [], [], []
        for a, b in ((idx[:, :-1].ravel(), idx[:, 1:].ravel()), (idx[:-1, :].ravel(), idx[1:, :].ravel())):
            np.add.at(main, a, kt)
            np.add.at(main, b, kt)
            rows += [a, b]
            cols += [b, a]
            vals += [np.full(a.size, -kt)] * 2
        from scipy.sparse import coo_matrix

        self.a = (coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(nx * ny, nx * ny)) + diags(main)).tocsc()
        self.lu = splu(self.a)

    def patch(self, places, size_mm, watts_each):
        """Watts per cell: `watts_each` spread evenly over a square patch at each place (mm, from the top left)."""
        q = np.zeros((self.ny, self.nx))
        for x, y in places:
            x0, x1 = max(0, round(x - size_mm / 2)), min(self.nx, round(x + size_mm / 2))
            y0, y1 = max(0, round(y - size_mm / 2)), min(self.ny, round(y + size_mm / 2))
            q[y0:y1, x0:x1] += watts_each / ((x1 - x0) * (y1 - y0))
        return q

    def steady(self, q):
        return self.lu.solve(q.ravel()).reshape(self.ny, self.nx)  # degrees over the air

    def stepper(self, dt):
        lu = splu((self.a + identity(self.nx * self.ny, format="csc") * (self.c_area * self.d * self.d / dt)).tocsc())
        return lambda rise, q: lu.solve(q.ravel() + self.c_area * self.d * self.d / dt * rise.ravel()).reshape(self.ny, self.nx)


def sheet_for(h, cover):
    kt = K_COPPER * sum(STACK.values()) * cover
    c_area = BOARD_THICK * HEAT_PER_VOLUME + sum(STACK.values()) * cover * COPPER_HEAT
    return Sheet(BOARD_W, BOARD_H, kt, h, c_area), kt, c_area


# 4a. the solver against cases with exact answers
sheet, kt, c_area = sheet_for(10.0, 0.7)
uniform = np.full((sheet.ny, sheet.nx), 30.0 / (sheet.nx * sheet.ny))
check("solver: 30 W spread evenly over the whole board, rise", float(sheet.steady(uniform).max()), 30.0 / (2 * 10.0 * BOARD_W * BOARD_H), TOL_FIELD_EXACT, "C")
edge = np.zeros((sheet.ny, sheet.nx))
edge[:, 0] = 10.0 / sheet.ny
m_fin = math.sqrt(2 * 10.0 / kt)
fin_hand = 10.0 / (kt * BOARD_H * m_fin * math.tanh(m_fin * BOARD_W))  # a fin heated at one end, nothing lost at the other
check("solver: 10 W along the left edge, rise at that edge (a cooling fin)", float(sheet.steady(edge)[:, 0].mean()), fin_hand, TOL_FIELD_FIN, "C")
step_fn, rise = sheet.stepper(0.5), np.zeros((sheet.ny, sheet.nx))
tau = c_area / (2 * 10.0)
for _ in range(round(tau / 0.5)):
    rise = step_fn(rise, uniform)
check(f"solver in time: the same 30 W, rise after one time constant ({tau:.0f} s)", float(rise.mean()), 30.0 / (2 * 10.0 * BOARD_W * BOARD_H) * (1 - math.exp(-1)), TOL_FIELD_EXACT, "C")
note(f"The fin case differs by the grid: the heat is put in the first 1 mm, not on the edge itself. The spreading length sqrt(k t / 2h) is {1e3 / m_fin:.0f} mm:")
note("heat made in one place warms the board for about that far round it, and no further. The board is 300 mm long: its far ends do little.")


# 4b. the board's own sources
def bare_field(sheet, amps, torque, gate, factor):
    o = others(amps, torque)
    q = sheet.patch(FET_XY, 10.0, fet_turning(amps, gate, factor))
    q += sheet.patch(SHUNT_XY, 6.0, o["shunts"] / 6) + sheet.patch(SHUNT_XY, 10.0, o["phase copper"] / 6)
    q += sheet.patch(DRIVER_XY, 7.0, o["gate drivers"] / 2) + sheet.patch(CAP_XY, 10.0, o["bus capacitors"] / 12)
    q += sheet.patch(ENTRY_XY, 12.0, o["battery copper"]) + sheet.patch(LOGIC_XY, 16.0, o["regulators and logic"] / 2)
    return sheet.steady(q), float(q.sum())


def at(field, places, size_mm=10.0):
    out = []
    for x, y in places:
        out.append(float(field[max(0, round(y - size_mm / 2)):round(y + size_mm / 2), max(0, round(x - size_mm / 2)):round(x + size_mm / 2)].mean()))
    return np.array(out)


R_BARE_LOCAL = THETA_JC + R_VIAS  # junction to the board's copper: the holes are counted in full, though the front copper also spreads heat
print(f"   Both channels at 30 A turning, gate drive as it is, on-resistance at its 125 C value, air {T_AIR:.0f} C:")
print("     face-to-air W/m2/C, copper cover:  total W | board under the hottest MOSFET | its junction | board mean | board-to-air seen by the MOSFETs")
BARE = {}
for h in H_AIR:
    for cover in COVER:
        sh, _, _ = sheet_for(h, cover)
        field, total = bare_field(sh, 30.0, 30.0, I_GATE, R_ON_HOT)
        isl = at(field, FET_XY)
        t_j = T_AIR + isl.max() + fet_turning(30.0, I_GATE) * R_BARE_LOCAL
        BARE[h, cover] = (sh, isl.max() / total, isl.mean() / total)
        note(f"     h {h:4.0f}, cover {cover:.1f}:   {total:5.1f} W | {T_AIR + isl.max():5.0f} C | {t_j:5.0f} C{' over' if t_j > T_J_LIMIT else '     '} | {T_AIR + field.mean():4.0f} C | {isl.max() / total:4.2f} C/W (isothermal: {1 / (2 * h * BOARD_W * BOARD_H):.2f})")
r_bare_mid, r_bare_worst, r_bare_best = BARE[10.0, 0.7][1], BARE[H_AIR[0], COVER[0]][1], BARE[H_AIR[-1], COVER[-1]][1]
r_datasheet = THETA_JA_6CM2 / 12
note(f"A second, independent figure: Infineon measured this MOSFET on 6 cm2 of 70 um copper in still air at {THETA_JA_6CM2:.0f} C/W (FET p3, note 3). Twelve such, each with its own 6 cm2 (72 cm2 of this")
note(f"board's {BOARD_W * BOARD_H * 1e4:.0f} cm2), would be {r_datasheet:.2f} C/W junction to air. The sheet gives {r_bare_best:.1f} to {r_bare_worst:.1f} C/W to the board under the hottest MOSFET (middle {r_bare_mid:.2f}), plus {R_BARE_LOCAL / 12:.2f} for the twelve junctions:")
report(r_bare_best < r_datasheet < r_bare_worst + R_BARE_LOCAL / 12 + 1.0, f"the datasheet's figure, {r_datasheet:.2f} C/W, lies in or near the sheet's range ({r_bare_best + R_BARE_LOCAL / 12:.1f} to {r_bare_worst + R_BARE_LOCAL / 12:.1f} C/W): the two agree on the size of it. "
       "A loose check: Infineon's twelve boards would not heat each other, ours do")


def bare_limit(h, cover, gate, t_air=T_AIR, limit=T_J_LIMIT):
    """The largest current both channels hold bare, by halving the range: on-resistance following temperature."""
    sh = BARE[h, cover][0]

    def junction(amps):
        t_j = limit
        for _ in range(60):
            f = r_on_factor(min(t_j, 400.0))
            field, _ = bare_field(sh, amps, amps, gate, f)
            new = t_air + at(field, FET_XY).max() + fet_turning(amps, gate, f) * R_BARE_LOCAL
            if abs(new - t_j) < 0.01:
                break
            t_j = 0.5 * (t_j + new) if new < 400 else 400.0
        return t_j

    lo, hi = 0.0, 80.0
    for _ in range(12):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if junction(mid) < limit else (lo, mid)
    return lo


print(f"   The current both channels hold together, bare, for as long as wanted (junction at {T_J_LIMIT:.0f} C; MOSFETs alone decide here, see part 6 for the other parts):")
BARE_LIMIT = {}
for tag, gate in (("as is", I_GATE), ("other", I_GATE_OTHER)):
    for t_air in (25.0, T_AIR):
        row = {key: bare_limit(*key, gate, t_air) for key in ((H_AIR[0], COVER[0]), (10.0, 0.7), (H_AIR[-1], COVER[-1]))}
        BARE_LIMIT[tag, t_air] = row
        note(f"     gate drive {gate[0]:g} A and {gate[1]:g} A ({tag}), air {t_air:.0f} C: {row[H_AIR[0], COVER[0]]:.0f} A (worst assumed), {row[10.0, 0.7]:.0f} A (middle), {row[H_AIR[-1], COVER[-1]]:.0f} A (best assumed)")
sh_mid = BARE[10.0, 0.7][0]
field0, total0 = bare_field(sh_mid, 0.0, 0.0, I_GATE, R_ON_HOT)
note(f"With the bridges switching and NO current the board already makes {total0:.1f} W ({12 * fet_turning(0.0, I_GATE):.1f} W of charges in the MOSFETs, {2 * P_DRV:.1f} W in the two gate drivers, {P_LOGIC:.1f} W of logic):")
note(f"bare, that alone puts the board under a gate driver {at(field0, DRIVER_XY, 7.0).max():.0f} C over the air (middle assumptions).")

# ================================================================ 5. how long may 70 A last
print(f"5. How long 70 A may last, starting with everything at {T_SOAK:.0f} C (air {T_AIR:.0f} C), until a junction reaches {T_J_LIMIT:.0f} C. On-resistance at its 125 C value")


C_LOCAL = C_PACKAGE + C_BOARD_TAB + C_ISLAND  # J/C under one MOSFET
FILL = C_PACKAGE * (R_VIAS + R_PAD) + C_BOARD_TAB * (R_VIAS / 2 + R_PAD) + C_ISLAND * R_PAD  # s: joules the small stores take per watt of a MOSFET's heat


def burst_hand(p_fet_hot, p_fets, p_total, r_local, r_common, c_common):
    """Two stages by hand. The small stores under a MOSFET fill in a few seconds, after which its junction sits
    (its watts x local resistance) over the sink. The sink, with every store on the board riding on it, rises as ONE
    store through ONE resistance: T(t) = end + (start - end) x exp(-t / RC). Filling the small stores to their own
    rises takes (the MOSFETs' watts x FILL) joules that the sink never sees: that is taken off its start.
    Solve for the time the sink reaches (the limit less the hottest MOSFET's local rise). Last, the junction follows
    a rising sink FILL seconds late, because the stores between them have to be warmed along with it: add FILL."""
    c_all = c_common + 12 * C_LOCAL
    need, end, start = T_J_LIMIT - p_fet_hot * r_local, T_AIR + p_total * r_common, T_SOAK - p_fets * FILL / c_all
    if need <= T_SOAK:
        return 0.0
    if end <= need:
        return math.inf
    return -r_common * c_all * math.log((end - need) / (end - start)) + FILL


def still_watts(amps, gate):
    """Held still at the angle where one winding carries it all, both channels alike: 12 watts, in FET_XY's order
    (per channel: column A high, A low, B high, B low, C high, C low). Column A carries `amps` out; B and C carry
    half each back in, so THEIR low side is the hard-switched one, conducting the same share."""
    s = still_share(amps)
    hard, partner = fet_still(amps, s, gate)
    hard2, partner2 = fet_still(amps / 2, s, gate)
    return np.array([hard, partner, partner2, hard2, partner2, hard2] * 2)


def still_others(amps):
    o = others(0.0, 0.0)
    o["shunts"] = 2 * 1.5 * amps**2 * R_SHUNT
    o["phase copper"] = 2 * 1.5 * amps**2 * R_PHASE_COPPER
    return sum(o.values())  # no battery current to speak of at a standstill, and no ripple to speak of in the capacitors


class Modes:
    """Independent closed form. Split the 12 paths into a four-node mean
    (1/12 of the sink) and three nodes for each difference from the mean.
    Differences sum to zero so they drive no heat into the common node."""
    def __init__(self, r_sa):
        g,h = 2/R_VIAS,1/R_PAD
        k = np.array([[g,-g,0,0],[-g,2*g,-g,0],[0,-g,g+h,-h],[0,0,-h,h+1/(12*r_sa)]])
        root = np.sqrt([C_PACKAGE,C_BOARD_TAB,C_ISLAND,C_SINK/12])
        self.blocks = []
        for n in (4,3):
            r = root[:n]
            a,v = np.linalg.eigh(k[:n,:n]/np.outer(r,r))
            self.blocks.append((a,v/r[:,None],v*r[:,None]))

    def step(self, w, other, t, initial):
        # Temperatures relative to air. A scalar initial temperature means uniform soak.
        m = np.mean(w)
        avg, dev = ((np.full(4,initial-T_AIR), np.zeros((3,12))) if np.isscalar(initial) else initial)
        def evolve(i,x,p):
            a,u,v = self.blocks[i]
            e = np.exp(-a*t)[:,None]
            return u @ (e*(v.T@x) + (1-e)/a[:,None]*(u.T@p))
        avg = evolve(0, avg[:,None], np.array([m,0,0,other/12])[:,None])[:,0]
        dev = evolve(1, dev, np.array([w-m, np.zeros(12), np.zeros(12)]))
        return float(max(T_AIR+avg[0]+dev[0]+w*THETA_JC)), (avg,dev)


def local_step_time(w, other, r_sa):
    model = Modes(r_sa)
    def temp(t):
        return model.step(w,other,t,T_SOAK)[0]
    lo, hi = 0., 30.
    if temp(lo)>=T_J_LIMIT:
        return lo
    assert temp(hi)>T_J_LIMIT
    for _ in range(40):
        mid=(lo+hi)/2
        if temp(mid)<T_J_LIMIT: lo=mid
        else: hi=mid
    return hi


def gate_comparison():
    """Estimate the heating cost of slower turn-off including extra diode time."""
    global DEAD_SHARE
    original=DEAD_SHARE
    try:
        for source_mA,sink_mA,clocks in [(300,300,15),(300,200,32),(300,100,60),
                                        (450,100,60),(550,100,104),(600,100,60),(700,100,60)]:
            DEAD_SHARE=2*clocks/CLOCK*F_PWM
            gate=(source_mA/1000,sink_mA/1000)
            for r_sa in (.1,.25,.5):
                model=Modes(r_sa)
                low,hi=still_watts(30.,gate),still_watts(60.,gate)
                so,ho=still_others(30.),still_others(60.)
                steady,initial=model.step(low,so,1e7,T_AIR)
                trials=[]
                for duration in (.125,.25,.5,1.,2.):
                    state=initial
                    peak=steady
                    for _ in range(200):
                        temp,state=model.step(hi,ho,duration,state)
                        recovered,state=model.step(low,so,60.-duration,state)
                        peak=max(peak,temp,recovered)
                    trials.append(f"{duration:g}s {peak:.1f}")
                print(f"Gate trial {source_mA}/{sink_mA} mA, {clocks} clocks, {r_sa:.2f} C/W, "
                      f"30 A {steady:.1f} C, repeated 60 A peaks (C) {', '.join(trials)}, "
                      f"system {sum(low)+so:.1f} to {sum(hi)+ho:.1f} W")
    finally:
        DEAD_SHARE=original


gate_comparison()
print("Repeated stalled operation, 2 s at 60 A then 58 s at 30 A, 40 C ambient, 125 C on-resistance")
for r_sa in SINK_RANGE:
    model=Modes(r_sa)
    base=still_watts(30.,I_GATE)
    high=still_watts(60.,I_GATE)
    so,ho=still_others(30.),still_others(60.)
    start,initial=model.step(base,so,1e7,T_AIR)
    hand=T_AIR+r_sa*(sum(base)+so)+max(base)*R_LOCAL
    check(f"{r_sa} C/W, steady 30 A stall, mean plus differences vs sum",start,hand,TOL_STEADY,"C")
    first,after=model.step(high,ho,2.,initial)
    net=Network(R_PAD,r_sa,C_SINK)
    t0=T_AIR+r_sa*(sum(base)+so)
    nodes=np.r_[(t0+np.outer(base,[R_PAD+R_VIAS,R_PAD+R_VIAS/2,R_PAD])).ravel(),t0]
    _,hot,_=net.run(lambda tj: high,ho,2.,t_start=nodes,dt=.005)
    check(f"{r_sa} C/W, 2 s at 60 A from soaked 30 A stall, full network vs modes",hot[-1],first,TOL_TIME,"C")
    peak=first
    for _ in range(199):
        low,initial=model.step(base,so,58.,after)
        high_t,after=model.step(high,ho,2.,initial)
        peak=max(peak,high_t,low)
    note(f"{r_sa} C/W, stall, 30 A steady {start:.2f} C, first boost {first:.2f} C, 200-cycle worst endpoint {peak:.2f} C, final sink {T_AIR+after[0][3]:.2f} C")
    # The old 0.25 C/W candidate exceeded 125 C after the slower
    # turn-off. Retain its temperature and report the shortfall.
    if r_sa<=.10:
        report(peak<125., "proposed sink meets modeled repeated boost junction limit")
    elif peak>=125.:
        still_open(f"{r_sa} C/W fails repeated stall test. Do not support this combination.")


BURST = {}
for tag, gate in (("as is", I_GATE), ("other", I_GATE_OTHER)):
    for case in ("turning", "held still"):
        cells = []
        for r_sa in SINK_RANGE:
            if case == "turning":
                watts, p_other = np.full(12, fet_turning(70.0, gate)), sum(others(70.0, 70.0).values())
            else:
                watts, p_other = still_watts(70.0, gate), still_others(70.0)
            net = Network(R_PAD, r_sa, C_SINK)
            times, hot, _ = net.run(lambda t_j, w=watts: w, p_other, 30 * r_sa * C_SINK, t_start=T_SOAK, stop_at=T_J_LIMIT)
            sim = math.inf if hot[-1] < T_J_LIMIT else float(np.interp(T_J_LIMIT, hot[-2:], times[-2:])) if len(hot) > 1 else 0.0
            hand = burst_hand(watts.max(), watts.sum(), watts.sum() + p_other, R_LOCAL, r_sa, C_SINK)
            if hand == 0. and sim > 0.:
                # The long-time approximation omits tab heat storage. It incorrectly
                # predicts an instantaneous trip at the configured gate currents.
                hand = local_step_time(watts, p_other, r_sa)
                check(f"70 A {case}, {tag}, {r_sa} C/W: first seconds vs modal solution", sim, hand, TOL_TIME, "s")
            BURST[tag, case, r_sa] = (sim, hand, watts.max(), watts.sum() + p_other)
            cells.append((r_sa, sim, hand))
        note(f"{case}, gate drive {gate[0]:g} A and {gate[1]:g} A ({tag}): hottest MOSFET {watts.max():.1f} W, board {watts.sum() + p_other:.0f} W: " + "; ".join(
            f"sink {r} C/W: " + ("for ever" if s == math.inf else "not at all" if s == 0 else f"{s:.0f} s") for r, s, _ in cells))
        for r_sa, sim, hand in cells:
            if tag == "as is" and math.isfinite(sim) and math.isfinite(hand) and sim > 30:
                check(f"70 A {case}, sink {r_sa} C/W: time to {T_J_LIMIT:.0f} C", sim, hand, TOL_TIME, "s")
            elif tag == "as is" and (math.isinf(sim) != math.isinf(hand) or (sim == 0) != (hand == 0)):
                report(False, f"70 A {case}, sink {r_sa} C/W: the network says {sim} s and the hand formula {hand} s: one says 'never' (or 'at once') and the other does not")
note(f"The hand formula treats the small stores under a MOSFET ({C_LOCAL:.2f} J/C, {FILL:.1f} s to fill) as full from the start, so it is checked only on times over 30 s. The gap left is the")
note("first seconds, when the sink is not yet rising at its steady pace.")
note(f"These times scale with the sink's heat store, taken as {C_SINK:.0f} J/C (a {SINK_PLATE * 1e3:.0f} mm aluminium plate). Half the metal, half the time.")
# bare: on the sheet, stepped in time
bare_times = {}
for tag, gate in (("as is", I_GATE), ("other", I_GATE_OTHER)):
    for key in ((H_AIR[0], COVER[0]), (10.0, 0.7), (H_AIR[-1], COVER[-1])):
        sh = BARE[key][0]
        o = others(70.0, 70.0)
        q = sh.patch(FET_XY, 10.0, fet_turning(70.0, gate)) + sh.patch(SHUNT_XY, 6.0, o["shunts"] / 6) + sh.patch(SHUNT_XY, 10.0, o["phase copper"] / 6)
        q += sh.patch(DRIVER_XY, 7.0, o["gate drivers"] / 2) + sh.patch(CAP_XY, 10.0, o["bus capacitors"] / 12)
        q += sh.patch(ENTRY_XY, 12.0, o["battery copper"]) + sh.patch(LOGIC_XY, 16.0, o["regulators and logic"] / 2)
        step_fn, rise, t, dt = sh.stepper(0.25), np.full((sh.ny, sh.nx), T_SOAK - T_AIR), 0.0, 0.25
        local = fet_turning(70.0, gate) * R_BARE_LOCAL
        trace = [(0.0, T_SOAK + local)]
        while trace[-1][1] < T_J_LIMIT and t < 600:
            rise = step_fn(rise, q)
            t += dt
            trace.append((t, T_AIR + at(rise, FET_XY).max() + local))
        bare_times[tag, key] = (np.interp(T_J_LIMIT, [trace[-2][1], trace[-1][1]], [trace[-2][0], trace[-1][0]]) if trace[-1][1] >= T_J_LIMIT else math.inf, trace)
    w, md, b = (bare_times[tag, k][0] for k in ((H_AIR[0], COVER[0]), (10.0, 0.7), (H_AIR[-1], COVER[-1])))
    note(f"BARE, 70 A turning on both, gate drive {gate[0]:g} A and {gate[1]:g} A ({tag}): {w:.0f} s (worst assumed), {md:.0f} s (middle), {b:.0f} s (best assumed). The junction's first step is counted as instant.")
whole = c_area_mid = sheet_for(10.0, 0.7)[2] * BOARD_W * BOARD_H
p70 = 12 * fet_turning(70.0, I_GATE) + sum(others(70.0, 70.0).values())
bound = (T_J_LIMIT - fet_turning(70.0, I_GATE) * R_BARE_LOCAL - T_SOAK) * whole / p70
report(bare_times["as is", (10.0, 0.7)][0] < bound, f"a bound by hand for the bare time: if the WHOLE board ({whole:.0f} J/C) warmed evenly and lost nothing, {p70:.0f} W would take "
       f"({T_J_LIMIT:.0f} - {fet_turning(70.0, I_GATE) * R_BARE_LOCAL:.0f} - {T_SOAK:.0f}) C x {whole:.0f} / {p70:.0f} = {bound:.0f} s. The sheet says {bare_times['as is', (10.0, 0.7)][0]:.0f} s: shorter, as it must be, because the heat does not reach the far ends in time")

# ================================================================ 6. the current both channels hold together
print(f"6. The current both channels hold together for as long as wanted, with a sink. Air {T_AIR:.0f} C; on-resistance following temperature")
LIMITS = (("a MOSFET's junction", T_J_LIMIT), ("the board under a gate driver", drv_board_warn), ("the board under the 12 V regulator", reg_board_limit))


def sink_limit(r_sa, gate, t_air=T_AIR):
    """(amps, what stops it). The sink's temperature stands for the board's: the board is no cooler than the sink."""
    def state(amps):
        t_j, _, t_sink = steady_hand(amps, amps, gate, R_PAD, r_sa, True, t_air)
        return t_j, t_sink

    lo, hi, why = 0.0, 80.0, "the 80 A trip"
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        t_j, t_sink = state(mid)
        bad = "a MOSFET's junction" if t_j > T_J_LIMIT else "the board under a gate driver" if t_sink > drv_board_warn else None
        if bad:
            hi, why = mid, bad
        else:
            lo = mid
    return lo, why


SINK_LIMIT = {}
for tag, gate in (("as is", I_GATE), ("other", I_GATE_OTHER)):
    for t_air in (25.0, T_AIR):
        row = [sink_limit(r, gate, t_air) for r in SINK_RANGE]
        SINK_LIMIT[tag, t_air] = row
        note(f"gate drive {gate[0]:g} A and {gate[1]:g} A ({tag}), air {t_air:.0f} C: " + "; ".join(f"{r} C/W: {a:.0f} A" + ("" if a > 79.9 else f" ({why.split()[-1]})") for r, (a, why) in zip(SINK_RANGE, row)))


def sink_needed(amps, gate, t_air=T_AIR):
    lo, hi = 0.0, 5.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        t_j, _, t_sink = steady_hand(amps, amps, gate, R_PAD, mid, True, t_air)
        lo, hi = (mid, hi) if (t_j <= T_J_LIMIT and t_sink <= drv_board_warn) else (lo, mid)
    return lo


NEED = {(tag, amps): sink_needed(amps, gate) for tag, gate in (("as is", I_GATE), ("other", I_GATE_OTHER)) for amps in (30.0, 60.0, 70.0)}
for tag, gate in (("as is", I_GATE), ("other", I_GATE_OTHER)):
    note(f"sink-to-air needed, gate drive {gate[0]:g} A and {gate[1]:g} A ({tag}): " + "; ".join(f"{a:.0f} A on both: {NEED[tag, a]:.2f} C/W ({12 * fet_turning(a, gate) + sum(others(a, a).values()):.0f} W at 125 C)" for a in (30.0, 60.0, 70.0)))
need60_hand = (T_J_LIMIT - T_AIR - fet_turning(60.0, I_GATE) * R_LOCAL) / (12 * fet_turning(60.0, I_GATE) + sum(others(60.0, 60.0).values()))
check("sink-to-air needed for 60 A on both, as is: (125 - air - P x 3.74) / total W", NEED["as is", 60.0], need60_hand, 0.01, "C/W")
note("Other limits, which this lesson states and does not settle:")
still_open("The 94 A load case is a stress test. The external fuse and pack are separate. Enforce aggregate 40 A continuous / 70 A transient, see lesson 24.")
still_open("Coasting and driving estimate. The energy in the two automatic brake switches, diodes and external resistors during braking must be added for a repeated-stop duty cycle, see lesson 25.")
still_open(f"the shunts are rated {SHUNT_RATED:.0f} W with their terminals at 70 C; with any sink over about {(70 - T_AIR) / (12 * fet_turning(60.0, I_GATE) + sum(others(60.0, 60.0).values())):.2f} C/W to air the board is past 70 C at 60 A on both. "
           f"They make {60**2 / 2 * R_SHUNT:.1f} to {shunt_70:.1f} W turning, a fifth of the rating; Bourns's curve for hotter terminals was not read (it is a drawing in the PDF)")
still_open("no installed cooler has been tested. The pad's 0.5 mm and 3 W/m/K, and every sink-to-air figure, are this lesson's assumptions")
still_open("Verify thermal_guard thresholds and thermal lag against the two real thermistors. No temperature foldback is credited in this calculation.")
if I_GATE == I_GATE_RESET:
    need_other = NEED["other", 60.0]
    still_open(f"the gate drive: joining up drv8353_cfg.v (550/100 mA, Rev A) raises the board's heat at 60 A on both from {12 * fet_turning(60.0, I_GATE) + sum(others(60.0, 60.0).values()):.0f} W to "
               f"{12 * fet_turning(60.0, I_GATE_OTHER) + sum(others(60.0, 60.0).values()):.0f} W, and the sink needed from {NEED['as is', 60.0]:.2f} to {need_other:.2f} C/W. Lesson 06's dual.py found the same for one MOSFET. The setting needs deciding with heat in view")

# ================================================================ 7. what the layout must achieve
print("7. What this asks of the layout and of whoever mounts the board. Numbers a check can test")
for line in (
        f"a. Under each of the 12 MOSFET tabs: at least {N_VIAS} plated holes of {VIA_DRILL * 1e3:.1f} mm, wall {PLATING * 1e6:.0f} um ({R_VIAS:.2f} C/W). Fewer holes or thinner walls scale it: 45 holes or 12.5 um is {2 * R_VIAS:.2f} C/W. sim/06_heat_path/dual.py counts them.",
        f"b. On the back under each MOSFET: at least {ISLAND * 1e6:.0f} mm2 of copper on its tab's net, flat, with NO part, hole or silkscreen on it, for the pad to press on ({R_PAD:.2f} C/W through 0.5 mm of 3 W/m/K).",
        f"c. The pad and whatever presses on it: at most {PAD_THICK / PAD_K * 1e4:.2f} C cm2/W (thickness / conductivity), and it must insulate {V_TRIP:.0f} V and more: the islands are at battery and phase voltage.",
        "d. The twelve islands must lie in one plane with nothing taller on the back inside the sink's outline, and there must be screws near the two MOSFET blocks to press the board flat on it.",
        f"e. The sink itself, to the air: {NEED['as is', 30.0]:.2f} C/W for 30 A on both channels all day, {NEED['as is', 60.0]:.2f} for 60 A, {NEED['as is', 70.0]:.2f} for 70 A (air {T_AIR:.0f} C, gate drive as it is). At alternate gate drive: {NEED['other', 30.0]:.2f}, {NEED['other', 60.0]:.2f}, {NEED['other', 70.0]:.2f}.",
        f"f. Bare, the copper matters: each layer at least 70 % unbroken across the board is the middle case here. Bare, both channels hold about {BARE_LIMIT['as is', T_AIR][10.0, 0.7]:.0f} A ({BARE_LIMIT['as is', T_AIR][H_AIR[0], COVER[0]]:.0f} to {BARE_LIMIT['as is', T_AIR][H_AIR[-1], COVER[-1]]:.0f} A) in {T_AIR:.0f} C air.",
        f"g. The board under each gate driver under {drv_board_warn:.0f} C, under the 12 V regulator under {reg_board_limit:.0f} C: keep both off the MOSFETs' islands. The driver's centre pad needs its own holes to the ground layers (its {P_DRV:.1f} W leaves that way).",
):
    note(line)

# ================================================================ the plot
fig, ax = plt.subplots(2, 2, figsize=(13, 9.5))
names = [n for n, _, _ in POINTS]
causes = ["MOSFETs", "shunts", "phase copper", "battery copper", "bus capacitors", "gate drivers", "regulators and logic"]
colours = ["#b03a2e", "#d68910", "#b9770e", "#7d6608", "#1f618d", "#117a65", "#5d6d7e"]
for k, tag in enumerate(("as is", "other")):
    bottom = np.zeros(len(names))
    for cause, colour in zip(causes, colours):
        vals = np.array([TOTALS[n, tag][0] if cause == "MOSFETs" else TOTALS[n, tag][1][cause] for n in names])
        ax[0, 0].bar(np.arange(len(names)) + (k - 0.5) * 0.4, vals, 0.38, bottom=bottom, color=colour, label=cause if k == 0 else None, alpha=1.0 if k == 0 else 0.6)
        bottom += vals
ax[0, 0].set_xticks(range(len(names)))
ax[0, 0].set_xticklabels(["30 A", "60 A", "70 A", "30 A\n+30 A f.w.", "60 A\n+30 A f.w.", "70 A in all\n(30 A f.w.)"], fontsize=8)
ax[0, 0].set_ylabel("W, the whole board, both channels turning")
ax[0, 0].set_title(f"Where the heat is made. Left bars: gate drive {I_GATE[0]:g} A and {I_GATE[1]:g} A (as it is); right, paler: {I_GATE_OTHER[0]:g} A and {I_GATE_OTHER[1]:g} A", fontsize=9)
ax[0, 0].legend(fontsize=7)
rs = np.linspace(0.05, 2.5, 60)
for tag, gate, style in (("as is", I_GATE, "-"), ("other", I_GATE_OTHER, "--")):
    for t_air, colour in ((25.0, "#1f618d"), (T_AIR, "#b03a2e")):
        ax[0, 1].plot(rs, [sink_limit(r, gate, t_air)[0] for r in rs], style, color=colour, label=f"air {t_air:.0f} C, gate drive {gate[0]:g} A and {gate[1]:g} A")
ax[0, 1].axhline(30, color="grey", lw=0.5)
ax[0, 1].axhline(60, color="grey", lw=0.5)
ax[0, 1].axvspan(r_bare_best, min(r_bare_worst, 2.5), color="#d5d8dc", alpha=0.6)
ax[0, 1].text(r_bare_best + 0.02, 74, "a bare board\nlies about here\n(part 4)", fontsize=7, va="top")
ax[0, 1].set_xlabel("sink to air, C/W (all twelve MOSFETs share it)")
ax[0, 1].set_ylabel("A, both channels, for as long as wanted")
ax[0, 1].set_title("What the sink must be", fontsize=9)
ax[0, 1].set_ylim(0, 82)
ax[0, 1].legend(fontsize=7)
for r_sa, colour in zip(SINK_RANGE, ("#117a65", "#1f618d", "#d68910", "#b03a2e")):
    net = Network(R_PAD, r_sa, C_SINK)
    times, hot, sink = net.run(same(fet_turning(70.0, I_GATE)), sum(others(70.0, 70.0).values()), 900.0, t_start=T_SOAK)
    ax[1, 0].plot(times, hot, color=colour, label=f"sink {r_sa} C/W")
    ax[1, 0].plot(times, sink, ":", color=colour)
trace = np.array(bare_times["as is", (10.0, 0.7)][1])
ax[1, 0].plot(trace[:, 0], trace[:, 1], "k--", label="bare (middle assumptions)")
ax[1, 0].axhline(T_J_LIMIT, color="red", lw=0.8)
ax[1, 0].set_xlim(0, 900)
ax[1, 0].set_ylim(55, 180)
ax[1, 0].set_xlabel(f"s after 70 A starts on both channels, everything at {T_SOAK:.0f} C before")
ax[1, 0].set_ylabel("C: hottest junction (solid), the sink (dotted)")
ax[1, 0].set_title(f"How long 70 A may last (sink's heat store {C_SINK:.0f} J/C, an example)", fontsize=9)
ax[1, 0].legend(fontsize=7)
field, total = bare_field(sh_mid, 30.0, 30.0, I_GATE, R_ON_HOT)
im = ax[1, 1].imshow(T_AIR + field, extent=(0, BOARD_W * 1e3, BOARD_H * 1e3, 0), cmap="inferno")
fig.colorbar(im, ax=ax[1, 1], label="C", shrink=0.8)
ax[1, 1].set_title(f"Bare, 30 A on both channels, {total:.0f} W, still air at {T_AIR:.0f} C: the board's copper", fontsize=9)
ax[1, 1].set_xlabel("mm (the board as layout.py places it; MOSFETs in two blocks of six)")
fig.tight_layout()
fig.savefig(HERE / "thermal_dual.png", dpi=110)

print(f"{'ALL CHECKS PASS' if ok else 'SOME CHECK FAILS'}; {len(opens)} OPEN (shortfalls written down, not passes): see README.md")
sys.exit(0 if ok else 1)
