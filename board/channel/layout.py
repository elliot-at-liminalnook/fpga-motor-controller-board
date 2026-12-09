#!/usr/bin/env python3
"""Lay out the prototype channel as a board, by script.

Reads the netlist KiCad exported from the schematic (run schematic.py
first), then:

  1. makes an empty four-layer board,
  2. places every part from a floor plan written below,
  3. draws the large copper areas for power,
  4. connects everything else with the grid router from the reference
     board's helpers (sim/baseline_vesc6/changes/boardlib.py),
  5. fills the copper zones and saves.

Layers: F.Cu carries the parts and most tracks. In1.Cu is ground.
In2.Cu is supply (battery under the power stage, 3.3 V elsewhere).
B.Cu is ground, plus islands under the MOSFETs that carry their heat to
the back face, which is the face that bolts to the robot's frame.

This is a first pass meant to be iterated. The rule check (DRC) run by
check.py is the judge of what this produced.

Usage: python3 layout.py [--stop-after=place|power|planes|safety] [--resume|--resume=tidy]
"""
import fnmatch
import json
import math
import pathlib
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "../../sim/baseline_vesc6/changes"))
import pcbnew  # noqa: E402

import boardlib  # noqa: E402
import footprints  # noqa: E402   (the D2PAK's sizes, for the floor plan)
import circuit  # noqa: E402
from boardlib import Router, add_footprint, add_zone, rectangle  # noqa: E402

STOP = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--stop-after=")), "")
# --resume: take the board file as the first save left it and run only the last steps (repair, stitching, final pour).
# For when a run dies after its three hours of routing: on 2026-12-06 the memory cap killed it as the repair began.
# --resume=tidy: on a finished board, only the small clean-ups written after its run began, and the final pour.
RESUME = next((a.partition("=")[2] or "all" for a in sys.argv[1:] if a == "--resume" or a.startswith("--resume=")), "")
# Which router joins the signal nets: "negotiate" (tools/router/negotiate.py: every net may at first cross another,
# at a price, and the nets in conflict are routed again until none are) or "greedy" (boardlib.Router, one net at a
# time, as used until 2026-11-27).
# The vias under each MOSFET's drain pad (thermal_vias). "filled": a grid of 0.3 mm vias (90 under a D2PAK's tab), with solder paste over
# them, which the factory must fill and cap (MacroFab lists "Via in pad: epoxy filled and capped"; JLCPCB does it free
# only on 6 layers and up). "gaps": only where no paste is printed, as TI's assembly engineers advise for open vias;
# on this pad and with MacroFab's 0.5 mm between holes that leaves 8 vias of 0.2 mm, about a fifth of the copper
# in the via walls, so far less heat reaches the back. Owner's decision, entry 28 in ../decisions.md.
VIA_STYLE = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--vias=")), "filled")
ROUTER = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--router=")), "negotiate")
# Routing grids to try, finest last. The 0.05 mm grid takes four times the memory and five times as long as 0.1 mm;
# on this board (2026-11-28) it finished fewer nets than the coarse one, and the machine ran short of memory during it.
GRIDS = tuple(float(g) for g in next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--grids=")), "0.1").split(","))
LIMIT = int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--limit=")), "0"))    # stop routing after this many connections (for timing)
# The gate driver's capacitors whose plane vias go in before the signals (see decouple_first), each with the place
# to try first for the via, in mm from the pad's centre, or None for "the nearest free spot". CVCP's goes below
# its pad: the nearest free spot was above it, in the 1.2 mm lane between two capacitors that PH_C's track needs.
EARLY_PLANE_VIAS = {"CVCP": (0.0, 1.1)}
DIVIDER = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--divider=")), "both")      # experiment: both, upper, none
GREED = float(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--greed=")), "1.0"))
BOARD = HERE / "kicad" / "channel.kicad_pcb"
NETLIST = HERE / "out" / "channel.xml"
MM = pcbnew.FromMM

# ------------------------------------------------------------------ floor plan
# The board grew from 50 to 65 mm tall on 2026-11-27, when the MOSFETs became D2PAKs (decisions.md, 29): two of them
# stacked take 32 mm of a column where two 5 x 6 mm parts took 16.
# 154 mm wide until 2026-11-28. The FPGA (decisions.md, 30) needs a clear ring about 20 mm square for the fan of tracks
# that leaves it; the strip that was free was 17 mm tall. So the board is 10 mm wider and the barrier moved with it.
# 180 by 150 mm since 2026-11-29 (124 on the first try: too crowded for the router): the full-feature blocks (decisions.md, 33) fill a new band under the old board, which ended
# at H0, and a 16 mm strip added left of the isolation gap, which moved right with the logic side. Everything placed above H0 is where it was, except the FPGA's block (an ECP5 now) and the USB block.
W, H = 180.0, 150.0                # board size, mm
H0 = 65.0                          # the old board's bottom edge
BARRIER_X = (159.0, 162.0)         # the isolation gap: no copper on any layer between these (143 to 146 until 2026-11-29)
COLUMN_X = {"A": 27.0, "B": 39.0, "C": 51.0}     # one half-bridge per column
# Each column, from the top edge down (decisions.md, 25 and 29): the motor pad, the current amplifier, the shunt (in the
# motor wire), the low-side MOSFET's ground vias, the low-side MOSFET, the high-side MOSFET, the bus capacitors, and the
# battery supply along the bottom. The power stage is upside down compared with the board before 2026-11-27 (supply at
# the top, motor at the bottom). The reason is the D2PAK's pins: with its tab towards the supply, KiCad can only turn it
# so that its gate pin is on the right, towards the gate driver, if the leads point up. So the supply went to the bottom.
#   Both MOSFETs lie with their leads up and their tab (the drain) down. The high-side MOSFET's source lead (PH_x) then
# sits right under the low-side MOSFET's tab (also PH_x), and front copper joins the two directly.
Y_MOTOR, Y_AMP, Y_SHUNT = 6.5, 11.5, 17.7
# The D2PAK footprint (Infineon's PG-TO263-3 since 2026-11-30, decisions.md 34) keeps the frame of TI's KTT0002A before
# it (footprints.py): the tab's far edge 7.14 mm one way, the lead lands' far ends 16.15 - 7.14 = 9.01 mm the other.
# Turned leads-up: leads from y - 9.01 to y - 4.41, tab from y - 2.26 to y + 7.14. (TI's: leads to y - 8.81, tab
# from y - 0.34.)
# Y_LOW puts the low-side leads just under the shunt's ground vias; Y_HIGH puts the high-side leads 0.6 mm under the
# low-side tab, where the two parts' courtyards just clear each other.
TAB_FAR = footprints.IFX_D2PAK_FAR                               # 7.14
LEAD_FAR = footprints.IFX_D2PAK_SPAN - footprints.IFX_D2PAK_FAR  # 9.01
Y_LOW = 34.0
Y_HIGH = Y_LOW + TAB_FAR + 0.6 + LEAD_FAR
Y_CAP = Y_HIGH + 10.0              # the bus capacitors, just under the high-side tab (which ends at Y_HIGH + 7.14)
# Where the bulk capacitors sit (centres, mm). Each can's footprint keeps 13.3 x 11 mm clear, so none fits between
# half-bridge columns 12 mm apart. Four stack in the strip between the battery pads and column A, from the bottom up;
# two sit right of column C, side by side along the supply band.
# The four at the left moved from x = 14.9 to 14.5 on 2026-11-30: Infineon's D2PAK land (decisions.md, 34) is 10.8 mm wide,
# 2.25 more than TI's, and column A's courtyard then reached 0.29 mm into theirs.
BULK_SPOTS = [(14.5, 59.0), (14.5, 47.9), (14.5, 36.8), (14.5, 25.7), (63.3, 57.6), (78.0, 57.6)]   # the sixth: the owner, 2026-11-28 (decisions.md, 23)
# The FPGA (an ECP5 in a 14 mm ball grid since 2026-11-29), turned half way round: row A, its inputs, faces down towards
# the connectors; column 16, its outputs to the gate driver and converters, faces left; column 1 faces right.
FPGA = (121.0, 72.0)
BGA_TURN = 180
USB_SOCKET = (96.0, H - 3.675)      # the USB-C socket: GCT's drawing puts the board's edge 3.675 mm below the footprint's origin
USB_BRIDGE = (USB_SOCKET[0] - 17.8, USB_SOCKET[1] - 7.725)   # the bridge, as placed relative to the socket on 2026-11-28
DRIVER = (72.0, 34.0)               # level with the gap between the low-side gate pins (y 27) and the high-side ones (y 43)
AMP_STRIP = (57.4, 13.1, 3.0)       # 3.3 V on In2.Cu left of this x and above this y, joined along the top edge above the third figure
PLANES = ["GND", "GND_F", "VBUS", "+3V3", "+5V_F", "+1V1"]   # nets carried by a whole layer (+1V1: an island on the back, bga_copper)
# THE FPGA'S BALL GRID (2026-11-29). Inside the package the board's 0.2 mm clearance leaves no room between balls (0.44 mm
# apart), so a rule area there allows 0.1 mm (written into the rules by write_rules: within JLCPCB's 0.09, PCBWay's 0.1 and
# MacroFab's 0.076 mm, docs/reference/fabricators). Vias there are 0.5 mm with a 0.2 mm hole: PCBWay's 0.15 mm ring.
BGA_ROWS = "ABCDEFGHJKLMNPRT"      # I, O, Q and S are skipped (Lattice FPGA-DS-02053 p99)
BGA_VIA, BGA_DRILL, BGA_TRACK = 0.5, 0.2, 0.15
BGA_REACH = 8.4                    # mm from the package's centre where the escape tracks end (the package is 14 mm across)
BGA_GAP = 0.1                      # clearance inside the rule area
# Past BGA_REACH the escapes fan out: over FAN_LEN they bend away from the package's middle until their ends are FAN_SPREAD
# times as far apart (0.8 mm, from 0.4: the two outer rings' escapes alternate along each edge). At 0.4 mm apart the router,
# which needs 0.4 mm for one track and its gap, reached almost none of them (2026-11-29, 114 connections left).
FAN_LEN, FAN_SPREAD = 4.0, 2.0
WIDE = 0.4                          # mm, for gate drive and power-ish signals
# MOUNTING HOLES (2026-12-06, audit 2.1): centres, mm. Four near the corners, two beside the power stage (left of column A
# and right of column C), where the heat is. Copper on every layer, and every track and via, keeps HOLE_KEEP mm from a
# hole's centre: an M3 screw's head is about 5.5 to 6 mm across (no standard was read: design decision), and the hole is
# not plated, so that the screw joins the frame to nothing.
MOUNT_HOLES = [(5.0, 5.0), (W - 5.0, 5.0), (5.0, H - 5.0), (W - 5.0, H - 5.0), (17.0, 11.0), (64.0, 6.0)]
HOLE_KEEP = 3.6
ENTRY_SPAN = (1.0, 13.0)            # mm: the battery entry's copper reaches at least from x = 1.0 to 13.0 (entry_copper)
FIDUCIALS = [(3.0, 16.0), (W - 3.0, 12.0), (W - 3.0, H - 12.0)]   # alignment marks: three, not in a line
# Where no test point may stand (x0, y0, x1, y1): the power stage and the battery entry (copper at battery voltage), the
# brake resistor's switch, the FPGA's and the gate driver's fans of tracks, the USB block and its lane, the isolation gap.
# (The FPGA's square is 18 mm each way from its middle since the first routed board of 2026-12-06, was 14: the ground test
# point stood at the corner of the old one, at (107.2, 86.0), and with its two vias left room for one track where both
# nFAULT and USB_ABSENT leave the FPGA. The router's log named the spot; neither net was routed.)
NO_TEST_POINT = [(0, 0, 60, 66), (0, 0, 16, 150), (42, 66, 66, 102), (103, 54, 139, 90), (63, 25, 81, 43), (68, 128, 110, 150),
                 (157.5, 0, 163.5, 150), (101.5, 34.5, 126, 46)]
# How far the plane copper on the two inner layers stays back from a via or pin of another net, in mm.
# Every via and through-hole pin passes through both planes, so each one needs a hole in them (an
# "antipad"), this much wider than its own copper all round. KiCad gives a new zone 0.5 mm unless told.
# At 0.5 mm the hole round a header pin (1.7 mm pad) is 2.7 mm across, wider than the 2.54 mm between
# pins, so the holes of J8's twenty pins merged into one slot with no plane under the tracks beside
# them. At the board's own clearance rule, 0.2 mm, the hole is 2.1 mm and 0.44 mm of plane stays
# between pins. The same holds round every via: a 1.0 mm hole in place of 1.6 mm.
# No reference, design decision: none of the three fabricators' pages gives a hole-to-plane distance.
PLANE_GAP = 0.2
# The motor current runs from the low-side tab up to the shunt on the back, in the PH_x island, past the 20 ground vias
# of the low-side source (SOURCE_VIAS). Those vias pass straight through the island and, with the 0.5 mm the fill keeps
# from them, block 4.8 mm of its 7.2 mm. So the island is wider alongside them (BULGE_Y, with sloped ends), by (left,
# right) mm. Each grows to one side only and never into the lane between columns B and C, which VBUS_SENSE needs.
ISLAND_BULGE = {"A": (2.4, 0.0), "B": (2.4, 0.0), "C": (1.2, 1.2)}
BULGE_Y = (Y_SHUNT + 3.9, Y_SHUNT + 7.9)
# Column C has signals on both sides of its island (the lane to B on the left, the gate driver's tracks on the
# right), so it grows 1.2 mm each way rather than 2.4 to one side.
# The vias, mm from the column's centre line: five across, four rows, between the shunt and the low-side source lead.
# 0.4 mm left of centre, away from the gate lead, so the last via on the right is inside the ground area all round.
SOURCE_VIAS = ([-2.0, -1.2, -0.4, 0.4, 1.2], [Y_SHUNT + 4.7 + 0.8 * i for i in range(4)])
# Where the motor current changes layer at the shunt. Its lower pad (phase node) is fed from the back island by
# PH_VIAS; its upper pad (motor) passes the current up to the back again by MOT_VIAS. None sits left of the upper
# pad: the two sense tracks run up there to the amplifier (sense_pairs). (x offsets, y) per row.
PH_VIAS = [([-3.2, -2.4, -1.2, -0.4, 0.4, 1.2, 2.4, 3.2], Y_SHUNT + d) for d in (3.2, 2.4)]
MOT_VIAS = [([-1.2, -0.4, 0.4, 1.2, 2.4, 3.2], Y_SHUNT - d) for d in (2.3, 3.1, 3.9)]
# The back of each column under the MOSFET tabs: heat islands about 9 x 13 mm, as the heat study for decisions.md, 29
# assumed (10 x 12 mm). Between the low-side island and the supply island below it, under the high-side leads, the
# back is left bare for tracks crossing the columns (CORRIDOR).
ISLAND_HALF = 4.6
CORRIDOR = (Y_LOW + TAB_FAR + 0.6, Y_HIGH - 4.0)
SIGNAL = 0.2                        # mm, for everything else


# Copper at battery voltage stays HV_GAP from logic signals (decisions.md, 16a; the owner, 2026-11-28). Until then 0.2 mm.
# HV_NETS: at battery voltage, or riding on it (a high-side gate, the sense wires on the phase node, the charge pump).
# DRIVER_LOCAL: the gate driver's own low-voltage nets, which reach no logic chip, and ground: the rule does not
# apply between these and battery voltage. Everything else counts as logic. Names may hold ? (any one character).
HV_GAP = 0.6
HV_NETS = ["VBUS", "PH_?", "MOT_?", "GH_?", "SNS_?_?", "VCP", "CPH", "CPL", "BUCK_SW", "BUCK_BST",
           "VBUS_SENSE_MID", "SENS_MID_?",       # since 2026-12-06: the middle of each two-resistor divider top, at half the battery voltage
           # since 2026-11-29: the battery entry, the brakes and the 12 V regulator's switching side
           "BATT_?", "ISNS_?", "SW_VS", "SW_CSP", "SW_ISCP", "SW_GATE", "SW_PU", "SW_BST", "SW_SLEW", "REV_GATE", "BTN_HI", "BTN_LO",
           "CHOP_D", "BRAKE_LO", "BK12_SW", "BK12_BST", "BK12_RA", "OV_MID"]   # (not SW_EN, SW_INP, SW_IWRN, SW_TMR: under 5 V)
DRIVER_LOCAL = ["GND", "GND_F", "GL_?", "VGLS", "DVDD", "BUCK_VCC", "BUCK_RCL", "BUCK_RT", "unconnected-*",
                # since 2026-11-29: 12 V gate drive and the 12 V regulator's own pins, which reach no logic chip
                "CHOP_G", "CHOP_OUT", "BRAKE_G", "BK12_RON", "BK12_FB"]


def is_hv(net):
    return any(fnmatch.fnmatchcase(net, pattern) for pattern in HV_NETS)


def write_rules():
    """kicad/channel.kicad_dru: the same rule for KiCad's rule check, which reads this file by its name."""
    def any_of(side, names):
        return "(" + " || ".join(f"{side}.NetName == '{n}'" for n in names) + ")"
    (HERE / "kicad" / "channel.kicad_dru").write_text(
        "(version 1)\n"
        "# Written by layout.py (HV_NETS, DRIVER_LOCAL). decisions.md, 16a: copper at battery voltage stays 0.6 mm from logic\n"
        "# signals. \"Logic\" is every net that is not at battery voltage, not ground, and not one of the gate driver's own\n"
        "# low-voltage nets (which reach no logic chip). Two pads of one part are left out: the part's own pin spacing wins.\n"
        "(rule \"battery voltage to logic\"\n"
        f"  (condition \"{any_of('A', HV_NETS)} && !{any_of('B', HV_NETS + DRIVER_LOCAL)} && !(A.Type == 'Pad' && B.Type == 'Pad')\")\n"
        f"  (constraint clearance (min {HV_GAP}mm)))\n"
        "# Inside the FPGA's ball grid (the rule area named BGA, drawn by layout.py), 0.1 mm: decisions.md, 33.\n"
        "(rule \"FPGA ball grid\"\n"
        "  (condition \"A.intersectsArea('BGA') && B.intersectsArea('BGA')\")\n"
        f"  (constraint clearance (min {BGA_GAP}mm)))\n")


def is_wide(net):
    """Nets where current flows in the track itself. The driver's connections to PH_ only sense a voltage."""
    return net.startswith(("GH_", "GL_", "VGLS", "VCP", "CP", "BUCK_SW", "BUCK_L")) or net in SUPPLY_TRACKS


# Supplies that have no plane and so travel in a track, since the USB block (2026-11-28). 0.4 mm of 35 um copper is
# about 1.2 milliohm per mm: +3V3_USB's 60 mm from the bottom edge to the switch-over is 0.07 ohm, 7 mV at 100 mA.
SUPPLY_TRACKS = ("USB_VBUS", "+5V_USB", "+3V3_FT", "+12V", "+5V_BUCK", "+5V", "SENS_RAW", "+V_SENS", "+2V5", "+2V5_AUX", "BRIDGE_EXC",   # since 2026-11-29 the new rails too
                 # since 2026-12-06 (audit 2.5): where the core supply leaves its copper area it was a 0.2 mm track
                 "+1V1", "+3V3_ADC")
# The nets every hardware stop runs on. They are routed BEFORE the other logic nets (route_negotiated), so that if the
# router runs out of time or room, what is left unconnected is not one of these. On 2026-11-30 the 128 connections
# left over included the switch commands, the watchdog, the stop line and the trip (audit 2.6).
SAFETY_NETS = ["INH_?", "INL_?", "DRV_INH_?", "DRV_INL_?", "EN", "EN_*", "FPGA_EN", "FW_OK", "RUN", "RUN_*", "WDT_*", "LOGIC_*", "LL_RC",
               "TRIP", "TRIP_*", "OC", "OC_*", "OV_*", "USB_ABSENT", "USB_SENSE", "POWER_HOLD", "HOLD_OUT", "ON_REQ", "SW_EN", "SW_INP",
               "nFAULT", "CURR_?", "CHOP_*", "PWR_FLT_?"]


# KiCad's footprint reader, found once and kept. Looking it up afresh for every part sometimes
# hands back an object Python cannot use.
READER = pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXP)


def load_footprint(library_path, name):
    return READER.FootprintLoad(library_path, name)


def mm(v):
    return pcbnew.ToMM(v)


def read_netlist():
    root = ET.parse(NETLIST).getroot()
    parts = {}
    for c in root.iter("comp"):
        parts[c.get("ref")] = {"value": c.findtext("value"), "footprint": c.findtext("footprint"), "pads": {},
                               "path": "/" + c.findtext("tstamps").split()[0]}
    for n in root.iter("net"):
        for node in n.iter("node"):
            if node.get("ref") in parts:
                parts[node.get("ref")]["pads"][node.get("pin")] = n.get("name").lstrip("/")
    return parts


class Layout:
    def __init__(self):
        self.parts = read_netlist()
        self.notes = {ref: (group, note, value) for group, ref, _, value, _, _, _, note in circuit.PARTS}
        self.board = pcbnew.NewBoard(str(BOARD))
        self.board.SetCopperLayerCount(4)
        settings = self.board.GetDesignSettings()
        settings.m_TrackMinWidth, settings.m_ViasMinSize, settings.m_MinThroughDrill = MM(0.15), MM(0.4), MM(0.2)
        settings.m_HoleToHoleMin, settings.m_CopperEdgeClearance = MM(0.5), MM(0.3)
        # Copper keeps 0.25 mm from every drilled hole, as kicad/channel.kicad_pro says. Not set here until 2026-11-28:
        # a new board in memory has 0, and the copper areas were poured right up to the USB socket's two locating
        # holes, the first holes on this board with no copper ring of their own.
        settings.m_HoleClearance = MM(0.25)
        default = settings.m_NetSettings.GetDefaultNetclass()
        default.SetClearance(MM(0.2)); default.SetTrackWidth(MM(SIGNAL)); default.SetViaDiameter(MM(0.6)); default.SetViaDrill(MM(0.3))
        pcbnew.KIID.SeedGenerator(7)       # every new item gets the same id on every run, so the board file is repeatable
        edge = pcbnew.PCB_SHAPE(self.board)
        edge.SetShape(pcbnew.SHAPE_T_RECT); edge.SetStart(boardlib.pt(0, 0)); edge.SetEnd(boardlib.pt(W, H))
        edge.SetLayer(pcbnew.Edge_Cuts); edge.SetWidth(MM(0.1))
        self.board.Add(edge)
        self.placed = {}
        self.fan = {}          # (ref, pad) -> breakout point of a fine-pitch pad
        self.off_plane = []    # pads of plane nets that sit where their plane is not
        self.failed = []       # connections to try again once everything else is in
        self.joined = set()    # chip pins already joined to the big pad under their chip
        self.beside = {}       # (chip, pin) -> the capacitor placed right outside that pin by put_beside
        self.problems = []
        self.leads = []        # (net, line) of every track laid outward from a pin before routing: fan-outs, and lead-outs in retry
        self.hidden = []       # parts whose printed name found no free place and is not printed
        self.bga_vias = {}     # net -> [((row, column) of the gap, (x, y))] of the FPGA's supply vias (bga_fan_out)

    # ---------------------------------------------------------- placing
    def ref_of(self, group, note):
        found = [r for r, (g, n, _) in self.notes.items() if g == group and n == note]
        if len(found) != 1:
            raise KeyError(f"{len(found)} parts in {group} with note {note!r}")
        return found[0]

    def put(self, ref, x, y, angle=0):
        p = self.parts[ref]
        library, name = p["footprint"].split(":")
        fp = add_footprint(self.board, library, name, ref, p["value"], x, y, angle, nets=p["pads"], path=p["path"],
                           sheet_name="/", sheet_file="channel.kicad_sch", loader=load_footprint,
                           **({"library_dir": str(HERE)} if library == "channel" else {}))    # our own footprints: channel.pretty/, from footprints.py
        fp.SetExcludedFromBOM(False)        # the schematic lists every part, wire pads included
        self.placed[ref] = fp
        return fp

    def pad(self, ref, number):
        return next(p for p in self.placed[ref].Pads() if p.GetNumber() == number)

    def pad_xy(self, ref, number):
        return boardlib.xy(self.pad(ref, number).GetPosition())

    def put_with(self, ref, x, y, net, where, angles):
        """Place a part, choosing among `angles` the one that puts its `net` pad on the wanted side ('top', 'left', ...)."""
        fp = self.put(ref, x, y, angles[0])
        if not any(p.GetNetname() == net and p.GetNumber() for p in fp.Pads()):
            return fp                                        # no pad on that net: leave it as first placed
        best = None
        for angle in angles:
            fp.SetOrientationDegrees(angle)
            px, py = max((boardlib.xy(p.GetPosition()) for p in fp.Pads() if p.GetNetname() == net and p.GetNumber()),
                         key=lambda q: {"top": -q[1], "bottom": q[1], "left": -q[0], "right": q[0]}[where])
            score = {"top": -py, "bottom": py, "left": -px, "right": px}[where]
            if best is None or score > best[0]:
                best = (score, angle)
        fp.SetOrientationDegrees(best[1])
        return fp

    def put_beside(self, cap, chip, pin, margin=0.15, rank=0):
        """Place a two-pad capacitor right outside a chip's row of pads, to be that pin's own capacitor.

        The capacitor lies along the chip's edge. Its pad on the pin's net sits directly opposite the pin, as close
        as the two parts' courtyards allow (a courtyard is the outline a part needs kept free so the assembly
        machine can place it) plus `margin`. Its other pad points towards the nearer corner of the chip, where
        fewer tracks have to pass. fan_out then joins pin and pad with one short straight track and leads the
        neighbouring pins' tracks around the capacitor (see plan_around).
        rank (2026-12-06): 0 for the pin's own capacitor; 1, 2, ... for a further one on the same pin, which stands
        behind those before it, further out from the chip, and is joined by the router like any other part.
        """
        pad = self.pad(chip, pin)
        net = pad.GetNetname()
        (px, py), (cx, cy) = boardlib.xy(pad.GetPosition()), boardlib.xy(self.placed[chip].GetPosition())
        sideways = abs(px - cx) > abs(py - cy)               # True: the pin is on the chip's left or right edge
        angles = (90, 270) if sideways else (0, 180)
        fp = self.put(cap, px, py, angles[0])
        for f in (self.placed[chip], fp):
            f.BuildCourtyardCaches()
        chip_box, cap_box = (f.GetCourtyard(pcbnew.F_CrtYd).BBox() for f in (self.placed[chip], fp))
        if sideways:
            edge = mm(chip_box.GetRight()) if px > cx else mm(chip_box.GetLeft())
            target = (edge + math.copysign(mm(cap_box.GetWidth()) / 2 + margin, px - cx), py)
        else:
            edge = mm(chip_box.GetBottom()) if py > cy else mm(chip_box.GetTop())
            target = (px, edge + math.copysign(mm(cap_box.GetHeight()) / 2 + margin, py - cy))
        best = None
        for angle in angles:                                 # which way round puts the other pad further from the chip's middle?
            fp.SetOrientationDegrees(angle)
            mine = next(p for p in fp.Pads() if p.GetNetname() == net)
            other = next(p for p in fp.Pads() if p.GetNetname() != net)
            (mx, my), (qx, qy), (fx, fy) = (boardlib.xy(v.GetPosition()) for v in (mine, other, fp))
            where = (fx + target[0] - mx, fy + target[1] - my)       # the part's position that puts `mine` on the target
            score = abs(qy - my + target[1] - cy) if sideways else abs(qx - mx + target[0] - cx)
            if best is None or score > best[0]:
                best = (score, angle, where)
        fp.SetOrientationDegrees(best[1])
        bx, by = best[2]
        if rank:                                             # behind the capacitors already there: further out by their depth
            fp.BuildCourtyardCaches()
            box = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
            first = self.placed[self.beside[(chip, pin)]]
            first.BuildCourtyardCaches()
            fbox = first.GetCourtyard(pcbnew.F_CrtYd).BBox()
            if sideways:
                out = (mm(fbox.GetWidth()) + mm(box.GetWidth())) / 2 + 0.1 + (rank - 1) * (mm(box.GetWidth()) + 0.1)
                bx += math.copysign(out, px - cx)
            else:
                out = (mm(fbox.GetHeight()) + mm(box.GetHeight())) / 2 + 0.1 + (rank - 1) * (mm(box.GetHeight()) + 0.1)
                by += math.copysign(out, py - cy)
        fp.SetPosition(boardlib.pt(bx, by))
        if not rank:
            self.beside[(chip, pin)] = cap
        return fp

    def place_all(self):
        refs = {(g, n): r for r, (g, n, _) in self.notes.items()}
        # --- power stage
        # The battery's two wire pads: since 2026-11-29 at the bottom of the new band, beside the battery entry (place_new).
        bulk = [r for r, (g, n, _) in self.notes.items() if n.startswith("bulk capacitor")]
        for r, (bx, by) in zip(bulk, BULK_SPOTS, strict=True):
            self.put_with(r, bx, by, "VBUS", "left", (0, 180))
        for p, x in COLUMN_X.items():
            caps = [r for r, (g, n, _) in self.notes.items() if n == f"close to half-bridge {p}"]
            for i, r in enumerate(caps):
                self.put_with(r, x - 2.6 + 5.2 * i, Y_CAP, "GND", "bottom", (90, 270))
            # tab (drain) down, leads up: the gate pin is then on the right (see Y_MOTOR)
            self.put_with(refs["power", f"high side {p}"], x, Y_HIGH, "VBUS", "bottom", (90, 270))
            self.put_with(refs["power", f"low side {p}"], x, Y_LOW, f"PH_{p}", "bottom", (90, 270))
            self.put_with(refs["power", f"shunt {p}"], x, Y_SHUNT, f"PH_{p}", "bottom", (90, 270))
            self.put(refs["power", f"MOTOR {p}"], x, Y_MOTOR)
            # The right way up: its two inputs (pins 2 and 3) face left, where the sense pair comes up, with IN+ above
            # IN-, so the pair reaches them without crossing (see sense_pairs); its output (pin 8) faces right, towards
            # the converters. Upside down until 2026-11-27, when the amplifiers were below the shunts.
            amp = refs["sense", f"current amplifier {p}"]
            self.put(amp, x, Y_AMP, 0)
            self.put_beside(refs["sense", f"amplifier decoupling {p}"], amp, "5")
        # --- gate driver: pins 1 to 12 (gates, charge pump, supply) face the power stage
        dx, dy = DRIVER
        self.put(refs["driver", "gate driver, current amplifiers, regulator"], dx, dy, 0)
        # CVM1 (the driver's 100n supply capacitor) stood in the column at x = -12.5 with the others until the shunts'
        # sense tracks were added on 2026-11-25. There, wide gate tracks crossed under its ground pad on the back and
        # tracks fenced it in on the front, so the pad could get no via. It now stands up and to the right, in room
        # that is free on both faces. The cost: its copper path to the VM pin grew from 11.8 to 17.7 mm (it was
        # already over the 4 mm limit and is still on the recorded list); its ground via came in from 2.9 to 0.8 mm.
        spots = {  # note -> (x, y, angle), relative to the driver. Far enough out to clear the fan of tracks around it.
            "CVGLS": (-12.5, -7.0, 0), "CSW, charge pump": (-12.5, -4.6, 0), "CVM1": (-8.5, -9.5, 0), "CVCP": (-12.5, 0.2, 0),
            "CVM2": (-13.5, -11.5, 0), "CDVDD": (-2.5, -13.5, 90), "CVCC": (2.5, -13.5, 90),
            # (the regulator's other parts are gone since 2026-11-29: it is shut down, circuit.py)
            "CIN": (-1.0, -19.5, 0), "pull-up, open-drain output": (15.0, 0.0, 0),
            "pull-up, the driver's data output is open-drain": (15.0, -2.5, 0), "pull-down: off unless told otherwise": (15.0, -5.0, 0),
        }
        for note, (ox, oy, angle) in spots.items():
            if ox == 15.0:        # the column to the right of the driver: 3.3 V pad on the far side, away from the fan of tracks
                self.put_with(refs["driver", note], dx + ox, dy + oy, "+3V3" if "+3V3" in self.parts[refs["driver", note]]["pads"].values() else "GND", "right", (0, 180))
            else:
                self.put(refs["driver", note], dx + ox, dy + oy, angle)
        # Pin 26 (net +3V3 in circuit.py) has its own capacitor. It sits right outside the pin instead of out in a
        # corner beyond the fan of tracks, so the path from pin to capacitor is under 2 mm rather than 6 mm and more.
        self.put_beside(refs["driver", "CVREF"], refs["driver", "gate driver, current amplifiers, regulator"], "26")
        # --- sensing: one row of ten parts per phase, then the rest in a block below
        sense = [r for r, (g, n, _) in self.notes.items() if g == "sense"]
        # The board thermistor sits between two half-bridges, just above the low-side MOSFETs' outlines: the D2PAKs'
        # bodies leave 1.8 mm between columns, too little for a part's courtyard beside them.
        # (the bus divider is four parts in the lane since 2026-12-06: its upper resistor is two in series, circuit.py)
        special = {"beside the MOSFETs": (33.0, Y_LOW - 11.0, 90),
                   "bus voltage divider, upper": (45.0, 19.0, 0), "bus voltage divider, lower": (45.0, 22.1, 0),
                   "bus voltage filter": (45.0, 23.65, 0)}      # 1.55 mm apart: four parts between column C's sense pair (above y = 18.5) and the MOSFETs' leads (y = 25)
        flow = [r for r in sense if self.notes[r][1] not in special and not self.notes[r][1].startswith(("current amplifier", "amplifier decoupling"))]
        x0, y0 = 102.0, 4.5
        # Per phase, two rows of five. In each row the switch (U) has its decoupling capacitor right beside it.
        # The parts that have one pad on ground and stand between two pads of the same signal are upright, ground
        # pad at the bottom. Lying flat, the signal's track looped round the ground pad and fenced it in.
        offsets = [(0.0, 2.9, 8.6, 4.8, 12.2), (0.0, 2.9, 6.0, 10.4, 14.0)]
        upright = {1, 3, 6}        # the 1 nF, the 15 nF and the divider's lower resistor
        for i, r in enumerate(flow[:30]):
            phase, j = divmod(i, 10)
            x, y = x0 + offsets[j // 5][j % 5], y0 + phase * 8.4 + (j // 5) * 4.2
            if self.notes[r][1].startswith("phase voltage divider") and (DIVIDER == "both" or self.notes[r][1].endswith(DIVIDER)):
                # Both resistors of the divider sit beside the motor pad instead, upright, side by side, joined at the
                # bottom. The motor wire swings between ground and the battery 20,000 times a second; here its track
                # is a few millimetres long, and only the divided-down voltage (under 5 V) crosses the board. Their
                # places in the row are left empty so the rest of the row does not move.
                # Three since 2026-12-06 (the upper resistor is two in series): the first upper resistor nearest the
                # motor pad, the second beside it, joined along the top; the lower one under the second.
                px, ph = COLUMN_X["ABC"[phase]], "ABC"[phase]
                if self.notes[r][1].endswith("upper"):
                    self.put_with(r, px + 5.2, Y_MOTOR - 1.6, f"MOT_{ph}", "bottom", (90, 270))
                    self.put_with(refs["sense2", f"phase voltage divider {ph}, upper 2"], px + 6.9, Y_MOTOR - 1.6, f"SENS_{ph}", "bottom", (90, 270))
                else:
                    self.put_with(r, px + 6.9, Y_MOTOR + 1.6, f"SENS_{ph}", "top", (90, 270))
            elif j in upright:
                self.put_with(r, x, y, "GND", "bottom", (90, 270))
            else:
                self.put(r, x, y, 0)
        rest = flow[30:]
        own = ("DECAP capacitor", "AVDD capacitor", "DVDD capacitor")
        small = [r for r in rest if self.parts[r]["footprint"].split(":")[1].startswith(("R_", "C_")) and not self.notes[r][1].startswith(own)]
        chips = [r for r in rest if "QFN-16" in self.parts[r]["footprint"]]           # the two converters (WQFN-16)
        headers = [r for r in rest if self.parts[r]["footprint"].split(":")[1].startswith("PinHeader")]
        for i, r in enumerate(small):                       # upright, with the ground or supply pad on top, away from the converters
            if r is None:
                continue
            nets = set(self.parts[r]["pads"].values())
            self.put_with(r, x0 + i * 3.0, 31.0, "GND" if "GND" in nets else "+3V3", "top", (90, 270))
        for i, r in enumerate(chips):
            # Each converter's supply pins are at its bottom-right corner. Its three capacitors sit just past the ends
            # of those pins' fan-out tracks, so the path from capacitor to pin is about 3 mm.
            cx, cy = 107.0 + i * 13.0, 39.5
            self.put(r, cx, cy, 0)
            self.put_with(refs["sense", f"AVDD capacitor, converter {i + 1}"], cx + 0.6, cy + 5.1, "+3V3_ADC", "top", (90, 270))
            self.put_with(refs["sense", f"DECAP capacitor, converter {i + 1}"], cx + 2.5, cy + 5.1, f"ADC{i + 1}_DECAP", "top", (90, 270))
            self.put_with(refs["sense", f"DVDD capacitor, converter {i + 1}"], cx + 5.1, cy + 0.6, "+3V3", "left", (0, 180))
        for i, r in enumerate(headers):
            self.put(r, 94.0, 35.0 + i * 6.6, 0)
        for note, (sx, sy, angle) in special.items():
            self.put(refs["sense", note], sx, sy, angle)
        self.put(refs["sense2", "bus voltage divider, upper 2"], 45.0, 20.55, 0)
        # the converters' reference filter (2026-12-06): between the two converters, level with their AVDD capacitors
        self.put_with(refs["sense2", "converter reference filter"], 113.6, 44.6, "+3V3_ADC", "top", (90, 270))
        # the battery current monitor's 1 nF: AT the converter, as circuit.py says. Until 2026-12-06 it was packed with
        # the battery entry's parts, 90 mm away (audit 2.4).
        self.put_with(refs["entry", "current monitor, at the converter"], 102.2, 41.0, "IMON", "top", (90, 270))
        # THE TRIP GATES (2026-12-06): three, in a column between the FPGA's side of the board and the gate driver, each
        # with its capacitor just above its supply pin, as the enable gates below.
        for i, ph in enumerate("ABC"):
            self.put(refs["tripgate", f"trip gates {ph}"], 96.5, 33.0 + 5.6 * i, 0)
            self.put(refs["tripgate", f"trip gates {ph} decoupling"], 97.5, 30.3 + 5.6 * i, 0)
        # --- the FPGA and what serves it: since 2026-11-29 an ECP5 (place_fpga), and the full-feature blocks (place_new)
        self.place_fpga(refs)
        # the enable gates under the row of pull-downs; watchdog and delay in a column below them, between the sixth bulk
        # capacitor and the regulator (each gate chip's capacitor lies just above its supply pin, pin 8 at the top right)
        at = {
            "enable gates 2": (82.0, 46.1, 0), "enable gates 2 decoupling": (83.0, 43.4, 0),
            "enable gates 1": (88.2, 46.1, 0), "enable gates 1 decoupling": (89.2, 43.4, 0),
            "watchdog": (90.0, 52.2, 0), "watchdog time, resistor": (86.5, 52.2, 90), "watchdog decoupling": (93.5, 52.2, 90),
            "watchdog time, capacitor": (90.0, 55.0, 0),
            "logic-lost delay, Schmitt inverter": (90.0, 58.4, 0), "logic-lost delay, resistor": (86.5, 58.4, 90),
            "Schmitt inverter decoupling": (93.5, 58.4, 90), "logic-lost delay, capacitor": (90.0, 61.4, 0),
            # the expansion header along the top edge, where the old FPGA was; its sixteen series resistors in a row under it
            "expansion header": (134.0, 6.5, 90),
        }
        for key, (x, y, angle) in at.items():
            self.put(key if key in self.parts else refs["fpga", key], x, y, angle)
        for i in range(16):
            self.put(refs["fpga", f"expansion pin {i}, series"], 121.5 + 1.65 * i, 11.6, 90)
        self.place_usb(refs)
        self.place_new(refs)
        # pull-downs on the six switch commands and the enable request: a row between the gate driver and the FPGA
        # (not the JTAG clock's pull-down, which is placed with the configuration resistors by place_fpga. Until 2026-12-06 it
        # was in this list too and so was put on the board twice: the "two parts named R33" of STATUS.md.)
        downs = [r for r, (g, n, _) in self.notes.items() if g == "fpga" and n.startswith("pull-down: ") and "JTAG" not in n]
        for i, r in enumerate(downs):
            self.put_with(r, 80.0 + 1.9 * i, 41.0, "GND", "bottom", (90, 270))
        ups = [r for r, (g, n, _) in self.notes.items() if g == "fpga" and n.endswith("not selected while the FPGA is not driving")]
        for i, r in enumerate(ups):
            self.put_with(r, 98.0 + 1.9 * i, 47.6, "+3V3", "top", (90, 270))
        # --- isolation: one isolator astride the gap, with the three resistors into the FPGA beside it
        centre = sum(BARRIER_X) / 2
        iso = refs["isolation", "the isolator"]
        self.put_with(iso, centre, 50.0, "+3V3", "left", (0, 180))
        self.put_with(refs["isolation", "decoupling, power side"], centre - 4.7, 57.0, "+3V3", "right", (0, 180))
        self.put_with(refs["isolation", "decoupling, logic side"], centre + 4.7, 57.0, "+5V_F", "left", (0, 180))
        series = [r for r, (g, n, _) in self.notes.items() if n.startswith("into the FPGA: ")]
        for i, r in enumerate(series):
            self.put(r, 132.0 + 1.9 * i, 46.5, 90)
        # --- the logic side: the two CAN connectors at the right-hand edge, the CAN driver between them and the isolator
        # (2026-12-06: the connectors are JST GH, standing on their sides like the tip connector, below the corner's
        # mounting hole; the protection parts in a column between them and the isolation gap.)
        edge = W - 3.5
        self.put(refs["logic", "CAN connector 1"], W - 8.5, 16.0, 90)
        self.put(refs["logic", "CAN connector 2"], W - 8.5, 28.5, 90)
        self.put(refs["logic", "logic supply surge diode"], 165.6, 6.5, 90)
        self.put(refs["logic", "stop line series resistor"], 165.5, 31.0, 0)
        self.put(refs["logic", "stop line clamp"], 165.5, 34.6, 0)
        self.put(refs["logic", "CAN driver"], edge - 5.9, 42.0, 90)
        # the CAN driver lies on its side: its VCC pin (3) is in the bottom row, its VIO pin (5) in the top row
        self.put_with(refs["logic", "CAN driver decoupling, VCC"], edge - 5.3, 47.2, "+5V_F", "left", (0, 180))
        self.put_with(refs["logic", "CAN driver decoupling, VIO"], edge - 4.0, 37.0, "+5V_F", "left", (0, 180))
        self.put_with(refs["logic", "logic side bulk capacitor"], 165.5, 13.0, "+5V_F", "top", (90, 270))
        self.put_with(refs["logic", "pull-down: stop if the cable is missing"], 165.5, 27.6, "GND_F", "right", (0, 180))
        self.put(refs["logic", "end-of-bus resistor"], edge - 4.5, 60.5, 0)
        self.put(refs["logic", "jumper: fit on the last channel only"], edge, 54.5, 0)
        self.place_mechanical(refs)
        missing = set(self.parts) - set(self.placed)
        if missing:
            raise RuntimeError(f"not placed: {sorted(missing)}")

    def courtyard(self, ref):
        """(width, height) of a placed part's courtyard, mm."""
        fp = self.placed[ref]
        fp.BuildCourtyardCaches()
        box = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        return mm(box.GetWidth()), mm(box.GetHeight())

    def pack(self, refs, x0, y0, x1, gap=0.8, angle=0, upright=False):
        """Place parts left to right in rows inside x0..x1 from y0 down, each beside the last by its courtyard, the
        order kept (circuit.py lists each chip before its own capacitors and resistors, so they land beside it). For the
        many small parts of the full-feature blocks (2026-11-29), whose exact places matter less than the board's room.
        Returns the y under the last row."""
        x, y, row = x0, y0, 0.0
        for ref in refs:
            two_pads = len([q for q in self.parts[ref]["pads"] if q]) <= 2
            fp = self.put(ref, 0, 0, 90 if upright and two_pads else angle)   # upright: two-pad parts stand, so more fit in a row
            w, h = self.courtyard(ref)
            if x + w > x1 and x > x0:
                x, y, row = x0, y + row + gap, 0.0
            fp.BuildCourtyardCaches()
            box = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
            ox, oy = mm(box.GetX()), mm(box.GetY())         # the courtyard's corner relative to the part's origin (at 0, 0)
            fp.SetPosition(boardlib.pt(x - ox, y - oy))
            x, row = x + w + gap, max(row, h)
        return y + row

    def chips_first(self, refs):
        """The same parts, re-ordered for pack(): every part with more than two pads, each with the "decoupling" parts that
        follow it in circuit.py, then everything else. Rows of chips and rows of small parts then pack tighter."""
        chips, rest, last = [], [], None
        for ref in refs:
            if len([q for q in self.parts[ref]["pads"] if q]) > 2:
                chips.append(ref)
                last = ref
            elif last and "decoupling" in self.notes[ref][1]:
                chips.append(ref)
            else:
                rest.append(ref)
        return chips + rest

    def group(self, group, exclude=()):
        """Every part of a circuit group not yet placed, in circuit.py's order, less any whose note is in `exclude`."""
        return [r for r, (g, n, _) in self.notes.items() if g == group and r not in self.placed and n not in exclude]

    def place_fpga(self, refs):
        """The ECP5 (2026-11-29). Its decoupling capacitors stand in four groups at the package's corners, where fewest
        tracks leave it; Lattice draws them under the package, which one-sided assembly does not allow (recorded with the
        other capacitors further than 4 mm from their pin). The flash and the configuration resistors are above it, by
        the configuration balls (rows N to T, at the top as turned); the oscillator below it, by its ball A7."""
        fx, fy = FPGA
        fpga = refs["fpga", "the FPGA"]
        self.put(fpga, fx, fy, BGA_TURN)
        caps = [r for r, (g, n, _) in self.notes.items() if g == "fpga" and n.startswith(("FPGA ball", "FPGA core", "FPGA bank", "FPGA VCCAUX"))]
        core = [r for r in caps if "(VCC)" in self.notes[r][1] or self.notes[r][1].startswith("FPGA core")]
        aux = [r for r in caps if "VCCAUX" in self.notes[r][1]] + [refs["fpga", "ferrite bead, FPGA VCCAUX"]]
        io = [r for r in caps if r not in core and r not in aux]
        # Clear of the escapes' fans, which end about 12.4 mm out from the middle (bga_fan_out): in the corners beyond them.
        self.pack(core, fx - 19.5, fy + 13.5, fx - 12.5)          # bottom left: the core, beside the 1.1 V copper (bga_copper)
        self.pack(aux, fx + 13.5, fy + 13.5, fx + 20.0)           # bottom right
        self.pack(io[:10], fx - 24.0, fy - 16.0, fx - 13.5)       # top left and top right: the I/O banks
        self.pack(io[10:], fx + 13.5, fy - 16.0, fx + 20.0)
        # above: the flash, then its resistors and the configuration and JTAG resistors in rows
        self.put(refs["fpga", "configuration flash"], fx, fy - 17.0, 0)
        self.put(refs["fpga", "flash decoupling"], fx + 6.8, fy - 17.0, 90)
        config = [r for r, (g, n, _) in self.notes.items() if g == "fpga" and (n.startswith(("pull-up: ", "pull-down: JTAG", "series resistor, flash"))
                  and not n.endswith("while the FPGA is not driving"))]
        # in two rows left of the flash and one short row right of it: above them are the converters' capacitors, to the
        # right the isolator's resistors, and below them the ends of the escapes' fans (about 12.4 mm from the middle)
        self.pack(config[:12], fx - 20.0, fy - 25.0, fx - 3.8, angle=90)
        self.pack(config[12:], fx + 7.5, fy - 22.0, fx + 12.5, angle=90)
        # below: the oscillator and its supply filter, under ball A7
        ox = fx + 1.2
        self.put(refs["fpga", "12 MHz oscillator"], ox, fy + 14.5, 0)
        self.pack([refs["fpga", n] for n in ("ferrite bead, FPGA oscillator", "oscillator decoupling", "oscillator decoupling, 1u")], ox + 2.5, fy + 13.5, ox + 9.0, angle=90)
        # status lights: right of the package, by the balls that drive them (column 1, as turned)
        for i, name in enumerate(("RUN", "FAULT", "LINK")):
            self.put_with(refs["fpga", f"status light {name}, resistor"], fx + 15.5 + 1.6 * i, fy - 1.0, "+3V3", "top", (90, 270))
            self.put_with(refs["fpga", f"status light {name}"], fx + 15.5 + 1.6 * i, fy + 2.2, f"LED_{name}", "bottom", (90, 270))

    def place_new(self, refs):
        """The full-feature blocks (2026-11-29), in the band under the old board (y from H0 down). From the left: the battery
        entry; the brake resistor's switch and the holding brake; the 12 V and 5 V regulators; the 3.3, 1.1 and 2.5 V ones
        beside the FPGA; under the FPGA the sensors' chips; along the bottom the connectors. The trip comparators go where
        the old FPGA was, near the current readings. The big parts are placed one by one; the small ones are packed."""
        r = lambda group, note: refs[group, note]
        # ---- the battery entry: a column at the left, top to bottom the switch MOSFET (its source lead up into the battery
        # strip of the old board), the shunt, the fuse, then the battery's + pad; the reverse MOSFET and the - pad beside it
        self.put_with(r("entry", "battery switch"), 9.0, H0 + 14.0, "VBUS", "top", (90, 270))
        self.put_with(r("entry", "battery current shunt"), 9.0, H0 + 27.0, "BATT_S", "top", (90, 270))
        self.put_with(r("entry", "battery fuse"), 9.0, H0 + 39.5, "BATT_F", "top", (90, 270))
        self.put(r("power", "BUS +"), 9.0, H0 + 52.0)
        self.put_with(r("entry", "reverse-battery MOSFET"), 30.0, H0 + 40.0, "GND", "top", (90, 270))
        self.put(r("power", "BUS -"), 30.0, H0 + 52.0)
        self.put(r("entry", "input surge diode"), 19.5, H0 + 27.0, 90)
        # The switch controller stands on its own, its sense pins (17 to 20, turned to face left) towards the shunt, with
        # room round it for the short tracks that lead its 0.5 mm pins out (fan_out): packed among its resistors, two of
        # those tracks ran into a resistor's pad (2026-11-29).
        self.put(r("entry", "battery switch controller"), 20.0, H0 + 35.0, 180)
        # THE CONTROLLER'S OWN PARTS STAND ROUND IT (2026-12-06, audit 2.4). Until then they were packed with the rest of
        # the battery entry's small parts, 25 to 30 mm up the board, and the 30 mV sense signal went there and back.
        #   - the three on the sense wires (RSET, RISCP, the ISCP filter) in a column between the shunt and the controller's
        #     sense pins, which face left;
        #   - the rest in two rows right of the surge diode, above the reverse-battery MOSFET, within about 20 mm.
        #   - first in that column the boost capacitor, which joins the controller's BST and SRC pins (12 and 13, at its top
        #     left), its BST pad down, just above those pins' level; controller_links lays the two tracks and gives its
        #     SRC end a via to the supply plane. (put_beside refuses here: the pins are 0.5 mm apart.)
        self.put_with(r("entry", "CBST, gate drive"), 15.2, H0 + 31.2, "SW_BST", "bottom", (90, 270))
        for i, note in enumerate(("RSET, shunt to CS+", "RISCP: instant trip at 120 A", "ISCP filter")):
            self.put(r("entry", note), 15.2, H0 + 36.4 + 3.8 * i, 90)
        #   - its supply capacitor and its supply filter right under it, between the fuse and the reverse-battery MOSFET,
        #     within about 8 mm;
        self.put_with(r("entry", "switch controller VS capacitor"), 18.4, H0 + 42.9, "SW_VS", "top", (90, 270))
        self.put_with(r("entry", "switch controller VS filter"), 17.4, H0 + 47.2, "SW_VS", "top", (90, 270))
        own = ("gentle start, gate capacitor", "pull-up: PWR_FLT_I", "pull-up: PWR_FLT_T", "into EN/UVLO", "into INP",
               "RIWRN: timed trip at 75 A", "CTMR: 1 ms before a timed trip", "RIMON: 2.4 V at 60 A",
               "gentle start, gate resistor", "gentle start, damping resistor")
        self.pack([r("entry", n) for n in own], 24.5, H0 + 16.5, 41.4, upright=True)     # (ends 5 mm above the reverse MOSFET's leads: its ground vias go there, source_field)
        self.pack(self.group("entry", exclude=("power button connector",)), 16.5, H0 + 3.0, 40.0, upright=True)
        self.put(r("entry", "power button connector"), 43.0, H - 7.0, 0)
        # ---- the brake resistor's switch: two MOSFETs, the resistor's two pads, the gate driver; then the holding brake
        self.put_with(r("chopper", "chopper MOSFET"), 49.0, H0 + 12.5, "GND", "top", (90, 270))
        self.put_with(r("chopper", "chopper freewheel (body diode)"), 49.0, H0 + 30.5, "CHOP_D", "top", (90, 270))
        self.put(r("chopper", "brake resistor +"), 60.0, H0 + 32.0)
        self.put(r("chopper", "brake resistor -"), 60.0, H0 + 24.0)
        self.put(r("chopper", "holding brake connector"), 58.0, H - 7.0, 0)
        self.put(r("chopper", "holding brake MOSFET"), 60.0, H - 22.0, 0)
        self.put(r("chopper", "holding brake flyback diode"), 60.0, H - 17.5, 0)
        small = self.group("chopper", exclude=("chopper OR gate", "over-voltage, Schmitt inverter", "chopper OR gate decoupling",
                                              "over-voltage inverter decoupling", "over-voltage reference, upper", "over-voltage reference, lower",
                                              "over-voltage hysteresis", "pull-up: over-voltage comparator", "bus over-voltage divider, lower",
                                              "bus over-voltage filter", "pull-down: chopper off unless the FPGA asks"))
        self.pack(small, 56.5, H0 - 0.6, 70.5, upright=True)      # (to x = 75.5 and from H0 + 3 until 2026-12-06: the 12 V regulator's input capacitors now stand at
        #                                                           the right; three rows, starting higher, so that the last is still over the battery plane)
        # ---- the 12 V and 5 V regulators, then the 5 V switch-over, along the top of the band
        # EACH REGULATOR'S CAPACITORS AT ITS PINS (2026-12-06, audit 2.4). Until then every regulator's small parts were
        # packed in a block under its inductor: the nearest input capacitor was 13.5 mm from the 12 V regulator, 15 mm
        # from the 5 V one and 7.8 mm from the 3.3 V one. A switching regulator's input capacitor carries the sharp
        # edges of its switch current; the loop from capacitor to input pin to ground pin and back should be a few
        # millimetres. Now: the input capacitors right outside the input pin (put_beside), the boot capacitor right
        # outside its pin, the feedback parts in a row by the chip; only the output capacitors stay by the inductor.
        reg12 = r("supply", "12 V regulator")
        self.put(reg12, 82.0, H0 + 5.5, 0)
        self.put_beside(r("supply", "12 V regulator input, 1 of 2"), reg12, "2")              # pin 2, VIN (LM5164 p3)
        self.put_beside(r("supply", "12 V regulator input, 2 of 2"), reg12, "2", rank=1)
        self.put_beside(r("supply", "12 V regulator boot capacitor"), reg12, "7")             # pin 7, BST
        self.put(r("supply", "12 V regulator inductor"), 82.0, H0 + 14.5, 0)
        self.pack([r("supply", n) for n in ("12 V regulator on-time", "12 V feedback, lower", "12 V feedback, upper", "12 V ripple injection, coupling",
                                            "12 V ripple injection, capacitor", "12 V ripple injection, resistor")], 79.0, H0 - 1.1, 93.5, upright=True)
        below12 = self.pack([x for x in self.group("supply") if self.notes[x][1].startswith("12 V")], 76.0, H0 + 20.0, 90.0, upright=True)
        reg5 = r("supply", "5 V regulator")
        self.put(reg5, 95.0, H0 + 4.0, 0)
        # This chip's pins are 0.5 mm apart and are led out by fan_out, whose tracks end about 2 mm from its middle. Its
        # capacitors stand just past those ends, by coordinates (put_beside would stand them on the tracks): the input
        # capacitors on the left, supply pad up, level with pin 3 (VIN) and pin 4 (ground) below it (TPS62933 p3); the
        # boot capacitor on the right, level with pin 6 (BST) and pin 5 (SW).
        self.put_with(r("supply", "5 V regulator input, 100n"), 91.9, H0 + 4.9, "+12V", "top", (90, 270))
        self.put_with(r("supply", "5 V regulator input, 10u"), 89.8, H0 + 4.9, "+12V", "top", (90, 270))
        self.put_with(r("supply", "5 V regulator boot capacitor"), 98.1, H0 + 4.9, "BK5_BST", "top", (90, 270))
        self.put(r("supply", "5 V regulator inductor"), 95.0, H0 + 12.0, 0)
        self.pack([r("supply", n) for n in ("5 V feedback, upper", "5 V feedback, lower", "5 V regulator soft start")], 99.8, H0 + 1.0, 104.6, upright=True)
        below5 = self.pack([x for x in self.group("supply") if self.notes[x][1].startswith("5 V")], 90.5, H0 + 17.0, 101.0, upright=True)
        # ---- 3.3, 1.1 and 2.5 V: below and left of the FPGA, by its 1.1 V copper
        # 3.3 V and 2.5 V feed planes, so they may stand further off: in the strip between the brake resistor's pads and the
        # 12 V regulator. 1.1 V feeds the FPGA's core alone and stays near it, under the 5 V regulator.
        # (each of the two: the chip at the top left of its block, its input capacitor right outside pin 4, VIN (TLV62569
        # p3), its inductor beside that, and the rest packed under them)
        reg11 = r("supply", "1.1 V regulator")
        self.put(reg11, 92.3, below5 + 2.9, 0)
        self.put_beside(r("supply", "1.1 V regulator input"), reg11, "4")
        self.put(r("supply", "1.1 V regulator inductor"), 99.5, below5 + 2.9, 0)
        # its two output capacitors right of the inductor's output pad, over the 1.1 V copper on the back (bga_copper)
        for i in (1, 2):
            self.put_with(r("supply", f"1.1 V regulator output, {i} of 2"), 101.3 + 2.1 * i, below5 + 3.6, "+1V1", "top", (90, 270))
        one = [x for x in self.group("supply") if self.notes[x][1].startswith("1.1 V")]
        self.pack(one, 90.5, below5 + 7.4, 101.0, upright=True)
        reg33 = r("supply", "3.3 V regulator")
        self.put(reg33, 65.3, H0 + 44.4, 0)
        self.put_beside(r("supply", "3.3 V regulator input"), reg33, "4")
        self.put(r("supply", "3.3 V regulator inductor"), 73.6, H0 + 44.4, 0)
        self.pack(self.chips_first([x for x in self.group("supply") if "sensor" not in self.notes[x][1]]), 63.5, H0 + 48.6, 79.0, upright=True)
        # ---- the trip: where the old FPGA was, by the current readings
        trip = self.group("trip") + [r("chopper", n) for n in ("over-voltage reference, upper", "over-voltage reference, lower", "over-voltage hysteresis",
                                                                 "pull-up: over-voltage comparator", "bus over-voltage divider, lower", "bus over-voltage filter",
                                                                 "over-voltage, Schmitt inverter", "over-voltage inverter decoupling", "chopper OR gate",
                                                                 "chopper OR gate decoupling", "pull-down: chopper off unless the FPGA asks")]
        self.pack([x for x in trip if x not in self.placed], 133.0, 15.0, 157.5, upright=True)
        # ---- the sensors' connectors in two rows along the bottom right, their chips between them and the FPGA
        self.put(r("sensors", "force sensor connector"), 116.5, H - 4.5, 0)
        self.put(r("encoder", "encoder 1 connector"), 132.5, H - 4.5, 0)
        self.put(r("encoder", "encoder 2 connector"), 150.0, H - 4.5, 0)
        self.put(r("encoder", "limit switch connector"), 127.0, H - 13.5, 0)
        self.put(r("encoder", "Hall sensor connector"), 142.0, H - 13.5, 0)
        conn = ("encoder 1 connector", "encoder 2 connector", "Hall sensor connector", "limit switch connector")
        # (2026-12-06: every part of the sensor supply, by "sensor" anywhere in its note. Until then its three pull
        # resistors, whose notes begin "pull-", were packed with the regulators: one was 66 mm from its pin, joined by
        # 143 mm of track and 110 vias (audit 2.4). And the Hall lines' inverters, new that day.)
        sensors = self.group("sensors") + [x for x in self.group("supply") if "sensor" in self.notes[x][1]] + self.group("encoder", exclude=conn) + self.group("hall")
        # the sensor supply's two chips first, each followed by its own resistors and capacitors as circuit.py lists them
        # (chips_first would send those to the last rows); then everything else, chips first
        own_row = [x for x in sensors if self.notes[x][0] == "supply"]
        under = self.pack(own_row, 109.5, FPGA[1] + 19.5, 158.0, upright=True)
        self.pack(self.chips_first([x for x in sensors if x not in own_row]), 109.5, under + 0.8, 158.0, upright=True)
        # ---- the logic side: CAN protection by the connectors, the tip connector below them
        self.put(r("logic", "CAN protection diodes"), 165.5, 21.5, 90)
        self.put(r("logic", "tip connector"), W - 8.5, 75.0, 90)

    def place_mechanical(self, refs):
        """Mounting holes, alignment marks and test points (2026-12-06, audit 2.1), after every other part is placed.
        Holes and marks stand where MOUNT_HOLES and FIDUCIALS say. Each test point stands beside a pad of its own net:
        the nearest free place to one, on a ring of growing radius, clear of every part's courtyard, of the areas
        named in NO_TEST_POINT and of the mounting holes."""
        for i, (x, y) in enumerate(MOUNT_HOLES):
            self.put(refs["mech", f"mounting hole {i + 1}"], x, y, 0)
        for i, (x, y) in enumerate(FIDUCIALS):
            self.put(refs["mech", f"alignment mark {i + 1}"], x, y, 0)

        def boxes():
            out = []
            for fp in self.placed.values():
                fp.BuildCourtyardCaches()
                bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
                if bb.GetWidth() <= 0:
                    bb = fp.GetBoundingBox()
                out.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
            return out

        taken = boxes()
        half = 0.75 + 0.35                                   # the test point's own half-width, and room for a track past it
        barred = NO_TEST_POINT + [(hx - HOLE_KEEP - 0.5, hy - HOLE_KEEP - 0.5, hx + HOLE_KEEP + 0.5, hy + HOLE_KEEP + 0.5) for hx, hy in MOUNT_HOLES]

        def free(x, y):
            if not (2.5 < x < W - 2.5 and 2.5 < y < H - 2.5):
                return False
            if any(a - half < x < c + half and b - half < y < d + half for a, b, c, d in taken):
                return False
            return not any(a < x < c and b < y < d for a, b, c, d in barred)

        for ref, (group, note, value) in list(self.notes.items()):
            if group != "test":
                continue
            net = value
            pads = [boardlib.xy(q.GetPosition()) for fp in self.placed.values() for q in fp.Pads() if q.GetNetname() == net and q.GetNumber()]
            pads = [q for q in pads if not any(a < q[0] < c and b < q[1] < d for a, b, c, d in barred)] or pads
            spot = None
            for radius in [1.6 + 0.4 * k for k in range(40)]:           # out to 17 mm
                for px, py in pads:
                    for step in range(24):
                        x, y = px + radius * math.cos(step * math.pi / 12), py + radius * math.sin(step * math.pi / 12)
                        if free(x, y):
                            spot = (round(x, 2), round(y, 2))
                            break
                    if spot:
                        break
                if spot:
                    break
            if spot is None:
                raise RuntimeError(f"no free place within 17 mm of a pad of {net} for its test point {ref}")
            self.put(ref, *spot, 0)
            taken.append((spot[0] - 0.75, spot[1] - 0.75, spot[0] + 0.75, spot[1] + 0.75))

    def hole_keepouts(self):
        """No copper, track or via on any layer within HOLE_KEEP mm of a mounting hole's centre: a rule area per hole,
        an octagon. The zone filler and KiCad's rule check both read it; the two routers are given the same squares
        as blocks (hole_blocks)."""
        for hx, hy in MOUNT_HOLES:
            area = pcbnew.ZONE(self.board)
            area.SetIsRuleArea(True)
            area.SetZoneName("mounting hole")
            area.SetDoNotAllowCopperPour(True); area.SetDoNotAllowTracks(True); area.SetDoNotAllowVias(True)
            area.SetDoNotAllowPads(False); area.SetDoNotAllowFootprints(False)
            layers = pcbnew.LSET()
            for name in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
                layers.AddLayer(self.board.GetLayerID(name))
            area.SetLayerSet(layers)
            outline = area.Outline()
            outline.NewOutline()
            for k in range(8):
                a = math.pi / 8 + k * math.pi / 4
                outline.Append(MM(hx + HOLE_KEEP / math.cos(math.pi / 8) * math.cos(a)), MM(hy + HOLE_KEEP / math.cos(math.pi / 8) * math.sin(a)))
            self.board.Add(area)

    @staticmethod
    def hole_blocks():
        keep = HOLE_KEEP + 0.7                               # the octagon's corners reach 0.3 mm past HOLE_KEEP, and a via is 0.3 mm in radius
        return [(hx - keep, hy - keep, hx + keep, hy + keep) for hx, hy in MOUNT_HOLES]

    def place_usb(self, refs):
        """The USB block (2026-11-28), in the strip along the bottom edge where the programming header was: the socket
        at the edge, the bridge chip to its left, the bridge's small parts round it. The supply switch-over stands
        beside the regulator's output capacitor at the top of the board, where the 3.3 V rail begins.

        What decides the arrangement is the pair of USB data tracks (D+ and D-). They carry 480 million bits a second
        and want to be short, the same length, side by side, and to cross nothing. So the bridge is turned half way
        round, which puts its USB pins (1 to 12) on the right, facing the socket, and a lane 1.6 mm wide is kept
        clear on the front of the board from those pins to the socket's contacts (USB_LANE). Every part beside the
        lane is above it or below it, on the side its own pin is on. As first placed (the bridge a quarter turn
        further, its USB pins along the top) the two tracks came out 37 and 49 mm long with three and six changes
        of layer.
        The bridge's flash pins (13 to 20) are then along the top, and its supply pins (37 to 48) along the bottom,
        with their capacitors in a row under them."""
        bx, by = USB_BRIDGE
        bridge = refs["usb", "USB bridge"]
        self.put(bridge, bx, by, 180)
        # The two supply pins that end a row and have no used pin beside them get their capacitor right outside.
        for pin in ("12", "24"):
            self.put_beside(refs["usb", f"bridge pin {pin} (VCCIO), 100n"], bridge, pin)
        sx, sy = USB_SOCKET
        for note, x, net in (  # the row under the bridge: upright, each with its supply pad at the top, under its pin's track
                ("bridge VCCA, 100n", -4.9, "FT_VCCA"), ("bridge VCORE, 100n", -3.4, "FT_VCORE"), ("bridge VCCD, 100n", -1.9, "+3V3_FT"),
                ("bridge VREGIN, 100n", -0.4, "+5V_USB"), ("pull-up: bridge reads an empty memory", 1.1, "FT_EEDATA"),
                ("bridge pin 46 (VCCIO), 100n", 2.8, "+3V3_FT")):
            self.put_with(refs["usb", note], bx + x, by + 8.7, net, "top", (90, 270))
        for note, x, net in (  # the row above the bridge: the four resistors to the FPGA's JTAG pins, bridge side down
                ("bridge to FPGA: JTAG mode", 0.8, "FT_TMS"), ("bridge to FPGA: JTAG data from the FPGA", 2.7, "FT_TDO"),
                ("bridge to FPGA: JTAG data to the FPGA", 4.6, "FT_TDI"), ("bridge to FPGA: JTAG clock", 6.5, "FT_TCK")):
            # 2.6 mm above the ends of the bridge's fan-out tracks. At 1.6 mm, as first placed, the five tracks had one
            # 0.35 mm strip to sort themselves out in, and one found no way (2026-11-28).
            self.put_with(refs["usb", note], bx + x, by - 8.6, net, "bottom", (90, 270))
        at = {  # note -> (x, y, angle), absolute
            "USB-C socket": (sx, sy, 0),
            # right of the bridge, above the lane: the VPLL parts. Below it: the reference resistor, the VPHY parts, the
            # bead and capacitor on the cable's 5 V, and the oscillator.
            "ferrite bead, bridge VPLL": (bx + 7.4, by - 2.6, 90), "bridge VPLL, 100n": (bx + 9.3, by - 2.6, 90),
            "bridge current reference": (bx + 7.4, by + 2.6, 90), "bridge VPHY, 100n": (bx + 7.4, by + 5.8, 90),
            "ferrite bead, bridge VPHY": (bx + 9.3, by + 5.8, 90),
            "ferrite bead, USB 5 V": (bx + 11.3, by + 2.6, 90), "at the socket, as FTDI's figure": (bx + 11.3, by + 5.9, 90),
            "12 MHz oscillator, bridge": (bx + 6.4, by + 8.8, 0), "bridge oscillator decoupling": (bx + 9.8, by + 9.0, 0),
            # left of the bridge: the two larger supply capacitors, the reset pull-up and the sixth resistor to the flash
            "bridge VCCD, 4.7u": (bx - 6.2, by - 1.0, 90), "bridge VREGIN, 4.7u": (bx - 8.5, by - 1.0, 90),
            "pull-up: bridge reset": (bx - 7.8, by + 3.0, 0),
            # above the socket. The protection diodes straddle the lane, turned so that their D+ pad is above it and
            # their D- pad below, as the two tracks lie. The regulator stands right of where the tracks turn down.
            # Its two CC pads are at its left: CC1 on the lower one and its resistor below the lane, CC2 on the upper one
            # and its resistor above, because CC1's contact is left of the data contacts and CC2's right of them.
            "USB protection diodes": (sx - 2.4, by, 270), "CC1 pull-down: asks the computer for 5 V": (bx + 9.3, by + 2.6, 90),
            "CC2 pull-down: asks the computer for 5 V": (sx - 1.5, sy - 11.4, 0),

            # the lock-out: inverter and its capacitor at the left, towards the enable gates. Its divider and filter stand
            # right of the socket, where the cable's 5 V is. (In a row at the left, as first placed, they closed the
            # last way along the bottom strip on the front, and two nets found no way: 2026-11-28.)
            "USB lock-out, Schmitt inverter": (sx + 9.0, sy - 9.0, 0), "USB lock-out inverter decoupling": (sx + 9.0, sy - 11.8, 0),
            "USB present, upper": (sx + 6.6, sy - 0.8, 90), "USB present, lower": (sx + 8.3, sy - 0.8, 90), "USB present, filter": (sx + 10.0, sy - 0.8, 90),
        }
        for note, (x, y, angle) in at.items():
            self.put(refs["usb", note], x, y, angle)

    def usb_pair(self, router):
        """Lay the two USB data tracks by hand, before anything else can take their lane (see place_usb).

        From the ends of the bridge's fan-out tracks they run side by side, 0.65 mm apart centre to centre, straight
        to the right between the two rows of the protection part's pads, turn down together and end on the socket's
        contacts. The socket has each of them twice, interleaved (D-, D+, D-, D+ from the left). D+ reaches its
        second contact by a link above the row of contacts, D- by a link below it, under the socket's body, so
        neither crosses the other and neither changes layer. A stub 0.4 mm long joins each to its protection diode.
        Left to the router, the cable's 5 V took this lane and D+ went round by the back: 33 mm and four vias
        against 17 mm and two (2026-11-28). The track width and spacing are the board's ordinary ones: the pair's
        impedance is not controlled."""
        bx, by = USB_BRIDGE
        sx, sy = USB_SOCKET
        bridge = self.ref_of("usb", "USB bridge")
        row = sy - 3.68                                      # the middle of the socket's row of contacts: 3.68 mm above the footprint's origin
        diode = sx - 2.4 + 0.95                              # the protection part's two data pads, one above the lane and one below
        (px, py), (mx, my) = self.fan[(bridge, "7")][0], self.fan[(bridge, "6")][0]
        # The lane's two lines, 0.325 mm either side of the bridge's middle. The fan-out ends may sit a little off them
        # (plan_around moves the ends along to make room for pin 12's capacitor): a short slanted piece brings each in.
        top, bottom = by - 0.325, by + 0.325
        if abs(py - top) > 0.5 or abs(my - bottom) > 0.5 or py >= my or abs(px - mx) > 0.01:
            raise RuntimeError(f"the USB bridge's D+ and D- fan-out ends are at {px:.3f}, {py:.3f} and {mx:.3f}, {my:.3f}: not where usb_pair expects them")
        before, router.width = router.width, SIGNAL
        f = "F.Cu"
        router.lay("USB_DP", [(f, px, py), (f, px + 0.2, py), (f, px + 0.2 + abs(py - top), top)], label="USB D+, from its fan-out end into the lane")
        router.lay("USB_DM", [(f, mx, my), (f, mx + 0.2, my), (f, mx + 0.2 + abs(my - bottom), bottom)], label="USB D-, from its fan-out end into the lane")
        px, py, mx, my = px + 0.2 + abs(py - top), top, mx + 0.2 + abs(my - bottom), bottom
        router.lay("USB_DP", [(f, px, py), (f, sx - 0.9, py), (f, sx - 0.25, py + 0.65), (f, sx - 0.25, row)], label="USB D+, bridge to socket contact A6")
        router.lay("USB_DP", [(f, sx - 0.25, row - 1.075), (f, sx + 0.75, row - 1.075), (f, sx + 0.75, row)], label="USB D+, link above the contacts to B6")
        router.lay("USB_DP", [(f, diode, py), (f, diode, py - 0.6)], label="USB D+ to its protection diode")
        router.lay("USB_DM", [(f, mx, my), (f, sx - 1.075, my), (f, sx - 0.75, my + 0.325), (f, sx - 0.75, row)], label="USB D-, bridge to socket contact B7")
        router.lay("USB_DM", [(f, sx - 0.75, row), (f, sx - 0.75, row + 1.125), (f, sx + 0.25, row + 1.125), (f, sx + 0.25, row)], label="USB D-, link below the contacts to A7")
        router.lay("USB_DM", [(f, diode, my), (f, diode, my + 0.6)], label="USB D- to its protection diode")
        router.width = before

    # ---------------------------------------------------------- copper areas
    def power_copper(self):
        b = self.board
        left, right = BARRIER_X
        # whole-layer planes, split at the isolation gap
        # The ground fill on the two outer layers keeps KiCad's 0.5 mm from pads and tracks. The inner planes
        # are separate zones so that they can come closer (see PLANE_GAP): a zone has one clearance for all its layers.
        add_zone(b, "GND", ["F.Cu", "B.Cu"], rectangle(0.5, 0.5, left, H - 0.5), priority=0)
        add_zone(b, "GND_F", ["F.Cu", "B.Cu"], rectangle(right, 0.5, W - 0.5, H - 0.5), priority=0)
        add_zone(b, "GND", ["In1.Cu"], rectangle(0.5, 0.5, left, H - 0.5), priority=0, clearance=PLANE_GAP)
        add_zone(b, "GND_F", ["In1.Cu"], rectangle(right, 0.5, W - 0.5, H - 0.5), priority=0, clearance=PLANE_GAP)
        # the battery plane reaches under the gate driver's own supply pins and its regulator's input;
        # 3.3 V has the rest of the power side. The two outlines are the same staircase, 0.6 mm apart. The steps
        # follow the gate driver (drawn for it at y = 26, moved with it); the battery side also takes in the fifth
        # and sixth bulk capacitors, right of column C at the bottom.
        s = DRIVER[1] - 26.0
        # Since 2026-11-28 the top strip of this layer, under the motor pads and the current amplifiers, belongs to 3.3 V
        # and not to the battery (AMP_STRIP below): the battery plane did nothing there, and the amplifiers' supply pins
        # had to be fed by tracks 14 to 17 mm long on the surface, which, kept 0.6 mm from battery-voltage copper,
        # boxed in an amplifier's output. The strip joins the main 3.3 V plane along the top edge.
        add_zone(b, "VBUS", ["In2.Cu"], [(0.5, AMP_STRIP[1] + 0.6), (AMP_STRIP[0] + 0.6, AMP_STRIP[1] + 0.6), (AMP_STRIP[0] + 0.6, AMP_STRIP[2] + 0.6),
                                         (84.0, AMP_STRIP[2] + 0.6), (84.0, 14.5 + s), (77.0, 14.5 + s), (77.0, 21.0 + s), (70.0, 21.0 + s), (70.0, 28.0 + s),
                                         (58.0, 28.0 + s), (58.0, 50.0), (85.0, 50.0), (85.0, H0 + 12.0), (63.0, H0 + 12.0), (63.0, H - 5.0), (42.0, H - 5.0),
                                         (42.0, H0 + 1.0), (16.0, H0 + 1.0), (16.0, H - 0.5), (0.5, H - 0.5)], priority=1, clearance=HV_GAP)
        # Since 2026-11-29 the battery entry's logic (the switch controller's flags, the power-hold gate, the button's
        # inverter) stands at x 16 to 42: it has 3.3 V under it, joined to the main 3.3 V by a strip along the bottom edge
        # under the brake area. Before, those pads were fed by 3.3 V tracks that wound past battery-voltage copper.
        # (priority 2 since 2026-12-06: it overlaps the main 3.3 V area by 0.4 mm at x = 63.6 to join it, and KiCad's rule
        # check wants two areas that overlap to have different priorities: the one "zones intersect" error of STATUS.md)
        add_zone(b, "+3V3", ["In2.Cu"], [(16.6, H0 + 1.6), (41.4, H0 + 1.6), (41.4, H - 4.4), (64.0, H - 4.4), (64.0, H - 0.5), (16.6, H - 0.5)],
                 priority=2, clearance=HV_GAP)
        add_zone(b, "+3V3", ["In2.Cu"], [(0.5, 0.5), (left, 0.5), (left, H - 0.5), (63.6, H - 0.5), (63.6, H0 + 12.6), (85.6, H0 + 12.6), (85.6, 49.4), (58.6, 49.4), (58.6, 28.6 + s), (70.6, 28.6 + s),
                                         (70.6, 21.6 + s), (77.6, 21.6 + s), (77.6, 15.1 + s), (84.6, 15.1 + s), (84.6, AMP_STRIP[2]),
                                         (AMP_STRIP[0], AMP_STRIP[2]), (AMP_STRIP[0], AMP_STRIP[1]), (0.5, AMP_STRIP[1])], priority=1, clearance=PLANE_GAP)
        add_zone(b, "+5V_F", ["In2.Cu"], rectangle(right, 0.5, W - 0.5, H - 0.5), priority=1, clearance=PLANE_GAP)
        # battery supply on the front: a band along the bottom, over the high-side tabs and the bus capacitors' supply
        # pads, and a strip up the left to the bulk capacitors. The strip is 12 mm wide (x 2 to 14) so that it takes in
        # the supply pad of each of the four cans at x = 14.5. The band reaches right to take in the fifth can's.
        xs = sorted(COLUMN_X.values())
        band_top, band_bottom = Y_HIGH - 0.8, Y_CAP - 0.8
        fifth = BULK_SPOTS[-1][0] - 2.4      # (the last can's supply pad: the sixth, since 2026-11-28)
        add_zone(b, "VBUS", ["F.Cu"], [(2.0, 21.0), (14.0, 21.0), (14.0, band_top), (fifth, band_top), (fifth, band_bottom),
                                       (14.0, band_bottom), (14.0, H0 + 9.0), (2.0, H0 + 9.0)], priority=2, clearance=HV_GAP)   # down to the battery switch's source
        # heat island on the back under all three high-side tabs, one piece; above it the corridor (see CORRIDOR)
        add_zone(b, "VBUS", ["B.Cu"], rectangle(xs[0] - ISLAND_HALF - 0.9, CORRIDOR[1], xs[-1] + ISLAND_HALF + 0.9, band_bottom + 0.4), priority=2, clearance=HV_GAP)
        for r in [r for r, (g, n, _) in self.notes.items() if n.startswith("bulk capacitor")]:
            self.bulk_vias(r)
        for p, x in COLUMN_X.items():
            lead = Y_LOW - LEAD_FAR              # top of the low-side leads
            # Low-side source to ground: the source lead (left) and the 20 vias above it. A corner is cut out at the
            # bottom right, where the gate lead is, so the gate can be reached from the right.
            # It starts 0.6 mm below the shunt's phase-node area. At 0.5 mm, exactly the areas' clearance, the two pours
            # came out 0.04 mm2 different from one pour to the next (2026-11-27).
            add_zone(b, "GND", ["F.Cu"], [(x - 3.4, Y_SHUNT + 4.1), (x + 3.4, Y_SHUNT + 4.1), (x + 3.4, lead - 0.6), (x + 1.6, lead - 0.6),
                                          (x + 1.6, Y_LOW - 4.6), (x - 3.4, Y_LOW - 4.6)], priority=2)
            # The phase node on the front: the low-side tab, and below it the high-side source lead (left), with a corner
            # cut out at the bottom right for the high-side gate lead.
            add_zone(b, f"PH_{p}", ["F.Cu"], [(x - 3.4, Y_LOW - 3.9), (x + 3.4, Y_LOW - 3.9), (x + 3.4, Y_HIGH - 9.4), (x + 1.25, Y_HIGH - 9.4),
                                              (x + 1.25, Y_HIGH - 4.6), (x - 3.4, Y_HIGH - 4.6)], priority=2, clearance=HV_GAP)
            # The shunt's two pads on the front. Each area stops at its pad's inner edge, short of the sense finger
            # that starts there: an area must not wrap round a finger.
            # (this one keeps the usual 0.5 mm, not HV_GAP: the ground area starts exactly 0.6 mm below it, and two areas
            # exactly their clearance apart pour differently from one run to the next. Ground is not a logic signal.)
            add_zone(b, f"PH_{p}", ["F.Cu"], rectangle(x - 3.4, Y_SHUNT + 1.7, x + 3.4, Y_SHUNT + 3.5), priority=2)
            # (beyond the pad's end, where no finger is, the area reaches down level with the pad, so the vias there
            # have copper all round)
            add_zone(b, f"MOT_{p}", ["F.Cu"], [(x - 1.7, Y_SHUNT - 4.3), (x + 3.7, Y_SHUNT - 4.3), (x + 3.7, Y_SHUNT - 1.6), (x + 1.75, Y_SHUNT - 1.6),
                                               (x + 1.75, Y_SHUNT - 2.0), (x - 1.7, Y_SHUNT - 2.0)], priority=2, clearance=HV_GAP)
            # Heat island under the low-side tab, and the ONLY way from the MOSFETs to the shunt: all of the motor's
            # current runs up this area on the back, then through PH_VIAS into the shunt's lower pad. 7.2 mm wide past
            # the ground vias, wider beside them (ISLAND_BULGE), and 2 x ISLAND_HALF wide under the tab.
            gl, gr = ISLAND_BULGE[p]
            top, bottom = BULGE_Y
            w = ISLAND_HALF
            add_zone(b, f"PH_{p}", ["B.Cu"], [(x - 3.6, Y_SHUNT + 1.8), (x + 3.6, Y_SHUNT + 1.8), (x + 3.6, top - gr), (x + 3.6 + gr, top), (x + 3.6 + gr, bottom),
                                              (x + 3.6, bottom + gr), (x + 3.6, Y_LOW - 2.0), (x + w, Y_LOW - 2.0 + w - 3.6), (x + w, CORRIDOR[0]),
                                              (x - w, CORRIDOR[0]), (x - w, Y_LOW - 2.0 + w - 3.6), (x - 3.6, Y_LOW - 2.0), (x - 3.6, bottom + gl),
                                              (x - 3.6 - gl, bottom), (x - 3.6 - gl, top), (x - 3.6, top - gl)], priority=2, clearance=HV_GAP)
            # From the shunt's upper pad (up through MOT_VIAS) to the motor pad, on the back. Between it and the island
            # below, under the shunt's body, the back is left bare for 3.3 mm: one place a track can cross the column
            # on the back between the MOSFETs and the motor pads.
            add_zone(b, f"MOT_{p}", ["B.Cu"], rectangle(x - 3.6, Y_MOTOR - 2.0, x + 3.6, Y_SHUNT - 1.5), priority=2, clearance=HV_GAP)
            for kind in ("high", "low"):
                self.thermal_vias(self.ref_of("power", f"{kind} side {p}"))
            self.via_grid("GND", x, [(SOURCE_VIAS[0], y) for y in SOURCE_VIAS[1]])
            self.via_grid(f"PH_{p}", x, PH_VIAS)
            self.via_grid(f"MOT_{p}", x, MOT_VIAS)
        self.bga_copper()
        self.entry_copper()
        self.hole_keepouts()

    def bga_copper(self):
        """Copper for the FPGA's ball grid (2026-11-29). A rule area named BGA, where the clearance is 0.1 mm (write_rules);
        the two inner planes again inside it with that clearance and 0.09 mm least width, so that they reach between the
        vias of the grid; and the 1.1 V core supply as an island on the back: under the package's middle, where its
        supply balls are, and out to the left and down to the 1.1 V regulator and the core's capacitors. Its shape is
        the one plane_reaches answers for."""
        b = self.board
        fx, fy = FPGA
        area = pcbnew.ZONE(b)
        area.SetIsRuleArea(True)
        area.SetZoneName("BGA")
        area.SetDoNotAllowCopperPour(False); area.SetDoNotAllowTracks(False); area.SetDoNotAllowVias(False)
        area.SetDoNotAllowPads(False); area.SetDoNotAllowFootprints(False)
        layers = pcbnew.LSET()
        for name in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
            layers.AddLayer(b.GetLayerID(name))
        area.SetLayerSet(layers)
        outline = area.Outline()
        outline.NewOutline()
        for px, py in ((fx - 8.7, fy - 8.7), (fx + 8.7, fy - 8.7), (fx + 8.7, fy + 8.7), (fx - 8.7, fy + 8.7)):
            outline.Append(MM(px), MM(py))
        b.Add(area)
        for net, layer in (("GND", "In1.Cu"), ("+3V3", "In2.Cu")):
            z = add_zone(b, net, [layer], rectangle(fx - 7.6, fy - 7.6, fx + 7.6, fy + 7.6), priority=3, clearance=BGA_GAP)
            z.SetMinThickness(MM(0.09))
        z = add_zone(b, "+1V1", ["B.Cu"], rectangle(fx - 2.6, fy - 2.6, fx + 3.4, fy + 2.6), priority=4, clearance=BGA_GAP)
        z.SetMinThickness(MM(0.09))
        z = add_zone(b, "+1V1", ["B.Cu"], rectangle(fx - 6.0, fy + 0.6, fx - 2.0, fy + 2.4), priority=5, clearance=BGA_GAP)   # distinct priorities: KiCad
        z.SetMinThickness(MM(0.09))
        # outside the package: a strip on along the same line to x = 111, then the area down to the regulator and the capacitors
        add_zone(b, "+1V1", ["B.Cu"], [(fx - 5.6, fy + 0.6), (fx - 5.6, fy + 2.4), (111.0, fy + 2.4), (111.0, 99.0), (90.5, 99.0), (90.5, fy + 0.6)],
                 priority=6, clearance=PLANE_GAP)

    def aux_strips(self, router):
        """The FPGA's 2.5 V auxiliary supply (VCCAUX, balls G11 and L7) has no plane: from each ball's via a strip of copper
        on the supply layer runs along the line of balls (where the inner layers have no vias) to a via outside the
        package, which the router then joins to the ferrite bead. The strip narrows to 0.1 mm where it passes between two
        vias of the grid: VCCAUX draws 17 mA typical (FPGA-DS-02012 p54)."""
        at = self.bga_at
        fpga = self.ref_of("fpga", "the FPGA")
        level = 7                                            # each strip's piece its own priority: KiCad rejects equal ones that overlap
        for (vr, vc), (vx, vy) in self.bga_vias.get("+2V5_AUX", []):
            r, c = vr - 0.5, vc - 0.5
            reach, axis, step = min((r, "r", -1), (15 - r, "r", 1), (c, "c", -1), (15 - c, "c", 1))
            out = BGA_REACH / 0.8 + 7.5 + 2.0 if step > 0 else 7.5 - BGA_REACH / 0.8 - 2.0
            line = [(vr, vc), (vr, c) if axis == "r" else (r, vc), (out, c) if axis == "r" else (r, out)]
            pts = [at(*q) for q in line]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                add_zone(self.board, "+2V5_AUX", ["In2.Cu"], rectangle(min(x0, x1) - 0.3, min(y0, y1) - 0.3, max(x0, x1) + 0.3, max(y0, y1) + 0.3),
                         priority=level, clearance=BGA_GAP).SetMinThickness(MM(0.09))
                level += 1
            ex, ey = pts[-1]
            router.via_at("+2V5_AUX", ex, ey)
            ball = f"{BGA_ROWS[int(round(r))]}{int(round(c)) + 1}"
            self.joined.discard((fpga, ball))
            self.fan[(fpga, ball)] = ((ex, ey), [(vx, vy), (ex, ey)])

    def entry_copper(self):
        """The battery entry's and the brake resistor's copper (2026-11-29): each high-current net as an area on the front
        and the back around the pads it joins, worked out from where those pads are, with vias between the two faces."""
        b = self.board
        def pads_of(net, refs):
            out = []
            for ref in refs:
                for pad in self.placed[ref].Pads():
                    if pad.GetNetname() == net:
                        bb = pad.GetBoundingBox()
                        out.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
            return out
        def hull(boxes, grow):
            return rectangle(min(q[0] for q in boxes) - grow, min(q[1] for q in boxes) - grow, max(q[2] for q in boxes) + grow, max(q[3] for q in boxes) + grow)
        r = lambda g, n: self.ref_of(g, n)
        # THE BATTERY'S OWN PATH IS AS WIDE AS THE COLUMN ALLOWS (2026-12-06, audit 2.2): each of BATT_P, BATT_F and BATT_S
        # from x = 1.0 to at least 13.0, on both faces. Until then each area was its pads' outline grown by 0.3 mm:
        # 5.8 mm at most, the narrowest copper in the whole battery loop, with 4 and 6 vias between the faces.
        # Littelfuse asks for 25 mm of 6 oz copper at the fuse for its 50 A rating (FUSE p3): this is 12 mm of
        # 1 oz on each of two faces, about a twelfth of that. powerpaths.py measures it and works out the fuse's heat.
        for net, refs, grow, span in (("BATT_P", (r("power", "BUS +"), r("entry", "battery fuse")), 0.3, ENTRY_SPAN),
                                      ("BATT_F", (r("entry", "battery fuse"), r("entry", "battery current shunt")), 0.3, ENTRY_SPAN),
                                      ("BATT_S", (r("entry", "battery current shunt"), r("entry", "battery switch")), 0.3, ENTRY_SPAN),
                                      ("BATT_N", (r("power", "BUS -"), r("entry", "reverse-battery MOSFET")), 0.3, None),
                                      ("CHOP_D", (r("chopper", "chopper MOSFET"), r("chopper", "chopper freewheel (body diode)"), r("chopper", "brake resistor -")), 0.3, None)):
            boxes = pads_of(net, refs)
            corners = hull(boxes, grow)
            if span:
                (ax, ay), _, (cx_, cy_), _ = corners
                corners = rectangle(min(ax, span[0]), ay, max(cx_, span[1]), cy_)
            for layer in ("F.Cu", "B.Cu"):
                add_zone(b, net, [layer], corners, priority=3, clearance=HV_GAP)
            # vias between the two faces, on a 1.2 mm grid over the area's middle, where no pad is
            x0, y0 = corners[0]; x1, y1 = corners[2]
            found = b.FindNet(net)
            ys = [y0 + 1.0 + 1.2 * k for k in range(int((y1 - y0 - 2.0) / 1.2) + 1)]
            # Across the battery's own path the columns of vias stand 2.0 mm apart, not 1.2 (2026-12-06): the current runs
            # along y, and every via in a row takes 0.3 mm of copper out of the width it has to pass. Nine in a row left
            # 9.3 mm of the 12 (powerpaths.py measured it); six leave 10.2.
            across = 2.0 if span else 1.2
            xs = [x0 + 1.0 + across * k for k in range(int((x1 - x0 - 2.0) / across) + 1)]
            # (2026-11-30: also clear of every other net's pad, by the via's 0.3 mm radius and HV_GAP. Two of CHOP_D's vias had
            # landed on resistors R124 and R125, packed beside the brake resistor's switch.)
            others = [(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
                      for fp in b.GetFootprints() for pad in fp.Pads() if pad.GetNetname() != net
                      for bb in [pad.GetBoundingBox()]]
            keep = 0.3 + HV_GAP
            for vx in xs:
                for vy in ys:
                    if any(q[0] - 0.6 < vx < q[2] + 0.6 and q[1] - 0.6 < vy < q[3] + 0.6 for q in boxes):
                        continue
                    if any(fp.HitTest(boardlib.pt(vx, vy)) for fp in (self.placed[x] for x in refs)):
                        continue
                    if any(q[0] - keep < vx < q[2] + keep and q[1] - keep < vy < q[3] + keep for q in others):
                        continue
                    v = pcbnew.PCB_VIA(b)
                    v.SetPosition(boardlib.pt(vx, vy)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                    v.SetWidth(pcbnew.F_Cu, MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(found)
                    b.Add(v)
        # Heat vias under the battery entry's two MOSFETs, as under the bridge's (thermal_vias: 10 by 9, filled and capped,
        # decisions.md 28), into the back copper areas just drawn. Added 2026-11-30 with switchheat.py: with none, all their
        # heat had to cross the glass-epoxy under the tab, about 52 C/W, and 30 A would have taken them to about 200 C.
        for group, note in (("entry", "battery switch"), ("entry", "reverse-battery MOSFET")):
            self.thermal_vias(r(group, note))
        # The two MOSFETs whose SOURCE is ground hand a large current to the ground layer: the reverse-battery MOSFET all of
        # the battery's (30 A, 60 A for seconds), the brake resistor's switch about 15 A while it is on. Until 2026-12-06
        # each source lead had the one via every ground pad gets (to_planes). Found while extending powerpaths.py to the
        # battery entry (audit 2.2): 24 vias and a ground area on the front for each, as under the bridge's low-side MOSFETs.
        for group, note in (("entry", "reverse-battery MOSFET"), ("chopper", "chopper MOSFET")):
            self.source_field(r(group, note))

    def controller_links(self, router):
        """Two short links at the battery switch controller that the general steps could not make (2026-12-06):
          - its SRC pin and the boost capacitor's other end are on VBUS, 25 mm from any other VBUS copper on the two
            faces, with the supply plane (In2.Cu) only left of x = 16: a via to that plane beside the capacitor's pad;
          - its ground pins (2, 6, 10) stand between signal pins, with no room outside for a via: from each a short track
            in under the chip's body, and a via there.
        Both were among the "pieces of VBUS and ground" left unconnected on 2026-11-30."""
        ctrl = self.ref_of("entry", "battery switch controller")
        cap = self.placed[self.ref_of("entry", "CBST, gate drive")]
        pad = next(p for p in cap.Pads() if p.GetNetname() == "VBUS")
        px, py = boardlib.xy(pad.GetPosition())
        before, router.width = router.width, 0.3
        bst = next(p for p in cap.Pads() if p.GetNetname() == "SW_BST")
        bx, by = boardlib.xy(bst.GetPosition())
        vx = px - 1.25                                       # left of the capacitor's pads, over the supply plane (In2.Cu, x < 16)
        router.width = SIGNAL
        # pin 12 (BST) is the upper of the two pins and the BST pad the lower of the two pads: its track runs out along the
        # pin's own line to under the pad and up into it. Pin 13 (SRC), on the line below, runs on past the capacitor's
        # left, up, and into the upper pad, with the via where it turns. The two do not cross.
        (tx, ty) = self.fan[(ctrl, "12")][0] if (ctrl, "12") in self.fan else self.pad_xy(ctrl, "12")
        router.lay("SW_BST", [("F.Cu", tx, ty), ("F.Cu", bx, ty), ("F.Cu", bx, by)], label="controller BST to the boost capacitor")
        (sx, sy) = self.fan[(ctrl, "13")][0] if (ctrl, "13") in self.fan else self.pad_xy(ctrl, "13")
        router.lay("VBUS", [("F.Cu", sx, sy), ("F.Cu", vx, sy), ("F.Cu", vx, py), ("F.Cu", px, py)], label="controller SRC round the boost capacitor to its other pad")
        router.via_at("VBUS", vx, py)
        for pin in ("12", "13"):
            self.joined.add((ctrl, pin))
            self.fan.pop((ctrl, pin), None)
        cx = boardlib.xy(self.placed[ctrl].GetPosition())[0]
        router.width = SIGNAL
        for pin in ("2", "6", "10"):                         # its three ground pins (TPS4811-Q1 p5), 2 mm apart along one edge
            gx, gy = self.pad_xy(ctrl, pin)
            router.lay("GND", [("F.Cu", gx, gy), ("F.Cu", cx + 0.3, gy)], label=f"controller ground pin {pin}, in under the chip")
            router.via_at("GND", cx + 0.3, gy)
            self.joined.add((ctrl, pin))
            self.fan.pop((ctrl, pin), None)
        router.width = before
        if self.drop_ground_leads():
            self.refresh(router)

    def drop_ground_leads(self):
        """Take away the fan-out tracks that lead OUTWARD from the battery switch controller's ground pins. Returns how many.

        The fan-out gives every pin a short track straight out. These three pins are joined inward instead, under the
        chip (controller_links), so the outward track joins nothing: KiCad's rule check called two of them "track has
        an unconnected end" on the first board built with them (2026-12-06). The general tidying leaves them alone,
        because on a net with a copper area the area itself may be the join."""
        ctrl = self.ref_of("entry", "battery switch controller")
        cx = boardlib.xy(self.placed[ctrl].GetPosition())[0]
        gone = 0
        for pin in ("2", "6", "10"):
            gx, gy = self.pad_xy(ctrl, pin)
            out = 1 if gx > cx else -1
            for t in list(self.board.GetTracks()):
                if t.GetClass() != "PCB_TRACK" or t.GetNetname() != "GND" or t.GetLayerName() != "F.Cu":
                    continue
                (ax, ay), (bx, by) = boardlib.xy(t.GetStart()), boardlib.xy(t.GetEnd())
                if abs(ay - gy) < 0.01 and abs(by - gy) < 0.01 and min(abs(ax - gx), abs(bx - gx)) < 0.01 and (max(ax, bx) - gx if out > 0 else gx - min(ax, bx)) > 0.1:
                    self.board.Remove(t)
                    gone += 1
        self.leads = [(net, line) for net, line in self.leads if not (net == "GND" and any(abs(line[0][0] - self.pad_xy(ctrl, pin)[0]) < 0.01
                      and abs(line[0][1] - self.pad_xy(ctrl, pin)[1]) < 0.01 for pin in ("2", "6", "10")))]
        return gone

    def source_field(self, ref, rows=4, columns=6, pitch=0.8):
        """A ground area on the front round a MOSFET's source lead, and rows x columns vias in it down to the ground
        layer, in the free board beyond the lead's end, reaching away from the gate lead."""
        fp = self.placed[ref]
        boxes = []
        for pad in fp.Pads():
            if pad.GetNetname() == "GND" and pad.GetNumber():
                bb = pad.GetBoundingBox()
                boxes.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
        x0, y0, x1, y1 = min(q[0] for q in boxes), min(q[1] for q in boxes), max(q[2] for q in boxes), max(q[3] for q in boxes)
        fx, fy = boardlib.xy(fp.GetPosition())
        cx = (x0 + x1) / 2
        away = 1 if cx > fx else -1                          # the source lead is on this side of the part's middle; the gate lead on the other
        up = -1 if (y0 + y1) / 2 < fy else 1                 # the leads point this way from the tab
        edge = y0 if up < 0 else y1
        xs = [cx + away * (pitch * i - pitch) for i in range(columns)]
        ys = [edge + up * (1.0 + pitch * j) for j in range(rows)]
        left, right = min(x0, min(xs) - 0.7), max(x1, max(xs) + 0.7)
        corners = rectangle(left, min(ys) - 0.7, right, y1) if up < 0 else rectangle(left, y0, right, max(ys) + 0.7)
        add_zone(self.board, "GND", ["F.Cu"], corners, priority=2)
        self.via_grid("GND", 0.0, [(xs, y) for y in ys])

    def bulk_vias(self, ref, across=0.8, out=1.95, width=0.6):
        """Four vias for each pad of a bulk capacitor, down to its plane (supply on In2.Cu, ground on In1.Cu).

        A can carries about 2.8 A of ripple current (check.py). Two vias sit just above the pad and two just below,
        each joined to the pad by a short 0.6 mm track drawn here, so the joint does not depend on how a zone fills.
        They are beside the pad, not in it: a hole in a pad draws the solder away from the part.
        The pairs sit 0.5 mm left of the pad's middle. Centred, the third can's ground vias cut into phase A's copper
        island on the back, where it bulges towards them, and narrowed the motor current's path from 4.8 to 4.5 mm.
        """
        for pad in self.placed[ref].Pads():
            px, py = boardlib.xy(pad.GetPosition())
            for dx in (-across - 0.5, across - 0.5):     # half a millimetre left of centre: see the docstring
                for dy in (-out, out):
                    v = pcbnew.PCB_VIA(self.board)
                    v.SetPosition(boardlib.pt(px + dx, py + dy))
                    v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                    v.SetWidth(pcbnew.F_Cu, MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(pad.GetNet())
                    self.board.Add(v)
                    t = pcbnew.PCB_TRACK(self.board)
                    t.SetStart(boardlib.pt(px + dx, py + dy)); t.SetEnd(boardlib.pt(px + dx, py))
                    t.SetWidth(MM(width)); t.SetLayer(pcbnew.F_Cu); t.SetNet(pad.GetNet())
                    self.board.Add(t)

    def via_grid(self, net, x, rows):
        """Vias that carry the motor current from one layer to another: for each (offsets, y) in rows, one via at each
        x + offset. A 0.3 mm plated hole carries little, so a group of about twenty does the work of one wide link
        (powerpaths.py counts them and checks each is joined to copper at both ends)."""
        found = self.board.FindNet(net)
        for offsets, y in rows:
            for dx in offsets:
                v = pcbnew.PCB_VIA(self.board)
                v.SetPosition(boardlib.pt(x + dx, y))
                v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetWidth(pcbnew.F_Cu, MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(found)
                self.board.Add(v)

    def sense_pairs(self, router, apart=0.5, outer=4.5, toward=-1):
        """Lay each shunt's two sense tracks by hand, from the shunt to its amplifier, as a close pair.

        The footprint (footprints_shunt.py) gives each shunt two thin copper fingers at the inner edges of its solder
        pads, on nets of their own, so the measuring tracks cannot join the power copper anywhere else. What the
        nets cannot say is that the two tracks should run side by side. They carry a 15 mV signal next to a
        half-bridge switching tens of volts; a changing magnetic field induces a voltage in the loop the two
        tracks enclose, and the smaller that loop the less it picks up. So from each finger the track runs
        towards the middle of the part, the two leave sideways (`toward`: -1 left, +1 right) `apart` mm from each
        other (0.2 mm tracks with 0.3 mm between them), turn side by side along the column towards the amplifier,
        and turn in to its two inputs. The track whose lane is nearer the amplifier turns first (the inner path),
        the other goes round it (the outer path), so the two never cross; that needs the amplifier's pin for the
        inner track to be the one further from it, which place_all's turn of the amplifier gives.
        Left since 2026-11-27, when the amplifiers moved above the shunts; right until then.
        """
        for p in COLUMN_X:
            fp = self.placed[self.ref_of("power", f"shunt {p}")]
            amp = self.ref_of("sense", f"current amplifier {p}")
            cx, cy = boardlib.xy(fp.GetPosition())
            ay = boardlib.xy(self.placed[amp].GetPosition())[1]
            v = 1 if ay > cy else -1                      # which way the amplifier is, along the column
            for pad in fp.Pads():
                net = pad.GetNetname()
                if not net.startswith("SNS_"):
                    continue
                px, py = boardlib.xy(pad.GetPosition())
                side = -1 if py < cy else 1                 # which side of the part's centre line this finger is on
                lane = cy + side * apart / 2
                inner = side == v                           # this lane is the one nearer the amplifier
                down = cx + toward * (outer - apart if inner else outer)
                pin = next(q for q in self.placed[amp].Pads() if q.GetNetname() == net)
                qx, qy = boardlib.xy(pin.GetPosition())
                bend = 0.4                                   # mm, a 45 degree corner
                router.lay(net, [("F.Cu", px, py), ("F.Cu", px, lane + side * bend), ("F.Cu", px + toward * bend, lane),
                                 ("F.Cu", down - toward * bend, lane), ("F.Cu", down, lane + v * bend), ("F.Cu", down, qy),
                                 ("F.Cu", qx, qy)], label=f"{fp.GetReference()} sense pair, {net}")

    def amplifier_outputs(self, router, lanes={"A": (40.9, 59.5), "B": (40.5, 58.5), "C": (40.1, 57.5)}):
        """Lay the first stretch of each amplifier's output track by hand: down from its OUT pin, then right along a lane
        of its own under the amplifiers, past column C. The general router found no way out for one of the three
        when left to itself: the amplifiers, their sense pairs and the motor pads leave only the 2 mm strip between
        the amplifiers and the motor pads. The lanes are 0.4 mm apart (0.2 mm tracks, 0.2 mm between); the one from
        column A runs lowest, so no track drops across another's lane, and furthest, so each can turn up past the
        ends of the others.
        """
        for p, (lane, end) in lanes.items():
            amp = self.placed[self.ref_of("sense", f"current amplifier {p}")]
            pin = next(q for q in amp.Pads() if q.GetNetname() == f"SO_{p}")
            qx, qy = boardlib.xy(pin.GetPosition())
            router.lay(f"SO_{p}", [("F.Cu", qx, qy), ("F.Cu", qx, lane), ("F.Cu", end, lane)], label=f"{amp.GetReference()} output, SO_{p}")

    def thermal_vias(self, ref):
        """The vias under a MOSFET's drain pad, by VIA_STYLE (see there)."""
        if VIA_STYLE == "gaps":
            return self.thermal_vias_in_gaps(ref)
        return self.thermal_vias_filled(ref)

    def thermal_vias_filled(self, ref, pitch=0.8):
        """A 5 by 5 grid of 0.3 mm vias at 0.8 mm under the drain pad, to carry heat (and current) to the back.
        Paste is printed over them, so they MUST be ordered filled and capped (VIA_STYLE): left open, melted solder
        runs down them and leaves the joint short."""
        drain = max(self.placed[ref].Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
        box = drain.GetBoundingBox()
        # The outermost vias' 0.6 mm copper rings stay just inside the pad (centres 0.32 mm in from its edge).
        x0, y0, x1, y1 = mm(box.GetLeft()) + 0.32, mm(box.GetTop()) + 0.32, mm(box.GetRight()) - 0.32, mm(box.GetBottom()) - 0.32
        nx, ny = int((x1 - x0) / pitch) + 1, int((y1 - y0) / pitch) + 1
        # At most 10 by 9 (90), as under TI's smaller tab until 2026-11-30: thermal.py is worked for 90, and a full grid
        # under Infineon's 10.8 mm tab (13 by 11) would reach past the copper islands on the back (2 x ISLAND_HALF wide).
        long_side, short_side = (0, 1) if nx >= ny else (1, 0)
        caps = [0, 0]; caps[long_side], caps[short_side] = 10, 9
        nx, ny = min(nx, caps[0]), min(ny, caps[1])
        for i in range(nx):
            for j in range(ny):
                v = pcbnew.PCB_VIA(self.board)
                v.SetPosition(boardlib.pt(x0 + (x1 - x0 - (nx - 1) * pitch) / 2 + i * pitch, y0 + (y1 - y0 - (ny - 1) * pitch) / 2 + j * pitch))
                v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetWidth(pcbnew.F_Cu, MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(drain.GetNet())
                self.board.Add(v)
        return nx * ny

    def thermal_vias_in_gaps(self, ref, drill=0.2, ring=0.5, hole_gap=0.5, paste_gap=0.05, step=0.05):
        """Vias under a MOSFET's drain pad, to carry heat (and current) to the back, placed where solder cannot run
        down them.

        A via in a pad is an open hole: melted solder paste printed over it runs down the hole and leaves the joint
        short of solder. TI's advice for this package (its E2E forum, thread 984537, from its assembly engineers):
        keep vias out from under the solder paste, in the gaps between the stencil's openings, and cover their far
        ends with solder mask ("tented"; this board tents every via, front and back, by default). TI's stencil for
        the CSD19532Q5B (SLPS414B page 9) already splits the drain pad's paste into separate openings, leaving those
        gaps (footprints.py draws them).

        So each via's hole keeps `paste_gap` mm clear of every paste opening, its copper ring stays inside the pad
        (`ring`), and holes keep `hole_gap` mm apart edge to edge (MacroFab's limit, docs/reference/fabricators).
        The places are found on a `step` mm grid, those furthest from paste first. Until 2026-11-27 a plain 5 by 5
        grid at 0.8 mm was used, with paste printed over most of the 25 holes."""
        fp = self.placed[ref]
        drain = max(fp.Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
        box = drain.GetBoundingBox()
        x0, y0 = mm(box.GetLeft()) + ring / 2 + 0.02, mm(box.GetTop()) + ring / 2 + 0.02
        x1, y1 = mm(box.GetRight()) - ring / 2 - 0.02, mm(box.GetBottom()) - ring / 2 - 0.02
        paste = []
        for p in fp.Pads():
            if p.IsOnLayer(pcbnew.F_Paste) and not p.IsOnLayer(pcbnew.F_Cu):
                b = p.GetBoundingBox()
                paste.append((mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom())))

        def clear_of_paste(x, y):          # distance from the point to the nearest paste opening
            return min(math.hypot(max(a - x, 0, x - c), max(b - y, 0, y - d)) for a, b, c, d in paste)

        spots = []
        for i in range(int((x1 - x0) / step) + 1):
            for j in range(int((y1 - y0) / step) + 1):
                x, y = x0 + i * step, y0 + j * step
                room = clear_of_paste(x, y)
                if room >= drill / 2 + paste_gap:
                    spots.append((-room, x, y))
        chosen = []
        for _, x, y in sorted(spots):
            if all(math.hypot(x - a, y - b) >= drill + hole_gap for a, b in chosen):
                chosen.append((x, y))
        for x, y in chosen:
            v = pcbnew.PCB_VIA(self.board)
            v.SetPosition(boardlib.pt(x, y))
            v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            v.SetWidth(pcbnew.F_Cu, MM(ring)); v.SetDrill(MM(drill)); v.SetNet(drain.GetNet())
            self.board.Add(v)
        return len(chosen)

    # ---------------------------------------------------------- routing
    def islands(self, neg, net):
        """A net's copper as it stands, grouped into pieces that are already joined ("islands"): pads, tracks, vias and
        copper areas that touch. Each island is one terminal for the negotiating router: a pad on its own as the pad
        itself (so the router can work out its ways in), anything bigger as the set of grid cells its copper covers.

        This replaces the old step's special cases: a fanned-out pin is reached at the end of its fan-out track, a
        hand-laid sense pair is already one island, a MOSFET's drain pad is part of its copper area."""
        items = []
        for fp in self.placed.values():
            for pad in fp.Pads():
                if pad.GetNetname() == net and pad.GetNumber():
                    items.append(("pad", pad))
        for t in self.board.GetTracks():
            if t.GetNetname() == net:
                items.append(("via" if t.GetClass() == "PCB_VIA" else "seg", t))
        for z in self.board.Zones():
            if z.GetNetname() == net and not z.GetIsRuleArea():
                items.append(("zone", z))
        parent = list(range(len(items)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        def points(kind, item):                        # (x, y, layer name or None for every layer)
            if kind == "seg":
                L = pcbnew.LayerName(item.GetLayer())
                return [(*boardlib.xy(item.GetStart()), L), (*boardlib.xy(item.GetEnd()), L)]
            if kind == "via":
                return [(*boardlib.xy(item.GetPosition()), None)]
            if kind == "pad":
                return [(*boardlib.xy(item.GetPosition()), None if item.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
                         else pcbnew.LayerName(item.GetLayerSet().CuStack()[0]))]
            return []

        def covers(kind, item, x, y, layer):
            here = boardlib.pt(x, y)
            if kind == "pad":
                on = layer is None or item.GetAttribute() == pcbnew.PAD_ATTRIB_PTH or layer in {pcbnew.LayerName(l) for l in item.GetLayerSet().CuStack()}
                return on and item.HitTest(here)
            if kind == "via":
                return math.hypot(*(a - b for a, b in zip(boardlib.xy(item.GetPosition()), (x, y)))) <= mm(item.GetWidth(pcbnew.F_Cu)) / 2 + 1e-3
            if kind == "seg":
                if layer is not None and pcbnew.LayerName(item.GetLayer()) != layer:
                    return False
                return item.HitTest(here, MM(0.001))
            if kind == "zone":
                layers = {pcbnew.LayerName(l) for l in item.GetLayerSet().CuStack()}
                return (layer is None or layer in layers) and item.Outline().Contains(here)
            return False

        for i, (ki, a) in enumerate(items):
            for x, y, layer in points(ki, a):
                for j, (kj, b) in enumerate(items):
                    if i != j and find(i) != find(j) and covers(kj, b, x, y, layer):
                        parent[find(i)] = find(j)
        groups = {}
        for i in range(len(items)):
            groups.setdefault(find(i), []).append(items[i])
        k_of = {L: k for k, L in enumerate(neg.layers)}
        out = []
        for members in groups.values():
            if len(members) == 1 and members[0][0] == "pad":
                out.append(members[0][1])
                continue
            cells = set()
            for kind, item in members:
                if kind == "pad":
                    cells |= neg.terminals(net, item)
                elif kind == "via":
                    i, j = neg.g.cell(*boardlib.xy(item.GetPosition()))
                    cells |= {(k, j * neg.nx + i) for k in range(len(neg.layers))}
                elif kind == "seg":
                    k = k_of.get(pcbnew.LayerName(item.GetLayer()))
                    if k is not None:
                        (ax, ay), (bx, by) = boardlib.xy(item.GetStart()), boardlib.xy(item.GetEnd())
                        snaps = neg.stubs.setdefault(net, {})
                        for c in neg._stub_cells([(k, ax, ay), (k, bx, by)]):
                            cells.add((k, c))
                            # A grid point is up to 0.07 mm off the track's centre line. A route ending there touches
                            # the track, but later steps (tidy_tracks) look for ends that meet exactly; so the route is
                            # finished with a tiny piece to the nearest point ON the line, as a pad's stub is.
                            qx, qy = float(neg.g.xs[c % neg.nx]), float(neg.g.ys[c // neg.nx])
                            vx, vy = bx - ax, by - ay
                            t = max(0.0, min(1.0, ((qx - ax) * vx + (qy - ay) * vy) / (vx * vx + vy * vy))) if vx or vy else 0.0
                            snaps.setdefault((k, c), [(k, ax + t * vx, ay + t * vy), (k, qx, qy)])
                elif kind == "zone":
                    box = item.GetBoundingBox()
                    i0, j0 = neg.g.cell(mm(box.GetLeft()), mm(box.GetTop()))
                    i1, j1 = neg.g.cell(mm(box.GetRight()), mm(box.GetBottom()))
                    i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, neg.nx - 1), min(j1, neg.ny - 1)
                    outline = item.Outline()
                    inside = [j * neg.nx + i for j in range(j0, j1 + 1) for i in range(i0, i1 + 1)
                              if outline.Contains(boardlib.pt(float(neg.g.xs[i]), float(neg.g.ys[j])))]
                    for l in item.GetLayerSet().CuStack():
                        k = k_of.get(pcbnew.LayerName(l))
                        if k is not None:
                            cells |= {(k, c) for c in inside}
            if cells:
                out.append(frozenset(cells))
        return out

    def no_plane_penalty(self, neg, factor=10.0, margin=0.3):
        """A cost multiplier per layer and grid cell: `factor` where the next layer in has no plane under a track
        (In1.Cu for the front, In2.Cu for the back), 1 elsewhere. check.py fails a signal track that runs more than
        2 mm with no plane beside it; with this the router crosses the gap between two planes straight across instead
        of running along it. A cell counts as covered if it is at least `margin` mm inside a plane's outline."""
        from matplotlib.path import Path as MplPath
        from scipy import ndimage
        pts = np.column_stack([neg.g.X.ravel(), neg.g.Y.ravel()])
        out = np.ones((len(neg.layers), neg.ny, neg.nx), np.float32)
        for k, (L, under) in enumerate((("F.Cu", "In1.Cu"), ("B.Cu", "In2.Cu"))):
            covered = np.zeros(len(pts), bool)
            for z in self.board.Zones():
                if z.GetNetname() in PLANES and z.IsOnLayer(self.board.GetLayerID(under)) and not z.GetIsRuleArea():
                    o = z.Outline()
                    for i in range(o.OutlineCount()):
                        chain = o.Outline(i)
                        covered |= MplPath([boardlib.xy(chain.CPoint(j)) for j in range(chain.PointCount())]).contains_points(pts)
            covered = ndimage.binary_erosion(covered.reshape(neg.ny, neg.nx), iterations=max(1, int(round(margin / neg.pitch))))
            out[k][~covered] = factor
            # Ground copper areas drawn on purpose (priority above the general fill) carry current: under each low-side
            # MOSFET, motor current runs through one to its 20 ground vias. Ground fill flows round a track, so
            # crossing is allowed, but a track there cuts the fill away from those vias. Ten times dearer again.
            for z in self.board.Zones():
                if z.GetNetname() in ("GND", "GND_F") and z.GetAssignedPriority() > 0 and z.IsOnLayer(self.board.GetLayerID(L)):
                    o = z.Outline()
                    for i in range(o.OutlineCount()):
                        chain = o.Outline(i)
                        inside = MplPath([boardlib.xy(chain.CPoint(j)) for j in range(chain.PointCount())]).contains_points(pts)
                        out[k][ndimage.binary_dilation(inside.reshape(neg.ny, neg.nx), iterations=5)] *= factor
        return out

    def route_negotiated(self, router):
        """Join every signal net with tools/router/negotiate.py, from the copper each already has (see islands).

        In two passes, because of the 0.6 mm rule (HV_GAP). The router keeps a wider gap from copper already on the
        board pair by pair (its pair_rule), but between two tracks it lays in the same pass it knows one clearance
        per net. So the nets at battery voltage, and the gate driver's own nets that run beside them, are laid first
        at the ordinary clearance; then the logic nets, which keep HV_GAP from everything laid in the first pass.
        Tried in one pass first (2026-11-28): a battery-voltage net then kept 0.6 mm from the gate tracks it has to
        run beside, and two of them found no way."""
        sys.path.insert(0, str(HERE / "../../tools/router"))
        import negotiate
        nets = sorted({p.GetNetname() for fp in self.placed.values() for p in fp.Pads() if p.GetNetname()} - set(PLANES))
        near_battery = [n for n in nets if is_hv(n) or any(fnmatch.fnmatchcase(n, p) for p in DRIVER_LOCAL)]
        began = time.time()
        rounds_log = open(HERE / "out" / "negotiate-rounds.log", "w")     # every round's count of conflicts, to see whether the last hours help
        # Three passes since 2026-12-06: the nets the hardware stops run on (SAFETY_NETS) have a pass of their own, before
        # the rest of the logic. What they lay is fixed copper to the last pass.
        safety = [n for n in nets if n not in near_battery and any(fnmatch.fnmatchcase(n, q) for q in SAFETY_NETS)]
        for name, group in (("battery-voltage and gate-driver nets", near_battery), ("safety nets", safety),
                            ("logic nets", [n for n in nets if n not in near_battery and n not in safety])):
            best = None
            for pitch in GRIDS:
                neg = negotiate.Negotiator(
                    self.board, ["F.Cu", "B.Cu"], width=SIGNAL, clearance=0.2, via=0.6, drill=0.3, pitch=pitch, via_cost=20.0,
                    layer_cost={"F.Cu": 1.0, "B.Cu": 1.3}, free_nets=("GND", "GND_F"), plane_layers=("In1.Cu", "In2.Cu"),
                    blocks=[(BARRIER_X[0] - 0.3, 0, BARRIER_X[1] + 0.3, H), (0, 0, W, 1.2), (0, H - 1.2, W, H), (0, 0, 1.2, H), (W - 1.2, 0, W, H),
                            (FPGA[0] - 7.4, FPGA[1] - 7.4, FPGA[0] + 7.4, FPGA[1] + 7.4)] + self.hole_blocks(),      # the FPGA's ball grid (bga_fan_out); the mounting holes
                    edge_clearance=0.3, hole_clearance=0.25, hole_gap=0.5, min_width=SIGNAL, pair_rule=(HV_NETS, DRIVER_LOCAL, HV_GAP),
                    log=lambda text, name=name: rounds_log.write(f"{name}: {text}\n") and rounds_log.flush())
                neg.net_width = {n: WIDE for n in nets if is_wide(n)}
                neg.penalty = self.no_plane_penalty(neg)
                todo = {}
                for net in group:
                    pieces = self.islands(neg, net)
                    if len(pieces) > 1:
                        todo[net] = pieces
                result = neg.run(todo, rounds=120, patience=30, time_limit={"logic nets": 10800, "safety nets": 2400}.get(name, 800))   # 3 hours for the logic since 2026-11-29: 237 nets on a board 2.5 times the size, about 130 s a round   # 40 until 2026-11-28: the FPGA block needed 25 to 40 and once did not settle; 80 until the USB block (117 nets where there were 90) four times ended with two nets still in conflict
                left = len(result["clashing"]) + result["no_path"]
                print(f"  negotiated routing, {name}, on the {pitch} mm grid: {len(todo)} nets, {result['rounds']} rounds, "
                      f"{len(result['in_conflict'])} nets still in conflict, of which {len(result['clashing'])} left off (negotiate.settle), "
                      f"{result['no_path']} connections with no path, {time.time() - began:.0f} s"
                      + (": " + " ".join(sorted(result["clashing"])) if result["clashing"] else ""), flush=True)
                if best is None or left < best[0]:
                    best = (left, neg, result)
                if left == 0:
                    break
            _, neg, result = best
            neg.lay(skip=result["clashing"])
            for net in result["clashing"]:
                self.problems.append(f"{net}: still in conflict after negotiation, left unrouted")
            if STOP == "safety" and name == "safety nets":
                break                                        # to look at the first two passes without the three hours of the third
        self.refresh(router)

    def refresh(self, router, net=""):
        """The helper router keeps its own list of the board's copper: read it again, with battery-voltage tracks widened.
        Not widened when the net about to be routed is ground or itself at battery voltage: the rule is only between
        battery voltage and logic, and a ground pin beside a sense wire (the amplifiers' pin 4) must still get out."""
        router._copper, router._vias = boardlib.copper_shapes(self.board), router._read_vias()
        if not (is_hv(net) or net in ("GND", "GND_F")):
            self.widen_hv(router)

    def clear_plane_round_hv_vias(self):
        """The 3.3 V plane (In2.Cu) is kept HV_GAP from every via of a battery-voltage net that passes through it.
        The plane's own clearance is 0.2 mm (PLANE_GAP), which is right for the hundreds of logic vias; KiCad's filler,
        run from a script, does not read the board's custom rule. So each such via gets a small no-copper square."""
        made = 0
        holes = [(boardlib.xy(t.GetPosition()), mm(t.GetWidth(pcbnew.F_Cu))) for t in self.board.GetTracks()
                 if t.GetClass() == "PCB_VIA" and is_hv(t.GetNetname()) and t.GetNetname() != "VBUS"]      # (a no-copper square would cut
        #                                                      a battery via off its own plane; the two planes are 0.6 mm apart as drawn)
        holes += [(boardlib.xy(p.GetPosition()), max(mm(p.GetSize().x), mm(p.GetSize().y))) for fp in self.board.GetFootprints() for p in fp.Pads()
                  if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and is_hv(p.GetNetname())]      # the motor wires' pads go through every layer too
        for (x, y), across in holes:
            reach = across / 2 + HV_GAP + 1.2              # plane_reaches answers for 1 mm inside the plane's edge
            if not any(self.plane_reaches("+3V3", x + dx, y + dy) for dx in (-reach, 0.0, reach) for dy in (-reach, 0.0, reach)):
                continue                                     # (a via just outside the plane's edge counts too)
            half = across / 2 + HV_GAP + 0.02
            area = pcbnew.ZONE(self.board)
            area.SetIsRuleArea(True)
            area.SetDoNotAllowCopperPour(True)
            area.SetDoNotAllowTracks(False); area.SetDoNotAllowVias(False); area.SetDoNotAllowPads(False); area.SetDoNotAllowFootprints(False)
            area.SetLayer(self.board.GetLayerID("In2.Cu"))
            outline = area.Outline()
            outline.NewOutline()
            for px, py in ((x - half, y - half), (x + half, y - half), (x + half, y + half), (x - half, y + half)):
                outline.Append(MM(px), MM(py))
            self.board.Add(area)
            made += 1
        print(f"  {made} battery-voltage vias and pins pass through or beside the 3.3 V plane: the plane cleared {HV_GAP} mm round each", flush=True)

    def widen_hv(self, router):
        """The helper router (plane vias, repairs, stitching) keeps one clearance, 0.2 mm, from everything. So that it
        too keeps HV_GAP from copper at battery voltage, that copper is made to look HV_GAP - 0.2 mm larger to it."""
        grow, out = HV_GAP - 0.2, []
        # Pads too, since 2026-11-29, but only those of parts with no logic pin at all (every pad at battery voltage, a
        # gate driver's own net or ground: the brake resistor's MOSFETs, the 12 V regulator, wire pads). On a part with a
        # logic pin beside a battery pin (the amplifiers) the helper router must still be able to reach the logic pin.
        def all_hv(fp):
            return all(not p.GetNetname() or is_hv(p.GetNetname()) or any(fnmatch.fnmatchcase(p.GetNetname(), q) for q in DRIVER_LOCAL) for p in fp.Pads())
        wide_pads = {(round(mm(p.GetBoundingBox().GetLeft()), 3), round(mm(p.GetBoundingBox().GetTop()), 3))
                     for fp in self.placed.values() if all_hv(fp) for p in fp.Pads() if p.GetNetname() and is_hv(p.GetNetname())}
        for layers, net, shape in router._copper:
            if shape[0] == "rect" and (round(shape[1], 3), round(shape[2], 3)) in wide_pads:
                shape = ("rect", shape[1] - grow, shape[2] - grow, shape[3] + grow, shape[4] + grow)
            elif is_hv(net) and shape[0] != "rect":
                if shape[0] == "circle":
                    shape = ("circle", shape[1], shape[2], shape[3] + grow)
                else:
                    shape = (*shape[:5], shape[5] + grow)
            out.append((layers, net, shape))
        router._copper = out

    def router(self):
        return Router(self.board, window=(0, 0, W, H), layers=("F.Cu", "B.Cu"), width=SIGNAL, via=0.6, drill=0.3,
                      layer_cost={"F.Cu": 1.0, "B.Cu": 1.3}, via_cost=25.0, window_margin=5.0, remember_copper=True, remember_zones=True, hole_gap=0.5, free_nets=("GND", "GND_F"),
                      plane_layers=("In1.Cu", "In2.Cu"), blocks=[(BARRIER_X[0] - 0.3, 0, BARRIER_X[1] + 0.3, H),            # the isolation gap
                              (FPGA[0] - 7.4, FPGA[1] - 7.4, FPGA[0] + 7.4, FPGA[1] + 7.4),           # the FPGA's ball grid (bga_fan_out)
                              (0, 0, W, 1.2), (0, H - 1.2, W, H), (0, 0, 1.2, H), (W - 1.2, 0, W, H)]   # the rim, where the planes stop
                      + self.hole_blocks())                                                              # the mounting holes

    def fan_out(self, router, ref, spread=2.0, reach=3.8, levels=2, pad_underneath=True):
        """Fine-pitch chips: lead every pin straight out, then spread the tracks to twice the pin spacing."""
        fp = self.placed[ref]
        cx, cy = boardlib.xy(fp.GetPosition())
        under = max(fp.Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
        if pad_underneath and not router.has_via(under.GetNetname(), cx, cy) and not any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for p in fp.Pads()):
            router.via_at(under.GetNetname(), cx, cy)       # one via in the middle of the pad underneath, down to its plane
        plan = self.plan_around(ref, under if pad_underneath else None, spread)
        for pad in fp.Pads():
            if not pad.GetNumber() or pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or pad.GetNetname().startswith("unconnected-"):
                continue
            if not pad.GetNetname():
                continue
            px, py = boardlib.xy(pad.GetPosition())
            box = pad.GetBoundingBox()
            if mm(box.GetWidth()) > 1.5 and mm(box.GetHeight()) > 1.5:
                continue                                    # the big pad underneath
            pitch = 0.5 if pad_underneath else 1.27
            across = abs(py - cy) if abs(px - cx) > abs(py - cy) else abs(px - cx)     # how far along its edge the pin sits
            reach_here = reach + (round(across / pitch) % levels) * 1.1  # neighbours end at different distances, leaving room for vias
            if pad_underneath and pad.GetNetname() == under.GetNetname() and across < mm(under.GetBoundingBox().GetWidth()) / 2 - 0.45:
                # same net as the big pad, and not at a corner: a short track inward joins them
                length = math.hypot(px - cx, py - cy)
                inward = (px + (cx - px) * 1.3 / length, py + (cy - py) * 1.3 / length) if abs(px - cx) > abs(py - cy) else None
                tx, ty = (px - math.copysign(1.3, px - cx), py) if abs(px - cx) > abs(py - cy) else (px, py - math.copysign(1.3, py - cy))
                router.lay(pad.GetNetname(), [("F.Cu", px, py), ("F.Cu", tx, ty)], label=f"{ref}.{pad.GetNumber()} to the pad underneath")
                self.joined.add((ref, pad.GetNumber()))
                continue
            if abs(px - cx) > abs(py - cy):                 # on the left or right edge
                ox, oy = math.copysign(1, px - cx), 0.0
                half, along = mm(box.GetWidth()) / 2, py - cy
                end = (px + ox * (half + 0.3), py)
                out = (px + ox * (half + 0.3 + reach_here), cy + along * spread)
            else:
                ox, oy = 0.0, math.copysign(1, py - cy)
                half, along = mm(box.GetHeight()) / 2, px - cx
                end = (px, py + oy * (half + 0.3))
                out = (cx + along * spread, py + oy * (half + 0.3 + reach_here))
            normal, router.width = router.width, SIGNAL
            points = [(px, py), end, out]
            how, value = plan.get(pad.GetNumber(), ("", None))
            if how == "own":
                # this pin's own capacitor is right outside it: one straight track to the capacitor's pad, no fan-out
                router.width = min(mm(box.GetWidth()), mm(box.GetHeight()))
                router.lay(pad.GetNetname(), [("F.Cu", px, py), ("F.Cu", *value)], label=f"{ref}.{pad.GetNumber()} to its capacitor {self.beside[(ref, pad.GetNumber())]}")
                router.width = normal
                self.joined.add((ref, pad.GetNumber()))
                continue
            if how == "limit":                               # same track, ending further from the capacitor
                out = (out[0], cy + value) if ox else (cx + value, out[1])
                points = [(px, py), end, out]
            elif how == "round":                             # along the pad row, past the capacitor's far end, then out
                points = [(px, py)] + value + [out]
                end = value[-1]
            self.leads.append((pad.GetNetname(), points))
            if is_wide(pad.GetNetname()):
                # A wide track will start here. Make the last bit of the thin one wide already, so that
                # tracks laid before it keep the distance the wide one will need. The thin track stops
                # where the wide one starts: laid on top of each other, the wide piece had one end in the
                # middle of the thin track, which KiCad reports as a track end joined to nothing.
                length = math.hypot(out[0] - end[0], out[1] - end[1])
                back = (out[0] - (out[0] - end[0]) * 0.3 / length, out[1] - (out[1] - end[1]) * 0.3 / length)
                router.lay(pad.GetNetname(), [("F.Cu", *q) for q in points[:-1] + [back]], label=f"{ref}.{pad.GetNumber()} fan-out")
                router.width = WIDE
                router.lay(pad.GetNetname(), [("F.Cu", *back), ("F.Cu", *out)], label=f"{ref}.{pad.GetNumber()} fan-out end")
            else:
                router.lay(pad.GetNetname(), [("F.Cu", *q) for q in points], label=f"{ref}.{pad.GetNumber()} fan-out")
            router.width = normal
            self.fan[(ref, pad.GetNumber())] = (out, points)

    def bga_fan_out(self, router, ref):
        """Lead every used ball of the FPGA's 16 x 16 grid out of the package, by hand (2026-11-29).

        A ball is in ring k if it is k balls in from the nearest edge. Signals use the outer three rings only (circuit.py,
        FPGA_BALLS), so that each can leave without crossing another:
          ring 0: a straight track out on the front;
          ring 1: on the front, half a step diagonally into the gap between two ring-0 balls, then straight out;
          ring 2 and in: down a via in one of the four gaps diagonal to the ball, then straight out on the back. The
            gap is the first whose straight way out meets no other via.
        Supply and ground balls of the inner rings each get a via in a diagonal gap of their own, down to their plane:
        ground and 3.3 V to the inner layers, 1.1 V to its island on the back (bga_copper), 2.5 V to two narrow strips on
        the supply layer that lead it out (bga_copper). Supply balls of the outer two rings leave like signals and get
        their via outside the package (to_planes). Every escape ends BGA_REACH from the centre, where the router takes over.
        """
        fp = self.placed[ref]
        pads = {p.GetNumber(): p for p in fp.Pads() if p.GetNumber()}
        nets = {n: p.GetNetname() for n, p in pads.items()}
        used = sorted(n for n in pads if nets[n] and not nets[n].startswith("unconnected-"))
        a1, a2, b1 = (boardlib.xy(pads[n].GetPosition()) for n in ("A1", "A2", "B1"))
        col = ((a2[0] - a1[0]) / 0.8, (a2[1] - a1[1]) / 0.8)    # one ball along a row, as a direction on the board
        row = ((b1[0] - a1[0]) / 0.8, (b1[1] - a1[1]) / 0.8)    # one ball down a column

        def at(r, c):
            return (a1[0] + 0.8 * (c * col[0] + r * row[0]), a1[1] + 0.8 * (c * col[1] + r * row[1]))

        def rc(n):
            return BGA_ROWS.index(n[0]), int(n[1:]) - 1

        def edge(r, c):                                      # (ring, axis 'r' or 'c', step towards the edge)
            return min((r, "r", -1), (15 - r, "r", 1), (c, "c", -1), (15 - c, "c", 1))

        far = BGA_REACH / 0.8 + 7.5                          # BGA_REACH from the centre, in ball steps from ball A1

        def fanned(stop, axis, step):
            """The fan's far end for an escape that ends at grid point `stop` on the side (axis, step)."""
            r, c = stop
            out = FAN_LEN / 0.8 * step
            return (r + out, 7.5 + (c - 7.5) * FAN_SPREAD) if axis == "r" else (7.5 + (r - 7.5) * FAN_SPREAD, c + out)

        def balls_with_via(pr, pc):
            return ()                                        # vias stand only in gaps (half steps), never on a ball
        end = {("r", -1): 7.5 - BGA_REACH / 0.8, ("r", 1): far, ("c", -1): 7.5 - BGA_REACH / 0.8, ("c", 1): far}
        planes = {"GND", "+3V3", "+1V1", "+2V5_AUX"}
        taken = {}                                           # (r, c) of a gap -> the net of the via in it
        inner = [n for n in used if edge(*rc(n))[0] >= 2]
        outer = [n for n in used if edge(*rc(n))[0] < 2]
        before = (router.width, router.via, router.drill)
        router.width, router.via, router.drill = BGA_TRACK, BGA_VIA, BGA_DRILL
        # Inner signals first, those nearest an edge first, each trying the edges in order of distance and, for each, the
        # four gaps round its ball; a gap is good if the straight way out from it on the back meets no via. The inner
        # supplies then take whichever of their own four gaps is left: they need no way out, only their via.
        def ways(r, c):
            return sorted(((r, "r", -1), (15 - r, "r", 1), (c, "c", -1), (15 - c, "c", 1)))
        for n in sorted((n for n in inner if nets[n] not in planes), key=lambda n: edge(*rc(n))[0]):
            r, c = rc(n)
            found = None
            for _, axis, step in ways(r, c):
                for dr, dc in ((0.5, 0.5), (0.5, -0.5), (-0.5, 0.5), (-0.5, -0.5)):
                    vr, vc = r + dr, c + dc
                    if (vr, vc) in taken or not (0 < vr < 15 and 0 < vc < 15):
                        continue
                    path = [(vr + step * k, vc) if axis == "r" else (vr, vc + step * k) for k in range(1, 17)]
                    path = [q for q in path if -1 < q[0] < 16 and -1 < q[1] < 16]
                    if any(q in taken for q in path) or any((pr, pc) in balls_with_via(pr, pc) for pr, pc in path):
                        continue
                    found = (vr, vc, axis, step, path)
                    break
                if found:
                    break
            if not found:
                self.problems.append(f"{ref}.{n} ({nets[n]}): no way out of the ball grid")
                continue
            vr, vc, axis, step, path = found
            taken[(vr, vc)] = nets[n]
            for q in path:
                taken[q] = nets[n]                           # the way out is this net's now
            stop = (end[(axis, step)], vc) if axis == "r" else (vr, end[(axis, step)])
            tip = fanned(stop, axis, step)
            points = [("F.Cu", *at(r, c)), ("F.Cu", *at(vr, vc)), ("B.Cu", *at(vr, vc)), ("B.Cu", *at(*stop)), ("B.Cu", *at(*tip))]
            router.lay(nets[n], points, label=f"{ref}.{n} escape")
            self.fan[(ref, n)] = (at(*tip), [q[1:] for q in points], "B.Cu")
        for n in inner:
            if nets[n] not in planes:
                continue
            r, c = rc(n)
            cell = next(((r + dr, c + dc) for dr, dc in ((0.5, 0.5), (-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5)) if (r + dr, c + dc) not in taken), None)
            if cell is None:
                self.problems.append(f"{ref}.{n} ({nets[n]}): no free gap for its via")
                continue
            taken[cell] = nets[n]
            router.lay(nets[n], [("F.Cu", *at(r, c)), ("F.Cu", *at(*cell)), ("B.Cu", *at(*cell))], label=f"{ref}.{n} via")
            self.joined.add((ref, n))
            self.bga_vias.setdefault(nets[n], []).append((cell, at(*cell)))
        # the outer two rings, on the front
        for n in outer:
            r, c = rc(n)
            ring, axis, step = edge(r, c)
            if ring == 0:
                stop = (end[(axis, step)], c) if axis == "r" else (r, end[(axis, step)])
                points = [("F.Cu", *at(r, c)), ("F.Cu", *at(*stop))]
            else:
                gap = (r + step * 0.5, c + 0.5) if axis == "r" else (r + 0.5, c + step * 0.5)
                stop = (end[(axis, step)], gap[1]) if axis == "r" else (gap[0], end[(axis, step)])
                points = [("F.Cu", *at(r, c)), ("F.Cu", *at(*gap)), ("F.Cu", *at(*stop))]
            tip = fanned(stop, axis, step)
            points = points + [("F.Cu", *at(*tip))]
            if nets[n] in planes and nets[n] in ("GND", "+3V3"):
                # a supply ball of the outer two rings: at the fan's end, a via of its own down to the plane
                router.width = 0.2
                router.lay(nets[n], points + [("B.Cu", *at(*tip))], label=f"{ref}.{n} to its plane")
                self.joined.add((ref, n))
                continue
            router.width = BGA_TRACK
            router.lay(nets[n], points, label=f"{ref}.{n} escape")
            self.fan[(ref, n)] = (at(*tip), [q[1:] for q in points])
            self.leads.append((nets[n], [q[1:] for q in points]))
        router.width, router.via, router.drill = before
        self.bga_at = at

    def plan_around(self, ref, under, spread, need=0.4, pitch=0.8):
        """How the fan-out of chip `ref` changes for capacitors placed by put_beside. Returns {pin: (how, value)}.

        "own":   the capacitor's pin. value is the centre of the capacitor's pad: a straight track goes there.
        "round": a pin that faces the capacitor's body. Its track runs along the row of pads, in the lane between
                 the pads and the capacitor, to past the capacitor's far end. value is those two corner points.
        "limit": a pin on the other side, towards the middle of the edge. Its track would have spread into the
                 capacitor, so it ends at value (mm along the edge from the chip's centre) instead, and the pins
                 after it move up in turn, keeping `pitch` between track ends, until the usual spread has room.
        `need` is the distance kept from track centre to the capacitor's pads: 0.2 clearance, 0.1 half a track, 0.1 spare.
        Not handled, and reported by an exception: more than one pin facing the capacitor's body (the lane takes
        one track), or a pin with a fan-out track too close to the capacitor's pad on the side towards the middle.
        """
        plan = {}
        fp = self.placed[ref]
        cx, cy = boardlib.xy(fp.GetPosition())

        def extent(p, axis):                                 # a pad's (low, high) along x (axis 0) or y (axis 1)
            b = p.GetBoundingBox()
            return (mm(b.GetLeft()), mm(b.GetRight())) if axis == 0 else (mm(b.GetTop()), mm(b.GetBottom()))

        for (chip, number), cap in self.beside.items():
            if chip != ref:
                continue
            pin = self.pad(ref, number)
            px, py = boardlib.xy(pin.GetPosition())
            a = 1 if abs(px - cx) > abs(py - cy) else 0      # the axis along the pin's edge: 1 (y) for the left and right edges
            centre = (cx, cy)
            out_sign = math.copysign(1, (px, py)[1 - a] - centre[1 - a])
            mine = next(p for p in self.placed[cap].Pads() if p.GetNetname() == pin.GetNetname())
            other = next(p for p in self.placed[cap].Pads() if p.GetNetname() != pin.GetNetname())
            v0 = (px, py)[a] - centre[a]
            side = math.copysign(1, boardlib.xy(other.GetPosition())[a] - boardlib.xy(mine.GetPosition())[a])   # which way the capacitor extends
            near = min(side * (e - centre[a]) for e in extent(mine, a))                        # in mm along the edge, counted in that direction
            far = max(side * (e - centre[a]) for p in (mine, other) for e in extent(p, a))
            row = max(out_sign * (e - centre[1 - a]) for e in extent(pin, 1 - a))              # outer edge of the chip's pads
            inner = min(out_sign * (e - centre[1 - a]) for p in (mine, other) for e in extent(p, 1 - a))
            lane = (row + inner) / 2
            plan[number] = ("own", boardlib.xy(mine.GetPosition()))

            def spot(u, v):                                  # (out from the centre, along the edge) -> board coordinates
                return (cx + out_sign * u, cy + v) if a == 1 else (cx + v, cy + out_sign * u)

            inside, facing = [], []
            for p in fp.Pads():
                box = p.GetBoundingBox()
                if p.GetNumber() == number or not p.GetNumber() or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or not p.GetNetname() \
                        or p.GetNetname().startswith("unconnected-") or (mm(box.GetWidth()) > 1.5 and mm(box.GetHeight()) > 1.5):
                    continue
                q = boardlib.xy(p.GetPosition())
                if (abs(q[0] - cx) > abs(q[1] - cy)) != (a == 1) or math.copysign(1, q[1 - a] - centre[1 - a]) != out_sign:
                    continue                                 # on another edge
                v = q[a] - centre[a]
                if under is not None and p.GetNetname() == under.GetNetname() and abs(v) < mm(under.GetBoundingBox().GetWidth()) / 2 - 0.45:
                    continue                                 # joined to the pad underneath: no fan-out track
                if side * v > side * v0:
                    if side * v < far + need:
                        facing.append((p.GetNumber(), v))
                else:
                    inside.append((side * v, p.GetNumber()))
            if len(facing) > 1 or (facing and inner - row < 0.2 + 2 * 0.2):
                raise RuntimeError(f"{ref}: no way round {cap} for pins {[n for n, _ in facing]}")
            for n, v in facing:
                plan[n] = ("round", [spot(lane, v), spot(lane, side * (far + need))])
            limit = near - need
            for s, n in sorted(inside, reverse=True):
                if s > near - 0.3:
                    raise RuntimeError(f"{ref}: pin {n} is too close to {cap} for a track straight out")
                if s * spread > limit:
                    plan[n] = ("limit", side * limit)
                limit = min(s * spread, limit) - pitch
        return plan

    def terminals(self, net):
        """Every place `net` must reach: (start point, pad or None, polyline of copper already attached)."""
        out = []
        for ref, fp in self.placed.items():
            for pad in fp.Pads():
                if pad.GetNetname() != net or not pad.GetNumber() or (ref, pad.GetNumber()) in self.joined:
                    continue
                if pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD and (ref, pad.GetNumber()) not in self.fan:
                    out.append((("F.Cu", *boardlib.xy(pad.GetPosition())), (ref, pad.GetNumber()), []))
                elif (ref, pad.GetNumber()) in self.fan:
                    point, line, *layer = self.fan[(ref, pad.GetNumber())]
                    out.append(((layer[0] if layer else "F.Cu", *point), (ref, pad.GetNumber()), line))
                elif not (ref.startswith("Q") and mm(pad.GetBoundingBox().GetWidth()) * mm(pad.GetBoundingBox().GetHeight()) > 12):
                    out.append((("F.Cu", *boardlib.xy(pad.GetPosition())), (ref, pad.GetNumber()), []))   # (a MOSFET's drain pad sits in a copper area)
        seen, unique = set(), []
        for t in out:                                        # a part's stacked pads count once
            if (round(t[0][1], 2), round(t[0][2], 2)) not in seen:
                seen.add((round(t[0][1], 2), round(t[0][2], 2)))
                unique.append(t)
        return unique

    @staticmethod
    def plane_reaches(net, x, y):
        """Is there a plane of this net under this spot? (See power_copper for where each plane lies.)"""
        left, right = BARRIER_X
        strip = (x < AMP_STRIP[0] - 0.4 and y < AMP_STRIP[1] - 0.4) or (x < 86.0 and y < AMP_STRIP[2] - 0.4)      # 3.3 V under the amplifiers
        entry = 17.6 < x < 40.4 and y > H0 + 2.6 or 17.6 < x < 63.0 and y > H - 3.4      # the battery entry's 3.3 V island and its strip
        battery = (x < 57.0 or (x < 83.0 and y < 13.5) or (x < 76.0 and y < 20.0) or (x < 69.0 and y < 27.0) or (x < 84.0 and 51.0 < y < H0 + 11.0)
                   or (x < 62.0 and y > 51.0)) and not (x < AMP_STRIP[0] + 1.0 and y < AMP_STRIP[1] + 1.0) and y > AMP_STRIP[2] + 1.0 \
            and not (15.0 < x < 43.0 and y > H0) and not (15.0 < x < 64.0 and y > H - 6.0)
        logic = strip or ((x > 85.6 or (x > 78.6 and y > 16.1) or (x > 71.6 and y > 22.6) or (x > 59.6 and y > 29.6) or (x > 64.6 and y > H0 + 13.6))
                          and not (x < 86.6 and 48.4 < y < H0 + 13.6) and not (x < 64.6 and y > 48.4))
        fx, fy = FPGA
        core = (fx - 2.6 < x < fx + 3.4 and fy - 2.6 < y < fy + 2.6) or (fx - 6.0 < x < fx - 2.0 and fy + 0.6 < y < fy + 2.4) \
            or (111.0 <= x < fx - 5.6 and fy + 0.6 < y < fy + 2.4) or (90.5 < x < 111.0 and fy + 0.6 < y < 99.0)
        return {"VBUS": battery, "+3V3": x < left - 0.5 and (logic or entry), "GND": x < left - 0.5,
                "GND_F": x > right + 0.5, "+5V_F": x > right + 0.5, "+1V1": core}[net]

    def to_planes(self, router):
        """Every pad on a plane net gets its own via down to the plane, beside it."""
        for net in PLANES:
            self.refresh(router, net)                        # what the last net laid, and the hand-laid sense pairs, widened if at battery voltage
            points, owner = [], {}
            for start, (ref, number), line in self.terminals(net):
                pad = self.pad(ref, number)
                if pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                    continue                                 # a through-hole pad reaches every layer already
                if not self.plane_reaches(net, start[1], start[2]):
                    self.off_plane.append((net, start, (ref, number), line))
                    continue                                 # no plane here: this one is routed like a signal, below
                if router.has_via(net, *boardlib.xy(pad.GetPosition())):
                    continue
                points.append(start[1:])
                owner[start[1:]] = (start, (ref, number), line or [boardlib.xy(pad.GetPosition())] * 2)
            before = router.width
            router.width = WIDE if net in ("VBUS",) else 0.3
            tips = [q for q in points if len(owner[q][2]) > 2]             # ends of fan-out tracks: the via may sit right there
            failed = router.vias_near(net, tips, reach=2.5, keep=0.0) + router.vias_near(net, [q for q in points if q not in tips], reach=3.5, keep=0.85)
            if failed:
                failed = router.vias_near(net, failed, reach=6.0, keep=0.85)     # look further before giving up
            router.width = before
            print(f"  {net}: {len(points) - len(failed)} of {len(points)} pads given a via to the plane")
            for point in failed:                             # no room for a via: a track to the net's other copper instead
                self.off_plane.append((net, *owner[point]))

    def bus_capacitor_ground_vias(self, router, want=4, reach=3.0):
        """Each ceramic capacitor beside a half-bridge gets more vias from its ground pad down to the ground plane.

        These capacitors supply the current of each switching edge. It comes back through the ground plane and up
        to the capacitor's ground pad; with one via, that one via is the whole path. to_planes has given each pad
        one. Here two more points on the pad (a quarter of its length either side of the middle) and the middle
        again each get a via with a short track, so that `want` are within `reach` mm: check.py counts them.
        """
        short = []
        for ref, (group, note, _) in self.notes.items():
            if not note.startswith("close to half-bridge"):
                continue
            pad = next(p for p in self.placed[ref].Pads() if p.GetNetname() == "GND")
            (x, y), box = boardlib.xy(pad.GetPosition()), pad.GetBoundingBox()
            wide = mm(box.GetWidth()) > mm(box.GetHeight())
            step = max(mm(box.GetWidth()), mm(box.GetHeight())) / 4
            before, router.width = router.width, 0.3
            for k in (-1, 1, 0):
                router.vias_near("GND", [(x + k * step, y) if wide else (x, y + k * step)], reach=reach - step, keep=0.85)
            router.width = before
            have = sum(1 for vx, vy in router.vias_of("GND") if math.hypot(vx - x, vy - y) <= reach)
            if have < want:
                short.append(f"{ref} has {have}")
        if short:
            self.problems.append(f"GND: fewer than {want} ground vias within {reach} mm of a bus capacitor's pad: " + ", ".join(short))

    def decouple_first(self, router):
        """Before anything else takes the room: each of these supply pins gets a track to its own capacitor,
        and the capacitor's supply pad gets its via to the plane."""
        chips = [r for r, (g, n, v) in self.notes.items() if v == "ADS7038"]
        jobs = [("U1", "26", self.ref_of("driver", "CVREF"))]
        for i, chip in enumerate(chips):
            jobs += [(chip, "7", self.ref_of("sense", f"AVDD capacitor, converter {i + 1}")),
                     (chip, "10", self.ref_of("sense", f"DVDD capacitor, converter {i + 1}"))]
        for chip, pin, cap in jobs:
            net = self.pad(chip, pin).GetNetname()
            cap_pad = next(p for p in self.placed[cap].Pads() if p.GetNetname() == net)
            cx, cy = boardlib.xy(cap_pad.GetPosition())
            router.width = 0.3
            failed = router.vias_near(net, [(cx, cy)], reach=3.5, keep=0.85)
            ix, iy = router.grid.cell(cx, cy)
            if (chip, pin) in self.beside:
                # fan_out has joined this pin to its capacitor already. The capacitor's ground pad gets its via now
                # too, while there is still room close by: the current the pin draws comes back through it.
                ground = next(p for p in self.placed[cap].Pads() if p.GetNetname() != net)
                failed += router.vias_near(ground.GetNetname(), [boardlib.xy(ground.GetPosition())], reach=2.5, keep=0.85)
                self.joined.add((cap, ground.GetNumber()))
                router.width = SIGNAL
                self.joined |= {(chip, pin), (cap, cap_pad.GetNumber())}
                if failed:
                    self.problems.append(f"{net}: no via for {cap}")
                continue
            try:
                router.route(net, ("F.Cu", *self.fan[(chip, pin)][0]), {("F.Cu", ix, iy): (cx, cy)}, label=f"{chip}.{pin} to its capacitor {cap}", width=0.3)
            except RuntimeError:
                self.problems.append(f"{net}: could not join {chip}.{pin} to {cap}")
            router.width = SIGNAL
            self.joined |= {(chip, pin), (cap, cap_pad.GetNumber())}
            if failed:
                self.problems.append(f"{net}: no via for {cap}")
        print(f"  {len(jobs)} supply pins joined to their own capacitors first")
        # Two of the gate driver's own capacitors sit in the most crowded part of the board, where every gate, sense
        # and logic track converges on the driver. Left to the general "a via for every plane pad" step, which runs
        # after the signals, the ground pad of one and the battery pad of the other found no room once the six
        # shunt sense tracks were added on 2026-11-25. Their plane vias go in now, while there is room right beside
        # each pad. Only these two: giving every capacitor of the driver its vias first fenced in a PH_C track.
        early = 0
        for note in EARLY_PLANE_VIAS:
            ref = self.ref_of("driver", note)
            for pad in self.placed[ref].Pads():
                net = pad.GetNetname()
                if net not in PLANES or not self.plane_reaches(net, *boardlib.xy(pad.GetPosition())):
                    continue
                router.width = WIDE if net == "VBUS" else 0.3
                x, y = boardlib.xy(pad.GetPosition())
                first = EARLY_PLANE_VIAS[note] and (x + EARLY_PLANE_VIAS[note][0], y + EARLY_PLANE_VIAS[note][1])
                if first and router.line_is_clear(net, "F.Cu", (x, y), first) and all(
                        router.line_is_clear(net, L, first, (first[0] + 0.05, first[1]), width=router.via) for L in boardlib.COPPER):
                    router.via_at(net, *first)
                    router.lay(net, [("F.Cu", x, y), ("F.Cu", *first)], label=f"{net} to its plane")
                    self.joined.add((ref, pad.GetNumber()))
                    early += 1
                    print(f"  {ref}.{pad.GetNumber()}: plane via at its chosen place")
                    continue
                if not router.vias_near(net, [boardlib.xy(pad.GetPosition())], reach=1.6, keep=0.85):
                    self.joined.add((ref, pad.GetNumber()))
                    early += 1
        router.width = SIGNAL
        print(f"  {early} pads of the gate driver's capacitors given their plane vias first")

    def route_signals(self, router):
        nets = sorted({p.GetNetname() for fp in self.placed.values() for p in fp.Pads() if p.GetNetname()} - set(PLANES))

        def span(net):
            pts = [t[0][1:] for t in self.terminals(net)]
            return max(math.hypot(a[0] - b[0], a[1] - b[1]) for a in pts for b in pts) if len(pts) > 1 else 0

        done = total = 0
        for net in sorted(nets, key=span):
            terms = self.terminals(net)
            if len(terms) < 2:
                continue
            width = WIDE if is_wide(net) else SIGNAL
            terms.sort(key=lambda t: (t[0][1], t[0][2]))
            connected = [terms[0]]
            for t in terms[1:]:
                if LIMIT and total >= LIMIT:
                    break
                total += 1
                waiting = [u for u in terms if u not in connected]
                copper = router.anchors(net, skip={u[1] for u in terms})
                for start, _, line in connected:              # pads already joined count as copper to aim for
                    ix, iy = router.grid.cell(start[1], start[2])
                    copper[("F.Cu", ix, iy)] = (start[1], start[2])
                goals = {k: v for k, v in copper.items() if not any(self.near(v, u[2]) for u in waiting)}
                try:
                    router.route(net, t[0], goals, label=f"{net}: {t[1][0]}.{t[1][1]}", width=width)
                    connected.append(t); done += 1
                except RuntimeError:
                    self.failed.append((net, t, width))
                if total % 20 == 0:
                    print(f"    ... {done} of {total} so far", flush=True)
        print(f"  signals: {done} of {total} connections routed")

    def route_off_plane(self, router):
        """Pads of a plane net that sit where the plane is not: a track back to where it is."""
        done = 0
        everything = {(r, p.GetNumber()) for r, fp in self.placed.items() for p in fp.Pads()}
        for net, start, (ref, number), line in self.off_plane:
            self.refresh(router, net)                        # each track laid here must be seen, widened, by the next
            copper = router.anchors(net, skip=everything)
            goals = {k: v for k, v in copper.items() if self.plane_reaches(net, v[0], v[1]) and not self.near(v, line, 0.6)}
            try:
                router.route(net, start, goals, label=f"{net}: {ref}.{number} to its plane", width=0.3 if net == "VBUS" else (WIDE if net in SUPPLY_TRACKS else SIGNAL))   # (+1V1 wide since 2026-12-06)
                done += 1
            except RuntimeError:
                self.problems.append(f"{net}: could not bring {ref}.{number} to its plane")
        print(f"  pads away from their plane: {done} of {len(self.off_plane)} routed back to it")

    def retry(self, router):
        """A second go at whatever failed, now that the rest of the net's copper exists to aim for."""
        everything = {(r, p.GetNumber()) for r, fp in self.placed.items() for p in fp.Pads()}
        done = 0
        for net, t, width in self.failed:
            others = [u for u in self.terminals(net) if u[1] != t[1]]
            copper = router.anchors(net, skip=everything)
            for start, _, line in others:
                ix, iy = router.grid.cell(start[1], start[2])
                copper[("F.Cu", ix, iy)] = (start[1], start[2])
            goals = {k: v for k, v in copper.items() if not self.near(v, t[2])}
            starts = [t[0]]
            if len(t[2]) >= 2:           # a fan-out track boxed in at its end: try again from further out along its own line
                (ax, ay), (bx, by) = t[2][-2], t[2][-1]
                length = math.hypot(bx - ax, by - ay)
                starts += [("F.Cu", bx + (bx - ax) / length * extra, by + (by - ay) / length * extra) for extra in (1.2, 2.4, 3.6)]
            for start in starts:
                try:
                    if start is not t[0]:
                        if not router.line_is_clear(net, "F.Cu", t[0][1:], start[1:], SIGNAL):
                            self.problems.append(f"{net}: could not reach {t[1][0]}.{t[1][1]}")
                            break                                # something is in the way further out: give up on this one
                        router.lay(net, [t[0], start], label=f"{net}: {t[1][0]}.{t[1][1]} led further out")
                        self.leads.append((net, [t[0][1:], start[1:]]))
                    router.route(net, start, goals, label=f"{net}: {t[1][0]}.{t[1][1]} (second try)", width=width)
                    done += 1
                    break
                except RuntimeError:
                    continue
            else:
                self.problems.append(f"{net}: could not reach {t[1][0]}.{t[1][1]}")
        print(f"  second tries: {done} of {len(self.failed)} routed")

    def stitch(self, router, pitch=6.0):
        """Extra ground vias on a coarse grid, so no patch of ground fill on the front or back is left on its own."""
        left, right = BARRIER_X
        for net, x0, x1 in (("GND", 60.0, left - 2.0), ("GND_F", right + 2.0, W - 2.0)):
            points = [(x0 + i * pitch, 2.5 + j * pitch) for i in range(int((x1 - x0) / pitch) + 1) for j in range(int((H - 5.0) / pitch) + 1)]
            failed = router.vias_near(net, points, reach=2.5, keep=0.0, track=False)
            print(f"  {net}: {len(points) - len(failed)} stitching vias")

    @staticmethod
    def near(point, line, limit=0.15):
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            vx, vy = bx - ax, by - ay
            t = max(0, min(1, ((point[0] - ax) * vx + (point[1] - ay) * vy) / (vx * vx + vy * vy or 1)))
            if math.hypot(point[0] - ax - t * vx, point[1] - ay - t * vy) < limit:
                return True
        return False

    # ---------------------------------------------------------- printed names
    def label_parts(self, sizes=((1.0, 0.15), (0.8, 0.12)), distances=(0.05, 0.3, 0.6, 1.0, 1.5, 2.0, 2.6, 3.2), gap=0.15, rim=0.5):
        """Put each part's printed name (its "reference", such as R12) where it can be read.

        The names are printed in ink on the front (the "silkscreen"). A name is tried above, below, left
        and right of its part, level and turned a quarter turn, at each of `distances` (mm from the part's
        outline) in turn, and takes the first place where its box is at least `gap` clear of every pad and
        every other printed line or name, outside every part's outline (so no name ends up under a part), and
        `rim` inside the board edge. If nothing fits at 1.0 mm tall the text is shrunk once, to 0.8 mm tall
        with 0.12 mm lines. No reference, design decision: none of the three fabricators' pages read for
        docs/reference/fabricators gives a smallest silkscreen text. A name that still finds no place is
        not printed, and is listed in self.hidden: the part can still be found from the drawing.
        Does not move or cover anything else printed, so the pin 1 and polarity marks stay as they are.
        """
        def box_of(item):
            b = item.GetBoundingBox()
            return (mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom()))

        def union(boxes):
            return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))

        def grown(b):
            return (b[0] - gap, b[1] - gap, b[2] + gap, b[3] + gap)

        taken, outline = [], {}
        for ref, fp in self.placed.items():
            yard = [box_of(g) for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_CrtYd]      # the courtyard: the room a part needs
            pads = [box_of(p) for p in fp.Pads()]
            outline[ref] = union(yard or pads)
            # a name may come right up to a part's outline, but keeps `gap` from pads and from other ink
            taken += [outline[ref]] + [grown(b) for b in pads + [box_of(g) for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_SilkS]]

        def free(b):
            if b[0] < rim or b[1] < rim or b[2] > W - rim or b[3] > H - rim:
                return False
            return not any(b[0] < t[2] and t[0] < b[2] and b[1] < t[3] and t[1] < b[3] for t in taken)

        def natural(ref):
            return (ref.rstrip("0123456789"), int("0" + ref[len(ref.rstrip("0123456789")):]))

        waiting = sorted(self.placed, key=natural)
        for height, line in sizes:
            for distance in distances:
                for ref in list(waiting):
                    name = self.placed[ref].Reference()
                    name.SetLayer(pcbnew.F_SilkS); name.SetVisible(True); name.SetKeepUpright(False)
                    name.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); name.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
                    name.SetTextSize(pcbnew.VECTOR2I(MM(height), MM(height))); name.SetTextThickness(MM(line))
                    x0, y0, x1, y1 = outline[ref]
                    for turned in (False, True):
                        name.SetTextAngle(pcbnew.EDA_ANGLE(90 if turned else 0, pcbnew.DEGREES_T))
                        name.SetPosition(boardlib.pt((x0 + x1) / 2, (y0 + y1) / 2))
                        b = box_of(name)                     # KiCad's own measure of the text, at this size and angle
                        w, h = b[2] - b[0], b[3] - b[1]
                        slide_x, slide_y = max(0.0, (x1 - x0 - w) / 2), max(0.0, (y1 - y0 - h) / 2)
                        spots = [((x0 + x1) / 2 + s * slide_x, y0 - distance - h / 2) for s in (0, -1, 1)]       # above
                        spots += [((x0 + x1) / 2 + s * slide_x, y1 + distance + h / 2) for s in (0, -1, 1)]      # below
                        spots += [(x0 - distance - w / 2, (y0 + y1) / 2 + s * slide_y) for s in (0, -1, 1)]      # left
                        spots += [(x1 + distance + w / 2, (y0 + y1) / 2 + s * slide_y) for s in (0, -1, 1)]      # right
                        spot = next((s for s in spots if free((s[0] - w / 2, s[1] - h / 2, s[0] + w / 2, s[1] + h / 2))), None)
                        if spot:
                            name.SetPosition(boardlib.pt(*spot))
                            taken.append(grown(box_of(name)))
                            waiting.remove(ref)
                            break
        # Next to last: inside the part's own outline but clear of its body and pads. A D2PAK's outline runs from the tips
        # of its leads to the end of its tab, and between two of them (columns 12 mm apart) nothing fits outside; the
        # bare board between its two leads, beyond the body, is still free (2026-11-27).
        height, line = sizes[-1]
        for ref in list(waiting):
            fp = self.placed[ref]
            body = [box_of(g) for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_Fab]
            if not body:
                continue
            own = [outline[ref]]
            blocked = [b for b in taken if b not in own] + [grown(union(body))]
            name = fp.Reference()
            name.SetTextSize(pcbnew.VECTOR2I(MM(height), MM(height))); name.SetTextThickness(MM(line))
            x0, y0, x1, y1 = outline[ref]
            found = None
            for turned in (False, True):
                name.SetTextAngle(pcbnew.EDA_ANGLE(90 if turned else 0, pcbnew.DEGREES_T))
                b = box_of(name)
                w, h = b[2] - b[0], b[3] - b[1]
                steps = [(x0 + w / 2 + i * 0.1, y0 + h / 2 + j * 0.1) for i in range(int((x1 - x0 - w) / 0.1) + 1) for j in range(int((y1 - y0 - h) / 0.1) + 1)]
                for sx, sy in sorted(steps, key=lambda s: math.hypot(s[0] - (x0 + x1) / 2, s[1] - (y0 + y1) / 2)):
                    box = (sx - w / 2, sy - h / 2, sx + w / 2, sy + h / 2)
                    if not any(box[0] < q[2] and q[0] < box[2] and box[1] < q[3] and q[1] < box[3] for q in blocked):
                        found = (sx, sy)
                        break
                if found:
                    break
            if found:
                name.SetPosition(boardlib.pt(*found))
                taken.append(grown(box_of(name)))
                waiting.remove(ref)
        for ref in waiting:                                  # last resort
            self.placed[ref].Reference().SetVisible(False)
        self.hidden = waiting

    # ---------------------------------------------------------- loose ends
    def tidy_tracks(self, close=0.002):
        """Leave no track end joined to nothing, so that KiCad's "track has unconnected end" warning means something.

        Two things are put right, both left behind by the way the board is routed:

        1. A fan-out or lead-out track is laid before anything is routed, to a point chosen in advance. The
           router may then join it part-way along, and the rest of it, past the last join, is a stub that
           leads nowhere. A stub is not wanted: it is copper that does nothing, and on a sensitive net it
           picks up interference like a short aerial. Each such track is cut back to its last join. Only
           the tracks recorded in self.leads are cut, and never on a net that has a copper area, where
           the area itself is the join. Any other loose end is left for KiCad to report, because it would
           mean a routing step has lost track of what it joined.
        2. Where a track ends on the middle of another (a T), the other track is cut in two at that point.
           The copper is the same. KiCad's test looks for something at each end of a track, and with a very
           short last piece it could not tell the two ends apart unless the T was a real corner point.
        """
        zone_nets = {z.GetNetname() for z in self.board.Zones()}

        def along(p, a, b):
            """(distance of p from the line a to b, how far from a its nearest point is, that line's length), in mm."""
            vx, vy = b[0] - a[0], b[1] - a[1]
            length = math.hypot(vx, vy)
            t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (length * length or 1)))
            return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy), t * length, length

        def on_lead(track):
            ends = (boardlib.xy(track.GetStart()), boardlib.xy(track.GetEnd()))
            return any(net == track.GetNetname() and all(any(along(e, p, q)[0] <= close for p, q in zip(line, line[1:])) for e in ends)
                       for net, line in self.leads)

        def group():
            tracks, vias = {}, {}
            for t in self.board.GetTracks():
                if t.GetClass() == "PCB_VIA":
                    vias.setdefault(t.GetNetname(), []).append(t)
                elif t.GetClass() == "PCB_TRACK":
                    tracks.setdefault((t.GetNetname(), t.GetLayer()), []).append(t)
            return tracks, vias

        pads = {}
        for fp in self.placed.values():
            for p in fp.Pads():
                pads.setdefault(p.GetNetname(), []).append(p)

        cut = removed = 0
        changed = True
        while changed:
            changed = False
            tracks, vias = group()
            for (net, layer), same in tracks.items():
                if not net or net in zone_nets:
                    continue
                for t in [t for t in same if on_lead(t)]:
                    for a, b, set_end in ((t.GetStart(), t.GetEnd(), t.SetEnd), (t.GetEnd(), t.GetStart(), t.SetStart)):
                        a_mm, b_mm = boardlib.xy(a), boardlib.xy(b)
                        length = math.hypot(b_mm[0] - a_mm[0], b_mm[1] - a_mm[1])
                        joins = []                           # (how far from a, the point) of everything on this net that touches the track
                        for o in same:
                            if o.m_Uuid == t.m_Uuid:
                                continue
                            o_ends = (o.GetStart(), o.GetEnd())
                            for q in o_ends:
                                d, far, _ = along(boardlib.xy(q), a_mm, b_mm)
                                if d <= close:
                                    joins.append((far, pcbnew.VECTOR2I(q.x, q.y)))
                            for far, q in ((length, b), (0.0, a)):       # this track's own end resting on the other
                                if along(boardlib.xy(q), boardlib.xy(o_ends[0]), boardlib.xy(o_ends[1]))[0] <= close:
                                    joins.append((far, pcbnew.VECTOR2I(q.x, q.y)))
                        for v in vias.get(net, []):
                            d, far, _ = along(boardlib.xy(v.GetPosition()), a_mm, b_mm)
                            if d <= mm(v.GetWidth(pcbnew.F_Cu)) / 2 - 0.05:
                                joins.append((far, None))
                        for p in pads.get(net, []):
                            if not p.IsOnLayer(layer):
                                continue
                            d, far, _ = along(boardlib.xy(p.GetPosition()), a_mm, b_mm)
                            at = boardlib.pt(a_mm[0] + (b_mm[0] - a_mm[0]) * far / (length or 1), a_mm[1] + (b_mm[1] - a_mm[1]) * far / (length or 1))
                            joins += [(f, None) for f, q in ((far, at), (0.0, a), (length, b)) if p.HitTest(q, 0)]
                        furthest = max(joins, key=lambda j: j[0], default=(0.0, None))
                        if furthest[0] >= length - close:
                            continue                         # something joins at this end: nothing to cut
                        if furthest[0] <= close:
                            self.board.Remove(t); removed += 1
                        else:
                            point = furthest[1] or boardlib.pt(a_mm[0] + (b_mm[0] - a_mm[0]) * furthest[0] / length,
                                                               a_mm[1] + (b_mm[1] - a_mm[1]) * furthest[0] / length)
                            set_end(point); cut += 1
                        changed = True
                        break
                    if changed:
                        break
                if changed:
                    break

        split = 0
        tracks, _ = group()
        for (net, layer), same in tracks.items():
            if not net:
                continue
            points = [pcbnew.VECTOR2I(q.x, q.y) for t in same for q in (t.GetStart(), t.GetEnd())]
            work = list(same)
            while work:
                o = work.pop()
                a_mm, b_mm = boardlib.xy(o.GetStart()), boardlib.xy(o.GetEnd())
                for q in points:
                    d, far, length = along(boardlib.xy(q), a_mm, b_mm)
                    if d <= close and 0.01 < far < length - 0.01:
                        rest = pcbnew.PCB_TRACK(self.board)
                        rest.SetStart(q); rest.SetEnd(o.GetEnd()); rest.SetWidth(o.GetWidth()); rest.SetLayer(layer); rest.SetNet(o.GetNet())
                        o.SetEnd(q)
                        self.board.Add(rest)
                        work += [o, rest]; split += 1
                        break
        if cut or removed or split:
            print(f"  loose ends: {cut} lead-out tracks cut back to their last join, {removed} unused pieces removed, {split} tracks cut in two at a T")

    def prune_dead_ends(self, near=0.01):
        """Remove track pieces that lead nowhere, until none is left.

        A hand-laid start (amplifier_outputs) can be left partly unused when the router joins the net at a point
        along it and goes another way: the rest of it then ends in nothing (KiCad calls it "dangling"). A piece goes
        when one of its ends touches no pad, via, other track or copper area of its own net. Copper areas count by
        their outline (they may not be poured yet): the negotiating router takes a net's copper area as a place a
        route may end, and on 2026-11-27 the driver's three phase-sense tracks, which end in the phase islands, were
        cut away whole once vias were pruned too (below).
        """
        areas = {}
        for z in self.board.Zones():
            if not z.GetIsRuleArea():
                for L in z.GetLayerSet().Seq():
                    areas.setdefault((z.GetNetname(), L), []).append(z)
        while True:
            tracks = [t for t in self.board.GetTracks() if t.GetClass() == "PCB_TRACK"]
            ends = {}
            for t in tracks:
                for e in (t.GetStart(), t.GetEnd()):
                    ends.setdefault(t.GetNetname(), []).append((mm(e.x), mm(e.y), t))
            vias = {}
            for v in self.board.GetTracks():
                if v.GetClass() == "PCB_VIA":
                    vias.setdefault(v.GetNetname(), []).append((mm(v.GetPosition().x), mm(v.GetPosition().y), mm(v.GetWidth(pcbnew.F_Cu)) / 2))
            pads = {}
            for fp in self.board.GetFootprints():
                for q in fp.Pads():
                    pads.setdefault(q.GetNetname(), []).append(q)

            def held(net, x, y, me):
                if any(abs(x - a) < near and abs(y - b) < near and t is not me for a, b, t in ends.get(net, [])):
                    return True
                if any(math.hypot(x - a, y - b) <= r for a, b, r in vias.get(net, [])):
                    return True
                # the end of one piece resting on the middle of another. Not one it already meets at its OTHER end: a
                # stub 0.04 mm long, left past a join, sat inside the rounded end of the track it hangs from (2026-11-27).
                (sx, sy), (ex, ey) = boardlib.xy(me.GetStart()), boardlib.xy(me.GetEnd())
                other_end = (ex, ey) if math.hypot(sx - x, sy - y) < near else (sx, sy)
                for t in tracks:
                    if t is not me and t.GetNetname() == net and t.GetLayer() == me.GetLayer() and t.HitTest(boardlib.pt(x, y), MM(near)) \
                            and not t.HitTest(boardlib.pt(*other_end), MM(near)):
                        return True
                if any(z.Outline().Contains(boardlib.pt(x, y)) for z in areas.get((net, me.GetLayer()), [])):
                    return True
                return any(q.HitTest(boardlib.pt(x, y)) and q.IsOnLayer(me.GetLayer()) for q in pads.get(net, []))

            dead = [t for t in tracks if not all(held(t.GetNetname(), mm(e.x), mm(e.y), t) for e in (t.GetStart(), t.GetEnd()))]
            # A via that reaches copper of its net on one layer only leads nowhere either (KiCad: "via is not connected
            # or connected on only one layer"). Seen on 2026-11-27: the router dropped one beside PH_C's island on the
            # back, just outside its outline, and reached the net another way. Copper areas count here, by outline:
            # a via inside an area's outline is taken as joined to it. Plane nets are left alone (stitching vias).
            for v in [v for v in self.board.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetname() not in PLANES]:
                net, at = v.GetNetname(), v.GetPosition()
                radius = v.GetWidth(pcbnew.F_Cu) // 2
                layers = {tr.GetLayer() for tr in tracks if tr.GetNetname() == net and tr.HitTest(at, radius)}
                for z in self.board.Zones():
                    if z.GetNetname() == net and not z.GetIsRuleArea() and z.Outline().Contains(at):
                        layers |= set(z.GetLayerSet().Seq())
                for q in pads.get(net, []):
                    if q.HitTest(at, radius):
                        layers |= {L for L in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu) if q.IsOnLayer(L)}
                if len(layers) < 2:
                    dead.append(v)
                    print(f"  loose ends: via on {net} at ({mm(at.x):.2f}, {mm(at.y):.2f}) reaches copper on {len(layers)} layer(s) only: removed", flush=True)
            if not dead:
                return
            for t in dead:
                self.board.Remove(t)

    def save(self, final=False):
        # Once, at the first save. (Until 2026-12-06 the test was "no rule area on the board yet"; since 2026-11-29 the
        # FPGA's ball grid is a rule area drawn before any save, so this step was never reached. Found while adding the
        # mounting holes' rule areas.)
        if not getattr(self, "hv_cleared", False):
            self.hv_cleared = True
            self.clear_plane_round_hv_vias()
        self.tidy_tracks()
        self.prune_dead_ends()
        # overlaps, tiny pieces and sharp joins (tools/router/tidy.py): untidiness a factory's design check may flag
        sys.path.insert(0, str(HERE / "../../tools/router"))
        import tidy
        for _ in range(5):          # collapsing one tiny piece can leave another: repeat until nothing changes (five tries at most)
            before = tidy.measure(self.board)
            done = tidy.tidy(self.board)
            self.prune_dead_ends()
            after = tidy.measure(self.board)
            print(f"  tidy: overlaps, tiny pieces, sharp joins {before} -> {after}; {done}", flush=True)
            if after == before or after == (0, 0, 0):
                break
        # KiCad's zone filler asks the board's connection data which vias belong to which copper. On a board made
        # by script that data is stale until rebuilt, and the filler then cut a 0.5 mm moat round every heat via:
        # the 25 vias under a MOSFET touched neither the island on the back nor the supply plane, and the motor's
        # current was left with a 0.2 mm track. Rebuilding first gives solid copper round same-net vias.
        self.board.BuildConnectivity()
        boardlib.refill_zones(self.board)
        pcbnew.SaveBoard(str(BOARD), self.board)
        if final:
            # Poured once more, from the file just saved. A board built in memory by script does not keep copper
            # 0.25 mm from a hole that has no copper ring of its own (the USB socket's two locating holes are the
            # first on this board): the pour ran up to the holes' edges, and KiCad's rule check then found eight
            # places too close. The same board read back from its file knows the rule (2026-11-28). check.py's
            # "saved copper is up to date" line pours a third time and compares.
            again = pcbnew.LoadBoard(str(BOARD))
            again.BuildConnectivity()
            boardlib.refill_zones(again)
            pcbnew.SaveBoard(str(BOARD), again)

    def repair(self, router, rounds=3):
        """Ask KiCad what is still unconnected, and route exactly that. Repeat a few times.

        Each step before this one works on its own idea of what is joined to what. KiCad's rule check is the
        referee, so it is asked directly: every pair of items it reports as unconnected gets a track.
        """
        report = HERE / "out" / "repair.json"
        for attempt in range(rounds):
            subprocess.run(["kicad-cli", "pcb", "drc", "--severity-error", "--format", "json", "-o", str(report), str(BOARD)],
                           capture_output=True, timeout=300)
            pairs = json.loads(report.read_text())["unconnected_items"]
            pairs = [p for p in pairs if not all("Zone" in i["description"] for i in p["items"])]
            # the nets the hardware stops run on are tried first, while there is most room (2026-12-06)
            def is_safety(pair):
                d = pair["items"][0]["description"]
                net = d.split("[")[1].split("]")[0] if "[" in d else ""
                return any(fnmatch.fnmatchcase(net, q) for q in SAFETY_NETS)
            pairs.sort(key=lambda pair: not is_safety(pair))
            if not pairs:
                print(f"  repair: nothing left unconnected after {attempt} round(s)")
                return
            done = 0
            for pair in pairs:
                a, b = pair["items"][:2]
                net = a["description"].split("[")[1].split("]")[0]
                layer_of = lambda item: "B.Cu" if "on B.Cu" in item["description"] else "F.Cu"       # noqa: E731
                start = (layer_of(a), a["pos"]["x"], a["pos"]["y"])
                gx, gy = b["pos"]["x"], b["pos"]["y"]
                ix, iy = router.grid.cell(gx, gy)
                layers = ["F.Cu", "B.Cu"] if ("PTH" in b["description"] or "Via" in b["description"]) else [layer_of(b)]
                goals = {(L, ix, iy): (gx, gy) for L in layers}
                try:
                    router.route(net, start, goals, label=f"{net}: repair", width=SIGNAL)
                    done += 1
                except RuntimeError:
                    pass
            print(f"  repair round {attempt + 1}: KiCad listed {len(pairs)} unconnected, {done} routed")
            self.save()
        left = json.loads(report.read_text())["unconnected_items"]
        self.problems.append(f"repair: gave up with {len(left)} still listed")


def main():
    # stages: how long each step took, in order, printed at the end so the slowest step is plain to see
    stages, mark = [], [time.time()]

    def lap(name):
        stages.append(f"{name} {time.time() - mark[0]:.1f}")
        mark[0] = time.time()

    write_rules()
    if RESUME:
        layout = Layout.__new__(Layout)
        layout.board = pcbnew.LoadBoard(str(BOARD))
        layout.placed = {fp.GetReference(): fp for fp in layout.board.GetFootprints()}
        layout.leads, layout.problems, layout.hidden = [], [], []      # lead-out tracks were cut back at the first save
        layout.hv_cleared = True                                       # and the 3.3 V plane cleared round battery-voltage vias
        layout.notes = {ref: (group, note, value) for group, ref, _, value, _, _, _, note in circuit.PARTS}
        print(f"resumed from {BOARD.name}: {len(layout.placed)} parts, {len(layout.board.GetTracks())} tracks and vias")
        print(f"  {layout.drop_ground_leads()} outward tracks taken off the battery switch controller's ground pins")
        if RESUME != "tidy":
            router = layout.router()
            layout.widen_hv(router)
            router.greed, router.exact_estimate, router.fast = GREED, True, True
            layout.repair(router)
            lap("repair")
            layout.stitch(router)
        layout.save(final=True)
        lap("stitching and the final pour")
        print("  seconds by stage: " + ", ".join(stages))
        for problem in layout.problems:
            print("  PROBLEM", problem)
        print(f"{len(layout.problems)} problem(s) left for the next pass")
        return
    layout = Layout()
    layout.place_all()
    layout.label_parts()
    lap("place")
    print(f"placed {len(layout.placed)} parts on a {W:.0f} by {H:.0f} mm board")
    if STOP != "place":
        layout.power_copper()
        lap("power copper")
    if STOP not in ("place", "power"):
        router = layout.router()
        layout.widen_hv(router)
        router.greed = GREED
        router.exact_estimate = True
        router.fast = True
        layout.sense_pairs(router)       # before anything else can take the room between a shunt's pads
        if ROUTER == "greedy":
            layout.amplifier_outputs(router)    # hand-laid lanes the greedy router needed; the negotiator does without
        for ref, fp in layout.placed.items():
            name = fp.GetFPID().GetLibItemName().wx_str()
            if name.startswith("Lattice_caBGA"):
                layout.bga_fan_out(router, ref)
            elif name.startswith("QFN-48") and "EP5.3" in name:
                # the FPGA: every track ends at the same distance. The gate driver's are staggered to make room for vias,
                # but that reaches 2.2 mm further. Spread to 0.8 mm between track ends, the least that lets each have a via.
                layout.fan_out(router, ref, spread=1.6, reach=3.0, levels=1)
            elif name.startswith("QFN-48") and "FT232HQ" in name:
                # The USB bridge: few of its pins are used, so a short fan does. Spread to 0.65 mm between track ends, not the
                # FPGA's 0.8: over so short a reach the outermost tracks of a wider fan lean far enough to come within
                # 0.17 mm of each other (seen 2026-11-28; the board's limit is 0.2).
                layout.fan_out(router, ref, spread=1.3, reach=1.5, levels=1)
            elif name.startswith("QFN-48"):
                layout.fan_out(router, ref, spread=2.0, reach=3.8, levels=3)   # long enough that neighbouring tracks keep their gap
            elif "QFN-16" in name:
                layout.fan_out(router, ref, spread=2.4, reach=1.4)
            elif "DRL0008A" in name:
                # The supply switch-over: 0.5 mm between pins, so no room for a via beside a pad. Each pin is led
                # straight out and the ends spread to 1 mm apart; the vias to the 3.3 V plane then go at the ends.
                layout.fan_out(router, ref, spread=2.0, reach=0.9, levels=1, pad_underneath=False)
            elif "DGX0019A" in name:
                # The battery switch controller (2026-11-29): 0.5 mm between pins, and its sense pins at battery voltage, which
                # keeps 0.6 mm from logic. Every pin led straight out first, so no neighbour's track fences it in at the pad.
                # (levels=1 since 2026-12-06: with two lengths, every other track ran 1.1 mm further and into the parts that now
                # stand beside its sense pins. Its three ground pins get their vias under the chip instead: controller_links.)
                layout.fan_out(router, ref, spread=1.0, reach=0.8, levels=1, pad_underneath=False)
            elif "SOIC-16W" in name:
                # The isolators: every pin led straight out a little way, so a neighbour's track cannot fence it in at the pad.
                layout.fan_out(router, ref, spread=1.0, reach=1.2, levels=2, pad_underneath=False)
        layout.controller_links(router)  # the battery switch controller's supply via and its middle ground pin
        layout.aux_strips(router)        # the FPGA's 2.5 V: strips on the supply layer out of its ball grid
        layout.usb_pair(router)          # before anything else can take the lane kept for it
        lap("fan-out")
        layout.decouple_first(router)
        lap("decoupling")
        if ROUTER == "greedy":
            # Signals first, while there is room. The vias down to the planes then take whatever space is left near each pad.
            if STOP != "planes":
                layout.route_signals(router)
                lap("signals")
            layout.to_planes(router)
            layout.bus_capacitor_ground_vias(router)
            lap("plane vias")
            layout.route_off_plane(router)
            layout.retry(router)
            lap("off-plane and second tries")
        else:
            # The other way round: every pad's way down to its plane first, right beside it, then the signals. The
            # negotiating router bends round whatever is there; the greedy one could not, so it had to go first.
            layout.to_planes(router)
            layout.bus_capacitor_ground_vias(router)
            layout.route_off_plane(router)
            lap("plane vias")
            if STOP != "planes":
                layout.route_negotiated(router)
                lap("signals")
    began = time.time()
    layout.save()
    lap("fill and save")
    if STOP not in ("place", "power", "planes", "safety") and not LIMIT:
        layout.repair(router)
        lap("repair")
    if STOP not in ("place", "power"):
        # Stitching vias (ground joined between layers every few mm) go in last: put in before the repair, one sat in
        # the only way left to a converter's pin (2026-11-27).
        layout.stitch(router)
        layout.save(final=True)
        lap("stitching")
    if STOP not in ("place", "power"):
        c = router.clock
        print(f"  time: {c['maps']:.0f} s working out clearances, {c['search']:.0f} s searching ({c['searches']} searches, "
              f"{c['steps'] / max(c['searches'], 1):.0f} steps each), {time.time() - began:.0f} s filling zones and saving")
    print("  seconds by stage: " + ", ".join(stages))
    print(f"  printed names: {len(layout.placed) - len(layout.hidden)} placed clear of pads, parts and each other, "
          f"{len(layout.hidden)} not printed" + (": " + " ".join(layout.hidden) if layout.hidden else ""))
    for problem in layout.problems:
        print("  PROBLEM", problem)
    print(f"{len(layout.problems)} problem(s) left for the next pass")


if __name__ == "__main__":
    main()
