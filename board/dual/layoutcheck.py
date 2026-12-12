#!/usr/bin/env python3
"""Checks on the two-channel board's layout (kicad/dual.kicad_pcb, written by layout.py). Run by check.py's side:
`python3 board/dual/layoutcheck.py`; it exits 0 only if no line says FAIL.

What it does, in order:
  1. The stack-up, and the sums everything below rests on, each against a hand calculation.
  2. The power copper: each link of the battery's loop measured on the board as built (the method of
     ../channel/powerpaths.py: cuts across the current every 0.1 mm, the FILLED copper on each cut added up), with
     the hand figure for the same link beside it, and how warm it gets at the currents sim/15_limits found.
  3. The connection from the externally fused terminal to both channels.
  4. The module's two sockets as placed on the board, against Sipeed's constraint; nothing under the module.
  5. The CAN isolation gap: no copper in it, and each side's copper on its own side.
  6. The gate drivers' capacitors: distance along the copper to their pins (../channel/drivercaps.py's measure).
  7. KiCad's own rule check with schematic parity, and every connection still unrouted, by net, the stops' nets first.

A line is PASS, FAIL or OPEN. OPEN is a shortfall that is known, measured and written down, which this script
cannot settle: it does not fail the run, and it is never printed as a pass. Each is in LAYOUT.md.

NOT COVERED (also said where it applies): how current crowds where it leaves a pad or a group of vias; heat from
one link warming the next; the copper's real thickness after plating and etching; whether a fabricator can make
0.2 mm gaps in 70 um copper (no fabricator's page for 2 oz was read: OPEN); creepage along the board's surface
under conformal coating or dirt; signal quality of any track; the module's own heat.
"""
import csv
import json
import math
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.argv, _argv = sys.argv[:1], sys.argv
sys.path.insert(0, str(HERE))
import layout as L  # noqa: E402     (this board's layout script: its constants, and through it circuit.py)
sys.argv = _argv
import numpy  # noqa: E402
import pcbnew  # noqa: E402
import drivercaps  # noqa: E402      (../channel's, on the path through layout.py)

circuit = L.circuit
mm = pcbnew.ToMM
BOARD = pathlib.Path(_argv[1]) if len(_argv) > 1 else HERE / "kicad" / "dual.kicad_pcb"      # (another copy of the board, for trying things: its .kicad_pro and .kicad_dru beside it)
THICK = L.STACK                                   # m of copper a layer: 70 um outside, 35 um inside (layout.py)
RHO = 1.72e-8 * (1 + 0.0039 * 80)                 # ohm m, copper at 100 C                                 [physical constant, as powerpaths.py]
PLATING, VIA_DRILL, BOARD_THICK = 25e-6, 0.3e-3, 1.6e-3      # m                                          [assumed, as ../channel/powerpaths.py]
PAD_PATH = 0.5e-3 / 3.0                           # m2 K/W: the soft pad between the board's back and the frame [assumed, as ../channel/thermal.py]
BOARD_PATH = BOARD_THICK / 0.3                    # m2 K/W: 1.6 mm of glass-epoxy                           [assumed, typical]
K_COPPER = 390.0
STEP = 0.1
# The currents: sim/15_limits/README.md. 76 A is the most one phase holds with the rotor clamped; about 47 A comes
# from the battery for one channel at its corner, about 95 A for two.
I_PHASE, I_CHANNEL, I_BOTH = 76.0, 47.0, 95.0
RISE_LIMIT = 40.0                                 # deg C a link may warm above the frame at those currents [design decision: the channel board's LIMIT_60]
HAND_TOLERANCE = 0.30                             # a measured link may differ from its hand figure by this fraction: holes, clearances
                                                  # round other nets' vias and the corners of the real copper are not in the hand figure
OZ = 35e-6                                        # m of copper per "ounce"                                 [the usual figure, no standard read]
GAP_LEAST = 3.0                                   # mm of bare board across the isolation gap: the channel board's figure (its check.py, KNOWN_GAP_COPPER)
KNOWN_FAR_DRIVER_CAPS = ["CVM1", "CVCP", "CVGLS", "CSW", "CDVDD", "CIN", "CVCC"]    # the channel board's recorded list (../channel/check.py): a worse list fails
MAX_TO_CAP, MAX_CAP_TO_VIA = 4.0, 3.0             # mm: the channel board's limits (its check.py; a design decision, the datasheet gives no figure)

ok, opened = True, []


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def still_open(text):
    opened.append(text)
    print(f"  OPEN  {text}")


board = pcbnew.LoadBoard(str(BOARD))
VIAS = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
HOLES = [(mm(v.GetPosition().x), mm(v.GetPosition().y), mm(v.GetDrill()) / 2) for v in VIAS]
HOLES += [(mm(p.GetPosition().x), mm(p.GetPosition().y), mm(p.GetDrillSize().x) / 2) for f in board.GetFootprints() for p in f.Pads() if p.GetDrillSize().x > 0]
NOTE = {ref: (group, note) for group, ref, _, _, _, _, _, note in circuit.PARTS}
REF = {v: k for k, v in NOTE.items()}
fp_of = board.FindFootprintByReference
_edges = {}


def edges(net, layer):
    """Every edge of the filled copper of one net on one layer, as arrays (../channel/powerpaths.py)."""
    if (net, layer) not in _edges:
        lid = board.GetLayerID(layer)
        x0, y0, x1, y1 = [], [], [], []
        for z in board.Zones():
            if z.GetNetname() != net or not z.IsOnLayer(lid) or z.GetIsRuleArea():
                continue
            polys = z.GetFilledPolysList(lid)
            for i in range(polys.OutlineCount()):
                for chain in [polys.Outline(i)] + [polys.Hole(i, j) for j in range(polys.HoleCount(i))]:
                    pts = [(mm(chain.CPoint(k).x), mm(chain.CPoint(k).y)) for k in range(chain.PointCount())]
                    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                        x0.append(ax); y0.append(ay); x1.append(bx); y1.append(by)
        _edges[(net, layer)] = tuple(numpy.array(v) for v in (x0, y0, x1, y1))
    return _edges[(net, layer)]


def copper_on_cut(net, layer, along, at, lo, hi):
    """mm of filled copper of one net on one straight cut, drilled holes taken off. along="x": the cut runs in x at y = at."""
    x0, y0, x1, y1 = edges(net, layer)
    if not len(x0):
        return 0.0
    if along != "x":
        x0, y0, x1, y1 = y0, x0, y1, x1
    at += 1e-5
    hit = (y0 > at) != (y1 > at)
    cross = numpy.sort(x0[hit] + (at - y0[hit]) * (x1[hit] - x0[hit]) / (y1[hit] - y0[hit]))
    spans = [(max(a, lo), min(b, hi)) for a, b in zip(cross[0::2], cross[1::2]) if min(b, hi) > max(a, lo)]
    total = sum(b - a for a, b in spans)
    for hx, hy, r in HOLES:
        if along != "x":
            hx, hy = hy, hx
        if abs(hy - at) < r:
            half = math.sqrt(r * r - (hy - at) ** 2)
            total -= sum(max(0.0, min(b, hx + half) - max(a, hx - half)) for a, b in spans)
    return total


def link(net, layers, flow, start, end, lo, hi):
    """(ohm, narrowest cross-section mm2, where, {layer: mm} there, length mm) walking from start to end along `flow`."""
    across = "y" if flow == "x" else "x"
    total, worst = 0.0, None
    count = max(1, int(round((end - start) / STEP)))
    step = (end - start) / count
    for i in range(count):
        at = start + (i + 0.5) * step
        widths = {layer: copper_on_cut(net, layer, across, at, lo, hi) for layer in layers}
        area = sum(w * THICK[layer] * 1e3 for layer, w in widths.items())
        if area <= 0:
            return float("inf"), 0.0, at, widths, end - start
        total += RHO * step * 1e-3 / (area * 1e-6)
        if worst is None or area < worst[0]:
            worst = (area, at, widths)
    return total, worst[0], worst[1], worst[2], end - start


def rise(amps, area_mm2, layers, length_mm):
    """Rough rise, deg C, of the narrowest cut above the frame (../channel/powerpaths.py, rise: the heat made in the
    strip leaves through the board and the pad to the frame, and along the copper into the ends of a short link)."""
    thickness = sum(THICK[layer] for layer in layers)
    path = PAD_PATH if list(layers) == ["B.Cu"] else BOARD_PATH + PAD_PATH
    density = amps / (area_mm2 * 1e-6)
    spread = math.sqrt(K_COPPER * thickness * path)
    return density ** 2 * RHO * thickness * path * (1 - 1 / math.cosh(length_mm * 1e-3 / (2 * spread)))


def ipc(width_mm, layer, degrees=20.0):
    """Amps for a given rise by the formula usually quoted from IPC-2221: I = k dT^0.44 A^0.725, A in square mils,
    k = 0.048 outside and 0.024 inside. FROM MEMORY, UNVERIFIED: the standard was not read (the same warning as
    ../channel/powerpaths.py). Printed for comparison only; no pass or fail rests on it."""
    area = (width_mm / 0.0254) * (THICK[layer] * 1e3 / 0.0254)
    return (0.048 if layer in ("F.Cu", "B.Cu") else 0.024) * degrees ** 0.44 * area ** 0.725


def pad_box(pad):
    b = pad.GetBoundingBox()
    return mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom())


def big_pad(fp, net):
    return max((p for p in fp.Pads() if p.GetNetname() == net), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())


def measured(name, amps, net, layers, flow, start, end, lo, hi, hand_width=None):
    """One link: measure, print, compare with the hand figure (a plain strip hand_width mm wide on each layer), judge the rise."""
    r, area, at, widths, length = link(net, layers, flow, start, end, lo, hi)
    if not (length > 0 and area > 0 and 0 < r < float("inf")):
        report(False, f"{name}: measured {length:.1f} mm long, {area:.3f} mm2: a link must have a positive length, copper all the way and a resistance")
        return None
    warm = rise(amps, area, layers, length)
    cut = ", ".join(f"{w:.1f} mm on {layer}" for layer, w in widths.items())
    by_ipc = sum(ipc(w, layer) for layer, w in widths.items() if w > 0)
    text = (f"{name}: {length:.1f} mm long, {r * 1e3:.3f} mOhm, {amps * amps * r:.2f} W at {amps:.0f} A; narrowest cut at {flow} = {at:.1f}: {cut} = {area:.2f} mm2, "
            f"{amps / area:.0f} A/mm2, warms about {warm:.0f} C (limit {RISE_LIMIT:.0f}). The IPC-2221 formula (unverified) gives {by_ipc:.0f} A for 20 C on that cut")
    passed = warm <= RISE_LIMIT
    if hand_width is not None:
        hand = RHO * length * 1e-3 / sum(hand_width * 1e-3 * THICK[layer] for layer in layers)
        off = r / hand - 1
        text += f". By hand, a plain strip {hand_width:.1f} mm wide on each layer: {hand * 1e3:.3f} mOhm ({off:+.0%}; allowed {HAND_TOLERANCE:.0%})"
        passed = passed and abs(off) <= HAND_TOLERANCE
    report(passed, text)
    return r, area, warm


# ------------------------------------------------------------------------------------------------ 1. stack-up
print("1. The stack-up, and the sums")
print(f"        four layers: front and back {THICK['F.Cu'] * 1e6:.0f} um ('2 oz'), the two inner {THICK['In1.Cu'] * 1e6:.0f} um ('1 oz'). In1 is ground, In2 is 3.3 V and the battery's plane.")
print("        Stack in the drawing is checked against the build notes below. The assumed plating still needs shop confirmation.")
sheet = RHO / THICK["F.Cu"]
report(abs(sheet * 1e3 - 0.3225) < 0.005, f"sheet resistance of 70 um copper at 100 C: 1.72e-8 x 1.312 / 70e-6 = 0.322 mOhm per square by hand; computed {sheet * 1e3:.4f}")
wall = math.pi * ((VIA_DRILL / 2) ** 2 - (VIA_DRILL / 2 - PLATING) ** 2)
r_via = RHO * BOARD_THICK / wall
report(abs(wall * 1e6 - 0.0216) < 0.0002 and abs(r_via * 1e3 - 1.672) < 0.02,
       f"one via (0.3 mm hole, 25 um wall ASSUMED, 1.6 mm long): wall pi x (0.15^2 - 0.125^2) = 0.0216 mm2, 2.257e-8 x 1.6e-3 / 0.0216e-6 = 1.67 mOhm by hand; computed {wall * 1e6:.4f} mm2, {r_via * 1e3:.3f} mOhm")
report(abs(ipc(10.0, "F.Cu") - 0.048 * 20 ** 0.44 * (393.7 * 2.756) ** 0.725) < 0.01,
       f"the IPC-2221 formula as coded, 10 mm of 70 um outer copper, 20 C: 0.048 x 20^0.44 x (393.7 x 2.756 mil)^0.725 = {ipc(10.0, 'F.Cu'):.1f} A (FORMULA FROM MEMORY, UNVERIFIED: for comparison only)")
import manufacturing
screen = manufacturing.check(BOARD)
for name, row in screen["checks"].items():
    report(row["pass_check"], name + " " + row["detail"])
for question in screen["shop_review"]:
    still_open(question)

# ------------------------------------------------------------------------------------------------ 2. power copper
print("2. The power copper, link by link (cuts every 0.1 mm across the current; copper at 100 C; lower bounds: current spreads for free between cuts)")
sx = L.SEAM_X
plus = fp_of(REF[("supply", "battery lead, +")])
# Keep the previous 95 A copper stress even though the harness is limited
# to less. Begin at the lower edge of the bottom row of pins.
edge = max(pad_box(p)[3] for p in plus.Pads() if p.GetNumber() == "1")
entry = measured("externally fused +, 16 mm neck", I_BOTH, "VBUS", ["F.Cu", "B.Cu", "In2.Cu"], "y", edge, 22.4, sx+.5, sx+17.5, hand_width=16.)
seam = measured("input to both bridges", I_BOTH, "VBUS", ["F.Cu", "B.Cu", "In2.Cu"], "y", 22.5, L.BAND[0], sx+.5, sx+34.5, hand_width=33.)
half = chan_half = L.chan.ISLAND_HALF
band1 = measured("the band, seam to channel 1's nearest column (VBUS)", I_CHANNEL, "VBUS", ["F.Cu", "In2.Cu"], "x",
                 L.TILE_X[1] + L.COLUMN_U["C"] + half, sx + 1.0, L.BAND[0], L.VBUS_PLANE_BOTTOM, hand_width=None)
hand_band = RHO * (sx + 1.0 - L.TILE_X[1] - L.COLUMN_U["C"] - half) * 1e-3 / ((L.BAND[1] - L.BAND[0]) * 1e-3 * THICK["F.Cu"] + (L.VBUS_PLANE_BOTTOM - 47.0) * 1e-3 * THICK["In2.Cu"])
if band1:
    off = band1[0] / hand_band - 1
    report(abs(off) <= HAND_TOLERANCE, f"the same by hand: {L.BAND[1] - L.BAND[0]:.2f} mm of 70 um on the front and {L.VBUS_PLANE_BOTTOM - 47.0:.1f} mm of 35 um on In2 give {hand_band * 1e3:.3f} mOhm; "
           f"measured {band1[0] * 1e3:.3f} ({off:+.0%}; allowed {HAND_TOLERANCE:.0%}: the cans' pads, the capacitors' vias and the heat vias under the tabs are holes in it)")
band2 = measured("the band, seam to channel 2's nearest column (VBUS)", I_CHANNEL, "VBUS", ["F.Cu", "B.Cu", "In2.Cu"], "x",
                 sx + 34.0, L.TILE_X[2] + L.COLUMN_U["A"] - half, L.BAND[0], L.VBUS_PLANE_BOTTOM)
minus = fp_of(REF[("supply", "battery lead, -")])
mx, my = mm(minus.GetPosition().x), mm(minus.GetPosition().y)
ground1 = measured("ground back from channel 1 to the - pad's ground (GND)", I_CHANNEL, "GND", ["F.Cu", "In1.Cu", "B.Cu"], "x",
                   L.TILE_X[1] + L.COLUMN_U["C"] + half, sx + 18.0, 1.0, L.BAND[0] - 1.0)
ground2 = measured("ground back from channel 2 to the - pad's ground (GND)", I_CHANNEL, "GND", ["F.Cu", "In1.Cu", "B.Cu"], "x",
                   sx + 35.0, L.TILE_X[2] + L.COLUMN_U["A"] - half, 1.0, L.BAND[0] - 1.0)
# Check the plated holes and recommended paste precisely. The nominal
# current split is a calculation point, not a guaranteed equal split.
brake_lugs = [(fp_of(REF[("brake", f"brake resistor {b} {pol}")]), net)
              for b in "AB" for pol,net in (("+", "VBUS"), ("-", "DUMP_SW_"+b))]
for lug, net in [(plus, "VBUS"), (minus, "GND")] + brake_lugs:
    pads = [p for p in lug.Pads() if p.GetNumber() == "1"]
    stencil = [p for p in lug.Pads() if p.IsOnLayer(pcbnew.F_Paste)]
    loc = lambda p: tuple(round(mm(v), 3) for v in (p.GetPosition()-lug.GetPosition()))
    expected = {(x,y) for x in (-4.435,0,4.435) for y in (-4.435,0,4.435)}
    report(len(pads)==9 and {loc(p) for p in pads}==expected and
           all(p.GetNetname()==net and p.GetDrillSize().x==pcbnew.FromMM(1.85) and p.GetSize().x==pcbnew.FromMM(3.2) for p in pads)
           and len(stencil)==9 and {loc(p) for p in stencil}==expected and all(p.GetSize().x==pcbnew.FromMM(3.1) for p in stencil),
           f"{net} 74650195, 3x3 holes at 4.435 mm pitch, 1.85 drill, 3.2 land, 3.1 paste (Würth p1)")
# The signal router treats outer power zone outlines as solid. A
# clean refill DRC alone missed the comparator pins inside the band.
def top_supply_lane(plane):
    # 1.0 mm clear width sampled every 0.1 mm through the seam.
    return all(plane.Contains(L.boardlib.pt(L.SEAM_X+u/10.,v/10.))
               for u in range(-10,190) for v in range(10,21))


logic_plane = next(z for z in board.Zones() if z.GetNetname()=="+3V3" and z.IsOnLayer(pcbnew.In2_Cu))
report(top_supply_lane(logic_plane.GetFilledPolysList(pcbnew.In2_Cu)),
       "3V3 supply crosses the battery seam north of the terminal on In2.Cu")


def trapped_control_pads(allow):
    return {f.GetReference() for f in board.GetFootprints() for pin in f.Pads()
            if pin.GetNetname().startswith(("DUMP_IN_","DUMP_MID_","DUMP_REF","DUMP_EN"))
            and any(zone.Outline().Contains(pin.GetPosition()) for zone in allow)}


front_bus = [z for z in board.Zones() if z.IsOnLayer(pcbnew.F_Cu) and z.GetNetname()=="VBUS"]
blocked = trapped_control_pads(front_bus)
report(not blocked and bool(front_bus), f"brake control pads inside a fixed front battery pour: {sorted(blocked)}")
# Restore the original straight band on an isolated test outline.
sample=pcbnew.ZONE(board)
sample.Outline().NewOutline()
for x,y in ((9.,49.95),(L.W-1.,49.95),(L.W-1.,67.3),(9.,67.3)):
    sample.Outline().Append(pcbnew.FromMM(x),pcbnew.FromMM(y))
report(len(trapped_control_pads([sample]))>=8,"a straight battery band blocks both comparator dividers")

# Electrical braking is a pulse load. Screen the steady copper first,
# retain the full pulse current in a separate dissipation estimate.
measured("brake front bus across the controls", 40., "VBUS", ["F.Cu"], "x",
         L.BRAKE_X+10., L.BRAKE_X+68., 73., 89., hand_width=16.)
for branch, xo, xs in (("A",10.,28.),("B",68.,50.)):
    cx = L.BRAKE_X+xo
    measured(f"brake {branch} front bus to crossbar",40.,"VBUS",["F.Cu"],"y",
             57.,81.,cx-8.,cx+8.,hand_width=16.)
    measured(f"brake {branch} rear bus to lug",40.,"VBUS",["B.Cu","In2.Cu"],"y",
             19.,56.,cx-8.,cx+8.,hand_width=16.)
    feed = [v for v in VIAS if v.GetNetname()=="VBUS" and v.GetDrillValue()>=pcbnew.FromMM(.30)
            and abs(mm(v.GetPosition().x)-cx)<6 and 51.<mm(v.GetPosition().y)<65.]
    report(len(feed)>=30,f"brake {branch} front to back and inner bus, {len(feed)} vias")
    for x,net,axis,end,layers,w in [(L.BRAKE_X+xo, "VBUS", "y", 23., ["F.Cu","B.Cu","In2.Cu"],16.),
                                  (L.BRAKE_X+xs, "DUMP_SW_"+branch, "y", 26., ["F.Cu","B.Cu"],16.)]:
        a=measured(f"brake {branch} terminal {net}",40.,net,layers,axis,16.1,end,x-8,x+8,hand_width=w)
        if a:
            print(f"        At 76 A transient, estimated loss {a[0]*76**2:.2f} W. Excludes contacts, package leads and current crowding.")
    q=fp_of(REF[("brake",f"brake {branch} switch")])
    diode=fp_of(REF[("brake",f"brake {branch} recirculation diode")])
    fp_nets=lambda f:{p.GetNumber():p.GetNetname() for p in f.Pads() if p.GetNumber()}
    report(fp_nets(diode)=={"1":"DUMP_SW_"+branch,"2":"VBUS","3":"DUMP_SW_"+branch}
           and fp_nets(q)=={"1":"DUMP_G_"+branch,"2":"DUMP_SW_"+branch,"3":"GND"},
           f"brake {branch} recirculation diode and switch orientation")
    # Through vias carrying the switch source directly to the ground plane.
    x=L.BRAKE_X+xs
    vias=[t for t in board.GetTracks() if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=="GND"
          and t.GetDrillValue()==pcbnew.FromMM(.3) and x+.7<mm(t.GetPosition().x)<x+6.6 and 37.<mm(t.GetPosition().y)<43.]
    report(len(vias)>=24,f"brake {branch} source via group, {len(vias)} x 0.3 mm. At 76 A, {76/max(len(vias),1):.2f} A per via for equal sharing")
still_open("qualify the brake pulse envelope, voltage at both bridges, unequal resistor load and spreading over the complete return path")
for n in circuit.CHANNELS:
    for p, u in L.COLUMN_U.items():
        x = L.TILE_X[n] + u
        a = measured(f"motor {n} phase {p}: MOSFETs to the shunt, on the back (M{n}_PH_{p})", I_PHASE, f"M{n}_PH_{p}", ["B.Cu"], "y", L.Y_SHUNT + 3.6, L.Y_LOW - 2.0, x - 7.5, x + 7.5)
        b = measured(f"motor {n} phase {p}: shunt to the wire pad, on the back (M{n}_MOT_{p})", I_PHASE, f"M{n}_MOT_{p}", ["B.Cu"], "y", L.Y_MOTOR + 3.6, L.Y_SHUNT - 4.4, x - 4.0, x + 4.0)
        # The rear-only number above is retained to compare with prior cuts.
        # Credit the new parallel conductor separately. Check its continuous
        # central span and inspect the actual via locations at both sources.
        ph = f"M{n}_PH_{p}"
        inner = link(ph, ["In2.Cu"], "y", 20.1, 47.7, x-4.4, x+4.4)
        width = inner[3].get("In2.Cu", 0.)
        report(width >= 1., f"{ph}: parallel In2 strip at least 1 mm across, found {width:.2f} mm")
        for target, rows in (("GND", L.SOURCE_ROWS), (ph, L.HIGH_ROWS)):
            actual = {(round(mm(v.GetPosition().x), 3), round(mm(v.GetPosition().y), 3))
                      for v in VIAS if v.GetNetname() == target and v.GetDrillValue() == pcbnew.FromMM(.3)}
            want = {(round(x+dx, 3), round(y, 3)) for offsets,y in rows for dx in offsets}
            report(not want - actual, f"{ph}: {len(want)} {target} source vias, missing {sorted(want-actual)}")
        for net, y0, y1 in ((f"M{n}_PH_{p}", L.Y_SHUNT + 1.0, L.Y_SHUNT + 4.0), (f"M{n}_MOT_{p}", L.Y_SHUNT - 4.5, L.Y_SHUNT - 1.0), ("GND", L.Y_SHUNT + 4.0, L.Y_SHUNT + 11.2)):
            there = [v for v in VIAS if v.GetNetname() == net and abs(mm(v.GetPosition().x) - x) < 5.0 and y0 <= mm(v.GetPosition().y) <= y1]
            report(len(there) >= 14, f"motor {n} phase {p}: {len(there)} vias carry {net} in this group, {I_PHASE / max(len(there), 1):.1f} A mean assuming equal sharing at {I_PHASE:.0f} A "
                   f"({I_PHASE ** 2 * r_via / max(len(there), 1):.2f} W in all); 14 at least asked (the channel board's count; a design decision)")
print("        Not covered here: the heat vias under each MOSFET's tab (counted by the channel board's own check for the same footprint and pattern), the MOSFETs' and")
print("        shunts' own heat (sim/15_limits and ../channel/thermal.py), and that the back of the board really is pressed on a frame through a pad: every rise above assumes it.")
if entry and seam and band1 and band2 and ground1 and ground2:
    for n, band, ground in ((1, band1, ground1), (2, band2, ground2)):
        r = entry[0] + seam[0] + band[0] + ground[0]
        print(f"        terminal to channel {n} copper loop estimate {r*1e3:.3f} mOhm, {I_CHANNEL*r*1e3:.1f} mV at {I_CHANNEL} A. Excludes lug, fuse and lead.")

print("3. External protection")
report(not any(p[2] == 'Device:Fuse' for p in circuit.PARTS) and not board.FindNet("BATT_P"),
       "no low breaking capacity series fuse or unfused net. Check external fuse in sim/24_battery_path")
still_open("measure installed temperatures, contact resistance and current distribution across all nine terminal pins per polarity")
# ------------------------------------------------------------------------------------------------ 4. the module
print("4. The module's sockets as placed")
j1, j2 = fp_of(REF[("socket", "the module's socket, J1")]), fp_of(REF[("socket", "the module's socket, J2")])


def at(fp, number):
    p = next(q for q in fp.Pads() if q.GetNumber() == number).GetPosition()
    return numpy.array([mm(p.x), mm(p.y)])


c1, c2 = ((at(j, "1") + at(j, "2") + at(j, "59") + at(j, "60")) / 4 for j in (j1, j2))
along = (at(j1, "59") - at(j1, "1")) / numpy.linalg.norm(at(j1, "59") - at(j1, "1"))
odd = at(j1, "1") - at(j1, "2")
odd = odd / numpy.linalg.norm(odd)
d = c2 - c1
same_way = float(numpy.dot((at(j2, "59") - at(j2, "1")) / numpy.linalg.norm(at(j2, "59") - at(j2, "1")), along))
report(abs(float(numpy.dot(d, along))) < 0.01 and abs(float(numpy.dot(d, odd)) - L.SOCKET_APART) < 0.01 and same_way > 0.99999,
       f"J2's centre is {float(numpy.dot(d, along)):+.3f} mm along and {float(numpy.dot(d, odd)):+.3f} mm across from J1's, on the side of J1's odd row, and turned the same way "
       f"(asked: 0 and +{L.SOCKET_APART}, within 0.01 mm; circuit.py's constraint, which check.py part 11 holds against Sipeed's own file)")
# With the pads on integer tenths, the old socket placement joined a
# 0.20 mm stub to a 0.15 mm trace 0.05 mm off its axis. KiCad found
# 0.1759 mm of clearance to the neighbouring track (JTAG_TDO/TMS).
# Cell centres lie at odd half-tenths. This is a placement constraint.
def escape_rows(ys):
    return len(ys)==120 and all(abs(y - (.05 + round((y-.05)*10)/10)) < 1e-5 for y in ys)


rows = [at(j, str(i))[1] for j in (j1,j2) for i in range(1,61)]
report(escape_rows(rows) and not escape_rows([y-.05 for y in rows]),
       "120 pad rows aligned to the track grid, half-cell socket shift rejected")
circles = [(mm(s.GetCenter().x), mm(s.GetCenter().y), mm(s.GetRadius())) for s in board.GetDrawings()
           if s.GetClass() == "PCB_SHAPE" and s.GetShape() == pcbnew.SHAPE_T_CIRCLE and s.GetLayer() == pcbnew.Edge_Cuts]
wanted = [tuple(c + sign * L.MODULE_HOLE_ALONG * along) for c in (c1, c2) for sign in (-1, 1)]
found = [w for w in wanted if any(math.hypot(w[0] - x, w[1] - y) < 0.01 and abs(2 * r - L.MODULE_HOLE) < 0.01 for x, y, r in circles)]
report(len(found) == 4, f"{len(found)} of 4 spacer holes, {L.MODULE_HOLE} mm, {L.MODULE_HOLE_ALONG} mm either side of each socket's centre along its length (within 0.01 mm)")
cx, cy = (c1 + c2) / 2
hw, hh = L.MODULE_SIZE[0] / 2, L.MODULE_SIZE[1] / 2
under = []
for fp in board.GetFootprints():
    if fp in (j1, j2):
        continue
    fp.BuildCourtyardCaches()
    b = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    if mm(b.GetRight()) > cx - hw and mm(b.GetLeft()) < cx + hw and mm(b.GetBottom()) > cy - hh and mm(b.GetTop()) < cy + hh:
        under.append(fp.GetReference())
report(not under, f"no part's courtyard under the module's outline ({L.MODULE_SIZE[0]} by {L.MODULE_SIZE[1]} mm centred between the sockets) but the two sockets: {under or 'none'}")
silk = [s for s in board.GetDrawings() if s.GetLayer() == pcbnew.F_SilkS]
marks = [s for s in silk if s.GetClass() == "PCB_TEXT" and "PIN 1" in s.GetText()] + [s for s in silk if s.GetClass() == "PCB_SHAPE" and s.GetShape() == pcbnew.SHAPE_T_CIRCLE]
p1 = at(j2, "1")
corner = min(((cx + a * hw, cy + b * hh) for a in (-1, 1) for b in (-1, 1)), key=lambda c: math.hypot(c[0] - p1[0], c[1] - p1[1]))
dots = [s for s in silk if s.GetClass() == "PCB_SHAPE" and s.GetShape() == pcbnew.SHAPE_T_CIRCLE and math.hypot(mm(s.GetCenter().x) - corner[0], mm(s.GetCenter().y) - corner[1]) < 2.0]
report(len(marks) >= 2 and len(dots) == 1, f"the module's outline is printed with a dot and the words 'J2 PIN 1' at the corner nearest J2's pin 1 ({corner[0]:.1f}, {corner[1]:.1f})")
print("        Not covered: the module's height, and that the printed outline is read the right way round by whoever plugs it in (the two sockets are alike: only the print tells).")

# ------------------------------------------------------------------------------------------------ 4b. marks and the regulator's pad
print("4b. Polarity marks, differential termination, the 12 V regulator's pad (the footprint review of 2026-12-10, ../reviews/footprints-2026-12-10.md)")
texts = [(t.GetText(), mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetTextSize().y)) for t in silk if t.GetClass() == "PCB_TEXT"]


def mark(word, x, y, reach, least):
    return any(w == word and math.hypot(tx - x, ty - y) <= reach and size >= least for w, tx, ty, size in texts)


px_, py_ = mm(plus.GetPosition().x), mm(plus.GetPosition().y)
report(mark("+", px_, py_, 8.2, 2.5) and mark("-", mx, my, 8.2, 2.5) and not mark("-", px_, py_, 4.99, 0) and not mark("+", mx, my, 4.99, 0),
       "a '+' at least 2.5 mm tall within 8.2 mm of the battery's + pad and a '-' by its - pad, and neither by the other (the board has no reverse-battery protection)")
cans = [ref for ref, (g, note) in NOTE.items() if note.startswith("bulk capacitor") or note=="CVM2"]
bare_cans = []
for ref in cans:
    p = next(q for q in fp_of(ref).Pads() if q.GetNetname() == "VBUS").GetPosition()
    g = next(q for q in fp_of(ref).Pads() if q.GetNetname() == "GND").GetPosition()
    near_plus = [(tx, ty) for w, tx, ty, size in texts if w == "+" and size >= 1.2 and math.hypot(tx - mm(p.x), ty - mm(p.y)) <= 7.0]
    if not near_plus or any(math.hypot(tx - mm(g.x), ty - mm(g.y)) < math.hypot(tx - mm(p.x), ty - mm(p.y)) for tx, ty in near_plus):
        bare_cans.append(ref)
report(cans and not bare_cans, f"{len(cans)} bulk cans, each with a '+' at least 1.2 mm tall nearer its + pad than its - pad, outside the can's body: {len(bare_cans)} without {bare_cans or ''}")
jumpers = [ref for ref, (g, note) in NOTE.items() if "termination jumper" in note]
terminators = [fp_of(ref) for ref, (g,note) in NOTE.items() if note.startswith("encoder ") and note.endswith(" termination")]
report(not jumpers and len(terminators)==6 and all("1206" in str(f.GetFPID().GetLibItemName()) and f.GetValue()=="120"
       for f in terminators) and not any("BRIDGE FOR DIFFERENTIAL" in w for w, *_ in texts),
       "six fixed 120 ohm 1206 differential terminations, no solder jumper or legacy marking")
reg = fp_of(REF[("supply", "12 V regulator")])
ep_box = pad_box(big_pad(reg, "GND"))
under_reg = [v for v in VIAS if v.GetNetname() == "GND" and ep_box[0] <= mm(v.GetPosition().x) <= ep_box[2] and ep_box[1] <= mm(v.GetPosition().y) <= ep_box[3]]
report(len(under_reg) >= 4, f"{len(under_reg)} ground vias under the 12 V regulator's exposed pad (4 asked: a design decision; the LM5164's datasheet was not read for a count)")
print("        Not covered: that the print is legible once parts are on (KiCad's silk warnings in part 7 count overlaps), and the actual quality of the filled vias.")

# ------------------------------------------------------------------------------------------------ 5. isolation
print("5. The CAN isolation gap")
gx0, gx1 = L.GAP_X
gy0, gy1 = L.GAP_Y


def in_far(x, y):
    return x < gx0 and y > gy1


def crosses_corner(a, b, radius):
    """Clip to x < gx1, y > gy0. Expand the forbidden quadrant by
    the half width on each axis (a conservative square around the
    round trace). The whole track box includes unoccupied corners.
    Preserve the existing 1 um numerical tolerance.
    """
    lo, hi = 0., 1.
    for p, q, edge in [(a[0], b[0], gx1+radius-.001), (-a[1], -b[1], -gy0+radius-.001)]:
        if q > p:
            hi=min(hi,(edge-p)/(q-p))
        elif q < p:
            lo=max(lo,(edge-p)/(q-p))
        elif p>=edge:
            return False
    return lo<hi


report(not crosses_corner((21.45,76.45),(24.95,79.95),.075)
       and crosses_corner((21.45,77.70),(24.95,81.20),.075)
       and crosses_corner((24.95,81.20),(21.45,77.70),.075)
       and crosses_corner((24.04,81.),(24.04,83.),.075)
       and not crosses_corner((24.10,81.),(24.10,83.),.075),
       "isolation corner: distinguish diagonal bounding box from a crossing or trace edge intrusion")


def boxes_of_copper():
    """(net, what, [(x0, y0, x1, y1), ...]) for every piece of copper: a pad's or track's box, and for a copper area one
    small box per corner of its FILLED outline (an area's own box would cover the gap it bends round)."""
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetLayerSet().Contains(pcbnew.F_Cu) or p.GetLayerSet().Contains(pcbnew.B_Cu):
                yield p.GetNetname(), f"{fp.GetReference()} pad {p.GetNumber()}", [pad_box(p)]
    for t in board.GetTracks():
        b = t.GetBoundingBox()
        if t.GetClass()=="PCB_TRACK" and t.GetNetname() and not L.is_far(t.GetNetname()):
            # Exact segment interval with a conservative half-width. An
            # empty list still counts the item in the coverage report.
            a,c = [(mm(p.x),mm(p.y)) for p in (t.GetStart(),t.GetEnd())]
            if not crosses_corner(a,c,mm(t.GetWidth())/2):
                yield t.GetNetname(), "a track", []
                continue
        yield t.GetNetname(), "a via" if t.GetClass() == "PCB_VIA" else "a track", [(mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom()))]
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for lid in z.GetLayerSet().CuStack():
            polys = z.GetFilledPolysList(lid)
            for i in range(polys.OutlineCount()):
                chain = polys.Outline(i)
                pts = [(mm(chain.CPoint(k).x), mm(chain.CPoint(k).y)) for k in range(chain.PointCount())]
                # Check edges too, e.g. a pour spanning a corner whose
                # vertices all lie on the permitted side.
                if not L.is_far(z.GetNetname()):
                    edge = next(((a,b) for a,b in zip(pts,pts[1:]+pts[:1]) if crosses_corner(a,b,0.)),None)
                    if edge:
                        a,b = edge
                        yield z.GetNetname(), f"crossing pour edge on {board.GetLayerName(lid)}", [
                            (min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))]
                        continue
                yield z.GetNetname(), f"copper area on {board.GetLayerName(lid)}", [(x, y, x, y) for x, y in pts]


wrong, pieces = [], 0
for net, what, boxes in boxes_of_copper():
    # a pin joined to nothing (its net is "unconnected-...") belongs to the side its part stands on
    far = L.is_far(net) or ((not net or net.startswith("unconnected-")) and boxes and in_far(boxes[0][0], boxes[0][1]))
    pieces += 1
    for x0, y0, x1, y1 in boxes:
        if (far and (x1 > gx0 + 0.001 or y0 < gy1 - 0.001)) or (not far and x0 < gx1 - 0.001 and y1 > gy0 + 0.001):
            wrong.append(f"{net or 'no net'} {what} at ({x0:.1f}, {y0:.1f})")
            break
gap = min(gx1 - gx0, gy1 - gy0)
report(not wrong and gap >= GAP_LEAST, f"{pieces} pieces of copper looked at (pads, tracks, vias, and every corner of every filled area): {len(wrong)} in the gap or on the wrong side of it {wrong[:6] if wrong else ''}; the gap is {gap:.1f} mm of bare board on every layer "
       f"(asked: {GAP_LEAST}, the channel board's figure)")
iso = fp_of(REF[("can", "the isolator")])
far_pads = [pad_box(p) for p in iso.Pads() if L.is_far(p.GetNetname()) or p.GetNumber() in [str(i) for i in range(1, 9)]]
near_pads = [pad_box(p) for p in iso.Pads() if p.GetNumber() in [str(i) for i in range(9, 17)]]
pad_gap = min(f[1] for f in far_pads) - max(q[3] for q in near_pads) if far_pads[0][1] > near_pads[0][1] else min(q[1] for q in near_pads) - max(f[3] for f in far_pads)
report(abs(pad_gap - 7.3) < 0.06, f"the isolator's own pads are {pad_gap:.2f} mm apart across the part (TI's land pattern: 7.3, SLLSER1H p47; the package itself gives more than 8 mm, p9)")
print("        So the board's figure is the 3 mm gap, not the part's 8 mm: the same as the channel board, and a recorded finding there. Not covered: what voltage 3 mm")
print("        of board surface is good for (no standard was read), and the connectors' shells and the cable.")

# ------------------------------------------------------------------------------------------------ 6. driver capacitors
print("6. The gate drivers' capacitors (TI SLVSDY6A p67 tables 21 and 22 name them; p78 asks 'as near to the pin as possible' and gives no figure)")
# Require dedicated front tracks from each discharge resistor to the
# switch itself. Check the two actual pad centres, ignoring plane pours
# and signal routes, so an independent route back to the driver cannot
# stand in for the local connection.
def local_links():
    paths = {}
    for t in board.GetTracks():
        if t.GetClass() != "PCB_TRACK" or t.GetLayer()!=pcbnew.F_Cu or t.GetWidth()!=pcbnew.FromMM(.25):
            continue
        a,b = ((v.x,v.y) for v in (t.GetStart(),t.GetEnd()))
        links=paths.setdefault(t.GetNetname(),set())
        links.add((a,b))
        links.add((b,a))
    return paths


def local_reach(paths, r, rpin, q, qpin):
    pr,pq = [next(p for p in fp.Pads() if p.GetNumber()==pin) for fp,pin in [(r,rpin),(q,qpin)]]
    if pr.GetNetname()!=pq.GetNetname():
        return False
    a,b = ((v.x,v.y) for v in (pr.GetPosition(),pq.GetPosition()))
    links=paths.get(pr.GetNetname(),set())
    # Two short legs with a corner. The low-side source is the
    # longest at 7.62 mm from pad centre to pad centre via its corner.
    return any((c,b) in links and math.dist(a,c)+math.dist(c,b)<=pcbnew.FromMM(8.)
               for start,c in links if start==a)


paths = local_links()
for n in (1,2):
    for kind in ("high","low"):
        discharge_checks = []
        for phase in "ABC":
            r = fp_of(REF[(f"power{n}",f"gate discharge {kind} {phase}, motor {n}")])
            q = fp_of(REF[(f"power{n}",f"{kind} side {phase}, motor {n}")])
            for a,b in (("1","1"),("2","3")):
                discharge_checks.append(local_reach(paths,r,a,q,b) and not local_reach({},r,a,q,b))
        report(all(discharge_checks), f"motor {n}, {kind} side, {sum(discharge_checks)}/6 direct gate and source links, open tracks rejected")

names = {}
for row in csv.reader(line for line in open(L.CHANNEL / "pins" / "DRV8353RS.csv") if not line.startswith("#")):
    names.setdefault(row[1], []).append(row[0])
ground_vias = [v.GetPosition() for v in VIAS if v.GetNetname() == "GND"]
for n in circuit.CHANNELS:
    chip_ref = REF[(f"driver{n}", f"gate driver, motor {n}")]
    chip = fp_of(chip_ref)
    chip_nets = next(nets for _, r, _, _, _, nets, _, _ in circuit.PARTS if r == chip_ref)
    far, lines = [], []
    for name, pins in drivercaps.WANTED.items():
        found = [(r, nets) for g, r, _, _, _, nets, _, note in circuit.PARTS if g == f"driver{n}" and r.startswith("C") and note.split(",")[0] == name]
        pin_nets = [chip_nets[names[p][0]] for p in pins]
        if len(found) != 1 or sorted(found[0][1].values()) != sorted(pin_nets):
            report(False, f"motor {n}, {name}: circuit.py should have one capacitor with this note across {pins} = {pin_nets}; found {found}")
            continue
        cap = fp_of(found[0][0])
        ends = []
        for pin, net in zip(pins, pin_nets):
            pad = next(p for p in cap.Pads() if p.GetNetname() == net)
            if net == "GND":
                dist = min((math.hypot(mm(pad.GetPosition().x - v.x), mm(pad.GetPosition().y - v.y)) for v in ground_vias), default=999.0)
                ends.append((pin, dist, MAX_CAP_TO_VIA))
            else:
                reach = drivercaps.copper_distances(board, net, (mm(pad.GetPosition().x), mm(pad.GetPosition().y)))
                targets = [(mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in chip.Pads() if p.GetNumber() in names[pin]]
                ends.append((pin, min((reach.get(("F.Cu", t), 999.0) for t in targets), default=999.0), MAX_TO_CAP))
        if any(dist > limit for _, dist, limit in ends):
            far.append(name)
        lines.append(f"{name} {found[0][0]} " + "/".join(f"{pin} {dist:.1f}" for pin, dist, _ in ends))
    text = (f"motor {n}: {len(lines)} capacitors, {len(far)} beyond {MAX_TO_CAP} mm of copper to their pin or {MAX_CAP_TO_VIA} mm on to a ground via ({' '.join(far) or 'none'}): " + "; ".join(lines))
    if far and far == KNOWN_FAR_DRIVER_CAPS:
        still_open(text + ". THE SAME SEVEN AS ON THE CHANNEL BOARD (its check.py, KNOWN_FAR_DRIVER_CAPS): the driver and its capacitors stand here as they do there")
        continue
    report(not far, f"motor {n}: {len(lines)} capacitors, {len(far)} beyond {MAX_TO_CAP} mm of copper to their pin or {MAX_CAP_TO_VIA} mm on to a ground via ({' '.join(far) or 'none'}): " + "; ".join(lines))
print("        mm from the capacitor's pad along the copper to the named pin, or for a ground end straight to the nearest ground via. 999: no copper joins them yet.")
print("6b. Every other chip's own capacitors: distance from the capacitor's supply pad to the chip's supply pin")
# UNTIL 2026-12-10 THIS FILE SAID these were "placed against the pin" AND MEASURED NOTHING. That was wrong: the pin review
# (../reviews/pins-2026-12-10.md) found capacitors 5 to 40 mm from their chips. Which capacitor is which chip's:
# layout.py's decoupling() (the rule is written there). The limit is a design decision: no datasheet was read for a figure.
MAX_DECOUPLING = 3.0        # mm, pad centre to pad centre, in a straight line
pairs = L.decoupling()
MAX_SECOND = 7.0            # mm: a further capacitor on a pin that already has one within MAX_DECOUPLING stands behind it (design decision)
far_caps, by_pin = [], {}
for cap, chip, pin, rail in pairs:
    a = next(p for p in fp_of(cap).Pads() if p.GetNetname() == rail).GetPosition()
    b = next(p for p in fp_of(chip).Pads() if p.GetNumber() == pin).GetPosition()
    by_pin.setdefault((chip, pin), []).append((math.hypot(mm(a.x - b.x), mm(a.y - b.y)), cap))
for (chip, pin), found in sorted(by_pin.items()):
    for k, (dist, cap) in enumerate(sorted(found)):
        if dist > (MAX_DECOUPLING if k == 0 else MAX_SECOND):
            far_caps.append(f"{cap} {dist:.1f} mm from {chip} pin {pin} ({NOTE[chip][1][:28]})")
report(pairs and not far_caps, f"{len(pairs)} capacitors paired with {len(by_pin)} supply pins by layout.py's rule: {len(far_caps)} too far (the nearest on each pin within {MAX_DECOUPLING} mm, "
       f"any further one on the same pin within {MAX_SECOND} mm)" + (": " + "; ".join(far_caps) if far_caps else ""))
# JTAG_TDI on the left socket was walled in by the completed left
# negotiation. Route all four programming connections in that first pass.
jtag={"JTAG_TDI","JTAG_TDO","JTAG_TMS","JTAG_TCK"}
pads_jtag=[p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetname() in jtag]
report({p.GetNetname() for p in pads_jtag}==jtag and all(mm(p.GetPosition().x)<=L.MODULE[0] for p in pads_jtag),
       "all JTAG endpoints in the left routing stage, including the programming header")
with_cap = {(chip, pin) for _, chip, pin, _ in pairs}
marked = L.supply_pins()
bare = sorted(f"{ref} pin {p} on {n}" for g, ref, _, value, _, nets, _, _ in circuit.PARTS if ref.startswith("U") and not value.startswith("DRV8353")
              for p, n in nets.items() if n in L.RAILS and p in marked.get(ref, ()) and (ref, p) not in with_cap)
print(f"        supply pins (as KiCad's symbols mark them) with no capacitor paired by that rule: {len(bare)}" + (": " + "; ".join(bare) if bare else ""))
print("        Not covered: a straight line is not the copper's length, and the ground end's way back; that the rule pairs as the designer meant (it reads")
print("        circuit.py's order); the regulators' other parts (boot capacitor, feedback divider, timing resistor), which have no check at all.")

# ------------------------------------------------------------------------------------------------ 7. KiCad's rule check
print("7. KiCad's rule check, with schematic parity")
with tempfile.TemporaryDirectory() as work:
    out = pathlib.Path(work) / "drc.json"
    run = subprocess.run(["kicad-cli", "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", str(out), str(BOARD)], capture_output=True, text=True, timeout=900)
    drc = json.loads(out.read_text())


def by_kind(rows, severity):
    count = {}
    for v in rows:
        if v["severity"] == severity:
            count[v["type"]] = count.get(v["type"], 0) + 1
    return dict(sorted(count.items()))


errors, warnings = by_kind(drc["violations"], "error"), by_kind(drc["violations"], "warning")
report(not errors, f"rule check errors: {sum(errors.values())} {errors or ''}")
print(f"        warnings (not failures): {sum(warnings.values())} {warnings}")
parity = drc.get("schematic_parity", [])
report(not parity, f"schematic parity: {len(parity)} differences between the board and kicad/dual.kicad_sch" + (": " + "; ".join(v["description"][:60] for v in parity[:5]) if parity else ""))
left = {}
for v in drc["unconnected_items"]:
    for net in set(re.findall(r"\[(.+?)\]", " ".join(i["description"] for i in v["items"]))):
        left[net] = left.get(net, 0) + 1
safety = sorted(n for n in left if L.matches(n, L.SAFETY_NETS) or L.is_hv(n))
report(not drc["unconnected_items"], f"unrouted connections: {len(drc['unconnected_items'])} on {len(left)} nets")
if left:
    print(f"        of them on nets a stop or battery voltage runs on ({len(safety)}): " + (", ".join(f"{n} ({left[n]})" for n in safety) or "none"))
    print("        the others: " + ", ".join(f"{n} ({left[n]})" for n in sorted(left) if n not in safety))
print("        Not covered by KiCad's check: anything electrical (current, heat, timing), and whether a board maker can build it.")

print()
print(f"{len(opened)} OPEN item(s):")
for text in opened:
    print("  - " + text[:160] + ("..." if len(text) > 160 else ""))
print("LAYOUT: " + ("every check passes" if ok else "AT LEAST ONE CHECK FAILS") + (f", {len(opened)} open" if opened else ""))
sys.exit(0 if ok else 1)
