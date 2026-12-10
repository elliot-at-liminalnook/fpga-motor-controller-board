"""A net's maps of fixed copper, worked out on the graphics card (2026-12-09).

What a map is: for one net, at every grid point, may a track's centre line stand here (one answer a layer), and may a
via (negotiate.Negotiator.fixed_maps). Each answer is "is every piece of fixed copper at least so far away", which is
the same sum at 2.7 million points on our board: the kind of work a graphics card does thousands at a time.

Why this and not the search: measured on our board on 2026-12-09, after the maps were kept between rounds, the first
routing pass spent 36 seconds making maps and under 1 second searching.

How it gives the SAME maps as numpy, point for point, although the card has only 7-digit numbers (no 64-bit
arithmetic on this driver) and numpy uses 16-digit ones:
  1. The card decides every (point, shape) pair whose distance is not within BAND of a threshold. A 7-digit distance
     on a 200 mm board is good to about 0.00002 mm; BAND is 25 times that.
  2. The few pairs inside BAND are written to a list, and numpy decides those, with the same formulas, in the same
     order, at the same precision as boardlib.Grid.distance.
  3. Copper areas, the blocked rectangles and the board's edge are left to numpy altogether: one comparison each.
test_negotiate.py compares the two ways at every point, and says so when there is no card to compare with.

The card is reached through OpenCL (pyopencl; on an AMD card, Mesa's "rusticl" driver, which must be switched on
with RUSTICL_ENABLE=radeonsi: done below unless the variable is already set).
  ROUTER_GPU=0         do not use a card: numpy makes every map, as before
  ROUTER_GPU=<text>    use the device whose name contains <text>
Otherwise the graphics device with the most memory is used. With no pyopencl or no device, numpy is used.

Not covered: the grid search (astar.c) and everything else stay on the processor.
"""
import os
import time

import numpy as np

BAND = 5e-4          # mm: closer than this to a threshold, the card does not decide (see above)
TILE = 32            # grid points along a tile's side; each tile has a list of the shapes that can matter inside it
PAIRS = 1 << 22      # room for this many undecided (point, shape) pairs; past it, numpy makes the whole map

SOURCE = r"""
__kernel void maps(int nx, int ny, float x0, float y0, float pitch, int tile, int tiles_x,
                   __global const int *start, __global const int *list,
                   __global const float *geom, __global const int *meta,
                   __global const float *thr_t, __global const float *thr_v, float band,
                   __global uchar *out, __global volatile int *count, __global int *pairs, int cap)
{
    int i = get_global_id(0), j = get_global_id(1);
    if (i >= nx || j >= ny) return;
    float x = x0 + i * pitch, y = y0 + j * pitch;
    int t = (j / tile) * tiles_x + i / tile;
    uchar res = 0;
    for (int n = start[t]; n < start[t + 1]; n++) {
        int s = list[n], m = meta[s], type = m & 3, track_bits = (m >> 8) & 127;
        float a = geom[5 * s], b = geom[5 * s + 1], c = geom[5 * s + 2], e = geom[5 * s + 3], r = geom[5 * s + 4], d;
        if (type == 0) {                                   /* circle: centre a, b; radius c */
            d = hypot(x - a, y - b) - c;
        } else if (type == 1) {                            /* line with round ends: a, b to c, e; radius r */
            float vx = c - a, vy = e - b, l2 = vx * vx + vy * vy;
            float u = l2 > 0 ? clamp(((x - a) * vx + (y - b) * vy) / l2, 0.0f, 1.0f) : 0.0f;
            d = hypot(x - (a + u * vx), y - (b + u * vy)) - r;
        } else {                                           /* rectangle: a, b to c, e */
            d = hypot(fmax(fmax(a - x, x - c), 0.0f), fmax(fmax(b - y, y - e), 0.0f));
        }
        int unsure = 0;
        float tt = thr_t[s], tv = thr_v[s];
        if (track_bits) { if (d < tt - band) res |= track_bits; else if (d < tt + band) unsure = 1; }
        if (d < tv - band) res |= 128; else if (d < tv + band) unsure = 1;
        if (type == 2) { if (d < 0.15f - band) res |= 128; else if (d < 0.15f + band) unsure = 1; }
        if (unsure) {
            int k = atomic_inc(count);
            if (k < cap) { pairs[2 * k] = j * nx + i; pairs[2 * k + 1] = s; }
        }
    }
    out[j * nx + i] = res;
}
"""

_context = None      # (context, queue, kernel, device name), made once for all routers; False when there is no card


def _open():
    global _context
    if _context is not None:
        return _context
    _context = False
    want = os.environ.get("ROUTER_GPU", "")
    if want == "0":
        return _context
    os.environ.setdefault("RUSTICL_ENABLE", "radeonsi")
    try:
        import pyopencl as cl
        devices = [d for p in cl.get_platforms() for d in p.get_devices() if d.type & cl.device_type.GPU]
        if want:
            devices = [d for d in devices if want.lower() in d.name.lower()]
        if not devices:
            return _context
        device = max(devices, key=lambda d: d.global_mem_size)
        ctx = cl.Context([device])
        kernel = cl.Kernel(cl.Program(ctx, SOURCE).build(), "maps")
        _context = (ctx, cl.CommandQueue(ctx), kernel, device.name)
    except Exception:                                      # no pyopencl, no driver, or a driver that cannot build this
        _context = False
    return _context


def device_name():
    """The card's name, or None when numpy does the work."""
    opened = _open()
    return opened[3] if opened else None


class Maps:
    """The maps of fixed copper for one Negotiator, by graphics card. maps(net) returns (ok_t, ok_v), or None when
    the caller must fall back to numpy (told why in self.why)."""

    def __init__(self, neg):
        import pyopencl as cl
        self.cl, self.neg, self.why = cl, neg, ""
        self.ctx, self.queue, self.kernel, self.name = _open()
        g = neg.g
        bl = _bl()
        self.copper = list(bl.COPPER)
        # every shape once, in the order of neg.shapes: its geometry, its layers, its group and its net
        geom, meta, self.group_of, self.net_of, self.layer_mask = [], [], [], [], []
        self.groups = list(neg.groups)                      # (kind, value), in the order fixed_maps goes through them
        index = {key: n for n, key in enumerate(self.groups)}
        boxes = []
        for layers, net, shape, kind, value in neg.shapes:
            mask = sum(1 << c for c, L in enumerate(self.copper) if L in layers)
            track_bits = sum(1 << k for k, L in enumerate(neg.layers) if L in layers)
            if shape[0] == "circle":
                kind_no, five = 0, (shape[1], shape[2], shape[3], 0.0, 0.0)
                boxes.append((shape[1] - shape[3], shape[2] - shape[3], shape[1] + shape[3], shape[2] + shape[3]))
            elif shape[0] == "seg":
                kind_no, five = 1, shape[1:6]
                r = shape[5]
                boxes.append((min(shape[1], shape[3]) - r, min(shape[2], shape[4]) - r, max(shape[1], shape[3]) + r, max(shape[2], shape[4]) + r))
            else:
                kind_no, five = 2, (*shape[1:5], 0.0)
                boxes.append(tuple(shape[1:5]))
            geom.append(five); meta.append(kind_no | (track_bits << 8))
            self.group_of.append(index[(kind, value)]); self.net_of.append(net); self.layer_mask.append(mask)
        self.geom = np.array(geom, np.float64).reshape(-1, 5)
        self.kind_no = np.array([m & 3 for m in meta], np.int64)
        self.track_bits = np.array([m >> 8 for m in meta], np.int64)
        self.group_of = np.array(self.group_of, np.int64)
        self.layer_mask = np.array(self.layer_mask, np.int64)
        names = sorted(set(self.net_of))
        self.net_id = {n: i for i, n in enumerate(names)}
        self.net_no = np.array([self.net_id[n] for n in self.net_of], np.int64)
        self.boxes = np.array(boxes, np.float64).reshape(-1, 4)
        self.reach = None                                  # how far round each shape the tiles' lists look (see _tiles)
        mf = cl.mem_flags
        n = len(self.geom)
        self.b_geom = cl.Buffer(self.ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=np.ascontiguousarray(self.geom, np.float32).ravel() if n else np.zeros(5, np.float32))
        self.b_meta = cl.Buffer(self.ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=np.array(meta or [0], np.int32))
        self.b_thr_t = cl.Buffer(self.ctx, mf.READ_ONLY, 4 * max(n, 1))
        self.b_thr_v = cl.Buffer(self.ctx, mf.READ_ONLY, 4 * max(n, 1))
        self.b_out = cl.Buffer(self.ctx, mf.WRITE_ONLY, g.nx * g.ny)
        self.b_count = cl.Buffer(self.ctx, mf.READ_WRITE, 4)
        self.b_pairs = cl.Buffer(self.ctx, mf.WRITE_ONLY, 8 * PAIRS)
        self.b_start = self.b_list = None
        # What numpy keeps: the blocked rectangles and the distance to the outline's bounding box, exactly as
        # boardlib.Grid.distance works them out, once (they are the same for every net).
        self.blocked = np.zeros((g.ny, g.nx), bool)
        for bx0, by0, bx1, by1 in g.blocks:
            self.blocked |= (g.X >= bx0) & (g.X <= bx1) & (g.Y >= by0) & (g.Y <= by1)
        ex0, ey0, ex1, ey1 = g.edges
        self.edge = np.minimum(np.minimum(g.X - ex0, ex1 - g.X), np.minimum(g.Y - ey0, ey1 - g.Y)) - 0.3
        self.edge32 = self.edge.astype(np.float32)          # what it becomes when laid into a 4-byte map of a copper area
        self.rechecked = 0                                  # (point, shape) pairs numpy has decided so far

    def _tiles(self, reach):
        """For each TILE x TILE square of grid points, the shapes that come within `reach` of it."""
        cl, g = self.cl, self.neg.g
        size = TILE * g.pitch
        tx, ty = -(-g.nx // TILE), -(-g.ny // TILE)
        lists = [[] for _ in range(tx * ty)]
        for s, (bx0, by0, bx1, by1) in enumerate(self.boxes):
            i0 = max(int((bx0 - reach - g.x0) // size), 0); i1 = min(int((bx1 + reach - g.x0) // size), tx - 1)
            j0 = max(int((by0 - reach - g.y0) // size), 0); j1 = min(int((by1 + reach - g.y0) // size), ty - 1)
            for j in range(j0, j1 + 1):
                for i in range(i0, i1 + 1):
                    lists[j * tx + i].append(s)
        start = np.zeros(tx * ty + 1, np.int32)
        start[1:] = np.cumsum([len(a) for a in lists])
        flat = np.fromiter((s for a in lists for s in a), np.int32, count=int(start[-1])) if start[-1] else np.zeros(1, np.int32)
        mf = cl.mem_flags
        self.b_start = cl.Buffer(self.ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=start)
        self.b_list = cl.Buffer(self.ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=flat)
        self.tiles_x, self.reach = tx, reach

    def maps(self, net):
        neg, g, cl = self.neg, self.neg.g, self.cl
        c, w, s = neg.cl(net), neg.w(net), neg.slack
        nl = len(neg.layers)
        # each group's two thresholds for this net: how far a track's centre, and a via's, must stay from its shapes
        t_group, v_group = [], []
        for kind, value in self.groups:
            gap = neg.gap(net, kind, value)
            t_group.append(gap + w / 2 + s)
            v_group.append((max(gap + neg.via / 2, neg.hole_gap + neg.drill / 2) if kind == "hole" else gap + neg.via / 2) + s)
        if not self.groups:
            t_group, v_group = [0.0], [0.0]
        t_max, v_max = max(t_group), max(v_group)
        need = max(t_max, v_max, 0.15) + BAND + 2 * g.pitch
        if self.reach is None or need > self.reach:
            self._tiles(need + 0.5)
        own = (self.net_no == self.net_id.get(net, -1)) if net else np.zeros(len(self.geom), bool)
        thr_t = np.where(own, -1e30, np.array(t_group)[self.group_of]) if len(self.geom) else np.zeros(0)
        thr_v = np.where(own, -1e30, np.array(v_group)[self.group_of]) if len(self.geom) else np.zeros(0)
        res = np.zeros(g.nx * g.ny, np.uint8)
        pairs = np.zeros((0, 2), np.int32)
        if len(self.geom):
            cl.enqueue_copy(self.queue, self.b_thr_t, thr_t.astype(np.float32))
            cl.enqueue_copy(self.queue, self.b_thr_v, thr_v.astype(np.float32))
            cl.enqueue_copy(self.queue, self.b_count, np.zeros(1, np.int32))
            i32, f32 = np.int32, np.float32
            self.kernel(self.queue, (g.nx, g.ny), None, i32(g.nx), i32(g.ny), f32(g.x0), f32(g.y0), f32(g.pitch), i32(TILE), i32(self.tiles_x),
                        self.b_start, self.b_list, self.b_geom, self.b_meta, self.b_thr_t, self.b_thr_v, f32(BAND),
                        self.b_out, self.b_count, self.b_pairs, i32(PAIRS))
            count = np.zeros(1, np.int32)
            cl.enqueue_copy(self.queue, res, self.b_out)
            cl.enqueue_copy(self.queue, count, self.b_count)
            if count[0] > PAIRS:
                self.why = f"{int(count[0])} pairs too close to call, more than the {PAIRS} there is room for"
                return None
            if count[0]:
                pairs = np.zeros((int(count[0]), 2), np.int32)
                cl.enqueue_copy(self.queue, pairs, self.b_pairs)
        res = res.reshape(g.ny, g.nx)
        ok_t = np.empty((nl, g.ny, g.nx), bool)
        for k in range(nl):
            np.equal(res & (1 << k), 0, out=ok_t[k])
        ok_v = (res & 128) == 0
        zone_maps = g._remembered(net)                       # {layer: distance to the copper areas not on this net}
        if len(pairs):
            self._recheck(pairs, thr_t, thr_v, ok_t, ok_v, zone_maps)
        # Copper areas, blocked rectangles, the outline's box: in boardlib.Grid.distance they are laid into the same
        # map as the shapes, and the map is compared with each group's threshold. The smallest of several distances
        # passes a threshold exactly when each of them does, so each is compared here by itself, with the largest
        # threshold. A layer with a copper area has a 4-byte map there, so its comparisons are made in 4 bytes too.
        free = ~self.blocked
        for k, L in enumerate(neg.layers):
            ok_t[k] &= free
            ok_t[k] &= self._base(zone_maps, L, t_max)
        ok_v &= free
        for L in self.copper:
            ok_v &= self._base(zone_maps, L, v_max)
        ok_t &= (neg.to_edge >= neg.edge_clearance + w / 2 + s + g.pitch)[None]
        ok_v &= neg.to_edge >= neg.edge_clearance + neg.via / 2 + s + g.pitch
        return ok_t, ok_v

    def _base(self, zone_maps, L, threshold):
        if L in zone_maps:
            return (zone_maps[L] >= threshold) & (self.edge32 >= threshold)
        return self.edge >= threshold

    def _recheck(self, pairs, thr_t, thr_v, ok_t, ok_v, zone_maps):
        """The pairs the card left undecided, decided as boardlib.Grid.distance and fixed_maps decide them."""
        neg, g = self.neg, self.neg.g
        self.rechecked += len(pairs)
        p, s = pairs[:, 0].astype(np.int64), pairs[:, 1].astype(np.int64)
        X, Y = g.xs[p % g.nx], g.ys[p // g.nx]
        a, b, c, e, r = (self.geom[s, n] for n in range(5))
        kind = self.kind_no[s]
        d = np.empty(len(p))
        m = kind == 0
        d[m] = np.hypot(X[m] - a[m], Y[m] - b[m]) - c[m]
        m = kind == 1
        vx, vy = c[m] - a[m], e[m] - b[m]
        length2 = vx * vx + vy * vy
        t = np.where(length2 != 0, np.clip(((X[m] - a[m]) * vx + (Y[m] - b[m]) * vy) / np.where(length2 != 0, length2, 1.0), 0, 1), 0.0)
        d[m] = np.hypot(X[m] - (a[m] + t * vx), Y[m] - (b[m] + t * vy)) - r[m]
        m = kind == 2
        dx = np.maximum(np.maximum(a[m] - X[m], X[m] - c[m]), 0)
        dy = np.maximum(np.maximum(b[m] - Y[m], Y[m] - e[m]), 0)
        inside = (X[m] >= a[m]) & (X[m] <= c[m]) & (Y[m] >= b[m]) & (Y[m] <= e[m])
        d[m] = np.where(inside, 0.0, np.hypot(dx, dy))
        flat_v = ok_v.reshape(-1)
        flat_v[p[m][d[m] < 0.15]] = False                   # a pad, of any net: no via on it
        d32, tt32, tv32 = d.astype(np.float32), thr_t[s].astype(np.float32), thr_v[s].astype(np.float32)
        tt, tv = thr_t[s], thr_v[s]
        for ci, L in enumerate(self.copper):
            on = (self.layer_mask[s] >> ci) & 1 == 1
            four = L in zone_maps                           # this layer's map is in 4-byte numbers
            near_t = (d32 < tt32) if four else (d < tt)
            near_v = (d32 < tv32) if four else (d < tv)
            flat_v[p[on & near_v]] = False
            if L in neg.layers:
                ok_t[neg.layers.index(L)].reshape(-1)[p[on & near_t]] = False


def _bl():
    import negotiate
    return negotiate.bl


def make(neg):
    """A Maps for this router, or None when there is no card to use."""
    if not _open():
        return None
    began = time.time()
    maps = Maps(neg)
    maps.setup_seconds = time.time() - began
    return maps
