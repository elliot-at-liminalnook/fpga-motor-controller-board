#!/usr/bin/env python3
"""Lesson 06 again, for the two-channel board: how hot does a MOSFET get, and for how long may 76 A last?

run.py (the lesson) was written for the single-channel board: 30 A all day, 60 A for a burst, a gate drive of 0.3 A
taken as a placeholder, and conduction heat with a little switching heat. Its claim: "with the frame at 50 C, 60 A
never takes a MOSFET past our 125 C limit, however long it lasts." This script asks whether that still holds for
board/dual as drawn, at this board's own figures, and answers what sim/15_limits left open: "76 A is a short-term
figure and how long it may last is not worked out."

Words. The JUNCTION is the working silicon inside a MOSFET, the part whose temperature is limited. A HALF-BRIDGE
(or leg) is the pair of MOSFETs that drives one motor wire: the HIGH SIDE joins the wire to the battery's +, the LOW
SIDE to its -. DUTY is the share of each PWM period the high side is on. DEAD TIME is the pause with both off
between one switching off and the other on; the current then runs through the BODY DIODE that every MOSFET has
inside it, which drops about a volt and so makes more heat than the switch. The MOSFET that switches with the full
battery voltage across it and the current in it is called HARD-SWITCHED here; its partner only takes over current
that is already flowing (the SYNCHRONOUS one). Which is which follows the direction of the current.

READ WHEN THIS RUNS, so the lesson follows the board:
  board/dual/circuit.py     the twelve MOSFETs' type, the shunts' value, the battery and trip voltages
  board/dual/layout.py      the copper thickness; and the board file it writes, kicad/dual.kicad_pcb, on which the
                            plated holes under each MOSFET's tab and the copper islands on the back are MEASURED
  fpga/dual/rtl/dual_top.v  the PWM's period and dead time in clocks, and that the gate driver is never written to
  sim/15_limits/run.py      the motor's resistance (read as text; that script is not run)

WHAT IS NEW AGAINST run.py:
  - the currents: 70 A (the FPGA's own limit on a winding after reset, register 32) and 76 A (the most that holds);
  - the heat: the dead-time diode, the diode's stored charge, and the gate drive AS IT IS on this board. The FPGA
    never writes to the gate driver, so it runs on its reset values, 1 A on and 2 A off, not the 0.3 A that run.py
    takes and sim/08 recommends. Part 5 shows what 0.3 A would cost;
  - held still, how the two MOSFETs of a leg share the heat is worked out from the motor's resistance, not assumed;
  - a second chain with the MOSFET's own heat store put at its case, not its junction, so that a time to a limit is
    given as a bracket (run.py's check 4 found its one chain too slow for short bursts);
  - the on-resistance following temperature is CHECKED here (a hand fixed point against the stepped chain), because
    at 76 A it decides whether the datasheet's 175 C is passed.
The heat path itself is run.py's: junction -> tab -> plated holes -> back copper -> soft pad -> frame.

Lines are PASS, FAIL or OPEN. OPEN is a shortfall that is measured and written down, which this script cannot
settle and the owner must: it is never printed as a pass, and it does not fail the run. DUAL.md has each.
"""
import math
import pathlib
import re
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True          # nothing is written beside the other scripts this one imports

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "board" / "channel"))  # layout.py takes helpers from the old board's scripts
sys.path.insert(0, str(ROOT / "board" / "dual"))  # first on the path: circuit.py is this board's

# ---- From the MOSFET's datasheet: Infineon IPB027N10N5, Final Data Sheet Rev. 2.4, 2017-07-11 (docs/datasheets/ipb027n10n5.pdf).
FET = "IPB027N10N5"
R_ON_25 = 2.7e-3  # ohm, most, 10 V on the gate, 100 A                                  [p4, table 4]
THETA_JC = 0.6  # C/W junction to case, most (typical 0.4)                              [p3, table 3]
T_J_MAX = 175.0  # C, the most the junction may ever be                                 [p3, table 2]
Q_SW_TYP, Q_GD_TYP, Q_GD_MAX = 36e-9, 23e-9, 34e-9  # C: "switching charge" and gate-to-drain charge at 100 A   [p4, table 6]
# The switching charge is what the gate must be given while the MOSFET is half on. Only a typical figure is given;
# the gate-to-drain part of it has a maximum 11 nC higher, so that is added:  [no reference for the sum, design decision]
Q_SW = Q_SW_TYP + (Q_GD_MAX - Q_GD_TYP)
V_DIODE = 1.2  # V across the body diode, most, at 100 A and 25 C (typical 0.92)        [p5, table 7]
Q_RR, Q_OSS = 332e-9, 189e-9  # C, most: the diode's stored charge (at 100 A, 100 A/us) and the output charge at 50 V   [p5 table 7, p4 table 6]
# On-resistance against temperature, as (C, times the 25 C value): the "max" line of diagram 9, p8, as run.py read it
# off the drawn page (2.70, 3.47, 4.45, 5.04, 5.69 mOhm): reading with a ruler, not data from Infineon.
R_ON_CURVE = ((25.0, 1.0), (75.0, 1.29), (125.0, 1.65), (150.0, 1.87), (175.0, 2.11))
R_ON_HOT = 1.65  # the factor at 125 C, our limit: see "WHY A FIXED FACTOR", below
# ---- From the gate driver's datasheet: TI DRV8353, SLVSDY6A (docs/datasheets/drv8353.pdf).
I_GATE_ON_RESET, I_GATE_OFF_RESET = 1.0, 2.0  # A: IDRIVEP and IDRIVEN after reset, 1111b   [p60 table 15, p61 table 16; the figures p13 and p14]
I_GATE_SIM08 = 0.3  # A, both ways: what sim/08_dead_time_and_overcurrent recommends (registers 0x343, 0x643), NOT what is set
# ---- From the shunt's datasheet: Bourns CSS2H-2512, REV. 01/26 (docs/datasheets/bourns_css2h-2512.pdf).
SHUNT_RATED = 6.0  # W for the 0.5 mOhm part, with its terminals at 70 C                [p1, "Power Rating @70 C", footnote 1]
# ---- The path, as run.py and board/channel/thermal.py. NO DATASHEET OR MEASUREMENT behind any of these.
K_COPPER = 390.0  # W/m/K                                                               [physical constant]
PLATING = 25e-6  # m of copper on the wall of each hole                                 [assumed, typical]
PAD_THICK, PAD_K = 0.5e-3, 3.0  # m and W/m/K: the soft insulating pad                  [assumed, typical]
T_FRAME = 50.0  # C, the frame on a warm day                                            [assumed]
T_J_LIMIT = 125.0  # C, our own limit                                                   [design decision, as run.py]
ISLAND_MOST = 12e-3 * 13.5e-3  # m2: the most back copper counted against the pad for one MOSFET, the old board's
#                                figure: heat does not spread far in thin copper        [no reference, design decision, as switchheat.py]
HEAT_PER_VOLUME = 2.0e6  # J/m3/C for the package and the board                         [assumed, as run.py]
C_PACKAGE = 10.06e-3 * 8.98e-3 * 4.44e-3 * HEAT_PER_VOLUME  # J/C: the D2PAK's body     [FET p10: E, D, A, middle of each range]
C_BOARD = 9.40e-3 * 10.80e-3 * 1.6e-3 * HEAT_PER_VOLUME  # J/C: the board under the tab's land   [FET p10: F2, F4]
COPPER_HEAT = 3.45e6  # J/m3/C: 385 J/kg/C x 8960 kg/m3                                 [physical constant]
VIA_SPLIT = 0.5  # the board's store hangs half-way down the holes                      [no reference, design decision, as run.py]
# ---- This board's currents: ../15_limits/README.md, and ../../board/features.md row O for the first two.
I_ALL_DAY, I_BURST = 30.0, 60.0  # A, the owner's decision of 2026-11-25
I_LIMIT, I_HOLD = 70.0, 76.0  # A: register 32 after reset; the most held with the rotor clamped (the comparators trip at 80 A)
CURRENTS = (I_ALL_DAY, I_BURST, I_LIMIT, I_HOLD)
# ---- Tolerances.
TOL_SUM = 0.005  # 0.5 %: the same sum done two ways (a formula; one PWM period added up in 5 ns steps)
TOL_STEADY = 0.001  # 0.1 %: nothing is approximated, only integrated
TOL_FOLLOW = 0.005  # 0.5 %: a fixed point by formula against a chain stepped until it stops moving
TOL_TIME = 0.03  # 3 %: the hand formula leaves out the back copper's small store (run.py's reason)
SETTLE = 300.0  # s: long enough for any case here to stop changing

ok = True
opens = []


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
    report(err < tolerance, f"{name:58s} sim {sim:8.3f}  hand {hand:8.3f} {unit:3s} diff {err:6.2%}  (tolerance {tolerance:.1%})")


# ---------------------------------------------------------------- 0. the board's own figures
print("Lesson 06 for the two-channel board: the MOSFETs' heat path at this board's currents")
print("0. What the board is, read from its files")
import circuit  # noqa: E402     (board/dual/circuit.py)

fets = [(ref, note_) for group, ref, _, value, _, _, _, note_ in circuit.PARTS if value == FET and group.startswith("power")]
other = [value for group, _, lib, value, _, _, _, _ in circuit.PARTS if group.startswith("power") and lib == "Transistor_FET:Q_NMOS_GDS" and value != FET]
report(len(fets) == 12 and not other, f"circuit.py: {len(fets)} MOSFETs of type {FET} in the two power stages, {len(other)} of any other type (the datasheet figures above are this type's)")
shunts = [value for _, _, _, value, _, _, _, note_ in circuit.PARTS if note_.startswith("shunt ")]
R_SHUNT = float(re.search(r"\s([\d.]+)m\s", shunts[0]).group(1)) * 1e-3
report(len(shunts) == 6 and len(set(shunts)) == 1 and shunts[0].startswith("CSS2H-2512R-L500"), f"circuit.py: {len(shunts)} shunts, '{shunts[0]}': {R_SHUNT * 1e3:.1f} mOhm")
V_BUS, V_TRIP = circuit.ENTRY["battery_V"], circuit.ENTRY["bus_trip_V"]
V_LOW = 36.0  # V, 12 cells empty: ../15_limits's low battery                           [owner's range, not in circuit.py]

top = (ROOT / "fpga" / "dual" / "rtl" / "dual_top.v").read_text()
HALF, DEAD = (int(re.search(rf"parameter {k} = (\d+)", top).group(1)) for k in ("HALF", "DEAD"))
CLOCK = float(re.search(r"clk is taken as (\d+) MHz", top).group(1)) * 1e6
F_PWM, T_DEAD = CLOCK / (2 * HALF), DEAD / CLOCK
never_written = "its reset values are used; chip select is held high" in top and re.search(r"assign cs_drv_n = 2'b11;", top)
report(abs(F_PWM - 20e3) < 1 and abs(T_DEAD - 417e-9) < 1e-9, f"dual_top.v: the counter runs 0 -> {HALF} -> 0 at {CLOCK / 1e6:.0f} MHz: {F_PWM / 1e3:.1f} kHz; dead time {DEAD} clocks = {T_DEAD * 1e9:.0f} ns")
if never_written:
    I_GATE_ON, I_GATE_OFF = I_GATE_ON_RESET, I_GATE_OFF_RESET
    note(f"dual_top.v holds the gate drivers' chip selects high for good: they run on their reset values, {I_GATE_ON:.0f} A on and {I_GATE_OFF:.0f} A off (DRV p60, p61).")
else:
    I_GATE_ON = I_GATE_OFF = I_GATE_SIM08
    report(False, "dual_top.v no longer says the gate driver is left at its reset values: this script does not know what it is set to. Taken as 0.3 A; read the new setting and put it here")
motor = re.search(r"^R_MOTOR, .* = ([\d.]+),", (ROOT / "sim" / "15_limits" / "run.py").read_text(), re.M)
R_MOTOR = float(motor.group(1))
note(f"sim/15_limits/run.py: the motor's winding is {R_MOTOR * 1e3:.0f} mOhm (ODrive D5065). Battery {V_LOW:.0f} to {V_BUS} V, trip {V_TRIP} V (circuit.ENTRY).")

N_VIAS, VIA_DRILL, BOARD_THICK, ISLAND_THICK, measured = 0, 0.3e-3, 1.6e-3, 70e-6, {}
try:
    _argv, sys.argv = sys.argv, sys.argv[:1]
    import layout as L  # noqa: E402     (board/dual/layout.py: its constants; it writes nothing when imported)
    import pcbnew  # noqa: E402
    sys.argv = _argv
    with tempfile.TemporaryDirectory() as tmp:  # a copy is read, never the file itself: layout.py may be rewriting it
        board = pcbnew.LoadBoard(shutil.copy(L.BOARD, tmp))
    mm = pcbnew.ToMM
    ISLAND_THICK = L.STACK["B.Cu"]
    BOARD_THICK = mm(board.GetDesignSettings().GetBoardThickness()) * 1e-3
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    back = [z for z in board.Zones() if z.IsOnLayer(pcbnew.B_Cu) and z.IsFilled()]
    refs = dict(fets)
    for fp in board.GetFootprints():
        if fp.GetReference() not in refs:
            continue
        tab = max(fp.Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
        under = [v for v in vias if v.GetNetname() == tab.GetNetname() and tab.GetBoundingBox().Contains(v.GetPosition())]
        zones = [z for z in back if z.GetNetname() == tab.GetNetname() and z.GetBoundingBox().Contains(fp.GetPosition())]
        sharing = sum(1 for g in board.GetFootprints() if g.GetReference() in refs and zones and zones[0].GetBoundingBox().Contains(g.GetPosition())
                      and refs[g.GetReference()].split()[0] == refs[fp.GetReference()].split()[0])
        area = zones[0].GetFilledArea() / 1e12 / max(1, sharing) if zones else 0.0  # mm2 of filled back copper for this MOSFET
        measured[fp.GetReference()] = (refs[fp.GetReference()], len(under), {mm(v.GetDrill()) for v in under}, area)
    if len(measured) != 12 or not all(a > 0 for _, _, _, a in measured.values()):
        raise RuntimeError(f"{len(measured)} of 12 MOSFETs are placed and {sum(a > 0 for _, _, _, a in measured.values())} have filled copper of their tab's net under them on the back;"
                           " is layout.py part-way through writing the board?")
    N_VIAS = min(n for _, n, _, _ in measured.values())
    drills = set().union(*(d for _, _, d, _ in measured.values()))
    VIA_DRILL = min(drills) * 1e-3 if drills else VIA_DRILL
    least_high = min(a for name, _, _, a in measured.values() if name.startswith("high"))
    least_low = min(a for name, _, _, a in measured.values() if name.startswith("low"))
    report(len(measured) == 12 and N_VIAS == 90 and drills == {0.3},
           f"dual.kicad_pcb, measured: {len(measured)} tabs, the fewest plated holes under one {N_VIAS} (hand figure below is for 90), drill {sorted(drills)} mm, board {BOARD_THICK * 1e3:.1f} mm")
    report(min(least_high, least_low) * 1e-6 >= ISLAND_MOST,
           f"dual.kicad_pcb, measured: filled back copper for one MOSFET, at least {least_high:.0f} mm2 high side (one island under three), {least_low:.0f} mm2 low side;"
           f" counted against the pad: {ISLAND_MOST * 1e6:.0f} mm2, no more")
    ISLAND = min(least_high * 1e-6, least_low * 1e-6, ISLAND_MOST)
    ISLAND_WHOLE = least_high * 1e-6
    note(f"back copper {ISLAND_THICK * 1e6:.0f} um (layout.py STACK; run.py's board had 35).")
except Exception as e:  # the layout is still being worked on: say so and stop being a pass
    report(False, f"the board file could not be measured ({type(e).__name__}: {e}); the holes and islands below are layout.py's intent (90 holes, 162 mm2), NOT what is on the board")
    N_VIAS, ISLAND, ISLAND_WHOLE = 90, ISLAND_MOST, ISLAND_MOST
C_ISLAND = ISLAND * ISLAND_THICK * COPPER_HEAT

BASE = {"plating": PLATING, "pad_thick": PAD_THICK, "pad_k": PAD_K, "island": ISLAND, "capacity": 1.0, "t_frame": T_FRAME}


# ---------------------------------------------------------------- the heat in one MOSFET
def r_on_factor(t_junction):
    """Diagram 9's max line as straight lines between the points read from it; carried on past 175 C at the last slope."""
    pts = R_ON_CURVE
    for (t0, f0), (t1, f1) in zip(pts, pts[1:]):
        if t_junction <= t1 or (t1, f1) == pts[-1]:
            return f0 + (f1 - f0) * (t_junction - t0) / (t1 - t0)


def edges(amps, v_bus, i_on, i_off):
    """Watts in the hard-switched MOSFET of a leg carrying a steady `amps`, from switching alone.

    Each edge: the gate needs Q_SW while the MOSFET has the whole battery across it and the current rising or
    falling in it, about half of V x I on average, for Q_SW / (gate current). Then, at every turn-on, it also carries
    the charge the partner's diode had stored and the charge of both output capacitances: V x (Qrr + Qoss).
    """
    return 0.5 * v_bus * amps * (Q_SW / i_on + Q_SW / i_off) * F_PWM + v_bus * (Q_RR + Q_OSS) * F_PWM


def still_share(amps, v_bus, r_motor):
    """Held still with one winding carrying the whole current: the share of each period that winding's node is high.

    That winding needs amps x R above the motor's star point, the other two (half the current each, the other way)
    half that below. The FPGA centres the three (foc_core2.v, "min-max injection"): all move down by a quarter of
    amps x R. So the node is high for 0.5 + 0.75 x amps x R / bus of each period.
    """
    r_loop = r_motor + R_SHUNT + R_ON_25 * R_ON_HOT
    return min(1.0, 0.5 + 0.75 * amps * r_loop / v_bus)


def heat_still(amps, share, factor=R_ON_HOT, v_bus=None, gate=None):
    """(hard-switched MOSFET, its partner): watts, a steady current, the hard-switched one conducting `share` of the time."""
    v_bus = V_BUS if v_bus is None else v_bus
    i_on, i_off = gate or (I_GATE_ON, I_GATE_OFF)
    dead = 2 * T_DEAD * F_PWM  # the share of each period the diode conducts: two dead times
    other = max(0.0, 1 - share - dead)
    hard = amps**2 * R_ON_25 * factor * share + edges(amps, v_bus, i_on, i_off)
    partner = amps**2 * R_ON_25 * factor * other + V_DIODE * amps * min(dead, 1 - share)
    return hard, partner


def heat_turning(amps, factor=R_ON_HOT, v_bus=None, gate=None):
    """Watts in one MOSFET, motor turning: a sine wave of this amplitude. Each MOSFET is the hard-switched one for half
    the turn and the partner for the other half, so it takes half of the leg's heat (part 1 checks that)."""
    v_bus = V_BUS if v_bus is None else v_bus
    i_on, i_off = gate or (I_GATE_ON, I_GATE_OFF)
    dead = 2 * T_DEAD * F_PWM
    mean = 2 * amps / math.pi  # the average size of a sine wave's current
    conduction = (amps / math.sqrt(2)) ** 2 * R_ON_25 * factor * (1 - dead)
    switching = 0.5 * v_bus * mean * (Q_SW / i_on + Q_SW / i_off) * F_PWM + v_bus * (Q_RR + Q_OSS) * F_PWM
    diode = V_DIODE * mean * dead
    return (conduction + switching + diode) / 2


def period_sum(amps, share, v_bus, factor=R_ON_HOT, step=5e-9):
    """The 'simulation' side of part 1: one PWM period laid out in 5 ns steps as the FPGA's commands make it, and the
    heat in each MOSFET added up step by step. Current out of the leg, so the high side is the hard-switched one.

    The FPGA's rule (pwm3.v, deadtime): each switch comes on T_DEAD late. With current flowing out, the node is low
    through both dead times (the low side's diode carries it), so for the node to be high for `share` of the period
    the high side is commanded on for share + T_DEAD x f of it.
    """
    period = 1 / F_PWM
    t = np.arange(0.0, period, step)
    command_high = t < (share + T_DEAD * F_PWM) * period
    since_high, since_low = t, t - (share + T_DEAD * F_PWM) * period
    high_on = command_high & (since_high >= T_DEAD)
    low_on = ~command_high & (since_low >= T_DEAD)
    diode = ~high_on & ~low_on
    r = R_ON_25 * factor
    p_high = np.where(high_on, amps**2 * r, 0.0)
    p_low = np.where(low_on, amps**2 * r, 0.0) + np.where(diode, V_DIODE * amps, 0.0)
    # the two edges of the high side: half of V x I for the time the gate takes, laid on top of its first and last steps on
    t_on, t_off = Q_SW / I_GATE_ON, Q_SW / I_GATE_OFF
    start, end = T_DEAD, (share + T_DEAD * F_PWM) * period
    p_high = p_high + np.where((t >= start) & (t < start + t_on), 0.5 * v_bus * amps, 0.0) + np.where((t >= end - t_off) & (t < end), 0.5 * v_bus * amps, 0.0)
    charge = v_bus * (Q_RR + Q_OSS)  # joules, once a period
    return (p_high.sum() * step + charge) * F_PWM, p_low.sum() * step * F_PWM


def cycle_sum(amps, modulation=0.9, lag=math.radians(20), n=3600):
    """The 'simulation' side for a turning motor: the high-side MOSFET's heat at 3600 angles of one electrical turn,
    each a steady current of amps x sin(angle - lag) at that angle's duty, averaged. Tests 'each takes half'."""
    total = 0.0
    for k in range(n):
        angle = 2 * math.pi * (k + 0.5) / n
        i, node_high = amps * math.sin(angle - lag), 0.5 + 0.5 * modulation * math.sin(angle)
        dead = 2 * T_DEAD * F_PWM
        if i >= 0:  # out of the leg: the high side is hard-switched and conducts while the node is high
            total += heat_still(i, node_high - dead / 2)[0]
        else:  # into the leg: the high side is the partner; its diode holds the node high through the dead times
            total += heat_still(-i, 1 - node_high - dead / 2)[1]
    return total / n


# ---------------------------------------------------------------- the path
def via_resistance(plating):
    wall = math.pi * ((VIA_DRILL / 2) ** 2 - (VIA_DRILL / 2 - plating) ** 2)
    return BOARD_THICK / (K_COPPER * wall) / N_VIAS


def links(p):
    return THETA_JC, via_resistance(p["plating"]), p["pad_thick"] / (p["pad_k"] * p["island"])


def chain_of(p, store_at):
    """(resistances, capacities, C/W between the junction and node 0).

    'junction': run.py's chain. The whole D2PAK's store sits at the junction: too slow for short bursts (its check 4).
    'case':     the D2PAK's store sits at its tab, and the junction is always (watts x 0.6 C/W) above it: no store
                inside the MOSFET at all, so too FAST. The real part lies between the two.
    """
    r_jc, r_via, r_pad = links(p)
    caps = [c * p["capacity"] for c in (C_PACKAGE, C_BOARD, C_ISLAND)]
    if store_at == "junction":
        return [r_jc + VIA_SPLIT * r_via, (1 - VIA_SPLIT) * r_via, r_pad], caps, 0.0
    return [VIA_SPLIT * r_via, (1 - VIA_SPLIT) * r_via, r_pad], caps, r_jc


def junction_of(node0, watts_fn, r_above):
    """The junction's temperature and the heat, given node 0. With r_above > 0 the heat depends on the junction, which
    sits watts x r_above over node 0: a few rounds settle it (each round changes it by under a tenth of the last)."""
    t_j = node0
    for _ in range(8 if r_above else 1):
        watts = watts_fn(t_j)
        t_j = node0 + watts * r_above
    return t_j, watts_fn(t_j)


def simulate(chain, t_cold, start, segments, step=0.01):
    """Step a chain through time. Returns times, the junction's temperature, and the nodes' last temperatures."""
    resistances, capacities, r_above = np.array(chain[0]), np.array(chain[1]), chain[2]
    times, junction, t0, y = [], [], 0.0, np.array(start, dtype=float)
    for seconds, watts_fn in segments:
        def rate(_t, temp, watts_fn=watts_fn):
            _, watts = junction_of(temp[0], watts_fn, r_above)
            flow = (temp - np.append(temp[1:], t_cold)) / resistances
            return (np.append(watts, flow[:-1]) - flow) / capacities

        grid = np.linspace(0.0, seconds, max(2, int(round(seconds / step)) + 1))
        sol = solve_ivp(rate, (0.0, seconds), y, method="Radau", t_eval=grid, rtol=1e-9, atol=1e-9)
        times.append(t0 + sol.t)
        junction.append(np.array([junction_of(n0, watts_fn, r_above)[0] for n0 in sol.y[0]]))
        t0, y = t0 + seconds, sol.y[:, -1]
    return np.concatenate(times), np.concatenate(junction), y


def settle(chain, t_cold, watts_fn):
    """(junction temperature, node temperatures) after a long time at a steady heat, starting cold."""
    _, junction, nodes = simulate(chain, t_cold, [t_cold] * 3, [(SETTLE, watts_fn)], step=SETTLE)
    return junction[-1], nodes


def time_to(chain, t_cold, target, before_fn, during_fn, length=120.0):
    """Simulation: steady at one heat, then another; seconds until the junction reaches target (inf if never in 120 s)."""
    _, start = settle(chain, t_cold, before_fn)
    t, junction, _ = simulate(chain, t_cold, start, [(length, during_fn)], step=0.005)
    above = np.nonzero(junction >= target)[0]
    if len(above) == 0:
        return math.inf
    i = above[0]
    return 0.0 if i == 0 else float(np.interp(target, junction[i - 1:i + 1], t[i - 1:i + 1]))


def two_store_time(chain, target, watts_before, watts_during, t_frame):
    """Hand figure, run.py's: the chain with the back copper's store left out is two stores, so node 0 follows the sum
    of two exponentials whose rates are the roots of a quadratic. The junction is node 0 plus (watts x r_above). The
    time it reaches target is found by halving an interval on that formula; nothing is stepped through time."""
    (r1, r2, r3), (c1, c2, _), r_above = chain
    r_b = r2 + r3
    a, b, c = 1 / (r1 * c1), 1 / (r1 * c2), 1 / (r_b * c2)
    root = math.sqrt((a + b + c) ** 2 - 4 * a * c)
    rates = [(-(a + b + c) + root) / 2, (-(a + b + c) - root) / 2]
    shape = [(rate + a) / a for rate in rates]
    step_w = watts_before - watts_during
    x1, x2 = step_w * (r1 + r_b), step_w * r_b
    k2 = (x2 - shape[0] * x1) / (shape[1] - shape[0])
    k1 = x1 - k2
    final = t_frame + watts_during * (r1 + r_b + r_above)
    if final <= target:
        return math.inf

    def junction(t):
        return final + k1 * math.exp(rates[0] * t) + k2 * math.exp(rates[1] * t)

    if junction(0.0) >= target:
        return 0.0
    low, high = 0.0, 120.0
    while high - low > 1e-6:
        mid = (low + high) / 2
        low, high = (mid, high) if junction(mid) <= target else (low, mid)
    return low


def follow_steady(fixed_watts, i2r_25, r_total, t_frame):
    """Hand figure: where the junction settles when the on-resistance follows it. On each straight piece of diagram 9
    the factor is f0 + s x (T - t0), so  T = frame + path x (fixed + i2r x (f0 + s x (T - t0)))  is one line to
    solve for T. The answer is the one that lies on its own piece. inf: the heat grows faster than it leaves."""
    pts = R_ON_CURVE
    for k, ((t0, f0), (t1, f1)) in enumerate(zip(pts, pts[1:])):
        s = (f1 - f0) / (t1 - t0)
        gain = r_total * i2r_25 * s
        if gain >= 1:
            return math.inf
        t = (t_frame + r_total * (fixed_watts + i2r_25 * (f0 - s * t0))) / (1 - gain)
        if t <= t1 or k == len(pts) - 2:
            return t


def constant(watts):
    return lambda _t: watts


def seconds_text(n):
    return "never" if math.isinf(n) else "at once" if n == 0 else f"{n:.1f} s"


# ---------------------------------------------------------------- 1. the heat
print(f"1. The heat in one MOSFET, full battery ({V_BUS} V). Hand: a formula. 'Simulation': one PWM period in 5 ns steps, added up.")
note("A check of the sums (the shares of a period, the dead times), not of the parts: both sides use the same datasheet figures.")
note(f"on-resistance {R_ON_25 * 1e3:.1f} mOhm x {R_ON_HOT} (at 125 C); gate charge while half on {Q_SW * 1e9:.0f} nC: {Q_SW / I_GATE_ON * 1e9:.0f} ns on, {Q_SW / I_GATE_OFF * 1e9:.0f} ns off;"
     f" diode {V_DIODE} V for 2 x {T_DEAD * 1e9:.0f} ns; stored charge {(Q_RR + Q_OSS) * 1e9:.0f} nC a period")
share_76 = still_share(I_HOLD, V_BUS, R_MOTOR)
by_hand_share = 0.5 + 0.75 * 76 * (0.039 + 0.0005 + 0.0027 * 1.65) / 50.4
report(abs(share_76 - by_hand_share) < 1e-9 and abs(by_hand_share - 0.550) < 0.001,
       f"held still at 76 A, the loaded winding's node is high for 0.5 + 0.75 x 76 A x (39 + 0.5 + 4.46) mOhm / 50.4 V = {by_hand_share:.3f} of each period; computed {share_76:.3f}")
hard_hand, partner_hand = heat_still(I_HOLD, share_76)
hard_sim, partner_sim = period_sum(I_HOLD, share_76, V_BUS)
check("76 A held still, this motor: the hard-switched MOSFET", hard_sim, hard_hand, TOL_SUM, "W")
check("76 A held still, this motor: its partner", partner_sim, partner_hand, TOL_SUM, "W")
by_hand_hard = 76**2 * 2.7e-3 * 1.65 * 0.550 + 0.5 * 50.4 * 76 * (47e-9 / 1 + 47e-9 / 2) * 20e3 + 50.4 * 521e-9 * 20e3
report(abs(hard_hand - by_hand_hard) < 0.05, f"the same by hand: 76^2 x 2.7 mOhm x 1.65 x 0.550 = 14.15 W conducting + 1/2 x 50.4 V x 76 A x 70.5 ns x 20 kHz = 2.70 W at the edges"
                                             f" + 50.4 V x 521 nC x 20 kHz = 0.53 W of stored charge = {by_hand_hard:.2f} W; computed {hard_hand:.2f} W")
check("76 A turning: one MOSFET (half of a leg's heat)", cycle_sum(I_HOLD), heat_turning(I_HOLD), TOL_SUM, "W")
note("('turning' means fast enough that a MOSFET's 3 s of heat store smooths the sine wave out: several electrical turns a second, some tens of rpm with 7 pole pairs.)")
one_all = heat_still(I_HOLD, 1.0)[0]
note(f"the bound run.py calls 'one MOSFET takes it all' (duty 1, with its switching heat kept): {one_all:.1f} W at 76 A. Not reachable held still with this motor: see part 4.")

# ---------------------------------------------------------------- 2. the path and the steady temperatures
r_jc, r_via, r_pad = links(BASE)
r_total = r_jc + r_via + r_pad
print(f"2. Steady junction temperature, frame at {T_FRAME:.0f} C. Hand: frame + watts x the path. Simulation: the three-store chain, stepped for {SETTLE:.0f} s.")
by_hand_path = 0.6 + 190.0 / 90 + 0.5e-3 / (3 * 162e-6)
report(abs(r_total - by_hand_path) < 0.02, f"the path by hand: 0.6 (junction to tab) + 190 C/W a hole / 90 holes = 2.11 + 0.5 mm / (3 W/m/K x 162 mm2) = 1.03: {by_hand_path:.2f} C/W; computed {r_total:.2f}"
                                           f" (run.py's own figure; its README's 3.54 is the earlier MOSFET's)")
note("WHY A FIXED FACTOR: the on-resistance is taken at 1.65 times, its value at 125 C. For the question 'is 125 C passed?' that is exact: if the answer")
note("with 1.65 is under 125 C the true junction is cooler still, and if it is over, hotter still. Part 4 lets the resistance follow the temperature.")
note("A wiring test, as run.py says of its own: a chain's steady state is the sum of its resistances whatever its stores hold.")
chain_j, chain_c = chain_of(BASE, "junction"), chain_of(BASE, "case")
steady, verdicts = {}, []
for amps in CURRENTS:
    share = still_share(amps, V_BUS, R_MOTOR)
    for name, watts in ((f"{amps:.0f} A, motor turning", heat_turning(amps)),
                        (f"{amps:.0f} A, held still, this motor (share {share:.3f})", heat_still(amps, share)[0]),
                        (f"{amps:.0f} A, held still, one MOSFET takes it all", heat_still(amps, 1.0)[0])):
        hand = T_FRAME + watts * r_total
        sim = settle(chain_j if amps != I_HOLD else chain_c, T_FRAME, constant(watts))[0]  # the 76 A rows also test the second chain
        steady[name] = (watts, hand)
        check(f"{name} ({watts:.2f} W)", sim, hand, TOL_STEADY, "C")

print(f"3. Does the lesson's claim hold on this board? Each line is a steady temperature from part 2 against our {T_J_LIMIT:.0f} C.")
for amps, promise in ((I_ALL_DAY, "all day (features.md, row O)"), (I_BURST, "the lesson's claim: 'never past 125 C, however long it lasts'")):
    worst_name = f"{amps:.0f} A, held still, one MOSFET takes it all"
    watts, t = steady[worst_name]
    report(t <= T_J_LIMIT, f"{amps:.0f} A, {promise}: even with one MOSFET taking it all, {watts:.1f} W -> {t:.0f} C, {T_J_LIMIT - t:.0f} C under the limit; turning {steady[f'{amps:.0f} A, motor turning'][1]:.0f} C")
for amps, what in ((I_LIMIT, "the FPGA's own limit on a winding (register 32 after reset)"), (I_HOLD, "the most the board holds (sim/15_limits)")):
    share = still_share(amps, V_BUS, R_MOTOR)
    turning_t = steady[f"{amps:.0f} A, motor turning"][1]
    watts, t = steady[f"{amps:.0f} A, held still, this motor (share {share:.3f})"]
    report(max(t, turning_t) <= T_J_LIMIT, f"{amps:.0f} A, {what}, with sim/15's motor: turning {turning_t:.0f} C; held still {watts:.1f} W -> {t:.0f} C,"
                                           f" {T_J_LIMIT - t:.0f} C under the limit. The frame may be at most {T_J_LIMIT - watts * r_total:.0f} C")
    watts, t = steady[f"{amps:.0f} A, held still, one MOSFET takes it all"]
    if t > T_J_LIMIT:
        still_open(f"{amps:.0f} A with one MOSFET taking it all: {watts:.1f} W -> {t:.0f} C steady, {t - T_J_LIMIT:.0f} C OVER our limit. Part 4 says when a MOSFET's share gets that large, and how long it takes")

# ---------------------------------------------------------------- 4. 76 A: how long, and what share
print(f"4. {I_HOLD:.0f} A: what sim/15_limits left open. Frame at {T_FRAME:.0f} C.")
print("   a. How large may one MOSFET's share be? Hand only: the share at which the steady temperature is exactly 125 C.")
for v_bus in (V_BUS, V_LOW):
    room = (T_J_LIMIT - T_FRAME) / r_total - edges(I_HOLD, v_bus, I_GATE_ON, I_GATE_OFF)
    share_limit = room / (I_HOLD**2 * R_ON_25 * R_ON_HOT)
    r_limit = (share_limit - 0.5) * v_bus / (0.75 * I_HOLD)  # the whole loop: winding, wire, shunt and one MOSFET
    r_motor_limit = r_limit - R_SHUNT - R_ON_25 * R_ON_HOT
    check_t = T_FRAME + heat_still(I_HOLD, still_share(I_HOLD, v_bus, r_motor_limit), v_bus=v_bus)[0] * r_total
    report(abs(check_t - T_J_LIMIT) < 0.01 and share_limit > still_share(I_HOLD, v_bus, R_MOTOR),
           f"battery {v_bus:.1f} V: 125 C is reached at a share of {share_limit:.3f}, which a winding and its wire of {r_motor_limit * 1e3:.0f} mOhm gives held still at {I_HOLD:.0f} A."
           f" sim/15's motor is {R_MOTOR * 1e3:.0f} mOhm: share {still_share(I_HOLD, v_bus, R_MOTOR):.3f}")
    if v_bus == V_BUS:
        R_MOTOR_LIMIT = r_motor_limit
still_open(f"a motor of more than about {R_MOTOR_LIMIT * 1e3:.0f} mOhm a winding (wire included), held still at {I_HOLD:.0f} A, takes a MOSFET over 125 C on a 50 C frame, and"
           " NOTHING STOPS IT: the FPGA does not read the board's two thermistors (dual_top.v: 'NOT HERE YET: ... temperature readings')")

print("   b. The bound, one MOSFET taking it all: seconds from steady turning at 30 A until 125 C. Hand: two stores by formula. Simulation: three stores, stepped.")
note("Two chains bracket the real MOSFET: the D2PAK's store at its junction (run.py's; too slow) and at its tab (too fast).")
p30 = heat_turning(I_ALL_DAY)
bracket = {}
for label, chain in (("store at the junction", chain_j), ("store at the tab", chain_c)):
    hand = two_store_time(chain, T_J_LIMIT, p30, one_all, T_FRAME)
    sim = time_to(chain, T_FRAME, T_J_LIMIT, constant(p30), constant(one_all))
    bracket[label] = sim
    check(f"76 A, one MOSFET takes it all, to 125 C, {label}", sim, hand, TOL_TIME, "s")
print("   c. The same with the frame at 100 C and sim/15's motor (the real share): a finite time for a case that can happen.")
this_motor = heat_still(I_HOLD, share_76)[0]
hot = {}
for label, chain in (("store at the junction", chain_j), ("store at the tab", chain_c)):
    hand = two_store_time(chain, T_J_LIMIT, p30, this_motor, 100.0)
    sim = time_to(chain, 100.0, T_J_LIMIT, constant(p30), constant(this_motor))
    hot[label] = sim
    check(f"76 A held still, this motor, frame 100 C, to 125 C, {label}", sim, hand, TOL_TIME, "s")

print("   d. The on-resistance following the junction (diagram 9). Hand: a fixed point by formula. Simulation: the chain, with the heat")
print("      worked out from the junction's own temperature at every step, run until it stops moving.")
follow = {}
for name, share in (("this motor", share_76), ("one MOSFET takes it all", 1.0)):
    fixed = edges(I_HOLD, V_BUS, I_GATE_ON, I_GATE_OFF)
    i2r = I_HOLD**2 * R_ON_25 * share
    hand = follow_steady(fixed, i2r, r_total, T_FRAME)
    watts_fn = lambda t, share=share: heat_still(I_HOLD, share, factor=r_on_factor(t))[0]  # noqa: E731
    sim = settle(chain_j, T_FRAME, watts_fn)[0]
    follow[name] = sim
    check(f"76 A held still, {name}, resistance following", sim, hand, TOL_FOLLOW, "C")
    fixed_t = T_FRAME + heat_still(I_HOLD, share)[0] * r_total
    note(f"{name}: {sim:.0f} C with the resistance following, {fixed_t:.0f} C with the fixed 1.65: {'cooler, as it must be under 125 C' if sim < fixed_t else 'hotter, as it must be over 125 C'}")
report(follow["this motor"] < T_J_LIMIT, f"76 A held still with sim/15's motor settles at {follow['this motor']:.0f} C: under 125 C for ever, on a frame at {T_FRAME:.0f} C")
to_max = {}
for label, chain in (("store at the junction", chain_j), ("store at the tab", chain_c)):
    watts_fn = lambda t: heat_still(I_HOLD, 1.0, factor=r_on_factor(t))[0]  # noqa: E731
    before = lambda t: heat_turning(I_ALL_DAY, factor=r_on_factor(t))  # noqa: E731
    to_max[label] = (time_to(chain, T_FRAME, T_J_LIMIT, before, watts_fn), time_to(chain, T_FRAME, T_J_MAX, before, watts_fn))
over_max = follow["one MOSFET takes it all"] > T_J_MAX
note(f"NOT CHECKED BY HAND (no formula for a time when the heat follows the temperature): with one MOSFET taking it all, 125 C after "
     f"{to_max['store at the tab'][0]:.1f} to {to_max['store at the junction'][0]:.1f} s and the datasheet's {T_J_MAX:.0f} C after "
     f"{seconds_text(to_max['store at the tab'][1])} to {seconds_text(to_max['store at the junction'][1])}.")
if over_max:
    still_open(f"76 A with one MOSFET taking it all settles at {follow['one MOSFET takes it all']:.0f} C, OVER the datasheet's {T_J_MAX:.0f} C (FET p3): the part's own maximum, not only ours."
               f" The curve read off the page ends at 175 C; past it the line is carried on straight")

print(f"FINDING the lesson's claim holds on this board: 60 A never passes {T_J_LIMIT:.0f} C on a {T_FRAME:.0f} C frame, in any of the three cases"
      f" ({steady['60 A, motor turning'][1]:.0f}, {steady[f'60 A, held still, this motor (share {still_share(60.0, V_BUS, R_MOTOR):.3f})'][1]:.0f} and"
      f" {steady['60 A, held still, one MOSFET takes it all'][1]:.0f} C).")
print(f"FINDING 76 A, which sim/15_limits called short-term: with that lesson's motor it may last for ever on a {T_FRAME:.0f} C frame ({follow['this motor']:.0f} C held still,"
      f" {steady['76 A, motor turning'][1]:.0f} C turning), but the frame may then be no hotter than {T_J_LIMIT - this_motor * r_total:.0f} C."
      f" With one MOSFET taking it all it passes {T_J_LIMIT:.0f} C after {bracket['store at the tab']:.1f} to {bracket['store at the junction']:.1f} s.")

# ---------------------------------------------------------------- 5. the gate drive setting
print("5. What the gate drive setting is worth in heat. The FPGA leaves the driver at 1 A on, 2 A off; sim/08 recommends 0.3 A both ways.")
slow = (I_GATE_SIM08, I_GATE_SIM08)
AS_SET, AS_SIM08 = "as set (1 A, 2 A)", "sim/08's 0.3 A"
edge_fast, edge_slow = edges(I_HOLD, V_BUS, I_GATE_ON, I_GATE_OFF), edges(I_HOLD, V_BUS, *slow)
by_hand_slow = 0.5 * 50.4 * 76 * (2 * 47e-9 / 0.3) * 20e3 + 50.4 * 521e-9 * 20e3
report(abs(edge_slow - by_hand_slow) < 0.05, f"switching heat at 76 A and 0.3 A of gate drive by hand: 1/2 x 50.4 V x 76 A x 2 x 157 ns x 20 kHz + 0.53 W = {by_hand_slow:.1f} W; computed {edge_slow:.1f} W"
                                             f" (as set now: {edge_fast:.1f} W)")
gate_rows = {}
for amps in (I_BURST, I_HOLD):
    share = still_share(amps, V_BUS, R_MOTOR)
    for label, gate in ((AS_SET, None), (AS_SIM08, slow)):
        watts = heat_still(amps, share, gate=gate)[0]
        hand = T_FRAME + watts * r_total
        sim = settle(chain_j, T_FRAME, constant(watts))[0]
        gate_rows[(amps, label)] = hand
        check(f"{amps:.0f} A held still, this motor, gate drive {label} ({watts:.1f} W)", sim, hand, TOL_STEADY, "C")
if gate_rows[(I_HOLD, AS_SIM08)] > T_J_LIMIT:
    still_open(f"if the gate drive is ever set to sim/08's recommended 0.3 A, 76 A held still goes from {gate_rows[(I_HOLD, AS_SET)]:.0f} C to"
               f" {gate_rows[(I_HOLD, AS_SIM08)]:.0f} C, over our limit; 60 A from {gate_rows[(I_BURST, AS_SET)]:.0f} to"
               f" {gate_rows[(I_BURST, AS_SIM08)]:.0f} C. sim/08 chose 0.3 A for reasons this lesson does not test (the bump on the off gate; voltage spikes)."
               " The two lessons now pull opposite ways and the setting needs deciding with both in view")

# ---------------------------------------------------------------- 6. the whole board
print("6. Twelve MOSFETs and six shunts on one frame. Hand only: watts, added up. NOT a temperature: the frame is not modelled.")


def channel_heat(amps, turning):
    if turning:
        fets_w = 6 * heat_turning(amps)
        shunts_w = 3 * (amps / math.sqrt(2)) ** 2 * R_SHUNT
    else:  # one winding carries it all, the other two half each, the other way. Their nodes are LOW for the share the
        # loaded one's is high (the three are centred), and with the current coming in it is the low side that is
        # hard-switched and conducts then: the same share in all three legs.
        share = still_share(amps, V_BUS, R_MOTOR)
        fets_w = sum(sum(heat_still(i, share)) for i in (amps, amps / 2, amps / 2))
        shunts_w = (amps**2 + 2 * (amps / 2) ** 2) * R_SHUNT
    return fets_w, shunts_w


for label, amps, turning in (("both channels turning at 30 A", I_ALL_DAY, True), ("both channels turning at 60 A", I_BURST, True), ("both channels turning at 76 A", I_HOLD, True),
                             ("both channels held still at 76 A", I_HOLD, False)):
    fets_w, shunts_w = channel_heat(amps, turning)
    note(f"{label}: MOSFETs {2 * fets_w:.0f} W + shunts {2 * shunts_w:.1f} W = {2 * (fets_w + shunts_w):.0f} W into the frame")
shunt_w = I_HOLD**2 * R_SHUNT
report(shunt_w <= SHUNT_RATED, f"the loaded winding's shunt at 76 A held still: 76^2 x 0.5 mOhm = {shunt_w:.2f} W, of {SHUNT_RATED:.0f} W rated with its terminals at 70 C (Bourns p1)."
                               " Not covered: its terminals' temperature on this board")
still_open(f"the frame is ASSUMED to stay at {T_FRAME:.0f} C. With both channels at 76 A it takes in about {2 * sum(channel_heat(I_HOLD, False)):.0f} W, and 76 A held still needs it under"
           f" {T_J_LIMIT - this_motor * r_total:.0f} C. What frame does that is not worked out anywhere")

# ---------------------------------------------------------------- 7. sensitivity
print("7. Sensitivity: each assumed figure changed, the rest left alone. NOT checked against anything: it shows which guess matters most.")
note(f"Steady junction temperature, fixed 1.65, sim/15's motor held still.{'':22s} path    60 A     76 A   76 A, one takes all")
ROWS = [("plating", "hole plating", "{:.1f} um", 1e6, (0.5, 2.0)), ("pad_thick", "pad thickness", "{:.2f} mm", 1e3, (0.5, 2.0)), ("pad_k", "pad conductivity", "{:.1f} W/m/K", 1.0, (0.5, 2.0)),
        ("island", "back copper counted", "{:.0f} mm2", 1e6, (ISLAND_WHOLE / ISLAND,)), ("t_frame", "frame temperature", "{:.0f} C", 1.0, (0.5, 1.5, 2.0))]


def table_row(label, p, v_bus=V_BUS):
    total = sum(links(p))
    temps = [p["t_frame"] + heat_still(a, s, v_bus=v_bus)[0] * total for a, s in ((I_BURST, still_share(I_BURST, v_bus, R_MOTOR)), (I_HOLD, still_share(I_HOLD, v_bus, R_MOTOR)), (I_HOLD, 1.0))]
    note(f"{label:76s} {total:5.2f} " + " ".join(f"{x:6.0f} C" for x in temps))
    return temps[1]


table = {"as assumed": table_row("as assumed", BASE)}
for key, name, fmt, scale, factors in ROWS:
    for factor in factors:
        p = dict(BASE, **{key: BASE[key] * factor})
        label = f"{name} {fmt.format(p[key] * scale)}"
        table[label] = table_row(label, p)
table[f"battery at the trip, {V_TRIP} V"] = table_row(f"battery at the trip, {V_TRIP} V (more switching heat, a smaller share)", BASE, v_bus=V_TRIP)
table[f"battery low, {V_LOW:.0f} V"] = table_row(f"battery low, {V_LOW:.0f} V (less switching heat, a larger share)", BASE, v_bus=V_LOW)
over = [k for k, t in table.items() if t > T_J_LIMIT]
print(f"FINDING of {len(table) - 1} changes, {len(over)} take 76 A held still (sim/15's motor) past {T_J_LIMIT:.0f} C: " + "; ".join(f"{k} ({table[k]:.0f} C)" for k in over) + "."
      f" As assumed it is {table['as assumed']:.0f} C: {T_J_LIMIT - table['as assumed']:.0f} C of margin, less than any one of them moves it.")

# ---------------------------------------------------------------- the plot
lead, burst, tail = 2.0, 40.0, 15.0
fig, ax = plt.subplots(figsize=(10, 6))
for label, watts, style in ((f"this motor ({R_MOTOR * 1e3:.0f} mOhm): {this_motor:.1f} W in the worst MOSFET", this_motor, "-"), (f"one MOSFET takes it all: {one_all:.1f} W", one_all, "--")):
    for chain, colour, where in ((chain_j, "tab:blue", "store at the junction"), (chain_c, "tab:red", "store at the tab")):
        _, start = settle(chain, T_FRAME, constant(p30))
        t, junction, _ = simulate(chain, T_FRAME, start, [(lead, constant(p30)), (burst, constant(watts)), (tail, constant(p30))], step=0.02)
        ax.plot(t - lead, junction, c=colour, ls=style, label=f"{label}; {where}")
_, start = settle(chain_j, T_FRAME, lambda t: heat_turning(I_ALL_DAY, factor=r_on_factor(t)))
t, junction, _ = simulate(chain_j, T_FRAME, start, [(lead, lambda t: heat_turning(I_ALL_DAY, factor=r_on_factor(t))), (burst, lambda t: heat_still(I_HOLD, 1.0, factor=r_on_factor(t))[0]),
                                                    (tail, lambda t: heat_turning(I_ALL_DAY, factor=r_on_factor(t)))], step=0.02)
ax.plot(t - lead, junction, c="k", ls=":", label="one MOSFET takes it all, on-resistance following temperature")
for level, text in ((T_J_MAX, "175 C: the datasheet's maximum"), (T_J_LIMIT, "125 C: our own limit"), (T_FRAME, "frame: 50 C, assumed")):
    ax.axhline(level, c="gray", ls=":")
    ax.text(-lead, level + 1.5, text, ha="left", fontsize=9)
ax.set(xlabel="time since the current went to 76 A (s)", ylabel="junction temperature (C)", ylim=(40, 200),
       title=f"Two-channel board: turning at 30 A, then 76 A held still for {burst:.0f} s, then back ({FET})")
ax.legend(loc="lower center", fontsize=8)
fig.tight_layout()
fig.savefig(HERE / "dual_heat_path.png", dpi=110)

print(f"{len(opens)} lines above say OPEN: shortfalls for the owner to settle, not passes. DUAL.md has each. {'No line says FAIL.' if ok else 'AT LEAST ONE LINE SAYS FAIL.'}")
sys.exit(0 if ok else 1)
