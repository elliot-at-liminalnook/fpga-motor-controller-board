# The revised board gives 47 capacitors new solder pads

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
