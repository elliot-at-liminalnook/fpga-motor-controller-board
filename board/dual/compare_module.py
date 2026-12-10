#!/usr/bin/env python3
"""Compare this board's idea of the FPGA module with Sipeed's own KiCad file for a base board.

Sipeed publishes "Tang_Primer_25K_Footprint.kicad_pcb": the two sockets as a base board must carry them, each pad
with its net, and each FPGA net named after its ball ("/L9_IOT31A_40P" is ball L9). This script reads it with KiCad's
own Python module and checks three things against circuit.py and this board's footprint:

  a. every one of the 120 pads: the FPGA ball, or ground, 5 V, a bank supply, the module's own outputs, the camera
     link: the same as circuit.MODULE_IO and circuit.MODULE_OTHER say;
  b. pin 1 and pin 2 of each socket are where this board's footprint has them (pin 1 at the left end of the upper
     row seen from the top of the base board), both sockets the same way round;
  c. the placement written in circuit.py's comment: the same x, centres 13.97 mm apart, J2 on the side of J1's odd row.

The file is NOT in git (docs/datasheets/ is kept out). Fetch it from Sipeed's download site, folder
TANG/Primer_25K/06_PCB_Lib/KICAD (Tang_Primer_25K_Footprint.kicad_pcb), and save it as
docs/datasheets/sipeed_tang_primer_25k/footprint.kicad_pcb. The copy compared on 2026-12-10 has SHA-256 9c671592607feb27...
Without the file this script says so and passes nothing: check.py prints it as SKIPPED, not as a pass.

NOT covered: that Sipeed's file is right about the module; the module's outline and holes (read by eye from Sipeed's
dimension drawing and DXF); anything about a board of ours, since none is laid out.
"""
import hashlib
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
FILE = HERE.parent.parent / "docs" / "datasheets" / "sipeed_tang_primer_25k" / "footprint.kicad_pcb"
SHA = "9c671592607feb27"
OURS = HERE / "dual.pretty" / "Hirose_DF40C-60DS-0.4V_51.kicad_mod"


def expected(circuit, c, p):
    """What circuit.py says pad p of connector c is: an FPGA ball, or a kind of supply pin."""
    if (c, p) in circuit.MODULE_IO:
        return circuit.MODULE_IO[(c, p)][0]
    return next(what for (cc, what), pins in circuit.MODULE_OTHER.items() if cc == c and p in pins)


def kind(net):
    """Sipeed's net name, reduced to the same words."""
    net = net.lstrip("/").replace("{slash}", "/")
    ball = re.match(r"([A-L]\d{1,2})_", net)
    if ball:
        return ball.group(1)
    if net in ("GND",):
        return net
    if net == "+5V":
        return "VDD_5V0 Input"
    if net.startswith("VDD_"):                   # the module's own 1.8, 2.5 and 3.3 V
        return net + " Output"
    if net.startswith("VCCIO"):
        return net + " Input"
    return net.replace("M0_", "MIPI_")           # the camera link: Sipeed's file says M0_D3_P where its specification says MIPI_D3_P


def compare():
    """A list of (passed, text) lines, or None if Sipeed's file is not there."""
    if not FILE.exists():
        return None
    import pcbnew
    import circuit
    lines = []
    digest = hashlib.sha256(FILE.read_bytes()).hexdigest()[:16]
    board = pcbnew.LoadBoard(str(FILE))
    mm = pcbnew.ToMM
    pads = {}
    for fp in board.GetFootprints():
        if fp.GetReference() in ("J1", "J2"):
            pads[fp.GetReference()] = {int(p.GetNumber()): (round(mm(p.GetPosition().x), 4), round(mm(p.GetPosition().y), 4), p.GetNetname(), fp.GetLayerName()) for p in fp.Pads()}
    differ = []
    for c in ("J1", "J2"):
        for p in range(1, 61):
            want, got = expected(circuit, c, p), kind(pads[c][p][2])
            if want != got:
                differ.append((c, p, want, got))
    lines.append((not differ and all(len(v) == 60 for v in pads.values()),
                  f"all 120 pads of Sipeed's own base-board file (SHA-256 {digest}{'' if digest == SHA else ', NOT the copy compared on 2026-12-10'}) "
                  f"carry what circuit.py says: {len(circuit.MODULE_IO)} FPGA balls, the rest supplies, grounds and camera pins ({differ[:6]})"))
    ours = dict((n, (float(x), float(y))) for n, x, y in re.findall(r'\(pad "(\d+)" smd rect\s*\(at ([-\d.]+) ([-\d.]+)\)', OURS.read_text()))
    same_way = []
    for c in ("J1", "J2"):
        xs, ys = [v[0] for v in pads[c].values()], [v[1] for v in pads[c].values()]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        for n in ("1", "2", "59", "60"):
            sx, sy = pads[c][int(n)][0] - cx, pads[c][int(n)][1] - cy
            same_way.append(abs(sx - ours[n][0]) < 0.02 and abs(sy - ours[n][1]) < 0.02 and pads[c][int(n)][3] == "F.Cu")
    lines.append((all(same_way), "pins 1, 2, 59 and 60 of each socket are where this board's footprint has them, within 0.02 mm, seen from the top of the base board"))
    centre = {c: ((min(v[0] for v in pads[c].values()) + max(v[0] for v in pads[c].values())) / 2,
                  (min(v[1] for v in pads[c].values()) + max(v[1] for v in pads[c].values())) / 2) for c in pads}
    dx, dy = centre["J2"][0] - centre["J1"][0], centre["J2"][1] - centre["J1"][1]
    odd_side = pads["J1"][1][1] - centre["J1"][1]                # J1's odd row is on this side of its centre (negative: up)
    lines.append((abs(dx) < 0.001 and abs(abs(dy) - 13.97) < 0.001 and dy * odd_side > 0,
                  f"the placement written in circuit.py: J2's centre {dx:+.4f} mm along and {dy:+.4f} mm across from J1's, on the side of J1's odd row"))
    return lines


if __name__ == "__main__":
    result = compare()
    if result is None:
        print(f"  SKIPPED  {FILE} is not there (it is out of git): nothing compared")
        sys.exit(0)
    for passed, text in result:
        print(f"  {'PASS' if passed else 'FAIL'}  {text}")
    sys.exit(0 if all(p for p, _ in result) else 1)
