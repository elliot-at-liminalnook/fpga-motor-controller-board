#!/usr/bin/env python3
"""A check of negotiate.py that needs nothing downloaded: a small board it builds itself.

The board is 30 by 20 mm, two layers, with four two-pin nets laid out so that every one crosses every other:
two run left to right, two top to bottom, and the pairs swap places on the way (an "X" in each direction).
On one layer that is impossible, so the router must change layer, and must negotiate who goes where.

Hand expectation: four connections; each crossing needs one of the two nets on the other layer, so at least
one via in all (more is allowed). The check passes when:
  1. the router reports no conflict and no connection without a path,
  2. KiCad's rule check (kicad-cli pcb drc) finds no unconnected pad and no copper error,
  3. at least one via was laid.
What it does not show: anything about larger or real boards (bench.py does that, on downloaded boards).
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import negotiate  # noqa: E402
import pcbnew  # noqa: E402

bl = negotiate.bl
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def build(path, wires=None):
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    corners = [(0, 0), (30, 0), (30, 20), (0, 20)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        edge = pcbnew.PCB_SHAPE(board)
        edge.SetShape(pcbnew.SHAPE_T_SEGMENT)
        edge.SetStart(bl.pt(ax, ay)); edge.SetEnd(bl.pt(bx, by))
        edge.SetLayer(pcbnew.Edge_Cuts); edge.SetWidth(bl.MM(0.1))
        board.Add(edge)
    # (net, pad 1, pad 2): two nets left to right that swap height, two top to bottom that swap sides
    wires = wires or [("A", (3, 6), (27, 14)), ("B", (3, 14), (27, 6)), ("C", (11, 3), (19, 17)), ("D", (19, 3), (11, 17))]
    for i, (name, *ends) in enumerate(wires):
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
        for j, (x, y) in enumerate(ends):
            fp = pcbnew.FOOTPRINT(board)
            fp.SetReference(f"P{2 * i + j + 1}")
            pad = pcbnew.PAD(fp)
            pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
            pad.SetShape(pcbnew.PAD_SHAPE_RECT)
            pad.SetSize(pcbnew.VECTOR2I(bl.MM(1.0), bl.MM(1.0)))
            pad.SetLayerSet(pad.SMDMask())
            pad.SetNumber("1")
            pad.SetNet(net)
            fp.Add(pad)
            fp.SetPosition(bl.pt(x, y))
            board.Add(fp)
    pcbnew.SaveBoard(str(path), board)


print("Router self-test: four nets that all cross, two layers (tools/router/test_negotiate.py)")
work = Path(tempfile.mkdtemp(prefix="negotiate-test-", dir=os.environ.get("TMPDIR")))
built = work / "cross.kicad_pcb"
build(built)
board = pcbnew.LoadBoard(str(built))          # load it back, as the benchmark does, so the pads have their final places
nets = {}
for fp in board.GetFootprints():
    for pad in fp.Pads():
        nets.setdefault(pad.GetNetname(), []).append(pad)
router, result = negotiate.route_board(board, nets, ["F.Cu", "B.Cu"], width=0.25, clearance=0.2, via=0.6, drill=0.3)
report(not result["clashing"] and not result["no_path"],
       f"router: {len(nets)} nets, {result['rounds']} round(s) on the {result['pitch']} mm grid, "
       f"{len(result['clashing'])} in conflict, {result['no_path']} connection(s) with no path")
routed = work / "cross.routed.kicad_pcb"
pcbnew.SaveBoard(str(routed), board)
report_file = work / "drc.json"
subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", str(report_file), str(routed)], capture_output=True, timeout=300)
drc = json.loads(report_file.read_text())
COPPER_ERRORS = {"clearance", "shorting_items", "tracks_crossing", "hole_clearance", "copper_edge_clearance", "hole_to_hole"}
copper = [v["type"] for v in drc["violations"] if v["type"] in COPPER_ERRORS]
report(not drc["unconnected_items"] and not copper,
       f"KiCad's rule check: {len(drc['unconnected_items'])} unconnected, copper errors {copper or 'none'}")
vias = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA")
report(vias >= 1, f"vias laid: {vias} (by hand: every net crosses every other, so at least 1 is needed)")

# ---- a crossing that cannot be made: what the router leaves off (negotiate.settle, 2026-12-06)
# One layer only. Net A runs left to right and net B top to bottom, and strips at the left and right edges are closed
# to routing up to 0.3 mm from A's pads, too little for a track to pass, so B cannot go round A's ends.
# Hand expectation: two wires that must cross on one layer; one can be made, the other cannot. So the router should
# end with both in conflict, leave exactly one off, and KiCad should find exactly one unconnected pair and no
# copper error. (Until 2026-12-06 the router left both off.)
# What it does not show: that the fewest possible are left off on a large board. The rule is "worst first", not a proof.
print("Router self-test: two nets that cross on one layer, with no way round")
cross = work / "blocked.kicad_pcb"
build(cross, wires=[("A", (6, 10), (24, 10)), ("B", (15, 3), (15, 17))])
board2 = pcbnew.LoadBoard(str(cross))
nets2 = {}
for fp in board2.GetFootprints():
    for pad in fp.Pads():
        nets2.setdefault(pad.GetNetname(), []).append(pad)
router2, result2 = negotiate.route_board(board2, nets2, ["F.Cu"], pitches=(0.1,), rounds=4, width=0.25, clearance=0.2, via=0.6, drill=0.3,
                                         blocks=[(0, 0, 5.2, 20), (24.8, 0, 30, 20)])
report(len(result2["in_conflict"]) == 2 and len(result2["clashing"]) == 1,
       f"router: {len(result2['in_conflict'])} nets in conflict at the end (by hand: 2), {len(result2['clashing'])} left off (by hand: 1)")
routed2 = work / "blocked.routed.kicad_pcb"
pcbnew.SaveBoard(str(routed2), board2)
subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", str(report_file), str(routed2)], capture_output=True, timeout=300)
drc2 = json.loads(report_file.read_text())
copper2 = [v["type"] for v in drc2["violations"] if v["type"] in COPPER_ERRORS]
report(len(drc2["unconnected_items"]) == 1 and not copper2,
       f"KiCad's rule check: {len(drc2['unconnected_items'])} unconnected (by hand: 1), copper errors {copper2 or 'none'}")

# ---- two vias of one net too close together count as a conflict (negotiate.conflicts, 2026-12-06)
# Hand expectation: holes of 0.3 mm that must stay 0.5 mm apart, edge to edge, need 0.8 mm between centres. Two vias
# 0.3 mm apart are too close (both are reported); two vias 1.0 mm apart are not.
# What it does not show: that the router then finds a better route, only that it is made to look for one.
probe = negotiate.Negotiator(pcbnew.LoadBoard(str(built)), ["F.Cu", "B.Cu"], width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=0.1, hole_gap=0.5)
cell = lambda x, y: int(round((y - probe.g.ys[0]) / 0.1)) * probe.nx + int(round((x - probe.g.xs[0]) / 0.1))      # noqa: E731
counts = []
for apart in (0.3, 1.0):
    route = negotiate.Route()
    route.vias = {cell(15.0, 10.0), cell(15.0 + apart, 10.0)}
    probe.routes = {"A": route}
    counts.append(len(probe.conflicts("A")))
report(counts == [2, 0], f"two vias of one net 0.3 mm apart: {counts[0]} reported as in conflict (by hand: 2); 1.0 mm apart: {counts[1]} (by hand: 0)")

# ---- a net's maps of fixed copper are worked out once and kept packed (negotiate.fixed_maps, 2026-12-09)
# On the first board above, after its run. Hand expectation: 4 nets, each at one width, so 4 maps made, however many
# rounds it took. Taking a net's maps out of the packed store makes none, and gives the same maps, point for point,
# as working them out afresh.
# What it does not show: the time saved (measured on our board: board/channel/README.md).
print("Router self-test: maps of fixed copper kept between rounds")
np = negotiate.np
made = router.clock["maps made"]
router.fixed.clear()                                   # so that the next call has to unpack
unpacked = {n: router.fixed_maps(n) for n in nets}
made_unpacking = router.clock["maps made"] - made
router.fixed.clear(); router._packed.clear()           # so that the next call has to work them out
fresh = {n: router.fixed_maps(n) for n in nets}
same = all(np.array_equal(unpacked[n][0], fresh[n][0]) and np.array_equal(unpacked[n][1], fresh[n][1]) for n in nets)
open_points = sum(int(fresh[n][0].sum()) for n in nets)
report(made == 4 and made_unpacking == 0 and same and open_points > 0,
       f"maps made in {result['rounds']} rounds: {made} (by hand: 4, one a net); made when unpacking: {made_unpacking} (by hand: 0); "
       f"unpacked maps the same as fresh ones at every point: {same}")

# ---- a pad walled off by fixed copper is searched for once, not every round (negotiate.route_net, 2026-12-06)
# One layer. Net A's second pad stands inside a closed ring of blocked board, so no track can reach it.
# Hand expectation: 1 connection with no path. Finding that out takes 2 searches (round the pads, then the whole
# board). Asking again takes none, and still answers 1.
# What it does not show: a wall with a gap only a track that doubles back could use (the router assumes there is none).
print("Router self-test: a pad walled off, and a run that stops improving")
ring = [(12, 7, 18, 8), (12, 12, 18, 13), (12, 7, 13, 13), (17, 7, 18, 13)]
walled = work / "walled.kicad_pcb"
build(walled, wires=[("A", (6, 10), (15, 10))])
board3 = pcbnew.LoadBoard(str(walled))
nets3 = {"A": [pad for fp in board3.GetFootprints() for pad in fp.Pads()]}
said = []
router3, result3 = negotiate.route_board(board3, nets3, ["F.Cu"], pitches=(0.1,), rounds=3, width=0.25, clearance=0.2, via=0.6, drill=0.3,
                                         blocks=ring, log=said.append)
first = router3.clock["searches"]
_, again = router3.route_net("A", nets3["A"], 1.0)
told = sum("no path at all: A" in line for line in said)
report(result3["no_path"] == 1 and first == 2 and router3.clock["searches"] == first and again == 1 and told == 1,
       f"walled-off pad: {result3['no_path']} with no path (by hand: 1), {first} searches to find out (by hand: 2), "
       f"{router3.clock['searches'] - first} more when asked again (by hand: 0), still {again} with no path, named in the log {told} time(s)")

# ---- the price of sharing has a ceiling, and a run that stops improving stops (negotiate.run, 2026-12-06)
# The crossing that cannot be made, again: both nets stay in conflict however long the router goes on.
# Hand expectation, ceiling: the price starts at 0.5 and grows 1.6 times a round, so by round 60 it would be
# 0.5 x 1.6^59 = 5.5e11; with the ceiling it reads 1e8.
# Hand expectation, patience 5: round 1 sets the lowest count (2); rounds 2 to 6 are five rounds no better; stop at 6.
# What it does not show: that 1e8 or 30 rounds are the best values for a real board.
for patience, rounds_by_hand in ((None, 60), (5, 6)):
    lines = []
    stuck = negotiate.Negotiator(pcbnew.LoadBoard(str(cross)), ["F.Cu"], width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=0.1,
                                 blocks=[(0, 0, 5.2, 20), (24.8, 0, 30, 20)], log=lines.append)
    pads = {}
    for fp in stuck.board.GetFootprints():
        for pad in fp.Pads():
            pads.setdefault(pad.GetNetname(), []).append(pad)
    outcome = stuck.run(pads, rounds=60, patience=patience)
    last = [line for line in lines if line.startswith("round ")][-1]
    price = float(last.split("present ")[1].split(",")[0])
    if patience is None:
        report(outcome["rounds"] == rounds_by_hand and price == negotiate.PRESENT_MAX == 1e8,
               f"no patience: {outcome['rounds']} rounds (by hand: {rounds_by_hand}), price of sharing in the last {price:.3g} (by hand: 1e+08, not 5.5e+11)")
    else:
        report(outcome["rounds"] == rounds_by_hand and len(outcome["clashing"]) == 1,
               f"patience {patience}: stopped after {outcome['rounds']} rounds (by hand: {rounds_by_hand}), {len(outcome['clashing'])} net left off (by hand: 1)")
print(f"        search in {'C (astar.c)' if negotiate.FAST else 'Python'}; files in {work}")
sys.stdout.flush()
os._exit(0 if ok else 1)          # pcbnew can crash while Python shuts down
