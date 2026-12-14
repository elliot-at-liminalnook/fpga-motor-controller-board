# The Ethernet corner pads and FPGA sockets need assembly evidence

**Use the [width-dependent lead check](LEADS.md) alongside the fixed movement trials below.** TI’s primary position zones allow a wider test range on some narrow leads. The 50 µm placement case can leave 24 of the 56 replayed signal contacts clear of their printed paste.

**Keep the manufacturer's pad patterns on PCB `e6318867` pending a process comparison.** All 3,900 modeled contacts overlap exposed copper when centered. At 0.05 mm translation and 0.5° rotation, the test cannot establish contact on the four corner pins of Ethernet chip U2401. Three carry supply or data. The two FPGA sockets also lose the calculated margin to the solder paste in that study. This is an assembly hold.

## Ten wider-spaced capacitors retain a contact patch

[Check the side overhang and opposite solder deposit](FIT.md) on all 34 KEMET flexible capacitors. The same study reports the 16 Ethernet jack holes and enclosure fit.

The [KEMET spacing change](LANDS.md) preserves a 0.25 × 0.95 mm rectangle at each end under the loose placement scenario. This covers C111, C211, C311, C411, C511, C611, C708, C807, C1103 and C1203. These ten use C0805J104K1RACAUTO. The check assumes conductive material across the minimum width of the component at the shortest underside termination. It cannot establish wetting, side coverage, bending strain or a process yield.

Across 854 small resistors and capacitors the smallest modeled copper patch remains 0.0243 mm² under that same scenario. [The test](alignment.py) includes the unpopulated R2304 in the copper study. Its position receives no paste. Inspect the separate [stencil study](PRINT.md) for transfer limits.

## Four assembly scenarios bracket the uncertainty

These are sensitivity cases, without an agreed fabrication process. Dimensions in the table are micrometers except rotation. The component dimensions vary over the [order-specific drawings](README.md) even in the centered trial.

| Trial | Placement radius | Rotation | Copper edge loss | Mask registration | Paste registration | Additional lead position error |
|---|---:|---:|---:|---:|---:|---:|
| Center | 0 | 0° | 0 | 0 | 0 | 0 |
| Tight | 25 | 0.25° | 10 | 25 | 20 | 25 |
| Study | 50 | 0.5° | 20 | 40 | 30 | 50 |
| Loose | 100 | 1° | 25 | 50 | 50 | 50 |

The test considers 1,708 chip ends, 1,681 Texas Instruments contacts, 120 Hirose socket contacts and 391 other contacts. It bounds the overlap between an assumed straight strip on a contact and a rectangle inside each land. It subtracts corner curvature, edge or registration loss and the rotation of the rectangle. It adds the motion of the center about the body datum to the translation error. A further shift across a lead row probes sensitivity to the lead position. The test uses independent extremes of interval positions. It makes no claim of a production tolerance from a lead drawing.

The calculation omits curved lead ends and uses only the central half-width and half-length of exposed thermal pads. The [checks](tests_alignment.py) include a direct rotated polygon comparison, a wrong contact and a reversed socket. The [special checks](contact_checks.py) treat the remaining 128 named pads separately. The archive has to match every position and pin.

| Trial | No positive lower bound for contact with copper | No positive lower bound including paste |
|---|---|---|
| Center | None | None |
| Tight | 4 Ethernet chip corners | Same 4 |
| Study | 4 Ethernet chip corners | Same 4 and 120 socket pins |
| Loose | 120 socket pins, 32 converter pins, 20 Ethernet chip pins and 8 Ethernet protection pins | Same 180 and 8 U902 pins |

A zero bound means the rectangle calculation cannot prove overlap. For example, in the study the Hirose sockets still retain a calculated 0.0135 mm of contact width on copper. The [Hirose DF40 drawing](https://www.hirose.com/en/product/series/DF40), January 2025, page 8, gives a 0.12 ±0.02 mm contact width. With the rows centered, the 3.38 ±0.2 and 2.88 ±0.2 mm outlines leave a common 0.05 mm exposed strip from 1.54 to 1.59 mm on each side. Confirm heel length, actual pitch and centering against the part and the placement machine. Surface tension can move a part during reflow.

## The four Ethernet corners have a specific failure case

U2401 pin 6 powers the analog receiver. Pin 18 receives data and pin 24 transmits data. The external oscillator makes pin 12 unused. All four use 0.25 mm square copper with a 0.05 mm corner radius. [TI drawing 4221088/B](https://www.ti.com/lit/ds/symlink/dp83825i.pdf#page=96), PDF pages 96–98, specifies the package and shows the matching example land and print pattern.

On the largest 3.10 mm body, take the shortest 0.15 mm terminal measured from the package edge. In local coordinates its inner point is 1.40 mm along each axis. This coincides with the center of the 0.05 mm outer pad arc. At zero rotation the patch covers a quarter circle, or 0.00196 mm². A diagonal 0.05 mm outward displacement makes it tangent. A further 0.01 mm of copper loss opens a 0.01 mm gap even with a square outer contact. [The polygon test](corner_fit.py) reproduces both results. Increasing the arc resolution from 48 to 128 segments per quadrant changes patch area by at most 0.00000031 mm² in the checked set.

The drawing gives the 0.05 mm corner recess as typical. Reading the 0.15 mm dimension as metal length starting at the recess gives an extra 0.05 mm toward the center. That alternative retains overlap in the study. Keep both readings until the manufacturer confirms the exact contact limits. [TI SLUA271C, page 13](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=13) discusses placement recognition and self-alignment. Direct pre-reflow area has no published pass threshold for this assembly.

## A larger land with the same paste volume merits a process trial

For the study scenarios, the [sampled model](corner_process.py) calculates the area common to the terminal, exposed metal and paste. It combines nine body and terminal extremes with eight translation directions, three angles and eight stencil shifts. It assumes a half-width rounded outer contact corner. The lead moves as part of the dimensioned body without a further independent shift. [The clearance check](corner_layout.py) compares proposed outward extensions to existing copper without modifying it.

| Corner pattern at U2401 | Zero copper patches out of 216 | Zero common patches out of 1,728 | Smallest common fraction across both readings | Extra paste |
|---|---:|---:|---:|---:|
| Current drawing | 13 | 106 | 0% | 0% |
| Extend 0.10 mm on each outer side, center the same opening 0.05 mm farther out on each axis | 0 | 0 | 4.34% | 0% |
| Same copper, center a 0.30 mm opening | 0 | 0 | 10.12% | 45.56% |

Counts use the edge reading. With the other reading the current pattern has zero misses in this study. The counts sample selected combinations, so they cannot predict a defect rate. The equal-volume option still misses 93 of 1,728 loose cases under the edge reading. A positive area alone can be too small to form a reliable joint.

The 0.10 mm extension keeps 0.20 mm to other copper, 0.15 mm of solder mask between lands and at least 1.389 mm to a drill in the saved geometry. Increasing both land and opening to 0.35 mm adds 99.41% paste at these pins. Neither change has a qualified assembly process. Before deviating from TI's example, compare measured bottom contacts, actual stencil registration, paste transfer and joint inspection. Any board change needs a new layout check, Ethernet length tuning, signal checks and manufacturing archive.

Run the [qualification sequence](README.md). Review `terminal-fit.csv`, `terminal-skips.csv`, `phy-corner.csv`, `phy-layout.csv` and `phy-process.csv` for the pin-level results and alternatives.

## The added 391 contacts retain overlap under the stated assumptions

**The smallest added contact with paste has a calculated 0.0432 mm² patch in the loose scenario.** It belongs to a Vishay BAV21WS detector diode, including D101. The 128 power transistor leads retain at least 0.1971 mm² each after [excluding the toe recess](CONTACTS.md). For a drain tab the 0.391 mm² result describes one common region inside one circular stencil hole. The [full tab check](TOLL.md) checks the pattern separately. The numbers describe possible overlap before solder melts.

The [terminal model](terminal_shapes.py) uses dimensions from the [device sources](maker-sources.json). It treats the lead row, shifted stencil and mask as separate shapes. A rectangular contact must fit inside all three for a positive result. For larger tabs the program chooses a single continuous region and inscribes a rectangle in each circular opening. It never fills a gap between openings. [Tests](tests_alignment.py) compare bounds against rotated polygons and plant reversed pins, a missing paste pattern, a smaller pickup, an offset anchor and a wrong drill.

Use these additional assumptions when reading `terminal-fit.csv`.

- Infineon power switch, page 10. Center the package on the full span H. At the leads skip 0.33 mm at the recessed tip and retain an inner strip 0.42 mm wide. The original reading of b2 included the recess. Assume a 5 × 7 mm inner drain area. Confirm the pickup reference and actual exposed tab.
- TDK link capacitor, page 5. Assume a 1 mm square of contact inward from each lead tip. Two support surfaces on each end still require solder. The drawing recommends 0.2 mm paste thickness. Resolve the [stencil conflict](PRINT.md) before assembly.
- SiTime oscillator, page 11. Use an inner 0.18 × 0.60 mm contact rectangle near the flat end. Verify the setback and curvature. Vishay V10P10, page 4. Assume each small lead gives 0.50 mm of width and use a 3 mm square inside the large tab.
- For rectangular chip ends, assume the minimum underside depth across the smaller stated width. For formed leads, inspect the foot angle, standoff and coplanarity. A flat drawing alone cannot establish them.

## The remaining 128 pads have four different checks

**None of these 128 entries counts as a measured joint or a rectangular terminal test.** The rows in `terminal-skips.csv` state the evidence and the missing information.

| Connections | Result on this board | Next action |
|---|---|---|
| 78 JST signal pins and 20 anchors | At the outer pin of a 12-position header, the study leaves 0.064 mm around the assumed center. The loose case runs 0.069 mm past the conservative inner opening. | Obtain true position, width, heel and anchor tolerances. |
| 14 plated holes at J2401 | Nominal copper rings measure 0.30–0.35 mm. A trial with holes 0.10 mm larger, centers shifted 0.10 mm and 0.025 mm outer loss leaves 0.125–0.175 mm. | Compare actual maximum pin diagonals with minimum finished holes and confirm plating capability. |
| 14 shunt sense connections | Each sense trace joins the main land over 0.050 × 0.300 mm on one copper layer. They use no separate solder. | Check [measurement error](../fields/README.md) with current in the hot shunt. |
| Two split terminals on L801 | The full centered end envelope retains 0.178 mm to the inner window under the loose trial. | Check the split surfaces and solder volume. |

The [JST catalog](https://www.jst-mfg.com/product/index.php?lang=2&series=105) gives land positions for a top-entry part. Turn the mounting view through 180° to match the board. The detailed BM08 drawing requires a separate agreement and contact information. This study uses only the public assembly drawing. The center test assumes each lead lands at the recommended pad center. [Bourns SRR1208, page 1](https://www.bourns.com/data/global/pdfs/SRR1208.pdf#page=1) gives 5.0 ±0.2 mm across both tabs together. The individual contact widths remain unknown. The two unnumbered locating holes on J2401 use the [separate jack comparison](DEVICES.md).

## The JST plugs stand 7.3 mm high in the reference drawing

**Correct the ten top-entry models on PCB `741df113`.** The 7.9 mm height in the earlier envelope was a transcription error. The [JST GH catalog](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf#page=2), PDF dated April 10, 2026, shows a 7.3 mm mated reference height on p2 and a 4.05 mm header on p3. The cable extends above that reference. Keep plug insertion and wire access separate. Recheck CadQuery clearances and the STEP export with the corrected envelopes.

The [additional drawing comparison](header_fit.py) covers every signal and anchor on all ten headers. It reads the dashed terminal outlines in the manufacturer's vector drawing. A local 1.25 mm pitch sets the scale. The 4.25 mm depth checks the other direction. The drawing breaks across the row, so the program uses the p3 table for actual widths of 8.25, 10.75, 13.25 and 18.25 mm. It checks each 0° or 180° placement against the mounting view and tests the two anchors separately. The source hash and page location appear in [the register](maker-sources.json).

The dashed signal strips measure about 0.20 × 0.75 mm in the illustration. Use 0.70 mm of that depth to match the side projection. The two anchor strips measure about 0.20 × 2.20 mm. These are **illustrations without guaranteed solderable area**. The direct detailed drawing and STEP file requests returned 403. The second trial halves both width and depth around the same center. It asks how sensitive the result is to a smaller useful contact.

| Assumed usable area | Smallest width over copper, exposed mask and paste in the loose trial | Smallest area |
|---|---:|---:|
| Signal, 0.20 × 0.70 mm | 0.108 mm | 0.07353 mm² |
| Signal, 0.10 × 0.35 mm | 0.058 mm | 0.02023 mm² |
| Anchor, 0.20 × 2.20 mm | 0.200 mm | 0.41354 mm² |
| Anchor, 0.10 × 1.10 mm | 0.100 mm | 0.11000 mm² |

The first check subtracts all possible rotation from both axes. Here the outer pins move mostly along their long dimension. Accounting for that direction restores transverse overlap in these examples. A second calculation physically rotates the polygons around the part center at −1°, 0° and +1° with 16 offset directions. All 672 placements of the narrowed 12-position example retain at least the calculated area. The result leaves 98 terminals open for the missing tolerances and assembly evidence. It does not count them a second time in the original 3,900 terminals.

After the device and envelope checks run `python3 -B qualification/header_fit.py` and `python3 -B qualification/tests_header_fit.py` in the verified geometry environment. See `headers.json` and `headers.csv`. A missing vector outline, 7.9 mm height, reversed header, shifted pitch or lost anchor fails the test.
