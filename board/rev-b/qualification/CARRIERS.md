# Confirm six TI packing options before machine setup

**All 1,681 numbered pad centers at 140 locations match the intended mounting views.** Each of the 37 Texas Instruments (TI) order codes has a consistent pin 1 corner across the packing options we could verify. We cannot infer the actual reel, the assembly machine's zero angle or pickup reliability from those drawings. Keep assembly on hold.

The checks cover Revision B PCB `741df1133e7f577c87cf4b777e89aa6c614deb6d1db007c5f99534ed1c9955b6`. The [order and pin checks](TI.md) establish electrical intent separately. The manufacturing readback must also match these positions in the final ZIP.

## Six order codes need a lot check

**Twelve of 63 distinct reel options leave zero or negative space along one nominal axis.** They concern 26 placements. A pocket is the recess in the carrier tape that holds one component. A tight pocket can complicate pickup. TI gives nominal cavity targets, not measured dimensions or their tolerances. A supplied part can also be smaller than its drawing limit. These flags alone do not justify changing board copper.

| Full ordering code | Sites | Axis | TI nominal pocket in mm | Package maximum in mm | Smallest difference in mm |
|---|---:|---|---:|---:|---:|
| ESD2CAN24DBZRQ1 | 1 | Width | 2.90 | 3.04 | −0.14 |
| REF3425IDBVR | 1 | Depth | 1.37 | 1.45 | −0.08 |
| TPD2E007DCKR | 12 | Length | 2.40 | 2.40 | 0.00 |
| TPD4E1U06DBVR | 8 | Depth | 1.37–1.40 | 1.45 | −0.08 |
| TPS2553DBVR | 2 | Depth | 1.37–1.40 | 1.45 | −0.08 |
| TPS3808G33DBVR | 2 | Depth | 1.37–1.40 | 1.45 | −0.08 |

The [U2302 tape report](https://www.ti.com/packaging/docs/carriermaterial/downloadCarrierReport?OPN=ESD2CAN24DBZRQ1) puts pin 1 in the lower left. This turns the length on [the package drawing, p. 23](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf#page=23) into the pocket width. Confirm the actual pocket profile, lead clearance, feed direction, markings and pickup height with the assembler. Repeat for each lot and alternative carrier.

## Both TI sources agree where they overlap

**All 49 exact tape entries found in the data sheets have matching carrier rows.** Of 76 carrier entries, 63 have distinct combinations of code, pin count, reel, pitch, pocket and quadrant. The data sheets independently list 43 of these combinations. The remaining 20 use only the dedicated reports. The pinned LM5013DDAR and REF3425IDBVR data sheets have no matching tape table. The [carrier register](ti-carriers.json) links to each exact report. Both sources come from TI and can share the same underlying data.

[carriers.py](carriers.py) joins wrapped order codes without dropping suffixes. It checks the package prefix and perimeter pin count. It compares all printed numeric fields and pin 1 quadrant for each exact data sheet match. It reports repeated rows, extra variants and source page numbers.

### The angles describe a drawing

**Use only the top view.** The tape advances to the right with the sprocket holes above it. TI divides each pocket into four quarters. The following turns bring pin 1 to the upper left of the unrotated mounting view.

| Pin 1 | Position | Counterclockwise turn | Board locations |
|---|---|---:|---:|
| Q1 | Upper left | 0° | 98 |
| Q2 | Upper right | 90° | 3 |
| Q3 | Lower left | 270° | 39 |
| Q4 | Lower right | 180° | 0 |

Add the board angle to that turn and wrap at 360°. Compare every [drawing center](../independent/drawings.py) against its numbered board pad. Allow 0.501 µm per axis for coordinate rounding. The largest difference is below 0.001 µm. The construction checks board geometry and records the required relative turn. It cannot detect a mislabeled reel or determine how a feeder presents it.

## Four order records needed corrections

**[The PDF reader](outline_read.py) reproduced two transcription errors across four order codes.** The DBZ0003A lead span starts at 2.10 mm. The earlier table said 2.18 mm for ESD2CAN24DBZRQ1, LM4050AEM3-2.5/NOPB and TLV76050DBZR. DCT0008A gives a 0.30 mm maximum lead width for SN74LVC1G123DCTR. The earlier table said 0.38 mm.

The reader locates 260 fields at marked coordinates in the original drawings. The 1.5 PDF point search allowance covers text location only. Numeric limits must agree exactly. Where TI gives a span as a nominal dimension plus or minus a tolerance, the script computes the extremes. Seven more fields on the UCC14141 drawing require a separate visual reading because it lacks a text layer. For TPS3700 the package comparison uses a DDC0006A drawing in the TLV62569 data sheet. [The register](ti-sources.json) pins the original sources.

Drawing checks cover the declared dimensions in `ti-outline.csv`. The separate [terminal study](ALIGNMENT.md) addresses solder contact. Actual position tolerances, coplanarity, the effect of molding flash and inspection evidence remain open.

## Reproduce the comparison locally

Run after the inventory and TI checks in [the build sequence](README.md). Use the original documents at the registered paths. Generated TI carrier reports include creation metadata and fresh downloads can have different hashes. Review any replacement before updating the register. No manufacturer document is redistributed with the review package.

~~~sh
cd board/rev-b
python3 -B qualification/outline_read.py
python3 -B qualification/carriers.py
python3 -B qualification/tests_carriers.py -v
~~~

Read `out/qualification/live/ti-outline.csv`, `carriers.csv` and `carrier-placements.csv`. The JSON files bind those tables to the source files and board. The tests include an incorrect suffix, mixed pin 1 corners, a reflected part, a rotated placement, an invalid size and both original transcription errors.
