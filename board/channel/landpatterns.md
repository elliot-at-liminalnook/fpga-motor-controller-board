# Land patterns read from the makers' own drawings

Read on 2026-11-28. Every number below was read by eye from a page rendered with
`pdftoppm` (250 dpi or more; the crops named below as images were scratch files and are not kept in the project: render the page again to see them) and then compared with the
text layer (`pdftotext -layout`), except the ECS drawings, which are pictures with no text
layer and could only be read by eye. Nothing is from memory or from KiCad's library.
Page numbers are PDF pages. All dimensions are millimetres.

"How sure" column: **clear** = the number and what its arrows touch are both plain;
**difficult** = readable but small or blurred; **ambiguous** = cannot be settled from the drawing.

Coordinates, where given, are pad centres with the origin at the package centre,
x to the right and y UP, part viewed from above. (KiCad's y axis points down: flip the sign of y.)

How "centre-to-centre" was settled on the TI drawings: on every TI land and stencil page the
row-spacing dimension's two extension lines are the long-dash centre lines drawn through the
middle of each pad column, not the pad edges. I also measured pixels: at the stated scale the
labelled number equals the distance between those centre lines (figures given per package).

---

## 1. TI DBV0006A — SOT-23, 6 pins (TPS22918)

Drawing **4214840/G 08/2024**, in TPS22918 datasheet SLVSD76C: outline p27, "example board
layout" p28, "example stencil design" p29. Reference JEDEC MO-178 (note 5, p27).
Images: `DBV0006A_outline.png`, `DBV0006A_land.png`, `DBV0006A_stencil.png`.

| quantity | value (mm) | what it measures | how sure |
|---|---|---|---|
| Land size | 1.1 x 0.6 ("6X (1.1)", "6X (0.6)") | 1.1 is edge to edge of one pad across the package (the direction the lead points); 0.6 is edge to edge along the row | clear |
| Land corner radius | R0.05 TYP | corner of each pad | clear |
| Pitch | 0.95 ("2X (0.95)") | pad centre line to pad centre line along a row (pads 2 to 3) | clear |
| Row spacing | 2.6 ("(2.6)") | **centre to centre** of the two pad columns. Extension lines are the pad-column centre lines. Pixel check at 15X: centre lines 384 px apart = 2.60 mm; pad 162 px = 1.10 mm | clear |
| Pad centres | 1 (-1.3, +0.95), 2 (-1.3, 0), 3 (-1.3, -0.95), 4 (+1.3, -0.95), 5 (+1.3, 0), 6 (+1.3, +0.95) | derived from the three rows above; pad 2 and 5 are on the SYMM line; numbers as printed on the land drawing | clear |
| Overall copper | 3.7 across, inner gap 1.5 | derived: 2.6 +/- 1.1 | derived |
| Solder mask | non-solder-mask-defined "(PREFERRED)": opening 0.07 MAX around the metal; solder-mask-defined: 0.07 MIN overlap | "SOLDER MASK DETAILS", p28 | clear |
| Paste openings | 1.1 x 0.6, R0.05, same positions as the lands (1:1), "BASED ON 0.125 mm THICK STENCIL" | p29 | clear |
| Body | 1.45 to 1.75 wide (datum B, across the leads) x 2.75 to 3.05 long (datum A, along the rows) | plastic body, excludes mould flash (0.25 per side max, note 3) | clear |
| Lead span | 2.6 to 3.0 | lead tip to lead tip | clear |
| Lead width | 0.25 to 0.50 (6X) | width of each lead | clear |
| Lead pitch | 0.95 basic (2X), 1.9 basic overall | lead centre lines | clear |
| Foot length | 0.3 to 0.6 TYP | flat part of the lead on the seating plane (detail view) | clear (text layer) |
| Height | 1.45 max (0.90 to 1.45); standoff 0.00 to 0.15 TYP; body thickness (1.1) | side view | clear |
| Pin 1 | "PIN 1 INDEX AREA" at pin 1's corner of the body top; note 4: "Leads 1,2,3 may be wider than leads 4,5,6 for package orientation" | p27 | clear |

Not covered: courtyard and silkscreen are not given by TI.

---

## 2. TI D0008A — SOIC, 8 pins (TCAN1044A-Q1 / TCAN1044AV-Q1)

Drawing **4214825/C 02/2019**, in datasheet SLLSFJ3D: outline p35, board layout p36,
stencil p37. JEDEC MS-012 variation AA (note 5). Controlling dimensions are inches; the
millimetre values in square brackets are what is listed here.
Images: `D0008A_outline.png`, `D0008A_land.png`, `D0008A_stencil.png`.

| quantity | value (mm) | what it measures | how sure |
|---|---|---|---|
| Land size | 1.55 x 0.6 ("8X (.061) [1.55]", "8X (.024) [0.6]") | 1.55 edge to edge across the package; 0.6 edge to edge along the row | clear |
| Land corner radius | R0.05 TYP | | clear |
| Pitch | 1.27 ("6X (.050) [1.27]") | pad centre line to centre line along a row | clear |
| Row spacing | 5.4 ("(.213) [5.4]") | **centre to centre** of the two pad columns (extension lines are the column centre lines). Pixel check at 8X: 425 px = 5.40 mm | clear |
| Pad centres | x = -2.7 for pins 1 to 4, +2.7 for pins 5 to 8; y = +1.905, +0.635, -0.635, -1.905 (pin 1 top-left, 4 bottom-left, 5 bottom-right, 8 top-right) | derived | clear |
| Overall copper | 6.95 across, inner gap 3.85 | derived: 5.4 +/- 1.55 | derived |
| Solder mask | NSMD: 0.07 MAX all around; SMD: 0.07 MIN all around | p36 | clear |
| Paste openings | 1.55 x 0.6, R0.05, 1:1 with the lands, 0.125 mm stencil | p37 | clear |
| Body | 4.81 to 5.00 long (datum A, along the rows, note 3: excludes flash 0.15 per side) x 3.81 to 3.98 wide (datum B, note 4: excludes interlead flash) | | clear |
| Lead span | 5.80 to 6.19 TYP | tip to tip | clear |
| Lead width | 0.31 to 0.51 (8X) | | clear |
| Lead pitch | 1.27 basic (6X), 3.81 basic pin 1 to pin 4 | | clear |
| Foot length | 0.41 to 1.27 | lead tip to the end of the flat foot (detail A) | clear |
| Lead length outside the body | (1.04) reference | lead tip to the body face (detail A) | clear |
| Lead thickness | 0.13 to 0.25 TYP | end view | clear |
| Height | 1.75 max; standoff 0.11 to 0.25 | | clear |
| Pin 1 | "PIN 1 ID AREA", pin 1 corner of the body top | p35 | clear |

---

## 3. TI DCT0008A — SSOP (SM8), 8 pins, 0.65 pitch (SN74LVC1G123)

Drawing **4220784/D 10/2025**, in datasheet SCES586E: outline p23, board layout p24,
stencil p25. Images: `DCT0008A_outline.png`, `DCT0008A_land.png`, `DCT0008A_stencil.png`.

The three numbers already in use are confirmed: pads 1.1 x 0.4, rows 3.8, pitch 0.65.
**3.8 is centre to centre of the two pad rows.**

| quantity | value (mm) | what it measures | how sure |
|---|---|---|---|
| Land size | 1.1 x 0.4 ("8X (1.1)", "8X (0.4)") | 1.1 edge to edge across the package; 0.4 edge to edge along the row | clear |
| Land corner radius | (R0.05) TYP | | clear |
| Pitch | 0.65 ("6X (0.65)") | pad centre line to centre line along a row | clear |
| Row spacing | 3.8 ("(3.8)") | **centre to centre**. Evidence: (a) the dimension's extension lines are the centre lines through each column (pad edges at 629 and 792 px, centre line at 710 px; other column 1190/1353, centre line 1272 px); (b) pixel check at 15X: 562 px = 3.81 mm; (c) lead span is 3.95 to 4.25, so lead tips are 1.98 to 2.13 from centre; pads with centres at +/-1.9 run from 1.35 to 2.45, which covers the tips. If 3.8 were inner-edge to inner-edge the pads would start at 1.9 and miss the foot's heel; if outer-edge to outer-edge the pads would end at 1.9, inside the lead tip. Only centre-to-centre fits | clear |
| Pad centres | x = -1.9 for pins 1 to 4, +1.9 for pins 5 to 8; y = +0.975, +0.325, -0.325, -0.975 (pin 1 top-left, 4 bottom-left, 5 bottom-right, 8 top-right) | derived | clear |
| Overall copper | 4.9 across, inner gap 2.7 | derived | derived |
| Solder mask | NSMD: 0.07 MAX all around; SMD: 0.07 MIN all around | p24 | clear |
| Paste openings | 1.1 x 0.4, 1:1 with the lands, 0.125 mm stencil | p25 | clear |
| Body | 2.9 to 3.1 (datum A, along the rows, note 3) x 2.9 to 3.1 (datum B, across, note 4) | | clear |
| Lead span | 3.95 to 4.25 TYP | tip to tip | clear |
| Lead width | 0.15 to 0.30 (8X) | | clear |
| Lead pitch | 0.65 basic (6X), 1.95 basic pin 1 to pin 4 | | clear |
| Foot length | 0.2 to 0.6 | detail A | clear (text layer) |
| Height | 1.3 max (1.0 to 1.3); standoff 0.0 to 0.2 | | clear |
| Pin 1 | "PIN 1 ID AREA", pin 1 corner | p23 | clear |

---

## 4. TI DBV0005A — SOT-23, 5 pins (SN74LVC1G14 and TLV733P)

Both datasheets carry the same drawing, **DBV0005A, 4214839/K 08/2024**:
- SN74LVC1G14, SCES218AA: outline p36, board layout p37, stencil p38.
- TLV733P, SBVS235C: outline p36, board layout p37, stencil p38.

The three pages rendered at 250 dpi are byte-for-byte identical between the two PDFs (`cmp`).
Images: `DBV0005A_outline.png`, `DBV0005A_land.png`, `DBV0005A_stencil.png`.

| quantity | value (mm) | what it measures | how sure |
|---|---|---|---|
| Land size | 1.1 x 0.6 ("5X (1.1)", "5X (0.6)") | as DBV0006A | clear |
| Land corner radius | (R0.05) TYP | | clear |
| Pitch, 3-pin side | 0.95 ("2X (0.95)") | centre line to centre line, pads 1-2 and 2-3 | clear |
| Spacing, 2-pin side | 1.9 ("(1.9)") | centre line of pad 5 to centre line of pad 4 | clear |
| Row spacing | 2.6 ("(2.6)") | **centre to centre** of the two columns (extension lines are the column centre lines; 384 px = 2.60 mm at 15X) | clear |
| Which pads exist | 1, 2, 3 on one side; 4 and 5 on the other. There is NO pad opposite pad 2 | land drawing p37 | clear |
| Pad centres | 1 (-1.3, +0.95), 2 (-1.3, 0), 3 (-1.3, -0.95), 4 (+1.3, -0.95), 5 (+1.3, +0.95) | derived | clear |
| Solder mask | NSMD "(PREFERRED)": 0.07 MAX around; SMD: 0.07 MIN around | p37 | clear |
| Paste openings | 1.1 x 0.6, R0.05, 1:1 with the lands, 0.125 mm stencil | p38 | clear |
| Body | 1.45 to 1.75 wide (datum B) x 2.75 to 3.05 long (datum A); excludes flash 0.25 per side (note 4) | | clear |
| Lead span | 2.6 to 3.0 | | clear |
| Lead width | 0.3 to 0.5 (5X) (note: DBV0006A says 0.25 to 0.50) | | clear |
| Foot length | 0.3 to 0.6 TYP | | clear (text layer) |
| Height | 1.45 max; standoff 0.00 to 0.15 TYP | | clear |
| "Support pin" | a stub (0.1) long x (0.15) wide on the 2-pin side, midway between pins 5 and 4; note 5: "Support pin may differ or may not be present." No land is drawn for it | p36 | clear |
| Pin 1 | "PIN 1 INDEX AREA" | p36 | clear |

Consequence of the support pin, not stated by TI: keep exposed copper that is on another net
away from position (+0.8 to +0.9, 0) under the body edge. This is my inference, not a TI rule.

---

## 5. Lattice SG48 — 48-pin QFN, 7 x 7 mm (iCE40UP5K-SG48)

### 5a. Package outline (the only SG48-specific drawing)

"31. 48-Pin QFN Package: L-ASC10, iCE40 Ultra, iCE40 UltraPlus, MachXO2", Package Diagrams
data sheet **FPGA-DS-02053-8.8**, p36. The drawing carries no drawing number of its own.
Images: `SG48_outline_p36_views.png`, `SG48_outline_p36_table.png`,
`SG48_outline_p36_bottomview_zoom.png`.

| symbol | min | nom | max | what the drawing shows it measuring | how sure |
|---|---|---|---|---|---|
| A | 0.80 | 0.90 | 1.00 | total height above the seating plane | clear |
| A1 | 0.00 | 0.02 | 0.05 | standoff | clear |
| A3 | 0.2 REF | | | lead-frame thickness | clear |
| D | 7.0 BSC | | | body, one side (top view, horizontal) | clear |
| E | 7.0 BSC | | | body, other side | clear |
| D2 | 5.20 | 5.35 | 5.50 | exposed pad, edge to edge | clear |
| E2 | 5.20 | 5.35 | 5.50 | exposed pad, edge to edge | clear |
| b | 0.15 | 0.225 | 0.30 | terminal width; note 4: "applies to plated terminal and is measured between 0.15 and 0.30 mm from terminal tip" | clear |
| e | 0.50 BSC | | | terminal pitch, centre line to centre line | clear |
| L | 0.35 | 0.40 | 0.45 | terminal length, from the package edge inward to the terminal's inner end | clear |

Other things on the drawing:

| quantity | value (mm) | what it measures | how sure |
|---|---|---|---|
| "0.2500" | 0.25 | from the package centre line to the centre line of the nearest terminal: so the 12 terminals on a side sit at +/-0.25, +/-0.75, ... +/-2.75 from the centre | clear |
| Terminal count | 48X, 12 per side | counted on the bottom view | clear |
| Terminal shape | rounded inner end; the terminal at each end of a row has one corner cut at 45 degrees | bottom view | clear |
| Exposed-pad chamfer | "CHAMFER 0.30x45 deg", at the pin 1 corner of the exposed pad; flagged note 3 "exact shape and size of this feature is optional" | bottom view | clear |
| Exposed-pad corners | the other three corners are drawn rounded; no radius is given | bottom view | clear (that no radius is given) |
| "0.50 TYP 4X" | 0.50 | a 45-degree dimension at the package corner between two parallel diagonal lines. I cannot tell from the drawing exactly which two features it joins (it looks like the corner clearance set by the cut corners of the end terminals). Not needed for a land pattern | **ambiguous** |
| Pin 1 mark | top view: "PIN 1 ID AREA" is the hatched top-left quadrant (note 3, optional shape). Bottom view: "PIN #1 ID FIDUCIAL LOCATED IN THIS AREA" | | clear |
| Pin 1 position | top view: "1" is on the LEFT side at its top end, "N" (pin 48) is on the TOP side at its left end. So seen from above the count runs down the left side first, i.e. counter-clockwise | | clear |
| Coplanarity etc. | 0.08 (terminals, note 5), 0.10 parallelism, positional 0.10 / 0.05 | | clear |

**The package drawing gives no land pattern.**

### 5b. What Lattice says about the PCB land pattern

Lattice gives only a generic 48-QFN drawing; nothing is labelled SG48.

Source 1: "PCB Layout Recommendations for Leaded Packages", **FPGA-TN-02160-1.5**, July 2021.
PDF page = printed page minus 1. Images: `Lattice_48QFN_land_TN02160_fig9-1.png`,
`Lattice_QFN_leadfinger_TN02160_fig11-1.png`, `Lattice_QFN_thermalpad_paste_TN02160_fig10-1.png`.

| quantity | value (mm) | what it measures | where | how sure |
|---|---|---|---|---|
| Land width | 0.25 | edge to edge of one land ("48 QFN" figure). Pixel check: 38 px at 156 px/mm = 0.24 | Fig 9.1, printed p16 (PDF p15) | clear |
| Land width, detail | 0.24 | "LEAD FINGER DETAIL: 32, 48, 64 QFN" (the two Lattice figures differ by 0.01) | Fig 11.1, printed p18 (PDF p17) | clear |
| Land length | 0.40 | flat outer end to the tip of the rounded inner end | Fig 11.1 | clear |
| Land inner end | full radius, R 0.12 | | Fig 11.1 | clear |
| Land pitch | 0.50 ("44x0.50") | centre to centre of adjacent lands; 44 = 4 sides x 11 gaps | Fig 9.1 | clear |
| First land offset | 0.25 | centre line of the pattern to the centre line of the nearest land (both axes) | Fig 9.1 | clear |
| Outer extent | 7.00 | outer ends of the lands on opposite sides = the package outline. The lands are drawn ending exactly on the 7.00 square: **no extension beyond the package edge** | Fig 9.1 | clear |
| Inner extent | 6.20 | inner tips of the lands on opposite sides. (7.00 - 6.20) / 2 = 0.40 = the land length | Fig 9.1 | clear |
| Land centres | 3.30 from the pattern centre, at +/-0.25 ... +/-2.75 along each side | derived from 7.00, 6.20 and the 0.25 offset | derived | |
| Thermal pad | 4.2 x 4.2, corners drawn rounded, no radius given | generic "48 QFN". **This is smaller than the SG48 exposed pad (5.20 to 5.50).** It leaves 1.0 between thermal pad and land tips | Fig 9.1 | clear |
| Solder mask | "0.07 Solder Mask Opening All Around" each land | Fig 11.1 | clear |
| Mask type | "Non-solder mask defined (NSMD) pads are recommended for dual-row QFN packages" (said of dual-row QFN, not of SG48) | section 2, printed p6 | clear |
| Land vs terminal rule | "The land pattern on the PCB should be 1:1 to the land pads on QFN package." (in the section on dual-row QFN stencils) | section 3, printed p7 | clear |
| Stencil | 0.125 mm thick recommended "for 0.5 mm dual-row QFN packages"; laser-cut, trapezoidal walls; area ratio 0.66 and aspect ratio 1.5 "were never exceeded"; Type 3 or 4 no-clean paste | section 3, printed p7 | clear |
| Thermal pad paste | "the stencil pattern for the Thermal Pad should utilize a 'checkerboard' (cross-hatch) pattern which dispenses solder over 75% of the Thermal Pad area". The figure shows a 5 x 5 array of squares; no dimensions | section 10, Fig 10.1, printed p17 (PDF p16) | clear |
| Thermal pad paste, QN84 example | 1.35 x 1.35 squares at 1.65 pitch = 68% coverage (a second pattern gives 37%; its circle size did not survive in the text layer and I did not read it) | Table 6.1, printed p8, for the QN84 package only | clear / not read |
| Thermal pad connection | "it is recommended that the QFN Thermal Pad be soldered directly to the user PCB" | section 10 | clear |
| Thermal vias | **not given** for single-row QFN. The via sizes in this note belong to the QN84, VQ100 and TQ144 layout examples | | not given |
| Trace at the pad | widen the trace under the solder-mask edge; "B > 50% A" preferred | Fig 2.1, printed p6 | clear |

Source 2: iCE40 Hardware Checklist, **FPGA-TN-02006-2.4**, p8, section 2:
"Lattice recommends that PCB solder pads match the corresponding package solder pad type and
dimensions. If a different PCB solder pad type is used, the recommended pad dimension is
based on an equivalent surface contact area." No numbers, no thermal-via or paste advice,
and no mention of QFN, paddle or SG48 anywhere in that document (searched the text).

Source 3: the device fact already logged (lattice/facts.md): SG48 has no ground pins, the
paddle is the only ground connection, so the thermal pad is electrically required.

**What this adds up to for SG48, and what is left open**

- Lattice's stated rule is "match the package": lands 0.225 to 0.25 wide x 0.40 long, ending at the package edge, centres 3.30 from the middle, positions +/-0.25 ... +/-2.75.
- Lattice gives no toe extension. Any extension beyond the package edge (for a visible fillet or hand rework) is a design decision with no Lattice reference.
- Lattice gives no SG48 thermal-pad size. "Match the package" gives 5.35 x 5.35 nominal (5.20 to 5.50); the generic drawing says 4.2. With a 5.35 pad and land tips at 3.10 from centre, the copper gap is 3.10 - 2.675 = 0.425 (0.35 at D2 max). Choosing between them is a design decision.
- Paste on the thermal pad: about 75% coverage, cross-hatched (Lattice). The window size and count are not given for 48 QFN.
- Thermal vias: nothing from Lattice.

---

## 6. Winbond SOIC-8 208-mil, package code SS (W25Q32JV)

W25Q32JV datasheet **Revision I, May 04, 2021**, section 9.2 "8-Pin SOIC 208-mil (Package Code
SS)", PDF p67 (printed "- 66 -"). The drawing has no drawing number.
Image: `W25Q32JV_SS_outline_p67.png`.

| symbol | min | nom | max | what the drawing shows it measuring | how sure |
|---|---|---|---|---|---|
| A | 1.75 | 1.95 | 2.16 | seating plane to the top of the body | clear |
| A1 | 0.05 | 0.15 | 0.25 | standoff: seating plane to the underside of the body | clear |
| A2 | 1.70 | 1.80 | 1.91 | body thickness | clear |
| b | 0.35 | 0.42 | 0.48 | lead width (top view) | clear |
| C | 0.19 | 0.20 | 0.25 | lead thickness (end view) | clear |
| D | 5.18 | 5.28 | 5.38 | body length ALONG the pin rows, at its widest (the parting line) | clear |
| D1 | 5.13 | 5.23 | 5.33 | body length along the pin rows; its extension lines sit just inside D's, on the upper half of the body | difficult (which edge), value clear |
| E | 5.18 | 5.28 | 5.38 | body width ACROSS the pin rows, at its widest; the leads leave from these faces | clear |
| E1 | 5.13 | 5.23 | 5.33 | body width across, just inside E (upper half of the body) | difficult (which edge), value clear |
| e | 1.27 BSC | | | lead pitch, centre line to centre line | clear |
| H | 7.70 | 7.90 | 8.10 | overall width, lead tip to lead tip (top view) | clear |
| L | 0.50 | 0.65 | 0.80 | foot length: the flat end of the lead (detail "A") | clear |
| y | - | - | 0.10 | coplanarity of the lead undersides | clear |
| theta | 0 deg | - | 8 deg | foot angle | clear |
| Pin 1 | "PIN 1 INDENT": a round dimple on the body top at pin 1's corner | | clear |

Unlabelled on the drawing: "0.010" at the gauge plane and radii R0.006 / R0.007 / R0.012 in
detail "A". They have no unit; they match inch values (0.010 in = 0.25 mm). Not needed for
the footprint.

**Land pattern: Winbond gives none for this package.** The datasheet has outlines only for the
SOIC packages. Its only PCB advice is for other packages ("PCB ball land suggested <= 0.35mm"
for the BGAs; "Avoid placement of exposed PCB vias under the pad" for WSON/USON/XSON).
No other Winbond document has been downloaded.

What the outline constrains (arithmetic on the table, not a Winbond recommendation):
lead tips are 3.85 to 4.05 from the centre line (H/2); the foot's flat runs inward 0.50 to
0.80 from the tip, so the flat lies somewhere between 3.05 and 4.05; the body face is 2.59 to
2.69 from centre (E/2). Pad positions along the row: +/-0.635, +/-1.905. Pad length, toe and
heel allowance are a design decision with no maker's reference.

---

## 7. ECS-2520MV oscillator, 2.5 x 2.0 mm

Datasheet "ECS-2520MV", no document number, footer "Rev. 2026". Figure 1 "Top, Side, and
Bottom views" and Figure 2 "Suggested Land Pattern" on p1; "Part Orientation" inset in the
tape drawing on p2. All three are pictures: there is no text layer to cross-check against.
Images: `ECS-2520MV_package_fig1.png`, `ECS-2520MV_land_fig2.png`,
`ECS-2520MV_tape_part_orientation_p2.png`.

### Package (Figure 1)

| quantity | value (mm) | what it measures | how sure |
|---|---|---|---|
| Body | 2.5 +/- 0.1 x 2.0 +/- 0.1 | outline of the first view (the one with "MARKING" on it) | clear |
| Height | 0.8 +/- 0.1 | side view | clear |
| Terminal size | 0.78 x 0.68 | 0.78 along the 2.5 side (pad edge to the package end), 0.68 along the 2.0 side (package edge to pad edge) | clear |
| Gap between terminals, along the 2.5 side | 0.95 | facing edges. 0.78 + 0.95 + 0.78 = 2.51 | clear |
| Gap between terminals, along the 2.0 side | 0.65 | facing edges. 0.68 + 0.65 + 0.68 = 2.01 | clear |
| Terminal 1 mark | C0.3 | a 0.3 chamfer on the inner corner of terminal #1 only | clear |
| Side castellation | 0.4 wide | in the middle of each 2.5 mm side | clear |
| Terminal numbers in the third view | #1 top-left, #2 top-right, #3 bottom-right, #4 bottom-left; #1 and #2 share one 2.5 mm edge | | clear |

### Suggested land pattern (Figure 2)

| quantity | value (mm) | what it measures | how sure |
|---|---|---|---|
| Land size | 0.9 x 0.8 | 0.9 along the 2.5 mm side, 0.8 along the 2.0 mm side; each arrow runs edge to edge of one land | clear |
| Gap along the 2.5 mm side | 0.95 | between the facing edges of the two lands (not centre to centre) | clear |
| Gap along the 2.0 mm side | 0.65 | between the facing edges of the two lands; the centre line runs through the middle of this gap | clear |
| Overall extents | 2.75 x 2.25 | derived: 0.9 + 0.95 + 0.9 and 0.8 + 0.65 + 0.8 | derived |
| Land centres | (+/-0.925, +/-0.725) with the 2.5 mm side along x | derived: 0.95/2 + 0.9/2 and 0.65/2 + 0.8/2 | derived |
| Overhang past the body | 0.125 on every side | derived: (2.75 - 2.5)/2 and (2.25 - 2.0)/2 | derived |
| Pad numbers on Figure 2 | **none printed** | | clear (that there are none) |
| Paste, mask | not given | | not given |

Caution: Figure 2 is not drawn to scale. Measured in pixels, the 0.65 gap is drawn about 10%
too small and the lands about 10% too large against the 0.95 gap. The labels and what the
arrows touch are clear; do not scale from the picture.

### Pad numbering: where pads 1 to 4 sit when seen from above

- Neither view in Figure 1 is individually labelled "TOP VIEW" or "BOTTOM VIEW". The only
  words are the caption, "Top, Side, and Bottom views". The view with "MARKING" and the
  2.5/2.0 dimensions is evidently the top; the view with the hatched terminals and #1 to #4
  is evidently the bottom. That is a reading of the caption, not a label on the drawing.
- The top view in Figure 1 shows **no dot**. The dot appears only in the p2 "Part
  Orientation" inset, which shows the part from above (lid side, as it lies in the tape
  pocket) with its long side vertical: a dot in the top-left corner with "#1" beside it,
  "#2" bottom-left, "#3" bottom-right, "#4" top-right. This inset is a small blurred
  picture: the dot and its corner are clear, the digits are **read with difficulty**.
- The two sources agree. Bottom view: #1, #2, #3, #4 run clockwise. Seen from above that is
  counter-clockwise, which is what the p2 inset shows. Both put #1 and #2 on the same
  2.5 mm edge.

Result, part seen from ABOVE as mounted, 2.5 mm side horizontal:
**pad 1 bottom-left (under the dot), pad 2 bottom-right, pad 3 top-right, pad 4 top-left.**
(The same thing turned half a turn: 1 top-right, 2 top-left, 3 bottom-left, 4 bottom-right.)
In coordinates (x right, y up): 1 (-0.925, -0.725), 2 (+0.925, -0.725), 3 (+0.925, +0.725),
4 (-0.925, +0.725). Pad functions (p1): 1 Tri-state, 2 Gnd, 3 Output, 4 Vdd.

How sure: the counter-clockwise order and "1 and 2 share a long edge" are supported by two
independent drawings, so **clear**. Which physical corner carries the dot rests on the blurred
p2 inset alone: **read with difficulty**. Worth checking against a real part before assembly.

### Comparison with KiCad's footprint

File `/usr/share/kicad/footprints/Oscillator.pretty/Oscillator_SMD_ECS_2520MV-xxx-xx-4Pin_2.5x2.0mm.kicad_mod`
(read as text; KiCad y points down):

| pad | at (x, y) | size (x by y) | position on screen |
|---|---|---|---|
| 1 | (-0.725, -0.925) | 0.8 x 0.9 | top-left |
| 2 | (-0.725, +0.925) | 0.8 x 0.9 | bottom-left |
| 3 | (+0.725, +0.925) | 0.8 x 0.9 | bottom-right |
| 4 | (+0.725, -0.925) | 0.8 x 0.9 | top-right |

Fab outline +/-1.0 by +/-1.25 (2.0 x 2.5, long side vertical) with the corner cut at pad 1.
Pads are rounded rectangles (ratio 0.25); ECS draws plain rectangles.

**They agree.** Same land size (0.9 along the long side, 0.8 along the short side), same
centres (1.85 apart along the long side = 0.95 + 0.9; 1.45 apart across = 0.65 + 0.8), and
the same numbering: KiCad's layout is the p2 "Part Orientation" inset exactly (long side
vertical, 1 top-left, 2 bottom-left, 3 bottom-right, 4 top-right), which is my result above
turned a quarter turn clockwise.

---

## 8. TI DRL0008A — SOT-5X3, 8 pins (TPS2116), added 2026-11-28

Source: TI SLVSFG1A, drawing 4224486/G 11/2024. Outline p22, land pattern p23 ("LAND PATTERN EXAMPLE,
EXPOSED METAL SHOWN, SCALE:30X"). Read by Claude from the pages rendered at 170 dpi.

- Lands: `8X (0.67)` long by `8X (0.3)` wide, corners `(R0.05) TYP`.
- Pitch `6X (0.5)`; the two columns `(1.48)` apart centre line to centre line.
- Numbering, seen from above: 1 to 4 down the left, 5 to 8 up the right (1 top left, 8 top right).
- Body (p22): 1.1 to 1.3 across the leads, 2.0 to 2.2 along them; lead tip to lead tip 1.5 to 1.7; 0.6 high at most.
- Mask: 0.05 max around a land (non-solder-mask-defined) or 0.05 min (solder-mask-defined).

Nothing ambiguous.

## 9. FTDI FT232HQ — 48-pin QFN, 8 x 8 mm, added 2026-11-28

Source: FTDI DS_FT232H version 1.9 (document FT_000288), p49, figure 8.1, "48 pin QFN Package Details"
(JEDEC MO-220, package code VQFN (Y849)). Read by Claude from the page rendered at 130 dpi. **Outline only:
FTDI gives no land pattern.**

- D = E = 8.00 BSC. Pitch e = 0.50 BSC.
- Terminal: length L 0.50 / 0.55 / 0.60; width b 0.20 / 0.25 / 0.30 (note 2: b is measured between 0.15 and
  0.30 mm from the terminal's tip).
- Centre pad D2 = E2 = 6.15 / 6.20 / 6.25. Gap from terminal to centre pad K: 0.20 at least.
- Height A 0.80 / 0.85 / 0.90.
- Numbering: the drawing's right-hand view is from BELOW (it shows the centre pad). In it 1 to 12 run along
  the bottom from right to left, 13 to 24 up the left, 25 to 36 along the top from left to right, 37 to 48
  down the right. Seen from above that is the usual order: 1 at the top left corner of the left side,
  counting anticlockwise. The view from above beside it shows the dot and "1" at the bottom left with "48"
  above it, which is the same corner turned a quarter turn.
- Note 4: "The central soldering pad is floating. Connect it to GND."

The lands in footprints.py: 0.80 long (the longest terminal, 0.60, plus a 0.2 mm toe beyond the package edge),
0.25 wide, centred 3.80 from the middle; centre pad 6.2 square. A design decision, not FTDI's.

## 10. GCT USB4105 — USB-C socket, 16 contacts, added 2026-11-28

Source: GCT drawing "USB4105", revision B, 4 October 2019, "Recommended PCB Layout, as viewed from component
side, tolerance ±0.05 mm". Read by Claude from the page rendered at 200 dpi. The footprint used is KiCad's
(`USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal`); every number below was compared with it and agrees.

- Twelve lands in one row, each `12x 1.15` long. Four are `4x 0.60` wide, eight `8x 0.30`.
- Across the row, centre to centre: `0.50` between neighbouring inner lands, `3.50` over the eight inner
  ones, `4.80` between the two inner wide lands, `6.40` between the two outer wide lands. So the centres are at
  0.25, 0.75, 1.25, 1.75, 2.40 and 3.20 either side of the centre line.
- From the left, plug side down: A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12. The four wide
  lands each serve two contacts.
- Two pegs, holes `2x Ø0.65`, `5.78` apart.
- Four shell slots, `8.64` apart across. Front pair: hole `2x 1.70` long in a `2x 2.10` pad. Rear pair: hole
  `2x 1.40` in a `2x 1.80` pad. Holes `4x 0.60` wide in `4x 1.00` pads. The two rows are `12x 4.18` apart.
- The rear slots are `2x 3.68` behind the pegs, and the PCB edge is `2x 2.60` behind the rear slots.
- Contacts: A1, A12, B1, B12 GND; A4, A9, B4, B9 VBUS; A5 CC1; B5 CC2; A6 Dp1; A7 Dn1; B6 Dp2; B7 Dn2;
  A8 SBU1; B8 SBU2; shell GND.
- Ratings on the drawing: 5 A for the VBUS contacts together, 48 V DC.

Not read from the drawing with certainty: how far the lands' centres are in front of the pegs. KiCad's footprint
has 1.075, and `check.py` holds the footprint to that figure, so it is KiCad's reading, not ours.

---

## Not given by the maker, or ambiguous (all packages)

1. SG48: no SG48-specific land pattern. Lattice's generic 48-QFN thermal pad (4.2) does not match the SG48 exposed pad (5.20 to 5.50).
2. SG48: no toe extension beyond the package edge is given; Lattice says 1:1 with the package terminal.
3. SG48: land width is 0.25 in one Lattice figure and 0.24 in another; the package terminal is 0.225 nominal (0.15 to 0.30).
4. SG48: no thermal-via recommendation; thermal-pad paste is "75%, cross-hatch" with no window dimensions for 48 QFN.
5. SG48 outline: what "0.50 TYP 4X" joins is ambiguous; the exposed pad's corner radius is not given.
6. W25Q32JV SS: no land pattern from Winbond at all.
7. W25Q32JV SS: which body edge D1 and E1 touch (as against D and E) is hard to see; the difference is 0.05 mm.
8. ECS-2520MV: Figure 2 has no pad numbers and no paste or mask data; views in Figure 1 are not individually labelled; the dot's corner comes from one small blurred inset on p2; Figure 2 is not to scale.
9. TI packages: nothing ambiguous. Courtyard, silkscreen and fabrication-layer outlines are not given by TI (body sizes above are for drawing them).
10. DBV0005A: the optional "support pin" has no land; any keep-clear under it is an inference, not a TI rule.
11. FT232HQ: no land pattern from FTDI at all; no paste data for the centre pad.
12. USB4105: the distance from the pegs to the lands' centres was not read with certainty (section 10).

## 11. The full-feature blocks (2026-11-29)

What to take away: every new chip's footprint is the project's own, from its maker's drawing, except where KiCad's own
matched closely enough; each difference is listed. `check.py` compares the project's own with the makers' numbers typed a
second time ("footprints follow" lines).

| Part | Footprint | From | Difference from KiCad's nearest, or note |
|---|---|---|---|
| LFE5U-45F (ECP5), caBGA256 | ours: `Lattice_caBGA-256_14x14mm_P0.8mm_Pad0.36mm_NSMD` | Lattice FPGA-TN-02024 p13 (0.36 mm NSMD lands), FPGA-DS-02053 p99 (pitch, body, ball names) | KiCad's BGA-256 0.8 mm has 0.32 mm lands and cites a Xilinx drawing |
| TPS48111 (DGX0019A) | ours | TI SLUSEE5E p48 | KiCad's Texas_DGS0020A matches once its pad 16 is deleted: TI leaves position 16 empty for 0.8 mm between battery-voltage and logic pins |
| CSD19538Q3A (DNH0008A) | ours | TI SLPS494 p11 (the solder-mask openings, rendered) | KiCad's VSON-8 NexFET has pads 1 to 4 0.5 mm tall (TI 0.3), 0.11 mm nearer the middle, and numbers only 1 to 5 |
| TLV62569PDDC (DDC0006A) | ours | TI SLVSDG1C p25 | KiCad's TSOT-23-6 pads reach 0.33 mm further in |
| AM26LV32E, AM26LV31E, ADS1220 (PW0016A); LM339LV (PW0014A) | ours | TI's land drawings (1.5 x 0.45, rows 5.8) | KiCad's TSSOP: pads 0.025 shorter, 0.05 narrower, rows 0.075 closer |
| ESD2CAN24 (DBZ0003A) | ours | TI SLVSFW5D p24 | neither KiCad SOT-23 matches |
| 24AA025E48 (OT) | ours | Microchip DS20002124K p26 | - |
| 0456050.DRSDE fuse | ours | Littelfuse 456SDE p3 (two 5.175 mm lands, 5.886 mm apart; paste 3.70 x 5.175) | no KiCad NANO2 footprint matches the 456SDE |
| SRP4020TA inductors | ours | Bourns SRP4020TA p1, "Recommended Layout" | - |
| LM5164 (DDA) | KiCad's `Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm` | TI's DDA0008B, LM5164 p29 | copper matches; its exposed pad's mask and paste openings are 2.6 x 3.1 mm where TI draws 2.71 x 3.4 |
| TPS62933 (DRL0008A) | the TPS2116's, ours | TI TPS62933 p49 | the same drawing as the TPS2116's |
| TPS2553, TPD4E1U06 (DBV0006A); SN74LVC1G08, 1G32, 1G14 (DBV0005A); SN74LVC1G74 (DCT0008A); UCC27524 (D0008A) | ours, already on the board | TI's drawings | - |
| ICM-42688-P | ours: `TDK_LGA-14_3x2.5mm_P0.5mm` | TDK gives NO land pattern. Centres: KiCad's LGA-14, which match TDK's package drawing (DS-000347 p54); lands 0.625 x 0.25, the leads' nominal width | KiCad's lands are 0.35 wide and leave 0.15 mm between them (0.175 at the corners), under the board's 0.2 mm rule. **Not verified against a real part** |
| SMBJ58A | KiCad's `D_SMB` | Littelfuse SMBJ datasheet | not compared |
| SRP7028A | KiCad's `L_Bourns_SRP7028A_7.3x6.6mm` | Bourns SRP7028A | not compared |
| JST GH (BM..B-GHS-TBT), XH (S3B-XH-SM4-TB), solder jumpers | KiCad's | JST eGH.pdf, eXH.pdf | not compared |

Not covered: paste and mask openings except where named; how any of these solders in a given factory.

## 12. Infineon PG-TO263-3 (D2PAK) — the IPB027N10N5, added 2026-11-30

Infineon "OptiMOS 5 Power-Transistor, 100 V" IPB027N10N5, Final Data Sheet Rev. 2.4
(2017-07-11), page 10, figure 1 "Outline PG-TO 263-3", drawing Z8B00003324 revision 01. It has
a "FOOTPRINT" drawing with a min/max table. The drawing and its table are a picture with no text
layer, so they were read by eye from the page drawn at 200 dpi. The middle of each range is used
(`footprints.py`, `ifx_d2pak`), and `check.py` section 6 has a second copy of the numbers.

| quantity | value (mm) | what it measures | how sure |
|---|---|---|---|
| F1 | 16.05 to 16.25 | tab land's far edge to the lead lands' far ends, overall | clear |
| F2 | 9.30 to 9.50 | tab land, along the leads | clear |
| F3 | 4.50 to 4.70 | each lead land, along the lead | clear |
| F4 | 10.70 to 10.90 | tab land, across | clear |
| F5 | 3.65 to 3.85 | between the two lead lands, edge to edge | difficult: the arrows are small; F5 + F6 = 5.10, against the leads' e1 = 5.08, which supports this reading |
| F6 | 1.25 to 1.45 | each lead land, across | difficult, as F5 |
| Body | D 8.51 to 9.45 along, E 9.80 to 10.31 across, A 4.30 to 4.57 high; H 14.61 to 15.88 lead tip to body end | outline drawing | clear |
| Leads | N = 2; e 2.54, e1 5.08; b 0.65 to 0.85; pin 2 (the drain) is a cut-short centre lead with no land | outline drawing; page 1 pin picture | clear |
| Paste | **not given** | no stencil drawing | design decision: 7 x 8 openings of 1.05 mm on the tab, about 61 % |
| Position along the leads | **not given** | the drawing has no datum tying the lands to the body | design decision: the tab land's far edge at x = 7.14, where TI's KTT0002A has it |

The battery switch, Infineon's IPB020N10N5LF, has the same drawing on page 10 of its own data sheet
(Rev. 2.1): Z8B00003324 revision 01, every number the same. It uses this footprint too.

Compared with TI's KTT0002A for the CSD19536KTT (no longer on the board), Infineon's tab
land is wider (10.8 against 8.55) and longer (9.4 against 7.48), and the gap from the lead lands to
the tab is 2.15 mm against 4.65.

## 13. The audit fixes (2026-12-06)

**What to take away:** the fixes add three small diodes, two connectors
and three kinds of mechanical footprint. None has a footprint drawn
from its own maker's land pattern. That is recorded here, not fixed.

| Part | Footprint used | What it rests on | Not checked |
|---|---|---|---|
| Nexperia BAS16, BZX84-C15, BZX84-C5V1 (SOT23, JEDEC TO-236AB) | `channel:TI_DBZ0003A_SOT-23-3`, drawn in section 11 for TI's ESD2CAN24 | The same JEDEC outline: three leads, 0.95 mm between the two on one side. Nexperia's data sheets give the outline (BAS16 series page 3) | **Nexperia's own soldering footprint was not read or compared.** Pin 1 anode, pin 3 cathode on both parts (BAS16 series page 2; BZX84 series page 2) |
| JST GH 5-pin, BM05B-GHS-TBT (the two CAN connectors) | KiCad's `Connector_JST:JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical` | The same family and KiCad library as the 4-, 6- and 10-pin GH connectors of section 11 | Not compared with JST's drawing pad by pad |
| SMBJ5.0A (logic supply surge diode) | KiCad's `Diode_SMD:D_SMB`, as the SMBJ58A | Section 11 | As there |
| Mounting hole, M3 | KiCad's `MountingHole:MountingHole_3.2mm_M3` | 3.2 mm, not plated, no copper. No standard was read for the hole size | The screw's head: `layout.py` keeps copper 3.6 mm from the centre, a design decision |
| Alignment mark | KiCad's `Fiducial:Fiducial_1mm_Mask2mm` | A 1 mm copper dot in a 2 mm opening | What the assembler asks for: none is chosen |
| Test point | KiCad's `TestPoint:TestPoint_Pad_D1.0mm` | A 1 mm bare pad | |
