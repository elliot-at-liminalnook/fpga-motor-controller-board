# Rev A assembly process review

**HOLD the stencil and hole treatment.** The existing Gerbers describe
openings. The assembler still needs to choose a foil profile and verify
paste release, wetting and voiding. The hole list in the fabrication
folder remains authoritative. These comparisons change no artwork.

## Paste volume and release

Across all 2,663 openings on 541 parts the minimum metal web between
openings is 0.200 mm. The nearest edges belonging to separate components
are 0.582 mm apart at C17 and C13. The two remaining placed items are
through-hole headers without paste. Treat these as nominal dimensions
before manufacturing tolerances.

A thick stencil gives more paste but can retain it in small openings.
Divide each opening area by its perimeter times foil thickness. Use
0.66 as a process screen from [TI SPRAAV2A §6.1](https://www.ti.com/lit/an/spraav2a/spraav2a.pdf).
The note concerns package-on-package assembly. Actual transfer depends
on foil finish, paste and process. Use a print trial for this design.

| Uniform foil | Lowest ratio | Openings below 0.66 |
|---|---:|---:|
| 0.100 mm | 0.698 | 0 |
| 0.120 mm | 0.581 | 120, all on J12 and J13 |
| 0.125 mm | 0.558 | 120, all on J12 and J13 |
| 0.150 mm | 0.465 | 280, including both sockets and drivers |

**First option to quote.** Compare the [initial two-level
proposal](MANUFACTURING.md) with 0.125 mm over most of the board,
0.100 mm locally at the two sockets and 0.150 mm at the six terminals.
This would clear the ratio screen at every opening. Request step
transition drawings, achievable thickness tolerances and measured paste
volumes before choosing. Check the following separately.

- **J12 and J13.** Each of the 120 openings is 0.18 × 0.62 mm, 79.7%
  of the 0.20 × 0.70 mm land. The [DF40 source](../datasheet-log.md)
  HRS p. 21 gives 0.12 mm foil and 80% opening. Using 0.10 mm gives
  0.01116 mm³ geometric volume per pad, about 17% below that example.
  The nearest other apertures are 8.44 mm away. Compare thin foil with
  a qualified 0.12 mm release process. Inspect for shorts, insufficient
  solder, coplanarity and contact height on both sockets.
- **U1 and U22.** Nine 1.28 × 1.37 mm central openings on each match
  [TI RGZ0048L, p. 96](https://www.ti.com/lit/ds/symlink/drv8353.pdf#page=96).
  At 0.125 mm this gives 1.973 mm³ per central pad. Uniform 0.10 mm
  would reduce this by 20%. The nearest outside openings are only
  0.775 mm away. Check the grouped print and X-ray the joints.
- **U51.** The exported central mask and paste openings are 2.60 ×
  3.10 mm. [TI DDA0008B, pp. 29–30](https://www.ti.com/lit/ds/symlink/lm5164.pdf#page=29)
  shows a 2.71 × 3.40 mm mask opening and different paste dimensions
  for each thickness. At 0.125 mm the current paste geometry gives
  1.008 mm³ versus the example's 1.152 mm³. At 0.10 mm it gives
  0.806 mm³ versus 1.151 mm³ for TI's 3.03 × 3.80 mm example.
  Matching the copper alone does not resolve this difference. Confirm
  mask and stencil with the assembler or revise the footprint and
  repeat the CAM checks. Do not expand the opening automatically.
- **J15–J20.** The 54 circular 3.10 mm openings match the
  [Würth 74650195 example, p. 1](https://www.we-online.com/components/products/datasheet/74650195.pdf)
  at 0.15 mm. Only 2.0214 mm separates the J17 and J19 aperture edges
  from Q14 and Q16, respectively. This is the total width available
  to accommodate a step and both margins. Verify terminal fill through
  the holes, registration, squeegee access and the reflow profile.

## Hole treatment cost sensitivity

The quote baseline is 3,498 filled and capped holes. Of those drill
disks, 1,600 overlap front mask openings and 1,582 overlap paste.
These counts overlap. No such hole intersects rear mask openings.
All 68 open plated holes intersect mask openings on both faces.

For comparison only, retain all 41 small 0.20 mm holes and every
0.30 mm drill touching or within the listed distance of either mask
or the stencil. Measure from the edge of the nominal drill.

| Assumed clearance | Count retained | Outside screen |
|---|---:|---:|
| 0 mm | 1,620 | 1,878 |
| 0.10 mm | 1,665 | 1,833 |
| 0.20 mm | 1,943 | 1,555 |
| 0.50 mm | 2,333 | 1,165 |

Ask for comparative pricing only if selective processing is available.
Fewer holes may save nothing when fill and planarization are priced by
panel. This screen excludes drill wander, mask registration, annular
rings, capping tolerances, plate contact, isolation and solder wicking.
Any change requires a revised process specification, wall and cap
cross-sections, insulation checks and thermal requalification.

## Reproduce

Run from board/dual with the extracted manufacturing folder as the first
argument. Keep the output outside that folder.

```sh
python3 fields/hole_review.py manufacturing holes.json
python3 fields/stencil.py manufacturing stencil.csv
```

The scripts read metric KiCad 4.6 point flashes and verify the artwork
against the CAM manifest. A rounded rectangle is a rectangular core
expanded by a circle. With half-widths a, b and radius r the area is
4ab + 4r(a + b) + πr² and the perimeter is 4(a + b) + 2πr. The drill
comparison uses signed distance to that core. The web check subtracts
both radii from the minimum distance between cores. Independent circle,
rectangle and corner tests check the calculations. These readers apply
only to the exported flash format and dimensions checked here.
