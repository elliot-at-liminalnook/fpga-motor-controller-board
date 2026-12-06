#!/usr/bin/env python3
"""The gate driver's own capacitors: how far each is from the pins it serves, measured along the copper.

The DRV8353RS datasheet (SLVSDY6A) names the capacitors the chip needs and the two pins each one sits across:
table 21 and table 22 on page 67. Its layout section (page 78) asks for the 0.1 uF on VM "as near to the VM pin
as possible", the DVDD capacitor "as near to the pin as possible" with a short path on to ground, and page 48
asks the same for the regulator's VCC capacitor. It gives no distance in mm for any of them.

What is measured, for every capacitor in WANTED:
  - an end on an ordinary net, or on the battery supply: the shortest way along the copper from the capacitor's
    pad to the chip pin named in the table. Tracks count at their length. Where the net has a plane (a whole
    inner layer of copper), a hop between two of its vias counts as the straight line between them.
  - an end on ground: the straight line from the capacitor's ground pad to the nearest ground via, as the
    3.3 V decoupling check in check.py does.
Which capacitor is which is read from circuit.py: the part whose note is the datasheet's own name for it (CVM1,
CSW, ...), and it must sit on exactly the nets of the two named pins, or this stops with an error.

Not covered: the height of a via (1.6 mm of board at most), copper areas on the front that are not tracks,
whether the track is wide enough, and the bulk capacitor CVM2, for which the datasheet asks no closeness.
"""
import csv
import heapq
import math
import pathlib

import pcbnew

HERE = pathlib.Path(__file__).parent
# datasheet name (the start of the part's note in circuit.py) -> (pin 1, pin 2), from tables 21 and 22, page 67.
# Table 21 writes CVCP's second pin as VM; the pin table (pages 8 to 9) and page 78 say VDRAIN. Both are net VBUS here.
WANTED = {"CVM1": ("VM", "GND"), "CVCP": ("VCP", "VDRAIN"), "CVGLS": ("VGLS", "GND"), "CSW": ("CPH", "CPL"),
          "CDVDD": ("DVDD", "DGND"), "CVREF": ("VREF", "AGND"), "CIN": ("VIN", "GND"), "CVCC": ("VCC", "GND")}
# CBST ("BST", "SW") left the list on 2026-11-30: the driver's own regulator has been shut down since 2026-11-29, its
# BST and SW pins are open and the capacitor between them is gone (circuit.py, the note above the driver's CIN).
GROUNDS = ("GND", "GND_F")


def mm(v):
    return v / 1e6


def copper_distances(board, net, start, plane_reach=30.0):
    """Shortest distance along the copper of `net` from the point `start` (x, y in mm, on the front) to everything it reaches."""
    tracks = [t for t in board.GetTracks() if t.GetNetname() == net]
    vias = [(mm(t.GetPosition().x), mm(t.GetPosition().y)) for t in tracks if t.GetClass() == "PCB_VIA"]
    segments = [(board.GetLayerName(t.GetLayer()), (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth()))
                for t in tracks if t.GetClass() == "PCB_TRACK"]
    pads = [p for f in board.GetFootprints() for p in f.Pads() if p.GetNetname() == net and p.GetNumber()]
    has_plane = any(z.GetNetname() == net and board.GetLayerName(z.GetLayer()).startswith("In") for z in board.Zones())
    edges = {}

    def join(a, b, d):
        edges.setdefault(a, []).append((b, d))
        edges.setdefault(b, []).append((a, d))

    points = {}                                              # layer -> the places where copper can join other copper
    for layer, a, b, _ in segments:
        points.setdefault(layer, set()).update((a, b))
    for v in vias:
        for layer in ("F.Cu", "B.Cu"):
            points.setdefault(layer, set()).add(v)
        join(("F.Cu", v), ("B.Cu", v), 0.0)                  # a via joins the layers; its height is not counted
    for p in pads:
        c = (mm(p.GetPosition().x), mm(p.GetPosition().y))
        points.setdefault("F.Cu", set()).add(c)
        if p.GetDrillSize().x > 0:                           # a pad with a hole reaches every layer, like a via
            vias.append(c)
            points.setdefault("B.Cu", set()).add(c)
            join(("F.Cu", c), ("B.Cu", c), 0.0)
        for q in list(points["F.Cu"]):                       # a track end or via anywhere on the pad is joined to its centre
            if q != c and p.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(q[0]), pcbnew.FromMM(q[1]))):
                join(("F.Cu", c), ("F.Cu", q), math.dist(c, q))
    for layer, a, b, width in segments:                      # along each track, joining everything that lies on it
        length = math.dist(a, b)
        on = []
        for q in points[layer]:
            t = 0.0 if length == 0 else ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / length ** 2
            t = min(1.0, max(0.0, t))
            if math.dist(q, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))) <= width / 2 + 0.005:
                on.append((t, q))
        on.sort()
        for (t0, q0), (t1, q1) in zip(on, on[1:]):
            join((layer, q0), (layer, q1), math.dist(q0, q1))
    if has_plane:                                            # through the plane: straight from via to via
        close = [v for v in set(vias) if math.dist(v, start) < plane_reach]
        for i, v in enumerate(close):
            for w in close[i + 1:]:
                join(("F.Cu", v), ("F.Cu", w), math.dist(v, w))
    found, queue = {}, [(0.0, ("F.Cu", tuple(start)))]
    while queue:
        d, node = heapq.heappop(queue)
        if node in found:
            continue
        found[node] = d
        for other, step in edges.get(node, ()):
            if other not in found:
                heapq.heappush(queue, (d + step, other))
    return found


def circuit_parts():
    """circuit.py's list of parts: (group, reference, symbol, value, footprint, {pin: net}, datasheet, note)."""
    import circuit
    return circuit.PARTS


def measure(board, chip_value="DRV8353RS"):
    """One row per capacitor: (datasheet name, reference, [(net, pin name, pin numbers, mm, how measured), one per end])."""
    import circuit
    names = {}
    for row in csv.reader(line for line in open(HERE / "pins" / "DRV8353RS.csv") if not line.startswith("#")):
        names.setdefault(row[1], []).append(row[0])
    chip = next(f for f in board.GetFootprints() if f.GetValue() == chip_value)
    chip_nets = next(nets for g, r, _, value, _, nets, _, _ in circuit.PARTS if value == chip_value)
    ground_vias = [t.GetPosition() for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() in GROUNDS]
    ground_vias += [p.GetPosition() for f in board.GetFootprints() for p in f.Pads() if p.GetNetname() in GROUNDS and p.GetDrillSize().x > 0]
    rows = []
    for name, pins in WANTED.items():
        found = [(r, nets) for g, r, _, _, _, nets, _, note in circuit.PARTS if g == "driver" and r.startswith("C") and note.split(",")[0] == name]
        pin_nets = [chip_nets[names[p][0]] for p in pins]
        if len(found) != 1 or sorted(found[0][1].values()) != sorted(pin_nets):
            raise ValueError(f"{name}: circuit.py should have one capacitor with this note across {pins} = {pin_nets}; found {found}")
        cap = board.FindFootprintByReference(found[0][0])
        ends = []
        for pin, net in zip(pins, pin_nets):
            pad = next(p for p in cap.Pads() if p.GetNetname() == net)
            at = (mm(pad.GetPosition().x), mm(pad.GetPosition().y))
            if net in GROUNDS:
                d = min(math.hypot(mm(pad.GetPosition().x - v.x), mm(pad.GetPosition().y - v.y)) for v in ground_vias)
                ends.append((net, pin, names[pin], d, "to a ground via"))
                continue
            reach = copper_distances(board, net, at)
            targets = [(mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in chip.Pads() if p.GetNumber() in names[pin]]
            d = min((reach.get(("F.Cu", t), 999.0) for t in targets), default=999.0)     # 999: no copper joins them at all
            ends.append((net, pin, names[pin], d, "along the copper"))
        rows.append((name, found[0][0], ends))
    return rows


if __name__ == "__main__":
    for name, ref, ends in measure(pcbnew.LoadBoard(str(HERE / "kicad" / "channel.kicad_pcb"))):
        print(f"{name:6} {ref:4} " + "; ".join(f"{pin} (pin {'/'.join(nums)}, net {net}) {d:.1f} mm {how}" for net, pin, nums, d, how in ends))
