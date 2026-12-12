#!/usr/bin/env python3
"""Lesson 10 again, for the two-channel board: how it measures motor current, and when it cannot.

Lesson 10 (run.py, README.md) was written for a board whose shunts sat under the low-side MOSFETs and were read by
the amplifiers inside the gate driver. Its main result was a blind spot: above 53 to 70 % of full voltage a low-side
MOSFET is on too briefly for the reading to settle. THAT CIRCUIT IS NOT ON THE TWO-CHANNEL BOARD. board/dual/circuit.py
puts each shunt in the motor wire, with an INA240A1 amplifier across it; the gate driver's amplifiers are tied off.
So this script asks lesson 10's four questions of the chain as now drawn, and checks its answers:

  1. Range and resolution: does the chain read the 76 A the board holds and the 80 A where it trips?
  2. The low-side window: is it gone, and what limit takes its place?
  3. One converter, three currents: the board has two converters now. When is each current read, and how far off?
  4. Kelvin connection: does the netlist force the sense tracks to start at the shunt?

Every board value is read from board/dual/circuit.py when this runs. The FPGA's timing (clock divider, sample
moment, the constant that moves phase C's reading back) is read from the Verilog's text in fpga/dual/rtl and
fpga/trial/rtl. The converter link's frame time is measured by running fpga/dual/rtl/ads7038_link.v in Verilator.

Each check works a number out by hand, gets it again from a simulation, and fails if they differ by more than the
tolerance printed. FACT lines check something in the netlist or the Verilog. FINDING lines say what the numbers
mean. Only PASS and FAIL lines change the exit code.

Documents (PDF pages; files in docs/datasheets):
  INA   TI SBOS662C  (INA240 amplifier), December 2021
  ADC   TI SBAS979C  (ADS7038 converter), September 2024
  DRV   TI SLVSDY6A  (DRV8353 gate driver)
  FET   Infineon IPB027N10N5

NOT COVERED is listed in DUAL.md.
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
sys.path.insert(0, str(HERE.parent / "05_motor_plant"))
sys.path.insert(0, str(ROOT / "board" / "channel"))
sys.path.insert(0, str(ROOT / "board" / "dual"))
import motor  # noqa: E402  (lesson 05: the motor's figures)
import circuit  # noqa: E402  (the two-channel board)
import schlib  # noqa: E402  (pin names of the board's symbols)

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
    print(f"  {'PASS' if passed else 'FAIL'}  {name:58s} hand {hand:9.4g}  sim {sim:9.4g} {unit:6s} diff {shown:>10s}  tol {allowed}")


def bound(name, limit, sim, unit=""):
    """A simulated figure that must not exceed a hand-worked worst case."""
    global ok
    passed = sim <= limit
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {name:58s} bound {limit:8.4g}  sim {sim:9.4g} {unit:6s} must not exceed the bound")


def fact(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  FACT {text}")


def info(text):
    print(f"        {text}")


def finding(text):
    print(f"FINDING {text}")


# ------------------------------------------------------------------ the board, read from circuit.py
def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


def pins_by_name(p):
    """{pin name: net} for one part of circuit.PARTS."""
    _, _, lib_id, _, _, nets, _, _ = p
    return {name: nets.get(number) for _, number, name, *_ in schlib.symbol_pins(circuit.symbol(lib_id), lib_id.split(":")[1])}


def parts(note_has=None, lib=None, group=None):
    return [p for p in circuit.PARTS if (note_has is None or note_has in p[7]) and (lib is None or p[2] == lib) and (group is None or p[0] == group)]


def two_pin(a, b, kind="R"):
    """The value of the one resistor (or capacitor) joining nets a and b."""
    found = [p for p in circuit.PARTS if p[2] == f"Device:{kind}" and set(p[5].values()) == {a, b}]
    assert len(found) == 1, (a, b, found)
    return value_of(found[0][3])


def pins_on(net):
    return [(p[1], number) for p in circuit.PARTS for number, n in p[5].items() if n == net]


N = circuit.CHANNELS[0]                     # the two channels are drawn by the same function; FACT lines below look at both
shunts = parts(lib="channel:Shunt_Kelvin")
amps = parts(lib="channel:INA240")
R_SHUNT = value_of(shunts[0][3].split()[1])                 # "CSS2H-2512R-L500F 0.5m 1%"
SHUNT_TOL = float(shunts[0][3].split()[2].rstrip("%")) / 100
AMP_PART = amps[0][3][:8]                                   # "INA240A1PWR" -> "INA240A1"
R_FILT = two_pin(f"M{N}_SO_A", f"M{N}_CURR_A")
C_FAST = two_pin(f"M{N}_CURR_A", "GND", "C")
C_SLOW = two_pin(f"M{N}_CF_A", "GND", "C")
R_KEEP = two_pin(f"M{N}_CURR_A", f"M{N}_CF_A")              # keeps the switched capacitor charged while the switch is open
R_TOP, R_MID, R_BOT = two_pin("+3V3", f"M{N}_OC_HI_REF"), two_pin(f"M{N}_OC_HI_REF", f"M{N}_OC_LO_REF"), two_pin(f"M{N}_OC_LO_REF", "GND")
R_AVDD = two_pin("+3V3", f"M{N}_+3V3_ADC")
OV_UP, OV_LO = two_pin("+3V3", f"M{N}_OV_TRIP_REF"), two_pin(f"M{N}_OV_TRIP_REF", "GND")
DIV_TOP = two_pin("VBUS", f"M{N}_VBUS_SENSE_MID") + two_pin(f"M{N}_VBUS_SENSE_MID", f"M{N}_VBUS_SENSE")
DIV_BOT = two_pin(f"M{N}_VBUS_SENSE", "GND")
VS = 3.3                                                    # the rail named +3V3: amplifier supply, and through R_AVDD the converters' reference
V_OV_TRIP = VS * OV_LO / (OV_UP + OV_LO) * (DIV_TOP + DIV_BOT) / DIV_BOT


# ------------------------------------------------------------------ the FPGA's timing, read from the Verilog's text
def parameter(path, name):
    text = (ROOT / path).read_text()
    m = re.search(rf"parameter\s+(?:signed\s+)?(?:\[[^\]]*\]\s*)?{name}\s*=\s*(?:\d+'s?d)?(\d+)", text)
    assert m, (path, name)
    return int(m.group(1))


F_CLK = 36e6                                # fpga/dual/tang25k.sdc: clk36, period 27.777 ns
HALF = parameter("fpga/dual/rtl/dual_top.v", "HALF")
DEAD = parameter("fpga/dual/rtl/dual_top.v", "DEAD")
SAMPLE_LAG = parameter("fpga/dual/rtl/channel_core.v", "SAMPLE_LAG")
C_LATE = parameter("fpga/dual/rtl/channel_core.v", "C_LATE")
SENSE_LIMIT = parameter("fpga/dual/rtl/channel_core.v", "SENSE_LIMIT")
DIV = parameter("fpga/dual/rtl/ads7038_link.v", "DIV")
GAP = parameter("fpga/dual/rtl/ads7038_link.v", "GAP")
T_PWM = 2 * HALF / F_CLK
T_DEAD = DEAD / F_CLK
T_LAG = SAMPLE_LAG / F_CLK

# ------------------------------------------------------------------ datasheet figures
# The amplifier, INA page 5 (7.5 electrical characteristics; the table is for a 5 V supply, ours is 3.3 V: see DUAL.md)
GAINS = {"INA240A1": 20, "INA240A2": 50, "INA240A3": 100, "INA240A4": 200}   # INA p5
GAIN_ERR = 0.20e-2          # maximum, while GND + 50 mV <= output <= VS - 200 mV. INA p5
OUT_LO, OUT_HI = 0.05, 0.2  # volts from each rail: the range the gain error is stated for, and "swing to VS" VS - 0.2 V max. INA p5
V_OFFSET = 25e-6            # input offset, maximum. INA p5
V_DRIFT = 250e-9            # offset drift per degree, maximum. INA p5
BW_AMP = 400e3              # -3 dB bandwidth, all gains, typical. INA p5
SLEW = 2e6                  # V/s, typical. INA p5
REF_DIV = 0.1e-2            # reference divider accuracy, maximum. INA p5
VCM_REC = 80.0              # volts, common-mode input, recommended maximum. INA p4
# The converter, ADC pages 5 to 7, 14, 26
BITS = 12
C_SH = 12e-12               # sampling capacitor, typical. ADC p5
R_SW = 150.0                # sampling switch, typical. ADC p14
T_ACQ_MIN = 300e-9          # ADC p6
T_CONV = 600e-9             # maximum. ADC p7
T_CKDO = 16e-9              # clock edge to data valid, maximum. ADC p7
I_AVDD = 550e-6             # analog supply current at full throughput, AVDD = 3 V, maximum. ADC p6
ADC_OFFSET_LSB, ADC_INL_LSB, ADC_GAIN_ERR = 2.0, 1.3, 0.075e-2   # maxima. ADC p5
CLOCKS_BEFORE_MUX = 5       # on-the-fly mode: the next input is named in the first 5 bits. ADC p26, figure 7-15
T_SETUP_FPGA = 3e-9         # ASSUMED, as lesson 10: time the FPGA needs the data steady. No reference; lesson 20 does this properly.
# The gate driver and the MOSFETs
T_DRV = 200e-9              # INHx/INLx to GHx/GLx, typical. DRV p12
RDS_ON = 2.7e-3             # ohms, maximum at 10 V gate, 25 C. FET p4

# The motor (lesson 05) and this board's operating points (lesson 15's simulated figures)
R_M, L_M = motor.D5065["resistance_ohm"], motor.D5065["inductance_h"]
POLE_PAIRS = motor.D5065["pole_pairs"]
FLUX = motor.flux_from_torque_constant(motor.D5065["torque_constant_nm_per_a"], POLE_PAIRS)
R_PATH = R_M + RDS_ON + R_SHUNT             # one winding, one MOSFET, one shunt: what lesson 15 uses
V_FULL, V_LOW = 50.4, 36.0                  # volts: 12 cells full; the low battery of lesson 15
I_HOLD, I_TRIP_NAMED, I_USUAL = 76.0, 80.0, 60.0   # amps: held clamped (lesson 15); the trip as named; lesson 15's running current
TOP_RPM = 11000.0                           # about where 60 A stops being held on a full battery (lesson 15: 11,080 rpm)

GAIN = GAINS[AMP_PART]
LSB = VS / 2**BITS
A_PER_COUNT = LSB / (GAIN * R_SHUNT)
HALF_COUNT_A = A_PER_COUNT / 2
TAU_A = 1 / (2 * math.pi * BW_AMP)          # the amplifier as one lag at its bandwidth
TAU_F = R_FILT * C_FAST
TAU_S = R_FILT * (C_FAST + C_SLOW)
DELAY = TAU_A + TAU_F                       # how late a steadily ramping current is seen


def to_code(v):
    return np.clip(np.floor(np.asarray(v) / LSB), 0, 2**BITS - 1)


def amp_static(i, gain):
    """Amplifier output for a steady current (positive = out of the bridge, into the motor), inside its stated range."""
    return np.clip(VS / 2 + gain * R_SHUNT * np.asarray(i), OUT_LO, VS - OUT_HI)


print(f"The chain as drawn: shunt {R_SHUNT * 1e3:g} mOhm {SHUNT_TOL:.0%} in the motor wire, {AMP_PART} (gain {GAIN}), {R_FILT:g} ohm into {C_FAST * 1e9:g} nF "
      f"(+{C_SLOW * 1e9:g} nF switched, kept charged through {R_KEEP / 1e3:g} kohm), two ADS7038 per channel.")
print(f"The FPGA: {F_CLK / 1e6:g} MHz, PWM {1 / T_PWM / 1e3:g} kHz, dead time {T_DEAD * 1e9:.0f} ns, a converter bit is {DIV} clocks, currents read {T_LAG * 1e6:.2f} us after the middle of the period.")

# ================================================================== check 1
print("1. Range and resolution")
for name, g in GAINS.items():
    hand_pos = (VS / 2 - OUT_HI) / (g * R_SHUNT)
    hand_neg = (VS / 2 - OUT_LO) / (g * R_SHUNT)
    hand_apc = LSB / (g * R_SHUNT)
    i = np.arange(-900.0 / g * 20 / 4, 900.0 / g * 20 / 4, 0.002)
    code = to_code(amp_static(i, g))
    amps_read = (code + 0.5 - 2**BITS / 2) * hand_apc
    follows = np.abs(amps_read - i) <= hand_apc
    sim_pos = i[i > 0][np.argmin(follows[i > 0])]
    sim_neg = -i[i < 0][::-1][np.argmin(follows[i < 0][::-1])]
    lo, hi = np.searchsorted(i, 0.2 * hand_pos), np.searchsorted(i, 0.8 * hand_pos)
    sim_apc = (i[hi] - i[lo]) / (code[hi] - code[lo])
    mark = "   <- the part drawn" if name == AMP_PART else ""
    check(f"{name} (gain {g}): largest current read, into the motor", hand_pos, sim_pos, 2 * hand_apc, "A", absolute=True)
    check(f"{name} (gain {g}): largest current read, out of the motor", hand_neg, sim_neg, 2 * hand_apc, "A", absolute=True)
    check(f"{name} (gain {g}): amps per count", hand_apc, sim_apc, 0.005, "A")
    info(f"{name}: reads -{hand_neg:.0f} to +{hand_pos:.0f} A, one count {hand_apc * 1e3:.1f} mA{mark}")

POS, NEG = (VS / 2 - OUT_HI) / (GAIN * R_SHUNT), (VS / 2 - OUT_LO) / (GAIN * R_SHUNT)
v_hi = VS * (R_MID + R_BOT) / (R_TOP + R_MID + R_BOT)
v_lo = VS * R_BOT / (R_TOP + R_MID + R_BOT)
hand_trip_hi, hand_trip_lo = (v_hi - VS / 2) / (GAIN * R_SHUNT), (VS / 2 - v_lo) / (GAIN * R_SHUNT)
i = np.arange(0.0, 200.0, 0.001)
sim_trip_hi = i[np.argmax(amp_static(i, GAIN) > v_hi)]
sim_trip_lo = i[np.argmax(amp_static(-i, GAIN) < v_lo)]
check("hardware trip, current into the motor", hand_trip_hi, sim_trip_hi, 0.002, "A")
check("hardware trip, current out of the motor", hand_trip_lo, sim_trip_lo, 0.002, "A")
fact(v_hi < VS - OUT_HI and v_lo > OUT_LO, f"both trip levels ({v_lo:.3f} V and {v_hi:.3f} V, from {R_TOP / 1e3:g}k / {R_MID / 1e3:g}k / {R_BOT / 1e3:g}k) are inside the amplifier's "
     f"stated output range, {OUT_LO:.2f} to {VS - OUT_HI:.2f} V")
fact(POS > I_TRIP_NAMED and NEG > I_TRIP_NAMED and abs(hand_trip_hi - I_TRIP_NAMED) < 1 and abs(hand_trip_lo - I_TRIP_NAMED) < 1,
     f"the chain reads past the trip in both directions: trip at +{hand_trip_hi:.1f} / -{hand_trip_lo:.1f} A, range +{POS:.0f} / -{NEG:.0f} A")
fact(GAINS["INA240A2"] * R_SHUNT * I_HOLD > VS / 2 - OUT_HI, f"the next gain up (INA240A2, 50) could NOT read the {I_HOLD:.0f} A this board holds: it stops at "
     f"+{(VS / 2 - OUT_HI) / (50 * R_SHUNT):.0f} A. Gain 20 is the only one of the four that fits this shunt and this current")
off_a = V_OFFSET / R_SHUNT
ref_shift = I_AVDD * 2 * R_AVDD                                     # two converters draw through the one resistor
ref_counts = (VS / 2) / ((VS - ref_shift) / 2**BITS) - 2**BITS / 2
info(f"errors as amps (hand only), at {I_HOLD:.0f} A where they scale with current:")
info(f"  amplifier offset +/-{V_OFFSET * 1e6:.0f} uV / {R_SHUNT * 1e3:g} mOhm = +/-{off_a * 1e3:.0f} mA; drift {V_DRIFT / R_SHUNT * 1e3:.1f} mA per degree at most (INA p5). Lesson 10's amplifier: +/-6 A")
info(f"  amplifier gain +/-{GAIN_ERR:.2%} = +/-{GAIN_ERR * I_HOLD:.2f} A; its mid-supply divider {REF_DIV:.1%} of {VS / 2:.2f} V = +/-{REF_DIV * VS / 2 / (GAIN * R_SHUNT):.2f} A (INA p5)")
info(f"  shunt {SHUNT_TOL:.0%} = +/-{SHUNT_TOL * I_HOLD:.2f} A: the largest error at full current")
info(f"  converter: offset +/-{ADC_OFFSET_LSB * A_PER_COUNT:.2f} A, gain +/-{ADC_GAIN_ERR * 2**BITS * A_PER_COUNT:.2f} A, bend +/-{ADC_INL_LSB * A_PER_COUNT:.2f} A (ADC p5)")
info(f"  the converters' reference is the 3.3 V rail through {R_AVDD:g} ohm. Two converters at {I_AVDD * 1e6:.0f} uA each (ADC p6) drop {ref_shift * 1e3:.1f} mV, so the "
     f"amplifier's resting {VS / 2:.2f} V reads {ref_counts:.1f} counts above the middle: {ref_counts * A_PER_COUNT:.2f} A. The FPGA measures zero at each start (lesson 15, change 6), which takes it out.")
info(f"  the shunt sits at the bridge's output, which swings from below ground to the bus. Bus trip {V_OV_TRIP:.1f} V against the amplifier's recommended {VCM_REC:.0f} V (INA p4): "
     f"{VCM_REC - V_OV_TRIP:.1f} V to spare, before any ringing (not simulated here)")
finding(f"RANGE: the chain reads -{NEG:.0f} to +{POS:.0f} A. The {I_HOLD:.0f} A the board holds is {I_HOLD / POS:.0%} of the smaller side; the trip at {hand_trip_hi:.1f} A is "
        f"{hand_trip_hi / POS:.0%}. One count is {A_PER_COUNT * 1e3:.1f} mA. The offset that was +/-6 A in lesson 10 is +/-{off_a * 1e3:.0f} mA. Nothing to change.")

# ================================================================== check 2
print("2. The low-side window: gone. What takes its place")
for n in circuit.CHANNELS:
    good = True
    for ph in circuit.PHASES:
        sh = pins_by_name([p for p in shunts if p[7] == f"shunt {ph}, motor {n}"][0])
        good &= sh["I+"] == f"M{n}_PH_{ph}" and sh["I-"] == f"M{n}_MOT_{ph}"
    drv = pins_by_name(parts(lib="channel:DRV8353RS", group=f"driver{n}")[0])
    tied = all(drv[f"SP{ph}"] == "GND" and drv[f"SN{ph}"] == "GND" and drv[f"SO{ph}"] is None for ph in circuit.PHASES)
    low = all(pins_by_name(p)["S"] == "GND" for p in parts(note_has=f"low side", group=f"power{n}"))
    fact(good and tied and low, f"motor {n}: each shunt is between the bridge's output (PH_x) and the motor wire (MOT_x); the low-side MOSFETs' sources go straight to "
         f"ground; the gate driver's three amplifiers are tied off (inputs to ground, outputs open). The shunt carries the motor current whichever MOSFET is on")

# 2a. How late the chain shows a steadily changing current
DT = 1 / (F_CLK * 4)                        # simulation step: a quarter of an FPGA clock, 6.9 ns


def lags(x, taus, dt=DT):
    """Pass x through one lag after another (each stepped exactly for an input held during dt)."""
    from scipy.signal import lfilter
    for tau in taus:
        a = math.exp(-dt / tau)
        x = lfilter([1 - a], [1, -a], x, zi=[a * x[0]])[0]
    return x


FINE = 0.25e-9                             # step for the two checks on the lags alone
t = np.arange(0, 40e-6, FINE)
ramp = 1.0 * t / 1e-6                       # 1 A per microsecond
out = lags(ramp, (TAU_A, TAU_F), FINE)
sim_delay = (ramp[-1] - out[-1]) / 1.0 * 1e-6
check("how late a ramping current is seen, fast filter, us", DELAY * 1e6, sim_delay * 1e6, 0.01, "us")
t_centre = T_DRV + T_DEAD / 2               # the middle of the quiet stretch, counted from the middle of the PWM counter
info(f"amplifier 1 / (2 pi {BW_AMP / 1e3:.0f} kHz) = {TAU_A * 1e6:.3f} us, filter {R_FILT:g} x {C_FAST * 1e9:g} nF = {TAU_F * 1e6:.3f} us. The FPGA reads {T_LAG * 1e6:.2f} us after its "
     f"counter's middle, so it sees the current of {(T_LAG - DELAY) * 1e6:.2f} us after it. The bridge's quiet stretch is centred {t_centre * 1e6:.2f} us after "
     f"(gate driver {T_DRV * 1e9:.0f} ns, DRV p12, and half the dead time): the reading is {(t_centre - T_LAG + DELAY) * 1e9:.0f} ns early.")

# 2b. Nothing has to settle from zero any more. What has to settle is a change of SLOPE, when the bridge switches.
#     After the slope changes by ds, two lags in a row are off their final line by
#         ds x (tf^2 e^(-t/tf) - ta^2 e^(-t/ta)) / (tf - ta);   late on only the first term matters.
ds = (2 / 3) * V_FULL / L_M                 # A/s: the largest step in one winding's voltage is two thirds of the bus
hand_settle = TAU_F * math.log(ds * TAU_F**2 / (TAU_F - TAU_A) / HALF_COUNT_A)
t = np.arange(0, 30e-6, FINE)
x = np.where(t < 10e-6, 0.0, ds * (t - 10e-6))
out = lags(x, (TAU_A, TAU_F), FINE)
final_line = ds * (t - 10e-6 - DELAY)
late = (t > 10e-6 + 1e-6) & (np.abs(out - final_line) <= HALF_COUNT_A)
sim_settle = t[np.argmax(late)] - 10e-6
check("after the bridge switches: time to within half a count, us", hand_settle * 1e6, sim_settle * 1e6, 0.02, "us")
info(f"largest change of slope: 2/3 x {V_FULL} V / {L_M * 1e6:.0f} uH = {ds / 1e6:.2f} A/us. Lesson 10's wait, for a reading that started from zero, was 7.55 us. "
     f"If this wait is cut short the reading is off by at most {ds / 1e6:.2f} A/us x {DELAY * 1e6:.2f} us = {ds * DELAY:.1f} A; in lesson 10 it was off by anything up to the whole current")

# 2c. How deep can the modulation go before a reading falls outside the quiet stretch?
#     The quiet stretch (all three bridge outputs low) lasts (1 - d) T about the counter's middle, d the HIGHEST duty.
#     Seen at the bridge it starts T_DRV + dead time late at worst, and ends T_DRV late at worst.
FRAME_HAND = (GAP + 12 * DIV + 1) / F_CLK   # chip select high GAP clocks, 12 bits of DIV clocks, one clock to latch
need_ab = max(hand_settle + T_DRV + T_DEAD - T_LAG, T_LAG - T_DRV)          # half-width of quiet stretch the A and B reading needs
need_c = max(need_ab, T_LAG + FRAME_HAND - T_DRV)                           # ... and phase C's, one frame later


def duties(m, theta):
    """Centred PWM ("min-max injection", fpga/dual/rtl/foc_core2.v): duty of each phase. m = 1 is bus / sqrt 3."""
    v = m / math.sqrt(3) * np.cos(theta[None, :] - np.array([0, 2, 4])[:, None] * math.pi / 3)
    return 0.5 + v - (v.max(0) + v.min(0)) / 2


def deepest(need):
    theta = np.linspace(0, 2 * math.pi, 7201)
    lo, hi = 0.0, 1.0
    fits = lambda m: bool(((1 - duties(m, theta).max(0)) * T_PWM / 2 >= need).all())
    if fits(hi):
        return 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fits(mid) else (lo, mid)
    return lo


m_ab_hand, m_c_hand = 1 - 4 * need_ab / T_PWM, 1 - 4 * need_c / T_PWM      # highest duty is 0.5 + m / 2
check("deepest modulation with A and B read in a settled quiet stretch", m_ab_hand, deepest(need_ab), 0.005)
check("deepest modulation with C read inside the quiet stretch too", m_c_hand, deepest(need_c), 0.005)
info(f"A and B need the quiet stretch to reach {need_ab * 1e6:.2f} us either side of the counter's middle (highest duty {1 - 2 * need_ab / T_PWM:.1%}); "
     f"C, read {FRAME_HAND * 1e6:.2f} us later, needs {need_c * 1e6:.2f} us ({1 - 2 * need_c / T_PWM:.1%})")
finding(f"THE WINDOW IS GONE, A SOFTER LIMIT REMAINS. Up to {m_c_hand:.0%} of full voltage every reading is taken in a settled quiet stretch and the hand figures of "
        f"part 3 hold. Above it the readings are still real currents (lesson 10's were not) but are taken while a winding's slope is changing. "
        f"Part 3 measures how far off they are at each depth. The amplifier's own disturbance at each switching edge is lesson 11's subject and is NOT in this script.")

# 2d. The filter as drawn, in ngspice: both settings, at the frequency of the motor's current at top speed
F_E = TOP_RPM / 60 * POLE_PAIRS


def spice_filter(slow, f):
    name = HERE / f"dual_filter_{'slow' if slow else 'fast'}.cir"
    name.write_text(
        f"* Lesson 10 for the two-channel board: the current filter, {'slow' if slow else 'fast'} setting. Written by dual.py, do not edit\n"
        "VIN in 0 AC 1\n"
        f"RA in amp 1k\nCA amp 0 {TAU_A / 1e3:.6g}\n"                       # the amplifier as one lag at its bandwidth
        "EA so 0 amp 0 1\n"
        f"RF so curr {R_FILT:g}\nCF curr 0 {C_FAST:g}\n"
        + (f"RS curr cf 1m\n" if slow else f"RK curr cf {R_KEEP:g}\n") +      # switch closed (its resistance is not included), or open with the keep resistor across it
        f"CS cf 0 {C_SLOW:g}\n"
        f".control\nac lin 1 {f:g} {f:g}\nprint vr(curr) vi(curr)\n.endc\n.end\n")
    out = subprocess.run(["ngspice", "-b", str(name)], capture_output=True, text=True, timeout=60).stdout
    re_, im_ = (float(re.search(rf"{k}\(curr\)\s*=\s*([-+.\deE]+)", out).group(1)) for k in ("vr", "vi"))
    return complex(re_, im_)


def hand_filter(slow, f):
    s = 2j * math.pi * f
    z2 = 1 / (s * (C_FAST + C_SLOW)) if slow else 1 / (s * C_FAST + 1 / (R_KEEP + 1 / (s * C_SLOW)))
    return 1 / (1 + s * TAU_A) * z2 / (R_FILT + z2)


resp = {}
for slow in (False, True):
    h, s_ = hand_filter(slow, F_E), spice_filter(slow, F_E)
    resp[slow] = h
    label = "slow" if slow else "fast"
    check(f"{label} setting at {F_E:.0f} Hz: share of the current's size read", abs(h), abs(s_), 0.002)
    check(f"{label} setting at {F_E:.0f} Hz: how far behind, degrees", -math.degrees(np.angle(h)), -math.degrees(np.angle(s_)), 0.01, "deg")
fast_loss = 1 - abs(resp[False])
info(f"{F_E:.0f} Hz is the current's own frequency at {TOP_RPM:.0f} rpm ({POLE_PAIRS} pole pairs). At a standstill both settings read the whole current")
finding(f"THE 100 kOHM KEEP RESISTOR COSTS 1 % AT SPEED. In the fast setting a turning motor's current reads {fast_loss:.2%} small ({fast_loss * I_USUAL:.2f} A at {I_USUAL:.0f} A, "
        f"{fast_loss * I_HOLD:.2f} A at {I_HOLD:.0f} A), because the {C_SLOW * 1e9:g} nF behind {R_KEEP / 1e3:g} kohm cannot follow it and takes {R_FILT / (R_FILT + R_KEEP):.2%} of the signal. "
        f"circuit.py's comment says '1 %'; this is that 1 %, in amps. It is as large as the shunt's tolerance and five times the amplifier's gain error. Not a fault. "
        f"1 Mohm in its place would cost {R_FILT / (R_FILT + 1e6):.2%} and still charge the capacitor in {5 * 1e6 * C_SLOW * 1e3:.0f} ms (hand only).")
slow_lag = -math.degrees(np.angle(resp[True]))
finding(f"THE SLOW SETTING now reads the right average (lesson 10: it read 83 % at half duty, because the signal vanished each period; here it does not). But it is "
        f"{TAU_S * 1e6:.0f} us late: {slow_lag:.1f} degrees behind at {TOP_RPM:.0f} rpm, which puts {I_USUAL * math.sin(math.radians(slow_lag)):.1f} A of a {I_USUAL:.0f} A current on the wrong axis, "
        f"and the FPGA's sample moment is right for the fast setting only (channel_core.v says so). The hardware trip reads the same filtered signal, so it is {TAU_S * 1e6:.0f} us slower too.")

# ================================================================== check 3
print("3. Two converters, three currents")
# 3a. The frame, measured on the FPGA's own Verilog
TB = r"""
#include "Vads7038_link.h"
#include <cstdio>
int main() {
    Vads7038_link d; d.rst = 1; d.sample = 0; d.filt = 0; d.miso_a = 0; d.miso_b = 0;
    const long period = PERIOD; long rises[4]; int n = 0, prev = 1; long t_sample = -1, fifth = -1, start = -1; int edges = 0, prev_clk = 0;
    for (long t = 0; t < 40 * period && n < 3; t++) {
        if (t == 4) d.rst = 0;
        d.sample = (t > 20 * period && t % period == 0);
        if (d.sample && t_sample < 0) t_sample = t;
        d.clk = 0; d.eval(); d.clk = 1; d.eval();
        if (t_sample >= 0) {
            if (d.cs_n && !prev) { rises[n++] = t; edges = 0; }
            if (!d.cs_n && prev) start = t;
            if (d.sclk && !prev_clk && n == 1 && ++edges == 5) fifth = t;
        }
        prev = d.cs_n; prev_clk = d.sclk;
    }
    printf("%ld %ld %ld %ld\n", rises[1] - rises[0], rises[2] - rises[0], rises[1] - fifth, start - rises[0]);
    return 0;
}
"""


def verilator():
    found = shutil.which("verilator")
    if found:
        return [found], {}
    home = pathlib.Path.home() / ".local" / "opt" / "arch-verilator" / "usr"
    if (home / "bin" / "verilator").exists():
        return [str(home / "bin" / "verilator")], {"VERILATOR_ROOT": str(home / "share" / "verilator")}
    raise SystemExit("Verilator is not installed: see sim/14_closed_loop/README.md")


def measure_link():
    import os
    cmd, env = verilator()
    with tempfile.TemporaryDirectory() as tmp:
        (pathlib.Path(tmp) / "tb.cpp").write_text(TB.replace("PERIOD", str(2 * HALF)))
        subprocess.run(cmd + ["--cc", "--exe", "--build", "-Wno-fatal", "-O1", "--Mdir", "obj", "--top-module", "ads7038_link",
                              str(ROOT / "fpga/dual/rtl/ads7038_link.v"), "tb.cpp"], cwd=tmp, env={**os.environ, **env}, check=True, capture_output=True)
        return [int(v) for v in subprocess.run([str(pathlib.Path(tmp) / "obj" / "Vads7038_link")], capture_output=True, text=True, check=True).stdout.split()]


frame_clk, period_clk, acq_clk, gap_clk = measure_link()
FRAME = frame_clk / F_CLK
check("phase C is sampled this long after A and B, us", FRAME_HAND * 1e6, FRAME * 1e6, 0.001, "us")
acq_hand = ((12 - CLOCKS_BEFORE_MUX) * DIV + DIV / 2 + 1) / F_CLK
check("time phase C's input is connected before it is sampled, ns", acq_hand * 1e9, acq_clk / F_CLK * 1e9, 0.001, "ns")
info(f"read off the Verilog by hand: chip select high {GAP} clocks, 12 bits of {DIV} clocks, 1 clock to latch = {GAP + 12 * DIV + 1} clocks. Verilator, running "
     f"ads7038_link.v: {frame_clk} clocks; next A and B sample {period_clk} clocks after the last. Converter 1 reads A then C, converter 2 reads B then the bus, each pair at one instant")
c_late_right = FRAME / T_PWM * 256
fact(abs(C_LATE - c_late_right) <= 1, f"channel_core.v moves phase C's reading back by C_LATE = {C_LATE} / 256 of a period = {C_LATE / 256 * T_PWM * 1e6:.2f} us "
     f"(its comment: '5.3 us'). The link it sits beside samples C {FRAME * 1e6:.2f} us after A and B, which is {c_late_right:.1f} / 256. They should agree within 1")

# 3b. The serial clock, lesson 10's way. There are no isolators in this path now.
iso_free = all(set(n for n in p[5].values() if n and ("MISO" in n or "SCLK" in n or "MOSI" in n or "CS_ADC" in n)) == set() for p in parts(lib="Isolator:ISO7763DW"))
fact(iso_free, "no isolator sits between the converters and the FPGA (the only isolator on the board is the CAN side's), so lesson 10's 2 x 18.5 ns is gone")
f_limit_hand = 1 / (2 * (T_CKDO + T_SETUP_FPGA))
word = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1]


def frame_reads_correctly(f):
    half = 0.5 / f
    got = []
    for k, bit in enumerate(word):
        launch = 2 * k * half
        previous = word[k - 1] if k else 1 - bit
        got.append(bit if launch + T_CKDO <= launch + half - T_SETUP_FPGA else previous)
    return got == word


freqs = np.arange(1e6, 60e6, 2e3)
check("fastest serial clock, read on the opposite edge, MHz", f_limit_hand / 1e6, max(f for f in freqs if frame_reads_correctly(f)) / 1e6, 0.002, "MHz")
info(f"the FPGA uses {F_CLK / DIV / 1e6:g} MHz: {1 / (2 * F_CLK / DIV) * 1e9:.1f} ns for a half bit against {(T_CKDO + T_SETUP_FPGA) * 1e9:.0f} ns needed here. "
     f"Lesson 20 does this with the wire's own edge and the pins counted, and it is that lesson's result that stands")

# 3c. The converter's sampling capacitor against the 1 nF
dv = GAIN * R_SHUNT * math.sqrt(3) * I_HOLD            # A and C can be sqrt 3 x the current apart
t_acq = acq_clk / F_CLK
c_tot = C_FAST + C_SH
hand_kick = dv * C_SH / c_tot
hand_left = hand_kick * math.exp(-t_acq / (R_FILT * c_tot))
dts = 10e-12
v_c, v_sh = dv, 0.0
for _ in range(int(round(t_acq / dts))):
    i_r, i_sw = (dv - v_c) / R_FILT, (v_c - v_sh) / R_SW
    v_c += (i_r - i_sw) / C_FAST * dts
    v_sh += i_sw / C_SH * dts
check("sampling capacitor: error left on phase C, mV", hand_left * 1e3, (dv - v_sh) * 1e3, 0.02, "mV")
kick_a = hand_left / LSB * A_PER_COUNT
t_hold = (period_clk - frame_clk) / F_CLK - (CLOCKS_BEFORE_MUX * DIV) / F_CLK
info(f"A and C share converter 1. Changing from A to C, up to {math.sqrt(3) * I_HOLD:.0f} A apart ({dv:.2f} V), pulls the {C_FAST * 1e9:g} nF by {hand_kick * 1e3:.1f} mV and leaves "
     f"{hand_left / LSB:.1f} counts = {kick_a:.2f} A after {t_acq * 1e9:.0f} ns (the converter's minimum is {T_ACQ_MIN * 1e9:.0f} ns). As in lesson 10 this is the worst case: "
     f"the datasheet does not say what the capacitor holds. UNVERIFIED")
info(f"A and B are connected about {t_hold * 1e6:.0f} us before they are sampled ({t_hold / (R_FILT * c_tot):.0f} time constants): nothing is left of their kick. "
     f"The bus reading shares converter 2 with B; its filter capacitor is 100 nF and the kick is {GAIN * R_SHUNT * I_HOLD * C_SH / 100e-9 * 1e3:.2f} mV at most")
finding(f"THE SAMPLING CAPACITOR now touches only phase C: up to {kick_a:.2f} A, pulled towards phase A's value. The current loop does not use C (it uses A and B, read at one "
        f"instant, with nothing left of the kick). C is used only by the check that the three add to zero, which allows {SENSE_LIMIT / 32768 * (VS / 2) / (GAIN * R_SHUNT):.1f} A.")


# 3d. Three half-bridges into the motor, with dead time, read the way the FPGA reads them
def abc(d, q, theta):
    """dq to three phases (lesson 05's conversion, for arrays of angles)."""
    al, be = d * np.cos(theta) - q * np.sin(theta), d * np.sin(theta) + q * np.cos(theta)
    return np.array([al, -al / 2 + math.sqrt(3) / 2 * be, -al / 2 - math.sqrt(3) / 2 * be])


assert np.allclose(abc(1.0, 2.0, np.array([0.7])).ravel(), motor.dq_to_abc(1.0, 2.0, 0.7))

SPP = int(round(T_PWM / DT))                # steps in a PWM period
NPER, P = 4, 2                              # simulate 4 periods, measure in the third; the one before gives C's last reading
N_DRV, N_DEAD = int(round(T_DRV / DT)), int(round(T_DEAD / DT))
N_TOP = P * SPP + SPP // 2                  # the middle of the counter in period P
N_AB, N_C = N_TOP + 4 * SAMPLE_LAG, N_TOP + 4 * SAMPLE_LAG + 4 * frame_clk
N_TRUE = N_TOP + N_DRV + N_DEAD // 2        # the middle of the quiet stretch as the bridge makes it
T_AB, T_C, T_TRUE = (N_AB - N_TOP) * DT, (N_C - N_TOP) * DT, (N_TRUE - N_TOP) * DT


def volts_for(rpm, i_q, i_d=0.0):
    w_e = rpm * 2 * math.pi / 60 * POLE_PAIRS
    return w_e, R_PATH * i_d - w_e * L_M * i_q, R_PATH * i_q + w_e * (L_M * i_d + FLUX)


def depth(rpm, i_q, vbus):
    _, vd, vq = volts_for(rpm, i_q)
    return math.hypot(vd, vq) / (vbus / math.sqrt(3))


def rpm_for(m, i_q, vbus):
    lo, hi = 0.0, 30000.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if depth(mid, i_q, vbus) < m else (lo, mid)
    return lo


def bridge(rpm, i_q, vbus, theta_c, keep=False, dead=True):
    """Every column is one case: speed, current, bus voltage, rotor angle at the counter's middle in period P.

    dead=False leaves the dead time out (used once, to check one hand figure that the dead time blurs)."""
    n_dead = N_DEAD if dead else 0
    n_true = N_TOP + N_DRV + n_dead // 2
    rpm, i_q, vbus, theta_c = (np.asarray(v, float) for v in (rpm, i_q, vbus, theta_c))
    w_e = rpm * 2 * math.pi / 60 * POLE_PAIRS
    v_d, v_q = -w_e * L_M * i_q, R_PATH * i_q + w_e * FLUX
    t_top = (P + 0.5) * T_PWM
    d = []
    for k in range(NPER):
        th = theta_c + w_e * ((k + 0.5) * T_PWM - t_top)
        v = abc(v_d, v_q, th) / vbus
        dk = 0.5 + v - (v.max(0) + v.min(0)) / 2
        dk = dk + np.sign(abc(0.0, i_q, th)) * n_dead * DT / T_PWM        # make up the voltage the dead time takes, as a closed loop would
        d.append(np.clip(dk, 0.0, 1.0))
    carrier = 1 - np.abs(2 * (np.arange(SPP) / SPP) - 1)             # 0 at the ends of a period, 1 in the middle

    def want_high(n):
        return np.ones_like(d[0], bool) if n < 0 else d[n // SPP] > carrier[n % SPP]

    theta0 = theta_c - w_e * t_top
    cur = abc(0.0, i_q, theta0)
    y1 = cur.copy(); y2 = cur.copy(); y3 = cur.copy()
    a_m, a_a, a_f, a_s = (math.exp(-DT / tau) for tau in (L_M / R_PATH, TAU_A, TAU_F, TAU_S))
    got, mean, trace = {}, np.zeros_like(cur), []
    wanted = {N_AB: "ab", N_C: "c", N_C - SPP: "c_before", n_true: "true"}
    for n in range(NPER * SPP):
        w1, w2 = want_high(n - N_DRV), want_high(n - N_DRV - n_dead)
        node = np.where(w1 & w2, vbus, np.where(~w1 & ~w2, 0.0, np.where(cur > 0, 0.0, vbus)))   # both off: the current picks the diode
        emf = abc(0.0, w_e * FLUX, theta0 + w_e * n * DT)
        cur = a_m * cur + (1 - a_m) / R_PATH * (node - node.mean(0) - emf)
        y1 += (1 - a_a) * (cur - y1)
        y2 += (1 - a_f) * (y1 - y2)
        if keep:
            y3 += (1 - a_s) * (y1 - y3)
            trace.append((cur[:, 0].copy(), y2[:, 0].copy(), y3[:, 0].copy(), node[:, 0].copy()))
        if n in wanted:
            got[wanted[n]] = (cur.copy(), y2.copy())
        if n_true - SPP // 2 <= n < n_true + SPP // 2:
            mean += cur / SPP

    def reading(y):
        return (to_code(VS / 2 + GAIN * R_SHUNT * y) + 0.5 - 2**BITS / 2) * A_PER_COUNT

    read = np.array([reading(got["ab"][1][0]), reading(got["ab"][1][1]), reading(got["c"][1][2])])
    c_before = reading(got["c_before"][1][2])
    true = got["true"][0]
    # by hand: in the quiet stretch every winding has only its own back-EMF and resistance across it
    th_true = theta_c + w_e * T_TRUE
    slope = -(abc(0.0, w_e * FLUX, th_true) + R_PATH * abc(0.0, i_q, th_true)) / L_M
    hand_err = slope * (np.array([T_AB, T_AB, T_C])[:, None] - DELAY - T_TRUE)
    hand_c_step = abc(0.0, i_q, theta_c + w_e * T_C)[2] - abc(0.0, i_q, theta_c + w_e * (T_C - T_PWM))[2]
    quiet = (1 - d[P].max(0)) * T_PWM / 2
    # the duty is held for a period while the back-EMF goes on turning with the rotor, so the current's slope changes
    # steadily through the period: L i'' = -(rate of the back-EMF + R i'). A curve like that averages i'' x T^2 / 24
    # away from its middle value.
    hand_bow = -w_e * (abc(0.0, w_e * FLUX, th_true + math.pi / 2) + R_PATH * abc(0.0, i_q, th_true + math.pi / 2)) / L_M * T_PWM**2 / 24
    return dict(err=read - true, hand_err=hand_err, read=read, c_step=read[2] - c_before, hand_c_step=hand_c_step, slope=slope, true=true, mean=mean,
                hand_bow=hand_bow, fits_ab=quiet >= need_ab, fits_c=quiet >= need_c, dmax=d[P].max(0), trace=np.array(trace) if keep else None, w_e=w_e)


def left_over(r, c_late, hand=False):
    """What channel_core.v compares with SENSE_LIMIT: ia + ib + ic - (ic - ic a period before) x C_LATE / 256."""
    e, step = (r["hand_err"], r["hand_c_step"]) if hand else (r["err"] + r["true"], r["c_step"])
    return e.sum(0) - step * c_late / 256


ANGLES = np.radians(np.arange(0, 360, 5))
POINTS = [  # label, rpm, amps, bus
    ("lesson 10's own point: 6000 rpm, 30 A", 6000.0, 30.0, V_FULL),
    (f"{I_HOLD:.0f} A at 2000 rpm", 2000.0, I_HOLD, V_FULL),
    (f"{I_USUAL:.0f} A at 7500 rpm", 7500.0, I_USUAL, V_FULL),
    (f"braking, -{I_USUAL:.0f} A at 7500 rpm", 7500.0, -I_USUAL, V_FULL),
    (f"low battery ({V_LOW:.0f} V): {I_USUAL:.0f} A at 5000 rpm", 5000.0, I_USUAL, V_LOW),
]
DEPTHS = [0.3, 0.5, 0.7, 0.8, 0.9, 1.0]
cols = [(lab, rpm, amp, vb, th) for lab, rpm, amp, vb in POINTS for th in ANGLES]
cols += [(m, rpm_for(m, I_USUAL, V_FULL), I_USUAL, V_FULL, th) for m in DEPTHS for th in ANGLES]
I_LIMIT = 60.0                              # the winding current limit after reset (register 32, lesson 15)
cols += [("limit", rpm_for(1.0, I_LIMIT, V_FULL), I_LIMIT, V_FULL, th) for th in ANGLES]
r = bridge([c[1] for c in cols], [c[2] for c in cols], [c[3] for c in cols], [c[4] for c in cols])
n_points = len(POINTS) * len(ANGLES)
r0 = bridge(*([c[k] for c in cols[:n_points]] for k in (1, 2, 3, 4)), dead=False)      # the same points with no dead time
labels = np.array([str(c[0]) for c in cols])
limit_a = SENSE_LIMIT / 32768 * (VS / 2) / (GAIN * R_SHUNT)
worst_c_inside = 0.0
for lab, rpm, amp, vb in POINTS:
    sel = labels == lab
    m_here = depth(rpm, amp, vb)
    # Preserve the requirement, but continue so the failing angles
    # and the high-speed survey remain available for engineering review.
    bound(f"{lab}: C outside the quiet window", 0, int((~r["fits_c"][sel]).sum()), "angles")
    k = np.argmax(np.abs(r["hand_err"][2][sel]))
    check(f"{lab}: C's reading, worst angle, A", r["hand_err"][2][sel][k], r["err"][2][sel][k], 0.2, "A", absolute=True)
    kab = np.unravel_index(np.argmax(np.abs(r["hand_err"][:2][:, sel])), (2, sel.sum()))
    check(f"{lab}: A or B's reading, worst angle, A", r["hand_err"][:2][:, sel][kab], r["err"][:2][:, sel][kab], 0.2, "A", absolute=True)
    lo_hand, lo_sim = left_over(r, C_LATE, hand=True)[sel], left_over(r, C_LATE)[sel]
    kk = np.argmax(np.abs(lo_hand))
    check(f"{lab}: the three added up, as the FPGA does, A", lo_hand[kk], lo_sim[kk], 0.3, "A", absolute=True)
    worst_c_inside = max(worst_c_inside, np.abs(r["err"][2][sel]).max())
    info(f"depth {m_here:.2f}, highest duty {r['dmax'][sel].max():.0%}. Steepest slope in the quiet stretch {np.abs(r['slope'][:, sel]).max() / 1e6:.2f} A/us. "
         f"Worst over all angles (simulated): A or B {np.abs(r['err'][:2][:, sel]).max():.2f} A, C {np.abs(r['err'][2][sel]).max():.2f} A. "
         f"The sum the FPGA checks: {np.abs(left_over(r, C_LATE)[sel]).max():.2f} A with C_LATE = {C_LATE}, "
         f"{np.abs(left_over(r, round(c_late_right))[sel]).max():.2f} A with {round(c_late_right)}, {np.abs(left_over(r, 0)[sel]).max():.2f} A with 0")
    sel0 = sel[:n_points]
    bow_hand, bow_sim = r0["hand_bow"][:, sel0], (r0["mean"] - r0["true"])[:, sel0]
    kb = np.unravel_index(np.argmax(np.abs(bow_hand)), bow_hand.shape)
    check(f"{lab}: period's average less the middle value, A", bow_hand[kb], bow_sim[kb], 0.1, "A", absolute=True)
    info(f"   (that line is run without dead time. With it: {np.abs((r['mean'] - r['true'])[:, sel]).max():.2f} A at worst.) Against the period's AVERAGE current the loop's "
         f"readings, A or B, are off by {np.abs(r['read'][:2][:, sel] - r['mean'][:2][:, sel]).max():.2f} A at worst")

# Past the limit of part 2 the hand formula no longer holds. A bound instead: the reading is a weighted average of the
# current over the last few microseconds, and no winding's current can move faster than (2/3 bus + back-EMF + R I) / L.
print("   60 A on a full battery, at each depth of modulation (72 rotor angles each):")
sweep = []
for m in DEPTHS:
    sel = labels == str(m)
    rpm = rpm_for(m, I_USUAL, V_FULL)
    w_e = rpm * 2 * math.pi / 60 * POLE_PAIRS
    s_max = (2 / 3 * V_FULL + w_e * FLUX + R_PATH * I_USUAL) / L_M
    e_ab, e_c = np.abs(r["err"][:2][:, sel]).max(), np.abs(r["err"][2][sel]).max()
    sums = {c: np.abs(left_over(r, c)[sel]).max() for c in (C_LATE, round(c_late_right), 0)}
    bound(f"depth {m:.1f} ({rpm:5.0f} rpm): A or B's reading, A", s_max * (abs(T_AB - T_TRUE) + DELAY), e_ab, "A")
    bound(f"depth {m:.1f} ({rpm:5.0f} rpm): C's reading, A", s_max * (abs(T_C - T_TRUE) + DELAY), e_c, "A")
    sweep.append((m, rpm, e_ab, e_c, sums, r["dmax"][sel].max(), r["fits_c"][sel].mean()))
    info(f"depth {m:.1f}: highest duty {r['dmax'][sel].max():.0%}, {r['fits_c'][sel].mean():.0%} of angles inside the limit of part 2. Worst A or B {e_ab:.2f} A, worst C {e_c:.2f} A. "
         f"Sum: {sums[C_LATE]:.2f} A (C_LATE {C_LATE}), {sums[round(c_late_right)]:.2f} A ({round(c_late_right)}), {sums[0]:.2f} A (0). Allowed {limit_a:.1f} A")

sel = labels == "limit"
lim = {c: np.abs(left_over(r, c)[sel]) + kick_a * I_LIMIT / I_HOLD for c in (C_LATE, round(c_late_right), 0)}   # with the sampling capacitor's worst case on top
turn_per_period = math.degrees(rpm_for(1.0, I_LIMIT, V_FULL) * 2 * math.pi / 60 * POLE_PAIRS * T_PWM)
info(f"{I_LIMIT:.0f} A (the requested winding ceiling before thermal derating) at full depth, {rpm_for(1.0, I_LIMIT, V_FULL):.0f} rpm, with the sampling capacitor's worst case added: the sum reaches "
     f"{lim[C_LATE].max():.2f} A as built ({(lim[C_LATE] > limit_a).mean():.0%} of rotor angles over {limit_a:.0f} A), {lim[round(c_late_right)].max():.2f} A with C_LATE = {round(c_late_right)} "
     f"({(lim[round(c_late_right)] > limit_a).mean():.0%}), {lim[0].max():.2f} A with 0 ({(lim[0] > limit_a).mean():.0%}). The rotor turns {turn_per_period:.0f} degrees of its electrical turn each period")
worst_sum_now = max(s[4][C_LATE] for s in sweep)
worst_sum_right = max(s[4][round(c_late_right)] for s in sweep)
worst_sum_zero = max(s[4][0] for s in sweep)
top = sweep[-1]
finding(f"THE LOOP'S TWO READINGS ARE GOOD. Inside the limit of part 2, A and B are within {max(np.abs(r['err'][:2][:, labels == p[0]]).max() for p in POINTS):.2f} A of the current "
        f"at the middle of the quiet stretch at every point tried, 76 A included. Lesson 10's worst was 3.2 A at 30 A. At full depth they are off by up to {top[2]:.1f} A "
        f"at {I_USUAL:.0f} A ({top[2] / I_USUAL:.0%}), because at some rotor angles there is no quiet stretch left to read in.")
bow_worst = max(np.abs((r["mean"] - r["true"])[:, labels == p_[0]]).max() for p_ in POINTS)
finding(f"THE MIDDLE VALUE IS NOT QUITE THE AVERAGE. The loop steers on the current at the middle of the quiet stretch. The period's average differs from it by up to "
        f"{bow_worst:.2f} A at the points tried, because the back-EMF turns while the duty is held. That is a property of 20 kHz PWM on a {L_M * 1e6:.0f} uH motor, not of the "
        f"sensing chain, and the closed-loop lessons (14, 15) already run with it.")
finding(f"PHASE C IS READ {FRAME * 1e6:.2f} us LATER and the current has moved on by then: back-EMF / inductance, {abs(top[1]) * 2 * math.pi / 60 * POLE_PAIRS * FLUX / L_M / 1e6:.2f} A/us at "
        f"{top[1]:.0f} rpm. That is up to {worst_c_inside:.1f} A at the points inside the limit and {top[3]:.1f} A at full depth. It does not reach the loop. "
        f"It does reach the check that the three add to zero ({limit_a:.1f} A allowed, {parameter('fpga/dual/rtl/channel_core.v', 'SENSE_N')} periods in a row).")
finding(f"THE FAULT (the FAIL line above): C_LATE = {C_LATE} takes off {C_LATE / 256 * T_PWM * 1e6:.2f} us of the current's turning, and the frame is {FRAME * 1e6:.2f} us. And the turning is not "
        f"what moved C: the slope inside the quiet stretch did, and that is in step with the current itself, a quarter turn from what C_LATE subtracts. So the correction "
        f"mends little when it is right and adds error when it is too large. Worst sum over the depths at {I_USUAL:.0f} A: {worst_sum_now:.2f} A as built, {worst_sum_right:.2f} A with "
        f"C_LATE = {round(c_late_right)}, {worst_sum_zero:.2f} A with 0, against {limit_a:.1f} A allowed. At {I_LIMIT:.0f} A and full depth, with the sampling capacitor's worst case, "
        f"as built it reaches {lim[C_LATE].max():.2f} A: over the limit at {(lim[C_LATE] > limit_a).mean():.0%} of rotor angles. The check waits for "
        f"{parameter('fpga/dual/rtl/channel_core.v', 'SENSE_N')} periods in a row and the rotor turns {turn_per_period:.0f} degrees a period there, so no false stop is expected; "
        f"the margin is what is lost. PROPOSED, in fpga/dual/rtl/channel_core.v: C_LATE = {round(c_late_right)} (what its own comment means); see DUAL.md.")

# ================================================================== check 4
print("4. Kelvin connection")
good = True
for n in circuit.CHANNELS:
    for ph in circuit.PHASES:
        sh = [p for p in shunts if p[7] == f"shunt {ph}, motor {n}"][0]
        am = [p for p in amps if p[7] == f"current amplifier {ph}, motor {n}"][0]
        s, a = pins_by_name(sh), pins_by_name(am)
        good &= sorted(pins_on(s["S+"])) == sorted([(sh[1], "3"), (am[1], "2")]) and a["IN+"] == s["S+"]
        good &= sorted(pins_on(s["S-"])) == sorted([(sh[1], "4"), (am[1], "3")]) and a["IN-"] == s["S-"]
        good &= a["REF1"] == "GND" and a["REF2"] == "+3V3" and a["VS"] == "+3V3"
fact(good, f"all {len(shunts)} shunts are four-terminal parts: each amplifier's two inputs are on nets of their own (SNS_P_x, SNS_N_x) that touch nothing but the shunt's "
     "two sense pads. The sense tracks cannot join the power copper anywhere else without failing the netlist check. Lesson 10's finding is answered in the netlist")
fp_text = (ROOT / "board" / "channel" / "channel.pretty" / (circuit.FP["shunt"].split(":")[1] + ".kicad_mod")).read_text()
pads = {m.group(1): tuple(float(v) for v in m.group(2, 3, 4, 5)) for m in re.finditer(r'\(pad "(\d)" smd rect \(at ([-\d.]+) ([-\d.]+)\) \(size ([\d.]+) ([\d.]+)\)', fp_text)}
W_PAD = pads["1"][3] * 1e-3                 # metres: the power pad's width across the current
inner_edge = abs(pads["1"][0]) - pads["1"][2] / 2
finger_tip = abs(pads["3"][0]) + pads["3"][2] / 2
fact(finger_tip >= inner_edge and abs(pads["3"][0]) - pads["3"][2] / 2 < inner_edge, f"in the footprint the sense pads are fingers that meet the power pads at their INNER edges "
     f"({inner_edge:.2f} mm from the centre; the fingers run from {abs(pads['3'][0]) - pads['3'][2] / 2:.2f} to {finger_tip:.2f} mm), where the datasheet log says the maker's layout puts them")
# What the footprint saves: the same sum as lesson 10, with this board's copper (2 oz outside, board/dual/layout.py STACK)
RHO_CU = 1.72e-8                            # ohm metres. ASSUMED, as lesson 10: the usual textbook figure at 20 C. No reference.
T_CU = float(re.search(r'STACK = \{"F.Cu": ([\d.e-]+)', (ROOT / "board/dual/layout.py").read_text()).group(1))
L_PICKUP = 1e-3
r_sheet = RHO_CU / T_CU
hand_r = r_sheet * L_PICKUP / W_PAD
nx, h = 51, 0.2e-3
ny = int(round(W_PAD / h)) + 1
g = 1 / r_sheet
idx = np.arange(nx * ny).reshape(ny, nx)
A = np.zeros((nx * ny, nx * ny)); b = np.zeros(nx * ny)
for (y0, x0), (y1, x1) in [((y, x), (y, x + 1)) for y in range(ny) for x in range(nx - 1)] + [((y, x), (y + 1, x)) for y in range(ny - 1) for x in range(nx)]:
    edge = 0.5 if (y0 == y1 and y0 in (0, ny - 1)) else 1.0
    p_, q_ = idx[y0, x0], idx[y1, x1]
    A[p_, p_] += g * edge; A[q_, q_] += g * edge; A[p_, q_] -= g * edge; A[q_, p_] -= g * edge
share = np.r_[0.5, np.ones(ny - 2), 0.5] / (ny - 1)
b[idx[:, 0]] += I_HOLD * share
b[idx[:, -1]] -= I_HOLD * share
A[idx[0, -1], :] = 0; A[idx[0, -1], idx[0, -1]] = 1; b[idx[0, -1]] = 0
volts = np.linalg.solve(A, b).reshape(ny, nx)
sim_drop = volts[ny // 2, nx // 2] - volts[ny // 2, nx // 2 + int(round(L_PICKUP / h))]
assert abs((ny - 1) * h - W_PAD) < 1e-9
check(f"voltage along 1 mm of copper at {I_HOLD:.0f} A, mV", I_HOLD * hand_r * 1e3, sim_drop * 1e3, 0.001, "mV")
check("read as extra current, A", I_HOLD * hand_r / R_SHUNT, sim_drop / R_SHUNT, 0.001, "A")
info(f"{T_CU * 1e6:.0f} um copper: {r_sheet * 1e3:.3f} mOhm per square; 1 mm of a {W_PAD * 1e3:.1f} mm wide path (the shunt's pad) = {hand_r * 1e3:.4f} mOhm, {hand_r / R_SHUNT:.0%} of the shunt")
finding(f"KELVIN: a sense track that joined the power copper 1 mm from the pad would still add {hand_r / R_SHUNT:.0%} ({I_HOLD * hand_r / R_SHUNT:.1f} A at {I_HOLD:.0f} A). On this board the netlist "
        f"and the footprint rule that out. What the netlist cannot show is how the two thin tracks run from the fingers to the amplifier (as a close pair, away from the "
        f"bridge's output copper). That is the layout's job and is NOT inspected here.")

# ================================================================== picture
k = int(np.argmax(np.abs(left_over(r, C_LATE)[labels == POINTS[2][0]])))
one = bridge([POINTS[2][1]], [POINTS[2][2]], [POINTS[2][3]], [ANGLES[k]], keep=True)
tr = one["trace"]
us = (np.arange(tr.shape[0]) - N_TOP) * DT * 1e6
view = (us > -30) & (us < 30)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 8.5))
for ph, colour in enumerate(("tab:red", "tab:green", "tab:blue")):
    ax1.plot(us[view], tr[view, 0, ph], c=colour, lw=0.8, alpha=0.5)
    ax1.plot(us[view], tr[view, 1, ph], c=colour, label=f"phase {'ABC'[ph]} at the converter")
ax1.plot(us[view], tr[view, 2, 0], c="tab:orange", ls="--", label="phase A, slow filter")
ax1.axvspan(-(1 - one["dmax"][0]) * T_PWM / 2 * 1e6 + (T_DRV + T_DEAD) * 1e6, (1 - one["dmax"][0]) * T_PWM / 2 * 1e6 + T_DRV * 1e6, color="0.92", label="quiet stretch")
for ph in (0, 1):
    ax1.plot([T_AB * 1e6], [one["read"][ph, 0]], "o", c="black", ms=6)
ax1.plot([T_C * 1e6], [one["read"][2, 0]], "s", c="black", ms=6, label="readings: A and B (dots), C (square)")
ax1.set(xlabel="time from the middle of the PWM counter (us)", ylabel="current (A)",
        title=f"{POINTS[2][0]}. Thin: the motor's currents. Thick: what the converters see. The shunt never goes blind.")
ax1.set_ylim(tr[view, 0].min() - 8, tr[view, 0].max() + 45)
ax1.legend(loc="upper right", fontsize="small", ncol=2)
ms = [s[0] for s in sweep]
ax2.plot(ms, [s[2] for s in sweep], "o-", label="A or B, the loop's readings")
ax2.plot(ms, [s[3] for s in sweep], "s-", label=f"C, read {FRAME * 1e6:.2f} us later")
ax2.plot(ms, [s[4][C_LATE] for s in sweep], "^--", label=f"the three added, C_LATE = {C_LATE} (as built)")
ax2.plot(ms, [s[4][round(c_late_right)] for s in sweep], "d--", label=f"the three added, C_LATE = {round(c_late_right)} (proposed)")
ax2.plot(ms, [s[4][0] for s in sweep], "v--", label="the three added, C_LATE = 0")
ax2.axhline(limit_a, c="tab:red", ls=":", label=f"sensor check's limit, {limit_a:.0f} A")
ax2.axvline(m_c_hand, c="gray", ls=":")
ax2.text(m_c_hand + 0.005, 0.2, "limit of part 2", color="gray", fontsize="small")
ax2.axvspan(0.526, 1.0, color="0.94")
ax2.text(0.53, limit_a * 0.9, "lesson 10: no trustworthy reading of all three above here", fontsize="small", color="0.4")
ax2.set(xlabel="depth of modulation (1.0 = all the voltage the battery gives)", ylabel="worst error over a turn (A)",
        title=f"{I_USUAL:.0f} A on a full battery: how far off the readings are, simulated")
ax2.legend(loc="upper left", fontsize="small")
fig.tight_layout()
fig.savefig(HERE / "dual_current_sensing.png", dpi=100)

print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
