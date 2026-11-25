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


def uncovered_stretches(board, nets, step=0.1):
    """For every track on `nets`: the longest stretch with no ground on the reference layer.

    Returns (total length, uncovered length, list of (longest stretch, net, layer, x, y) worst first).
    Each straight piece of track is measured by itself, so a gap that runs
    across a corner is counted as two shorter gaps.
    """
    fills = {layer: ground_fill(board, layer) for layer in set(REFERENCE.values())}
    total = bare = 0.0
    worst = []
    for t in tracks_of(board, nets):
        (x1, y1), (x2, y2) = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
        length = math.hypot(x2 - x1, y2 - y1)
        if length < 1e-6:
            continue
        fill = fills[REFERENCE[layer_name(board, t)]]
        n = max(1, int(round(length / step)))
        run = longest = 0.0
        where = (x1, y1)
        for k in range(n + 1):
            x, y = x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n
            if fill.Contains(point(x, y)):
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
