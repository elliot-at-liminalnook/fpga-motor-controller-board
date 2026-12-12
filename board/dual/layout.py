#!/usr/bin/env python3
"""Lay out the two-channel board, by script. Nothing here is drawn by hand in KiCad's window.

Reads the netlist KiCad exported from the schematic (out/dual.xml: run schematic.py first; it is made from
circuit.py, so a part added there appears here on the next run), then, in stages:

  place    the outline, the mounting holes, every part, the module's printed outline and its keep-out
  power    the copper that carries the battery and motor currents, the planes, the isolation gap
  left     the shunts' sense pairs by hand; then the left half (channel 1, supplies, CAN, the module's socket J2)
           by the negotiating router (tools/router)
  rest     the right half and whatever spans both; then repair: what KiCad still lists, routed again

Usage: python3 layout.py [--stop-after=place|power|left|rest] [--left-seconds=N] [--rest-seconds=N] [--trial]
--trial omits optional group packing and track shortening for placement experiments.
       (a full run: see LAYOUT.md for how long; each negotiation's rounds are logged in out/route-*.log)

WORDS. A "tile" is one motor channel's patch of board: channel 2's is channel 1's moved TILE_PITCH mm to the right,
part for part, so that tracks laid for one fit the other. The "seam" is the strip between the two tiles. u and v
are a place inside a tile: u from its left edge, v from the board's top edge. A "plane" is a whole inner layer of
copper on one net. A "via" is a plated hole that joins layers. A "courtyard" is the outline a part needs kept free.

THE FLOOR PLAN (all in mm; x to the right, y down, as KiCad counts):

      x: 0        26                    96        132                   202  209
         +---------+---------------------+---------+---------------------+---+
   y 0   | supplies| motor pads  A B C   | BATT+ - | motor pads  A B C   |   |
         | 12, 5,  | amplifiers          | M5 lugs | amplifiers          |   |
         | 3.3 V   | shunts      gate    |         | shunts      gate    |   |
         |         | MOSFETs     driver  | surge   | MOSFETs     driver  |   |
   y 50  |=========|=====================|= diode =|=====================|   |  <- the battery's + ("VBUS") band
   y 70  |         | six bulk capacitors | watchdog| six bulk capacitors |   |
   y 88  | isolator|---------------------| MODULE  |---------------------|   |
         |.........| filters, converters,| (two    | filters, converters,|   |
         | CAN     | trip, encoder port  | sockets)| trip, encoder port  |   |
   y 146 +---------+---------------------+---------+---------------------+---+
            left         tile 1              seam         tile 2

WHY THIS SHAPE
  - The battery comes in at the middle of the top edge, so each channel's supply path is short and the two are
    nearly alike: channel 2's bridge is right beside the seam, channel 1's is 33 mm along the band.
  - A translate copy, not a mirror: a chip cannot be mirrored, so only a translate copy lets one channel's tracks
    serve the other. The cost: channel 1's logic is on the seam's left and channel 2's power stage on its right,
    so channel 2's signals reach the module round the bottom of its own tile.
  - The power stage of each tile is the single-channel board's (../channel/layout.py), column for column: motor pad,
    amplifier, shunt, low-side MOSFET, high-side MOSFET, bus capacitors, from the top edge down. That copper was
    checked there (../channel/powerpaths.py); layoutcheck.py checks it again here.
  - The module stands in the seam, turned a quarter turn, its socket J2 (channel 1's pins) towards tile 1 and J1
    (channel 2's and the board's own pins) towards tile 2.

LAYERS AND COPPER (STACK below; layoutcheck.py does the sums): F.Cu parts and tracks; In1.Cu ground; In2.Cu the
battery plane under the power stages and the band, 3.3 V elsewhere; B.Cu ground, the heat islands under the MOSFETs
and tracks.

NOT COVERED HERE: whether the board works. layoutcheck.py and KiCad's rule check judge what this produced.
Nothing is sent for fabrication.
"""
import fnmatch
import importlib.util
import math
import pathlib
import sys
import re
import time
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
CHANNEL = HERE.parent / "channel"
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import circuit  # noqa: E402    (this folder's; loaded first so that ../channel/layout.py finds it already loaded)

sys.path.append(str(CHANNEL))
sys.path.append(str(ROOT / "sim/baseline_vesc6/changes"))
sys.path.append(str(ROOT / "tools/router"))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# ../channel/layout.py is used as a library: its helpers for placing, labelling, tidying and via fields. It imports
# "footprints" (the channel board's, for the D2PAK's sizes); this folder has a file of that name too, so the channel
# board's is loaded by path and handed over under the name it asks for.
_argv, sys.argv = sys.argv, sys.argv[:1]            # (that file reads the command line when loaded)
chfp = _load("footprints", CHANNEL / "footprints.py")
chan = _load("channel_layout", CHANNEL / "layout.py")
sys.argv = _argv
del sys.modules["footprints"]
import pcbnew  # noqa: E402
import boardlib  # noqa: E402
from boardlib import add_zone, rectangle  # noqa: E402

TRIAL = "--trial" in sys.argv[1:]
TILE_SECONDS = int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--left-seconds=")), "3000"))
REST_SECONDS = int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--rest-seconds=")), "5400"))
STOP = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--stop-after=")), "")
BOARD = HERE / "kicad" / "dual.kicad_pcb"
NETLIST = HERE / "out" / "dual.xml"
MM, mm = pcbnew.FromMM, pcbnew.ToMM

# ------------------------------------------------------------------ the stack-up
# Four layers. Copper thickness is given in ounces: "1 oz" is 35 um, "2 oz" 70 um.
# CHOSEN: 2 oz on the two outer layers, 1 oz on the two inner ones. Why, and what it really carries, is worked out
# in layoutcheck.py. See MANUFACTURING.md for process limits and shop confirmations.
STACK = {"F.Cu": 70e-6, "In1.Cu": 35e-6, "In2.Cu": 35e-6, "B.Cu": 70e-6}      # m of copper

# ------------------------------------------------------------------ the floor plan
LEFT = 41.0                         # the left strip: supplies above the band, CAN below it
TILE_W = 70.0                       # one channel's tile
SEAM = 36.0                         # between the tiles: battery entry, module
RIGHT = 83.0
BRAKE_X = 220.0                         # the right strip: mounting holes only
TILE_X = {1: LEFT, 2: LEFT + TILE_W + SEAM}
TILE_PITCH = TILE_W + SEAM
SEAM_X = LEFT + TILE_W              # the seam's left edge
W, H = LEFT + 2 * TILE_W + SEAM + RIGHT, 146.0
COLUMN_U = {"A": 6.5, "B": 18.5, "C": 30.5}          # one half-bridge per column, as on the channel board (12 mm apart)
# Down each column (see ../channel/layout.py for the reasoning; the figures are that board's):
Y_MOTOR, Y_AMP, Y_SHUNT, Y_LOW = chan.Y_MOTOR, chan.Y_AMP, chan.Y_SHUNT, chan.Y_LOW
Y_HIGH, Y_CAP = chan.Y_HIGH + 2.1, chan.Y_CAP + 2.1   # 100k at the high-side leads
TAB_FAR, LEAD_FAR = chan.TAB_FAR, chan.LEAD_FAR
ISLAND_HALF, CORRIDOR, BULGE_Y, ISLAND_BULGE = chan.ISLAND_HALF, chan.CORRIDOR, chan.BULGE_Y, chan.ISLAND_BULGE
PH_VIAS, MOT_VIAS = chan.PH_VIAS, chan.MOT_VIAS
# Extend down the inside edge of the source land. A rectangle above
# the land concentrated nearly one fifth of 60 A in one corner via.
SOURCE_ROWS = [((-2.75, -1.95, -1.15, -.35) if i < 3 else (-1.15, -.35), 22.85 + .8*i)
               for i in range(8)]
HIGH_ROWS = [((-1.2, -.4, .4), y) for y in (46.9, 47.7)]
BAND = (chan.Y_HIGH - 0.8, 67.3)         # the battery band on the front, y from, to: over the high-side tabs, the small bus
#                                     capacitors and the bulk capacitors' + pads
Y_BULK = 72.2                       # the six bulk capacitors of a tile, in one row under the band, + pad up
BULK_U = [6.45 + 10.9 * i for i in range(6)]
VBUS_PLANE_BOTTOM = 78.5            # the battery plane (In2) reaches this far down: under the bulk capacitors
DRIVER_U, DRIVER_V = 51.5, 34.0     # the gate driver: 21 mm right of column C, level with the gate leads, as on the channel board
LOGIC_TOP = 88.0                    # a tile's logic starts here
# The seam. s is a place across it, from its left edge.
BATT_P, BATT_N = (9.0, 9.0), (27.0, 9.0)       # M5 terminals, relative to SEAM_X
MODULE = (SEAM_X + SEAM / 2, 105.05)                       # the module's middle
MODULE_SIZE = (17.78, 22.86)                         # across, along, as turned (Sipeed's dimension drawing: 22.86 x 17.78)
SOCKET_APART = 13.97                                 # J1's centre to J2's (Sipeed's own footprint file; circuit.py, "WHERE THE TWO SOCKETS GO")
MODULE_HOLE_ALONG = 9.525                            # each of the module's four holes, from a socket's centre along its length
MODULE_HOLE = 1.7                                    # mm, the module's own hole size (Sipeed's dimension drawing), used here too
# The isolation gap (see power_copper): an L round the bottom left corner, where the CAN cable's side is.
GAP_Y = (80.0, 83.0)                # no copper on any layer between these, for x up to GAP_X[1]
GAP_X = (21.0, 24.0)                # nor between these, for y from GAP_Y[0] down
# MOUNTING HOLES: M3, 3.2 mm, not plated, copper kept HOLE_KEEP from the centre (the channel board's figures: design
# decision, no standard read). None in the bottom left corner: that is the CAN cable's side of the isolation gap, and a
# screw there would join the frame to it. COST: that corner is held by the holes 60 mm away.
RAIL_PROBES = [(2.4,48.),(2.4,52.5),(2.4,61.35),(2.4,64.7),(35.,43.),(30.,74.),(119.,84.),(125.,84.)]
MOUNT_HOLES = [(4.0, 4.0), (4.0, 57.0), (BRAKE_X + 39, 5.0), (W - 3.5, 60.0), (W - 3.5, H - 4.0), (SEAM_X + 11.0, 73.0)]
HOLE_KEEP = chan.HOLE_KEEP
SIGNAL, WIDE, FINE = 0.2, 0.4, 0.15                  # track widths: logic; gate drive and small supplies; the sockets' way out
PLANE_GAP, HV_GAP = chan.PLANE_GAP, chan.HV_GAP
PLANES = ["GND", "GND_F", "VBUS", "+3V3", "+5V_F"]
# Battery voltage and what rides on it keeps HV_GAP (0.6 mm) from logic: ../decisions.md, 16a. The lists are the
# channel board's, read with each channel's prefix (M1_, M2_) taken off.
HV_NETS = ["VBUS", "DUMP_SW_?", "DUMP_MID_?", "PH_?", "MOT_?", "GH_?", "SNS_?_?", "VCP", "CPH", "CPL", "VBUS_SENSE_MID", "OV_SENSE_MID", "OV_SENSE_TAP", "BIAS_MID", "SENS_MID_?", "BK12_SW", "BK12_BST", "BK12_RA"]
DRIVER_LOCAL = ["GND", "GND_F", "GL_?", "VGLS", "DVDD", "BUCK_VCC", "unconnected-*", "BK12_RON", "BK12_FB"]
SAFETY_NETS = ["INH_?", "INL_?", "DRV_INH_?", "DRV_INL_?", "EN", "EN_REQ", "FPGA_EN", "RUN", "RUN_*", "FAR_*", "SYS_OK", "STOP_*", "PWM_OK", "PG33", "RAIL_*", "MON*", "WDT_*", "TRIP", "TRIP_*",
               "OC", "OC_*", "OV_*", "nFAULT", "CURR_?"]
FAR_NETS = ("+5V_F", "GND_F", "CANH", "CANL", "CAN_TERM")       # the CAN cable's side, with every net ending in _F and RUN_F_IN


def is_wide(net):
    """Nets whose track carries current itself: gate drive, the charge pump, and the supplies that have no plane."""
    b = bare(net)
    return b.startswith(("GH_", "GL_", "VGLS", "VCP", "CP", "BK", "DUMP_DRV_", "DUMP_G_")) and not b.endswith(("_FB", "_SS", "_RON", "_RA")) \
        or b in ("+12V", "+5V", "MOD_3V3", "DVDD", "+5V_ENC", "ENC_SW")


def bare(net):
    """A net's name without its channel: M1_PH_A -> PH_A."""
    return net[3:] if net[:1] == "M" and net[1:2].isdigit() and net[2:3] == "_" else net


def matches(net, patterns):
    return any(fnmatch.fnmatchcase(bare(net), p) for p in patterns)


def is_hv(net):
    return matches(net, HV_NETS)


def is_far(net):
    return net in FAR_NETS or net.endswith("_F") or net.startswith("RUN_F")


def all_nets():
    return sorted({net for *_, nets, _, _ in circuit.PARTS for net in nets.values() if net})


RAILS = ("+3V3", "+5V", "+5V_F", "+12V", "MOD_3V3", "VBUS")


def farads(value):
    """'100n 50V' -> 1e-7 (for putting the smallest capacitor nearest the pin)."""
    word = value.split()[0]
    scale = {"p": 1e-12, "n": 1e-9, "u": 1e-6}.get(word[-1], 1.0)
    try:
        return float(word.rstrip("pnu")) * scale
    except ValueError:
        return 1.0


def supply_pins():
    """{reference: pin numbers KiCad's symbol marks as a supply input}, from the netlist schematic.py wrote."""
    root = ET.parse(HERE / "out" / "dual.xml").getroot()
    power = {(lp.get("lib"), lp.get("part")): {p.get("num") for p in lp.iter("pin") if p.get("type") == "power_in"} for lp in root.iter("libpart")}
    return {c.get("ref"): power.get((c.find("libsource").get("lib"), c.find("libsource").get("part")), set()) for c in root.iter("comp")}


def decoupling():
    """Which capacitor is which chip's: [(capacitor, chip, the chip's pin number, the supply net)].

    circuit.py does not say it in so many words, so THE RULE (2026-12-10, after the pin review found capacitors
    placed up to 40 mm from their chips): a capacitor between a supply net (RAILS) and ground belongs to a chip of
    its own group that was written before it and has a supply pin on that net: the first such pin that has no
    capacitor yet, or, if all have one, the last such pin (a second capacitor on it). A chip's supply pin is one
    KiCad's symbol calls a power input; if the symbol marks none on that net, the chip's first pin on it.
    LEFT OUT: a capacitor whose note calls it a bulk capacitor (it serves a rail, not a pin); the gate drivers (their capacitors are named by the datasheet and placed and checked by name,
    layoutcheck.py part 6), and the module's own capacitors (group "socket": they stand at the socket)."""
    marked = supply_pins()
    out, chips, served = [], {}, set()
    for group, ref, _, value, _, nets, _, note in circuit.PARTS:
        named = {n for n in nets.values() if n}
        if ref.startswith("U") and not value.startswith("DRV8353"):
            chips.setdefault(group, []).append((ref, nets))
        elif ref.startswith("C") and len(named) == 2 and named & set(RAILS) and named & {"GND", "GND_F"} and group != "socket" and not note.startswith("module") and "bulk" not in note:
            rail = (named & set(RAILS)).pop()
            candidates = []
            for chip, chip_nets in chips.get(group, []):
                on = [p for p, n in chip_nets.items() if n == rail]
                candidates += [(chip, p) for p in ([p for p in on if p in marked.get(chip, ())] or on[:1])]
            if candidates:
                waiting = [c for c in candidates if c not in served]
                chip, pin = waiting[0] if waiting else candidates[-1]
                served.add((chip, pin))
                out.append((ref, chip, pin, rail))
    return out


def write_rules():
    """kicad/dual.kicad_dru: the custom rules KiCad's rule check reads beside the board file. layoutplanted.py plants a
    violation of each and confirms the check catches it."""
    nets = all_nets()
    hv = [n for n in nets if is_hv(n)]
    local = [n for n in nets if matches(n, DRIVER_LOCAL)]

    def any_of(side, names):
        return "(" + " || ".join(f"{side}.NetName == '{n}'" for n in names) + ")"
    (HERE / "kicad" / "dual.kicad_dru").write_text(
        "(version 1)\n"
        "# Written by layout.py (HV_NETS, DRIVER_LOCAL). ../decisions.md, 16a: copper at battery voltage stays 0.6 mm from logic\n"
        "# signals. \"Logic\" is every net that is not at battery voltage, not ground, and not one of a gate driver's own\n"
        "# low-voltage nets. Two pads of one part are left out: the part's own pin spacing wins. A pin joined to nothing\n"
        "# (unconnected-*) is not logic either: the channel board's rule has the same exception, in its DRIVER_LOCAL list.\n"
        "(rule \"battery voltage to logic\"\n"
        f"  (condition \"{any_of('A', hv)} && !{any_of('B', hv + local + ['unconnected-*'])} && !(A.Type == 'Pad' && B.Type == 'Pad')\")\n"
        f"  (constraint clearance (min {HV_GAP}mm)))\n"
        "# (No part under the module: that is not a rule here but five rule areas on the board, MODULE_KEEP0 to 4, which\n"
        "# KiCad's check reads itself. layoutplanted.py plants a part there too.)\n")


def write_project():
    """kicad/dual.kicad_pro: KiCad keeps a board's rules (smallest track, gaps, hole sizes, how serious each kind of
    finding is) in the project file beside it, not in the board file. This board takes the channel board's, word for
    word but for the name, so both are judged by the same rules. Nothing in it is loosened here."""
    import json
    project = json.loads((CHANNEL / "kicad" / "channel.kicad_pro").read_text())
    project["meta"]["filename"] = "dual.kicad_pro"
    project["sheets"] = []
    project["boards"] = []
    (HERE / "kicad" / "dual.kicad_pro").write_text(json.dumps(project, indent=2, sort_keys=True) + "\n")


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


class Dual(chan.Layout):
    def __init__(self):
        self.parts = read_netlist()
        self.notes = {ref: (group, note, value) for group, ref, _, value, _, _, _, note in circuit.PARTS}
        missing = set(self.notes) ^ set(self.parts)
        if missing:
            raise RuntimeError(f"out/dual.xml is not circuit.py's netlist (run schematic.py): {sorted(missing)[:8]}")
        self.board = pcbnew.NewBoard(str(BOARD))
        self.board.SetCopperLayerCount(4)
        s = self.board.GetDesignSettings()
        s.m_TrackMinWidth, s.m_ViasMinSize, s.m_MinThroughDrill = MM(0.15), MM(0.4), MM(0.2)
        s.m_HoleToHoleMin, s.m_CopperEdgeClearance, s.m_HoleClearance = MM(0.5), MM(0.3), MM(0.25)
        s.SetBoardThickness(MM(1.6))
        s.m_FillVias = True
        s.m_CapVias = True
        default = s.m_NetSettings.GetDefaultNetclass()
        default.SetClearance(MM(0.2)); default.SetTrackWidth(MM(SIGNAL)); default.SetViaDiameter(MM(0.6)); default.SetViaDrill(MM(0.3))
        pcbnew.KIID.SeedGenerator(7)       # every new item gets the same id on every run, so the board file is repeatable
        edge = pcbnew.PCB_SHAPE(self.board)
        edge.SetShape(pcbnew.SHAPE_T_RECT); edge.SetStart(boardlib.pt(0, 0)); edge.SetEnd(boardlib.pt(W, H))
        edge.SetLayer(pcbnew.Edge_Cuts); edge.SetWidth(MM(0.1))
        self.board.Add(edge)
        self.placed, self.fan, self.off_plane, self.failed, self.joined, self.beside = {}, {}, [], [], set(), {}
        self.problems, self.leads, self.hidden = [], [], []
        self.refs = {(g, n): r for r, (g, n, _) in self.notes.items()}
        self.pairs = {cap: (chip, pin) for cap, chip, pin, _ in decoupling()}
        self.ranks = {}
        self.sheets = {ref: sheet for _, ref, _, _, _, _, sheet, _ in circuit.PARTS}

    # ---------------------------------------------------------- small helpers
    def put(self, ref, x, y, angle=0):
        p = self.parts[ref]
        library, name = p["footprint"].split(":")
        own = {"channel": str(CHANNEL), "dual": str(HERE)}
        fp = boardlib.add_footprint(self.board, library, name, ref, p["value"], x, y, angle, nets=p["pads"], path=p["path"],
                                    sheet_name="/", sheet_file="dual.kicad_sch", loader=chan.load_footprint,
                                    fields={k: v for k, v in (("Note", self.notes[ref][1]), ("Datasheet", self.sheets.get(ref, ""))) if v},
                                    **({"library_dir": own[library]} if library in own else {}))
        fp.SetExcludedFromBOM(False)
        self.placed[ref] = fp
        return fp

    def r(self, group, note):
        return self.refs[group, note]

    def circle(self, x, y, diameter, layer=pcbnew.Edge_Cuts, width=0.1):
        c = pcbnew.PCB_SHAPE(self.board)
        c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetCenter(boardlib.pt(x, y)); c.SetEnd(boardlib.pt(x + diameter / 2, y))
        c.SetLayer(layer); c.SetWidth(MM(width))
        self.board.Add(c)

    def line(self, a, b, layer=pcbnew.F_SilkS, width=0.15):
        s = pcbnew.PCB_SHAPE(self.board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(boardlib.pt(*a)); s.SetEnd(boardlib.pt(*b)); s.SetLayer(layer); s.SetWidth(MM(width))
        self.board.Add(s)

    def text(self, words, x, y, size=1.0, angle=0, layer=pcbnew.F_SilkS):
        t = pcbnew.PCB_TEXT(self.board)
        t.SetText(words); t.SetPosition(boardlib.pt(x, y)); t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(size * 0.15))
        t.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
        self.board.Add(t)

    def via(self, net, x, y, size=0.6, drill=0.3):
        v = pcbnew.PCB_VIA(self.board)
        v.SetPosition(boardlib.pt(x, y)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetWidth(pcbnew.F_Cu, MM(size)); v.SetDrill(MM(drill)); v.SetNet(self.board.FindNet(net))
        self.board.Add(v)
        return v

    def field_via(self, net, x, y, keep=0.75):
        """A via of a via field, unless it would stand within `keep` mm of a pad of another net (or of any drilled pad)."""
        if not hasattr(self, "_pad_boxes"):
            self._pad_boxes = [(p.GetNetname(), p.GetDrillSize().x > 0, chan.mm(p.GetBoundingBox().GetLeft()), chan.mm(p.GetBoundingBox().GetTop()),
                                chan.mm(p.GetBoundingBox().GetRight()), chan.mm(p.GetBoundingBox().GetBottom())) for fp in self.placed.values() for p in fp.Pads()]
        for other, drilled, x0, y0, x1, y1 in self._pad_boxes:
            if (other != net or drilled) and x0 - keep < x < x1 + keep and y0 - keep < y < y1 + keep:
                return None
        return self.via(net, x, y)

    def track(self, net, points, width=SIGNAL, layer="F.Cu"):
        for a, b in zip(points, points[1:]):
            if math.dist(a, b) < 1e-6:
                continue
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(boardlib.pt(*a)); t.SetEnd(boardlib.pt(*b)); t.SetWidth(MM(width))
            t.SetLayer(self.board.GetLayerID(layer)); t.SetNet(self.board.FindNet(net))
            self.board.Add(t)

    def box(self, ref):
        """A placed part's courtyard: (x0, y0, x1, y1)."""
        fp = self.placed[ref]
        fp.BuildCourtyardCaches()
        b = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        return mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom())

    def beside_its_chip(self, cap):
        """Put a chip's own capacitor right outside the pin it serves (put_beside), behind any already there."""
        chip, pin = self.pairs[cap]
        self.put_beside(cap, chip, pin, rank=self.ranks.get((chip, pin), 0))
        self.ranks[(chip, pin)] = self.ranks.get((chip, pin), 0) + 1

    def pack(self, refs, x0, y0, x1, gap=0.8, angle=0, upright=False):
        """Rows, left to right, as ../channel/layout.py's pack, but A CHIP AND ITS OWN CAPACITORS GO AS ONE PIECE
        (2026-12-10): each capacitor outside the pin it serves (decoupling() says which), the smallest nearest. Before
        this a capacitor merely followed its chip in the row, and where the row ended between them it began the
        next row, 25 mm away. A capacitor whose chip already has its place goes beside that chip, not in the rows."""
        refs = sorted(refs, key=lambda r: (0, farads(self.notes[r][2])) if r in self.pairs else (1, 0))     # (stable: the rest keep their order)
        refs = [r for r in refs if r not in self.pairs] + [r for r in refs if r in self.pairs]
        for cap in [r for r in refs if r in self.pairs and self.pairs[r][0] in self.placed]:
            self.beside_its_chip(cap)
        refs = [r for r in refs if r not in self.placed]
        x, y, row = x0, y0, 0.0
        for ref in refs:
            if ref in self.pairs and self.pairs[ref][0] in refs:
                continue                                    # goes with its chip, below
            two_pads = len([q for q in self.parts[ref]["pads"] if q]) <= 2
            self.put(ref, 0, 0, 90 if upright and two_pads else angle)
            unit = [ref]
            for cap in [c for c in refs if c in self.pairs and self.pairs[c][0] == ref]:
                self.beside_its_chip(cap)
                unit.append(cap)
            boxes = [self.box(u) for u in unit]
            ux0, uy0, ux1, uy1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
            w, h = ux1 - ux0, uy1 - uy0
            if x + w > x1 and x > x0:
                x, y, row = x0, y + row + gap, 0.0
            for u in unit:
                px, py = boardlib.xy(self.placed[u].GetPosition())
                self.placed[u].SetPosition(boardlib.pt(px + x - ux0, py + y - uy0))
            x, row = x + w + gap, max(row, h)
        return y + row

    def pack_in(self, refs, x0, y0, x1, y1, what, **how):
        """pack() (../channel/layout.py: rows, left to right, the order kept), with a check that it stayed in its box."""
        refs = [r for r in refs if r not in self.placed]
        if not refs:
            return y0
        bottom = self.pack(refs, x0, y0, x1, **how)
        if bottom > y1 + 1e-6:
            raise RuntimeError(f"{what}: {len(refs)} parts need y up to {bottom:.1f}, the room ends at {y1:.1f}")
        return bottom

    # ---------------------------------------------------------- placing
    def place_all(self):
        for n in circuit.CHANNELS:
            self.place_tile(n)
        self.place_seam()
        self.place_supplies()
        self.place_monitors()
        self.place_can()
        self.place_brake()
        def probes(row,n,points):
            for name,(x,y) in zip(circuit.PROBES[row],points,strict=True):
                fp=self.put(self.r(f"test{n}",f"probe {row}{n} {name}"),x,y)
                fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        probes("supply",0,RAIL_PROBES)
        for n,x in TILE_X.items():
            probes("sense",n,[(x+u,100.6) for u in (5.,10.,18.,21.,24.,31.,35.)])
            probes("trip",n,[(x+u,112.5) for u in range(33,69,5)])
        # Bare copper alignment marks. No paste or placement entry. Keep a
        # clear field around the dots, including where the router can pass.
        cx, cy = MODULE
        self.marks = [(LEFT + 3, H - 6), (W - 3.5, 17), (W - 5, H - 12),
                      (cx - 13, cy - 12), (cx + 13, cy + 12)]
        for k, (x, y) in enumerate(self.marks, 1):
            mark = boardlib.add_footprint(self.board, "Fiducial", "Fiducial_1mm_Mask2mm", f"FID{k}",
                                          "Fiducial", x, y, loader=chan.load_footprint)
            mark.SetAttributes(mark.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM
                               | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
            mark.Reference().SetVisible(False)
            mark.Value().SetVisible(False)
        missing = set(self.parts) - set(self.placed)
        if missing:
            raise RuntimeError(f"not placed: {sorted(missing)}")
        for x, y in MOUNT_HOLES:
            self.circle(x, y, 3.2)

    def place_brake(self):
        """Two switched resistor pairs. Use both columns for the large, hot devices
        and put the gate driver directly between them on the component face."""
        def position(name, x, y, angle=0):
            self.put(self.r("brake", "brake " + name), BRAKE_X+x, y, angle)
        for branch, out, sw, direction in (("A", 10., 28., 1), ("B", 68., 50., -1)):
            position("resistor "+branch+" +", out, 10)
            position("resistor "+branch+" -", sw, 10)
            for x, label in ((out, "+"), (sw, "SW")):
                self.text("R"+branch+" "+label, BRAKE_X+x, 1.95, 1.0)
            position(branch+" recirculation diode", out, 25, 90)
            position(branch+" switch", sw, 33, 90)
            position(branch+" local bypass", out+direction*6, 39, -90)
            position(branch+" gate series", sw-2.55+direction*4.05, 44.25, 180 if direction==1 else 0)
            position(branch+" gate pull down", sw-2.55, 46.0)
            for k, name in enumerate(("divider 1","divider 2","divider 3","filter")):
                position(branch+" "+name, 39-direction*10, 57+2.5*k)
            position(branch+" hysteresis", 39-direction*6., 65.5)
            position(branch+" pull up", 39-direction*6., 56.)
        position("gate driver", 36.5, 44, 90)
        position("comparators", 39, 61)
        position("2.5 V reference", 39, 69)
        position("reference bias", 34, 69)
        position("enable upper", 33, 49)
        position("enable lower", 33, 51.5)
        for name in ("gate driver bypass","driver reservoir","comparator bypass"):
            self.beside_its_chip(self.r("brake","brake "+name))
        self.text("RA / RB   0.9 OHM EACH", BRAKE_X+39, 77, 1.3)
        self.text("SW IS LIVE    KEEP ISOLATED", BRAKE_X+39, 80, 1.3)

    def place_tile(self, n):
        """One channel. Everything is placed at (TILE_X[n] + u, v), so the two tiles are the same but for that shift."""
        x0 = TILE_X[n]
        m = lambda net: f"M{n}_{net}"                                               # noqa: E731
        power, driver, sense, gates, trip, enc = (f"{g}{n}" for g in ("power", "driver", "sense", "tripgate", "trip", "encoder"))
        r = self.r
        # --- the power stage: ../channel/layout.py's columns
        for p, u in COLUMN_U.items():
            x = x0 + u
            caps = [ref for ref, (g, note, _) in self.notes.items() if g == power and note == f"close to half-bridge {p}, motor {n}"]
            for i, ref in enumerate(caps):
                self.put_with(ref, x + (i - 1)*3.92, Y_CAP, "GND", "bottom", (90, 270))
            self.put_with(r(power, f"high side {p}, motor {n}"), x, Y_HIGH, "VBUS", "bottom", (90, 270))
            self.put_with(r(power, f"low side {p}, motor {n}"), x, Y_LOW, m(f"PH_{p}"), "bottom", (90, 270))
            for kind,offset,y in (("high", 0., 42.5), ("low", 1.65, 23.05)):
                self.put(r(power,f"gate discharge {kind} {p}, motor {n}"), x+offset, y, 180)
            self.put_with(r(power, f"shunt {p}, motor {n}"), x, Y_SHUNT, m(f"PH_{p}"), "bottom", (90, 270))
            self.put(r(power, f"motor {n} wire {p}"), x, Y_MOTOR - 0.9)    # (0.9 mm nearer the edge since 2026-12-10: the pad is now a 6 mm2 wire's, 7 mm across, and reached the amplifier's courtyard)
            amp = r(sense, f"current amplifier {p}, motor {n}")
            self.put(amp, x, Y_AMP, 0)
            self.put_beside(r(sense, f"amplifier decoupling {p}"), amp, "5")
        for side,y in (("upper",45.7),("lower",42.15)):
            self.put(r(power,"rest bias, "+side),x0-.45,y,90)
        for i in range(circuit.BULK_CAPS):
            self.put_with(r(power, f"bulk capacitor {i + 1}, motor {n}"), x0 + BULK_U[i], Y_BULK, "VBUS", "top", (90, 270))
        # the phase dividers' two upper resistors beside each motor pad, so that battery voltage stays there (as the
        # channel board); the board's thermistor between columns A and B, above the low-side MOSFETs
        ups = [ref for ref, (g, note, _) in self.notes.items() if g == sense and note.startswith("phase voltage divider, upper")]
        for k, p in enumerate("ABC"):
            px = x0 + COLUMN_U[p]
            self.put_with(ups[2 * k], px + 5.2, Y_MOTOR - 1.6, m(f"MOT_{p}"), "bottom", (90, 270))
            self.put_with(ups[2 * k + 1], px + 6.9, Y_MOTOR - 1.6, m(f"SENS_{p}"), "bottom", (90, 270))
        self.put(r(sense, f"beside motor {n}'s MOSFETs"), x0 + 12.5, Y_LOW - 11.0, 90)
        # Two independent taps on the edge of the inner bus plane. R34.2 used to be
        # boxed between the B and C shunts. Now both low sides exit toward logic.
        for g, name, u in [(sense, "bus voltage", 23.0), (trip, "over-voltage", 46.0)]:
            self.put(r(g, name + " divider, upper 1"), x0 + u, 81.4, 270)
            self.put(r(g, name + " divider, upper 2"), x0 + u, 85.1, 270)
        self.put(r(trip, "over-voltage divider, upper 3"), x0+46.0, 88.8, 270)
        # Place and wire these together. The check measures actual track length.
        dx, dy = x0 + DRIVER_U, DRIVER_V
        drv = r(driver, f"gate driver, motor {n}")
        self.put(drv, dx, dy, 0)
        for name, (ox, oy, angle) in {
            "CVGLS": (-5.655, -5.25, 180), "CSW, charge pump": (-5.30, -2.38, 90),
            "CVM1": (-7.28, -1.55, 90), "CVCP": (-5.968, 1.755, 90),
            "CVM2": (-8.65, -14.70, 90), "CDVDD": (2.65, -7.3, 90),
            "CVCC": (-2.35, -5.7, 90), "CIN": (0.15, -8.0, 90),
            "CVREF": (5.0, 3.025, 270),
        }.items():
            self.put(r(driver, name), dx + ox, dy + oy, angle)
        # the trip gates, between the module's lines (which come up the tile's right side) and the driver's inputs
        # (its right and top sides); each with its capacitor above its supply pin
        for i, p in enumerate("ABC"):
            self.put(r(gates, f"trip gates {p}, motor {n}"), dx + 12.3, 24.5 + 6.3 * i, 0)
            self.put(r(gates, f"trip gates {p} decoupling"), dx + 13.3, 21.75 + 6.3 * i, 0)
        col = [r(driver, note) for note in ("pull-up, open-drain output", "pull-up, the driver's data output is open-drain", "pull-down: off unless told otherwise")]
        for i, ref in enumerate(col):
            pads = set(self.parts[ref]["pads"].values())
            self.put_with(ref, dx + 10.5 + 1.75 * i, 42.5, "+3V3" if "+3V3" in pads else "GND", "bottom", (90, 270))
        # --- the logic, under the bulk capacitors. Chips at written places; the small parts are packed beside them in
        # circuit.py's order, which lists each chip before its own parts.
        top = LOGIC_TOP
        mod = [ref for ref in self.group(driver) if self.notes[ref][1].startswith(("pull-down: IN", "pull-up: CS"))]
        mod += [r(trip, "pull-down: trip reset"), r(trip, "pull-down: no request while the module is not driving")]
        side = 1 if n == 1 else 0                           # (both tiles the same: the row stands at the tile's right)
        self.pack_in(mod, x0 + 50.0, top, x0 + 69.5, top + 3.4, "the module lines' pull resistors", upright=True, gap=0.2)
        # the three filter cells, one a phase: eleven parts each in three short rows
        rest = [ref for ref in self.group(sense)]
        cells = {p: [] for p in "ABC"}
        phase = None
        for ref in rest:
            note = self.notes[ref][1]
            if note == "current filter":
                phase = "ABC"[sum(1 for q in cells.values() if q)]
            if note.startswith("bus voltage divider"):
                phase = None
            if phase and not note.startswith(("with the", "input protection", "filter", "beside")):
                cells[phase].append(ref)
        for k, p in enumerate("ABC"):
            self.pack_in(cells[p], x0 + 0.8 + 13.0 * k, top, x0 + 13.4 + 13.0 * k, top + 14.7, f"filter cell {p}", upright=True, gap=0.25)
        # the two converters, each with its three capacitors (as the channel board places them), and the reference filter
        for i in (1, 2):
            cx, cy = x0 + 6.0 + 13.0 * (i - 1), top + 18.0
            adc = r(sense, f"converter {i}, motor {n}: " + ("currents, voltages, filter settings" if i == 1 else "current B, bus voltage, motor temperature"))
            self.put(adc, cx, cy, 0)
            self.put_with(r(sense, f"AVDD capacitor, converter {i}"), cx + 0.6, cy + 5.1, m("+3V3_ADC"), "top", (90, 270))
            self.put_with(r(sense, f"DECAP capacitor, converter {i}"), cx + 2.5, cy + 5.1, m(f"ADC{i}_DECAP"), "top", (90, 270))
            self.put_with(r(sense, f"DVDD capacitor, converter {i}"), cx + 5.1, cy + 0.6, "+3V3", "left", (0, 180))
        self.put_with(r(sense, "converter reference filter"), x0 + 12.6, top + 23.1, m("+3V3_ADC"), "top", (90, 270))
        self.pack_in(self.group(sense), x0 + 26.0, top + 15.0, x0 + 40.0, top + 25.8, "the rest of the sensing parts", upright=True, gap=0.25)
        # the hardware trip: comparators, thresholds, inverters, latch, enable gates
        parts = self.chips_first(self.group(trip))
        # Place enable isolation and both local loads directly below
        # the latch and enable gate, ahead of the other small parts.
        near = [r(trip,t) for t in ("enable readback","isolate enable input","default enable veto")]
        parts = [u for u in parts if u not in near]
        start = parts.index(r(trip,"trip threshold filter, high"))
        parts[start:start] = near
        self.pack_in(parts, x0 + 41.5, top + 4.0, x0 + 69.5, top + 25.5, "the hardware trip", gap=0.3)
        # the encoder port: the connector on the bottom edge, its parts above it. KEPT LOOSE: more parts are coming here.
        self.put(r(enc, f"encoder connector, motor {n}"), x0 + 20.0, H - 4.3, 0)
        self.put(r(enc, f"encoder receivers, motor {n}"), x0 + 20.0, top + 30.5, 90)
        self.pack_in(self.group(enc), x0 + 30.0, top + 26.5, x0 + 69.5, H - 0.9, "the encoder port's parts", gap=0.3)
        leftover = [ref for ref in self.notes if self.notes[ref][0].endswith(str(n)) and self.notes[ref][0][:-1] in ("power", "driver", "sense", "tripgate", "trip", "encoder")
                    and ref not in self.placed]
        self.pack_in(leftover, x0 + 0.8, top + 26.5, x0 + 9.5, H - 8.5, f"parts of channel {n} with no place written for them", gap=0.3)

    def place_seam(self):
        """Between the tiles: the externally fused terminals and TVS at the top; the board's own logic; the module."""
        sx = SEAM_X
        self.put(self.r("supply", "battery lead, +"), sx + BATT_P[0], BATT_P[1])
        self.put(self.r("supply", "battery lead, -"), sx + BATT_N[0], BATT_N[1])
        self.put_with(self.r("supply", "bus surge diode"), sx + BATT_N[0], 22.0, "GND", "top", (90, 270))
        # --- the module's two sockets. Sipeed's constraint (circuit.py): the same angle, 13.97 mm apart, J2 on the side
        # of J1's ODD row. The module is turned so that J2 (channel 1's pins) faces tile 1. Which angle that is, is
        # worked out from the pads, not assumed.
        j1, j2 = (next(ref for ref, (g, note, _) in self.notes.items() if note == f"the module's socket, {c}") for c in ("J1", "J2"))
        cx, cy = MODULE
        fp1 = self.put(j1, cx + SOCKET_APART / 2, cy, 90)
        for angle in (90, 270):
            fp1.SetOrientationDegrees(angle)
            (ax, ay), (bx, by) = self.pad_xy(j1, "1"), self.pad_xy(j1, "2")
            if ax < bx:                                      # pin 1's row (the odd row) is on the left: towards J2
                break
        d = (ax - bx, ay - by)
        length = math.hypot(*d)
        self.put(j2, cx + SOCKET_APART / 2 + SOCKET_APART * d[0] / length, cy + SOCKET_APART * d[1] / length, angle)
        self.module_marks(j1, j2)
        # --- the board's own logic (watchdog, may-run gate) between the surge diode and the module; the socket's
        # capacitors and start-up resistors beside the module's ends; the programming header on the bottom edge
        # the watchdog and may-run gate: in the seam under the band, either side of the mounting hole. (Until 2026-12-10
        # they stood ON the band, y 62.5 to 69: battery copper on the front, the back and In2 all round their pads, and
        # the router found no path at all for five of their nets.)
        system = self.chips_first(self.group("system"))
        self.pack_in(system[:len(system) // 2 + 1], sx + 0.6, BAND[1] + 1.2, sx + 7.0, 81.0, "the watchdog and may-run gate, left of the hole", gap=0.3)
        self.pack_in(system[len(system) // 2 + 1:], sx + 15.0, BAND[1] + 1.2, sx + 21.4, 81.0, "the watchdog and may-run gate, right of the hole", gap=0.3)
        self.put(self.r("socket", "programming header"), sx + 2.0, H - 3.0, 90)
        self.pack_in(self.group("socket"), sx + 6.6, MODULE[1] + MODULE_SIZE[1] / 2 + 2.6, sx + SEAM - 6.6, H - 5.3, "the socket's small parts", gap=0.3)

    def module_marks(self, j1, j2):
        """What the board shows and keeps free for the module: its outline and a marked corner in ink, four holes for
        1.5 mm spacers, and a rule area under it where no part may stand.

        THE MARKED CORNER is the one nearest pin 1 of J2. The module can be pushed on half a turn round (the plugs have
        no key: circuit.py), which puts 5 V on other pins; the ink is the only guard."""
        cx, cy = MODULE
        hw, hh = MODULE_SIZE[0] / 2, MODULE_SIZE[1] / 2
        corners = [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            self.line(a, b, layer=pcbnew.F_Fab, width=0.1)           # the true outline, on the drawing layer
        # In ink: the two short edges whole, and the long edges only beyond the sockets' pads, which they would cross
        # (the module is 0.02 mm wider than the outer ends of the sockets' pads).
        clear = max(abs(self.pad_xy(j, p)[1] - cy) for j in (j1, j2) for p in ("1", "59")) + 0.9
        for sx_ in (-1, 1):
            self.line((cx - hw, cy + sx_ * hh), (cx + hw, cy + sx_ * hh))
            for sy_ in (-1, 1):
                self.line((cx + sx_ * hw, cy + sy_ * hh), (cx + sx_ * hw, cy + sy_ * (clear + 1.55)))
        p1 = self.pad_xy(j2, "1")
        mark = min(corners, key=lambda c: math.dist(c, p1))
        ox, oy = (-1 if mark[0] < cx else 1), (-1 if mark[1] < cy else 1)          # outward from the marked corner
        self.circle(mark[0] + 0.3 * ox, mark[1] + 1.0 * oy, 0.5, layer=pcbnew.F_SilkS, width=0.5)     # a dot outside the corner
        self.text("J2 PIN 1", mark[0] - ox * 3.9, mark[1] + oy * 1.0, 0.8)
        self.text("MODULE", cx, cy - 2.0, 1.0, 90)
        for ref, name, side in ((j2, "J2", -1), (j1, "J1", 1)):
            self.text(f"{name} ({ref})", cx + side * 3.4, cy + 3.0, 0.8, 90)
            self.placed[ref].Reference().SetVisible(False)   # its name is printed inside the outline instead (label_parts leaves a hidden name alone)
        self.module_holes = []
        for ref in (j1, j2):
            jx, jy = boardlib.xy(self.placed[ref].GetPosition())
            for sign in (-1, 1):
                self.module_holes.append((jx, jy + sign * MODULE_HOLE_ALONG))
                self.circle(jx, jy + sign * MODULE_HOLE_ALONG, MODULE_HOLE)
        # The keep-out, between the two sockets' courtyards over the module's whole length, and the two end strips
        # beyond each socket where the spacers stand. (The sockets themselves are parts, so the area cannot be the
        # whole outline.) Tracks and vias are allowed: the sockets' pins leave through here.
        b1, b2 = self.box(j1), self.box(j2)
        inner = (min(b1[2], b2[2]) + 0.05, max(b1[0], b2[0]) - 0.05)
        rects = [(inner[0], cy - hh, inner[1], cy + hh)]
        for b in (b1, b2):
            rects += [(b[0], cy - hh, b[2], b[1] - 0.05), (b[0], b[3] + 0.05, b[2], cy + hh)]
        for i, (x0, y0, x1, y1) in enumerate(rects):
            area = pcbnew.ZONE(self.board)
            area.SetIsRuleArea(True)
            area.SetZoneName(f"MODULE_KEEP{i}")
            area.SetDoNotAllowZoneFills(False); area.SetDoNotAllowTracks(False); area.SetDoNotAllowVias(False)
            area.SetDoNotAllowPads(False); area.SetDoNotAllowFootprints(True)
            area.SetLayer(pcbnew.F_Cu)
            outline = area.Outline()
            outline.NewOutline()
            for px, py in rectangle(x0, y0, x1, y1):
                outline.Append(MM(px), MM(py))
            self.board.Add(area)

    def place_supplies(self):
        """The three regulators, in the left strip above the band. The 12 V one at the bottom, its input on the band's end.
        KEPT LOOSE round the 12 V inductor: a part up to 10 x 10 mm may replace it."""
        r = lambda note: self.r("supply", note)                                    # noqa: E731
        by = lambda start: [ref for ref in self.group("supply") if self.notes[ref][1].startswith(start)]    # noqa: E731
        # 3.3 V at the top: the chip, its coil right of it, its five small parts in a row under them
        self.put(r("3.3 V regulator"), 11.5, 3.0, 0)
        self.put(r("3.3 V regulator inductor"), 19.0, 3.4, 0)                       # (0.6 mm further right since 2026-12-10: the input capacitor now stands at the chip's VIN pin, between them)
        self.pack_in(by("3.3 V"), 8.3, 6.9, 21.5, 10.5, "the 3.3 V regulator's parts", upright=True, gap=0.25)
        # 5 V under it: the coil at the right, the chip and its parts at the left
        self.put(r("5 V regulator inductor"), 16.6, 14.2, 0)
        self.pack_in(self.chips_first(by("5 V")), 0.8, 10.5, 11.8, 20.4, "the 5 V regulator's parts", gap=0.25)
        # LM5164. Pair two rows of input capacitors with VIN, with
        # the supply pads facing each other. Boot and feedback parts
        # sit just outside the pins, clear of the high-voltage switch.
        self.put(r("12 V regulator inductor"), 14.6, 28.0, 90)
        self.put(r("12 V regulator"), 15.0, 40.0, 0)
        for i,x in enumerate((9.41,6.02),3):
            self.put(r(f"12 V regulator input, {i} of 4"),x,43.3,270)
        for name,x,y,angle in [
            ("regulator boot capacitor",20.25,38.72,90),
            ("regulator on-time",12.45,44.85,270),
            ("feedback, upper",15.5,44.85,90),
            ("feedback, lower",17.4,44.85,270),
            ("ripple injection, coupling",19.3,44.85,90),
            ("ripple injection, resistor",21.3,42.,270),
            ("ripple injection, capacitor",21.3,45.5,270)]:
            self.put(r("12 V "+name),x,y,angle)
        twelve = by("12 V")
        large = [ref for ref in twelve if ref not in self.pairs and len([q for q in self.parts[ref]["pads"] if q]) <= 2 and ref.startswith("C") and farads(self.notes[ref][2]) >= 4e-6]
        self.pack_in([ref for ref in twelve if ref not in large], 0.8, 43.4, 21.4, 49.7, "the 12 V regulator's small parts", upright=True, gap=0.3)
        under = self.pack_in(large, 0.8, 20.8, 7.7, 35.3, "the 12 V regulator's output capacitors", gap=0.3)
        self.pack_in(self.group("supply"), 0.8, under + 0.3, 7.7, 35.3, "supply parts with no place written for them", gap=0.3)

    def place_monitors(self):
        def place(prefixes, x, y, xmax, ymax, title):
            parts = [r for r in self.group("monitor") if self.notes[r][1].startswith(prefixes)]
            self.pack_in(self.chips_first(parts),x,y,xmax,ymax,title,gap=.38)
        for rail,y in [("33",1.5),("5",13.),("12",25.)]:
            place("supervisor "+rail,23.,y,38.,y+10.8,"voltage window "+rail)
        place(("PG isolation","rail good","rail Schmitt"),23.,36.,38.,46.5,"rail signal")
        place("open isolator",19.,69.,24.,78.5,"isolation pulls")
        place(("independent rail","rail gate","open wire"),SEAM_X+22.,69.,SEAM_X+35.,82.,"system supervisor")

    def place_can(self):
        """CAN and the stop line, in the left strip under the band. The isolator stands astride the gap, its battery side
        up. Below the gap is the CAN cable's side, with the two connectors on the left edge. KEPT LOOSE: a gate, a
        capacitor and a diode are coming to the cable's side."""
        r = lambda note: self.r("can", note)                                       # noqa: E731
        mid = sum(GAP_Y) / 2
        self.put_with(r("the isolator"), 9.5, mid, "+3V3", "top", (90, 270))
        near = [ref for ref in self.group("can") if not any(is_far(net) for net in self.parts[ref]["pads"].values() if net)]
        self.pack_in(self.chips_first(near), 0.8, 67.5, 18.5, GAP_Y[0] - 4.6, "CAN, the battery side's parts", gap=0.3)
        for i in (1, 2):
            self.put(r(f"CAN connector {i}"), 4.3, 95.5 + 12.0 * (i - 1), 270)
        self.put(r("jumper: fit on the last board only"), 12.5, H - 3.2, 90)
        self.put(r("far side 5 V surge diode"), 17.4, 87.3, 90)                      # upright, right of the isolator's far pins
        self.pack_in(self.chips_first(self.group("can")), 8.6, 91.0, 20.6, H - 5.4, "CAN, the cable's side's parts", gap=0.2)

    # ---------------------------------------------------------- copper
    def keep_out(self, corners, name, layers=("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")):
        area = pcbnew.ZONE(self.board)
        area.SetIsRuleArea(True)
        area.SetZoneName(name)
        area.SetDoNotAllowZoneFills(True); area.SetDoNotAllowTracks(True); area.SetDoNotAllowVias(True)
        area.SetDoNotAllowPads(False); area.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET()
        for layer in layers:
            ls.AddLayer(self.board.GetLayerID(layer))
        area.SetLayerSet(ls)
        outline = area.Outline()
        outline.NewOutline()
        for x, y in corners:
            outline.Append(MM(x), MM(y))
        self.board.Add(area)

    def power_copper(self):
        b = self.board
        gx0, gx1 = GAP_X
        gy0, gy1 = GAP_Y
        # ---- the isolation gap: an L of bare board round the cable's corner, on every layer
        self.keep_out([(0, gy0), (gx1, gy0), (gx1, H), (gx0, H), (gx0, gy1), (0, gy1)], "isolation gap")
        near = [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (gx1, H - 0.5), (gx1, gy0), (0.5, gy0)]       # the battery's side: all but the corner
        far = rectangle(0.5, gy1, gx0, H - 0.5)
        add_zone(b, "GND", ["F.Cu", "B.Cu"], near, priority=0)
        add_zone(b, "GND_F", ["F.Cu", "B.Cu"], far, priority=0)
        add_zone(b, "GND", ["In1.Cu"], near, priority=0, clearance=PLANE_GAP)
        add_zone(b, "GND_F", ["In1.Cu"], far, priority=0, clearance=PLANE_GAP)
        add_zone(b, "+5V_F", ["In2.Cu"], far, priority=0, clearance=PLANE_GAP)
        # ---- In2: 3.3 V everywhere on the battery's side, and the battery plane cut out of it (a higher priority:
        # KiCad pours the 3.3 V round it at the battery plane's own clearance, HV_GAP)
        add_zone(b, "+3V3", ["In2.Cu"], near, priority=0, clearance=PLANE_GAP)
        add_zone(b, "VBUS", ["In2.Cu"], self.vbus_plane(), priority=1, clearance=HV_GAP)
        # ---- the band on the front, from the left strip (the 12 V regulator's input) to tile 2's last column and bulk capacitor
        # Wrap the band around the brake control, leaving a route between
        # the driver and the comparator. Both limbs overlap the B.Cu feed
        # to a lug. Stitch each limb to both the feed and the inner bus.
        x, y0, y1 = BRAKE_X, *BAND
        band = [(9.,y0), (x+18.,y0), (x+18.,73.), (x+60.,73.),
                (x+60.,y0), (W-1.,y0), (W-1.,89.), (x+2.,89.),
                (x+2.,y1), (9.,y1)]
        add_zone(b,"VBUS",["F.Cu"],band,priority=2,clearance=HV_GAP)
        for col in (10,68):
            for dx in (-5., -3., -1., 1., 3., 4.):
                for y in (52.,55.,58.,61.,64.):
                    self.field_via("VBUS",x+col+dx,y)
        for n in circuit.CHANNELS:
            self.tile_copper(n)
            self.driver_copper(n)
        self.entry_copper()
        self.brake_copper()
        for hx, hy in MOUNT_HOLES:
            k = HOLE_KEEP / math.cos(math.pi / 8)
            self.keep_out([(hx + k * math.cos(math.pi / 8 + i * math.pi / 4), hy + k * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)], "mounting hole")

    def vbus_plane(self):
        """The battery plane's outline on In2.Cu: one piece. Under each power stage and round the top left of each
        gate driver (the channel board's staircase, which follows the driver's own supply pins), under the seam from
        the positive terminal down, and a strip 31.5 mm tall under the band and the bulk capacitors, from the left strip to
        tile 2's right edge."""
        def upper(x0):                                      # a tile's part above the strip, left to right
            du, dv = DRIVER_U - 72.0, DRIVER_V - 34.0       # the staircase was drawn for a driver at (72, 34)
            return [(x0 + 0.5, 13.7), (x0 + 37.5, 13.7), (x0 + 37.5, 3.6), (x0 + 84.0 + du, 3.6), (x0 + 84.0 + du, 22.5 + dv), (x0 + 77.0 + du, 22.5 + dv),
                    (x0 + 77.0 + du, 29.0 + dv), (x0 + 70.0 + du, 29.0 + dv), (x0 + 70.0 + du, 36.0 + dv), (x0 + 58.0 + du, 36.0 + dv), (x0 + 58.0 + du, 47.0)]
        top = 47.0
        return ([(9., top+1.), (7.5, top+1.), (7.5, 44.), (4., 44.), (4., 38.),
                 (11., 38.), (11., 43.), (14., 43.), (14., top), (TILE_X[1] + 0.5, top)] + upper(TILE_X[1]) + [(SEAM_X + 1.0, top), (SEAM_X + 1.0, 19.9), (TILE_X[2] + 0.5, 19.9)]
                + upper(TILE_X[2]) + [(BRAKE_X, top), (BRAKE_X, 1.0), (W-1., 1.0), (W-1., VBUS_PLANE_BOTTOM), (9.0, VBUS_PLANE_BOTTOM)])

    @staticmethod
    def plane_reaches(net, x, y):
        """Is there a plane of this net under this spot, at least 1 mm inside its edge? (For the router: where a via ends on its plane.)"""
        far = x < GAP_X[0] - 0.5 and y > GAP_Y[1] + 0.5
        near = not (x < GAP_X[1] + 0.5 and y > GAP_Y[0] - 0.5)
        from matplotlib.path import Path as MplPath
        if not hasattr(Dual, "_vbus_path"):
            Dual._vbus_path = MplPath(Dual.vbus_plane(None))
        in_vbus = bool(Dual._vbus_path.contains_point((x, y), radius=-1.0)) and bool(Dual._vbus_path.contains_point((x, y), radius=1.0))
        near_vbus = any(Dual._vbus_path.contains_point((x + dx, y + dy)) for dx in (-1.6, 0, 1.6) for dy in (-1.6, 0, 1.6))
        if net == "VBUS" and 18.45 <= y <= 49.25:
            if any(abs(x-x0-u) <= 5.4 for x0 in TILE_X.values() for u in COLUMN_U.values()):
                return False
        inside = 1.0 < x < W - 1.0 and 1.0 < y < H - 1.0
        return {"VBUS": in_vbus, "+3V3": inside and near and not near_vbus, "GND": inside and near, "GND_F": inside and far, "+5V_F": inside and far}[net]

    @staticmethod
    def phase_inner(x):
        return [(x-4.4, 19.45), (x+4.4, 19.45), (x+4.4, 41.4), (x+1.25, 41.4),
                (x+1.25, 48.25), (x-3.45, 48.25), (x-3.45, 41.4), (x-4.4, 41.4)]

    def tile_copper(self, n):
        """One channel's power copper: ../channel/layout.py's power_copper, column for column, moved to this tile."""
        b, x0 = self.board, TILE_X[n]
        m = lambda net: f"M{n}_{net}"                                               # noqa: E731
        us = sorted(COLUMN_U.values())
        # the heat island on the back under the three high-side tabs, one piece, on the battery's +
        add_zone(b, "VBUS", ["B.Cu"], rectangle(x0 + us[0] - ISLAND_HALF - 0.9, CORRIDOR[1], x0 + us[-1] + ISLAND_HALF + 0.9, BAND[1]), priority=2, clearance=HV_GAP)
        # Extend only under the shifted bulk positive terminals. Keep the centre clear.
        add_zone(b, "VBUS", ["F.Cu"], rectangle(x0 + 0.6, BAND[1] - .6, x0 + 67., Y_BULK - 3.), priority=3, clearance=HV_GAP)
        # ground on the front under the bulk capacitors' - pads, the tile's whole width
        add_zone(b, "GND", ["F.Cu"], rectangle(x0 + 0.6, Y_BULK + 2.6, x0 + 67.0, Y_BULK + 6.9), priority=2)
        a,bias_low=[self.r(f"power{n}","rest bias, "+side) for side in ("upper","lower")]
        self.track(m("BIAS_MID"),[self.pad_xy(a,"2"),self.pad_xy(bias_low,"1")],.25)
        self.track("VBUS",[self.pad_xy(a,"1"),(x0-.45,48.1)],.25)
        self.via("VBUS",x0-.45,48.1)
        self.track(m("PH_A"),[self.pad_xy(bias_low,"2"),(x0+2.1,38.775),(x0+4.5,38.775)],.25)
        for i in range(circuit.BULK_CAPS):
            self.bulk_vias_upright(self.r(f"power{n}", f"bulk capacitor {i + 1}, motor {n}"))
        for p, u in COLUMN_U.items():
            x = x0 + u
            lead = Y_LOW - LEAD_FAR
            add_zone(b, "GND", ["F.Cu"], [(x - 3.4, Y_SHUNT + 4.1), (x + 3.4, Y_SHUNT + 4.1), (x + 3.4, lead - 0.6), (x + 1.6, lead - 0.6),
                                          (x + 1.6, Y_LOW - 4.6), (x - 3.4, Y_LOW - 4.6)], priority=2)
            add_zone(b, m(f"PH_{p}"), ["F.Cu"], [(x - 3.4, Y_LOW - 3.9), (x + 3.4, Y_LOW - 3.9), (x + 3.4, Y_HIGH - 9.4), (x + 1.25, Y_HIGH - 9.4),
                                                 (x + 1.25, Y_HIGH - 4.6), (x - 3.4, Y_HIGH - 4.6)], priority=2, clearance=HV_GAP)
            add_zone(b, m(f"PH_{p}"), ["F.Cu"], rectangle(x - 3.4, Y_SHUNT + 1.7, x + 3.4, Y_SHUNT + 3.5), priority=2)
            add_zone(b, m(f"MOT_{p}"), ["F.Cu"], [(x - 1.7, Y_SHUNT - 4.3), (x + 3.7, Y_SHUNT - 4.3), (x + 3.7, Y_SHUNT - 1.6), (x + 1.75, Y_SHUNT - 1.6),
                                                  (x + 1.75, Y_SHUNT - 2.0), (x - 1.7, Y_SHUNT - 2.0)], priority=2, clearance=HV_GAP)
            gl, gr = ISLAND_BULGE[p]
            top, bottom = BULGE_Y
            w = ISLAND_HALF
            add_zone(b, m(f"PH_{p}"), ["B.Cu"], [(x - 3.6, Y_SHUNT + 1.8), (x + 3.6, Y_SHUNT + 1.8), (x + 3.6, top - gr), (x + 3.6 + gr, top), (x + 3.6 + gr, bottom),
                                                 (x + 3.6, bottom + gr), (x + 3.6, Y_LOW - 2.0), (x + w, Y_LOW - 2.0 + w - 3.6), (x + w, CORRIDOR[0]),
                                                 (x - w, CORRIDOR[0]), (x - w, Y_LOW - 2.0 + w - 3.6), (x - 3.6, Y_LOW - 2.0), (x - 3.6, bottom + gl),
                                                 (x - 3.6 - gl, bottom), (x - 3.6 - gl, top), (x - 3.6, top - gl)], priority=2, clearance=HV_GAP)
            add_zone(b, m(f"MOT_{p}"), ["B.Cu"], rectangle(x - 3.6, Y_MOTOR - 2.0, x + 3.6, Y_SHUNT - 1.5), priority=2, clearance=HV_GAP)
            for kind in ("high", "low"):
                self.thermal_vias_filled(self.r(f"power{n}", f"{kind} side {p}, motor {n}"))
            # Tie the pull-downs to the actual gate and source lands
            # before allowing the router to touch those gate nets.
            for kind in ("high","low"):
                q=self.r(f"power{n}",f"{kind} side {p}, motor {n}")
                r=self.r(f"power{n}",f"gate discharge {kind} {p}, motor {n}")
                for a,bpin in (("1","1"),("2","3")):
                    x1,y1=self.pad_xy(r,a)
                    x2,y2=self.pad_xy(q,bpin)
                    path=[(x1,y1),(x2,y1),(x2,y2)] if a=="2" else [(x1,y1),(x2,y1+abs(x1-x2)),(x2,y2)]
                    self.track(self.parts[r]["pads"][a],path,.25)
            # Run in parallel with the back island. Continue through
            # the crossing under the high-side source on In2 only.
            net = m(f"PH_{p}")
            add_zone(b, net, ["In2.Cu"], self.phase_inner(x), priority=3, clearance=HV_GAP)
            add_zone(b, net, ["B.Cu"], rectangle(x-1.65, 46.45, x+.95, 48.25),
                     priority=3, clearance=HV_GAP)
            self.via_grid(net, x, HIGH_ROWS)
            self.via_grid("GND", x, SOURCE_ROWS)
            self.via_grid(m(f"PH_{p}"), x, PH_VIAS)
            self.via_grid(m(f"MOT_{p}"), x, MOT_VIAS)

    def bulk_vias_upright(self, ref, across=2.35, along=1.6):
        """Four vias for each pad of an upright bulk capacitor down to its plane (+ on In2, - on In1): two left of the
        pad and two right, each joined to it by a short 0.6 mm track (../channel/layout.py's bulk_vias, turned)."""
        for pad in self.placed[ref].Pads():
            px, py = boardlib.xy(pad.GetPosition())
            for dx in (-across - 0.75, across + 0.75):
                for dy in (-along / 2, along / 2):
                    self.via(pad.GetNetname(), px + dx, py + dy)
                    self.track(pad.GetNetname(), [(px + dx, py + dy), (px, py + dy)], width=0.6)

    def brake_copper(self):
        """Wide rails both faces with the brake drain as an isolated thermal island.
        Gate and recirculation source of the upper device both join that island."""
        def zone(net, x0, y0, x1, y1, layers=("F.Cu","B.Cu"), priority=4):
            add_zone(self.board, net, list(layers), rectangle(BRAKE_X+x0,y0,BRAKE_X+x1,y1),
                     priority=priority, clearance=0.6 if net!="GND" else 0.2)
        driver=self.r("brake","brake gate driver")
        # Short bypass to VDD and the inner return. Both gate traces are fixed
        # so later signal negotiation cannot take them around the power stage.
        close=self.r("brake","brake gate driver bypass")
        res=self.r("brake","brake driver reservoir")
        self.track("+12V",[self.pad_xy(driver,"6"),self.pad_xy(close,"1"),self.pad_xy(res,"1")],.55)
        for cap in (close,res):
            self.via("GND", *self.pad_xy(cap,"2"))
        self.via("GND", *self.pad_xy(driver,"3"))
        for branch, out, sw in (("A",10.,28.),("B",68.,50.)):
            drain = "DUMP_SW_"+branch
            zone("VBUS", out-8., 1.5, out+8., 28.)
            # A second path in parallel with the In2 plane from band to lug.
            zone("VBUS",out-8.,27.,out+8.,66.,layers=("B.Cu",),priority=3)
            zone(drain,sw-8.,1.5,sw+8.,36.3)
            zone(drain,min(sw,out)-5.5,28.25,max(sw,out)+5.5,36.3,layers=("F.Cu",),priority=5)
            zone("GND",sw+.7,36.8,sw+6.6,45.,priority=5)
            for name in ("switch","recirculation diode"):
                self.thermal_vias_filled(self.r("brake",f"brake {branch} {name}"))
            for xi in range(5):
                for yi in range(6):
                    self.field_via("GND",BRAKE_X+sw+1.25+xi,37.4+yi)
            cap = self.r("brake",f"brake {branch} local bypass")
            for pin,net in [("1","VBUS"),("2","GND")]:
                x,y=self.pad_xy(cap,pin)
                for d in (-.85,.85):
                    self.via(net,x+d,y)
            # Route the low impedance gate path explicitly, keeping the cable
            # node separate from both the gate and the source at all times.
            q=self.r("brake",f"brake {branch} switch")
            r=self.r("brake",f"brake {branch} gate series")
            pd=self.r("brake",f"brake {branch} gate pull down")
            x,y=self.pad_xy(q,"1")
            g0,h0=self.pad_xy(driver,"7" if branch=="A" else "5")
            g1,h1=self.pad_xy(r,"1")
            self.track("DUMP_DRV_"+branch,[(g0,h0),(g0,42.95),
                                        (g0+(1 if g1>g0 else -1)*(h1-42.95),h1),(g1,h1)],.5)
            gate="DUMP_G_"+branch
            self.track(gate,[(x,y),(x,44.25),self.pad_xy(r,"2")],.5)
            self.track(gate,[(x,44.25),self.pad_xy(pd,"1")],.35)

    def entry_copper(self):
        """Battery input downstream of the pack fuse and disconnect.
        Three copper paths in parallel, all tied by the terminal's nine
        holes and additional vias. The return surrounds the negative lug."""
        b, sx = self.board, SEAM_X
        def rect(x0, y0, x1, y1):
            return rectangle(sx+x0, y0, sx+x1, y1)
        # Leave a continuous 3V3 lane north of the positive terminal.
        # Closing it to y=1 isolated the right driver's logic supply.
        shape = [(sx+1, 3.6), (sx+17, 3.6), (sx+17, 22.4), (sx+34, 22.4),
                 (sx+34, BAND[0]+.5), (sx+1, BAND[0]+.5)]
        add_zone(b, "VBUS", ["F.Cu", "B.Cu", "In2.Cu"], shape, priority=3, clearance=HV_GAP)
        add_zone(b, "GND", ["F.Cu", "B.Cu"], rect(18,1,35,21.6), priority=3)
        for net, x0 in (("VBUS", 2.0), ("GND", 20.0)):
            for i in range(15):
                for y in (16.6,17.6,18.6):
                    self.field_via(net, sx+x0+i, y)
        for y in range(26, 50, 3):
            for dx in range(3, 34, 5):
                self.field_via("VBUS", sx + dx, float(y))
        u = self.r("supply","12 V regulator")
        boot = self.r("supply","12 V regulator boot capacitor")
        for q,i,net in [("7","1","BK12_BST"),("8","2","BK12_SW")]:
            self.track(net,[self.pad_xy(u,q),self.pad_xy(boot,i)],.35)
        for i in (1,2):
            a = self.pad_xy(self.r("supply",f"12 V regulator input, {i} of 4"),"1")
            b = self.pad_xy(self.r("supply",f"12 V regulator input, {i+2} of 4"),"1")
            self.track("VBUS",[a,b],.8)
            self.via("VBUS",a[0],40.6)
            if i==1:
                self.track("VBUS",[a,self.pad_xy(u,"2"),self.pad_xy(u,"3"),(a[0],40.635)],.35)
        # the 12 V regulator's exposed pad: four vias under it to the ground plane, its way to lose heat (footprint
        # review, 2026-12-10). COST: open vias in a soldered pad draw solder down; a maker's "filled" or "tented" vias cure it.
        ep = max((p for p in self.placed[self.r("supply", "12 V regulator")].Pads() if p.GetNetname() == "GND"),
                 key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())
        ex, ey = boardlib.xy(ep.GetPosition())
        for dx in (-0.6, 0.6):
            for dy in (-0.6, 0.6):
                self.via("GND", ex + dx, ey + dy)

    # ---------------------------------------------------------- routing
    def driver_copper(self, n):
        """The short connections determined by the pin order of the QFN.
        Positions below are in mm relative to the driver's centre. Use the
        actual pad coordinates for both ends so a moved part is checked."""
        drv = f"driver{n}"
        x0, y0 = TILE_X[n] + DRIVER_U, DRIVER_V
        at = lambda x, y: (x0 + x, y0 + y)
        chip = self.r(drv, f"gate driver, motor {n}")

        def link(pin, cap, pad, *corners):
            ref = self.r(drv, cap)
            net = self.parts[ref]["pads"][str(pad)]
            assert self.parts[chip]["pads"][str(pin)] == net
            self.track(net, [self.pad_xy(chip, str(pin)), *[at(*xy) for xy in corners], self.pad_xy(ref, str(pad))], 0.2)

        def connect(ref, pad, x, y):
            net = self.parts[ref]["pads"][str(pad)]
            self.track(net, [self.pad_xy(ref, str(pad)), at(x, y)], 0.3)
            self.via(net, *at(x, y))

        self.bulk_vias_upright(self.r(drv,"CVM2"))
        # Pins 5 and 7 of the enable AND pair are one short local
        # feedback connection. Leave pin 6 open on the outside for SYS_OK.
        logic = self.r(f"trip{n}", f"enable gates, motor {n}")
        u,v = self.pad_xy(logic,"5")
        u2,v2 = self.pad_xy(logic,"7")
        assert abs(u-u2)<.001 and abs(v-v2-1.3)<.001
        self.track(f"M{n}_EN_REQ",[(u,v),(u-1.,v),(u-1.,v2),(u2,v2)],.2)

        # Alternate the distances to the first filled via. The nearest
        # via clears the neighbouring 0.24 mm pad. Spacing 0.5 mm in
        # one direction and at least 0.60 in the other leaves >0.58 mm
        # between the 0.20 mm drills. The back layer has no bypass parts.
        for pin, coord in {8:(-4.,.75), 9:(-4.62,1.25), 10:(-4.,1.75),
                           37:(2.75,-4.05),38:(2.25,-4.7),39:(1.75,-4.05),
                           31:(4.05,-.25),32:(4.7,-.75),33:(4.05,-1.25)}.items():
            net = self.parts[chip]["pads"][str(pin)]
            self.track(net,[self.pad_xy(chip,str(pin)),at(*coord)],.2)
            self.via(net,*at(*coord),size=.4,drill=.2)
        link(2, "CVGLS", 1, (-3.8, -2.25), (-4.03, -2.48), (-4.03, -4.4))
        link(3, "CSW, charge pump", 2, (-3.985, -1.75), (-4.48, -2.245), (-4.48, -2.51))
        link(4, "CSW, charge pump", 1, (-4.12, -1.25), (-4.37, -1.5))
        link(5, "CVM1", 1, (-4.23, -0.6))
        link(6, "CVCP", 2, (-5.968, -0.25))
        link(7, "CVCP", 1, (-4.51, 0.25), (-5.16, 0.9), (-5.16, 1.722))
        link(26, "CVREF", 1)
        link(40, "CDVDD", 1, (1.25, -5.125))
        link(43, "CIN", 1, (-0.25, -4.45), (0.15, -4.85))
        link(44, "CVCC", 1, (-0.75, -3.85))
        for cap, x, y in [("CVGLS", -7.65, -5.25), ("CVM1", -8.75, -2.5),
                          ("CDVDD", 2.65, -9.22), ("CVCC", -2.35, -7.62),
                          ("CIN", 0.15, -10.65), ("CVREF", 6.15, 3.8)]:
            connect(self.r(drv, cap), 2, x, y)
        connect(self.r(drv, "CVM1"), 1, -8.75, -0.6)
        connect(self.r(drv, "CIN"), 1, 0.15, -7.95)
        for g, name, u in [(f"sense{n}", "bus voltage", 23.0), (f"trip{n}", "over-voltage", 46.0)]:
            a = self.r(g, name + " divider, upper 1")
            b = self.r(g, name + " divider, upper 2")
            connect(a, 1, u + 0.5 - DRIVER_U, 78.25 - DRIVER_V)
            self.track(self.parts[a]["pads"]["2"], [self.pad_xy(a, "2"), self.pad_xy(b, "1")])

        b = self.r(f"trip{n}", "over-voltage divider, upper 2")
        c = self.r(f"trip{n}", "over-voltage divider, upper 3")
        self.track(self.parts[b]["pads"]["2"], [self.pad_xy(b, "2"), self.pad_xy(c, "1")])

    def sense_pairs(self):
        """Each shunt's two measuring tracks, laid by hand as a close pair from the shunt's sense fingers to its
        amplifier (the channel board's pattern, ../channel/layout.py sense_pairs: the two run 0.5 mm apart centre to
        centre so the loop they enclose, which is what picks up the half-bridge's switching, stays small)."""
        apart, outer, bend = 0.5, 4.5, 0.4
        for n in (1, 2):
            for p in "ABC":
                fp = self.placed[self.r(f"power{n}", f"shunt {p}, motor {n}")]
                amp = self.placed[self.r(f"sense{n}", f"current amplifier {p}, motor {n}")]
                cx, cy = boardlib.xy(fp.GetPosition())
                v = 1 if boardlib.xy(amp.GetPosition())[1] > cy else -1
                for pad in fp.Pads():
                    net = pad.GetNetname()
                    if "_SNS_" not in net:
                        continue
                    px, py = boardlib.xy(pad.GetPosition())
                    side = -1 if py < cy else 1
                    lane = cy + side * apart / 2
                    down = cx - (outer - apart if side == v else outer)
                    qx, qy = boardlib.xy(next(q for q in amp.Pads() if q.GetNetname() == net).GetPosition())
                    self.track(net, [(px, py), (px, lane + side * bend), (px - bend, lane), (down + bend, lane), (down, lane + v * bend), (down, qy), (qx, qy)])

    def route_blocks(self):
        """Where the router may lay nothing: the isolation gap, the board's rim, the mounting holes and the module's
        spacer holes."""
        blocks = [(0, GAP_Y[0] - 0.3, GAP_X[1] + 0.3, GAP_Y[1] + 0.3), (GAP_X[0] - 0.3, GAP_Y[0] - 0.3, GAP_X[1] + 0.3, H),
                  (0, 0, W, 1.2), (0, H - 1.2, W, H), (0, 0, 1.2, H), (W - 1.2, 0, W, H)] + chan.Layout.hole_blocks()
        reach = MODULE_HOLE / 2 + 0.9
        blocks += [(x - 1.15, y - 1.15, x + 1.15, y + 1.15) for x, y in self.marks]
        return blocks + [(x - reach, y - reach, x + reach, y + reach) for x, y in self.module_holes]

    def make_negotiator(self, log, extra_blocks=()):
        """The negotiating router (tools/router/negotiate.py) on the board as it stands, with this board's rules:
        0.6 mm between battery voltage and logic, the stops' nets protected, widths, the planes, and 0.15 mm tracks
        allowed round the module's sockets (their pads are 0.2 mm wide, 0.4 mm apart)."""
        import negotiate
        import netkinds
        nets = sorted({p.GetNetname() for fp in self.placed.values() for p in fp.Pads() if p.GetNetname()})
        high = [n for n in nets if is_hv(n)]
        local = [n for n in nets if matches(n, DRIVER_LOCAL)]
        safety = [n for n in nets if n not in high and n not in local and matches(n, SAFETY_NETS)]
        neg = negotiate.Negotiator(
            self.board, ["F.Cu", "B.Cu"], width=SIGNAL, clearance=0.2, via=0.6, drill=0.3, pitch=0.1, via_cost=20.0,
            layer_cost={"F.Cu": 1.0, "B.Cu": 1.3}, free_nets=("GND", "GND_F"), plane_layers=("In1.Cu", "In2.Cu"),
            blocks=self.route_blocks() + list(extra_blocks), edge_clearance=0.3, hole_clearance=0.25, hole_gap=0.5, min_width=FINE,
            pair_rule=(high, local + ["unconnected-*"], HV_GAP), log=log)
        # self.save() refills before each phase. Land the driver
        # returns on the filled switch-node copper, clear of gate voids.
        neg.filled_terminals = {n for n in nets if re.fullmatch("M[12]_(PH|MOT)_[ABC]", n)}
        neg.net_width = {n: WIDE for n in nets if is_wide(n)}
        neg.net_width.update({n: (WIDE if n == "VBUS" else 0.3) for n in nets if n in PLANES})
        boxes = [self.box(r_) for r_, (_, note, _) in self.notes.items() if note.startswith("the module's socket")]
        neg.set_area([(x0 - 1.0, y0 - 0.5, x1 + 1.0, y1 + 0.5) for x0, y0, x1, y1 in boxes], 0.2, FINE)
        if not hasattr(self, "_plane_masks"):
            self._plane_masks = {net: self.plane_mask(neg, net) for net in PLANES}
        for net in PLANES:
            neg.set_plane(net, self._plane_masks[net])
        neg.penalty = self.no_plane_penalty(neg)
        neg.protect = set(safety) | set(high) | set(local)
        inductors = []
        for ref, fp in self.placed.items():
            if any(fnmatch.fnmatchcase(ref, q) for q in netkinds.NOISY_PARTS):
                inductors.append(self.box(ref))
        # the channel board's kinds of net (noisy, quiet, slow) and pairs, read with each channel's prefix taken off
        kind, pairs = netkinds.kind, netkinds.PAIRS
        try:
            netkinds.kind = lambda net: kind(bare(net))
            netkinds.PAIRS = [("CANH", "CANL")]
            neg.mark_noise(netkinds.NOISY + ["M?_" + q for q in netkinds.NOISY] + ["BK*_SW", "BK*_BST", "DUMP_SW_?", "DUMP_G_?"], inductors)
            self.kinds_told = netkinds.apply(neg, [n for n in nets if n not in high and n not in local and n not in PLANES], protected=neg.protect)
        finally:
            netkinds.kind, netkinds.PAIRS = kind, pairs
        if TRIAL:
            neg.pack_limit = 0
            neg.tidy_sweeps = 0
        return neg

    def negotiate(self, name, keep=None, extra_blocks=(), rounds=200, time_limit=3600):
        """One negotiation. keep(net, piece position) says which nets and which of a plane net's pieces take part."""
        log_file = open(HERE / "out" / f"route-{name}.log", "w")
        def log(text):
            log_file.write(text + "\n"); log_file.flush()
        neg = self.make_negotiator(log, extra_blocks)
        def where(piece):
            if isinstance(piece, frozenset):
                c = next(iter(piece))
                c = c[-1] if isinstance(c, tuple) else c       # (layer, cell)
                return float(neg.g.xs[c % neg.nx]), float(neg.g.ys[c // neg.nx])
            return boardlib.xy(piece.GetPosition())
        todo = {}
        for net in sorted({p.GetNetname() for fp in self.placed.values() for p in fp.Pads() if p.GetNetname() and not p.GetNetname().startswith("unconnected")}):
            pieces = neg.islands(net)
            if keep:
                pieces = [q for q in pieces if keep(net, where(q))]
            if len(pieces) > 1 or (net in neg.planes and any(q not in neg._grounded for q in pieces)):
                todo[net] = pieces
        began = time.time()
        result = neg.run(todo, rounds=rounds, patience=22 if TRIAL else 30, time_limit=time_limit, pack=not TRIAL)
        print(f"  routing, {name}: {len(todo)} nets ({sum(n in neg.protect for n in todo)} protected), {result['rounds']} rounds, "
              f"{len(result['in_conflict'])} still in conflict, of which {len(result['clashing'])} left off, {result['no_path']} connections with no path, "
              f"{time.time() - began:.0f} s" + (": " + " ".join(sorted(result["clashing"])) if result["clashing"] else ""), flush=True)
        neg.lay(skip=result["clashing"])
        for net in result["clashing"]:
            self.problems.append(f"{name}: {net} still in conflict after negotiation, left unrouted" + (" (a SAFETY or battery-voltage net)" if net in neg.protect else ""))
        if result["no_path"]:
            self.problems.append(f"{name}: {result['no_path']} connections found no path (see out/route-{name}.log)")
        return result

    def route_left(self):
        """The left half first: channel 1, the supplies, CAN, and the module's socket J2. Every net's pieces left of the
        seam's middle, with the right half walled off. route_rest then does the right half and whatever spans both.

        TRIED FIRST, 2026-12-10, AND DROPPED: channel 1's own 78 nets routed alone in its tile and the result copied
        92 mm right for channel 2. It routed in 17 rounds, but with only the tile's own nets in the negotiation their
        tracks shut in pins of the nets that go on to the module (both converters' MOSI and chip-select pins, a trip
        gate's input, the encoder switch's 5 V): 22 connections then had no path at all. And a copy cannot leave
        the right lanes: channel 1's module pins are to its right, channel 2's to its left. So the two channels are
        ALIKE IN PLACEMENT, POWER COPPER AND SENSE PAIRS, NOT IN THEIR SIGNAL TRACKS."""
        middle = SEAM_X + SEAM / 2
        self.negotiate("left", lambda net, at: at[0] <= middle, extra_blocks=[(middle + 0.5, 0, W, H)], time_limit=TILE_SECONDS)

    def route_rest(self):
        self.negotiate("rest", time_limit=REST_SECONDS)

    def repair(self):
        import negotiate
        log_file = open(HERE / "out" / "route-repair.log", "w")
        def say(text):
            log_file.write(text + "\n"); log_file.flush()
            if text.startswith("repair"):
                print("  " + text, flush=True)
        used, left = negotiate.repair(self.board, BOARD, lambda board: self.make_negotiator(say), rounds=3, run_rounds=60, log=say, before_save=self.save)
        if left:
            self.problems.append(f"repair: gave up with {sum(left.values())} pairs still listed, on " + " ".join(sorted(left)))

    # ---------------------------------------------------------- saving
    def save(self, final=False):
        self.board.BuildConnectivity()
        boardlib.refill_zones(self.board)
        pcbnew.SaveBoard(str(BOARD), self.board)
        if final:                                           # poured once more from the file (../channel/layout.py, save)
            # The KiCad 10 Python binding exposes a raw pointer for the
            # stack description. Write it once, then read it through KiCad
            # and save it again. manufacturing.py checks the resulting file.
            from manufacturing import add_stack
            add_stack(BOARD, STACK)
            again = pcbnew.LoadBoard(str(BOARD))
            again.BuildConnectivity()
            boardlib.refill_zones(again)
            pcbnew.SaveBoard(str(BOARD), again)


def main():
    stages, mark = [], [time.time()]

    def lap(name):
        stages.append(f"{name} {time.time() - mark[0]:.0f}")
        mark[0] = time.time()

    write_rules()
    write_project()
    for name in ("W", "H", "PLANES", "BOARD", "HOLE_KEEP", "MOUNT_HOLES"):      # the borrowed helpers read these from their own file
        setattr(chan, name, globals()[name])
    layout = Dual()
    layout.place_all()
    # POLARITY, large (footprint review, 2026-12-10): this board has no reverse-battery protection, and a bulk can
    # fitted backwards fails. A + and a - beside the battery pads, a + above each bulk can's + pad, outside its body.
    layout.text("+", SEAM_X + BATT_P[0] - 7.9, BATT_P[1], 2.6)
    layout.text("-", SEAM_X + BATT_N[0] + 7.9, BATT_N[1], 2.6)
    for ref, (_, note, _) in layout.notes.items():
        if note=="CVM2":
            px,py=layout.pad_xy(ref,"1")
            layout.text("+",px-3.6,py+2.7,1.3)
        if note.startswith("bulk capacitor"):
            px, py = boardlib.xy(next(p for p in layout.placed[ref].Pads() if p.GetNetname() == "VBUS").GetPosition())
            layout.text("+", px + 3.9, Y_BULK - 5.8, 1.2)
    # Reserve the module orientation, holes and polarity markings before references.
    layout.label_parts(obstacles=[g for g in layout.board.GetDrawings()
                                  if g.GetLayer() == pcbnew.F_SilkS or
                                  (g.GetLayer() == pcbnew.Edge_Cuts and g.GetShape() == pcbnew.SHAPE_T_CIRCLE)])
    for ref, (_, note, _) in layout.notes.items():          # the sockets' names are printed inside the module's outline (module_marks)
        if note.startswith("the module's socket"):
            layout.placed[ref].Reference().SetVisible(False)
    lap("place")
    print(f"placed {len(layout.placed)} parts on a {W:.0f} by {H:.0f} mm board")
    if STOP != "place":
        layout.power_copper()
        lap("power copper")
    if STOP not in ("place", "power"):
        layout.sense_pairs()
        layout.save()
        layout.route_left()
        lap("the left half")
        layout.save()
        pcbnew.SaveBoard(str(HERE / "out" / "dual-after-left.kicad_pcb"), layout.board)
        if STOP != "left":
            layout.route_rest()
            lap("the rest")
            layout.save()
            pcbnew.SaveBoard(str(HERE / "out" / "dual-after-rest.kicad_pcb"), layout.board)
            if STOP != "rest":
                layout.repair()
                lap("repair")
    layout.save(final=True)
    lap("fill and save")
    print("  seconds by stage: " + ", ".join(stages))
    print(f"  printed names: {len(layout.placed) - len(layout.hidden)} placed, {len(layout.hidden)} not printed" + (": " + " ".join(layout.hidden) if layout.hidden else ""))
    for problem in layout.problems:
        print("  PROBLEM", problem)


if __name__ == "__main__":
    main()
