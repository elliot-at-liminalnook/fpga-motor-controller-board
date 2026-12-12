#!/usr/bin/env python3
"""Lesson 11 again, for the TWO-CHANNEL board: does "a reading at every duty cycle" hold for the board as now drawn?

Lesson 11 (run.py, README.md) was worked out for the single-channel board: 60 A, a 75 V bus ceiling, CSD19532 MOSFETs,
and no decision yet on WHEN the converter reads. Its claim: with the shunt in the motor wire every phase can be read in
every PWM period at every speed, ON ONE CONDITION: each phase is read at whichever quiet moment of the period is
further from its own last switching edge. This script redoes the lesson's hand sums and simulations with

  - the parts board/dual/circuit.py draws, READ WHEN THIS SCRIPT RUNS (shunt, amplifier, filter, the resistor that keeps
    the slow filter's capacitor charged, the trip's divider, the converters' reference resistor, the bus capacitors);
  - the timing the FPGA's code uses, READ FROM fpga/dual/rtl/channel_core.v AS TEXT (PWM half-period, dead time, the
    moment of the reading, how much later phase C is read);
  - this board's operating points: 76 A held, 80 A trip, 36 to 50.4 V battery, over-voltage trip at 60.3 V.

Three things are new against run.py, because this board has them and the old one did not:
  - the EDGES ARE THE REAL ONES: each switch turns on a dead time late, and the gate driver passes every edge on 0.2 us
    late. run.py's edges were ideal;
  - the HARDWARE TRIP watches the same filtered signal the converter reads, so the switching-edge disturbance reaches it;
  - the FPGA reads phases A and B together, once a period, a fixed time after the middle, and works C out.

Each check works a number out by hand, gets the same number from a simulation, and fails if the two differ by more
than the tolerance printed on the line. Two simulations are ngspice (the filter and trip divider as drawn; the bus
after a trip); the rest are numpy, as in run.py. FINDING lines say what the numbers mean. Exit code 1 if any check fails.

Documents (PDF pages; files in docs/datasheets):
  INA   TI SBOS662C (INA240), revised December 2021
  ADC   TI SBAS979C (ADS7038), revised September 2024
  FET   Infineon IPB027N10N5, Rev. 2.4, 2017-07-11
  DRV   TI SLVSDY6A (DRV8353), revised June 2019
  CMP   TI SNOSDA4D (LM339LV), revised November 2023
  SH    Bourns "CSS2H-2512 Series", REV. 01/26 (bourns_css2h-2512.pdf, fetched from bourns.com on 2026-12-10)
  TVS   Vishay SMBJ5.0A thru SMBJ188A, doc. 88392 (figures as board/dual/circuit.py quotes them)
  L05   ../05_motor_plant/motor.py: the motor;  L13, L15: lessons 13 and 15's README (figures quoted, not re-run)

NOT COVERED is listed in DUAL.md. The largest: the shape of the switching-edge disturbance is READ BY EYE from one
datasheet picture whose part and edge speed are not stated (as in run.py); nothing here is measured on a board.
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
from scipy.signal import fftconvolve, lfilter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "05_motor_plant"))
sys.path.insert(0, str(ROOT / "board/channel"))
sys.path.insert(0, str(ROOT / "board/dual"))
import motor  # noqa: E402  (lesson 05: the motor's figures)
import circuit  # noqa: E402  (the two-channel board as drawn)


# ------------------------------------------------------------------ the circuit's values, from circuit.py
def value_of(text):
    m = re.search(r"(?:^|\s)([\d.]+)\s*([pnumkM]?)(?=\s|$|[VA%])", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


def parts(note_part):
    """(value, nets) of every part whose note contains the text."""
    return [(value, nets) for _, _, _, value, _, nets, _, note in circuit.PARTS if note_part in note]


def one(note_part):
    """The value of the parts with exactly this note: all of them must agree."""
    values = {value for _, _, _, value, _, _, _, note in circuit.PARTS if note == note_part}
    assert len(values) == 1, f"{note_part!r}: expected one value on the board, found {sorted(values)}"
    return values.pop()


shunts = parts("shunt ")
assert len(shunts) == 6 and len({v for v, _ in shunts}) == 1, "six shunts of one kind are expected"
assert "CSS2H-2512R-L500F" in shunts[0][0], "the shunt is no longer the one whose rating is typed below"
R_SHUNT = value_of(shunts[0][0].split(maxsplit=1)[1])            # "CSS2H-2512R-L500F 0.5m 1%" -> 0.5 mOhm
SHUNT_TOL = float(re.search(r"([\d.]+)%", shunts[0][0]).group(1)) / 100
amps_drawn = parts("current amplifier")
assert len(amps_drawn) == 6 and {v[:8] for v, _ in amps_drawn} == {"INA240A1"}, "six INA240A1 are expected"
assert one("high side A, motor 1") == "IPB027N10N5", "the MOSFET is no longer the one whose figures are typed below"
R_FILT = value_of(one("current filter"))                         # 1 kOhm
C_FAST = value_of(one("always in: fast setting"))                # 1 nF
C_SLOW = value_of(one("switched in: slow setting"))              # 15 nF, behind an open switch at the fast setting
R_KEEP = value_of([v for v, nets in parts("keeps the switched capacitor charged") if any("CURR_" in n for n in nets.values())][0])  # 100 kOhm
R_TOP, R_MID, R_BOT = (value_of(one(f"trip thresholds, {w}")) for w in ("top", "middle", "bottom"))
R_AVDD = value_of(one("converter reference filter"))             # 2.2 Ohm between the 3.3 V rail and the converters' AVDD
OV_UP, OV_LO = value_of(one("over-voltage trip level, upper")), value_of(one("over-voltage trip level, lower"))
BUS_UP = value_of(one("bus voltage divider, upper 1")) + value_of(one("bus voltage divider, upper 2"))
BUS_LO = value_of(one("bus voltage divider, lower"))
C_BUS_BULK = sum(value_of(v) for _, _, lib, v, _, nets, _, _ in circuit.PARTS if lib == "Device:C_Polarized" and set(nets.values()) == {"VBUS", "GND"})
C_BUS_CER = sum(value_of(v) for _, _, lib, v, _, nets, _, _ in circuit.PARTS if lib == "Device:C" and set(nets.values()) == {"VBUS", "GND"})
N_BULK = sum(1 for _, _, lib, _, _, nets, _, _ in circuit.PARTS if lib == "Device:C_Polarized" and set(nets.values()) == {"VBUS", "GND"})
VS = 3.3                                                         # the +3V3 rail: INA240 VS and REF2, the trip divider, DVDD

# ------------------------------------------------------------------ the FPGA's timing, from channel_core.v (as text)
RTL = (ROOT / "fpga/dual/rtl/channel_core.v").read_text()


def rtl_param(name):
    return int(re.search(rf"parameter\s+(?:signed\s+)?(?:\[[^\]]*\]\s*)?{name}\s*=\s*(?:\d+'s?d)?(\d+)", RTL).group(1))


F_CLK = 36e6                                                     # Hz: fpga/dual/rtl/tang25k_top.v makes it from the module's 50 MHz
HALF, DEAD, SAMPLE_LAG, C_LATE = (rtl_param(n) for n in ("HALF", "DEAD", "SAMPLE_LAG", "C_LATE"))
T_PWM = 2 * HALF / F_CLK                                         # 50 us
F_PWM = 1 / T_PWM
T_DEAD = DEAD / F_CLK                                            # 417 ns
T_LAG = SAMPLE_LAG / F_CLK                                       # A and B are read together after the middle
T_C_LATE = C_LATE / 256 * T_PWM                                  # 5.3 us after that: C is read (used only for a sensor check)
assert re.search(r"nsum\s*=\s*-\(ia \+ ib\)", RTL), "channel_core.v no longer works phase C out from A and B"

# ------------------------------------------------------------------ operating points
VBUS = 50.4                     # V: 12 cells full
VBUS_LOW = 36.0                 # V: 12 cells at 3.0 V
I_HOLD = 76.0                   # A: the largest phase current the board holds (L15, rotor clamped)
I_LIMIT = 70.0                  # A: historical overload characterization, above the Rev A ceiling
I_PEAK_L15 = 76.0               # A: the worst winding peak L15 saw with the limit at 70 A and the motor turning fast
FW_RPM = 15600.0                # RPM: the fastest L15 ran, with field weakening
V_TRIP_LATEST = 63.9            # V: the over-voltage trip at its latest (L13; ../17_supplies/run.py uses the same figure)

# The motor (lesson 05)
L_M = motor.D5065["inductance_h"]
POLE_PAIRS = motor.D5065["pole_pairs"]
TOP_RPM = motor.D5065["speed_constant_rpm_per_v"] * VBUS         # no load, no losses: 13 608 RPM (L15 measured 12 900 with a real battery)
W_TOP = TOP_RPM * 2 * math.pi / 60 * POLE_PAIRS                  # electrical rad/s at modulation depth 1.0
W_FW = FW_RPM * 2 * math.pi / 60 * POLE_PAIRS

# The amplifier, INA240A1. INA page 5 (7.5 Electrical Characteristics, at VS = 5 V and VCM = 12 V unless noted)
GAIN = 20.0                     # V/V, INA240A1
GAIN_ERR = 0.20e-2              # maximum, for GND + 50 mV <= VOUT <= VS - 200 mV
V_OS = 25e-6                    # input offset, maximum
V_DRIFT = 250e-9                # offset drift, maximum, V per degree C
CMRR_DC_DB = 120.0              # minimum, VCM -4 V to 80 V
VCM_TEST = 12.0
REF_DIV = 0.1e-2                # reference divider accuracy, maximum
E_N = 40e-9                     # input noise density, typical, V per root Hz
BW = 400e3                      # -3 dB bandwidth, all gains, typical
SLEW = 2e6                      # slew rate, typical, V/s
LIN_LO, LIN_HI = 0.050, 0.200   # the gain-error range: GND + 50 mV to VS - 200 mV
VCM_REC = (-4.0, 80.0)          # INA page 4, 7.3 Recommended Operating Conditions
VCM_ABS = (-6.0, 90.0)          # INA page 4, 7.1 Absolute Maximum Ratings

# The common-mode transient response, INA page 9, figures 7-21 (rising edge) and 7-22 (falling edge), READ BY EYE for
# run.py (the same tables, copied): time after the edge (us), change of the INA240 output (V). The edge in the figure is
# 0 to about 80 V in 20 to 30 ns. The figure does not say which gain the part has. It ends 2 us after the edge.
CM_RISE = [(0.00, 0.0), (0.03, 0.35), (0.06, -0.05), (0.09, -0.01), (0.13, 0.12), (0.17, 0.11), (0.21, 0.07),
           (0.25, 0.02), (0.30, -0.01), (0.34, -0.05), (0.38, -0.08), (0.42, -0.12), (0.46, -0.14), (0.50, -0.16),
           (0.54, -0.17), (0.62, -0.18), (0.70, -0.18), (0.79, -0.17), (0.87, -0.15), (0.95, -0.135), (1.03, -0.11),
           (1.12, -0.10), (1.20, -0.08), (1.28, -0.06), (1.36, -0.05), (1.45, -0.04), (1.53, -0.03), (1.61, -0.025),
           (1.69, -0.015), (1.77, -0.013), (1.86, -0.012), (2.00, -0.01)]
CM_FALL = [(0.00, 0.0), (0.01, -0.13), (0.05, -0.10), (0.09, 0.0), (0.13, 0.026), (0.17, 0.017), (0.21, 0.013),
           (0.25, -0.004), (0.30, -0.017), (0.34, -0.022), (0.38, -0.039), (0.46, -0.048), (0.50, -0.057),
           (0.54, -0.061), (0.58, -0.070), (0.62, -0.074), (0.70, -0.078), (0.75, -0.087), (0.83, -0.091),
           (0.87, -0.096), (0.95, -0.090), (1.03, -0.087), (1.08, -0.083), (1.16, -0.078), (1.20, -0.065),
           (1.24, -0.061), (1.32, -0.052), (1.36, -0.043), (1.40, -0.035), (1.49, -0.026), (1.53, -0.017),
           (1.57, -0.013), (1.61, -0.009), (1.65, 0.0), (1.78, 0.009), (1.86, 0.013), (1.94, 0.017), (2.00, 0.01)]
T_FIG_END = 2.0e-6
FIG_GAIN_IF_A4 = 200.0          # if the figure's part is the gain-200 one and the disturbance is input-referred, ours is 20/200

# The converter, ADS7038. ADC page 5: 12 bits; offset +-2 LSB, gain +-0.075 % of full scale, INL +-1.3 LSB (maxima);
# page 6: analog supply current 455 uA typical, 550 uA at most; page 14: AVDD is the reference.
BITS = 12
ADC_OFFSET_LSB, ADC_INL_LSB, ADC_GAIN_ERR = 2.0, 1.3, 0.075e-2
I_AVDD = 550e-6                 # A, each converter, at most
LSB = VS / 2**BITS

# The MOSFET, IPB027N10N5. FET page 5: diode forward voltage 0.92 V typical, 1.2 V at most, at 100 A and 25 C.
V_DIODE = 1.2
# The gate driver, DRV8353. DRV page 12: tPD, INHx/INLx transition to GHx/GLx transition, 200 ns (typical).
T_PD = 200e-9
# The comparators, LM339LV. CMP page 12: offset +-3 mV over temperature; page 13: propagation delay 600 ns typical.
CMP_OFFSET, CMP_DELAY = 3e-3, 600e-9
# The shunt. SH page 1: 0.5 mOhm / 6 W at 70 C terminal temperature; page 3, "Terminal Temperature Derating Curve",
# READ BY EYE: 100 % up to 70 C, then a straight line to 0 % at 170 C (it passes 40 % at the 130 C the picture marks).
P_SHUNT_RATED, T_FULL, T_ZERO = 6.0, 70.0, 170.0
# The bus surge diode, SMBJ58A (TVS, as circuit.py block "supply" quotes it): breaks down between 64.4 and 71.2 V at 1 mA.
TVS_START = 64.4

# Derived
K_V_PER_A = GAIN * R_SHUNT      # 10 mV per amp at the amplifier output
TAU_A = 1 / (2 * math.pi * BW)
TAU_F = R_FILT * C_FAST
D_LIN = TAU_A + TAU_F           # what the amplifier and the filter delay a slowly changing current by
A_PER_COUNT = LSB / K_V_PER_A
HALF_COUNT = 0.5 * LSB
V_HI = VS * (R_MID + R_BOT) / (R_TOP + R_MID + R_BOT)            # the trip's upper level
V_LO = VS * R_BOT / (R_TOP + R_MID + R_BOT)                      # ... and lower
I_TRIP = (V_HI - VS / 2) / K_V_PER_A                             # 79.7 A

ok = True


def check(name, hand, sim, tol, unit="", absolute=False):
    """Print one PASS/FAIL line. tol is a fraction of the hand value, or in the unit if absolute."""
    global ok
    diff = abs(sim - hand)
    if absolute:
        passed, shown, allowed = diff <= tol, f"{diff:.4g} {unit}", f"{tol:.4g} {unit}"
    else:
        passed, shown, allowed = diff <= tol * abs(hand), f"{diff / abs(hand):.2%}", f"{tol:.2%}"
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {name:62s} hand {hand:9.4g}  sim {sim:9.4g} {unit:3s} diff {shown:>10s}  tol {allowed}")


def check_bound(name, bound, sim, unit=""):
    """Print one PASS/FAIL line for a simulated figure that must stay under a limit."""
    global ok
    passed = abs(sim) <= bound
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {name:62s} limit {bound:8.4g}  sim {abs(sim):9.4g} {unit:3s} (must not exceed the limit)")


def info(text):
    print(f"        {text}")


def finding(text):
    print(f"FINDING {text}")


def ngspice(name, netlist, columns):
    """Run a netlist (kept beside this script as dual_<name>.cir) and return the columns it writes."""
    (HERE / f"dual_{name}.cir").write_text(netlist)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(HERE / f"dual_{name}.cir", tmp)
        subprocess.run(["ngspice", "-b", f"dual_{name}.cir"], cwd=tmp, check=True, capture_output=True, timeout=60)
        data = np.atleast_2d(np.loadtxt(pathlib.Path(tmp) / "out.txt"))
    return [data[:, 0]] + [data[:, 2 * k + 1] for k in range(columns)]


# ------------------------------------------------------------------ the chain (as run.py)
def to_code(v):
    return np.clip(np.floor(np.asarray(v) / LSB), 0, 2**BITS - 1)


def code_to_amps(code):
    return (np.asarray(code) + 0.5 - 2**BITS / 2) * A_PER_COUNT


def one_pole(x, tau, dt, start=0.0):
    """A single lag of time constant tau, stepped exactly (the input over a step is the average of its two ends)."""
    a = math.exp(-dt / tau)
    x = np.asarray(x, dtype=float)
    held = np.r_[x[0], 0.5 * (x[1:] + x[:-1])]
    return lfilter([1 - a], [1, -a], held, zi=[a * start])[0]


def amp_linear(i, dt):
    x = K_V_PER_A * np.asarray(i, dtype=float)
    return one_pole(x, TAU_A, dt, x[0])


def chain(i, dt, dist=None):
    """Current in the wire -> the voltage at the converter pin (and at the trip comparators: it is the same net)."""
    v = VS / 2 + amp_linear(i, dt)
    if dist is not None:
        v = v + dist
    v = np.clip(v, LIN_LO, VS - LIN_HI)
    return one_pole(v, TAU_F, dt, v[0])


# ================================================================== check 1
print("1. Full scale and the trip levels: how much current the chain can show, and where the board stops it")
hand_pos = (VS - LIN_HI - VS / 2) / K_V_PER_A
hand_neg = (VS / 2 - LIN_LO) / K_V_PER_A
i_sweep = np.arange(-250.0, 250.0, 0.002)
read = code_to_amps(to_code(np.clip(VS / 2 + K_V_PER_A * i_sweep, LIN_LO, VS - LIN_HI)))
inside = i_sweep[np.abs(read - i_sweep) <= A_PER_COUNT]
check("largest positive current the chain shows, A", hand_pos, inside.max(), 2 * A_PER_COUNT, "A", absolute=True)
check("largest negative current the chain shows, A", -hand_neg, inside.min(), 2 * A_PER_COUNT, "A", absolute=True)
info(f"output = {VS / 2:.2f} V + {GAIN:.0f} x {R_SHUNT * 1e3:.1f} mOhm x I = {VS / 2:.2f} V + {K_V_PER_A * 1e3:.0f} mV per amp "
     f"(shunt and amplifier read from circuit.py; gain-error range INA page 5)")

# ngspice: the amplifier as an ideal source with its limits, then the filter, the kept-charged slow capacitor and the
# trip divider exactly as circuit.py draws them. A slow sweep of the current finds where the filtered signal meets
# each trip level; an AC run gives the filter's gain for a current that changes.
F_AC = W_FW / (2 * math.pi)
chain_cir = f"""* lesson 11, two-channel board: one phase's current chain as drawn (written by dual.py; values from board/dual/circuit.py)
Vi i 0 dc 0 ac 1
Bamp so 0 V = min(max({VS / 2} + {K_V_PER_A} * v(i), {LIN_LO}), {VS - LIN_HI})
Rf so curr {R_FILT}
Cf curr 0 {C_FAST}
Rk curr cf {R_KEEP}
Cs cf 0 {C_SLOW}
Vs vs 0 {VS}
Rt vs hi {R_TOP}
Rm hi lo {R_MID}
Rb lo 0 {R_BOT}
.control
dc Vi -100 100 0.01
wrdata out.txt v(curr) v(hi) v(lo)
.endc
.end
"""
i_dc, v_curr, v_hi, v_lo = ngspice("chain", chain_cir, 3)
sim_trip_hi = np.interp(0.0, v_curr - v_hi, i_dc)
sim_trip_lo = np.interp(0.0, v_curr - v_lo, i_dc)
check("the trip's upper level, as a current, A", I_TRIP, sim_trip_hi, 0.002, "A")
check("the trip's lower level, as a current, A", -(VS / 2 - V_LO) / K_V_PER_A, sim_trip_lo, 0.002, "A")
info(f"hand: {VS} V x ({R_MID / 1e3:g} + {R_BOT / 1e3:g}) / ({R_TOP / 1e3:g} + {R_MID / 1e3:g} + {R_BOT / 1e3:g}) kOhm = {V_HI:.3f} V "
     f"and {VS} V x {R_BOT / 1e3:g} / {(R_TOP + R_MID + R_BOT) / 1e3:g} = {V_LO:.3f} V; less {VS / 2:.2f} V, over {K_V_PER_A * 1e3:.0f} mV per amp")
info(f"the comparators' own offset is up to {CMP_OFFSET * 1e3:.0f} mV (CMP page 12): +/-{CMP_OFFSET / K_V_PER_A:.1f} A on each level")
avdd_drop = 2 * I_AVDD * R_AVDD
info(f"the converters' reference (AVDD) is the rail less 2 x {I_AVDD * 1e6:.0f} uA x {R_AVDD} Ohm = {avdd_drop * 1e3:.1f} mV (ADC page 6), but the "
     f"amplifier rests at half the RAIL: zero current reads {avdd_drop / 2 / (VS / 2**BITS):.1f} counts ({avdd_drop / 2 / K_V_PER_A * 1e3:.0f} mA) above "
     f"mid-scale. Hand only. The FPGA measures its own zero each time a bridge starts (L15, change 6), which takes this out.")
finding(f"the chain reads -{hand_neg:.0f} A to +{hand_pos:.0f} A, as in lesson 11. The board stops at +/-{I_TRIP:.1f} A, which is "
        f"{V_HI:.3f} V and {V_LO:.3f} V: both well inside the amplifier's {LIN_LO:.2f} to {VS - LIN_HI:.2f} V. The room between the trip and the "
        f"end of the range is {hand_pos - I_TRIP:.0f} A on the short side. {I_HOLD:.0f} A held sits {I_TRIP - I_HOLD:.1f} A under the trip.")

# ================================================================== check 2
print("2. Resolution, noise, and what the kept-charged slow capacitor does to the gain")
check("one converter step (count), mA", VS / 2**BITS / K_V_PER_A * 1e3,
      (i_sweep[np.searchsorted(i_sweep, 50.0)] - i_sweep[np.searchsorted(i_sweep, -50.0)])
      / (to_code(VS / 2 + K_V_PER_A * 50.0) - to_code(VS / 2 - K_V_PER_A * 50.0)) * 1e3, 0.005, "mA")
enbw = 1 / (4 * (TAU_A + TAU_F))
hand_noise_v = E_N * math.sqrt(enbw)
dt_n = 10e-9
rng = np.random.default_rng(11)
white = rng.standard_normal(2_000_000) * E_N / math.sqrt(2 * dt_n)
filtered = one_pole(one_pole(white, TAU_A, dt_n), TAU_F, dt_n)[20000:]
# Tolerance 3 %: random; about 7 000 independent stretches in two million samples scatter the r.m.s. by about 1 %.
check("noise at the converter, input-referred, uV rms", hand_noise_v * 1e6, np.std(filtered) * 1e6, 0.03, "uV")
noise_a = hand_noise_v / R_SHUNT
info(f"{E_N * 1e9:.0f} nV/rtHz x sqrt(1 / (4 x {D_LIN * 1e6:.3f} us)) = {hand_noise_v * 1e6:.1f} uV = {noise_a * 1e3:.0f} mA rms = "
     f"{noise_a / A_PER_COUNT:.2f} counts (typical density, INA page 5)")

# The 100 kOhm that keeps the 15 nF charged (circuit.py, "KEPT CHARGED") is across the open switch, so the 15 nF is
# always joined to the filter through 100 kOhm. For a current that changes faster than 100 kOhm x 15 nF = 1.5 ms the
# 15 nF does not follow, and the 1 kOhm and the 100 kOhm make a divider: the signal's CHANGING part is 1 % smaller.
def filter_gain(f):
    s = 2j * math.pi * f
    y_keep = s * C_SLOW / (1 + s * R_KEEP * C_SLOW)
    return 1 / (1 + s * R_FILT * C_FAST + R_FILT * y_keep)


ac_cir = chain_cir.replace(f"Bamp so 0 V = min(max({VS / 2} + {K_V_PER_A} * v(i), {LIN_LO}), {VS - LIN_HI})", "Eamp so 0 i 0 1") \
                  .replace("dc Vi -100 100 0.01\nwrdata out.txt v(curr) v(hi) v(lo)", f"ac lin 2 {F_AC} {2 * F_AC}\nwrdata out.txt vm(curr) vp(curr)")
_, ac_mag, ac_ph = ngspice("chain_ac", ac_cir, 2)
hand_drop = 1 - abs(filter_gain(F_AC))
# Tolerance 0.02 % of the signal: the hand figure is the same network worked with complex numbers, so only rounding is left.
check(f"signal lost in the filter at {F_AC:.0f} Hz (top speed), % of it", hand_drop * 100, (1 - ac_mag[0]) * 100, 0.02, "%", absolute=True)
f_corner = 1 / (2 * math.pi * (R_KEEP + R_FILT) * C_SLOW)
info(f"rule of thumb: {R_FILT / 1e3:g} / ({R_FILT / 1e3:g} + {R_KEEP / 1e3:g}) kOhm = {R_FILT / (R_FILT + R_KEEP):.2%}, for anything faster than "
     f"1 / (2 pi x {(R_KEEP + R_FILT) / 1e3:.0f} kOhm x {C_SLOW * 1e9:.0f} nF) = {f_corner:.0f} Hz, which is {f_corner * 60 / POLE_PAIRS:.0f} RPM for this motor. "
     f"At {I_HOLD:.0f} A turning, the reading is {hand_drop * I_HOLD:.2f} A small; held still it is exact.")
info("errors in amps (hand only), maxima unless marked, at the largest current held:")
info(f"  shunt {SHUNT_TOL:.0%}: {SHUNT_TOL * I_HOLD:.2f} A      kept-charged capacitor (turning only): {hand_drop * I_HOLD:.2f} A      "
     f"INA240 gain {GAIN_ERR:.1%}: {GAIN_ERR * I_HOLD:.2f} A")
info(f"  INA240 offset {V_OS * 1e6:.0f} uV = {V_OS / R_SHUNT * 1e3:.0f} mA, drift {V_DRIFT / R_SHUNT * 1e3:.1f} mA per degree; mid-supply divider "
     f"{REF_DIV * VS / 2 / K_V_PER_A * 1e3:.0f} mA; common mode at {V_TRIP_LATEST} V, {CMRR_DC_DB:.0f} dB: "
     f"{(V_TRIP_LATEST - VCM_TEST) / 10 ** (CMRR_DC_DB / 20) / R_SHUNT * 1e3:.0f} mA")
info(f"  converter: offset {ADC_OFFSET_LSB * A_PER_COUNT:.2f} A, gain {ADC_GAIN_ERR * 2**BITS * A_PER_COUNT:.2f} A, bend {ADC_INL_LSB * A_PER_COUNT:.2f} A (ADC page 5)")
finding(f"one count is {A_PER_COUNT * 1e3:.1f} mA and the noise {noise_a * 1e3:.0f} mA rms, as in lesson 11. NEW ON THIS BOARD: the resistor that keeps "
        f"the slow filter's capacitor charged makes a turning motor's current read {hand_drop:.2%} small above about {f_corner * 60 / POLE_PAIRS:.0f} RPM, and "
        f"a stalled motor's exactly. That is as large as the shunt's own {SHUNT_TOL:.0%}, and it is a known size: the FPGA or the host can take it out. "
        f"The trip sees the same {hand_drop:.2%}: a fast-rising current trips at {I_TRIP / (1 - hand_drop):.1f} A, not {I_TRIP:.1f} A.")

# ================================================================== check 3
print("3. Common mode: the voltage both shunt pins sit at")
v_ov = VS * OV_LO / (OV_UP + OV_LO) * (BUS_UP + BUS_LO) / BUS_LO
# After a trip the bridge is off and the windings' current runs on through the MOSFETs' diodes into the bus. With both
# channels at the trip current the energy is 2 x (1/2) L x (i_a^2 + i_b^2 + i_c^2) = 2 x (1/2) L x 1.5 I^2; the bus
# capacitors take it: (1/2) C (V^2 - V0^2). ngspice: each channel as one coil of 1.5 L carrying I, a diode, the capacitors.
C_BUS = C_BUS_BULK + C_BUS_CER
e_wind = 2 * 0.5 * L_M * 1.5 * I_TRIP ** 2
hand_v_after = math.sqrt(V_TRIP_LATEST ** 2 + 2 * e_wind / C_BUS)
bus_cir = f"""* lesson 11, two-channel board: the bus after both channels trip at {I_TRIP:.1f} A (written by dual.py)
L1 0 a1 {1.5 * L_M} ic={I_TRIP}
L2 0 a2 {1.5 * L_M} ic={I_TRIP}
D1 a1 bus DI
D2 a2 bus DI
.model DI D(is=1e-9 n=0.05 rs=1m)
Cbus bus 0 {C_BUS} ic={V_TRIP_LATEST}
.control
tran 0.2u 400u uic
wrdata out.txt v(bus)
.endc
.end
"""
_, v_bus_t = ngspice("bus", bus_cir, 1)
# Tolerance 0.5 %: the diode in the netlist drops a few tens of millivolts, which the energy sum leaves out.
check(f"bus after both channels trip at {I_TRIP:.0f} A, from {V_TRIP_LATEST} V, V", hand_v_after, v_bus_t.max(), 0.005, "V")
info(f"capacitors on the bus, from circuit.py: {N_BULK} x {C_BUS_BULK / N_BULK * 1e6:.0f} uF and {C_BUS_CER * 1e6:.1f} uF of ceramics = {C_BUS * 1e6:.0f} uF, "
     f"at their PRINTED values; winding energy {e_wind * 1e3:.0f} mJ for this motor ({L_M * 1e6:.0f} uH)")
info(f"over-voltage trip, from circuit.py's two dividers: {v_ov:.1f} V; at its latest {V_TRIP_LATEST} V (L13). The bus surge diode starts between "
     f"{TVS_START} and 71.2 V (TVS, as circuit.py quotes)")
info(f"low end: -{V_DIODE} V while a MOSFET's diode carries the current in the {T_DEAD * 1e9:.0f} ns dead time (FET page 5: at most, at 100 A, 25 C)")
hi_m = VCM_REC[1] - hand_v_after
finding(f"the switch node runs from about -{V_DIODE} V to the bus. The bus is at most {VBUS} V in normal use, {V_TRIP_LATEST} V when the over-voltage trip acts "
        f"at its latest, and {hand_v_after:.1f} V after the windings of both motors have emptied into the capacitors. Against the INA240's RECOMMENDED "
        f"-4 to 80 V (INA page 4) that leaves {hi_m:.0f} V above and {-V_DIODE - VCM_REC[0]:.1f} V below; against the ABSOLUTE -6 to 90 V, "
        f"{VCM_ABS[1] - hand_v_after:.0f} V and {-V_DIODE - VCM_ABS[0]:.1f} V. Lesson 11's thinnest margin was 5 V (a 75 V ceiling). It is {hi_m:.0f} V here, "
        f"because this board trips at {v_ov:.1f} V and has no brake resistor circuit holding the bus at 75 V. Ringing above the bus is still NOT modelled; "
        f"it has {hi_m:.0f} V to use instead of 5.")
finding(f"what this does not bound: a motor with more inductance (the energy grows with it: L13 looked at up to 145 uH), and a motor turning so fast that its own "
        f"voltage is above the bus (L15: field weakening). The surge diode holds 93.6 V at 6.4 A (circuit.py's quote of TVS), which is ABOVE the amplifier's "
        f"90 V absolute limit: a surge big enough to work the diode that hard would also overstress the six amplifiers.")

# ================================================================== check 4
print("4. The main result: is every phase read cleanly at every duty cycle, the way this board's FPGA reads?")
DT = 1 / F_CLK / 2                    # half an FPGA clock, 13.9 ns
N_PER = 4 * HALF                      # samples per PWM period
N_DEAD, N_PD, N_LAG = 2 * DEAD, int(round(T_PD / DT)), 2 * SAMPLE_LAG
# WHERE THE BRIDGE'S QUIET STRETCH IS CENTRED. The counter's top is the middle of the COMMANDED low-side time. The node
# itself is low from tPD after the command (current flowing out; a dead time later still when it flows in) until tPD
# after the command ends (flowing in; a dead time later when it flows out). Either way the stretch the node is low is
# centred tPD + half a dead time after the counter's top. channel_core.v's comment counts the tPD but not the half dead time.
T_CENTRE = T_PD + T_DEAD / 2
LAG_BETTER = int(round((D_LIN + T_CENTRE) * F_CLK))     # clocks: the wait that would cancel all of it
N_LAG_BETTER = 2 * LAG_BETTER
I_ZERO = 10.0   # A: within this of zero a winding's current changes sign inside a PWM period (the ripple is up to about 7 A
#                 either side). The model lets the SINE's sign choose what the node does in the dead time, which is not what
#                 happens there, so the hand formula is not compared for those periods. They stay in every other check.

# --- 4a. Delay at top speed, as run.py: a pure sine through the chain, read at the middle and at the FPGA's moment.
hand_lag = math.degrees(math.atan(W_FW * TAU_A) + math.atan(W_FW * TAU_F))
hand_lag_fpga = hand_lag - math.degrees(W_FW * T_LAG)


def fitted_lag(offset):
    n_per, skip = 160, 20
    t = np.arange(n_per * N_PER) * DT
    v = chain(I_HOLD * np.sin(W_FW * t), DT)
    ns = np.arange(skip, n_per) * N_PER + N_PER // 2
    amps = code_to_amps(to_code(v[ns + offset]))
    a, b = np.linalg.lstsq(np.c_[np.sin(W_FW * t[ns]), np.cos(W_FW * t[ns])], amps, rcond=None)[0]
    return math.degrees(-math.atan2(b, a))


check(f"phase lag of the chain at {FW_RPM:.0f} RPM ({W_FW / 2 / math.pi:.0f} Hz), deg", hand_lag, fitted_lag(0), 0.02, "deg")
# Tolerance 0.02 degrees: what is left is the difference of two nearly equal angles, so a percentage would mean nothing.
check(f"the same, read {T_LAG * 1e6:.2f} us after the middle, deg", hand_lag_fpga, fitted_lag(N_LAG), 0.02, "deg", absolute=True)
info(f"chain: {TAU_A * 1e9:.0f} ns (amplifier, 400 kHz) + {TAU_F * 1e6:.1f} us (filter) = {D_LIN * 1e6:.2f} us. The gate driver passes each edge on "
     f"{T_PD * 1e9:.0f} ns late (DRV page 12). The FPGA reads SAMPLE_LAG = {SAMPLE_LAG} clocks = {T_LAG * 1e6:.2f} us after the middle of the period, "
     f"which is {D_LIN * 1e6:.2f} + {T_PD * 1e6:.1f} us: the wait is there to cancel those two (channel_core.v says so).")


# --- 4b. Three phases switching with this board's real edges
def edge_kernels():
    tk = np.arange(0, T_FIG_END, DT) * 1e6
    return np.interp(tk, *zip(*CM_RISE)), np.interp(tk, *zip(*CM_FALL))


K_RISE, K_FALL = edge_kernels()


def late(x, n):
    """x as it was n samples ago (along the last axis)."""
    return np.concatenate([np.repeat(x[..., :1], n, axis=-1), x[..., :-n]], axis=-1) if n else x


def node_high(cmd, positive):
    """The switch node, from the FPGA's command 'high side wanted'. Each switch turns on a dead time after the other
    is told off (fpga/trial/rtl/pwm3.v, deadtime). In the dead time the current chooses: flowing OUT to the motor it
    comes up through the low side's diode (node low); flowing IN it goes up through the high side's diode (node high).
    Then everything is the gate driver's delay late."""
    hs = cmd & late(cmd, N_DEAD)
    ls = ~cmd & ~late(cmd, N_DEAD)
    return late(np.where(positive, hs, ~ls), N_PD)


def waveform(m, n_periods, theta0, i_amp, with_cm=False, vbus=VBUS, w=None):
    """Centred PWM at modulation depth m (1.0 = bus / sqrt 3, as foc_core2.v), speed m x top speed unless w is given.
    The current is a sine in step with the voltage plus the ripple the switching makes in the motor's inductance."""
    w = m * W_TOP if w is None else w
    n = n_periods * N_PER
    t = np.arange(n) * DT
    period = np.repeat(np.arange(n_periods), N_PER)
    theta_mid = theta0 + w * (np.arange(n_periods) + 0.5) * T_PWM
    v = m / math.sqrt(3) * np.cos(theta_mid[None, :] - np.arange(3)[:, None] * 2 * math.pi / 3)
    d = 0.5 + v - (v.max(0) + v.min(0)) / 2                      # centred ("min-max injection", foc_core2.v)
    carrier = 1 - np.abs(2 * (t / T_PWM - period) - 1)           # the PWM counter: 0 at the ends of a period, 1 in the middle
    cmd = d[:, period] > carrier                                 # high side wanted while the counter is below the compare value
    theta = theta0 + w * t
    fund = i_amp * np.cos(theta[None, :] - np.arange(3)[:, None] * 2 * math.pi / 3)
    high = node_high(cmd, fund > 0)
    v_pole = vbus * high
    v_wind = v_pole - v_pole.mean(0)                             # the motor's neutral floats at the average of the three
    v_avg = v_wind.reshape(3, n_periods, N_PER).mean(2)
    ripple = np.cumsum(v_wind - v_avg[:, period], axis=1) * DT / L_M
    ripple -= ripple.reshape(3, n_periods, N_PER).mean(2)[:, period]
    i = fund + ripple
    dist = None
    if with_cm:
        edges = np.diff(high.astype(int), axis=1, prepend=high[:, :1].astype(int))
        dist = np.array([fftconvolve(edges[k] > 0, K_RISE)[:n] + fftconvolve(edges[k] < 0, K_FALL)[:n] for k in range(3)])
    v_adc = np.array([chain(i[k], DT, None if dist is None else dist[k]) for k in range(3)])
    return dict(t=t, d=d, i=i, fund=fund, v_avg=v_avg, v_adc=v_adc, theta=theta, w=w, high=high, i_amp=i_amp)


def readings(wf, where):
    """Read every phase in every period but the first two. Returns reading - wanted (the sine at the moment the reading
    stands for), the hand estimate of that, where the hand formula holds, and the gap since the phase's last edge.

    'middle': all three at the middle of the period (lesson 11's plain case).
    'fpga':   what channel_core.v does: A and B together, SAMPLE_LAG after the middle; C = -(A + B).
    'fpga65': the same with the wait lengthened to chain delay + tPD + half a dead time (65 clocks).
    'best':   lesson 11's condition: each phase at the middle or at the start of the period, whichever is further from
              that phase's own last edge, each SAMPLE_LAG late as the FPGA does.
    """
    n_periods = wf["d"].shape[1]
    err, hand, valid, gaps = [], [], [], []
    lag = {"middle": 0, "fpga65": N_LAG_BETTER}.get(where, N_LAG)
    t_lag = lag * DT
    fpga = where in ("fpga", "fpga65")
    phase = []
    for p in range(2, n_periods - 1):
        got_ab = []
        for k in range(3):
            gap_mid, gap_start = (1 - wf["d"][k, p]) * T_PWM / 2, wf["d"][k, p - 1] * T_PWM / 2
            use_start = where == "best" and gap_start > gap_mid
            centre = p * N_PER if use_start else p * N_PER + N_PER // 2
            pp = p - 1 if use_start else p
            ns = centre + lag
            wanted = wf["fund"][k, centre + N_PD + N_DEAD // 2]         # the bridge's own quiet stretch is centred this much late
            if fpga and k == 2:
                got = -(got_ab[0] + got_ab[1])
            else:
                got = float(code_to_amps(to_code(wf["v_adc"][k, ns])))
                got_ab.append(got)
            err.append(got - wanted)
            # Hand (lesson 11, 4c): in the quiet stretch the current runs down its own slope; the chain shows it late.
            # The bridge's quiet stretch is itself centred tPD + half a dead time after the counter's (see T_CENTRE),
            # so what is left of the lateness after the FPGA's own wait is (chain delay + T_CENTRE - wait).
            slope = -wf["v_avg"][k, pp] / L_M - wf["w"] * wf["i_amp"] * math.sin(wf["theta"][centre] - k * 2 * math.pi / 3)
            hand.append(-slope * (D_LIN + T_CENTRE - t_lag))
            half_zero = (1 - wf["d"][:, pp].max()) * T_PWM / 2 if not use_start else wf["d"][:, pp].min() * T_PWM / 2
            # ... and it needs every winding's current to keep one sign through the period: where a current crosses
            # zero the dead time acts one way for part of the period and the other way for the rest (see I_ZERO).
            signs_hold = np.abs(wf["fund"][:, centre]).min() > I_ZERO
            valid.append(half_zero >= 5 * TAU_F + T_DEAD + T_PD and signs_hold and not (fpga and k == 2))
            gaps.append((gap_start if use_start else gap_mid) + t_lag - T_PD - T_DEAD)
            phase.append(k)
    return np.array(err), np.array(hand), np.array(valid), np.array(gaps), np.array(phase)


def periods_for(m):
    return int(math.ceil(2 * math.pi / (m * W_TOP) / T_PWM)) + 3


def longest_outside(v):
    """The longest unbroken time (s) a trip input spends beyond either trip level."""
    out = np.r_[False, (v > V_HI) | (v < V_LO), False].astype(int)
    starts, ends = np.nonzero(np.diff(out) > 0)[0], np.nonzero(np.diff(out) < 0)[0]
    return (ends - starts).max() * DT if starts.size else 0.0


# The historical overload sweep remains. Rev A requests are checked separately.
DEPTHS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0]
I_RUN = I_LIMIT
sweep = {}
max_abs_i = 0.0
trip_time, trip_time_cm, seen_lo_cm = 0.0, 0.0, 0.0
for m in DEPTHS:
    wf = waveform(m, periods_for(m), 0.3, I_RUN)
    wf_cm = waveform(m, periods_for(m), 0.3, I_RUN, with_cm=True)
    s = dict(dmax=wf["d"].max())
    for where in ("middle", "fpga", "fpga65", "best"):
        e, h, v, g, ph = readings(wf, where)
        e_cm, _, _, _, _ = readings(wf_cm, where)
        s[where] = dict(err=e, hand=h, ok=v, gap=g, err_cm=e_cm, phase=ph)
    sweep[m] = s
    max_abs_i = max(max_abs_i, np.abs(wf["i"][:, 2 * N_PER:]).max())
    trip_time = max(trip_time, max(longest_outside(wf["v_adc"][k, 2 * N_PER:]) for k in range(3)))
    trip_time_cm = max(trip_time_cm, max(longest_outside(wf_cm["v_adc"][k, 2 * N_PER:]) for k in range(3)))
    seen_lo_cm = min(seen_lo_cm, (wf_cm["v_adc"][:, 2 * N_PER:].min() - VS / 2) / K_V_PER_A)
    if m == 1.0:
        wf_top, wf_top_cm = wf, wf_cm


def cat(where, key):
    return np.concatenate([sweep[m][where][key] for m in DEPTHS])


# Hand against simulation where lesson 11's formula holds. Tolerance 0.15 A: lesson 11's 0.12 A (rounding to a count,
# the filter's memory, the sine bending) plus 0.03 A for the one sample (14 ns) the edges are rounded to. The formula
# is compared only where the quiet stretch is long enough (as lesson 11) and no winding is near zero current (I_ZERO).
for where, label in (("middle", "read at the middle of the period"), ("fpga", "read as the FPGA reads (A and B)")):
    okk, e, h = cat(where, "ok"), cat(where, "err"), cat(where, "hand")
    worst = np.argmax(np.where(okk, np.abs(e - h), -1))
    check(f"reading error, {label}, worst case, A", h[worst], e[worst], 0.15, "A", absolute=True)
    info(f"the formula covers {okk.sum()} of the {okk.size} readings; among them the largest error is {np.abs(e[okk]).max():.2f} A "
         f"(by hand {np.abs(h[okk]).max():.2f} A); among the rest {np.abs(e[~okk]).max():.2f} A")
info(f"hand: error = -(the current's slope in the quiet stretch) x (chain {D_LIN * 1e6:.2f} us + driver {T_PD * 1e6:.1f} us + half the dead time "
     f"{T_DEAD / 2 * 1e6:.2f} us - the wait). With no wait that is {(D_LIN + T_CENTRE) * 1e6:.2f} us; with the FPGA's {T_LAG * 1e6:.2f} us, {(D_LIN + T_CENTRE - T_LAG) * 1e6:.2f} us")
slope_max = (2 / 3 * VBUS + VBUS / math.sqrt(3)) / L_M + W_TOP * I_RUN
# The trip must not act on a current the FPGA allows: the trip's input (the same filtered signal) stays inside the levels.
check_bound(f"{I_RUN:.0f} A turning, no disturbance: longest time past a trip level, us", CMP_DELAY * 1e6, trip_time * 1e6, "us")
info(f"the largest current in the sweep ({I_RUN:.0f} A sine plus ripple) is {max_abs_i:.1f} A, under the {I_TRIP:.1f} A trip. L15 found the same 76 A and set "
     f"the FPGA's limit to {I_LIMIT:.0f} A for it. The limit on the line above is the comparator's own delay ({CMP_DELAY * 1e6:.1f} us, CMP page 13, typical)")
for m in DEPTHS:
    s = sweep[m]
    info(f"depth {m:4.2f} (highest duty {s['dmax']:4.0%}, {m * TOP_RPM:5.0f} RPM): worst error, no edge disturbance: {np.abs(s['middle']['err']).max():.2f} A at "
         f"the middle, {np.abs(s['fpga']['err']).max():.2f} A as the FPGA reads, {np.abs(s['fpga65']['err']).max():.2f} A with a {LAG_BETTER}-clock wait, "
         f"{np.abs(s['best']['err']).max():.2f} A at the better centre")
worst_fpga = max(np.abs(sweep[m]["fpga"]["err"]).max() for m in DEPTHS)
worst_65 = max(np.abs(sweep[m]["fpga65"]["err"]).max() for m in DEPTHS)
worst_mid = max(np.abs(sweep[m]["middle"]["err"]).max() for m in DEPTHS)
# Bound, as lesson 11: the steepest the current can ever run, for whatever lateness is left, plus a count.
bound_quiet = D_LIN * slope_max + A_PER_COUNT
check_bound("as the FPGA reads, every depth, no disturbance: worst error, A", bound_quiet, worst_fpga, "A")
info(f"limit: {D_LIN * 1e6:.2f} us x the steepest slope the current can have, {slope_max / 1e6:.1f} A/us, plus a count")
finding(f"WITHOUT the edge disturbance the FPGA's way of reading is good at every depth: the wait of {T_LAG * 1e6:.2f} us after the middle takes out "
        f"nearly all of the chain's lateness, and the worst reading is {worst_fpga:.2f} A off at {I_RUN:.0f} A (read at the middle with no wait: {worst_mid:.1f} A). "
        f"Above 94 % duty the node has already risen again when the converter samples, but the filter has not yet shown it, so it does no harm "
        f"(depth 1.0 is in the sweep). A small thing: the wait leaves out half the dead time, {T_DEAD / 2 * 1e6:.2f} us. A wait of {LAG_BETTER} clocks "
        f"instead of {SAMPLE_LAG} would cancel that by the formula; in the sweep the worst error is then {worst_65:.2f} A against {worst_fpga:.2f} A, so "
        f"there is nothing to gain: what is left is set by the periods in which a current crosses zero.")


# --- 4c. Blanking after an edge, as run.py (the filter is the same), then where THIS board's reading moment puts it
def kick(table):
    t, v = np.array(table).T * np.array([[1e-6], [1.0]])
    tt = np.linspace(0, t[-1], 4001)
    vv = np.interp(tt, t, v)
    area = np.trapezoid(vv, tt)
    return area, np.trapezoid(vv * tt, tt) / area


def hand_blank(table):
    area, t0 = kick(table)
    return t0 + TAU_F * math.log(abs(area) / (TAU_F * HALF_COUNT))


def sim_blank(table, dt=2e-9):
    t = np.arange(0, 20e-6, dt)
    out = one_pole(np.interp(t * 1e6, *zip(*table), right=0.0), TAU_F, dt)
    return t[np.nonzero(np.abs(out) > HALF_COUNT)[0][-1]]


for label, table in (("rising", CM_RISE), ("falling", CM_FALL)):
    area, t0 = kick(table)
    # Tolerance 5 %, as run.py: the one-kick shortcut ignores the disturbance's spread.
    check(f"blanking at the converter after a {label} edge, us", hand_blank(table) * 1e6, sim_blank(table) * 1e6, 0.05, "us")
    info(f"{label} edge: area {area * 1e9:.0f} mV us, centred {t0 * 1e6:.2f} us after it: the filter is left holding {area / TAU_F * 1e3:.0f} mV "
         f"({area / TAU_F / K_V_PER_A:.1f} A)")
t_b = hand_blank(CM_FALL)
# The FPGA reads T_LAG after the middle. The node's falling edge before it is (1 - d) T / 2 before the middle, then
# tPD late, and a dead time later still when the current flows IN (the node falls only when the low side turns on).
hand_dlim = 1 - 2 * (t_b + T_PD + T_DEAD - T_LAG) / T_PWM
hand_dlim_out = 1 - 2 * (t_b + T_PD - T_LAG) / T_PWM


def pulse_disturbance(d, positive):
    """The filtered disturbance alone (V), over one period, for a phase at a steady duty d."""
    t = np.arange(3 * N_PER) * DT
    carrier = 1 - np.abs(2 * (t / T_PWM - np.floor(t / T_PWM)) - 1)
    high = node_high(d > carrier, positive)
    edges = np.diff(high.astype(int), prepend=int(high[0]))
    dist = fftconvolve(edges > 0, K_RISE)[:t.size] + fftconvolve(edges < 0, K_FALL)[:t.size]
    return one_pole(dist, TAU_F, DT)[2 * N_PER:]


def sim_dlim(positive):
    lo_d, hi_d = 0.5, 0.93
    for _ in range(30):
        mid = (lo_d + hi_d) / 2
        bad = abs(pulse_disturbance(mid, positive)[N_PER // 2 + N_LAG]) > HALF_COUNT
        lo_d, hi_d = (lo_d, mid) if bad else (mid, hi_d)
    return lo_d


# Tolerance 1 %, as run.py: the same quantity as the blanking time, through the duty, plus 14 ns steps.
check("highest duty the FPGA's reading tolerates, current flowing in, %", hand_dlim * 100, sim_dlim(False) * 100, 0.01, "%")
check("the same, current flowing out to the motor, %", hand_dlim_out * 100, sim_dlim(True) * 100, 0.01, "%")
m_lim = 2 * hand_dlim - 1
info(f"hand: 1 - 2 x ({t_b * 1e6:.1f} us blanking + {T_PD * 1e6:.1f} us driver + {T_DEAD * 1e6:.2f} us dead time - {T_LAG * 1e6:.2f} us wait) / {T_PWM * 1e6:.0f} us. "
     f"Phases A and B are both needed and each reaches a duty of 0.5 + depth / 2, so this is depth {m_lim:.2f}: about {m_lim * TOP_RPM:.0f} RPM on a full battery, "
     f"{m_lim * TOP_RPM * VBUS_LOW / VBUS:.0f} RPM on an empty one")


def change(m, where, phases=(0, 1, 2)):
    s = sweep[m][where]
    return np.abs(s["err_cm"] - s["err"])[np.isin(s["phase"], phases)].max()


gap_best = min(sweep[m]["best"]["gap"].min() for m in DEPTHS)
left_v = max(abs(kick(tb)[0]) / TAU_F * math.exp(-(gap_best - kick(tb)[1]) / TAU_F) for tb in (CM_RISE, CM_FALL))
# Lesson 11's own check, on this board's edges: read at the better centre, the disturbance changes nothing.
# Tolerance one count: the leftover can tip a reading across a step of the converter even when it is tiny.
check("better centre, every depth: change the disturbance makes, A", left_v / K_V_PER_A, max(change(m, "best") for m in DEPTHS), A_PER_COUNT, "A", absolute=True)
info(f"the nearest edge before any reading taken that way, at any depth, was {gap_best * 1e6:.1f} us earlier (lesson 11: 7.7 us; needed: {t_b * 1e6:.1f} us)")
# THE CHECK THIS BOARD'S FPGA FAILS. The same requirement for the reading channel_core.v takes today: within one count.
check_bound("AS THE FPGA READS, every depth: change the disturbance makes, A", A_PER_COUNT, max(change(m, "fpga") for m in DEPTHS), "A")
first_bad = next((m for m in DEPTHS if change(m, "fpga") > 1.01 * A_PER_COUNT), None)
for m in DEPTHS:
    info(f"depth {m:4.2f}: the disturbance moves a reading of A or B by up to {change(m, 'fpga', (0, 1)):5.2f} A and C, worked out from them, by "
         f"{change(m, 'fpga', (2,)):5.2f} A; worst error then {np.abs(sweep[m]['fpga']['err_cm']).max():5.2f} A; at the better centre {np.abs(sweep[m]['best']['err_cm']).max():.2f} A")
worst_best_cm = max(np.abs(sweep[m]["best"]["err_cm"]).max() for m in DEPTHS)
finding(f"MAIN RESULT. The CIRCUIT keeps lesson 11's promise: read at the better centre, with this board's dead time, driver delay, {I_RUN:.0f} A and "
        f"{VBUS} V, every phase is clean at every depth (worst {worst_best_cm:.2f} A with the edge disturbance added; nearest edge {gap_best * 1e6:.1f} us away, "
        f"{t_b * 1e6:.1f} us needed). THE FPGA AS WRITTEN DOES NOT MEET LESSON 11'S CONDITION: channel_core.v reads A and B once, {T_LAG * 1e6:.2f} us after "
        f"the middle of every period, whatever their duties.")
finding(f"what that costs: above {hand_dlim:.0%} duty, which is depth {m_lim:.2f} or about {m_lim * TOP_RPM:.0f} RPM on a full battery, the last edge is "
        f"closer than the {t_b * 1e6:.1f} us the filter needs. With the datasheet's disturbance taken as drawn, a reading moves by more than a count from "
        f"depth {first_bad}, by {change(0.9, 'fpga', (0, 1)):.1f} A at depth 0.9 and {change(1.0, 'fpga', (0, 1)):.0f} A at depth 1.0 (phase C, worked out from the two, "
        f"up to {change(1.0, 'fpga', (2,)):.0f} A). That is the top third of the speed range, and all of field weakening, which runs at depth 1.0.")
finding(f"THIS RESTS ON THE PICTURE READ BY EYE (INA page 9), whose part and edge speed are not stated, as lesson 11 said. If the picture is of the "
        f"gain-{FIG_GAIN_IF_A4:.0f} part and the disturbance scales with gain, ours is {FIG_GAIN_IF_A4 / GAIN:.0f} times smaller: {change(0.9, 'fpga', (0, 1)) * GAIN / FIG_GAIN_IF_A4:.2f} A "
        f"at depth 0.9 and {change(1.0, 'fpga', (0, 1)) * GAIN / FIG_GAIN_IF_A4:.1f} A at 1.0. The picture's edge is 80 V; ours is {VBUS} V, and no scaling for that is "
        f"taken. Lessons 14 and 15 could not see any of this: their amplifier model is a lag and a slew limit, with no disturbance at the edge.")

# ================================================================== check 5
print("5. The hardware trip sees the same disturbance")
# The trip comparators are on the filtered signal (circuit.py: IN- / IN+ on CURR_x). After one edge the filter holds
# at most the disturbance's area / tau (the one-kick shortcut: a limit; the real dip is shallower because the kick is spread).
bound_dip = max(abs(kick(tb)[0]) for tb in (CM_RISE, CM_FALL)) / TAU_F / K_V_PER_A
half = pulse_disturbance(0.5, False) / K_V_PER_A
check_bound("deepest dip ONE edge makes at the trip comparator, as amps", bound_dip, half.min(), "A")
info(f"hand limit: the larger of the two areas over the filter's time constant, as amps. Both kinds of edge push the SAME way, down, so it is a current "
     f"flowing IN to the bridge that they add to. The most they ever push up: {half.max():.2f} A")
duties = np.linspace(0.04, 0.96, 47)
dips = np.array([pulse_disturbance(d, False) for d in duties]) / K_V_PER_A
d_worst = duties[np.argmin(dips.min(axis=1))]
worst_dip = -dips.min()
info(f"over all duties the deepest is {worst_dip:.1f} A, at {d_worst:.0%} duty, where the two edges of a short pulse add")


def held_still(amps, with_cm):
    """Rotor clamped at the angle where phase A carries the whole current (L15, part 1): the trip input of phase A."""
    m_still = amps * motor.D5065["resistance_ohm"] / (VBUS / math.sqrt(3))
    wf = waveform(m_still, 40, 0.0 if amps > 0 else math.pi, abs(amps), with_cm=with_cm, w=0.0)
    return wf["v_adc"][0, 4 * N_PER:]


for amps, label in ((I_HOLD, "OUT to the motor"), (-I_HOLD, "IN to the bridge")):
    v0, v1 = held_still(amps, False), held_still(amps, True)
    check_bound(f"{I_HOLD:.0f} A held still, flowing {label}, no disturbance: time past the trip, us", CMP_DELAY * 1e6, longest_outside(v0) * 1e6, "us")
    check_bound(f"{I_HOLD:.0f} A held still, flowing {label}, WITH the disturbance: time past the trip, us", CMP_DELAY * 1e6, longest_outside(v1) * 1e6, "us")
    info(f"the trip's input runs from {(v1.min() - VS / 2) / K_V_PER_A:.1f} to {(v1.max() - VS / 2) / K_V_PER_A:.1f} A with the disturbance "
         f"({(v0.min() - VS / 2) / K_V_PER_A:.1f} to {(v0.max() - VS / 2) / K_V_PER_A:.1f} A without); the levels are +/-{I_TRIP:.1f} A")
check_bound(f"{I_RUN:.0f} A turning, WITH the disturbance: longest time past a trip level, us", CMP_DELAY * 1e6, trip_time_cm * 1e6, "us")
info(f"the most negative the trip's input looks in that sweep: {seen_lo_cm:.1f} A")
# Compare simultaneous A/B samples, including reconstructed C, at the
# two Rev A requests. Preserve the older overload cases separately.
# Alternative offsets are diagnostics. No retiming of the converter
# sequencer, control pipeline or independent trip path is assumed.
def compare_sample_windows(amps):
    clocks = np.arange(0, 2 * SAMPLE_LAG + 1, dtype=int)
    edge = np.zeros(len(clocks))
    total = np.zeros_like(edge)
    clean = np.zeros_like(edge)
    duration = 0.0
    for depth in DEPTHS:
        for angle in (0.0, 0.3, 0.6, 0.9):
            count = periods_for(depth)
            ideal = waveform(depth, count, angle, amps)
            noisy = waveform(depth, count, angle, amps, with_cm=True)
            centers = np.arange(2, count - 1) * N_PER + N_PER // 2
            samples = centers[:, None] + 2 * clocks
            assert samples.max() < count * N_PER
            wanted = ideal["fund"][:, centers + N_PD + N_DEAD // 2, None]

            def sampled(signal):
                a, b = code_to_amps(to_code(signal["v_adc"][:2, samples]))
                return np.stack((a, b, -a-b))

            a, b = sampled(ideal), sampled(noisy)
            for metric, difference in ((edge, b-a), (total, b-wanted), (clean, a-wanted)):
                np.maximum(metric, np.abs(difference).max(axis=(0, 1)), out=metric)
            duration = max(duration, *(longest_outside(v[2 * N_PER:]) for v in noisy["v_adc"]))
            if angle == 0.3:
                reference = readings(noisy, "fpga")[0]
                assert np.allclose((b-wanted)[:, :, SAMPLE_LAG].T.ravel(), reference)
    for tag, clock in (("actual", SAMPLE_LAG), ("least pickup", int(edge.argmin())),
                       ("least total", int(total.argmin()))):
        info(f"{amps} A, {tag}, lag {clock} clocks: worst edge change {edge[clock]:.3f} A, "
             f"total error {total[clock]:.3f} A, clean error {clean[clock]:.3f} A")
    check_bound(f"{amps} A turning, actual ADC timing: edge change", A_PER_COUNT, edge[SAMPLE_LAG], "A")
    check_bound(f"{amps} A turning, with disturbance: time beyond comparator level", CMP_DELAY * 1e6, duration * 1e6, "us")
    for sign in (-1, 1):
        check_bound(f"{sign * amps} A stationary, with disturbance: time beyond comparator level", CMP_DELAY * 1e6,
                    longest_outside(held_still(sign * amps, True)) * 1e6, "us")


for request in (30, 60):
    compare_sample_windows(request)

hold_ok = I_TRIP - worst_dip - CMP_OFFSET / K_V_PER_A
R_MID_NEW = 24.3e3
i_trip_new = (VS * (R_MID_NEW + R_BOT) / (R_TOP + R_MID_NEW + R_BOT) - VS / 2) / K_V_PER_A
v_after_new = math.sqrt(V_TRIP_LATEST ** 2 + 2 * (2 * 0.5 * L_M * 1.5 * i_trip_new ** 2) / C_BUS)
finding(f"with the datasheet's picture taken as drawn, each switching edge makes the trip's input look up to {worst_dip:.1f} A more negative for a few "
        f"microseconds, longer than the comparator's {CMP_DELAY * 1e6:.1f} us. A winding carrying more than about {hold_ok:.0f} A INTO the bridge (every winding "
        f"does for half of each turn) would trip the board though its true current is under {I_TRIP:.0f} A. {I_HOLD:.0f} A held still fails this, and so do the "
        f"peaks of {I_RUN:.0f} A turning. Flowing OUT, the same push is away from the trip level and nothing trips. If the picture is of the gain-"
        f"{FIG_GAIN_IF_A4:.0f} part the dip is {worst_dip * GAIN / FIG_GAIN_IF_A4:.1f} A and nothing trips in either direction. UNVERIFIED either way: it is "
        f"the first thing to measure on a built board.")
finding(f"if the measurement confirms it, one way out is the trip's middle resistor: {R_MID_NEW / 1e3:g} kOhm instead of {R_MID / 1e3:g} kOhm puts the levels at "
        f"+/-{i_trip_new:.1f} A, which clears {I_HOLD:.0f} A + {worst_dip:.1f} A + {CMP_OFFSET / K_V_PER_A:.1f} A of comparator offset = "
        f"{I_HOLD + worst_dip + CMP_OFFSET / K_V_PER_A:.1f} A and is still {hand_pos - i_trip_new:.0f} A inside the amplifier's range. It costs a real trip that "
        f"is {i_trip_new - I_TRIP:.0f} A later (the bus after both channels trip would be {v_after_new:.1f} V instead of {hand_v_after:.1f} V; what the MOSFETs "
        f"and the fuse make of {i_trip_new:.0f} A is NOT checked here). The other way is a lower limit in the FPGA: about {hold_ok - (max_abs_i - I_RUN):.0f} A "
        f"turning. The owner decides; nothing is changed by this script.")

# ================================================================== check 6
print("6. Shunt heat at this board's currents")
for amp in (I_LIMIT, I_HOLD):
    hand_sine = amp ** 2 / 2 * R_SHUNT
    wf = waveform(0.5, periods_for(0.5), 0.0, amp)
    n_turn = int(round(2 * math.pi / (0.5 * W_TOP) / DT))
    sim_sine = np.mean(wf["i"][0, -n_turn:] ** 2) * R_SHUNT
    # Tolerance 3 %, as run.py: the simulation includes the PWM ripple (about 3 A r.m.s.), the hand figure does not.
    check(f"shunt watts, {amp:.0f} A amplitude sine, turning", hand_sine, sim_sine, 0.03, "W")
p_still, p_trip = I_HOLD ** 2 * R_SHUNT, I_TRIP ** 2 * R_SHUNT
t_allowed = T_FULL + (T_ZERO - T_FULL) * (1 - p_still / P_SHUNT_RATED)
info(f"held still with one phase at the full {I_HOLD:.0f} A: {p_still:.2f} W; at the trip level {p_trip:.2f} W; rating {P_SHUNT_RATED:.0f} W up to a "
     f"{T_FULL:.0f} C terminal (SH page 1)")
info(f"derating (SH page 3, by eye): a straight line from 100 % at {T_FULL:.0f} C to 0 % at {T_ZERO:.0f} C, so {p_still:.2f} W is allowed up to a terminal "
     f"at {T_FULL:.0f} + {T_ZERO - T_FULL:.0f} x (1 - {p_still:.2f} / {P_SHUNT_RATED:.0f}) = {t_allowed:.0f} C. Hand only.")
finding(f"at {I_HOLD:.0f} A the shunt makes {I_HOLD ** 2 / 2 * R_SHUNT:.1f} W turning and {p_still:.1f} W held still: {P_SHUNT_RATED / p_still:.1f} times under "
        f"its rating (lesson 11 had 3.3 times at 60 A). Lesson 11 could not read the derating curve; it is read now: the shunt may carry {I_HOLD:.0f} A "
        f"without stopping while its terminals are under {t_allowed:.0f} C. The terminal temperature itself depends on the copper and on the MOSFETs "
        f"beside it, which make far more heat ({I_HOLD:.0f} A squared x 2.7 mOhm = {I_HOLD ** 2 * 2.7e-3:.0f} W each when on, FET page 1). NOT modelled here.")

# ================================================================== picture
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 11))
n0 = 4 * N_PER
view = slice(n0, n0 + 8 * N_PER)
us = (wf_top["t"][view] - wf_top["t"][n0]) * 1e6
ax1.plot(us, wf_top["i"][0, view], c="lightgray", lw=3, label="phase A, true (sine + ripple)")
ax1.plot(us, (wf_top["v_adc"][0, view] - VS / 2) / K_V_PER_A, c="tab:red", lw=1, label="at the converter and the trip, in amps")
ax1.plot(us, (wf_top_cm["v_adc"][0, view] - VS / 2) / K_V_PER_A, c="tab:orange", lw=0.8, ls="--", label="same, with the switching-edge disturbance")
fp = np.arange(n0 + N_PER // 2 + N_LAG, n0 + 8 * N_PER, N_PER)
ax1.plot((wf_top["t"][fp] - wf_top["t"][n0]) * 1e6, (wf_top_cm["v_adc"][0, fp] - VS / 2) / K_V_PER_A, "o", c="tab:red", ms=5,
         label=f"what the FPGA reads ({T_LAG * 1e6:.1f} us after the middle)")
ax1.axhline(I_TRIP, c="k", lw=0.6, ls=":")
ax1.axhline(-I_TRIP, c="k", lw=0.6, ls=":", label=f"trip levels, +/-{I_TRIP:.1f} A")
ax1.set(xlabel="time (us)", ylabel="current (A)", title=f"Two-channel board, depth 1.0 ({TOP_RPM:.0f} RPM), {I_RUN:.0f} A, {VBUS} V: phase A")
ax1.legend(loc="lower right", fontsize="small", ncol=2)
ms_ = np.array(DEPTHS)
ax2.plot(ms_, [np.abs(sweep[m]["fpga"]["err_cm"]).max() for m in DEPTHS], "o-", c="tab:red", label="as the FPGA reads, with the edge disturbance")
ax2.plot(ms_, [np.abs(sweep[m]["fpga"]["err"]).max() for m in DEPTHS], "o--", c="tab:orange", label="as the FPGA reads, no disturbance assumed")
ax2.plot(ms_, [np.abs(sweep[m]["best"]["err_cm"]).max() for m in DEPTHS], "s-", c="tab:green", label="each phase at its better centre, with the disturbance")
ax2.axvline(m_lim, c="tab:red", ls=":", label=f"depth {m_lim:.2f}: the last edge is closer than {t_b * 1e6:.1f} us")
ax2.set(xlabel="modulation depth (1.0 = top speed without field weakening)", ylabel=f"worst error (A), {I_RUN:.0f} A flowing", yscale="log",
        title="Worst reading error at each depth")
ax2.legend(loc="upper left", fontsize="small")
tt = np.arange(dips.shape[1]) * DT * 1e6
ax3.plot(tt[:N_PER], dips[np.argmin(dips.min(axis=1))][:N_PER], c="tab:red", label=f"duty {d_worst:.0%} (the worst)")
ax3.plot(tt[:N_PER], half[:N_PER], c="tab:blue", label="duty 50 %")
ax3.axhline(-(I_TRIP - I_HOLD), c="k", ls=":", label=f"room under the trip at {I_HOLD:.0f} A held: {I_TRIP - I_HOLD:.1f} A")
ax3.set(xlabel="time in one PWM period (us)", ylabel="apparent current (A)",
        title="What the edge disturbance alone looks like at the trip comparator (datasheet picture, read by eye)")
ax3.legend(loc="lower right", fontsize="small")
fig.tight_layout()
fig.savefig(HERE / "dual_inline_current_sensing.png", dpi=100)

print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
