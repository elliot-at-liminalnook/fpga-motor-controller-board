#!/usr/bin/env python3
"""Lesson 13 on the two-channel board: what keeps the bus under 80 V when braking pushes it up and the battery lets go?

Lesson 13 (run.py, README.md) was written for the single-channel board. Its claim: three circuits, each stepping in
above the last, keep the bus (the board's supply) under the 80 V its parts are rated for: the brake resistor's switch
(57.4 V), a hardware over-voltage trip (60.3 V) and the surge diode (from 64.4 V).

Both brake loads disconnected, for comparison with the automatic clamps
in lesson 25. Only the trip and surge diode remain effective. A supply
that rejects charge, a disconnect or a blown fuse removes the battery
as well. What absorbs the stored energy in this fault?

Three things are different from the old board, and each makes it harder:
  1. two motors can brake at once into one bus, and each may carry 76 A (sim/15_limits) where the old lesson took 30 A
     of bus current. The bus has twice the capacitors, but up to 3.5 times the current;
  2. the trip's filter. The old board's comparator watched 162 k + 162 k over 10 k with a 1 nF filter (10 us). Until
     2026-12-10 this board's watched the divider the converter reads, VBUS_SENSE, with its 100 nF filter:
     3.2 kohm x 100 nF = 0.32 ms, and this lesson found the bus passing 80 V in its worst case (81.1 V). Since the audit
     (board/decisions.md 41 j) each comparator has a divider of its own again, M<n>_OV_SENSE: 41.2 k + 41.2 k over 3.3 k
     with 1 nF, 3.2 us, and its five resistors are 0.1 % parts. This script runs BOTH: the circuit as drawn, and the
     comparator moved back onto the converter's divider ("before the audit", values read from circuit.py too);
  3. the motor is turning fast when it brakes hard, and its own voltage (back-EMF) keeps pushing current into the bus
     while the windings run down after the trip. The old lesson counted only the windings' stored energy.

Every value of the circuit is read from board/dual/circuit.py when this runs, found by net name (the comparator on
M<n>_OV_TRIP_REF, the divider from VBUS to whatever it watches), never typed. The motor is lesson 15's (ODrive D5065
figures); the speeds and the largest currents are lesson 15's results (its README's table).

WHAT IS SIMULATED (ngspice), in two stages, because the bridge changes from "switching under the FPGA's control" to
"all six MOSFETs off" at the trip:
  stage 1  from the moment the battery lets go until the gates are off. The braking bridges are a source of CONSTANT
           POWER into the bus (the FPGA holds the motor's current and the speed does not change in half a millisecond,
           so torque x speed is fixed). The bus is the bulk capacitors with their series resistance; the divider, its
           filter capacitor and the surge diode are the parts as drawn. The trip is taken at the moment the divided
           voltage crosses the comparator's level, plus the delay of the comparator and the gate driver.
  stage 2  from there on: each braking motor is three windings (L, R and a sine source for its back-EMF, at a fixed
           speed) starting with the currents they carried, and the twelve MOSFETs are their built-in diodes. The bus
           capacitors start at stage 1's voltage. Run at six rotor angles; the highest result is used.
Each figure is worked out by hand first and compared. The script fails (exit code 1) if hand and simulation differ by
more than the tolerance printed, or if the circuit as drawn lets the bus pass 80 V.

Documents (PDF pages; the files are in docs/datasheets):
  DRV = TI DRV8353, SLVSDY6A: p10 "Power supply pin voltage (VM)" 80 V absolute maximum; VDRAIN 102 V; buck VIN 100 V
  TVS = Vishay SMBJ5.0A thru SMBJ188A, doc. 88392: p2 row SMBJ58A: breaks down 64.4 to 71.2 V at 1 mA, 93.6 V at
        6.4 A; p1: 600 W peak for a pulse that halves in 1 ms
  FET = Infineon IPB027N10N5 rev. 2.4: p4 100 V breakdown at least; p5 diode 0.92 V typical at 100 A
  CMP = TI LM339LV, SNOSDA4D: p8 input offset 3 mV at most over temperature; p9 delay 600 ns typical
  BK3 = TI TLV62569, SLVSDG1C: p4 feedback voltage 0.588 to 0.612 V (it sets the 3.3 V rail the trip level hangs on)
  AMP = TI INA240: its inputs follow the motor wires; 80 V is the top of its recommended range (p4: common-mode input -4 to 80 V)
  CAP = Panasonic ZSU sheet (panasonic_zsu.pdf): p2 EEHZS1K101UP is rated 80 V; p1 surge voltage 1.25 x rated, but only
        at 15 to 35 C. No figure is given outside that range, so the limit here stays 80 V.
  Delays and the MOSFET diode's model are sim/14_closed_loop/netlist.py's figures (PART), with its pages.

Resistor tolerances are read from each value string in circuit.py ("41.2k 0.1%", "453k 1%"). A resistor whose value
states none is taken as 1 % and the output says so: that is how the converter's divider is worked in "before the audit".
ASSUMED, with no datasheet behind it: the diode's 0.70 V knee (netlist.py's); the battery of lesson 15, 50.4 V with
0.05 ohm, up to the moment it lets go.

NOT COVERED: see DUAL.md. The largest: constant power is the worst the bridges can do, not a simulation of the FPGA's
loop (sim/14's rig could show it; it is not run here); both channels are taken to trip together, at the level given;
the ceramic capacitors (26 uF nominal, less at this voltage) are left out; heat; the capacitors' real surge rating.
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
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "board" / "dual"))
sys.path.insert(0, str(ROOT / "sim" / "14_closed_loop"))
import circuit  # noqa: E402
import netlist  # noqa: E402  (only its tables PART and RIG are used; nothing of lesson 14 is built or run)

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"      {text}")


def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


# ---------------------------------------------------------------- what the circuit holds, read from circuit.py
PARTS = [dict(group=g, ref=r, lib=lib, value=val, nets=nets, note=nt) for g, r, lib, val, _, nets, _, nt in circuit.PARTS]


def two_pin(lib):
    return [(p, list(p["nets"].values())) for p in PARTS if p["lib"] == lib and len(p["nets"]) == 2]


RES = [(value_of(p["value"]), set(n), p) for p, n in two_pin("Device:R")]
CAP = [(value_of(p["value"]), set(n), p) for p, n in two_pin("Device:C")]
C_BUS = sum(value_of(p["value"]) for p, n in two_pin("Device:C_Polarized") if set(n) == {"VBUS", "GND"})
N_BULK = sum(1 for p, n in two_pin("Device:C_Polarized") if set(n) == {"VBUS", "GND"})
C_CER = sum(c for c, n, _ in CAP if n == {"VBUS", "GND"})
BRAKE_PARTS = [p for p in PARTS if "brake resistor" in p["note"] or p["group"].startswith("chopper")]
TVS = [p for p in PARTS if p["value"].startswith("SMBJ") and set(p["nets"].values()) == {"VBUS", "GND"}]
FUSE = [p for p in PARTS if p["lib"] == "Device:Fuse" and "VBUS" in p["nets"].values()]
DRIVERS = [p for p in PARTS if p["value"].startswith("DRV8353RS")]
FETS = {p["value"] for p in PARTS if p["lib"] == "Transistor_FET:Q_NMOS_GDS" and "VBUS" in p["nets"].values()}


def tolerance(text):
    """The tolerance a value string states ("41.2k 0.1%" gives 0.001), or None."""
    m = re.search(r"([\d.]+)\s*%", text)
    return float(m.group(1)) / 100 if m else None


def resistor(a, b):
    """The one resistor between two nets: (ohms, stated tolerance or None), or None."""
    found = [(r, tolerance(p["value"])) for r, n, p in RES if n == {a, b}]
    return found[0] if found else None


def between(a, b):
    """The resistance between two nets through one resistor, or None."""
    r = resistor(a, b)
    return r[0] if r else None


def divider(net):
    """The divider from VBUS onto 'net': {upper 1, upper 2, lower: (ohms, tolerance)}, the filter's farads on 'net', or None."""
    if net.endswith("_OV_SENSE"):
        a,b,d = circuit.ov_arms(net)
        return dict(up1=(a,.001), up2=(b,.001), lower=(d,.001), net=net,
                    farads=sum(c for c,n,_ in CAP if n=={net,"GND"}))
    lower = resistor(net, "GND")
    for r, n, p in RES:
        if net in n and len(n) == 2 and not n & {"GND", "+3V3", "VBUS"}:
            mid = (n - {net}).pop()
            upper1 = resistor("VBUS", mid)
            if lower and upper1:
                return dict(up1=upper1, up2=(r, tolerance(p["value"])), lower=lower, farads=sum(c for c, n2, _ in CAP if n2 == {net, "GND"}), net=net)
    return None


def trip_circuit(ch):
    """This channel's over-voltage comparator: the divider it watches, and its reference's two resistors."""
    m = f"M{ch}_"
    cmp = next(p for p in PARTS if p["value"].startswith("LM339LV") and m + "OV_TRIP_REF" in p["nets"].values())
    for net in sorted(set(v for v in cmp["nets"].values() if v)):
        d = divider(net)
        if d:
            return dict(d, ref_up=resistor("+3V3", m + "OV_TRIP_REF"), ref_lo=resistor(m + "OV_TRIP_REF", "GND"))
    raise SystemExit(f"channel {ch}: no divider from VBUS found on the over-voltage comparator")


TRIPS = {ch: trip_circuit(ch) for ch in circuit.CHANNELS}
OV = TRIPS[1]
R_UP, R_LO, C_FILT, SENSED = OV["up1"][0] + OV["up2"][0], OV["lower"][0], OV["farads"], OV["net"]
REF_UP, REF_LO = OV["ref_up"][0], OV["ref_lo"][0]
K = R_LO / (R_UP + R_LO)                       # the divider's ratio
TAU = R_UP * R_LO / (R_UP + R_LO) * C_FILT     # the filter's time constant: the two legs in parallel, times the capacitor
FB = (resistor("+3V3", "BK33_FB"), resistor("BK33_FB", "GND"))
FB_UP, FB_LO = FB[0][0], FB[1][0]
# BEFORE THE AUDIT (until 2026-12-10) the comparator watched the converter's divider, M1_VBUS_SENSE, with its filter
BEFORE = divider("M1_VBUS_SENSE")
if BEFORE is None or BEFORE["up1"][0] + BEFORE["up2"][0] != R_UP or BEFORE["lower"][0] != R_LO:
    raise SystemExit("the converter's bus divider (M1_VBUS_SENSE) is gone or no longer has the comparator's values: 'before the audit' needs another look")
C_BEFORE = BEFORE["farads"]
DIVIDERS = [d for ch in circuit.CHANNELS for d in (TRIPS[ch], divider(f"M{ch}_VBUS_SENSE")) if d]      # every divider from the bus
N_DIVIDERS = len(DIVIDERS)
R_BLEED = 1 / sum(1 / (d["up1"][0] + d["up2"][0] + d["lower"][0]) for d in DIVIDERS)       # ohm: all of them side by side

# ---- the parts' figures, from their datasheets (pages in the docstring)
V_LIMIT = 80.0                                 # V: DRV p10 (VM); the bulk capacitors' rating (CAP p2); AMP's recommended range
TVS_TABLE = {"SMBJ58A": dict(early=64.4, late=71.2, clamp=93.6, amps=6.4, watts=600.0)}       # TVS p2, p1
VFB_MIN, VFB_NOM, VFB_MAX = 0.588, 0.6, 0.612  # V: BK3 p4
OFFSET = 3e-3                                  # V: CMP p8
TOL_UNSTATED = 0.01                            # a resistor whose value states no tolerance: ASSUMED 1 %
DELAY = netlist.PART["cmp_delay"] + netlist.PART["drv_tpd"]     # s: comparator (CMP p9) + gate driver (DRV p12), typical; the three gates between add about 15 ns
ESR = netlist.RIG["esr_bulk"] / max(N_BULK, 1)  # ohm: the bulk capacitors' series resistance, all in parallel (sim/09's figure)
VD_KNEE, VD_R = netlist.PART["fet_diode_v"], netlist.PART["fet_diode_r"]
R_PATH = netlist.PART["fet_ron"] + netlist.PART["shunt"]

# ---- the motor and the operating points: lesson 15's (sim/15_limits/run.py line 42, and its README's table)
R_MOTOR, L_MOTOR, PAIRS, KT = 0.039, 16e-6, 7, 8.27 / 270
FLUX = KT / (1.5 * PAIRS)                      # V s per electrical rad/s: the back-EMF of one winding, peak
RPM_TOP, RPM_FW = 12900.0, 15600.0             # top speed on a full battery; with field weakening (lesson 15)
I_HELD, I_15, I_TRIP = 76.0, 60.0, 80.0        # A: the most held; lesson 15's braking current; the hardware overcurrent trip
V_BATT, R_BATT = circuit.ENTRY["battery_V"], circuit.ENTRY["battery_ohm"]


def level(d, corner=0, rail_v=None, tol=None):
    """Bus volts at which the comparator watching divider d switches. corner +1: every tolerance the way that raises it
    (the regulator's reference at its most, the comparator's offset added); -1 the other way; 0 nominal. Each resistor
    takes the tolerance its value states (tol, if given, for all; TOL_UNSTATED where none is stated). rail_v: a fixed rail."""
    def r(part, sign):
        ohms, stated = part
        t = tol if tol is not None else (stated if stated is not None else TOL_UNSTATED)
        return ohms * (1 + sign * corner * t)
    rail_ = rail_v if rail_v else (VFB_NOM, VFB_MAX, VFB_MIN)[corner] * (1 + r(FB[0], 1) / r(FB[1], -1))
    ref = rail_ * r(OV["ref_lo"], 1) / (r(OV["ref_up"], -1) + r(OV["ref_lo"], 1)) + corner * OFFSET
    return ref * (r(d["up1"], 1) + r(d["up2"], 1) + r(d["lower"], -1)) / r(d["lower"], -1)


TRIP_33 = level(OV, rail_v=3.3)
RAIL_NOM = VFB_NOM * (1 + FB_UP / FB_LO)
TRIP = level(OV)
TRIP_MOST, TRIP_LEAST = level(OV, 1), level(OV, -1)
TOLS = sorted({t for t in (OV["up1"][1], OV["up2"][1], OV["lower"][1], OV["ref_up"][1], OV["ref_lo"][1])}, key=lambda t: -1 if t is None else t)
FB_TOLS = sorted({t for t in (FB[0][1], FB[1][1])}, key=lambda t: -1 if t is None else t)
# before the audit every resistor here was taken as 1 % (no tolerance was stated): the level the old run used
TRIP_MOST_BEFORE, TRIP_LEAST_BEFORE = level(BEFORE, 1, tol=0.01), level(BEFORE, -1, tol=0.01)


def tol_words(tols):
    return " and ".join("NOT STATED (taken as 1 %)" if t is None else f"{t * 100:g} %" for t in tols)


def braking_power(amps, rpm):
    """W one channel returns to the bus: torque x speed, less the heat in the windings, MOSFETs and shunts."""
    return KT * amps * rpm * math.pi / 30 - 1.5 * amps ** 2 * (R_MOTOR + R_PATH)


def bus_with_battery(watts):
    """(A into the battery, V on the bus) while the battery still takes the power: watts = I x (V_BATT + R_BATT x I)."""
    amps = (-V_BATT + math.sqrt(V_BATT ** 2 + 4 * R_BATT * watts)) / (2 * R_BATT)
    return amps, V_BATT + R_BATT * amps


# ---------------------------------------------------------------- ngspice
WORK = pathlib.Path(tempfile.mkdtemp(prefix="lesson13dual_"))


def spice(name, text, columns, keep=False):
    """Run one netlist; return its saved columns as arrays, time first."""
    deck = WORK / f"{name}.cir"
    out = WORK / f"{name}.dat"
    deck.write_text(text + f"\n.control\nset wr_singlescale\nrun\nwrdata {out} {' '.join(columns)}\n.endc\n.end\n")
    if keep:
        (HERE / f"dual_{name}.cir").write_text(deck.read_text().replace(str(out), f"dual_{name}.dat"))
    done = subprocess.run(["ngspice", "-b", str(deck)], capture_output=True, text=True, cwd=WORK)
    if not out.exists():
        raise SystemExit(f"ngspice failed on {name}:\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}")
    data = np.loadtxt(out)
    return [data[:, i] for i in range(data.shape[1])]


def tvs_lines(start, tvs):
    ohms = (tvs["clamp"] - tvs["late"]) / tvs["amps"]          # the slope between its two datasheet points
    return f"Btvs bus 0 I = (V(bus) > {start}) ? (V(bus) - {start}) / {ohms:.5f} : 0", ohms


def stage1(name, watts, v0, farads_filter, tvs_start, tvs, t_end, keep=False):
    """The battery has just let go: constant power into the bus. Returns t, bus, the capacitors' own voltage (the bus less
    the drop in their series resistance), divided voltage. The divider's resistors are the same before and after the
    audit (checked above), so only its filter capacitor is passed."""
    tvs_line, _ = tvs_lines(tvs_start, tvs)
    text = f"""* Lesson 13, two-channel board, stage 1: {watts:.0f} W of braking into the bus, no battery
Bregen 0 bus I = {watts:.3f} / max(V(bus), 1)
Cbulk bus nb {C_BUS:.6g} ic={v0:.5f}
Resr nb 0 {ESR:.6g}
Rup bus sns {R_UP:.6g}
Rlo sns 0 {R_LO:.6g}
Cf sns 0 {farads_filter:.6g} ic={v0 * K:.6f}
{tvs_line}
.tran 0.1u {t_end:.6g} 0 0.1u uic"""
    return spice(name, text, ["v(bus)", "v(bus)-v(nb)", "v(sns)"], keep)


def stage2(name, v_cap, motors, rpm, angle, tvs_start, tvs, t_end, step=0.05e-6, keep=False):
    """All gates off. motors: the phase current (A, peak) each braking motor carried. Returns t, bus, and each motor's three currents."""
    w = rpm * math.pi / 30 * PAIRS
    e = FLUX * w
    tvs_line, _ = tvs_lines(tvs_start, tvs)
    i_s = 100.0 * math.exp(-VD_KNEE / 0.02585)                 # a diode that drops the knee voltage at 100 A, before its series resistance
    lines = [f"* Lesson 13, two-channel board, stage 2: the bridges are off; {len(motors)} motor(s) at {rpm:.0f} rpm run down into the bus",
             f".model DB D(IS={i_s:.4g} N=1 RS={VD_R:.4g})",
             f"Cbulk bus nb {C_BUS:.6g} ic={v_cap:.5f}", f"Resr nb 0 {ESR:.6g}", f"Rdiv bus 0 {R_BLEED:.6g}", tvs_line]
    cols = ["v(bus)"]
    for m, amps in enumerate(motors, 1):
        lines.append(f"Rn{m} n{m} 0 1meg")
        for k in range(3):
            ph = angle - 2 * math.pi * k / 3
            lines += [f"Dh{m}{k} ph{m}{k} bus DB", f"Dl{m}{k} 0 ph{m}{k} DB", f"Rs{m}{k} ph{m}{k} 0 {R_UP + R_LO:.6g}",
                      f"L{m}{k} ph{m}{k} a{m}{k} {L_MOTOR:.6g} ic={-amps * math.sin(ph):.5f}",
                      f"R{m}{k} a{m}{k} c{m}{k} {R_MOTOR + netlist.PART['shunt']:.6g}",
                      f"Ve{m}{k} c{m}{k} n{m} SIN(0 {e:.5f} {w / 2 / math.pi:.5f} 0 0 {math.degrees(ph):.4f})"]
            cols.append(f"i(L{m}{k})")
    lines.append(f".tran {step:.3g} {t_end:.6g} 0 {step:.3g} uic")
    return spice(name, "\n".join(lines), cols, keep)


# ---------------------------------------------------------------- the hand calculation
def hand_stage1(watts, v0, tau, trip):
    """The bus taken as a straight ramp at the current of its middle voltage; the divided voltage follows a ramp late by
    tau x (1 - e^(-t/tau)). Returns (time of the crossing, bus when the gates are off)."""
    v_off = trip
    for _ in range(6):
        slope = watts / (C_BUS * (v0 + v_off) / 2)
        lo, hi = 0.0, 1.0
        for _ in range(60):
            t = (lo + hi) / 2
            if v0 + slope * (t - tau * (1 - math.exp(-t / tau) if tau > 0 else 0.0)) < trip: lo = t
            else: hi = t
        v_off = math.sqrt(v0 ** 2 + 2 * watts * (t + DELAY) / C_BUS)        # the energy sum, exact for constant power
    return t, v_off


def hand_stage2(v_off, motors, rpm):
    """Each motor's windings hold 3/4 x L x I^2. While they run down, the diodes hold a voltage of 2/pi x (bus + two diode
    drops) against the current and the back-EMF E pushes with it, so the current takes V' / (V' - E) times as long to
    stop as it would at standstill, and that much more energy reaches the bus. Returns (J into the bus, peak V, s to run down)."""
    e = FLUX * rpm * math.pi / 30 * PAIRS
    v_peak, joules, t_down = v_off, 0.0, 0.0
    for _ in range(4):
        v_mid = (v_off + v_peak) / 2
        v_dash = 2 / math.pi * (v_mid + 2 * (VD_KNEE + VD_R * 40))
        if v_dash <= e:
            return float("inf"), float("inf"), float("inf")
        joules = sum(0.75 * L_MOTOR * a ** 2 * v_dash / (v_dash - e) * v_mid / (v_mid + 2 * (VD_KNEE + VD_R * 40)) for a in motors)
        t_down = max(L_MOTOR * a / (v_dash - e) for a in motors)
        v_peak = math.sqrt(v_off ** 2 + 2 * joules / C_BUS)
    return joules, v_peak, t_down


def event(name, motors, rpm, farads_filter, trip, tvs_start, tvs, keep=False, tail=0.0):
    """One whole event, simulated and by hand. motors: the braking current of each braking channel. tail: seconds to
    follow the bus afterwards (at the worst rotor angle), to see what the surge diode takes in the end."""
    watts = sum(braking_power(a, rpm) for a in motors)
    i_batt, v0 = bus_with_battery(watts)
    tau = R_UP * R_LO / (R_UP + R_LO) * farads_filter
    t_hand, v_off_hand = hand_stage1(watts, v0, tau, trip)
    t, bus, cap, sns = stage1(f"{name}_stage1", watts, v0, farads_filter, tvs_start, tvs, max(2.5 * t_hand, 20e-6) + 20e-6, keep)
    cross = np.nonzero(sns >= trip * K)[0]
    if not len(cross):
        raise SystemExit(f"{name}: the divided voltage never reached the trip level in stage 1")
    t_trip = float(t[cross[0]])
    off = int(np.searchsorted(t, t_trip + DELAY))
    v_off, v_cap = float(bus[off]), float(cap[off])
    joules_hand, peak_hand, t_down = hand_stage2(v_off, motors, rpm)
    worst, at = None, 0
    for n in range(6):                                           # six rotor angles across one sixth of a turn
        res = stage2(f"{name}_stage2", v_cap, motors, rpm, math.radians(10 * n), tvs_start, tvs, 6 * t_down + 50e-6, keep=keep and n == 0)
        if worst is None or res[1].max() > worst[1].max():
            worst, at = res, n
    if tail:
        worst = stage2(f"{name}_tail", v_cap, motors, rpm, math.radians(10 * at), tvs_start, tvs, tail, step=0.25e-6)
    t2, bus2 = worst[0], worst[1]
    i_tvs = np.clip(bus2 - tvs_start, 0, None) / tvs_lines(tvs_start, tvs)[1]
    gone = np.nonzero(np.max(np.abs(np.array(worst[2:])), axis=0) < 0.5)[0]
    return dict(name=name, watts=watts, i_batt=i_batt, v0=v0, tau=tau, t_hand=t_hand, t_trip=t_trip, v_off_hand=v_off_hand, v_off=v_off,
                joules_hand=joules_hand, peak_hand=peak_hand, peak=float(bus2.max()), t_down_hand=t_down,
                t_down=float(t2[gone[0]]) if len(gone) else float("nan"), tvs_watts=float((i_tvs * bus2).max()),
                tvs_joules=float(np.sum((i_tvs * bus2)[1:] * np.diff(t2))), tvs_time=float(np.sum((i_tvs > 0.1)[1:] * np.diff(t2))), end=float(bus2[-1]),
                trace=(np.concatenate([t[:off], t[off] + t2]), np.concatenate([bus[:off], bus2])))


# ================================================================ the lesson
print("Lesson 13 on the two-channel board: the bus when braking and the battery lets go")
tvs = TVS_TABLE.get(TVS[0]["value"]) if TVS else None
if tvs is None:
    report(False, f"the bus surge diode is {TVS[0]['value'] if TVS else 'MISSING'}: this lesson only has the SMBJ58A's figures")
    sys.exit(1)
note(f"from circuit.py: {N_BULK} bulk capacitors, {C_BUS * 1e6:.0f} uF (and {C_CER * 1e6:.1f} uF of ceramics, left out); each channel's trip watches net "
     f"{SENSED}: {R_UP / 1e3:.1f} k over {R_LO / 1e3:.1f} k with {C_FILT * 1e9:g} nF; level {REF_UP / 1e3:.0f} k over {REF_LO / 1e3:.1f} k from the 3.3 V rail; "
     f"surge diode {TVS[0]['value']}; external fuse {circuit.ENTRY['fuse_part']}. Before the audit it watched {BEFORE['net']}, the converter's divider, with {C_BEFORE * 1e9:g} nF")

# ---- 1. what is on this board, and the order of the rungs when nothing moves
same = [{k: v for k, v in TRIPS[ch].items() if k != "net"} for ch in circuit.CHANNELS]
loads = {p["value"]:p["nets"]["1"] for p in BRAKE_PARTS}
report(loads == {"BRAKE A +":"VBUS", "BRAKE A -":"DUMP_SW_A", "BRAKE B +":"VBUS", "BRAKE B -":"DUMP_SW_B"}
       and not FUSE and len(TVS) == 1 and all(s == same[0] for s in same) and all("VBUS" in d["nets"].values() for d in DRIVERS) and FETS == {"IPB027N10N5"},
       f"fault injection at all {len(BRAKE_PARTS)} brake terminals (both loads disconnected, see lesson 25 for active brakes), an over-voltage comparator on each channel, "
       f"both with the same values; one surge diode; both gate drivers' VM pins on the bus (80 V absolute maximum, DRV p10). Only the trip and TVS remain in this fault")
hand_tau = TAU
p_15 = braking_power(I_15, RPM_TOP)
p_most = 2 * braking_power(I_HELD, RPM_TOP)
i_most, v_most = bus_with_battery(p_most)
i_15, v_15 = bus_with_battery(p_15)
note(f"the trip level: by hand 3.3 V x {REF_LO / 1e3:.1f} / {(REF_UP + REF_LO) / 1e3:.1f} x {(R_UP + R_LO) / 1e3:.1f} / {R_LO / 1e3:.1f} = {TRIP_33:.1f} V, as circuit.py says "
     f"({circuit.ENTRY['bus_trip_V']} V). The rail is not 3.3 V: its regulator's 0.6 V x (1 + {FB_UP / 1e3:.0f} / {FB_LO / 1e3:.0f}) = {RAIL_NOM:.3f} V gives {TRIP:.1f} V, "
     f"and with the regulator's 0.588 to 0.612 V (BK3 p4), the level's five resistors at {tol_words(TOLS)} and the rail's two at {tol_words(FB_TOLS)} (as their values state) "
     f"and the comparator's 3 mV (CMP p8): {TRIP_LEAST:.1f} to {TRIP_MOST:.1f} V. Before the audit, every resistor taken as 1 %: {TRIP_LEAST_BEFORE:.1f} to {TRIP_MOST_BEFORE:.1f} V")
report(abs(TRIP_33 - circuit.ENTRY["bus_trip_V"]) < 0.1 and v_most < TRIP_LEAST,
       f"with the battery connected the trip is not reached: one channel braking at {I_15:.0f} A from {RPM_TOP:.0f} rpm returns {KT * I_15 * RPM_TOP * math.pi / 30:.0f} W - "
       f"{1.5 * I_15 ** 2 * (R_MOTOR + R_PATH):.0f} W of heat = {p_15:.0f} W, {i_15:.1f} A, and lifts the bus to {v_15:.1f} V; both at {I_HELD:.0f} A return {p_most:.0f} W, "
       f"{i_most:.0f} A, {v_most:.1f} V. The trip's lowest level is {TRIP_LEAST:.1f} V: {TRIP_LEAST - v_most:.1f} V of room (battery {V_BATT} V, {R_BATT} ohm; before the audit "
       f"{TRIP_LEAST_BEFORE - v_most:.1f} V)")
note(f"lesson 15 reports 25.8 A returned for that first case, not {i_15:.0f} A. Its figure is the BATTERY's current averaged over 4 to 10 ms after braking begins, "
     f"with the other channel still driving at 30 A. The hand figure here is one channel's own, at the first moment. Not reconciled by a run (lesson 15 may not be run here)")
report(TRIP_MOST < tvs["early"] < V_LIMIT,
       f"the order of the rungs at rest: trip at most {TRIP_MOST:.1f} V < the surge diode's earliest start {tvs['early']} V (TVS p2) < {V_LIMIT:.0f} V. "
       + (f"{tvs['early'] - TRIP_MOST:.1f} V of room (before the audit, with 1 % parts, the trip's top was {TRIP_MOST_BEFORE:.1f} V: {TRIP_MOST_BEFORE - tvs['early']:+.1f} V past the diode)"
          if TRIP_MOST < tvs["early"] else f"IT IS NOT: a board at the top of its tolerances trips {TRIP_MOST - tvs['early']:.1f} V after a diode at the bottom of its own has "
          f"begun to conduct (1 mA there)"))
note(f"the band is {TRIP_MOST - TRIP_LEAST:.1f} V wide (it was {TRIP_MOST_BEFORE - TRIP_LEAST_BEFORE:.1f} V with 1 % parts) and the gap it must fit, between the hardest braking with the battery "
     f"connected and the diode's earliest start, is {tvs['early'] - v_most:.1f} V: {TRIP_LEAST - v_most:.1f} V below it and {tvs['early'] - TRIP_MOST:.1f} V above it are left")

# ---- 2. how late the trip is: hand against simulation
CASES = [("A", "one channel braking at 60 A from top speed (lesson 15's case), trip at its middle level", [I_15], TRIP, TRIP, tvs["late"]),
         ("B", "both channels braking at 60 A, trip at its middle level", [I_15, I_15], TRIP, TRIP, tvs["late"]),
         ("C", "both channels braking at 76 A, trip at its highest level, surge diode at its latest: the worst", [I_HELD, I_HELD], TRIP_MOST, TRIP_MOST_BEFORE, tvs["late"])]
slope_c = p_most / C_BUS / v_most
note(f"the filter on the divided voltage: {R_UP / 1e3:.1f} k and {R_LO / 1e3:.1f} k in parallel, {R_UP * R_LO / (R_UP + R_LO):.0f} ohm, x {C_FILT * 1e9:g} nF = "
     f"{hand_tau * 1e6:.1f} us (before the audit {C_BEFORE * 1e9:g} nF: {R_UP * R_LO / (R_UP + R_LO) * C_BEFORE * 1e6:.0f} us). The old board's was 9.7 kohm x 1 nF = 10 us. "
     f"With no battery the bus rises at power / (C x V): {slope_c / 1e6:.3f} V/us in case C, so a reading {hand_tau * 1e6:.1f} us old is up to {slope_c * hand_tau:.2f} V behind "
     f"(before: {slope_c * R_UP * R_LO / (R_UP + R_LO) * C_BEFORE:.0f} V)")


def check_event(r, key, words, motors, trip):
    report(abs(r["t_trip"] / r["t_hand"] - 1) < 0.05 and abs(r["v_off"] - r["v_off_hand"]) < 0.8,
           f"case {key}, {words}. The battery lets go with the bus at {r['v0']:.1f} V and {r['watts']:.0f} W coming in. By hand (a straight ramp, the reading "
           f"{r['tau'] * 1e6:.1f} us behind) the comparator sees {trip:.1f} V after {r['t_hand'] * 1e3:.3f} ms and the gates are off at {r['v_off_hand']:.1f} V; "
           f"simulated {r['t_trip'] * 1e3:.3f} ms and {r['v_off']:.1f} V (within 5 % and 0.8 V). The bus is then {r['v_off'] - trip:.1f} V ABOVE the trip level")
    report(abs(r["peak"] - r["peak_hand"]) < 1.0,
           f"case {key}, after the trip: the windings hold 3/4 x {L_MOTOR * 1e6:.0f} uH x I^2 = {sum(0.75 * L_MOTOR * a * a for a in motors) * 1e3:.0f} mJ, but the motor's own "
           f"{FLUX * RPM_TOP * math.pi / 30 * PAIRS:.1f} V keeps pushing while they run down, so by hand {r['joules_hand'] * 1e3:.0f} mJ reaches the bus in "
           f"{r['t_down_hand'] * 1e6:.0f} us and lifts it to {r['peak_hand']:.1f} V; simulated {r['peak']:.1f} V after {r['t_down'] * 1e6:.0f} us (within 1.0 V)")


drawn = {}
for key, words, motors, trip, _, start in CASES:
    r = drawn[key] = event(f"{key}_drawn", motors, RPM_TOP, C_FILT, trip, start, tvs, keep=(key == "C"))
    check_event(r, key, words, motors, trip)

# ---- 3. the lesson's claim, on this board as drawn
for key, words, motors, trip, _, start in CASES:
    r = drawn[key]
    report(r["peak"] < V_LIMIT,
           f"THE CLAIM, case {key}: the bus stays under {V_LIMIT:.0f} V. It reaches {r['peak']:.1f} V"
           + (f": {r['peak'] - V_LIMIT:.1f} V OVER the gate drivers' absolute maximum and the bulk capacitors' rating. The surge diode took {r['tvs_joules'] * 1e3:.0f} mJ "
              f"({r['tvs_watts']:.0f} W at most) and did not hold it" if r["peak"] >= V_LIMIT else f" ({V_LIMIT - r['peak']:.1f} V of room)"))
r = drawn["A"]
report(r["v_off"] < tvs["early"],
       f"the order of the rungs in motion, case A (the mildest): the trip acts before the surge diode can start ({tvs['early']} V at the earliest). "
       f"The gates are off at {r['v_off']:.1f} V" + ("" if r["v_off"] < tvs["early"] else f": NO. A diode that starts early is conducting {r['v_off'] - tvs['early']:.1f} V before the trip acts"))
r = drawn["C"]
note(f"case C, the worst: the gates are off at {r['v_off']:.1f} V, " + (f"under the surge diode's earliest start ({tvs['early']} V)" if r["v_off"] < tvs["early"] else
     f"{r['v_off'] - tvs['early']:.1f} V above the surge diode's earliest start ({tvs['early']} V): with the trip at the top of its band, a diode at the bottom of its own "
     f"may conduct for the last {(r['v_off'] - tvs['early']) / slope_c * 1e6:.0f} us before the gates are off"))

TVS_OHMS = tvs_lines(0, tvs)[1]
PULSE_J = tvs["watts"] * 1e-3 / math.log(2)                    # J in the pulse the diode is rated for: 600 W falling to half in 1 ms
early = event("C_drawn_early_diode", [I_HELD, I_HELD], RPM_TOP, C_FILT, TRIP_MOST, tvs["early"], tvs, tail=25e-3)
hand_early = 0.5 * C_BUS * (drawn["C"]["peak"] ** 2 - tvs["early"] ** 2)
report(abs(early["tvs_joules"] / hand_early - 1) < 0.15 and early["tvs_watts"] < tvs["watts"] / 2 and early["tvs_joules"] < PULSE_J / 2,
       f"case C with a surge diode that starts at its earliest ({tvs['early']} V) and {TVS_OHMS:.1f} ohm above that (the slope between its two datasheet points): after the trip "
       f"the windings still lift the bus to {early['peak']:.1f} V, above where that diode starts, so it has to bring the bus back down. By hand it takes 1/2 x {C_BUS * 1e3:.1f} mF x "
       f"({drawn['C']['peak']:.1f}^2 - {tvs['early']}^2) = {hand_early:.2f} J, falling away over {TVS_OHMS:.1f} ohm x {C_BUS * 1e3:.1f} mF = {TVS_OHMS * C_BUS * 1e3:.1f} ms; "
       f"simulated {early['tvs_joules']:.2f} J in 25 ms (within 15 %), {early['tvs_watts']:.0f} W at most, the bus at {early['end']:.1f} V by then. Under half of the "
       f"{tvs['watts']:.0f} W and of the {PULSE_J:.2f} J of its rated pulse (TVS p1). A ROUGH comparison: the rated pulse is shorter than this one, and its derating curve "
       f"(TVS fig. 1) was not applied")

# ---- 4. how much braking the circuit protects: the current in each motor at which the bus would just reach 80 V
def peak_by_hand(amps, farads, trip):
    watts = 2 * braking_power(amps, RPM_TOP)
    _, v_off = hand_stage1(watts, bus_with_battery(watts)[1], R_UP * R_LO / (R_UP + R_LO) * farads, trip)
    return hand_stage2(v_off, [amps, amps], RPM_TOP)[1]


def limit(farads, trip):
    """Both motors braking at the same current from top speed: the current (A) at which, by hand, the bus just reaches
    80 V. None if it is not reached below I_TRIP: above that each channel's own overcurrent comparator stops its bridge,
    so more braking current than that is not something the board can carry (and the hand sum is not checked there)."""
    lo, hi = 1.0, I_TRIP
    if peak_by_hand(hi, farads, trip) < V_LIMIT:
        return None
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if peak_by_hand(mid, farads, trip) < V_LIMIT else (lo, mid)
    return lo


lims = {}
for label, farads, trip in (("drawn", C_FILT, TRIP_MOST), ("before", C_BEFORE, TRIP_MOST_BEFORE)):
    amps = limit(farads, trip)
    at = amps if amps is not None else I_TRIP
    sim = event(f"limit_{label}", [at, at], RPM_TOP, farads, trip, tvs["late"], tvs)
    lims[label] = (amps, at, bus_with_battery(2 * braking_power(at, RPM_TOP))[0], peak_by_hand(at, farads, trip), sim["peak"])
    words = "as drawn" if label == "drawn" else f"before the audit ({farads * 1e9:g} nF, trip at its highest then, {trip:.1f} V)"
    if amps is not None:
        report(abs(sim["peak"] - V_LIMIT) < 1.5,
               f"{words}: by hand the bus just reaches {V_LIMIT:.0f} V when both motors brake at {amps:.0f} A each from top speed ({lims[label][2]:.0f} A into the battery "
               f"before it lets go); the whole event simulated there: {sim['peak']:.1f} V (within 1.5 V). That is UNDER the {I_TRIP:.0f} A overcurrent trip, so the FPGA's "
               f"charging limit (register 31; 0 = none after reset) would have to keep each motor's braking current under {amps:.0f} A")
    else:
        report(abs(sim["peak"] - lims[label][3]) < 1.0 and sim["peak"] < V_LIMIT,
               f"{words}: the bus does not reach {V_LIMIT:.0f} V for any braking current up to the {I_TRIP:.0f} A at which each channel's own overcurrent trip stops its "
               f"bridge. At {I_TRIP:.0f} A in both motors from top speed ({lims[label][2]:.0f} A into the battery before it lets go) the peak is by hand "
               f"{lims[label][3]:.1f} V, simulated {sim['peak']:.1f} V (within 1.0 V): {V_LIMIT - sim['peak']:.1f} V of room. So for this motor the FPGA's charging limit "
               f"(register 31) is no longer needed to keep this event under {V_LIMIT:.0f} V")
l_old = 0.5 * C_BUS * (V_LIMIT ** 2 - drawn["C"]["v_off"] ** 2) / (2 * 0.75 * I_TRIP ** 2)
note(f"the old lesson's measure, as drawn: with both motors tripped at {I_TRIP:.0f} A AT A STANDSTILL the bus stays under {V_LIMIT:.0f} V up to "
     f"1/2 x {C_BUS * 1e3:.1f} mF x ({V_LIMIT:.0f}^2 - {drawn['C']['v_off']:.1f}^2) / (2 x 3/4 x {I_TRIP:.0f}^2) = {l_old * 1e6:.0f} uH per phase (the old board: 145 uH, one motor). "
     f"A turning motor delivers more than its windings hold: {drawn['C']['joules_hand'] / sum(0.75 * L_MOTOR * a * a for a in [I_HELD] * 2):.1f} times as much in case C")
# the largest filter that still holds case C
lo_c, hi_c = 1e-10, 1e-6
for _ in range(30):
    mid = math.sqrt(lo_c * hi_c)
    _, v_off = hand_stage1(p_most, v_most, R_UP * R_LO / (R_UP + R_LO) * mid, TRIP_MOST)
    if hand_stage2(v_off, [I_HELD, I_HELD], RPM_TOP)[1] < V_LIMIT: lo_c = mid
    else: hi_c = mid
note(f"by hand, the largest filter capacitor on this divider that keeps case C under {V_LIMIT:.0f} V is {lo_c * 1e9:.1f} nF ({R_UP * R_LO / (R_UP + R_LO) * lo_c * 1e6:.0f} us); "
     f"{C_FILT * 1e9:g} nF is drawn")

# ---- 5. before the audit: the comparator on the converter's divider, with every resistor taken as 1 %
before = {}
for key, words, motors, _, trip, start in CASES:
    r = before[key] = event(f"{key}_before", motors, RPM_TOP, C_BEFORE, trip, start, tvs, keep=(key == "C"))
    check_event(r, key + " before the audit", words.replace("its highest level", f"its highest level then, {trip:.1f} V"), motors, trip)
note("before the audit -> as drawn, the bus's peak: " + "; ".join(f"case {k} {before[k]['peak']:.1f} -> {drawn[k]['peak']:.1f} V" for k in before)
     + f". Gates off: " + "; ".join(f"{k} {before[k]['v_off']:.1f} -> {drawn[k]['v_off']:.1f} V" for k in before)
     + (f". Before, case C passed {V_LIMIT:.0f} V by {before['C']['peak'] - V_LIMIT:.1f} V" if before["C"]["peak"] >= V_LIMIT else ""))

# ---- 6. a motor above the speed the bus can hold: the diodes charge the bus whatever the trip does
e_fw = FLUX * RPM_FW * math.pi / 30 * PAIRS
hand_fw = math.sqrt(3) * e_fw - 2 * 0.45                       # two diodes at a few tens of mA: about 0.45 V each with this diode model
t, bus_fw, *_ = stage2("E_rectified", V_BATT, [0.0], RPM_FW, 0.0, tvs["late"], tvs, 30e-3, step=1e-6, keep=True)
rpm_80 = V_LIMIT / (math.sqrt(3) * FLUX * PAIRS) * 30 / math.pi
report(abs(bus_fw[-1] - hand_fw) < 1.5 and bus_fw.max() < TRIP_LEAST and rpm_80 > RPM_FW,
       f"case E, the bridges off with the motor at {RPM_FW:.0f} rpm (lesson 15's field weakening) and no battery: the motor's voltage between two wires peaks at "
       f"sqrt 3 x {e_fw:.1f} = {math.sqrt(3) * e_fw:.1f} V, so by hand the diodes charge the bus to that less two diode drops, {hand_fw:.1f} V; simulated "
       f"{bus_fw[-1]:.1f} V after 30 ms at a held speed (within 1.5 V). Under the trip and under {V_LIMIT:.0f} V. NOTHING ON THE BOARD LIMITS THIS: it is safe only "
       f"while the motor stays under {rpm_80:.0f} rpm, where that voltage is {V_LIMIT:.0f} V (this motor; top speed with field weakening is {RPM_FW:.0f} rpm)")

# ---- 7. afterwards
note(f"afterwards the bus STAYS charged (case C: about {drawn['C']['peak']:.0f} V). No part is there to discharge it: the {N_DIVIDERS} dividers on the bus alone would take "
     f"{C_BUS * 1e3:.1f} mF x {R_BLEED / 1e3:.1f} kohm = {C_BUS * R_BLEED:.0f} s to bring it down by two thirds. The supplies draw more than that and are not counted here")

# ---- the plot
fig, ax = plt.subplots(figsize=(9, 5))
for key in ("A", "B", "C"):
    tt, vv = drawn[key]["trace"]
    ax.plot(tt * 1e3, vv, "-", label=f"{key}, as drawn ({C_FILT * 1e9:g} nF): {drawn[key]['peak']:.1f} V")
tt, vv = before["C"]["trace"]
ax.plot(tt * 1e3, vv, "k--", label=f"C, before the audit ({C_BEFORE * 1e9:g} nF, 1 % parts): {before['C']['peak']:.1f} V")
for lvl, name in ((TRIP, "over-voltage trip, middle"), (tvs["early"], "surge diode, earliest start"), (V_LIMIT, "80 V parts")):
    ax.axhline(lvl, color="grey", linewidth=0.6, linestyle=":")
    ax.text(ax.get_xlim()[1] * 0.99, lvl + 0.3, name, fontsize=7, ha="right")
ax.set_xlabel("time after the battery lets go, ms"); ax.set_ylabel("bus voltage, V"); ax.legend(fontsize=8, loc="lower right"); ax.grid(alpha=0.3)
ax.set_title("Two-channel board: braking with the battery gone", fontsize=10)
fig.tight_layout()
fig.savefig(HERE / "dual_overvoltage.png", dpi=110)
note("plot: dual_overvoltage.png; netlists kept: dual_C_drawn_stage1.cir, dual_C_drawn_stage2.cir, dual_C_before_stage1.cir, dual_C_before_stage2.cir, dual_E_rectified.cir")
shutil.rmtree(WORK, ignore_errors=True)
print("RESULT: " + ("all checks pass" if ok else "FAIL (see above)"))
sys.exit(0 if ok else 1)
