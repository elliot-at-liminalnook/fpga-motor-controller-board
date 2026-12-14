# Keep the capacitor spacing and check the jack against the enclosure

**Keep the 0.66 mm gap on the ten smaller flexible capacitors. Allow lateral adjustment at the Ethernet jack.** These checks cover PCB `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`. They use manufacturer drawings and geometric bounds. No assembly has been measured.

## The 0805 capacitors need the extra 0.12 mm

KEMET offers three solder patterns for C0805J104K1RACAUTO. All leave the same 0.54 mm gap. Four of the ten positions connect battery positive to return. [The board rule](../kicad/RevB-H.kicad_dru) calls for 0.60 mm between these nets. The other six sit in damping circuits. Using one pattern keeps the assembly instructions consistent.

| KEMET [Table 3B](https://yageogroup.com/content/datasheet/asset/file/KEM_C1012_X7R_OPENMODE_SMD#page=13) | Pad length × width | Center distance | Copper gap | Courtyard length |
|---|---:|---:|---:|---:|
| A | 1.44 × 1.66 mm | 1.98 mm | 0.54 mm | 4.47 mm |
| B | 1.24 × 1.56 mm | 1.78 mm | 0.54 mm | 3.57 mm |
| C | 1.04 × 1.46 mm | 1.58 mm | 0.54 mm | 2.42 mm |
| Board | 1.24 × 1.56 mm | 1.90 mm | 0.66 mm | 3.69 mm |

Option C has an internal drawing conflict. Its two pads span 2.62 mm from end to end, 0.20 mm more than the stated courtyard. The courtyard reserves placement space. Keep the modified B pattern. C708, C807, C1103 and C1203 all retain 0.61 mm between the pads if copper grows by 0.025 mm on both inward edges. The nominal gap would reach the rule value after 0.030 mm of growth per side. These figures apply to this pair of pads only.

## Solder can still miss an edge

The [placement calculation](ALIGNMENT.md) leaves overlap at both ends in the loose trial. A large part can extend past the copper along a side even with that overlap. The assembler needs to check both joints for balanced wetting.

| Bound for the board pattern | Ten 0805 parts | 24 C1210J155K1RACAUTO parts |
|---|---:|---:|
| Maker minimum distance between metal ends | 0.60 mm | 1.50 mm |
| Minimum overlap of paste, metal and exposed copper in the rectangular model | 0.2375 mm² | 0.8050 mm² |
| Maximum extension of body corner past pad side | 0.140 mm | 0.153 mm |
| Minimum copper left beyond the body end | 0.281 mm | 0.199 mm |
| Minimum distance from one metal end to the opposite paste deposit along the long axis | 0.266 mm | 1.204 mm |

[The calculation](flex_fit.py) takes the two end lengths independently. The [October 2025 KEMET drawing, page 4](https://yageogroup.com/content/datasheet/asset/file/KEM_C1012_X7R_OPENMODE_SMD#page=4) also sets a minimum separation between them. At each body length, the longest legal end is the smaller of its maximum and the length remaining after the gap and the shortest opposite end. This avoids combining two impossible maximum ends on the shortest body.

The trial allows 0.10 mm displacement, 1° rotation, 0.025 mm edge change and 0.05 mm stencil offset. The model assumes flat, full-width metal strips. The table rounds clearance bounds down and overhang up. The figures do not predict solder flow, solder ball formation or electrical isolation.

## The jack holes match the drawing

All 16 positions match the dimensions in [Würth 7499010121A revision 003.001, page 1](https://www.we-online.com/components/products/datasheet/7499010121A.pdf#page=1). The drawing looks down on the board with the cable entrance at the bottom. Rotate it to put the cable on the right. Pin 1 carries the positive transmit signal. The two 3.25 mm locating holes have no plating.

[The reader](jack_fit.py) checks the printed dimensions to 0.00051 mm, just over half a 1 µm coordinate step. It also reads the 16 outlines in the original vector illustration. The widest departure of a center from the printed pattern is 0.044 mm at a shield tab. Printed dimensions control. The graphic uses polygons, including ten-sided circles. A 0.10 mm center screen follows the drawing tolerance. A 0.065 mm diameter screen allows the visible linework approximation across the larger span. Neither threshold sets a drilling tolerance.

| Feature | Count | Finished target | Minimum hole in the drawing | Largest circular envelope with 0.10 mm radial error |
|---|---:|---:|---:|---:|
| Transformer pins | 8 | 0.90 mm | 0.80 mm | 0.60 mm |
| Indicator pins | 4 | 1.02 mm | 0.92 mm | 0.72 mm |
| Shield clips | 2 | 1.60 mm | 1.50 mm | 1.30 mm |
| Plastic locators | 2 | 3.25 mm | 3.15 mm | 2.95 mm |

Subtract twice the radial error from the minimum diameter. At equality there is no insertion clearance. The 0.10 mm distance is a trial for total displacement between each pin and hole. The maker omits maximum pin diagonals, locator envelopes and shield compliance. Obtain those limits, the finished bore tolerances after plating and an insertion check. Never infer a pin diameter from the illustrated hole.

## A 16.60 mm panel opening needs precise alignment

The [existing depth calculation](../independent/CLEARANCE.md) leaves 1.01 mm to the panel in its adverse case. The side has much less room. At the smallest opening and widest 16.35 mm body, each side has just 0.075 mm. The top has 0.15 mm.

| Lateral shift and rotation | Side margin at 16.60 ±0.10 mm | Side margin at 16.80 ±0.10 mm |
|---|---:|---:|
| Centered | 0.075 mm | 0.175 mm |
| 0.05 mm and 0.25° | −0.023 mm | 0.077 mm |
| 0.10 mm and 0.50° | −0.121 mm | −0.021 mm |

The conservative rectangle reaches 11.05 mm from the line between the locating holes. A negative margin means that this envelope can touch the panel. **Consider a 16.80 mm cutout or a floating panel for the first enclosure study.** Keep the actual case, shielding, latch, cable access and insertion force open. The board alone cannot establish the required opening.

## Reproduce the study

Run the [component checks](README.md) through `envelope.py` and `alignment.py`. Then run the following from `board/rev-b`.

~~~sh
python3 -B qualification/tests_jack_fit.py -v
python3 -B qualification/jack_fit.py
python3 -B qualification/tests_flex_fit.py -v
python3 -B qualification/flex_fit.py
~~~

See `out/qualification/live/{jack-fit,flex-fit}.json` for input and output hashes. The CSV files record 16 bore measurements, 40 cutout trials and 136 capacitor comparisons. The [order sheets](LANDS.md) and [manufacturer register](maker-sources.json) supply the dimensions independently of footprint generation.
