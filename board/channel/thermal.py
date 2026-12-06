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

# ---- from the MOSFET's datasheet (Infineon IPB027N10N5, Final Data Sheet Rev. 2.4), since 2026-11-30 (../decisions.md, 34).
# 2026-11-27 to 11-30: TI CSD19536KTT, 2.4 mOhm, 1.7 at 125 C, 0.4 C/W, 175 C, 17 nC (decisions.md, 29).
# Until 2026-11-27: CSD19532Q5B, 4.9 mOhm, 1.75 at 125 C, 0.8 C/W, 150 C, 8.7 nC.
R_ON_25 = 2.7e-3        # ohm, maximum at 25 C with 10 V on the gate            [FET page 4, table 4, VGS = 10 V, ID = 100 A]
R_ON_HOT = 1.65         # times that at 125 C, from diagram 9's max curve        [FET page 8; 2.70 -> 4.45 mOhm, read off the drawn page]
THETA_JC = 0.6          # C/W, junction to case, maximum                        [FET page 3, table 3 (typical 0.4)]
T_J_MAX = 175.0         # C, absolute maximum junction temperature              [FET page 3, "Operating and storage temperature"]
Q_GD = 23e-9            # coulomb, gate-to-drain charge, typical                [FET page 4, table 5]
# ---- the board
R_SHUNT = 0.5e-3        # ohm
V_BUS = 50.4            # V, 12 cells fully charged
N_VIAS = 90             # per MOSFET, under its tab (layout.py puts 9 x 10 there)
VIA_DRILL, BOARD_THICK = 0.3e-3, 1.6e-3      # m
# ---- assumed: no datasheet behind these
PLATING = 25e-6         # m of copper on the wall of each via                   [assumed, typical]
K_COPPER = 390.0        # W/m/K, a physical constant for copper
F_PWM = 20e3            # Hz, switching frequency                               [assumed, placeholder]
I_GATE = 0.3            # A, gate drive current the driver is set to            [assumed setting]
PAD_THICK, PAD_K = 0.5e-3, 3.0   # m and W/m/K: the soft insulating pad         [assumed, typical]
# m2 of back copper pressing on the pad, per MOSFET (layout.py): the supply island is one piece under all three
# high-side tabs, 12 mm of it per column by 13.5 mm; each low-side island is 9.2 x 8.7 mm under the tab and 7.2 mm
# wide for 12.5 mm more up to the shunt (its bulge beside the ground vias left out).
ISLAND_HIGH, ISLAND_LOW = 12e-3 * 13.5e-3, 9.2e-3 * 8.7e-3 + 7.2e-3 * 12.5e-3
T_FRAME = 50.0          # C, the robot's frame on a warm day                    [assumed]
T_J_LIMIT = 125.0       # C, our own limit: where the hot factor was read       [design decision]

# N_VIAS above is what layout.py is asked for. check.py measures the board and passes what it found:
#   python3 thermal.py --vias=20     "the worst MOSFET has 20 vias that really touch the island on the back"
# so the temperatures below follow the copper that is there, not the number written here. Run with no
# argument, the number above is used.
VIAS_BY_HAND = 90       # the count the hand figure "90 side by side = 2.1 C/W" below was worked for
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
report(abs(c30 - 2.00) < 0.05, f"conduction at 30 A by hand: (30/sqrt 2)^2 x 2.7 mOhm x 1.65 = 2.00 W; computed {c30:.2f} W")

print("2. The path to the frame")
for name, island in (("high side", ISLAND_HIGH), ("low side", ISLAND_LOW)):
    links = path(island)
    total = sum(links.values())
    print(f"        {name}: " + ", ".join(f"{k} {v:.1f}" for k, v in links.items()) + f" = {total:.1f} C/W")
high = sum(path(ISLAND_HIGH).values())
if N_VIAS != VIAS_BY_HAND:
    print(f"        measured on the board: {N_VIAS} vias joined under the worst MOSFET, not the {VIAS_BY_HAND} the hand figure below is for")
report(abs(via_resistance() - 2.1) < 0.1, f"vias by hand: 1.6 mm / (390 x 0.0216 mm2) = 190 C/W each, 90 side by side = 2.1 C/W; computed {via_resistance():.1f}")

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

print("4. How long may 60 A last?")
# With the 5 x 6 mm MOSFETs (until 2026-11-27) the answer was "about a second turning, a third of a second held
# still": the steady temperature at 60 A was far over the limit, so only the heat stores bought time. With the D2PAK
# the steady temperature itself is under the limit in all three cases, and then no heat store is needed for the
# answer: 60 A may last as long as the frame stays at 50 C. The time it would take is printed only where needed.
PACKAGE = 10.06e-3 * 8.98e-3 * 4.44e-3 * 2.0e6   # J/C: the D2PAK's body (FET page 10: E, D, A, middle of each range) at 2 MJ/m3/C    [assumed, as sim/06]
BOARD = 9.40e-3 * 10.80e-3 * 1.6e-3 * 2.0e6      # J/C: the board under the tab land (FET page 10: F2 by F4), glass-epoxy at 2 MJ/m3/C  [assumed]
tau = high * (PACKAGE + BOARD)
for label, watts, limit in (
        ("60 A, motor turning (each MOSFET takes half)", (c60 + s60) / 2, T_J_LIMIT),
        ("60 A, motor held still, heat shared by the pair", 60.0 ** 2 * R_ON_25 * R_ON_HOT / 2, T_J_LIMIT),
        ("60 A, motor held still, one MOSFET takes it all", 60.0 ** 2 * R_ON_25 * R_ON_HOT, T_J_LIMIT)):
    steady = T_FRAME + watts * high
    if steady <= limit:
        text = "never reaches the limit"
    elif math.isinf(steady):
        text = "no path for the heat"
    else:
        start = T_FRAME + (c30 + s30) / 2 * high
        text = f"reaches the limit after about {-tau * math.log((steady - limit) / (steady - start)):.1f} s (time constant {tau:.1f} s)"
    report(steady <= limit, f"{label}: {watts:.1f} W x {high:.2f} C/W -> {steady:.0f} C steady (limit {limit:.0f}): {text}")
by_hand = 50 + 60 ** 2 * 2.7e-3 * 1.65 * (0.6 + 190 / 90 + 0.5e-3 / (3 * 12e-3 * 13.5e-3))
worst = T_FRAME + 60.0 ** 2 * R_ON_25 * R_ON_HOT * high
report(abs(worst - by_hand) < 1.0, f"worst case by hand: 50 + 60^2 x 2.7 mOhm x 1.65 x (0.6 + 190/90 + 0.5 mm / (3 x 12 x 13.5 mm2)) = {by_hand:.0f} C; computed {worst:.0f} C")
print("        sim/06_heat_path has the same answer with three heat stores instead of one path (the D2PAK case there).")
print("5. What this rests on")
print("        Assumed, with no datasheet: via plating 25 um, pad 0.5 mm at 3 W/m/K, frame 50 C, 20 kHz, 0.3 A gate drive.")
print("        Ignored: heat spreading sideways in the copper (helps), neighbours heating each other (hurts), and the frame")
print("        itself warming: the frame is taken to stay at 50 C whatever flows into it.")
sys.exit(0 if ok else 1)
