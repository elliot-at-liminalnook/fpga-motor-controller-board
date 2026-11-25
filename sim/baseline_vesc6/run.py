#!/usr/bin/env python3
"""Check the baseline: the KiCad project, its link to the circuit file, and the simulation.

Four stages, each printing PASS or FAIL lines:
  1. KiCad's own rule checks on the schematic and board, against a recorded state.
  2. Wiring facts the simulation assumes, read from the KiCad netlist.
  3. Part values in KiCad against the values the board's firmware assumes.
  4. The simulation against hand calculations.
"""
import collections
import json
import pathlib
import re
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import kicad_values

HERE = pathlib.Path(__file__).parent
OUT = HERE / "out"
PROJECT = HERE / "kicad" / "VESC6_OPEN_HARDWARE"
FIRMWARE_CONFIG = HERE / "../../docs/reference/vesc6_open_hardware/Software/hwconf/hw_V6OHW_core.h"

# These must match the .param lines in power_stage.cir
VBUS, FSW, D_A, D_B = 24.0, 30e3, 0.52, 0.49
RPH, RON, TDEAD, GAIN, VCC = 39e-3, 3e-3, 100e-9, 20.0, 3.3
VF = 0.65  # diode drop while it carries the dead-time current, volts

# The state of KiCad's rule checks when this project was brought in.
# These are findings in the upstream design, not things we have fixed.
# If a count changes, something in kicad/ changed: look, then update here.
KNOWN_ERC_ERRORS = {"hier_label_mismatch": 9, "label_dangling": 7, "power_pin_not_driven": 4}
KNOWN_DRC_ERRORS = {"zones_intersect": 2}
KNOWN_UNCONNECTED = 0
KNOWN_PARITY = {"missing_footprint": 6, "extra_footprint": 6, "duplicate_footprints": 1}

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def kicad(*args):
    subprocess.run(["kicad-cli", *args], check=True, capture_output=True, timeout=300)


OUT.mkdir(exist_ok=True)

# --- 1. KiCad rule checks ------------------------------------------------
print("1. KiCad rule checks (compared with the recorded upstream state)")
kicad("sch", "erc", "--severity-all", "--format", "json", "-o", str(OUT / "erc.json"), f"{PROJECT}.kicad_sch")
kicad("pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", str(OUT / "drc.json"), f"{PROJECT}.kicad_pcb")
erc = json.loads((OUT / "erc.json").read_text())
drc = json.loads((OUT / "drc.json").read_text())


def count(violations, severity=None):
    return dict(collections.Counter(v["type"] for v in violations if severity in (None, v["severity"])))


erc_all = [v for sheet in erc["sheets"] for v in sheet["violations"]]
report(count(erc_all, "error") == KNOWN_ERC_ERRORS, f"schematic check (ERC) errors unchanged: {count(erc_all, 'error')}")
report(count(drc["violations"], "error") == KNOWN_DRC_ERRORS, f"board check (DRC) errors unchanged: {count(drc['violations'], 'error')}")
report(len(drc["unconnected_items"]) == KNOWN_UNCONNECTED, f"board has {len(drc['unconnected_items'])} unrouted connections")
report(count(drc["schematic_parity"]) == KNOWN_PARITY, f"schematic-to-board differences unchanged: {count(drc['schematic_parity'])}")

# --- 2. Wiring -----------------------------------------------------------
print("2. Wiring the simulation assumes, read from the KiCad netlist")
params, checks = kicad_values.extract()
kicad_values.write_inc(params)
failed = [text for text, passed in checks if not passed]
for text in failed:
    report(False, text)
report(not failed, f"{len(checks) - len(failed)} of {len(checks)} wiring facts hold")

# --- 3. Values against the firmware -------------------------------------
print("3. KiCad values against what the firmware configuration assumes")
config = FIRMWARE_CONFIG.read_text()


def firmware(name):
    return float(re.search(rf"#define\s+{name}\s+([\d.]+)", config)[1])


for label, ours, name in [
    ("shunt resistance (ohm)", params["r_shunt"][0], "CURRENT_SHUNT_RES"),
    ("divider upper resistor (ohm)", params["r_div_top"][0], "VIN_R1"),
    ("divider lower resistor (ohm)", params["r_div_bot"][0], "VIN_R2"),
    ("amplifier gain (model)", GAIN, "CURRENT_AMP_GAIN"),
    ("logic supply (model, V)", VCC, "V_REG"),
    ("PWM frequency (model, Hz)", FSW, "MCCONF_FOC_F_ZV"),
]:
    theirs = firmware(name)
    report(abs(ours - theirs) <= 1e-9 * max(abs(theirs), 1), f"{label:30s} {ours:<10g} firmware {name} = {theirs:g}")

# --- 4. Simulation against hand calculations ----------------------------
print("4. Simulation against hand calculations")
r_shunt, r_top, r_bot = (params[k][0] for k in ("r_shunt", "r_div_top", "r_div_bot"))
divider = r_bot / (r_top + r_bot)
r_path = RPH + r_shunt + RON  # everything in series with one winding
dead = TDEAD * FSW  # dead time as a fraction of the period

# Dead time shifts each leg's average voltage, in a direction set by which
# way its current flows. Phase A pushes current out, so during dead time
# the low diode conducts and the switch node sits just below ground: A
# loses voltage. B and C take current in, so their high diodes conduct and
# their nodes sit just above the bus: they gain voltage.
v_sw_ideal_diff = (D_A - D_B) * VBUS
v_sw_diff = (D_A - D_B - 2 * dead) * VBUS - 4 * dead * VF

# One winding in series with the other two in parallel: I = (2/3) * V / R.
i_a_no_dead_time = (2 / 3) * v_sw_ideal_diff / r_path
i_a = (2 / 3) * v_sw_diff / r_path
i_b = -i_a / 2

v_sw_a = (D_A - dead) * VBUS - 2 * dead * VF - i_a * RON
v_sw_b = (D_B + dead) * VBUS + 2 * dead * VF - i_b * RON

hand = {
    "phase A current (A)": (i_a, 0.02),
    "phase B current (A)": (i_b, 0.02),
    "current signal A above midpoint (mV)": (GAIN * r_shunt * i_a * 1e3, 0.02),
    "current signal B above midpoint (mV)": (GAIN * r_shunt * i_b * 1e3, 0.02),
    "phase A voltage reading (V)": (divider * v_sw_a, 0.01),
    "phase B voltage reading (V)": (divider * v_sw_b, 0.01),
    "bus voltage reading (V)": (divider * VBUS, 0.01),
}

subprocess.run(["ngspice", "-b", "power_stage.cir"], cwd=HERE, check=True, capture_output=True, timeout=120)
data = np.loadtxt(OUT / "sim.dat")
t = data[:, 0]
names = ["sh_a", "sh_b", "i_a", "i_b", "i_c", "curr_a", "curr_b", "sens_a", "sens_b", "sens_supply", "supply"]
sig = dict(zip(names, data[:, 1::2].T))


def mean(x):
    return np.trapezoid(x, t) / (t[-1] - t[0])


got = {
    "phase A current (A)": mean(sig["i_a"]),
    "phase B current (A)": mean(sig["i_b"]),
    "current signal A above midpoint (mV)": (mean(sig["curr_a"]) - VCC / 2) * 1e3,
    "current signal B above midpoint (mV)": (mean(sig["curr_b"]) - VCC / 2) * 1e3,
    "phase A voltage reading (V)": mean(sig["sens_a"]),
    "phase B voltage reading (V)": mean(sig["sens_b"]),
    "bus voltage reading (V)": mean(sig["sens_supply"]),
}
for name, (want, tolerance) in hand.items():
    err = abs(got[name] - want) / abs(want)
    report(err < tolerance, f"{name:38s} sim {got[name]:9.4f}  hand {want:9.4f}  diff {err:5.2%} (limit {tolerance:.0%})")
print(f"        for comparison, phase A current ignoring dead time would be {i_a_no_dead_time:.2f} A")
print(f"        phase A current ripple, peak to peak: {np.ptp(sig['i_a']):.2f} A")

# --- Plot: the last three PWM periods ------------------------------------
shown = t > t[-1] - 3 / FSW
us = (t[shown] - t[shown][0]) * 1e6
fig, axes = plt.subplots(4, 1, figsize=(9, 10), sharex=True)
axes[0].plot(us, sig["sh_a"][shown], label="phase A")
axes[0].plot(us, sig["sh_b"][shown], label="phase B")
axes[0].set(ylabel="switch node (V)", title="Switch nodes: A is high slightly longer than B")
axes[0].legend(loc="center right")
for key, label in [("i_a", "phase A"), ("i_b", "phase B"), ("i_c", "phase C")]:
    axes[1].plot(us, sig[key][shown], label=label)
axes[1].set(ylabel="phase current (A)", title="Motor currents: A out, split equally between B and C coming back")
axes[1].legend(loc="center right")
axes[2].plot(us, sig["curr_a"][shown] * 1e3, label="phase A")
axes[2].plot(us, sig["curr_b"][shown] * 1e3, label="phase B")
axes[2].axhline(VCC / 2 * 1e3, ls="--", c="gray", label="zero current")
axes[2].set(ylabel="current signal (mV)", title="What the controller's converter sees for current")
axes[2].legend(loc="center right")
axes[3].plot(us, sig["sens_a"][shown], label="phase A")
axes[3].axhline(hand["phase A voltage reading (V)"][0], ls="--", c="gray", label="its average, by hand")
axes[3].set(ylabel="voltage reading (V)", xlabel="time (microseconds)", title="What the controller's converter sees for phase A voltage")
axes[3].legend(loc="center right")
fig.tight_layout()
fig.savefig(HERE / "power_stage.png", dpi=110)

sys.exit(0 if ok else 1)
