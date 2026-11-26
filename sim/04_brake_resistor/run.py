#!/usr/bin/env python3
"""Run lesson 04 and compare the simulation against hand calculations.

Two runs of the same circuit: a steady current flowing back into the bus
capacitor, first with no brake resistor and then with one. Each number
is worked out by hand and then measured from the simulation.
"""
import math
import pathlib
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).parent

# These must match the .param lines in brake_resistor.cir
CBUS, VSTART, IBRAKE = 880e-6, 50.4, 10.0
VON, VOFF, RBRAKE = 60.0, 56.0, 4.0  # RBRAKE is the run 2 value
# The ceiling: the gate driver's recommended maximum supply, DRV8353RS
# datasheet SLVSDY6A page 11 (9 to 75 V). board/STATUS.md and board/bom.md
# use the same figure.
VRATED = 75.0
# The same driver's absolute maximum, page 10. Past this it may be damaged.
# Printed beside the 75 V figures by hand calculation only, not simulated.
VABSMAX = 80.0

# The example flywheel. Used in hand calculations only; it is not in the circuit.
J_FLYWHEEL = 1e-3  # moment of inertia, kg m^2: about a 1 kg solid disc 9 cm across
RPM_FLYWHEEL = 3000.0

TOLERANCE = 0.02  # 2 % for ramp, time, energy, power, on-time, current, period
BAND_TOLERANCE = 0.001  # 0.1 % (about 0.06 V) for the two edges of the voltage band

# --- Hand calculations. See README.md for the reasoning behind each line ---
# Run 1. All the current goes into the capacitor: dV/dt = I / C.
ramp_expected = IBRAKE / CBUS
t_rated_expected = (VRATED - VSTART) * CBUS / IBRAKE
# Energy a capacitor takes in going from one voltage to another.
e_cap_expected = 0.5 * CBUS * (VRATED**2 - VSTART**2)

# The flywheel, for scale.
omega = RPM_FLYWHEEL * 2 * math.pi / 60
e_flywheel = 0.5 * J_FLYWHEEL * omega**2
rpm_cap_can_stop = math.sqrt(2 * e_cap_expected / J_FLYWHEEL) * 60 / (2 * math.pi)

# Run 2. The resistor must take more current than arrives, even at the
# bottom of the band where it takes least.
r_limit = VOFF / IBRAKE
v_mid = (VON + VOFF) / 2
# Over whole cycles the capacitor ends where it began, so everything that
# came in went out through the resistor.
p_avg_expected = v_mid * IBRAKE
# While on, the resistor takes about v_mid / R. It must average IBRAKE.
on_share_expected = IBRAKE * RBRAKE / v_mid
i_peak_expected = VON / RBRAKE
# One cycle: up through the band at I / C, down at (v_mid / R - I) / C.
t_up = CBUS * (VON - VOFF) / IBRAKE
t_down = CBUS * (VON - VOFF) / (v_mid / RBRAKE - IBRAKE)
period_expected = t_up + t_down

# --- Simulation --------------------------------------------------------
subprocess.run(
    ["ngspice", "-b", "brake_resistor.cir"], cwd=HERE, check=True, capture_output=True, timeout=60
)

# Run 1: no brake resistor
data = np.loadtxt(HERE / "out_nobrake.dat")
t1, v1 = data[:, 0], data[:, 1]
if v1.max() < VRATED:
    print(f"FAIL  run 1 never reached {VRATED:.0f} V in the time simulated, so there is")
    print("      nothing to measure. Lengthen the .tran line in brake_resistor.cir.")
    sys.exit(1)
ramp = np.polyfit(t1, v1, 1)[0]
t_rated = np.interp(VRATED, v1, t1)
below = t1 <= t_rated
# Energy the source delivered up to that moment: current x voltage, added up over time.
e_delivered = IBRAKE * np.trapezoid(np.append(v1[below], VRATED), np.append(t1[below], t_rated))

# Run 2: brake resistor fitted
data = np.loadtxt(HERE / "out_brake.dat")
t2, v2, i_res = data[:, 0], data[:, 1], data[:, 3]
p_res = i_res**2 * RBRAKE
is_on = i_res > 0.5 * VOFF / RBRAKE
# --- Plot --------------------------------------------------------------
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9, 9))
ax1.plot(t1 * 1e3, v1, c="tab:red", label="run 1: no brake resistor")
ax1.plot(t2 * 1e3, v2, c="tab:blue", label="run 2: brake resistor fitted")
ax1.axhline(VRATED, ls="--", c="gray", label=f"{VRATED:.0f} V: gate driver's recommended maximum")
ax1.axvline(t_rated_expected * 1e3, ls=":", c="tab:red", label=f"time to {VRATED:.0f} V, by hand")
ax1.set(xlabel="time (ms)", ylabel="bus voltage (V)", xlim=(0, 10), ylim=(VSTART - 4, VRATED + 15), title=f"The same {IBRAKE:.0f} A coming back, with and without a brake resistor")
ax1.legend(loc="lower right", fontsize="small")
ax2.plot(t2 * 1e3, v2, c="tab:blue")
ax2.axhline(VON, ls="--", c="gray", label=f"switch on at {VON:.0f} V")
ax2.axhline(VOFF, ls=":", c="gray", label=f"switch off at {VOFF:.0f} V")
ax2.set(xlabel="time (ms)", ylabel="bus voltage (V)", xlim=(0, 10), ylim=(VSTART - 0.4, max(VON, v2.max()) + 2), title="Run 2 close up, with the two thresholds")
ax2.legend(loc="lower right", fontsize="small")
ax3.plot(t2 * 1e3, p_res, c="tab:red")
ax3.axhline(p_avg_expected, ls="--", c="gray", label=f"average, by hand: {v_mid:.0f} V x {IBRAKE:.0f} A")
ax3.set(xlabel="time (ms)", ylabel="heat in resistor (W)", xlim=(0, 10), ylim=(-40, 1.28 * max(p_res.max(), p_avg_expected)), title="Run 2: heat in the resistor as it switches on and off")
ax3.legend(loc="upper right", fontsize="small")
fig.tight_layout()
fig.savefig(HERE / "brake_resistor.png", dpi=110)

# Measure run 2 over whole cycles only: first switch-on to last switch-on.
turn_on = t2[1:][is_on[1:] & ~is_on[:-1]]  # moments the resistor switches on
if len(turn_on) < 3:
    print("FAIL  the brake resistor switched on and off fewer than three times,")
    print("      so there are no whole cycles to measure. Look at the plot.")
    sys.exit(1)
cycles = (t2 >= turn_on[0]) & (t2 <= turn_on[-1])
span = turn_on[-1] - turn_on[0]
p_avg = np.trapezoid(p_res[cycles], t2[cycles]) / span
on_share = np.trapezoid(is_on[cycles].astype(float), t2[cycles]) / span
period = span / (len(turn_on) - 1)
after_first = t2 >= turn_on[0]
v_high, v_low = v2[after_first].max(), v2[after_first].min()

# --- Verdict -----------------------------------------------------------
ok = True


def check(name, got, want, tolerance=TOLERANCE):
    global ok
    err = abs(got - want) / want
    passed = err < tolerance
    ok &= passed
    print(f"  {'PASS' if passed else 'FAIL'}  {name:34s} sim {got:9.3f}  hand {want:9.3f}  diff {err:6.2%}")


print("Run 1: no brake resistor")
check("ramp rate (V/ms)", ramp / 1e3, ramp_expected / 1e3)
check(f"time to reach {VRATED:.0f} V (ms)", t_rated * 1e3, t_rated_expected * 1e3)
check("energy taken in by then (J)", e_delivered, e_cap_expected)
print(f"        example flywheel at {RPM_FLYWHEEL:.0f} rpm holds {e_flywheel:.1f} J: {e_flywheel / e_cap_expected:.0f} times what the capacitor can take")
print(f"        the capacitor alone could stop it from {rpm_cap_can_stop:.0f} rpm")
t_abs = (VABSMAX - VSTART) * CBUS / IBRAKE
e_abs = 0.5 * CBUS * (VABSMAX**2 - VSTART**2)
print(f"        by hand only, to the driver's absolute maximum of {VABSMAX:.0f} V: {t_abs * 1e3:.2f} ms, {e_abs:.2f} J,"
      f" flywheel stopped from {math.sqrt(2 * e_abs / J_FLYWHEEL) * 60 / (2 * math.pi):.0f} rpm")
print(f"Run 2: {RBRAKE:.0f} ohm brake resistor (must be under {r_limit:.1f} ohm to win)")
check("highest bus voltage (V)", v_high, VON, BAND_TOLERANCE)
check("lowest bus voltage after that (V)", v_low, VOFF, BAND_TOLERANCE)
check("average heat in resistor (W)", p_avg, p_avg_expected)
check("share of time resistor is on", on_share, on_share_expected)
check("peak resistor current (A)", i_res.max(), i_peak_expected)
check("one on-off cycle (ms)", period * 1e3, period_expected * 1e3)
print(f"        peak heat in resistor: {p_res.max():.0f} W, measured over {len(turn_on) - 1} whole cycles")
print(f"        stopping the example flywheel at {p_avg_expected:.0f} W would take about {e_flywheel / p_avg_expected * 1e3:.0f} ms")
sys.exit(0 if ok else 1)
