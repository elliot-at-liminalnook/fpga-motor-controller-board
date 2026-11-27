#!/usr/bin/env python3
"""Run lesson 11: measuring the motor current in the motor wire ("in-line").

The owner decided on 2026-11-27 to move each 0.5 milliohm shunt from under
the low-side MOSFET (lesson 10) into the wire between the half-bridge's
switch node and the motor terminal. Each shunt gets its own amplifier, a TI
INA240A1 (gain 20) powered from the channel's +3.3 V, with its output set to
half the supply. The output goes through the existing 1 kOhm / 1 nF filter
into the ADS7038 converter, whose reference is the same 3.3 V. The gate
driver's own amplifiers are no longer used.

Each check works a number out by hand (a formula, beside it), then gets the
same number from a simulation, and fails if the two differ by more than the
tolerance printed on the line. FINDING lines say what the numbers mean for
the board. They do not change the exit code.

Where every figure comes from is beside it. Documents:
  INA   TI SBOS662C  (INA240), revised December 2021
  ADC   TI SBAS979C  (ADS7038), revised September 2024
  FET   TI SLPS414B  (CSD19532Q5B, the channel's MOSFET), revised May 2017
  L10   ../10_current_sensing/run.py: the board, motor and speed figures are
        read from that file's text (not imported, so lesson 10 is not run)
  L05   ../05_motor_plant/motor.py: the motor (as lesson 10 does)
"""
import ast
import math
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import fftconvolve, lfilter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "05_motor_plant"))
import motor  # noqa: E402  (lesson 05: the motor's figures)


def lesson10_figures():
    """Every top-level `NAME = literal` line of lesson 10's run.py, without running it."""
    tree = ast.parse((HERE.parent / "10_current_sensing" / "run.py").read_text())
    found = {}
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1):
            continue
        try:
            value = ast.literal_eval(node.value)
        except (ValueError, TypeError, SyntaxError):
            continue
        target = node.targets[0]
        if isinstance(target, ast.Name):
            found[target.id] = value
        elif isinstance(target, ast.Tuple) and isinstance(value, tuple):
            for name, v in zip(target.elts, value):
                found[name.id] = v
    return found


L10 = lesson10_figures()

# ------------------------------------------------------------------ figures
# The board, as lesson 10 has it (board/channel/circuit.py)
R_SHUNT = L10["R_SHUNT"]        # 0.5 mOhm, Bourns CSS2H-2512R-L500F
SHUNT_TOL = L10["SHUNT_TOL"]    # 1 %
VS = L10["VREF"]                # 3.3 V: now both the INA240's supply and the ADS7038's AVDD
R_FILT, C_FAST, C_SLOW = L10["R_FILT"], L10["C_FAST"], L10["C_SLOW"]
VBUS = L10["VBUS"]              # 50.4 V, 12 cells full
F_PWM = L10["F_PWM"]            # 20 kHz
T_PWM = 1 / F_PWM
I_CONT, I_PEAK = L10["I_CONT"], L10["I_PEAK"]   # 30 A, 60 A phase current amplitude
TOP_RPM = L10["TOP_RPM"]        # 13 445 RPM at full modulation depth (lesson 05)
F_SPI, CLOCKS_PER_READ, T_CONV = L10["F_SPI"], L10["CLOCKS_PER_READ"], L10["T_CONV"]
T_READ = CLOCKS_PER_READ / F_SPI + T_CONV        # 2.1 us per reading (lesson 10, section 3)

# The motor (lesson 05)
L_M = motor.D5065["inductance_h"]
POLE_PAIRS = motor.D5065["pole_pairs"]
W_TOP = TOP_RPM * 2 * math.pi / 60 * POLE_PAIRS  # electrical rad/s at top speed

# The amplifier, INA240A1. INA page 5 (7.5 Electrical Characteristics, at VS = 5 V unless noted)
GAIN = 20.0                     # V/V, INA240A1
GAIN_ERR = 0.20e-2              # maximum, for GND + 50 mV <= VOUT <= VS - 200 mV
V_OS = 25e-6                    # input offset, maximum (5 uV typical)
V_DRIFT = 250e-9                # offset drift, maximum, volts per degree C
CMRR_DC_DB = 120.0              # minimum, VCM -4 V to 80 V, -40 to 125 C
VCM_TEST = 12.0                 # the common-mode voltage the table is taken at
REF_DIV = 0.1e-2                # reference divider accuracy, maximum: VOUT = |VREF1 - VREF2| / 2 at zero input
E_N = 40e-9                     # input-referred noise density, typical, V per root Hz
BW = 400e3                      # -3 dB bandwidth, all gains, typical (no minimum is given)
SLEW = 2e6                      # slew rate, typical, V/s
T_SET_A1 = 9.6e-6               # settling to 0.5 % of final value, INA240A1, typical
LIN_LO, LIN_HI = 0.050, 0.200   # the gain-error test range: GND + 50 mV to VS - 200 mV
# INA page 4 (7.1 Absolute Maximum Ratings and 7.3 Recommended Operating Conditions)
VCM_REC = (-4.0, 80.0)          # recommended common-mode range
VCM_ABS = (-6.0, 90.0)          # absolute maximum
VS_RANGE = (2.7, 5.5)           # recommended supply
# Mid-supply output: REF1 to GND, REF2 to VS. INA page 14, section 8.4.3.2, figure 8-6.

# The step response, INA page 9, figure 7-20, READ BY EYE from a 300 dpi render. The part in that
# figure is a gain-200 one (10 mV in gives 2 V out), not ours. It reaches about 92 % of the step at once,
# then creeps the last 8 % over several microseconds. Used only for the sensitivity check in section 4.
TAIL_SHARE = 0.08
TAU_TAIL = T_SET_A1 / math.log(TAIL_SHARE / 0.005)   # a slow 8 % part that is within 0.5 % at 9.6 us

# The common-mode transient response, INA page 9, figures 7-21 (rising edge) and 7-22 (falling edge),
# READ BY EYE: the red trace was located column by column in a 300 dpi render and checked against the
# picture. Time after the edge (us), change of the INA240 output (V). The edge is 0 to about 80 V in
# roughly 20 to 30 ns. The figure does not say which gain the part has, or what the edge rate is.
# Resolution is about +/-0.02 V, the width of the line. The figure ends 2 us after the edge.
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
FIG_RES = 0.02                  # volts: what the figure can show
T_BLANK_AMP = T_FIG_END         # blanking at the amplifier's own output: the trace is inside its line width
                                # from about 1.6 us; the figure ends at 2.0 us, so 2 us is the cautious reading

# The converter, ADS7038. ADC page 5 (12 bits), page 14 (AVDD is the reference), page 15 (equation 1:
# 1 LSB = VREF / 2^N), page 4 (full-scale input range 0 to AVDD). Errors, page 5 (maxima):
BITS = L10["BITS"]
ADC_OFFSET_LSB, ADC_INL_LSB, ADC_GAIN_ERR = L10["ADC_OFFSET_LSB"], L10["ADC_INL_LSB"], L10["ADC_GAIN_ERR"]
LSB = VS / 2**BITS

# The phase node's range
V_CEIL = 75.0                   # bus ceiling in use: board/questions.md item 3, board/STATUS.md (driver's recommended maximum)
V_DIODE = 1.0                   # body-diode forward voltage, maximum, at 17 A. FET page 3. At 60 A: not read.

# The shunt's rating, from board/bom.md section 1 (Bourns "CSS2H-2512 Series", REV. 01/26)
P_SHUNT_RATED = 6.0             # watts at 70 C terminal temperature

# Derived
K_V_PER_A = GAIN * R_SHUNT      # 10 mV per amp at the amplifier output
TAU_A = 1 / (2 * math.pi * BW)  # the amplifier treated as one lag at its -3 dB bandwidth
TAU_F = R_FILT * C_FAST
A_PER_COUNT = LSB / K_V_PER_A
HALF_COUNT = 0.5 * LSB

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
    print(f"  {'PASS' if passed else 'FAIL'}  {name:55s} hand {hand:9.4g}  sim {sim:9.4g} {unit:3s} diff {shown:>10s}  tol {allowed}")


def check_bound(name, bound, sim, unit=""):
    """Print one PASS/FAIL line for a simulated figure that must stay under a hand-worked upper bound."""
    global ok
    passed = abs(sim) <= bound
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {name:55s} bound {bound:8.4g}  sim {abs(sim):9.4g} {unit:3s} (must not exceed the bound)")


def info(text):
    print(f"        {text}")


def finding(text):
    print(f"FINDING {text}")


# ------------------------------------------------------------------ the chain
def to_code(v):
    """The converter: a voltage becomes a whole number from 0 to 4095."""
    return np.clip(np.floor(np.asarray(v) / LSB), 0, 2**BITS - 1)


def code_to_amps(code):
    """What the firmware does: the middle of the code's step, less mid-scale, in amps."""
    return (np.asarray(code) + 0.5 - 2**BITS / 2) * A_PER_COUNT


def one_pole(x, tau, dt, start=0.0):
    """A single lag of time constant tau, stepped exactly for an input held steady during each dt.

    The input held over the step that ends at sample n is the average of samples n-1 and n. Holding sample n
    alone would run the lag dt/2 early, which is 1 % of this chain's delay at 20 ns steps.
    """
    a = math.exp(-dt / tau)
    x = np.asarray(x, dtype=float)
    held = np.r_[x[0], 0.5 * (x[1:] + x[:-1])]
    return lfilter([1 - a], [1, -a], held, zi=[a * start])[0]


def amp_linear(i, dt, tail=False):
    """The INA240's output change (V) for a current i (A): one lag at its bandwidth, or that plus a slow 8 % part."""
    x = K_V_PER_A * np.asarray(i, dtype=float)
    if not tail:
        return one_pole(x, TAU_A, dt, x[0])
    return (1 - TAIL_SHARE) * one_pole(x, TAU_A, dt, x[0]) + TAIL_SHARE * one_pole(x, TAU_TAIL, dt, x[0])


def amp_slewing(i, dt):
    """One lag at the bandwidth, whose output may not move faster than the slew rate. Stepped one dt at a time."""
    x = K_V_PER_A * np.asarray(i, dtype=float)
    y = np.empty_like(x)
    a = math.exp(-dt / TAU_A)
    y_prev = x[0]
    for n, xn in enumerate(x):
        step = (1 - a) * (xn - y_prev)
        y_prev += max(-SLEW * dt, min(SLEW * dt, step))
        y[n] = y_prev
    return y


def chain(i, dt, dist=None, tail=False):
    """Current in the wire -> the voltage at the converter pin. dist is an extra amplifier output change (V)."""
    v = VS / 2 + amp_linear(i, dt, tail)
    if dist is not None:
        v = v + dist
    v = np.clip(v, LIN_LO, VS - LIN_HI)
    return one_pole(v, TAU_F, dt, v[0])


# ================================================================== check 1
print("1. Full scale: how much current the chain can show")
hand_pos = (VS - LIN_HI - VS / 2) / K_V_PER_A
hand_neg = (VS / 2 - LIN_LO) / K_V_PER_A
i_sweep = np.arange(-250.0, 250.0, 0.002)
v_static = np.clip(VS / 2 + K_V_PER_A * i_sweep, LIN_LO, VS - LIN_HI)
read = code_to_amps(to_code(v_static))
follows = np.abs(read - i_sweep) <= A_PER_COUNT
inside = i_sweep[follows]
check("largest positive current, A", hand_pos, inside.max(), 2 * A_PER_COUNT, "A", absolute=True)
check("largest negative current, A", -hand_neg, inside.min(), 2 * A_PER_COUNT, "A", absolute=True)
info(f"output = {VS / 2:.2f} V + {GAIN:.0f} x {R_SHUNT * 1e3:.1f} mOhm x I = {VS / 2:.2f} V + {K_V_PER_A * 1e3:.0f} mV per amp")
info(f"the datasheet holds its gain error over GND + {LIN_LO * 1e3:.0f} mV to VS - {LIN_HI * 1e3:.0f} mV "
     f"= {LIN_LO:.2f} V to {VS - LIN_HI:.2f} V (INA page 5, given at VS = 5 V; the limits are stated relative to the rails)")
info(f"the converter alone would reach its ends at +/-{VS / 2 / K_V_PER_A:.0f} A, so the amplifier's limits come first")
finding(f"the chain reads from -{hand_neg:.0f} A to +{hand_pos:.0f} A. 60 A peak sits at {VS / 2 + K_V_PER_A * I_PEAK:.2f} V, "
        f"leaving {hand_pos - I_PEAK:.0f} A of room above it on the short side: an overcurrent threshold at, say, 100 A is still "
        f"inside the linear range. Ripple on top of 60 A is worked out in check 4.")

# ================================================================== check 2
print("2. Resolution, offset, noise and gain error")
lo, hi = np.searchsorted(i_sweep, -50.0), np.searchsorted(i_sweep, 50.0)
code = to_code(np.clip(VS / 2 + K_V_PER_A * i_sweep, LIN_LO, VS - LIN_HI))
sim_a_per_count = (i_sweep[hi] - i_sweep[lo]) / (code[hi] - code[lo])
check("one converter step (count), mA", A_PER_COUNT * 1e3, sim_a_per_count * 1e3, 0.005, "mA")
info(f"one count = {VS} V / 2^{BITS} = {LSB * 1e3:.3f} mV (ADC pages 14, 15); / {K_V_PER_A * 1e3:.0f} mV per amp = {A_PER_COUNT * 1e3:.1f} mA")

# Noise: white noise of density E_N through the amplifier's lag and the filter's lag.
# Two lags in a row pass white noise as if through a brick wall of width 1 / (4 (tau1 + tau2)) Hz:
# the "noise bandwidth". (For one lag alone it is 1 / (4 tau), which is pi/2 times its -3 dB frequency.)
enbw = 1 / (4 * (TAU_A + TAU_F))
hand_noise_v = E_N * math.sqrt(enbw)
dt_n = 10e-9
rng = np.random.default_rng(11)
white = rng.standard_normal(2_000_000) * E_N / math.sqrt(2 * dt_n)   # one-sided density E_N, sampled every dt_n
filtered = one_pole(one_pole(white, TAU_A, dt_n), TAU_F, dt_n)[20000:]
# Tolerance 3 %: 2 million samples hold about 7 000 independent stretches of the filtered noise (one per
# 2(tau_a + tau_f)), so the measured r.m.s. scatters by about 1 %; stepping in 10 ns adds well under 1 %.
check("noise at the converter, input-referred, uV rms", hand_noise_v * 1e6, np.std(filtered) * 1e6, 0.03, "uV")
noise_a = hand_noise_v / R_SHUNT
info(f"noise bandwidth = 1 / (4 x ({TAU_A * 1e6:.3f} + {TAU_F * 1e6:.3f}) us) = {enbw / 1e3:.0f} kHz; "
     f"{E_N * 1e9:.0f} nV/rtHz x sqrt({enbw / 1e3:.0f} kHz) = {hand_noise_v * 1e6:.1f} uV = {noise_a * 1e3:.0f} mA rms "
     f"= {noise_a / A_PER_COUNT:.2f} counts (typical density, INA page 5)")

offset_a = V_OS / R_SHUNT
drift_a = V_DRIFT / R_SHUNT
cm_a = (V_CEIL - VCM_TEST) / 10 ** (CMRR_DC_DB / 20) / R_SHUNT
ref_a = REF_DIV * VS / 2 / K_V_PER_A
info("errors in amps (hand only), maxima unless marked:")
info(f"  INA240 offset {V_OS * 1e6:.0f} uV / {R_SHUNT * 1e3} mOhm = {offset_a * 1e3:.0f} mA   (lesson 10's amplifier: 6 A)")
info(f"  INA240 offset drift {V_DRIFT * 1e9:.0f} nV/C = {drift_a * 1e3:.1f} mA per degree, {drift_a * 50 * 1e3:.0f} mA over 50 degrees")
info(f"  INA240 gain error {GAIN_ERR:.1%}: {GAIN_ERR * I_PEAK:.2f} A at {I_PEAK:.0f} A")
info(f"  common mode at a steady {V_CEIL:.0f} V instead of the {VCM_TEST:.0f} V the table uses, CMRR {CMRR_DC_DB:.0f} dB: "
     f"{(V_CEIL - VCM_TEST) / 10 ** (CMRR_DC_DB / 20) * 1e6:.0f} uV = {cm_a * 1e3:.0f} mA")
info(f"  mid-supply divider {REF_DIV:.1%} of {VS / 2:.2f} V = {REF_DIV * VS / 2 * 1e3:.2f} mV at the output = {ref_a * 1e3:.0f} mA")
info(f"  shunt {SHUNT_TOL:.0%}: {SHUNT_TOL * I_PEAK:.1f} A at {I_PEAK:.0f} A  (the largest single error at full current)")
info(f"  converter: offset {ADC_OFFSET_LSB:.0f} counts = {ADC_OFFSET_LSB * A_PER_COUNT:.2f} A, gain {ADC_GAIN_ERR:.3%} of full scale = "
     f"{ADC_GAIN_ERR * 2**BITS * A_PER_COUNT:.2f} A, bend (INL) {ADC_INL_LSB} counts = {ADC_INL_LSB * A_PER_COUNT:.2f} A (ADC page 5)")
finding(f"one count is {A_PER_COUNT * 1e3:.1f} mA, the same as lesson 10 at gain 20. The amplifier's offset is now at most "
        f"{offset_a * 1e3:.0f} mA instead of 6 A, so the converter's own offset ({ADC_OFFSET_LSB * A_PER_COUNT:.2f} A) is the larger one. "
        f"Noise is about {noise_a * 1e3:.0f} mA rms, under half a count. At full current the shunt's 1 % dominates.")
finding("the amplifier's output centre and the converter's full scale both come from the same 3.3 V, so a supply that is a little "
        "high or low moves both together and zero current still reads mid-scale (INA page 14 calls this ratiometric).")

# ================================================================== check 3
print("3. Common mode: the voltage both shunt pins sit at")
lo_m, hi_m = -V_DIODE - VCM_REC[0], VCM_REC[1] - V_CEIL
info(f"the phase node runs from about -{V_DIODE:.0f} V (body diode, FET page 3, at 17 A) to the bus, at most {V_CEIL:.0f} V (board/questions.md item 3)")
info(f"recommended {VCM_REC[0]:.0f} to {VCM_REC[1]:.0f} V, absolute {VCM_ABS[0]:.0f} to {VCM_ABS[1]:.0f} V (INA page 4)")
finding(f"margin to the RECOMMENDED range: {hi_m:.0f} V above the {V_CEIL:.0f} V ceiling and {lo_m:.0f} V below the diode. "
        f"To the ABSOLUTE limit: {VCM_ABS[1] - V_CEIL:.0f} V and {-V_DIODE - VCM_ABS[0]:.0f} V. At the normal full battery ({VBUS} V) "
        f"there is {VCM_REC[1] - VBUS:.0f} V. Ringing of the phase node above the bus or below ground is NOT modelled; it eats into "
        f"the {hi_m:.0f} V, and lesson 08's edges are fast. This is the thinnest margin in the in-line design.")

# ================================================================== check 4
print("4. The main result: a reading at every duty cycle")
DT = 20e-9
N_PER = int(round(T_PWM / DT))
f_top = W_TOP / (2 * math.pi)

# --- 4a. Delay at top speed: a pure sine through the chain, read once per period at the centre.
D_LIN = TAU_A + TAU_F
D_TAIL = (1 - TAIL_SHARE) * TAU_A + TAIL_SHARE * TAU_TAIL + TAU_F
hand_lag = math.degrees(math.atan(W_TOP * TAU_A) + math.atan(W_TOP * TAU_F))
hand_lag_tail = math.degrees(math.atan(W_TOP * D_TAIL))   # small angles: the lags add up as delays


def fitted_lag(tail):
    n_per, skip = 160, 20
    t = np.arange(n_per * N_PER) * DT
    i = I_PEAK * np.sin(W_TOP * t)
    v = chain(i, DT, tail=tail)
    ns = np.arange(skip, n_per) * N_PER + N_PER // 2
    amps = code_to_amps(to_code(v[ns]))
    ts = t[ns]
    a, b = np.linalg.lstsq(np.c_[np.sin(W_TOP * ts), np.cos(W_TOP * ts)], amps, rcond=None)[0]
    return math.degrees(-math.atan2(b, a)), math.hypot(a, b)


sim_lag, sim_amp = fitted_lag(False)
check(f"phase lag at top speed ({f_top:.0f} Hz), one-lag amplifier, deg", hand_lag, sim_lag, 0.02, "deg")
sim_lag_tail, _ = fitted_lag(True)
check("phase lag at top speed, amplifier with a slow 8 % part, deg", hand_lag_tail, sim_lag_tail, 0.02, "deg")
info(f"hand: atan(w tau_amp) + atan(w tau_filter) with w = {W_TOP:.0f} rad/s, tau_amp = 1 / (2 pi {BW / 1e3:.0f} kHz) = "
     f"{TAU_A * 1e9:.0f} ns, tau_filter = {TAU_F * 1e6:.1f} us: a delay of {D_LIN * 1e6:.2f} us, {hand_lag:.2f} degrees. "
     f"The amplitude read is {sim_amp:.2f} A of {I_PEAK:.0f} A.")
info(f"with the slow part (8 % with tau {TAU_TAIL * 1e6:.2f} us, built from the 9.6 us settling time and figure 7-20 read by eye): "
     f"delay {D_TAIL * 1e6:.2f} us, {hand_lag_tail:.2f} degrees")

# --- the slew rate, on a step that is big enough to meet it
step_a = 100.0
dts = 1e-9
ts_ = np.arange(int(3e-6 / dts)) * dts
y = amp_slewing(np.where(ts_ >= 0.1e-6, step_a, 0.0), dts)
step_v = K_V_PER_A * step_a
sim_t90 = ts_[np.argmax(y >= 0.9 * step_v)] - 0.1e-6
v_knee = SLEW * TAU_A                    # the lag asks for less than the slew rate once this much is left
hand_t90 = (step_v - v_knee) / SLEW + TAU_A * math.log(v_knee / (0.1 * step_v)) if step_v > v_knee else TAU_A * math.log(10)
check(f"a {step_a:.0f} A step: amplifier output to 90 %, ns", hand_t90 * 1e9, sim_t90 * 1e9, 0.02, "ns")
info(f"the lag would start at {step_v / TAU_A / 1e6:.1f} V/us; the slew limit is {SLEW / 1e6:.0f} V/us, so it slews until "
     f"{v_knee:.2f} V is left, then follows the lag. Steps under {v_knee / K_V_PER_A:.0f} A never meet the slew limit.")


# --- 4b. Three phases switching, sine plus ripple, at every depth of modulation
def waveform(m, n_periods, theta0, i_amp, with_cm=False, tail=False):
    """Centred PWM at modulation depth m, speed m x top speed. Returns the phase currents and what the converter sees.

    The current is a sine of amplitude i_amp, in step with the voltage (an assumption: the angle between them
    does not change the ripple's shape), plus the ripple the PWM makes in the motor's inductance.
    """
    w = m * W_TOP
    n = n_periods * N_PER
    t = np.arange(n) * DT
    period = np.repeat(np.arange(n_periods), N_PER)
    theta_mid = theta0 + w * (np.arange(n_periods) + 0.5) * T_PWM
    v = m / math.sqrt(3) * np.cos(theta_mid[None, :] - np.arange(3)[:, None] * 2 * math.pi / 3)   # share of VBUS
    d = 0.5 + v - (v.max(0) + v.min(0)) / 2                                                       # centred PWM
    carrier = 1 - np.abs(2 * (t / T_PWM - period) - 1)       # 0 at the ends of a period, 1 in the middle
    high = d[:, period] > carrier                            # high side on around the ends, low side in the middle
    v_pole = VBUS * high
    v_wind = v_pole - v_pole.mean(0)                         # the motor's neutral floats at the average of the three
    v_avg = v_wind.reshape(3, n_periods, N_PER).mean(2)      # each period's average winding voltage
    ripple = np.cumsum(v_wind - v_avg[:, period], axis=1) * DT / L_M
    ripple -= ripple.reshape(3, n_periods, N_PER).mean(2)[:, period]   # zero average over each period
    theta = theta0 + w * t
    fund = i_amp * np.cos(theta[None, :] - np.arange(3)[:, None] * 2 * math.pi / 3)
    i = fund + ripple
    dist = None
    if with_cm:
        k_rise = np.interp(np.arange(0, T_FIG_END, DT) * 1e6, *zip(*CM_RISE))
        k_fall = np.interp(np.arange(0, T_FIG_END, DT) * 1e6, *zip(*CM_FALL))
        edges = np.diff(high.astype(int), axis=1, prepend=high[:, :1].astype(int))
        dist = np.array([fftconvolve(edges[k] > 0, k_rise)[:n] + fftconvolve(edges[k] < 0, k_fall)[:n] for k in range(3)])
    v_adc = np.array([chain(i[k], DT, None if dist is None else dist[k], tail) for k in range(3)])
    rate = np.abs(np.diff(amp_linear(i[0], DT, tail))).max() / DT
    return dict(t=t, d=d, i=i, fund=fund, v_avg=v_avg, v_adc=v_adc, theta=theta, w=w, rate=rate, high=high)


def readings(wf, where):
    """Read every phase in every period (but the first two, while the filters start). where: 'centre' or 'best'.

    'centre': the middle of the period, where all three low sides are on.
    'best':   for each phase, whichever of the two centres is further from that phase's last switching edge:
              the middle of period p (edge (1 - d_p) T / 2 before it) or the start of period p, where all three
              high sides are on (edge d_(p-1) T / 2 before it). The firmware knows both duties: it set them.
    Returns reading - wanted (the sine at that moment), the hand estimate of it, and where the hand formula holds.
    """
    n_periods = wf["d"].shape[1]
    err, hand, valid, gap = [], [], [], []
    for p in range(2, n_periods):
        for k in range(3):
            gap_mid, gap_start = (1 - wf["d"][k, p]) * T_PWM / 2, wf["d"][k, p - 1] * T_PWM / 2
            use_start = where == "best" and gap_start > gap_mid
            ns = p * N_PER if use_start else p * N_PER + N_PER // 2
            pp = p - 1 if use_start else p
            gap.append(gap_start if use_start else gap_mid)
            got = code_to_amps(to_code(wf["v_adc"][k, ns]))
            err.append(got - wf["fund"][k, ns])
            # Hand: at either centre all three phases are switched the same way, so the winding has no PWM voltage
            # across it and the current runs down its own slope: -(period's average winding voltage) / L, plus the
            # sine's own slope. The chain shows it D_LIN late.
            slope = -wf["v_avg"][k, pp] / L_M - wf["w"] * I_PEAK * math.sin(wf["theta"][ns] - k * 2 * math.pi / 3)
            hand.append(-slope * D_LIN)
            # The formula needs the zero-voltage stretch around the centre to outlast the filter's memory.
            half_zero = (1 - wf["d"][:, pp].max()) * T_PWM / 2 if not use_start else wf["d"][:, pp].min() * T_PWM / 2
            valid.append(half_zero >= 5 * TAU_F)
    if where == "best":
        readings.shortest_gap = min(gap)
    return np.array(err), np.array(hand), np.array(valid)


def periods_for(m):
    """One electrical turn at speed m x top, in whole PWM periods, plus two to let the filters start."""
    return int(math.ceil(2 * math.pi / (m * W_TOP) / T_PWM)) + 2


DEPTHS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
sweep = {}
max_rate = 0.0
max_abs_i = 0.0
for m in DEPTHS:
    wf = waveform(m, periods_for(m), 0.3, I_PEAK)
    e_c, h_c, ok_c = readings(wf, "centre")
    e_b, h_b, ok_b = readings(wf, "best")
    sweep[m] = dict(err_c=e_c, hand_c=h_c, ok_c=ok_c, err_b=e_b, hand_b=h_b, ok_b=ok_b, dmax=wf["d"].max())
    max_rate = max(max_rate, wf["rate"])
    max_abs_i = max(max_abs_i, np.abs(wf["i"]).max())
    if m == 1.0:
        wf_top = wf

# Hand against simulation, wherever the formula holds. Tolerance 0.12 A: rounding to a count and reading back
# the middle of the step (up to 0.04 A), what is left of the filter's memory after 5 time constants of a
# straight stretch (under 1 % of the slope change times tau, about 0.03 A), and the sine bending over D (small).
all_ok = np.concatenate([sweep[m]["ok_c"] for m in DEPTHS])
all_e = np.concatenate([sweep[m]["err_c"] for m in DEPTHS])
all_h = np.concatenate([sweep[m]["hand_c"] for m in DEPTHS])
worst = np.argmax(np.where(all_ok, np.abs(all_e - all_h), -1))
check("centre reading error where the formula holds, worst case, A", all_h[worst], all_e[worst], 0.12, "A", absolute=True)
info(f"the formula holds for {all_ok.mean():.0%} of the {all_ok.size} readings in the sweep (all of them up to depth "
     f"{max(m for m in DEPTHS if sweep[m]['ok_c'].all()):.1f})")
# Everywhere, the error is bounded: the steepest the current can ever run is the most the winding can see,
# (2/3) VBUS from the switching plus the average, over L, plus the sine's own slope, for D_LIN.
bound = D_LIN * ((2 / 3 * VBUS + VBUS / math.sqrt(3)) / L_M + W_TOP * I_PEAK) + A_PER_COUNT
worst_any = max(np.abs(sweep[m]["err_c"]).max() for m in DEPTHS)
check_bound("centre reading error, every reading of every depth, A", bound, worst_any, "A")
check_bound("amplifier output slope, steepest in the sweep, V/us", SLEW / 1e6, max_rate / 1e6, "V/us")
info(f"the steepest ripple slope at the amplifier output is {max_rate / 1e6:.3f} V/us, against its {SLEW / 1e6:.0f} V/us slew limit")
info(f"the largest current in the sweep (60 A sine plus ripple) is {max_abs_i:.1f} A, inside the +/-{hand_pos:.0f} A range")
for m in DEPTHS:
    s = sweep[m]
    info(f"depth {m:.1f} (highest duty {s['dmax']:.0%}, {m * TOP_RPM:5.0f} RPM): worst reading error {np.abs(s['err_c']).max():.2f} A "
         f"at the centre, {np.abs(s['err_b']).max():.2f} A at the better centre; readings taken {s['err_c'].size}, missing 0")
finding(f"MAIN RESULT. Every phase is read in every PWM period at every depth up to 1.0 (duty up to {sweep[1.0]['dmax']:.0%}), "
        f"because the shunt carries the motor current whichever MOSFET is on. There is no window to wait for. Lesson 10's limit "
        f"(70 % of the voltage, about 9 500 RPM, with two readings) is gone for this reason. What is left is a delay of "
        f"{D_LIN * 1e6:.1f} us: {hand_lag:.1f} degrees at top speed, and at the centre an error of the current's slope times "
        f"{D_LIN * 1e6:.1f} us, at most {worst_any:.1f} A here with 60 A flowing. It is predictable from the duties the firmware set.")
finding(f"this assumes the common-mode disturbance below is avoided, and that all three phases are read at the same moment. With "
        f"ONE converter they are read {T_READ * 1e6:.1f} us apart (lesson 10, section 3); in-line sensing does not change that. "
        f"At the steepest the current can ever run, {T_READ * 1e6:.1f} us is up to about {(2 / 3 * VBUS + VBUS / math.sqrt(3)) / L_M * T_READ:.0f} A. "
        f"Not solved here.")

# --- 4c. The common-mode transient: how long after an edge before the converter can read
# Hand: after the disturbance ends, the filter still holds what it took in. Treat the whole disturbance as
# one short kick of its area A (V us) at its centroid t0: the filter then holds A / tau e^-(t - t0)/tau.
# It is below half a count at  t = t0 + tau ln(|A| / (tau x half a count)).
def kick(table):
    t, v = np.array(table).T * np.array([[1e-6], [1.0]])
    tt = np.linspace(0, t[-1], 4001)
    vv = np.interp(tt, t, v)
    area = np.trapezoid(vv, tt)
    t0 = np.trapezoid(vv * tt, tt) / area
    return area, t0


def hand_blank(table):
    area, t0 = kick(table)
    return t0 + TAU_F * math.log(abs(area) / (TAU_F * HALF_COUNT))


def sim_blank(table, dt=2e-9):
    t = np.arange(0, 20e-6, dt)
    dist = np.interp(t * 1e6, *zip(*table), right=0.0)
    out = one_pole(dist, TAU_F, dt)
    return t[np.nonzero(np.abs(out) > HALF_COUNT)[0][-1]]


for label, table in (("rising", CM_RISE), ("falling", CM_FALL)):
    area, t0 = kick(table)
    # Tolerance 5 %: the one-kick shortcut ignores the disturbance's spread (about 0.4 us either side of
    # its centroid); that changes the held voltage by roughly (0.4 / 1)^2 / 2 = 8 %, which is 0.08 us here.
    check(f"blanking at the converter after a {label} edge, us", hand_blank(table) * 1e6, sim_blank(table) * 1e6, 0.05, "us")
    info(f"{label} edge: disturbance area {area * 1e6 * 1e3:.0f} mV us, centroid {t0 * 1e6:.2f} us, "
         f"so the filter holds {abs(area) / TAU_F * 1e3:.0f} mV ({abs(area) / TAU_F / K_V_PER_A:.1f} A) as it ends")
# At the centre of the period (all low sides on), the edge just before is the phase node FALLING, (1 - d) T / 2 earlier.
t_b = hand_blank(CM_FALL)
hand_dlim = 1 - 2 * t_b / T_PWM


def sim_dlim():
    """Largest duty at which the centre reading is disturbed by less than half a count (falling edge before it)."""
    def disturbed(d):
        n = 3
        t = np.arange(n * N_PER) * DT
        carrier = 1 - np.abs(2 * (t / T_PWM - np.floor(t / T_PWM)) - 1)
        high = d > carrier
        edges = np.diff(high.astype(int), prepend=int(high[0]))
        k_rise = np.interp(np.arange(0, T_FIG_END, DT) * 1e6, *zip(*CM_RISE))
        k_fall = np.interp(np.arange(0, T_FIG_END, DT) * 1e6, *zip(*CM_FALL))
        dist = fftconvolve(edges > 0, k_rise)[:t.size] + fftconvolve(edges < 0, k_fall)[:t.size]
        out = one_pole(dist, TAU_F, DT)
        return abs(out[2 * N_PER + N_PER // 2]) > HALF_COUNT
    lo_d, hi_d = 0.5, 0.999
    for _ in range(30):
        mid = (lo_d + hi_d) / 2
        lo_d, hi_d = (lo_d, mid) if disturbed(mid) else (mid, hi_d)
    return lo_d


sim_d = sim_dlim()
# Tolerance 1 %: the same quantity as the blanking time above, through d = 1 - 2 t / T, plus 20 ns steps.
check("highest duty a centre reading tolerates, %", hand_dlim * 100, sim_d * 100, 0.01, "%")
m3, m2 = 2 * hand_dlim - 1, (hand_dlim - 0.5) / (math.sqrt(3) / 4)
d_amp = 1 - 2 * T_BLANK_AMP / T_PWM
info(f"at the amplifier's own output the disturbance is inside the figure's line width (+/-{FIG_RES * 1e3:.0f} mV, "
     f"{FIG_RES / K_V_PER_A:.0f} A) from about 1.6 us and the figure ends at {T_BLANK_AMP * 1e6:.0f} us: an edge comes within "
     f"{T_BLANK_AMP * 1e6:.0f} us of the centre only above {d_amp:.0%} duty")
info(f"at the converter, through the 1 us filter, to half a count: {t_b * 1e6:.1f} us, so above {hand_dlim:.1%} duty. "
     f"With ordinary centred PWM that is depth {m3:.2f} reading all three, {m2:.2f} reading two and working out the third")

wf_cm = waveform(1.0, periods_for(1.0), 0.3, I_PEAK, with_cm=True)
e_cm_c, _, _ = readings(wf_cm, "centre")
e_cm_b, _, _ = readings(wf_cm, "best")
e_no_b = sweep[1.0]["err_b"]
gap_min = readings.shortest_gap
# Hand: the most the filter can still hold from either kind of edge, gap_min after it (the one-kick shortcut above).
left_v = max(abs(kick(tb)[0]) / TAU_F * math.exp(-(gap_min - kick(tb)[1]) / TAU_F) for tb in (CM_RISE, CM_FALL))
# Tolerance one count: the leftover can tip a reading across a step of the converter even when it is tiny.
check("better centre, depth 1.0: change the disturbance makes, A", left_v / K_V_PER_A, np.abs(e_cm_b - e_no_b).max(),
      A_PER_COUNT, "A", absolute=True)
info(f"the nearest edge before any chosen reading was {gap_min * 1e6:.1f} us earlier; what the filter still holds then: "
     f"{left_v * 1e6:.2f} uV")
info(f"at depth 1.0 with the disturbance added at every edge: worst error {np.abs(e_cm_c).max():.2f} A reading every phase "
     f"at the middle of the period, {np.abs(e_cm_b).max():.2f} A reading each at its better centre")
finding(f"the switching edge disturbs the INA240's output for about 2 us (INA page 9, figures 7-21 and 7-22, read by eye). "
        f"The 1 us filter then stretches that: to get within half a count the converter must read {t_b * 1e6:.1f} us after an "
        f"edge. Reading at the middle of the period, that fails above {hand_dlim:.0%} duty, which is depth {m3:.2f} (three phases) "
        f"or {m2:.2f} (two): no better than lesson 10. The fix costs no parts: read each phase at whichever centre is further "
        f"from its last edge (the middle of the period, where all three low sides are on, or the start, where all three high "
        f"sides are on). Its last edge is then at least about T/4 = {T_PWM / 4 * 1e6:.1f} us earlier ({gap_min * 1e6:.1f} us in "
        f"the run at top speed, where the duty changes a lot from one period to the next), and the reading is clean at every "
        f"duty. Both centres are valid: the ripple crosses its average at each. It takes two converter frames per period "
        f"instead of one.")
finding("UNVERIFIED: the figure does not say which gain the part had or how fast its edge was (about 80 V in 20 to 30 ns, read "
        "by eye; lesson 08's chosen edge is 1.74 V/ns, slower). If the disturbance is input-referred and the figure is a gain-200 "
        "part, ours is ten times smaller. The figure ends at 2 us and cannot show less than about 20 mV. Measure it on the first board.")

# ================================================================== check 5
print("5. Shunt heat: in-line, the shunt carries the motor current all the time")
P_RATED_NOTE = "6 W at 70 C terminal temperature (board/bom.md section 1, Bourns REV. 01/26)"
for amp in (I_CONT, I_PEAK):
    hand_sine = amp ** 2 / 2 * R_SHUNT
    hand_dc = amp ** 2 * R_SHUNT
    wf = waveform(0.5, periods_for(0.5), 0.0, amp)
    n_turn = int(round(2 * math.pi / (0.5 * W_TOP) / DT))
    sim_sine = np.mean(wf["i"][0, -n_turn:] ** 2) * R_SHUNT
    ripple_rms = math.sqrt(max(np.mean(wf["i"][0, -n_turn:] ** 2) - amp ** 2 / 2, 0.0))
    # Tolerance 3 %: the simulation includes the PWM ripple, which the hand figure (a pure sine) leaves out.
    # The ripple is the same whatever the current: about 10 A peak to peak at depth 0.5, roughly a triangle,
    # so about 10 / (2 sqrt 3) = 3 A r.m.s. It adds (3 / 21.2)^2 = 2 % at 30 A and 0.5 % at 60 A.
    check(f"shunt watts, {amp:.0f} A amplitude sine, turning", hand_sine, sim_sine, 0.03, "W")
    info(f"the ripple's own r.m.s. in the simulation: {ripple_rms:.1f} A")
    info(f"{amp:.0f} A: turning {hand_sine:.2f} W ({amp / math.sqrt(2):.1f} A rms); held still with one phase at the full {amp:.0f} A, "
         f"{hand_dc:.2f} W; rating {P_RATED_NOTE}: margin {P_SHUNT_RATED / hand_dc:.1f} times on the held-still case")
finding(f"in-line the shunt heats whichever MOSFET is on, so the watts are those of the whole phase current: {I_PEAK ** 2 / 2 * R_SHUNT:.1f} W "
        f"at 60 A turning and {I_PEAK ** 2 * R_SHUNT:.1f} W held still at 60 A, against a {P_SHUNT_RATED:.0f} W rating. "
        f"Comfortable. The derating above 70 C terminal temperature was not read off the maker's curve (board/bom.md): "
        f"UNVERIFIED, and the terminal temperature itself depends on the copper, which is not modelled.")

# ================================================================== picture
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
w = wf_top
n0 = 2 * N_PER
view = slice(n0, n0 + 12 * N_PER)
us = w["t"][view] * 1e6
ax1.plot(us, w["i"][0, view], c="lightgray", lw=3, label="phase A, true (sine + ripple)")
ax1.plot(us, -(VS / 2 - w["v_adc"][0, view]) / K_V_PER_A, c="tab:red", lw=1, label="at the converter, in amps")
wf_cm_v = wf_cm["v_adc"][0, view]
ax1.plot(us, -(VS / 2 - wf_cm_v) / K_V_PER_A, c="tab:orange", lw=0.8, ls="--", label="same, with the switching-edge disturbance")
mids = np.arange(n0 + N_PER // 2, n0 + 12 * N_PER, N_PER)
starts = np.arange(n0 + N_PER, n0 + 12 * N_PER, N_PER)
ax1.plot(w["t"][mids] * 1e6, code_to_amps(to_code(w["v_adc"][0, mids])), "o", c="tab:red", ms=5, label="readings at the middle")
ax1.plot(w["t"][starts] * 1e6, code_to_amps(to_code(w["v_adc"][0, starts])), "s", c="tab:blue", ms=4, mfc="none",
         label="readings at the start")
ax1.set(xlabel="time (us)", ylabel="current (A)",
        title=f"In-line, top speed ({TOP_RPM:.0f} RPM, depth 1.0), 60 A: the shunt always carries the current")
ax1.set_ylim(-75, 125)
ax1.legend(loc="upper left", fontsize="small", ncol=2)
ms_ = np.array(DEPTHS)
ax2.plot(ms_, [np.abs(sweep[m]["err_c"]).max() for m in DEPTHS], "o-", c="tab:red", label="in-line, worst reading error, no edge disturbance")
ax2.axvspan(0.70, 1.0, color="tab:gray", alpha=0.15, label="lesson 10 (low-side): no trustworthy reading here")
ax2.axvline(m3, c="tab:orange", ls="--", label=f"in-line read at the middle only: edge disturbance from depth {m3:.2f}")
ax2.set(xlabel="modulation depth (1.0 = top speed)", ylabel="worst error (A), 60 A flowing", ylim=(0, None),
        title="Every depth has a reading. Its error is the chain's 1.4 us delay times the current's slope")
ax2.legend(loc="upper left", fontsize="small")
fig.tight_layout()
fig.savefig(HERE / "inline_current_sensing.png", dpi=100)

print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
