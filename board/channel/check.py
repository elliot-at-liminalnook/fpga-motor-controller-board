#!/usr/bin/env python3
"""Every check on the prototype channel, in one run. `make check` runs this.

It never changes the board: run layout.py to rebuild that. It DOES rewrite
the schematic: step 1 runs schematic.py, which regenerates
kicad/channel.kicad_sch from circuit.py and then checks it, so the
schematic checked is always the one circuit.py describes. It also writes
report files into out/, each deleted first so that an old one is never read.

  1. Schematic: KiCad's electrical rule check, and the round trip against circuit.py.
     1b. What each control input rests at when the FPGA is blank or hung, or the logic (CAN) side or the battery side has no power (failsafe.py).
  2. Board: KiCad's design rule check, compared with a recorded state.
  3. Board against the three assembly companies' limits.
  4. Layout quality: the isolation gap, planes under tracks, decoupling.
  5. Heat: the vias under each MOSFET and what they touch, then the hand calculation in thermal.py.
  6. Footprints: the MOSFET's and the gate driver's pads, measured on the board against TI's drawings.

The board is a first pass. "Recorded state" means the check passes when
the board is exactly as unfinished as we have written down, and fails if
it gets worse or better without the record being updated.
"""
import collections
import json
import math
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "../../sim/baseline_vesc6"))
OUT = HERE / "out"
PCB = pathlib.Path(os.environ.get("CHANNEL_PCB", HERE / "kicad" / "channel.kicad_pcb"))   # another board only to try a check on it
ok = True

# ---- recorded state of the board (update when the layout changes, and say why in STATUS.md)
KNOWN_DRC_ERRORS = {}
# Warnings are held to the same standard as errors: none, of any type. With a hundred "harmless" warnings on
# the list nobody reads the list, and on 2026-11-25 150 of them ("via not connected") turned out to be a
# real fault. A type that cannot be cleared is recorded here with its count, and the reason in STATUS.md.
# None. From 2026-11-27 (in-line sensing) until the negotiating router took over the same day, KiCad reported one
# "copper sliver": a thin wedge where three VBUS tracks met at a shallow angle by the gate driver.
# One since 2026-11-28: "footprint J8 does not match the copy in its library". J8 is the USB-C socket, on KiCad's own
# footprint. Its two locating holes are listed in the library on the front and back copper layers ("F&B.Cu"); KiCad
# 9.0.8 writes them into a four-layer board as on every copper layer ("*.Cu") and then reports its own change. Shown
# in a scratch board with nothing else on it. Nothing about the holes differs. Not cleared: recorded.
KNOWN_DRC_WARNINGS = {"lib_footprint_mismatch": 1}
# Parts whose name is not printed on the board because layout.py found no free place for it (hiding a name
# is also the cheap way to silence a silkscreen warning, so the list is recorded and has to match).
# Two (U4, U6) from 2026-11-27, when the phase-voltage dividers left the crowded block, until the FPGA block came on
# on 2026-11-28: seven of its parts, in the tight places round the FPGA and the enable chain, have no room for a name.
# Worse, and recorded as such.
# 32 since the USB block came on the same day: 23 more, most of them the small parts packed round the USB bridge and
# the socket in the strip along the bottom edge, and the status lights in their corner. Worse again, and recorded.
KNOWN_UNPRINTED_NAMES = ["C45", "C66", "C69", "C83", "C86", "C87", "C90", "C95", "C101", "D2", "D3", "FB1", "FB2", "FB3", "R29", "R30", "R31", "R38",
                         "R45", "R46", "R49", "R53", "R57", "R58", "R62", "R64", "R66", "U4", "U6", "U10", "U15", "Y2"]
KNOWN_UNROUTED = 0
KNOWN_HV_TOO_CLOSE = 0          # places where battery-voltage copper is within 0.6 mm of a logic signal (decisions.md, 16a)
KNOWN_PARITY = {}
KNOWN_MAKEABLE = {"JLCPCB": True, "PCBWay": True, "MacroFab": True}
VIAS_PER_MOSFET = 90           # a 9 x 10 grid under each D2PAK's tab (25 under the 5 x 6 mm part before 2026-11-27)
# Layout quality, as measured on the first complete board. These are findings to work down, not targets.
# Chip supply pins whose capacitor, or its ground via, is further than the limits below. None until 2026-11-28. The
# seven are all in the FPGA block: four of the FPGA's own supply pins (5, 29, 30, 33), whose capacitors sit in the
# corners between its fans of tracks, 5 to 7 mm away (decisions.md, 31 o); the supply switch's two output pins, whose
# nearest capacitor on that rail is the flash's, 7 to 8 mm away; and the watchdog's supply pin, 5.4 mm. Worse than
# before, and recorded as such: a finding to work down, not a target.
# Nine since the USB block: the supply switch-over's two output pins (U26.2 and U26.7) are 4.4 and 5.6 mm from its
# output capacitor. They are outputs onto the 3.3 V rail, like the supply switch's two above. None of the USB bridge's
# own supply pins is on the list.
KNOWN_FAR_DECOUPLING = 9
# The gate driver's own capacitors (drivercaps.py) that are further from their pins than the limits below, by the
# datasheet's name for each. Measured for the first time on 2026-11-25: all but CVREF were 9 to 17 mm away by copper.
KNOWN_FAR_DRIVER_CAPS = ["CVM1", "CVCP", "CVGLS", "CSW", "CDVDD", "CIN", "CVCC"]   # CBST left with the driver's regulator, 2026-11-30
SENSE_TAKEOFF_MAX = 0.2         # mm: how far from the middle of a shunt pad's inner edge a sense connection may start
# mm: how much longer one sense track of a shunt's pair may be than the other. No reference, design decision, and set
# AFTER measuring: the first board with sense pairs gave differences of 4.7, 3.1 and 1.1 mm on pairs 36 to 58 mm long.
# The difference itself costs nothing electrically (almost no current flows in these tracks); it is watched because a
# pair that stops running side by side shows up as a difference in length.
SENSE_PAIR_MISMATCH = 5.0
# Stretches of signal track longer than 2 mm with no plane on the next layer. None until 2026-11-28; two since the
# 0.6 mm rule (decisions.md, 16a) pulled the planes back from battery-voltage vias and pins. Worse, and recorded as such.
KNOWN_BARE_STRETCHES = 2
KNOWN_TRACK_GEOMETRY = (0, 0, 0)   # overlaps, tiny pieces, sharp joins: 178, 77 and 24 before tools/router/tidy.py (2026-11-27)
KNOWN_LONGEST_BARE = 2.24       # mm, the longest of them (on BUCK_RT), followed end to end round bends. 1.12 until the 0.6 mm
                                # rule on 2026-11-28. 1.74 with the greedy router, until
                                # the negotiating router (tools/router) took over on 2026-11-27. (13 and 4.5 mm before the inner
                                # planes' clearance went from 0.5 to 0.2 mm.)
# Smallest copper-to-copper distance across the isolation gap, on any layer, in mm. The copper areas set it.
KNOWN_GAP_COPPER = 3.0
# The isolators' own pads, inner edge to inner edge across the part, in mm, with TI's IPC-7351 nominal land pattern
# footprint. It is LESS than the part's package gives (more than 8 mm, see ISO_PACKAGE_CREEPAGE below): a
# recorded finding, not a target. It does not set the board's figure today, because the 3 mm above is smaller.
KNOWN_ISOLATOR_PAD_GAP = 7.30   # TI's own 7.3 (SLLSER1H page 47) since the isolators got TI's footprint on 2026-11-27; KiCad's gave 7.25
# Bulk capacitors across the battery supply (sim/09_bus_capacitors). The lesson recommends six. Five were fitted, and
# one recorded as missing, until the owner chose six on 2026-11-28 (decisions.md, 23). The last figure is the largest
# distance, in mm, from a can's middle to the middle of the nearest high-side MOSFET. The lesson wants the cans BESIDE
# the half-bridges (it assumed 10 nH of copper between them); most are not, and that is recorded here too.
KNOWN_BULK_CAPS = 6
KNOWN_BULK_CAPS_SHORT = 0
KNOWN_BULK_FARTHEST = 28.0       # 27.9 until the Infineon D2PAKs moved the left cans 0.4 mm (decisions.md, 34); 27.6 with five cans, until 2026-11-28; 30.0 until the D2PAKs (decisions.md, 29) turned the power stage upside down; 29.6 before decisions.md, 25


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def run_tool(command, makes, timeout=600):
    """Run an outside program that writes report files, and refuse to go on unless it really did.

    Until 2026-11-25 the return code was not looked at and the old report was left in place, so a run that
    crashed, was killed for memory or timed out was judged on the PREVIOUS run's report. Now every file the
    program is meant to write is deleted first, and a non-zero return code, a time-out or a missing file stops
    the whole check: nothing after it could be trusted.
    """
    for f in makes:
        f.unlink(missing_ok=True)
    try:
        run = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        why = f"exited with code {run.returncode}: {run.stderr.strip()[-300:]}" if run.returncode else ""
    except subprocess.TimeoutExpired:
        why = f"did not finish in {timeout} s"
    except OSError as e:
        why = f"could not be started: {e}"
    missing = [f.name for f in makes if not f.exists()]
    if not why and missing:
        why = "wrote no " + ", ".join(missing)
    if why:
        print(f"  FAIL  {' '.join(command[:3])} {why}")
        print("        Stopping: no report from this run exists, and an older one must not be read in its place.")
        sys.exit(1)


def section(title, command, *arguments, makes=()):
    """Run one of this folder's scripts and show its PASS and FAIL lines. `makes`: report files it writes, deleted first."""
    global ok
    print(title)
    for f in makes:
        f.unlink(missing_ok=True)
    try:
        run = subprocess.run([sys.executable, str(HERE / command), *arguments], capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        ok = False
        print("  FAIL ", command, "did not finish in 600 s")
        return
    shown = 0
    for line in run.stdout.splitlines():
        if "PASS" in line or "FAIL" in line or line.startswith("        "):
            print(line)
            shown += "PASS" in line or "FAIL" in line
    missing = [f.name for f in makes if not f.exists()]
    if run.returncode or missing or not shown:
        ok = False
        print("  FAIL ", command, f"exited with code {run.returncode}" if run.returncode else "wrote no " + ", ".join(missing) if missing else "printed no result at all", run.stderr[-300:])


board_saved = PCB.stat().st_mtime_ns      # looked at again at the very end: the board must not change under the check
section("1. Schematic (schematic.py, which rewrites kicad/channel.kicad_sch from circuit.py first)", "schematic.py",
        makes=[OUT / "erc.json", OUT / "channel.xml"])
# What every control input rests at when the FPGA is blank or hung, or one side of the barrier has no power: worked out from
# circuit.py's parts (which isolator type drives each net, which resistors pull it). Until 2026-11-25 the three
# chip selects rested LOW, which selects all three chips at once, and nothing here said so.
section("1b. Resting levels with one side unpowered (failsafe.py)", "failsafe.py")
# The USB block (2026-11-28): the levels, currents and thresholds that follow from its parts, each beside a hand calculation.
section("1c. The USB block's sums (usbpower.py)", "usbpower.py")
section("1d. The full-feature blocks' sums (blocks.py)", "blocks.py")

print("2. Board: KiCad's rule check, against the recorded state")
OUT.mkdir(exist_ok=True)
run_tool(["kicad-cli", "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", str(OUT / "drc.json"), str(PCB)],
         makes=[OUT / "drc.json"])
drc = json.loads((OUT / "drc.json").read_text())
if drc.get("source") != PCB.name or not {"violations", "unconnected_items", "schematic_parity"} <= set(drc):
    print(f"  FAIL  the rule check's report is not a full report on {PCB.name} (it names {drc.get('source')!r}). Stopping.")
    sys.exit(1)
errors = dict(collections.Counter(v["type"] for v in drc["violations"] if v["severity"] == "error"))
parity = dict(collections.Counter(v["type"] for v in drc.get("schematic_parity", [])))
report(errors == KNOWN_DRC_ERRORS, f"rule check errors: {errors or 'none'} (recorded: {KNOWN_DRC_ERRORS or 'none'})")
warnings = dict(collections.Counter(v["type"] for v in drc["violations"] if v["severity"] != "error"))     # same report: no second run of KiCad
report(warnings == KNOWN_DRC_WARNINGS, f"rule check warnings: {warnings or 'none'} (recorded: {KNOWN_DRC_WARNINGS or 'none'})")
report(len(drc["unconnected_items"]) == KNOWN_UNROUTED, f"connections not yet routed: {len(drc['unconnected_items'])} (recorded: {KNOWN_UNROUTED})")
report(parity == KNOWN_PARITY, f"schematic against board: {parity or 'no differences'} (recorded: {KNOWN_PARITY or 'none'})")
# The owner's rule of 2026-11-28 (decisions.md, 16a): copper at battery voltage stays 0.6 mm from logic signals. It is a
# rule of its own in kicad/channel.kicad_dru, written by layout.py, and KiCad's check above has already applied it.
# Counted here by name as well, and the rule file is read to see that the rule is really in it: a deleted rule file
# would otherwise look the same as a board with nothing to report.
RULES = PCB.with_suffix(".kicad_dru")
rule_text = RULES.read_text() if RULES.exists() else ""
too_close = [v for v in drc["violations"] if "battery voltage to logic" in v["description"]]
report('(rule "battery voltage to logic"' in rule_text and "(min 0.6mm)" in rule_text and "A.NetName == 'VBUS'" in rule_text and len(too_close) == KNOWN_HV_TOO_CLOSE,
       f"battery-voltage copper within 0.6 mm of a logic signal: {len(too_close)} places (recorded: {KNOWN_HV_TOO_CLOSE}); the rule is "
       + ("in" if '(rule "battery voltage to logic"' in rule_text else "NOT in") + f" {RULES.name}")
print("        Not covered by this rule, on purpose: two pads of one part (the part's own pin spacing wins); ground; the gate driver's own")
print("        low-voltage nets. The 0.6 mm is an interim figure with no standard behind it.")

_stderr = os.dup(2)
os.dup2(os.open(os.devnull, os.O_WRONLY), 2)      # silence KiCad's start-up chatter
import pcbnew  # noqa: E402
import board_quality as quality  # noqa: E402
board = pcbnew.LoadBoard(str(PCB))
# A second copy, in memory only, whose copper areas are poured again, to compare with the fill saved in the file.
again = pcbnew.LoadBoard(str(PCB))
again.BuildConnectivity()                    # without this KiCad's filler leaves a moat round vias (found 2026-11-25)
pcbnew.ZONE_FILLER(again).Fill(again.Zones())
os.dup2(_stderr, 2)
unprinted = sorted((f.GetReference() for f in board.GetFootprints() if not f.Reference().IsVisible()), key=lambda r: (r.rstrip("0123456789"), len(r), r))
report(unprinted == KNOWN_UNPRINTED_NAMES, f"part names printed on the board: {len(board.GetFootprints()) - len(unprinted)} of {len(board.GetFootprints())}; "
       f"not printed, for want of a free place: {' '.join(unprinted) or 'none'} (recorded: {' '.join(KNOWN_UNPRINTED_NAMES) or 'none'})")

def mm(v):
    return pcbnew.ToMM(v)


# A "zone" is an outline that KiCad pours copper into; the poured copper (the "fill") is saved in the board file.
# kicad-cli's rule check and every measurement below use the SAVED fill: neither pours it again. So a board saved
# with no fill, or with a fill from before its last change, would be judged on copper that is not what a factory
# would get (with no fill at all, "no copper in the isolation gap" is true of an empty board).
# The file records no time for a fill and no mark that it is out of date, so that cannot simply be read. Instead:
#  - every zone must have a fill, with copper in it, on each of its layers;
#  - a copy of the board is poured again in memory (never saved), and every zone's copper area on every layer
#    must come out the same as what is saved.
zones = [z for z in board.Zones() if not z.GetIsRuleArea()]
empty = [f"{z.GetNetname()} on {board.GetLayerName(layer)}" for z in zones for layer in z.GetLayerSet().Seq()
         if not z.IsFilled() or z.GetFilledPolysList(layer).OutlineCount() == 0 or z.GetFilledPolysList(layer).Area() <= 0]
zone_layers = sum(len(list(z.GetLayerSet().Seq())) for z in zones)
report(zones and not empty, f"copper areas: {len(zones)} zones on {zone_layers} zone layers, {len(empty)} with no copper poured" + (": " + ", ".join(empty[:4]) if empty else ""))
saved_area = {(z.m_Uuid.AsString(), layer): z.GetFilledPolysList(layer).Area() / 1e12 for z in zones for layer in z.GetLayerSet().Seq()}
fresh_area = {(z.m_Uuid.AsString(), layer): (z.GetNetname(), z.GetFilledPolysList(layer).Area() / 1e12) for z in again.Zones() if not z.GetIsRuleArea() for layer in z.GetLayerSet().Seq()}
STALE_TOLERANCE = 0.01    # mm2. Pouring the same board twice agrees to a millionth of a mm2; the smallest track piece moved changes more than this.
stale = [f"{net} on {board.GetLayerName(key[1])}: {saved_area.get(key, 0):.2f} mm2 saved, {area:.2f} poured again"
         for key, (net, area) in fresh_area.items() if abs(saved_area.get(key, 0) - area) > STALE_TOLERANCE]
report(len(saved_area) == len(fresh_area) and not stale, f"and the saved copper is up to date: poured again in memory, {len(stale)} of {len(fresh_area)} zone layers change area by more than {STALE_TOLERANCE} mm2"
       + (": " + "; ".join(stale[:3]) if stale else ""))
print("        Not covered: a change that moves copper without changing any zone's area by 0.01 mm2. The file itself records neither")
print("        when a fill was made nor whether it is out of date, so the comparison above is the only evidence.")
del again

print("3. Could a factory make it? (limits read from their websites, see docs/reference/fabricators)")
limits = json.loads((HERE / "../../docs/reference/fabricators/limits.json").read_text())["fabricators"]
# pad_holes: the smallest hole is looked for among the holes in parts' pads as well as among the vias. Until
# 2026-11-25 only vias were looked at and this line said 0.30 mm, while the gate driver's centre pad carries
# 0.20 mm holes. "Ring" is the copper left round a hole.
smallest = quality.board_minimums(board, pad_holes=True)
via_drill = min(mm(t.GetDrill()) for t in board.GetTracks() if t.GetClass() == "PCB_VIA")
print("        this board: narrowest track %(track).2f mm, copper gap %(gap).2f mm, smallest hole %(drill).2f mm (vias and pads), "
      "via ring %(ring).2f mm, ring round a pad's hole %(pad_ring).2f mm, closest holes %(hole_gap).2f mm apart, %(layers)d layers, " % smallest
      + ("parts on both sides" if smallest["two_sided"] else "parts on one side"))
print(f"        (smallest via hole {via_drill:.2f} mm; the gap is the board's own rule, which the rule check enforces, not a measurement)")
for name, limit in limits.items():
    reasons = quality.cannot_make(smallest, limit)
    # The ring round a pad's hole is held to the same figure as a via's ring: the limits file has only the one.
    if limit["min_via_ring"] is not None and smallest["pad_ring"] is not None:
        if smallest["pad_ring"] < limit["min_via_ring"] - 1e-5:
            reasons.append(f"copper ring round a pad's hole {smallest['pad_ring']:.3f} mm is under their {limit['min_via_ring']} mm")
        elif smallest["pad_ring"] < limit["min_via_ring"] + 0.01:
            print(f"        {name}: the ring round a pad's hole, {smallest['pad_ring']:.2f} mm, meets their {limit['min_via_ring']} mm with nothing to spare")
    report((not reasons) == KNOWN_MAKEABLE[name], f"{name} ({limit['where']}): " + ("within every limit read" if not reasons else "NOT as it stands: " + "; ".join(reasons)))
report(not smallest["two_sided"], "all parts are on one side, as decided")
# Two more of MacroFab's listed minimums, which the limits file does not carry: copper to board edge 0.0762 mm,
# and pin spacing 0.3 mm for leaded and leadless packages. Read from the same page on the same day.
box = board.GetBoardEdgesBoundingBox()
to_edge = min(min(mm(p.x - box.GetLeft()), mm(box.GetRight() - p.x), mm(p.y - box.GetTop()), mm(box.GetBottom() - p.y)) - mm(t.GetWidth()) / 2
              for t in board.GetTracks() if t.GetClass() != "PCB_VIA" for p in (t.GetStart(), t.GetEnd()))
pitches = []
for f in board.GetFootprints():
    spots = sorted({(round(mm(p.GetPosition().x), 3), round(mm(p.GetPosition().y), 3)) for p in f.Pads() if p.GetNumber() and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD})
    pitches += [math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(spots) for b in spots[i + 1:]]
report(to_edge >= 0.0762 and min(pitches) >= 0.3, f"MacroFab, two more rules: tracks stay {to_edge:.2f} mm from the board edge (they ask 0.08); "
       f"closest pins are {min(pitches):.2f} mm apart (they ask 0.3)")

print("4. Layout quality (limits are design decisions, as on the reference board)")

BARRIER = (159.0, 162.0)       # mm: the isolation gap, as in layout.py (143 to 146 until layout.py moved it on 2026-11-29)
# The gap is typed here a second time on purpose, and compared with layout.py's: on 2026-11-29 layout.py moved it and
# this copy was not changed, so every isolation figure below measured an empty strip of board until 2026-11-30.
_laid = next((line for line in (HERE / "layout.py").read_text().splitlines() if line.startswith("BARRIER_X")), "")
report(_laid.split("#")[0].replace(" ", "") == f"BARRIER_X=({BARRIER[0]},{BARRIER[1]})",
       f"the isolation gap checked here, x = {BARRIER[0]} to {BARRIER[1]} mm, is the one layout.py lays out: {_laid.split('#')[0].strip() or 'not found'}")
PLANE_NETS = {"GND", "GND_F", "VBUS", "+3V3", "+5V_F"}
MAX_BARE, MAX_TO_CAP, MAX_CAP_TO_VIA = 2.0, 4.0, 3.0


# a. the isolation gap carries no copper at all
# A track counts if any of its copper is in the gap: its span from end to end, widened by half its width. Until
# 2026-11-25 only the two END points were tested, so a track laid right across the gap, with both ends outside
# it, was not seen (planted.py, fault gap_track_across, found this).
def reach(t):
    if t.GetClass() == "PCB_VIA":
        return mm(t.GetPosition().x) - mm(t.GetWidth(pcbnew.F_Cu)) / 2, mm(t.GetPosition().x) + mm(t.GetWidth(pcbnew.F_Cu)) / 2
    return min(mm(t.GetStart().x), mm(t.GetEnd().x)) - mm(t.GetWidth()) / 2, max(mm(t.GetStart().x), mm(t.GetEnd().x)) + mm(t.GetWidth()) / 2
inside = [t for t in board.GetTracks() if reach(t)[0] < BARRIER[1] and reach(t)[1] > BARRIER[0]]
# Pads, and any copper shape drawn inside a footprint or on the board, are tested the same way (until 2026-11-25
# they were not looked at). The three isolators are the only parts that may bridge the gap, and they need no
# exception: their plastic bodies lie over it, but their pins land on pads about 2 mm clear of it on either side.
# A pad of theirs inside the gap would be counted like anyone else's.
copper_layers = [layer for layer in board.GetEnabledLayers().Seq() if pcbnew.IsCopperLayer(layer)]


def box_of(item):
    b = item.GetBoundingBox()
    return mm(b.GetLeft()), mm(b.GetRight()), mm(b.GetTop()), mm(b.GetBottom())


# every piece of copper that is not zone fill: (net, layers, left, right, top, bottom, what it is)
pieces = []
for t in board.GetTracks():
    lo, hi = reach(t)
    pieces.append((t.GetNetname(), copper_layers if t.GetClass() == "PCB_VIA" else [t.GetLayer()], lo, hi,
                   min(mm(t.GetStart().y), mm(t.GetEnd().y)) - mm(t.GetWidth(pcbnew.F_Cu) if t.GetClass() == "PCB_VIA" else t.GetWidth()) / 2,
                   max(mm(t.GetStart().y), mm(t.GetEnd().y)) + mm(t.GetWidth(pcbnew.F_Cu) if t.GetClass() == "PCB_VIA" else t.GetWidth()) / 2, "track"))
for f in board.GetFootprints():
    for pad in f.Pads():
        on = [layer for layer in copper_layers if pad.IsOnLayer(layer)]
        if on:
            pieces.append((pad.GetNetname(), on, *box_of(pad), f"{f.GetReference()} pad {pad.GetNumber()}"))
    pieces += [("", [g.GetLayer()], *box_of(g), f"{f.GetReference()} drawn copper") for g in f.GraphicalItems() if pcbnew.IsCopperLayer(g.GetLayer())]
pieces += [("", [g.GetLayer()], *box_of(g), "drawn copper") for g in board.GetDrawings() if pcbnew.IsCopperLayer(g.GetLayer())]
pads_inside = [c[6] for c in pieces if c[6] != "track" and c[2] < BARRIER[1] and c[3] > BARRIER[0]]


def window(x0, x1, y0, y1):
    """A rectangle as a KiCad shape, to cut copper fills with."""
    shape = pcbnew.SHAPE_POLY_SET()
    shape.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        shape.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
    return shape


def cut(fill, shape):
    part = pcbnew.SHAPE_POLY_SET(fill)
    part.BooleanIntersection(shape)
    return part


# Zone fill: the fill's shape is cut with the gap's whole strip and the area left is measured. Until 2026-11-25
# it was sampled at points 0.25 by 1 mm apart from y = 1 to 49, which could miss a sliver, or the board's edges.
edge_box = board.GetBoardEdgesBoundingBox()
strip = window(BARRIER[0], BARRIER[1], mm(edge_box.GetTop()) - 1, mm(edge_box.GetBottom()) + 1)
fills = [(z.GetNetname(), layer, z.GetFilledPolysList(layer)) for z in board.Zones() for layer in z.GetLayerSet().Seq()]
filled = sum(cut(fill, strip).Area() for _, _, fill in fills) / 1e12
report(not inside and not pads_inside and filled == 0,
       f"isolation gap, {BARRIER[1] - BARRIER[0]:.0f} mm wide: {len(inside)} tracks or vias in it, {len(pads_inside)} pads or drawn copper shapes"
       + (f" ({', '.join(pads_inside[:3])})" if pads_inside else "") + f", {filled:.3f} mm2 of poured copper on {len(fills)} zone layers")

# No net may have copper on both sides. Each isolator pin belongs to one side only (its net carries the same
# signal's name with _F on the FPGA side), so the isolators need no exception here either: the signal crosses
# inside the part, as light or a field does, not as copper.
middle = (BARRIER[0] + BARRIER[1]) / 2
sides = collections.defaultdict(set)
for net, _, lo, hi, _, _, _ in pieces:
    sides[net] |= ({"power"} if lo < middle else set()) | ({"FPGA"} if hi > middle else set())
for net, _, fill in fills:
    if fill.OutlineCount():
        b = fill.BBox()
        sides[net] |= ({"power"} if mm(b.GetLeft()) < middle else set()) | ({"FPGA"} if mm(b.GetRight()) > middle else set())
sides.pop("", None)
both = sorted(n for n, where in sides.items() if len(where) == 2)
report(not both, f"no net has copper on both sides of the gap: {sum(1 for w in sides.values() if w == {'power'})} nets on the battery side (where the FPGA now is), "
       f"{sum(1 for w in sides.values() if w == {'FPGA'})} on the CAN side, {len(both)} on both" + (": " + ", ".join(both[:5]) if both else ""))


# How far apart the two sides' copper really is. "Creepage" is the shortest path along a surface between two
# conductors; on a bare board surface that is the copper-to-copper distance. Measured on each layer as the
# distance in x between the right-most copper of the power side and the left-most of the FPGA side (the true
# distance can only be equal or larger), over the whole board and again in the band under each isolator.
# From the isolator's datasheet, TI SLLSER1H (ISO776x), not from memory:
ISO_PACKAGE_CREEPAGE = 8.0     # mm. Page 9, section 5.6, DW-16 column: external creepage and clearance both ">8"
ISO_LAND_NOMINAL = 7.3         # mm. Page 47, DW0016B land pattern example, "IPC-7351 nominal: 7.3 mm clearance/creepage"
ISO_LAND_HV = 8.1              # mm. Page 47, the same drawing's "HV / isolation option": pads 9.75 apart instead of 9.3
def across(y0=None, y1=None):
    out = {}
    band = window(BARRIER[0] - 20, BARRIER[1] + 20, y0, y1) if y0 is not None else None
    for layer in copper_layers:
        left, right = [], []
        for net, on, lo, hi, top, bottom, _ in pieces:
            if layer in on and (y0 is None or (bottom > y0 and top < y1)):
                (left if lo < middle else right).append(hi if lo < middle else lo)
        for net, on, fill in fills:
            part = cut(fill, band) if band else fill
            if on == layer and part.OutlineCount():
                b = part.BBox()
                (left if mm(b.GetLeft()) < middle else right).append(mm(b.GetRight()) if mm(b.GetLeft()) < middle else mm(b.GetLeft()))
        out[board.GetLayerName(layer)] = (min(right) - max(left)) if left and right else float("inf")
    return out
whole = across()
isolators = sorted((f for f in board.GetFootprints() if f.GetValue().startswith("ISO77")), key=lambda f: f.GetReference())
under, pad_gap = {}, []
for f in isolators:
    boxes = [box_of(pad) for pad in f.Pads()]
    for name, d in across(min(b[2] for b in boxes), max(b[3] for b in boxes)).items():
        under[name] = min(d, under.get(name, float("inf")))
    # An isolator not straddling the gap has no pads on one side: count that as no gap at all (a fail), not a crash.
    pad_gap.append(min((b[0] for b in boxes if b[0] > middle), default=float("nan"))
                   - max((b[1] for b in boxes if b[1] < middle), default=float("nan")))
least = min(list(whole.values()) + list(under.values()))
report(len(isolators) == 1 and abs(least - KNOWN_GAP_COPPER) < 0.005 and abs(min(pad_gap) - KNOWN_ISOLATOR_PAD_GAP) < 0.005,
       "copper to copper across the gap, by layer: " + ", ".join(f"{k} {v:.2f}" for k, v in whole.items())
       + " mm; under the isolators: " + ", ".join(f"{k} {v:.2f}" for k, v in under.items())
       + f" mm (recorded smallest: {KNOWN_GAP_COPPER}); isolator pads {min(pad_gap):.2f} mm apart (recorded: {KNOWN_ISOLATOR_PAD_GAP})")
print(f"        The isolator's package gives more than {ISO_PACKAGE_CREEPAGE:.0f} mm (TI SLLSER1H page 9, DW-16). The board gives {least:.2f} mm, so the BOARD sets the figure,")
print(f"        not the part: quote {least:.1f} mm, never the part's 8. The pads alone ({min(pad_gap):.2f} mm) are also under the package's figure; TI's own drawing")
print(f"        (page 47) gives {ISO_LAND_NOMINAL} mm for the ordinary pad pattern and {ISO_LAND_HV} mm for its wider \"HV / isolation option\". This board uses the ordinary one.")
print("        Not covered: what distance 50 V needs (no spacing standard has been read); solder mask, dirt and moisture on the surface;")
print("        the distance through the board between layers; slots or cut-outs. Distances are measured in x only, from bounding boxes.")

# b. a plane on the next layer under every signal track
# The power nets PH_ and MOT_ are left out: their current flows in copper areas, and the vias that carry it cut a
# hole in both planes there by design. (MOT_ replaced SP_ on 2026-11-27, when the shunts moved into the motor wire.)
signals = sorted(n for n in {t.GetNetname() for t in board.GetTracks() if t.GetNetname()} - PLANE_NETS if not n.startswith(("PH_", "MOT_")))
# A track is saved as straight pieces. Until 2026-11-25 each piece was measured by itself, so a bare stretch that
# ran round a bend counted as two short ones. Now bare stretches that meet end to end are added together.
total, bare, worst, over = quality.uncovered_end_to_end(board, signals, reference={"F.Cu": "In1.Cu", "B.Cu": "In2.Cu"})
long_ones = [w for w in worst if w[0] > MAX_BARE]
longest = worst[0] if worst else (0.0, "", "", 0, 0)
report(len(long_ones) == KNOWN_BARE_STRETCHES and abs(longest[0] - KNOWN_LONGEST_BARE) < 0.006,
       f"plane under signal tracks: {len(long_ones)} stretches over {MAX_BARE} mm with no plane on the next layer (recorded: {KNOWN_BARE_STRETCHES}); "
       f"longest {longest[0]} mm, on {longest[1]} at ({longest[3]}, {longest[4]}); {bare:.0f} of {total:.0f} mm in all")
# "A plane" above means any plane, and they are not equally good. Ground is the quiet one. The battery plane
# (VBUS) carries the power stage's switching noise, so a signal whose only neighbour is VBUS is covered in name only.
ground_under = sum(v for k, v in over.items() if k.startswith("GND"))
print("        by which plane is underneath: ground " + f"{ground_under:.0f} mm; "
      + "; ".join(f"{k} {v:.0f} mm" for k, v in sorted(over.items()) if not k.startswith("GND")) + f"; nothing {bare:.0f} mm.")
print("        Not judged: the length over VBUS (the battery plane, which is noisy) has no limit set; that is the owner's decision.")
print("        Not covered: tracks on PH_ and MOT_ nets (left out by name); a piece that ends part-way along another is not followed into it.")
# The floor, by hand. A via or a through-hole pin passes through both planes, so each plane has a hole round it
# (its copper radius plus the plane's clearance). A track that ends on its own via or pin must cross that hole.
# Nothing else should bare a track: when the planes keep the same clearance as tracks do, a track's centre line
# is always further from another net's via than the edge of that via's hole.
# Since 2026-11-28 the planes do not all keep the same clearance: the battery plane keeps 0.6 mm (decisions.md, 16a), the
# others 0.2 mm. So each track end is counted with the clearance of the plane that is actually next to it there: the
# layer below a front track is In1.Cu, the layer above a back track is In2.Cu.
inner = [z for z in board.Zones() if (z.IsOnLayer(pcbnew.In1_Cu) or z.IsOnLayer(pcbnew.In2_Cu)) and not z.GetIsRuleArea()]
plane_gap = min(mm(z.GetLocalClearance() or 0) for z in inner)


def gap_at(layer, point):
    beside = pcbnew.In1_Cu if layer == pcbnew.F_Cu else pcbnew.In2_Cu
    here = [mm(z.GetLocalClearance() or 0) for z in inner if z.IsOnLayer(beside) and z.Outline().Contains(point)]
    return max(here) if here else plane_gap


barrels = {(t.GetNetname(), t.GetPosition().x, t.GetPosition().y): mm(t.GetWidth(pcbnew.F_Cu)) / 2 for t in board.GetTracks() if t.GetClass() == "PCB_VIA"}
barrels.update({(p.GetNetname(), p.GetPosition().x, p.GetPosition().y): mm(max(p.GetSize(pcbnew.F_Cu))) / 2
                for f in board.GetFootprints() for p in f.Pads() if p.GetDrillSize().x > 0})
ends = [barrels[key] + gap_at(t.GetLayer(), pt) for t in quality.tracks_of(board, signals) for pt in (t.GetStart(), t.GetEnd())
        if (key := (t.GetNetname(), pt.x, pt.y)) in barrels]
floor = sum(ends)
report(floor <= bare <= 1.25 * floor,
       f"of that, by hand: {len(ends)} track ends on their own via or pin, each crossing (copper radius + the plane's clearance there, {plane_gap:.1f} or 0.6 mm) of hole = {floor:.0f} mm; "
       f"measured {bare:.0f} mm (must be within 25% above)")
print("        the measured figure is higher because it samples every 0.1 mm and counts both edges of a hole (up to 0.1 mm per end),")
print("        and because a few back-layer tracks cross the 0.6 mm slot between the battery plane and the 3.3 V plane.")
print("        Not covered: how good a return path the 0.44 mm of plane left between two header pins is. Only presence is measured.")

# c. decoupling: every chip supply pin has a capacitor close by, and that capacitor's ground pad has a via close by
chips = [f for f in board.GetFootprints() if f.GetReference().startswith("U")]
caps = [f for f in board.GetFootprints() if f.GetReference().startswith("C")]
ground_vias = [t.GetPosition() for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() in ("GND", "GND_F")]
ground_vias += [p.GetPosition() for f in board.GetFootprints() for p in f.Pads() if p.GetNetname() in ("GND", "GND_F") and p.GetDrillSize().x > 0]


def gap(a, b):
    return math.hypot(mm(a.x - b.x), mm(a.y - b.y))


far = []
count = 0
for chip in chips:
    for pin in chip.Pads():
        if pin.GetNetname() not in ("+3V3", "+5V_F", "+3V3_FPGA", "+1V2", "VCCPLL") or not pin.GetNumber():
            continue
        count += 1
        best = min(((gap(pin.GetPosition(), c.GetPosition()), cap, [q for q in cap.Pads() if q.GetNetname().startswith("GND")])
                    for cap in caps for c in cap.Pads() if c.GetNetname() == pin.GetNetname()), key=lambda r: r[0])
        to_via = min(gap(best[2][0].GetPosition(), v) for v in ground_vias) if best[2] else 99.0
        if best[0] > MAX_TO_CAP or to_via > MAX_CAP_TO_VIA:
            far.append(f"{chip.GetReference()}.{pin.GetNumber()} ({best[0]:.1f} mm to {best[1].GetReference()}, then {to_via:.1f} mm to a ground via)")
report(len(far) == KNOWN_FAR_DECOUPLING, f"decoupling: {count} chip supply pins checked, {len(far)} beyond {MAX_TO_CAP} mm to a capacitor or {MAX_CAP_TO_VIA} mm on to a ground via"
       + (f" (recorded: {KNOWN_FAR_DECOUPLING}): " + "; ".join(far[:12]) if far or KNOWN_FAR_DECOUPLING else ""))

# c2. the gate driver's own capacitors. The check above looks at 3.3 V pins only; these sit on other nets. The
# datasheet (SLVSDY6A page 78, and page 48 for VCC) asks for them "as near to the pin as possible" and gives no
# figure, so the limit is a design decision: the same 4 mm as above, here measured along the copper from the
# capacitor's pad to the chip's pin, and the same 3 mm from a ground pad on to a ground via.
import drivercaps  # noqa: E402
driver_rows = drivercaps.measure(board)
driver_far = [name for name, _, ends in driver_rows
              if any(d > (MAX_CAP_TO_VIA if how == "to a ground via" else MAX_TO_CAP) for _, _, _, d, how in ends)]
report(driver_far == KNOWN_FAR_DRIVER_CAPS,
       f"gate driver capacitors: {len(driver_rows)} named by the datasheet, {len(driver_far)} beyond {MAX_TO_CAP} mm of copper to their pin or {MAX_CAP_TO_VIA} mm on to a ground via"
       f" (recorded: {len(KNOWN_FAR_DRIVER_CAPS)}): " + "; ".join(f"{name} {ref} " + "/".join(f"{pin} {d:.1f}" for _, pin, _, d, _ in ends) for name, ref, ends in driver_rows))
print("        each figure is mm from the capacitor's pad: along the copper to the named pin, or for a ground end straight to the nearest ground via.")
print("        Not covered: the bulk capacitor on VM (no closeness asked), a via's height, track width, copper areas that are not tracks.")

# c3. the ceramic capacitors beside each half-bridge: ground vias within reach of each one's ground pad. One via
# would carry all of a switching edge's return current; four share it. Four within 3 mm is a design decision.
bus_caps = [r for g, r, _, _, _, nets, _, note in drivercaps.circuit_parts() if note.startswith("close to half-bridge")]
few = []
for r in bus_caps:
    pad = next(p for p in board.FindFootprintByReference(r).Pads() if p.GetNetname() == "GND")
    n = sum(1 for v in ground_vias if gap(pad.GetPosition(), v) <= MAX_CAP_TO_VIA)
    if n < 4:
        few.append(f"{r} has {n}")
report(bus_caps and not few, f"bus capacitors: {len(bus_caps)} beside the half-bridges, {len(few)} with fewer than 4 ground vias within {MAX_CAP_TO_VIA} mm of the ground pad" + (": " + ", ".join(few) if few else ""))
print("        Not covered: that each via is joined to the pad by copper (the rule check's unrouted count covers a via left alone), and the plane's own holes.")

# d. current sensing: each shunt's two measuring tracks start at the inner edges of its solder pads ("Kelvin sensing":
# explained in footprints_shunt.py), and the two are the same length, which they can only be if they run together.
print("   d. current sense connections")
driver = next(f for f in board.GetFootprints() if f.GetValue() == "DRV8353RS")
pin_of = {row.split(",")[1]: row.split(",")[0] for row in (HERE / "pins" / "DRV8353RS.csv").read_text().splitlines() if row and not row.startswith("#")}
shunts = [f for f in board.GetFootprints() if f.GetReference().startswith("R") and "0.5m" in f.GetValue()]


def box_of(pad):
    b = pad.GetBoundingBox()
    return mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom())


def takeoff(shunt, net):
    """(distance in mm from the middle of the nearest solder pad's inner edge to where `net` starts, or None; why)."""
    power = sorted(shunt.Pads(), key=lambda p: -p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())[:2]
    mine = [p for p in shunt.Pads() if p.GetNetname() == net]
    if not mine:
        return None, f"no pad of {shunt.GetReference()} is on {net}"
    if mine[0] in power:
        return None, f"{net} is the solder pad's own net, so nothing fixes where on that copper the measurement is taken"
    cx, cy = mm(shunt.GetPosition().x), mm(shunt.GetPosition().y)
    x0, y0, x1, y1 = box_of(mine[0])
    best = 99.0
    for pad in power:
        a0, b0, a1, b1 = box_of(pad)
        # the middle of the edge that faces the part's centre
        px, py = mm(pad.GetPosition().x), mm(pad.GetPosition().y)
        edge = (px, b1 if py < cy else b0) if abs(py - cy) > abs(px - cx) else (a1 if px < cx else a0, py)
        best = min(best, math.hypot(max(x0 - edge[0], 0, edge[0] - x1), max(y0 - edge[1], 0, edge[1] - y1)))
    return best, ""


def track_length(net):
    return sum(mm(t.GetLength()) for t in board.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetNetname() == net)


def apart(net, other, limit=1.0, step=0.2):
    """mm of `net`'s track that is more than `limit` mm (centre to centre, layers ignored) from every track of `other`."""
    segments = [(mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y))
                for t in board.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetNetname() == other]

    def to_segment(x, y, s):
        dx, dy = s[2] - s[0], s[3] - s[1]
        k = max(0.0, min(1.0, ((x - s[0]) * dx + (y - s[1]) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
        return math.hypot(x - s[0] - k * dx, y - s[1] - k * dy)

    total = 0.0
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA" or t.GetNetname() != net:
            continue
        x0, y0, x1, y1 = mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y)
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(n):
            x, y = x0 + (x1 - x0) * (k + 0.5) / n, y0 + (y1 - y0) * (k + 0.5) / n
            if min(to_segment(x, y, s) for s in segments) > limit:
                total += math.hypot(x1 - x0, y1 - y0) / n
    return total


for phase in "ABC":
    # The amplifier for this phase is the INA240 whose output (pin 8) is SO_<phase>; its inputs are pins 2 (IN+) and
    # 3 (IN-) (SBOS662C, table 6-1, page 3). Until 2026-11-27 the gate driver's SPx and SNx pins were read here.
    amp = next((f for f in board.GetFootprints() if f.GetValue().startswith("INA240") and f.FindPadByNumber("8").GetNetname() == f"SO_{phase}"), None)
    nets = [amp.FindPadByNumber(n).GetNetname() for n in "23"] if amp else [f"(no amplifier for {phase})"] * 2
    shunt = next((f for f in shunts if any(p.GetNetname() == nets[0] for p in f.Pads())), None)
    found = [takeoff(shunt, n) if shunt else (None, "no shunt on " + n) for n in nets]
    reasons = "; ".join(why for _, why in found if why)
    if reasons:
        report(False, f"phase {phase}: sense tracks leave the inner edge of the shunt's pads: NO. {reasons}")
        continue
    lengths = [track_length(n) for n in nets]
    report(all(d <= SENSE_TAKEOFF_MAX for d, _ in found) and abs(lengths[0] - lengths[1]) <= SENSE_PAIR_MISMATCH,
           f"phase {phase}, {shunt.GetReference()}: sense connections start {found[0][0]:.2f} and {found[1][0]:.2f} mm from the middle of each pad's inner edge "
           f"(limit {SENSE_TAKEOFF_MAX}); the pair's tracks are {lengths[0]:.1f} and {lengths[1]:.1f} mm long (may differ by {SENSE_PAIR_MISMATCH})")
    print(f"        measured, not judged: {apart(nets[0], nets[1]):.1f} mm of the {lengths[0]:.1f} mm run further than 1 mm from the pair's other track")
print("        Not covered: no limit is set on how far apart a pair may run (the figure above is only reported), nothing")
print("        works out how much voltage the loop between the two tracks picks up from the switching next to it, and the")
print("        fingers' width and length are our own choice: the datasheet draws them without dimensions.")
print("        Also not covered: \"start\" above is where the sense FINGER sits on the pad, read from the footprint. Where the")
print("        track leaves the finger is not measured: a planted track moved 0.5 mm off the finger still passed this line")
print("        (planted.py, probe sense_track_moved) and was caught only as an unrouted connection.")

# e. track geometry a factory's design check may flag: overlapping pieces, pieces under 0.05 mm, sharp joins with bare
# board inside the wedge (tools/router/tidy.py, which layout.py runs on every save, says what each is and why).
sys.path.insert(0, str(HERE / "../../tools/router"))
import tidy  # noqa: E402
geometry = tidy.measure(board)
report(geometry == KNOWN_TRACK_GEOMETRY, f"track geometry: {geometry[0]} overlapping pairs, {geometry[1]} pieces under {tidy.TINY} mm, "
       f"{geometry[2]} joins under 90 degrees with bare board in the wedge (recorded: {KNOWN_TRACK_GEOMETRY})")
print("        Not covered: whether a given factory's own check objects to anything else; a join inside a pad or via is not judged.")

print("5. Heat")
# The bridge's six MOSFETs: the IPB027N10N5s of the power stage (CSD19536KTTs until 2026-11-30, decisions.md 34), above
# y = 65 mm. Since 2026-11-29 four more D2PAKs stand in the band below (the battery switch, an IPB020N10N5LF since
# 2026-11-30, the reverse-battery one and the brake resistor's two); they carry no heat vias.
FET_VALUE, SWITCH_VALUE = "IPB027N10N5", "IPB020N10N5LF"
d2paks = [f for f in board.GetFootprints() if f.GetValue() == FET_VALUE]
switches = [f for f in board.GetFootprints() if f.GetValue() == SWITCH_VALUE]
fets = [f for f in d2paks if mm(f.GetPosition().y) < 65.0]
counts = []
for f in fets:
    drain = max(f.Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
    box = drain.GetBoundingBox()
    counts.append(sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and box.Contains(t.GetPosition())))
report(len(fets) == 6 and all(c >= VIAS_PER_MOSFET for c in counts), f"each of the 6 bridge MOSFETs ({FET_VALUE}) has at least {VIAS_PER_MOSFET} vias under its drain pad: {counts}")
# The vias only carry heat if the copper island on the back actually touches them. Until 2026-11-25 it did not:
# KiCad's zone filler left a 0.5 mm moat round every heat via, and this check did not exist to say so.
# For each via, look 0.08 mm outside its copper ring in 16 directions for copper of its own net. All 16 must find
# copper, except directions that point outside the island's own outline (a via at the island's edge).
# Until 2026-11-25 four directions were tried (up, down, left, right) and three were enough. KiCad's other way of
# joining a pad to a zone, "thermal relief", is four thin spokes pointing exactly those four ways, so a via held
# by spokes alone would have passed. Only the back was looked at; now also the front (the MOSFET's own pad or the
# front copper area) and, for the high-side MOSFETs, the supply plane on inner layer 2.
AROUND = [(math.cos(k * math.pi / 8), math.sin(k * math.pi / 8)) for k in range(16)]


def joined_on(via, layer, pads=()):
    """(directions with copper, directions that must have it) for one via on one layer."""
    centre, radius = via.GetPosition(), via.GetWidth(layer) // 2 + pcbnew.FromMM(0.08)
    zones = [z for z in board.Zones() if z.GetNetname() == via.GetNetname() and z.IsOnLayer(layer)]
    shapes = [z.GetFilledPolysList(layer) for z in zones] + [p.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE) for p in pads]
    outlines = [z.Outline() for z in zones] + shapes[len(zones):]
    found = needed = 0
    for dx, dy in AROUND:
        at = pcbnew.VECTOR2I(int(centre.x + dx * radius), int(centre.y + dy * radius))
        if any(o.Contains(at) for o in outlines):
            needed += 1
            found += any(sh.Contains(at) for sh in shapes)
    return found, needed


joined = {"back": [], "front": [], "inner": []}
for f in fets:
    drain = max(f.Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
    box = drain.GetBoundingBox()
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and box.Contains(t.GetPosition()) and t.GetNetname() == drain.GetNetname()]
    own_pads = [p for p in f.Pads() if p.GetNetname() == drain.GetNetname() and p.IsOnLayer(pcbnew.F_Cu)]
    for name, layer, pads in (("back", pcbnew.B_Cu, ()), ("front", pcbnew.F_Cu, own_pads), ("inner", pcbnew.In2_Cu, ())):
        if name == "inner" and drain.GetNetname() != "VBUS":
            continue                      # a low-side MOSFET's drain is the motor wire, which has no plane inside the board
        results = [joined_on(v, layer, pads) for v in vias]
        # joined: copper in every direction that lies inside the island, and in at least half of all 16
        joined[name].append(sum(1 for found, needed in results if found == needed and found >= 8))
report(len(joined["back"]) == 6 and all(j >= VIAS_PER_MOSFET for j in joined["back"]),
       f"and at least {VIAS_PER_MOSFET} of them are joined to the copper island on the back, all the way round (16 directions tried): {joined['back']}")
report(len(joined["front"]) == 6 and all(j >= VIAS_PER_MOSFET for j in joined["front"]),
       f"and to the MOSFET's own pad or copper area on the front, all the way round: {joined['front']}")
report(len(joined["inner"]) == 3 and all(j >= VIAS_PER_MOSFET for j in joined["inner"]),
       f"and, for the 3 high-side MOSFETs, to the supply plane inside the board (In2.Cu, net VBUS), all the way round: {joined['inner']}")
# The setting that decides solid or spokes, read from the board: each zone's own, and any override on a drain pad.
fet_nets = {p.GetNetname() for f in fets for p in f.Pads() if p.GetNumber() == "2"}
spoked = [f"{z.GetNetname()} zone on {board.GetLayerName(z.GetFirstLayer())}" for z in board.Zones() if z.GetNetname() in fet_nets and z.GetPadConnection() != pcbnew.ZONE_CONNECTION_FULL]
spoked += [f"{f.GetReference()} pad {p.GetNumber()}" for f in fets for p in f.Pads() if p.GetLocalZoneConnection() not in (pcbnew.ZONE_CONNECTION_INHERITED, pcbnew.ZONE_CONNECTION_FULL)]
report(not spoked, f"every copper area on the MOSFETs' drain nets ({', '.join(sorted(fet_nets))}) joins pads solidly, not by spokes: {len(spoked)} set otherwise"
       + (": " + ", ".join(spoked[:4]) if spoked else ""))
print("        Not covered: the plating inside each hole, which is the factory's doing and is assumed to be 25 um.")
# The heat calculation is given the number just measured: the fewest joined vias under any one MOSFET. Until
# 2026-11-25 thermal.py had its own "25", which only happened to match the board.
section("        (hand calculation, thermal.py)", "thermal.py", f"--vias={min(joined["back"] + joined["front"]) if joined["back"] and joined["front"] else 0}")
section("        (the gate driver feeding the MOSFETs' gates, gatedrive.py)", "gatedrive.py")
# The battery entry's two MOSFETs (2026-11-30): the vias under each tab on its drain's net, and the copper of that net
# poured on the back round the tab, measured here and passed to switchheat.py, as the bridge's are to thermal.py.
def entry_heat(fp):
    drain = max(fp.Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
    box, net = drain.GetBoundingBox(), drain.GetNetname()
    under = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and box.Contains(t.GetPosition()) and t.GetNetname() == net]
    centre = drain.GetPosition()
    back = [z for z in board.Zones() if z.IsOnLayer(pcbnew.B_Cu) and z.GetNetname() == net and z.GetFilledPolysList(pcbnew.B_Cu).Contains(centre)]
    area = sum(z.GetFilledPolysList(pcbnew.B_Cu).Area() for z in back) / 1e12
    return len(under), area
switch_fp = next((f for f in board.GetFootprints() if f.GetValue() == SWITCH_VALUE), None)
reverse_fp = next((f for f in board.GetFootprints() if f.GetValue() == FET_VALUE and any(p.GetNetname() == "BATT_N" for p in f.Pads())), None)
if switch_fp is None or reverse_fp is None:
    report(False, "the battery switch or the reverse-battery MOSFET is not on the board")
else:
    (n_sw, a_sw), (n_rev, a_rev) = entry_heat(switch_fp), entry_heat(reverse_fp)
    print(f"        measured: {n_sw} vias under the battery switch ({switch_fp.GetReference()}), {a_sw:.0f} mm2 of BATT_S on the back round it; "
          f"{n_rev} under the reverse-battery MOSFET ({reverse_fp.GetReference()}), {a_rev:.0f} mm2 of BATT_N")
    section("        (the battery entry's two MOSFETs, switchheat.py)", "switchheat.py", f"--vias-switch={n_sw}", f"--vias-reverse={n_rev}",
            f"--island-switch={a_sw:.1f}", f"--island-reverse={a_rev:.1f}")

print("6. Footprints against the makers' drawings")
# The copper pattern under the parts that matter most, read off the board and compared with the makers'
# recommended patterns. The numbers are typed here a second time, from the datasheet pages, on purpose:
# footprints.py holds the first copy, and a slip in one copy shows up as a FAIL here.
# Positions are in each footprint's own frame (mm, pin 1 at the top left), however the part is turned on the board.
FP_TOLERANCE = 0.005   # mm; the drawings give three decimals
# CSD19536KTT, TI SLPS540C page 14 (land pattern) and page 15 (stencil), package KTT0002A. In the footprint's own frame:
# x from the package centre line "PKG", leads to the left; y from the symmetry line, pin 1 (gate) at the top.
FET_LEAD = (3.82, 1.05)                # p14: 2X (3.82) along, 2X (1.05) across
FET_LEADS_AT = {"1": (-6.9, -2.54), "3": (-6.9, 2.54)}   # p14: (6.9) to PKG; (5.08) between the leads
FET_TAB = (7.48, 8.55)                 # p14: (7.48) by (8.55)
FET_TAB_AT = (3.4, 0.0)                # p14: (3.4) from PKG
FET_PASTE = (0.97, 0.95)               # p15: 42X (0.97) by 42X (0.95)
FET_PASTE_GRID = (6, 7, 1.17, 1.15)    # p15: six columns at (1.17), seven rows at (1.15), centred on the tab ((0.48) from PKG to the first)
# IPB027N10N5, Infineon data sheet Rev. 2.4 page 10, figure 1, "FOOTPRINT" (drawing Z8B00003324), the middle of each range:
# F1 16.05-16.25, F2 9.30-9.50, F3 4.50-4.70, F4 10.70-10.90, F5 3.65-3.85, F6 1.25-1.45. The drawing has no datum along
# the leads: the tab's far edge is put at x = 7.14, where TI's is (design decision, footprints.py). No stencil is given:
# the paste is a design decision (7 x 8 openings of 1.05 mm, spread evenly over the tab), checked here as written.
IFX_LEAD = (4.60, 1.35)                                     # F3 by F6
IFX_LEADS_AT = {"1": (7.14 - 16.15 + 4.60 / 2, -(3.75 + 1.35) / 2), "3": (7.14 - 16.15 + 4.60 / 2, (3.75 + 1.35) / 2)}   # F1, F3; F5 + F6
IFX_TAB = (9.40, 10.80)                                     # F2 by F4
IFX_TAB_AT = (7.14 - 9.40 / 2, 0.0)
IFX_PASTE = (1.05, 1.05)
IFX_PASTE_GRID = (7, 8, 9.40 / 7, 10.80 / 8)
# The IPB020N10N5LF (the battery switch) has the same drawing, Z8B00003324 revision 01, on page 10 of its own data sheet.
PATTERNS = {"IPB027N10N5": ("Infineon's (data sheet page 10)", IFX_LEAD, IFX_LEADS_AT, IFX_TAB, IFX_TAB_AT, IFX_PASTE, IFX_PASTE_GRID),
            "IPB020N10N5LF": ("Infineon's (its data sheet page 10, the same drawing)", IFX_LEAD, IFX_LEADS_AT, IFX_TAB, IFX_TAB_AT, IFX_PASTE, IFX_PASTE_GRID),
            "CSD19536KTT": ("TI's (SLPS540C pages 14 and 15)", FET_LEAD, FET_LEADS_AT, FET_TAB, FET_TAB_AT, FET_PASTE, FET_PASTE_GRID)}
# DRV8353RS, TI SLVSDY6A page 95 "Example board layout" (RGZ0048L); the offset is also on page 94
DRV_PIN = (0.6, 0.24)                  # p95: 48X (0.6) by 48X (0.24)
DRV_ROW, DRV_PITCH = 6.8 / 2, 0.5      # p95: (6.8) between opposite rows; 44X (0.5)
DRV_CENTRE_PAD = (4.6, 4.975)          # p95: (4.6) by (4.975)
DRV_CENTRE_AT = (0.0, 0.188)           # p94, p95: (0.188) off centre, towards pins 13 to 24 (the bottom row, so +y)


def local(p):
    q = p.GetFPRelativePosition()
    return mm(q.x), mm(q.y)


def extent(p):
    (x, y), w, h = local(p), mm(p.GetSize().x), mm(p.GetSize().y)
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2


def near(a, b):
    return all(abs(u - v) <= FP_TOLERANCE for u, v in zip(a, b))


wrong = []
for fp in sorted(d2paks + switches, key=lambda f: f.GetReference()):
    maker, FET_LEAD, FET_LEADS_AT, FET_TAB, FET_TAB_AT, FET_PASTE, FET_PASTE_GRID = PATTERNS[fp.GetValue()]
    copper = {p.GetNumber(): p for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Cu)}
    faults = [] if sorted(copper) == ["1", "2", "3"] else [f"copper pads numbered {sorted(copper)}, {maker} are 1, 3 and the tab (here 2)"]
    for number, at in FET_LEADS_AT.items():
        q = copper.get(number)
        if q and not (near(local(q), at) and near((mm(q.GetSize().x), mm(q.GetSize().y)), FET_LEAD)):
            faults.append(f"pad {number} is {mm(q.GetSize().x):.3f} x {mm(q.GetSize().y):.3f} at {local(q)[0]:.3f}, {local(q)[1]:.3f}; {maker} is {FET_LEAD[0]} x {FET_LEAD[1]} at {at[0]:.3f}, {at[1]:.3f}")
    q = copper.get("2")
    if q and not (near(local(q), FET_TAB_AT) and near((mm(q.GetSize().x), mm(q.GetSize().y)), FET_TAB)):
        faults.append(f"tab is {mm(q.GetSize().x):.3f} x {mm(q.GetSize().y):.3f} at {local(q)[0]:.3f}, {local(q)[1]:.3f}; {maker} is {FET_TAB[0]} x {FET_TAB[1]} at {FET_TAB_AT[0]:.3f}, {FET_TAB_AT[1]:.3f}")
    paste = sorted(local(p) for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Paste) and not p.IsOnLayer(pcbnew.F_Cu) and near((mm(p.GetSize().x), mm(p.GetSize().y)), FET_PASTE))
    cols, rows, px, py = FET_PASTE_GRID
    want = sorted((FET_TAB_AT[0] + (i - (cols - 1) / 2) * px, FET_TAB_AT[1] + (j - (rows - 1) / 2) * py) for i in range(cols) for j in range(rows))
    if len(paste) != len(want) or not all(near(a, b) for a, b in zip(paste, want)):
        faults.append(f"{len(paste)} paste openings of {FET_PASTE[0]} x {FET_PASTE[1]} on the tab, not the {cols} x {rows} grid of {maker} pattern")
    if faults:
        wrong.append(f"{fp.GetReference()}: " + "; ".join(faults[:3]) + (f"; and {len(faults) - 3} more" if len(faults) > 3 else ""))
report(len(d2paks) == 9 and len(switches) == 1 and not wrong,
       f"MOSFET footprints follow the makers' land patterns: {len(d2paks)} {FET_VALUE} against Infineon's (data sheet page 10; paste a design decision), "
       f"{len(switches)} {SWITCH_VALUE} (the battery switch) against the same; {len(wrong)} differ"
       + ("".join("\n          " + w for w in wrong[:2]) if wrong else ""))

wrong = []
drivers = [f for f in board.GetFootprints() if f.GetValue().startswith("DRV8353")]
for fp in drivers:
    pins = {p.GetNumber(): p for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.GetNumber() and p.GetNumber() != "49"}
    centre = [p for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.GetNumber() == "49" and p.IsOnLayer(pcbnew.F_Cu)]
    faults = [] if len(pins) == 48 and len(centre) == 1 else [f"{len(pins)} pin pads and {len(centre)} centre pads, expected 48 and 1"]
    for n in range(1, 49):
        side, along = divmod(n - 1, 12)
        t = (along - 5.5) * DRV_PITCH
        want = ((-DRV_ROW, t), (t, DRV_ROW), (DRV_ROW, -t), (-t, -DRV_ROW))[side]     # anticlockwise from the top left
        size = DRV_PIN if side in (0, 2) else DRV_PIN[::-1]
        p = pins.get(str(n))
        if p and not (near(local(p), want) and near((mm(p.GetSize().x), mm(p.GetSize().y)), size)):
            faults.append(f"pin {n} is {mm(p.GetSize().x):.3f} x {mm(p.GetSize().y):.3f} at {local(p)[0]:.4f}, {local(p)[1]:.4f}; TI's is {size[0]} x {size[1]} at {want[0]:.2f}, {want[1]:.2f}")
    for p in centre:
        if not near((mm(p.GetSize().x), mm(p.GetSize().y)), DRV_CENTRE_PAD) or not near(local(p), DRV_CENTRE_AT):
            faults.insert(0, f"centre pad is {mm(p.GetSize().x):.3f} x {mm(p.GetSize().y):.3f} at {local(p)[0]:.3f}, {local(p)[1]:.3f}; "
                             f"TI's is {DRV_CENTRE_PAD[0]} x {DRV_CENTRE_PAD[1]} at {DRV_CENTRE_AT[0]:.3f}, {DRV_CENTRE_AT[1]:.3f}")
    # Nothing may reach past TI's centre pad: not a heat via's copper ring, and not solder paste (paste outside the
    # part's metal can form loose solder balls beside the 0.5 mm pitch pins). Measured against the datasheet's pad, not the board's.
    edge = (DRV_CENTRE_AT[0] - DRV_CENTRE_PAD[0] / 2, DRV_CENTRE_AT[1] - DRV_CENTRE_PAD[1] / 2, DRV_CENTRE_AT[0] + DRV_CENTRE_PAD[0] / 2, DRV_CENTRE_AT[1] + DRV_CENTRE_PAD[1] / 2)
    inner = [p for p in fp.Pads() if p.GetDrillSize().x > 0 or (p.IsOnLayer(pcbnew.F_Paste) and not p.IsOnLayer(pcbnew.F_Cu))]
    outside = [e for e in map(extent, inner) if e[0] < edge[0] - FP_TOLERANCE or e[1] < edge[1] - FP_TOLERANCE or e[2] > edge[2] + FP_TOLERANCE or e[3] > edge[3] + FP_TOLERANCE]
    if outside:
        faults.insert(1, f"{len(outside)} of {len(inner)} heat vias and paste openings reach outside TI's centre pad")
    if faults:
        wrong.append(f"{fp.GetReference()}: " + "; ".join(faults[:3]) + (f"; and {len(faults) - 3} more" if len(faults) > 3 else ""))
report(len(drivers) == 1 and not wrong, f"gate driver footprint follows TI's land pattern (SLVSDY6A page 95): {len(drivers)} read, {len(wrong)} differ"
       + ("".join("\n          " + w for w in wrong[:2]) if wrong else ""))
# INA240A1, TI SBOS662C page 37, "Example board layout", package PW0008A
AMP_PAD = (1.5, 0.45)                  # p37: 8X (1.5) by 8X (0.45)
AMP_ROW, AMP_PITCH = 5.8 / 2, 0.65     # p37: (5.8) between the rows' centres; 6X (0.65)
wrong = []
amps = [f for f in board.GetFootprints() if f.GetValue().startswith("INA240")]
for fp in amps:
    pins = {p.GetNumber(): p for p in fp.Pads() if p.GetNumber()}
    faults = [] if len(pins) == 8 else [f"{len(pins)} pads, expected 8"]
    for n in range(1, 9):
        left = n <= 4
        want = (-AMP_ROW if left else AMP_ROW, ((n - 1) if left else (8 - n)) * AMP_PITCH - 1.5 * AMP_PITCH)   # 1 to 4 down the left, 5 to 8 up the right
        p = pins.get(str(n))
        if p and not (near(local(p), want) and near((mm(p.GetSize().x), mm(p.GetSize().y)), AMP_PAD)):
            faults.append(f"pin {n} is {mm(p.GetSize().x):.3f} x {mm(p.GetSize().y):.3f} at {local(p)[0]:.3f}, {local(p)[1]:.3f}; TI's is {AMP_PAD[0]} x {AMP_PAD[1]} at {want[0]:.3f}, {want[1]:.3f}")
    if faults:
        wrong.append(f"{fp.GetReference()}: " + "; ".join(faults[:3]) + (f"; and {len(faults) - 3} more" if len(faults) > 3 else ""))
report(len(amps) == 3 and not wrong, f"current amplifier footprints follow TI's land pattern (SBOS662C page 37): {len(amps)} read, {len(wrong)} differ"
       + ("".join("\n          " + w for w in wrong[:2]) if wrong else ""))
print("        Not covered: the solder mask openings and the exact paste opening sizes (only that the driver's paste stays on its pad);")
print("        whether TI's pattern suits a given factory's process; and the other footprints (the shunt's is checked by eye only).")
print("        The amplifier's row spacing (5.8 mm) was read off the drawing by eye: the figure is not tied to an edge in the text.")


def pads_follow(prefix, expected, source):
    """Every footprint whose value starts with `prefix`: each numbered pad's centre and size, in the footprint's own frame,
    against `expected` {number: (x, y, length in x, length in y)}. The numbers are typed here a second time, from the
    datasheet page named in `source`; footprints.py holds the first copy."""
    parts = [f for f in board.GetFootprints() if f.GetValue().startswith(prefix)]
    wrong = []
    for fp in parts:
        pads = {p.GetNumber(): p for p in fp.Pads() if p.GetNumber()}
        faults = [] if set(pads) == set(expected) else [f"pads {sorted(pads)}, expected {sorted(expected)}"]
        for n, (x, y, w, h) in expected.items():
            p = pads.get(n)
            if p and not (near(local(p), (x, y)) and near((mm(p.GetSize().x), mm(p.GetSize().y)), (w, h))):
                faults.append(f"pad {n} is {mm(p.GetSize().x):.3f} x {mm(p.GetSize().y):.3f} at {local(p)[0]:.3f}, {local(p)[1]:.3f}; "
                              f"the drawing's is {w} x {h} at {x:.3f}, {y:.3f}")
        if faults:
            wrong.append(f"{fp.GetReference()}: " + "; ".join(faults[:2]))
    report(parts and not wrong, f"{prefix} footprints follow the maker's land pattern ({source}): {len(parts)} read, {len(wrong)} differ"
           + ("".join("\n          " + w for w in wrong[:2]) if wrong else ""))


# ADS7038, TI SBAS979C page 84 (RTE0016C): pads 0.6 x 0.24 at 0.5 pitch, rows 2.8 apart centre to centre, exposed pad 1.68 square
ADC = {str(1 + i): (-1.4, (i - 1.5) * 0.5, 0.6, 0.24) for i in range(4)}
ADC.update({str(5 + i): ((i - 1.5) * 0.5, 1.4, 0.24, 0.6) for i in range(4)})
ADC.update({str(9 + i): (1.4, -(i - 1.5) * 0.5, 0.6, 0.24) for i in range(4)})
ADC.update({str(13 + i): (-(i - 1.5) * 0.5, -1.4, 0.24, 0.6) for i in range(4)})
ADC["17"] = (0.0, 0.0, 1.68, 1.68)
pads_follow("ADS7038", ADC, "TI SBAS979C page 84")
# SN74LVC1G66, TI SCES323R page 35 (DBV0005A): pads 1.1 x 0.6, columns 2.6 apart centre to centre, pitch 0.95
pads_follow("SN74LVC1G66", {"1": (-1.3, -0.95, 1.1, 0.6), "2": (-1.3, 0.0, 1.1, 0.6), "3": (-1.3, 0.95, 1.1, 0.6),
                            "4": (1.3, 0.95, 1.1, 0.6), "5": (1.3, -0.95, 1.1, 0.6)}, "TI SCES323R page 35")
# ISO7760 / ISO7761, TI SLLSER1H page 47 (DW0016B, IPC-7351 nominal): pads 2.0 x 0.6, rows 9.3 apart centre to centre, pitch 1.27
ISO = {str(1 + i): (-4.65, (i - 3.5) * 1.27, 2.0, 0.6) for i in range(8)}
ISO.update({str(16 - i): (4.65, (i - 3.5) * 1.27, 2.0, 0.6) for i in range(8)})
pads_follow("ISO776", ISO, "TI SLLSER1H page 47")
# Panasonic EEHZS1K101UP, case G16 standard: catalog 2026.5 page 17: pads 4.1 along the axis x 2.0, 4.6 apart edge to edge
pads_follow("100u 80V EEHZS1K101UP", {"1": (-4.35, 0.0, 4.1, 2.0), "2": (4.35, 0.0, 4.1, 2.0)}, "Panasonic catalog 2026.5 page 17")
# onsemi MBRA1H100T3G, SMA: MBRA1H100/D page 5: pads 2.0 x 2.0, 4.0 apart centre to centre; pad 1 the cathode
pads_follow("MBRA1H100T3G", {"1": (-2.0, 0.0, 2.0, 2.0), "2": (2.0, 0.0, 2.0, 2.0)}, "onsemi MBRA1H100/D page 5")
# Bourns SRN8040TA: datasheet page 1 "Recommended Layout": pads 6.6 long, 8.5 outside to outside, 2.8 apart, so 2.85 wide
# at 5.65 centre to centre. KiCad's own footprint matches (it draws each pad turned a quarter turn: size read as 6.6 x 2.85).
pads_follow("SRN8040TA", {"1": (-2.825, 0.0, 6.6, 2.85), "2": (2.825, 0.0, 6.6, 2.85)}, "Bourns SRN8040TA page 1")
# ---- the FPGA block's parts (2026-11-28)
# SN74LVC1G14 and TLV73312P, the same DBV0005A as the switches (TI SCES218AA and SBVS235C, page 37 of each)
SOT5 = {"1": (-1.3, -0.95, 1.1, 0.6), "2": (-1.3, 0.0, 1.1, 0.6), "3": (-1.3, 0.95, 1.1, 0.6), "4": (1.3, 0.95, 1.1, 0.6), "5": (1.3, -0.95, 1.1, 0.6)}
pads_follow("SN74LVC1G14", SOT5, "TI SCES218AA page 37")
pads_follow("TLV733", SOT5, "TI SBVS235C page 37 (the TLV73325P since 2026-11-29)")
SOT6 = {**SOT5, "5": (1.3, 0.0, 1.1, 0.6), "6": (1.3, -0.95, 1.1, 0.6)}      # DBV0006A: six pads, the same columns and pitch
# SN74LVC1G123 and SN74LVC2G08, TI SCES586E page 24 (DCT0008A): pads 1.1 x 0.4, columns 3.8 apart, pitch 0.65
DCT = {str(1 + i): (-1.9, (i - 1.5) * 0.65, 1.1, 0.4) for i in range(4)}
DCT.update({str(8 - i): (1.9, (i - 1.5) * 0.65, 1.1, 0.4) for i in range(4)})
pads_follow("SN74LVC1G123", DCT, "TI SCES586E page 24")
pads_follow("SN74LVC2G08", DCT, "TI SCES586E page 24 (the same drawing as in SCES198N)")
# TCAN1044AV, TI SLLSFJ3D page 36 (D0008A): pads 1.55 x 0.6, columns 5.4 apart, pitch 1.27
D8 = {str(1 + i): (-2.7, (i - 1.5) * 1.27, 1.55, 0.6) for i in range(4)}
D8.update({str(8 - i): (2.7, (i - 1.5) * 1.27, 1.55, 0.6) for i in range(4)})
pads_follow("TCAN1044AV", D8, "TI SLLSFJ3D page 36")
# LFE5U-45F, caBGA256 (since 2026-11-29): 256 round lands 0.36 mm (Lattice FPGA-TN-02024 p13 table 3.2, NSMD) on 0.8 mm
# pitch (FPGA-DS-02053 p99), ball A1 at the top left, numbers across, letters down, I, O, Q and S skipped.
BG = {f"{row}{c + 1}": ((c - 7.5) * 0.8, (r - 7.5) * 0.8, 0.36, 0.36) for r, row in enumerate("ABCDEFGHJKLMNPRT") for c in range(16)}
pads_follow("LFE5U", BG, "Lattice FPGA-TN-02024 page 13, FPGA-DS-02053 page 99")
# ---- the full-feature blocks' parts (2026-11-29), each against its maker's land drawing typed a second time
def two_rows(n, long, wide, apart, pitch):
    half = n // 2
    out = {str(1 + i): (-apart / 2, (i - (half - 1) / 2) * pitch, long, wide) for i in range(half)}
    out.update({str(n - i): (apart / 2, (i - (half - 1) / 2) * pitch, long, wide) for i in range(half)})
    return out
pads_follow("SN74LVC1G08", SOT5, "TI SN74LVC1G08 page 28 (DBV0005A)")
pads_follow("SN74LVC1G32", SOT5, "TI SN74LVC1G32 page 29 (DBV0005A)")
pads_follow("SN74LVC1G74", DCT, "TI SN74LVC1G74 page 20 (DCT0008A)")
pads_follow("TPS2553", SOT6, "TI TPS2553 page 37 (DBV0006A)")
pads_follow("TPS62933", two_rows(8, 0.67, 0.3, 1.48, 0.5), "TI TPS62933 page 49 (DRL0008A)")
pads_follow("TLV62569", two_rows(6, 1.1, 0.6, 2.7, 0.95), "TI SLVSDG1C page 25 (DDC0006A)")
pads_follow("AM26LV3", two_rows(16, 1.5, 0.45, 5.8, 0.65), "TI SLLS849E page 26 (PW0016A)")
pads_follow("ADS1220", two_rows(16, 1.5, 0.45, 5.8, 0.65), "TI ADS1220 page 75 (PW0016A)")
pads_follow("LM339LV", two_rows(14, 1.5, 0.45, 5.8, 0.65), "TI LM339LV page 66 (PW0014A)")
pads_follow("UCC27524", D8, "TI UCC27524 page 47 (D0008A)")
pads_follow("24AA025E48", two_rows(6, 1.1, 0.6, 2.8, 0.95), "Microchip DS20002124K page 26")
# TPS48111, TI SLUSEE5E p48 (DGX0019A): 1.45 x 0.3 on 0.5 pitch, rows 4.4 apart, position 16 left empty
DGX = {k: v for k, v in two_rows(20, 1.45, 0.3, 4.4, 0.5).items() if k != "16"}
pads_follow("TPS4811", DGX, "TI SLUSEE5E page 48")
# LM5164 on KiCad's Texas_HSOP-8: TI's DDA0008B (LM5164 p29): 1.55 x 0.6 on 1.27 pitch, rows 5.4 apart; exposed pad 2.95 x 4.9
pads_follow("LM5164", {**two_rows(8, 1.55, 0.6, 5.4, 1.27), "9": (0.0, 0.0, 2.95, 4.9)}, "TI LM5164 page 29 (DDA0008B)")
# CSD19538Q3A, TI SLPS494 p11 (DNH0008A): pins 1 to 4 0.6 x 0.3 at x -1.55; the drain 2.45 tall from x -0.56 to 1.215, its fingers 0.3 tall on to 1.85
DNH = {str(1 + i): (-1.55, (i - 1.5) * 0.65, 0.6, 0.3) for i in range(4)}
DNH.update({str(8 - i): ((1.215 + 1.85) / 2, (i - 1.5) * 0.65, 1.85 - 1.215, 0.3) for i in range(4)})
DNH["9"] = ((1.215 - 0.56) / 2, 0.0, 1.215 + 0.56, 2.45)
pads_follow("CSD19538Q3A", DNH, "TI SLPS494 page 11")
# ESD2CAN24, TI SLVSFW5D p24 (DBZ0003A): 1.3 x 0.6; 1 and 2 on the left 1.9 apart, 3 on the right, columns 2.1 apart
pads_follow("ESD2CAN24", {"1": (-1.05, -0.95, 1.3, 0.6), "2": (-1.05, 0.95, 1.3, 0.6), "3": (1.05, 0.0, 1.3, 0.6)}, "TI SLVSFW5D page 24")
# Littelfuse 456SDE p3: two square lands 5.175 mm, 5.886 mm apart
pads_follow("0456050", {"1": (-5.5305, 0.0, 5.175, 5.175), "2": (5.5305, 0.0, 5.175, 5.175)}, "Littelfuse 456SDE page 3")
# Bourns SRP4020TA p1, "Recommended Layout": two lands 1.5 x 2.4, 5.2 mm overall
pads_follow("SRP4020TA", {"1": (-1.85, 0.0, 1.5, 2.4), "2": (1.85, 0.0, 1.5, 2.4)}, "Bourns SRP4020TA page 1")
print("        Not covered for these: the motion sensor (TDK gives no land pattern), the SRP7028A and the connectors (KiCad's footprints).")
# ECS-2520MV, its datasheet page 1 figure 2: pads 0.9 x 0.8, 0.95 and 0.65 apart edge to edge, so centred at 0.925 and
# 0.725; pad 1 bottom left seen from above with the long side lying (page 2, "Part Orientation")
pads_follow("ECS-2520MV", {"1": (-0.925, 0.725, 0.9, 0.8), "2": (0.925, 0.725, 0.9, 0.8), "3": (0.925, -0.725, 0.9, 0.8), "4": (-0.925, -0.725, 0.9, 0.8)},
            "ECS-2520MV datasheet page 1, figure 2")
# The oscillator's pad order, a second way. The datasheet's land drawing prints no pad numbers, so the order in
# footprints.py comes from two other drawings (landpatterns.md, 7): the view from below on page 1, where 1, 2, 3, 4 run
# clockwise with 1 and 2 on one 2.5 mm side, and the view from above on page 2, where they run the other way round.
# Checked here: (a) on the board, seen from above, pads 1 to 4 run counter-clockwise and 1 and 2 share a long side;
# (b) the footprint in KiCad's own library, which is somebody else's reading of the same datasheet, is ours turned a
# quarter turn, pad for pad. Agreement is not proof: nobody here has held the part.
osc = [f for f in board.GetFootprints() if f.GetValue().startswith("ECS-2520MV")]
osc_faults = []
KICAD_OSC = ("/usr/share/kicad/footprints/Oscillator.pretty", "Oscillator_SMD_ECS_2520MV-xxx-xx-4Pin_2.5x2.0mm")
theirs = pcbnew.FootprintLoad(*KICAD_OSC) if pathlib.Path(KICAD_OSC[0], KICAD_OSC[1] + ".kicad_mod").exists() else None
if theirs is None:
    osc_faults.append("KiCad's library footprint was not found")
for fp in osc:
    at = {p.GetNumber(): local(p) for p in fp.Pads()}
    if sorted(at) != ["1", "2", "3", "4"]:
        osc_faults.append(f"{fp.GetReference()}: pads {sorted(at)}")
        continue
    ring = [at[n] for n in "1234"]
    # twice the area inside 1-2-3-4, with y pointing down the screen: negative when they run counter-clockwise seen from above
    turn = sum(ring[i][0] * ring[(i + 1) % 4][1] - ring[(i + 1) % 4][0] * ring[i][1] for i in range(4))
    if turn >= 0:
        osc_faults.append(f"{fp.GetReference()}: pads 1 to 4 run clockwise seen from above")
    if not (near((at["1"][1],), (at["2"][1],)) and abs(at["1"][0] - at["2"][0]) > abs(at["1"][1] - at["4"][1])):
        osc_faults.append(f"{fp.GetReference()}: pads 1 and 2 do not share a long side")
    if theirs is not None:
        for q in theirs.Pads():
            x, y = mm(q.GetPosition().x), mm(q.GetPosition().y)
            if q.GetNumber() in at and not near(at[q.GetNumber()], (y, -x)):
                osc_faults.append(f"{fp.GetReference()}: pad {q.GetNumber()} is not where KiCad's footprint has it, turned a quarter turn")
report(osc and not osc_faults, f"the oscillator's pad order: {len(osc)} read; 1 to 4 counter-clockwise from above, 1 and 2 on a long side, and the same as KiCad's own "
       f"footprint turned a quarter turn" + (": " + "; ".join(osc_faults[:2]) if osc_faults else ""))
print("        Not covered: the part itself. Which corner of a real part carries the dot rests on one small picture on page 2 of the datasheet.")
# ---- the USB block's parts (2026-11-28)
# TPD4E1U06DBV: TI SLVSBQ9E page 19, the same DBV0006A drawing (4214840/G) as the TPS22918's
pads_follow("TPD4E1U06", {**SOT5, "5": (1.3, 0.0, 1.1, 0.6), "6": (1.3, -0.95, 1.1, 0.6)}, "TI SLVSBQ9E page 19")
# TPS2116DRL: TI SLVSFG1A page 23 (DRL0008A): eight pads 0.67 x 0.3, columns 1.48 apart centre to centre, pitch 0.5
DRL = {str(1 + i): (-0.74, (i - 1.5) * 0.5, 0.67, 0.3) for i in range(4)}
DRL.update({str(8 - i): (0.74, (i - 1.5) * 0.5, 0.67, 0.3) for i in range(4)})
pads_follow("TPS2116", DRL, "TI SLVSFG1A page 23")
# FT232HQ: FTDI gives NO land pattern, only the outline (DS_FT232H v1.9 page 49): body 8.00, pitch 0.50, terminals at most
# 0.60 long from the package edge inwards and 0.25 wide in the middle of their range, centre pad at most 6.25. Checked:
# every land covers such a terminal, runs 0.15 mm or more past the package edge, and stays 0.2 mm from the centre pad.
bridges = [f for f in board.GetFootprints() if f.GetValue().startswith("FT232HQ")]
wrong = []
for fp in bridges:
    pads = {p.GetNumber(): extent(p) for p in fp.Pads() if p.GetNumber()}
    for n in range(1, 49):
        side, i = divmod(n - 1, 12)
        t = (i - 5.5) * 0.5
        x0, y0, x1, y1 = pads.get(str(n), (0, 0, 0, 0))
        # (inner, outer, low, high) of this land: along its own row, as distances from the centre and across the row
        inner, outer, low, high, want = ((-x1, -x0, y0, y1, t), (y0, y1, x0, x1, t), (x0, x1, y0, y1, -t), (-y1, -y0, x0, x1, -t))[side]
        if not (inner <= 4.0 - 0.60 + 0.001 and outer >= 4.0 + 0.15 and inner >= 6.25 / 2 + 0.2 and low <= want - 0.125 + 0.001 and high >= want + 0.125 - 0.001 and high - low <= 0.30 + 0.001):
            wrong.append(f"{fp.GetReference()} pad {n}: {x0:.3f}..{x1:.3f} by {y0:.3f}..{y1:.3f}")
    x0, y0, x1, y1 = pads.get("49", (0, 0, 0, 0))
    if not all(abs(abs(v) - 3.1) <= 0.03 for v in (x0, y0, x1, y1)):
        wrong.append(f"{fp.GetReference()} centre pad: {x0:.2f}..{x1:.2f} by {y0:.2f}..{y1:.2f}, the part's is 6.15 to 6.25 square")
report(len(bridges) == 1 and not wrong, f"the USB bridge's lands cover its terminals, with 0.15 mm or more beyond the package edge (outline: FTDI DS_FT232H v1.9 page 49; "
       f"FTDI gives no land pattern): {len(bridges)} read, {len(wrong)} pads wrong" + (": " + "; ".join(wrong[:2]) if wrong else ""))
# The USB-C socket, GCT USB4105, on KiCad's footprint. GCT's drawing (USB4105 revision B, "Recommended PCB Layout") typed
# here: twelve lands 1.15 long in one row, the four outer ones 0.60 wide at 2.40 and 3.20 from the centre line (each
# shared by an A and a B contact), the eight inner ones 0.30 wide at 0.25, 0.75, 1.25 and 1.75; two pegs 5.78 apart,
# 1.075 behind the lands' centres; four shell slots 8.64 apart, two 0.575 in front of the pegs and two 4.18 behind
# those; the board's edge 2.60 behind the rear slots. Order from the left, seen from above with the plug side down:
# A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12.
GCT = {"A1": -3.2, "B12": -3.2, "A4": -2.4, "B9": -2.4, "B8": -1.75, "A5": -1.25, "B7": -0.75, "A6": -0.25,
       "A7": 0.25, "B6": 0.75, "A8": 1.25, "B5": 1.75, "B4": 2.4, "A9": 2.4, "B1": 3.2, "A12": 3.2}
sockets = [f for f in board.GetFootprints() if f.GetValue().startswith("USB4105")]
faults = []
for fp in sockets:
    lands = {p.GetNumber(): p for p in fp.Pads() if p.GetNumber() in GCT}
    if set(lands) != set(GCT):
        faults.append(f"contacts {sorted(lands)}")
        continue
    row = local(lands["A6"])[1]
    for n, x in GCT.items():
        (px, py), size = local(lands[n]), (mm(lands[n].GetSize().x), mm(lands[n].GetSize().y))
        if not (near((px, py), (x, row)) and near(size, (0.6 if abs(x) > 2 else 0.3, 1.15))):
            faults.append(f"land {n} is {size[0]:.2f} x {size[1]:.2f} at {px:.2f}")
    shell = sorted((round(local(p)[0] , 2), round(local(p)[1] - row, 3)) for p in fp.Pads() if p.GetNumber() == "S1")
    if shell != [(-4.32, 0.575), (-4.32, 4.755), (4.32, 0.575), (4.32, 4.755)]:
        faults.append(f"shell slots at {shell}, GCT's are 8.64 apart, 0.575 and 4.755 behind the lands' centres")
    pegs = sorted((round(local(p)[0], 2), round(local(p)[1] - row, 3)) for p in fp.Pads() if not p.GetNumber())
    if pegs != [(-2.89, 1.075), (2.89, 1.075)]:
        faults.append(f"pegs at {pegs}, GCT's are 5.78 apart and 1.075 behind the lands' centres")
    # the board's edge: 2.60 behind the rear slots, so 7.355 behind the lands' centres; the socket is not turned
    lands_y = mm(lands["A6"].GetPosition().y)
    edge = mm(board.GetBoardEdgesBoundingBox().GetBottom())
    if abs(fp.GetOrientationDegrees()) > 0.01 or abs(edge - 0.05 - lands_y - 7.355) > 0.06:
        faults.append(f"the board's edge is {edge - 0.05 - lands_y:.2f} mm behind the lands, GCT's drawing says 7.355")
    nets = {n: lands[n].GetNetname().split("/")[-1] for n in GCT}
    grounds = {nets[n] for n in ("A1", "A12", "B1", "B12")} | {p.GetNetname().split("/")[-1] for p in fp.Pads() if p.GetNumber() == "S1"}
    supply = {nets[n] for n in ("A4", "A9", "B4", "B9")}
    if not (grounds == {"GND"} and len(supply) == 1 and nets["A6"] == nets["B6"] and nets["A7"] == nets["B7"] and nets["A5"] != nets["B5"]
            and len({nets["A6"], nets["A7"], nets["A5"], nets["B5"], *supply, "GND"}) == 6 and nets["A8"].startswith("unconnected") and nets["B8"].startswith("unconnected")):
        faults.append(f"contacts' nets {nets}")
report(len(sockets) == 1 and not faults, f"the USB-C socket follows GCT's drawing (USB4105 rev. B): {len(sockets)} read; 16 contacts, 4 shell slots, 2 pegs, the board's edge "
       f"7.355 mm behind the lands, D+ and D- each on both of their contacts" + (": " + "; ".join(faults[:2]) if faults else ""))
# Which bridge pin reaches which ball of the FPGA (since 2026-11-29, JTAG). openFPGALoader's cable "ft232" fixes the
# bridge's side (its src/cable.hpp line 111 and ftdiJtagMPSSE.cpp lines 92 and 93, tag v0.13.1; the chip's MPSSE column,
# FTDI page 9): pin 13 (ADBUS0) TCK, 14 TDI, 15 TDO, 16 (ADBUS3) TMS. The other ends: LFE5U balls T10 TCK, R11 TDI,
# M10 TDO, T11 TMS (Lattice's pinout). Each pair must be joined through exactly one resistor and nothing else.
def pin_net(prefix, number):
    return next((p.GetNetname() for f in board.GetFootprints() if f.GetValue().startswith(prefix) for p in f.Pads() if p.GetNumber() == number), None)
resistor_ends = [tuple(sorted(p.GetNetname() for p in f.Pads())) for f in board.GetFootprints() if f.GetReference().startswith("R")]
links = [("13", "LFE5U", "T10", "TCK"), ("14", "LFE5U", "R11", "TDI"), ("15", "LFE5U", "M10", "TDO"), ("16", "LFE5U", "T11", "TMS")]
bad = []
for pin, chip, chip_pin, what in links:
    a, b = pin_net("FT232HQ", pin), pin_net(chip, chip_pin)
    if not a or not b or a == b or resistor_ends.count(tuple(sorted((a, b)))) != 1:
        bad.append(f"{what}: bridge pin {pin} ({a}) to {chip} ball {chip_pin} ({b})")
usb = (pin_net("FT232HQ", "7"), pin_net("FT232HQ", "6"), pin_net("USB4105", "A6"), pin_net("USB4105", "A7"))
if not (usb[0] and usb[0] == usb[2] and usb[1] and usb[1] == usb[3]):
    bad.append(f"the bridge's DP (pin 7, {usb[0]}) and DM (pin 6, {usb[1]}) against the socket's D+ ({usb[2]}) and D- ({usb[3]})")
report(not bad, f"the USB bridge reaches the FPGA's JTAG balls as openFPGALoader expects: {len(links) - sum(1 for b in bad if 'bridge pin' in b)} of {len(links)} lines each through one resistor; "
       f"D+ and D- straight to the socket" + (": " + "; ".join(bad[:3]) if bad else ""))
# The two USB data tracks, D+ and D-. They carry 480 million bits a second as a pair, so they should be short, alike in
# length and change layer as little as possible. The limits here are OURS (no reference, design decision: the USB
# standard was not read): each under 30 mm, the two within 3 mm of each other, at most two changes of layer each.
# And the cable's 5 V (since 2026-11-29 it feeds the 5 V rail), which has no plane: its track's resistance from the board
# (35 um copper ASSUMED, 1.72e-8 ohm m), and the voltage lost in it at 0.5 A, the most the bridge asks the computer for
# (FT232H p47). By hand, for 40 mm of 0.4 mm track: 1.72e-8 x 0.040 / (0.4e-3 x 35e-6) = 0.049 ohm, 25 mV at 0.5 A.
def net_tracks(net):
    return [t for t in board.GetTracks() if t.GetNetname().split("/")[-1] == net]
pair = {}
for net in ("USB_DP", "USB_DM"):
    items = net_tracks(net)
    pair[net] = (sum(mm(t.GetLength()) for t in items if t.GetClass() != "PCB_VIA"), sum(1 for t in items if t.GetClass() == "PCB_VIA"))
longest_pair, apart_pair, most_vias = max(v[0] for v in pair.values()), abs(pair["USB_DP"][0] - pair["USB_DM"][0]), max(v[1] for v in pair.values())
report(min(v[0] for v in pair.values()) > 5 and longest_pair < 30 and apart_pair < 3 and most_vias <= 2,
       f"the USB data pair: D+ {pair['USB_DP'][0]:.1f} mm with {pair['USB_DP'][1]} vias, D- {pair['USB_DM'][0]:.1f} mm with {pair['USB_DM'][1]} vias "
       f"(our limits: under 30 mm each, within 3 mm of each other, at most 2 vias each; their impedance is not controlled)")
ohm = sum(1.72e-8 * mm(t.GetLength()) * 1e-3 / (mm(t.GetWidth()) * 1e-3 * 35e-6) for t in net_tracks("+5V_USB") if t.GetClass() != "PCB_VIA")
length_usb = sum(mm(t.GetLength()) for t in net_tracks("+5V_USB") if t.GetClass() != "PCB_VIA")
report(0 < ohm * 0.5 < 0.150, f"the cable's 5 V on its way to the 5 V switch-over: {length_usb:.0f} mm of track in all, {ohm * 1e3:.0f} milliohm if it were one line, "
       f"{ohm * 500:.0f} mV at 0.5 A (limit 150 mV, design decision; by hand 40 mm of 0.4 mm track is 49 milliohm and 25 mV; 35 um copper assumed)")
# W25Q32JVSSIQ: Winbond gives NO land pattern. What can be checked is that each land covers the foot of the lead that
# the outline on page 67 of its datasheet gives: toe at most 8.10 / 2 = 4.05 from the centre line, heel at least
# 7.70 / 2 - 0.80 = 3.05, lead at most 0.48 wide, on 1.27 pitch.
flashes = [f for f in board.GetFootprints() if f.GetValue().startswith("W25Q32JV")]
wrong = []
for fp in flashes:
    pads = {p.GetNumber(): extent(p) for p in fp.Pads() if p.GetNumber()}
    for n in range(1, 9):
        y = ((n - 1) - 1.5) * 1.27 if n <= 4 else ((8 - n) - 1.5) * 1.27
        x0, y0, x1, y1 = pads.get(str(n), (0, 0, 0, 0))
        inner, outer = (-x1, -x0) if n <= 4 else (x0, x1)
        if not (inner <= 3.05 - 0.2 and outer >= 4.05 + 0.2 and y0 <= y - 0.24 and y1 >= y + 0.24 and (n <= 4) == (x1 < 0)):
            wrong.append(f"{fp.GetReference()} pad {n}: {x0:.2f}..{x1:.2f} by {y0:.2f}..{y1:.2f}")
report(len(flashes) == 1 and not wrong, f"the flash's lands cover its leads' feet with 0.2 mm or more to spare at toe and heel (outline: Winbond W25Q32JV rev. I page 67; "
       f"Winbond gives no land pattern): {len(flashes)} read, {len(wrong)} pads short" + (": " + "; ".join(wrong[:2]) if wrong else ""))
print("        Not covered for these: paste and mask openings; the status lights and the headers, which are generic parts on KiCad's")
print("        footprints.")

# ------------------------------------------------- bulk capacitors: how many, how loaded, how far away
# Both currents are the lesson's, not worked out again here: 13.8 A RMS of ripple (the pulsing part of the bridge's
# supply current, as a steady current of equal heating) at 30 A of phase current, sim/09_bus_capacitors/README.md
# section 1; and 2.98 A allowed per can, the maker's 3.5 A times 0.85 for 20 to 40 kHz, section 4. Shared equally,
# which assumes every can has the same copper to the bridge. They do not: the nearer cans will carry more.
print("4b. Bulk capacitors across the battery supply (lesson 09)")
RIPPLE_30A, CAN_LIMIT, CANS_RECOMMENDED = 13.8, 2.98, 6
cans = [f for f in board.GetFootprints() if "EEHZS1K101U" in f.GetValue()]
high_side = [f for f in fets if any(p.GetNetname() == "VBUS" for p in f.Pads())]
PLANE_OF = {"VBUS": pcbnew.In2_Cu, "GND": pcbnew.In1_Cu}
front_tracks = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetLayer() == pcbnew.F_Cu]
thin, farthest = [], 0.0
for f in cans:
    farthest = max(farthest, min(gap(f.GetPosition(), q.GetPosition()) for q in high_side)) if high_side else 0.0
    for pad in f.Pads():
        net, shape = pad.GetNetname(), pad.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE)
        good = 0
        for v in (t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == net and gap(t.GetPosition(), pad.GetPosition()) <= MAX_CAP_TO_VIA):
            # joined to the pad: a front track of this net with one end on the via and the other inside the pad
            to_pad = any((gap(t.GetStart(), v.GetPosition()) < 0.01 and shape.Contains(t.GetEnd())) or (gap(t.GetEnd(), v.GetPosition()) < 0.01 and shape.Contains(t.GetStart()))
                         for t in front_tracks if t.GetNetname() == net)
            found, needed = joined_on(v, PLANE_OF[net])      # joined to its plane: copper in all 16 directions round the via
            good += to_pad and found == 16
        if net not in PLANE_OF or good < 4:
            thin.append(f"{f.GetReference()} {net} {good}")
each = RIPPLE_30A / len(cans) if cans else float("inf")
short = CANS_RECOMMENDED - len(cans)
report(len(cans) == KNOWN_BULK_CAPS and short == KNOWN_BULK_CAPS_SHORT and each <= CAN_LIMIT and not thin and abs(farthest - KNOWN_BULK_FARTHEST) < 0.05,
       f"bulk capacitors: {len(cans)} fitted, {short} fewer than the {CANS_RECOMMENDED} lesson 09 recommends (recorded: {KNOWN_BULK_CAPS}, short by {KNOWN_BULK_CAPS_SHORT}); "
       f"ripple at 30 A {RIPPLE_30A} A / {len(cans)} = {each:.2f} A each against {CAN_LIMIT} A allowed; {len(thin)} pads with fewer than 4 vias joined to pad and plane"
       + (": " + ", ".join(thin[:4]) if thin else "") + f"; farthest can {farthest:.1f} mm from its nearest high-side MOSFET (recorded: {KNOWN_BULK_FARTHEST})")
print(f"        That leaves {100 * (1 - each / CAN_LIMIT):.0f} % in hand. With the five cans fitted until 2026-11-28 the same sum gave "
      f"{RIPPLE_30A / 5:.2f} A each, {100 * (1 - RIPPLE_30A / 5 / CAN_LIMIT):.0f} % in hand.")
print("        Not covered: the unequal sharing (the nearer cans carry more), the 60 A burst, the ringing with the ceramics that the lesson ties to")
print("        the copper between cans and half-bridges, the can's height (16.5 mm), and how hot the cans run. The footprint is checked")
print("        against Panasonic's land drawing in section 6. The 80 V rating against the 75 V braking ceiling awaits the owner: decisions.md entry 23.")

# ------------------------------------------------- 5. current in the power copper
section("5. Current in the power copper (powerpaths.py: measured from the filled copper, with a hand calculation)", "powerpaths.py")

# The board file must be the same one at the end as at the start: layout.py saving a new board half-way through
# would mean the rule check and the measurements above looked at two different boards.
report(PCB.stat().st_mtime_ns == board_saved, "the board file did not change while it was being checked")

sys.exit(0 if ok else 1)
