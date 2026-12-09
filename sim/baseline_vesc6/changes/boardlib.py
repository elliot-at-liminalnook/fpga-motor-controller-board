"""Helpers for changing a KiCad board by script, using KiCad's Python module.

Three jobs:

  1. Put a footprint on the board and give its pads their nets.
  2. Find a path for a track between two pieces of copper, keeping clear
     of everything else (a simple grid router, explained below).
  3. Refill the copper zones and save.

How the router works. The area being routed is covered with a grid of
points 0.1 mm apart on each copper layer. For every point the distance to
the nearest copper of ANY OTHER net is worked out. A track may pass through
a point only if that distance is at least clearance + half the track
width. A via (a plated hole joining layers) may sit on a point only if
there is room for it on every layer. The path is then the cheapest walk
from the start to the goal over allowed points, where length, bends and
vias all cost something (Dijkstra's algorithm with a distance estimate,
usually called A*).

What this does NOT do: it does not judge whether a route is electrically
wise (current, noise, return paths). It only keeps the stated clearance.
KiCad's own rule check (DRC) is run afterwards and is the real test.
"""
import heapq
import math
import time

import numpy as np
import pcbnew
from matplotlib.path import Path as MplPath

MM = pcbnew.FromMM
SQRT2 = math.sqrt(2)
COPPER = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]  # (dx, dy), 45 degrees apart


def mm(v):
    return pcbnew.ToMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def xy(v):
    return mm(v.x), mm(v.y)


# ---------------------------------------------------------------- copper


def copper_shapes(board):
    """Every piece of copper as (layers, net name, shape).

    Layers are named by KiCad's standard names (F.Cu, In1.Cu, ...), whatever the board calls them: some boards
    rename them ("Top", "Bottom"), and every map here is keyed by the standard names (pcbnew.LayerName).

    shape is ("seg", x1, y1, x2, y2, radius), ("circle", x, y, radius) or
    ("rect", x1, y1, x2, y2). Pads are taken as their bounding rectangle,
    which is never smaller than the real pad.
    """
    out = []
    for t in board.GetTracks():
        net = t.GetNetname()
        if t.GetClass() == "PCB_VIA":
            x, y = xy(t.GetPosition())
            out.append((set(COPPER), net, ("circle", x, y, mm(t.GetWidth(pcbnew.F_Cu)) / 2)))
        else:
            (x1, y1), (x2, y2) = xy(t.GetStart()), xy(t.GetEnd())
            out.append(({pcbnew.LayerName(t.GetLayer())}, net, ("seg", x1, y1, x2, y2, mm(t.GetWidth()) / 2)))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            box = pad.GetBoundingBox()
            rect = ("rect", mm(box.GetLeft()), mm(box.GetTop()), mm(box.GetRight()), mm(box.GetBottom()))
            if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                x, y = xy(pad.GetPosition())
                out.append((set(COPPER), pad.GetNetname(), rect))
                out.append((set(COPPER), pad.GetNetname(), ("circle", x, y, mm(pad.GetDrillSize().x) / 2 + 0.05)))
            else:
                layers = {pcbnew.LayerName(l) for l in pad.GetLayerSet().CuStack()}
                out.append((layers, pad.GetNetname(), rect))
    return out


def reserved_areas(board, free_nets=("GND",), plane_layers=()):
    """Zone outlines that new tracks and vias must stay out of.

    A zone is an area the board fills with copper of one net. The ground
    zone flows around new tracks when refilled, so it is not an obstacle.
    Every other zone is treated as reserved: on this board they carry the
    battery supply and the motor phases.
    """
    out = []
    for z in board.Zones():
        if z.GetNetname() in free_nets and not z.GetIsRuleArea():
            continue
        # A rule area that forbids neither tracks nor vias is not in the way: it only names a region for a rule of
        # its own (2026-12-09; until then the FPGA's "BGA" area was read as shut, and a block hid the fact).
        if z.GetIsRuleArea() and not z.GetDoNotAllowTracks() and not z.GetDoNotAllowVias():
            continue
        layers = ({pcbnew.LayerName(l) for l in z.GetLayerSet().Seq()} & set(COPPER)) - set(plane_layers)
        o = z.Outline()
        for i in range(o.OutlineCount()):
            line = o.Outline(i)
            pts = [xy(line.CPoint(j)) for j in range(line.PointCount())]
            if layers and len(pts) > 2:
                out.append((layers, z.GetNetname(), pts))
    return out


class Grid:
    """Distance-to-other-copper maps for one net over a window of the board."""

    def __init__(self, board, window, pitch=0.1, free_nets=("GND",), plane_layers=(), blocks=(), remember_zones=False):
        # free_nets: ground nets, whose fill flows around new copper and whose vias may pass through other zones.
        # plane_layers: layers given over to planes. A via of any net may pass through a plane.
        # blocks: rectangles (x0, y0, x1, y1) nothing may enter on any layer, such as an isolation gap.
        # remember_zones: work out the distance to each reserved zone once, on this whole grid, and keep it.
        # Smaller windows then take a piece of it (see part) instead of working it out again for every search.
        # Only safe while no zone is added or changed after the first search. Off by default, because a window's
        # own points can differ from this grid's in the last binary digit, so a remembered distance can differ
        # from a freshly worked one by about a millionth of a millionth of a millimetre.
        self.remember_zones, self.whole, self.at = remember_zones, None, (0, 0)
        self._zones, self._zone_maps = None, {}
        self.free_nets, self.plane_layers, self.blocks = tuple(free_nets), tuple(plane_layers), list(blocks)
        self.board, self.pitch = board, pitch
        self.x0, self.y0, x1, y1 = window
        self.nx = int(round((x1 - self.x0) / pitch)) + 1
        self.ny = int(round((y1 - self.y0) / pitch)) + 1
        self.xs = self.x0 + pitch * np.arange(self.nx)
        self.ys = self.y0 + pitch * np.arange(self.ny)
        self.X, self.Y = np.meshgrid(self.xs, self.ys)
        box = board.GetBoardEdgesBoundingBox()
        self.edges = (mm(box.GetLeft()), mm(box.GetTop()), mm(box.GetRight()), mm(box.GetBottom()))

    def cell(self, x, y):
        return int(round((x - self.x0) / self.pitch)), int(round((y - self.y0) / self.pitch))

    def inside(self, ix, iy):
        return 0 <= ix < self.nx and 0 <= iy < self.ny

    def part(self, i0, j0, i1, j1):
        """Columns i0 to i1 and rows j0 to j1 of this grid as a grid of its own, which uses the zone maps this
        one remembers (see remember_zones). Its points are worked out exactly as for any other small grid."""
        small = Grid(self.board, (self.x0 + i0 * self.pitch, self.y0 + j0 * self.pitch, self.x0 + i1 * self.pitch, self.y0 + j1 * self.pitch),
                     self.pitch, self.free_nets, self.plane_layers, self.blocks, remember_zones=True)
        if (small.nx, small.ny) != (i1 - i0 + 1, j1 - j0 + 1):
            raise RuntimeError("a window of the grid came out a different size from the piece it stands for")
        small.whole, small.at = self, (i0, j0)
        return small

    def _zone_distance(self, X, Y, outline):
        """Distance from every point to one zone outline, 0 inside it."""
        points = np.column_stack([X.ravel(), Y.ravel()])
        inside = MplPath(outline).contains_points(points).reshape(X.shape)
        # 4-byte numbers since 2026-11-29: one such map per copper area on the whole board, and on the channel board's
        # 180 x 150 mm grid they had grown to over 2 GB in 8-byte numbers. Distances under 9 mm need no more than float32.
        d = np.full(X.shape, 9.0, np.float32)
        for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
            vx, vy = bx - ax, by - ay
            length2 = vx * vx + vy * vy
            if not length2:
                continue
            t = np.clip(((X - ax) * vx + (Y - ay) * vy) / length2, 0, 1)
            np.minimum(d, np.hypot(X - (ax + t * vx), Y - (ay + t * vy)), out=d)
        d[inside] = 0.0
        return d

    def _remembered(self, net):
        """For remember_zones, on the whole grid: {layer: distance to the reserved zones not on `net`}.
        Worked out on first use and kept."""
        if self._zones is None:
            self._zones = [(layers, other, self._zone_distance(self.X, self.Y, outline))
                           for layers, other, outline in reserved_areas(self.board, self.free_nets, self.plane_layers)]
        # nets with no zone of their own all see the same zones, and share one set of maps
        if net in self.free_nets:       # a ground via may pass through a supply plane; nothing else may
            return {}
        key = net if any(other == net for _, other, _ in self._zones) else None
        if key not in self._zone_maps:
            maps = {}
            for layers, other, d in self._zones:
                if other == net:
                    continue
                for L in layers:
                    maps[L] = np.minimum(maps[L], d) if L in maps else d
            self._zone_maps[key] = maps
        return self._zone_maps[key]

    def distance(self, net, reach=1.2, shapes=None):
        """dist[layer][iy, ix]: distance from each grid point to copper not on `net`."""
        if self.remember_zones:
            # start from the remembered zone maps: the smallest of several distances is the same in any order
            whole = self.whole or self
            zone_maps = whole._remembered(net)
            (i0, j0), i1, j1 = self.at, self.at[0] + self.nx, self.at[1] + self.ny
            dist = {L: zone_maps[L][j0:j1, i0:i1].copy() if L in zone_maps else np.full((self.ny, self.nx), 9.0) for L in COPPER}
        else:
            dist = {L: np.full((self.ny, self.nx), 9.0) for L in COPPER}
        pads = np.zeros((self.ny, self.nx), bool)  # SMD and through-hole pads of any net: no vias on these
        for layers, other, shape in (shapes if shapes is not None else copper_shapes(self.board)):
            kind = shape[0]
            if kind == "circle":
                bx0, by0, bx1, by1 = shape[1] - shape[3], shape[2] - shape[3], shape[1] + shape[3], shape[2] + shape[3]
            elif kind == "seg":
                r = shape[5]
                bx0, bx1 = min(shape[1], shape[3]) - r, max(shape[1], shape[3]) + r
                by0, by1 = min(shape[2], shape[4]) - r, max(shape[2], shape[4]) + r
            else:
                bx0, by0, bx1, by1 = shape[1:5]
            ix0, iy0 = self.cell(bx0 - reach, by0 - reach)
            ix1, iy1 = self.cell(bx1 + reach, by1 + reach)
            ix0, iy0, ix1, iy1 = max(ix0, 0), max(iy0, 0), min(ix1, self.nx - 1), min(iy1, self.ny - 1)
            if ix0 > ix1 or iy0 > iy1:
                continue
            # One row of x and one column of y. numpy pairs every x with every y by itself ("broadcasting"),
            # which gives the same numbers as writing the whole table of points out first, only quicker.
            X, Y = self.xs[None, ix0:ix1 + 1], self.ys[iy0:iy1 + 1, None]
            if kind == "circle":
                d = np.hypot(X - shape[1], Y - shape[2]) - shape[3]
            elif kind == "seg":
                _, ax, ay, bx, by, r = shape
                vx, vy = bx - ax, by - ay
                length2 = vx * vx + vy * vy
                t = np.clip(((X - ax) * vx + (Y - ay) * vy) / length2, 0, 1) if length2 else 0.0
                d = np.hypot(X - (ax + t * vx), Y - (ay + t * vy)) - r
            else:
                dx = np.maximum(np.maximum(bx0 - X, X - bx1), 0)
                dy = np.maximum(np.maximum(by0 - Y, Y - by1), 0)
                d = np.hypot(dx, dy)
                inside = (X >= bx0) & (X <= bx1) & (Y >= by0) & (Y <= by1)
                d = np.where(inside, 0.0, d)
                pads[iy0:iy1 + 1, ix0:ix1 + 1] |= d < 0.15
            if other == net and net:
                continue
            for L in layers:
                view = dist[L][iy0:iy1 + 1, ix0:ix1 + 1]
                np.minimum(view, d, out=view)
        X, Y = self.X, self.Y
        for layers, other, outline in ([] if self.remember_zones else reserved_areas(self.board, self.free_nets, self.plane_layers)):
            if other == net or net in self.free_nets:   # a ground via may pass through a supply plane; nothing else may
                continue
            d = self._zone_distance(X, Y, outline)
            for L in layers:
                np.minimum(dist[L], d, out=dist[L])
        for bx0, by0, bx1, by1 in self.blocks:
            inside = (X >= bx0) & (X <= bx1) & (Y >= by0) & (Y <= by1)
            for L in COPPER:
                dist[L][inside] = 0.0
        ex0, ey0, ex1, ey1 = self.edges
        edge = np.minimum(np.minimum(X - ex0, ex1 - X), np.minimum(Y - ey0, ey1 - Y)) - 0.3
        for L in COPPER:
            np.minimum(dist[L], edge, out=dist[L])
        return dist, pads


# ---------------------------------------------------------------- routing


class Router:
    def __init__(self, board, window, layers=("F.Cu", "In1.Cu", "B.Cu"), width=0.25, clearance=0.2,
                 via=0.8, drill=0.4, slack=0.075, layer_cost=None, via_cost=30.0, window_margin=None, remember_copper=False,
                 hole_gap=None, **grid_options):
        # window_margin: if set, each search first looks only at the part of the board within this many mm
        # of the start and its nearest goals, which is far quicker, and falls back to the whole board.
        self.board = board
        self.window_margin = window_margin
        self.clock = {"maps": 0.0, "search": 0.0, "searches": 0, "steps": 0}    # where the time goes, for tuning
        self.greed = 1.0              # above 1, the search hurries towards the goal: quicker, routes slightly longer
        self.exact_estimate = False   # estimate the distance still to go from a map of distance-to-nearest-goal (much quicker)
        self.fast = False             # use the quicker form of the search (see _fast_walk)
        self.hole_gap = hole_gap      # if set: smallest gap, edge to edge, between a new via's hole and any pad's drilled hole
        # remember_copper: keep our own list of the board's copper and add to it as tracks are laid, instead of
        # asking KiCad for every piece again before each search. Only safe while nothing but this router adds copper.
        self._copper = copper_shapes(board) if remember_copper else None
        # With remember_copper, also remembered: where each net's vias are, and the drilled pads (which never move).
        self._vias = self._read_vias() if remember_copper else None
        self._holes = None
        self.grid = Grid(board, window, **grid_options)
        self.layers = list(layers)
        self.width, self.clearance, self.via, self.drill, self.slack = width, clearance, via, drill, slack
        # The front is crowded and its ground fill is easily cut into islands, so a
        # millimetre there costs four times a millimetre on the back.
        self.layer_cost = {"F.Cu": 4.0, "In1.Cu": 1.5, "B.Cu": 1.0, **(layer_cost or {})}
        self.via_cost = via_cost
        self.log = []

    def net(self, name):
        net = self.board.FindNet(name)
        if net is None:
            net = pcbnew.NETINFO_ITEM(self.board, name)
            self.board.Add(net)
        return net

    def _read_vias(self):
        found = {}
        for t in self.board.GetTracks():
            if t.GetClass() == "PCB_VIA":
                found.setdefault(t.GetNetname(), []).append(xy(t.GetPosition()))
        return found

    def vias_of(self, net):
        """Where `net` has vias: from our own list if we keep one (see remember_copper), else by asking KiCad."""
        if self._vias is not None:
            return self._vias.get(net, [])
        return [xy(t.GetPosition()) for t in self.board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == net]

    @staticmethod
    def _keep_away(g, mask, x, y, radius):
        """mask &= (grid point is at least `radius` from (x, y)), worked out only on the small square of points
        around (x, y) that can be nearer than that. Every other point passes anyway, so the result is the same
        as testing the whole grid."""
        i0 = max(int((x - radius - g.x0) / g.pitch) - 1, 0); i1 = min(int((x + radius - g.x0) / g.pitch) + 2, g.nx - 1)
        j0 = max(int((y - radius - g.y0) / g.pitch) - 1, 0); j1 = min(int((y + radius - g.y0) / g.pitch) + 2, g.ny - 1)
        if i0 <= i1 and j0 <= j1:
            mask[j0:j1 + 1, i0:i1 + 1] &= np.hypot(g.xs[None, i0:i1 + 1] - x, g.ys[j0:j1 + 1, None] - y) >= radius

    def anchors(self, net, skip=()):
        """Existing copper of `net` that a new track may join: {(layer, ix, iy): exact point}."""
        g, out = self.grid, {}

        def add(layer, x, y):
            ix, iy = g.cell(x, y)
            if g.inside(ix, iy) and layer in self.layers and math.hypot(g.xs[ix] - x, g.ys[iy] - y) < 0.075:
                out.setdefault((layer, ix, iy), (x, y))

        for t in self.board.GetTracks():
            if t.GetNetname() != net:
                continue
            if t.GetClass() == "PCB_VIA":
                for L in self.layers:
                    add(L, *xy(t.GetPosition()))
            else:
                (x1, y1), (x2, y2) = xy(t.GetStart()), xy(t.GetEnd())
                steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / 0.02))
                for k in range(steps + 1):
                    add(pcbnew.LayerName(t.GetLayer()), x1 + (x2 - x1) * k / steps, y1 + (y2 - y1) * k / steps)
        for fp in self.board.GetFootprints():
            for pad in fp.Pads():
                if pad.GetNetname() != net or (fp.GetReference(), pad.GetNumber()) in skip:
                    continue
                through = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
                for L in (COPPER if through else [pcbnew.LayerName(l) for l in pad.GetLayerSet().CuStack()]):
                    add(L, *xy(pad.GetPosition()))
        return out

    def pad_point(self, ref, number):
        pad = self.board.FindFootprintByReference(ref).FindPadByNumber(number)
        layer = pcbnew.LayerName(pad.GetLayerSet().CuStack()[0])
        return (layer, *xy(pad.GetPosition())), pad.GetNetname()

    def move_track(self, layer, old_start, old_end, new_points):
        """Replace one existing straight track by a new run of points. Returns its net name."""
        for t in self.board.GetTracks():
            if t.GetClass() == "PCB_VIA" or pcbnew.LayerName(t.GetLayer()) != layer:
                continue
            ends = sorted([xy(t.GetStart()), xy(t.GetEnd())])
            want = sorted([old_start, old_end])
            if all(math.hypot(a[0] - b[0], a[1] - b[1]) < 0.002 for a, b in zip(ends, want)):
                net = t.GetNetname()
                self.board.Remove(t)
                if self._copper is not None:      # our own list no longer matches the board: read it again
                    self._copper = copper_shapes(self.board)
                self.lay(net, [(layer, x, y) for x, y in new_points], label=f"moved {net} track")
                return net
        raise RuntimeError(f"no track on {layer} from {old_start} to {old_end}")

    def route(self, net, start, goals=None, layers=None, label="", width=None):
        """Lay a track on `net` from `start` (layer, x, y) to the nearest goal.

        goals: {(layer, ix, iy): exact point}. If None, any existing copper
        of the net will do. Returns the length laid, in mm.
        """
        g = self.grid
        normal_width, self.width = self.width, width or self.width
        try:
            return self._route(net, start, goals, layers, label)
        finally:
            self.width = normal_width

    def _route(self, net, start, goals, layers, label):
        g = self.grid
        layers = list(layers or self.layers)
        goals = goals if goals is not None else self.anchors(net)
        goals = {k: v for k, v in goals.items() if k[0] in layers}
        if not goals:
            raise RuntimeError(f"{label or net}: nothing to connect to")
        if self.window_margin:
            small, shifted = self._window(start, goals)
            try:
                return self._search(small, net, start, shifted, layers, label)
            except RuntimeError:
                pass                      # no way through inside the window: look further afield, once
            margin = self.window_margin
            self.window_margin = margin * 4
            try:
                small, shifted = self._window(start, goals)
                return self._search(small, net, start, shifted, layers, label)
            finally:
                self.window_margin = margin
        return self._search(g, net, start, goals, layers, label)

    def _window(self, start, goals):
        """A smaller grid around the start and the goals nearest to it, on the same lattice as the full one."""
        g, margin = self.grid, self.window_margin
        nearest = min(math.hypot(x - start[1], y - start[2]) for x, y in goals.values())
        keep = {k: v for k, v in goals.items() if math.hypot(v[0] - start[1], v[1] - start[2]) <= nearest + margin}
        xs = [start[1]] + [v[0] for v in keep.values()]
        ys = [start[2]] + [v[1] for v in keep.values()]
        i0 = max(0, int((min(xs) - margin - g.x0) / g.pitch)); i1 = min(g.nx - 1, int((max(xs) + margin - g.x0) / g.pitch) + 1)
        j0 = max(0, int((min(ys) - margin - g.y0) / g.pitch)); j1 = min(g.ny - 1, int((max(ys) + margin - g.y0) / g.pitch) + 1)
        if g.remember_zones:
            small = g.part(i0, j0, i1, j1)
        else:
            small = Grid(self.board, (g.x0 + i0 * g.pitch, g.y0 + j0 * g.pitch, g.x0 + i1 * g.pitch, g.y0 + j1 * g.pitch),
                         g.pitch, g.free_nets, g.plane_layers, g.blocks)
        return small, {(L, ix - i0, iy - j0): v for (L, ix, iy), v in keep.items() if i0 <= ix <= i1 and j0 <= iy <= j1}

    def _search(self, g, net, start, goals, layers, label):
        began = time.time()
        dist, pads = g.distance(net, shapes=self._copper)
        self.clock["maps"] += time.time() - began
        began = time.time()
        self.clock["searches"] += 1
        need = self.clearance + self.width / 2 + self.slack
        ok = {L: dist[L] >= need for L in layers}
        via_need = self.clearance + self.via / 2 + self.slack
        via_ok = ~pads & self._hole_room(g)
        for L in COPPER:
            via_ok &= dist[L] >= via_need
        # drilled holes must also keep apart from holes of the SAME net, which the maps above ignore
        own_vias = set()   # where this net already has a via: changing layer there needs no new hole
        for vx, vy in self.vias_of(net):
            self._keep_away(g, via_ok, vx, vy, self.via + self.clearance)
            own_vias.add(g.cell(vx, vy))

        sl, sx, sy = start
        six, siy = g.cell(sx, sy)
        gx = np.array([k[1] for k in goals]); gy = np.array([k[2] for k in goals])
        bx0, bx1, by0, by1 = gx.min(), gx.max(), gy.min(), gy.max()

        def estimate(ix, iy):
            dx = max(bx0 - ix, 0, ix - bx1); dy = max(by0 - iy, 0, iy - by1)
            return max(dx, dy) + (SQRT2 - 1) * min(dx, dy)

        if self.exact_estimate:
            # Straight-line distance, in grid steps, from every point to the nearest goal. Never more than the true
            # cost, so the search stays correct, and far closer to it than the box above when goals are spread out.
            from scipy import ndimage
            not_goal = np.ones((g.ny, g.nx), bool)
            not_goal[gy, gx] = False
            to_goal = ndimage.distance_transform_edt(not_goal)

            def estimate(ix, iy):     # noqa: F811
                return to_goal[iy, ix]

        if self.fast:
            points = self._fast_walk(g, layers, ok, via_ok, own_vias, goals, (sl, six, siy), to_goal if self.exact_estimate else None)
            self.clock["search"] += time.time() - began
            if points is None:
                raise RuntimeError(f"{label or net}: no path found from {start}")
            points[0] = (sl, sx, sy)
            last = points[-1]
            ex, ey = goals[(last[0], *g.cell(last[1], last[2]))]
            points[-1] = (last[0], ex, ey)
            return self.lay(net, points, label)

        first = (sl, six, siy, 8)
        best = {first: 0.0}
        came = {}
        heap = [(estimate(six, siy), 0.0, first)]
        found = None
        while heap:
            _, cost, state = heapq.heappop(heap)
            if cost > best.get(state, 1e18):
                continue
            L, ix, iy, d = state
            if (L, ix, iy) in goals:
                found = state
                break
            options = []
            for nd, (dx, dy) in enumerate(DIRS):
                if d < 8:
                    turn = min((nd - d) % 8, (d - nd) % 8)
                    if turn > 2:
                        continue
                else:
                    turn = 0
                jx, jy = ix + dx, iy + dy
                if not g.inside(jx, jy) or not (ok[L][jy, jx] or (L, jx, jy) in goals):
                    continue
                step = (SQRT2 if dx and dy else 1.0) * self.layer_cost[L]
                options.append(((L, jx, jy, nd), step + (0, 0.6, 4.0)[turn]))
            if (via_ok[iy, ix] or (ix, iy) in own_vias) and (state in came or state == first):
                for M in layers:
                    if M != L and ok[M][iy, ix]:
                        options.append(((M, ix, iy, 8), self.via_cost))
            for nxt, extra in options:
                c = cost + extra
                if c < best.get(nxt, 1e18):
                    best[nxt] = c
                    came[nxt] = state
                    heapq.heappush(heap, (c + self.greed * estimate(nxt[1], nxt[2]), c, nxt))
        self.clock["search"] += time.time() - began
        self.clock["steps"] += len(best)
        if found is None:
            raise RuntimeError(f"{label or net}: no path found from {start}")

        nodes = [found]
        while nodes[-1] in came:
            nodes.append(came[nodes[-1]])
        nodes.reverse()
        points = [(n[0], float(g.xs[n[1]]), float(g.ys[n[2]])) for n in nodes]
        points[0] = (sl, sx, sy)
        ex, ey = goals[(found[0], found[1], found[2])]
        points[-1] = (found[0], ex, ey)
        return self.lay(net, points, label)

    def _fast_walk(self, g, layers, ok, via_ok, own_vias, goals, start, to_goal):
        """The same search as above, written for speed: one state per grid point, held in flat lists.

        A point remembers only the direction of the cheapest way found into it, so the cost of a bend is judged
        from that one direction. The slow version keeps every direction apart. Routes can differ slightly.
        """
        nx, ny, nl = g.nx, g.ny, len(layers)
        size = nx * ny
        allowed = [ok[L].ravel().tolist() for L in layers]
        via_here = via_ok.ravel().tolist()
        for ix, iy in own_vias:
            if 0 <= ix < nx and 0 <= iy < ny:
                via_here[iy * nx + ix] = True
        goal = [[False] * size for _ in layers]
        for (L, ix, iy) in goals:
            goal[layers.index(L)][iy * nx + ix] = True
        ahead = to_goal.ravel().tolist() if to_goal is not None else [0.0] * size
        cost_of = [self.layer_cost[L] for L in layers]
        moves = [(dx, dy, dy * nx + dx, SQRT2 if dx and dy else 1.0) for dx, dy in DIRS]
        turn_cost = (0.0, 0.6, 4.0)
        INF = 1e18
        best = [[INF] * size for _ in layers]
        came = [[-1] * size for _ in layers]
        facing = [[8] * size for _ in layers]
        l0 = layers.index(start[0])
        c0 = start[2] * nx + start[1]
        best[l0][c0] = 0.0
        heap = [(ahead[c0], 0.0, l0, c0)]
        pop, push = heapq.heappop, heapq.heappush
        steps = 0
        end = None
        while heap:
            _, cost, l, c = pop(heap)
            if cost > best[l][c]:
                continue
            if goal[l][c]:
                end = (l, c)
                break
            steps += 1
            d = facing[l][c]
            ix = c % nx
            iy = c // nx
            row_ok, row_goal, row_best, layer_cost = allowed[l], goal[l], best[l], cost_of[l]
            for nd in range(8):
                if d < 8:
                    turn = (nd - d) % 8
                    if turn > 4:
                        turn = 8 - turn
                    if turn > 2:
                        continue
                else:
                    turn = 0
                dx, dy, delta, length = moves[nd]
                jx = ix + dx
                jy = iy + dy
                if jx < 0 or jy < 0 or jx >= nx or jy >= ny:
                    continue
                n = c + delta
                if not (row_ok[n] or row_goal[n]):
                    continue
                new = cost + length * layer_cost + turn_cost[turn]
                if new < row_best[n]:
                    row_best[n] = new
                    came[l][n] = l * size + c
                    facing[l][n] = nd
                    push(heap, (new + ahead[n], new, l, n))
            if via_here[c] and (came[l][c] >= 0 or (l == l0 and c == c0)):
                for m in range(nl):
                    if m != l and allowed[m][c]:
                        new = cost + self.via_cost
                        if new < best[m][c]:
                            best[m][c] = new
                            came[m][c] = l * size + c
                            facing[m][c] = 8
                            push(heap, (new + ahead[c], new, m, c))
        self.clock["steps"] += steps
        if end is None:
            return None
        path = []
        l, c = end
        while True:
            path.append((layers[l], float(g.xs[c % nx]), float(g.ys[c // nx])))
            back = came[l][c]
            if back < 0:
                break
            l, c = divmod(back, size)
        path.reverse()
        return path

    def lay(self, net, points, label=""):
        """Add tracks and vias along `points`, a list of (layer, x, y)."""
        netinfo = self.net(net)
        # drop points that sit on a straight line between their neighbours
        slim = [points[0]]
        for i in range(1, len(points) - 1):
            (la, ax, ay), (lb, bx, by), (lc, cx, cy) = slim[-1], points[i], points[i + 1]
            straight = la == lb == lc and abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) < 1e-6
            if not straight:
                slim.append(points[i])
        slim.append(points[-1])
        length, vias = 0.0, 0
        for (la, ax, ay), (lb, bx, by) in zip(slim, slim[1:]):
            if la != lb and not self.has_via(net, ax, ay):
                v = pcbnew.PCB_VIA(self.board)
                v.SetPosition(pt(ax, ay)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetWidth(pcbnew.F_Cu, MM(self.via)); v.SetDrill(MM(self.drill)); v.SetNet(netinfo)
                self.board.Add(v); vias += 1
                if self._copper is not None:
                    self._copper.append((set(COPPER), net, ("circle", ax, ay, self.via / 2)))
                    self._vias.setdefault(net, []).append(xy(v.GetPosition()))   # as KiCad holds it, rounded to its own units
            if math.hypot(bx - ax, by - ay) < 1e-6:
                continue
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(pt(ax, ay)); t.SetEnd(pt(bx, by)); t.SetWidth(MM(self.width))
            t.SetLayer(self.board.GetLayerID(lb)); t.SetNet(netinfo)
            self.board.Add(t)
            if self._copper is not None:
                self._copper.append(({lb}, net, ("seg", ax, ay, bx, by, self.width / 2)))
            length += math.hypot(bx - ax, by - ay)
        used = sorted({p[0] for p in slim}, key=COPPER.index)
        self.log.append((label or net, net, round(length, 2), vias, used))
        return length

    def remove_unused_vias(self, nets):
        """Remove vias on `nets` that tracks reach on fewer than two layers. Returns how many."""
        removed = 0
        for v in [t for t in self.board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() in nets]:
            vx, vy = xy(v.GetPosition())
            layers = set()
            for t in self.board.GetTracks():
                if t.GetClass() != "PCB_VIA" and t.GetNetname() == v.GetNetname():
                    if min(math.hypot(px - vx, py - vy) for px, py in (xy(t.GetStart()), xy(t.GetEnd()))) < 0.01:
                        layers.add(t.GetLayer())
            if len(layers) < 2:
                self.board.Remove(v); removed += 1
        if removed and self._copper is not None:      # our own lists no longer match the board: read them again
            self._copper, self._vias = copper_shapes(self.board), self._read_vias()
        return removed

    def via_near(self, net, x, y, reach=3.0, keep=0.9):
        """Put a via on `net` at the nearest free spot to (x, y) on the back, and join it with a straight track.

        The spot must have room for the via on every layer, lie between `keep`
        and `reach` mm away, and the straight track to it must be clear.
        Returns the spot.
        """
        g = self.grid
        dist, pads = g.distance(net, shapes=self._copper)
        room = ~pads & self._hole_room(g)
        for L in COPPER:
            room &= dist[L] >= self.clearance + self.via / 2 + self.slack
        for t in self.board.GetTracks():   # holes of the same net keep apart too
            if t.GetClass() == "PCB_VIA" and t.GetNetname() == net:
                vx, vy = xy(t.GetPosition())
                room &= np.hypot(g.X - vx, g.Y - vy) >= self.via + self.clearance
        away = np.hypot(g.X - x, g.Y - y)
        track_ok = dist["B.Cu"] >= self.clearance + self.width / 2 + self.slack
        order = np.argsort(np.where(room & (away >= keep) & (away <= reach), away, np.inf), axis=None)
        for flat in order[:400]:
            iy, ix = np.unravel_index(flat, away.shape)
            if not np.isfinite(np.where(room, away, np.inf)[iy, ix]) or away[iy, ix] > reach or away[iy, ix] < keep:
                break
            vx, vy = float(g.xs[ix]), float(g.ys[iy])
            steps = max(2, int(away[iy, ix] / 0.05))
            clear = all(track_ok[g.cell(x + (vx - x) * k / steps, y + (vy - y) * k / steps)[::-1]] for k in range(3, steps + 1))
            if clear:
                self.via_at(net, vx, vy)
                self.lay(net, [("B.Cu", x, y), ("B.Cu", vx, vy)], label=f"{net} via near ({x:.1f}, {y:.1f})")
                return vx, vy
        raise RuntimeError(f"no room for a {net} via within {reach} mm of ({x}, {y})")

    def vias_near(self, net, points, reach=3.0, keep=0.9, track=True):
        """Like via_near for many points on one net, working the distance map out once. Returns the points that got no via."""
        g = self.grid
        dist, pads = g.distance(net, shapes=self._copper)
        room = ~pads & self._hole_room(g)
        for L in COPPER:
            room &= dist[L] >= self.clearance + self.via / 2 + self.slack
        for vx, vy in self.vias_of(net):
            self._keep_away(g, room, vx, vy, self.via + self.clearance)
        track_ok = dist["F.Cu"] >= self.clearance + self.width / 2 + self.slack
        failed = []
        # score: for the point in hand, the distance to each spot a via could take, infinite everywhere else.
        # Only the square within `reach` of the point can hold anything finite, so only that square is worked
        # out, and it is wiped again afterwards. The numbers are the same as working out the whole board.
        score = np.full((g.ny, g.nx), np.inf)
        for x, y in points:
            i0 = max(int((x - reach - g.x0) / g.pitch) - 1, 0); i1 = min(int((x + reach - g.x0) / g.pitch) + 2, g.nx - 1)
            j0 = max(int((y - reach - g.y0) / g.pitch) - 1, 0); j1 = min(int((y + reach - g.y0) / g.pitch) + 2, g.ny - 1)
            here = (slice(j0, j1 + 1), slice(i0, i1 + 1))
            if i0 <= i1 and j0 <= j1:
                away = np.hypot(g.X[here] - x, g.Y[here] - y)
                score[here] = np.where(room[here] & (away >= keep) & (away <= reach), away, np.inf)
            placed = False
            candidates = np.argsort(score, axis=None)[:int(np.isfinite(score[here]).sum())]
            for flat in candidates[::3]:
                iy, ix = np.unravel_index(flat, score.shape)
                if not np.isfinite(score[iy, ix]):
                    break
                vx, vy = float(g.xs[ix]), float(g.ys[iy])
                steps = max(2, int(score[iy, ix] / 0.05))
                cells = [g.cell(x + (vx - x) * k / steps, y + (vy - y) * k / steps) for k in range(0, steps + 1)]
                if not track or all(g.inside(cx, cy) and track_ok[cy, cx] for cx, cy in cells):
                    self.via_at(net, vx, vy)
                    if track:
                        self.lay(net, [("F.Cu", x, y), ("F.Cu", vx, vy)], label=f"{net} to its plane")
                    self._keep_away(g, room, vx, vy, self.via + self.clearance)
                    placed = True
                    break
            score[here] = np.inf
            if not placed:
                failed.append((x, y))
        return failed

    def line_is_clear(self, net, layer, a, b, width=None):
        """Could a straight track on `net` run from a to b on `layer` without coming too close to other copper?"""
        dist, _ = self.grid.distance(net, shapes=self._copper)
        need = self.clearance + (width or self.width) / 2 + self.slack
        steps = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05))
        for k in range(steps + 1):
            ix, iy = self.grid.cell(a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps)
            if not self.grid.inside(ix, iy) or dist[layer][iy, ix] < need:
                return False
        return True

    def _hole_room(self, g):
        """Where a new via's hole keeps `hole_gap` from every drilled pad, whatever its net."""
        room = np.ones((g.ny, g.nx), bool)
        if self.hole_gap:
            holes = self._holes
            if holes is None:
                # a slot (an oval hole) counts as a circle of its long size (its x size alone until 2026-11-28)
                holes = [(*xy(pad.GetPosition()), max(mm(pad.GetDrillSize().x), mm(pad.GetDrillSize().y)))
                         for fp in self.board.GetFootprints() for pad in fp.Pads() if pad.GetDrillSize().x > 0]
                if self._copper is not None:
                    self._holes = holes
            for px, py, hole in holes:
                self._keep_away(g, room, px, py, hole / 2 + self.drill / 2 + self.hole_gap + 0.02)
        return room

    def has_via(self, net, x, y):
        if self._vias is not None:
            return any(math.hypot(vx - x, vy - y) < 0.075 for vx, vy in self._vias.get(net, []))
        return any(t.GetClass() == "PCB_VIA" and t.GetNetname() == net and math.hypot(*(a - b for a, b in zip(xy(t.GetPosition()), (x, y)))) < 0.075
                   for t in self.board.GetTracks())

    def via_at(self, net, x, y, via=None, drill=None):
        v = pcbnew.PCB_VIA(self.board)
        v.SetPosition(pt(x, y)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetWidth(pcbnew.F_Cu, MM(via or self.via)); v.SetDrill(MM(drill or self.drill)); v.SetNet(self.net(net))
        self.board.Add(v)
        if self._copper is not None:
            self._copper.append((set(COPPER), net, ("circle", x, y, (via or self.via) / 2)))
            self._vias.setdefault(net, []).append(xy(v.GetPosition()))


# ---------------------------------------------------------------- footprints


def add_footprint(board, library, name, ref, value, x, y, angle=0, back=False, nets=None, path="",
                  sheet_name="", sheet_file="", fields=None, library_dir="/usr/share/kicad/footprints", loader=None):
    """Load a footprint from KiCad's library, place it and name its pads' nets."""
    fp = (loader or pcbnew.FootprintLoad)(f"{library_dir}/{library}.pretty", name)
    if fp is None:
        raise RuntimeError(f"footprint {library}:{name} not found")
    fp.SetFPID(pcbnew.LIB_ID(library, name))
    fp.SetReference(ref); fp.SetValue(value)
    board.Add(fp)
    fp.SetPosition(pt(x, y))
    if back:
        fp.Flip(pt(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(angle)
    if path:
        fp.SetPath(pcbnew.KIID_PATH(path))
    fp.SetSheetname(sheet_name); fp.SetSheetfile(sheet_file)
    for key, text in (fields or {}).items():
        if fp.HasField(key):
            fp.GetField(key).SetText(text)      # GetFieldByName until KiCad 10
        else:
            field = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, key)
            field.SetText(text); field.SetVisible(False); field.SetLayer(pcbnew.F_Fab)
            fp.Add(field)
    for pad in fp.Pads():
        want = (nets or {}).get(pad.GetNumber())
        if want:
            net = board.FindNet(want)
            if net is None:
                net = pcbnew.NETINFO_ITEM(board, want)
                board.Add(net)
            pad.SetNet(net)
    return fp


def refill_zones(board):
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())


def add_zone(board, net, layers, corners, priority=0, solid=True, clearance=None):
    """A filled copper area on `net`. corners: [(x, y), ...] in mm. solid: join pads without thermal spokes."""
    zone = pcbnew.ZONE(board)
    layer_set = pcbnew.LSET()
    for layer in layers:
        layer_set.AddLayer(board.GetLayerID(layer))
    zone.SetLayerSet(layer_set)
    found = board.FindNet(net)
    if found is None:
        found = pcbnew.NETINFO_ITEM(board, net)
        board.Add(found)
    zone.SetNet(found)
    outline = zone.Outline()
    outline.NewOutline()
    for x, y in corners:
        outline.Append(MM(x), MM(y))
    zone.SetAssignedPriority(priority)
    zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    zone.SetMinThickness(MM(0.2))
    zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if clearance is not None:
        zone.SetLocalClearance(MM(clearance))
    board.Add(zone)
    return zone


def rectangle(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
