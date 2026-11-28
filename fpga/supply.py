#!/usr/bin/env python3
"""Can the board's 3.3 V supply feed an FPGA on the battery side, and what does that do to the gate driver's heat?

board/channel/fpga-plan.md, step 3. On this board 3.3 V comes from the buck regulator inside the gate driver
(DRV8353RS). Every milliamp is taken from the battery and part of it is lost as heat in the driver.

Sources (PDF pages): DRV = TI DRV8353 SLVSDY6A; ADC = TI ADS7038 SBAS979C; AMP = TI INA240 SBOS662C;
ISO = TI ISO776x SLLSER1H; UP = Lattice iCE40 UltraPlus FPGA-DS-02008 v2.4.

THE FPGA'S OWN CURRENT is not in its datasheet: Table 4.6 (UP page 32) gives only the current with no clock
running (75 uA typical in the core) and says "For more detail with your specific design, use the Power Calculator
tool". That tool is closed source. So the figure here comes from our own estimator, power/power.py: toggles counted
in simulation, fitted to published measurements of the same chip. Its estimate is about 2 mA; this budget uses its
CEILING, 23 mA, because the estimator leaves several things out (its own list says which).

Not covered: parts not yet chosen (the FPGA's flash chip, its oscillator, the watchdog), which get an assumed
allowance; the encoders' supply; the current of the FPGA's pins;
the buck regulator's efficiency at 50 V in, taken as TI's example figure; the 1.2 V regulator's own loss, which is
already inside the figures because a linear regulator passes its load current straight through from 3.3 V.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUCK_RATED = 0.350          # A: "350-mA" in the datasheet's text (DRV pages 1, 3); no table gives a rating
BUCK_LIMIT_MIN = 0.41       # A: where its current limit starts, least (DRV page 17)
EFFICIENCY = 0.86           # TI's example, DRV page 71                                        [assumed for this board]
THETA_JA = 24.7             # C/W (DRV page 11)
T_WARN_MIN = 130.0          # C (DRV page 16)
ASSUMED_IN_GATEDRIVE = 0.100    # A: what board/channel/gatedrive.py takes the 3.3 V load to be
SHARE = 0.8                 # use at most this much of the rating                              [design decision]

# (what, how many, amps each, where the figure is from). Maximum figures where the datasheet gives one.
LOADS = [
    ("converter ADS7038, analog supply", 2, 0.55e-3, "ADC page 6: most, at full speed, AVDD 3 V"),
    ("converter ADS7038, digital supply", 2, 0.56e-3, "ADC page 6: typical at 5 V; no figure at 3.3 V and no maximum"),
    ("current amplifier INA240", 3, 2.6e-3, "AMP page 5: most over temperature (given at a 5 V supply)"),
    ("isolator ISO7761, one side", 2, 10.3e-3, "ISO page 15: the larger side, most, worst resting state. Two parts: the plan's 6 to 8 signals"),
    ("status lights", 3, 2e-3, "no reference, design decision"),
    ("pull-up resistors, 10 kohm", 3, 0.33e-3, "3.3 V / 10 kohm"),
    ("FPGA core, running: the estimator's ceiling", 1, 23e-3, "power/power.py, 2026-11-28: estimate 1.7 to 2.2 mA, ceiling 22.6 mA"),
]
ALLOWANCE = 0.030           # A for the flash chip, the oscillator and the watchdog: none chosen yet        [assumed]

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


print("The 3.3 V supply with an FPGA on the battery side (hand calculation)")
known = 0.0
for what, n, each, src in LOADS:
    known += n * each
    print(f"        {n} x {each * 1e3:6.3f} mA = {n * each * 1e3:5.1f} mA  {what}  ({src})")
by_hand = 2 * 0.55 + 2 * 0.56 + 3 * 2.6 + 2 * 10.3 + 3 * 2 + 3 * 0.33 + 23
report(abs(known * 1e3 - by_hand) < 0.05, f"known loads: by hand 1.1 + 1.12 + 7.8 + 20.6 + 6 + 0.99 + 23 = {by_hand:.1f} mA; summed {known * 1e3:.1f} mA")
room = SHARE * BUCK_RATED - known
report(known + ALLOWANCE <= SHARE * BUCK_RATED, f"with {ALLOWANCE * 1e3:.0f} mA allowed for the flash chip, oscillator and watchdog: {(known + ALLOWANCE) * 1e3:.0f} mA, "
       f"against {SHARE * 100:.0f} % of the regulator's {BUCK_RATED * 1e3:.0f} mA = {SHARE * BUCK_RATED * 1e3:.0f} mA")
print(f"        the allowance could be as large as {room * 1e3:.0f} mA before that limit; the regulator's own current limit starts at {BUCK_LIMIT_MIN * 1e3:.0f} mA at the least")

# Heat in the driver: the regulator loses P_out / efficiency - P_out (DRV page 70, the equation for P_BUCK).
def loss(amps):
    return 3.3 * amps / EFFICIENCY - 3.3 * amps
per_100 = loss(0.1) * THETA_JA
out = subprocess.run([sys.executable, os.path.join(HERE, "..", "board", "channel", "gatedrive.py")], capture_output=True, text=True).stdout
found = re.search(r"driver junction at 20 kHz, maximum gate charge: (\d+) C", out)
base = float(found.group(1)) if found else float("nan")
total = known + ALLOWANCE
t_new = base + (loss(total) - loss(ASSUMED_IN_GATEDRIVE)) * THETA_JA
report(abs(per_100 - (3.3 * 0.1 / 0.86 - 0.33) * 24.7) < 0.01, f"by hand: each 100 mA of 3.3 V load costs (0.33 W / 0.86 - 0.33 W) x 24.7 C/W = {per_100:.1f} C in the driver")
report(found and t_new < T_WARN_MIN, f"driver junction: gatedrive.py's {base:.0f} C assumes 100 mA; with {total * 1e3:.0f} mA it is {t_new:.0f} C, under the {T_WARN_MIN:.0f} C warning point")
t_full = base + (loss(BUCK_RATED) - loss(ASSUMED_IN_GATEDRIVE)) * THETA_JA
print(f"        even the regulator's whole {BUCK_RATED * 1e3:.0f} mA would make it {t_full:.0f} C: the driver's heat comes from driving the gates, not from the 3.3 V load")
print("        NOT MEASURED: the FPGA's current is our own estimate from simulation (power/power.py), not a reading from a chip.")
sys.exit(0 if ok else 1)
