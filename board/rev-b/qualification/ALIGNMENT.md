# The Ethernet corner pads and FPGA sockets need assembly evidence

**Keep the manufacturer's pad patterns on PCB `bffa57f7` pending a process comparison.** All 3,509 modeled contacts overlap exposed copper when centered. At 0.05 mm translation and 0.5° rotation, the test cannot establish contact on the four corner pins of Ethernet chip U2401. Three carry supply or data. The two FPGA sockets also lose the calculated margin to the solder paste in that study. This is an assembly hold.

## Ten wider-spaced capacitors retain a contact patch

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

The test considers 1,708 chip ends, 1,681 TI contacts and 120 Hirose contacts. It bounds the overlap between an assumed straight strip on a contact and a rectangle inside each land. It subtracts corner curvature, edge or registration loss and the rotation of the rectangle. It adds the motion of the center about the body datum to the translation error. A further shift across a lead row probes sensitivity to the lead position. The test uses independent extremes of interval positions. It makes no claim of a production tolerance from a lead drawing.

The calculation omits curved lead ends and uses only the central half-width and half-length of exposed thermal pads. The [checks](tests_alignment.py) include a direct rotated polygon comparison, a wrong contact and a reversed socket. The other 519 named component pads have [drawing comparisons](DEVICES.md) only in this calculation. The archive still has to match every position and pin.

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
