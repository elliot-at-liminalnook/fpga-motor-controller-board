#!/usr/bin/env python3
"""Check the baseline: the KiCad project, its link to the circuit file, and the simulation.

Four stages, each printing PASS or FAIL lines:
  1. KiCad's own rule checks on the schematic and board, against a recorded state.
  2. Wiring facts the simulation assumes, read from the KiCad netlist.
  3. Part values in KiCad against the values the board's firmware assumes.
  4. The simulation against hand calculations: the power stage, then the
     two switchable filters.
"""
import collections
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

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
RON_SW, COFF_SW = 7.5, 6e-12  # filter switch, must match the .param lines in both circuit files

# The recorded state of KiCad's rule checks. If a count changes, something
# in kicad/ changed: look, then update here.
#
# Upstream, as the project was brought in (findings, not things we fixed):
#   ERC errors   hier_label_mismatch 9, label_dangling 7, power_pin_not_driven 4
#   DRC errors   zones_intersect 2;  unrouted connections 0
#   parity       missing_footprint 6, extra_footprint 6, duplicate_footprints 1
#
# After change 01 (switchable filters, schematic and board):
#   ERC          one fewer of each label error: pin PD2 was an unused label
#                and now carries CURR_FILTER
#   DRC, parity  back to exactly the upstream figures. Before the board was
#                updated, parity also showed 18 missing footprints, 6 value
#                mismatches and 2 net conflicts. Those are gone.
KNOWN_ERC_ERRORS = {"hier_label_mismatch": 8, "label_dangling": 6, "power_pin_not_driven": 4}
# "clearance" 42: every one comes from our own keep-away rule (kicad/*.kicad_dru),
# and every one is in upstream copper. See step 1c.
KNOWN_DRC_ERRORS = {"zones_intersect": 2, "clearance": 42}
KNOWN_UNCONNECTED = 0
KNOWN_PARITY = {"missing_footprint": 6, "extra_footprint": 6, "duplicate_footprints": 1}
# Vias inside the outline of the battery supply planes, by net. Upstream has
# 5 ground and 15 supply. The board change adds 10 ground vias, two per row of
# the filter column, and nothing else.
KNOWN_SUPPLY_HOLES = {"GND": 15, "SUPPLY": 15}
KNOWN_SUPPLY_TRACKS = 0

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def kicad(*args):
    subprocess.run(["kicad-cli", *args], check=True, capture_output=True, timeout=300)


OUT.mkdir(exist_ok=True)

# --- 1. KiCad rule checks ------------------------------------------------
print("1. KiCad rule checks (compared with the recorded state)")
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

# --- 1b. What the board change promised ----------------------------------
# DRC checks clearances. It does not know that the battery supply planes are
# to be left alone, so that is checked here.
print("1b. Board: new parts and the supply planes")
import os  # noqa: E402

_stderr = os.dup(2)                      # KiCad's module prints start-up chatter here: silence it while loading
os.dup2(os.open(os.devnull, os.O_WRONLY), 2)
import pcbnew  # noqa: E402  (KiCad's own Python module)

board = pcbnew.LoadBoard(f"{PROJECT}.kicad_pcb")
os.dup2(_stderr, 2)
NEW_PARTS = [f"U{n}" for n in range(11, 17)] + [f"C{n}" for n in range(65, 77)]
placed = [board.FindFootprintByReference(r) for r in NEW_PARTS]
report(all(f is not None and board.GetLayerName(f.GetLayer()) == "B.Cu" for f in placed), "all 18 new parts are on the board, on the back")
supply = [z for z in board.Zones() if z.GetNetname() == "SUPPLY"]


def in_supply(point):
    return any(z.Outline().Contains(point) for z in supply)


holes = collections.Counter(t.GetNetname() for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and in_supply(t.GetPosition()))
report(dict(holes) == KNOWN_SUPPLY_HOLES, f"vias through the supply planes, by net: {dict(holes)}")
tracks = [t for t in board.GetTracks() if t.GetClass() != "PCB_VIA" and board.GetLayerName(t.GetLayer()) in ("F.Cu", "In1.Cu")
          and t.GetNetname() != "SUPPLY" and (in_supply(t.GetStart()) or in_supply(t.GetEnd()))]
report(len(tracks) == KNOWN_SUPPLY_TRACKS, f"{len(tracks)} tracks of other nets on the two supply-plane layers inside the supply area")

# --- 1c. Layout quality ---------------------------------------------------
# Five rules of thumb turned into numbers. board_quality.py explains each.
# Every limit is a design decision with no reference.
print("1c. Layout quality: five rules of thumb (limits are design decisions)")
import board_quality as quality  # noqa: E402

SIGNALS = ["/DRV8301/SENS_A", "/DRV8301/SENS_B", "/DRV8301/SENS_C", "/power/CURR_A", "/power/CURR_B", "/power/CURR_C",
           "PHASE_FILTER", "CURR_FILTER", "Net-(C65-Pad2)", "Net-(C66-Pad2)", "Net-(C67-Pad2)",
           "Net-(C71-Pad1)", "Net-(C72-Pad1)", "Net-(C73-Pad1)"]
RULE = "quiet_from_loud"
NEW_COPPER_X = 70.0        # everything change 01 added lies to the right of this line
MAX_BARE = 2.0             # mm: longest stretch of signal track with no ground on the layer beneath
MAX_REACH = 3.0            # mm: decoupling distances
MIN_FACTOR = 5.0           # track current capacity over the current it carries
DECOUPLING = {"U11": "C68", "U12": "C69", "U13": "C70", "U14": "C74", "U15": "C75", "U16": "C76"}
SUPPLY_AREA = ((98.4, 109.8), (1.0, 44.0))   # the right-hand end of the board, x and y in mm
COLUMN_BAND = (14.0, 31.5)                   # the heights where the filter column sits
UPSTREAM_NARROWEST = {"F.Cu": 6.45, "In1.Cu": 7.90}   # mm, measured on the upstream board with the same function
# Largest current each net carries, in amps, and where the figure comes from.
r_top, r_bot, r_cf = (kicad_values.extract()[0][k][0] for k in ("r_div_top", "r_div_bot", "r_cfilt"))
CURRENT = {net: 60.0 / (r_top + r_bot) for net in SIGNALS if "SENS" in net or "C6" in net}    # 60 V across the divider
CURRENT.update({net: 3.3 / r_cf for net in SIGNALS if "CURR_" in net or "C7" in net})          # 3.3 V across the 1 k filter resistor
CURRENT.update({"PHASE_FILTER": 0.001, "CURR_FILTER": 0.001, "VCC": 0.010})                    # assumed, generous: logic inputs and six idle switches


def keep_away(report_json):
    return [v for v in report_json["violations"] if RULE in v["description"]]


def bare_ground(b):
    total, bare, worst = quality.uncovered_stretches(b, SIGNALS)
    return total, bare, worst[0] if worst else (0.0, "", "", 0, 0)


def decoupling_worst(b):
    return max(max(quality.decoupling(b, chip, "5", "3", cap)) for chip, cap in DECOUPLING.items())


def width_worst(b, currents):
    return min((capacity / currents[net], net) for net, (_, _, capacity) in quality.narrowest(b, list(currents)).items())


def supply_narrowest(b, layer, band=None):
    cuts = quality.supply_width(b, layer, *SUPPLY_AREA)
    return min(w for y, w in cuts if band is None or band[0] <= y <= band[1])


found = keep_away(drc)
other_clearance = [v for v in drc["violations"] if v["type"] == "clearance" and RULE not in v["description"]]
report(not other_clearance, f"ordinary clearance errors: {len(other_clearance)}")
report(len(found) == 42 and all(i["pos"]["x"] < NEW_COPPER_X for v in found for i in v["items"]),
       f"keep-away rule: {len(found)} places a measured signal runs within 0.5 mm of a switching net, all in upstream copper, none in the new tracks")
total, bare, (longest, net, layer, bx, by) = bare_ground(board)
report(longest <= MAX_BARE, f"ground under signal tracks: longest gap {longest} mm (limit {MAX_BARE}), on {net} {layer} at ({bx}, {by}); "
       f"{bare:.0f} of {total:.0f} mm has no ground beneath")
for chip, cap in DECOUPLING.items():
    a, b_, c = quality.decoupling(board, chip, "5", "3", cap)
    report(max(a, b_, c) <= MAX_REACH, f"decoupling {chip}/{cap}: supply pin to capacitor {a:.2f} mm, capacitor ground to via {b_:.2f} mm, "
           f"chip ground to via {c:.2f} mm (limit {MAX_REACH})")
factor, net = width_worst(board, CURRENT)
report(factor >= MIN_FACTOR, f"track width: every net can carry at least {factor:.0f} times its current (limit {MIN_FACTOR:.0f}); tightest is {net}")
for layer in ("F.Cu", "In1.Cu"):
    whole, band = supply_narrowest(board, layer), supply_narrowest(board, layer, COLUMN_BAND)
    report(abs(whole - UPSTREAM_NARROWEST[layer]) < 0.06 and band >= UPSTREAM_NARROWEST[layer],
           f"supply plane {layer}: narrowest cut still {whole:.2f} mm (upstream {UPSTREAM_NARROWEST[layer]}); "
           f"narrowest beside the new vias {band:.2f} mm")

# --- 1d. Do those checks have teeth? --------------------------------------
# Each check is given a board with one deliberate fault and must object.
print("1d. Planted faults: each layout check must catch one")


def fresh():
    return pcbnew.LoadBoard(f"{PROJECT}.kicad_pcb")


def add_track(b, net, layer, x1, y1, x2, y2, width=0.25):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(quality.point(x1, y1)); t.SetEnd(quality.point(x2, y2)); t.SetWidth(pcbnew.FromMM(width))
    t.SetLayer(b.GetLayerID(layer)); t.SetNet(b.FindNet(net)); b.Add(t)


_stderr = os.dup(2)
os.dup2(os.open(os.devnull, os.O_WRONLY), 2)
# a 3 mm signal track on the front, over the supply plane, where the layer beneath is not ground
planted = fresh(); add_track(planted, "/DRV8301/SENS_A", "F.Cu", 100.0, 21.0, 103.0, 21.0)
caught_ground = bare_ground(planted)[2][0]
# the ground via beside C76 taken away
planted = fresh()
pad = next(p for p in planted.FindFootprintByReference("C76").Pads() if p.GetNetname() == "GND").GetPosition()
near = min(quality.vias_of(planted, "GND"), key=lambda v: (v.GetPosition() - pad).EuclideanNorm())
planted.Remove(near)
caught_decoupling = decoupling_worst(planted)
# four more ground vias side by side across the supply plane, then the zones refilled
planted = fresh()
for k in range(4):
    v = pcbnew.PCB_VIA(planted); v.SetPosition(quality.point(99.5 + 1.2 * k, 21.0)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetWidth(pcbnew.F_Cu, pcbnew.FromMM(0.8)); v.SetDrill(pcbnew.FromMM(0.4))
    v.SetNet(planted.FindNet("GND")); planted.Add(v)
pcbnew.ZONE_FILLER(planted).Fill(planted.Zones())
caught_supply = supply_narrowest(planted, "In1.Cu", COLUMN_BAND)
# a measured-signal track 0.35 mm from a gate-drive track, on a copy checked by KiCad itself
with tempfile.TemporaryDirectory() as folder:
    shutil.copytree(HERE / "kicad", folder, dirs_exist_ok=True)
    planted = pcbnew.LoadBoard(f"{folder}/{PROJECT.name}.kicad_pcb")
    add_track(planted, "/DRV8301/GH_A", "B.Cu", 66.0, 41.0, 68.0, 41.0)
    add_track(planted, "/DRV8301/SENS_A", "B.Cu", 66.0, 41.6, 68.0, 41.6)
    pcbnew.SaveBoard(f"{folder}/{PROJECT.name}.kicad_pcb", planted)
    os.dup2(_stderr, 2)
    kicad("pcb", "drc", "--severity-error", "--format", "json", "-o", f"{folder}/drc.json", f"{folder}/{PROJECT.name}.kicad_pcb")
    caught_rule = len(keep_away(json.loads(pathlib.Path(folder, "drc.json").read_text())))
os.dup2(_stderr, 2)

report(caught_rule == len(found) + 1, f"keep-away rule: a signal track planted 0.35 mm from a gate-drive track raises the count from {len(found)} to {caught_rule}")
report(caught_ground > MAX_BARE, f"ground under tracks: a planted 3 mm track over the supply plane gives a gap of {caught_ground} mm")
report(caught_decoupling > MAX_REACH, f"decoupling: with C76's ground via removed, the worst distance becomes {caught_decoupling:.2f} mm")
report(width_worst(board, {**CURRENT, "VCC": 0.3})[0] < MIN_FACTOR, "track width: if the 3.3 V supply track had to carry 0.3 A, the check would fail")
report(caught_supply < UPSTREAM_NARROWEST["In1.Cu"], f"supply plane: four more vias planted in a row narrow In1.Cu to {caught_supply:.2f} mm")

# --- 1e. Could a factory make it? ------------------------------------------
# The board's smallest features against what three assembly companies say they
# can make. Their figures were read from their websites: see
# docs/reference/fabricators. It does not ask whether they stock our parts,
# what it costs, or how long it takes.
print("1e. Could a factory make this board? (limits read from their websites)")
FABRICATORS = json.loads((HERE / "../../docs/reference/fabricators/limits.json").read_text())
smallest = quality.board_minimums(board)
print("        this board: narrowest track %(track).2f mm, copper gap %(gap).2f mm, smallest hole %(drill).2f mm, "
      "via ring %(ring).2f mm, closest holes %(hole_gap).2f mm apart, %(layers)d layers, " % smallest
      + ("parts on both sides" if smallest["two_sided"] else "parts on one side"))
# The recorded answer for each. MacroFab's "no" is upstream's doing: seven pairs of
# upstream ground vias sit 0.44 to 0.49 mm apart, and MacroFab's page asks for 0.5 mm
# between drilled holes (taken as edge to edge). None of the holes change 01 added is involved.
KNOWN_MAKEABLE = {"JLCPCB": True, "PCBWay": True, "MacroFab": False}
for name, limits in FABRICATORS["fabricators"].items():
    reasons = quality.cannot_make(smallest, limits)
    report((not reasons) == KNOWN_MAKEABLE[name], f"{name} ({limits['where']}): "
           + ("within every limit read" if not reasons else "NOT as it stands: " + "; ".join(reasons)) + " (as recorded)")
too_small = dict(smallest, drill=0.08)
report(all(quality.cannot_make(too_small, limits) for limits in FABRICATORS["fabricators"].values()),
       "planted fault: with one hole shrunk to 0.08 mm, every one of them says no")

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

# The firmware switches the current filter with one pin. It must be the pin we wired.
port, pad = re.search(r"#define\s+CURRENT_FILTER_ON\(\)\s+palSetPad\(GPIO(\w), (\d+)\)", config).groups()
pin, name = kicad_values.FILTER_CONTROL["CURR_FILTER"]
report(name == f"P{port}{pad}", f"current filter control pin         {name:<10s} firmware CURRENT_FILTER_ON drives P{port}{pad}")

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
names = ["sh_a", "sh_b", "i_a", "i_b", "i_c", "curr_a", "curr_b", "sens_a", "sens_b", "sens_supply", "supply"]


def load(file):
    data = np.loadtxt(OUT / file)
    return data[:, 0], dict(zip(names, data[:, 1::2].T))


t, sig = load("sim.dat")                # both filters off
t_f, sig_f = load("sim_filtered.dat")   # both filters on


def mean(x, time=None):
    time = t if time is None else time
    return np.trapezoid(x, time) / (time[-1] - time[0])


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

# --- 4b. The switchable filters: cutoff frequencies ----------------------
print("   Filters: cutoff frequencies, from a frequency sweep")
r_cf, c_cf, c_slow, c_pf = (params[k][0] for k in ("r_cfilt", "c_cfilt", "c_cfilt_slow", "c_pfilt"))
r_th = r_top * r_bot / (r_top + r_bot)  # what a capacitor on the divider's middle sees: both resistors in parallel


def cutoff(r, c):
    return 1 / (2 * np.pi * r * c)


hand_cutoff = {
    "current filter, fast (switch open)": cutoff(r_cf, c_cf),
    "current filter, slow (switch closed)": cutoff(r_cf, c_cf + c_slow),
    "phase voltage filter on": cutoff(r_th, c_pf),
    "phase voltage filter off": cutoff(r_th, COFF_SW),  # only the open switch's own capacitance is left
}
subprocess.run(["ngspice", "-b", "filters.cir"], cwd=HERE, check=True, capture_output=True, timeout=120)
sweep = np.loadtxt(OUT / "filters.dat")
freq = sweep[:, 0]
for column, (name, want) in enumerate(hand_cutoff.items()):
    gain = sweep[:, 1 + 2 * column]
    target = gain[0] / np.sqrt(2)
    k = np.argmax(gain < target)  # first point below the target; interpolate between it and the one before
    found = np.exp(np.interp(np.log(target), np.log(gain[[k, k - 1]]), np.log(freq[[k, k - 1]])))
    err = abs(found - want) / want
    report(err < 0.02, f"{name:38s} sim {found:11.4g} Hz  hand {want:11.4g} Hz  diff {err:5.2%} (limit 2%)")

# --- 4c. The power stage again, with both filters on ---------------------
print("   Filters on: the same test, PHASE_FILTER and CURR_FILTER both high")
# The phase voltage reading is now a square wave smoothed by a capacitor.
# Its average is unchanged. What is left of the square wave is a ripple:
# the capacitor charges towards the high level for t_hi, then discharges
# towards zero for the rest of the period, and in steady state the two
# cancel. The switch's resistance lets a small part (a) of the square wave
# straight through.
period = 1 / FSW
tau = (r_th + RON_SW) * c_pf
a = RON_SW / (r_th + RON_SW)
t_hi = D_A * period - TDEAD
v_hi = divider * VBUS
v_cap_max = v_hi * (1 - np.exp(-t_hi / tau)) / (1 - np.exp(-period / tau))
v_cap_min = v_cap_max * np.exp(-(period - t_hi) / tau)
ripple = v_hi * a + (v_cap_max - v_cap_min) * (1 - a)

for name, got_value, want, tolerance in [
    ("phase A voltage reading, average (V)", mean(sig_f["sens_a"], t_f), hand["phase A voltage reading (V)"][0], 0.01),
    ("phase A voltage reading, ripple (mV)", np.ptp(sig_f["sens_a"]) * 1e3, ripple * 1e3, 0.03),
    ("current signal A above midpoint (mV)", (mean(sig_f["curr_a"], t_f) - VCC / 2) * 1e3, hand["current signal A above midpoint (mV)"][0], 0.02),
]:
    err = abs(got_value - want) / abs(want)
    report(err < tolerance, f"{name:38s} sim {got_value:9.4f}  hand {want:9.4f}  diff {err:5.2%} (limit {tolerance:.0%})")
print(f"        phase A voltage reading swings {np.ptp(sig['sens_a']) * 1e3:.0f} mV with the filter off, {np.ptp(sig_f['sens_a']) * 1e3:.0f} mV with it on")
print(f"        current signal A ripple: {np.ptp(sig['curr_a']) * 1e3:.2f} mV on the fast setting, {np.ptp(sig_f['curr_a']) * 1e3:.2f} mV on the slow setting")

# --- Plot: the last three PWM periods ------------------------------------
shown = t > t[-1] - 3 / FSW
us = (t[shown] - t[shown][0]) * 1e6
shown_f = t_f > t_f[-1] - 3 / FSW
us_f = (t_f[shown_f] - t_f[shown_f][0]) * 1e6
fig, axes = plt.subplots(4, 1, figsize=(9, 10), sharex=True)
axes[0].plot(us, sig["sh_a"][shown], label="phase A")
axes[0].plot(us, sig["sh_b"][shown], label="phase B")
axes[0].set(ylabel="switch node (V)", title="Switch nodes: A is high slightly longer than B")
axes[0].legend(loc="center right")
for key, label in [("i_a", "phase A"), ("i_b", "phase B"), ("i_c", "phase C")]:
    axes[1].plot(us, sig[key][shown], label=label)
axes[1].set(ylabel="phase current (A)", title="Motor currents: A out, split equally between B and C coming back")
axes[1].legend(loc="center right")
axes[2].plot(us, sig["curr_a"][shown] * 1e3, label="phase A, fast filter")
axes[2].plot(us_f, sig_f["curr_a"][shown_f] * 1e3, label="phase A, slow filter")
axes[2].plot(us, sig["curr_b"][shown] * 1e3, label="phase B, fast filter")
axes[2].axhline(VCC / 2 * 1e3, ls="--", c="gray", label="zero current")
axes[2].set(ylabel="current signal (mV)", title="What the controller's converter sees for current")
axes[2].legend(loc="center right")
axes[3].plot(us, sig["sens_a"][shown], label="phase A, filter off")
axes[3].plot(us_f, sig_f["sens_a"][shown_f], label="phase A, filter on")
axes[3].axhline(hand["phase A voltage reading (V)"][0], ls="--", c="gray", label="the average, by hand")
axes[3].set(ylabel="voltage reading (V)", xlabel="time (microseconds)", title="What the controller's converter sees for phase A voltage")
axes[3].legend(loc="center right")
fig.tight_layout()
fig.savefig(HERE / "power_stage.png", dpi=110)

sys.exit(0 if ok else 1)
