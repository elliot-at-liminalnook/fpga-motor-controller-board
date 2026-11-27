#!/usr/bin/env python3
"""Writes the project's own footprints into channel.pretty/. Run it again after changing a number here.

A footprint is the copper pattern a part is soldered to. KiCad's library has thousands, but two of
ours did not match the maker's drawing, and a third (the current amplifier's) was close but not TI's (../reviews/footprint-and-pin-review.md, findings 2 and 4):
the MOSFET's was drawn for Infineon's package and the gate driver's for an Analog Devices one.
These two follow TI's own "land pattern" (the maker's suggested footprint) instead.

Every dimension below is in mm and carries the datasheet page it was read from (PDF page numbers).
check.py section 6 holds the same numbers typed a second time and compares them with the board.

Words: a "pad" or "land" is one piece of copper. "Paste" is the solder paste printed through a steel
stencil before the parts are placed; the stencil's openings are often smaller than the pads.
"Courtyard" is the area no other part may enter. "Pitch" is the distance from one pin to the next.

Not covered: the solder mask opening is KiCad's default round each pad, not taken from the drawings,
and nothing here has been soldered. Both footprints need the owner's eye before any order.
"""
import pathlib

LIBRARY = pathlib.Path(__file__).parent / "channel.pretty"
FET_NAME = "TI_Q5B_SON-8_5x6mm_P1.27mm"                       # for the CSD19532Q5B
DRV_NAME = "QFN-48-1EP_7x7mm_P0.5mm_EP4.6x4.975mm_TI_RGZ0048L"  # for the DRV8353RS; layout.py looks for names starting "QFN-48"
AMP_NAME = "TI_PW0008A_TSSOP-8_4.4x3mm_P0.65mm"               # for the INA240A1 current amplifiers

# ---- CSD19532Q5B: TI SLPS414B page 9, section 7.2 "Recommended PCB Pattern"
# The drawing shows the big drain pad on the left and pins 4..1 on the right. Here it is turned half
# a turn, so pins 1 to 4 run down the left with pin 1 at the top, as on page 1's "Top View" and as in
# KiCad's symbol. Pads 1 to 3 are the source, 4 the gate, 5 the drain (pins 5 to 8 and the metal underneath).
FET_PITCH = 1.270          # p9: "1.270 (0.050)" between small pads
FET_SMALL_LONG = 1.372     # p9: "(0.054) 1.372", a source or gate pad along the lead
FET_SMALL_WIDE = 0.710     # p9: "0.710 (0.028)", a source or gate pad across the lead
FET_GAP = 1.100            # p9: "(0.043) 1.100", clear space between the small pads and the drain pad
FET_DRAIN_LONG = 4.440     # p9: "(0.175) 4.440", the drain pad from its inner edge to the tips of its four fingers
FET_DRAIN_WIDE = 4.520     # p9: "(0.178) 4.520", the drain pad across
FET_CENTRE_TO_TIPS = 3.456  # p9: "(0.136) 3.456", centre line to the finger tips
FET_CENTRE_TO_INNER = 0.984  # p9: "(0.039) 0.984", centre line to the drain pad's inner edge
FET_FINGER_LONG = 0.590    # p9: "(0.023) 0.590", how far each of the four drain fingers sticks out
FET_FINGER_WIDE = 0.710    # p9: "(0.028) 0.710", a finger across
FET_NOTCH = 0.560          # p9: "0.560 (0.022)", the bare gap between two fingers (0.710 + 0.560 = the 1.270 pitch)
# TI SLPS414B page 9, section 7.3 "Recommended Stencil Pattern" (paste openings), left to right on the drawing:
FET_PASTE_FINGER = (0.766, 0.508)   # p9: "0.766" by "0.508 x4", one opening on each drain finger
FET_PASTE_GAP_1 = 0.286             # p9: "(0.011) 0.286", from those to the first column of large openings
FET_PASTE_LARGE = (1.294, 0.746)    # p9: "1.294 x8" by "0.746 x 8", two columns of four on the drain pad
FET_PASTE_GAP_2 = 0.350             # p9: "(0.014) 0.350", between the two columns
FET_PASTE_ROW_GAP = 0.300           # p9: "0.300 (0.012)", between two rows
FET_PASTE_GAP_3 = 1.525             # p9: "(0.060) 1.525", from the second column to the small pads' openings
FET_PASTE_SMALL = (1.072, 0.562)    # p9: "1.072" by "0.562 x 4", one opening on each source or gate pad
FET_PASTE_OVERALL = 6.586           # p9: "(0.259) 6.586", first opening's edge to last opening's edge
# TI SLPS414B page 8, section 7.1 "Q5B Package Dimensions" (the part itself, for the outline only)
FET_BODY_E1 = 6.00         # p8: E1 nominal, lead tip to lead tip
FET_BODY_D1 = 5.00         # p8: D1 nominal, across

# ---- DRV8353RS: TI SLVSDY6A page 95, "Example board layout", package RGZ0048L (drawing 4223465/B)
DRV_PITCH = 0.5            # p95: "44X (0.5)"
DRV_PIN_LONG = 0.6         # p95: "48X (0.6)"
DRV_PIN_WIDE = 0.24        # p95: "48X (0.24)"
DRV_PIN_RADIUS = 0.05      # p95: "(R0.05) TYP", the pin lands' rounded corners
DRV_ROW_TO_ROW = 6.8       # p95: "(6.8)", centre of one row of lands to the centre of the opposite row
DRV_EP_X = 4.6             # p95: "(4.6)"; p94 gives the part's own metal as 4.6 +/- 0.1
DRV_EP_Y = 4.975           # p95: "(4.975)"; p94: 4.975 +/- 0.1
DRV_EP_OFFSET = 0.188      # p94 and p95: "(0.188)", the centre pad sits this far off the package centre, towards pins 13 to 24
DRV_VIA_HOLE = 0.2         # p95: "(dia 0.2) TYP VIA". Note 5 on p95: vias are optional; if used, at the places shown
DRV_VIA_PAD = 0.5          # no reference, design decision: the copper ring KiCad's footprint used round the same 0.2 mm hole
DRV_VIA_X = (0.74, 0.74 + 1.31)     # p95: "(0.74)" from the centre line, then "(1.31) TYP" further out
DRV_VIA_Y = (0.786, 0.786 + 1.45)   # p95: "(0.786) TYP" from the PAD centre line, then "(1.45) TYP" further out
# TI SLVSDY6A page 96, "Example stencil design": nine openings on the centre pad, 69 % of its area
DRV_PASTE = (1.28, 1.37)   # p96: "9X (1.28)" by "9X (1.37)"
DRV_PASTE_PITCH = (1.48, 1.57)      # p96: "(1.48) TYP" and "(1.57) TYP", centred on the pad's own centre line
DRV_BODY = 7.0             # p94: 6.9 to 7.1 both ways


# ---- INA240A1PW: TI SBOS662C, package PW0008A. Land pattern page 37, stencil page 38, outline page 36.
# KiCad's own TSSOP-8 (Package_SO) puts the rows 5.725 mm apart with 1.475 x 0.4 pads; TI's drawing says 5.8 and 1.5 x 0.45.
AMP_PITCH = 0.65           # p37: "6X (0.65)"
AMP_PAD_LONG = 1.5         # p37: "8X (1.5)"
AMP_PAD_WIDE = 0.45        # p37: "8X (0.45)"
AMP_PAD_RADIUS = 0.05      # p37: "(R0.05) TYP"
AMP_ROW_TO_ROW = 5.8       # p37: "(5.8)", centre of one row of pads to the centre of the other (read on the drawing, by eye)
AMP_BODY = (4.4, 3.0)      # p36: body 4.3 to 4.5 across the leads, 2.9 to 3.1 along them; nominal taken
AMP_SPAN = 6.4             # p36: 6.2 to 6.6, lead tip to lead tip; nominal taken
# p38: the stencil openings are the same 1.5 x 0.45 as the pads, so paste is printed on the whole pad.


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def pad(number, kind, shape, x, y, w, h, layers, extra=""):
    layer_text = " ".join(f'"{name}"' for name in layers)
    return f'\t(pad "{number}" {kind} {shape}\n\t\t(at {f(x)} {f(y)})\n\t\t(size {f(w)} {f(h)})\n{extra}\t\t(layers {layer_text})\n\t)\n'


def line(x0, y0, x1, y1, layer, width):
    return (f'\t(fp_line\n\t\t(start {f(x0)} {f(y0)})\n\t\t(end {f(x1)} {f(y1)})\n\t\t(stroke\n\t\t\t(width {width})\n\t\t\t(type solid)\n\t\t)\n'
            f'\t\t(layer "{layer}")\n\t)\n')


def box(x0, y0, x1, y1, layer, width):
    return line(x0, y0, x1, y0, layer, width) + line(x1, y0, x1, y1, layer, width) + line(x1, y1, x0, y1, layer, width) + line(x0, y1, x0, y0, layer, width)


def text(kind, value, y, layer):
    return (f'\t(property "{kind}" "{value}"\n\t\t(at 0 {f(y)} 0)\n\t\t(layer "{layer}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n'
            f'\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)\n')


def footprint(name, description, half_x, half_y, body_x, body_y, pads):
    """The wrapper every footprint needs: names, the part's outline, the courtyard, a pin 1 mark."""
    out = f'(footprint "{name}"\n\t(version 20241229)\n\t(generator "board/channel/footprints.py")\n\t(layer "F.Cu")\n\t(descr "{description}")\n'
    out += text("Reference", "REF**", -half_y - 1.0, "F.SilkS") + text("Value", name, half_y + 1.0, "F.Fab")
    out += "\t(attr smd)\n"
    out += box(-body_x / 2, -body_y / 2, body_x / 2, body_y / 2, "F.Fab", 0.1)             # the part itself
    out += box(-half_x, -half_y, half_x, half_y, "F.CrtYd", 0.05)                          # 0.25 mm outside copper and body
    out += line(-half_x, -half_y - 0.15, -half_x + 1.0, -half_y - 0.15, "F.SilkS", 0.12)   # a printed dash at the pin 1 corner
    return out + pads + ")\n"


def mosfet():
    cu, paste = ("F.Cu", "F.Mask"), ("F.Paste",)
    rows = [(i - 1.5) * FET_PITCH for i in range(4)]            # pin 1 at the top
    small_x = -(FET_CENTRE_TO_TIPS - FET_SMALL_LONG / 2)        # the pattern is the same width each side of the centre line
    assert abs(FET_CENTRE_TO_INNER + FET_GAP + FET_SMALL_LONG - FET_CENTRE_TO_TIPS) < 1e-6, "p9's figures should add up across"
    assert abs(FET_CENTRE_TO_TIPS + FET_CENTRE_TO_INNER - FET_DRAIN_LONG) < 1e-6
    assert abs(3 * FET_PITCH + FET_FINGER_WIDE - FET_DRAIN_WIDE) < 1e-6 and abs(FET_FINGER_WIDE + FET_NOTCH - FET_PITCH) < 1e-6
    pads = "".join(pad(i + 1, "smd", "rect", small_x, y, FET_SMALL_LONG, FET_SMALL_WIDE, cu) for i, y in enumerate(rows))
    # The drain: one solid rectangle, then four fingers. Each finger pad reaches 0.2 mm back into the
    # rectangle so KiCad sees them as one piece of copper; the outline of the whole is TI's.
    solid = FET_DRAIN_LONG - FET_FINGER_LONG
    pads += pad(5, "smd", "rect", -FET_CENTRE_TO_INNER + solid / 2, 0, solid, FET_DRAIN_WIDE, cu)
    lap = 0.2
    for y in rows:
        pads += pad(5, "smd", "rect", FET_CENTRE_TO_TIPS - (FET_FINGER_LONG + lap) / 2, y, FET_FINGER_LONG + lap, FET_FINGER_WIDE, cu)
    # paste openings, placed from the finger tips inward exactly as p9 section 7.3 dimensions them
    widths = (FET_PASTE_FINGER[0], FET_PASTE_GAP_1, FET_PASTE_LARGE[0], FET_PASTE_GAP_2, FET_PASTE_LARGE[0], FET_PASTE_GAP_3, FET_PASTE_SMALL[0])
    assert abs(sum(widths) - FET_PASTE_OVERALL) < 0.002, "p9's stencil figures should add up to the overall 6.586"
    x = FET_PASTE_OVERALL / 2
    large_rows = [(i - 1.5) * (FET_PASTE_LARGE[1] + FET_PASTE_ROW_GAP) for i in range(4)]
    for i, w in enumerate(widths):
        centre = x - w / 2
        if i == 0:
            pads += "".join(pad("", "smd", "rect", centre, y, w, FET_PASTE_FINGER[1], paste) for y in rows)
        elif i in (2, 4):
            pads += "".join(pad("", "smd", "rect", centre, y, w, FET_PASTE_LARGE[1], paste) for y in large_rows)
        elif i == 6:
            pads += "".join(pad("", "smd", "rect", centre, y, w, FET_PASTE_SMALL[1], paste) for y in rows)
        x -= w
    return footprint(FET_NAME, "TI Q5B, SON 5 x 6 mm, for the CSD19532Q5B. Land and stencil pattern: TI SLPS414B page 9. Written by board/channel/footprints.py",
                     FET_CENTRE_TO_TIPS + 0.25, FET_BODY_D1 / 2 + 0.25, FET_BODY_E1, FET_BODY_D1, pads)


def driver():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    row, first = DRV_ROW_TO_ROW / 2, -5.5 * DRV_PITCH
    round_corners = f"\t\t(roundrect_rratio {f(DRV_PIN_RADIUS / DRV_PIN_WIDE)})\n"
    pads = ""
    for i in range(12):         # pin 1 at the top left, counting anticlockwise seen from above (p95: 1, 12, 13, 24, 25, 36, 37, 48 are marked)
        along = first + i * DRV_PITCH
        pads += pad(1 + i, "smd", "roundrect", -row, along, DRV_PIN_LONG, DRV_PIN_WIDE, cu, round_corners)      # 1..12 down the left
        pads += pad(13 + i, "smd", "roundrect", along, row, DRV_PIN_WIDE, DRV_PIN_LONG, cu, round_corners)      # 13..24 along the bottom
        pads += pad(25 + i, "smd", "roundrect", row, -along, DRV_PIN_LONG, DRV_PIN_WIDE, cu, round_corners)     # 25..36 up the right
        pads += pad(37 + i, "smd", "roundrect", -along, -row, DRV_PIN_WIDE, DRV_PIN_LONG, cu, round_corners)    # 37..48 back along the top
    # the centre pad: below the package centre by 0.188 (y grows downward, and pins 13 to 24 are the bottom row)
    pads += pad(49, "smd", "rect", 0, DRV_EP_OFFSET, DRV_EP_X, DRV_EP_Y, ("F.Cu", "F.Mask"))
    # twelve vias in it, where p95 draws them: two, four, four, two
    hole = f"\t\t(drill {f(DRV_VIA_HOLE)})\n\t\t(property pad_prop_heatsink)\n"
    for sy in (-1, 1):
        for sx in (-1, 1):
            for vx, vy in ((DRV_VIA_X[0], DRV_VIA_Y[1]), (DRV_VIA_X[0], DRV_VIA_Y[0]), (DRV_VIA_X[1], DRV_VIA_Y[0])):
                pads += pad(49, "thru_hole", "circle", sx * vx, DRV_EP_OFFSET + sy * vy, DRV_VIA_PAD, DRV_VIA_PAD, ("*.Cu",), hole).replace(
                    '\t\t(layers "*.Cu")\n', '\t\t(layers "*.Cu")\n\t\t(remove_unused_layers no)\n')
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            pads += pad("", "smd", "rect", i * DRV_PASTE_PITCH[0], DRV_EP_OFFSET + j * DRV_PASTE_PITCH[1], DRV_PASTE[0], DRV_PASTE[1], ("F.Paste",))
    reach = row + DRV_PIN_LONG / 2 + 0.25
    return footprint(DRV_NAME, "TI RGZ0048L, 48-pin VQFN 7 x 7 mm, for the DRV8353RS. Land pattern: TI SLVSDY6A page 95, stencil page 96. Written by board/channel/footprints.py",
                     reach, reach, DRV_BODY, DRV_BODY, pads)


def amplifier():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    round_corners = f"\t\t(roundrect_rratio {f(AMP_PAD_RADIUS / AMP_PAD_WIDE)})\n"
    pads = ""
    for i in range(4):          # pin 1 at the top left, 1 to 4 down the left, 5 to 8 up the right (p37)
        along = (i - 1.5) * AMP_PITCH
        pads += pad(1 + i, "smd", "roundrect", -AMP_ROW_TO_ROW / 2, along, AMP_PAD_LONG, AMP_PAD_WIDE, cu, round_corners)
        pads += pad(8 - i, "smd", "roundrect", AMP_ROW_TO_ROW / 2, along, AMP_PAD_LONG, AMP_PAD_WIDE, cu, round_corners)
    return footprint(AMP_NAME, "TI PW0008A, TSSOP-8, for the INA240A1. Land pattern: TI SBOS662C page 37, stencil page 38. Written by board/channel/footprints.py",
                     AMP_ROW_TO_ROW / 2 + AMP_PAD_LONG / 2 + 0.25, AMP_BODY[1] / 2 + 0.25, AMP_BODY[0], AMP_BODY[1], pads)


if __name__ == "__main__":
    LIBRARY.mkdir(exist_ok=True)
    for name, body in ((FET_NAME, mosfet()), (DRV_NAME, driver()), (AMP_NAME, amplifier())):
        (LIBRARY / f"{name}.kicad_mod").write_text(body)
        print(f"wrote {LIBRARY.name}/{name}.kicad_mod")
