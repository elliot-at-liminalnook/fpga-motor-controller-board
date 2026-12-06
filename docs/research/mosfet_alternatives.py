#!/usr/bin/env python3
"""Cheaper MOSFETs in place of the CSD19536KTT: each candidate run through the board's own heat sums.

The study is mosfet-alternatives.md beside this file (2026-11-30). This script does three things, and fails if any
goes wrong:

  1. It runs board/channel/thermal.py and gatedrive.py and reads their answers for the part on the board today
     (the IPB027N10N5 since 2026-11-30, the owner's choice from this study: board/decisions.md, 34). Its own copy
     of their sums must give the same answers, to within 1 C. So if the board's sums change, this study fails
     until it is brought up to date. The board takes the rise in resistance from Infineon's "max" curve (1.65);
     the study's table took every part's typical curve (1.56 for this one), so the two rows differ by 3 C.
  2. It works one candidate out by hand (the IPB027N10N5), typed out below, and compares that with the computed
     figure.
  3. It prints, for every candidate, three figures that the board's sums give for the CSD19536KTT:
       - the hottest MOSFET: 60 A with the motor held still and one MOSFET carrying it all (our limit 125 C);
       - one switching edge's heat: 60 A, motor turning, per half-bridge;
       - the gate driver's own temperature at 20 kHz (its thermal warning starts at 130 C at the earliest).

Every figure for a candidate was read from its datasheet on 2026-11-30; the page is beside it. Where a datasheet
gives only a typical gate charge and no maximum, the typical one is used and the line says so: the true maximum
is higher, so the driver figure is then too kind.

Not covered:
  - Whether the part fits the board's solder pads. The D2PAK parts probably do; the D2PAK-7 and TOLL parts do not.
  - The TOLL parts are worked with the D2PAK's copper and vias under them. A TOLL's tab is smaller, so fewer vias
    fit and the real figure is hotter.
  - The battery switch, which holds its MOSFET half-on while the capacitors charge, needs its own check against
    each part's safe operating area.
  - The rise in resistance at 125 C is read by eye from a curve for nearly every part (about +-0.1).
"""
import math
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CHANNEL = ROOT / "board" / "channel"

# ---- the board, as in board/channel/thermal.py and gatedrive.py on 2026-11-30
VIA_DRILL, PLATING, BOARD_THICK, K_COPPER, N_VIAS = 0.3e-3, 25e-6, 1.6e-3, 390.0, 90
PAD = 0.5e-3 / (3.0 * 12e-3 * 13.5e-3)        # the insulating pad under the high-side island, C/W
T_FRAME, V_BUS, F_PWM, I_GATE = 50.0, 50.4, 20e3, 0.3
T_LIMIT, T_DRIVER_WARN = 125.0, 130.0
THETA_JA_DRV, I_VM, I_VDRAIN, I_3V3, EFF, T_AMB = 24.7, 13e-3, 4e-3, 0.1, 0.86, 60.0

VIAS = BOARD_THICK / (K_COPPER * math.pi * ((VIA_DRILL / 2) ** 2 - (VIA_DRILL / 2 - PLATING) ** 2)) / N_VIAS

# ---- the candidates. Columns:
#   rds    maximum on-resistance at 25 C, 10 V on the gate (mohm)
#   hot    how much that rises by 125 C (ratio; read from a curve unless the note says "table")
#   rth    junction to case (C/W; the maximum, or the only value given)
#   qg     total gate charge to 10 V (nC; the maximum, or the typical where qg_max is False)
#   qgd    gate-to-drain charge, typical (nC)
#   tj     highest junction temperature allowed (C)
# Each tuple ends with the pages these came from: rds, hot, rth, qg, qgd.
CANDIDATES = [
    # mpn                  package    rds   hot   rth   qg   qg_max qgd   tj   pages (rds, hot, rth, qg, qgd)
    ("IPB027N10N5 (board)", "D2PAK",  2.7,  1.65, 0.6,  139, True,  23,   175, "4, 8 (max curve), 3, 4, 4"),
    ("CSD19536KTT (before)", "D2PAK", 2.4,  1.7,  0.4,  153, True,  17,   175, "TI SLPS540C: 3, 5, 3, 3, 3"),
    ("IPB027N10N5ATMA1",   "D2PAK",   2.7,  1.56, 0.6,  139, True,  23,   175, "4, 8, 3, 4, 4"),
    ("IPB035N10NF2SATMA1", "D2PAK",   3.5,  1.6,  0.7,  104, True,  14.2, 175, "4, 8, 3, 5, 5"),
    ("IPB042N10N3G",       "D2PAK",   4.2,  1.62, 0.7,  117, True,  16,   175, "3, 7, 3, 4, 4"),
    ("CRSS028N10N",        "D2PAK",   2.8,  1.6,  0.55, 169, False, 30,   150, "2, 4, 2, 2, 2"),
    ("NCEP026N10D",        "D2PAK",   2.6,  1.6,  0.5,  240, False, 60,   175, "2, 3, 2, 2, 2"),
    ("NCEP023N10D",        "D2PAK",   2.3,  1.62, 0.44, 252, False, 63,   175, "2, 3, 2, 2, 2"),
    ("SFB024N100C3",       "D2PAK",   2.4,  1.59, 0.54, 245, False, 56,   150, "2, 3, 2, 2, 2"),
    ("LWT1H02H5",          "D2PAK",   2.5,  1.48, 0.5,  112, False, 22,   150, "2, 3, 1, 2, 2"),
    ("MDE10N026RH",        "D2PAK",   2.6,  1.67, 0.36, 147, False, 28,   175, "2, 3, 1, 2, 2"),
    ("STB15810",           "D2PAK",   3.9,  1.65, 0.6,  117, False, 26,   175, "4, 7, 3, 4, 4"),
    ("NTB004N10G",         "D2PAK",   4.2,  1.64, 0.44, 175, False, 40.8, 175, "2, 3, 1, 2, 2"),
    ("HYG028N10NS1B",      "D2PAK",   3.3,  1.48, 0.5,  176, False, 48,   175, "2, 5, 2, 3, 3"),
    ("IPB017N10N5",        "D2PAK-7", 1.7,  1.5,  0.4,  210, True,  34,   175, "4, 8, 3, 4, 4"),
    ("HYG016N10NS1B6",     "D2PAK-7", 1.8,  1.65, 0.4,  220, False, 50,   175, "2, 5, 2, 3, 3"),
    ("LWT1H02HB",          "D2PAK-7", 2.3,  1.6,  0.5,  112, False, 22,   150, "2, 3, 1, 2, 2"),
    ("IPT015N10NF2SATMA1", "TOLL",    1.5,  1.6,  0.5,  242, True,  32,   175, "4, 8, 3, 4, 4"),
    ("HYG016N10NS1TA",     "TOLL",    1.6,  1.6,  0.35, 217, False, 47,   175, "2, 5, 2, 3, 3"),
    ("HYG015N10NS1TA",     "TOLL",    1.5,  1.6,  0.35, 205, False, 50,   175, "2, 5, 2, 3, 3"),
    ("NCEP020N10LL",       "TOLL",    2.0,  1.65, 0.38, 252, False, 63,   175, "2, 3, 1, 2, 2"),
    ("CRSZ025N10NZ",       "TOLL",    2.5,  1.6,  0.46, 254, True,  30,   150, "2, 4, 2, 2, 2"),
    ("AOTL66912",          "TOLLA",   1.7,  1.62, 0.3,  220, True,  31,   175, "2, 2 (table), 1, 2, 2"),
    ("MDT10N023RH",        "TOLL",    2.3,  1.7,  0.34, 167, False, 33,   175, "3, 4, 2, 3, 3"),
    ("FDBL86062-F085",     "TOLL",    2.0,  1.7,  0.35, 124, True,  20,   175, "2, 6, 2, 2, 2"),
    ("IAUT300N10S5N015",   "TOLL",    1.5,  1.6,  0.4,  216, True,  33,   175, "2, 5, 2, 3, 3"),
]

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def figures(rds, hot, rth, qg, qgd):
    """(hottest MOSFET C, switching W per half-bridge at 60 A, driver C), by the board's sums."""
    r_hot = rds * 1e-3 * hot
    one_fet = T_FRAME + 60.0 ** 2 * r_hot * (rth + VIAS + PAD)                      # thermal.py section 4, last case
    switching = 0.5 * V_BUS * (2 * 60.0 / math.pi) * (2 * qgd * 1e-9 / I_GATE) * F_PWM  # thermal.py losses()
    i_gate = 3 * qg * 1e-9 * F_PWM                                                   # gatedrive.py driver()
    watts = i_gate * 2 * V_BUS + i_gate * V_BUS + I_VM * V_BUS + I_VDRAIN * V_BUS + (3.3 * I_3V3 / EFF - 3.3 * I_3V3)
    return one_fet, switching, T_AMB + THETA_JA_DRV * watts


def board_says(script, pattern):
    out = subprocess.run([sys.executable, str(CHANNEL / script)], capture_output=True, text=True, cwd=CHANNEL).stdout
    m = re.search(pattern, out)
    return float(m.group(1)) if m else None


print("Cheaper MOSFETs: each candidate through the board's own heat sums (mosfet-alternatives.md)")
print("1. The same sums as the board's own scripts, for the part on the board today")
one, sw, drv = figures(*CANDIDATES[0][2:5], CANDIDATES[0][5], CANDIDATES[0][7])
t_one = board_says("thermal.py", r"one MOSFET takes it all: [\d.]+ W x [\d.]+ C/W -> (\d+) C steady")
t_sw = board_says("thermal.py", r"60 A, a few seconds: per half-bridge [\d.]+ W conduction \+ ([\d.]+) W switching")
t_drv = board_says("gatedrive.py", r"IPB027N10N5, maximum: .*junction (\d+) C")
report(None not in (t_one, t_sw, t_drv) and abs(one - t_one) < 1 and abs(sw - t_sw) < 0.1 and abs(drv - t_drv) < 1,
       f"IPB027N10N5 as the board has it: hottest MOSFET {one:.0f} C (thermal.py {t_one}), switching {sw:.1f} W (thermal.py {t_sw}), "
       f"driver {drv:.0f} C (gatedrive.py {t_drv})")

print("2. One candidate by hand: the IPB027N10N5")
hand = 50 + 60 ** 2 * 2.7e-3 * 1.56 * (0.6 + 190 / 90 + 0.5e-3 / (3 * 12e-3 * 13.5e-3))
c = next(x for x in CANDIDATES if x[0] == "IPB027N10N5ATMA1")
computed = figures(*c[2:5], c[5], c[7])[0]
report(abs(computed - hand) < 1.0,
       f"50 + 60^2 x 2.7 mOhm x 1.56 x (0.6 + 190/90 + 0.5 mm / (3 x 12 x 13.5 mm2)) = {hand:.0f} C by hand; computed {computed:.0f} C")

print("3. Every candidate (limits: 125 C for the MOSFET, 130 C for the driver)")
print(f"        {'part':20} {'package':8} {'hottest':>8} {'switching':>9} {'driver':>7}  datasheet pages (rds, hot, rth, qg, qgd)")
for mpn, pkg, rds, hot, rth, qg, qg_max, qgd, tj, pages in CANDIDATES:
    one, sw, drv = figures(rds, hot, rth, qg, qgd)
    notes = [] if qg_max else ["typical gate charge only"]
    if tj < 175:
        notes.append(f"rated to {tj} C")
    if pkg != "D2PAK":
        notes.append("new footprint")
    flags = ("over 125 C " if one > T_LIMIT else "") + ("driver over 130 C " if drv > T_DRIVER_WARN else "")
    print(f"        {mpn:20} {pkg:8} {one:6.0f} C {sw:7.1f} W {drv:5.0f} C  {pages}"
          + (f"   [{flags.strip()}]" if flags else "") + (f" ({'; '.join(notes)})" if notes else ""))
print("        Not covered: the solder pads; the TOLL parts' smaller tab (worked here on the D2PAK's copper); the battery")
print("        switch's safe operating area; resistance at 125 C read by eye from a curve for most parts.")
sys.exit(0 if ok else 1)
