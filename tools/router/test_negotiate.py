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


def build(path):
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
    wires = [("A", (3, 6), (27, 14)), ("B", (3, 14), (27, 6)), ("C", (11, 3), (19, 17)), ("D", (19, 3), (11, 17))]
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
print(f"        search in {'C (astar.c)' if negotiate.FAST else 'Python'}; files in {work}")
sys.stdout.flush()
os._exit(0 if ok else 1)          # pcbnew can crash while Python shuts down
