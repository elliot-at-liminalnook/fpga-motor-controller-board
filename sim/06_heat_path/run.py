#!/usr/bin/env python3
"""Run lesson 06 and compare the simulation against hand calculations.

One MOSFET's heat path, from its inside (the "junction") to the robot's
frame, as a chain of thermal resistances with a heat capacity at each
joint. The chain is integrated over time with scipy.

The MOSFET is Infineon's IPB027N10N5, a D2PAK, since 2026-11-30. From
2026-11-27 it was TI's CSD19536KTT, also a D2PAK, and before that the
CSD19532Q5B, a 5 x 6 mm part; README.md keeps what this lesson found for
those.

  0. The figures copied from board/channel/thermal.py still give what
     that script prints.
  1. Steady junction temperature, three cases at 30 A.
  2. The time constant, two ways.
  3. Steady at 30 A, then 60 A: where the junction settles, whether it
     ever reaches 125 C, and how long it takes to get most of the way.
     Then one case that does reach 125 C (a frame at 100 C), so the
     search for the longest burst is still tested on a finite answer.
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
# From the MOSFET's datasheet: Infineon IPB027N10N5, Final Data Sheet Rev. 2.4, 2017-07-11.
R_ON_25 = 2.7e-3  # ohm, maximum at 25 C with 10 V on the gate           [datasheet page 4, table 4]
R_ON_HOT = 1.65  # times that at 125 C, diagram 9's max curve           [datasheet page 8: 2.70 -> 4.45 mOhm]
THETA_JC = 0.6  # C/W, junction to case, maximum                        [datasheet page 3, table 3]
T_J_MAX = 175.0  # C, absolute maximum junction temperature             [datasheet page 3]
Q_GD = 23e-9  # coulomb, gate-to-drain charge, typical                  [datasheet page 4, table 6]
# The board.
V_BUS = 50.4  # V, 12 cells fully charged                               [owner's decision]
N_VIAS = 90  # plated holes under each tab, 9 x 10                      [board/channel/layout.py]
VIA_DRILL, BOARD_THICK = 0.3e-3, 1.6e-3  # m                            [board/channel/layout.py]
ISLAND = 12e-3 * 13.5e-3  # m2, back copper per high-side MOSFET        [thermal.py ISLAND_HIGH, from layout.py]
K_COPPER = 390.0  # W/m/K                                               [physical constant]
T_J_LIMIT = 125.0  # C, our own limit                                   [design decision]
# Assumed: no datasheet behind any of these.
PLATING = 25e-6  # m of copper on the wall of each hole                 [assumed, typical]
PAD_THICK, PAD_K = 0.5e-3, 3.0  # m and W/m/K, the insulating pad       [assumed, typical]
T_FRAME = 50.0  # C, the frame on a warm day                            [assumed]
F_PWM = 20e3  # Hz, switching frequency                                 [assumed, placeholder]
I_GATE = 0.3  # A, gate drive current setting                           [assumed setting]
# Heat capacities, as thermal.py has them: 2 MJ/m3/C for the package and the board, no measurement behind it.
# The package is the D2PAK body, 10.06 x 8.98 x 4.44 mm, the middle of each range (datasheet page 10: E, D, A);
# the board is the glass-epoxy under the tab land, 9.40 x 10.80 mm (page 10: F2, F4), 1.6 mm thick.
C_PACKAGE = 10.06e-3 * 8.98e-3 * 4.44e-3 * 2.0e6  # J/C                 [assumed heat per volume]
C_BOARD = 9.40e-3 * 10.80e-3 * 1.6e-3 * 2.0e6  # J/C                    [assumed heat per volume]

# ---- New in this lesson.
COPPER_HEAT = 3.45e6  # J/m3/C: 385 J/kg/C x 8960 kg/m3                 [physical constant]
ISLAND_THICK = 35e-6  # m of copper on the back face                    [assumed, typical]
C_ISLAND = ISLAND * ISLAND_THICK * COPPER_HEAT  # J/C
# Where the board's heat capacity hangs on the chain: half-way down the
# holes.                                                [no reference, design decision]
VIA_SPLIT = 0.5
# On-resistance against temperature, as (C, times the 25 C value): the "max"
# line of diagram 9, datasheet page 8 (2.70, 3.47, 4.45, 5.04, 5.69 mOhm).
# Read from the page drawn at 150 dots per inch by finding the line's pixels
# at each temperature; that is reading with a ruler, not data from Infineon.
# Used only for the unchecked "follows temperature" lines.
R_ON_CURVE = ((25.0, 1.0), (75.0, 1.29), (125.0, 1.65), (150.0, 1.87), (175.0, 2.11))
# The single-pulse line of diagram 4, datasheet page 6, read the same way at
# 300 dots per inch: (pulse length in s, share of 0.6 C/W). The curve settles at
# 0.60 C/W, the table's maximum.
Z_CURVE = ((1e-3, 0.26), (10e-3, 0.52), (100e-3, 0.95), (1.0, 1.0))

I_CONTINUOUS, I_PEAK = 30.0, 60.0  # A, phase current amplitude         [owner's decision]
SHARE = 1 - math.exp(-1)  # 0.632: how far an exponential gets in one time constant
MOST = 0.9  # check 3: the time to cover this share of the rise
SETTLE = 200.0  # s: long enough for any case here to stop changing
T_FRAME_HOT = 100.0  # C: check 3's case that does reach 125 C. Double the assumed frame, as in the table.

# ---- Tolerances.
TOL_STEADY = 0.001  # 0.1 %: nothing is approximated, only integrated
TOL_TAU = 0.005  # 0.5 %: the same
TOL_CURVE = 0.05  # 5 %: one side is a point read by eye off a printed curve
TOL_TWO = 0.03  # 3 %: the hand formula leaves out the island's small store. See README.md.

BASE = {"plating": PLATING, "pad_thick": PAD_THICK, "pad_k": PAD_K, "capacity": 1.0, "t_frame": T_FRAME}

ok = True


def verdict(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def check(name, sim, hand, tolerance, unit):
    err = abs(sim - hand) / abs(hand)
    verdict(err < tolerance,
            f"{name:52s} sim {sim:8.3f}  hand {hand:8.3f} {unit:3s} diff {err:6.2%}  (tolerance {tolerance:.1%})")


# ---------------------------------------------------------------- heat
def r_on_fixed(_t_junction):
    return R_ON_HOT


def r_on_follows(t_junction):
    """Figure 4-8 as straight lines between the points read from it."""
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


def heat_still(amps, share, factor=R_ON_HOT):
    """Watts in one MOSFET, motor held still: steady current, no sine wave. thermal.py's figure."""
    return amps**2 * R_ON_25 * factor * share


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
    return [sum(links(p))], [(C_PACKAGE + C_BOARD) * p["capacity"]]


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


def longest_pulse(chain, t_cold, limit, heat_low, heat_high, resolution=0.0002):
    """Longest N for 'steady at heat_low, heat_high for N seconds, then back' with the junction never over limit.

    Returns math.inf when even 120 s (many time constants) stays under the limit.
    """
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


def time_to(chain, t_cold, target, heat_low, heat_high, length=60.0):
    """Simulation: steady at heat_low, then heat_high; seconds until the junction reaches target (inf if never)."""
    start = settle(chain, t_cold, heat_low)
    t, temp = simulate(chain, t_cold, start, [(length, heat_high)], step=0.002)
    above = np.nonzero(temp[0] >= target)[0]
    if len(above) == 0:
        return math.inf
    i = above[0]
    if i == 0:
        return 0.0
    return float(np.interp(target, temp[0, i - 1:i + 1], t[i - 1:i + 1]))


def turning(amps, r_on=r_on_fixed):
    return lambda t_junction: heat_turning(amps, r_on(t_junction))


def still(amps, share, r_on=r_on_fixed):
    return lambda t_junction: heat_still(amps, share, r_on(t_junction))


def constant(watts):
    return lambda _t_junction: watts


def seconds_text(n):
    return "for ever" if math.isinf(n) else "none" if n == 0 else f"{n:.1f} s"


# ---------------------------------------------------------------- 0. copies
print("Lesson 06: the heat path as a resistor-capacitor chain (MOSFET: IPB027N10N5, D2PAK)")
r_jc, r_via, r_pad = links(BASE)
r_total = r_jc + r_via + r_pad
c_lumped = C_PACKAGE + C_BOARD
tau_lumped = r_total * c_lumped
p30, p60 = heat_turning(I_CONTINUOUS), heat_turning(I_PEAK)
p_shared, p_one = heat_still(I_CONTINUOUS, 0.5), heat_still(I_CONTINUOUS, 1.0)
p60_shared, p60_one = heat_still(I_PEAK, 0.5), heat_still(I_PEAK, 1.0)
hand_steady = {
    "30 A, motor turning": (p30, T_FRAME + p30 * r_total),
    "30 A, held still, shared by the pair": (p_shared, T_FRAME + p_shared * r_total),
    "30 A, held still, one MOSFET takes it all": (p_one, T_FRAME + p_one * r_total),
}
hand_steady_60 = {
    "60 A, motor turning": (p60, T_FRAME + p60 * r_total),
    "60 A, held still, shared by the pair": (p60_shared, T_FRAME + p60_shared * r_total),
    "60 A, held still, one MOSFET takes it all": (p60_one, T_FRAME + p60_one * r_total),
}

print("0. Do the copied figures still give what board/channel/thermal.py prints?")
printed = subprocess.run([sys.executable, str(THERMAL_PY)], capture_output=True, text=True, timeout=30).stdout
found = [float(x) for x in re.findall(r"-> (\d+) C (?:steady )?\(limit", printed)]
found += [float(x) for x in re.findall(r"x ([\d.]+) C/W -> \d+ C steady", printed)[:1]]
mine = [t for _, t in hand_steady.values()] + [t for _, t in hand_steady_60.values()] + [r_total]
places = [0, 0, 0, 0, 0, 0, 2]  # decimal places thermal.py prints each with
same = len(found) == len(mine) and all(round(m, d) == f for m, f, d in zip(mine, found, places))
verdict(same, "copies give   " + "  ".join(f"{m:.{d}f}" for m, d in zip(mine, places)))
print("        thermal.py prints " + "  ".join(f"{f:.{d}f}" for f, d in zip(found, places))
      + "   (30 A: three C; 60 A: three C; then the path in C/W)")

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


# ---------------------------------------------------------------- 3. 60 A
def two_store_time(target, watts_before, watts_during, t_frame=T_FRAME):
    """Hand figure: seconds for the junction to reach target, by formula. math.inf if it never does.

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
    final = t_frame + watts_during * r_total
    if final <= target:
        return math.inf  # the junction only approaches final, so it never gets to target

    def junction(t):
        return final + k1 * math.exp(rates[0] * t) + k2 * math.exp(rates[1] * t)

    if junction(0.0) >= target:
        return 0.0
    low, high = 0.0, 120.0
    while high - low > 1e-6:
        mid = (low + high) / 2
        low, high = (mid, high) if junction(mid) <= target else (low, mid)
    return low


print(f"3. Steady at 30 A, then 60 A and held there. Frame at {T_FRAME:.0f} C.")
print("   a. Where the junction settles. Hand: frame + watts x path, as thermal.py.")
steady_60 = {}
for name, (watts, hand) in hand_steady_60.items():
    sim = settle(chain, T_FRAME, constant(watts))[0]
    steady_60[name] = sim
    check(f"{name} ({watts:.2f} W)", sim, hand, TOL_STEADY, "C")

print(f"   b. Does it ever pass {T_J_LIMIT:.0f} C? Hand: only if the steady figure above is over it.")
print("      Simulation: the longest-burst search, which answers 'for ever' when 120 s of 60 A stays under.")
print("      Both must give the same answer; no time is compared, because there is none.")
CASES_60 = [
    ("60 A, motor turning", "turning at 30 A", p30, p60),
    ("60 A, held still, shared by the pair", "turning at 30 A", p30, p60_shared),
    ("60 A, held still, shared by the pair", "held still at 30 A", p_shared, p60_shared),
    ("60 A, held still, one MOSFET takes it all", "turning at 30 A", p30, p60_one),
    ("60 A, held still, one MOSFET takes it all", "held still at 30 A", p_one, p60_one),
]
for name, before, w_before, w_during in CASES_60:
    for lim in (T_J_LIMIT, T_J_MAX):
        hand = two_store_time(lim, w_before, w_during)
        sim = longest_pulse(chain, T_FRAME, lim, constant(w_before), constant(w_during))
        both_never = math.isinf(hand) and math.isinf(sim)
        if both_never:
            verdict(True, f"{name}, after {before}: under {lim:.0f} C for ever (sim and hand agree)")
        elif math.isinf(hand) or math.isinf(sim):
            verdict(False, f"{name}, after {before}: under {lim:.0f} C: sim {seconds_text(sim)}, hand {seconds_text(hand)}")
        else:
            check(f"{name}, after {before}, under {lim:.0f} C", sim, hand, TOL_TWO, "s")

print(f"   c. How long to cover {MOST:.0%} of the way from the 30 A temperature to the 60 A one.")
print("      The chain is linear (fixed on-resistance), so the share of the way covered at any moment is the same")
print("      for every size of step: one time serves all five cases above. Checked on the largest step.")
print("      Hand: two stores (package, board) solved by formula. Simulation: all three stores, stepped.")
t_before = T_FRAME + p30 * r_total
target = t_before + MOST * (p60_one - p30) * r_total
hand = two_store_time(target, p30, p60_one)
rise_time = time_to(chain, T_FRAME, target, constant(p30), constant(p60_one))
check(f"one MOSFET held still, after turning ({t_before:.0f} -> {target:.0f} C)", rise_time, hand, TOL_TWO, "s")
small = time_to(chain, T_FRAME, t_before + MOST * (p60 - p30) * r_total, constant(p30), constant(p60))
check("the same share, turning at 60 A (smallest step)", small, rise_time, TOL_TAU, "s")

print(f"   d. A case that does pass {T_J_LIMIT:.0f} C: the frame at {T_FRAME_HOT:.0f} C, 60 A held still, one MOSFET takes it all,")
print("      after turning at 30 A. Here the longest burst is a finite time, so the search is tested on one.")
hot_hand = two_store_time(T_J_LIMIT, p30, p60_one, t_frame=T_FRAME_HOT)
hot_sim = longest_pulse(chain, T_FRAME_HOT, T_J_LIMIT, constant(p30), constant(p60_one))
hot_steady = T_FRAME_HOT + p60_one * r_total
check(f"under {T_J_LIMIT:.0f} C (steady would be {hot_steady:.0f} C)", hot_sim, hot_hand, TOL_TWO, "s")

print("   Not checked: on-resistance following the junction (diagram 9) instead of fixed at 1.65 times:")
follow = {}
for name, w_fn in (("60 A, motor turning", turning(I_PEAK, r_on_follows)),
                   ("60 A, held still, one MOSFET takes it all", still(I_PEAK, 1.0, r_on_follows))):
    follow[name] = settle(chain, T_FRAME, w_fn)[0]
    print(f"        {name}: settles at {follow[name]:.0f} C (fixed 1.65: {steady_60[name]:.0f} C)")

w = steady_60
print(f"FINDING with the D2PAK and the frame at {T_FRAME:.0f} C, 60 A never passes {T_J_LIMIT:.0f} C, however long it lasts."
      f" The junction settles at {w['60 A, motor turning']:.0f} C with the motor turning,"
      f" {w['60 A, held still, shared by the pair']:.0f} C held still with the heat shared, and"
      f" {w['60 A, held still, one MOSFET takes it all']:.0f} C if one MOSFET takes it all.")
print(f"FINDING it gets {MOST:.0%} of the way there in about {rise_time:.1f} s, whichever case."
      f" With the frame at {T_FRAME_HOT:.0f} C instead, one MOSFET held still at 60 A passes {T_J_LIMIT:.0f} C"
      f" after {hot_sim:.1f} s.")

# ---------------------------------------------------------------- 4. the datasheet's curve
print("4. The MOSFET alone, case held at a fixed temperature: one heat capacity against datasheet diagram 4")
part = ([THETA_JC], [C_PACKAGE])
print(f"        model: {C_PACKAGE:.2f} J/C behind {THETA_JC} C/W, time constant {THETA_JC * C_PACKAGE * 1e3:.0f} ms")
model_z = {}
for pulse, curve in Z_CURVE:
    _, temp = simulate(part, 0.0, [0.0], [(pulse, constant(1.0))], step=pulse / 100)
    model_z[pulse] = temp[0, -1] / THETA_JC
    gap = abs(model_z[pulse] - curve) / curve
    word = "agrees" if gap < TOL_CURVE else f"model is {curve / model_z[pulse]:.1f} times too low"
    print(f"  INFO  {pulse * 1e3:6.0f} ms pulse: model reaches {model_z[pulse]:5.3f} of {THETA_JC} C/W, the curve reads about {curve:.2f}: {word}")
n_agree = sum(abs(model_z[p] - c) / c < TOL_CURVE for p, c in Z_CURVE)
print(f"FINDING {n_agree} of {len(Z_CURVE)} points agree within {TOL_CURVE:.0%}. The real junction heats much faster than one store")
print("        the size of the whole D2PAK: its silicon and the copper just under it fill first. That matters for")
print("        bursts under about a second; it does not move the steady temperatures in check 3, which set the")
print("        answer for this part. Not counted as a PASS or a FAIL. The curve was read off the drawn page.")

# ---------------------------------------------------------------- 5. sensitivity
print("5. Sensitivity: each assumed figure halved and doubled, the rest left alone. NOT checked.")
print(f"        Steady junction temperature at 60 A, and the longest 60 A burst under {T_J_LIMIT:.0f} C held still with")
print("        one MOSFET taking it all, starting from turning at 30 A.")
print(f"        {'':34s} {'path':>6s} {'60 A':>8s} {'60 A':>8s} {'60 A':>8s} {'one,':>9s}")
print(f"        {'':34s} {'C/W':>6s} {'turning':>8s} {'shared':>8s} {'one':>8s} {'<125 C':>9s}")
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
    temps = [settle(c, p["t_frame"], constant(x))[0] for x in (p60, p60_shared, p60_one)]
    n = longest_pulse(c, p["t_frame"], T_J_LIMIT, constant(p30), constant(p60_one), resolution=0.005)
    print(f"        {label:34s} {total:6.2f} " + " ".join(f"{x:6.0f} C" for x in temps) + f" {seconds_text(n):>9s}")
    return temps[2]


table = {"as assumed": table_row("as assumed", BASE)}
for key, name, fmt, scale in ROWS:
    for factor in (0.5, 2.0):
        p = dict(BASE, **{key: BASE[key] * factor})
        label = f"{name} {fmt.format(p[key] * scale)}"
        table[label] = table_row(label, p)
over = [k for k, v in table.items() if v > T_J_LIMIT]
print(f"FINDING of the assumed figures halved or doubled one at a time, {len(over)} push 60 A held still (one MOSFET)"
      f" past {T_J_LIMIT:.0f} C: " + ("; ".join(f"{k} ({table[k]:.0f} C)" for k in over) if over else "none") + ".")

# ---------------------------------------------------------------- the plot
lead, burst, tail = 2.0, 25.0, 15.0
start = settle(chain, T_FRAME, constant(p30))
segments = [(lead, constant(p30)), (burst, constant(p60_one)), (tail, constant(p30))]
t, temp = simulate(chain, T_FRAME, start, segments, step=0.01)
start_f = settle(chain, T_FRAME, turning(I_CONTINUOUS, r_on_follows))
t_f, temp_f = simulate(chain, T_FRAME, start_f, [(lead, turning(I_CONTINUOUS, r_on_follows)),
                                                 (burst, still(I_PEAK, 1.0, r_on_follows)),
                                                 (tail, turning(I_CONTINUOUS, r_on_follows))], step=0.01)
t -= lead
t_f -= lead
fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
for row, label in zip(temp, ("junction and package", "board under the MOSFET", "back copper island")):
    top.plot(t, row, label=label)
top.plot(t_f, temp_f[0], c="tab:blue", ls="--", lw=1, label="junction, on-resistance following temperature (not checked)")
t_rough = np.linspace(0.0, burst, 300)
t_end = T_FRAME + p60_one * r_total
top.plot(t_rough, t_end + (start[0] - t_end) * np.exp(-t_rough / tau_lumped), "k:", lw=1.2,
         label="thermal.py's path with one heat store")
top.axhline(T_J_MAX, c="tab:red", ls=":")
top.axhline(T_J_LIMIT, c="tab:orange", ls=":")
top.axhline(T_FRAME, c="gray", ls=":")
right = burst + tail
top.text(right, T_J_MAX - 6, "175 C: the datasheet's maximum", ha="right", fontsize=9)
top.text(right, T_J_LIMIT + 2, "125 C: our own limit", ha="right", fontsize=9)
top.text(right, T_FRAME - 6, "frame, held at 50 C", ha="right", fontsize=9)
top.annotate(f"settles at {t_end:.0f} C", (burst, t_end), (burst - 9, t_end + 14), arrowprops={"arrowstyle": "->"}, fontsize=9)
top.set(ylabel="temperature (C)", ylim=(40, 180),
        title=f"Turning at 30 A, then 60 A held still in one MOSFET for {burst:.0f} s, then back (IPB027N10N5, high side)")
top.legend(loc="upper left", fontsize=8)
watts = np.where((t >= 0) & (t < burst), p60_one, p30)
bottom.plot(t, watts, c="tab:red")
bottom.set(ylabel="heat in the MOSFET (W)", xlabel="time since the current went to 60 A (s)", ylim=(0, 20))
fig.tight_layout()
fig.savefig(HERE / "heat_path.png", dpi=110)

sys.exit(0 if ok else 1)
