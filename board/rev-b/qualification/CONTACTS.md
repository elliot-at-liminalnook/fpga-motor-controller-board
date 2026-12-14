# Check the 128 switch leads and both socket pairs before release

**The transistor footprint still agrees with Infineon's drawing. The earlier contact calculation overestimated the flat area at every lead.** The corrected model still finds metal over paste at both ends of the 16 power switches on PCB `e6318867`. At one FPGA power contact a different trial finds a genuine geometric gap between the foot and the printed paste. Keep the engineering hold.

## A recess removes 23% of the strip in the earlier calculation

[Infineon's 3D model](https://www.infineon.com/package/PG-HSOF-8-1) shows a cutout in the middle of each lead tip. The [device drawing, page 10](https://www.infineon.cn/assets/row/public/documents/24/49/infineon-ipt067n20nm6-datasheet-en.pdf#page=10) calls its width b2. I had interpreted this as a narrow, flat strip of solderable metal. The new comparison uses the model's three lowest metal faces, flipped from right-handed coordinates into the board's top view. Pin 1 lands on the separate gate pad at both installed rotations.

| Geometric test | Earlier | Corrected |
|---|---:|---:|
| Offset back from the tip | 0 | 0.33 mm |
| Assumed strip length × width | 1.00 × 0.42 mm | 0.67 × 0.42 mm |
| Area outside the supplier's nominal metal face | 0.09637 mm² | 0 mm² |
| Smallest projected area on the print in the loose placement trial | 0.294 mm² | 0.1971 mm² |

The [package outline](https://www.infineon.cn/assets/row/public/packages/73/package_outline_download/infineon-pg-hsof-8-1-spo-pdf-package-en.pdf) gives 0.23 mm of setback. Allow another 0.10 mm for the drawing's general tolerance. Use 1.00 mm minimum reach from the device sheet and keep the earlier 0.42 mm strip inside the lead's 0.70 mm minimum width. Actual mold flash, tip rounding, pickup and solder spread remain open. [The placement calculation](ALIGNMENT.md) applies independently to all 128 leads.

The drawing and part sheet differ on one tab dimension. The package drawing gives 6.65 +0.30/−0.10 mm. H1 in device drawing Z8B00169619 revision 02 gives 6.55–6.75 mm. Both allow a 6.55 mm minimum. The modeled 5 × 7 mm central tab rectangle lies inside the nominal metal. Confirm the production lead frame.

## Some paste extends beyond the lowest metal face

The [direct aperture comparison](switch_contact.py) tests 800 openings against the supplier's solid. All touch the intended metal in the projection. An opening can serve a fillet beyond a lead. Overlap before heating cannot predict the final solder joint.

| Terminal on each device | Flat metal | Open stencil area | Direct overlap | Fraction of lowest face under print |
|---|---:|---:|---:|---:|
| Gate | 1.417 mm² | 2.160 mm² | 1.407 mm² | 99.3% |
| Seven source fingers and connecting strip | 11.602 mm² | 15.120 mm² | 9.852 mm² | 84.9% |
| Drain | 51.349 mm² | 32.987 mm² | 26.771 mm² | 52.1% |

Four of the 42 drain openings on each part project just 19.83% of their area onto the lowest metal. The exact circular segment at the straight edge agrees within 0.000005 mm². Adding the face 20 µm higher would raise the total projected drain overlap to 28.683 mm². The model contains overlapping solids. Take the union once and keep that second plane out of the main figure. Plating, accessible surfaces and wetting still need confirmation.

**Do not move the outer openings based on the projected area alone.** The [independent drawing test](TOLL.md) checks the complete pattern and copper. Deliberately returning two circles to the old positions puts part of each circle outside the current mask. They still touch a little metal, but they fail the manufacturer's position comparison.

The STEP file represents a nominal 11.675 × 9.90 × 2.31 mm device including its top detail. Its plastic body center sits 0.05 mm away from the center of the full span. The pose trial tests both reference points. It samples eight placement directions, both rotation signs and four stencil offsets at each nonzero [process setting](ALIGNMENT.md). All remaining claims use the lower faces. The lowest sampled drain overlap in the loose trial is 25.778 mm². One circle contributes as little as 0.0151 mm². The test erodes the nominal mask by the alignment allowance. Confirm actual transfer, voids under the tab and local temperature. Keep the mask and stencil drawings unchanged pending that evidence.

## A 5 V socket pin can touch copper and miss the print

The [Hirose reference drawing](https://s3.amazonaws.com/snapeda/datasheet/DF40C-40DS-04V-51-_Hirose_Electric.pdf) includes DF40C-60DS-0.4V(51) in both order tables. Section A–A gives a 0.30 ±0.08 mm projection. The width can be as small as 0.10 mm. For [J2501 pin 52](socket_seating.py), the following combination leaves 0.00360 mm² above copper and a **2.67 µm gap to the print**. The result holds even before allowing for a bevel.

- Use the nominal 3.38 mm row span, a 0.22 mm foot and a 0.05 mm offset at the lead. Two adjacent pitches become 0.45 and 0.35 mm. Overall span is unchanged.
- Shift the socket 0.05 mm to the right, turn it −0.5° in board coordinates and shift paste 0.03 mm left. Reduce each copper edge by 0.02 mm.
- The projected gap spans 1.80–3.56 µm across the permitted row span. Repeat on the neighboring pin 50, which carries the module's 3.3 V output. The nominal gap there is 2.68 µm.

This is a possible pre-reflow miss. Solder can flow into the gap during reflow. Separately, if pin 52 were open after assembly, the [current-sharing model](SOCKET-POWER.md) puts up to 0.251 A on another contact at 1 A with four equal 20 or 90 mΩ paths across 38 trials. Unequal paths can already exceed 0.30 A with all contacts present.

**Ask whether the assembler can demonstrate a tighter process.** A trial with 30 µm placement error, 0.25° turn, 10 µm copper loss, 25 µm mask shift and 15 µm print shift retains at least 0.00633 mm² under each of the 120 contacts. It assumes up to 50 µm local lead offset and omits 50 µm from the tip for the bevel. The drawing does not bound each interior lead's true position to 50 µm. Require a measured distribution and joint inspection. Keep the [stencil thickness conflict](PRINT.md) open.

## The second rigid mating pair still needs a mechanical solution

The [Sipeed module schematic](https://dl.sipeed.com/fileList/TANG/Primer_25K/02_Schematic) page 5 identifies two DF40C-60DP plugs. Hirose catalog page 14 gives a nominal 1.14 mm plug height. The [reference engagement drawing](https://s3.amazonaws.com/snapeda/datasheet/DF40C-40DS-04V-51-_Hirose_Electric.pdf) gives a 1.50 ±0.15 mm assembled height. Use that interlocked dimension when mated. For the two bare receptacles, the catalog's 1.60 mm maximum differs from the reference drawing's 1.65 mm. The updated 3D clearance model uses the greater value. The [packing check](PACKING.md) flags the corresponding pocket depth.

At the measured drawing separation of 13.97 mm, suppose each of four connectors shifts by up to 0.025 mm in the board plane. Centering the carrier between the two socket pairs can still leave 0.05 mm residual at each connector. Opposing 0.25° turns add as much as 0.0533 mm at the edge of the estimated contact envelope. A 0.03 mm spacing mismatch adds another 0.015 mm after centering. The 0.03 mm case illustrates using the rounded 14.0 mm drawing. The actual layout uses 13.97 mm. This bound excludes restraint, contact compliance, bow and true position. Hirose has supplied no allowable paired displacement in the material reviewed. Follow the [two-socket hold](SOCKETS.md).

## Reproduce the checks

Start with the [qualification workflow](README.md) and the [offline CadQuery environment](../independent/CLEARANCE.md). Keep the original manufacturer documents local. The [source register](step-sources.json) pins both Infineon files and the mirrored Hirose drawing by hash. The public Hirose download returned HTTP 403 in this environment. The mirrored file carries a reference watermark. Obtain a controlled lot drawing before relying on the height limits.

```sh
cd board/rev-b
python3 -B qualification/switch_step.py
python3 -B qualification/switch_contact.py
python3 -B qualification/tests_switch_contact.py
python3 -B qualification/alignment.py
python3 -B qualification/header_fit.py
python3 -B qualification/flex_fit.py
python3 -B qualification/socket_seating.py
python3 -B qualification/tests_socket_seating.py
```

[CadQuery contributors, v2.8.0](https://github.com/CadQuery/cadquery/tree/fb4c6d41863aee270c46ab64397f0d2675e74be0), Apache-2.0, unmodified. The local [reader](step_faces.py) uses the pinned Open CASCADE bindings in the isolated environment. It found 24 valid solids. After triangulation the largest area difference from an exact face was below 0.000001 mm². Refining each circle from 128 to 256 line segments per quadrant changed individual overlap by up to 0.0000148 mm² against a 0.000020 mm² comparison limit. This numerical tolerance provides no process allowance.

Inspect `switch-foot.svg`, `switch-apertures.csv`, `switch-contacts.csv`, `switch-poses.csv`, `foot-window.csv`, `foot-witness.csv` and `rigid-pair.csv` under `out/qualification/live`. Check the actual archive against the same board and unmodified print pattern.
