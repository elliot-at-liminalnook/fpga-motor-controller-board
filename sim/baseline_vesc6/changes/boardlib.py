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
            out.append(({board.GetLayerName(t.GetLayer())}, net, ("seg", x1, y1, x2, y2, mm(t.GetWidth()) / 2)))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            box = pad.GetBoundingBox()
            rect = ("rect", mm(box.GetLeft()), mm(box.GetTop()), mm(box.GetRight()), mm(box.GetBottom()))
            if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                x, y = xy(pad.GetPosition())
                out.append((set(COPPER), pad.GetNetname(), rect))
                out.append((set(COPPER), pad.GetNetname(), ("circle", x, y, mm(pad.GetDrillSize().x) / 2 + 0.05)))
            else:
                layers = {board.GetLayerName(l) for l in pad.GetLayerSet().CuStack()}
                out.append((layers, pad.GetNetname(), rect))
    return out


def reserved_areas(board, free_nets=("GND",)):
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
        layers = {board.GetLayerName(l) for l in z.GetLayerSet().Seq()} & set(COPPER)
        o = z.Outline()
        for i in range(o.OutlineCount()):
            line = o.Outline(i)
            pts = [xy(line.CPoint(j)) for j in range(line.PointCount())]
            if layers and len(pts) > 2:
                out.append((layers, z.GetNetname(), pts))
    return out


class Grid:
    """Distance-to-other-copper maps for one net over a window of the board."""

    def __init__(self, board, window, pitch=0.1):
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

    def distance(self, net, reach=1.2):
        """dist[layer][iy, ix]: distance from each grid point to copper not on `net`."""
        dist = {L: np.full((self.ny, self.nx), 9.0) for L in COPPER}
        pads = np.zeros((self.ny, self.nx), bool)  # SMD and through-hole pads of any net: no vias on these
        for layers, other, shape in copper_shapes(self.board):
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
            X, Y = np.meshgrid(self.xs[ix0:ix1 + 1], self.ys[iy0:iy1 + 1])
            if kind == "circle":
                d = np.hypot(X - shape[1], Y - shape[2]) - shape[3]
            elif kind == "seg":
                _, ax, ay, bx, by, r = shape
                vx, vy = bx - ax, by - ay
                length2 = vx * vx + vy * vy
                t = np.clip(((X - ax) * vx + (Y - ay) * vy) / length2, 0, 1) if length2 else 0 * X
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
        X, Y = np.meshgrid(self.xs, self.ys)
        points = np.column_stack([X.ravel(), Y.ravel()])
        for layers, other, outline in reserved_areas(self.board):
            if other == net or net == "GND":   # a ground via may pass through a supply plane; nothing else may
                continue
            inside = MplPath(outline).contains_points(points).reshape(X.shape)
            d = np.full(X.shape, 9.0)
            for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
                vx, vy = bx - ax, by - ay
                length2 = vx * vx + vy * vy
                if not length2:
                    continue
                t = np.clip(((X - ax) * vx + (Y - ay) * vy) / length2, 0, 1)
                np.minimum(d, np.hypot(X - (ax + t * vx), Y - (ay + t * vy)), out=d)
            d[inside] = 0.0
            for L in layers:
                np.minimum(dist[L], d, out=dist[L])
        ex0, ey0, ex1, ey1 = self.edges
        edge = np.minimum(np.minimum(X - ex0, ex1 - X), np.minimum(Y - ey0, ey1 - Y)) - 0.3
        for L in COPPER:
            np.minimum(dist[L], edge, out=dist[L])
        return dist, pads


# ---------------------------------------------------------------- routing


class Router:
    def __init__(self, board, window, layers=("F.Cu", "In1.Cu", "B.Cu"), width=0.25, clearance=0.2,
                 via=0.8, drill=0.4, slack=0.075, layer_cost=None, via_cost=30.0):
        self.board = board
        self.grid = Grid(board, window)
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
                    add(self.board.GetLayerName(t.GetLayer()), x1 + (x2 - x1) * k / steps, y1 + (y2 - y1) * k / steps)
        for fp in self.board.GetFootprints():
            for pad in fp.Pads():
                if pad.GetNetname() != net or (fp.GetReference(), pad.GetNumber()) in skip:
                    continue
                through = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
                for L in (COPPER if through else [self.board.GetLayerName(l) for l in pad.GetLayerSet().CuStack()]):
                    add(L, *xy(pad.GetPosition()))
        return out

    def pad_point(self, ref, number):
        pad = self.board.FindFootprintByReference(ref).FindPadByNumber(number)
        layer = self.board.GetLayerName(pad.GetLayerSet().CuStack()[0])
        return (layer, *xy(pad.GetPosition())), pad.GetNetname()

    def move_track(self, layer, old_start, old_end, new_points):
        """Replace one existing straight track by a new run of points. Returns its net name."""
        for t in self.board.GetTracks():
            if t.GetClass() == "PCB_VIA" or self.board.GetLayerName(t.GetLayer()) != layer:
                continue
            ends = sorted([xy(t.GetStart()), xy(t.GetEnd())])
            want = sorted([old_start, old_end])
            if all(math.hypot(a[0] - b[0], a[1] - b[1]) < 0.002 for a, b in zip(ends, want)):
                net = t.GetNetname()
                self.board.Remove(t)
                self.lay(net, [(layer, x, y) for x, y in new_points], label=f"moved {net} track")
                return net
        raise RuntimeError(f"no track on {layer} from {old_start} to {old_end}")

    def route(self, net, start, goals=None, layers=None, label=""):
        """Lay a track on `net` from `start` (layer, x, y) to the nearest goal.

        goals: {(layer, ix, iy): exact point}. If None, any existing copper
        of the net will do. Returns the length laid, in mm.
        """
        g = self.grid
        layers = list(layers or self.layers)
        goals = goals if goals is not None else self.anchors(net)
        goals = {k: v for k, v in goals.items() if k[0] in layers}
        if not goals:
            raise RuntimeError(f"{label or net}: nothing to connect to")
        dist, pads = g.distance(net)
        need = self.clearance + self.width / 2 + self.slack
        ok = {L: dist[L] >= need for L in layers}
        via_need = self.clearance + self.via / 2 + self.slack
        via_ok = ~pads
        for L in COPPER:
            via_ok &= dist[L] >= via_need
        # drilled holes must also keep apart from holes of the SAME net, which the maps above ignore
        X, Y = np.meshgrid(g.xs, g.ys)
        own_vias = set()   # where this net already has a via: changing layer there needs no new hole
        for t in self.board.GetTracks():
            if t.GetClass() == "PCB_VIA" and t.GetNetname() == net:
                vx, vy = xy(t.GetPosition())
                via_ok &= np.hypot(X - vx, Y - vy) >= self.via + self.clearance
                own_vias.add(g.cell(vx, vy))

        sl, sx, sy = start
        six, siy = g.cell(sx, sy)
        gx = np.array([k[1] for k in goals]); gy = np.array([k[2] for k in goals])
        bx0, bx1, by0, by1 = gx.min(), gx.max(), gy.min(), gy.max()

        def estimate(ix, iy):
            dx = max(bx0 - ix, 0, ix - bx1); dy = max(by0 - iy, 0, iy - by1)
            return max(dx, dy) + (SQRT2 - 1) * min(dx, dy)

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
                    heapq.heappush(heap, (c + estimate(nxt[1], nxt[2]), c, nxt))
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
            if math.hypot(bx - ax, by - ay) < 1e-6:
                continue
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(pt(ax, ay)); t.SetEnd(pt(bx, by)); t.SetWidth(MM(self.width))
            t.SetLayer(self.board.GetLayerID(lb)); t.SetNet(netinfo)
            self.board.Add(t)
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
        return removed

    def via_near(self, net, x, y, reach=3.0, keep=0.9):
        """Put a via on `net` at the nearest free spot to (x, y) on the back, and join it with a straight track.

        The spot must have room for the via on every layer, lie between `keep`
        and `reach` mm away, and the straight track to it must be clear.
        Returns the spot.
        """
        g = self.grid
        dist, pads = g.distance(net)
        room = ~pads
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

    def has_via(self, net, x, y):
        return any(t.GetClass() == "PCB_VIA" and t.GetNetname() == net and math.hypot(*(a - b for a, b in zip(xy(t.GetPosition()), (x, y)))) < 0.075
                   for t in self.board.GetTracks())

    def via_at(self, net, x, y, via=None, drill=None):
        v = pcbnew.PCB_VIA(self.board)
        v.SetPosition(pt(x, y)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetWidth(pcbnew.F_Cu, MM(via or self.via)); v.SetDrill(MM(drill or self.drill)); v.SetNet(self.net(net))
        self.board.Add(v)


# ---------------------------------------------------------------- footprints


def add_footprint(board, library, name, ref, value, x, y, angle=0, back=False, nets=None, path="",
                  sheet_name="", sheet_file="", fields=None, library_dir="/usr/share/kicad/footprints"):
    """Load a footprint from KiCad's library, place it and name its pads' nets."""
    fp = pcbnew.FootprintLoad(f"{library_dir}/{library}.pretty", name)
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
            fp.GetFieldByName(key).SetText(text)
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
