#!/usr/bin/env python3
"""Loss of both external brake loads. How far can the bus rise?

Rev A adds two automatic switches and two external resistors. Lesson 25
checks normal operation and a single failure. Here both leads are open.
The rest of the board, including the two local bypass capacitors, remains.
This also models an unfitted harness. Never operate in this condition.
  A  with the battery joined: how much current comes back, and how far does it lift the bus?
  B  with nothing to take it (the battery's own protection has opened, the fuse has gone, the plug is out, or the
     supply is a bench supply that can only push current out): how fast does the bus rise, when does the over-voltage
     trip stop the bridge, and how high is the bus by then? The lesson's ceiling is kept: 75 V, the gate driver's
     recommended maximum; 80 V is its absolute maximum.

Every board value is read from board/dual/circuit.py when this runs, found by net name and by how the parts are joined
(the comparator on M<n>_OV_TRIP_REF, the divider from VBUS to its other input), never typed: the bulk capacitors, the
divider and its filter capacitor, the trip level's divider, each resistor's tolerance as its value states it, the
3.3 V rail's feedback resistors, the surge diode, the shunts.

WHAT IS SIMULATED (ngspice; the netlist of the worst case is kept beside this file as dual_worst.cir):
  - each motor as three windings in a star, each a resistance, an inductance and a back-EMF (the voltage a turning
    motor makes) that is a sine wave at a FIXED speed;
  - each bridge AVERAGED over a PWM period: three voltage sources that hold the winding currents at the braking
    current asked for, and a current source that takes from the bus exactly the power those three sources deliver
    (negative when braking: current comes back). No switching, so no ripple and no dead time;
  - the trip: the over-voltage comparator's own divider with its filter capacitor (M<n>_OV_SENSE since the audit,
    board/decisions.md 41 j; until then the converter's VBUS_SENSE with 100 nF, which is run here too as "before the
    audit"), a comparator against the trip level, 2 us of delay, and a latch. When it trips the three sources are disconnected, and the winding currents run on through
    the twelve MOSFETs' own diodes (0.92 V at 100 A: IPB027N10N5 p5) into the bus until they reach zero;
  - the bus as the twelve bulk capacitors with their series resistance, the battery as a voltage with a resistance,
    the surge diode as nothing below its starting voltage and a straight line above it.
Each figure is worked out by hand first and then measured; the script fails (exit 1) if the two differ by more than
the tolerance printed beside it, or if the board as drawn does not keep the bus under the ceiling.

Documents (PDF pages; files in docs/datasheets):
  DRV = TI DRV8353, SLVSDY6A: VM absolute maximum 80 V (p10), recommended 9 to 75 V (p11), input to gate 200 ns (p12)
  FET = Infineon IPB027N10N5: 100 V breakdown (p4), 2.7 mohm at most (p1), diode 0.92 V typical at 100 A (p5)
  TVS = Vishay SMBJ5.0A thru SMBJ188A, doc. 88392: row SMBJ58A p2 (64.4 to 71.2 V at 1 mA; 93.6 V at 6.4 A),
        600 W for a 10/1000 us pulse (p1), figure 1 p4 (power against pulse width), figure 2 p4 (derating when hot)
  CMP = TI LM339LV, SNOSDA4D: 600 ns typical delay (p9); input offset 3 mV at most over temperature (p8)
  BK3 = TI TLV62569, SLVSDG1C: feedback voltage 0.588 to 0.612 V (p4): the 3.3 V rail the trip level hangs on
  L15 = ../15_limits/README.md: the simulated speeds (11,080 rpm at 60 A, 12,900 rpm top speed, full battery)
  L09 = ../09_bus_capacitors: the bulk capacitor's 15 mohm, from Panasonic's catalogue (pages 41-42)
CAP  = Panasonic ZSU sheet (docs/datasheets/panasonic_zsu.pdf): p2, EEHZS1K101UP is 80 V, 100 uF, 15 mohm, G16;
        p1, surge voltage 1.25 x rated (100 V), only at 15 to 35 C. No rating is given outside that range, so the
        margins here are counted against 80 V, not 100 V.

NOT COVERED: see DUAL.md. Shortly: the speed is held fixed (a real motor slows, so less comes back as time goes on);
no switching ripple; the FPGA's own limits (registers 31 and 32) are not in the model; one motor (the D5065 of
lessons 14 to 16); field weakening; a battery's real behaviour when charged hard.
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
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "board/channel"))
sys.path.insert(0, str(ROOT / "board/dual"))       # first on the path: "circuit" is the two-channel board's
import circuit  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"        {text}")


def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


# ---------------------------------------------------------------- from circuit.py
PARTS = circuit.PARTS                                  # (group, reference, symbol, value, footprint, nets, datasheet, note)
NOTES = {}
for _, _, _, value, _, _, _, note_ in PARTS:
    NOTES.setdefault(note_, value)
v = lambda name: value_of(NOTES[name])                 # noqa: E731
ON_BUS = [p for p in PARTS if set(p[5].values()) == {"VBUS", "GND"}]
BULK = [p for p in ON_BUS if p[2] == "Device:C_Polarized"]
N_BULK, C_BUS = len(BULK), sum(value_of(p[3]) for p in BULK)
C_CERAMIC = sum(value_of(p[3]) for p in ON_BUS if p[2] == "Device:C")
N_CH = len(circuit.CHANNELS)
BRAKE_PARTS = [p for p in PARTS if "brake" in p[7].lower() or "chopper" in p[7].lower() or "chopper" in p[0].lower()]


def tolerance(text):
    """The tolerance a value string states ("41.2k 0.1%" gives 0.001), or None."""
    m = re.search(r"([\d.]+)\s*%", text)
    return float(m.group(1)) / 100 if m else None


def resistor(a, b):
    """The one resistor between two nets: (ohms, stated tolerance or None), or None."""
    found = [(value_of(p[3]), tolerance(p[3])) for p in PARTS if p[2] == "Device:R" and set(p[5].values()) == {a, b}]
    return found[0] if len(found) == 1 else None


def divider(net):
    """The divider from VBUS onto 'net': {up1, up2, lower: (ohms, tolerance)}, its filter's farads, or None."""
    if net.endswith("_OV_SENSE"):
        a,b,d = circuit.ov_arms(net)
        return dict(up1=(a,.001), up2=(b,.001), lower=(d,.001), net=net,
                    farads=sum(value_of(c[3]) for c in PARTS if c[2]=="Device:C" and set(c[5].values())=={net,"GND"}))
    lower = resistor(net, "GND")
    for p in PARTS:
        nets = set(p[5].values())
        if p[2] == "Device:R" and net in nets and len(nets) == 2 and not nets & {"GND", "+3V3", "VBUS"}:
            mid = (nets - {net}).pop()
            if lower and resistor("VBUS", mid):
                return dict(up1=resistor("VBUS", mid), up2=(value_of(p[3]), tolerance(p[3])), lower=lower, net=net,
                            farads=sum(value_of(c[3]) for c in PARTS if c[2] == "Device:C" and set(c[5].values()) == {net, "GND"}))
    return None


def ov_trip(ch):
    """Channel ch's over-voltage comparator: the divider on its other input, and its level's two resistors."""
    m = f"M{ch}_"
    cmp = [p for p in PARTS if "LM339LV" in p[3] and m + "OV_TRIP_REF" in p[5].values()]
    for p in cmp:
        for net in sorted({n for n in p[5].values() if n}):
            d = divider(net)
            if d:
                return dict(d, ref_up=resistor("+3V3", m + "OV_TRIP_REF"), ref_lo=resistor(m + "OV_TRIP_REF", "GND"))
    return None


OV = {ch: ov_trip(ch) for ch in circuit.CHANNELS}
if not OV[1]:
    sys.exit("circuit.py: no over-voltage comparator on M1_OV_TRIP_REF watching a divider from VBUS: this lesson needs another look")
R_UP, R_LOW, C_FILT = OV[1]["up1"][0] + OV[1]["up2"][0], OV[1]["lower"][0], OV[1]["farads"]
K_DIV = R_LOW / (R_UP + R_LOW)
TAU = C_FILT * R_UP * R_LOW / (R_UP + R_LOW)           # the filter's time constant: the capacitor sees the two arms side by side
FB = (resistor("+3V3", "BK33_FB"), resistor("BK33_FB", "GND"))
VFB = {0: 0.6, 1: 0.612, -1: 0.588}                    # V: BK3 p4, nominal, most, least
CMP_OFFSET = 3e-3                                      # V: CMP p8
TOL_UNSTATED = 0.01                                    # a resistor whose value states no tolerance: ASSUMED 1 %


def level(d, corner=0, rail=None, tol=None):
    """Bus volts at which the comparator watching divider d switches. corner +1: every tolerance the way that raises
    it, the reference at 0.612 V and the comparator's offset added; -1 the other way; 0 nominal. Each resistor takes the
    tolerance its value states (or tol for all; TOL_UNSTATED where none is stated). rail: a fixed 3.3 V rail instead."""
    def r(part, sign):
        t = tol if tol is not None else (part[1] if part[1] is not None else TOL_UNSTATED)
        return part[0] * (1 + sign * corner * t)
    rail_v = rail or VFB[corner] * (1 + r(FB[0], 1) / r(FB[1], -1))
    ref = rail_v * r(OV[1]["ref_lo"], 1) / (r(OV[1]["ref_up"], -1) + r(OV[1]["ref_lo"], 1)) + corner * CMP_OFFSET
    return ref * (r(d["up1"], 1) + r(d["up2"], 1) + r(d["lower"], -1)) / r(d["lower"], -1)


V_REF = 3.3 * OV[1]["ref_lo"][0] / (OV[1]["ref_up"][0] + OV[1]["ref_lo"][0])
TRIP = V_REF / K_DIV                                   # at a rail of exactly 3.3 V: circuit.py's own figure
TRIP_NOM, TRIP_MOST = level(OV[1]), level(OV[1], 1)
# BEFORE THE AUDIT (until 2026-12-10) the comparator watched the converter's divider, M1_VBUS_SENSE, and no resistor
# stated a tolerance (taken as 1 %, as lesson 13 did)
BEFORE = divider("M1_VBUS_SENSE")
if not BEFORE or BEFORE["up1"][0] + BEFORE["up2"][0] != R_UP or BEFORE["lower"][0] != R_LOW:
    sys.exit("the converter's divider (M1_VBUS_SENSE) is gone or has other values than the comparator's: 'before the audit' needs another look")
C_BEFORE, TRIP_MOST_BEFORE = BEFORE["farads"], level(BEFORE, 1, tol=0.01)
TAU_BEFORE = C_BEFORE * R_UP * R_LOW / (R_UP + R_LOW)
R_SHUNT = value_of(next(p[3] for p in PARTS if p[7].startswith("shunt ")).split()[1])
TVS = [p for p in ON_BUS if p[3].startswith("SMBJ")]      # drawn as Device:D_Zener since 2026-12-10 (decisions.md 42 i)
N_FET = sum(1 for p in PARTS if "IPB027N10N5" in p[3])
OV_WATCHES = [ch for ch in circuit.CHANNELS if OV[ch] and {k: x for k, x in OV[ch].items() if k != "net"} == {k: x for k, x in OV[1].items() if k != "net"}]
assert all("80V" in p[3] for p in BULK) and all("SMBJ58A" in p[3] for p in TVS), "the bus parts have changed: this lesson's datasheet figures need another look"

# ---------------------------------------------------------------- from the datasheets and the earlier lessons
V_WORK, V_ABS = 75.0, 80.0                             # DRV p11, p10. 80 V is also the bulk capacitors' rating (circuit.py)
V_FET = 100.0                                          # FET p4
R_FET, VF_DIODE, I_VF = 2.7e-3, 0.92, 100.0            # FET p1, p5
ESR_CAN = 0.015                                        # L09: ohm at 100 kHz, each can
TVS_EARLY, TVS_LATE, TVS_CLAMP, TVS_AMPS = 64.4, 71.2, 93.6, 6.4     # TVS p2, row SMBJ58A
TVS_OHMS = (TVS_CLAMP - TVS_LATE) / TVS_AMPS           # the slope of the straight line through the two datasheet points
TVS_W_1MS, TVS_SLOPE = 600.0, -0.46                    # TVS p1; figure 1 p4 READ BY EYE: 40 kW at 0.1 us down to 0.2 kW at 10 ms
TVS_HOT = 0.72                                         # figure 2 p4, the lower ("safety") line at a 60 C junction, read by eye
T_LOGIC = 2e-6                                         # s: comparator 600 ns (CMP p9) + gate driver 200 ns (DRV p12) + pull-up, two
#                                                        inverters, a latch and a gate. An ALLOWANCE, as lesson 13's "about 2 us"
# the motor: ODrive D5065, the figures lessons 14 to 16 use (sim/15_limits/run.py)
R_MOTOR, L_MOTOR, PAIRS, KT, J_ROTOR = 0.039, 16e-6, 7, 8.27 / 270, 1e-4      # J is ASSUMED there, and here
FLUX = KT / (1.5 * PAIRS)                              # V s: each winding's back-EMF is this x the electrical speed
R_PH = R_MOTOR + R_FET + R_SHUNT                       # ohm in each winding's path: motor, one MOSFET, the shunt
RPM_CORNER, RPM_TOP = 11080.0, 12900.0                 # L15, full battery: where 60 A is still held; top speed
I_HELD, I_ORD = 76.0, 60.0                             # A: the largest current that holds (L15); lesson 15's braking current
V_FULL, R_BATT = circuit.ENTRY["battery_V"], circuit.ENTRY["battery_ohm"]
PACK_LIMIT = circuit.ENTRY["bus_cont_A"]

TOL_I, TOL_V, TOL_T, TOL_PEAK = 0.02, 0.2, 0.05, 0.015


def omega(rpm):
    return rpm * 2 * math.pi / 60


# ---------------------------------------------------------------- hand calculations
def returned_watts(amps, rpm):
    """One channel braking at 'amps' (peak in a winding): 1.5 x back-EMF x I comes from the shaft, 1.5 x I2 x R stays as heat."""
    e = FLUX * PAIRS * omega(rpm)
    return 1.5 * (e * amps - R_PH * amps ** 2)


def bus_with_battery(watts, v_batt, r_batt):
    """Bus voltage and current into the battery when 'watts' come back: V = Vb + I x R and V x I = watts."""
    volts = (v_batt + math.sqrt(v_batt ** 2 + 4 * r_batt * watts)) / 2
    return volts, watts / volts


def trip_by_hand(watts, v0, level, tau):
    """No battery. Steady power into the capacitors: 1/2 C (V^2 - v0^2) = watts x t, so V(t) = sqrt(v0^2 + 2 watts t / C),
    rising at watts / (C x V). The divider's capacitor makes the comparator see it late: a reading that follows a
    steady rise from rest is behind it by rate x tau x (1 - exp(-t / tau)). This rise is not quite steady (it slows as
    the voltage climbs), so the rate is taken as it was a little earlier: at the average age of what the filter still
    remembers, tau - t x exp(-t / tau) / (1 - exp(-t / tau)).
    The trip acts when that late reading reaches the level, plus the logic's delay.
    Returns (time of the trip, bus voltage at that moment)."""
    bus = lambda t: math.sqrt(v0 ** 2 + 2 * watts * max(t, 0.0) / C_BUS)       # noqa: E731

    def reading(t):
        seen = 1 - math.exp(-t / tau)
        age = tau - t * math.exp(-t / tau) / seen
        return bus(t) - watts / (C_BUS * bus(t - age)) * tau * seen

    lo, hi = 1e-9, 1.0
    for _ in range(60):
        t = (lo + hi) / 2
        if reading(t) < level: lo = t
        else: hi = t
    return t + T_LOGIC, bus(t + T_LOGIC)


def winding_joules(amps, rpm, v_bus):
    """What one motor's windings still push into the bus after the bridge stops. Stored: 3/4 x L x I2 (three windings,
    peak current I). But the back-EMF goes on pushing while the current runs down, so more than that arrives. Through
    the diodes the bridge opposes the current with 2/pi x (bus + two diode drops) on average; the back-EMF helps it;
    the resistance hinders. The current falls in a straight line, so the bus receives
    3/4 x L x I2 x opposing / (opposing - back-EMF + R x I / 2)."""
    e = FLUX * PAIRS * omega(rpm)
    oppose = 2 / math.pi * v_bus
    drop = 2 / math.pi * 2 * VF_DIODE
    return 0.75 * L_MOTOR * amps ** 2 * oppose / (oppose + drop - e + R_PH * amps / 2)


def peak_by_hand(amps, rpm, v_at_trip, channels):
    volts = v_at_trip
    for _ in range(5):
        volts = math.sqrt(v_at_trip ** 2 + 2 * channels * winding_joules(amps, rpm, (v_at_trip + volts) / 2) / C_BUS)
    return volts


# ---------------------------------------------------------------- the simulation
IS_DIODE = 1e-13
RS_DIODE = (VF_DIODE - 0.02585 * math.log(I_VF / IS_DIODE)) / I_VF       # so that the diode drops 0.92 V at 100 A


def netlist(name, amps, rpm, v0, battery=None, level=None, tvs_start=TVS_LATE, c_filt=None, t_end=3e-3):
    """amps: braking current of each channel (a list, one per channel; 0 = that bridge idles at no current)."""
    level = [TRIP] * N_CH if level is None else level
    c_filt = C_FILT if c_filt is None else c_filt
    we = PAIRS * omega(rpm)
    e = FLUX * we
    out = [f"* lesson 04 on the two-channel board, case {name}. Written by dual.py: change that, not this.",
           f"Cbus bus busc {C_BUS:.6g} ic={v0}", f"Resr busc 0 {ESR_CAN / N_BULK:.6g}",
           "Vtvs bus tv 0", f"Btvs tv 0 I = V(bus) > {tvs_start} ? (V(bus) - {tvs_start}) / {TVS_OHMS:.6g} : 0",
           "Vone one 0 1", ".model gate SW(vt=0.5 vh=0 ron=1u roff=1e7)", ".model lat SW(vt=0.5 vh=0 ron=1 roff=1e12)",
           f".model body D(is={IS_DIODE} n=1 rs={RS_DIODE:.6g})"]
    if battery:
        out += [f"Vbat bat 0 {battery[0]}", f"Rbat bat bus {battery[1]}"]
    else:
        out += ["Vbat bat 0 0", "Rbat bat bus 1e12"]
    saves = ["v(bus)", "i(Vbat)", "i(Vtvs)"]
    for k in range(N_CH):
        iq = -amps[k]                                   # braking: the current runs against the back-EMF
        th0 = 0.7 * k                                   # the two rotors are not at the same angle
        out += [f"* ---- channel {k + 1}: divider, filter, comparator, {T_LOGIC * 1e6:g} us of delay, latch",
                f"Rup{k} bus sense{k} {R_UP:.6g}", f"Rlow{k} sense{k} 0 {R_LOW:.6g}", f"Cfilt{k} sense{k} 0 {c_filt:.6g} ic={v0 * K_DIV:.6g}",
                f"Bcmp{k} cmp{k} 0 V = V(sense{k}) > {level[k] * K_DIV:.6g} ? 1 : 0",
                f"Slat{k} one dl{k} cmp{k} 0 lat", f"Rdl{k} dl{k} lat{k} {T_LOGIC / math.log(2) / 1e-9:.6g}", f"Clat{k} lat{k} 0 1n ic=0",
                f"Rn{k} n{k} 0 1e6"]
        power = []
        for p, shift in (("a", 0.0), ("b", -2 * math.pi / 3), ("c", 2 * math.pi / 3)):
            ang = f"({we:.6g} * time + {th0 + shift:.6g})"
            i_ref = f"({-iq:.6g} * sin{ang})"            # the current asked for: in step with the back-EMF, sign by iq
            emf = f"({-e:.6g} * sin{ang})"
            didt = f"({-iq * we:.6g} * cos{ang})"
            x = f"{p}{k}"
            out += [f"Bleg{x} s{x} 0 V = V(bus) / 2 + {emf} + {R_PH:.6g} * {i_ref} + {L_MOTOR:.6g} * {didt} + 0.1 * ({i_ref} - i(Vm{x}))",
                    f"Vm{x} s{x} g{x} 0", f"Sg{x} g{x} p{x} one lat{k} gate",
                    f"Dh{x} p{x} bus body", f"Dl{x} 0 p{x} body",
                    f"Rw{x} p{x} w{x} {R_PH:.6g}", f"Lw{x} w{x} m{x} {L_MOTOR:.6g} ic={-iq * math.sin(th0 + shift):.6g}", f"Bemf{x} m{x} n{k} V = {emf}"]
            power.append(f"V(s{x}) * i(Vm{x})")
        out += [f"Vret{k} bus r{k} 0", f"Bbus{k} r{k} 0 I = ({' + '.join(power)}) / V(bus)"]
        saves += [f"i(Vret{k})", f"v(lat{k})", f"v(sense{k})"]
    out += [".control", f"tran 0.5u {t_end:g} 0 0.5u uic", f"wrdata {name}.dat " + " ".join(saves), ".endc", ".end"]
    return "\n".join(out) + "\n", saves


def simulate(args):
    name, kwargs = args
    text, saves = netlist(name, **kwargs)
    with tempfile.TemporaryDirectory() as tmp:
        (pathlib.Path(tmp) / f"{name}.cir").write_text(text)
        subprocess.run(["ngspice", "-b", f"{name}.cir"], cwd=tmp, check=True, capture_output=True, timeout=110)
        raw = np.loadtxt(pathlib.Path(tmp) / f"{name}.dat")
        if name == "worst":
            shutil.copy(pathlib.Path(tmp) / f"{name}.cir", HERE / "dual_worst.cir")
    d = {"t": raw[:, 0]}
    for i, s in enumerate(saves):
        d[s] = raw[:, 2 * i + 1]
    d["ret"] = -sum(d[f"i(Vret{k})"] for k in range(N_CH))              # A coming back from the bridges, both together
    trips = [d["t"][np.argmax(d[f"v(lat{k})"] > 0.5)] if (d[f"v(lat{k})"] > 0.5).any() else None for k in range(N_CH)]
    d["trips"] = trips
    return name, d


W_ORD = returned_watts(I_ORD, RPM_CORNER)
W_WORST = N_CH * returned_watts(I_HELD, RPM_TOP)
LADDER = (20.0, 40.0, 60.0, 76.0)
CASES = {
    "batt_ord": dict(amps=[0.0, I_ORD], rpm=RPM_CORNER, v0=V_FULL, battery=(V_FULL, R_BATT), t_end=2e-3),
    "batt_worst": dict(amps=[I_HELD] * N_CH, rpm=RPM_TOP, v0=V_FULL, battery=(V_FULL, R_BATT), t_end=2e-3),
    "gone_ord": dict(amps=[0.0, I_ORD], rpm=RPM_CORNER, v0=V_FULL),
    "gone_both": dict(amps=[I_HELD] * N_CH, rpm=RPM_TOP, v0=V_FULL),
    "worst": dict(amps=[I_HELD] * N_CH, rpm=RPM_TOP, v0=V_FULL, level=[TRIP_MOST] * N_CH),
    "tvs_early": dict(amps=[I_HELD] * N_CH, rpm=RPM_TOP, v0=V_FULL, level=[TRIP_MOST] * N_CH, tvs_start=TVS_EARLY, t_end=25e-3),
}
for a in LADDER:
    CASES[f"ladder_{a:.0f}"] = dict(amps=[a] * N_CH, rpm=RPM_TOP, v0=V_FULL, level=[TRIP_MOST] * N_CH)
# before the audit: the comparator on the converter's divider and its filter, the level at its top with 1 % parts
CASES["before"] = dict(amps=[I_HELD] * N_CH, rpm=RPM_TOP, v0=V_FULL, level=[TRIP_MOST_BEFORE] * N_CH, c_filt=C_BEFORE)
CASES["beforetvs"] = dict(amps=[I_HELD] * N_CH, rpm=RPM_TOP, v0=V_FULL, level=[TRIP_MOST_BEFORE] * N_CH, c_filt=C_BEFORE, tvs_start=TVS_EARLY, t_end=25e-3)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    RUN = dict(pool.map(simulate, CASES.items()))


def tail(d, name, span=0.3e-3):
    keep = d["t"] > d["t"][-1] - span
    return float(np.mean(d[name][keep]))


# ---------------------------------------------------------------- the report
print("Lesson 04 on the two-channel board: both external brake loads open. Where does braking energy go?")
print(f"\nPart 0: what circuit.py draws ({len(PARTS)} parts)")
ports = {p[3]:p[5]["1"] for p in BRAKE_PARTS if p[7].startswith("brake resistor ")}
report(ports == {"BRAKE A +":"VBUS", "BRAKE A -":"DUMP_SW_A", "BRAKE B +":"VBUS", "BRAKE B -":"DUMP_SW_B"}
       and all(any(p[7] == f"brake {b} switch" and p[5]["2"]==f"DUMP_SW_{b}" for p in BRAKE_PARTS) for b in "AB"),
       "two brake ports and switches present. Fault injection disconnects both external resistors, see lesson 25 for intact loads")
report(N_BULK == 12 and len(TVS) == 1 and len(OV_WATCHES) == N_CH and all(OV[ch]["net"] == f"M{ch}_OV_SENSE" for ch in circuit.CHANNELS),
       f"on the bus: {N_BULK} bulk capacitors, {C_BUS * 1e6:.0f} uF together, rated 80 V; {N_FET} MOSFETs rated {V_FET:.0f} V; one surge diode (SMBJ58A); "
       f"{len(OV_WATCHES)} over-voltage comparators, one in each channel, alike, each on a divider of its own ({', '.join(OV[ch]['net'] for ch in circuit.CHANNELS if OV[ch])}) "
       f"and each stopping its OWN bridge only")
note(f"left out: {C_CERAMIC * 1e6:.0f} uF of ceramic capacitors on the bus as printed ({C_CERAMIC / C_BUS:.0%} more; they lose capacitance at this voltage, by an amount not read)")
tols = sorted({"not stated (1 %)" if p[1] is None else f"{p[1] * 100:g} %" for p in (OV[1]["up1"], OV[1]["up2"], OV[1]["lower"], OV[1]["ref_up"], OV[1]["ref_lo"])})
note(f"the trip: bus x {R_LOW / 1e3:g}k / {(R_UP + R_LOW) / 1e3:g}k against 3.3 V x {OV[1]['ref_lo'][0] / 1e3:g}k / {(OV[1]['ref_up'][0] + OV[1]['ref_lo'][0]) / 1e3:g}k = {V_REF:.3f} V, which "
     f"is {TRIP:.1f} V on the bus (circuit.py's figure: {circuit.ENTRY['bus_trip_V']} V). On the real rail {TRIP_NOM:.1f} V, and {level(OV[1], -1):.1f} to {TRIP_MOST:.1f} V with the "
     f"regulator's 0.588 to 0.612 V (BK3 p4), the level's resistors at {' and '.join(tols)} and the rail's at {' and '.join(sorted({f'{p[1] * 100:g} %' for p in FB if p[1]}))} as "
     f"their values state, and the comparator's 3 mV (CMP p8). Before the audit, every resistor taken as 1 %: up to {TRIP_MOST_BEFORE:.1f} V")
note(f"the divider's capacitor, {C_FILT * 1e9:g} nF, sees {R_UP / 1e3:g}k and {R_LOW / 1e3:g}k side by side: time constant {TAU * 1e6:.1f} us (before the audit, the converter's "
     f"{C_BEFORE * 1e9:g} nF: {TAU_BEFORE * 1e6:.0f} us). The comparator watches the bus through it; the logic after it adds about {T_LOGIC * 1e6:g} us")
e_room = 0.5 * C_BUS * (TRIP ** 2 - V_FULL ** 2)
e_rotor = 0.5 * J_ROTOR * omega(RPM_TOP) ** 2
note(f"for scale: from a full battery's {V_FULL} V to the trip the capacitors take 1/2 x {C_BUS * 1e3:.1f} mF x ({TRIP:.1f}^2 - {V_FULL}^2) = {e_room:.2f} J. "
     f"One rotor at {RPM_TOP:.0f} rpm holds {e_rotor:.0f} J (inertia {J_ROTOR:g} kg m2, ASSUMED): {e_rotor / e_room:.0f} times that")
rpm_none = I_HELD * R_PH / (FLUX * PAIRS) * 60 / (2 * math.pi)
note(f"below {rpm_none:.0f} rpm, braking at {I_HELD:.0f} A sends nothing back: the back-EMF is under {I_HELD:.0f} A x {R_PH * 1e3:.1f} mohm, and the windings burn it all")

print(f"\nPart A: the battery is joined ({V_FULL} V, {R_BATT} ohm with its lead) and takes the current")
d = RUN["batt_ord"]
v_hand, i_hand = bus_with_battery(W_ORD, V_FULL, R_BATT)
i_sim, v_sim = tail(d, "i(Vbat)"), tail(d, "v(bus)")
e_ord = FLUX * PAIRS * omega(RPM_CORNER)
report(abs(i_sim / i_hand - 1) < TOL_I and abs(v_sim - v_hand) < TOL_V,
       f"one channel braking at {I_ORD:.0f} A from {RPM_CORNER:.0f} rpm: by hand 1.5 x ({e_ord:.1f} V x {I_ORD:.0f} A - {I_ORD:.0f}^2 x {R_PH * 1e3:.1f} mohm) = {W_ORD:.0f} W "
       f"comes back, {i_hand:.1f} A into the battery, bus {v_hand:.2f} V; simulated {i_sim:.1f} A and {v_sim:.2f} V (within {TOL_I:.0%} and {TOL_V} V)")
note("lesson 15's whole simulation measured 25.8 A back and 52.2 V there. Its figure is lower because it is the BATTERY's current: its other channel was")
note("still drawing, the motor had slowed in the 4 ms before it measured, and the current was still being ramped. Not re-run here")
d = RUN["batt_worst"]
v_hand, i_hand = bus_with_battery(W_WORST, V_FULL, R_BATT)
i_sim, v_sim = tail(d, "i(Vbat)"), tail(d, "v(bus)")
e_top = FLUX * PAIRS * omega(RPM_TOP)
report(abs(i_sim / i_hand - 1) < TOL_I and abs(v_sim - v_hand) < TOL_V,
       f"both channels braking at {I_HELD:.0f} A from {RPM_TOP:.0f} rpm, the most this lesson asks: by hand {N_CH} x 1.5 x ({e_top:.1f} x {I_HELD:.0f} - {I_HELD:.0f}^2 x {R_PH * 1e3:.1f} mohm) "
       f"= {W_WORST:.0f} W, {i_hand:.1f} A, bus {v_hand:.2f} V; simulated {i_sim:.1f} A and {v_sim:.2f} V (within {TOL_I:.0%} and {TOL_V} V)")
TRIP_LEAST = level(OV[1], -1)
report(v_sim < TRIP_LEAST and d["trips"] == [None] * N_CH and v_sim < V_WORK,
       f"that is {TRIP - v_sim:.1f} V under the trip ({TRIP:.1f} V), {TRIP_LEAST - v_sim:.1f} V under its lowest level ({TRIP_LEAST:.1f} V), and no trip came: "
       f"this model with an accepting battery stays below the trip level even with both loads open")
r_trip = (TRIP - V_FULL) / (W_WORST / TRIP)
r_one = (TRIP - V_FULL) / (returned_watts(I_HELD, RPM_TOP) / TRIP)
note(f"by hand only: the trip is reached when the battery and lead have more than ({TRIP:.1f} - {V_FULL}) V / {W_WORST / TRIP:.0f} A = {r_trip:.3f} ohm "
     f"(one channel alone: {r_one:.3f} ohm). Lesson 15's low battery had 0.10 ohm, but 24 V of room")
t_stop = J_ROTOR * omega(RPM_TOP) / (KT * I_HELD)
note(f"OPEN, not a failure of this lesson: {i_hand:.0f} A INTO the battery is over the {PACK_LIMIT:.0f} A continuous design target, and no battery is chosen that is known to")
note(f"take it. With the assumed rotor the stop lasts {t_stop * 1e3:.0f} ms and the fuse sees about {i_hand ** 2 * t_stop / 3:.0f} A2s of its {circuit.ENTRY['fuse_melt_A2s']:.0f}; a load with real inertia lasts longer.")
note("The FPGA's charging limit (register 31) is what holds this down, and it is 0 = no limit after reset")

print("\nPart B: nothing takes the current (battery cut off, fuse open, plug out, or a bench supply). The bus starts at "
      f"{V_FULL} V")
for name, amps, rpm, watts, chans, level, what in (
        ("gone_ord", I_ORD, RPM_CORNER, W_ORD, 1, TRIP, f"one channel at {I_ORD:.0f} A from {RPM_CORNER:.0f} rpm"),
        ("gone_both", I_HELD, RPM_TOP, W_WORST, N_CH, TRIP, f"both channels at {I_HELD:.0f} A from {RPM_TOP:.0f} rpm"),
        ("worst", I_HELD, RPM_TOP, W_WORST, N_CH, TRIP_MOST, f"the same with both trips at their highest level, {TRIP_MOST:.1f} V: THE WORST CASE")):
    d = RUN[name]
    t_hand, v_hand = trip_by_hand(watts, V_FULL, level, TAU)
    t_plain = 0.5 * C_BUS * (level ** 2 - V_FULL ** 2) / watts
    tripped = [t for t in d["trips"] if t is not None]
    t_sim = max(tripped) if tripped else float("nan")
    v_trip_sim = float(np.interp(t_sim, d["t"], d["v(bus)"])) if tripped else float("nan")
    peak_hand, peak_sim = peak_by_hand(amps, rpm, v_hand, chans), float(d["v(bus)"].max())
    report(tripped and abs(t_sim / t_hand - 1) < TOL_T and abs(v_trip_sim - v_hand) < 1.0,
           f"{what}: {watts:.0f} W into {C_BUS * 1e3:.1f} mF is {watts / V_FULL / C_BUS / 1e3:.0f} V/ms at first. The bus itself passes {level:.1f} V after {t_plain * 1e3:.2f} ms. "
           f"By hand, behind the {TAU * 1e6:.1f} us filter, the trip acts at {t_hand * 1e3:.2f} ms with the bus at {v_hand:.1f} V; simulated {t_sim * 1e3:.2f} ms and {v_trip_sim:.1f} V "
           f"(within {TOL_T:.0%} and 1 V)")
    report(abs(peak_sim / peak_hand - 1) < TOL_PEAK,
           f"   then the windings empty into the bus: by hand {chans} x {winding_joules(amps, rpm, v_hand) * 1e3:.0f} mJ (3/4 x L x I2 is {0.75 * L_MOTOR * amps ** 2 * 1e3:.0f} mJ; the back-EMF "
           f"adds the rest) lifts it to {peak_hand:.1f} V; simulated peak {peak_sim:.1f} V (within {TOL_PEAK:.1%})")
    if name == "worst":
        worst_peak, worst_trip = peak_sim, v_trip_sim
    else:
        note(f"   against the ceilings: {peak_sim:.1f} V is {'UNDER' if peak_sim < V_WORK else 'OVER'} the driver's working {V_WORK:.0f} V and {'under' if peak_sim < V_ABS else 'OVER'} the {V_ABS:.0f} V of the driver and the capacitors")
report(worst_peak < V_WORK,
       f"THE LESSON'S CHECK, worst case: peak {worst_peak:.1f} V against {V_WORK:.0f} V, the gate driver's recommended maximum (DRV p11). "
       + (f"Held, with {V_WORK - worst_peak:.1f} V of room: the trip acts with the bus {worst_trip - TRIP_MOST:.1f} V past its level" if worst_peak < V_WORK else
          f"NOT HELD, by {worst_peak - V_WORK:.1f} V. The trip acts with the bus {worst_trip - TRIP_MOST:.1f} V past its level, behind its {TAU * 1e6:.1f} us filter"))
report(worst_peak < V_ABS,
       f"worst case against {V_ABS:.0f} V, the driver's absolute maximum (DRV p10) and the bulk capacitors' rating: {V_ABS - worst_peak:+.1f} V of room"
       + ("" if worst_peak < V_ABS else ". OVER: parts may be damaged") + f". The MOSFETs' {V_FET:.0f} V is not near")
d = RUN["worst"]
note(f"after the trip the bus STAYS high: {tail(d, 'v(bus)'):.1f} V at the end of the run. Only the surge diode (above its start) and the board's own supplies")
w_board = 12.0 * circuit.BY_HAND["+12V"] / 1e3          # circuit.py's own sum of what the 12 V rail carries at its worst
note(f"(at their worst 12 V x {circuit.BY_HAND['+12V']} mA = {w_board:.1f} W, circuit.py's sum: {0.5 * C_BUS * (V_WORK ** 2 - TRIP ** 2) / w_board * 1e3:.0f} ms from {V_WORK:.0f} V to {TRIP:.1f} V, longer when they draw less) "
     "bring it down. A trip does not clear until the FPGA resets it")

print("\nPart C: the surge diode, with the part that starts earliest (64.4 V), in the worst case")


def surge_diode(d):
    """(joules it took, its peak watts, its peak amps, the time its power takes to halve, the watts figure 1 allows for that, bus peak)"""
    p = d["i(Vtvs)"] * d["v(bus)"]
    after = d["t"] >= d["t"][np.argmax(p)]
    half = float(d["t"][after][np.argmax(p[after] < p.max() / 2)] - d["t"][np.argmax(p)])
    return float(np.trapezoid(p, d["t"])), float(p.max()), float(d["i(Vtvs)"].max()), half, TVS_W_1MS * (half / 1e-3) ** TVS_SLOPE, float(d["v(bus)"].max())


j_tvs, w_peak, i_peak, t_half, allowed, v_pk = surge_diode(RUN["tvs_early"])
j_hand = 0.5 * C_BUS * (v_pk ** 2 - TVS_EARLY ** 2)
tau_hand = TVS_OHMS * C_BUS
report(abs(j_tvs / j_hand - 1) < 0.10,
       f"by hand it must take what the capacitors hold above its start, 1/2 x {C_BUS * 1e3:.1f} mF x ({v_pk:.1f}^2 - {TVS_EARLY}^2) = {j_hand:.2f} J, with a time constant of "
       f"{TVS_OHMS:.1f} ohm x {C_BUS * 1e3:.1f} mF = {tau_hand * 1e3:.1f} ms; simulated {j_tvs:.2f} J in 25 ms (within 10 %), peak {i_peak:.1f} A and {w_peak:.0f} W, bus peak {v_pk:.1f} V")
report(w_peak < allowed * TVS_HOT,
       f"its rating for a pulse that halves in {t_half * 1e3:.1f} ms: 600 W x ({t_half * 1e3:.1f} ms / 1 ms)^{TVS_SLOPE} = {allowed:.0f} W cold (TVS figure 1, by eye), "
       f"{allowed * TVS_HOT:.0f} W from a 60 C start (figure 2, by eye). It sees {w_peak:.0f} W: {w_peak / (allowed * TVS_HOT):.0%} of that")
note("the surge diode is the only thing that pulls the bus down quickly after such a trip, and it is not sized as a brake resistor: once, yes; again and again, not known")

print(f"\nPart D: how much braking stays under {V_WORK:.0f} V with nothing to take it (the worst case's trip level and speed throughout), and before the audit")
print(f"        both channels braking at        returned at {V_FULL} V     trip acts with the bus at     peak")
safe = 0.0
for a in LADDER:
    d = RUN[f"ladder_{a:.0f}"]
    w = N_CH * returned_watts(a, RPM_TOP)
    tripped = [t for t in d["trips"] if t is not None]
    at = float(np.interp(max(tripped), d["t"], d["v(bus)"])) if tripped else float("nan")
    pk = float(d["v(bus)"].max())
    safe = a if pk < V_WORK and a > safe else safe
    print(f"        {a:5.0f} A each                   {w / V_FULL:6.1f} A                 {at:6.1f} V                  {pk:5.1f} V  {'under' if pk < V_WORK else 'OVER'} {V_WORK:.0f} V")
note(f"so as drawn, braking at up to {safe:.0f} A a channel from top speed stays under {V_WORK:.0f} V with no battery; {I_HELD:.0f} A does not" if safe < I_HELD
     else f"so as drawn, braking at {I_HELD:.0f} A a channel stays under {V_WORK:.0f} V even with no battery")
d = RUN["before"]
pk_b = float(d["v(bus)"].max())
t_hb, v_hb = trip_by_hand(W_WORST, V_FULL, TRIP_MOST_BEFORE, TAU_BEFORE)
pk_hb = peak_by_hand(I_HELD, RPM_TOP, v_hb, N_CH)
j_b, w_b, _, half_b, allowed_b, _ = surge_diode(RUN["beforetvs"])
report(abs(pk_b / pk_hb - 1) < TOL_PEAK,
       f"BEFORE THE AUDIT (the comparator on the converter's {BEFORE['net']}, {C_BEFORE * 1e9:g} nF, {TAU_BEFORE * 1e6:.0f} us; its level's top {TRIP_MOST_BEFORE:.1f} V with 1 % parts), "
       f"the worst case: the trip acts with the bus at {v_hb:.1f} V by hand, {float(np.interp(max(t for t in d['trips'] if t), d['t'], d['v(bus)'])):.1f} V simulated; "
       f"peak by hand {pk_hb:.1f} V, simulated {pk_b:.1f} V (within {TOL_PEAK:.1%}): {'under' if pk_b < V_ABS else 'OVER'} {V_ABS:.0f} V. As drawn now: {worst_trip:.1f} V and {worst_peak:.1f} V")
note(f"   then the earliest-starting surge diode took {j_b:.2f} J at {w_b:.0f} W peak, {w_b / (allowed_b * TVS_HOT):.0%} of its rating from a 60 C start; as drawn now "
     f"{j_tvs:.2f} J at {w_peak:.0f} W, {w_peak / (allowed * TVS_HOT):.0%}")

# ---------------------------------------------------------------- the plot
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 8))
for name, label, colour in (("gone_ord", f"one channel, {I_ORD:.0f} A from {RPM_CORNER:.0f} rpm", "tab:blue"), ("gone_both", f"both channels, {I_HELD:.0f} A from {RPM_TOP:.0f} rpm", "tab:orange"),
                            ("worst", "the same, trips at their highest level", "tab:red"), ("batt_worst", "the same braking with the battery joined", "tab:green")):
    d = RUN[name]
    ax1.plot(d["t"] * 1e3, d["v(bus)"], c=colour, label=label)
    if name == "worst":
        ax1.plot(d["t"] * 1e3, d["v(sense0)"] / K_DIV, c=colour, ls=":", label="what the comparator sees in that case (reading / divider)")
d = RUN["before"]
ax1.plot(d["t"] * 1e3, d["v(bus)"], c="gray", ls="--", lw=0.9, label=f"worst case before the audit ({C_BEFORE * 1e9:g} nF filter, 1 % parts)")
for level, name in ((TRIP, "trip, as drawn"), (TRIP_MOST, "trip, highest"), (V_WORK, "75 V: driver's recommended maximum"), (V_ABS, "80 V: driver's absolute maximum, capacitors' rating")):
    ax1.axhline(level, c="gray", lw=0.6, ls=":")
    ax1.text(2.98, level + 0.25, name, fontsize=7, ha="right")
ax1.set(xlabel="time (ms)", ylabel="bus voltage (V)", xlim=(0, 3), ylim=(V_FULL - 2, V_ABS + 4), title="Both brake loads open: the bus with nothing to take the current, and with a battery")
ax1.legend(loc="lower right", fontsize="x-small")
d = RUN["tvs_early"]
ax2.plot(d["t"] * 1e3, d["v(bus)"], c="tab:red", label="bus voltage (V)")
ax2.plot(d["t"] * 1e3, d["i(Vtvs)"] * 10, c="tab:purple", label="surge diode current x 10 (A)")
ax2.plot(d["t"] * 1e3, d["ret"] / 2, c="tab:blue", lw=0.8, label="current back from both bridges / 2 (A), until the trip")
ax2.axhline(TVS_EARLY, c="gray", lw=0.6, ls=":")
ax2.text(24.8, TVS_EARLY + 0.5, "the earliest-starting surge diode: 64.4 V", fontsize=7, ha="right")
ax2.set(xlabel="time (ms)", xlim=(0, 25), ylim=(0, 90), title="After the trip, worst case: only the surge diode brings the bus down, and only to its own start")
ax2.legend(loc="center right", fontsize="x-small")
fig.tight_layout()
fig.savefig(HERE / "dual_brake.png", dpi=110)
print("\n        plot: dual_brake.png; the worst case's netlist: dual_worst.cir")
print("RESULT: " + ("all checks pass" if ok else "FAIL (see above). The two-channel board as drawn does not pass this lesson's check"))
sys.exit(0 if ok else 1)
