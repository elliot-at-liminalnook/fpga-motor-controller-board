"""Turn a maker's KiCad board into copper bitmaps, plated holes and part positions.

Runs once with the system Python that has KiCad's pcbnew module. Everything else reads the .npz.
  python3 studies/thermal/extract.py x1
The bitmaps are derived from mjbots moteus hardware files, Apache-2.0, pinned in vendor.lock.
SPDX-License-Identifier: Apache-2.0
"""
import hashlib, json, pathlib, sys
import numpy as np
import pcbnew
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FINE = 0.05                    # mm per bitmap pixel
BOARDS = {"x1": ("vendor/moteus/hw/x1/r1/moteus_x1.kicad_pcb", ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"], "R23"),
          "r5": ("vendor/moteus/hw/r5/moteus_r5.kicad_pcb", ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"], "R25"),
          "c1": ("vendor/moteus/hw/c1/r1.2/moteus_c1.kicad_pcb", ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"], "R20")}


def rings(poly):
    for i in range(poly.OutlineCount()):
        yield [poly.Outline(i)] + [poly.Hole(i, j) for j in range(poly.HoleCount(i))]


def paint(poly, origin, shape):
    """Fill polygons, holes left open. Even-odd handled by painting each outline then its holes."""
    img = Image.new("1", shape[::-1])
    for group in rings(poly):
        one = Image.new("1", shape[::-1]); d = ImageDraw.Draw(one)
        for k, chain in enumerate(group):
            pts = [((chain.CPoint(i).x / 1e6 - origin[0]) / FINE - .5,
                    (chain.CPoint(i).y / 1e6 - origin[1]) / FINE - .5) for i in range(chain.PointCount())]
            if len(pts) > 2:
                d.polygon(pts, fill=0 if k else 1, outline=0 if k else 1)
        img.paste(1, mask=one)
    return np.array(img, dtype=bool)


def main(name):
    rel, fets, therm = BOARDS[name]
    path = ROOT / rel
    b = pcbnew.LoadBoard(str(path))
    edge = pcbnew.SHAPE_POLY_SET(); assert b.GetBoardPolygonOutlines(edge, False)
    bb = edge.BBox(); origin = (bb.GetX() / 1e6, bb.GetY() / 1e6)
    shape = (round(bb.GetHeight() / 1e6 / FINE), round(bb.GetWidth() / 1e6 / FINE))
    outline = paint(edge, origin, shape)
    layers = [l for l in b.GetEnabledLayers().CuStack()]
    err = 5000
    maps = []
    for l in layers:
        p = pcbnew.SHAPE_POLY_SET()
        for z in b.Zones():
            if not z.GetIsRuleArea() and z.IsOnLayer(l):
                p.Append(z.GetFilledPolysList(l))
        for t in b.GetTracks():
            if t.IsOnLayer(l):
                t.TransformShapeToPolygon(p, l, 0, err, pcbnew.ERROR_INSIDE)
        for f in b.GetFootprints():
            for pad in f.Pads():
                if pad.IsOnLayer(l) and pad.GetNumber() != "":
                    pad.TransformShapeToPolygon(p, l, 0, err, pcbnew.ERROR_INSIDE)
        maps.append(paint(p, origin, shape) & outline)
    maps = np.array(maps)
    # Plated holes. A layer counts as joined when copper continues just outside the hole's own land.
    holes = []; tally = []
    fills = {}                     # (net, layer) -> filled zones, so a neighbouring net never counts as joined
    for z in b.Zones():
        if not z.GetIsRuleArea():
            for l in layers:
                if z.IsOnLayer(l):
                    fills.setdefault((z.GetNetCode(), l), []).append(z.GetFilledPolysList(l))
    def add(pos, drill, land, net):
        x, y = pos.x / 1e6 - origin[0], pos.y / 1e6 - origin[1]
        a = np.linspace(0, 2 * np.pi, 48, endpoint=False); r = land / 2 + .08
        c = np.clip(((x + r * np.cos(a)) / FINE).astype(int), 0, shape[1] - 1)
        s = np.clip(((y + r * np.sin(a)) / FINE).astype(int), 0, shape[0] - 1)
        pts = [pcbnew.VECTOR2I(int((x + r * np.cos(q) + origin[0]) * 1e6), int((y + r * np.sin(q) + origin[1]) * 1e6)) for q in a[::4]]
        own = [any(p.Contains(q) for p in fills.get((net, l), []) for q in pts) for l in layers]
        joined = maps[:, s, c].mean(axis=1) > .2
        tally.append((int(joined.sum()), int(sum(own))))
        joined = np.array(own)
        holes.append([x, y, drill, sum(1 << i for i, j in enumerate(joined) if j)])
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            add(t.GetPosition(), t.GetDrillValue() / 1e6, t.GetWidth(pcbnew.F_Cu) / 1e6, t.GetNetCode())
    for f in b.GetFootprints():
        for pad in f.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                add(pad.GetPosition(), pad.GetDrillSize().x / 1e6, min(pad.GetSizeX(), pad.GetSizeY()) / 1e6, pad.GetNetCode())
    parts = {}
    for f in b.GetFootprints():
        box = f.GetBoundingBox(False)
        parts[f.GetReference()] = dict(value=f.GetValue(), back=f.IsFlipped(),
            box=[round(v, 3) for v in (box.GetX() / 1e6 - origin[0], box.GetY() / 1e6 - origin[1],
                 box.GetWidth() / 1e6, box.GetHeight() / 1e6)],
            pads=[[p.GetNumber(), p.GetNetname(), round(p.GetPosition().x / 1e6 - origin[0], 3),
                   round(p.GetPosition().y / 1e6 - origin[1], 3), round(p.GetBoundingBox().GetWidth() / 1e6, 3),
                   round(p.GetBoundingBox().GetHeight() / 1e6, 3)] for p in f.Pads() if p.GetNumber()])
    meta = dict(board=rel, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), fine_mm=FINE,
                layers=[b.GetLayerName(l) for l in layers], fets=fets, thermistor=therm, parts=parts,
                copper_mm2=[round(float(m.sum()) * FINE ** 2, 1) for m in maps],
                board_mm2=round(float(outline.sum()) * FINE ** 2, 1), kicad=pcbnew.Version())
    np.savez_compressed(HERE / f"board_{name}.npz", maps=np.packbits(maps, axis=-1), outline=np.packbits(outline, axis=-1),
                        shape=np.array(shape), holes=np.array(holes), meta=np.array(json.dumps(meta)))
    print(json.dumps({k: v for k, v in meta.items() if k != "parts"}, indent=1), len(holes), "holes")
    print("layers with any copper near a hole / with the hole's own net", np.mean(tally, axis=0))
    print("joined layers per hole", np.bincount([bin(int(h[3])).count("1") for h in holes]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "x1")
