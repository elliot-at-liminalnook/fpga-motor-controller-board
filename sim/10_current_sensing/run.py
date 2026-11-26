#!/usr/bin/env python3
"""Run lesson 10: how the prototype channel measures motor current.

The chain is the one in board/channel/circuit.py: a 0.5 milliohm shunt
under each low-side MOSFET, the amplifier inside the DRV8353RS, a
resistor-capacitor filter with two settings, and an ADS7038 converter
read over SPI through ISO776x isolators.

Each check works a number out by hand (a formula, in hand_*), then gets
the same number from a simulation that steps the chain through time, and
fails if the two differ by more than the tolerance printed on the line.
FINDING lines say what the numbers mean for the board. They do not
change the exit code.

Where every figure comes from is beside it. Documents:
  DRV   TI SLVSDY6A  (DRV8353RS gate driver), June 2019
  ADC   TI SBAS979C  (ADS7038 converter), September 2024
  ISO   TI SLLSER1H  (ISO776x isolators), January 2024
"""
import math
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import lfilter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "05_motor_plant"))
import motor  # noqa: E402  (lesson 05: the motor's figures and the dq conversions)

# ------------------------------------------------------------------ figures
# The board (board/channel/circuit.py)
R_SHUNT = 0.5e-3            # ohms. "0.5m 3W 1%"
SHUNT_TOL = 0.01            # the 1 % in that value
VREF = 3.3                  # volts: the amplifier's VREF pin and the converter's supply are both +3V3
R_FILT = 1e3                # ohms, "current filter"
C_FAST, C_SLOW = 1e-9, 15e-9  # farads: always in; added by the switch (lesson 03)

# The amplifier, DRV page 14 and 15 (electrical characteristics, "current shunt amplifier")
GAINS = {5: (4.85, 5.15), 10: (9.7, 10.3), 20: (19.4, 20.6), 40: (38.8, 41.2)}  # setting: (min, max), page 14
T_SET_1PCT = {5: 250e-9, 10: 500e-9, 20: 1000e-9, 40: 2000e-9}  # settling to 1 %, 0.5 V step. TYPICAL only. Page 14
V_SWING = 0.25              # output is linear from 0.25 V to VREF - 0.25 V. Page 14
V_OFFSET = 3e-3             # input offset error, +/-3 mV maximum. Page 14
V_DRIFT = 10e-6             # offset drift, 10 uV per degree, typical. Page 14
SLEW = 10e6                 # output slew rate, 10 V/us typical, 60 pF load. Page 15
UGB_R = 1e6                 # unity gain bandwidth of the DRV835xR parts, 1 MHz typical. Page 15
# Output centre: VREF / 2 with VREF_DIV = 1, the power-up setting. Page 15 (VBIAS) and page 63 (table 18).
T_DEAD = 100e-9             # dead time, lesson 08's choice of the 100 ns setting (DRV page 13)

# The converter, ADC pages 5 to 7, 14, 19, 26
BITS = 12                   # page 5
C_SH = 12e-12               # sampling capacitor, typical. Pages 5 and 14
R_SW = 150.0                # sampling switch resistance, typical. Page 14
T_ACQ_MIN = 300e-9          # acquisition time, minimum. Page 6
T_CONV = 600e-9             # conversion time, maximum. Page 7
F_CYCLE_MAX = 1e6           # samples per second, maximum. Page 6
F_SCLK_ADC = 60e6           # SPI clock, maximum. Page 6
T_CKDO = 16e-9              # clock edge to data valid, maximum. Page 7
ADC_OFFSET_LSB, ADC_INL_LSB, ADC_GAIN_ERR = 2.0, 1.3, 0.075e-2   # maxima, page 5 (offset is after its calibration)
CLOCKS_PER_READ = 12        # shortest frame that returns a 12-bit result. Page 19
CLOCKS_BEFORE_MUX = 5       # on-the-fly mode: the new input is named in the first 5 bits. Page 26, figure 7-15

# The isolators, ISO page 20 (switching characteristics, 3.3 V supply)
T_ISO = 18.5e-9             # propagation delay, maximum (12 ns typical, 6 ns minimum)
T_SETUP_FPGA = 3e-9         # ASSUMED: time the FPGA input needs the data steady before it captures. No reference.

# The motor (lesson 05) and the system (LIGHT briefing, board/features.md)
R_M, L_M = motor.D5065["resistance_ohm"], motor.D5065["inductance_h"]
POLE_PAIRS = motor.D5065["pole_pairs"]
FLUX = motor.flux_from_torque_constant(motor.D5065["torque_constant_nm_per_a"], POLE_PAIRS)
VBUS = 50.4                 # volts, 12 cells full
F_PWM = 20e3                # the placeholder used since lesson 01
T_PWM = 1 / F_PWM
I_CONT, I_PEAK = 30.0, 60.0  # amps, phase current amplitude
TOP_RPM = 13445.0           # lesson 05's hand figure for top speed, at full modulation depth

# Copper, for check 4
RHO_CU = 1.72e-8            # ohm metres. ASSUMED: the usual textbook figure for copper at 20 C. No reference.
T_CU = 35e-6                # metres: "1 ounce" copper, the thickness the task assumes
W_PATH = 6.8e-3             # metres: width of the SP_ copper between MOSFET and shunt in board/channel/layout.py
L_PICKUP = 1e-3             # metres of power copper inside the sense loop

LSB = VREF / 2**BITS        # volts per count
GAIN = 20                   # the setting this lesson recommends (also the chip's power-up setting, DRV page 63)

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
    print(f"  {'PASS' if passed else 'FAIL'}  {name:50s} hand {hand:9.4g}  sim {sim:9.4g} {unit:6s} diff {shown:>10s}  tol {allowed}")


def info(text):
    print(f"        {text}")


def finding(text):
    print(f"FINDING {text}")


# ------------------------------------------------------------------ the chain
def to_code(v):
    """The converter: a voltage becomes a whole number from 0 to 4095."""
    return np.clip(np.floor(np.asarray(v) / LSB), 0, 2**BITS - 1)


def amp_static(i_shunt, gain):
    """Amplifier output for a steady shunt current (positive = MOSFET to ground), with its output limits."""
    return np.clip(VREF / 2 + gain * R_SHUNT * np.asarray(i_shunt), V_SWING, VREF - V_SWING)


def one_pole(x, tau, dt, start=0.0):
    """A single lag of time constant tau, stepped exactly for an input held steady during each dt."""
    a = math.exp(-dt / tau)
    return lfilter([1 - a], [1, -a], x, zi=[a * start])[0]


def tau_amp(gain):
    """Treat the amplifier as one lag that reaches 1 % in the datasheet's settling time: tau = t / ln(100)."""
    return T_SET_1PCT[gain] / math.log(100)


# ================================================================== check 1
print("1. Range and resolution")
for g in GAINS:
    hand_sat = (VREF / 2 - V_SWING) / (g * R_SHUNT)         # amplifier output reaches its limit
    hand_adc = (VREF / 2) / (g * R_SHUNT)                    # converter would reach 0 or 4095
    hand_a_per_count = LSB / (g * R_SHUNT)
    # Simulation: sweep the current, read codes, turn them back into amps, see where it stops following.
    i = np.arange(0.0, 700.0, 0.005)
    code = to_code(amp_static(i, g))
    amps = (code + 0.5 - 2**BITS / 2) * hand_a_per_count
    follows = np.abs(amps - i) <= hand_a_per_count
    sim_sat = i[np.argmin(follows)] if not follows.all() else float("nan")
    lo, hi = np.searchsorted(i, 0.2 * hand_sat), np.searchsorted(i, 0.8 * hand_sat)
    sim_a_per_count = (i[hi] - i[lo]) / (code[hi] - code[lo])
    check(f"gain {g}: current that saturates the amplifier", hand_sat, sim_sat, 2 * hand_a_per_count, "A", absolute=True)
    check(f"gain {g}: amps per count", hand_a_per_count, sim_a_per_count, 0.005, "A")
    info(f"gain {g}: converter alone would reach its end at {hand_adc:.0f} A, so the amplifier's limit comes first; "
         f"1 A is {1 / hand_a_per_count:.1f} counts")

a_per_count = LSB / (GAIN * R_SHUNT)
offset_a = V_OFFSET / R_SHUNT
gain_lo, gain_hi = GAINS[GAIN]
gain_err = max(gain_hi / GAIN - 1, 1 - gain_lo / GAIN)
info(f"errors as amps at gain {GAIN} (hand only):")
info(f"  amplifier offset +/-{V_OFFSET * 1e3:.0f} mV / {R_SHUNT * 1e3} mOhm = +/-{offset_a:.1f} A, the same at every gain and every current")
info(f"  amplifier offset drift {V_DRIFT * 1e6:.0f} uV/C typical = {V_DRIFT / R_SHUNT * 1e3:.0f} mA per degree, {V_DRIFT / R_SHUNT * 50:.1f} A over 50 degrees")
info(f"  amplifier gain {gain_lo} to {gain_hi}: +/-{gain_err:.0%} = +/-{gain_err * I_PEAK:.1f} A at {I_PEAK:.0f} A, +/-{gain_err * 1e3:.0f} mA at 1 A")
info(f"  shunt 1 %: +/-{SHUNT_TOL * I_PEAK:.1f} A at {I_PEAK:.0f} A")
info(f"  converter: offset +/-{ADC_OFFSET_LSB:.0f} counts = +/-{ADC_OFFSET_LSB * a_per_count:.2f} A; gain +/-{ADC_GAIN_ERR:.3%} of full scale "
     f"= +/-{ADC_GAIN_ERR * 2**BITS * a_per_count:.2f} A; bend (INL) +/-{ADC_INL_LSB} counts = +/-{ADC_INL_LSB * a_per_count:.2f} A")
sat20, sat40 = (VREF / 2 - V_SWING) / (20 * R_SHUNT), (VREF / 2 - V_SWING) / (40 * R_SHUNT)
finding(f"gain 20 suits {I_PEAK:.0f} A: it reads to +/-{sat20:.0f} A, so a fault well above {I_PEAK:.0f} A is still seen. "
        f"One count is {a_per_count * 1e3:.1f} mA, so 1 A is {1 / a_per_count:.1f} counts (steps of {a_per_count:.0%} of 1 A).")
finding(f"gain 40 stops at +/-{sat40:.0f} A. Take off the +/-{offset_a:.0f} A the offset can be and {sat40 - offset_a:.0f} A is left: "
        f"{(sat40 - offset_a) / I_PEAK - 1:.0%} above {I_PEAK:.0f} A, less than the ripple found in check 3. Use it only at low current, if at all.")
finding(f"the amplifier's offset can be +/-{offset_a:.0f} A before calibration (DRV page 14). The chip calibrates itself at power-up (pages 44-45); "
        f"what is left afterwards is not given: UNVERIFIED. The firmware can measure it: while a low-side MOSFET is off its shunt carries nothing, so the reading then IS the offset.")

# ================================================================== check 2
print("2. The low-side window")
DT = 2e-9
half_count = 0.5 * LSB
step_v = GAIN * R_SHUNT * I_PEAK       # how far the amplifier output moves when 60 A arrives in the shunt
ta = tau_amp(GAIN)
t_settle = {}
for label, c in (("fast", C_FAST), ("slow", C_FAST + C_SLOW)):
    tf = R_FILT * c
    # Hand: two lags in a row. Late on, only the slower one matters:
    #   what is left = step * tf / (tf - ta) * exp(-t / tf).   Solve for half a count.
    hand = tf * math.log(step_v / half_count * tf / (tf - ta))
    t = np.arange(0, 12 * tf, DT)
    out = one_pole(one_pole(np.full_like(t, step_v), ta, DT), tf, DT)
    sim = t[np.argmax(step_v - out <= half_count)]
    check(f"{label} filter: time to within half a count, us", hand * 1e6, sim * 1e6, 0.02, "us")
    t_settle[label] = hand
info(f"amplifier alone: reaches 1 % in {T_SET_1PCT[GAIN] * 1e6:.1f} us (datasheet, typical), half a count of a {step_v:.1f} V step in "
     f"{ta * math.log(step_v / half_count) * 1e6:.1f} us; its {SLEW / 1e6:.0f} V/us slew limit would add {step_v / SLEW * 1e9:.0f} ns (not modelled)")

# The slow setting never settles inside a period. What does it read instead? A square wave, on for (1 - d) T.
tf_slow = R_FILT * (C_FAST + C_SLOW)
duty = 0.5
t_on = (1 - duty) * T_PWM
hand_share = (1 - math.exp(-t_on / tf_slow)) / (1 - math.exp(-T_PWM / tf_slow))   # repeating steady state of one lag
n = int(round(T_PWM / DT))
periods = 12
x = np.tile(np.r_[np.ones(int(round(t_on / DT))), np.zeros(n - int(round(t_on / DT)))], periods)
out = one_pole(one_pole(x, ta, DT), tf_slow, DT)
sim_share = out[(periods - 1) * n + int(round(t_on / DT)) - 1]
check("slow filter: share of the current read, 50 % duty", hand_share, sim_share, 0.02)
finding(f"the slow filter setting cannot be used for current on this board. It needs {t_settle['slow'] * 1e6:.0f} us to settle and a whole PWM period is "
        f"{T_PWM * 1e6:.0f} us. The shunt signal drops to zero every time the low-side MOSFET turns off, so at 50 % duty the slow setting reads "
        f"{hand_share:.0%} of the current ({I_CONT * (1 - hand_share):.1f} A low at {I_CONT:.0f} A), and the share changes with duty. Lesson 03's trade "
        f"(less ripple for more delay) assumed a signal that is always there. With a low-side shunt it is not.")

# The SPI clock (worked out in check 3, needed here for the time one reading takes)
F_SPI_LIMIT = 1 / (2 * (T_ISO + T_CKDO + T_ISO + T_SETUP_FPGA))
F_SPI = 8e6                 # the recommendation: the round number under the limit
t_cycle = max(CLOCKS_PER_READ / F_SPI + T_CONV, 1 / F_CYCLE_MAX)
t_need = {3: T_DEAD + t_settle["fast"] + 2 * t_cycle, 2: T_DEAD + t_settle["fast"] + t_cycle}
info(f"one reading takes {CLOCKS_PER_READ} clocks at {F_SPI / 1e6:.0f} MHz + {T_CONV * 1e9:.0f} ns conversion = {t_cycle * 1e6:.2f} us")
for k in (3, 2):
    info(f"window needed for {k} readings: {T_DEAD * 1e9:.0f} ns dead time + {t_settle['fast'] * 1e6:.2f} us settling + {k - 1} x {t_cycle * 1e6:.2f} us "
         f"= {t_need[k] * 1e6:.2f} us, so the duty cycle can be at most {1 - t_need[k] / T_PWM:.1%}")


def duties(m, theta, scheme):
    """Duty cycle (share of the period the HIGH side is on) of each phase. m = 1 is the most a sine can use."""
    v = m / math.sqrt(3) * np.cos(theta[None, :] - np.array([0, 2, 4])[:, None] * math.pi / 3)  # as a share of VBUS
    if scheme == "centred":                 # space-vector: shift all three so highest and lowest sit evenly about half
        return 0.5 + v - (v.max(0) + v.min(0)) / 2
    return v - v.min(0)                     # "flat-bottom": shift all three down until the lowest is at zero


def sim_limit(scheme, readings):
    """Largest m at which, at every rotor angle, the `readings` widest low-side windows are all long enough."""
    theta = np.linspace(0, 2 * math.pi, 7201)
    lo, hi = 0.0, 1.0
    if windows_ok(hi, theta, scheme, readings):
        return 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if windows_ok(mid, theta, scheme, readings) else (lo, mid)
    return lo


def windows_ok(m, theta, scheme, readings):
    window = np.sort((1 - duties(m, theta, scheme)) * T_PWM, axis=0)   # narrowest first
    return bool((window[3 - readings] >= t_need[readings]).all())


limits = {}
for scheme, readings, formula in (
    ("centred", 3, lambda x: 1 - 2 * x),                          # highest duty is 0.5 + m / 2
    ("centred", 2, lambda x: (0.5 - x) / (math.sqrt(3) / 4)),     # second highest is at most 0.5 + 0.433 m
    ("flat-bottom", 3, lambda x: 1 - x),                          # highest duty is at most m
    ("flat-bottom", 2, lambda x: (1 - x) / (math.sqrt(3) / 2)),   # second highest is at most 0.866 m
):
    hand = min(1.0, formula(t_need[readings] / T_PWM))
    sim = sim_limit(scheme, readings)
    limits[scheme, readings] = hand
    check(f"deepest modulation, {scheme}, {readings} phases read", hand, sim, 0.005)
m3, m2 = limits["centred", 3], limits["centred", 2]
finding(f"MAIN RESULT. With ordinary (centred) PWM and all three currents read, the measurement is only good up to {m3:.0%} of the full "
        f"voltage, which is roughly {m3 * TOP_RPM:.0f} of the {TOP_RPM:.0f} RPM lesson 05 worked out. Reading two and working out the third "
        f"(the three sum to zero) reaches {m2:.0%}, roughly {m2 * TOP_RPM:.0f} RPM. Above that, at some rotor angles in every turn, "
        f"a low-side window is too short and that reading is wrong. The top {1 - m2:.0%} of the speed range has no trustworthy current measurement.")
finding(f"a possible way out, not decided: 'flat-bottom' PWM, which holds one low-side MOSFET on all the time, reaches "
        f"{limits['flat-bottom', 3]:.0%} with three readings and {limits['flat-bottom', 2]:.0%} with two. In-line sensing (decision 3's alternative) removes the limit.")
ta_ugb = GAIN / (2 * math.pi * UGB_R)
finding(f"UNVERIFIED and it matters: the datasheet's settling times are typical, with no maximum, and are listed once for the whole family. "
        f"The same page gives our part (the R version) a bandwidth of 1 MHz against 10 MHz for the others. If the amplifier behaved as "
        f"1 MHz divided by its gain of {GAIN}, it would need {ta_ugb * math.log(step_v / half_count) * 1e6:.0f} us to settle, not "
        f"{ta * math.log(step_v / half_count) * 1e6:.1f} us, and every limit above would be far lower. Measure it on the first board.")

# ================================================================== check 3
print("3. One converter, three currents")
# --- how fast can the SPI clock be? Simulate one frame, bit by bit, and see whether the FPGA reads the right word.
word = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1]


def frame_reads_correctly(f):
    half = 0.5 / f
    got = []
    for k, bit in enumerate(word):
        launch = 2 * k * half                       # FPGA makes the edge that tells the converter to put out bit k
        valid = launch + T_ISO + T_CKDO + T_ISO     # ... across the barrier, out of the converter, back across
        capture = launch + half                     # the FPGA reads on the opposite edge, half a period later
        previous = word[k - 1] if k else 1 - bit    # what is still on the wire if the new bit is late
        got.append(bit if valid <= capture - T_SETUP_FPGA else previous)
    return got == word


freqs = np.arange(1e6, 30e6, 1e3)
sim_f = max(f for f in freqs if frame_reads_correctly(f))
check("fastest SPI clock, read on the opposite edge, MHz", F_SPI_LIMIT / 1e6, sim_f / 1e6, 0.002, "MHz")
info(f"the round trip is {T_ISO * 1e9} + {T_CKDO * 1e9:.0f} + {T_ISO * 1e9} ns = {(2 * T_ISO + T_CKDO) * 1e9:.0f} ns, plus {T_SETUP_FPGA * 1e9:.0f} ns assumed for the FPGA; "
     f"it must fit in half a clock period. The converter alone allows {F_SCLK_ADC / 1e6:.0f} MHz.")
finding(f"SPI clock: at most {F_SPI_LIMIT / 1e6:.1f} MHz if the FPGA reads on the opposite clock edge; use {F_SPI / 1e6:.0f} MHz. Three readings then span "
        f"{2 * t_cycle * 1e6:.1f} us first to last. An FPGA can read later than the opposite edge (it knows the delay is 28 to 53 ns), which would allow "
        f"a faster clock. Not worked out here.")

# --- the converter's sampling capacitor against our filter
t_acq = (CLOCKS_PER_READ - CLOCKS_BEFORE_MUX) / F_SPI
dv = GAIN * R_SHUNT * 1.5 * I_PEAK                 # two phases at +60 A and -30 A are 90 A apart
c_tot = C_FAST + C_SH
hand_kick = dv * C_SH / c_tot
hand_left = hand_kick * math.exp(-t_acq / (R_FILT * c_tot))
# Simulation: source - 1 kOhm - filter capacitor - 150 ohm - sampling capacitor, stepped in 10 ps steps.
dts = 10e-12
v_c, v_sh = dv, 0.0                                # measured from the old input's voltage: the new one is dv away
for _ in range(int(round(t_acq / dts))):
    i_r, i_sw = (dv - v_c) / R_FILT, (v_c - v_sh) / R_SW
    v_c += (i_r - i_sw) / C_FAST * dts
    v_sh += i_sw / C_SH * dts
check("sampling capacitor: error left after one frame, mV", hand_left * 1e3, (dv - v_sh) * 1e3, 0.02, "mV")
info(f"connecting the {C_SH * 1e12:.0f} pF sampling capacitor pulls the {C_FAST * 1e9:.0f} nF filter capacitor {hand_kick * 1e3:.1f} mV "
     f"({hand_kick / LSB:.0f} counts) towards the last input's voltage; it refills through 1 kOhm with a 1 us time constant, "
     f"and the frame leaves {t_acq * 1e9:.0f} ns (the converter's own minimum is {T_ACQ_MIN * 1e9:.0f} ns)")
t_kick = R_FILT * c_tot * math.log(hand_kick / half_count)
finding(f"the 1 nF filter capacitor is too small to feed the converter's sampling capacitor at this speed. Changing input between two currents "
        f"90 A apart leaves an error of {hand_left / LSB:.1f} counts = {hand_left / LSB * a_per_count:.2f} A, IF the sampling capacitor still holds the last "
        f"input's voltage (the datasheet does not say: UNVERIFIED, this is the worst case). Half a count needs {t_kick * 1e6:.1f} us per reading, or a "
        f"capacitor of about {C_SH * dv / half_count * 1e9:.0f} nF with a smaller resistor (whether the amplifier can drive that is not in its datasheet). "
        f"The datasheet gives no figure for source resistance; with no capacitor at all, the minimum {T_ACQ_MIN * 1e9:.0f} ns acquisition allows about "
        f"{T_ACQ_MIN / (C_SH * math.log(2 ** (BITS + 1))) - R_SW:.0f} ohms.")

# --- readings taken one after another, on a current that is ramping
RPM = 6000.0
w_e = RPM * 2 * math.pi / 60 * POLE_PAIRS
v_d, v_q = -w_e * L_M * I_CONT, R_M * I_CONT + w_e * FLUX      # lesson 05's equations, steady, i_d = 0, i_q = 30 A
m_op = math.hypot(v_d, v_q) / (VBUS / math.sqrt(3))
DTW = 5e-9
NPER, P = 4, 2                                                 # simulate 4 periods, measure in the third
tw = np.arange(int(round(NPER * T_PWM / DTW))) * DTW
t_c = (P + 0.5) * T_PWM                                         # centre of the low-side windows of period P
tau_f = R_FILT * C_FAST


def dq_to_abc(d, q, theta):
    """motor.dq_to_abc for a whole array of angles at once (that one takes a single angle)."""
    c, s = np.cos(theta), np.sin(theta)
    return np.array(motor.inverse_clarke(d * c - q * s, d * s + q * c))


assert np.allclose(dq_to_abc(1.0, 2.0, np.array([0.7])).ravel(), motor.dq_to_abc(1.0, 2.0, 0.7))


def run_waveform(theta_c):
    """Switch the three half-bridges for a few periods, into the motor, and pass each shunt's signal down the chain.

    theta_c is the electrical angle at t_c. Returns everything the checks and the picture need.
    """
    theta = theta_c + w_e * (tw - t_c)
    period = np.minimum((tw / T_PWM).astype(int), NPER - 1)
    theta_mid = theta_c + w_e * ((np.arange(NPER) + 0.5) * T_PWM - t_c)
    v_ref = np.array([motor.dq_to_abc(v_d, v_q, th) for th in theta_mid]).T / VBUS       # 3 x NPER, share of VBUS
    d = 0.5 + v_ref - (v_ref.max(0) + v_ref.min(0)) / 2                                  # centred PWM
    carrier = 1 - np.abs(2 * (tw / T_PWM - period) - 1)      # 0 at the ends of a period, 1 in the middle
    high = d[:, period] > carrier                            # high side on at the ends, low side on in the middle
    v_pole = VBUS * high
    v_wind = v_pole - v_pole.mean(0)                         # the motor's neutral floats at the average of the three
    emf = dq_to_abc(0.0, w_e * FLUX, theta)
    i0 = np.array(motor.dq_to_abc(0.0, I_CONT, theta[0]))
    a = math.exp(-R_M * DTW / L_M)
    i = np.array([lfilter([(1 - a) / R_M], [1, -a], v_wind[k] - emf[k], zi=[a * i0[k]])[0] for k in range(3)])
    shunt = np.where(high, 0.0, -i)                          # current from MOSFET to ground: the phase current, reversed
    dev = np.array([one_pole(one_pole(GAIN * R_SHUNT * shunt[k], ta, DTW), tau_f, DTW) for k in range(3)])
    return dict(theta=theta, d=d[:, P], i=i, shunt=shunt, v_adc=VREF / 2 + dev, emf=emf, high=high)


def read_three(w):
    """Read the three currents the way the firmware would: narrowest window first, as soon as it has settled."""
    order = np.argsort(-w["d"])                              # highest duty = narrowest low-side window, first
    opens = P * T_PWM + w["d"] * T_PWM / 2
    t1 = opens[order[0]] + T_DEAD + t_settle["fast"]
    times, hand, sim = {}, {}, {}
    i_fund = motor.dq_to_abc(0.0, I_CONT, w["theta"][int(round(t_c / DTW))])
    for j, k in enumerate(order):
        ts = t1 + j * t_cycle
        n_s, n_c = int(round(ts / DTW)), int(round(t_c / DTW))
        measured = -(to_code(w["v_adc"][k, n_s]) + 0.5 - 2**BITS / 2) * a_per_count
        sim[k] = measured - w["i"][k, n_c]
        # Hand: with all three low sides on, each winding has only its own back-EMF and resistance across it:
        #   L di/dt = -(emf + R i).  The reading is the current (ts - tc) later, seen (ta + tau_f) late.
        slope = -(w["emf"][k, n_c] + R_M * i_fund[k]) / L_M
        hand[k] = slope * (ts - t_c - ta - tau_f)
        times[k] = ts
    fits = max(times.values()) <= (P + 1) * T_PWM - w["d"].max() * T_PWM / 2
    return order, times, hand, sim, fits


theta_peak = max(np.linspace(0, 2 * math.pi, 3601), key=lambda th: motor.dq_to_abc(0.0, I_CONT, th)[0])
cases = {}
for label, th in (("phase A at its peak", theta_peak), ("30 degrees later", theta_peak + math.pi / 6)):
    w = run_waveform(th)
    order, times, hand, sim, fits = read_three(w)
    cases[label] = (w, order, times, hand, sim)
    worst = max(range(3), key=lambda k: abs(hand[k]))
    # Tolerance 0.2 A: one count of rounding (0.08 A), up to half a count of settling left over (0.04 A), and the
    # ramp itself bending slightly as the rotor turns. In amps, because the error is near zero for the first reading.
    check(f"error of the worst reading, {label}, A", hand[worst], sim[worst], 0.2, "A", absolute=True)
    for k in order:
        info(f"phase {'ABC'[k]}: true {w['i'][k, int(round(t_c / DTW))]:7.2f} A at the centre, read {(times[k] - t_c) * 1e6:5.2f} us after it, "
             f"error hand {hand[k]:6.2f} A, sim {sim[k]:6.2f} A")
    if not fits:
        info("the three readings did NOT fit in the narrowest window here")
w0 = cases["phase A at its peak"][0]
n_c = int(round(t_c / DTW))
ripple = np.ptp(w0["i"][0, P * int(round(T_PWM / DTW)):(P + 1) * int(round(T_PWM / DTW))])
slope_peak = (w_e * FLUX + R_M * I_CONT) / L_M
worst_all = max(abs(v) for c in cases.values() for v in c[3].values())
info(f"at {RPM:.0f} RPM and {I_CONT:.0f} A the modulation depth is {m_op:.2f}; phase A swings {ripple:.1f} A peak to peak inside one period")
info(f"steepest ramp, hand: ({w_e * FLUX:.1f} V back-EMF + {R_M * I_CONT:.2f} V) / {L_M * 1e6:.0f} uH = {slope_peak / 1e6:.2f} A/us")
finding(f"this motor's {L_M * 1e6:.0f} uH is small, so its current ramps fast: {slope_peak / 1e6:.2f} A per microsecond at {RPM:.0f} RPM, a swing of {ripple:.0f} A "
        f"inside each PWM period at {I_CONT:.0f} A. A reading taken 1 us from the centre of the window is already {slope_peak / 1e6:.1f} A off. In the cases "
        f"simulated the worst reading is {worst_all:.1f} A off at {I_CONT:.0f} A ({worst_all / I_CONT:.0%}). Most of that is not the converter taking turns "
        f"({t_cycle * 1e6:.1f} us apart = {slope_peak * t_cycle:.1f} A); it is having to wait {t_settle['fast'] * 1e6:.1f} us for settling, which pushes "
        f"every reading past the centre. The error is predictable (the hand figure gives it), so firmware could correct it, but only by knowing the speed and the motor.")
finding(f"{I_PEAK:.0f} A peak plus half of a {ripple:.0f} A swing is {I_PEAK + ripple / 2:.0f} A at the top of the ramp. Gain 20 reads to {sat20:.0f} A. Gain 40 reads to {sat40:.0f} A, which an offset of {offset_a:.0f} A would use up.")

# ================================================================== check 4
print("4. Kelvin connection")
r_sheet = RHO_CU / T_CU
hand_r = r_sheet * L_PICKUP / W_PATH
hand_err_a = I_PEAK * hand_r / R_SHUNT
# Simulation: a sheet of copper as a grid of nodes, 60 A in at one end and out at the other, solved for voltage.
nx, ny, h = 51, 35, 0.2e-3                 # 10 mm long, 6.8 mm wide, 0.2 mm squares
g = 1 / r_sheet                            # conductance between neighbouring nodes of a square grid, full-width cells
idx = np.arange(nx * ny).reshape(ny, nx)
A = np.zeros((nx * ny, nx * ny))
b = np.zeros(nx * ny)
for (y0, x0), (y1, x1) in [((y, x), (y, x + 1)) for y in range(ny) for x in range(nx - 1)] + [((y, x), (y + 1, x)) for y in range(ny - 1) for x in range(nx)]:
    edge = 0.5 if (y0 == y1 and y0 in (0, ny - 1)) else 1.0     # links along the two long edges carry half a cell's width
    p, q = idx[y0, x0], idx[y1, x1]
    A[p, p] += g * edge; A[q, q] += g * edge; A[p, q] -= g * edge; A[q, p] -= g * edge
share = np.r_[0.5, np.ones(ny - 2), 0.5] / (ny - 1)             # current spread evenly across the width
b[idx[:, 0]] += I_PEAK * share
b[idx[:, -1]] -= I_PEAK * share
A[idx[0, -1], :] = 0; A[idx[0, -1], idx[0, -1]] = 1; b[idx[0, -1]] = 0    # one node held at zero volts
volts = np.linalg.solve(A, b).reshape(ny, nx)
mid = nx // 2
steps = int(round(L_PICKUP / h))
sim_drop = volts[ny // 2, mid] - volts[ny // 2, mid + steps]
assert abs((ny - 1) * h - W_PATH) < 1e-9
check(f"voltage along 1 mm of copper at {I_PEAK:.0f} A, mV", I_PEAK * hand_r * 1e3, sim_drop * 1e3, 0.001, "mV")
check("read as extra current, A", hand_err_a, sim_drop / R_SHUNT, 0.001, "A")
info(f"35 um copper: {RHO_CU:.3g} ohm m / 35 um = {r_sheet * 1e3:.3f} mOhm per square; 1 mm of a {W_PATH * 1e3:.1f} mm wide path = {hand_r * 1e3:.4f} mOhm, "
     f"{hand_r / R_SHUNT:.0%} of the shunt")
finding(f"1 mm of power copper inside the sense loop adds {hand_r / R_SHUNT:.0%} to every reading: {hand_err_a:.1f} A at {I_PEAK:.0f} A. Copper also gains about "
        f"0.4 % resistance per degree (textbook figure, no reference), so the error moves with temperature and cannot be calibrated out once.")
finding("in circuit.py the amplifiers' negative inputs (SNA, SNB, SNC) are tied to the net GND, and the positive inputs share the net SP_x with the "
        "MOSFET's source current. Nothing in the netlist forces the sense tracks to leave from the shunt's own pads. The datasheet log already lists "
        "this as 'not done'. Each amplifier needs its own pair of tracks from the inner edges of its shunt's pads (a 'Kelvin connection'), and a layout "
        "check that proves it. Where the tracks join today was not inspected in this lesson: UNVERIFIED.")

# ================================================================== picture
w, order, times, hand, sim = cases["phase A at its peak"]
us = (tw - t_c) * 1e6
view = (us > -40) & (us < 40)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True)
for k, colour in enumerate(("tab:red", "tab:green", "tab:blue")):
    ax1.plot(us[view], w["i"][k, view], c=colour, label=f"phase {'ABC'[k]}")
ax1.axvline(0, ls=":", c="gray")
ax1.set(ylabel="motor current (A)", title=f"What the motor does: {I_CONT:.0f} A at {RPM:.0f} RPM, 20 kHz. The current is never still.")
ax1.legend(loc="upper right", ncol=3)
k = 0
slow = VREF / 2 + one_pole(one_pole(GAIN * R_SHUNT * w["shunt"][k], ta, DTW), tf_slow, DTW)
to_amps = lambda v: -(v - VREF / 2) / (GAIN * R_SHUNT)
ax2.plot(us[view], w["i"][k, view], c="lightgray", lw=3, label="phase A, true")
ax2.plot(us[view], -w["shunt"][k, view], c="black", lw=0.8, label="what the shunt carries")
ax2.plot(us[view], to_amps(w["v_adc"][k, view]), c="tab:red", label="at the converter, fast filter")
ax2.plot(us[view], to_amps(slow[view]), c="tab:orange", ls="--", label="at the converter, slow filter")
ts = times[k]
ax2.plot([(ts - t_c) * 1e6], [to_amps(w["v_adc"][k, int(round(ts / DTW))])], "o", c="tab:red", ms=8, label="the reading")
ax2.plot([0], [w["i"][k, n_c]], "x", c="black", ms=9, mew=2, label="the value wanted (centre of the window)")
ax2.axvline(0, ls=":", c="gray")
ax2.set(xlabel="time from the centre of the low-side window (us)", ylabel="current (A)",
        title="What the board sees of phase A: nothing while its low-side MOSFET is off, then it has to settle")
ax2.legend(loc="lower right", fontsize="small", ncol=2)
fig.tight_layout()
fig.savefig(HERE / "current_sensing.png", dpi=100)

print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
