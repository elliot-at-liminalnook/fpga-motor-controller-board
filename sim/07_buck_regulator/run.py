#!/usr/bin/env python3
"""Run lesson 07 and compare the simulation against hand calculations.

The 3.3 V regulator inside the gate driver, with the parts chosen in
board/channel/circuit.py. Four runs: battery nearly empty (36 V) and
full (50.4 V), each at the load the board draws and at a heavy test
load. Three kinds of line are printed:

  PASS / FAIL     simulation against hand calculation. A FAIL makes this
                  script exit with an error.
  OK / FINDING    the board's values against a rule in the datasheet.
                  A FINDING is a value to change on the board. It does
                  not make the script fail: the simulation is right,
                  the board is not, and the board is fixed elsewhere.
  (no mark)       for information.

Sources. DRV = DRV8353 datasheet SLVSDY6A. LM = LM5008A datasheet
SNVS583H, which DRV page 68 names as the design procedure.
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
CIR = HERE / "buck_cot.cir"
# Since 2026-11-29 the board no longer uses this regulator: the gate driver's buck is shut down and a separate supply chain
# makes 3.3 V (board/decisions.md, 33). The lesson stands as a study of the circuit as it was, and checks its values against
# a frozen copy of the board's circuit.py from 2026-11-28 (board_circuit_2026-11-28.py beside this file), not the live one.
CIRCUIT_PY = HERE / "board_circuit_2026-11-28.py"

# ------------------------------------------------------------------
# Every value comes from the .param lines of the circuit file.
SUFFIX = {"k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12}
P = {}
for name, number, suffix in re.findall(r"^\.param\s+(\w+)\s*=\s*([-\d.e]+)([kmunp]?)\b", CIR.read_text(), re.M):
    P[name] = float(number) * SUFFIX.get(suffix, 1)

RT, L, R3, COUT, RFB2, RFB1 = P["rt"], P["lout"], P["r3"], P["cout"], P["rfb2"], P["rfb1"]
KTON, VREF, TOFFMIN, RSW = P["kton"], P["vref"], P["toffmin"], P["rsw"]
DCR, ESR = P["dcr"], P["esr"]
I_HEAVY = P["iheavy"]

VOUT = VREF * (RFB1 + RFB2) / RFB1      # DRV page 47, equation 7
SHARE = RFB1 / (RFB1 + RFB2)            # how much of the output the feedback pin sees
I_DIV = VOUT / (RFB1 + RFB2)            # the divider's own current
VIN_MIN, VIN_MAX = 36.0, 50.4           # 12 cells full is 50.4 V. 36 V (3.0 V a cell) is assumed as "nearly empty"

# Limits, all from DRV page 17 unless noted.
ILIMIT_MIN, ILIMIT_MAX = 0.41, 0.61     # current limit threshold, amps
TON_MIN = 400e-9                        # shortest allowed on-time, DRV page 49
FB_RIPPLE_MIN = 25e-3                   # "25 mV to 50 mV" at the pin, DRV page 47
I_RATED = 0.35                          # "350-mA buck regulator", DRV page 21
L_RATING = 0.75                         # "SRN8040TA-331M 330u 0.75A" in circuit.py
RCL = 1.1e6                             # in circuit.py
D_RATING_A, D_RATING_V = 1.0, 100.0     # "MBRA1H100T3G 100V 1A" in circuit.py

# ------------------------------------------------------------------
# The load: every consumer on the +3V3 net in circuit.py, in milliamps.
# (what, typical, most, where the figure comes from)
LOAD = [
    ("2 x ADS7038 converter, analog supply", 2 * 0.455, 2 * 0.550, "SBAS979C page 6, at 3 V"),
    ("2 x ADS7038 converter, digital supply", 2 * 0.560, 2 * 0.560, "SBAS979C page 6: the 5 V figure, none given for 3.3 V. Estimate, on the high side"),
    ("ISO7760F isolator, power side", 3.4, 8.5, "SLLSER1H page 15: typical at 1 Mbps, most at 10 Mbps"),
    ("2 x ISO7761F isolator, power side", 2 * 3.7, 2 * 8.6, "SLLSER1H page 15: typical at 1 Mbps, most at 10 Mbps"),
    ("DRV8353RS reference pin (VREF)", 1.5, 2.5, "SLVSDY6A page 15: given at 5 V, none for 3.3 V. Estimate"),
    ("6 x SN74LVC1G66 switch", 6 * 0.001, 6 * 0.010, "SCES323R page 7, given at 5.5 V"),
    ("2 x thermistor with 10 k pull-up", 2 * VOUT / 20e3 * 1e3, 2 * VOUT / 10e3 * 1e3, "Ohm's law. Typical assumes each thermistor is at 10 k. Estimate"),
    ("MISO pull-up, 4.7 k", 0.5 * VOUT / 4.7e3 * 1e3, VOUT / 4.7e3 * 1e3, "Ohm's law. Typical assumes the line is low half the time. Estimate"),
    ("nFAULT pull-up, 10 k", 0.0, VOUT / 10e3 * 1e3, "Ohm's law. Draws only during a fault"),
]
I_BOARD = round(sum(row[1] for row in LOAD), 1) * 1e-3
I_BOARD_MOST = sum(row[2] for row in LOAD) * 1e-3

ok = True


def line(name, sim, hand, tol, unit):
    """One simulation-against-hand line. Sets the exit code."""
    global ok
    err = abs(sim - hand) / abs(hand)
    good = err <= tol
    ok &= good
    print(f"  {'PASS' if good else 'FAIL'}  {name:34s} sim {sim:8.3f}  hand {hand:8.3f} {unit:4s} diff {err:5.1%}  (tolerance {tol:.1%})")


def rule(good, text):
    """One board-against-datasheet line. Does not set the exit code."""
    print(f"  {'OK     ' if good else 'FINDING'}  {text}")


def diode_drop(i):
    """Forward voltage of the diode model in the circuit file at current i."""
    return P["dn"] * 0.025852 * math.log(i / P["dis"] + 1) + i * P["drs"]


def on_time(vin):
    return KTON * RT / vin              # DRV page 49, equation 8


def hand_light(vin, i_load):
    """Hand figures when the inductor current falls to zero between pulses.

    Each pulse is a triangle of current: up for the on-time, down until
    it reaches zero. Then nothing happens until the load has drained the
    capacitor back to the threshold. See README.md.
    """
    ton = on_time(vin)
    ipk = (vin - VOUT) * ton / L        # first guess, no losses
    # second pass: the switch and winding drop a little; the ripple
    # resistor lifts the inductor's far end while current flows
    v_far = VOUT + ipk / 2 * R3
    ipk = (vin - v_far - ipk / 2 * (RSW + DCR)) * ton / L
    v_fall = v_far + diode_drop(ipk / 2) + ipk / 2 * DCR
    tfall = ipk * L / v_fall
    charge = ipk / 2 * (ton + tfall)    # coulombs per pulse
    i_out = i_load + I_DIV
    freq = i_out / charge
    # the capacitor is only charged while the inductor current exceeds
    # the load: the part of the triangle above the load line
    v_cap_pp = charge * (1 - i_load / ipk) ** 2 / COUT
    return {
        "on-time (ns)": ton * 1e9,
        "frequency (kHz)": freq / 1e3,
        "inductor ripple (mA)": ipk * 1e3,
        "inductor peak (mA)": ipk * 1e3,
        "feedback pin ripple (mV)": ipk * R3 * SHARE * 1e3,
        "+3V3 ripple (mV)": v_cap_pp * 1e3,
        "+3V3 average (V)": VOUT + I_DIV * R3 + v_cap_pp / 2,
    }


def hand_heavy(vin, i_load):
    """Hand figures when the inductor current never reaches zero."""
    ton = on_time(vin)
    i_out = i_load + I_DIV
    ripple = (vin - VOUT) * ton / L     # first guess
    v_far = VOUT + ripple / 2 * R3      # average at the inductor's far end
    ripple = (vin - v_far - i_out * (RSW + DCR)) * ton / L
    vd = diode_drop(i_out)
    # in balance the inductor's average voltage is zero:
    #   duty x (vin - switch drop) = v_far + winding drop + (1 - duty) x diode drop
    duty = (v_far + i_out * DCR + vd) / (vin - i_out * RSW + vd)
    freq = duty / ton
    v_cap_pp = ripple / (8 * freq * COUT)
    return {
        "on-time (ns)": ton * 1e9,
        "frequency (kHz)": freq / 1e3,
        "inductor ripple (mA)": ripple * 1e3,
        "inductor peak (mA)": (i_out + ripple / 2) * 1e3,
        "feedback pin ripple (mV)": ripple * R3 * SHARE * 1e3,
        "+3V3 ripple (mV)": v_cap_pp * 1e3,
        # the comparator holds the LOWEST point of the far end at VOUT;
        # the rail sits below that by the lowest inductor current x R3
        "+3V3 average (V)": VOUT - (i_load - ripple / 2) * R3,
    }


def measure(path):
    """The same figures from one simulation file."""
    t, q, fb, bl, out, il = np.loadtxt(path).T
    on = q > 0.5
    rising = np.flatnonzero(~on[:-1] & on[1:])
    first, last = rising[0], rising[-1]             # a whole number of periods
    periods = len(rising) - 1
    w = slice(first, last)
    freq = periods / (t[last] - t[first])
    values = {
        "on-time (ns)": on[w].sum() * (t[1] - t[0]) / periods * 1e9,
        "frequency (kHz)": freq / 1e3,
        "inductor ripple (mA)": (il[w].max() - il[w].min()) * 1e3,
        "inductor peak (mA)": il[w].max() * 1e3,
        "feedback pin ripple (mV)": (fb[w].max() - fb[w].min()) * 1e3,
        "+3V3 ripple (mV)": (out[w].max() - out[w].min()) * 1e3,
        "+3V3 average (V)": out[w].mean(),
    }
    return values, il[w].min(), periods, (t, q, fb, out, il)


# Tolerances. 2 % unless a reason is given in README.md.
TOL = {
    "on-time (ns)": 0.02,
    "frequency (kHz)": 0.02,
    "inductor ripple (mA)": 0.03,
    "inductor peak (mA)": 0.02,
    "feedback pin ripple (mV)": 0.04,
    "+3V3 ripple (mV)": 0.04,
    "+3V3 average (V)": 0.005,
}

# ------------------------------------------------------------------
# Since 2026-11-28 the regulator's output net is called +3V3_BUCK on the board: it reaches the 3.3 V rail through a
# supply switch-over (TPS2116, about 40 milliohm), which chooses between it and a USB cable's supply (board/decisions.md,
# 32). The switch is not in this lesson's circuit: 40 milliohm after the 1 ohm ripple resistor. Not simulated.
print("0. The values here are the ones the board had on 2026-11-28 (frozen copy; the board no longer uses this regulator)")
text = CIRCUIT_PY.read_text()
for wanted, what in [
    ('"237k", "BUCK_RT"', "on-time resistor"), ('"SRN8040TA-331M 330u 0.75A"', "inductor"), ('"3.24k", "BUCK_L", "BUCK_FB"', "divider, upper"),
    ('"10k", "BUCK_FB", "GND"', "divider, lower"), ('"1", "BUCK_L", "+3V3_BUCK"', "ripple resistor"), ('"22u 6.3V", "+3V3_BUCK"', "output capacitor"),
    ('"1.1M", "BUCK_RCL"', "off-time resistor"), ('"MBRA1H100T3G 100V 1A"', "diode"),
]:
    found = wanted in text
    ok &= found
    print(f"  {'PASS' if found else 'FAIL'}  circuit.py still has the {what}: {wanted}")
same = abs(P["iboard"] - I_BOARD) < 1e-9
ok &= same
print(f"  {'PASS' if same else 'FAIL'}  load in the circuit file ({P['iboard'] * 1e3:.1f} mA) equals the sum below ({I_BOARD * 1e3:.1f} mA)")

print("\n1. What the board draws from 3.3 V (mA)")
for what, typ, most, source in LOAD:
    print(f"        {what:38s} typical {typ:6.2f}  most {most:6.2f}   {source}")
print(f"        {'TOTAL':38s} typical {I_BOARD * 1e3:6.2f}  most {I_BOARD_MOST * 1e3:6.2f}")
print(f"        plus the feedback divider's own {I_DIV * 1e3:.2f} mA, taken before the ripple resistor")
print("        not counted: the force sensor on its connector (unknown), the driver's input pull-downs")

print("\n2. Output voltage from the divider")
print(f"        2.5 V x ({RFB1 / 1e3:g} k + {RFB2 / 1e3:g} k) / {RFB1 / 1e3:g} k = {VOUT:.3f} V   (DRV page 47, equation 7)")

# ------------------------------------------------------------------
tmp = pathlib.Path(tempfile.mkdtemp(prefix="lesson07_"))
try:
    subprocess.run(["ngspice", "-b", str(CIR)], cwd=tmp, check=True, capture_output=True, timeout=120)
    CASES = [
        ("36 V, the board's load", "out_36v_board.dat", VIN_MIN, I_BOARD, hand_light),
        ("50.4 V, the board's load", "out_50v_board.dat", VIN_MAX, I_BOARD, hand_light),
        ("36 V, heavy test load", "out_36v_heavy.dat", VIN_MIN, I_HEAVY, hand_heavy),
        ("50.4 V, heavy test load", "out_50v_heavy.dat", VIN_MAX, I_HEAVY, hand_heavy),
    ]
    print("\n3. Simulation against hand calculation")
    results, traces = {}, {}
    for label, stem, vin, i_load, hand in CASES:
        expected = hand(vin, i_load)
        got, il_min, periods, trace = measure(tmp / stem)
        results[label], traces[label] = got, trace
        reaches_zero = il_min < 2e-3
        print(f"{label} ({i_load * 1e3:.0f} mA): {periods} periods measured; inductor current {'falls to zero' if reaches_zero else 'never reaches zero'} between pulses")
        mode_ok = reaches_zero == (hand is hand_light)
        ok &= mode_ok
        if not mode_ok:
            print("  FAIL  the hand calculation assumed the other case")
        for name in expected:
            line(name, got[name], expected[name], TOL[name], name.split("(")[1].rstrip(")"))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# ------------------------------------------------------------------
print("\n4. The datasheet's own frequency formulas, for comparison (not checked)")
f6 = VOUT / (KTON * RT)
print(f"        heavy load, DRV equation 6: {f6 / 1e3:.1f} kHz at any input voltage."
      f" Simulated: {results['36 V, heavy test load']['frequency (kHz)']:.1f} and {results['50.4 V, heavy test load']['frequency (kHz)']:.1f} kHz")
f5 = VOUT**2 * L * 1.04e20 / (VOUT / (I_BOARD + I_DIV) * RT**2)
print(f"        light load, DRV equation 5: {f5 / 1e3:.1f} kHz at any input voltage."
      f" Simulated: {results['36 V, the board\'s load']['frequency (kHz)']:.1f} and {results['50.4 V, the board\'s load']['frequency (kHz)']:.1f} kHz")

# ------------------------------------------------------------------
print("\n5. The board's values against the datasheet's rules")
ripple_max = (VIN_MAX - VOUT) * on_time(VIN_MAX) / L
ripple_min = (VIN_MIN - VOUT) * on_time(VIN_MIN) / L
boundary = min(ripple_min, ripple_max) / 2
rule(on_time(VIN_MAX) > TON_MIN, f"shortest on-time {on_time(VIN_MAX) * 1e9:.0f} ns, must exceed {TON_MIN * 1e9:.0f} ns (DRV page 49)")
fb_least = min(r["feedback pin ripple (mV)"] for r in results.values())
rule(fb_least >= FB_RIPPLE_MIN * 1e3, f"ripple at the feedback pin, smallest of the four runs: {fb_least:.0f} mV; at least 25 mV is required, 25 to 50 mV quoted (DRV page 47, LM page 15)")
rule(I_BOARD_MOST < I_RATED, f"most the board draws {I_BOARD_MOST * 1e3:.0f} mA, regulator is a {I_RATED * 1e3:.0f} mA part (DRV page 21)")
peak_most = max(I_BOARD_MOST + I_DIV + ripple_max / 2, ripple_max)
rule(peak_most < ILIMIT_MIN, f"highest inductor peak in normal running {peak_most * 1e3:.0f} mA, lowest current limit {ILIMIT_MIN * 1e3:.0f} mA (DRV page 17)")
rule(D_RATING_A > ILIMIT_MAX and D_RATING_V >= VIN_MAX, f"diode {D_RATING_V:.0f} V {D_RATING_A:g} A, needs {VIN_MAX} V and more than {ILIMIT_MAX} A (LM page 15)")
rule(L_RATING >= ILIMIT_MAX, f"inductor is specified as {L_RATING} A; it must carry the highest current limit, {ILIMIT_MAX} A, without saturating, because the limit is reached at every start-up (LM page 15)")
rule(I_BOARD_MOST + I_DIV > boundary,
     f"the board draws {I_BOARD * 1e3:.0f} to {I_BOARD_MOST * 1e3:.0f} mA; below {boundary * 1e3:.0f} mA (half the inductor ripple, LM page 12) the frequency is not the"
     f" {f6 / 1e3:.0f} kHz in decisions.md but follows the load: about {results['50.4 V, the board\'s load']['frequency (kHz)']:.0f} kHz at {I_BOARD * 1e3:.0f} mA")


def limit_off_time(rcl, vfb):
    return 1e-5 / (0.285 + vfb / (6.35e-6 * rcl))       # DRV page 49, equation 9


# LM page 15: the off-time after a current limit must be longer than the
# longest normal off-time, with 25 % for the on-time's tolerance, the
# 350 ns response time, and 25 % for the formula's tolerance.
normal_off = 1 / f6 - on_time(VIN_MAX)
needed = (normal_off * 1.25 + 350e-9) * 1.25
have = limit_off_time(RCL, VREF)
rcl_needed = VREF / (6.35e-6 * (1e-5 / needed - 0.285))
rule(have >= needed, f"off-time after a current limit: {RCL / 1e3:.0f} k gives {have * 1e6:.1f} us; the procedure asks for {needed * 1e6:.1f} us"
     f" (longest normal off-time {normal_off * 1e6:.1f} us, plus margins), which needs about {rcl_needed / 1e3:.0f} k (LM page 15, DRV equation 9)")
# Equation 9 is garbled in the text copy of the datasheet, so it is
# checked against the two figures the table on DRV page 17 gives.
for vfb, table in [(2.3, 2.56e-6), (0.0, 35e-6)]:
    err = abs(limit_off_time(100e3, vfb) - table) / table
    ok &= err < 0.02
    print(f"  {'PASS' if err < 0.02 else 'FAIL'}  equation 9 as typed here, at {vfb} V: {limit_off_time(100e3, vfb) * 1e6:.2f} us; the table on DRV page 17 says {table * 1e6:.2f} us  (tolerance 2.0%)")

# ------------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(11, 7.5), sharex="col")
for col, label in enumerate(["50.4 V, the board's load", "50.4 V, heavy test load"]):
    t, q, fb, out, il = traces[label]
    span = 80e-6 if col == 0 else 30e-6
    keep = t <= t[0] + span
    us = (t[keep] - t[0]) * 1e6
    top, bottom = axes[0][col], axes[1][col]
    top.plot(us, il[keep] * 1e3, c="tab:blue")
    top.axhline(0, c="gray", lw=0.5)
    top.set(ylabel="inductor current (mA)", title=f"{label}: {results[label]['frequency (kHz)']:.0f} kHz")
    bottom.plot(us, fb[keep], c="tab:red", label="feedback pin")
    bottom.axhline(VREF, ls="--", c="gray", label="2.5 V: fire a pulse below this")
    bottom.plot(us, out[keep] * SHARE, c="tab:green", label="+3V3 rail, scaled the same way")
    bottom.set(xlabel="time (us)", ylabel="volts at the feedback pin")
    bottom.legend(fontsize="small", loc="center right")
fig.suptitle("One pulse of fixed length each time the feedback pin falls to 2.5 V.\nAt the board's own load the pulses are far apart.")
fig.tight_layout()
fig.savefig(HERE / "buck_regulator.png", dpi=100)

print("\nAll simulation checks passed." if ok else "\nA simulation check FAILED.")
sys.exit(0 if ok else 1)
