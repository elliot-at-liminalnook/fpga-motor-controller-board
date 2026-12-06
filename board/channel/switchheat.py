#!/usr/bin/env python3
"""Heat in the battery entry's two MOSFETs: a hand calculation, the same method as thermal.py.

The battery switch (Infineon IPB020N10N5LF) and the reverse-battery MOSFET (Infineon IPB027N10N5) both carry the whole
battery current whenever the board runs, fully on (decisions.md, 33 row k, and 34). thermal.py covers only the
bridge's six. This script asks, for each of the two: how hot does its junction get, steady, with the frame at 50 C?

The heat path, as thermal.py's: junction -> its tab -> down through the board -> the copper area of the drain's net on
the back -> the soft insulating pad -> the frame. Down through the board it has two ways side by side:
  - the vias under the tab, if there are any (check.py counts them on the board and passes the count);
  - the board's glass-epoxy under the tab itself, 1.6 mm of it.
Until 2026-11-30 there were no vias under these two tabs (layout.py kept vias out of the parts' outlines), so all the
heat had to cross the glass-epoxy. Section 3 prints what that gave.

The current: 30 A all day and 60 A for a few seconds, the figures blocks.py checks the battery fuse against. They are
the phase current's figures (features.md, row O). The battery current is smaller: with the motor taking power, at
most about 0.87 of the phase current's amplitude (3/2 x 1/sqrt 3: the most voltage the bridge can put on a phase).
Using the phase figures is on the safe side. Braking current flows the other way through the same parts, with the
same heat.

Run with no argument, it uses the numbers layout.py is asked for. check.py measures the board and passes:
  python3 switchheat.py --vias-switch=90 --vias-reverse=90 --island-switch=160 --island-reverse=160
(vias that are under each tab and on its drain's net; mm2 of the drain net's copper poured on the back round the tab).

Not covered: heat spreading sideways in the copper (helps); the shunt, fuse and bulk capacitors beside them warming
them (hurts); the frame warming; the 60 A case's time (taken as steady, the worst); any heat store.
"""
import math
import sys

# ---- the two MOSFETs, from their data sheets (LCSC's copies of Infineon's: board/datasheet-log.md)
PARTS = {
    "battery switch": dict(
        value="IPB020N10N5LF",
        r_on=2.0e-3,      # ohm, most, 10 V on the gate, 100 A          [Rev. 2.1 page 4]
        hot=1.54,         # times that at 125 C                         [page 8, diagram 9: the only (typical) curve, read off the page at 150 dpi]
        theta_jc=0.4,     # C/W, junction to case, most                 [page 3]
        tab=(9.40e-3, 10.80e-3),   # m, the tab land, F2 by F4          [page 10]
        tj_max=150.0),    # C                                           [page 3]
    "reverse-battery MOSFET": dict(
        value="IPB027N10N5",
        r_on=2.7e-3,      # ohm, most                                   [Rev. 2.4 page 4]
        hot=1.65,         # diagram 9's max curve, as thermal.py        [page 8]
        theta_jc=0.6,     # C/W                                         [page 3]
        tab=(9.40e-3, 10.80e-3),   # m                                  [page 10]
        tj_max=175.0),    # C                                           [page 3]
}
# ---- the board, as thermal.py
VIA_DRILL, PLATING, BOARD_THICK, K_COPPER = 0.3e-3, 25e-6, 1.6e-3, 390.0
K_FR4 = 0.3              # W/m/K, glass-epoxy through its thickness     [assumed, typical]
PAD_THICK, PAD_K = 0.5e-3, 3.0                                          # [assumed, as thermal.py]
ISLAND_MOST = 12e-3 * 13.5e-3   # m2: the most back copper counted against the pad, the bridge's high-side figure
                                # (thermal.py ISLAND_HIGH): heat does not spread far in thin copper. No reference, design decision.
T_FRAME = 50.0           # C                                            [assumed, as thermal.py]
T_J_LIMIT = 125.0        # C, our own limit, as thermal.py              [design decision]
CURRENTS = (("30 A, all day", 30.0), ("60 A, a few seconds (taken as steady)", 60.0))

vias = {"battery switch": 90, "reverse-battery MOSFET": 90}             # what layout.py is asked for (10 x 9 under each tab)
island = {"battery switch": ISLAND_MOST, "reverse-battery MOSFET": ISLAND_MOST}
for arg in sys.argv[1:]:
    key, _, value = arg.partition("=")
    name = {"--vias-switch": "battery switch", "--vias-reverse": "reverse-battery MOSFET",
            "--island-switch": "battery switch", "--island-reverse": "reverse-battery MOSFET"}.get(key)
    if name is None:
        raise SystemExit(f"unknown argument {arg}")
    if key.startswith("--vias"):
        vias[name] = int(value)
    else:
        island[name] = min(float(value) * 1e-6, ISLAND_MOST)
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def one_via():
    wall = math.pi * ((VIA_DRILL / 2) ** 2 - (VIA_DRILL / 2 - PLATING) ** 2)
    return BOARD_THICK / (K_COPPER * wall)


def through_board(part, n_vias):
    """C/W from the tab's land to the back: the vias and the glass-epoxy under the land, side by side."""
    w, h = part["tab"]
    glass = BOARD_THICK / (K_FR4 * w * h)
    if n_vias <= 0:
        return glass
    return 1 / (n_vias / one_via() + 1 / glass)


def path(part, n_vias, area):
    return part["theta_jc"] + through_board(part, n_vias) + PAD_THICK / (PAD_K * area)


print("Heat in the battery entry's two MOSFETs (hand calculation, as thermal.py)")
print("1. The path to the frame")
for name, part in PARTS.items():
    print(f"        {name} ({part['value']}): junction to tab {part['theta_jc']}, through the board {through_board(part, vias[name]):.2f} "
          f"({vias[name]} vias beside the glass-epoxy under the tab), pad {PAD_THICK / (PAD_K * island[name]):.2f} over {island[name] * 1e6:.0f} mm2 "
          f"= {path(part, vias[name], island[name]):.2f} C/W")
glass_by_hand = 1.6e-3 / (0.3 * 9.4e-3 * 10.8e-3)
report(abs(through_board(PARTS["battery switch"], 0) - glass_by_hand) < 0.01 and abs(glass_by_hand - 52.5) < 0.1,
       f"glass-epoxy under a tab by hand: 1.6 mm / (0.3 W/m/K x 9.4 x 10.8 mm2) = {glass_by_hand:.1f} C/W; computed {through_board(PARTS['battery switch'], 0):.1f}")

print("2. Junction temperature, frame at %.0f C" % T_FRAME)
for name, part in PARTS.items():
    for label, amps in CURRENTS:
        watts = amps ** 2 * part["r_on"] * part["hot"]
        t_j = T_FRAME + watts * path(part, vias[name], island[name])
        limit = min(T_J_LIMIT, part["tj_max"])
        report(t_j <= limit, f"{name} ({part['value']}), {label}: {amps:.0f}^2 x {part['r_on'] * 1e3:.1f} mOhm x {part['hot']} = {watts:.1f} W "
                             f"x {path(part, vias[name], island[name]):.2f} C/W -> {t_j:.0f} C (limit {limit:.0f})")
by_hand = 50 + 60 ** 2 * 2.0e-3 * 1.54 * (0.4 + 1 / (90 / (1.6e-3 / (390 * math.pi * (0.15e-3 ** 2 - 0.125e-3 ** 2))) + 1 / 52.5) + 0.5e-3 / (3 * 162e-6))
# The part's own figures, not the 2.0 and 1.54 typed above: otherwise a wrong figure in PARTS would pass this line
# (planted.py's switch_heat_resistance found exactly that on 2026-11-30).
sw = PARTS["battery switch"]
computed = T_FRAME + 60 ** 2 * sw["r_on"] * sw["hot"] * path(sw, 90, ISLAND_MOST)
report(abs(computed - by_hand) < 0.5,
       f"battery switch at 60 A by hand, 90 vias: 50 + 60^2 x 2.0 mOhm x 1.54 x (0.4 + (90 vias of 190 C/W beside 52.5 C/W) + 0.5 mm / (3 x 162 mm2)) "
       f"= {by_hand:.0f} C; computed {computed:.0f} C")

print("3. For comparison: no vias under the tabs (the board until 2026-11-30). Heat spreading in the front copper to the vias")
print("   outside the parts' outlines is left out, so the true figures were lower; how much lower was not worked out.")
for name, part in PARTS.items():
    watts = 30.0 ** 2 * part["r_on"] * part["hot"]
    print(f"        {name}, 30 A all day: {watts:.1f} W x {path(part, 0, ISLAND_MOST):.1f} C/W -> {T_FRAME + watts * path(part, 0, ISLAND_MOST):.0f} C")
print("        Assumed, with no datasheet: glass-epoxy 0.3 W/m/K, via plating 25 um, pad 0.5 mm at 3 W/m/K, frame 50 C;")
print("        battery current taken as the phase current's 30 A / 60 A (it is at most about 0.87 of that).")
sys.exit(0 if ok else 1)
