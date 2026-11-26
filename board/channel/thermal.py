#!/usr/bin/env python3
"""Where the heat goes: a hand calculation for the prototype channel.

This is arithmetic, not a simulation. It answers three questions:
  1. How much heat do the MOSFETs make at 30 A (all day) and 60 A (peak)?
  2. How hot does a MOSFET's inside (its "junction") get, given the path
     the heat takes to the robot's frame?
  3. Which link in that path matters most?

The path, for a MOSFET soldered on the front of the board:
  junction -> its metal pad -> copper-plated holes (vias) through the
  board -> a copper island on the back -> a soft insulating pad ->
  the frame.
Each link has a "thermal resistance" in degrees C per watt: push 1 W
through 10 C/W and the hot end sits 10 C above the cold end.

Figures marked [FET] are read from the MOSFET's datasheet (see
../datasheet-log.md). Figures marked [assumed] are design choices or
typical values with NO datasheet behind them. They are the weak part of
this calculation and are printed as such.
"""
import math
import sys

# ---- from the MOSFET's datasheet (TI CSD19532Q5B, SLPS414B)
R_ON_25 = 4.9e-3        # ohm, maximum at 25 C with 10 V on the gate            [FET page 3]
R_ON_HOT = 1.75         # times that at 125 C, read by eye from figure 8         [FET page 6]
THETA_JC = 0.8          # C/W, junction to case, maximum                        [FET page 1]
T_J_MAX = 150.0         # C, absolute maximum junction temperature              [FET page 1]
Q_GD = 8.7e-9           # coulomb, gate-to-drain charge                         [FET page 1]
# ---- the board
R_SHUNT = 0.5e-3        # ohm
V_BUS = 50.4            # V, 12 cells fully charged
N_VIAS = 25             # per MOSFET, under its drain pad (layout.py puts them there)
VIA_DRILL, BOARD_THICK = 0.3e-3, 1.6e-3      # m
# ---- assumed: no datasheet behind these
PLATING = 25e-6         # m of copper on the wall of each via                   [assumed, typical]
K_COPPER = 390.0        # W/m/K, a physical constant for copper
F_PWM = 20e3            # Hz, switching frequency                               [assumed, placeholder]
I_GATE = 0.3            # A, gate drive current the driver is set to            [assumed setting]
PAD_THICK, PAD_K = 0.5e-3, 3.0   # m and W/m/K: the soft insulating pad         [assumed, typical]
ISLAND_HIGH, ISLAND_LOW = 7.2e-3 * 5.6e-3, 7.2e-3 * 12e-3    # m2 of back copper pressing on the pad
T_FRAME = 50.0          # C, the robot's frame on a warm day                    [assumed]
T_J_LIMIT = 125.0       # C, our own limit: where the 1.75 factor was read      [design decision]

# N_VIAS above is what layout.py is asked for. check.py measures the board and passes what it found:
#   python3 thermal.py --vias=20     "the worst MOSFET has 20 vias that really touch the island on the back"
# so the temperatures below follow the copper that is there, not the number written here. Run with no
# argument, the number above is used.
VIAS_BY_HAND = 25       # the count the hand figure "25 side by side = 7.6 C/W" below was worked for
for _arg in sys.argv[1:]:
    if _arg.startswith("--vias="):
        N_VIAS = int(_arg[len("--vias="):])

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def via_resistance():
    wall = math.pi * ((VIA_DRILL / 2) ** 2 - (VIA_DRILL / 2 - PLATING) ** 2)     # copper cross-section of one via
    return BOARD_THICK / (K_COPPER * wall) / N_VIAS if N_VIAS > 0 else float("inf")     # no vias: no path this way


def path(island):
    return {"junction to pad": THETA_JC, "vias through the board": via_resistance(), "insulating pad": PAD_THICK / (PAD_K * island)}


def losses(i_peak):
    """Heat in one half-bridge (two MOSFETs and a shunt) for a sine-wave current of amplitude i_peak, motor turning."""
    i_rms = i_peak / math.sqrt(2)
    conduction = i_rms ** 2 * R_ON_25 * R_ON_HOT              # always in one MOSFET or the other
    t_switch = Q_GD / I_GATE                                  # time the MOSFET spends half-on at each edge
    switching = 0.5 * V_BUS * (2 * i_peak / math.pi) * (2 * t_switch) * F_PWM
    shunt = i_rms ** 2 * R_SHUNT * 0.5                        # the shunt carries current about half the time
    return conduction, switching, shunt


print("Heat in the prototype channel (hand calculation)")
print("1. How much heat")
for label, amps in (("30 A, all day", 30.0), ("60 A, a few seconds", 60.0)):
    c, s, sh = losses(amps)
    print(f"        {label}: per half-bridge {c:.1f} W conduction + {s:.1f} W switching + {sh:.2f} W shunt; whole channel {3 * (c + s + sh):.0f} W")
c30, s30, _ = losses(30.0)
report(abs(c30 - 3.86) < 0.05, f"conduction at 30 A by hand: (30/sqrt 2)^2 x 4.9 mOhm x 1.75 = 3.86 W; computed {c30:.2f} W")

print("2. The path to the frame")
for name, island in (("high side", ISLAND_HIGH), ("low side", ISLAND_LOW)):
    links = path(island)
    total = sum(links.values())
    print(f"        {name}: " + ", ".join(f"{k} {v:.1f}" for k, v in links.items()) + f" = {total:.1f} C/W")
high = sum(path(ISLAND_HIGH).values())
if N_VIAS != VIAS_BY_HAND:
    print(f"        measured on the board: {N_VIAS} vias joined under the worst MOSFET, not the {VIAS_BY_HAND} the hand figure below is for")
report(abs(via_resistance() - 7.6) < 0.3, f"vias by hand: 1.6 mm / (390 x 0.0216 mm2) = 190 C/W each, 25 side by side = 7.6 C/W; computed {via_resistance():.1f}")

print("3. Junction temperature, frame at %.0f C, worst MOSFET (high side)" % T_FRAME)
cases = [
    ("30 A, motor turning (each MOSFET takes half)", (c30 + s30) / 2, T_J_LIMIT),
    ("30 A, motor held still, heat shared by the pair", 30.0 ** 2 * R_ON_25 * R_ON_HOT / 2, T_J_LIMIT),
    ("30 A, motor held still, one MOSFET takes it all", 30.0 ** 2 * R_ON_25 * R_ON_HOT, T_J_MAX),
]
for label, watts, limit in cases:
    t_j = T_FRAME + watts * high
    report(t_j <= limit, f"{label}: {watts:.1f} W x {high:.1f} C/W -> {t_j:.0f} C (limit {limit:.0f})")
c60, s60, _ = losses(60.0)
p60 = (c60 + s60) / 2
steady = T_FRAME + p60 * high
print(f"        60 A, motor turning: {p60:.1f} W per MOSFET. If it lasted for ever: {steady:.0f} C. It must not last.")

print("4. How long may 60 A last? A rough estimate")
# Something that heats up needs energy to do it: its "heat capacity", in joules per degree. A hot spot with heat
# capacity C behind a thermal resistance R warms towards its final temperature with time constant R x C, the same
# shape as a capacitor charging through a resistor.
# What warms up with the MOSFET: its own package, and the piece of board directly under it. Sizes are rough.
PACKAGE = 5e-3 * 6e-3 * 1e-3 * 4.0e6        # m3 x J/m3/K: a 5 x 6 x 1 mm package, taken as mostly copper and moulding  [assumed]
BOARD = 7e-3 * 6e-3 * 1.6e-3 * 2.0e6        # the board under it: glass-epoxy at about 2 MJ/m3/K                           [assumed]
capacity = PACKAGE + BOARD
tau = high * capacity
start = T_FRAME + (c30 + s30) / 2 * high     # already warm from running at 30 A


def seconds_to(limit):
    if math.isinf(steady):               # no vias at all: there is no finite answer, and nan fails the comparison below
        return float("nan")
    return -tau * math.log((steady - limit) / (steady - start)) if steady > limit else float("inf")


print(f"        heat capacity about {capacity:.2f} J/C, so the time constant is {high:.1f} C/W x {capacity:.2f} J/C = {tau:.1f} s")
print(f"        starting from {start:.0f} C (steady at 30 A) and heading for {steady:.0f} C:")
print(f"        it passes {T_J_LIMIT:.0f} C after about {seconds_to(T_J_LIMIT):.1f} s, and {T_J_MAX:.0f} C after about {seconds_to(T_J_MAX):.0f} s")
by_hand = -(12.5 * 0.25) * math.log((154 - 125) / (154 - 78))
report(abs(seconds_to(T_J_LIMIT) - by_hand) < 0.5, f"by hand: -(12.5 x 0.25) x ln((154 - 125) / (154 - 78)) = {by_hand:.1f} s; computed {seconds_to(T_J_LIMIT):.1f} s")
print("        So 'a few seconds' at 60 A means about three, from a warm start, on this heat path.")
print("        SUPERSEDED: this is one resistance and one heat store, with the motor turning. sim/06_heat_path splits the")
print("        path into three stores and adds the motor held still: about 1.3 s turning, a third of a second or less held still.")
print("        This is the least certain figure here: the heat capacity is a guess at sizes and materials.")
print("5. What this rests on")
print("        Assumed, with no datasheet: via plating 25 um, pad 0.5 mm at 3 W/m/K, frame 50 C, 20 kHz, 0.3 A gate drive.")
print("        Ignored: heat spreading sideways in the copper (helps), neighbours heating each other (hurts).")
sys.exit(0 if ok else 1)
