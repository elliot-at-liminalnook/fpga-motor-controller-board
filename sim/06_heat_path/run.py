#!/usr/bin/env python3
"""Run lesson 06 and compare the simulation against hand calculations.

One MOSFET's heat path, from its inside (the "junction") to the robot's
frame, as a chain of thermal resistances with a heat capacity at each
joint. The chain is integrated over time with scipy.

  0. The figures copied from board/channel/thermal.py still give what
     that script prints.
  1. Steady junction temperature, three cases at 30 A.
  2. The time constant, two ways.
  3. Steady at 30 A, then 60 A for N seconds, then back: the longest N,
     with the motor turning and with it held still.
  4. The MOSFET alone, against its datasheet's transient curve. Not a
     pass or fail: it shows where the model is poor.
  5. A sensitivity table. Not checked.

See README.md for the reasoning behind each hand value.
"""
import math
import pathlib
import re
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
THERMAL_PY = ROOT / "board" / "channel" / "thermal.py"

# ---- Copied from board/channel/thermal.py, which prints and exits when
# ---- imported. Check 0 fails if these stop reproducing what it prints.
# From the MOSFET's datasheet: TI CSD19532Q5B, SLPS414B, revision B, May 2017.
R_ON_25 = 4.9e-3  # ohm, maximum at 25 C with 10 V on the gate           [datasheet page 3]
R_ON_HOT = 1.75  # times that at 125 C, read by eye from figure 8       [datasheet page 6]
THETA_JC = 0.8  # C/W, junction to case, maximum                        [datasheet page 1]
T_J_MAX = 150.0  # C, absolute maximum junction temperature             [datasheet page 1]
Q_GD = 8.7e-9  # coulomb, gate-to-drain charge                          [datasheet page 1]
# The board.
V_BUS = 50.4  # V, 12 cells fully charged                               [owner's decision]
N_VIAS = 25  # plated holes under each drain pad                        [board/channel/layout.py]
VIA_DRILL, BOARD_THICK = 0.3e-3, 1.6e-3  # m                            [board/channel/layout.py]
ISLAND = 7.2e-3 * 5.6e-3  # m2, back copper island, high side           [board/channel/layout.py]
K_COPPER = 390.0  # W/m/K                                               [physical constant]
T_J_LIMIT = 125.0  # C, our own limit                                   [design decision]
# Assumed: no datasheet behind any of these.
PLATING = 25e-6  # m of copper on the wall of each hole                 [assumed, typical]
PAD_THICK, PAD_K = 0.5e-3, 3.0  # m and W/m/K, the insulating pad       [assumed, typical]
T_FRAME = 50.0  # C, the frame on a warm day                            [assumed]
F_PWM = 20e3  # Hz, switching frequency                                 [assumed, placeholder]
I_GATE = 0.3  # A, gate drive current setting                           [assumed setting]
C_PACKAGE_COPIED = 5e-3 * 6e-3 * 1e-3 * 4.0e6  # J/C: 5 x 6 x 1 mm at 4 MJ/m3/C  [thermal.py's guess]
C_BOARD = 7e-3 * 6e-3 * 1.6e-3 * 2.0e6  # J/C: the board under it, 2 MJ/m3/C  [assumed]

# ---- New in this lesson.
COPPER_HEAT = 3.45e6  # J/m3/C: 385 J/kg/C x 8960 kg/m3                 [physical constant]
ISLAND_THICK = 35e-6  # m of copper on the back face                    [assumed, typical]
C_ISLAND = ISLAND * ISLAND_THICK * COPPER_HEAT  # J/C
# The package's heat capacity, as this lesson uses it. thermal.py's 4 MJ/m3/C
# (kept above as C_PACKAGE_COPIED, for check 0 and the one-store rows) is more
# than solid copper holds (3.45), and a package is mostly moulding plastic
# and silicon around a thin copper frame, all of which hold less than
# copper. 2 MJ/m3/C is the figure this file already uses for the board,
# another mix of plastic and copper. No measurement or datasheet behind it.
PACKAGE_HEAT = 2.0e6  # J/m3/C                                          [assumed]
C_PACKAGE = 5e-3 * 6e-3 * 1e-3 * PACKAGE_HEAT  # J/C
# Where the board's heat capacity hangs on the chain: half-way down the
# holes.                                                [no reference, design decision]
VIA_SPLIT = 0.5
# On-resistance against temperature, as (C, times the 25 C value). Read by
# eye from figure 8, datasheet page 6, and recorded in board/datasheet-log.md.
# Used only for the one unchecked "follows temperature" line.
R_ON_CURVE = ((25.0, 1.0), (75.0, 1.35), (125.0, 1.75), (150.0, 2.0))
# The single-pulse line of figure 1, datasheet page 4, read by eye from the
# page drawn at 400 dots per inch: (pulse length in s, share of 0.8 C/W).
Z_CURVE = ((1e-3, 0.17), (10e-3, 0.6), (100e-3, 1.0), (1.0, 1.0))

I_CONTINUOUS, I_PEAK = 30.0, 60.0  # A, phase current amplitude         [owner's decision]
SHARE = 1 - math.exp(-1)  # 0.632: how far an exponential gets in one time constant
SETTLE = 200.0  # s: long enough for any case here to stop changing

# ---- Tolerances.
TOL_STEADY = 0.001  # 0.1 %: nothing is approximated, only integrated
TOL_TAU = 0.005  # 0.5 %: the same
TOL_PULSE = 0.01  # 1 %: the search for N stops within 5 ms
TOL_CURVE = 0.05  # 5 %: one side is a point read by eye off a printed curve
TOL_ROUGH = 0.15  # 15 %: one exponential standing in for three. See README.md.
TOL_SHORT = 0.03  # 3 %: the hand formula leaves out the island's small store. See README.md.

BASE = {"plating": PLATING, "pad_thick": PAD_THICK, "pad_k": PAD_K, "capacity": 1.0, "t_frame": T_FRAME}

ok = True


def check(name, sim, hand, tolerance, unit):
    global ok
    err = abs(sim - hand) / abs(hand)
    passed = err < tolerance
    ok &= passed
    print(f"  {'PASS' if passed else 'FAIL'}  {name:46s} sim {sim:8.3f}  hand {hand:8.3f} {unit:3s} diff {err:6.2%}  (tolerance {tolerance:.1%})")


# ---------------------------------------------------------------- heat
def r_on_fixed(_t_junction):
    return R_ON_HOT


def r_on_follows(t_junction):
    """Figure 8 as straight lines between the four points read from it."""
    pts = R_ON_CURVE
    for (t0, f0), (t1, f1) in zip(pts, pts[1:]):
        if t_junction <= t1 or (t1, f1) == pts[-1]:
            return f0 + (f1 - f0) * (t_junction - t0) / (t1 - t0)


def heat_turning(amps, factor=R_ON_HOT):
    """Watts in one MOSFET, motor turning: a sine wave of this amplitude, shared by the pair."""
    conduction = (amps / math.sqrt(2)) ** 2 * R_ON_25 * factor
    t_switch = Q_GD / I_GATE
    switching = 0.5 * V_BUS * (2 * amps / math.pi) * (2 * t_switch) * F_PWM
    return (conduction + switching) / 2


def heat_still(amps, share):
    """Watts in one MOSFET, motor held still: steady current, no sine wave. thermal.py's figure."""
    return amps**2 * R_ON_25 * R_ON_HOT * share


# ---------------------------------------------------------------- the path
def via_resistance(plating):
    wall = math.pi * ((VIA_DRILL / 2) ** 2 - (VIA_DRILL / 2 - plating) ** 2)
    return BOARD_THICK / (K_COPPER * wall) / N_VIAS


def links(p):
    """The three links of thermal.py's path, C/W."""
    return THETA_JC, via_resistance(p["plating"]), p["pad_thick"] / (p["pad_k"] * ISLAND)


def spread_chain(p):
    """Junction and package -> board under it -> back island -> (pad) -> frame."""
    r_jc, r_via, r_pad = links(p)
    resistances = [r_jc + VIA_SPLIT * r_via, (1 - VIA_SPLIT) * r_via, r_pad]
    capacities = [c * p["capacity"] for c in (C_PACKAGE, C_BOARD, C_ISLAND)]
    return resistances, capacities


def lumped_chain(p):
    """thermal.py's picture: one heat capacity at the junction, the whole path below it."""
    return [sum(links(p))], [(C_PACKAGE_COPIED + C_BOARD) * p["capacity"]]


def simulate(chain, t_cold, start, segments, step=0.01):
    """Integrate a chain. Node 0 is the junction; the last resistance ends at t_cold.

    segments is a list of (seconds, function of junction temperature
    giving watts). Returns times and one row of temperatures per node.
    """
    resistances, capacities = (np.array(x) for x in chain)
    times, temps, t0, y = [], [], 0.0, np.array(start, dtype=float)

    for seconds, watts in segments:
        if seconds <= 0:
            continue

        def rate(_t, temp, watts=watts):
            below = np.append(temp[1:], t_cold)
            flow = (temp - below) / resistances  # watts leaving each node downwards
            arriving = np.append(watts(temp[0]), flow[:-1])
            return (arriving - flow) / capacities

        grid = np.linspace(0.0, seconds, max(2, int(round(seconds / step)) + 1))
        sol = solve_ivp(rate, (0.0, seconds), y, method="Radau", t_eval=grid, rtol=1e-9, atol=1e-9)
        times.append(t0 + sol.t)
        temps.append(sol.y)
        t0, y = t0 + seconds, sol.y[:, -1]
    return np.concatenate(times), np.concatenate(temps, axis=1)


def settle(chain, t_cold, watts):
    """Temperatures after a long time at a steady heat, starting cold."""
    _, temp = simulate(chain, t_cold, [t_cold] * len(chain[0]), [(SETTLE, watts)], step=SETTLE)
    return temp[:, -1]


def longest_pulse(chain, t_cold, limit, heat_low, heat_high, resolution=0.005):
    """Longest N for 'steady at heat_low, heat_high for N seconds, then back' with the junction never over limit."""
    start = settle(chain, t_cold, heat_low)
    if start[0] >= limit:
        return 0.0

    def peak(n):
        _, temp = simulate(chain, t_cold, start, [(n, heat_high), (5.0, heat_low)], step=0.05)
        return temp[0].max()

    low, high = 0.0, 120.0
    if peak(high) <= limit:
        return math.inf
    while high - low > resolution:
        mid = (low + high) / 2
        low, high = (mid, high) if peak(mid) <= limit else (low, mid)
    return low


def turning(amps, r_on=r_on_fixed):
    return lambda t_junction: heat_turning(amps, r_on(t_junction))


def constant(watts):
    return lambda _t_junction: watts


def seconds_text(n):
    return "for ever" if math.isinf(n) else "none" if n == 0 else f"{n:.1f} s"


# ---------------------------------------------------------------- 0. copies
print("Lesson 06: the heat path as a resistor-capacitor chain")
r_jc, r_via, r_pad = links(BASE)
r_total = r_jc + r_via + r_pad
c_lumped = C_PACKAGE_COPIED + C_BOARD
tau_lumped = r_total * c_lumped
p30, p60 = heat_turning(I_CONTINUOUS), heat_turning(I_PEAK)
p_shared, p_one = heat_still(I_CONTINUOUS, 0.5), heat_still(I_CONTINUOUS, 1.0)
hand_steady = {
    "30 A, motor turning": (p30, T_FRAME + p30 * r_total),
    "30 A, held still, shared by the pair": (p_shared, T_FRAME + p_shared * r_total),
    "30 A, held still, one MOSFET takes it all": (p_one, T_FRAME + p_one * r_total),
}
t_start, t_end = T_FRAME + p30 * r_total, T_FRAME + p60 * r_total


def one_exponential(limit, tau):
    """Seconds for a single RC curve from t_start towards t_end to reach limit."""
    return -tau * math.log((t_end - limit) / (t_end - t_start))


rough = {limit: one_exponential(limit, tau_lumped) for limit in (T_J_LIMIT, T_J_MAX)}

print("0. Do the copied figures still give what board/channel/thermal.py prints?")
printed = subprocess.run([sys.executable, str(THERMAL_PY)], capture_output=True, text=True, timeout=30).stdout
found = re.findall(r"-> (\d+) C \(limit", printed)
found += re.findall(r"time constant is .* = ([\d.]+) s", printed)
found += re.findall(r"passes 125 C after about ([\d.]+) s, and 150 C after about (\d+) s", printed)[0:1]
found = [float(x) for group in found for x in (group if isinstance(group, tuple) else (group,))]
mine = [t for _, t in hand_steady.values()] + [tau_lumped, rough[T_J_LIMIT], rough[T_J_MAX]]
places = [0, 0, 0, 1, 1, 0]  # decimal places thermal.py prints each with
same = len(found) == len(mine) and all(round(m, d) == f for m, f, d in zip(mine, found, places))
ok &= same
print(f"  {'PASS' if same else 'FAIL'}  copies give   " + "  ".join(f"{m:.{d}f}" for m, d in zip(mine, places)))
print("        thermal.py prints " + "  ".join(f"{f:.{d}f}" for f, d in zip(found, places)) + "   (three C, then three s)")

# ---------------------------------------------------------------- 1. steady
print(f"1. Steady junction temperature, frame at {T_FRAME:.0f} C. Hand: frame + watts x {r_total:.2f} C/W")
print("        A wiring test only: a chain's steady state is the sum of its resistances whatever the")
print("        capacities, so this shows the chain is joined up correctly and nothing more.")
print(f"        the chain: junction+package {C_PACKAGE:.3f} J/C -[{r_jc + VIA_SPLIT * r_via:.2f} C/W]- board {C_BOARD:.3f} J/C"
      f" -[{(1 - VIA_SPLIT) * r_via:.2f}]- island {C_ISLAND:.4f} J/C -[{r_pad:.2f}]- frame")
chain = spread_chain(BASE)
for name, (watts, hand) in hand_steady.items():
    sim = settle(chain, T_FRAME, constant(watts))[0]
    check(f"{name} ({watts:.2f} W)", sim, hand, TOL_STEADY, "C")

# ---------------------------------------------------------------- 2. time constant
print("2. The time constant: switch on 1 W from cold and watch the junction rise")


def step_response(chain_):
    t, temp = simulate(chain_, 0.0, [0.0] * len(chain_[0]), [(SETTLE, constant(1.0))], step=0.002)
    rise = temp[0]
    final = sum(chain_[0])  # 1 W through the whole path
    t_63 = np.interp(SHARE * final, rise, t)
    area_time = np.trapezoid(final - rise, t) / final  # degree-seconds still to go, per degree of final rise
    return t_63, area_time


t63_lumped, _ = step_response(lumped_chain(BASE))
check("all capacity at the junction: time to 63.2 %", t63_lumped, tau_lumped, TOL_TAU, "s")
below = np.cumsum(chain[0][::-1])[::-1]  # resistance between each capacity and the frame
tau_spread = sum(c * r**2 for c, r in zip(chain[1], below)) / r_total
t63_spread, area_spread = step_response(chain)
check("capacities spread out: area time", area_spread, tau_spread, TOL_TAU, "s")
print(f"        spread out, the time to 63.2 % is {t63_spread:.2f} s: not a single exponential, so this differs from the area time")

# ---------------------------------------------------------------- 3. the 60 A pulse
print(f"3. Steady at 30 A ({p30:.2f} W), then 60 A ({p60:.2f} W) for N seconds, then back. Longest N:")
n_lumped = {lim: longest_pulse(lumped_chain(BASE), T_FRAME, lim, turning(30), turning(60)) for lim in (T_J_LIMIT, T_J_MAX)}
n_spread = {lim: longest_pulse(chain, T_FRAME, lim, turning(30), turning(60)) for lim in (T_J_LIMIT, T_J_MAX)}
n_follow = {lim: longest_pulse(chain, T_FRAME, lim, turning(30, r_on_follows), turning(60, r_on_follows)) for lim in (T_J_LIMIT, T_J_MAX)}
for lim in (T_J_LIMIT, T_J_MAX):
    check(f"all capacity at the junction, under {lim:.0f} C", n_lumped[lim], rough[lim], TOL_PULSE, "s")
for lim in (T_J_LIMIT, T_J_MAX):
    check(f"capacities spread out, under {lim:.0f} C", n_spread[lim], one_exponential(lim, tau_spread), TOL_ROUGH, "s")
start_follow = settle(chain, T_FRAME, turning(30, r_on_follows))[0]
print(f"        thermal.py's rough figure:          {rough[T_J_LIMIT]:.1f} s under 125 C, {rough[T_J_MAX]:.1f} s under 150 C")
print(f"        this lesson, capacities spread out: {n_spread[T_J_LIMIT]:.1f} s under 125 C, {n_spread[T_J_MAX]:.1f} s under 150 C")
print(f"        not checked: on-resistance following the junction (start {start_follow:.0f} C, not {t_start:.0f}):"
      f" {seconds_text(n_follow[T_J_LIMIT])} under 125 C, {seconds_text(n_follow[T_J_MAX])} under 150 C")


# ---- 3b. the same burst with the motor held still
def two_store_time(limit, watts_before, watts_during):
    """Hand figure: seconds for the junction to reach limit, by formula.

    The chain with the island's store left out (it is 2 % of the total):
    two stores, so the junction follows the sum of two exponentials. Their
    rates are the two roots of a quadratic. The time is then found by
    halving an interval on that formula. No stepping through time.
    """
    r1 = chain[0][0]  # junction to board
    r_b = chain[0][1] + chain[0][2]  # board to frame
    c1, c2 = chain[1][0], chain[1][1]
    a, b, c = 1 / (r1 * c1), 1 / (r1 * c2), 1 / (r_b * c2)
    root = math.sqrt((a + b + c) ** 2 - 4 * a * c)
    rates = [(-(a + b + c) + root) / 2, (-(a + b + c) - root) / 2]
    shape = [(rate + a) / a for rate in rates]  # board's share of each exponential
    step_w = watts_before - watts_during
    x1, x2 = step_w * (r1 + r_b), step_w * r_b  # how far below their final temperatures the two start
    k2 = (x2 - shape[0] * x1) / (shape[1] - shape[0])
    k1 = x1 - k2
    final = T_FRAME + watts_during * r_total

    def junction(t):
        return final + k1 * math.exp(rates[0] * t) + k2 * math.exp(rates[1] * t)

    if junction(0.0) >= limit:
        return 0.0
    low, high = 0.0, 120.0
    while high - low > 1e-6:
        mid = (low + high) / 2
        low, high = (mid, high) if junction(mid) <= limit else (low, mid)
    return low


print("   The same burst with the motor held still: 60 A steady in one winding, no sine wave.")
print("        Hand: two stores (package, board) solved by formula. Simulation: all three stores, stepped.")
still = {}
STILL_CASES = [
    ("shared by the pair", 0.5, "turning at 30 A", p30),
    ("shared by the pair", 0.5, "held still at 30 A", p_shared),
    ("one MOSFET takes it all", 1.0, "turning at 30 A", p30),
    ("one MOSFET takes it all", 1.0, "held still at 30 A", p_one),
]
for share_name, share, before_name, watts_before in STILL_CASES:
    watts_during = heat_still(I_PEAK, share)
    t_before = T_FRAME + watts_before * r_total
    print(f"        60 A held still, {share_name} ({watts_during:.1f} W), after {before_name} ({t_before:.0f} C):")
    for lim in (T_J_LIMIT, T_J_MAX):
        hand = two_store_time(lim, watts_before, watts_during)
        sim = longest_pulse(chain, T_FRAME, lim, constant(watts_before), constant(watts_during), resolution=0.0002)
        still[(share, before_name, lim)] = sim
        if hand == 0.0 or sim < 0.02:
            # Too short to compare as a percentage, and far below where the model means anything (check 4).
            same = (hand == 0.0 and sim == 0.0) or (hand < 0.02 and sim < 0.02)
            ok &= same
            what = "already over before the burst starts" if hand == 0.0 else "under 20 ms: treat as none"
            print(f"  {'PASS' if same else 'FAIL'}  under {lim:.0f} C: sim {sim:.3f} s, hand {hand:.3f} s. {what}")
        else:
            check(f"under {lim:.0f} C", sim, hand, TOL_SHORT, "s")
print(f"FINDING at 60 A the burst lasts {n_spread[T_J_LIMIT]:.1f} s under 125 C while the motor turns. Held still it lasts"
      f" {still[(0.5, 'turning at 30 A', T_J_LIMIT)]:.2f} s with the heat shared"
      f" ({still[(0.5, 'held still at 30 A', T_J_LIMIT)]:.2f} s if it was already holding 30 A still),"
      f" and {still[(1.0, 'turning at 30 A', T_J_LIMIT)]:.2f} s if one MOSFET takes it all."
      " Check 4 shows this model runs cool for bursts this short, so the real times are shorter still.")

# ---------------------------------------------------------------- 4. the datasheet's curve
print("4. The MOSFET alone, case held at a fixed temperature: one heat capacity against datasheet figure 1")
part = ([THETA_JC], [C_PACKAGE])
print(f"        model: {C_PACKAGE:.2f} J/C behind {THETA_JC} C/W, time constant {THETA_JC * C_PACKAGE * 1e3:.0f} ms")
model_z = {}
for pulse, curve in Z_CURVE:
    _, temp = simulate(part, 0.0, [0.0], [(pulse, constant(1.0))], step=pulse / 100)
    model_z[pulse] = temp[0, -1] / THETA_JC
    gap = abs(model_z[pulse] - curve) / curve
    verdict = "agrees" if gap < TOL_CURVE else f"model is {curve / model_z[pulse]:.1f} times too low"
    print(f"  INFO  {pulse * 1e3:6.0f} ms pulse: model reaches {model_z[pulse]:5.3f} of 0.8 C/W, the curve reads about {curve:.2f}: {verdict}")
n_agree = sum(abs(model_z[p] - c) / c < TOL_CURVE for p, c in Z_CURVE)
print(f"FINDING {n_agree} of {len(Z_CURVE)} points agree within {TOL_CURVE:.0%}, and the 1 s point cannot disagree: any single store has")
print("        filled by then. One store is a poor model of the MOSFET for pulses under about a tenth of a")
print("        second: the real junction heats faster. Not counted as a PASS or a FAIL. The curve was read by eye.")

# ---------------------------------------------------------------- 5. sensitivity
print("5. Sensitivity: each assumed figure halved and doubled, the rest left alone. NOT checked.")
print("        held still = 30 A, motor held still, steady junction temperature. 60 A = longest N as in check 3.")
print(f"        {'':34s} {'path':>6s} {'still,':>7s} {'still,':>7s} {'60 A':>9s} {'60 A':>9s}")
print(f"        {'':34s} {'C/W':>6s} {'shared':>7s} {'one':>7s} {'<125 C':>9s} {'<150 C':>9s}")
ROWS = [
    ("plating", "hole plating", "{:.1f} um", 1e6),
    ("pad_thick", "pad thickness", "{:.2f} mm", 1e3),
    ("pad_k", "pad conductivity", "{:.1f} W/m/K", 1.0),
    ("capacity", "every heat capacity", "x {:.1f}", 1.0),
    ("t_frame", "frame temperature", "{:.0f} C", 1.0),
]


def table_row(label, p):
    c = spread_chain(p)
    total = sum(c[0])
    shared = settle(c, p["t_frame"], constant(p_shared))[0]
    one = settle(c, p["t_frame"], constant(p_one))[0]
    n = [longest_pulse(c, p["t_frame"], lim, turning(30), turning(60)) for lim in (T_J_LIMIT, T_J_MAX)]
    print(f"        {label:34s} {total:6.1f} {shared:5.0f} C {one:5.0f} C {seconds_text(n[0]):>9s} {seconds_text(n[1]):>9s}")
    return shared, n[0]


base_shared, base_n = table_row("as assumed", BASE)
swings = {}
for key, name, fmt, scale in ROWS:
    results = []
    for factor in (0.5, 2.0):
        p = dict(BASE, **{key: BASE[key] * factor})
        results.append(table_row(f"{name} {fmt.format(p[key] * scale)}", p))
    swings[name] = (abs(results[0][0] - results[1][0]), abs(results[0][1] - results[1][1]))
by_temp = sorted(swings, key=lambda k: -swings[k][0])
print("        Swing in the held-still (shared) temperature between half and double, largest first:")
print("        " + "; ".join(f"{k} {swings[k][0]:.0f} C" for k in by_temp))

# ---------------------------------------------------------------- the plot
n150, n125 = n_spread[T_J_MAX], n_spread[T_J_LIMIT]
lead, tail = 2.0, 14.0
start = settle(chain, T_FRAME, turning(30))
t, temp = simulate(chain, T_FRAME, start, [(lead, turning(30)), (n150, turning(60)), (tail, turning(30))], step=0.005)
t -= lead
fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
for row, label in zip(temp, ("junction and package", "board under the MOSFET", "back copper island")):
    top.plot(t, row, label=label)
t_rough = np.linspace(0.0, n150, 200)
top.plot(t_rough, t_end + (t_start - t_end) * np.exp(-t_rough / tau_lumped), "k--", lw=1, label="thermal.py: one capacity at the junction")
top.axhline(T_J_MAX, c="tab:red", ls=":")
top.axhline(T_J_LIMIT, c="tab:orange", ls=":")
top.axhline(T_FRAME, c="gray", ls=":")
top.text(n150 + tail, T_J_MAX + 1, "150 C: the datasheet's maximum", ha="right", fontsize=9)
top.text(n150 + tail, T_J_LIMIT + 1, "125 C: our own limit", ha="right", fontsize=9)
top.text(n150 + tail, T_FRAME + 1, "frame, held at 50 C", ha="right", fontsize=9)
top.axvline(n125, c="tab:orange", lw=1)
top.axvline(n150, c="tab:red", lw=1)
top.annotate(f"125 C after {n125:.1f} s", (n125, T_J_LIMIT), (n125 + 1.2, 108), arrowprops={"arrowstyle": "->"}, fontsize=9)
top.annotate(f"150 C after {n150:.1f} s:\nback to 30 A here", (n150, T_J_MAX), (n150 + 1.2, 136), arrowprops={"arrowstyle": "->"}, fontsize=9)
top.set(ylabel="temperature (C)", title=f"Steady at 30 A, then 60 A for {n150:.1f} s, then back to 30 A (motor turning, high-side MOSFET)")
top.legend(loc="center right", fontsize=9)
watts = np.where((t >= 0) & (t < n150), p60, p30)
bottom.plot(t, watts, c="tab:red")
bottom.set(ylabel="heat in the MOSFET (W)", xlabel="time since the current went to 60 A (s)", ylim=(0, 10))
fig.tight_layout()
fig.savefig(HERE / "heat_path.png", dpi=110)

sys.exit(0 if ok else 1)
