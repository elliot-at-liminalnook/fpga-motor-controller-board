# Source of this folder

An untouched copy of part of the community project **vesc6_open_hardware**
by craigg96. Our working copy, which may be changed, is in
[sim/baseline_vesc6/kicad](../../../sim/baseline_vesc6/README.md).

| | |
|---|---|
| Repository | <https://github.com/craigg96/vesc6_open_hardware> |
| Commit | `1a11171913bd54e77269862e8c9f013df70e8481`, dated 2026-09-14 |
| Copied | 2026-11-25 |
| Licence | MIT, copyright 2025 craigg96. See [LICENSE](LICENSE). |
| Made with | KiCad 9 |

## What was copied

- The KiCad project: six schematic sheets, the board, the project file
  and the author's three custom footprints.
- The author's README, parts list and placement file.
- The firmware hardware-configuration files in `Software/hwconf`.
- The three PDFs in `Published Schematics`: two schematics and a manual.
  Only one, `VESC_6_mk5.pdf`, is kept in git (see the note below).

## What was left out

About 63 MB that this project does not need: 3D models, photographs,
X-ray images, the Gerber archive, a connector drawing and the compiled
firmware. They are in the repository above.

## A note on the PDFs in `Published Schematics`

These came with the repository and are not covered by its MIT licence.

- `VESC_6_mk5.pdf` is the same file as the one reviewed in
  [../vesc6](../vesc6/README.md).
- `VESC_6_mk4.pdf` has not been reviewed, and where its licence is
  stated has not been found. **It is not kept in git** (removed on
  2026-12-09; `.gitignore` lists it). It is in the repository above.
  The commits before that date still hold it.
- `V6mk6.pdf` is **not a schematic**, despite the folder name. It is
  Trampa's user manual for the VESC 6 MkVI, revision 1.0, dated
  2022-07-04. It is reviewed in
  [../vesc6_mkvi_manual](../vesc6_mkvi_manual/README.md). It is Trampa's
  document and carries no open licence, so leave it out of anything
  published from this project.
