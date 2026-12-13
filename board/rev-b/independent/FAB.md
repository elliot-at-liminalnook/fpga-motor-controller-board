# The first extracted board matched its KiCad source

**The December 13 trial reproduced all 13 plotted layers on Linux.** This proves that the ZIP carried the exported design. A mistake in the design can appear identically on both sides. Keep the engineering hold through the final review.

- PCB `75b745b` has SHA-256 `35bb12746aac8374a7c92bdd2e32d601b769cddbd9ddfd4fb957500484b05e58`.
- The trial ZIP has SHA-256 `27d7ab45acd6e6668983961225fffc5aade9b51aaade11136505687b522e3000`. It contains 135 files plus the manifest. Keep its results separate from later packages.
- The [exporter](../manufacturing/cam.py) copies a clean project before running KiCad 10.0.9. KiCad writes local preferences even when exporting. The exporter removes this generated file and requires all 108 project sources to remain identical.

## All copper connections and drill hits matched

The [independent adapter](case_fab.py) reads the ZIP into a fresh folder. It checks paths, file types, size bounds, duplicate names, the SHA-256 manifest and the source files. It exposes the extracted files read-only to [kicad-fab-check by Creopus AI Private Limited](https://github.com/creopus/kicad-fab-check/tree/64ffb19852abc824e286ff33ce15fbde8abee7da) under Apache-2.0. The upstream program runs unmodified. Preserve its LICENSE and NOTICE.

| Check | Source and extracted ZIP |
|---|---|
| Copper | Six layers match from F.Cu through In1–4.Cu to B.Cu |
| Coatings and outline | Mask, paste and legend on both faces plus Edge.Cuts match. The empty bottom paste is intentional. |
| Holes | 4,277 plated and 22 unplated. All 4,299 positions, diameters and classifications matched. Neither source contains slots. |
| Copper connections | All 8,257 endpoints named and compared in 806 physical groups. Zero opens, shorts or unresolved pixel cases. |
| Electrical test file | IPC-D-356 comparison covers 4,007 pins and 666 named nets. |
| Assembly positions | 1,111 full positions with matching side, rotation and location. Omitting R2304 leaves 1,110. Fourteen wire lands and twelve test points have no machine placement. |
| Exact replay | All 13 Gerbers, both Excellon drill files, the position file and the test netlist match after removing timestamp differences. |

The 806 copper groups include isolated contacts and unconnected pins. The 666 names describe schematic nets. The comparator checks the grouping on both sides independently of name.

The grid uses 40 pixels/mm or 25 µm per pixel. A 0.10 mm trace spans four pixels. We use zero translation, no explained differences and no report-only layers. Exact replay catches changes below this grid. A single layer comparison alone cannot prove electrical connectivity. This tool does not inspect the component order codes, drawing legibility, board stack performance or mechanical fit.

## Planted failures were detected

The unmodified upstream fixture generator makes disposable projects. The clean board passed. Cutting a copper neck opened one connection. Disconnecting a plated hole opened one connection. Bridging two traces produced one short. Each faulty board failed the upstream gate. The wrapper checks the error type and count.

Run from the repository root. The first command produces a trial package for testing. Supply the actual final package to the second command for delivery evidence.

~~~sh
python3 -B board/rev-b/manufacturing/cam.py --trial
board/rev-b/independent/run.sh fab --archive /absolute/path/to/package.zip
python3 -B board/rev-b/manufacturing/tests_archive.py -v
~~~

The [archive tests](../manufacturing/tests_archive.py) change one entry, attack file paths, alter copper and insert unpopulated parts. The readback must reject each case. The independent report records the ZIP digest and links the result to the current KiCad sources.
