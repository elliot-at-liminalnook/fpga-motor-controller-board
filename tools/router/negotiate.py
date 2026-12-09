"""A router that negotiates: every net may at first cross another's space, at a price, and the prices rise
until no two nets share space. The method is PathFinder's (McMurchie and Ebeling, 1995), as summarised in
arXiv:2407.00009, section 2.3: the cost of a grid cell is (base + history) x present, where "present" grows with
how many other nets use the cell now and "history" grows every round the cell was fought over.

Why: boardlib.Router lays one net at a time and never moves a track once laid, so a net routed early can wall
off one routed later (docs/research/routing-and-placement.md, section 1). Here every net is torn up and laid
again, round after round, until the board is free of conflicts or the rounds run out.

How spacing is kept on a grid:
  - Fixed copper (pads, kept zones, tracks already on the board, the board's edge) is a hard obstacle, from
    boardlib.Grid's distance maps, kept per clearance class so that a net with a larger clearance (a "POWER"
    class, say) keeps it.
  - Each laid net marks a "halo" round its centre line: another net's centre line may not enter it. Halos are
    counted cell by cell ("occupancy"); a search pays more to enter a cell the more other nets claim it.
  - A pad's centre is rarely on a grid point. Where no grid point inside a pad leaves room for a track (fine-pitch
    chips), the track leaves by a "stub": a straight piece from the pad's exact centre out to the first grid
    point that has room, checked against the real shapes rather than the grid.

Not covered: one track width for every net (the board's default; a wider class width is not used); blind or
buried vias; pads taken as their bounding rectangle (boardlib.copper_shapes), which blocks a little more than a
round or turned pad; any electrical rule beyond spacing (current, length, impedance).
"""
import fnmatch
import heapq
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim" / "baseline_vesc6" / "changes"))
import boardlib as bl  # noqa: E402
import pcbnew  # noqa: E402

DIRS = bl.DIRS
SQRT2 = math.sqrt(2)
TURN = (0.0, 0.3, 2.0)          # extra cost for a 0, 45 or 90 degree bend


def _load_c():
    """astar.c compiled to astar.so beside it (rebuilt when the source is newer), or None to use the Python search."""
    import ctypes
    import subprocess
    here = Path(__file__).resolve().parent
    src, lib = here / "astar.c", here / "_build" / "astar.so"
    try:
        if not lib.exists() or lib.stat().st_mtime < src.stat().st_mtime:
            lib.parent.mkdir(exist_ok=True)
            # built under a name of its own, then renamed into place in one step: several processes may start at once,
            # and one must never load a library another is half-way through writing
            import os
            part = lib.with_name(f"astar.{os.getpid()}.so")
            subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(part), str(src), "-lm"], check=True, capture_output=True)
            os.replace(part, lib)
        f = ctypes.CDLL(str(lib)).astar
    except (OSError, subprocess.CalledProcessError):
        return None
    f.restype = ctypes.c_int
    f.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int] + [ctypes.c_void_p] * 6 + [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
    return f


FAST = _load_c()
TURN_C = np.array(TURN, dtype=np.float64)


def disk(radius_cells):
    r = int(math.ceil(radius_cells))
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= radius_cells * radius_cells


class Route:
    """One net's copper as laid by the negotiator."""

    def __init__(self):
        self.cells = {}        # layer index -> set of flat cells on the centre line (stubs included)
        self.vias = set()      # flat cells
        self.paths = []        # lists of (layer index, flat cell), one per connection
        self.halo = None       # its halos, worked out once: [(grid name, layer, y0, x0, mask)]


# The ceiling on "present", the price of sharing a cell with another net (2026-12-06). It grows by a fixed factor each
# round; left alone it passed 1e18 after 90 rounds. A path's cost is kept as a 64-bit number, good to 16 digits, so
# beside one shared cell at 1e18 every unshared cell counted as nothing: all detours cost "the same", the search
# flooded the whole board to choose among them, and a run was killed for memory. At 1e8 one shared cell still costs
# more than any path across the board, and the difference between two detours is kept.
PRESENT_MAX = 1e8

# How many bytes of packed maps of fixed copper a router keeps (see Negotiator.fixed_maps). Our board's maps are 1 MB
# a net packed, so 600 MB holds every net several times over.
PACKED_BUDGET = 600e6


class Negotiator:
    def __init__(self, board, layers, width=0.25, clearance=0.2, via=0.6, drill=0.3, pitch=0.1, via_cost=10.0,
                 layer_cost=None, free_nets=(), plane_layers=(), blocks=(), slack=0.03, margin=4.0, edge_clearance=0.3,
                 net_clearance=None, hole_clearance=0.25, hole_gap=0.0, min_width=None, log=None, pair_rule=None):
        self.board, self.layers = board, list(layers)
        self.width, self.clearance, self.via, self.drill, self.pitch, self.slack = width, clearance, via, drill, pitch, slack
        # A net that cannot be routed at the normal width is tried again, whole, at min_width: designers "neck down"
        # between the pins of fine-pitch chips the same way. net_width holds the nets that were.
        self.min_width = min_width if min_width is not None else width
        self.net_width = {}
        self.via_cost, self.margin, self.edge_clearance = via_cost, margin, edge_clearance
        self.net_clearance = dict(net_clearance or {})
        # pair_rule = (patterns of "high" nets, patterns of exempt nets, gap): copper of a high net and copper of any
        # net that is neither high nor exempt keep `gap` apart. Between any other two nets the usual clearance holds.
        # (A board's battery-voltage nets against its logic signals: a wider gap than the board needs elsewhere.)
        self.pair_rule = pair_rule
        self.layer_cost = [1.0 if layer_cost is None else layer_cost.get(L, 1.0) for L in self.layers]
        self.hole_clearance = hole_clearance
        self.hole_gap = hole_gap          # bare board between a new via's hole and any other drilled hole, edge to edge
        # The grid covers the board's outline and every pad: a connector may hang over the edge.
        box = board.GetBoardEdgesBoundingBox()
        x0, y0, x1, y1 = bl.mm(box.GetLeft()), bl.mm(box.GetTop()), bl.mm(box.GetRight()), bl.mm(box.GetBottom())
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                b = pad.GetBoundingBox()
                x0, y0 = min(x0, bl.mm(b.GetLeft()) - 0.5), min(y0, bl.mm(b.GetTop()) - 0.5)
                x1, y1 = max(x1, bl.mm(b.GetRight()) + 0.5), max(y1, bl.mm(b.GetBottom()) + 0.5)
        self.g = bl.Grid(board, (x0, y0, x1, y1), pitch, free_nets=free_nets, plane_layers=plane_layers, blocks=blocks,
                         remember_zones=True)     # copper areas never change during a run: work their distances out once
        self.nx, self.ny = self.g.nx, self.g.ny
        self.shapes = self._fixed_shapes(board)      # (layers, net, shape, kind, value)
        self.groups = {}
        for layers, net, shape, kind, value in self.shapes:
            self.groups.setdefault((kind, value), []).append((layers, net, shape))
        self._edge_map(board)
        nl = len(self.layers)
        self.history = np.zeros((nl, self.ny, self.nx), np.float32)
        # Extra cost per cell, layer by layer, that the caller may set (multiplies the step's price): for instance
        # where the layer underneath has no plane, so a track crosses a gap in a plane rather than running along it.
        self.penalty = np.ones((nl, self.ny, self.nx), np.float32)
        self.occ_track = np.zeros((nl, self.ny, self.nx), np.int16)   # halos a new TRACK cell must stay out of
        self.occ_via = np.zeros((nl, self.ny, self.nx), np.int16)     # halos a new VIA must stay out of
        self.routes, self.stubs, self.fixed, self._others, self._terms = {}, {}, {}, {}, {}
        self._dead = set()          # connections found to have no path at all (see route_net)
        self._packed = {}           # every net's maps of fixed copper, one bit a grid point (see fixed_maps)
        self.log = log or (lambda *a: None)
        # where the time goes, in seconds: fixed = the maps of fixed copper; search = the grid search itself;
        # halo = marking and unmarking a net's space; conflicts = looking for nets that share space; route = route_net
        # as a whole (it contains fixed and search)
        self.clock = {"fixed": 0.0, "search": 0.0, "searches": 0, "halo": 0.0, "conflicts": 0.0, "route": 0.0,
                      "unpack": 0.0, "maps made": 0}

    def _fixed_shapes(self, board):
        """Everything a new track must keep away from, each with the rule that sets how far:
          kind "net", value c: copper of another net, kept max(c, this net's clearance) away. c is the pad's own
                               clearance (its net class, or a value set on the pad itself);
          kind "abs", value g: kept exactly g away, whatever the net: a pad's solder-mask opening (a track inside
                               another net's opening is bared next to it; KiCad calls that a mask bridge), and
                               drilled holes (the board's hole clearance)."""
        out = []
        for layers, net, shape in bl.copper_shapes(board):
            if shape[0] == "seg":                                    # tracks already on the board
                out.append((layers, net, shape, self.kind_of(net), self.cl(net) if self.pair_rule is None else self.clearance))
        for t in board.GetTracks():                                  # vias already on the board
            if t.GetClass() == "PCB_VIA":
                x, y = bl.xy(t.GetPosition())
                out.append((set(bl.COPPER), t.GetNetname(), ("circle", x, y, bl.mm(t.GetWidth(pcbnew.F_Cu)) / 2), self.kind_of(t.GetNetname()),
                            self.cl(t.GetNetname()) if self.pair_rule is None else self.clearance))
                out.append((set(bl.COPPER), t.GetNetname(), ("circle", x, y, bl.mm(t.GetDrill()) / 2), "hole", self.hole_clearance))
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                box = pad.GetBoundingBox()
                rect = ("rect", bl.mm(box.GetLeft()), bl.mm(box.GetTop()), bl.mm(box.GetRight()), bl.mm(box.GetBottom()))
                exact = self._pad_shape(pad, rect)
                layers = {pcbnew.LayerName(L) for L in pad.GetLayerSet().CuStack()}
                if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                    layers = set(bl.COPPER)
                net = pad.GetNetname()
                if layers and pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                    own = bl.mm(pad.GetOwnClearance(pad.GetPrincipalLayer()))
                    out.append((layers, net, exact(0.0), self.kind_of(net), max(own, self.clearance)))
                if pad.GetDrillSize().x > 0:
                    x, y = bl.xy(pad.GetPosition())
                    # A slot (an oval hole, as under a USB-C socket's shell) is taken as a circle of its LONG size: more room
                    # than it needs across, never less along. Its short size was used until 2026-11-28, and a via landed
                    # 0.15 mm from a slot's end by check.py's measure, which takes the long size too.
                    hole = max(bl.mm(pad.GetDrillSize().x), bl.mm(pad.GetDrillSize().y))
                    out.append((set(bl.COPPER), net, ("circle", x, y, hole / 2), "hole", self.hole_clearance))
                for side, L in ((pcbnew.F_Mask, "F.Cu"), (pcbnew.B_Mask, "B.Cu")):
                    if pad.IsOnLayer(side):                          # an opening bares the copper under it, pad or not
                        grow = max(bl.mm(pad.GetSolderMaskExpansion(side)), 0.0)
                        out.append(({L}, net, exact(grow), "abs", 0.01))
            for item in fp.GraphicalItems():                          # copper drawn in a footprint: logos, text, shapes
                if pcbnew.IsCopperLayer(item.GetLayer()):
                    b = item.GetBoundingBox()
                    out.append(({pcbnew.LayerName(item.GetLayer())}, "", ("rect", bl.mm(b.GetLeft()), bl.mm(b.GetTop()), bl.mm(b.GetRight()), bl.mm(b.GetBottom())), "net", self.clearance))
        for item in board.GetDrawings():                              # copper text and shapes on the board itself
            if pcbnew.IsCopperLayer(item.GetLayer()):
                b = item.GetBoundingBox()
                out.append(({pcbnew.LayerName(item.GetLayer())}, "", ("rect", bl.mm(b.GetLeft()), bl.mm(b.GetTop()), bl.mm(b.GetRight()), bl.mm(b.GetBottom())), "net", self.clearance))
        return out

    @staticmethod
    def _pad_shape(pad, rect):
        """A function giving the pad's outline grown by `grow` mm, as exactly as boardlib.Grid can draw it: a round
        pad as a circle, an oval as a line with round ends, anything else as its bounding rectangle (never smaller
        than the pad). The rectangle alone made a 10 mm round pad's corners swallow a small pad beside it."""
        # the copper's own centre: a pad's copper can be offset from its position (the drill), as on the ESP-12E
        # module, by 0.7 mm; drawn round the position, the router's pad was 0.7 mm off (2026-11-27)
        x, y = bl.xy(pad.ShapePos(pad.GetPrincipalLayer()))
        sx, sy = bl.mm(pad.GetSize().x), bl.mm(pad.GetSize().y)
        shape = pad.GetShape()
        if shape == pcbnew.PAD_SHAPE_CIRCLE:
            return lambda grow: ("circle", x, y, sx / 2 + grow)
        if shape == pcbnew.PAD_SHAPE_OVAL and abs(sx - sy) > 1e-6:
            a = math.radians(pad.GetOrientationDegrees())
            r, half = min(sx, sy) / 2, (max(sx, sy) - min(sx, sy)) / 2
            ux, uy = (math.cos(a), -math.sin(a)) if sx > sy else (math.sin(a), math.cos(a))
            return lambda grow: ("seg", x - ux * half, y - uy * half, x + ux * half, y + uy * half, r + grow)
        return lambda grow: ("rect", rect[1] - grow, rect[2] - grow, rect[3] + grow, rect[4] + grow)

    def side(self, net):
        """'high', 'exempt' or 'other' under pair_rule; 'other' for every net when there is no such rule."""
        if self.pair_rule is None:
            return "other"
        high, exempt, _ = self.pair_rule
        if any(fnmatch.fnmatchcase(net, p) for p in high):
            return "high"
        return "exempt" if (not net or any(fnmatch.fnmatchcase(net, p) for p in exempt)) else "other"

    def gap(self, net, kind, value):
        if kind == "net":                               # under pair_rule: exempt copper (ground and the like), the plain clearance
            return max(self.cl(net) if self.pair_rule is None else self.clearance, value)
        if kind in ("net-high", "net-other"):          # fixed copper of a high net, or of an ordinary one, under pair_rule
            mine = self.side(net)
            apart = (kind == "net-high" and mine == "other") or (kind == "net-other" and mine == "high")
            return max(self.pair_rule[2], value) if apart else max(self.clearance, value)
        return value                                    # "abs" and "hole": the value itself

    def kind_of(self, net):
        """The kind a piece of fixed copper on `net` is filed under."""
        return {"high": "net-high", "other": "net-other", "exempt": "net"}[self.side(net)] if self.pair_rule else "net"

    def cl(self, net):
        return max(self.net_clearance.get(net, self.clearance), self.clearance)

    def w(self, net):
        return self.net_width.get(net, self.width)

    def radii(self, net):
        """Halo radii in cells, centre to centre: (track to track, track to via, via to via). The other net is taken
        to be as wide as the widest track on the board, so two wide nets keep apart too (with the normal width
        assumed, two 0.4 mm nets came 0.034 mm too close, 2026-11-27)."""
        c, w, v, s, p = self.cl(net), self.w(net), self.via, self.slack, self.pitch
        widest = max([self.width] + list(self.net_width.values()))
        return (w / 2 + widest / 2 + c + s) / p, (w / 2 + c + v / 2 + s) / p, (v + c + s) / p

    def _edge_map(self, board):
        """Distance from every grid point to the board's outline (Edge.Cuts), 0 outside it. boardlib.Grid knows only
        the outline's bounding box, which would let copper run off a round or notched board."""
        from matplotlib.path import Path as MplPath
        outline = pcbnew.SHAPE_POLY_SET()
        board.GetBoardPolygonOutlines(outline)
        pts = np.column_stack([self.g.X.ravel(), self.g.Y.ravel()])
        inside = np.zeros(len(pts), bool)
        for i in range(outline.OutlineCount()):
            chain = outline.Outline(i)
            inside |= MplPath([bl.xy(chain.CPoint(j)) for j in range(chain.PointCount())]).contains_points(pts)
            for h in range(outline.HoleCount(i)):
                hole = outline.Hole(i, h)
                inside &= ~MplPath([bl.xy(hole.CPoint(j)) for j in range(hole.PointCount())]).contains_points(pts)
        self.to_edge = ndimage.distance_transform_edt(inside.reshape(self.ny, self.nx)) * self.pitch

    # ---------------------------------------------------------------- fixed obstacles
    def fixed_maps(self, net):
        key = (net, self.w(net))
        if key in self.fixed:
            return self.fixed[key]
        # Worked out before, and put away one bit a grid point (2026-12-09): unpack it. Fixed copper does not change
        # while a router lives, so a net's maps are the same every round. They were being worked out again every
        # round all the same, because only a few nets' maps fit in the 150 MB below, and that was 99 % of a run's
        # time: 163 of 164 seconds of our board's first pass, against 1 second of searching.
        if key in self._packed:
            began = time.time()
            pt, pv, shape = self._packed[key]
            ok_t = np.unpackbits(pt, count=shape[0] * shape[1] * shape[2]).reshape(shape).view(bool)
            ok_v = np.unpackbits(pv, count=shape[1] * shape[2]).reshape(shape[1:]).view(bool)
            self._keep(key, ok_t, ok_v)
            self.clock["unpack"] += time.time() - began
            return ok_t, ok_v
        began = time.time()
        c, w, s = self.cl(net), self.w(net), self.slack
        nl = len(self.layers)
        ok_t = np.ones((nl, self.ny, self.nx), bool)
        ok_v = np.ones((self.ny, self.nx), bool)
        for (kind, value), group in self.groups.items():
            gap = self.gap(net, kind, value)
            # how far round each shape the distance must be known: beyond it the map reads "far" (boardlib.Grid)
            reach = max(gap, self.hole_gap) + max(w, self.via) / 2 + s + 2 * self.pitch
            dist, pads = self.g.distance(net, reach=reach, shapes=group)
            for k, L in enumerate(self.layers):
                ok_t[k] &= dist[L] >= gap + w / 2 + s
            ok_v &= ~pads
            # a hole, of any net, keeps a new via's copper its hole clearance away and its hole hole_gap away
            via_need = max(gap + self.via / 2, self.hole_gap + self.drill / 2) if kind == "hole" else gap + self.via / 2
            for L in bl.COPPER:
                ok_v &= dist[L] >= via_need + s
        ok_t &= (self.to_edge >= self.edge_clearance + w / 2 + s + self.pitch)[None]
        ok_v &= self.to_edge >= self.edge_clearance + self.via / 2 + s + self.pitch
        self._keep(key, ok_t, ok_v)
        # ... and every net's maps packed, an eighth of the size, up to PACKED_BUDGET in all. Past that the oldest go,
        # and are worked out again if asked for.
        packed = (np.packbits(ok_t), np.packbits(ok_v), ok_t.shape)
        size = packed[0].nbytes + packed[1].nbytes
        while self._packed and (len(self._packed) + 1) * size > PACKED_BUDGET:
            self._packed.pop(next(iter(self._packed)))
        self._packed[key] = packed
        self.clock["fixed"] += time.time() - began
        self.clock["maps made"] += 1
        return ok_t, ok_v

    def _keep(self, key, ok_t, ok_v):
        """Keep the maps of a few nets ready to use, about 150 MB in all: on a large board on the fine grid one net's
        maps are tens of megabytes, and keeping 40 of them ran a test out of memory (2026-11-27)."""
        per_net = ok_t.nbytes + ok_v.nbytes
        while self.fixed and (len(self.fixed) + 1) * per_net > 150e6:
            self.fixed.pop(next(iter(self.fixed)))
        self.fixed[key] = (ok_t, ok_v)

    def others(self, net):
        """Fixed copper not on `net`, as arrays for exact distance tests: rects and circles, with layers and gap."""
        if net not in self._others:
            rects, circles, segs = [], [], []
            for layers, other, shape, kind, value in self.shapes:
                if other == net and net:
                    continue
                mask = sum(1 << k for k, L in enumerate(self.layers) if L in layers)
                if not mask:
                    continue
                gap = self.gap(net, kind, value)
                if shape[0] == "rect":
                    rects.append((*shape[1:5], mask, gap))
                elif shape[0] == "circle":
                    circles.append((shape[1], shape[2], shape[3], mask, gap))
                else:                                                # a track or an oval pad: a line with round ends
                    segs.append((*shape[1:6], mask, gap))
            self._others[net] = (np.array(rects).reshape(-1, 6), np.array(circles).reshape(-1, 5), np.array(segs).reshape(-1, 7))
        return self._others[net]

    def segment_clear(self, net, k, a, b):
        """True if a track of this router's width from a to b, on layer k, keeps its clearance to all fixed copper
        and to the board's edge. Checked at points 0.02 mm apart along it."""
        rects, circles, segs = self.others(net)
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.02) + 1)
        t = np.linspace(0, 1, n)
        px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        half = self.w(net) / 2
        if len(rects):
            r = rects[(rects[:, 4].astype(int) >> k) & 1 == 1]
            if len(r):
                dx = np.maximum(np.maximum(r[None, :, 0] - px[:, None], px[:, None] - r[None, :, 2]), 0)
                dy = np.maximum(np.maximum(r[None, :, 1] - py[:, None], py[:, None] - r[None, :, 3]), 0)
                if (np.hypot(dx, dy) < r[None, :, 5] + half).any():
                    return False
        if len(circles):
            c = circles[(circles[:, 3].astype(int) >> k) & 1 == 1]
            if len(c) and (np.hypot(px[:, None] - c[None, :, 0], py[:, None] - c[None, :, 1]) - c[None, :, 2] < c[None, :, 4] + half).any():
                return False
        if len(segs):
            g = segs[(segs[:, 5].astype(int) >> k) & 1 == 1]
            if len(g):
                vx, vy = g[None, :, 2] - g[None, :, 0], g[None, :, 3] - g[None, :, 1]
                L2 = np.maximum(vx * vx + vy * vy, 1e-12)
                t = np.clip(((px[:, None] - g[None, :, 0]) * vx + (py[:, None] - g[None, :, 1]) * vy) / L2, 0, 1)
                d = np.hypot(px[:, None] - g[None, :, 0] - t * vx, py[:, None] - g[None, :, 1] - t * vy) - g[None, :, 4]
                if (d < g[None, :, 6] + half).any():
                    return False
        ix = np.clip(np.round((px - self.g.x0) / self.pitch).astype(int), 0, self.nx - 1)
        iy = np.clip(np.round((py - self.g.y0) / self.pitch).astype(int), 0, self.ny - 1)
        # the map is measured between grid points, so it can read up to a step long: ask a step more
        return bool((self.to_edge[iy, ix] >= self.edge_clearance + half + self.pitch).all())

    # ---------------------------------------------------------------- terminals
    def terminals(self, net, pad):
        """{(layer, cell)} where a track may start or end on this pad: grid points inside it with room for a track,
        and the outer ends of escape stubs (recorded in self.stubs)."""
        ok_t, _ = self.fixed_maps(net)
        names = {pcbnew.LayerName(L) for L in pad.GetLayerSet().CuStack()}
        through = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
        ks = [k for k, L in enumerate(self.layers) if through or L in names]
        box = pad.GetBoundingBox()
        x0, y0, x1, y1 = bl.mm(box.GetLeft()), bl.mm(box.GetTop()), bl.mm(box.GetRight()), bl.mm(box.GetBottom())
        i0, j0 = self.g.cell(x0, y0)
        i1, j1 = self.g.cell(x1, y1)
        inside = [j * self.nx + i for j in range(max(j0, 0), min(j1, self.ny - 1) + 1) for i in range(max(i0, 0), min(i1, self.nx - 1) + 1)
                  if pad.HitTest(bl.pt(float(self.g.xs[i]), float(self.g.ys[j])))]
        out = {(k, c) for k in ks for c in inside if ok_t[k].ravel()[c]}
        cx, cy = bl.xy(pad.GetPosition())
        stubs = self.stubs.setdefault(net, {})
        for k in ks:
            for dx, dy in DIRS:
                ux, uy = (dx, dy) if not (dx and dy) else (dx / SQRT2, dy / SQRT2)
                for s in np.arange(0.0, 3.0, self.pitch / 2):
                    p = (float(cx + ux * s), float(cy + uy * s))
                    if not self.segment_clear(net, k, (cx, cy), p):
                        break                                         # this way out is shut
                    i, j = self.g.cell(*p)
                    if not self.g.inside(i, j):
                        break
                    q = (float(self.g.xs[i]), float(self.g.ys[j]))
                    if ok_t[k][j, i] and self.segment_clear(net, k, p, q):
                        cell = j * self.nx + i
                        if (k, cell) not in out:
                            out.add((k, cell))
                            stubs[(k, cell)] = [(k, cx, cy), (k, *p), (k, *q)]
                        break
        if not out:                                                   # nothing has room: the centre, and hope
            i, j = self.g.cell(cx, cy)
            out = {(k, min(max(j, 0), self.ny - 1) * self.nx + min(max(i, 0), self.nx - 1)) for k in ks}
        return out

    def _stub_cells(self, points):
        """Grid cells along a stub's centre line."""
        cells = set()
        for (k, ax, ay), (_, bx, by) in zip(points, points[1:]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / (self.pitch / 2)))
            for t in range(n + 1):
                i, j = self.g.cell(ax + (bx - ax) * t / n, ay + (by - ay) * t / n)
                if self.g.inside(i, j):
                    cells.add(j * self.nx + i)
        return cells

    # ---------------------------------------------------------------- occupancy
    def _pieces(self, route, net):
        """A net's halos as windowed masks, worked out once per route and kept (route.halo)."""
        if route.halo is None:
            r_tt, r_tv, r_vv = self.radii(net)
            pieces = []
            for k, cells in route.cells.items():
                if cells:
                    pieces.append(("track", k, *self._dilate(cells, r_tt)))
                    pieces.append(("via", k, *self._dilate(cells, r_tv)))
            if route.vias:
                t, v = self._dilate(route.vias, r_tv), self._dilate(route.vias, r_vv)
                for k in range(len(self.layers)):
                    pieces.append(("track", k, *t))
                    pieces.append(("via", k, *v))
            route.halo = pieces
        return route.halo

    def _halo(self, route, net, sign):
        for grid, k, y0, x0, mask in self._pieces(route, net):
            target = self.occ_track if grid == "track" else self.occ_via
            target[k, y0:y0 + mask.shape[0], x0:x0 + mask.shape[1]] += sign * mask

    def _dilate(self, cells, radius):
        """(y0, x0, int16 mask) of every grid point within `radius` cells of any of `cells`."""
        idx = np.fromiter(cells, np.int64)
        ys, xs = idx // self.nx, idx % self.nx
        r = int(math.ceil(radius))
        y0, y1 = max(ys.min() - r, 0), min(ys.max() + r, self.ny - 1)
        x0, x1 = max(xs.min() - r, 0), min(xs.max() + r, self.nx - 1)
        mask = np.zeros((y1 - y0 + 1, x1 - x0 + 1), bool)
        mask[ys - y0, xs - x0] = True
        return y0, x0, ndimage.binary_dilation(mask, structure=disk(radius)).astype(np.int16)

    def _others_at(self, route, net, grid, k, cells):
        """For each of `cells` on layer k: how many OTHER nets' halos cover it (this net's own taken away)."""
        idx = np.fromiter(cells, np.int64)
        ys, xs = idx // self.nx, idx % self.nx
        count = (self.occ_track if grid == "track" else self.occ_via)[k][ys, xs].astype(np.int32)
        for g, kk, y0, x0, mask in self._pieces(route, net):
            if g != grid or kk != k:
                continue
            h, w = mask.shape
            inside = (ys >= y0) & (ys < y0 + h) & (xs >= x0) & (xs < x0 + w)
            count[inside] -= mask[ys[inside] - y0, xs[inside] - x0]
        return idx, count

    def conflicts(self, net):
        """Cells of this net's centre line or vias that another net's halo covers."""
        route = self.routes[net]
        bad = []
        for k, cells in route.cells.items():
            if cells:
                idx, count = self._others_at(route, net, "track", k, cells)
                bad += [(k, int(c)) for c in idx[count > 0]]
        if route.vias:
            hit = np.zeros(len(route.vias), bool)
            for k in range(len(self.layers)):
                idx, count = self._others_at(route, net, "via", k, route.vias)
                hit |= count > 0
            bad += [(-1, int(c)) for c in idx[hit]]
            # Two vias of this net itself closer than the board allows two drilled holes (2026-12-06). Late in a crowded
            # run a net hopped from layer to layer every few cells to dodge others: 27 pairs of holes on one net, some
            # overlapping, which no factory drills. They count as a conflict, so the net is routed again.
            if self.hole_gap > 0 and len(route.vias) > 1:
                ys, xs = idx // self.nx, idx % self.nx
                need = (self.drill + self.hole_gap) / self.pitch       # centre to centre, in cells
                d2 = (xs[:, None] - xs[None, :]) ** 2 + (ys[:, None] - ys[None, :]) ** 2
                np.fill_diagonal(d2, np.iinfo(np.int64).max)
                bad += [(-1, int(c)) for c in idx[(d2 < need * need - 1e-6).any(1)]]
        return bad

    # ---------------------------------------------------------------- search
    def search(self, net, sources, goals, present, window=None):
        """Cheapest path from any source (layer, cell) to any goal. Each step costs its length x the layer's cost
        x (1 + history) x (1 + present x other nets' halos there); a via costs via_cost x the same, over all layers."""
        ok_t, ok_v = self.fixed_maps(net)
        nx, ny, nl = self.nx, self.ny, len(self.layers)
        if window is None:
            pts = [c for _, c in sources] + [c for _, c in goals]
            xs = [c % nx for c in pts]; ys = [c // nx for c in pts]
            m = int(self.margin / self.pitch)
            window = (max(min(xs) - m, 0), max(min(ys) - m, 0), min(max(xs) + m, nx - 1), min(max(ys) + m, ny - 1))
        i0, j0, i1, j1 = window
        w, h = i1 - i0 + 1, j1 - j0 + 1
        size = w * h
        if FAST is not None:
            return self._search_c(ok_t, ok_v, sources, goals, present, i0, j0, w, h)
        blocked = [(~ok_t[k, j0:j1 + 1, i0:i1 + 1]).ravel().tolist() for k in range(nl)]
        price = [((1.0 + self.history[k, j0:j1 + 1, i0:i1 + 1]) * (1.0 + present * self.occ_track[k, j0:j1 + 1, i0:i1 + 1])
                  * self.penalty[k, j0:j1 + 1, i0:i1 + 1] * self.layer_cost[k]).ravel().tolist() for k in range(nl)]
        vp = (1.0 + self.history[:, j0:j1 + 1, i0:i1 + 1].mean(0)) * (1.0 + present * self.occ_via[:, j0:j1 + 1, i0:i1 + 1].sum(0))
        via_price = np.where(ok_v[j0:j1 + 1, i0:i1 + 1], vp * self.via_cost, np.inf).ravel().tolist()

        def local(c):
            x, y = c % nx - i0, c // nx - j0
            return y * w + x if 0 <= x < w and 0 <= y < h else None

        goal = [set() for _ in range(nl)]
        for k, c in goals:
            q = local(c)
            if q is not None:
                goal[k].add(q)
        if not any(goal):
            return None
        not_goal = np.ones((h, w), bool)
        for k in range(nl):
            for q in goal[k]:
                not_goal[q // w, q % w] = False
        ahead = (ndimage.distance_transform_edt(not_goal) * min(self.layer_cost)).ravel().tolist()
        INF = float("inf")
        best = [[INF] * size for _ in range(nl)]
        came = [[-1] * size for _ in range(nl)]
        facing = [[8] * size for _ in range(nl)]
        heap = []
        for k, c in sources:
            q = local(c)
            if q is not None and best[k][q] > 0:
                best[k][q] = 0.0
                heap.append((ahead[q], 0.0, k, q))
        heapq.heapify(heap)
        moves = [(dx, dy, dy * w + dx, SQRT2 if dx and dy else 1.0) for dx, dy in DIRS]
        pop, push = heapq.heappop, heapq.heappush
        end = None
        began = time.time()
        while heap:
            _, cost, k, q = pop(heap)
            if cost > best[k][q]:
                continue
            if q in goal[k]:
                end = (k, q)
                break
            d = facing[k][q]
            x, y = q % w, q // w
            row_block, row_price, row_best, row_goal = blocked[k], price[k], best[k], goal[k]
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
                jx, jy = x + dx, y + dy
                if jx < 0 or jy < 0 or jx >= w or jy >= h:
                    continue
                n = q + delta
                if row_block[n] and n not in row_goal:
                    continue
                new = cost + length * row_price[n] + TURN[turn]
                if new < row_best[n]:
                    row_best[n] = new
                    came[k][n] = k * size + q
                    facing[k][n] = nd
                    push(heap, (new + ahead[n], new, k, n))
            cv = via_price[q]
            if cv < INF:
                for m in range(nl):
                    if m != k and not blocked[m][q]:
                        new = cost + cv
                        if new < best[m][q]:
                            best[m][q] = new
                            came[m][q] = k * size + q
                            facing[m][q] = 8
                            push(heap, (new + ahead[q], new, m, q))
        self.clock["search"] += time.time() - began
        self.clock["searches"] += 1
        if end is None:
            return None
        path = []
        k, q = end
        while True:
            path.append((k, (q // w + j0) * nx + (q % w + i0)))
            back = came[k][q]
            if back < 0:
                break
            k, q = divmod(back, size)
        path.reverse()
        return path

    def _search_c(self, ok_t, ok_v, sources, goals, present, i0, j0, w, h):
        """search() with its inner loop in astar.c: the same costs and moves, many times faster."""
        nx, nl, size = self.nx, len(self.layers), w * h
        win = (slice(None), slice(j0, j0 + h), slice(i0, i0 + w))
        blocked = np.ascontiguousarray(~ok_t[win], dtype=np.uint8)
        price = np.ascontiguousarray((1.0 + self.history[win]) * (1.0 + present * self.occ_track[win]) * self.penalty[win]
                                     * np.array(self.layer_cost)[:, None, None], dtype=np.float64)
        vp = (1.0 + self.history[win].mean(0)) * (1.0 + present * self.occ_via[win].sum(0))
        via_price = np.ascontiguousarray(np.where(ok_v[win[1:]], vp * self.via_cost, np.inf), dtype=np.float64)

        def local(pairs):
            a = np.array(list(pairs), dtype=np.int64).reshape(-1, 2)
            x, y = a[:, 1] % nx - i0, a[:, 1] // nx - j0
            keep = (x >= 0) & (x < w) & (y >= 0) & (y < h)
            return a[keep, 0], (y * w + x)[keep]

        gk, gq = local(goals)
        if not len(gq):
            return None
        goal = np.zeros((nl, size), np.uint8)
        goal[gk, gq] = 1
        not_goal = np.ones(size, bool)
        not_goal[gq] = False
        ahead = np.ascontiguousarray(ndimage.distance_transform_edt(not_goal.reshape(h, w)) * min(self.layer_cost), dtype=np.float64)
        sk, sq = local(sources)
        src = np.ascontiguousarray(np.column_stack([sk, sq]), dtype=np.int32)
        out = np.zeros(2 * (size * nl + 1), np.int32)
        began = time.time()
        n = FAST(nl, w, h, blocked.ctypes, price.ctypes, via_price.ctypes, goal.ctypes, ahead.ctypes, src.ctypes, len(sq),
                 TURN_C.ctypes, out.ctypes, size * nl + 1)
        self.clock["search"] += time.time() - began
        self.clock["searches"] += 1
        if n < 0:
            return None
        pairs = out[:2 * n].reshape(-1, 2)
        return [(int(k), int((q // w + j0) * nx + q % w + i0)) for k, q in pairs]

    # ---------------------------------------------------------------- one net
    def route_net(self, net, pads, present):
        """Join all of a net's terminals, nearest first, each to the copper already joined. Returns (route, failures).

        A terminal is a pad, or a ready-made set of (layer index, cell): copper the net already has (an "island" of
        pads, tracks, vias and copper areas already joined), every cell of which counts as reached."""
        route = Route()
        key = (net, self.w(net))
        if key not in self._terms:                                  # a pad's ways in do not change between rounds
            self._terms[key] = [(item, set(item)) if isinstance(item, (set, frozenset)) else (item, self.terminals(net, item))
                                for item in pads]
        terms = self._terms[key]
        stubs = self.stubs.get(net, {})
        tree = set(terms[0][1])
        left = list(enumerate(terms))[1:]
        joined = {0}                                               # which terminals the tree holds so far
        failed = 0

        def centre(item, cells):
            if isinstance(item, (set, frozenset)):
                idx = np.fromiter((c for _, c in cells), np.int64)
                return float(self.g.xs[idx % self.nx].mean()), float(self.g.ys[idx // self.nx].mean())
            return bl.xy(item.GetPosition())

        centres = {id(item): centre(item, cells) for item, cells in terms}
        while left:
            cells = np.fromiter((c for _, c in tree), np.int64)
            tx, ty = self.g.xs[cells % self.nx], self.g.ys[cells // self.nx]
            near = [float(np.hypot(tx - centres[id(t[1][0])][0], ty - centres[id(t[1][0])][1]).min()) for t in left]
            index, (pad, sources) = left.pop(int(np.argmin(near)))
            # No path at all means the fixed copper walls this terminal off from the ones joined so far. Other nets
            # are only a price, never a wall, so the answer is the same every round: it is remembered, and the
            # search (which has to flood the whole board to be sure) is not repeated. Until 2026-12-06 it was, twice
            # for every such connection in every round. What this takes for granted: that a track may not turn back
            # on itself does not decide whether a path exists.
            dead = (key, index, frozenset(joined))
            joined.add(index)
            path = None
            if dead not in self._dead:
                path = self.search(net, sources, tree, present)
                if path is None:                                   # then the whole board
                    path = self.search(net, sources, tree, present, window=(0, 0, self.nx - 1, self.ny - 1))
                if path is None:
                    self._dead.add(dead)
                    x, y = centres[id(pad)]
                    what = "copper already joined" if isinstance(pad, (set, frozenset)) else \
                        f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"
                    self.log(f"no path at all: {net}, at {self.w(net):.2f} mm wide, {what} at ({x:.1f}, {y:.1f})")
            if path is None:
                failed += 1
                tree |= sources                                    # carry on: later pads may still join each other
                continue
            route.paths.append(path)
            for (k, c), (m, d) in zip(path, path[1:]):
                if m != k:
                    route.vias.add(c)
            for k, c in path:
                route.cells.setdefault(k, set()).add(c)
            for end in (path[0], path[-1]):
                if end in stubs:
                    route.cells.setdefault(end[0], set()).update(self._stub_cells(stubs[end]))
            tree |= set(path) | sources
        return route, failed

    # ---------------------------------------------------------------- all nets, negotiated
    def run(self, nets, rounds=30, present=0.5, present_growth=1.6, history_step=1.0, time_limit=None, reroute="clashing",
            patience=None):
        """nets: {name: [pads]}. Returns a dict of results.

        patience: stop when the number of nets in conflict has not fallen below its lowest so far for this many
        rounds (None: never stop for that). What is then still in conflict goes to settle().

        reroute: which nets are torn up after a round with conflicts. "clashing": only those in conflict.
        "near": those, and every net whose copper comes within a few millimetres of a conflict, so that a net that
        is merely in the way also moves. "all": every net, as in PathFinder itself."""
        began = time.time()
        order = sorted(nets, key=lambda n: self._span(nets[n]))
        todo = list(order)
        failed = {}
        fewest, since = None, 0
        for rnd in range(rounds):
            for net in todo:
                t0 = time.time()
                if net in self.routes:
                    self._halo(self.routes[net], net, -1)
                t1 = time.time()
                route, bad = self.route_net(net, nets[net], present)
                t2 = time.time()
                self.routes[net] = route
                failed[net] = bad
                self._halo(route, net, +1)
                self.clock["halo"] += (t1 - t0) + (time.time() - t2)
                self.clock["route"] += t2 - t1
            t0 = time.time()
            clashes = {net: self.conflicts(net) for net in self.routes}
            self.clock["conflicts"] += time.time() - t0
            clashing = [n for n, c in clashes.items() if c]
            # Narrower tracks for a net with no path at all, and, from round 8 on, for a net still in conflict.
            stuck = set(clashing) if rnd >= 7 else set()
            narrow = [n for n in self.routes if (failed.get(n) or n in stuck) and self.w(n) > self.min_width]
            for n in narrow:
                self.net_width[n] = self.min_width
                # (its escape stubs stay: one that clears at the wider width clears at the narrower one too)
            self.log(f"round {rnd + 1}: {len(todo)} routed, {len(clashing)} nets in conflict, "
                     f"{sum(failed.values())} connections with no path at all, present {present:.2f}, {time.time() - began:.1f} s")
            c = self.clock
            self.log(f"time so far: routing the nets {c['route']:.1f} s; making {c['maps made']} maps of fixed copper {c['fixed']:.1f} s "
                     f"(some before round 1), unpacking kept ones {c['unpack']:.1f} s, {c['searches']} searches {c['search']:.1f} s, "
                     f"marking space {c['halo']:.1f} s, looking for conflicts {c['conflicts']:.1f} s")
            if not clashing and not narrow:
                break
            if fewest is None or len(clashing) < fewest:
                fewest, since = len(clashing), 0
            else:
                since += 1
            if patience and since >= patience and not narrow:
                self.log(f"stopping: no fewer than {fewest} nets in conflict for {since} rounds")
                break
            for net in clashing:
                for k, c in clashes[net]:
                    for kk in (range(len(self.layers)) if k < 0 else [k]):
                        self.history[kk].ravel()[c] += history_step
            present = min(present * present_growth, PRESENT_MAX)
            movers = clashing
            if reroute == "all":
                movers = list(order)
            elif reroute == "near":
                spots = np.zeros((self.ny, self.nx), bool)
                for net in clashing:
                    for k, c in clashes[net]:
                        spots.ravel()[c] = True
                spots = ndimage.binary_dilation(spots, structure=disk(3.0 / self.pitch)) if spots.any() else spots
                flat = spots.ravel()
                movers = [n for n in order if n in clashing or any(flat[c] for cells in self.routes[n].cells.values() for c in cells)]
            todo = list(dict.fromkeys(narrow + movers))
            if time_limit and time.time() - began > time_limit:
                break
        in_conflict = [n for n in self.routes if self.conflicts(n)]
        for net in in_conflict:                              # where, for whoever reads the log: one line per net and layer
            spots = {}
            for k, c in self.conflicts(net):
                spots.setdefault(k, []).append(c)
            for k, cells in sorted(spots.items()):
                idx = np.fromiter(cells, np.int64)
                xs, ys = self.g.xs[idx % self.nx], self.g.ys[idx // self.nx]
                self.log(f"in conflict at the end: {net}, {'a via' if k < 0 else self.layers[k]}, {len(cells)} cells, "
                         f"x {xs.min():.1f} to {xs.max():.1f}, y {ys.min():.1f} to {ys.max():.1f}")
        dropped = self.settle(nets, in_conflict, failed)
        return {"rounds": rnd + 1, "clashing": dropped, "in_conflict": in_conflict, "no_path": sum(failed.values()),
                "seconds": time.time() - began}

    def settle(self, nets, in_conflict, failed):
        """Decide which nets are left off the board when a run ends with conflicts. Returns that list.

        Until 2026-12-06 every net with a conflict was left off. But a conflict takes two: with one of the pair
        gone, the other is clear. So:
        1. Take off the net with the most cells in conflict, look again, and repeat until none is left in conflict.
        2. Give each net taken off one more try, shortest first, with every other net's copper priced out of reach.
           It stays only if it found every connection and neither it nor any other net is then in conflict.
        What is left off is unconnected, never shorted: the test is the same `conflicts` as before.
        """
        dropped = []
        live = {n: len(self.conflicts(n)) for n in in_conflict}
        while any(live.values()):
            worst = max(live, key=lambda n: (live[n], n))
            self._halo(self.routes[worst], worst, -1)
            dropped.append(worst)
            del live[worst]
            live = {n: len(self.conflicts(n)) for n in live}
        self.log(f"settling: {len(in_conflict)} nets in conflict, {len(dropped)} taken off to clear them")
        kept = [n for n in self.routes if n not in dropped]
        for net in sorted(dropped, key=lambda n: self._span(nets[n])):
            old = self.routes[net]
            route, bad = self.route_net(net, nets[net], 1e9)
            self.routes[net] = route
            self._halo(route, net, +1)
            if bad or self.conflicts(net) or any(self.conflicts(n) for n in kept):
                self._halo(route, net, -1)
                self.routes[net] = old
                continue
            failed[net] = 0
            kept.append(net)
            dropped.remove(net)
        self.log(f"settling: {len(dropped)} nets left off after one more try each")
        return dropped

    def _span(self, pads):
        pts = [bl.xy(p.GetPosition()) for p in pads if not isinstance(p, (set, frozenset))]
        return max((math.hypot(a[0] - b[0], a[1] - b[1]) for a in pts for b in pts), default=0.0)

    # ---------------------------------------------------------------- copper
    def lay(self, skip=()):
        """Write every route onto the board as tracks and vias, stubs included."""
        for net, route in self.routes.items():
            if net in skip:
                continue
            info, stubs = self.board.FindNet(net), self.stubs.get(net, {})
            done_vias = set()
            for path in route.paths:
                pts = [(k, float(self.g.xs[c % self.nx]), float(self.g.ys[c // self.nx])) for k, c in path]
                if path[0] in stubs:
                    pts = stubs[path[0]][:-1] + pts
                if path[-1] in stubs:
                    pts = pts + stubs[path[-1]][-2::-1]
                slim = [pts[0]]
                for i in range(1, len(pts) - 1):
                    (la, ax, ay), (lb, bx, by), (lc, cx, cy) = slim[-1], pts[i], pts[i + 1]
                    if not (la == lb == lc and abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) < 1e-9):
                        slim.append(pts[i])
                slim.append(pts[-1])
                for (la, ax, ay), (lb, bx, by) in zip(slim, slim[1:]):
                    if la != lb:
                        key = (round(ax, 4), round(ay, 4))
                        if key not in done_vias:
                            done_vias.add(key)
                            v = pcbnew.PCB_VIA(self.board)
                            v.SetPosition(bl.pt(ax, ay)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
                            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                            v.SetWidth(pcbnew.F_Cu, bl.MM(self.via)); v.SetDrill(bl.MM(self.drill)); v.SetNet(info)
                            self.board.Add(v)
                        continue
                    if math.hypot(bx - ax, by - ay) < 1e-9:
                        continue
                    t = pcbnew.PCB_TRACK(self.board)
                    t.SetStart(bl.pt(ax, ay)); t.SetEnd(bl.pt(bx, by)); t.SetWidth(bl.MM(self.w(net)))
                    t.SetLayer(self.board.GetLayerID(self.layers[lb])); t.SetNet(info)
                    self.board.Add(t)


def route_board(board, nets, layers, pitches=(0.1, 0.05), rounds=30, time_limit=None, log=None, reroute="clashing", **options):
    """Route `nets` ({name: [pads]}) on a coarse grid first and, only if that leaves a conflict or a connection with
    no path, again from scratch on each finer grid in turn. Lays the best attempt on the board and returns
    (negotiator, result). Fewest unfinished nets wins; a later (finer) attempt wins a tie."""
    best = None
    began = time.time()
    for pitch in pitches:
        left = None if time_limit is None else max(time_limit - (time.time() - began), 1.0)
        router = Negotiator(board, layers, pitch=pitch, log=log, **options)
        result = router.run(nets, rounds=rounds, time_limit=left, reroute=reroute)
        result["pitch"] = pitch
        score = len(result["clashing"]) + result["no_path"]
        if best is None or score <= best[0]:
            best = (score, router, result)
        if score == 0 or (time_limit is not None and time.time() - began > time_limit):
            break
    _, router, result = best
    router.lay(skip=result["clashing"])     # a net still in conflict is left off: unconnected, not shorted to another
    return router, result
