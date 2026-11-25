#!/usr/bin/env python3
"""Run lesson 02 and compare the simulation against hand calculations.

Two runs of the same circuit: a strong gate drive (5 ohm) and a weak one
(500 ohm). For each, four numbers are worked out by hand and then measured
from the simulation.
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

# These must match the .param lines in gate_drive.cir
VBUS, ILOAD, VDRV = 24.0, 10.0, 12.0
VTH, KP, CGS, CGD = 3.0, 50.0, 3e-9, 0.5e-9
VF = 0.6  # freewheel diode drop at 10 A, volts (read from the simulation's starting point)

CASES = [("Strong drive, 5 ohm", "out_driver.dat", 5.0), ("Weak drive, 500 ohm", "out_weak.dat", 500.0)]
TOLERANCE = 0.10  # 10 %
FSW = 20e3


def hand(rg):
    """Hand calculations. See README.md for the reasoning behind each line."""
    tau = rg * (CGS + CGD)
    v_off = VBUS + VF  # drain voltage while the diode carries the load

    # Gate voltage at which the channel carries the whole load current.
    v_plateau = VTH + math.sqrt(2 * ILOAD / KP)

    # Turn-on. Current rises while the gate climbs from threshold to plateau...
    t_current_rise = tau * math.log((VDRV - VTH) / (VDRV - v_plateau))
    # ...then the gate voltage stalls while the gate current discharges Cgd
    # and the drain voltage falls.
    i_gate_on = (VDRV - v_plateau) / rg
    t_voltage_fall = CGD * v_off / i_gate_on
    e_on = 0.5 * v_off * ILOAD * (t_current_rise + t_voltage_fall)

    # Turn-off is the same story backwards, with the gate pulled to 0 V.
    i_gate_off = v_plateau / rg
    t_voltage_rise = CGD * v_off / i_gate_off
    t_current_fall = tau * math.log(v_plateau / VTH)
    e_off = 0.5 * v_off * ILOAD * (t_voltage_rise + t_current_fall)

    return {
        "plateau voltage (V)": v_plateau,
        "voltage fall time (ns)": t_voltage_fall * 1e9,
        "turn-on energy (uJ)": e_on * 1e6,
        "turn-off energy (uJ)": e_off * 1e6,
    }


def measure(path, rg):
    """Measure the same four numbers from the simulation output."""
    tau = rg * (CGS + CGD)
    data = np.loadtxt(HERE / path)
    t, v_gate, v_drain = data[:, 0], data[:, 1], data[:, 3]
    i_drain = -data[:, 5]  # current leaving the bus supply that reaches the MOSFET
    power = v_drain * i_drain

    t_cmd_on, t_cmd_off = 1 * tau, 13 * tau
    on = (t >= t_cmd_on) & (t < t_cmd_off)
    off = t >= t_cmd_off
    v_off = v_drain[0]

    def first_time(mask):
        return t[np.argmax(mask)]

    # Plateau: gate voltage at the moment the drain is halfway down.
    t_half = first_time(on & (v_drain < 0.5 * v_off))
    v_plateau = np.interp(t_half, t, v_gate)

    # Fall time: measured from 90 % to 10 %, then scaled to the full swing.
    t_90 = first_time(on & (v_drain < 0.9 * v_off))
    t_10 = first_time(on & (v_drain < 0.1 * v_off))
    t_fall = (t_10 - t_90) / 0.8

    # Energy: power integrated over each edge, minus the steady heating
    # that happens anyway while the switch is simply on.
    p_conducting = power[np.searchsorted(t, t_cmd_off) - 5]
    e_on = np.trapezoid(power[on], t[on]) - p_conducting * (t_cmd_off - t_half)
    t_half_up = first_time(off & (v_drain > 0.5 * v_off))
    e_off = np.trapezoid(power[off], t[off]) - p_conducting * (t_half_up - t_cmd_off)

    values = {
        "plateau voltage (V)": v_plateau,
        "voltage fall time (ns)": t_fall * 1e9,
        "turn-on energy (uJ)": e_on * 1e6,
        "turn-off energy (uJ)": e_off * 1e6,
    }
    return values, (t, v_gate, v_drain, i_drain, power, p_conducting)


subprocess.run(["ngspice", "-b", "gate_drive.cir"], cwd=HERE, check=True, capture_output=True, timeout=60)

ok = True
fig, axes = plt.subplots(3, 2, figsize=(11, 8), sharex="col")
for col, (label, path, rg) in enumerate(CASES):
    expected = hand(rg)
    got, (t, v_gate, v_drain, i_drain, power, p_conducting) = measure(path, rg)

    print(label)
    for name in expected:
        err = abs(got[name] - expected[name]) / expected[name]
        passed = err < TOLERANCE
        ok &= passed
        print(f"  {'PASS' if passed else 'FAIL'}  {name:24s} sim {got[name]:9.3f}  hand {expected[name]:9.3f}  diff {err:5.1%}")
    e_total = (got["turn-on energy (uJ)"] + got["turn-off energy (uJ)"]) * 1e-6
    print(f"        switching heat at {FSW / 1e3:.0f} kHz: {e_total * FSW:6.3f} W   at 100 kHz: {e_total * 100e3:6.3f} W")
    print(f"        heat while simply on:   {p_conducting:6.3f} W")

    # The first few samples are the solver settling from its starting guess,
    # not circuit behaviour, so the plot starts a little after time zero.
    shown = t > 0.5 * rg * (CGS + CGD)
    t, v_gate, v_drain, i_drain, power = (a[shown] for a in (t, v_gate, v_drain, i_drain, power))
    scale, unit = (1e9, "ns") if rg < 50 else (1e6, "us")
    axes[0][col].plot(t * scale, v_gate)
    axes[0][col].axhline(expected["plateau voltage (V)"], ls="--", c="gray", label="plateau, by hand")
    axes[0][col].set(ylabel="gate voltage (V)", title=label)
    axes[0][col].legend()
    axes[1][col].plot(t * scale, v_drain, label="drain voltage (V)")
    axes[1][col].plot(t * scale, i_drain, label="drain current (A)")
    axes[1][col].legend()
    axes[2][col].plot(t * scale, power, c="tab:red")
    axes[2][col].set(ylabel="heat in MOSFET (W)", xlabel=f"time ({unit})")
fig.suptitle("Same MOSFET, same load. Only the gate drive strength differs. Note the time axes.")
fig.tight_layout()
fig.savefig(HERE / "gate_drive.png", dpi=110)

sys.exit(0 if ok else 1)
