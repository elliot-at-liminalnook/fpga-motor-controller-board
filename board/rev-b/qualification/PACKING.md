# Resolve two reel discrepancies before assembly planning

**The parts list still uses 145 ordering codes at 1,131 positions.** Two supplier documents disagree with the packing information needed to schedule the line. They affect 39 fitted positions on board `e6318867`. The board quantity stays the same. Keep the package on engineering hold.

| Code | Finding | Consequence |
|---|---|---|
| Yageo CC1210KKX7R8BB226 | The [individual sheet](https://yageogroup.com/download/specsheet/CC1210KKX7R8BB226) gives 1,000. The [family book](https://yageogroup.com/content/datasheet/asset/file/UPY-GPHC_X7R_6_3V-TO-250V), page 10, Table 8, gives 500 for 22 µF at 10–25 V. This part is 25 V. The distributor lists 500. | One controller uses 38. Without scrap a reel could cover 13 or 26 boards. Confirm the suffix and quantity on the manufacturer's lot label. |
| Bourns SRR1208-680YL | [Page 2](https://www.bourns.com/docs/product-datasheets/srr1208.pdf) gives 400 at 20 mm pitch, or 8,000 mm. The drawing labels the component run 11,200 mm. | Check the actual carrier length, indexing and count for L801. |
| Microchip 25LC256-I/SN | The order string lacks the T reel suffix. | Keep the supply format for U2103 unverified. Obtain the packing designation before setting up the feeder. |

## Check 66 parts at the height where they sit in the tape

A pocket is the shaped recess that carries one part through a placement machine. Clearance depends on height because the pocket tapers. A small or negative number in this screen means the assembler needs a cross-section. A package drawing can include plastic above the narrow part of the pocket.

The [TI screen](CARRIERS.md) flagged 26 placements across six codes using nominal pockets. Seven more codes add 40 placements. The table compares the short side of the maximum package with the printed pocket width. The last column subtracts the published pocket tolerance, where available.

| Part | Count | Nominal spare, mm | Minimum spare, mm |
|---|---:|---:|---:|
| 2EDN8534FXTMA1 brake driver including mold allowance | 2 | −0.28 | unknown |
| B40910A0107M100 capacitor can only | 16 | +0.10 | −0.10 |
| BAT54H,115 diode | 12 | +0.03 | −0.02 |
| BLM21PG221SN1D ferrite bead | 1 | 0 | −0.10 |
| D1WEL1206MR330F-T5 resistor | 6 | +0.15 | −0.05 |
| SRP4020TA-R47M inductor | 1 | +0.09 | −0.01 |
| DF40C-60DS-0.4V(51) socket | 2 | +1.02 | unknown |

For the two FPGA sockets the issue is depth. [Hirose EDC3-311352-00](https://s3.amazonaws.com/snapeda/datasheet/DF40C-40DS-04V-51-_Hirose_Electric.pdf) includes the exact 60DS row on both sheets. Section F–F gives 1.65 ±0.15 mm inside the tape. The maximum socket height on sheet 1 reaches 1.65 mm. The catalog gives 1.60 mm. Confirm which limit applies, the actual seated height and the cover film. The small difference alone does not prove a feeding problem.

For the brake driver, excluding the allowed extra plastic changes −0.28 to +0.22 mm. For the capacitor, the 11.2 mm tab span lies at a different height. A separate check must cover it. For the diode, the depth can reach zero spare too. The other two dimensions and missing tolerances appear in `other-carriers.csv`.

The 16 IPT067N20NM6ATMA1 power switches have nominal spare of 0.10 × 0.12 × 0.20 mm in the [PG-HSOF-8-1 drawing](https://assets.infineon.com/is/image/infineon/infineon-pg-hsof-8-1-tnr-png-packing-en.png). Infineon does not give individual pocket tolerances there. The orientation check matches all eight gate and source pads to the printed lead order. It also checks the brake driver corners, negative band on each bulk capacitor and cathode on each diode. All 46 views match the board after rotation. Confirm the actual feeder reference and polarity before any future assembly.

## Keep two order identities partial

The [Nexperia declaration](https://www.nexperia.com/chemical-content/BAT54H.html) dated December 13, 2026 links BAT54H,115 to 934059278115, SOD123F and tin plating. We retained the observed facts and their hash. The original raw declaration still needs archiving. [Change notice CN-202308011F](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5646/CN-202308011F.PDF) and [row 195 of the accompanying table](https://qcm.nexperia.com/Document/DOC-561752/PCN-FORM-CN-202308011F.xlsm) distinguish the commercial device from BAT54H-Q. The [115 carrier](https://assets.nexperia.com/documents/packing-information/SOD123F_115.pdf) puts the cathode band toward the holes. Confirm the AG marking, reel and finish.

For C911, the [exact Yageo order sheet](https://yageogroup.com/download/specsheet/CC0603JRNPO9BN131) specifies 130 pF, 5%, 50 V, 4,000 per paper reel. Its 0.20–0.50 mm termination range lies inside the family range of 0.20–0.60 mm. The standard family value table omits 130 pF. Confirm the specific ordering option with Yageo.

## Reproduce the carrier checks

Run after the inventory and manufacturer drawing checks from the [qualification workflow](README.md). Use the project geometry environment. Keep the pinned source files local. The change table reader opens only verified XML entries. It never starts a spreadsheet application or executes macros.

```sh
cd board/rev-b
python3 -B qualification/packing.py
python3 -B qualification/other_packing.py
python3 -B qualification/tests_packing.py -v
```

Check `out/qualification/live/chip-packing.csv` for 81 passive codes at 854 positions. The program compares every printed body limit with the family envelope and resolves packing exceptions. It records quantities from 24 individual sheets. The 57 remaining codes use family quantities. Both 178 and 180 mm are nominal 7 inch reel labels. Confirm actual dimensions. `carriers.csv` and `carrier-placements.csv` cover 37 TI codes at 140 positions. `other-carriers.csv` covers 27 more codes at 137 positions, including one tube and the unconfirmed memory format. `other-orientations.csv` contains the four additional drawing rotations. The [source register](packing-sources.json) records what we could retain. Each generated order entry also links the relevant device and carrier documents. Keep actual lot fit, handling, machine zero and part availability open.
