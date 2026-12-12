#!/usr/bin/env python3
"""Cross-check the fixture contact list against KiCad. Emit fixture CSV and top-side map."""
import argparse
import csv
import math
from pathlib import Path

import pcbnew as pcb
import circuit

HERE = Path(__file__).resolve().parent


def contacts(board):
    expected = {ref: nets["1"] for _, ref, lib, _, _, nets, _, _ in circuit.PARTS
                if lib == "Connector:TestPoint"}
    pads = [f for f in board.GetFootprints() if f.GetReference().startswith("TP")]
    assert len(pads) == len(expected) == 38 and {f.GetReference() for f in pads} == expected.keys()
    rows = []
    for f in sorted(pads, key=lambda f: int(f.GetReference()[2:])):
        r = f.GetReference()
        pad, = f.Pads()
        layers = pad.GetLayerSet()
        assert pad.GetNetname() == expected[r], r
        assert f.GetAttributes() & pcb.FP_EXCLUDE_FROM_POS_FILES, r
        assert layers.Contains(pcb.F_Cu) and layers.Contains(pcb.F_Mask), r
        assert not layers.Contains(pcb.F_Paste) and not layers.Contains(pcb.B_Cu), r
        assert pad.GetShape() == pcb.PAD_SHAPE_CIRCLE and tuple(pad.GetSize()) == (1000000, 1000000), r
        x, y = (pcb.ToMM(v) for v in pad.GetPosition())
        for prev, _, px, py in rows:
            assert math.hypot(x-px, y-py) >= 2.54, (prev, r)
        rows.append((r, expected[r], x, y))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    opt = ap.parse_args()
    board = pcb.LoadBoard(str(HERE / "kicad/dual.kicad_pcb"))
    rows = contacts(board)
    header = """# Low-voltage fixture map

Viewed from the component side with the bulk capacitors toward the top.
Use the upper left of the board outline as zero. X increases to the
right and Y down. Coordinates are millimetres at pad centres. All 38
contacts are 1 mm round, exposed on the front and omitted from the
paste and placement files. Use coordinates where silk labels are absent.

Verify alignment and probe travel on an unpowered sample. Check fixture
clearance with both sockets populated. Use high impedance, low capacitance
measurement inputs. These points share local power ground. Keep the
isolated CAN return separate. No contact here is an injection port.
See [bring-up](BRINGUP.md) for stage limits and [trip checks](TRIP.md)
for threshold and settling assumptions.

| Pad | Net | X (mm) | Y (mm) |
|---|---|---:|---:|
"""
    doc = header + "".join(f"| {r} | `{net}` | {x:.3f} | {y:.3f} |\n" for r, net, x, y in rows)
    path = HERE / "TEST-POINTS.md"
    if opt.write:
        path.write_text(doc)
    if path.read_text() != doc:
        raise SystemExit("Fixture map differs from PCB. Inspect before regenerating with --write.")
    opt.out.mkdir(parents=True, exist_ok=True)
    with (opt.out / "fixture.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("Reference", "Net", "X_mm_right", "Y_mm_down"))
        writer.writerows(rows)
    print("PASS 38 fixture pads match circuit, coordinates, layers and spacing")


if __name__ == "__main__":
    main()
