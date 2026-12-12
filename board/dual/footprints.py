#!/usr/bin/env python3
"""Writes the two-channel board's own footprints into dual.pretty/. Run it again after changing a number here.

A footprint is the copper pattern a part is soldered to. Three parts of this board have none in KiCad's library:
  - the module's socket, Hirose DF40C-60DS-0.4V(51): the library has no 60-pin DF40;
  - the battery fuse, Bel Fuse 0ACH;
  - the 12 V regulator's coil, Bourns SRR1208 (since 2026-12-10).

Every dimension is in mm and carries the page it was read from. The documents are in docs/datasheets/ (out of git) and
are logged in ../datasheet-log.md, "The two-channel board: the last five (2026-12-10)":
    HRS   = Hirose "DF40 Series" catalogue, dated Dec.1.2026 on its pages (hirose_df40.pdf); PDF page numbers
    SIPFP = Sipeed's own KiCad file for a base board, Tang_Primer_25K_Footprint.kicad_pcb (sipeed_tang_primer_25k/)
    BEL   = Bel Fuse "Type 0ACH", Rev. 0ACH Apr2023 (belfuse_0ach.pdf)
    SRR   = Bourns "SRR1208 Series - Shielded High Power Inductors", REV. 01/17 (bourns_srr1208.pdf), logged under
            "The two-channel board: the fixes after lessons 17 to 20 (2026-12-10)"

check.py, part 8, reads the written files back and compares them with the same figures typed there a second time.

Words: a "pad" or "land" is one piece of copper. "Pitch" is the distance from one pin to the next. "Paste" is the
solder paste printed through a steel stencil before the parts are placed. "Courtyard" is the area no other part may enter.

Not covered: nothing here has been soldered. The solder mask opening round each pad is KiCad's default, not taken
from a drawing; between pads 0.2 mm apart that matters and belongs to the board's rules, which do not exist yet.
"""
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).parent
# The channel board's helpers, so that a pad is written one way in the whole project. Loaded by path, because that
# file has the same name as this one.
_spec = importlib.util.spec_from_file_location("channel_footprints", HERE.parent / "channel" / "footprints.py")
_channel = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_channel)
box, f, line, pad, text = _channel.box, _channel.f, _channel.line, _channel.pad, _channel.text

LIBRARY = HERE / "dual.pretty"

# ---- Hirose DF40C-60DS-0.4V(51): HRS page 8, "Receptacle, Stacking Height 1.5mm", "Recommended PCB Pattern",
# the left drawing, "DF40C (No Retention Tab)", and the table's row for this part.
DF40_NAME = "Hirose_DF40C-60DS-0.4V_51"
DF40_POSITIONS = 60        # p8 table: "No. of Pos." 60
DF40_PITCH = 0.4           # p8: "P=0.4±0.02"
DF40_B = 11.6              # p8 table, column B: first pad's centre to the last pad's, along a row (29 x 0.4)
DF40_PAD_WIDE = 0.2        # p8: "0.2±0.02", a pad across
DF40_OUTER = 3.78          # p8: "3.78 +0.05/0", outer end of one row's pads to the outer end of the other's
DF40_INNER = 2.38          # p8: "2.38 0/-0.05", inner end to inner end
DF40_PAD_LONG = (DF40_OUTER - DF40_INNER) / 2        # 0.70: a pad along its lead
DF40_ROW_TO_ROW = (DF40_OUTER + DF40_INNER) / 2      # 3.08: one row's pad centres to the other's
DF40_INSULATION = 1.5      # p8: "1.5 Max." across the middle, with note 3: the hatched part "is insulation area".
#                            NOT RESOLVED what exactly that asks of the board. Read here as: between 0.75 mm and the
#                            pads' inner ends (1.19 mm) each side of the centre line, no bare copper. Drawn as two
#                            boxes on the comments layer so that whoever lays the board out sees it.
DF40_A = 14.6              # p8 table, column A: the part's length
DF40_BODY_WIDE = 2.88      # p8: "2.88±0.2", the housing across (3.38±0.2 is over the leads)
DF40_PASTE_SHARE = 0.80    # HRS p21: "Thickness : 0.12mm, Aperture Ratio : DS 80%"
DF40_PASTE = (0.18, 0.62)  # one opening: 0.18 x 0.62 = 79.7 % of 0.2 x 0.7. How the 80 % is shared between the
#                            two directions: no reference, design decision.
# WHICH PAD IS PIN 1. Hirose: "This connector has no polarity" (p8, note 4): the part does not say. Sipeed does, in
# its own base-board footprint (SIPFP): looking at the top of the base board with J2 above J1, pin 1 of each socket
# is the LEFT end of its UPPER row, pin 2 the left end of its lower row, odd numbers along the upper row and even
# along the lower. This footprint is drawn that way at 0 degrees: pin 1 at (-5.8, -1.54), pin 2 at (-5.8, +1.54).
# Sipeed's file rounds to thousandths of an inch (pitch 0.3988, rows 3.0785 apart, pads 0.2007 x 0.7010); the
# millimetre figures here are Hirose's.

# ---- Bel Fuse 0ACH: BEL page 3, "Mechanical Dimensions", "Recommended pad layout"
FUSE_NAME = "BelFuse_0ACH_12.3x4.5mm"
FUSE_OVERALL = 13.8        # p3: "13.8mm 0.543in", outer edge of one pad to the outer edge of the other
FUSE_PAD_LONG = 4.7        # p3: "4.7mm 0.185in", a pad along the fuse
FUSE_PAD_WIDE = 5.8        # p3: "5.8mm 0.228in", a pad across
FUSE_GAP = 4.4             # p3: "4.4mm 0.173in", between the pads (13.8 - 2 x 4.7)
FUSE_BODY = (12.3, 4.5)    # p3: "12.30±0.40mm" long, "4.50±0.20mm" square
# Paste: Bel gives no stencil. The openings are the pads (KiCad's default): no reference, design decision.

# ---- Bourns SRR1208: SRR page 1, "Recommended Layout" and "Product Dimensions"
COIL_NAME = "L_Bourns_SRR1208_12.7x12.7mm"
COIL_PAD_LONG = 4.0        # p1, Recommended Layout: "4.0 (.157)", a pad along the line through both pads
COIL_PAD_WIDE = 7.0        # p1: "7.0 (.276)", a pad across
COIL_GAP = 6.0             # p1: "6.0 (.236)", between the two pads. So 14.0 over all: the pads reach past the body
COIL_BODY = (12.7, 12.7)   # p1, Product Dimensions: "12.7 ± 0.3" each way; 8.5 mm tall at most
# The part's own terminals are 5.0 ± 0.2 wide and 2.3 ± 0.2 long (p1). Which end is which does not matter: a coil has
# no polarity (the drawing marks none). Paste: Bourns gives no stencil; the openings are the pads, as the fuse's.


def wrapper(name, description):
    return f'(footprint "{name}"\n\t(version 20241229)\n\t(generator "board/dual/footprints.py")\n\t(layer "F.Cu")\n\t(descr "{description}")\n'


def socket():
    cu, paste = ("F.Cu", "F.Mask"), ("F.Paste",)
    half_row, half_b = DF40_ROW_TO_ROW / 2, DF40_B / 2
    out = wrapper(DF40_NAME, "Hirose DF40C-60DS-0.4V(51), 60-pin board-to-board receptacle, 0.4 mm pitch, for Sipeed's Tang Primer 25K. Land: Hirose DF40 catalogue "
                  "page 8, DF40C (no retention tab). Pin 1: Sipeed's own base-board footprint. Written by board/dual/footprints.py")
    half_x, half_y = DF40_A / 2 + 0.25, DF40_OUTER / 2 + 0.25
    out += text("Reference", "REF**", -half_y - 1.0, "F.SilkS") + text("Value", DF40_NAME, half_y + 1.0, "F.Fab") + "\t(attr smd)\n"
    out += box(-DF40_A / 2, -DF40_BODY_WIDE / 2, DF40_A / 2, DF40_BODY_WIDE / 2, "F.Fab", 0.1)
    out += box(-half_x, -half_y, half_x, half_y, "F.CrtYd", 0.05)
    out += line(-half_x, -half_y - 0.15, -half_x + 1.0, -half_y - 0.15, "F.SilkS", 0.12)       # a printed dash at the pin 1 corner
    out += line(-half_x - 0.15, -half_y - 0.15, -half_x - 0.15, -half_y + 0.85, "F.SilkS", 0.12)
    for sign in (-1, 1):                                                                       # the insulation area, as read (see above)
        out += box(-half_b - DF40_PAD_WIDE / 2, sign * DF40_INSULATION / 2, half_b + DF40_PAD_WIDE / 2, sign * DF40_INNER / 2, "Cmts.User", 0.05)
    for i in range(DF40_POSITIONS // 2):
        x = -half_b + i * DF40_PITCH
        for number, y in ((2 * i + 1, -half_row), (2 * i + 2, half_row)):                       # odd: the upper row; even: the lower
            out += pad(number, "smd", "rect", x, y, DF40_PAD_WIDE, DF40_PAD_LONG, cu)
            out += pad("", "smd", "rect", x, y, DF40_PASTE[0], DF40_PASTE[1], paste)
    return out + ")\n"


def fuse():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    x = (FUSE_OVERALL - FUSE_PAD_LONG) / 2
    out = wrapper(FUSE_NAME, "Bel Fuse 0ACH brick fuse, 12.3 x 4.5 x 4.5 mm. Land: Bel Fuse Type 0ACH datasheet (Rev. Apr2023) page 3, recommended pad layout. "
                  "Written by board/dual/footprints.py")
    half_x, half_y = FUSE_OVERALL / 2 + 0.25, FUSE_PAD_WIDE / 2 + 0.25
    out += text("Reference", "REF**", -half_y - 1.0, "F.SilkS") + text("Value", FUSE_NAME, half_y + 1.0, "F.Fab") + "\t(attr smd)\n"
    out += box(-FUSE_BODY[0] / 2, -FUSE_BODY[1] / 2, FUSE_BODY[0] / 2, FUSE_BODY[1] / 2, "F.Fab", 0.1)
    out += box(-half_x, -half_y, half_x, half_y, "F.CrtYd", 0.05)
    out += pad(1, "smd", "rect", -x, 0, FUSE_PAD_LONG, FUSE_PAD_WIDE, cu) + pad(2, "smd", "rect", x, 0, FUSE_PAD_LONG, FUSE_PAD_WIDE, cu)
    return out + ")\n"


def coil():
    cu = ("F.Cu", "F.Mask", "F.Paste")
    x = (COIL_GAP + COIL_PAD_LONG) / 2
    out = wrapper(COIL_NAME, "Bourns SRR1208 shielded power inductor, 12.7 x 12.7 x 8.5 mm. Land: Bourns SRR1208 datasheet (REV. 01/17) page 1, recommended layout. "
                  "Written by board/dual/footprints.py")
    half_x, half_y = max(COIL_GAP / 2 + COIL_PAD_LONG, COIL_BODY[0] / 2) + 0.25, max(COIL_PAD_WIDE, COIL_BODY[1]) / 2 + 0.25
    out += text("Reference", "REF**", -half_y - 1.0, "F.SilkS") + text("Value", COIL_NAME, half_y + 1.0, "F.Fab") + "\t(attr smd)\n"
    out += box(-COIL_BODY[0] / 2, -COIL_BODY[1] / 2, COIL_BODY[0] / 2, COIL_BODY[1] / 2, "F.Fab", 0.1)
    out += box(-half_x, -half_y, half_x, half_y, "F.CrtYd", 0.05)
    out += pad(1, "smd", "rect", -x, 0, COIL_PAD_LONG, COIL_PAD_WIDE, cu) + pad(2, "smd", "rect", x, 0, COIL_PAD_LONG, COIL_PAD_WIDE, cu)
    return out + ")\n"


BULK_NAME = "TDK_B40910_Vibration_10x12.8"
def bulk():
    # TDK B40910 p5 KAL1980-6-E. Pin 1 positive, two support tabs
    # per side share that side's land. Overall span 12.7 mm.
    out = wrapper(BULK_NAME,"B40910 vibration resistant only, TDK sheet p5. Positive left.")
    out += text("Reference","REF**",-6.4,"F.SilkS")+text("Value",BULK_NAME,6.4,"F.Fab")+'\t(attr smd)\n'
    out += box(-5.15,-5.15,5.15,5.15,"F.Fab",.1)
    out += box(-6.60,-5.40,6.60,5.40,"F.CrtYd",.05)
    for i,x in ((1,-4.15),(2,4.15)):
        out += pad(i,"smd","rect",x,0,4.4,4.7,("F.Cu","F.Mask","F.Paste"))
    return out + ")\n"


if __name__ == "__main__":
    # A folder given on the command line is written instead of dual.pretty/ (since 2026-12-10, decisions.md 42 k):
    # check.py writes into a temporary folder and compares, so that running the check never changes the project's files.
    import sys
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else LIBRARY
    out.mkdir(exist_ok=True)
    for name, body in ((DF40_NAME, socket()), (FUSE_NAME, fuse()), (COIL_NAME, coil()), (BULK_NAME, bulk())):
        (out / f"{name}.kicad_mod").write_text(body)
        print(f"wrote {out.name}/{name}.kicad_mod")
