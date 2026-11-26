#!/usr/bin/env python3
"""Run lesson 03 and compare the simulation against hand calculations.

Two runs of the same filter: switch open (fast setting) and switch closed
(slow setting). For each, three numbers are worked out by hand and then
measured from the simulation: the cutoff frequency, how much 20 kHz
ripple gets through, and how long the output takes to follow a step.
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

# These must match the .param lines in switchable_filter.cir
RF, CFAST, CSLOW = 1e3, 1e-9, 15e-9
VSTEP, TSTEP, VRIP, FRIP = 100e-3, 400e-6, 10e-3, 20e3

CASES = [
    ("Fast setting, switch open", "out_fast", CFAST, "tab:blue"),
    ("Slow setting, switch closed", "out_slow", CFAST + CSLOW, "tab:red"),
]
TOLERANCE = 0.02  # 2 %
PERIOD = 1 / FRIP
SHARE = 1 - math.exp(-1)  # 0.632: how far the output gets in one time constant
EARLIER = math.ceil(100e-6 / PERIOD) * PERIOD  # a whole number of ripple periods, at least 100 us


def hand(c):
    """Hand calculations. See README.md for the reasoning behind each line.

    They treat the switch as perfect: no resistance when closed, no
    capacitance when open.
    """
    tau = RF * c
    f_cutoff = 1 / (2 * math.pi * RF * c)
    gain = 1 / math.sqrt(1 + (FRIP / f_cutoff) ** 2)
    return {
        "cutoff frequency (kHz)": f_cutoff / 1e3,
        "ripple after filter (mV)": VRIP * gain * 1e3,
        "time to reach 63 % (us)": tau * 1e6,
    }


def measure(stem):
    """Measure the same three numbers from the simulation output."""
    data = np.loadtxt(HERE / f"{stem}.dat")
    t, v_in, v_out = data[:, 0], data[:, 1], data[:, 3]
    sweep = np.loadtxt(HERE / f"{stem}_ac.dat")
    freq, gain = sweep[:, 0], sweep[:, 1]

    # Cutoff: the frequency where the gain has fallen to 1 / sqrt(2).
    # The gain only falls, so reverse both arrays to interpolate.
    f_cutoff = np.interp(1 / math.sqrt(2), gain[::-1], freq[::-1])

    # Ripple: half the swing over the two ripple periods just before the
    # step, long after the start of the run.
    steady = (t >= TSTEP - 2 * PERIOD) & (t < TSTEP)
    ripple = (v_out[steady].max() - v_out[steady].min()) / 2

    # Delay. The ripple would blur the 63 % point, so remove it first. It
    # repeats exactly, so the output from a whole number of periods
    # earlier (EARLIER, 100 us), before the step, is the same ripple with
    # no step in it. Subtracting the two leaves the step alone. (This
    # works because a circuit of resistors and capacitors answers a sum
    # of signals with the sum of its answers to each.) The result is good
    # for the first 100 us after the step.
    v_step_only = v_out - np.interp(t - EARLIER, t, v_out)
    after = t >= TSTEP
    t_after, v_after = t[after] - TSTEP, v_step_only[after]
    i = np.argmax(v_after >= SHARE * VSTEP)
    t_63 = np.interp(SHARE * VSTEP, v_after[i - 1 : i + 1], t_after[i - 1 : i + 1])

    values = {
        "cutoff frequency (kHz)": f_cutoff / 1e3,
        "ripple after filter (mV)": ripple * 1e3,
        "time to reach 63 % (us)": t_63 * 1e6,
    }
    return values, (t, v_in, v_out, v_step_only, freq, gain)


subprocess.run(
    ["ngspice", "-b", "switchable_filter.cir"], cwd=HERE, check=True, capture_output=True, timeout=60
)

ok = True
fig, axes = plt.subplots(2, 2, figsize=(11, 8))
(ax_all, ax_step), (ax_rip, ax_freq) = axes
for n, (label, stem, c, colour) in enumerate(CASES):
    expected = hand(c)
    got, (t, v_in, v_out, v_step_only, freq, gain) = measure(stem)

    print(label)
    for name in expected:
        err = abs(got[name] - expected[name]) / expected[name]
        passed = err < TOLERANCE
        ok &= passed
        print(f"  {'PASS' if passed else 'FAIL'}  {name:26s} sim {got[name]:8.3f}  hand {expected[name]:8.3f}  diff {err:5.1%}")
    kept = got["ripple after filter (mV)"] / (VRIP * 1e3)
    print(f"        ripple that gets through: {kept:5.1%} of {VRIP * 1e3:.0f} mV")

    short = label.split(",")[0]
    tau_us = expected["time to reach 63 % (us)"]
    us = (t - TSTEP) * 1e6  # time measured from the step, microseconds

    whole = (us > -100) & (us < 200)
    steady = (t >= TSTEP - 2 * PERIOD) & (t < TSTEP)
    if n == 0:
        ax_all.plot(us[whole], v_in[whole] * 1e3, c="lightgray", label="before the filter")
        ax_rip.plot(us[steady], v_in[steady] * 1e3, c="lightgray", label="before the filter")
    ax_all.plot(us[whole], v_out[whole] * 1e3, c=colour, label=short)
    ax_rip.plot(us[steady], v_out[steady] * 1e3, c=colour, label=short)

    edge = (us > -5) & (us < 70)
    ax_step.plot(us[edge], v_step_only[edge] * 1e3, c=colour, label=short)
    ax_step.axvline(tau_us, ls=":", c=colour)

    ax_freq.loglog(freq / 1e3, gain, c=colour, label=short)
    ax_freq.axvline(expected["cutoff frequency (kHz)"], ls=":", c=colour)

ax_all.set(xlabel="time since the step (us)", ylabel="signal (mV)", title="The same signal through both settings")
ax_all.legend()
ax_step.axhline(SHARE * VSTEP * 1e3, ls="--", c="gray", label="63 % of the step")
ax_step.set(xlabel="time since the step (us)", ylabel="signal, ripple removed (mV)", title="Delay: dotted lines are R x C by hand")
ax_step.legend()
ax_rip.set(xlabel="time since the step (us)", ylabel="ripple (mV)", ylim=(-1.1 * VRIP * 1e3, 1.5 * VRIP * 1e3), title="Ripple: the two periods just before the step")
ax_rip.legend(loc="upper center", ncol=3, fontsize="small")
ax_freq.axvline(FRIP / 1e3, ls="--", c="gray", label=f"{FRIP / 1e3:.0f} kHz ripple")
ax_freq.axhline(1 / math.sqrt(2), ls="--", c="silver", label="71 %: the cutoff")
ax_freq.set(xlabel="frequency (kHz)", ylabel="share that gets through", ylim=(0.003, 1.5), title="Dotted lines are the cutoffs by hand")
ax_freq.legend()
fig.suptitle("One filter, two settings. Slow removes more ripple and adds more delay.")
fig.tight_layout()
fig.savefig(HERE / "switchable_filter.png", dpi=110)

sys.exit(0 if ok else 1)
