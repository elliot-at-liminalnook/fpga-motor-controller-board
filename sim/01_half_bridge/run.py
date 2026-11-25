#!/usr/bin/env python3
"""Run lesson 01 and compare the simulation against hand calculations.

The point of this script is the comparison: a simulation is only trusted
here once it agrees with a number worked out by hand.
"""
import pathlib
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).parent

# These must match the .param lines in half_bridge.cir
VBUS, FSW, DUTY, RPH, LPH = 24.0, 20e3, 0.7, 0.5, 500e-6
TOLERANCE = 0.05  # 5 %

# --- Hand calculations -------------------------------------------------
# Average switch-node voltage is duty * Vbus. The far end of the phase sits
# at Vbus / 2, so the average voltage across the phase is the difference.
# In steady state the inductor drops no average voltage, so I = V / R.
i_avg_expected = (DUTY * VBUS - VBUS / 2) / RPH

# While the high switch is on, the inductor sees roughly Vbus * (1 - duty)
# more than its average, for a time duty / fsw. dI = V * dt / L.
i_ripple_expected = VBUS * DUTY * (1 - DUTY) / (LPH * FSW)

# --- Simulation --------------------------------------------------------
subprocess.run(
    ["ngspice", "-b", "half_bridge.cir"], cwd=HERE, check=True, capture_output=True
)
data = np.loadtxt(HERE / "out.dat")
t, v_sw, i_ph = data[:, 0], data[:, 1], data[:, 3]

settled = t > 7e-3  # last millisecond, well past the L/R time constant of 1 ms
i_avg = np.trapezoid(i_ph[settled], t[settled]) / (t[settled][-1] - t[settled][0])
i_ripple = i_ph[settled].max() - i_ph[settled].min()

# --- Plot --------------------------------------------------------------
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9, 8))
ax1.plot(t * 1e3, i_ph)
ax1.axhline(i_avg_expected, ls="--", c="gray", label="hand calculation")
ax1.set(xlabel="time (ms)", ylabel="phase current (A)", title="Current builds up over a few L/R time constants")
ax1.legend()
zoom = t > 7.9e-3
ax2.plot(t[zoom] * 1e3, v_sw[zoom])
ax2.set(xlabel="time (ms)", ylabel="switch node (V)", title="Switch node: a square wave between 0 V and the bus")
ax3.plot(t[zoom] * 1e3, i_ph[zoom])
ax3.set(xlabel="time (ms)", ylabel="phase current (A)", title="Zoomed in: the current ripple at the PWM frequency")
fig.tight_layout()
fig.savefig(HERE / "half_bridge.png", dpi=110)

# --- Verdict -----------------------------------------------------------
ok = True
for name, got, want in [
    ("average current (A)", i_avg, i_avg_expected),
    ("ripple, peak to peak (A)", i_ripple, i_ripple_expected),
]:
    err = abs(got - want) / want
    passed = err < TOLERANCE
    ok &= passed
    print(f"{'PASS' if passed else 'FAIL'}  {name:26s} sim {got:6.3f}  hand {want:6.3f}  diff {err:5.1%}")
sys.exit(0 if ok else 1)
