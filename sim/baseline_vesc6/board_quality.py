"""Checks on how the board is laid out, beyond "connected and clear".

KiCad's rule check (DRC) answers two questions: is everything connected,
and is every gap wide enough? It does not ask whether the layout is
electrically sensible. These checks turn four rules of thumb into numbers
that can pass or fail. A fifth, a keep-away distance between quiet and
loud nets, is a KiCad custom rule: see kicad/VESC6_OPEN_HARDWARE.kicad_dru.

Every limit here is a design decision with no reference, chosen to be
easy to meet for a careful layout and to catch a careless one. None of
them is a simulation. Passing does not show the board is quiet. It shows
it avoids four known ways of being noisy or weak.

The rules of thumb, and why:

1. Ground under every signal track. Current flows out along a track and
   back through whatever copper is nearest. If a solid ground layer lies
   right under the track, the two currents stay close and the loop they
   form is small. A small loop picks up little noise and radiates little.
   A gap in the ground forces the return current to detour.

2. Decoupling within reach. A decoupling capacitor is a small local store
   of charge beside a chip's supply pin. It only helps if the path from
   capacitor to chip and back is short: supply pad to supply pin, and
   ground pad to ground pin through a nearby via.

3. Track wide enough for its current. A thin track heats up.

4. Supply planes not narrowed. A hole through a plane removes copper the
   supply current would have used.
"""
import math

import pcbnew

MM = pcbnew.FromMM


def mm(v):
    return pcbnew.ToMM(v)


def point(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def layer_name(board, item):
    return board.GetLayerName(item.GetLayer())


def tracks_of(board, nets):
    return [t for t in board.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetNetname() in nets]


def vias_of(board, net):
    return [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == net]


def ground_fill(board, layer):
    """The filled ground copper on one layer, as a shape that can be asked "is this point inside?"."""
    zone = next(z for z in board.Zones() if z.GetNetname() == "GND" and z.GetLayerSet().Seq().size() > 1)
    return zone.GetFilledPolysList(board.GetLayerID(layer))


# ------------------------------------------------- 1. ground under tracks

# The layer whose ground a track is measured against: the nearest inner layer.
# In2.Cu is all ground. In1.Cu is ground except under the supply planes, so a
# front-layer track is compared with In1.Cu.
REFERENCE = {"F.Cu": "In1.Cu", "In1.Cu": "In2.Cu", "B.Cu": "In2.Cu"}


def plane_fills(board, layer):
    """Every filled copper area on one layer, whatever its net: for boards whose inner layers are all planes."""
    lid = board.GetLayerID(layer)
    return [z.GetFilledPolysList(lid) for z in board.Zones() if z.IsOnLayer(lid)]


def uncovered_stretches(board, nets, step=0.1, reference=None, any_plane=False):
    """For every track on `nets`: the longest stretch with no ground on the reference layer.

    Returns (total length, uncovered length, list of (longest stretch, net, layer, x, y) worst first).
    Each straight piece of track is measured by itself, so a gap that runs
    across a corner is counted as two shorter gaps.
    """
    reference = reference or REFERENCE
    # any_plane: count a supply plane as cover too. For a fast signal a solid supply plane serves as well as ground.
    fills = {layer: (plane_fills(board, layer) if any_plane else [ground_fill(board, layer)]) for layer in set(reference.values())}
    total = bare = 0.0
    worst = []
    for t in tracks_of(board, nets):
        (x1, y1), (x2, y2) = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
        length = math.hypot(x2 - x1, y2 - y1)
        if length < 1e-6:
            continue
        cover = fills[reference[layer_name(board, t)]]
        n = max(1, int(round(length / step)))
        run = longest = 0.0
        where = (x1, y1)
        for k in range(n + 1):
            x, y = x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n
            if any(f.Contains(point(x, y)) for f in cover):
                run = 0.0
            else:
                run += length / n
                bare += length / (n + 1)
                if run > longest:
                    longest, where = run, (x, y)
        total += length
        if longest > 0:
            worst.append((round(longest, 2), t.GetNetname(), layer_name(board, t), round(where[0], 2), round(where[1], 2)))
    return total, bare, sorted(worst, reverse=True)


def uncovered_end_to_end(board, nets, step=0.1, reference=None):
    """As uncovered_stretches with any_plane=True, but a bare stretch is followed from one piece of track into the next.

    A track is saved as straight pieces. uncovered_stretches measures each piece by itself, so a bare stretch
    that runs round a bend is counted as two short ones. Here, bare stretches that meet at a shared end point
    (same net, same layer) are added together. Where three pieces meet, all the bare lengths meeting there are
    added, which can only overstate. A piece that ends part-way along another piece is NOT joined to it.

    Returns (total length, bare length, stretches worst first as (length, net, layer, x, y),
             {plane net: mm of track whose cover on the next layer is that net's copper}).
    A separate function, so that uncovered_stretches and every board that uses it are unchanged.
    """
    reference = reference or REFERENCE
    fills = {layer: [(z.GetNetname(), z.GetFilledPolysList(board.GetLayerID(layer))) for z in board.Zones() if z.IsOnLayer(board.GetLayerID(layer))]
             for layer in set(reference.values())}
    total = bare = 0.0
    over = {}
    runs = []          # [length, net, layer, (x, y) where it is, end points at which it may join another run]
    for t in tracks_of(board, nets):
        (x1, y1), (x2, y2) = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
        length = math.hypot(x2 - x1, y2 - y1)
        if length < 1e-6:
            continue
        layer = layer_name(board, t)
        cover = fills[reference[layer]]
        n = max(1, int(round(length / step)))
        current = None
        for k in range(n + 1):
            x, y = x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n
            under = next((net for net, f in cover if f.Contains(point(x, y))), None)
            if under is not None:
                over[under] = over.get(under, 0.0) + length / (n + 1)
                if current:
                    current[0] += length / n / 2      # the plane's edge is somewhere between this sample and the last: take the middle
                current = None
                continue
            bare += length / (n + 1)
            if current is None:
                # a run that starts at the piece's own end starts exactly there; otherwise half a step back, as above
                current = [0.0 if k == 0 else length / n / 2, t.GetNetname(), layer, (x, y), []]
                runs.append(current)
                if k == 0:
                    current[4].append((round(x1, 3), round(y1, 3)))
            else:
                current[0] += length / n
            if k == n:
                current[4].append((round(x2, 3), round(y2, 3)))
        total += length
    # join runs that share an end point (same net, same layer)
    parent = list(range(len(runs)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i, r in enumerate(runs):
        for end in r[4]:
            key = (r[1], r[2], end)
            if key in seen:
                parent[root(i)] = root(seen[key])
            else:
                seen[key] = i
    groups = {}
    for i, r in enumerate(runs):
        g = groups.setdefault(root(i), [0.0, r[1], r[2], r[3], 0.0])
        g[0] += r[0]
        if r[0] > g[4]:
            g[3], g[4] = r[3], r[0]
    worst = sorted(((round(g[0], 2), g[1], g[2], round(g[3][0], 2), round(g[3][1], 2)) for g in groups.values()), reverse=True)
    return total, bare, worst, over


# ------------------------------------------------- 2. decoupling


def ground_points(board):
    """Every place the board reaches its ground layers: ground vias and through-hole ground pads."""
    points = [v.GetPosition() for v in vias_of(board, "GND")]
    points += [p.GetPosition() for f in board.GetFootprints() for p in f.Pads()
               if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
    return points


def decoupling(board, chip, supply_pin, ground_pin, capacitor):
    """Three distances, centre to centre, in mm:
    chip supply pin to capacitor supply pad, capacitor ground pad to nearest
    ground via, chip ground pin to nearest ground via."""
    grounds = ground_points(board)

    def to_ground(pad):
        p = pad.GetPosition()
        return min(math.hypot(mm(p.x - g.x), mm(p.y - g.y)) for g in grounds)

    chip_fp, cap_fp = board.FindFootprintByReference(chip), board.FindFootprintByReference(capacitor)
    supply, ground = chip_fp.FindPadByNumber(supply_pin), chip_fp.FindPadByNumber(ground_pin)
    cap_supply = next(p for p in cap_fp.Pads() if p.GetNetname() == supply.GetNetname())
    cap_ground = next(p for p in cap_fp.Pads() if p.GetNetname() == "GND")
    a, b = supply.GetPosition(), cap_supply.GetPosition()
    return math.hypot(mm(a.x - b.x), mm(a.y - b.y)), to_ground(cap_ground), to_ground(ground)


# ------------------------------------------------- 3. track width

COPPER_THICKNESS = 0.035   # mm, "1 oz" copper. Assumed: the board file's stack-up was not read.


def current_capacity(width, inner, rise=10.0, thickness=COPPER_THICKNESS):
    """Current, in amps, a track can carry for a given temperature rise in deg C.

    The formula is the one usually quoted from the standard IPC-2221:
        I = k * rise^0.44 * area^0.725
    with area in square mils (1 mil = 0.0254 mm) and k = 0.048 for an outer
    layer, 0.024 for an inner one. It is written here FROM MEMORY. The
    standard is not free and was not read. So the check built on it demands
    a large safety factor, large enough that a modest error in the formula
    would not change the answer.
    """
    area = (width / 0.0254) * (thickness / 0.0254)
    return (0.024 if inner else 0.048) * rise ** 0.44 * area ** 0.725


def narrowest(board, nets):
    """{net: (narrowest width in mm, True if that piece is on an inner layer, capacity in amps)}"""
    out = {}
    for t in tracks_of(board, nets):
        inner = layer_name(board, t) not in ("F.Cu", "B.Cu")
        capacity = current_capacity(mm(t.GetWidth()), inner)
        if t.GetNetname() not in out or capacity < out[t.GetNetname()][2]:
            out[t.GetNetname()] = (mm(t.GetWidth()), inner, capacity)
    return out


# ------------------------------------------------- 4. supply planes


def supply_width(board, layer, x_range, y_range, step_y=0.25, step_x=0.05):
    """Width of supply copper along horizontal cuts across one area, in mm.

    At each height y the filled supply copper between x_range[0] and
    x_range[1] is added up. Returns [(y, width)]. Current running up and
    down that area has to squeeze through the narrowest cut.
    """
    fills = [z.GetFilledPolysList(board.GetLayerID(layer)) for z in board.Zones()
             if z.GetNetname() == "SUPPLY" and z.IsOnLayer(board.GetLayerID(layer))]
    cuts = []
    ny = int(round((y_range[1] - y_range[0]) / step_y))
    nx = int(round((x_range[1] - x_range[0]) / step_x))
    for j in range(ny + 1):
        y = y_range[0] + j * step_y
        inside = sum(1 for i in range(nx + 1) if any(f.Contains(point(x_range[0] + i * step_x, y)) for f in fills))
        cuts.append((round(y, 2), inside * step_x))
    return cuts


# ------------------------------------------------- 5. can a factory make it?


def board_minimums(board, pad_holes=False):
    """The smallest features on the board: the numbers a factory's limits are compared with.

    pad_holes: also count the holes drilled in parts' pads (a connector's pins, the heat holes in a chip's
    centre pad) in "drill", and add "pad_ring", the narrowest copper round such a hole. Off unless asked for,
    so that the reference board's check prints what it always did.

    track    narrowest track, mm
    gap      the clearance the board's own rules demand, mm. DRC confirms nothing is closer.
    drill    smallest drilled hole in a via, mm
    ring     narrowest ring of copper around a via's hole, mm
    hole_gap smallest distance between the edges of two drilled holes, mm
    layers   number of copper layers
    two_sided  True if parts sit on both faces
    """
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    # Each hole as (x, y, radius, hx, hy). A round hole has hx = hy = 0. A slot (an oval hole, as under a USB-C socket's
    # shell) is a line from (x - hx, y - hy) to (x + hx, y + hy) made `radius` thick: its true outline. Until
    # 2026-11-28 a slot was taken as a circle of its LONG size, which put its edge up to half its length too far out
    # sideways: GCT's own USB4105 footprint then measured 0.34 mm between a locating hole and a shell slot that are
    # 0.80 mm apart.
    holes = [(mm(v.GetPosition().x), mm(v.GetPosition().y), mm(v.GetDrill()) / 2, 0.0, 0.0) for v in vias]
    for f in board.GetFootprints():
        for p in f.Pads():
            if p.GetDrillSize().x > 0:
                dx, dy = mm(p.GetDrillSize().x), mm(p.GetDrillSize().y)
                half, turn = abs(dx - dy) / 2, math.radians(p.GetOrientationDegrees())
                ux, uy = (math.cos(turn), -math.sin(turn)) if dx >= dy else (math.sin(turn), math.cos(turn))    # the long axis, on a screen where y points down
                holes.append((mm(p.GetPosition().x), mm(p.GetPosition().y), min(dx, dy) / 2, half * ux, half * uy))

    def point_to_line(px, py, x0, y0, x1, y1):
        vx, vy = x1 - x0, y1 - y0
        t = 0.0 if vx == vy == 0 else max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / (vx * vx + vy * vy)))
        return math.hypot(px - x0 - t * vx, py - y0 - t * vy)

    def crossing(a, b):
        (x1, y1, x2, y2), (x3, y3, x4, y4) = a, b
        def side(ax, ay, bx, by, cx, cy):
            return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        return side(x1, y1, x2, y2, x3, y3) * side(x1, y1, x2, y2, x4, y4) < 0 and side(x3, y3, x4, y4, x1, y1) * side(x3, y3, x4, y4, x2, y2) < 0

    def apart(a, b):
        if not (a[3] or a[4] or b[3] or b[4]):
            return math.hypot(a[0] - b[0], a[1] - b[1]) - a[2] - b[2]
        la, lb = (a[0] - a[3], a[1] - a[4], a[0] + a[3], a[1] + a[4]), (b[0] - b[3], b[1] - b[4], b[0] + b[3], b[1] + b[4])
        if crossing(la, lb):
            return -a[2] - b[2]
        return min(point_to_line(la[0], la[1], *lb), point_to_line(la[2], la[3], *lb),
                   point_to_line(lb[0], lb[1], *la), point_to_line(lb[2], lb[3], *la)) - a[2] - b[2]

    hole_gap = min(apart(a, b) for i, a in enumerate(holes) for b in holes[i + 1:])
    smallest = {
        "track": min(mm(t.GetWidth()) for t in board.GetTracks() if t.GetClass() != "PCB_VIA"),
        "gap": mm(board.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance()),
        "drill": min(mm(v.GetDrill()) for v in vias),
        "ring": min((mm(v.GetWidth(pcbnew.F_Cu)) - mm(v.GetDrill())) / 2 for v in vias),
        "hole_gap": hole_gap,
        "layers": board.GetCopperLayerCount(),
        "two_sided": len({layer_name(board, f) for f in board.GetFootprints()}) > 1,
    }
    if pad_holes:
        drilled = [p for f in board.GetFootprints() for p in f.Pads() if p.GetDrillSize().x > 0]
        plated = [p for p in drilled if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
        smallest["drill"] = min([smallest["drill"]] + [mm(min(p.GetDrillSize().x, p.GetDrillSize().y)) for p in drilled])
        smallest["pad_ring"] = min((mm(min(p.GetSize().x, p.GetSize().y)) - mm(min(p.GetDrillSize().x, p.GetDrillSize().y))) / 2 for p in plated) if plated else None
    return smallest


def cannot_make(minimums, limits):
    """Compare a board's minimums with one factory's limits. Returns the list of reasons it cannot be made as it is."""
    reasons = []
    for ours, theirs, what in (("track", "min_track", "track width"), ("gap", "min_gap", "gap between copper"),
                               ("drill", "min_drill", "drilled hole"), ("ring", "min_via_ring", "copper ring around a via"),
                               ("hole_gap", "min_hole_gap", "gap between holes")):
        if limits[theirs] is not None and minimums[ours] < limits[theirs] - 1e-5:      # KiCad works in whole nanometres
            reasons.append(f"{what} {minimums[ours]:.3f} mm is under their {limits[theirs]} mm")
    if minimums["layers"] > limits["max_layers"]:
        reasons.append(f"{minimums['layers']} layers is over their {limits['max_layers']}")
    if minimums["two_sided"] and not limits["two_sided_assembly"]:
        reasons.append("parts on both sides")
    return reasons
