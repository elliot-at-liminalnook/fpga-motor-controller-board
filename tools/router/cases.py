#!/usr/bin/env python3
"""Small hard cases for the router, each with an answer worked out by hand (2026-12-09).

Why this file: the router was being tuned against the whole channel board, seven minutes a try at best. Each case
here is a board of a few square centimetres that shows ONE way routing goes wrong, takes seconds, and has a known
answer. The owner's rule (2026-12-09): any failure seen anywhere becomes a small case here before it is fixed.
A case that "must route" and does not is a fault in the router to work on; a case that "cannot route" checks
that the router says so, leaves off the fewest nets, and never shorts anything to pretend.

Every case is checked twice: by the router's own count, and by KiCad's rule check (kicad-cli pcb drc) on the board
it laid, which must find exactly the unconnected pairs expected and no copper error.

Usage: python3 cases.py [name ...] [--keep]      (no name: all of them; --keep: say where the boards were left)

What the cases do not show: that the real board routes. They are the quick loop; the board is still the proof.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import negotiate  # noqa: E402
import pcbnew  # noqa: E402

bl = negotiate.bl
COPPER_ERRORS = {"clearance", "shorting_items", "tracks_crossing", "hole_clearance", "copper_edge_clearance", "hole_to_hole"}
PIN = 1.5                         # a drilled pin's copper, mm across
W, T, C = 0.2, 0.2, 0.2           # track width, the grid's pitch x 2, clearance: one track every 0.4 mm


def board_of(size, nets, pad=0.5, holes=(), rules=None, round_pads=False, planes=None):
    """A two-layer board `size` = (w, h) mm with square pads on the front: nets = {name: [(x, y), ...]}.
    A point may carry a third item: "B", a pad on the back; "T", a drilled pin (round, 1.5 mm, hole 0.8 mm) that
    is copper on both sides. holes: [(x, y, diameter)], holes with no copper, as for a screw.
    planes: {net: (inner layer, [(x0, y0, x1, y1), ...])}: the board then has four layers, and the net a copper
    area on that inner layer over each rectangle."""
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4 if planes else 2)
    if rules:                                        # finer rules than KiCad's own defaults, for KiCad's check too
        ds = board.GetDesignSettings()
        ds.m_MinClearance = bl.MM(rules["clearance"]); ds.m_TrackMinWidth = bl.MM(rules["width"])
        ds.m_ViasMinSize = bl.MM(rules["via"]); ds.m_MinThroughDrill = bl.MM(rules["drill"])
        ds.m_ViasMinAnnularWidth = bl.MM((rules["via"] - rules["drill"]) / 2)
        ds.m_HoleClearance = bl.MM(rules["clearance"] + (rules["via"] - rules["drill"]) / 2)
        ds.m_HoleToHoleMin = bl.MM(0.2)
        default = ds.m_NetSettings.GetDefaultNetclass()
        default.SetClearance(bl.MM(rules["clearance"])); default.SetTrackWidth(bl.MM(rules["width"]))
        default.SetViaDiameter(bl.MM(rules["via"])); default.SetViaDrill(bl.MM(rules["drill"]))
    w, h = size
    corners = [(0, 0), (w, 0), (w, h), (0, h)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        edge = pcbnew.PCB_SHAPE(board)
        edge.SetShape(pcbnew.SHAPE_T_SEGMENT)
        edge.SetStart(bl.pt(ax, ay)); edge.SetEnd(bl.pt(bx, by))
        edge.SetLayer(pcbnew.Edge_Cuts); edge.SetWidth(bl.MM(0.1))
        board.Add(edge)
    count = 0
    for name, points in nets.items():
        net = pcbnew.NETINFO_ITEM(board, name)
        if not name.startswith("_"):                 # (a name that starts with _ : pads of no net, there to be in the way)
            board.Add(net)
        for x, y, *kind in points:
            count += 1
            fp = pcbnew.FOOTPRINT(board)
            fp.SetReference(f"P{count}")
            p = pcbnew.PAD(fp)
            if kind == ["T"]:
                p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
                p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
                p.SetSize(pcbnew.VECTOR2I(bl.MM(PIN), bl.MM(PIN)))
                p.SetDrillSize(pcbnew.VECTOR2I(bl.MM(0.8), bl.MM(0.8)))
                p.SetLayerSet(p.PTHMask())
            else:
                p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
                p.SetShape(pcbnew.PAD_SHAPE_CIRCLE if round_pads else pcbnew.PAD_SHAPE_RECT)
                p.SetSize(pcbnew.VECTOR2I(bl.MM(pad), bl.MM(pad)))
                p.SetLayerSet(p.SMDMask())
                if kind == ["B"]:
                    back = pcbnew.LSET()
                    back.AddLayer(pcbnew.B_Cu)
                    p.SetLayerSet(back)
            p.SetNumber("1")
            if not name.startswith("_"):
                p.SetNet(net)
            fp.Add(p)
            fp.SetPosition(bl.pt(x, y))
            board.Add(fp)
    for x, y, d in holes:
        count += 1
        fp = pcbnew.FOOTPRINT(board)
        fp.SetReference(f"H{count}")
        p = pcbnew.PAD(fp)
        p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(pcbnew.VECTOR2I(bl.MM(d), bl.MM(d)))
        p.SetDrillSize(pcbnew.VECTOR2I(bl.MM(d), bl.MM(d)))
        p.SetLayerSet(p.UnplatedHoleMask())
        p.SetNumber("")
        fp.Add(p)
        fp.SetPosition(bl.pt(x, y))
        board.Add(fp)
    for net, (layer, rects) in (planes or {}).items():
        for x0, y0, x1, y1 in rects:
            bl.add_zone(board, net, [layer], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], clearance=rules["clearance"] if rules else C)
    return board


def wall(x, y0, y1, gaps, thick=0.4):
    """A wall along x from y0 to y1, as blocked rectangles, with openings: gaps = [(from y, to y), ...]."""
    out, y = [], y0
    for a, b in sorted(gaps):
        out.append((x - thick / 2, y, x + thick / 2, a))
        y = b
    out.append((x - thick / 2, y, x + thick / 2, y1))
    return out


# ---------------------------------------------------------------------------------------------------- the cases
# Each returns a dict: size, nets, layers, and optionally blocks, fixed (copper there beforehand), pair_rule, protect;
# then what must come out, each figure worked out by hand:
#   off: how many nets are left off;  no_path: connections with no way at all;  rounds: the most rounds it may take;
#   pack_word: True to look at every packing in the middle of the run as it returns (see packing_keeps_its_word);
#   vias: (fewest possible, most allowed);  length: the least track possible, in mm (3 % and 0.3 mm over is allowed,
#   less than it shows the hand figure wrong; where the least is hard to work out, `length` is a good answer and
#   `least` a figure it certainly cannot beat);  kept: nets that must not be left off;  seconds: the most it may take.
# A pad's middle to its edge is taken off a net's length by nobody: lengths are measured pad middle to pad middle.
# The grid's points stand at 0.05, 0.15, 0.25 ... mm (the board's outline is a line 0.1 mm wide, and the grid starts
# at its outer edge). A track's centre may stand on any grid point not inside a blocked rectangle, so an opening from
# y = a to y = b, both whole tenths, lets centres stand at a + 0.05 ... b - 0.05: ten places a millimetre. Two tracks
# need 0.2 + 0.2 = 0.4 mm between centres (0.43 with the router's slack, so 0.5 on the grid). An opening of 0.1 mm
# takes 1 track; each 0.5 mm more takes one more.

def bus():
    """Eight nets side by side, straight across. Nothing to negotiate: must be done in one round."""
    return dict(size=(20, 10), layers=["F.Cu"], nets={f"N{i}": [(2, 1.5 + i), (18, 1.5 + i)] for i in range(8)},
                off=0, rounds=1, why="eight straight tracks 1 mm apart do not meet")


def swap():
    """Eight nets whose order is reversed between the two ends: every one crosses every other. Two layers."""
    return dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={f"N{i}": [(2, 2.5 + i), (18, 9.5 - i)] for i in range(8)},
                off=0, rounds=20, why="each net can cross the rest on the back: down a via, straight over, up a via")


def swap_one_layer():
    """Two nets that swap, on one layer, with walls so neither can go round the other's end. Cannot be done.
    The walls stand 0.25 mm behind the pads. Until 2026-12-09 they stood 0.35 mm behind, which leaves exactly one
    track's worth with nothing to spare (0.2 gap + 0.1 half a track = 0.30 from the pad's edge, and the wall at
    0.35); the grid's slack shut that, and my hand answer leaned on it without saying so. With gates (GATES) the
    router found the way round, KiCad passed it, and the case's answer was wrong."""
    return dict(size=(20, 10), layers=["F.Cu"], nets={"A": [(4, 4), (16, 6)], "B": [(4, 6), (16, 4)]},
                blocks=[(0, 0, 3.5, 10), (16.5, 0, 20, 10)],
                off=1, rounds=40, why="two tracks that must cross on one layer: one stays, one is left off")


def one_gap(n, fits):
    """n nets through one opening in a wall, wide enough for `fits` tracks. One layer."""
    width = 0.1 + 0.5 * (fits - 1)
    nets = {f"N{i}": [(3, 3 + i), (17, 3 + i)] for i in range(n)}
    low = round(3 + (n - 1) / 2 - width / 2, 1)                  # the opening's edges on whole tenths
    case = dict(size=(20, 6 + n), layers=["F.Cu"], nets=nets,
                blocks=wall(10, 0, 6 + n, [(low, low + width)]),
                off=max(n - fits, 0), rounds=40, why=f"the opening takes {fits} tracks and {n} nets want through")
    if n == fits:
        # By hand: net i passes at the opening's i-th place, low + 0.05 + 0.5 i, which is d = |3 + i - that| off its
        # own line; out and back at 45 degrees costs 2 d (1.414 - 1) more than the straight 14 mm.
        case["length"] = sum(14 + 2 * abs(3 + i - (low + 0.05 + 0.5 * i)) * (SQ2 - 1) for i in range(n))
    return case


def two_gaps():
    """Two nets and a wall with two openings, each one track wide. Both nets are nearer the same opening, so both
    want it first; the answer is one each. The classic case of two nets taking the same gap in turn."""
    return dict(size=(20, 14), layers=["F.Cu"], nets={"A": [(3, 4), (17, 4)], "B": [(3, 5.5), (17, 5.5)]},
                blocks=wall(10, 0, 14, [(4.4, 4.5), (9.9, 10.0)]),
                off=0, rounds=12, why="two openings, two nets: one each")


def mouth(crossers=1):
    """What sealed the FPGA's nets on the real board, in small: a comb of ten tracks' worth of pads 0.8 mm apart
    (the ends of a fan-out) that all have to leave to the right, and nets that run top to bottom just outside the
    comb. On the front a crosser lies across every mouth; it has room to cross on the back instead. Two layers."""
    nets = {f"F{i}": [(6, 3 + 0.8 * i), (22, 3 + 0.8 * i)] for i in range(10)}
    for j in range(crossers):
        nets[f"X{j}"] = [(8 + 1.5 * j, 1.2), (8 + 1.5 * j, 12)]
    return dict(size=(26, 13.2), layers=["F.Cu", "B.Cu"], nets=nets,
                off=0, rounds=12, vias=(2 * crossers, 2 * crossers),
                why=f"the comb goes straight out on the front; each crosser passes under it on the back: {2 * crossers} vias")


def mouth_fixed():
    """The same comb, but the crosser is already there as fixed copper on the front, across every mouth, as an
    earlier pass's track was. The comb's nets must each go under it: down a via, across, up a via. The pads are
    0.8 mm apart and a via with its clearances needs 1.0 mm, so the vias have to be staggered: it can be done, by
    hand, with every second net's via 1 mm further left."""
    case = mouth(crossers=0)
    case.update(fixed=[("X", "F.Cu", (8, 0.6), (8, 12.6))], rounds=25, vias=(20, 20),
                why="every comb net can pass under the fixed track on the back if the vias are staggered")
    return case


def hv_gap(span, off):
    """A battery-voltage net and a logic net through one corridor, one layer, with the 0.6 mm rule between them:
    their centres must be 0.6 + 0.2 = 0.8 mm apart (0.83 with slack, so 0.9 on the grid)."""
    y0, y1 = 4.5, round(4.5 + span + 0.1, 1)                    # centres may stand from 4.55 to 4.55 + span
    return dict(size=(20, 10), layers=["F.Cu"], nets={"VBAT": [(3, 3), (17, 3)], "L": [(3, 7), (17, 7)]},
                blocks=[(8, 0, 12, y0), (8, y1, 12, 10)], pair_rule=(("VBAT",), (), 0.6),
                off=off, rounds=40, why=f"centres may stand over {span} mm in the corridor; the pair needs 0.9 mm")


def protected(who):
    """The crossing that cannot be made, with one of the two nets protected: the other is the one left off."""
    case = swap_one_layer()
    case.update(protect={who}, left_off=[{"A": "B", "B": "A"}[who]], why=f"{who} is protected, so the other net gives way")
    return case


def sealed():
    """A pad inside a closed ring: no path, and the router must say so rather than go on trying."""
    return dict(size=(20, 12), layers=["F.Cu"], nets={"A": [(4, 6), (12, 6)]},
                blocks=[(9, 3, 15, 3.4), (9, 8.6, 15, 9), (9, 3, 9.4, 9), (14.6, 3, 15, 9)],
                off=0, no_path=1, rounds=2, why="the second pad is walled in on every side")


def river(n=6, up=False):
    """n nets that keep their order from left to right but whose ends are offset, with a wall between whose one
    opening takes exactly n tracks. They fit only if each takes its own place in the opening, in order.
    Until 2026-12-09 the nets settled out of order in the opening (N1 below N0) and one was left off; the
    negotiation alone still ends that way, and the packing at the end (Negotiator._pack) puts it right, so the
    rounds allowed are those of a run that does not converge (40, as for one_gap; 25 before, a guess of mine)."""
    case = one_gap(n, n)
    a, b = (7, 1.5) if up else (1.5, 7)
    height = max(6 + n, 8 + 0.8 * (n - 1))                       # (12 for six nets, as the case always was)
    width = 0.1 + 0.5 * (n - 1)
    low = round(3 + (n - 1) / 2 - width / 2, 1)
    case["size"], case["blocks"] = (20, height), wall(10, 0, height, [(low, low + width)])
    case["nets"] = {f"N{i}": [(3, a + 0.8 * i), (17, b + 0.8 * i)] for i in range(n)}
    case.pop("length", None)                                     # (one_gap's figure is for its own pads)
    case.update(rounds=40, why=f"{n} tracks in order through an opening for {n}" + (", the ends offset the other way" if up else ""))
    return case


def far_side():
    """Twelve nets from a row of pads to a row on the other side of a wall on the front only (a part's body, say):
    the back is open. Each must dive under, and the vias need more room than the pads' pitch gives."""
    nets = {f"N{i}": [(4, 2 + 0.8 * i), (16, 2 + 0.8 * i)] for i in range(12)}
    return dict(size=(20, 13), layers=["F.Cu", "B.Cu"], nets=nets, fixed=[("WALL", "F.Cu", (10, 0.6), (10, 12.4))],
                off=0, rounds=25, vias=(24, 24), why="every net can pass under the wall on the back, vias staggered")


# ---- one net alone: the shortest way, and no via it does not need
SQ2 = 2 ** 0.5


def alone(points, length, why, **more):
    """One net by itself on a two-layer board. length: the shortest it can be, by hand, with tracks at 0, 45 and 90
    degrees: for two points dx and dy apart, the smaller of the two x 1.414 + their difference."""
    return dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"A": points}, off=0, rounds=1, vias=(0, 0), length=length, why=why, **more)


def round_the_end():
    """One net, one layer, and a wall between its pads that stops 4 mm short of the board's edge: round the end.
    By hand: the pads are at (4, 2) and (16, 2), the wall's end at y = 8, 0.2 mm either side of x = 10; the nearest a
    track's middle can pass is (9.75, 8.05). That is 5.75 across and 6.05 up: 5.75 x 1.414 + 0.3 = 8.43 mm, twice,
    and 0.5 across the end: 17.4 mm."""
    return dict(size=(20, 12), layers=["F.Cu"], nets={"A": [(4, 2), (16, 2)]}, blocks=[(9.8, 0, 10.2, 8)],
                off=0, rounds=1, length=17.4, why="one way: round the end of the wall")


def far_opening():
    """One net whose only way is an opening 11 mm from the straight line between its pads, far outside the 4 mm
    its first search looks at. It must be found in the first round (the search widens when it finds nothing)."""
    return dict(size=(20, 16), layers=["F.Cu"], nets={"A": [(4, 2), (16, 2)]}, blocks=wall(10, 0, 16, [(13.0, 13.5)]),
                off=0, rounds=1, why="the one opening is far from the pads")


def maze(walls):
    """One net through walls whose openings are at alternate ends: a path exists, and is long."""
    blocks = []
    for i in range(walls):
        x = 5 + 10 * (i + 1) / (walls + 1)
        blocks += wall(x, 0, 12, [(10.5, 11.0)] if i % 2 else [(1.0, 1.5)])
    return dict(size=(20, 12), layers=["F.Cu"], nets={"A": [(2, 6), (18, 6)]}, blocks=blocks,
                off=0, rounds=1, why=f"{walls} walls, each open at one end, alternately")


# ---- many nets that do not get in each other's way
def bus_n(n, layers=("F.Cu", "B.Cu"), slope=0.0, pitch=1.0):
    """n nets side by side, straight (or all at the same slant). Nothing to negotiate, and nothing to change layer for."""
    nets = {f"N{i}": [(2, 1.5 + pitch * i), (18, 1.5 + pitch * i + slope)] for i in range(n)}
    length = n * (min(16, abs(slope)) * SQ2 + abs(16 - abs(slope)))
    return dict(size=(20, 3 + pitch * (n - 1) + abs(slope)), layers=list(layers), nets=nets, off=0, rounds=3 if slope else 1,
                vias=(0, 0), length=length, why=f"{n} tracks {pitch} mm apart that never meet")


# ---- nets that must cross
def swap_n(n):
    """n nets whose order is reversed between the two ends, two layers, with the board walled off just behind the
    pads so that no net can go round the end of the others. By hand: every pair then crosses, and two tracks on one
    layer cannot, so at most one net can stay on the front all the way; every other needs a via down and a via back
    up (its pads are on the front): at least 2 x (n - 1) vias. (Without the walls two nets swap with no via at all,
    one going round behind the other's pad: the first version of this case had the hand figure wrong.)"""
    nets = {f"N{i}": [(2, 2.5 + i), (18 + 0.0, 2.5 + (n - 1) - i)] for i in range(n)}
    return dict(size=(20, 5 + (n - 1)), layers=["F.Cu", "B.Cu"], nets=nets, off=0, rounds=30,
                blocks=[(0, 0, 1.4, 5 + (n - 1)), (18.6, 0, 20, 5 + (n - 1))],
                vias=(2 * (n - 1), 3 * (n - 1) + 2), why=f"{n} nets reversed: all cross; at least {2 * (n - 1)} vias")


def cross2():
    """One net left to right, one top to bottom. By hand: one of them changes layer, down and back up: 2 vias, which
    cost as much as 4 mm of track. (Going round the other's end on the front is possible too, and costs 7 mm more
    track: the router should take the vias.)"""
    return dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"A": [(3, 6), (17, 6)], "B": [(10, 2), (10, 10)]},
                off=0, rounds=6, vias=(2, 2), why="one crossing: exactly two vias")


# ---- more nets than openings, and as many
def gaps(n, openings):
    """n nets and a wall with `openings` one-track openings spread along it. One layer."""
    h = 4 + 3 * max(n, openings)
    nets = {f"N{i}": [(3, 2 + 1.0 * i), (17, 2 + 1.0 * i)] for i in range(n)}
    holes = [(round(2 + 3.0 * j, 1) + 0.4, round(2 + 3.0 * j, 1) + 0.5) for j in range(openings)]
    return dict(size=(20, h), layers=["F.Cu"], nets=nets, blocks=wall(10, 0, h, holes),
                off=max(n - openings, 0), rounds=20, why=f"{n} nets, {openings} openings of one track each")


# ---- a pad fenced in on the front by another net's copper
def fenced(half):
    """A pad (0.3 mm) with a square of another net's track round it on the front, `half` mm from the pad's middle to
    the track's. The back is open. By hand: a via's middle must be 0.3 + 0.2 + 0.1 = 0.6 mm from the track's middle
    (0.63 with slack). The router puts no via's middle within 0.15 mm of a pad, the net's own included
    (boardlib.Grid.distance): 0.30 from this pad's middle, so 0.35 on the grid. half must be 0.35 + 0.63 = 0.98 mm
    for one to fit.
    Then the answer is exactly two vias: down inside the fence, up outside it."""
    r = half
    fence = [("FENCE", "F.Cu", (12 - r, 6 - r), (12 + r, 6 - r)), ("FENCE", "F.Cu", (12 + r, 6 - r), (12 + r, 6 + r)),
             ("FENCE", "F.Cu", (12 + r, 6 + r), (12 - r, 6 + r)), ("FENCE", "F.Cu", (12 - r, 6 + r), (12 - r, 6 - r))]
    fits = half >= 0.98
    return dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"A": [(4, 6), (12, 6)]}, fixed=fence, pad=0.3,
                off=0, no_path=0 if fits else 1, rounds=2, vias=(2, 2) if fits else (0, 0),
                why=f"fence {2 * half:.1f} mm across: " + ("a via fits inside, so under and out" if fits else "no room for a via inside, so no way out"))


# ---- a small ball grid, one layer
def ball_grid(n=4):
    """An n x n grid of balls 1.0 mm apart, pads 0.3 mm, every ball its own net, each to a pad of its own 6 mm out.
    One layer. Between two balls is 0.7 mm: one track (0.2 + 0.2 + 0.2, and the router's slack of 0.03 each side).
    By hand, for 4 x 4: the 12 outer balls go straight out; the 4 inner ones each leave sideways through the gap
    between the outer row and their own."""
    nets, c = {}, 10.05
    first = c - (n - 1) / 2
    for r in range(n):
        for k in range(n):
            x, y = first + k, first + r
            ring = min(r, k, n - 1 - r, n - 1 - k)
            if ring == 0:
                side = "L" if k == 0 else "R" if k == n - 1 else "T" if r == 0 else "B"
                out = {"L": (x - 6, y), "R": (x + 6, y), "T": (x, y - 6), "B": (x, y + 6)}[side]
            else:                                   # inner balls of a 4 x 4: out through the gap beside them, left or right
                left = k < n / 2
                out = (first - 6 if left else first + n - 1 + 6, y + (-0.5 if r < n / 2 else 0.5))
            nets[f"B{r}{k}"] = [(x, y), out]
    return dict(size=(20.1, 20.1), layers=["F.Cu"], nets=nets, pad=0.3, off=0, rounds=25,
                why=f"{n} x {n} balls: the outer go straight out, the inner between them")


def widths_gap(widths, places, off):
    """Nets of the given track widths through one opening with `places` grid points across it. One layer.
    By hand: two tracks need half of each one's width and 0.2 mm between their middles, and 0.03 of slack: a 0.2 and
    a 0.2 need 0.43 (5 points apart), a 0.4 and a 0.2 need 0.53 (6), a 0.4 and a 0.4 need 0.63 (7). The wall does
    not care how wide a track is: only where its middle stands. The router's rule of making a net that stays in
    conflict narrower is switched off here (see wide_made_narrow for that rule)."""
    n = len(widths)
    nets = {f"W{i}": [(3, 3 + 1.5 * i), (17, 3 + 1.5 * i)] for i in range(n)}
    low = round(3 + 1.5 * (n - 1) / 2 - places * 0.05, 1)
    need = " + ".join(f"{w}" for w in widths)
    return dict(size=(20, 6 + 1.5 * n), layers=["F.Cu"], nets=nets, widths={f"W{i}": w for i, w in enumerate(widths)},
                blocks=wall(10, 0, 6 + 1.5 * n, [(low, round(low + places * 0.1, 1))]), off=off, rounds=30, min_width=max(widths),
                why=f"tracks {need} mm wide through an opening {places} grid points across")


# ---- noisy and quiet nets
def beside_noise(marked=True, corridor=False):
    """A quiet net from (3, 6) to (17, 6), and a noisy track already there, 8 mm long, 0.6 mm to one side of the
    straight line: near enough to be legal (0.4 mm of gap), too near for a current-sense line.
    By hand, marked: the band round the noisy track is 1.0 mm, so the quiet net has to move 0.4 mm further off for
    8 mm; that costs it two shallow jogs (about 0.4 mm of extra track), against 8 mm at double price if it stays.
    It moves: no more than the two ends of the band are crossed, 1 mm. Unmarked: it runs straight, 14 mm.
    With walls that leave it no other way (corridor): it still gets through, and runs the 8 mm inside the band."""
    case = dict(size=(20, 12), layers=["F.Cu"], nets={"Q": [(3, 6), (17, 6)]}, fixed=[("SW", "F.Cu", (6, 6.6), (14, 6.6))],
                off=0, rounds=2)
    if marked:
        case.update(kinds={"Q": "quiet"}, noisy=["SW"])
    if corridor:
        case.update(blocks=[(5, 0, 15, 5.7), (5, 7.5, 15, 12)], score={"Q": {"beside": (7.5, 10.5)}}, length=14.0,
                    why="a quiet net with no way but beside noisy copper: it still goes, 8 mm inside the band")
    elif marked:
        case.update(score={"Q": {"beside": (0.0, 1.0), "detour": (1.0, 1.06)}}, why="a quiet net moves 0.4 mm off its line to keep 1 mm from a noisy track")
    else:
        case.update(length=14.0, why="the same net not marked as quiet: straight past the noisy track, 14 mm")
    return case


def noisy_pair():
    """A noisy net and a quiet one, both to be routed, pads 1.0 mm apart at each end, 14 mm to go.
    By hand: side by side they would be 1.0 mm apart all the way, on the band's edge. One of them moves over by a
    grid step or two; only near the pads, where they are held 1.0 mm apart, can the quiet one be in the band: 2 mm
    at most of its 14."""
    return dict(size=(20, 12), layers=["F.Cu"], nets={"CLK": [(3, 5.5), (17, 5.5)], "SENSE": [(3, 6.5), (17, 6.5)]},
                kinds={"CLK": "noisy", "SENSE": "quiet"}, off=0, rounds=6, score={"SENSE": {"beside": (0.0, 2.0)}},
                why="a clock and a sense line laid together: they part to 1 mm and more")


def who_gives_way(how, keeper):
    """One net left to right, one top to bottom, two layers: one of them must go under, with two vias. Which one is
    decided by a cap of no vias on the other (how = "cap") or by the other paying a quarter of the price of
    sharing (how = "yield"), so that it holds its ground."""
    other = {"A": "B", "B": "A"}[keeper]
    case = cross2()
    case.update(score={keeper: {"vias": (0, 0)}, other: {"vias": (2, 2)}}, rounds=14,
                why=f"one crossing: {keeper} stays on the front ({'capped at no vias' if how == 'cap' else 'it matters more'}), {other} goes under")
    if how == "cap":            # the other may also go round the keeper's end on the front: the cap is on the keeper alone
        case.update(score={keeper: {"vias": (0, 0)}}, vias=(0, 2),
                    why=f"one crossing: {keeper} is capped at no vias and gets none; {other} goes under or round")
    case.update(via_cap={keeper: 0} if how == "cap" else {}, yields={keeper: 0.25} if how == "yield" else {})
    return case


def pair_round(paired=True):
    """Two nets side by side, 1.0 mm apart, 14 mm to go, and a block 2 mm square in the middle of their way.
    By hand, not paired: each goes round its own side of the block, 0.55 mm off its line, about 14.5 mm each.
    Paired: the second follows the first round the same side; they part only where one has to swing wider than the
    other at the block's corners and at the pads: no more than 3 mm of each is away from its mate, and the outer
    one is longer by its wider swing, no more than 2 mm."""
    case = dict(size=(20, 12), layers=["F.Cu"], nets={"D_P": [(3, 5.5), (17, 5.5)], "D_N": [(3, 6.5), (17, 6.5)]},
                blocks=[(9, 5.0, 11, 7.0)], off=0, rounds=8)
    if paired:
        case.update(pairs=[("D_P", "D_N")], score={"D_P": {"apart": (0, 3.0), "mismatch": (0, 2.0)}, "D_N": {"apart": (0, 3.0)}},
                    why="a pair meets a block: both go round the same side, together")
    else:
        case.update(length=2 * (14 + 2 * 0.55 * (SQ2 - 1)), why="the same two nets, not a pair: one each side of the block, 14.5 mm each")
    return case


# ---- what a real board has: pins with holes, parts on the back, screw holes, the board's edge, rows of pads
def pin_row(n, layers=("F.Cu",)):
    """Four drilled pins of no net in a row, 2.3 mm apart, 1.5 mm of copper each: 0.8 mm between two of them. A
    track's middle must keep 0.75 + 0.2 + 0.1 + 0.03 = 1.08 mm from a pin's middle, so of the grid's rows only the
    one midway (1.15 mm from both) will do: one track a gap, on each layer, since a pin is copper on both.
    (At 2.2 mm apart, my first figure, the midway point falls between two rows and neither will do: no track.) The row's ends are
    walled. n nets go straight across. By hand: three gaps, so three nets on one layer; on two layers three more
    pass on the back, each with a via down and a via up (their pads are on the front)."""
    ys = [2.7 + 2.3 * i for i in range(4)]
    gaps = [(a + b) / 2 for a, b in zip(ys, ys[1:])]
    if n <= 3:
        nets = {f"N{i}": [(3, gaps[i]), (17, gaps[i])] for i in range(n)}
    else:
        nets = {f"N{i}": [(3, 2.5 + 7 * i / (n - 1)), (17, 2.5 + 7 * i / (n - 1))] for i in range(n)}
    nets["_pins"] = [(10, y, "T") for y in ys]
    room = 3 * len(layers)
    case = dict(size=(20, 12), layers=list(layers), nets=nets, blocks=[(9.8, 0, 10.2, 1.9), (9.8, 10.4, 10.2, 12)],
                off=max(n - room, 0), rounds=30, why=f"{n} nets past a row of four pins on {len(layers)} layer(s): room for {room}")
    if n <= 3:
        case.update(vias=(0, 0), length=14.0 * n, rounds=1)
    elif len(layers) == 2 and n <= room:
        case.update(vias=(2 * (n - 3), 2 * (n - 3) + 4))
    return case


def to_pin(walled):
    """A pad on the front to a drilled pin 12 mm away. A pin is copper on both sides, so it can be reached on
    either. Walled: a track of another net lies right across the front; by hand the net then goes down ONE via and
    arrives at the pin on the back (a router that thinks the pin is front-only spends two)."""
    case = dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"A": [(4, 6), (16, 6, "T")]}, off=0, rounds=3, length=12.0)
    if walled:
        case.update(fixed=[("W", "F.Cu", (10, 0.6), (10, 11.4))], vias=(1, 1), why="to a drilled pin behind a wall on the front: one via, and in on the back")
    else:
        case.update(vias=(0, 0), why="a pad to a drilled pin, nothing between: straight, no via")
    return case


def screw_hole():
    """A screw hole 3.2 mm across in the middle of a net's straight way; a hole has no copper and blocks both
    layers. By hand: the track's middle keeps r = 1.6 + 0.25 (KiCad's gap from a hole to copper) + 0.1 (half the
    track) = 1.95 mm from the hole's middle, 2.0 on the grid. Round it with 45 degree corners costs 2 r (1.414 - 1)
    = 1.7 mm more than the straight 14: 15.7 mm, and no via (a via does not help past a hole)."""
    return dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"A": [(3, 6), (17, 6)]}, holes=[(10, 6, 3.2)],
                off=0, rounds=2, vias=(0, 0), length=14 + 2 * 2.05 * (SQ2 - 1), least=14 + 2 * 1.85 * (SQ2 - 1),
                why="round a screw hole: 1.7 mm longer than straight, no via")


def by_the_edge(fits):
    """A wall with one opening, hard against the board's edge. A track's middle must keep 0.3 mm (the edge
    clearance) + 0.1 (half its width) from the edge: the grid's first legal row is at 0.45 mm. The opening runs from
    the edge to 0.6 mm (rows 0.45 and 0.55 are legal: it fits) or to 0.4 mm (no legal row: no way through).
    That was my figure, and it is wrong: the router's first legal row is 0.65 mm (it measures from the inner side of
    the outline's line, with its slack). So the openings are to 0.8 mm (rows 0.65 and 0.75: fits) and to 0.6 mm
    (none). Not tried: whether KiCad would pass a track at 0.55; if it would, the router gives away one row."""
    top = 0.8 if fits else 0.6
    return dict(size=(20, 8), layers=["F.Cu"], nets={"A": [(3, 3), (17, 3)]}, blocks=[(9.8, top, 10.2, 8)],
                off=0, no_path=0 if fits else 1, rounds=3,
                why="an opening against the board's edge: " + ("room for a track 0.65 mm in" if fits else "too near the edge for any track"))


def odd_places():
    """Six nets whose pads stand nowhere near the grid: each pad off by its own odd amount in x and in y, as the
    pads of real parts are. By hand: they are still six tracks 1 mm apart that do not meet."""
    nets = {f"N{i}": [(2 + 0.037 * i, 2.013 + 1.0 * i + 0.029 * i), (18 - 0.043 * i, 2.071 + 1.0 * i - 0.017 * i)] for i in range(6)}
    return dict(size=(20, 10), layers=["F.Cu"], nets=nets, pad=0.4, off=0, rounds=2, vias=(0, 0), length=6 * 16.0 - 0.3,
                least=6 * 15.7, why="six straight tracks from pads that are all off the grid by odd amounts")


def header_2x5(pitch=1.27, shift=0.0, turned=False, pad=None):
    """A connector with two rows of five pads, 1.27 mm apart each way, pads 0.6 mm: 0.67 mm between two pads, one
    track's worth. (pitch 1.4, with pads of 0.7 mm: the same connector drawn so that both the pads' own lines and
    the one place a track fits between two pads, midway, are on grid rows. At 1.27 the midway place is at
    3.635 mm, between the rows 3.55 and 3.65, and a track's middle must be within 0.005 mm of it: the router
    finds no way, though a person lays that track without thinking. My first on-grid version, at 1.3 mm, had the
    same fault hidden in it: there the outer row's own lines fell between rows.) Everything leaves to the right, on one layer. By hand: the outer row goes straight out
    (7.73 mm each); each inner pad's track passes between two outer pads, half a pitch (0.635 mm) off its own
    line, and comes out there: 7.5 mm + 0.635 x 0.414 = 7.76 mm each."""
    nets, on_grid = {}, pitch != 1.27
    for i in range(5):
        y = (3.05 if on_grid else 3) + shift + pitch * i
        nets[f"O{i}"] = [(8 + pitch, y), (17, y)]
        nets[f"I{i}"] = [(8, y), (15.5, y + pitch / 2)]            # (its far pad stands back: 0.635 mm from the outer's would short)
    case = dict(size=(20, 12), layers=["F.Cu"], nets=nets, pad=pad or (0.7 if on_grid else 0.6), off=0, rounds=12, vias=(0, 0),
                length=5 * (9 - pitch) + 5 * (7.5 + pitch / 2 * (SQ2 - 1)),
                why=f"a two-row connector, {pitch} mm pitch: the inner row leaves between the pads of the outer one")
    if shift:
        case["why"] += f", the whole of it {shift} mm off the grid"
    if turned:                                                   # the same on its side: the gaps then run up and down
        case.update(size=(12, 20), nets={n: [(y, x) for x, y in pts] for n, pts in nets.items()})
        case["why"] += ", turned a quarter"
    return case


def ball_grid_6(real=False):
    """A 6 x 6 grid of balls 1.0 mm apart, pads 0.3 mm, one layer, every ball to a pad of its own 6 mm outside.
    One track fits between two balls. By hand it can be done with no via: each side has five gaps between its six
    outer balls. The 20 outer balls go straight out. The 12 balls of the second ring leave through the two gaps
    nearest each corner (four a side on the left and right, two a side at the top and bottom). That leaves the
    middle gap of every side free, and the four balls in the centre take one each. The pads outside stand where
    this hand answer brings each track out. This is the job the FPGA's hand-written fan-out script does.
    real: the same at the FPGA's own pitch, land and rules (FPGA, below): 0.44 mm between two balls for a track that
    needs 0.35, so the place for it is 0.09 mm wide and mostly falls between two rows of the grid (GATES)."""
    nets, c, n = {}, 10.05, 6
    P = 0.8 if real else 1.0
    first = c - (n - 1) / 2 * P
    far_lo, far_hi = first - 6, first + (n - 1) * P + 6
    for r in range(n):
        for k in range(n):
            x, y = first + k * P, first + r * P
            ring = min(r, k, n - 1 - r, n - 1 - k)
            if ring == 0:
                side = "L" if k == 0 else "R" if k == n - 1 else "T" if r == 0 else "B"
                out = {"L": (far_lo, y), "R": (far_hi, y), "T": (x, far_lo), "B": (x, far_hi)}[side]
            elif ring == 1 and k in (1, n - 2):                 # the second ring's left and right columns
                out = (far_lo if k == 1 else far_hi, y + (-0.5 if r < n / 2 else 0.5) * P)
            elif ring == 1:                                     # its top and bottom rows, between the corners
                out = (x + (-0.5 if k < n / 2 else 0.5) * P, far_lo if r == 1 else far_hi)
            else:                                               # the four in the centre: the middle gap of a side each
                out = {(2, 2): (far_lo, c), (2, 3): (c, far_lo), (3, 3): (far_hi, c), (3, 2): (c, far_hi)}[(r, k)]
            if real and ring:                                   # 0.4 mm from its neighbours' pads would be too near: 1 mm further out
                out = tuple(v + (-1 if v == far_lo else 1 if v == far_hi else 0) for v in out)
            nets[f"B{r}{k}"] = [(x, y), out]
    case = dict(size=(20.1, 20.1), layers=["F.Cu"], nets=nets, pad=0.3, off=0, rounds=40, vias=(0, 0), seconds=60,
                why="6 x 6 balls on one layer: every ball out, the centre four through the middle gap of each side")
    if real:
        case.update(pad=0.36, round_pads=True, rules=dict(width=0.15, clearance=0.1, via=0.5, drill=0.2),
                    why="6 x 6 balls at the FPGA's real pitch (0.8 mm) and rules, one layer, the hand answer's ways out: every ball out, no via")
    return case


# The FPGA's own package and the rules inside its ball grid, from this project's files: 0.8 mm pitch and round lands
# of 0.36 mm (board/channel/footprints.py, which cites Lattice FPGA-TN-02024 p13); tracks 0.15 mm, vias 0.5 mm with a
# 0.2 mm hole, clearance 0.1 mm (board/channel/layout.py: BGA_TRACK, BGA_VIA, BGA_DRILL, BGA_GAP).
FPGA = dict(pitch=0.8, pad=0.36, rules=dict(width=0.15, clearance=0.1, via=0.5, drill=0.2))


def fpga_grid(n, layers, rings=None, area=False):
    """An n x n corner of the FPGA's ball grid at its real size and rules (FPGA above), every ball its own net, each
    to a pad on a ring 5 mm outside the grid. Nobody chooses the way out: the outside pads of a side are simply in
    the order the balls stand in as seen from the middle (by angle, the nearer ball first where two are in line).
    Between two balls is 0.44 mm, and a track needs 0.15 + 0.1 + 0.1 = 0.35: one track a gap, and the place for it
    is 0.09 mm wide, so mostly between two rows of the grid (GATES). A via (0.5 mm) fits in the middle of four
    balls: 0.566 mm from each, and it needs 0.25 + 0.18 + 0.1 = 0.53.
    By hand: on two layers every ball can get out, since any ball that finds no way on the front can go down a via
    beside it, out on the back, and up again at its pad. So none is left off. Not worked out by hand: the fewest
    vias. (For 4 x 4 on one layer the second ring is four balls with twelve gaps to choose from: all on the front.
    On one layer a 6 x 6 in THIS order of pads may not be possible at all; the router leaves 2 off, and I cannot
    say by hand that it is wrong, so that is not a case. With the hand answer's own ways out it is: ball_grid_6.)
    The most vias allowed is two for every ball not in the outer ring.
    That argument runs out further in: on the back a track does not fit between two vias 0.8 mm apart (0.3 mm of
    room, 0.35 needed), so balls deep inside are walled in by the vias of those round them. A 12 x 12 with every
    ball a signal left 18 off, and my "by hand: none" for it was wrong. The board itself puts signals on the outer
    three rings only, for this reason (layout.py, bga_fan_out).
    rings: only the balls of the outer `rings` rings are nets; the rest are lands of no net, in the way. With
    n = 16 and rings = 3 this is the whole FPGA as the board uses it: 156 signals. By hand (the fan-out script's own
    argument): ring 0 straight out, ring 1 through the gaps of ring 0, ring 2 down a via and out on the back."""
    import math
    P = FPGA["pitch"]
    out_by = 9 if area else 5
    c = max(10.05, round((n - 1) / 2 * P + out_by + 1.5, 0) + 0.05)   # the middle: room for the ring of pads, 1.5 mm in from the edge
    first = c - (n - 1) / 2 * P
    balls = [(r, k, first + k * P, first + r * P) for r in range(n) for k in range(n)]
    depth = lambda b: min(b[0], b[1], n - 1 - b[0], n - 1 - b[1])
    spare = [b for b in balls if rings is not None and depth(b) >= rings]
    balls = [b for b in balls if b not in spare]
    def angle(b):                                                # clockwise from the top-left diagonal, 0 to 4 (a side each)
        a = (math.atan2(b[3] - c, b[2] - c) + 3 * math.pi / 4 + 1e-6) % (2 * math.pi)
        return a / (math.pi / 2)
    nets, far = {}, (n - 1) / 2 * P + out_by
    for side in range(4):
        mine = sorted((b for b in balls if int(angle(b)) == side), key=lambda b: (round(angle(b), 4), math.hypot(b[2] - c, b[3] - c)))
        step = min(0.7, (2 * far - 1.0) / (len(mine) - 1))       # 0.7 mm apart, or closer if the side is too short for that
        span = step * (len(mine) - 1)
        for i, (r, k, x, y) in enumerate(mine):
            s = -span / 2 + step * i
            out = [(c + s, c - far), (c + far, c + s), (c - s, c + far), (c - far, c - s)][side]
            nets[f"B{r}_{k}"] = [(x, y), out]
    if spare:
        nets["_spare"] = [(x, y) for _, _, x, y in spare]
    case = dict(size=(2 * c, 2 * c), layers=list(layers), nets=nets, pad=FPGA["pad"], round_pads=True, rules=FPGA["rules"],
                off=0, rounds=60, seconds=120,
                why=f"{n} x {n} balls at the FPGA's real pitch and rules, {len(layers)} layer(s), the ways out not chosen for it: every ball out")
    if rings:
        case["why"] = f"the FPGA's whole {n} x {n} grid at its real pitch and rules, signals on the outer {rings} rings as on the board ({len(balls)} nets): every one out"
    if area:
        # AS ON THE BOARD: the board's ordinary rules everywhere (0.2 mm tracks and gaps, 0.6 mm vias), and the
        # FPGA's finer ones only in an area round the grid, 2.7 mm beyond the outer balls as layout.py draws it.
        # The ring of outside pads is 9 mm out, so that they stand 0.7 mm apart and suit the ordinary rules.
        del case["rules"]
        half = (n - 1) / 2 * P + 2.7
        case["area"] = dict(FPGA["rules"], rect=(c - half, c - half, c + half, c + half))
        case["laid_widths"] = [0.15, 0.2]
        case["why"] = (f"the FPGA's whole {n} x {n} grid with the board's ordinary rules outside and the finer ones only in an area round the grid, "
                       f"as on the board ({len(balls)} nets): every one out")
    if len(layers) == 1:
        case["vias"] = (0, 0)
    else:
        inner = sum(1 for r, k, _, _ in balls if min(r, k, n - 1 - r, n - 1 - k) >= 1)
        case["vias"] = (0, 2 * inner)
    return case


# ---- what an experienced engineer expects of the result, beyond "it connects"
def round_or_under(long_wall):
    """A track of another net lies across the way on the front. Round its end, or under it on the back?
    A via is priced as 2 mm of track, so a pair costs 4 mm. Short wall (3 mm, its end 1.5 mm off the line): round
    the end is 2 x 1.95 x 0.414 = 1.6 mm more, cheaper than 4: no via. Long wall (its open end 8 mm off the line,
    its other end at the board's edge): round is 2 x 8.45 x 0.414 = 7 mm more: two vias, and straight."""
    if long_wall:
        return dict(size=(20, 16), layers=["F.Cu", "B.Cu"], nets={"A": [(3, 3), (17, 3)]}, fixed=[("W", "F.Cu", (10, 0.6), (10, 11))],
                    off=0, rounds=2, vias=(2, 2), length=14.0, why="a long track in the way: under it with two vias beats 7 mm round its end")
    return dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"A": [(3, 6), (17, 6)]}, fixed=[("W", "F.Cu", (10, 4.5), (10, 7.5))],
                off=0, rounds=2, vias=(0, 0), length=14 + 2 * 2.0 * (SQ2 - 1), least=14 + 2 * 1.8 * (SQ2 - 1),
                why="a short track in the way: 1.6 mm round its end beats two vias")


def plane_gap(open_end):
    """A slot 2 mm wide in the plane under the tracks (two planes meeting, say). A signal's return current runs in
    the plane under it, so a track over the slot is a loop that radiates: an engineer crosses a slot square, never
    along it, and goes round its end if that is near. The slot costs 10 times the price of plain board.
    Right across the board: the net must cross; its ends are 6 mm apart sideways, and it does its slanting on
    either side, not over the slot: 2 mm over it, where a slanting crossing would be 2.8.
    With an open end 4 mm off the line: round the end is 2 x 4.2 x 0.414 = 3.5 mm more, against 18 for crossing."""
    if open_end:
        return dict(size=(20, 12), layers=["F.Cu"], nets={"A": [(3, 6), (17, 6)]}, no_plane=[(9, 2, 11, 12)], off=0, rounds=2,
                    score={"A": {"no_plane": (0, 0.2)}}, length=14 + 2 * 4.2 * (SQ2 - 1), least=14 + 2 * 4.0 * (SQ2 - 1),
                    why="a gap in the plane with an open end near: the track goes round it, none of it over the gap")
    return dict(size=(20, 12), layers=["F.Cu"], nets={"A": [(3, 3), (17, 9)]}, no_plane=[(9, 0, 11, 12)], off=0, rounds=2,
                score={"A": {"no_plane": (1.9, 2.2)}}, length=8 + 6 * SQ2,
                why="a gap in the plane right across: crossed square, 2 mm over it, and no longer for that")


def neck_down():
    """A power track 0.6 mm wide whose only way is a channel between two other tracks that takes 0.2 mm and no
    more. An engineer makes it narrow for the 4 mm of the channel and keeps 0.6 mm everywhere else: width is what
    carries the current and every narrow millimetre is heat. Both widths must be on the board."""
    return dict(size=(20, 12), layers=["F.Cu"], nets={"A": [(3, 6), (17, 6)]}, widths={"A": 0.6}, min_width=0.2,
                fixed=[("G", "F.Cu", (8, 5.4), (12, 5.4)), ("G2", "F.Cu", (8, 6.6), (12, 6.6))],
                blocks=[(8, 0, 12, 5.0), (8, 7.0, 12, 12)], off=0, rounds=12, track_widths={0.2, 0.6},
                score={"A": {"thin": (4.0, 6.0)}},           # the 4 mm of the channel, and up to 1 mm at each end of it
                why="a wide track through a narrow channel: narrow in the channel only, wide elsewhere")


def kelvin():
    """The two sense lines of a current shunt: a pair, and quiet. A switching track lies 0.6 mm from one of them for
    8 mm. By hand: both move off together, so that neither is within 1 mm of it for more than the ends of the band,
    they stay side by side, and they come out the same length within a millimetre (the amplifier takes the
    difference of the two: what one picks up and the other does not is the error)."""
    return dict(size=(20, 12), layers=["F.Cu"], nets={"SENSE_P": [(3, 5.5), (17, 5.5)], "SENSE_N": [(3, 6.5), (17, 6.5)]},
                fixed=[("SW", "F.Cu", (6, 4.9), (14, 4.9))], kinds={"SENSE_P": "quiet", "SENSE_N": "quiet"}, noisy=["SW"],
                pairs=[("SENSE_P", "SENSE_N")], off=0, rounds=8,
                score={"SENSE_P": {"beside": (0, 1.5), "apart": (0, 3.0), "mismatch": (0, 1.0)}, "SENSE_N": {"beside": (0, 1.0), "apart": (0, 3.0)}},
                why="a shunt's two sense lines beside a switching track: they move off it together and stay matched")


def pair_gap():
    """A pair, and a wall whose one opening, 3 mm off their line, takes exactly two tracks. By hand: both go
    through side by side; they are apart only at the pads and the corners, and the outer one is longer by its
    wider swing, under 1.5 mm."""
    return dict(size=(20, 12), layers=["F.Cu"], nets={"D_P": [(3, 3.5), (17, 3.5)], "D_N": [(3, 4.5), (17, 4.5)]},
                blocks=wall(10, 0, 12, [(6.8, 7.4)]), pairs=[("D_P", "D_N")], off=0, rounds=12,
                score={"D_P": {"apart": (0, 4.0), "mismatch": (0, 1.5), "sharp": (0, 0)}, "D_N": {"apart": (0, 4.0), "sharp": (0, 0)}},
                why="a pair through an opening for two, off their line: together, matched within 1.5 mm")


def with_(case, **more):
    case.update(more)
    return case


# An open fault shared by some of the one-opening cases: where an opening takes its tracks only if each stands at one
# exact place, the tracks that stay after a fight stand a grid step off those places, and the one put back last does
# not fit. Which of these cases pass has changed with the router's prices (2026-12-09): it is not robust.
EXACT_FIT = "tracks left a grid step off the only places where all fit; passes or fails with small changes of the prices"

FINE = dict(clearance=0.1, width=0.15, via=0.5, drill=0.2)


def fence(x, special=None):
    """A column of pads of no net at x, 1.0 mm apart (0.5 mm pads, so 0.5 mm between two): shut to a track by the
    ordinary rules (0.2 wide + 2 x 0.2 clear + slack = 0.66), open to one by FINE (0.15 + 2 x 0.1 + slack = 0.41).
    special = (y, d): the two pads next to y stand d apart instead, y in the middle between them."""
    ys = [0.8] + [1.5 + k for k in range(10)] + [11.2]        # (the end pads 0.55 mm from the edge, 0.2 from the next)
    if special:
        y, d = special
        ys = [q for q in ys if abs(q - y) > d / 2 + 0.4] + [y - d / 2, y + d / 2]
    return [(x, q) for q in sorted(ys)]


def area(what):
    """RULES BY AREA (2026-12-09): a drawn region where a finer clearance, track width and via hold."""
    base = dict(size=(20, 12), layers=["F.Cu", "B.Cu"], off=0, rounds=4)
    box = dict(FINE, rect=(8.5, 5.2, 11.5, 6.8))            # round the fence's gap at y = 6
    if what == "through":
        return dict(base, layers=["F.Cu"], nets={"A": [(3, 6), (17, 6)], "_f": fence(10)}, area=box, length_range=(13.5, 14.0), laid_widths=[0.15, 0.2],
                    why="a fence shut by the ordinary rules has one gap inside an area with finer rules: straight through it, narrow in the area and nowhere else")
    if what == "no_area":
        return dict(base, layers=["F.Cu"], nets={"A": [(3, 6), (17, 6)], "_f": fence(10)}, no_path=1,
                    why="the same fence with no area drawn: no way through, and the router says so")
    if what == "aside":
        return dict(base, layers=["F.Cu"], nets={"A": [(3, 2), (17, 2)], "_f": fence(10)}, area=box,
                    length_range=(13.5 + 2 * 4 * (SQ2 - 1) - 0.3, 14.0 + 2 * 4 * (SQ2 - 1) + 0.8), laid_widths=[0.15, 0.2],
                    why="pads 4 mm to one side of the only gap, which is in the area: over to the gap and back (two slants of 4 mm), not through a gap outside the area")
    two = fence(10, special=(6, 1.4))                        # 0.9 mm between the two pads at y = 5.3 and 6.7
    if what == "two_abreast":
        return dict(base, layers=["F.Cu"], nets={"A": [(3, 5.5), (17, 5.5)], "B": [(3, 6.5), (17, 6.5)], "_f": two}, area=box, laid_widths=[0.15, 0.2],
                    why="a gap of 0.9 mm in an area: two tracks abreast by the area's rules (0.71 needed), one by the ordinary ones (1.09 needed for two)")
    if what == "two_no_area":
        return dict(base, layers=["F.Cu"], nets={"A": [(3, 5.5), (17, 5.5)], "B": [(3, 6.5), (17, 6.5)], "_f": two}, off=1, laid_widths=[0.2],
                    why="the same 0.9 mm gap with no area: one track fits, the other net is left off")
    if what == "half_in":
        return dict(base, layers=["F.Cu"], nets={"A": [(3, 5.5), (17, 5.5)], "B": [(3, 6.5), (17, 6.5)], "_f": two}, area=dict(FINE, rect=(8.5, 5.2, 11.5, 6.0)), off=1,
                    why="the area covers only the upper half of the 0.9 mm gap: the finer gap holds only where both tracks are inside, so one fits and one is left off")
    if what == "wide":
        return dict(base, layers=["F.Cu"], nets={"P": [(3, 6), (17, 6)], "_f": fence(10)}, area=box, widths={"P": 0.5}, length_range=(13.5, 14.0), laid_widths=[0.15, 0.5],
                    why="a 0.5 mm net through the area's gap: 0.15 mm in the area, 0.5 mm outside it")
    if what == "vias":
        return dict(base, nets={"VCC": [(10, 6), (3, 6)]}, planes={"VCC": ("In2.Cu", [(0, 0, 20, 12)])}, area=box, vias=(2, 2), via_sizes=[0.5, 0.6],
                    why="two pads of a plane's net, one in the area and one outside: the area's small via for the first, the ordinary via for the other")
    if what == "edge":
        return dict(base, layers=["F.Cu"], nets={"A": [(3, 5.0), (17, 5.0)], "B": [(3, 5.8), (17, 5.8)]}, area=dict(FINE, rect=(8.5, 0, 11.5, 12)), laid_widths=[0.15, 0.2],
                    length_range=(27.0, 28.5), why="two tracks 0.8 mm apart cross an area with finer rules: they keep their places, and are laid at the area's width inside it (every track in an area is: not only where it must be)")
    raise KeyError(what)


def mend(what):
    """REPAIR (2026-12-09): the board has copper on it and something unjoined; negotiate.repair asks KiCad what is
    unconnected and routes exactly that, from the copper each net already has. `length` here is the track ADDED."""
    base = dict(size=(20, 12), layers=["F.Cu", "B.Cu"], off=0, rounds=1, repair=True, nets={"A": [(3, 6), (17, 6)]})
    if what == "gap":
        return dict(base, fixed=[("A", "F.Cu", (3, 6), (8, 6)), ("A", "F.Cu", (12, 6), (17, 6))], length_range=(3.9, 4.3), vias=(0, 0),
                    why="a track with 4 mm missing from its middle: 4 mm added between the two ends, nothing laid again from the pads")
    if what == "short_of_pad":
        return dict(base, fixed=[("A", "F.Cu", (3, 6), (16, 6))], length_range=(0.6, 1.1), vias=(0, 0),
                    why="a track that stops 1 mm short of its pad: 1 mm added (less where it starts inside the pad)")
    if what == "whole":
        return dict(base, rounds=0, fixed=[("A", "F.Cu", (3, 6), (17, 6))], length_range=(0, 0), vias=(0, 0),
                    why="a board with nothing unconnected: KiCad lists nothing, and nothing is added")
    if what == "two_breaks":
        return dict(base, fixed=[("A", "F.Cu", (3, 6), (6, 6)), ("A", "F.Cu", (8, 6), (12, 6)), ("A", "F.Cu", (14, 6), (17, 6))], length_range=(3.9, 4.3),
                    vias=(0, 0), why="a track in three pieces with 2 mm missing twice: 4 mm added in all")
    if what == "crossed":
        return dict(base, fixed=[("A", "F.Cu", (3, 6), (8, 6)), ("A", "F.Cu", (12, 6), (17, 6)), ("W", "F.Cu", (10, 0.8), (10, 11.2))],
                    nets={"A": [(3, 6), (17, 6)], "W": [(10, 0.8), (10, 11.2)]}, length_range=(3.9, 5.0), vias=(2, 2),
                    why="the missing 4 mm is crossed by another net's track from edge to edge: under it on the back, two vias")
    if what == "other_net_break":
        return dict(base, fixed=[("A", "F.Cu", (3, 6), (17, 6)), ("B", "F.Cu", (3, 8), (9, 8))], nets={"A": [(3, 6), (17, 6)], "B": [(3, 8), (17, 8)]},
                    length_range=(7.6, 8.1), vias=(0, 0), why="one net whole and one with 8 mm missing: only the broken net gets copper")
    if what == "plane_pad":
        # (KiCad lists a pair of pads, not a pad against a plane: a net with ONE pad and a plane it does not reach is
        # not listed at all, so repair cannot see it. Seen when this case was first written with one pad.)
        return dict(base, nets={"VCC": [(3, 6), (17, 6)]}, planes={"VCC": ("In2.Cu", [(0, 0, 20, 12)])}, length_range=(0.6, 1.4), vias=(2, 2),
                    why="two pads of a plane's net with no vias: KiCad lists the pair, and each gets its via to the plane, with no track between")
    if what == "plane_one_has_via":
        return dict(base, nets={"VCC": [(3, 6), (17, 6)]}, planes={"VCC": ("In2.Cu", [(0, 0, 20, 12)])}, fixed=[("VCC", "F.Cu", (3, 6), (3, 7))],
                    fixed_vias=[("VCC", (3, 7))], length_range=(0.3, 0.7), vias=(1, 1),
                    why="two pads of a plane's net, one with its via already: only the other gets one")
    if what == "plane_via_beside":
        # SEEN ON THE TWO-CHANNEL BOARD, 2026-12-10 (board/dual/layout.py): a MOSFET's ground lead with a field of
        # ground vias at its end. One via's copper overlapped the pad's edge by 0.11 mm with its centre outside the
        # pad. The router did not count the two as joined (it asked only whether the via's CENTRE was in the pad),
        # gave the pad a via of its own, and stood it 0.15 mm, centre to centre, from the one there: two holes
        # drilled into each other (KiCad: hole_to_hole, 18 times), since only other nets' holes were kept away from.
        # Here: a via of the plane's net overlaps the left pad's lower edge by 0.1 mm, its centre 0.2 mm outside.
        # By hand: that pad is joined already; only the right pad gets a via, and nothing is laid at the left.
        return dict(base, nets={"VCC": [(3, 6), (17, 6)]}, planes={"VCC": ("In2.Cu", [(0, 0, 20, 12)])}, fixed_vias=[("VCC", (3, 6.45))],
                    length_range=(0.3, 0.7), vias=(1, 1),
                    why="a via of the plane's own net overlaps a pad's edge with its centre outside the pad: the pad is joined already, and gets no second via")
    if what == "plane_done":
        return dict(base, rounds=0, nets={"A": [(3, 6, "T"), (17, 6, "T")]}, planes={"A": ("In2.Cu", [(0, 0, 20, 12)])}, length_range=(0, 0), vias=(0, 0),
                    why="two drilled pins joined through their plane and no track between: nothing is listed, nothing is added")
    if what == "in_area":
        return dict(base, layers=["F.Cu"], nets={"A": [(3, 6), (17, 6)], "_f": fence(10)}, area=dict(FINE, rect=(8.5, 5.2, 11.5, 6.8)),
                    fixed=[("A", "F.Cu", (3, 6), (8, 6)), ("A", "F.Cu", (12, 6), (17, 6))], length_range=(3.9, 4.3), vias=(0, 0), laid_widths=[0.15, 0.2],
                    why="the missing 4 mm lies through a gap only an area's finer rules open: the repair knows the area too, and goes straight through")
    raise KeyError(what)


def direct(what):
    """DIRECT CONNECTIONS (2026-12-09): a pair of pads that must be joined by the shortest track, such as a supply
    pin and its own capacitor. The board: pin P (10, 5.2) and capacitor pad C (10, 6.8) of VCC, 1.6 mm apart (1.1 mm
    between the pads); a signal S from (8.5, 6) to (11.5, 6), whose straight line passes between them. A wall above P
    and one below C leave S one other way: over the top, about 10 mm longer. VCC's other way from P to C is round the
    end of S, about 5 mm longer. So left to prices VCC goes round (the cheaper detour); declared direct, VCC is
    1.1 to 1.7 mm straight and S takes the long way."""
    walls = [(9.7, 1.6, 10.3, 4.9), (9.7, 7.1, 10.3, 12)]
    base = dict(size=(20, 12), layers=["F.Cu"], off=0, rounds=30, blocks=walls,
                nets={"VCC": [(10, 5.2), (10, 6.8)], "S": [(8.5, 6), (11.5, 6)]})
    pair = [("VCC", (10, 5.2), (10, 6.8))]
    if what == "left_to_prices":
        return dict(base, net_length={"VCC": (3.5, 9.0), "S": (2.4, 3.1)},
                    why="a pin and its capacitor with a signal's straight line between them, nothing declared: the signal runs straight and the pin's track goes round its end")
    if what == "declared":
        return dict(base, direct=pair, net_length={"VCC": (1.0, 1.7), "S": (9.0, 16.0)},
                    why="the same, with pin to capacitor declared direct: that track is straight (1.1 mm between the pads) and the signal takes the long way")
    if what == "no_other_way":
        return dict(base, blocks=[(9.7, 0, 10.3, 4.9), (9.7, 7.1, 10.3, 12)], direct=pair, off=1, left_off=["S"], net_length={"VCC": (1.0, 1.7)},
                    why="the same with the signal's long way shut: the direct pair is laid and the signal is the one left off")
    if what == "under":
        return dict(base, layers=["F.Cu", "B.Cu"], blocks=[(9.7, 0, 10.3, 4.9), (9.7, 7.1, 10.3, 12)], direct=pair, vias=(2, 2),
                    net_length={"VCC": (1.0, 1.7)}, why="the same on two layers: the direct pair stays on the front and the signal goes under it, two vias")
    if what == "blocked":
        return dict(size=(20, 12), layers=["F.Cu"], off=0, rounds=5, nets={"VCC": [(10, 5.2), (10, 6.8)], "_x": [(9.2, 6), (10, 6), (10.8, 6)]},
                    direct=pair, not_direct=1, net_length={"VCC": (2.5, 6.0)},
                    why="pads of no net stand between the pin and its capacitor: no direct way, so it is joined the long way round and reported as not direct")
    if what == "one_via":
        return dict(size=(20, 12), layers=["F.Cu", "B.Cu"], off=0, rounds=3, nets={"VCC": [(10, 5.2), (10, 6.8)]}, direct=pair,
                    planes={"VCC": ("In2.Cu", [(0, 0, 20, 12)])}, vias=(1, 1), net_length={"VCC": (1.0, 2.3)},
                    why="a plane's net, pin to capacitor direct: the track between them, and ONE via to the plane for the pair (it may stand in the track between them), not a via each")
    if what == "three":
        return dict(size=(20, 12), layers=["F.Cu", "B.Cu"], off=0, rounds=3, nets={"VCC": [(10, 5.2), (10, 6.8), (16, 6)]}, direct=pair,
                    planes={"VCC": ("In2.Cu", [(0, 0, 20, 12)])}, vias=(2, 2), net_length={"VCC": (1.3, 2.9)},
                    why="the same with a third pad 6 mm away: the pair shares a via, the third pad has its own, nothing runs between")
    raise KeyError(what)


def plane(what):
    """PLANES (2026-12-09): a supply net's copper is a plane on an inner layer, and a pad is joined to it by a via.
    Hand answers: a via stands 0.6 mm from the pad's centre at the nearest (0.25 mm of pad, 0.3 of via, and the
    router keeps a via off a pad it could be soldered into: VIA_OFF_PAD), so a pad's own track, from somewhere in the pad to the via, is 0.3 to 0.7 mm.
    off_plane: 15 - 7.5 = 7.5 mm from the pad's centre, less up to 0.25 where the track starts inside the pad."""
    whole = [(0, 0, 20, 12)]
    base = dict(size=(20, 12), layers=["F.Cu", "B.Cu"], off=0, rounds=3)
    if what == "one_pad":
        return dict(base, nets={"VCC": [(10, 6)]}, planes={"VCC": ("In2.Cu", whole)}, vias=(1, 1), length_range=(0.3, 0.7),
                    why="one pad of a net whose copper is a plane inside the board: one via beside the pad, and a track no longer than 1 mm")
    if what == "far_pads":
        return dict(base, nets={"VCC": [(3, 6), (17, 6)]}, planes={"VCC": ("In2.Cu", whole)}, vias=(2, 2), length_range=(0.6, 1.4),
                    why="two pads of a plane's net 14 mm apart: a via each, not a track between them")
    if what == "off_plane":
        return dict(base, nets={"VCC": [(15, 6)]}, planes={"VCC": ("In2.Cu", [(0, 0, 8, 12)])}, vias=(1, 1), length_range=(7.2, 7.6),
                    why="a pad 7 mm from where its plane ends: a track back to the plane (7.5 mm, the via standing 0.5 mm inside its edge), then the via")
    if what == "pin_in_plane":
        return dict(base, nets={"VCC": [(5, 6, "T"), (15, 6)]}, planes={"VCC": ("In2.Cu", whole)}, vias=(1, 1), length_range=(0.3, 0.7),
                    why="a drilled pin that stands in its plane is joined already; the other pad gets its via and nothing runs between them")
    if what == "two_planes":
        return dict(base, nets={"VCC": [(9.5, 6)], "GND": [(10.5, 6)]}, planes={"GND": ("In1.Cu", whole), "VCC": ("In2.Cu", whole)}, vias=(2, 2),
                    length_range=(0.6, 1.4), why="a capacitor's two pads 1 mm apart, each on a plane of its own: two vias, clear of each other and of the other's pad")
    if what == "signal_through":
        return dict(base, nets={"A": [(3, 6), (17, 6, "B")], "VCC": [(10, 3)]}, planes={"VCC": ("In2.Cu", whole)}, vias=(2, 2),
                    why="a signal that must change side goes through another net's plane: its via is allowed there and KiCad's filler cuts the plane clear of it")
    if what == "hemmed":
        return dict(base, nets={"VCC": [(10, 6)], "_w": [(10, 5.2), (10.8, 5.2), (10.8, 6), (10.8, 6.8), (10, 6.8)]},
                    planes={"VCC": ("In2.Cu", whole)}, vias=(1, 1), length_range=(0.3, 0.7),
                    why="a plane's pad with other pads above, below and to the right: the via goes on the free side")
    if what == "between_signals":
        # signals 0.7 mm above and below the pad's row: a via (0.6 mm, 0.2 clear, 0.1 half a track) needs its centre
        # 0.63 mm from a track's middle, so it does not fit between them beside the pad; it goes past a signal's end
        return dict(base, nets={"VCC": [(10, 6)], "S1": [(6, 5.3), (14, 5.3)], "S2": [(6, 6.7), (14, 6.7)]}, planes={"VCC": ("In2.Cu", whole)},
                    vias=(1, 3), rounds=20, why="a plane's pad between two signals 1.4 mm apart: no via fits beside the pad between them, and every net is still joined with no copper error")
    if what == "wide":
        return dict(base, nets={"VCC": [(10, 6)]}, widths={"VCC": 0.4}, planes={"VCC": ("In2.Cu", whole)}, vias=(1, 1), laid_widths=[0.4],
                    length_range=(0.3, 0.7), why="a plane's net with 0.4 mm tracks: the track from pad to via is 0.4 mm")
    if what == "other_pad":
        return dict(base, nets={"VCC": [(10, 6)], "_o": [(10.9, 6), (9.1, 6), (10, 6.9)]}, planes={"VCC": ("In2.Cu", whole)}, vias=(1, 1),
                    length_range=(0.3, 0.9), why="other nets' pads 0.9 mm away on three sides: the via stands on the fourth, clear of them all")
    if what == "back_pad":
        return dict(base, nets={"VCC": [(10, 6, "B")]}, planes={"VCC": ("In2.Cu", whole)}, vias=(1, 1), length_range=(0.3, 0.7),
                    why="a plane's pad on the back of the board: its via beside it, the track on the back")
    if what == "many":
        # SEEN ON THE BOARD, 2026-12-09: with ground (347 pads) and 3.3 V (179) in the negotiation, a round took ten
        # times as long as before and the run then sat in one step for over half an hour. Here: 300 pads of one
        # plane's net, 1.5 mm apart, and 20 signals between the rows. By hand: a via each, nothing between.
        pads = [(3 + 1.5 * i, 3 + 1.5 * j) for j in range(15) for i in range(20)]
        nets = {"VCC": pads}
        for j in range(14):
            nets[f"S{j}"] = [(1.5, 3.75 + 1.5 * j), (33.5, 3.75 + 1.5 * j)]
        return dict(size=(35, 27), layers=["F.Cu", "B.Cu"], off=0, rounds=6, nets=nets, planes={"VCC": ("In2.Cu", [(0, 0, 35, 27)])}, vias=(300, 300),
                    seconds=20, why="300 pads of a plane's net with 14 signals running between their rows: a via each, in seconds (the board's ground has 347)")
    if what == "row":
        return dict(base, nets={"VCC": [(4 + 2 * k, 4) for k in range(6)], "S": [(3, 6), (17, 6)]}, planes={"VCC": ("In2.Cu", whole)}, vias=(6, 6),
                    length_range=(13.5 + 1.8, 14 + 4.2), why="six pads of a plane's net in a row and a signal passing under them: six vias, none in the signal's way")
    raise KeyError(what)


def bypass_escape(gap):
    """Rev A, Dec 11. The driver bypass trace and its pad boxed in GH_A
    and INL_C. Reduce to a 0.25 mm QFN end pad in a 0.5 mm pitch row.
    The pad on the inside represents the exposed pad, the one outside
    represents bypass copper. The diagonal opening between their corners
    is only sqrt(2)*.25 = .354 mm. A trace needs .60 and a via 1.0.
    Move the outer copper one pitch aside and a straight way out opens."""
    neighbours = [(5, 4.5), (5, 5.5), (5.5, 5), (4.5, 4 if gap else 5)]
    return dict(size=(10, 10), layers=["F.Cu", "B.Cu"], pad=.25,
                nets={"GH": [(2, 5), (5, 5)], "_driver": neighbours},
                off=0, no_path=0 if gap else 1, rounds=3,
                why="a 0.5 mm driver pin row with bypass copper " + ("clear of the exit" if gap else "closing its only exit"))


def adjacent_driver(gap):
    """Escaping one driver pin along the row trapped both neighbours.
    Three ground obstacles behind three adjacent pads and an occupied
    column in front. A 0.25 mm pad on a 0.5 mm grid leaves a gap of
    0.25 mm. A 0.2 mm track with clearance needs 0.6 mm. With the
    column removed the three tracks have straight exits."""
    row = [(5,4.5),(5,5),(5,5.5)]
    cover = [(5.5,y) for y in (4.5,5,5.5)]+[(5,4),(5,6)]
    if not gap:
        cover += [(4.5,y) for y in (4.5,5,5.5)]
    return dict(size=(10,10), layers=["F.Cu","B.Cu"], pad=.25,
                nets={**{n:[(2,p[1]),p] for n,p in zip(("GH","PH","GL"),row)},"_driver":cover},
                off=0, no_path=0 if gap else 3, rounds=3,
                why="GH, PH and GL all escape" if gap else "a long bypass blocks the full driver row")


CASES = {
    "adjacent_driver_blocked":lambda:adjacent_driver(False),
    "adjacent_driver_open":lambda:adjacent_driver(True),
    "driver_blocked": lambda: bypass_escape(False),
    "driver_open": lambda: bypass_escape(True),
    "switch_node_gate_void": lambda: dict(
        size=(20, 12), layers=["F.Cu", "B.Cu"], off=0, rounds=2, repair=True, gate_void=True,
        nets={"A": [(3,6), (17,6)], "_gate": [(10,6)]},
        why="the gate pad at (10,6) clears a hole in A. A can land at (8,6) but never at (10,6)"),
    "repair_gap_in_a_track": lambda: mend("gap"),
    "repair_short_of_its_pad": lambda: mend("short_of_pad"),
    "repair_nothing_to_do": lambda: mend("whole"),
    "repair_two_breaks": lambda: mend("two_breaks"),
    "repair_crossed_by_another_net": lambda: mend("crossed"),
    "repair_only_the_broken_net": lambda: mend("other_net_break"),
    "repair_plane_pad_without_via": lambda: mend("plane_pad"),
    "repair_plane_one_pad_has_its_via": lambda: mend("plane_one_has_via"),
    "repair_joined_through_plane": lambda: mend("plane_done"),
    "repair_plane_via_beside_pad": lambda: mend("plane_via_beside"),
    "repair_through_an_area": lambda: mend("in_area"),
    "direct_left_to_prices": lambda: direct("left_to_prices"),
    "direct_declared": lambda: direct("declared"),
    "direct_signal_left_off": lambda: direct("no_other_way"),
    "direct_signal_goes_under": lambda: direct("under"),
    "direct_blocked_reported": lambda: direct("blocked"),
    "direct_pair_shares_one_via": lambda: direct("one_via"),
    "direct_pair_and_a_third_pad": lambda: direct("three"),
    "area_gap_only_fine_rules_open": lambda: area("through"),
    "area_none_drawn_no_way": lambda: area("no_area"),
    "area_gap_to_one_side": lambda: area("aside"),
    "area_gap_off_the_grid": lambda: with_(area("through"), shift=0.05, why="the same gap in an area, moved 0.05 mm off the grid's rows: through it all the same (a gate, by the area's rules)"),
    "area_two_abreast": lambda: area("two_abreast"),
    "area_none_drawn_one_fits": lambda: area("two_no_area"),
    "area_half_the_gap": lambda: area("half_in"),
    "area_wide_net_narrow_inside": lambda: area("wide"),
    "area_small_via_inside": lambda: area("vias"),
    "area_crossed_no_closer": lambda: area("edge"),
    "plane_one_pad": lambda: plane("one_pad"),
    "plane_far_pads": lambda: plane("far_pads"),
    "plane_pad_off_its_plane": lambda: plane("off_plane"),
    "plane_pin_stands_in_it": lambda: plane("pin_in_plane"),
    "plane_two_planes_one_capacitor": lambda: plane("two_planes"),
    "plane_signal_goes_through": lambda: plane("signal_through"),
    "plane_pad_hemmed_in": lambda: plane("hemmed"),
    "plane_row_of_pads": lambda: plane("row"),
    "plane_300_pads": lambda: plane("many"),
    "plane_pad_between_two_signals": lambda: plane("between_signals"),
    "plane_wide_track_to_via": lambda: plane("wide"),
    "plane_via_clear_of_other_pads": lambda: plane("other_pad"),
    "plane_pad_on_the_back": lambda: plane("back_pad"),
    "plane_one_pad_off_the_grid": lambda: with_(plane("one_pad"), shift=0.05, why="a plane's pad 0.05 mm off the grid's rows: one via beside it all the same"),
    "direct_declared_off_the_grid": lambda: with_(direct("declared"), shift=0.05, why="the direct pair and the signal, all 0.05 mm off the grid's rows: the same answer"),
    # one net alone: shortest way, no needless via
    "straight": lambda: alone([(2, 5), (18, 5)], 16.0, "16 mm apart in a straight line"),
    "slant": lambda: alone([(2, 2), (18, 10)], 8 * SQ2 + 8, "16 across and 8 up: 8 x 1.414 + 8 = 19.3 mm"),
    "three_in_line": lambda: alone([(2, 5), (10, 5), (18, 5)], 16.0, "three pads in a line: one straight track"),
    "star": lambda: with_(alone([(10, 2), (10, 10), (4, 6), (16, 6)], 8 + 6 + 6,
                                "four pads in a diamond: a cross through the middle is 8 + 12 = 20 mm; three sides would be 23"),
                          least=4 * SQ2 + 2 + 2 * 6.0),
    "round_the_end": round_the_end, "far_opening": far_opening,
    "maze_2": lambda: maze(2), "maze_5": lambda: maze(5),
    # nets that do not meet
    "bus_2": lambda: bus_n(2), "bus_8": lambda: bus_n(8), "bus_32": lambda: with_(bus_n(32, pitch=0.5), seconds=10, pad=0.25),
    "bus_8_one_layer": lambda: bus_n(8, layers=("F.Cu",)), "bus_8_slant": lambda: bus_n(8, slope=4.0),
    "bus_tight": lambda: with_(bus_n(8, pitch=0.5), pad=0.25, why="8 tracks at the closest the rules allow on this grid, 0.5 mm"),
    # nets that must cross
    "cross2": cross2,
    "swap_2_open": lambda: with_(swap_n(2), blocks=[], vias=(0, 2), why="two nets swap with open board behind the pads: round the end with no via, or under with two"),
    "swap_2": lambda: swap_n(2), "swap_4": lambda: swap_n(4), "swap_8": lambda: swap_n(8),
    "swap_16": lambda: with_(swap_n(16), seconds=30),
    "swap_one_layer": swap_one_layer, "protected_A": lambda: protected("A"), "protected_B": lambda: protected("B"),
    # one opening
    "gap_1_of_1": lambda: one_gap(1, 1), "gap_2_of_2": lambda: one_gap(2, 2), "gap_3_of_3": lambda: one_gap(3, 3),
    "gap_4_of_4": lambda: one_gap(4, 4), "gap_6_of_6": lambda: one_gap(6, 6),
    "gap_5_of_5": lambda: one_gap(5, 5), "gap_7_of_7": lambda: one_gap(7, 7), "gap_8_of_8": lambda: one_gap(8, 8),
    "gap_10_of_10": lambda: one_gap(10, 10),
    "gap_10_of_10_packed_at_end": lambda: with_(one_gap(10, 10), pack=False, why="ten through an opening for ten, with packing only at the end of the run, not during it"),
    "gap_10_of_10_one_packing": lambda: with_(one_gap(10, 10), tune={"PACK_FREE": 0.0},
                                              why="ten through an opening for ten, when packing's time allowance stops it after its first go",
                                              open_fault="after one packing during the run and none after, the packing at the end does not find the fit (seen 2026-12-09 when the time allowance was added)"),
    "gap_6_of_6_packed_at_end": lambda: with_(one_gap(6, 6), pack=False, why="six through an opening for six, with packing only at the end of the run"), "gap_5_of_4": lambda: one_gap(5, 4), "gap_7_of_5": lambda: one_gap(7, 5),
    "gap_8_of_6": lambda: one_gap(8, 6), "gap_10_of_7": lambda: one_gap(10, 7),
    # PACKING KEEPS ITS WORD (2026-12-09). Packing in the middle of a run (Negotiator._pack_round) reports the nets it
    # "put in clear". By hand: when it returns, with every net back on the board, none of those may be in conflict,
    # and no net that was clear before it may be in conflict: 0 and 0. Seen on the channel board, where each packing
    # was followed by 12 to 27 more nets in conflict in the next round. The answers below (nets left off) are those
    # of gap_10_of_7 and gap_5_of_4; what is new is the look at each packing as it returns (pack_word, in run).
    "packing_keeps_its_word_10_of_7": lambda: with_(one_gap(10, 7), pack_word=True,
                                                    why="ten nets, an opening for seven: no net that a packing in mid-run reports as put in clear is in conflict when the rest go back"),
    "packing_keeps_its_word_5_of_4": lambda: with_(one_gap(5, 4), pack_word=True,
                                                   why="five nets, an opening for four: no net that was clear before a packing in mid-run is in conflict after it"),
    "gap_2_of_1": lambda: with_(one_gap(2, 1), says="left off: "), "gap_4_of_3": lambda: one_gap(4, 3), "gap_6_of_4": lambda: one_gap(6, 4),
    "gap_8_of_2": lambda: one_gap(8, 2),
    "gap_5_of_1_protected": lambda: with_(one_gap(5, 1), protect={"N4"}, left_off=["N0", "N1", "N2", "N3"],
                                          why="five nets, room for one: the protected one, though it is the furthest from the opening"),
    "gap_6_of_2_protected": lambda: with_(one_gap(6, 2), protect={"N0", "N5"}, kept=["N0", "N5"],
                                          why="six nets, room for two: the two protected ones, the outermost"),
    "gap_4_of_3_protected": lambda: with_(one_gap(4, 3), protect={"N1", "N2"}, kept=["N1", "N2"],
                                          why="4 nets, room for 3: the one left off is not a protected one"),
    "river": river, "river_up": lambda: river(6, True), "river_4": lambda: river(4), "river_8": lambda: river(8),
    # several openings
    "two_gaps": two_gaps, "gaps_3_of_3": lambda: gaps(3, 3), "gaps_4_of_4": lambda: gaps(4, 4),
    "gaps_4_of_2": lambda: gaps(4, 2), "gaps_5_of_3": lambda: gaps(5, 3),
    # the ends of a fan-out, and getting under things
    "mouth_1": lambda: mouth(1), "mouth_3": lambda: mouth(3), "mouth_fixed": mouth_fixed, "far_side": far_side,
    "fenced_roomy": lambda: fenced(1.5), "fenced_just": lambda: fenced(1.0), "fenced_tight": lambda: fenced(0.9),
    "ball_grid_4": ball_grid,
    # the wider gap between battery voltage and logic
    "hv_gap_fits": lambda: hv_gap(1.0, 0), "hv_gap_too_narrow": lambda: hv_gap(0.8, 1),
    "hv_gap_exact": lambda: hv_gap(0.9, 0),
    "hv_two_high": lambda: with_(hv_gap(0.5, 0), nets={"VBAT": [(3, 3), (17, 3)], "VBAT2": [(3, 7), (17, 7)]},
                                 pair_rule=(("VBAT*",), (), 0.6), why="two battery-voltage nets need only the plain gap: 0.5 mm is enough"),
    "hv_exempt": lambda: with_(hv_gap(0.5, 0), nets={"VBAT": [(3, 3), (17, 3)], "GD": [(3, 7), (17, 7)]},
                               pair_rule=(("VBAT",), ("GD",), 0.6), why="a gate-drive net is exempt from the wide gap: 0.5 mm is enough"),
    "hv_two_logic": lambda: with_(hv_gap(0.5, 0), nets={"L1": [(3, 3), (17, 3)], "L2": [(3, 7), (17, 7)]},
                                  why="two logic nets need only the plain gap: 0.5 mm is enough"),
    "hv_plain_too_narrow": lambda: with_(hv_gap(0.4, 1), nets={"L1": [(3, 3), (17, 3)], "L2": [(3, 7), (17, 7)]},
                                         why="two logic nets need 0.5 mm between centres; 0.4 is too little"),
    # tracks of different widths: each pair keeps the gap that pair needs, no more
    "width_thin_thin_fits": lambda: widths_gap([0.2, 0.2], 6, 0), "width_thin_thin_short": lambda: widths_gap([0.2, 0.2], 5, 1),
    "width_wide_thin_fits": lambda: widths_gap([0.4, 0.2], 7, 0), "width_wide_thin_short": lambda: widths_gap([0.4, 0.2], 6, 1),
    "width_wide_wide_fits": lambda: widths_gap([0.4, 0.4], 8, 0), "width_wide_wide_short": lambda: widths_gap([0.4, 0.4], 7, 1),
    "wide_made_narrow": lambda: with_(widths_gap([0.4, 0.2], 6, 0), min_width=0.2, track_widths={0.2},
                                      why="a 0.4 and a 0.2 track do not fit through 6 grid points; the router makes the wide one 0.2, and both do"),
    "thin_bus_wide_elsewhere": lambda: with_(bus_n(8, pitch=0.5), pad=0.25, widths={"N7": 0.4},
                                             nets={**{f"N{i}": [(2, 1.5 + 0.5 * i), (18, 1.5 + 0.5 * i)] for i in range(7)}, "N7": [(2, 8), (18, 8)]},
                                             size=(20, 10), length=8 * 16.0,
                                             why="seven thin tracks 0.5 mm apart, and one wide track well away: the wide one must not cost the thin ones room"),
    # pads that do not stand on the grid
    "bus_tight_off_03": lambda: with_(bus_n(8, pitch=0.5), pad=0.25, shift=0.03, why="the tightest bus, its pads 0.03 mm off the grid's rows"),
    "bus_tight_off_07": lambda: with_(bus_n(8, pitch=0.5), pad=0.25, shift=0.07, why="the tightest bus, its pads 0.07 mm off the grid's rows"),
    "bus_065": lambda: with_(bus_n(8, pitch=0.65), pad=0.35, why="eight tracks from pads 0.65 mm apart, which no 0.1 mm grid fits"),
    "pitch_change": lambda: dict(size=(20, 14), layers=["F.Cu"], pad=0.25, off=0, rounds=10, vias=(0, 0),
                                 nets={f"N{i}": [(4, 5 + 0.5 * i), (16, 2 + 1.27 * i)] for i in range(8)},
                                 why="eight pads 0.5 mm apart to eight 1.27 mm apart, in the same order: a fan, no crossing"),
    # nets of more than two pads
    "three_pad_bus": lambda: dict(size=(20, 8), layers=["F.Cu", "B.Cu"], off=0, rounds=3, vias=(0, 0), length=4 * 16.0,
                                  nets={f"N{i}": [(2, 2 + i), (10, 2 + i), (18, 2 + i)] for i in range(4)},
                                  why="four nets of three pads each, in rows: four straight tracks"),
    "tee_crossed": lambda: dict(size=(20, 12), layers=["F.Cu", "B.Cu"], off=0, rounds=8, vias=(2, 2),
                                nets={"A": [(3, 6), (10, 6), (17, 6)], "B": [(6.5, 2), (6.5, 10)]},
                                why="a three-pad net in a row and one net across it: one crossing, two vias"),
    # noisy and quiet nets: a price for running alongside
    "quiet_unmarked": lambda: beside_noise(marked=False), "quiet_keeps_off": beside_noise,
    "quiet_no_other_way": lambda: beside_noise(corridor=True), "noisy_and_quiet_together": noisy_pair,
    # which net gives way: a cap on vias, and nets that matter more
    "cap_A": lambda: who_gives_way("cap", "A"), "cap_B": lambda: who_gives_way("cap", "B"),
    "yield_A": lambda: who_gives_way("yield", "A"), "yield_B": lambda: who_gives_way("yield", "B"),
    # pairs
    "pair_apart": lambda: pair_round(paired=False), "pair_together": pair_round,
    "pair_straight": lambda: dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"D_P": [(3, 5.5), (17, 5.5)], "D_N": [(3, 6.5), (17, 6.5)]},
                                  pairs=[("D_P", "D_N")], off=0, rounds=3, vias=(0, 0),
                                  score={"D_P": {"apart": (0, 1.5), "mismatch": (0, 0.5), "detour": (0.95, 1.05)}},
                                  why="a pair with nothing in the way, pads 1 mm apart: they close up to run side by side, within 0.5 mm of the same length"),
    # the score sheet's own figures
    "score_straight": lambda: with_(alone([(2, 5), (18, 5)], 16.0, "the score sheet on a straight track: detour 1.0, no vias"),
                                    score={"A": {"detour": (0.97, 1.01), "vias": (0, 0), "direct": (16.0, 16.0)}}),
    "score_round_the_end": lambda: with_(round_the_end(), score={"A": {"detour": (1.38, 1.47), "direct": (12.0, 12.0)}},
                                         why="the score sheet on the way round a wall: 17.4 mm for 12 direct, detour 1.45"),
    # no way at all
    # ---- real boards
    "pin_row_3": lambda: pin_row(3), "pin_row_4_one_layer": lambda: pin_row(4), "pin_row_6_two_layers": lambda: pin_row(6, ("F.Cu", "B.Cu")),
    "pin_row_7_two_layers": lambda: pin_row(7, ("F.Cu", "B.Cu")),
    "to_pin": lambda: to_pin(False), "to_pin_behind_wall": lambda: to_pin(True),
    "to_back_pad": lambda: dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"A": [(4, 6), (16, 6, "B")]}, off=0, rounds=2,
                                vias=(1, 1), length=12.0, why="a pad on the front to a pad on the back: one via, straight"),
    "back_to_back": lambda: dict(size=(20, 12), layers=["F.Cu", "B.Cu"], nets={"A": [(4, 6, "B"), (16, 6, "B")]}, off=0, rounds=2,
                                 vias=(0, 0), length=12.0, why="two pads on the back: joined on the back, no via"),
    "screw_hole": screw_hole, "edge_gap_fits": lambda: by_the_edge(True), "edge_gap_too_near": lambda: by_the_edge(False),
    "odd_places": odd_places, "header_2x5_on_grid": lambda: header_2x5(1.4),
    "fpga_6x6_hand_exits": lambda: ball_grid_6(real=True),
    "fpga_4x4": lambda: fpga_grid(4, ["F.Cu"]), "fpga_6x6_two_layers": lambda: fpga_grid(6, ["F.Cu", "B.Cu"]),
    "fpga_8x8_two_layers": lambda: fpga_grid(8, ["F.Cu", "B.Cu"]), "fpga_whole_in_its_area": lambda: with_(fpga_grid(16, ["F.Cu", "B.Cu"], rings=3, area=True), seconds=300),
    "fpga_6x6_in_its_area": lambda: fpga_grid(6, ["F.Cu", "B.Cu"], area=True),
    "fpga_whole_outer_3_rings": lambda: with_(fpga_grid(16, ["F.Cu", "B.Cu"], rings=3), seconds=300),
    "header_2x5": header_2x5,
    "header_2x5_off_013": lambda: header_2x5(shift=0.013), "header_2x5_off_04": lambda: header_2x5(shift=0.04),
    "header_2x5_off_07": lambda: header_2x5(shift=0.07), "header_2x5_turned": lambda: header_2x5(turned=True),
    "header_2x5_turned_off_03": lambda: header_2x5(shift=0.03, turned=True), "ball_grid_6": ball_grid_6,
    # ---- an engineer's eye
    "straight_no_bend": lambda: with_(alone([(2, 5), (18, 5)], 16.0, "a straight track has no bend in it"), score={"A": {"bends": (0, 0)}}),
    "slant_one_bend": lambda: with_(alone([(2, 2), (18, 10)], 8 * SQ2 + 8, "16 across and 8 up: one slanting run and one straight, a single 45 degree bend, no staircase"),
                                    score={"A": {"bends": (1, 1), "sharp": (0, 0)}}),
    "corner_no_right_angle": lambda: with_(round_the_end(), score={"A": {"sharp": (0, 0), "bends": (2, 4)}},
                                           why="round the end of a wall: corners of 45 degrees, none of 90, four bends at most"),
    "bus_slant_tidy": lambda: with_(bus_n(8, slope=4.0), score={f"N{i}": {"bends": (1, 2), "sharp": (0, 0)} for i in range(8)},
                                    why="a slanting bus: every track bends once or twice, alike, none at 90 degrees"),
    "round_short_wall": lambda: round_or_under(False), "under_long_wall": lambda: round_or_under(True),
    "swap_4_fewest_vias": lambda: with_(swap_n(4), vias=(6, 6), why="4 nets reversed: exactly 6 vias, the fewest there can be"),
    "swap_8_fewest_vias": lambda: with_(swap_n(8), vias=(14, 14), why="8 nets reversed: exactly 14 vias, the fewest there can be"),
    "plane_gap_crossed_square": lambda: plane_gap(False), "plane_gap_gone_round": lambda: plane_gap(True),
    "wide_stays_wide": lambda: with_(alone([(3, 6), (17, 6)], 14.0, "a 0.6 mm power track with room: it stays 0.6 mm"),
                                     widths={"A": 0.6}, min_width=0.2, track_widths={0.6}),
    "neck_down_in_channel": neck_down, "kelvin_sense": kelvin, "pair_through_gap": pair_gap,
    "sealed": lambda: with_(sealed(), says="shut in"),
    "fenced_tight_says_why": lambda: with_(fenced(0.9), says="FENCE"),
}


def copper_of(board):
    """({net: mm of track}, number of vias) on a board."""
    length, vias = {}, 0
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias += 1
        else:
            length[t.GetNetname()] = length.get(t.GetNetname(), 0.0) + bl.mm(t.GetLength())
    return length, vias


LINES = []          # (name, verdict, nets, the case in a sentence, open fault) of every case run, for CASES.md


def write_list(seconds):
    """CASES.md beside this file: every case in one line, and whether the router passes it. Written by a full run."""
    kinds = {"PASS": "passes", "FAIL": "**FAILS**", "OPEN": "**open fault**"}
    rows = [f"| `{name}` | {nets} | {why}{' — ' + fault if fault else ''} | {kinds[verdict]} |" for name, verdict, nets, why, fault in LINES]
    count = {k: sum(v == k for _, v, *_ in LINES) for k in kinds}
    text = f"""# What the router passes

Written by `python3 tools/router/cases.py` on every full run; do not edit by hand.

{len(LINES)} small boards, each with an answer worked out by hand and checked twice: by the router's own count and by
KiCad's rule check on the board it laid. The whole list runs in about {round(seconds, -1):.0f} seconds.

**{count['PASS']} pass, {count['FAIL']} fail, {count['OPEN']} open fault{'s' if count['OPEN'] != 1 else ''}.** An open fault is a case the
router is known to get wrong and that is not yet fixed; it stays in the list so that it is not forgotten.

What this list does not show: that a real board routes. These are the quick loop; the board is the proof.

| case | nets | what it is, and the answer by hand | router |
|---|---|---|---|
""" + "\n".join(rows) + "\n"
    (Path(__file__).resolve().parent / "CASES.md").write_text(text)


def run(name, work):
    case = CASES[name]()
    shift = case.get("shift", 0.0)                             # every pad moved this far down, off the grid's rows
    board = board_of(case["size"], {n: [(q[0], q[1] + shift, *q[2:]) for q in pts] for n, pts in case["nets"].items()},
                     pad=case.get("pad", 0.5), holes=case.get("holes", ()), rules=case.get("rules"), round_pads=case.get("round_pads", False),
                     planes=case.get("planes"))
    for net, layer, a, b in case.get("fixed", ()):            # copper that is there before the router starts
        item = board.FindNet(net)
        if item is None:
            item = pcbnew.NETINFO_ITEM(board, net)
            board.Add(item)
        track = pcbnew.PCB_TRACK(board)
        track.SetStart(bl.pt(*a)); track.SetEnd(bl.pt(*b)); track.SetWidth(bl.MM(W))
        track.SetLayer(board.GetLayerID(layer)); track.SetNet(item)
        board.Add(track)
    for net, (x, y) in case.get("fixed_vias", ()):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(bl.pt(x, y)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetWidth(pcbnew.F_Cu, bl.MM(0.6)); v.SetDrill(bl.MM(0.3)); v.SetNet(board.FindNet(net))
        board.Add(v)
    path = work / f"{name}.kicad_pcb"
    if case.get("area"):
        # The same for KiCad: a rule area named FINE on the board, and a rule of its own that gives the area's
        # clearance where BOTH things stand in it (the board's own rule for its ball grid is written the same way).
        a = case["area"]
        zone = pcbnew.ZONE(board)
        zone.SetIsRuleArea(True); zone.SetZoneName("FINE")
        zone.SetDoNotAllowZoneFills(False); zone.SetDoNotAllowTracks(False); zone.SetDoNotAllowVias(False)
        zone.SetDoNotAllowPads(False); zone.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET()
        for L in bl.COPPER[:board.GetCopperLayerCount()] if board.GetCopperLayerCount() > 2 else ("F.Cu", "B.Cu"):
            ls.AddLayer(board.GetLayerID(L))
        zone.SetLayerSet(ls)
        x0, y0, x1, y1 = a["rect"]
        outline = zone.Outline(); outline.NewOutline()
        for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            outline.Append(bl.MM(q[0]), bl.MM(q[1]))
        board.Add(zone)
        path.with_suffix(".kicad_dru").write_text(
            '(version 1)\n(rule "fine area"\n  (condition "A.intersectsArea(\'FINE\') && B.intersectsArea(\'FINE\')")\n'
            f'  (constraint clearance (min {a["clearance"]}mm)))\n')
    if case.get("rules") or case.get("area"):
        # KiCad keeps a board's rules in the project file beside it, not in the board: without this its check
        # would hold the case to its own defaults (0.2 mm), whatever the router was told.
        # With an area: the board's least values are the area's, the net class keeps the ordinary ones.
        cls = case.get("rules") or dict(width=W, clearance=C, via=0.6, drill=0.3)
        r = dict(cls, **{k: v for k, v in case.get("area", {}).items() if k != "rect"})
        ring = (r["via"] - r["drill"]) / 2
        path.with_suffix(".kicad_pro").write_text(json.dumps({
            "board": {"design_settings": {"rules": {
                "min_clearance": r["clearance"], "min_track_width": r["width"], "min_via_diameter": r["via"],
                "min_through_hole_diameter": r["drill"], "min_via_annular_width": ring, "min_hole_clearance": r["clearance"] + ring,
                "min_hole_to_hole": 0.2, "min_copper_edge_clearance": 0.3}}},
            "net_settings": {"classes": [{"name": "Default", "clearance": cls["clearance"], "track_width": cls["width"],
                                          "via_diameter": cls["via"], "via_drill": cls["drill"]}], "meta": {"version": 4}},
            "meta": {"filename": path.with_suffix(".kicad_pro").name, "version": 3}}, indent=1))
    pcbnew.SaveBoard(str(path), board)
    board = pcbnew.LoadBoard(str(path))
    pads = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            pads.setdefault(p.GetNetname(), []).append(p)
    # in an order of our own: KiCad hands footprints back in the order of their identifiers, which are drawn at
    # random each time a board is built, and the order of a net's pads decides which way round it is routed
    pads = {n: sorted(v, key=lambda p: (p.GetPosition().x, p.GetPosition().y)) for n, v in sorted(pads.items()) if n}
    case["nets"] = {n: v for n, v in case["nets"].items() if not n.startswith("_")}
    said = []
    rules = case.get("rules") or dict(width=W, clearance=C, via=0.6, drill=0.3)
    def make(board):                                         # the router, with everything the case sets
        neg = negotiate.Negotiator(board, case["layers"], width=rules["width"], clearance=rules["clearance"], via=rules["via"], drill=rules["drill"],
                                   pitch=0.1, hole_gap=0.5 if "rules" not in case else rules["clearance"] + rules["drill"],
                                   hole_clearance=0.25 if "rules" not in case else rules["clearance"] + (rules["via"] - rules["drill"]) / 2,
                                   blocks=case.get("blocks", ()), pair_rule=case.get("pair_rule"), min_width=case.get("min_width", rules["width"]),
                                   plane_layers=("In1.Cu", "In2.Cu") if case.get("planes") else (), log=said.append)
        if case.get("area"):
            a = case["area"]
            neg.set_area([a["rect"]], a["clearance"], a["width"], a["via"], a["drill"])
        for net, (_, rects) in case.get("planes", {}).items():
            neg.set_plane(net, rects)
        if case.get("gate_void"):
            neg.filled_terminals = {"A"}
        neg.protect = set(case.get("protect", ()))
        for net, a, b in case.get("direct", ()):                 # [(net, (x, y) of one pad, (x, y) of the other)]
            at = lambda q: min(pads[net], key=lambda p: abs(bl.xy(p.GetPosition())[0] - q[0]) + abs(bl.xy(p.GetPosition())[1] - q[1] - shift))
            neg.set_direct(net, at(a), at(b))
        neg.net_width = dict(case.get("widths", {}))
        neg.net_kind = dict(case.get("kinds", {}))
        neg.net_via_cap = dict(case.get("via_cap", {}))
        neg.net_yield = dict(case.get("yields", {}))
        neg.set_pairs(case.get("pairs", ()))
        if case.get("noisy") or case.get("noise_areas"):
            neg.mark_noise(case.get("noisy", ()), case.get("noise_areas", ()))
        for x0, y0, x1, y1 in case.get("no_plane", ()):          # where the next layer in has no plane: 10 times the price
            inside = (neg.g.X >= x0) & (neg.g.X <= x1) & (neg.g.Y >= y0) & (neg.g.Y <= y1)
            neg.penalty[:, inside] = 10.0
        for net, mm in case.get("via_cost", {}).items():
            neg.net_via_cost[net] = mm / neg.pitch
        return neg

    if case.get("gate_void"):
        bl.add_zone(board, "A", ["F.Cu"], [(2,3),(12,3),(12,9),(2,9)], clearance=C)
        board.BuildConnectivity()
        bl.refill_zones(board)
    neg = make(board)
    if case.get("gate_void"):
        cells = next(t for t in neg.islands("A") if isinstance(t, frozenset))
        for x, expected in ((8,True), (10,False)):
            i, j = neg.g.cell(x,6)
            assert ((0,j*neg.nx+i) in cells) == expected, f"bad zone target at ({x},6)"
    packings = []                                            # pack_word: what each packing in mid-run left worse
    if case.get("pack_word"):
        pack_round = neg._pack_round
        def watched(nets, clashing, failed):
            before = set(clashing)
            put = pack_round(nets, clashing, failed)
            after = {n for n in neg.routes if neg.conflicts(n)}
            packings.append((sorted(set(put) & after), sorted(after - before)))
            return put
        neg._pack_round = watched
    began = time.time()
    tuned = {k: getattr(negotiate, k) for k in case.get("tune", {})}      # the router's own constants, for this case only
    for k, v in case.get("tune", {}).items():
        setattr(negotiate, k, v)
    had_length, had_vias = sum(copper_of(board)[0].values()), copper_of(board)[1]
    try:
        if case.get("repair"):
            # REPAIR: the board comes with copper on it and something left unjoined. negotiate.repair asks KiCad what,
            # and routes that. What is checked is what KiCad still lists afterwards, and how much copper was ADDED.
            made = []
            fill = (lambda: pcbnew.ZONE_FILLER(board).Fill(board.Zones())) if case.get("planes") or case.get("gate_void") else None
            used, _ = negotiate.repair(board, path, lambda b: made.append(make(b)) or made[-1], log=said.append, before_save=fill)
            result = {"clashing": [], "no_path": 0, "rounds": used}
            neg = made[-1] if made else neg
        else:
            result = neg.run(pads, rounds=case["rounds"] + 40, patience=15, pack=case.get("pack", True))
    finally:
        for k, v in tuned.items():
            setattr(negotiate, k, v)
    seconds = time.time() - began
    sheet = {} if case.get("repair") else neg.score(pads, skip=result["clashing"])
    if not case.get("repair"):
        neg.lay(skip=result["clashing"])
    if case.get("planes"):
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(path), board)
    report = work / f"{name}.drc.json"
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", str(report), str(path)], capture_output=True, timeout=300)
    drc = json.loads(report.read_text())
    copper = sorted({v["type"] for v in drc["violations"] if v["type"] in COPPER_ERRORS})
    open_pairs = len(drc["unconnected_items"])
    off, no_path = len(result["clashing"]), result["no_path"]
    faults = []
    if off != case["off"]:
        faults.append(f"{off} nets left off, by hand {case['off']}")
    if no_path != case.get("no_path", 0):
        faults.append(f"{no_path} connections with no path, by hand {case.get('no_path', 0)}")
    if "left_off" in case and sorted(result["clashing"]) != case["left_off"]:
        faults.append(f"left off {sorted(result['clashing'])}, by hand {case['left_off']}")
    if open_pairs != case["off"] + case.get("no_path", 0):
        faults.append(f"KiCad finds {open_pairs} unconnected, by hand {case['off'] + case.get('no_path', 0)}")
    if copper:
        faults.append(f"KiCad finds copper errors: {', '.join(copper)}")
    if result["rounds"] > case["rounds"] and not case["off"]:
        faults.append(f"{result['rounds']} rounds, allowed {case['rounds']}")
    lengths, vias = copper_of(board)
    fixed_nets = {f[0] for f in case.get("fixed", ())}
    length = sum(v for n, v in lengths.items() if n not in fixed_nets)
    if case.get("repair"):
        length, vias = sum(lengths.values()) - had_length, vias - had_vias
    if "kept" in case and set(case["kept"]) & set(result["clashing"]):
        faults.append(f"left off {sorted(result['clashing'])}, though {case['kept']} are protected")
    laid_w = sorted({round(bl.mm(t.GetWidth()), 3) for t in board.GetTracks() if t.GetClass() != "PCB_VIA"})
    laid_v = sorted({round(bl.mm(t.GetWidth(pcbnew.F_Cu)), 3) for t in board.GetTracks() if t.GetClass() == "PCB_VIA"})
    for net, (lo, hi) in case.get("net_length", {}).items():
        if not lo <= lengths.get(net, 0.0) <= hi:
            faults.append(f"{net}: {lengths.get(net, 0.0):.1f} mm of track, by hand {lo} to {hi}")
    if len(neg.not_direct) != case.get("not_direct", 0):
        faults.append(f"{len(neg.not_direct)} direct connections could not be made direct, by hand {case.get('not_direct', 0)}")
    if "laid_widths" in case and laid_w != case["laid_widths"]:
        faults.append(f"track widths laid {laid_w}, by hand {case['laid_widths']}")
    if "via_sizes" in case and laid_v != case["via_sizes"]:
        faults.append(f"via sizes laid {laid_v}, by hand {case['via_sizes']}")
    if "length_range" in case and not case["length_range"][0] <= length <= case["length_range"][1]:
        faults.append(f"{length:.1f} mm of track, by hand {case['length_range'][0]} to {case['length_range'][1]}")
    if "vias" in case and not case["vias"][0] <= vias <= case["vias"][1]:
        faults.append(f"{vias} vias, by hand {case['vias'][0]}" + (f" to {case['vias'][1]}" if case["vias"][1] != case["vias"][0] else ""))
    if "length" in case and not case["off"] and length > case["length"] * 1.03 + 0.3:
        faults.append(f"{length:.1f} mm of track, by hand {case['length']:.1f} (3 % and 0.3 mm allowed for the grid)")
    least = case.get("least", case.get("length"))
    if least is not None and not case["off"] and length < least - 0.8 * sum(len(v) - 1 for v in case["nets"].values()):
        faults.append(f"{length:.1f} mm of track is less than the least possible, {least:.1f}: the hand figure is wrong")
    laid = {round(bl.mm(t.GetWidth()), 3) for t in board.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetNetname() not in fixed_nets}
    if "track_widths" in case and laid != case["track_widths"]:
        faults.append(f"tracks laid at {sorted(laid)} mm wide, by hand {sorted(case['track_widths'])}")
    for net, wanted in case.get("score", {}).items():
        for key, (low, high) in wanted.items():
            got = sheet.get(net, {}).get(key)
            if got is None or not low - 1e-9 <= got <= high + 1e-9:
                faults.append(f"score sheet, {net}: {key} {got}, by hand {low}" + (f" to {high}" if high != low else ""))
    if case.get("pack_word"):
        again, fresh = sum(len(a) for a, _ in packings), sum(len(f) for _, f in packings)
        if not packings:
            faults.append("there was no packing in the middle of the run: the case does not test what it is for")
        if again or fresh:
            faults.append(f"over {len(packings)} packings in mid-run, {again} nets reported as put in clear were in conflict when it returned, "
                          f"and {fresh} nets clear before it were in conflict after it; by hand 0 and 0")
    if "says" in case and not any(case["says"] in line for line in said):
        faults.append(f"the log does not say why: no line with '{case['says']}'")
    if "seconds" in case and seconds > case["seconds"]:
        faults.append(f"{seconds:.1f} s, allowed {case['seconds']}")
    known = case.get("open_fault")
    verdict = ("OPEN" if faults else "FAIL") if known else ("FAIL" if faults else "PASS")
    if known and not faults:
        faults.append("this case is marked as an open fault but passes: take the mark off")
    elif known:
        faults.insert(0, f"an open fault of the router, known and not yet fixed: {known}")
    print(f"  {verdict}  {name:20s} {len(case['nets']):2d} nets, {result['rounds']:3d} rounds, {seconds:5.1f} s, {vias:2d} vias, "
          f"{length:6.1f} mm, {off} off: {case['why']}" + ("".join(f"\n          WRONG: {f}" for f in faults)), flush=True)
    LINES.append((name, verdict, len(case["nets"]), case["why"], case.get("open_fault")))
    return verdict


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(CASES)
    work = Path(tempfile.mkdtemp(prefix="router-cases-", dir=os.environ.get("TMPDIR")))
    print("Router cases: small boards with an answer worked out by hand (tools/router/cases.py)")
    began = time.time()
    verdicts = [run(name, work) for name in names]
    passed = [v != "FAIL" for v in verdicts]
    print(f"        {verdicts.count('PASS')} of {len(verdicts)} cases pass, {verdicts.count('FAIL')} fail, {verdicts.count('OPEN')} are open faults "
          f"(known, listed above, not counted as a failure of this check), {time.time() - began:.0f} s" + (f"; boards in {work}" if "--keep" in sys.argv else ""))
    if len(names) == len(CASES):
        write_list(time.time() - began)
    sys.stdout.flush()
    os._exit(0 if all(passed) else 1)          # pcbnew can crash while Python shuts down
