# The revised board gives 47 capacitors new solder pads

The [placement study](ALIGNMENT.md) now checks both dimensions and rotation for all 854 small passives. All ten KEMET 0805 exceptions retain a calculated 0.25 × 0.95 mm metal patch per end in the loose scenario. This does not establish wetting.

**The generic pads were too small for 34 flexible-termination capacitors.** A flexible termination is a conductive end coating that helps the capacitor tolerate circuit board bending. KEMET publishes separate solder-pad dimensions for it. The original board also placed the pads for 13 standard ceramic capacitors 0.025 mm closer to the center than the maker’s medium-density example. We moved them out to remove that difference.

| Order code | Count | Previous pad, mm | New pad, mm | New center spacing, mm | Drawing |
|---|---:|---:|---:|---:|---|
| C1210J155K1RACAUTO | 24 | 1.15 × 2.70 | 1.42 × 2.91 | 2.98 | [C1012, October 2025, p13 Table 3B](https://yageogroup.com/content/datasheet/asset/file/KEM_C1012_X7R_OPENMODE_SMD#page=13) |
| C0805J104K1RACAUTO | 10 | 1.00 × 1.45 | 1.24 × 1.56 | 1.90 | C1012, same table, pitch change below |
| C1206C222JAGACTU | 12 | 1.15 × 1.80 | 1.15 × 1.80 | 3.00 | [C1003, February 2025, p12 Table 3](https://yageogroup.com/content/datasheet/asset/file/KEM_C1003_C0G_SMD#page=12) |
| C1206C102KGRACTU | 1 | 1.15 × 1.80 | 1.15 × 1.80 | 3.00 | [C1010, March 2026, p9 Table 3](https://yageogroup.com/content/datasheet/asset/file/KEM_C1010_X7R_HV_SMD#page=9) |

## The 0805 pattern needs a different center spacing

Applying density B from Table 3B without a change failed four board clearances. C708, C807, C1103 and C1203 each put 0.54 mm between battery positive and return. Our rule requires 0.60 mm. Increasing each pad’s distance from the center by 0.06 mm gives 0.66 mm while preserving the recommended width and length. The rectangular courtyard grew by 0.12 mm to keep the same space around the pads.

We used this same pattern in the six series damping branches to keep one assembly drawing per part. **All ten positions need assembly approval for the change.** Across the drawing tolerances, even a 0.10 mm shift along the long axis leaves at least 0.25 mm of termination above copper on the centerline. Check rotation, wetting, paste volume and bending on real assemblies. A smaller solder mask gap or reduced electrical spacing is not an approved workaround.

## What the checks caught

On PCB `29385186edb350cdf55e63c864b81406855794e8162752e7295a3af53d3fc0a4`, the [independent comparison](chips.py) reproduced all four order-code differences. The 1210 and 0805 flexible pads were even below the smaller density C examples of 1.22 × 2.81 and 1.04 × 1.46 mm. The 1206 adjustment standardizes the pattern. No failed solder joint was observed.

On PCB `8cd909eb5f3f70a49ae0ca0cb769965c49bf2984f35f1e670bc4be1efccf9e63`, KiCad found no electrical or layout violations, missing connections or schematic differences. The [via check](SOLDER.md) found no hole closer than 0.15 mm to an opening. A via is a plated hole that connects layers. The [regressions](../tests_pcb.py) preserve the original rounded corner and also challenge the new rectangular corner. All 68 placement, connector, routing, grid and component tests passed.

The [chip audit](README.md) uses the minimum electrode length, both extremes of body length and both signs of displacement. For resistors it uses the underside dimension B2. For capacitors it uses B. It checks both physical pad sizes, the opening layers, 0.025 mm mask expansion and zero paste reduction. A 1 µm equality tolerance covers coordinate conversion, not manufacturing variation. Of 847 Yageo and KEMET positions, 837 passed this limited check and 10 have the pitch exception above. The minimum overlap over all 847 remains 0.10 mm with a 0.10 mm axial shift. The minimum pad extension beyond a centered body end is 0.25 mm.

Two other capacitor types need an assembly check. On 37 CC1210KKX7R8BB226 and nine CC1210KKX7R0BB225 positions, the widest permitted body exceeds the standard pad by 0.10 mm in total. A centered body can extend 0.05 mm on each side. This is a dimensional observation. The order sheets do not establish a side-overhang acceptance rule. Obtain the manufacturer's land and process guidance before deciding whether to enlarge these pads. This test cannot establish solder joint quality or component-body clearance.

## Rebuild the evidence

Follow the [qualification commands](README.md). The local cache uses `docs/datasheets/revb/kemet-c1012.pdf`, `kemet-c1003.pdf` and `kemet-c1010.pdf` from the linked sources. [The reader](chips.py) verifies SHA-256 against the inspected revisions. It records each original document, URL, hash, page, case, issue and dimensional limits in `chip-sources.json` and every placement in `chip-lands.csv`. Run `independent/run.sh orientation` separately to check the installed geometry and orientation against [the second transcription](../independent/drawings.py).

## Change 54 positions to match five more maker drawings

The board now leaves the optional bus terminator bare. The previous stencil printed two deposits on R2304 even with the part omitted. The revised board has 4,640 paste apertures. Keep its copper pads for the alternative assembly. A fitted R2304 needs a separate process.

| Part and count | Earlier land, mm | Revised land, mm | Source and reason |
|---|---|---|---|
| Infineon 2EDN8534F, 2 | 1.55 × 0.60 on rows 5.40 apart | 1.47 × 0.65 on rows 5.53 apart | [PG-DSO-8 drawing, p29](https://www.infineon.cn/assets/row/public/documents/24/49/infineon-2edn8534f-datasheet-en.pdf). Center the leads on the maker's rows. The serial memory keeps its own dimensions. |
| Nexperia BAT54H, 12 | 1.10 square | 1.20 square with 1.10 square paste | [Reflow drawing, p5](https://assets.nexperia.com/documents/data-sheet/BAT54H.pdf). Keep the band at pad 1. Check mask and print centering. |
| onsemi BZX84C12LT1G, 12 | 1.475 × 0.60 on rows 1.875 apart | 0.95 × 0.56 on rows 1.95 apart | [Case 318AV, p9](https://www.onsemi.com/pdf/datasheet/bzx84c2v4lt1-d.pdf). Keep the anode at pad 1 and cathode at 3. |
| Murata BLM21PG221SN1D, 1 | 0.80 inside, 2.85 overall, 1.40 wide | 1.20 inside, 3.20 overall, 1.00 wide | [PG series, p7](https://datasheet.lcsc.com/datasheet/pdf/1addff62e5484bf39ea4690b7cc5dd21.pdf?productCode=C85840). Use the 35 µm copper example. Move FB2401 by 0.30 mm for body clearance. |
| Panasonic ERJ-P08, 27 | 1.80 inside, 4.05 overall, 1.75 wide | 2.00 inside, 4.40 overall, 1.60 wide | [Mounting ranges, printed p82](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL9.pdf). The earlier pads fell short of the minimum inner and outer spans. |

I compared PCB digests `da3ea6a0` and `4ca3c3f6`. The larger encoder lands exposed nine spacing errors in the first rebuild. Moving the two 3.3 V vias and rerouting one B encoder line restored clearance. KiCad found zero violations, open connections or schematic differences. The 0.15 mm opening-to-hole test passed. All 41,745 Ethernet samples had a return reference. The drawing and orientation check covered 321 placements including mechanical holes. It deliberately excluded 848 others.

Check the [source register](maker-sources.json) for file hashes, editions and mirror details. These changes match nominal drawings. They do not establish assembly yield. The [fixture tests](../tests_pcb.py) include a separate conflict between two diode polarity marks because the revised mark avoids the historical collision.
