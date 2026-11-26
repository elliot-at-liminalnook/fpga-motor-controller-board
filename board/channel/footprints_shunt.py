#!/usr/bin/env python3
"""Footprints this project draws itself, written out as KiCad footprint files in channel.pretty/.

A footprint is the copper a part is soldered to. KiCad's library has generic ones, named after a case
size. A generic footprint fits no particular part: each maker asks for its own copper. Where that matters,
the footprint is generated here, and every dimension names the datasheet page it was read from.

    python3 footprints.py        writes channel.pretty/*.kicad_mod (run it again after changing a number)

Each footprint has its own function below, and its own file, so that two people adding footprints do not
touch the same lines.
"""
import pathlib

LIBRARY = pathlib.Path(__file__).parent / "channel.pretty"


def _pad(number, x, y, w, h, layers):
    return (f'\t(pad "{number}" smd rect (at {x:.3f} {y:.3f}) (size {w:.3f} {h:.3f}) '
            f'(layers {" ".join(chr(34) + l + chr(34) for l in layers)}))')


def _box(layer, x, y, width):
    return (f'\t(fp_rect (start {-x:.3f} {-y:.3f}) (end {x:.3f} {y:.3f}) (stroke (width {width}) (type solid)) '
            f'(fill no) (layer "{layer}"))')


def shunt_css2h_2512():
    """Bourns CSS2H-2512R-L500F, the 0.5 milliohm current shunt, with Kelvin sense fingers.

    Source for every number: Bourns "CSS2H-2512 Series Current Sense Resistor" datasheet, REV. 01/26, page 2
    (the drawings "Product Dimensions" and "Recommended Pad Layout", read from the rendered page).

    Why four pads for a part with two terminals. The amplifier measures the voltage across the shunt:
    30 A through 0.5 milliohm is only 15 mV. The same 30 A also flows through the board's copper on its way
    into and out of the shunt, and copper has resistance too, so there is a voltage drop along every
    millimetre of it. If the two measuring tracks join that copper anywhere other than right at the part,
    the amplifier measures the shunt PLUS a piece of copper, and reads high. The cure is called Kelvin
    sensing: the measuring tracks get their own connection, taken from the inner edge of each solder pad,
    where the current has already left the pad for the part. The amplifier's inputs draw almost no
    current, so the measuring tracks add no drop of their own.

    One thing this does not cure. The gate driver's datasheet (TI SLVSDY6A, page 45) says the SPx pin is
    also "the reference for the low-side gate driver": the short pulse of current that switches the low-side
    MOSFET returns through that same pin, so it flows in the positive measuring track. That was already so
    before this footprint (one thin track from the shunt's pad to SPx). Whether it disturbs the measurement
    or the switching has not been worked out: see ../decisions.md, decision 19.

    Pads 1 and 2 are the solder pads and carry the current. Pads 3 and 4 are two thin copper fingers that
    start at the inner edge of pads 1 and 2, in the middle of the pad's width, where the datasheet draws
    its "sense terminals". Each finger has its own net (see circuit.py), so nothing can join a measuring
    track to the power copper anywhere else: KiCad would report a short. A footprint whose pads are allowed
    to touch although their nets differ is what KiCad calls a net tie; the last line of the file says which
    pads may touch which.
    """
    name = "Shunt_Bourns_CSS2H-2512_Kelvin"
    PAD_LONG = 1.80     # mm, solder pad, along the part.            Datasheet page 2, Recommended Pad Layout: "1.80"
    PAD_WIDE = 3.40     # mm, solder pad, across the part.           Page 2, Recommended Pad Layout: "3.40" (vertical)
    PAD_GAP = 3.40      # mm, bare board between the two pads.       Page 2, Recommended Pad Layout: "3.40" (horizontal)
    BODY_LONG = 6.35    # mm, +/- 0.15, the part itself.             Page 2, Product Dimensions: "6.35 +/- 0.15"
    BODY_WIDE = 3.05    # mm, +/- 0.20.                              Page 2, Product Dimensions: "3.05 +/- 0.20"
    # The drawing shows the sense fingers but gives them no width or length. No reference, design decision:
    FINGER_WIDE = 0.30  # mm. A little wider than the 0.2 mm track that leaves it.
    FINGER_LONG = 1.00  # mm, of which 0.05 mm lies on the solder pad so that the two join. The track starts at
    OVERLAP = 0.05      # the finger's middle, 0.45 mm from the pad: further than the board's 0.2 mm clearance.
    COURTYARD = 0.25    # mm kept free round the copper for the placing machine. No reference: KiCad's usual figure.

    centre = PAD_GAP / 2 + PAD_LONG / 2                    # 2.60 mm: pad centres are 5.20 mm apart
    finger = PAD_GAP / 2 + OVERLAP - FINGER_LONG / 2       # 1.25 mm
    solder, bare = ("F.Cu", "F.Paste", "F.Mask"), ("F.Cu",)   # the fingers get no solder paste and stay under the solder mask
    half_long, half_wide = centre + PAD_LONG / 2, PAD_WIDE / 2
    text = [
        f'(footprint "{name}" (version 20241229) (generator "footprints.py") (layer "F.Cu")',
        '\t(descr "Bourns CSS2H-2512 current shunt, maker\'s pad layout (datasheet REV. 01/26 page 2), with sense fingers at the inner pad edges")',
        '\t(tags "shunt kelvin")',
        '\t(property "Reference" "REF**" (at 0 -2.9 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
        f'\t(property "Value" "{name}" (at 0 2.9 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
        '\t(attr smd)',
        _box("F.Fab", BODY_LONG / 2, BODY_WIDE / 2, 0.1),
        _box("F.CrtYd", half_long + COURTYARD, half_wide + COURTYARD, 0.05),
        _pad(1, -centre, 0, PAD_LONG, PAD_WIDE, solder),
        _pad(2, centre, 0, PAD_LONG, PAD_WIDE, solder),
        _pad(3, -finger, 0, FINGER_LONG, FINGER_WIDE, bare),
        _pad(4, finger, 0, FINGER_LONG, FINGER_WIDE, bare),
        '\t(net_tie_pad_groups "1, 3" "2, 4")',
        ')',
    ]
    return name, "\n".join(text) + "\n"


FOOTPRINTS = [shunt_css2h_2512]

if __name__ == "__main__":
    LIBRARY.mkdir(exist_ok=True)
    for make in FOOTPRINTS:
        name, text = make()
        (LIBRARY / f"{name}.kicad_mod").write_text(text)
        print("wrote", LIBRARY.name + "/" + name + ".kicad_mod")
