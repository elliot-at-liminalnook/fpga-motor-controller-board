#!/usr/bin/env python3
"""Lesson 03 again, for the two-channel board: does "a filter trades noise for delay" hold there, and is it safe?

Lesson 03 (run.py, README.md) was written for the copied VESC 6 board. Its claim: one capacitor sets both how much
ripple is left on the current reading and how late the reading is, so the board has a switch and "the controller
picks the setting that suits what it is doing". The two-channel board (board/dual/circuit.py) keeps that filter on
all six current readings, and a second one on the six phase-voltage readings. Three things are different there, and
each changes what the lesson's claim is worth:

  1. a 100 kohm resistor now sits across every filter switch (lesson 14's fix: it keeps the switched capacitor
     charged, so that closing the switch does not trip the bridge);
  2. the current is measured in the motor wire and read at one chosen moment of every PWM period, 1.6 us after the
     middle (fpga/dual/rtl/channel_core.v, SAMPLE_LAG). (PWM: the switching of the bridge, 20 kHz here.);
  3. the board's own overcurrent trip (six comparators, +-80 A) watched the SAME filtered signal until 2026-12-10, so
     the slow setting slowed the trip (this script found it: 491 A for a shorted wire). Since board/decisions.md 41 f
     each comparator has a fixed 1 kohm and 1 nF of its own from the amplifier (M<n>_TRIP_x). Part 2 runs both.

Every part value is read from board/dual/circuit.py when this script runs; SAMPLE_LAG is read from channel_core.v;
the motor's figures are read from sim/14_closed_loop/run.py as text. Nothing is typed in twice.

  part 1  the lesson's own three figures (cutoff, 20 kHz ripple that gets through, time to 63 %), with this board's
          parts, and two new ones the 100 kohm brings: the fast setting reads 1 % low for 1.5 ms after a change;
  part 2  a motor wire shorted to the battery's negative (lesson 14's fault): how far the current gets before the
          trip acts, on each setting;
  part 3  what the converter reads at its moment, against the true average current, with this board's real ripple;
  part 4  the moment of switching, with the motor turning (lesson 03 left it out; lesson 14 did it standing still);
  part 5  the phase-voltage filter: its cutoff, and what the resistor across ITS switch costs.

Each figure is worked out by hand first, then measured from an ngspice run. The script fails (exit code 1) if the
two differ by more than the tolerance printed beside the figure, or if the board does not do what a line claims.

Documents (PDF pages; files in docs/datasheets):
  AMP = TI INA240, SBOS662C         SW  = TI SN74LVC1G66, SCES323R      CMP = TI LM339LV
  FET = Infineon IPB027N10N5        DRV = TI DRV8353, SLVSDY6A          ADC = TI ADS7038, SBAS979C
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
sys.path.insert(0, str(ROOT / "board/channel"))
sys.path.insert(0, str(ROOT / "board/dual"))
import circuit  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"        {text}")


def close(sim, hand, tol):
    return abs(sim - hand) <= tol * abs(hand)


def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


def par(a, b):
    return a * b / (a + b)


# ---------------------------------------------------------------- datasheet figures (not in circuit.py)
AMP_GAIN = {"INA240A1": 20.0, "INA240A2": 50.0, "INA240A3": 100.0, "INA240A4": 200.0}     # V/V, AMP p5
AMP_BW = 400e3              # Hz, -3 dB bandwidth, all gains, AMP p5 (typical). Modelled as one lag, as lessons 11 and 14 do
AMP_TOP_DROP = 0.2          # V: the output reaches VS - 0.2 V at the least (AMP p5: VS - 0.05 typical, VS - 0.2 worst; given at VS = 5 V)
AMP_NOISE = 40e-9           # V per root hertz at the input, AMP p5
SW_RON = 7.5                # ohm, closed, typical at a 3 V supply (15 at most), SW p7
SW_COFF = 6e-12             # F, each terminal of the open switch, typical at 5 V, SW p7
SW_LEAK = (0.1e-6, 1e-6)    # A, open switch leakage at most: at 25 C, and over temperature; at a 5.5 V supply, SW p7
CMP_TPD = 600e-9            # s, comparator, typical, CMP p1
DRV_TPD = 200e-9            # s, gate driver, input to gate, DRV p12 (the figure channel_core.v and lesson 14 use)
FET_PULSE = 664.0           # A, pulsed drain current at most, case at 25 C, FET p3
FET_RON = 2.4e-3            # ohm, typical at 25 C and 10 V on the gate (2.7 at most), FET p4. Typical: less resistance, more current
VDS_DEFAULT = (0.6, 1.0)    # V: the driver's own overcurrent level as it powers up. DRV p62 gives BOTH: the table says
#                             1001b (0.6 V), the picture of the register above it says 1101b (1 V). dual_top.v never
#                             writes the driver's registers (cs_drv_n is held high), so the power-up value is what runs.
ADC_BITS = 12
VCC = 3.3

# ---------------------------------------------------------------- the circuit's values, from circuit.py
PARTS = circuit.PARTS
RAILS = {"GND", "+3V3"}


def two_pin(lib, a, b):
    """The parts of one kind joining nets a and b."""
    return [p for p in PARTS if p[2] == lib and set(p[5].values()) == {a, b}]


def one(found, what):
    if len(found) != 1:
        sys.exit(f"circuit.py no longer has exactly one {what} (found {len(found)}): this lesson needs another look")
    return found[0]


def current_chain(ch, ph):
    """One current reading's parts, found by how they are joined, not by name."""
    so = f"M{ch}_SO_{ph}"
    amp = one([p for p in PARTS if p[2] == "channel:INA240" and so in p[5].values()], f"amplifier on {so}")
    adc_nets = {n for p in PARTS if p[2] == "channel:ADS7038" for n in p[5].values()}
    cmp_nets = {n for p in PARTS if p[2] == "channel:LM339LV" for n in p[5].values()}
    from_so = {(set(p[5].values()) - {so}).pop(): p for p in PARTS if p[2] == "Device:R" and so in p[5].values()}
    adc = one([n for n in from_so if n in adc_nets], f"resistor from {so} to a converter pin")
    trip = one([n for n in from_so if n in cmp_nets], f"resistor from {so} to a comparator pin")
    sw = one([p for p in PARTS if p[3].startswith("SN74LVC1G66") and adc in (p[5]["1"], p[5]["2"])], f"switch on {adc}")
    cf = sw[5]["2"] if sw[5]["1"] == adc else sw[5]["1"]
    c = {"gain": AMP_GAIN[amp[3][:8]], "rf": value_of(from_so[adc][3]), "cfast": value_of(one(two_pin("Device:C", adc, "GND"), f"capacitor on {adc}")[3]),
         "cslow": value_of(one(two_pin("Device:C", cf, "GND"), f"capacitor on {cf}")[3]), "rkeep": value_of(one(two_pin("Device:R", adc, cf), f"resistor across the switch on {adc}")[3]),
         "own_trip": trip != adc}
    if c["own_trip"]:
        c["rt"], c["ct"] = value_of(from_so[trip][3]), value_of(one(two_pin("Device:C", trip, "GND"), f"capacitor on {trip}")[3])
    return c


def phase_chain(ch, ph):
    """The phase filter AS REWIRED by decisions.md 41 g (2026-12-10): the switch between the divider's tap and the
    capacitor, the capacitor's far end on ground, the keep resistor across the switch (as the current filter). Until
    2026-12-10 this read the old wiring (capacitor between the tap and the switch, switch and keeper to ground), and
    stopped here on the rewired circuit."""
    mot, mid, sens = f"M{ch}_MOT_{ph}", f"M{ch}_SENS_MID_{ph}", f"M{ch}_SENS_{ph}"
    sw = one([p for p in PARTS if p[3].startswith("SN74LVC1G66") and sens in (p[5]["1"], p[5]["2"])], f"switch on {sens}")
    pf = sw[5]["2"] if sw[5]["1"] == sens else sw[5]["1"]
    cap = one(two_pin("Device:C", pf, "GND"), f"switched capacitor on {pf}")
    return {"rup": value_of(one(two_pin("Device:R", mot, mid), "upper 1")[3]) + value_of(one(two_pin("Device:R", mid, sens), "upper 2")[3]),
            "rlo": value_of(one(two_pin("Device:R", sens, "GND"), "lower")[3]), "c": value_of(cap[3]), "rkeep": value_of(one(two_pin("Device:R", sens, pf), "keeper")[3])}


chains = [current_chain(ch, ph) for ch in circuit.CHANNELS for ph in circuit.PHASES]
phases = [phase_chain(ch, ph) for ch in circuit.CHANNELS for ph in circuit.PHASES]
if any(c != chains[0] for c in chains) or any(p != phases[0] for p in phases):
    sys.exit("the six current filters (or the six phase filters) in circuit.py are no longer alike: this lesson needs another look")
F, PH = chains[0], phases[0]
RF, CFAST, CSLOW, RKEEP = F["rf"], F["cfast"], F["cslow"], F["rkeep"]
SHUNT = float(re.search(r"([\d.]+)m\b", one([p for p in PARTS if p[2] == "channel:Shunt_Kelvin" and "M1_SNS_P_A" in p[5].values()], "shunt")[3]).group(1)) * 1e-3
K = SHUNT * F["gain"]                       # V per A at the filter
VMID = VCC / 2                              # the amplifier's output at no current: REF1 on ground, REF2 on 3.3 V (circuit.py)
NOTES = {p[7]: p[3] for p in PARTS}
r_top, r_mid, r_bot = (value_of(NOTES[f"trip thresholds, {w}"]) for w in ("top", "middle", "bottom"))
TRIP_HI = VCC * (r_mid + r_bot) / (r_top + r_mid + r_bot)
TRIP_LO = VCC * r_bot / (r_top + r_mid + r_bot)
TRIP_A = (TRIP_HI - VMID) / K
ENTRY = circuit.ENTRY
VBAT, RBAT, CBUS, VTRIP = ENTRY["battery_V"], ENTRY["battery_ohm"], ENTRY["bus_F"], ENTRY["bus_trip_V"]

# ---------------------------------------------------------------- the FPGA's and the motor's figures, read as text
core = (ROOT / "fpga/dual/rtl/channel_core.v").read_text()
CLK = 36e6                                  # Hz, the FPGA's clock (the task's figure: dead time 15 / 36 MHz)
T_PWM = 1800 / CLK                          # 50 us: 20 kHz
SAMPLE_LAG = int(re.search(r"parameter\s+SAMPLE_LAG\s*=\s*(\d+)", core).group(1)) / CLK
l14 = (ROOT / "sim/14_closed_loop/run.py").read_text()
KT = float(re.search(r"^KT = ([\d.]+)", l14, re.M).group(1))
PAIRS = int(re.search(r"^PAIRS = (\d+)", l14, re.M).group(1))
m = re.search(r"^R, L, V_BUS = ([\d.e-]+), ([\d.e-]+), ([\d.e-]+)", l14, re.M)
R_MOTOR, L_MOTOR = float(m.group(1)), float(m.group(2))
FLUX = KT / (1.5 * PAIRS)
L_CABLE, R_CABLE = 2e-6, 0.010              # lesson 14's shorted cable: "10 mohm and 2 uH"
I_HOLD = 76.0                               # A, the most the board holds (sim/15_limits/README.md)

TAU_A = 1 / (2 * math.pi * AMP_BW)
G0 = RKEEP / (RKEEP + RF)                   # fast setting: the share that arrives at once (see part 1)
TAU_FAST = par(RF, RKEEP) * CFAST
TAU_SLOW = RF * (CFAST + CSLOW)
TAU_KEEP = (RF + RKEEP) * CSLOW
AMP_TOP = VCC - AMP_TOP_DROP
RIPPLE_F, RIPPLE_V, STEP_V, STEP_T = 1 / T_PWM, 10e-3, 100e-3, 400e-6       # lesson 03's test signal: 1 A of ripple, a 10 A step
SHARE = 1 - math.exp(-1)

WORK = pathlib.Path(tempfile.mkdtemp(prefix="lesson03dual_"))


def spice(name, netlist, keep=False):
    """Run one netlist; return the files it wrote as arrays."""
    path = WORK / f"{name}.cir"
    netlist = f"* Lesson 03 for the two-channel board, {name}. Written by dual.py from board/dual/circuit.py; do not edit.\n" + netlist
    path.write_text(netlist)
    if keep:
        (HERE / f"dual_{name}.cir").write_text(netlist)
    done = subprocess.run(["ngspice", "-b", path.name], cwd=WORK, capture_output=True, text=True, timeout=100)
    if done.returncode:
        sys.exit(f"ngspice failed on {name}:\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}")
    return {f.stem.split("__")[1]: np.loadtxt(f) for f in WORK.glob(f"{name}__*.dat")}


def amp(p, source):
    """The amplifier: one lag at its bandwidth, and an output that cannot pass its limits."""
    return (f"Ra{p} {source} {p}al 1k\nCa{p} {p}al 0 {TAU_A / 1e3:.6g}\n"
            f"B{p} {p}so 0 V = min(max(v({p}al), 0.01), {AMP_TOP})\n")


def filt(p, slow, own_trip=None, switch=None):
    """One current filter as circuit.py draws it, from node <p>so. The switch is a resistance (lesson 03's way)
    unless a control node is given. Returns the netlist lines and the name of the node the comparators watch."""
    own_trip = F["own_trip"] if own_trip is None else own_trip
    text = (f"Rf{p} {p}so {p}adc {RF}\nCf{p} {p}adc 0 {CFAST}\nCw{p} {p}adc {p}cf {SW_COFF}\n"
            f"Cs{p} {p}cf 0 {CSLOW}\nRk{p} {p}adc {p}cf {RKEEP}\n")
    text += f"S{p} {p}adc {p}cf {switch} 0 SW66\n" if switch else f"Rw{p} {p}adc {p}cf {SW_RON if slow else 1e9}\n"
    if own_trip:
        text += f"Rt{p} {p}so {p}trip {F.get('rt', RF)}\nCt{p} {p}trip 0 {F.get('ct', CFAST)}\n"
    return text, f"{p}trip" if own_trip else f"{p}adc"


print(f"From circuit.py: shunt {SHUNT * 1e3:g} mohm x gain {F['gain']:g} = {K * 1e3:g} mV per A, centred on {VMID:.2f} V; filter {RF / 1e3:g} kohm into {CFAST * 1e9:g} nF, "
      f"{CSLOW * 1e9:g} nF switched in, {RKEEP / 1e3:g} kohm across the switch;")
print(f"  trip levels {TRIP_LO:.3f} V and {TRIP_HI:.3f} V = +-{TRIP_A:.1f} A, watching {'their own filter' if F['own_trip'] else 'the SAME node as the converter (the switched one)'}; "
      f"phase divider {PH['rup'] / 1e3:g}k over {PH['rlo'] / 1e3:g}k, {PH['c'] * 1e9:g} nF switched, {PH['rkeep'] / 1e3:g} kohm across its switch.")
print(f"From channel_core.v: the currents are read {SAMPLE_LAG * 1e6:.2f} us after the middle of the period, on either setting. "
      f"Motor (lesson 14): {L_MOTOR * 1e6:g} uH, {R_MOTOR * 1e3:g} mohm, {PAIRS} pole pairs.")

# ================================================================ part 1: the lesson's figures with this board's parts
print("\n1. The filter alone, fed by a perfect source: lesson 03's three figures with this board's parts")


def hand1(slow):
    """By hand. Slow: the closed switch shorts the 100 kohm, and the two capacitors add: lesson 03's sums.
    Fast: at 20 kHz the 15 nF is 530 ohm, nothing beside the 100 kohm in series with it, so that branch is a plain
    100 kohm to ground. It makes a divider with the 1 kohm (G0 = 100 / 101 gets through) and the 1 nF sees the two
    resistors side by side (990 ohm)."""
    if slow:
        g, tau = 1.0, TAU_SLOW
    else:
        g, tau = G0, TAU_FAST
    f_c = math.sqrt(2 * g * g - 1) / (2 * math.pi * tau)        # where the share has fallen to 1 / sqrt 2 of the whole signal
    return {"cutoff frequency (kHz)": f_c / 1e3, "ripple after filter (mV)": RIPPLE_V * g / math.hypot(1, 2 * math.pi * RIPPLE_F * tau) * 1e3,
            "time to reach 63 % (us)": -tau * math.log(1 - SHARE / g) * 1e6}


net = (f"Vrip rip 0 dc {VMID} ac 1 SIN({VMID} {RIPPLE_V} {RIPPLE_F})\nVstep in rip PULSE(0 {STEP_V} {STEP_T} 1n 1n 1 2)\n"
       "* f, s: the filter alone, fast and slow. af, as: the same behind the amplifier's own lag\n"
       "Vf fso in 0\nVs sso in 0\n" + filt("f", False)[0] + filt("s", True)[0] + amp("af", "in") + filt("af", False)[0] + amp("as", "in") + filt("as", True)[0] +
       ".tran 20n 800u 0 20n\n.control\nset wr_singlescale\nrun\nwrdata part1__tran.dat v(in) v(fadc) v(sadc)\nac dec 200 1 10meg\n"
       "wrdata part1__ac.dat vm(fadc) vm(sadc) vp(afadc) vp(asadc)\n.endc\n.end\n")
d1 = spice("part1", net, keep=True)
t, v_in, ac = d1["tran"][:, 0], d1["tran"][:, 1], d1["ac"]
freq = ac[:, 0]
got1 = {}
for slow, col, label in ((False, 1, "Fast setting, switch open"), (True, 2, "Slow setting, switch closed")):
    v_out, gain = d1["tran"][:, col + 1], ac[:, col]
    steady = (t >= STEP_T - 2 * T_PWM) & (t < STEP_T)
    step_only = v_out - np.interp(t - 2 * T_PWM, t, v_out)         # lesson 03's way of taking the ripple out
    after = t >= STEP_T
    i = np.argmax(step_only[after] >= SHARE * STEP_V)
    got = {"cutoff frequency (kHz)": np.interp(1 / math.sqrt(2), gain[::-1], freq[::-1]) / 1e3,
           "ripple after filter (mV)": (v_out[steady].max() - v_out[steady].min()) / 2 * 1e3,
           "time to reach 63 % (us)": np.interp(SHARE * STEP_V, step_only[after][i - 1:i + 1], (t[after] - STEP_T)[i - 1:i + 1]) * 1e6}
    got1[slow] = (got, v_out, gain, step_only)
    print(f"  {label}")
    for name, h in hand1(slow).items():
        report(close(got[name], h, 0.02), f"  {name:26s} sim {got[name]:8.3f}  hand {h:8.3f}  diff {abs(got[name] / h - 1):5.1%}  (within 2 %)")
note(f"lesson 03's own figures for the fast setting were 159.2 kHz, 9.92 mV and 1.000 us: the {RKEEP / 1e3:g} kohm moves them by about 1 %.")

# -- the new figure: the fast setting's last 1 % is slow
net = (f"Vstep in 0 PULSE({VMID} {VMID + STEP_V} 100u 1n 1n 1 2)\nVf fso in 0\n" + filt("f", False)[0] +
       ".tran 0.5u 8m 0 0.5u\n.control\nset wr_singlescale\nrun\nwrdata tail__tran.dat v(fadc)\n.endc\n.end\n")
tail = spice("tail", net)["tran"]
tt, tv = tail[:, 0] - 100e-6, (tail[:, 1] - VMID) / STEP_V
at100 = np.interp(100e-6, tt, tv)
hand100 = 1 - (1 - G0) * math.exp(-100e-6 / TAU_KEEP)
late = tt > 20e-6
t_e = np.interp(-(1 - G0) / math.e, -(1 - tv[late]), tt[late])
report(close(1 - at100, 1 - hand100, 0.03), f"fast setting, 100 us after a step: the reading has {at100:.2%} of it, so it is {1 - at100:.2%} short. By hand {RF / 1e3:g} / ({RF / 1e3:g} + {RKEEP / 1e3:g}) "
       f"= {1 - G0:.2%}, less what has crept back, = {1 - hand100:.2%} (within 3 %)")
report(close(t_e, TAU_KEEP, 0.03), f"that shortfall dies away in {t_e * 1e3:.3f} ms (to 1/e of itself). By hand ({RF / 1e3:g} + {RKEEP / 1e3:g}) kohm x {CSLOW * 1e9:g} nF = {TAU_KEEP * 1e3:.3f} ms (within 3 %)")
F_KEEP = 1 / (2 * math.pi * TAU_KEEP)
note(f"So on the FAST setting the reading is exact for steady current and {1 - G0:.1%} low for anything quicker than about {F_KEEP:.0f} Hz "
     f"({F_KEEP * 60 / PAIRS:.0f} rpm for this motor): {I_HOLD:.0f} A asked at speed is {I_HOLD / G0:.1f} A in the wire" + ("." if F["own_trip"] else f", and the 'trip at {TRIP_A:.1f} A' acts at {TRIP_A / G0:.1f} A."))
note(f"The shunt is a 1 % part and the amplifier's gain is within 0.2 % (AMP p5), so this is as large as the parts' own error. It is the price of lesson 14's fix.")

# -- how late the reading is, for the motor's own current at top speed
RPM_TOP = 11000
F_TOP = RPM_TOP / 60 * PAIRS
lag_sim = {slow: -np.interp(F_TOP, freq, ac[:, 3 + slow]) / (2 * math.pi * F_TOP) for slow in (False, True)}
lag_hand = {False: TAU_A + TAU_FAST + (1 - G0) * TAU_KEEP / (1 + (2 * math.pi * F_TOP * TAU_KEEP) ** 2), True: TAU_A + TAU_SLOW}
for slow in (False, True):
    behind = (DRV_TPD + lag_sim[slow] - SAMPLE_LAG)
    report(close(lag_sim[slow], lag_hand[slow], 0.02), f"{'slow' if slow else 'fast'} setting behind the amplifier, the motor's current at {RPM_TOP} rpm ({F_TOP:.0f} Hz): the reading is {lag_sim[slow] * 1e6:.2f} us late. "
           f"By hand, amplifier {TAU_A * 1e6:.2f} + filter {(lag_hand[slow] - TAU_A) * 1e6:.2f} = {lag_hand[slow] * 1e6:.2f} us (within 2 %). With the driver's {DRV_TPD * 1e6:.1f} us and the FPGA reading "
           f"{SAMPLE_LAG * 1e6:.2f} us late on purpose, the reading is {behind * 1e6:+.2f} us = {360 * F_TOP * behind:+.2f} degrees of the motor's turn out")
slow_deg = 360 * F_TOP * (DRV_TPD + lag_sim[True] - SAMPLE_LAG)
note(f"On the slow setting at {RPM_TOP} rpm the loop works with a current picture {slow_deg:.1f} degrees old: of 60 A asked, 60 x sin({slow_deg:.1f}) = {60 * math.sin(math.radians(slow_deg)):.1f} A "
     f"goes where it makes no torque. SAMPLE_LAG does not change with the setting.")

# ================================================================ part 2: a shorted wire, and how late the trip is
print(f"\n2. A motor wire shorted to the battery's negative through {L_CABLE * 1e6:g} uH and {R_CABLE * 1e3:g} mohm of cable (lesson 14's fault), {VBAT} V battery")
T0, T_AFTER = 5e-6, CMP_TPD + DRV_TPD
SLOPE = VBAT / L_CABLE                       # A/s: by hand the bus stays at the battery's voltage and the resistances are left out


def hand_fault(slow, i0, own=False):
    """By hand: the reading follows a steady ramp through two lags (the amplifier, then the filter). In closed form
    y(t) = slope x [t - (ta + tf) + (ta^2 e^(-t/ta) - tf^2 e^(-t/tf)) / (ta - tf)]. If the amplifier reaches its
    limit first (it does on the slow setting), the filter then rises towards that limit on its own time constant."""
    g, tf = (1.0, F["rt"] * F["ct"]) if own else (1.0, TAU_SLOW) if slow else (G0, TAU_FAST)
    sv, v0 = K * SLOPE, VMID + K * i0

    def y(x):
        return v0 + g * sv * (x - (TAU_A + tf) + (TAU_A ** 2 * math.exp(-x / TAU_A) - tf ** 2 * math.exp(-x / tf)) / (TAU_A - tf))

    def a(x):
        return v0 + sv * (x - TAU_A * (1 - math.exp(-x / TAU_A)))

    def solve(fn, level):
        lo, hi = 0.0, 1e-3
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fn(mid) < level else (lo, mid)
        return hi
    t1 = solve(a, AMP_TOP)                     # when the amplifier's output stops rising
    if y(t1) >= TRIP_HI:
        tc = solve(y, TRIP_HI)
    else:
        tc = t1 + tf * math.log((AMP_TOP - y(t1)) / (AMP_TOP - TRIP_HI))
    return tc, i0 + SLOPE * (tc + T_AFTER)


# the last case is the wiring BEFORE the audit (decisions.md 41 f): the comparators on the switched node, slow setting
CASES2 = [("fast", False, 30.0, None), ("slow", True, 30.0, None), ("fast", False, -I_HOLD, None), ("slow", True, -I_HOLD, None), ("before", True, -I_HOLD, False)]


def fault(name, vbat):
    """The short, simulated: the battery and its resistance, the bus capacitors, one MOSFET and its shunt, the cable.
    The wire's own current (i0) is taken as steady and added to the cable's. Five copies of the reading's path."""
    text = (f"Vbat bat 0 {vbat}\nRbat bat bus {RBAT}\nCbus bus 0 {CBUS}\nSshort bus n1 ctl 0 SHORT\nVctl ctl 0 PULSE(0 1 {T0} 1n 1n 1 2)\n"
            f"Lc n1 n2 {L_CABLE}\nRc n2 n3 {R_CABLE}\nVi n3 0 0\n.model SHORT SW(Ron={FET_RON + SHUNT} Roff=1G Vt=0.5 Vh=0)\n")
    watch = []
    for n, (_, slow, i0, own) in enumerate(CASES2):
        p = f"c{n}"
        text += f"Bs{p} {p}in 0 V = {VMID} + {K} * ({i0} + i(Vi))\n" + amp(p, f"{p}in")
        lines, node = filt(p, slow, own_trip=own)
        text += lines
        watch.append(node)
    text += f".tran 2n 60u 0 2n\n.control\nset wr_singlescale\nrun\nwrdata {name}__tran.dat i(Vi) " + " ".join(f"v({w})" for w in watch) + "\n.endc\n.end\n"
    d = spice(name, text)["tran"]
    tm, cable, found = d[:, 0] - T0, d[:, 1], {}
    for n, (case, slow, i0, own) in enumerate(CASES2):
        v = d[:, 2 + n]
        over = np.argmax(v >= TRIP_HI)
        tc = np.interp(TRIP_HI, v[over - 1:over + 1], tm[over - 1:over + 1]) if over else None
        found[(case, i0)] = (tc, i0 + np.interp(tc + T_AFTER, tm, cable) if tc else None, v)
    return tm, cable, found


t2, i_cable, peaks = fault("part2", VBAT)
bound14 = TRIP_A + SLOPE * (TAU_A + RF * CFAST + T_AFTER + 0.8e-6)           # lesson 14's own hand bound, as its run.py writes it
for (name, slow, i0, own) in CASES2[:4]:
    tc, peak, _ = peaks[(name, i0)]
    h_tc, h_peak = hand_fault(slow, i0, own=F["own_trip"])
    if tc is None:
        report(False, f"{name} setting, {i0:+.0f} A in the wire when it shorts: the comparator's level is not crossed in 55 us")
        continue
    report(close(peak, h_peak, 0.15) and peak <= h_peak,
           f"{name} setting, {i0:+.0f} A in the wire when it shorts: the comparator's level is crossed {tc * 1e6:.2f} us after the short (by hand {h_tc * 1e6:.2f}), and "
           f"{T_AFTER * 1e6:.1f} us later (comparator {CMP_TPD * 1e6:.1f}, driver {DRV_TPD * 1e6:.1f}) the wire carries {peak:.0f} A. By hand {h_peak:.0f} A (the simulation must be under it, by no more than 15 %)")
note(f"The gap: by hand the current rises at a steady {SLOPE / 1e6:.1f} A/us. In the simulation the cable's {R_CABLE * 1e3:g} mohm, the MOSFET's {FET_RON * 1e3:g} and the shunt's {SHUNT * 1e3:g} "
     f"take up to {(R_CABLE + FET_RON + SHUNT) * peaks[('slow', -I_HOLD)][1]:.1f} V, and the {CBUS * 1e3:g} mF of bus capacitors sag as they supply it.")
worst_fast = max(peaks[("fast", 30.0)][1] or 9e9, peaks[("fast", -I_HOLD)][1] or 9e9)
worst_slow = max(peaks[("slow", 30.0)][1] or 9e9, peaks[("slow", -I_HOLD)][1] or 9e9)
at_trip = fault("part2b", VTRIP)[2]
slow_at_trip, fast_at_trip = at_trip[("slow", -I_HOLD)][1] or 9e9, at_trip[("fast", -I_HOLD)][1] or 9e9
report(worst_fast <= bound14, f"fast setting: {worst_fast:.0f} A at the worst is under lesson 14's bound for this fault, {TRIP_A:.0f} A + {SLOPE / 1e6:.0f} A/us x {(bound14 - TRIP_A) / SLOPE * 1e6:.1f} us = {bound14:.0f} A "
       f"(lesson 14's own simulation, with the whole bridge, found 130 A)")
report(worst_slow <= bound14, f"slow setting: the trip must stop the same fault as early. It does not: {worst_slow:.0f} A against {bound14:.0f} A, {worst_slow / worst_fast:.1f} times the fast setting's. "
       f"The comparators watch the node the 15 nF is switched onto, so the slow setting slows the TRIP as well as the reading"
       if not F["own_trip"] else f"slow setting: the comparators have their own filter, and the same fault reaches {worst_slow:.0f} A, under {bound14:.0f} A")
report(slow_at_trip < FET_PULSE, f"slow setting: is that under the MOSFET's pulsed-current limit of {FET_PULSE:.0f} A (FET p3)? Yes, by a factor of {FET_PULSE / worst_slow:.2f} on a full battery, and of "
       f"{FET_PULSE / slow_at_trip:.2f} with the bus at the over-voltage trip's {VTRIP} V ({slow_at_trip:.0f} A; the fast setting then {fast_at_trip:.0f} A). "
       f"That limit is for a MOSFET whose case is at 25 C; the datasheet's curve for a warm one was not read")
vds = [(lvl / FET_RON, (lvl / FET_RON + I_HOLD) / (SLOPE / 1e6) + 4.0) for lvl in VDS_DEFAULT]
note(f"The gate driver's own check (the voltage across a MOSFET that is on) is the only other guard. It is left at its power-up setting: {VDS_DEFAULT[0]} V or {VDS_DEFAULT[1]} V "
     f"(DRV p62 says both), which is {vds[0][0]:.0f} A or {vds[1][0]:.0f} A in {FET_RON * 1e3:g} mohm, held for 4 us (or 2: the same page): "
     f"about {-I_HOLD + SLOPE / 1e6 * vds[0][1]:.0f} A or {-I_HOLD + SLOPE / 1e6 * vds[1][1]:.0f} A by the time it acts. Not simulated.")
tc_b, peak_b, _ = peaks[("before", -I_HOLD)]
h_tc_b, h_peak_b = hand_fault(True, -I_HOLD, own=False)
report(peak_b is not None and close(peak_b, h_peak_b, 0.15) and peak_b <= h_peak_b,
       f"BEFORE THE AUDIT (the comparators on the node the {CSLOW * 1e9:g} nF is switched onto), slow setting, {-I_HOLD:+.0f} A: the level is crossed {tc_b * 1e6:.2f} us after the short "
       f"(by hand {h_tc_b * 1e6:.2f}) and the wire then carries {peak_b:.0f} A. By hand {h_peak_b:.0f} A (under it, by no more than 15 %). As drawn now: {peaks[('slow', -I_HOLD)][1]:.0f} A")
slope_m = VBAT / (1.5 * L_MOTOR)
TAU_TRIP = F["rt"] * F["ct"] if F["own_trip"] else None
note(f"A slower fault, by hand only: the bus across the motor's own windings (lesson 14's stopped clock) rises at {VBAT:g} V / (1.5 x {L_MOTOR * 1e6:g} uH) = {slope_m / 1e6:.1f} A/us. " +
     (f"Either setting (the comparators' own filter): {TRIP_A:.0f} + {slope_m / 1e6:.1f} x {(TAU_A + TAU_TRIP + T_AFTER) * 1e6:.1f} us = {TRIP_A + slope_m * (TAU_A + TAU_TRIP + T_AFTER):.0f} A. "
      f"Before the audit the slow setting gave {TRIP_A + slope_m * (TAU_A + TAU_SLOW + T_AFTER):.0f} A." if F["own_trip"] else
      f"Fast: {TRIP_A / G0:.0f} + {slope_m / 1e6:.1f} x {(TAU_A + TAU_FAST + T_AFTER) * 1e6:.1f} us = {TRIP_A / G0 + slope_m * (TAU_A + TAU_FAST + T_AFTER):.0f} A. "
      f"Slow: {TRIP_A:.0f} + {slope_m / 1e6:.1f} x {(TAU_A + TAU_SLOW + T_AFTER) * 1e6:.1f} us = {TRIP_A + slope_m * (TAU_A + TAU_SLOW + T_AFTER):.0f} A."))

# ================================================================ part 3: what the converter reads, with real ripple
print(f"\n3. What the converter reads, {SAMPLE_LAG * 1e6:.2f} us after the middle of the period, against the true average: this motor, 60 A, {VBAT} V")
I_RUN = 60.0
SPEEDS = (2000, 6000, 11000)
ANGLES_SIM = (20, 110, 200, 290)
T_READ = SAMPLE_LAG - DRV_TPD                # after the middle of the BRIDGE's period: its edges are the driver's 0.2 us late


def ripple(rpm, deg):
    """One PWM period of phase A's ripple (the current less its average), as corner times and values.

    The three half-bridges switch centred on the middle of the period, each high for its own share of it. Between two
    edges the voltage across phase A's winding is fixed, so the current is a straight line: slope = (voltage on the
    winding - what its average needs) / L. t = 0 is the middle of the time all three are low."""
    w = rpm * 2 * math.pi / 60 * PAIRS
    ang = [math.radians(deg) - k * 2 * math.pi / 3 for k in range(3)]
    volts = [(w * FLUX + R_MOTOR * I_RUN) * math.cos(a) - w * L_MOTOR * I_RUN * math.sin(a) for a in ang]
    shift = (max(volts) + min(volts)) / 2
    duty = [0.5 + (v - shift) / VBAT for v in volts]
    assert all(0 <= d <= 1 for d in duty), "the bridge cannot make this voltage"
    edges = sorted({0.0, T_PWM} | {T_PWM / 2 * (1 - d) for d in duty} | {T_PWM / 2 * (1 + d) for d in duty})
    times, values = [0.0], [0.0]
    for a, b in zip(edges, edges[1:]):
        mid = (a + b) / 2
        high = [abs(mid - T_PWM / 2) < d * T_PWM / 2 for d in duty]
        v_a = VBAT * (high[0] - sum(high) / 3)
        times.append(b)
        values.append(values[-1] + (v_a - volts[0]) / L_MOTOR * (b - a))
    times, values = np.array(times), np.array(values)
    mean = np.sum((values[1:] + values[:-1]) / 2 * np.diff(times)) / T_PWM
    return times, values - mean


def lagged(times, values, tau, gain, at):
    """By hand: a lag's answer to a repeating row of straight lines. On a line of slope s the lag trails by s x tau
    once settled, and gets there as e^(-t/tau). Write z = output - input: over a piece of length d,
    z_end = -s tau + (z_start + s tau) e^(-d/tau). Going once round the period must bring z back to where it began,
    which fixes z at the start. The amplifier is taken as a plain delay of TAU_A."""
    a, b = 1.0, 0.0
    for d, s in zip(np.diff(times), np.diff(values) / np.diff(times)):
        e = math.exp(-d / tau)
        a, b = a * e, -s * tau + (b + s * tau) * e
    z = b / (1 - a)
    out = []
    for x in np.atleast_1d(at):
        x, zz = (x - TAU_A) % T_PWM, z
        for t_a, t_b, v_a, v_b in zip(times, times[1:], values, values[1:]):
            s, d = (v_b - v_a) / (t_b - t_a), min(x, t_b) - t_a
            zz = -s * tau + (zz + s * tau) * math.exp(-d / tau)
            if x <= t_b:
                out.append(gain * (v_a + s * d + zz))
                break
    return np.array(out)


N_PER = 14
net, watch3 = "", []
for rpm in SPEEDS:
    for deg in ANGLES_SIM:
        p = f"r{rpm}a{deg}"
        times, values = ripple(rpm, deg)
        pts = [(n * T_PWM + x, VMID + K * y) for n in range(N_PER) for x, y in zip(times[1:], values[1:])]
        net += f"V{p} {p}in 0 PWL(0 {VMID}\n" + "".join(f"+ {x:.10g} {y:.9g}\n" for x, y in pts) + "+ )\n"
        for slow in (False, True):
            q = p + ("s" if slow else "f")
            net += amp(q, f"{p}in") + filt(q, slow)[0]
            watch3.append(f"v({q}adc)")
net += f".tran 10n {N_PER * T_PWM} {(N_PER - 2) * T_PWM} 10n\n.control\nset wr_singlescale\nrun\nwrdata part3__tran.dat " + " ".join(watch3) + "\n.endc\n.end\n"
d3 = spice("part3", net)["tran"]
t3 = d3[:, 0] - (N_PER - 1) * T_PWM
worst_diff, col, shown = 0.0, 1, None
sim_err = {False: [], True: []}
for rpm in SPEEDS:
    for deg in ANGLES_SIM:
        times, values = ripple(rpm, deg)
        for slow in (False, True):
            sim = (np.interp(T_READ, t3, d3[:, col]) - VMID) / K
            hand = lagged(times, values, TAU_SLOW if slow else TAU_FAST, 1.0 if slow else G0, T_READ)[0]
            worst_diff = max(worst_diff, abs(sim - hand))
            sim_err[slow].append(sim)
            if rpm == 6000 and deg == ANGLES_SIM[0]:
                shown = (times, values, shown[2] if shown else None, (d3[:, col] - VMID) / K) if slow else (times, values, (d3[:, col] - VMID) / K, None)
            col += 1
swing = {rpm: max(np.ptp(ripple(rpm, deg)[1]) for deg in range(0, 360, 5)) for rpm in SPEEDS}
report(worst_diff < 0.15, f"{len(SPEEDS) * len(ANGLES_SIM)} moments of the motor's turn ({', '.join(str(s) for s in SPEEDS)} rpm; {', '.join(str(a) for a in ANGLES_SIM)} degrees), both settings: "
       f"the reading's error in the simulation and by hand agree within {worst_diff:.2f} A at the worst (allowed 0.15 A; the ripple swings {min(swing.values()):.0f} to {max(swing.values()):.0f} A)")
note("The gap: by hand the amplifier is a plain delay; in the simulation it is a lag, which also rounds each corner of the ripple.")
grid = np.arange(0, T_PWM / 2, 0.1e-6)
table = {}
for rpm in SPEEDS:
    waves = [ripple(rpm, deg) for deg in range(0, 360, 5)]
    fast = np.array([lagged(tm, vl, TAU_FAST, G0, T_READ)[0] for tm, vl in waves])
    slow_all = np.array([lagged(tm, vl, TAU_SLOW, 1.0, grid) for tm, vl in waves])
    k_read = int(round(T_READ / 0.1e-6))
    table[rpm] = (np.abs(fast).max(), np.abs(slow_all[:, k_read]).max(), np.abs(slow_all).max(axis=0))
best = int(np.argmin(np.max([table[rpm][2] for rpm in SPEEDS], axis=0)))
print(f"        By hand, over the whole turn (72 angles):   {'speed':>9s} {'ripple swing':>13s} {'fast: error':>12s} {'slow: error':>12s} {'slow, read ' + format(grid[best] * 1e6, '.1f') + ' us late':>24s}")
for rpm in SPEEDS:
    print(f"        {'':44s}{rpm:6d} rpm {swing[rpm]:11.1f} A {table[rpm][0]:10.2f} A {table[rpm][1]:10.2f} A {table[rpm][2][best]:22.2f} A")
slow_worse = max(table[rpm][1] for rpm in SPEEDS) > max(table[rpm][0] for rpm in SPEEDS)
note(f"So with the reading taken where the FPGA takes it, the slow setting does NOT trade delay for a truer reading on this board: its error is "
     f"{max(table[rpm][1] for rpm in SPEEDS):.1f} A at the worst against the fast setting's {max(table[rpm][0] for rpm in SPEEDS):.2f} A." if slow_worse else
     "With the reading taken where the FPGA takes it, the slow setting's error is no larger than the fast setting's.")
note(f"Why: the ripple passes through its average at the middle of the period, and the fast filter, {(TAU_A + TAU_FAST + DRV_TPD) * 1e6:.1f} us behind, is read {SAMPLE_LAG * 1e6:.1f} us late to match. "
     f"The slow filter is {(TAU_A + TAU_SLOW + DRV_TPD) * 1e6:.1f} us behind and is read at the same moment.")
note("Phase C is read 5.3 us after A and B (channel_core.v, C_LATE), which this part leaves out.")
note(f"Reading the slow setting {grid[best] * 1e6:.1f} us after the middle ({round(grid[best] * CLK)} clocks; the counter that waits is 8 bits, 255 clocks at most) "
     f"is the best single moment for these three speeds; what is left then is in the last column.")
lsb = VCC / 2 ** ADC_BITS / K
noise = {slow: AMP_NOISE * F["gain"] * math.sqrt(1 / (4 * (TAU_A + (TAU_SLOW if slow else TAU_FAST)))) / K for slow in (False, True)}
note(f"Random noise, by hand only: the amplifier's {AMP_NOISE * 1e9:.0f} nV/rtHz x {F['gain']:g}, through a noise bandwidth of 1 / (4 x the two lags): fast {noise[False] * 1e3:.0f} mA, slow {noise[True] * 1e3:.0f} mA (rms). "
     f"One step of the {ADC_BITS}-bit converter is {lsb * 1e3:.0f} mA, so the amplifier's own noise is under one step on either setting. Switching spikes are not in this sum.")

# ================================================================ part 4: closing the switch while the motor turns
print(f"\n4. Changing to the slow setting at {RPM_TOP} rpm, {I_RUN:.0f} A, at the top of the current's wave")
T_SW = (math.ceil(9e-3 * F_TOP) + 0.25) / F_TOP
net = (f"Vsig in 0 SIN({VMID} {K * I_RUN} {F_TOP})\nVctl ctl 0 PULSE(0 {VCC} {T_SW} 5n 5n 1 2)\n.model SW66 SW(Ron={SW_RON} Roff=1G Vt={VCC / 2} Vh=0)\n" + amp("w", "in") + filt("w", False, switch="ctl")[0] +
       "* a twin that has been on the slow setting all along: what the reading is heading for\n" + amp("x", "in") + filt("x", True)[0] +
       f".tran 50n {T_SW + 150e-6} {T_SW - 100e-6} 50n\n.control\nset wr_singlescale\nrun\nwrdata part4__tran.dat v(wadc) v(wcf) v(in) v(xadc)\n.endc\n.end\n")
d4 = spice("part4", net)["tran"]
t4, v_adc, v_cf, v_sig = d4[:, 0] - T_SW, d4[:, 1], d4[:, 2], d4[:, 3]
before = np.interp(-0.1e-6, t4, v_adc)
low = v_adc[t4 > 0].min()
wk = 2 * math.pi * F_TOP * TAU_KEEP
cf_hand = VMID + G0 * K * I_RUN / (1 + wk ** 2)                  # the 15 nF follows the signal through 101 kohm: far behind, so near the middle
adc_hand = VMID + G0 * K * I_RUN
after_hand = (CFAST * adc_hand + CSLOW * cf_hand) / (CFAST + CSLOW)
report(close(before - low, adc_hand - after_hand, 0.05), f"the reading drops from {(before - VMID) / K:.1f} A to {(low - VMID) / K:.1f} A as the switch closes. By hand the two capacitors share their charge: "
       f"({CFAST * 1e9:g} nF x {(adc_hand - VMID) / K:.1f} A + {CSLOW * 1e9:g} nF x {(cf_hand - VMID) / K:.1f} A) / {(CFAST + CSLOW) * 1e9:g} nF = {(after_hand - VMID) / K:.1f} A (the drop within 5 %)")
report(TRIP_LO < low and v_adc.max() < TRIP_HI, f"it stays between the trip levels ({(TRIP_LO - VMID) / K:.0f} and {(TRIP_HI - VMID) / K:.0f} A): the {RKEEP / 1e3:g} kohm holds the 15 nF near the signal's AVERAGE, "
       f"so the jump is always towards the middle. " + ("The comparators do not watch this node now (their own filter), so the jump could not trip them in any case"
                                                       if F["own_trip"] else "Nothing trips"))
err50 = (np.interp(T_PWM, t4, v_adc) - np.interp(T_PWM, t4, d4[:, 4])) / K
settled = I_RUN / (1 + (2 * math.pi * F_TOP * TAU_SLOW) ** 2)       # what a filter always on slow shows at the top of the wave
hand50 = ((after_hand - VMID) / K - settled) * math.exp(-T_PWM / TAU_SLOW)
report(abs(err50 - hand50) < 0.3, f"one PWM period later the reading is still {err50:+.1f} A off what a filter that was always on slow shows. By hand ({(after_hand - VMID) / K:.1f} - {settled:.1f} A) x "
       f"e^(-{T_PWM * 1e6:.0f} us / {TAU_SLOW * 1e6:.0f} us) = {hand50:+.1f} A (within 0.3 A). "
       f"The FPGA skips the reading of the period in which it writes the setting (ads7038_link.v); the next one carries this error")
for i_leak in SW_LEAK:
    jump = i_leak * RKEEP * CSLOW / (CFAST + CSLOW) / K
    note(f"Not simulated, by hand: the open switch may leak {i_leak * 1e6:g} uA (SW p7, {'at 25 C' if i_leak == SW_LEAK[0] else 'over temperature'}, at a 5.5 V supply) through the {RKEEP / 1e3:g} kohm = {i_leak * RKEEP * 1e3:.0f} mV on the 15 nF, "
         f"a jump of {jump:.1f} A either way on closing: " + ("in the reading only, the comparators have their own filter." if F["own_trip"] else
         f"no trip below {TRIP_A - jump:.0f} A." if jump < TRIP_A - I_HOLD else f"ENOUGH TO TRIP when the current is over {TRIP_A - jump:.0f} A (the board holds up to {I_HOLD:.0f} A)."))

# ================================================================ part 5: the phase-voltage filter
print("\n5. The phase-voltage filter (not in lesson 03; the same switch on the phase dividers, wired as the current filter since 41 g, its keep resistor 1 Mohm since 42 f)")
RUP, RLO, CP, RKP = PH["rup"], PH["rlo"], PH["c"], PH["rkeep"]
net = "Vph mot 0 dc 25 ac 1\n"
for p, r in (("o", 1e9), ("i", SW_RON)):
    net += f"Ru{p} mot {p}sens {RUP}\nRl{p} {p}sens 0 {RLO}\nRw{p} {p}sens {p}pf {r}\nCw{p} {p}sens {p}pf {SW_COFF}\nRk{p} {p}sens {p}pf {RKP}\nCp{p} {p}pf 0 {CP}\n"
net += ".control\nset wr_singlescale\nac dec 200 0.01 100k\nwrdata part5__ac.dat vm(osens) vm(isens)\n.endc\n.end\n"
d5 = spice("part5", net)["ac"]
f5, g_out, g_in = d5[:, 0], d5[:, 1], d5[:, 2]
dc_hand = RLO / (RUP + RLO)
ac_hand = par(RLO, RKP) / (RUP + par(RLO, RKP))
fc_hand = 1 / (2 * math.pi * (par(RLO, RUP) + SW_RON) * CP)
fk_hand = 1 / (2 * math.pi * (RKP + par(RLO, RUP)) * CP)
fc_sim = np.interp(g_in[0] / math.sqrt(2), g_in[::-1], f5[::-1])
report(close(g_out[0], dc_hand, 0.005), f"filter out, steady voltage: {g_out[0]:.5f} of the phase voltage reaches the converter. By hand {RLO / 1e3:g} / {(RUP + RLO) / 1e3:g} = {dc_hand:.5f} (within 0.5 %)")
g1k = np.interp(1e3, f5, g_out)
report(close(g1k, ac_hand, 0.005), f"filter out, at 1 kHz: {g1k:.5f}, which is {1 - g1k / g_out[0]:.1%} LESS. By hand the {CP * 1e9:g} nF passes 1 kHz, so the {RKP / 1e3:g} kohm sits beside the {RLO / 1e3:g} kohm: "
       f"{ac_hand:.5f}, {1 - ac_hand / dc_hand:.1%} less (within 0.5 %). It turns over near {fk_hand:.0f} Hz")
report(close(fc_sim, fc_hand, 0.02), f"filter in: cutoff {fc_sim:.0f} Hz. By hand 1 / (2 pi x {par(RLO, RUP) + SW_RON:.0f} ohm x {CP * 1e9:g} nF) = {fc_hand:.0f} Hz (within 2 %): it turns the {RIPPLE_F / 1e3:.0f} kHz square wave into its average, "
       f"{TAU_SLOW and (par(RLO, RUP) + SW_RON) * CP * 1e6:.0f} us behind")
note(f"So with the filter OUT, anything on a motor wire quicker than {fk_hand:.0f} Hz reads {1 - ac_hand / dc_hand:.1%} low: a wire switching between 0 and {VBAT} V around {VBAT / 2:.1f} V reads "
     f"{VBAT / 2 * (1 - ac_hand / dc_hand):.2f} V short at each end. The bus reading has no such resistor, so the two disagree by that much.")
note(f"The 100 kohm drawn until 2026-12-10 cost {1 - (par(RLO, 100e3) / (RUP + par(RLO, 100e3))) / dc_hand:.2%} and recharged the capacitor in {(100e3 + par(RLO, RUP)) * CP * 1e3:.0f} ms; "
     f"the {RKP / 1e3:g} kohm now drawn costs {1 - ac_hand / dc_hand:.2%} and takes {(RKP + par(RLO, RUP)) * CP * 1e3:.0f} ms (decisions.md 42 f). "
     f"No comparator watches the phase readings, so a slow recharge cannot trip anything. The open switch's leakage, {SW_LEAK[1] * 1e6:g} uA at most over temperature (SW p7), "
     f"through {RKP / 1e3:g} kohm can hold the capacitor {SW_LEAK[1] * RKP:.2f} V off the divider ({SW_LEAK[1] * RKP / dc_hand:.0f} V of phase voltage): on switching the filter in, the reading "
     f"starts that far out and settles in about {par(RLO, RUP) * CP * 1e6:.0f} us. The FPGA reads converter inputs 0 and 1 only (ads7038_link.v), so nothing uses the phase voltages yet.")

# ================================================================ the picture
fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
(ax_f, ax_t), (ax_r, ax_s) = axes
for slow, colour, label in ((False, "tab:blue", "fast"), (True, "tab:red", "slow")):
    ax_f.loglog(freq, got1[slow][2], c=colour, label=f"{label} setting")
    ax_f.axvline(hand1(slow)["cutoff frequency (kHz)"] * 1e3, ls=":", c=colour)
ax_f.axvline(RIPPLE_F, ls="--", c="gray", label="20 kHz")
ax_f.axhline(1 / math.sqrt(2), ls="--", c="silver")
ax_f.set(xlabel="frequency (Hz)", ylabel="share that gets through", ylim=(0.003, 1.5), title="1. Both settings. Dotted: cutoffs by hand.\nThe fast curve steps down 1 % near 105 Hz (too small to see here)")
ax_f.legend()
us = t2 * 1e6
ax_t.plot(us, -I_HOLD + i_cable, c="k", label=f"current in the wire, from -{I_HOLD:.0f} A")
ax_t.axhline(FET_PULSE, ls="--", c="tab:orange", label=f"MOSFET pulse limit {FET_PULSE:.0f} A (25 C)")
for name, colour in (("fast", "tab:blue"), ("slow", "tab:red"), ("before", "tab:gray")):
    tc, peak, v = peaks[(name, -I_HOLD)]
    ax_t.plot(us, (v - VMID) / K, c=colour, ls="--" if name == "before" else "-",
              label=f"what the comparators see, {name} setting" if name != "before" else "the same, slow, BEFORE the audit")
    ax_t.plot([(tc + T_AFTER) * 1e6], [peak], "o", c=colour)
    ax_t.annotate(f"gates off: {peak:.0f} A", ((tc + T_AFTER) * 1e6, peak), textcoords="offset points", xytext=(6, -12), color=colour)
ax_t.axhline(TRIP_A, ls=":", c="gray", label=f"trip level {TRIP_A:.0f} A")
ax_t.set(xlabel="time since the short (us)", ylabel="A", xlim=(-2, 35), ylim=(-100, 720), title="2. A shorted wire: the trip now, and before the audit")
ax_t.legend(fontsize="x-small", loc="upper left")
times, values, v_fast, v_slow = shown
ax_r.plot(np.concatenate([times - T_PWM, times]) * 1e6, np.concatenate([values, values]), c="lightgray", lw=3, label="ripple in the wire (6000 rpm)")
ax_r.plot(t3 * 1e6, v_fast, c="tab:blue", label="after the fast filter")
ax_r.plot(t3 * 1e6, v_slow, c="tab:red", label="after the slow filter")
ax_r.axvline(T_READ * 1e6, ls="--", c="k", label="the converter reads here")
ax_r.axhline(0, c="gray", lw=0.5)
ax_r.set(xlabel="time since the middle of the period (us)", ylabel="current less its average (A)", xlim=(-25, 25), title="3. The reading should land on zero (the average)")
ax_r.legend(fontsize="small")
ax_s.plot(t4 * 1e6, (v_sig - VMID) / K, c="lightgray", lw=3, label="current in the wire")
ax_s.plot(t4 * 1e6, (v_adc - VMID) / K, c="tab:red", label="the reading")
ax_s.plot(t4 * 1e6, (v_cf - VMID) / K, c="tab:green", label="the 15 nF capacitor")
ax_s.axhline(TRIP_A, ls=":", c="gray")
ax_s.set(xlabel="time since the switch closed (us)", ylabel="A", xlim=(-50, 150), title=f"4. Closing the switch at {RPM_TOP} rpm, at the top of the wave")
ax_s.legend(fontsize="small")
fig.suptitle("Lesson 03 on the two-channel board")
fig.tight_layout()
fig.savefig(HERE / "dual.png", dpi=110)
shutil.rmtree(WORK, ignore_errors=True)

print("\nAll figures agree and the board does what each line claims." if ok else "\nFAILED: see the FAIL lines above. DUAL.md says what to change.")
sys.exit(0 if ok else 1)
