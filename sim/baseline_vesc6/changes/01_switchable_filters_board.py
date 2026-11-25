#!/usr/bin/env python3
"""Change 01, board half: put the switchable filters on the circuit board.

01_switchable_filters.py changed the schematic (the circuit diagram). This
script makes the matching change to the board (the physical layout):

  1. Updates the six parts whose values changed (R35-R37, C29, C30, C45).
  2. Connects the two control pins of the microcontroller U1.
  3. Adds the 18 new parts, on the BACK of the board.
  4. Draws the copper tracks that connect them.
  5. Refills the copper zones and saves.

Which pad joins which net is read from the schematic's netlist, not typed
in here, so the board cannot disagree with the schematic by a typing slip.
Where the parts sit and in what order the tracks are found IS typed in
here: see PLACEMENT and the list in main().

Run after 01_switchable_filters.py. Usage:
    python3 01_switchable_filters_board.py [kicad folder] [--out other.kicad_pcb] [--stop-after place|route]
"""
import pathlib
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pcbnew  # noqa: E402

import boardlib  # noqa: E402
from boardlib import Router, add_footprint  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
flags = [a for a in sys.argv[1:] if a.startswith("--")]
KICAD = pathlib.Path(args[0]) if args else pathlib.Path(__file__).parent.parent / "kicad"
BOARD = KICAD / "VESC6_OPEN_HARDWARE.kicad_pcb"
SCHEMATIC = KICAD / "VESC6_OPEN_HARDWARE.kicad_sch"
OUT = pathlib.Path(args[1]) if len(args) > 1 else BOARD
STOP = next((f.split("=")[1] for f in flags if f.startswith("--stop-after=")), "")

CHANGED_VALUES = ["R35", "R36", "R37", "C29", "C30", "C45"]
CONTROL_PADS = [("U1", "2"), ("U1", "54")]

# Each filter is a group of three parts: filter capacitor, switch, decoupling
# capacitor. (x, y) is the centre of the switch, in mm from the board's
# top-left corner. "Left" and "right" are as seen from the TOP of the board,
# looking through it.
#
# Five groups stand in one column on the back, under the big supply
# capacitors, where the back of the board is empty. The sixth sits beside
# the microcontroller.
COLUMN_X = 104.0
ROW_Y = [15.95, 19.45, 22.95, 26.45, 29.95]
BESIDE = (92.0, 26.0)
#   group: (switch, x, y, filter capacitor, its angle, decoupling capacitor, style)
PLACEMENT = {
    "phase A":   ("U11", COLUMN_X, ROW_Y[0], "C65", 270, "C68", "column"),
    "phase C":   ("U13", COLUMN_X, ROW_Y[1], "C67", 270, "C70", "column"),
    "current A": ("U14", COLUMN_X, ROW_Y[2], "C71", 90, "C74", "column"),
    "current B": ("U15", COLUMN_X, ROW_Y[3], "C72", 90, "C75", "column"),
    "current C": ("U16", COLUMN_X, ROW_Y[4], "C73", 90, "C76", "column"),
    "phase B":   ("U12", *BESIDE, "C66", 270, "C69", "beside"),
}
PIN_X = 1.1375     # switch centre to its pins, sideways
PIN_Y = 0.95       # switch centre to its top and bottom pins
CAP_Y = 0.775      # capacitor centre to its pads
# Where the two capacitors sit relative to the switch: (dx, dy, angle or None to use the group's angle)
STYLE = {
    # beside the microcontroller: both capacitors upright, close in
    "beside": {"filter": (-2.87, 0, None), "decoupling": (2.87, 0, 90)},
    # in the column: filter capacitor upright with room for a ground via between it and the switch;
    # decoupling capacitor lying down, supply pad towards the switch, ground pad on the outside
    "column": {"filter": (-3.8, 0, None), "decoupling": (3.62, 0.75, 0)},
}
FILTER_X = COLUMN_X + STYLE["column"]["filter"][0]
VCC_BUS_X = COLUMN_X + STYLE["column"]["decoupling"][0] - CAP_Y     # through the supply pad of every decoupling capacitor
VCC_Y = STYLE["column"]["decoupling"][1]

# Tracks drawn by hand on the back: one "trunk" per net, from a via beside the
# microcontroller, through the gap between two groups of ground vias, to the
# column. Planned so that no two cross: a single layer has no way to cross.
#   net: (via position, points from the via to the column)
X, Y = COLUMN_X, ROW_Y
TOP = Y[0] - 1.575          # the control line passes over the top of the column here
BELOW = [y + 1.75 for y in Y]  # the middle of the gap under each row
TRUNKS = {
    "PHASE_FILTER": ((88.3, 29.0), [(88.3, 28.05), (88.75, 27.6), (96.95, 27.6), (97.45, 27.1), (97.45, TOP + 0.45), (97.9, TOP),
                                    (X - 0.2, TOP), (X, TOP + 0.2), (X, Y[1] - PIN_Y)]),
    "/DRV8301/SENS_A": ((89.1, 29.8), [(89.1, 28.55), (89.6, 28.05), (97.4, 28.05), (97.9, 27.55), (97.9, Y[0] - CAP_Y + 0.475),
                                       (98.375, Y[0] - CAP_Y), (FILTER_X, Y[0] - CAP_Y)]),
    "/DRV8301/SENS_C": ((90.2, 30.1), [(90.2, 29.0), (90.7, 28.5), (97.85, 28.5), (98.35, 28.0), (98.35, Y[1] - CAP_Y + 0.475),
                                       (98.825, Y[1] - CAP_Y), (FILTER_X, Y[1] - CAP_Y)]),
    "/power/CURR_A": ((91.3, 30.4), [(91.3, 29.45), (91.8, 28.95), (98.3, 28.95), (98.8, 28.45), (98.8, BELOW[2] + 0.475),
                                     (99.275, BELOW[2]), (X - PIN_X, BELOW[2]), (X - PIN_X, Y[2] + PIN_Y)]),
    "/power/CURR_B": ((92.4, 30.7), [(92.4, 29.9), (92.9, 29.4), (98.75, 29.4), (99.25, 28.9), (99.25, BELOW[3] + 0.45),
                                     (99.7, BELOW[3]), (X - PIN_X, BELOW[3]), (X - PIN_X, Y[3] + PIN_Y)]),
    "/power/CURR_C": ((93.5, 31.0), [(93.5, 30.35), (94.0, 29.85), (97.6, 29.85), (98.05, 30.3), (98.05, BELOW[4] - 0.45),
                                     (98.5, BELOW[4]), (X - PIN_X, BELOW[4]), (X - PIN_X, Y[4] + PIN_Y)]),
    "CURR_FILTER": ((94.6, 31.3), [(94.6, 30.8), (95.1, 30.3), (97.0, 30.3), (97.6, 30.9), (97.6, BELOW[4]), (98.05, BELOW[4] + 0.45),
                                   (X, BELOW[4] + 0.45), (X, Y[2] - PIN_Y)]),
}
# The control lines run straight down the column UNDER the switches, between
# their two rows of pins, with a short branch to pin 4 of each.
BRANCHES = {
    "PHASE_FILTER": [[(X, Y[k] - PIN_Y), (X + PIN_X, Y[k] - PIN_Y)] for k in (0, 1)],
    "CURR_FILTER": [[(X, Y[k] - PIN_Y), (X + PIN_X, Y[k] - PIN_Y)] for k in (2, 3, 4)],
}
# The 3.3 V supply runs from the decoupling capacitor beside the microcontroller
# (C69), over the top of the column and down through the supply pad of each
# decoupling capacitor.
VCC_TRUNK = [(BESIDE[0] + 2.87, BESIDE[1] + CAP_Y), (96.6, BESIDE[1] + CAP_Y), (97.0, BESIDE[1] + CAP_Y - 0.4), (97.0, TOP),
             (97.45, TOP - 0.45), (VCC_BUS_X - 0.2, TOP - 0.45), (VCC_BUS_X, TOP - 0.25), (VCC_BUS_X, Y[4] + VCC_Y)]
# Ground. The bus tracks fence the inside of the column off from the ground
# fill, so each row gets its own via down to the ground layer, in the space
# between the filter capacitor and the switch, and short tracks to its pads.
GROUND_X = X - 2.56
GROUND = []   # (via position, [track, track, ...])
for k, y in enumerate(Y):
    if k < 2:   # phase rows: pins 3 and 2 are ground
        via = (GROUND_X, y - 0.45)
        GROUND.append((via, [[via, (X - PIN_X, y - PIN_Y)], [(X - PIN_X, y - PIN_Y), (X - PIN_X, y)]]))
    else:       # current rows: pin 3 and the top pad of the filter capacitor are ground
        via = (GROUND_X, y - PIN_Y)
        GROUND.append((via, [[via, (X - PIN_X, y - PIN_Y)], [via, (FILTER_X, y - CAP_Y)]]))
    # and one beside the ground pad of the row's decoupling capacitor. Without it that pad
    # was 5 to 7 mm from any ground via, which board_quality.py's decoupling check caught.
    pad = (X + STYLE["column"]["decoupling"][0] + CAP_Y, y + VCC_Y)
    via = (pad[0], pad[1] - 1.275)
    GROUND.append((via, [[via, pad]]))

# The microcontroller's pins are 0.5 mm apart, too close for the grid router
# to leave by itself. Each control pin gets a short straight track drawn by
# hand first: (part, pad, layer, end x, end y, via diameter or None, drill).
ESCAPES = [
    # PHASE_FILTER, pin 2 (PC13). Straight out from the pad row to a small via.
    # There is exactly one place this via fits: see the README, "The boxed-in pin".
    ("U1", "2", "F.Cu", 78.185, 26.81, 0.6, 0.3),
    # CURR_FILTER, pin 54 (PD2). Inward, under the chip, where there is room.
    ("U1", "54", "F.Cu", 77.00, 18.725, None, None),
]

# The one upstream track that had to move to make room for the PHASE_FILTER via:
# the supply track of U1 pin 1. It ran straight out of the pad and then turned.
# Now it turns inside the pad, 0.5 mm earlier, and reaches the same capacitor pad.
#   (layer, old start, old end, new points)
UPSTREAM_MOVES = [
    ("F.Cu", (77.685, 26.725), (75.985, 28.425), None),                      # removed: replaced by the run below
    ("F.Cu", (77.685, 25.65), (77.685, 26.725),
     [(77.685, 25.65), (77.685, 26.2), (75.985, 27.9), (75.985, 28.425)]),
]


def read_netlist():
    """Return {ref: {"value", "footprint", "path", "sheet", "file", "pads": {pad: net}}} from the schematic."""
    with tempfile.TemporaryDirectory() as folder:
        xml = pathlib.Path(folder) / "netlist.xml"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", str(xml), str(SCHEMATIC)],
                       check=True, capture_output=True)
        root = ET.parse(xml).getroot()
    parts = {}
    for c in root.iter("comp"):
        sheet = c.find("sheetpath")
        parts[c.get("ref")] = {
            "value": c.findtext("value"), "footprint": c.findtext("footprint"),
            "datasheet": c.findtext("datasheet") or "", "description": c.findtext("description") or "",
            "path": sheet.get("tstamps") + c.findtext("tstamps").split()[0],
            "sheet": sheet.get("names"), "file": sheet.get("names").strip("/") + ".kicad_sch", "pads": {},
        }
    for n in root.iter("net"):
        for node in n.iter("node"):
            parts[node.get("ref")]["pads"][node.get("pin")] = n.get("name")
    return parts


def place(board, parts, ref, x, y, angle):
    p = parts[ref]
    library, name = p["footprint"].split(":")
    return add_footprint(board, library, name, ref, p["value"], x, y, angle, back=True, nets=p["pads"],
                         path=p["path"], sheet_name=p["sheet"], sheet_file=p["file"],
                         fields={"Datasheet": p["datasheet"], "Description": p["description"]})


def main():
    board = pcbnew.LoadBoard(str(BOARD))
    if board.FindFootprintByReference("U11") is not None:
        sys.exit("Change 01 is already on the board.")
    parts = read_netlist()
    if "U11" not in parts:
        sys.exit("The schematic has no U11. Run 01_switchable_filters.py first.")
    pcbnew.KIID.SeedGenerator(1)  # new items get the same ids on every run, so the result is repeatable

    # 1. values that changed
    for ref in CHANGED_VALUES:
        board.FindFootprintByReference(ref).SetValue(parts[ref]["value"])

    # 2. the two control pins
    router = Router(board, window=(68, 12, 109.9, 44.8))
    for ref, number in CONTROL_PADS:
        board.FindFootprintByReference(ref).FindPadByNumber(number).SetNet(router.net(parts[ref]["pads"][number]))

    # 3. the new parts. On the back, seen from the top, a switch at angle 0 has
    #    pins 3, 2, 1 down its left side and pins 4, 5 down its right side.
    for group, (switch, x, y, filter_cap, angle, decoupling, style) in PLACEMENT.items():
        place(board, parts, switch, x, y, 0)
        dx, dy, fixed = STYLE[style]["filter"]
        place(board, parts, filter_cap, x + dx, y + dy, angle if fixed is None else fixed)
        dx, dy, fixed = STYLE[style]["decoupling"]
        place(board, parts, decoupling, x + dx, y + dy, fixed)
    if STOP == "place":
        pcbnew.SaveBoard(str(OUT), board)
        return

    # 4. tracks: see route_all
    route_all(board, router, parts)
    for row in router.log:
        print("  %-28s %-22s %6.2f mm  %d vias  %s" % (*row[:4], " ".join(row[4])))
    if STOP == "route":
        pcbnew.SaveBoard(str(OUT), board)
        return

    # 5. zones
    boardlib.refill_zones(board)
    pcbnew.SaveBoard(str(OUT), board)


def route_all(board, router, parts):
    """Lay every new track. Order matters: each track becomes an obstacle for the next."""
    back = ["B.Cu"]
    new_refs = {r for g in PLACEMENT.values() for r in (g[0], g[3], g[5])}
    loose = {(ref, number) for ref in new_refs for number in parts[ref]["pads"]}  # new pads not yet connected

    def point(ref, number):
        return router.pad_point(ref, number)[0]

    def just(ref, number):
        layer, x, y = point(ref, number)
        ix, iy = router.grid.cell(x, y)
        return {(layer, ix, iy): (x, y)}

    def to_net(ref, number, layers=None):
        """Join a new pad to whatever copper its net already has, by search."""
        net = parts[ref]["pads"][number]
        try:
            router.route(net, point(ref, number), router.anchors(net, skip=loose), layers=layers, label=f"{ref}.{number} to {net}")
        except RuntimeError as problem:
            if "--keep-going" not in flags:
                raise
            print("  FAILED", problem)
            return
        loose.discard((ref, number))

    def pad_to_pad(a, b):
        net = parts[a[0]]["pads"][a[1]]
        router.route(net, point(*a), just(*b), layers=back, label=f"{a[0]}.{a[1]} to {b[0]}.{b[1]}")
        loose.discard(a); loose.discard(b)

    # a. make room at the boxed-in pin, then the two hand-drawn exits from the microcontroller
    for layer, old_start, old_end, new_points in UPSTREAM_MOVES:
        router.move_track(layer, old_start, old_end, new_points or [old_start])
    for ref, number, layer, x, y, via, drill in ESCAPES:
        (_, px, py), net = router.pad_point(ref, number)
        router.lay(net, [(layer, px, py), (layer, x, y)], label=f"{ref}.{number} escape")
        if via:
            router.via_at(net, x, y, via, drill)
    # what each net had before the trunks were added: the search in step e aims for this
    before = {net: router.anchors(net, skip=loose) for net in [*TRUNKS, "VCC"]}

    # b. the hand-drawn trunks, their vias and their branches
    for net, (via, points) in TRUNKS.items():
        router.via_at(net, *via)
        router.lay(net, [("B.Cu", *via)] + [("B.Cu", x, y) for x, y in points], label=f"trunk {net}")
        for branch in BRANCHES.get(net, []):
            router.lay(net, [("B.Cu", x, y) for x, y in branch], label=f"branch {net}")
    router.lay("VCC", [("B.Cu", x, y) for x, y in VCC_TRUNK], label="trunk VCC")
    for via, tracks in GROUND:
        router.via_at("GND", *via)
        for track in tracks:
            router.lay("GND", [("B.Cu", x, y) for x, y in track], label="ground")
    for group, (switch, x, y, filter_cap, angle, decoupling, style) in PLACEMENT.items():
        loose.discard((decoupling, "1"))
        if group != "phase B":
            loose.discard((switch, "4"))
            loose.discard((filter_cap, "1") if group.startswith("phase") else (switch, "1"))

    # the switch beside the microcontroller: a ground via as near its ground pins as there is room
    (_, gx, gy), _ = router.pad_point("U12", "3")
    spot = router.via_near("GND", gx, gy)
    print(f"  ground via for U12 at {spot}")

    # c. inside each group, by search along the back: switch to filter capacitor, switch to decoupling capacitor
    for group, (switch, x, y, filter_cap, angle, decoupling, style) in PLACEMENT.items():
        if group.startswith("phase"):
            pad_to_pad((filter_cap, "2"), (switch, "1"))
        else:
            pad_to_pad((switch, "2"), (filter_cap, "1"))
        pad_to_pad((switch, "5"), (decoupling, "1"))

    # d. the group beside the microcontroller, by search on any layer
    to_net("U12", "4")
    to_net("C66", "1")
    router.route("VCC", point("C69", "1"), before["VCC"], label="C69.1 to VCC")

    # e. each trunk's via to the copper its net had before, by search on any layer
    for net in ["PHASE_FILTER", "CURR_FILTER", "/DRV8301/SENS_C", "/DRV8301/SENS_A",
                "/power/CURR_A", "/power/CURR_B", "/power/CURR_C"]:
        via = TRUNKS[net][0]
        try:
            router.route(net, ("In1.Cu", *via), before[net], label=f"via to {net}")
        except RuntimeError as problem:
            if "--keep-going" not in flags:
                raise
            print("  FAILED", problem)
    # a trunk whose search stayed on the back never used its via: take those out
    removed = router.remove_unused_vias(set(TRUNKS))
    print(f"  removed {removed} unused via(s)")


if __name__ == "__main__":
    main()
