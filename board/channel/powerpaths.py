#!/usr/bin/env python3
"""Can the power copper carry the current? Measured on the built board, with a hand calculation beside it.

The owner's figures are 30 A all day and 60 A for a few seconds in each motor phase, as the peak of a sine wave.
  - A motor that is turning heats the copper like a steady current of peak / sqrt 2 (the "RMS" value: 21 A and 42 A).
  - A motor that is HELD STILL has the full peak flowing steadily in one phase. thermal.py already counts that
    case, so this file does too: every pass/fail line below uses the full 30 A and 60 A as steady currents. The
    turning-motor figures are exactly half the watts and are printed for the worst link only.
  - The battery side (VBUS and ground return) really carries less than the phase current on average. It is
    given the full figure anyway: simple, and on the safe side.

What is measured: for each link of the loop, cuts are taken across the direction the current flows, every
0.1 mm, and the FILLED copper (what KiCad's zone filler actually left, GetFilledPolysList, less any drilled hole)
on each cut is added up. Resistance is the sum over the cuts of  rho x step / (copper width x thickness).
That is a lower bound: it lets the current spread sideways for free between one cut and the next, and it leaves
out the crowding where current leaves a pad or a group of vias. The narrowest cut is reported as well.
In particular, where an island is made wider on one side to pass a group of vias, the whole extra width is
counted, although the current has to turn sideways to use it.

Since 2026-12-06 (audit 2.2 and 3): the loop is followed all the way round. Until then it began at VBUS and ended at the
ground layer, as if the battery's pads were still beside the bridge; since 2026-11-29 the fuse, the battery's shunt, its
switch and the reverse-battery MOSFET stand between, and none of their copper was measured. One link was even measured
backwards and printed a NEGATIVE resistance under a PASS. Now every link's length, copper and resistance must be
positive or the line fails, and the battery entry's four copper areas, its vias and the fuse's heat are in the sum.

Assumed, with NO source read (the fabricators' pages were not read for this):
  - outer copper 35 um ("1 oz"); inner copper taken as 17.5 um, because inner layers are often thinner;
  - via wall plating 25 um, as in thermal.py; every via counted over the full 1.6 mm, which is too long for
    a via that only goes one layer down, so on the safe side;
  - copper resistivity 1.72e-8 ohm m at 20 C, rising 0.39 % per degree: taken at 100 C, 1.31 times that.
"""
import math
import pathlib
import sys

import numpy
import pcbnew

HERE = pathlib.Path(__file__).resolve().parent
BOARD = HERE / "kicad" / "channel.kicad_pcb"
mm, MM = pcbnew.ToMM, pcbnew.FromMM

RHO = 1.72e-8 * (1 + 0.0039 * 80)        # ohm m, copper at 100 C                                   [physical constant]
T_OUTER, T_INNER = 35e-6, 17.5e-6        # m of copper                                              [assumed, see above]
THICK = {"F.Cu": T_OUTER, "B.Cu": T_OUTER, "In1.Cu": T_INNER, "In2.Cu": T_INNER}
PLATING, VIA_DRILL, BOARD_THICK = 25e-6, 0.3e-3, 1.6e-3      # m                                    [assumed, as thermal.py]
R_ON_HOT = 2.7e-3 * 1.65                 # ohm, MOSFET at 125 C: IPB027N10N5, data sheet Rev. 2.4 pages 4 and 8 (max curve), as thermal.py
R_SHUNT = 0.5e-3                         # ohm, the value in circuit.py
R_SWITCH = 2.0e-3                        # ohm, the battery switch: IPB020N10N5LF, most, at 10 V and 25 C (Infineon Rev. 2.1 p4). Its rise with heat was not read: taken cold
R_FUSE_COLD, FUSE_DROP = 1.05e-3, 0.115  # ohm cold; V across it at its rated 50 A (Littelfuse 456SDE p1)
FUSE_BODY_LIMIT, FRAME = 90.0, 60.0      # deg C: Littelfuse's limit for the fuse body (p3); the frame's temperature, as blocks.py takes the surround
ENTRY_LEAST = 20.0                       # mm of copper, both faces together, on the narrowest cut of the battery's own path  [design decision: 10 mm a face]
# The way heat leaves, as thermal.py has it: the back of the board is pressed on the robot's frame through a
# soft insulating pad. Copper on the back loses heat through the pad only; copper on the front or inside has
# the board's glass-epoxy to cross first (counted at the full 1.6 mm for all of it, on the safe side).
PAD_PATH = 0.5e-3 / 3.0                  # m2 K/W: 0.5 mm of pad at 3 W/m/K                          [assumed, as thermal.py]
BOARD_PATH = BOARD_THICK / 0.3           # m2 K/W: 1.6 mm of glass-epoxy at 0.3 W/m/K                [assumed, typical]
K_COPPER = 390.0                         # W/m/K
LIMIT_30, LIMIT_60 = 20.0, 40.0          # deg C the copper may warm above the frame                 [design decision, no source]
STEP = 0.1                               # mm between cuts
# The measured state, recorded so that a change shows (a line passes when the board matches the record).
# Before 2026-11-25 every island had 2.4 mm (2.2 in places) and warmed about 77 C at 60 A by the estimate below.
# B was 4.8 until 2026-11-25: the shunts' sense tracks (decision 24) took 0.2 mm of its narrowest cut. Worse, and recorded as such.
# Since the D2PAKs (decisions.md, 29; 2026-11-27): 4.8, 4.8 and 4.1. The ground vias moved 0.4 mm left (layout.py,
# SOURCE_VIAS), and the island is 16.5 mm long instead of 9.
# 4.8, 4.8 and 4.1 until 2026-11-28: copper at battery voltage now keeps 0.6 mm, not 0.2, from logic tracks
# (decisions.md, 16a), and the tracks that pass these islands take that much more from them. Worse, and recorded as such.
KNOWN_ISLAND_NECK = {"A": 4.6, "B": 4.5, "C": 3.8}     # C was 3.7 with the greedy router: a signal track passed through its bulge     # mm of copper on the narrowest cut of each PH_x island on the back
# Was 4.8, 4.6 and 3.8 until 2026-11-27. The ground vias now sit under the low-side source pads rather than at the
# shunt, in 4 rows of 5 (column C: 5 across instead of 3, with a 1.2 mm bulge each side). The island is now 9 mm
# long instead of 19.5, so its resistance fell from about 2.4 to 1.0 mOhm although the neck is narrower.
KNOWN_ISLAND_FAILS = []                                # phases whose island is over the limits below: none now
# Vias joined to copper at both ends, per phase: (back island up into the shunt, shunt down to the motor island,
# low-side source down to the ground layer). A signal track passing close by cuts the fill away from a via, which then
# carries little or nothing. Recorded on 2026-11-27, when the shunt moved into the motor wire; until
# then the shunt's ground pad had 20, 20 and 22 vias down to the ground layer.
# (14, 17, 20) until 2026-11-28: the 0.6 mm rule (decisions.md, 16a) cuts the fill from one more via out of each shunt.
KNOWN_VIAS = {"A": (14, 16, 20), "B": (14, 16, 20), "C": (14, 16, 20)}     # of 16, 18 and 20 drawn: a passing track cuts the fill from a few
# (14, 17, 19), (14, 16, 18), (14, 16, 20) with the greedy router; the negotiating router is told to keep off these
# ground areas (layout.py, no_plane_penalty), and every ground via under a low-side MOSFET is now joined.

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


board = pcbnew.LoadBoard(str(BOARD))
H = mm(board.GetBoardEdgesBoundingBox().GetHeight())
VIAS = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
HOLES = [(mm(v.GetPosition().x), mm(v.GetPosition().y), mm(v.GetDrill()) / 2) for v in VIAS]


_edges = {}


def edges(net, layer):
    """Every edge of the filled copper of one net on one layer (outlines and the holes in them), as arrays."""
    if (net, layer) not in _edges:
        lid = board.GetLayerID(layer)
        x0, y0, x1, y1 = [], [], [], []
        for z in board.Zones():
            if z.GetNetname() != net or not z.IsOnLayer(lid):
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
    """mm of filled copper of one net on one straight cut. along="x": the cut runs in x at y = at, from lo to hi.

    The cut crosses the copper's edges; between an odd crossing and the next even one there is copper.
    Drilled holes on the cut are then taken off.
    """
    x0, y0, x1, y1 = edges(net, layer)
    if not len(x0):
        return 0.0
    if along != "x":
        x0, y0, x1, y1 = y0, x0, y1, x1
    at += 1e-5                                              # never exactly on a corner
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


def inside(net, layer, x, y):
    return copper_on_cut(net, layer, "x", y, x - 0.005, x + 0.005) > 0.005


def link(net, layers, flow, start, end, lo, hi):
    """Walk from start to end along the current's direction (flow = "x" or "y"), cutting across it.

    Returns (resistance in ohm, narrowest cross-section in mm2, where, {layer: mm} on that cut, length in mm).
    """
    across = "y" if flow == "x" else "x"
    total, worst = 0.0, None
    count = max(1, int(round((end - start) / STEP)))
    step = (end - start) / count
    for i in range(count):
        at = start + (i + 0.5) * step
        widths = {layer: copper_on_cut(net, layer, across, at, lo, hi) for layer in layers}
        area = sum(w * THICK[layer] * 1e3 for layer, w in widths.items())           # mm2
        if area <= 0:
            return float("inf"), 0.0, at, widths, end - start
        total += RHO * step * 1e-3 / (area * 1e-6)
        if worst is None or area < worst[0]:
            worst = (area, at, widths)
    return total, worst[0], worst[1], worst[2], end - start


def rise(amps, area_mm2, layers, length_mm):
    """Rough temperature rise, deg C, of the narrowest cut above whatever the copper is cooled by.

    Heat made in each square metre of the strip: (current density)^2 x rho x copper thickness. If it all left
    straight through the board to the frame the rise would be that times the path's resistance per square
    metre. A short link also loses heat along the copper into the pads at its ends; for a strip of length L
    cooled both ways the middle reaches  1 - 1/cosh(L / 2 lambda)  of that, lambda = sqrt(k x thickness x path).
    The narrowest cut's current density is used for the whole length, which overstates it.
    """
    thickness = sum(THICK[layer] for layer in layers)
    path = PAD_PATH if list(layers) == ["B.Cu"] else BOARD_PATH + PAD_PATH
    density = amps / (area_mm2 * 1e-6)
    spread = math.sqrt(K_COPPER * thickness * path)
    return density ** 2 * RHO * thickness * path * (1 - 1 / math.cosh(length_mm * 1e-3 / (2 * spread)))


def ipc(width_mm, layer, degrees=10.0):
    """Amps for a given rise by the formula usually quoted from IPC-2221, FROM MEMORY, UNVERIFIED (the standard
    was not read; same formula and same warning as current_capacity in board_quality.py). Printed for
    comparison only: no pass or fail rests on it."""
    area = (width_mm / 0.0254) * (THICK[layer] * 1e3 / 0.0254)
    return (0.048 if layer in ("F.Cu", "B.Cu") else 0.024) * degrees ** 0.44 * area ** 0.725


def touches(via, layer, extra=()):
    """True if filled copper of the via's own net meets it on this layer on three sides or more.
    extra: boxes (pads) that count as copper too."""
    cx, cy = mm(via.GetPosition().x), mm(via.GetPosition().y)
    radius = mm(via.GetWidth(board.GetLayerID(layer))) / 2 + 0.08
    sides = 0
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = cx + dx * radius, cy + dy * radius
        sides += inside(via.GetNetname(), layer, x, y) or any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in extra)
    return sides >= 3


def pad_box(pad):
    b = pad.GetBoundingBox()
    return mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom())


def big_pad(fp, net=None):
    pads = [p for p in fp.Pads() if net is None or p.GetNetname() == net]
    return max(pads, key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())


WALL = math.pi * ((VIA_DRILL / 2) ** 2 - (VIA_DRILL / 2 - PLATING) ** 2)      # m2 of copper in one via's wall
R_VIA = RHO * BOARD_THICK / WALL
by_value = lambda text: next(f for f in board.GetFootprints() if f.GetValue() == text)
plus, minus = big_pad(by_value("BUS +")), big_pad(by_value("BUS -"))
rows = []           # (link, ohm, worst cut text, rise at 30, rise at 60) for the summary


def copper_link(name, net, layers, flow, start, end, lo, hi):
    r, area, at, widths, length = link(net, layers, flow, start, end, lo, hi)
    if not (length > 0 and area > 0 and 0 < r < float("inf")):
        # (2026-12-06: a link measured backwards, or through no copper, used to print a negative or infinite figure and pass)
        report(False, f"{name}: measured {length:.1f} mm long, {area:.3f} mm2, {r * 1e3:.2f} mOhm: a link must have a positive length, copper and resistance")
        return r, area, widths, 0.0, 0.0
    r30, r60 = (rise(a, area, layers, abs(length)) for a in (30.0, 60.0))
    cut = ", ".join(f"{w:.1f} mm on {layer}" for layer, w in widths.items())
    print(f"        {name}: {abs(length):.1f} mm long, narrowest cut at {'x' if flow == 'x' else 'y'} = {at:.1f}: {cut} = {area:.3f} mm2")
    print(f"            {r * 1e3:.2f} mOhm -> {900 * r:.2f} W at 30 A, {3600 * r:.2f} W at 60 A; warms about {r30:.0f} C at 30 A, {r60:.0f} C at 60 A")
    rows.append((name, r, area, r30, r60, widths))
    return r, area, widths, r30, r60


def via_link(name, vias, joined):
    r = R_VIA / max(joined, 1)
    print(f"        {name}: {len(vias)} vias, {joined} joined to copper at both ends: {30 / max(joined, 1):.1f} A each at 30 A, "
          f"{60 / max(joined, 1):.1f} A at 60 A; {r * 1e3:.3f} mOhm -> {900 * r:.2f} W, {3600 * r:.2f} W")
    return r


print("Current in the power copper (measured on the board, with a hand calculation)")
print(f"        copper at 100 C; outer layers 35 um, inner 17.5 um, via walls 25 um: all ASSUMED, no fabricator's page was read")
print(f"        one via, by hand: {RHO:.3g} ohm m x 1.6 mm / 0.0216 mm2 = {R_VIA * 1e3:.2f} mOhm")
report(abs(R_VIA * 1e3 - RHO * 1.6e-3 / 0.0216e-6 * 1e3) < 0.02, f"via wall area pi x (0.15^2 - 0.125^2) = 0.0216 mm2; computed {WALL * 1e6:.4f} mm2")

necks, fails, islands, counts = {}, [], {}, {}


def vias_of(net, box, margin=0.0):
    x0, y0, x1, y1 = box
    return [v for v in VIAS if v.GetNetname() == net and x0 - margin <= mm(v.GetPosition().x) <= x1 + margin and y0 - margin <= mm(v.GetPosition().y) <= y1 + margin]


def filled_area(net, layer):
    """mm2 of filled copper of one net on one layer."""
    lid = board.GetLayerID(layer)
    return sum(z.GetFilledPolysList(lid).Area() / 1e12 for z in board.Zones() if z.GetNetname() == net and z.IsOnLayer(lid) and not z.GetIsRuleArea())


# ---- the battery entry: + pad, fuse, shunt, switch; and on the way back the reverse-battery MOSFET and the - pad
print("        The battery entry (the same for every phase)")
fuse = next(f for f in board.GetFootprints() if f.GetValue().startswith("0456050"))
entry_shunt = next(f for f in board.GetFootprints() if "0.5m" in f.GetValue() and any(p.GetNetname() == "BATT_F" for p in f.Pads()))
switch = by_value("IPB020N10N5LF")
reverse = next(f for f in board.GetFootprints() if f.GetValue() == "IPB027N10N5" and any(p.GetNetname() == "BATT_N" for p in f.Pads()))
entry_total, entry_necks = 0.0, {}
spans = {  # net: (the pad the current leaves, the pad it arrives at); every one of these runs up or down the board
    "BATT_P": (pad_box(plus), pad_box(big_pad(fuse, "BATT_P"))), "BATT_F": (pad_box(big_pad(fuse, "BATT_F")), pad_box(big_pad(entry_shunt, "BATT_F"))),
    "BATT_S": (pad_box(big_pad(entry_shunt, "BATT_S")), pad_box(big_pad(switch, "BATT_S"))),
    "BATT_N": (pad_box(big_pad(reverse, "BATT_N")), pad_box(minus))}
for net, (a, b) in spans.items():
    first, second = (a, b) if a[1] < b[1] else (b, a)                 # the upper pad, the lower pad
    x0, x1 = min(a[0], b[0]) - 12.0, max(a[2], b[2]) + 12.0
    if second[1] - first[3] > STEP:
        r, area, widths, *_ = copper_link(f"{net}, pad to pad (front and back)", net, ["F.Cu", "B.Cu"], "y", first[3], second[1], x0, x1)
        entry_total += r
        entry_necks[net] = sum(widths.values())
    else:
        print(f"        {net}: the two pads are less than {STEP} mm apart along the board: no copper between them to measure")
    between = vias_of(net, (x0, min(a[1], b[1]), x1, max(a[3], b[3])))
    joined = sum(1 for v in between if touches(v, "F.Cu", extra=[a, b]) and touches(v, "B.Cu"))
    print(f"        {net}: {len(between)} vias between its two faces, {joined} joined to copper on both")
    entry_necks[net + " vias"] = joined
print(f"        fuse: {R_FUSE_COLD * 1e3:.2f} mOhm cold -> {900 * R_FUSE_COLD:.2f} W at 30 A; battery shunt {R_SHUNT * 1e3:.1f} mOhm -> {900 * R_SHUNT:.2f} W; "
      f"battery switch {R_SWITCH * 1e3:.1f} mOhm (cold) -> {900 * R_SWITCH:.1f} W; reverse-battery MOSFET, hot, {R_ON_HOT * 1e3:.1f} mOhm -> {900 * R_ON_HOT:.1f} W (switchheat.py deals with the two MOSFETs' heat)")
narrow = {k: v for k, v in entry_necks.items() if not k.endswith("vias") and k != "BATT_N"}
report(narrow and min(narrow.values()) >= ENTRY_LEAST and all(entry_necks.get(n + " vias", 0) >= 12 for n in ("BATT_P", "BATT_F", "BATT_S")),
       "the battery's own path (BATT_P, BATT_F, BATT_S): narrowest copper, both faces together, mm: " + ", ".join(f"{k} {v:.1f}" for k, v in narrow.items())
       + f" (at least {ENTRY_LEAST:.0f} asked for; 5.8 mm a face until 2026-12-06), and at least 12 vias between the faces of each: "
       + ", ".join(f"{n} {entry_necks.get(n + ' vias', 0)}" for n in ("BATT_P", "BATT_F", "BATT_S")))
# The fuse's heat. Half leaves at each end cap, into that end's copper: down through the board (glass-epoxy under the
# front copper, and the vias beside it) to the back copper, and through the pad to the frame. Littelfuse gives the
# 50 A rating on 25 mm of 6 oz copper, or wherever "the fuse body should not exceed 90 C" (456SDE p3).
p_fuse = (30.0 / 50.0) ** 2 * 50.0 * FUSE_DROP
ends = {}
for net in ("BATT_P", "BATT_F"):
    front, back = filled_area(net, "F.Cu"), filled_area(net, "B.Cu")
    n = entry_necks.get(net + " vias", 0)
    through_board = BOARD_PATH / (front * 1e-6) if front else float("inf")
    through_vias = (BOARD_THICK / (K_COPPER * WALL)) / n if n else float("inf")
    down = 1 / (1 / through_board + 1 / through_vias)
    ends[net] = (front, back, n, down + (PAD_PATH / (back * 1e-6) if back else float("inf")))
body = FRAME + max(p_fuse / 2 * e[3] for e in ends.values())
one_via = BOARD_THICK / (K_COPPER * WALL)
report(abs(one_via - 1.6e-3 / (390 * 0.0216e-6)) / one_via < 0.01 and body < FUSE_BODY_LIMIT,
       f"fuse body at 30 A all day: (30/50)^2 x 50 A x 115 mV = {p_fuse:.2f} W, half into each end. One via carries heat as 1.6 mm / (390 W/m/K x 0.0216 mm2) = "
       f"{1.6e-3 / (390 * 0.0216e-6):.0f} C/W. " + "; ".join(f"{net}: {e[0]:.0f} mm2 of front copper, {e[2]} vias, {e[1]:.0f} mm2 on the back: {e[3]:.1f} C/W to the frame"
                                                             for net, e in ends.items())
       + f". Body about {body:.0f} C with the frame at {FRAME:.0f} C, against Littelfuse's {FUSE_BODY_LIMIT:.0f} C. An estimate: the fuse's inside, the solder joints and "
         f"the heat that spreads sideways in the copper are left out; the first two make it hotter, the last cooler")
bottom_of_bridge = max(pad_box(big_pad(f, "VBUS"))[3] for f in board.GetFootprints() if f.GetValue() == "IPB027N10N5" and any(p.GetNetname() == "VBUS" for p in f.Pads())
                       and any(p.GetNetname().startswith("PH_") for p in f.Pads()))
source_top = min(pad_box(p)[1] for p in switch.Pads() if p.GetNetname() == "VBUS")
if source_top - bottom_of_bridge > STEP:
    r, *_ = copper_link("battery switch's source up to the bridge's supply band (VBUS, front and In2)", "VBUS", ["F.Cu", "In2.Cu"], "y", bottom_of_bridge, source_top, 0.5, 16.5)
    entry_total += r
# the reverse-battery MOSFET's source: from the ground layer up to its lead, through the vias round it (layout.py, source_field)
rs = [pad_box(p) for p in reverse.Pads() if p.GetNetname() == "GND"]
rbox = (min(b[0] for b in rs) - 5.0, min(b[1] for b in rs) - 5.0, max(b[2] for b in rs) + 5.0, max(b[3] for b in rs))
up_vias = vias_of("GND", rbox)
up_joined = sum(1 for v in up_vias if touches(v, "F.Cu", extra=rs) and touches(v, "In1.Cu"))
entry_total += via_link("ground layer up to the reverse-battery MOSFET's source", up_vias, up_joined)
report(up_joined >= 16, f"the reverse-battery MOSFET's source is joined to the ground layer by {up_joined} vias of {len(up_vias)} drawn (16 at least; "
                        f"until 2026-12-06 it had one or two, the way every ground pad does, for the whole battery current)")
entry_total += R_FUSE_COLD + R_SHUNT + R_SWITCH + R_ON_HOT
print(f"        the battery entry, parts and copper together: {entry_total * 1e3:.2f} mOhm -> {900 * entry_total:.1f} W at 30 A, {3600 * entry_total:.1f} W at 60 A")


vias_in = vias_of


for phase in "ABC":
    print(f"        Phase {phase}")
    fets = [f for f in board.GetFootprints() if f.GetValue() == "IPB027N10N5" and any(p.GetNetname() == f"PH_{phase}" for p in f.Pads())]
    high = next(f for f in fets if any(p.GetNetname() == "VBUS" for p in f.Pads()))
    low = next(f for f in fets if f is not high)
    # Since 2026-11-27 the power stage runs from the supply at the bottom of the board up to the motor pads at the top
    # (layout.py, Y_MOTOR): high-side MOSFET lowest, then the low-side one, the shunt and the motor pad.
    # Since 2026-11-27 the shunt sits in the motor wire: phase node on one pad, motor on the other (decisions.md, 25).
    shunt = next(f for f in board.GetFootprints() if "0.5m" in f.GetValue() and any(p.GetNetname() == f"MOT_{phase}" for p in f.Pads()))
    motor = big_pad(by_value(f"MOTOR {phase}"))
    x = mm(low.GetPosition().x)
    hd, ld = pad_box(big_pad(high, "VBUS")), pad_box(big_pad(low, f"PH_{phase}"))
    sp, sm = pad_box(big_pad(shunt, f"PH_{phase}")), pad_box(big_pad(shunt, f"MOT_{phase}"))
    total = 0.0
    # 1. battery pad to this column: the front band and the In2 plane side by side
    # (2026-12-06: from the right-hand edge of the strip that brings the supply up from the battery switch, x = 14, not from
    # the battery's + pad, which since 2026-11-29 is at the bottom of the board behind the fuse and the switch)
    r, *_ = copper_link("supply strip to the high-side drain (VBUS, front and In2)", "VBUS", ["F.Cu", "In2.Cu"], "x", 14.0, hd[0], 0.5, H - 0.5)
    total += r
    vias = vias_in("VBUS", hd)
    total += via_link("In2 up to the drain pad", vias, sum(1 for v in vias if touches(v, "In2.Cu")))
    print(f"        high-side MOSFET, hot: {R_ON_HOT * 1e3:.1f} mOhm -> {900 * R_ON_HOT:.1f} W at 30 A, {3600 * R_ON_HOT:.1f} W at 60 A (thermal.py deals with this heat)")
    # 2. phase node on the front: the high-side source lead up to the low-side drain (its tab)
    source_top = min(pad_box(p)[1] for p in high.Pads() if p.GetNetname() == f"PH_{phase}")
    if source_top - ld[3] > STEP:
        r, *_ = copper_link("high-side source to low-side drain (front)", f"PH_{phase}", ["F.Cu"], "y", ld[3], source_top, x - 3.6, x + 3.6)
        total += r
    # 3. to the motor: through the heat vias, down the island on the back, up into the shunt, through it, down again
    # into the motor island, and along that to the motor pad
    vias = vias_in(f"PH_{phase}", ld)
    joined = sum(1 for v in vias if touches(v, "B.Cu"))
    motor_path = via_link("drain pad through to the back island", vias, joined)
    report(joined == len(vias) >= 90, f"phase {phase}: all the heat vias that carry the motor's current are joined to the back island ({joined} of {len(vias)})")
    up = vias_in(f"PH_{phase}", (x - 3.6, sp[1], x + 3.6, sp[3]))
    r, area, widths, r30, r60 = copper_link("back island, MOSFET to the shunt", f"PH_{phase}", ["B.Cu"], "y", max(mm(v.GetPosition().y) for v in up),
                                           (ld[1] + ld[3]) / 2, x - 6.0, x + 6.0)
    necks[phase] = widths["B.Cu"]
    islands[phase] = (r, r30, r60, area)
    if r30 > LIMIT_30 or r60 > LIMIT_60:
        fails.append(phase)
    joined_up = sum(1 for v in up if touches(v, "B.Cu") and touches(v, "F.Cu", extra=[sp]))
    motor_path += r + via_link("back island up into the shunt's phase-node pad", up, joined_up)
    print(f"        shunt: {R_SHUNT * 1e3:.1f} mOhm -> {900 * R_SHUNT:.2f} W at 30 A, {3600 * R_SHUNT:.2f} W at 60 A (6 W part, ../bom.md)")
    down = vias_in(f"MOT_{phase}", (x - 3.6, sm[1] - 1.0, x + 3.6, sm[3]))
    joined_down = sum(1 for v in down if touches(v, "F.Cu", extra=[sm]) and touches(v, "B.Cu"))
    motor_path += via_link("shunt's motor pad down to the motor island", down, joined_down)
    r, *_ = copper_link("back island, shunt to motor pad", f"MOT_{phase}", ["B.Cu"], "y", pad_box(motor)[3],
                        min(mm(v.GetPosition().y) for v in down), x - 3.6, x + 3.6)
    motor_path += r
    print(f"        phase node to motor pad, copper and vias: {motor_path * 1e3:.2f} mOhm")
    # 4. low side: the source lead, through the front copper above it, down the vias to the ground layer
    print(f"        low-side MOSFET, hot: {R_ON_HOT * 1e3:.1f} mOhm, as the high side")
    src = [pad_box(p) for p in low.Pads() if p.GetNetname() == "GND"]
    above = min(b[1] for b in src)
    ground = vias_in("GND", (x - 3.6, sp[3], x + 3.6, above))
    joined_ground = sum(1 for v in ground if touches(v, "F.Cu", extra=src) and touches(v, "In1.Cu"))
    total += via_link("low-side source down to the ground layer", ground, joined_ground)
    counts[phase] = (joined_up, joined_down, joined_ground, len(up), len(down), len(ground))
    # (2026-12-06: down the board to the reverse-battery MOSFET's source, which is where the ground layer hands the current
    # back to the battery since 2026-11-29. Until then this link ran "from the battery's - pad to this column" in x: the
    # pad had moved to the right of column A, the length came out negative, and so did the resistance, under a PASS.)
    rev_source = min(pad_box(p)[1] for p in reverse.Pads() if p.GetNetname() == "GND")
    r, *_ = copper_link("ground layer down to the reverse-battery MOSFET (In1 only, the left 60 mm of the board)", "GND", ["In1.Cu"], "y", max(b[3] for b in src), rev_source, 0.5, 60.0)
    total += r
    print(f"        copper and vias of the battery loop, without MOSFETs or the battery entry: {total * 1e3:.2f} mOhm -> {900 * total:.2f} W at 30 A, {3600 * total:.2f} W at 60 A")
    print(f"        with the battery entry: {(total + entry_total) * 1e3:.2f} mOhm")

report(all(counts[p][:3] == KNOWN_VIAS[p] for p in "ABC"),
       "vias joined to copper at both ends, (into the shunt, out of the shunt, low-side source to ground) per phase: "
       + ", ".join(f"{p} {counts[p][:3]} of {counts[p][3:]}" for p in "ABC") + f" (recorded: {KNOWN_VIAS})")

print("  Verdict")
# hand calculation for phase A's island, from the first row of vias up into the shunt (y 20.9) down to the middle of
# the low-side tab (y 37.4), 16.5 mm (layout.py, 2026-11-27): 7.1 mm of a 7.2 mm strip; a 4.0 mm stretch beside the
# four rows of ground vias (y 21.6 to 25.6, each via with its 0.3 mm hole and the 0.5 mm the fill keeps from it)
# where only the narrowest width is left; a 1.0 mm slope out to 9.2 mm, taken as 8.2; then 4.4 mm at 9.2 mm under the tab.
r, r30, r60, area = islands["A"]
pieces = [(7.1, 7.2), (4.0, necks["A"]), (1.0, 8.2), (4.4, 9.2)]           # (mm long, mm wide)
hand = RHO * sum(l * 1e-3 / (w * 1e-3 * T_OUTER) for l, w in pieces)
report(abs(r - hand) / hand < 0.15, "back island A by hand: rho x (" + " + ".join(f"{l:.1f}/{w:.1f}" for l, w in pieces) + f") / 35 um = {hand * 1e3:.2f} mOhm; "
       f"measured {r * 1e3:.2f} mOhm (within 15 %: the sloped ends of the wider part and the drilled holes are not in the hand figure)")
report(all(abs(necks[p] - KNOWN_ISLAND_NECK[p]) < 0.15 for p in "ABC"),
       "narrowest copper in each phase island on the back, mm: " + ", ".join(f"{p} {necks[p]:.1f}" for p in "ABC") + f" (recorded: {KNOWN_ISLAND_NECK})")
others = [row for row in rows if not row[0].startswith("back island") and (row[3] > LIMIT_30 or row[4] > LIMIT_60)]
hottest = max((row for row in rows if not row[0].startswith("back island")), key=lambda row: row[4])
report(not others, f"every other copper link warms less than {LIMIT_30:.0f} C at a steady 30 A and {LIMIT_60:.0f} C at 60 A, by the estimate in rise(); "
       f"the most is {hottest[3]:.0f} C and {hottest[4]:.0f} C ({hottest[0]})")
state = ", ".join(f"{p} {islands[p][1]:.0f} C and {islands[p][2]:.0f} C" for p in "ABC")
report(fails == KNOWN_ISLAND_FAILS, f"back islands at 30 A and 60 A: {state}; over the limits ({LIMIT_30:.0f} C, {LIMIT_60:.0f} C): {fails or 'none'} (recorded: {KNOWN_ISLAND_FAILS or 'none'})")
neck = min(necks.values())
print(f"        motor turning (RMS 21 A and 42 A): half the watts and half the rise of every figure above")
print(f"        For comparison only, FROM MEMORY, UNVERIFIED (IPC-2221 as usually quoted, for a board in still air with no frame):")
print(f"        {neck:.1f} mm of outer copper carries {ipc(neck, 'B.Cu'):.0f} A for a 10 C rise, 7.2 mm carries {ipc(7.2, 'B.Cu'):.0f} A. No pass or fail rests on this.")
print("        Not covered: current crowding where it leaves a pad or a group of vias; unequal sharing between vias;")
print("        the wire pads and the solder joints; the board run WITHOUT the frame and pad behind it (bench tests: far hotter);")
print("        the real copper and plating thickness, which are the fabricator's and were not read.")
sys.exit(0 if ok else 1)
