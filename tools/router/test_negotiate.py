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
# One layer only. Net A runs left to right and net B top to bottom, and strips at all four edges are closed to
# routing up to 0.3 mm from the pads, too little for a track to pass, so neither net can go round the other's ends.
# (Until 2026-12-09 only the left and right strips were there, and A could in fact go round B's end, 7 mm off its
# own line; the router did not look that far, so the mistake in this hand expectation did not show.)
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
                                         blocks=[(0, 0, 5.2, 20), (24.8, 0, 30, 20), (0, 0, 30, 2.2), (0, 17.8, 30, 20)])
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
# (6 since 2026-12-09: the four nets' own, and two for the probe that looks for gaps between grid rows, GATES)
report(made == 6 and made_unpacking == 0 and same and open_points > 0,
       f"maps made in {result['rounds']} rounds: {made} (by hand: 6, one a net and two for the gates' probe); made when unpacking: {made_unpacking} (by hand: 0); "
       f"unpacked maps the same as fresh ones at every point: {same}")

# ---- the graphics card makes the same maps as numpy (gpu.py, 2026-12-09)
# A board with one of everything the maps are made from: square pads, a round drilled pad, an oval pad, a track, a
# via, a copper area (whose layer's map is kept in 4-byte numbers), a blocked rectangle, and a wider gap between a
# "high" net and the rest. Every net's maps are made both ways, on the 0.1 and the 0.05 mm grid.
# Hand expectation: not one grid point differs. The card works in 7-digit numbers and numpy in 16-digit ones, so
# this holds only because every distance within 0.0005 mm of a threshold is handed back for numpy to decide; on a
# board drawn on a 0.1 mm grid there are many such (a pad edge exactly a clearance away), so that path is used.
# What it does not show: the time saved (board/channel/README.md), or any card but the one it ran on.
print("Router self-test: maps of fixed copper made on the graphics card")
import gpu  # noqa: E402
if gpu.device_name() is None:
    print("  NOT RUN  no graphics card that OpenCL can use (or ROUTER_GPU=0): numpy makes the maps, as it did before")
else:
    mixed = work / "mixed.kicad_pcb"
    build(mixed)
    board4 = pcbnew.LoadBoard(str(mixed))
    net_of = {name: board4.FindNet(name) for name in "ABCD"}
    track = pcbnew.PCB_TRACK(board4)
    track.SetStart(bl.pt(6, 9.95)); track.SetEnd(bl.pt(13, 12.3)); track.SetWidth(bl.MM(0.25)); track.SetLayer(pcbnew.F_Cu); track.SetNet(net_of["A"])
    board4.Add(track)
    via = pcbnew.PCB_VIA(board4)
    via.SetPosition(bl.pt(15.03, 10.0)); via.SetViaType(pcbnew.VIATYPE_THROUGH); via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    via.SetWidth(pcbnew.F_Cu, bl.MM(0.6)); via.SetDrill(bl.MM(0.3)); via.SetNet(net_of["B"])
    board4.Add(via)
    for ref, (x, y), shape, size, drill, name in (("H1", (22, 10), pcbnew.PAD_SHAPE_CIRCLE, (1.6, 1.6), 0.8, "C"),
                                                    ("H2", (8, 15.5), pcbnew.PAD_SHAPE_OVAL, (2.0, 1.0), 0, "D")):
        fp = pcbnew.FOOTPRINT(board4)
        fp.SetReference(ref)
        pad = pcbnew.PAD(fp)
        pad.SetShape(shape); pad.SetSize(pcbnew.VECTOR2I(bl.MM(size[0]), bl.MM(size[1]))); pad.SetNumber("1"); pad.SetNet(net_of[name])
        if drill:
            pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH); pad.SetDrillSize(pcbnew.VECTOR2I(bl.MM(drill), bl.MM(drill))); pad.SetLayerSet(pad.PTHMask())
        else:
            pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD); pad.SetLayerSet(pad.SMDMask())
        fp.Add(pad); fp.SetPosition(bl.pt(x, y)); board4.Add(fp)
    area = pcbnew.ZONE(board4)
    area.SetLayer(pcbnew.B_Cu); area.SetNet(net_of["A"])
    outline = area.Outline()
    outline.NewOutline()
    for x, y in ((20.05, 12.0), (26.0, 12.0), (26.0, 17.0), (20.05, 17.0)):
        outline.Append(bl.MM(x), bl.MM(y))
    board4.Add(area)
    pcbnew.SaveBoard(str(mixed), board4)
    differ, points, undecided, cards = 0, 0, 0, 0
    for pitch in (0.1, 0.05):
        both = negotiate.Negotiator(pcbnew.LoadBoard(str(mixed)), ["F.Cu", "B.Cu"], width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=pitch,
                                    hole_gap=0.5, blocks=[(13.0, 4.0, 14.2, 6.0)], pair_rule=(["A"], ["B"], 0.6), free_nets=())
        card = gpu.make(both)
        for name in ("A", "B", "C", "D", ""):
            by_card, by_numpy = card.maps(name), both._maps_numpy(name)
            cards += by_card is not None
            if by_card is not None:
                differ += int((by_card[0] != by_numpy[0]).sum()) + int((by_card[1] != by_numpy[1]).sum())
                points += by_numpy[0].size + by_numpy[1].size
        undecided += card.rechecked
    kinds = sorted({shape[0] for _, _, shape, _, _ in both.shapes})
    report(cards == 10 and differ == 0 and undecided > 0 and kinds == ["circle", "rect", "seg"] and bool(both.g._remembered("B")),
           f"{cards} nets' maps made both ways (by hand: 10, 5 on each grid), {points} answers compared, {differ} differ (by hand: 0); "
           f"{undecided} distances were too close for the card and went to numpy (by hand: more than 0)")
    print(f"        the card: {gpu.device_name()}")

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
# Hand expectation, ceiling: the price starts at PRESENT_START (0.2) and grows 1.6 times a round, so by round 60 it would be
# 0.5 x 1.6^59 = 5.5e11; with the ceiling it reads 1e8.
# Hand expectation, patience 5: round 1 sets the lowest count (2); rounds 2 to 6 are five rounds no better; stop at 6.
# What it does not show: that 1e8 or 30 rounds are the best values for a real board.
for patience, rounds_by_hand in ((None, 60), (5, 6)):
    lines = []
    stuck = negotiate.Negotiator(pcbnew.LoadBoard(str(cross)), ["F.Cu"], width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=0.1,
                                 blocks=[(0, 0, 5.2, 20), (24.8, 0, 30, 20), (0, 0, 30, 2.2), (0, 17.8, 30, 20)], log=lines.append)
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
# ---- the changes of 2026-12-09 that cases.py does not reach from outside
print("Router self-test: marking space, reservations, hemmed-in nets first, and the ceiling on history")
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

# A net's space is marked by pressing a disc onto every cell of its centre line (astar.c, stamp), where scipy used to
# grow the whole window. Hand expectation: the same cells, exactly, for any cells and any radius.
# What it does not show: the time saved (board/channel/README.md).
rng = np.random.default_rng(1)
differ = 0
for radius in (0.5, 2.15, 4.3, 5.3, 9.3):
    cells = {int(c) for c in rng.integers(0, probe.nx * probe.ny, 300)}
    y0, x0, mask = probe._dilate(cells, radius)
    full = np.zeros((probe.ny, probe.nx), bool)
    full.ravel()[list(cells)] = True
    want = ndimage.binary_dilation(full, structure=negotiate.disk(radius))
    got = np.zeros_like(full)
    got[y0:y0 + mask.shape[0], x0:x0 + mask.shape[1]] = mask
    differ += int((got != want).sum())
report(differ == 0 and negotiate.STAMP is not None, f"space marked by the C stamp and by scipy, 5 radii, 300 cells each: {differ} cells differ (by hand: 0)")

# A net not yet routed holds the cells of its pads RESERVE times over; routing it takes the hold away.
# Hand expectation: a net's space counts 3 times over at its own cells (once, and once more for each of the two
# fractions in DEPTH), and a hold is RESERVE = 4 such: at the middle of net A's first pad other nets read 12 while A
# waits, and 0 once the hold is lifted. What it does not show: that this is the right weight for a real board.
fresh = negotiate.Negotiator(pcbnew.LoadBoard(str(built)), ["F.Cu", "B.Cu"], width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=0.1)
pads_a = [pad for fp in fresh.board.GetFootprints() for pad in fp.Pads() if pad.GetNetname() == "A"]
hold = fresh.reserve("A", pads_a)
fresh._halo(hold, "A", +1)
px, py = bl.xy(pads_a[0].GetPosition())
i, j = fresh.g.cell(px, py)
held = int(fresh.occ_track[fresh.side_no("B"), 0, j, i])
fresh._halo(hold, "A", -1)
after = int(fresh.occ_track[fresh.side_no("B"), 0, j, i])
report(held == negotiate.RESERVE * (1 + len(negotiate.DEPTH)) == 12 and after == 0,
       f"a waiting net's pad: counted {held} times over (by hand: 4 x 3 = 12), {after} once the hold is lifted (by hand: 0)")

# The most hemmed-in net goes first. freedom() counts the cells a net's track may stand on within 2 mm of its most
# crowded pad. Hand expectation, on the walled board above, one layer: the pad inside the ring stands at (15, 10) and
# the ring's inner faces are at 13, 17, 8 and 12, so the points from 13.05 to 16.95 and 8.05 to 11.95 are free:
# 40 x 40 = 1600. With no ring, every point within 2 mm: 41 x 41 = 1681.
# What it does not show: that this order is the best one; only that the count is what it says.
counts = []
for blocks in (ring, ()):
    n = negotiate.Negotiator(pcbnew.LoadBoard(str(walled)), ["F.Cu"], width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=0.1, blocks=blocks)
    counts.append(n.freedom("A", [pad for fp in n.board.GetFootprints() for pad in fp.Pads()]))
report(counts == [1600, 1681], f"free cells round the most hemmed-in pad: {counts[0]} inside the ring (by hand: 1600), {counts[1]} without it (by hand: 1681)")

# History has a ceiling. The crossing that cannot be made, 8 rounds, each round's rise 10 times the last:
# 1 + 10 + ... + 10^7 would be 11 111 111; the ceiling is HISTORY_MAX = 10 000. With the same rise every round
# (growth 1) two nets add at most 1 each a round: no more than 16.
# What it does not show: that 1.12 a round, the value used, is the best for a real board.
tops = []
for growth in (10.0, 1.0):
    n = negotiate.Negotiator(pcbnew.LoadBoard(str(cross)), ["F.Cu"], width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=0.1,
                             blocks=[(0, 0, 5.2, 20), (24.8, 0, 30, 20), (0, 0, 30, 2.2), (0, 17.8, 30, 20)])
    pads = {}
    for fp in n.board.GetFootprints():
        for pad in fp.Pads():
            pads.setdefault(pad.GetNetname(), []).append(pad)
    n.run(pads, rounds=8, history_growth=growth)
    tops.append(float(n.history.max()))
report(tops[0] == negotiate.HISTORY_MAX == 1e4 and 0 < tops[1] <= 16,
       f"highest history after 8 rounds: {tops[0]:.0f} with a tenfold rise (by hand: the ceiling, 10000), {tops[1]:.0f} with a steady one (by hand: 16 at most)")

# Exercise the ordering used for large plane fills against a complete rescan.
# Empty initial tree, symmetric ties, new track through a nearer island and
# overlapping layer coordinates. Equal distances keep the original pad order.
dense = np.array([[0.,0.], [1.,0.], [-1.,0.], [9.,7.], [5.,7.]])
best = np.full(len(dense), np.inf)
left = list(range(len(dense)))
seen = []
correct = []
for new in ([], [(0.,0.)], [(0.,0.), (9.,7.)], [(4.,7.)], [(4.,7.),(-1.,0.)]):
    seen.extend(new)
    part = np.array(new, float).reshape(-1,2)
    got = negotiate.nearest_remaining(dense,best,left,part[:,0],part[:,1])
    expected = min(left, key=lambda i:min((float(np.linalg.norm(dense[i]-q)) for q in seen), default=np.inf))
    correct.append(got == expected)
    left.remove(got)
report(all(correct), "the order of all five nearest terminals agrees with a full search after each added piece")

# Routing the dual board used to spend minutes checking short pad
# connections against thousands of vias. Compare the reduced set with
# the exact same queries over every obstacle, including an edge, circles,
# diagonals in either direction and the boundary of a fine pitch socket.
probe.set_area([(4., 2., 15., 9.)], .2, .15)
seen = set()
same = True
for net in ("A","B",""):
    for cx,cy in [(1.,1.),(4.,4.),(6.,5.),(8.,5.),(10.,5.),(12.,7.),(15.,8.),(18.,3.)]:
        region = (cx,cy,3.1,{})
        for k in (0,1):
            for dx,dy in negotiate.DIRS:
                for extent in (0., .4, 2.5, 3.1):
                    a,b = (cx,cy),(cx+extent*dx,cy+extent*dy)
                    before = probe.segment_clear(net,k,a,b)
                    seen.add(before)
                    same &= before == probe.segment_clear(net,k,a,b,region)
report(same and seen=={True,False}, "3,072 pad escape queries, local obstacle set agrees with full search")
print(f"        search in {'C (astar.c)' if negotiate.FAST else 'Python'}; files in {work}")
sys.stdout.flush()
os._exit(0 if ok else 1)          # pcbnew can crash while Python shuts down
