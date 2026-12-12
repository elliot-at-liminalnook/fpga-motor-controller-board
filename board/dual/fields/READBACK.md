# Independent copper plot readback

Run from this directory with Shapely and NumPy available.

```sh
python3 readback.py manufacturing filled.json.gz artwork.json
```

Use the manufacturing directory and the R geometry in the same review
archive. The reader consumes only the specific KiCad format plotted
for this board. It verifies the hashes of the copper and hole schedule
against the manufacturing manifest and the source board digest against
the filled geometry. It compares net and pin identities and counts,
including multiple flashes for the same pin. A via can share a center
with an undrilled surface pad. A plated pad is itself a hole.

Reconstruct circular strokes, round, rectangular and rounded rectangular
flashes and filled regions. For self-touching contours split the geometry
and check the recovered area against signed winding. Join same-net shapes
on each layer and test every pair of nearby islands on different nets for
contact. Check that every flash center lies strictly inside one island.
The drill schedule must match all 3,566 plated centers and diameters.
A plated hole must be surrounded by copper of the expected net on each
of the four layers. Join these islands and require one connected
component per named net, with the five fiducials kept separate.
Flag any islands left without named pads or holes.

Approximate circles using 8 and 16 straight segments per quadrant.
Compare output at both resolutions. A tangent, nearly touching trace or
very small sliver could be misclassified. A full annulus allows modeling
the plated connection before subtracting the drills. No minimum ring,
plating quality, registration or etch tolerance is proven by this check.
The five alignment marks are the only flashes allowed an empty net name.
The board and plot labels originate from KiCad. A shared upstream design
error can pass both checks. The synthetic missing track and short tests
exercise geometry operations only. Require separate shop CAM review.

## Verification environment

Only for this additional check, the x86-64 Arch packages below were
extracted into a scratch directory. Official package pages and the
local extra database were checked. SHA-256 and detached signatures
matched before any imports. Both signatures used the Arch keyring's
signing subkey 1519D5ABA65BF6FC2B73C7567A4E76095D8A52E4.

| Package | Version | SHA-256 of signed package |
|---|---|---|
| [python-shapely](https://archlinux.org/packages/extra/x86_64/python-shapely/) | 2.2.0-1 | f53ca2423513f9aa696e84054b131edd4dfcfcc407447d67383b3f02365b31da |
| [geos](https://archlinux.org/packages/extra/x86_64/geos/) | 3.15.1-1 | a1a8294f10a1ad8fc2e219b89d3f3098e2abfddb3bffe14bf5565cde30e39eaa |

Checked archive paths, symlinks, installation hooks, licenses and
dependencies. Only the shared libraries and Python package were
extracted. The search paths apply to the check process alone.
No system installation, hooks or elevated privileges. Python 3.14.10
and NumPy 2.5.5 were present. The loaded files libgeos.so.3.15.1 and
libgeos_c.so.1.21.2 reported 3.15.0-CAPI-1.21.0 at runtime.
The simple overlapping rectangle area test returned 7 as expected.

### Connections inside the current shunts

The original strict comparison stopped on a connection between
M2_MOT_A and M2_SNS_N_A. The six shunts R1–R3 and R50–R52 each use
two intentional ties, from pads 1 to 3 and 2 to 4. The corresponding
sense trace samples the voltage at its own current terminal.
Require each matching pair of net names and intersect its two
Gerber pad rectangles. Each nominal patch is 0.30 × 0.05 mm.
Require all twelve patches and restrict the complete intersection to
the expected patch within 0.002 µm position and 0.000001 mm² area
tolerances for numeric comparison. A bridge anywhere else between the
same two net names remains a failure. Keep each sense path separate
when checking continuity so the tie cannot conceal a break.

## R findings · HOLD

The two reconstructions agreed. All 1,855 pad flashes and 3,566 plated
locations matched. All 376 named nets were continuous, with five
additional alignment marks. The closest unrelated top-layer copper
was +3V3 to M2_ENC_A at 0.200 mm. No unintended contact was found.

The strict isolated-copper check **failed**. Two top GND triangles
are present in the actual Gerber as independent G36/G37 regions.
The first has vertices in mm (50.848760, 23.958714), (50.855588,
23.953753), (50.855590, 23.953752), using positive board Y. The
second repeats 106 mm farther right. Each area is 0.000000001547 mm²
(0.001547 µm²), or 0.37 nm altitude across the long edge by the
triangle area formula. This is consistent with coordinate rounding
on a shallow corner. Neither carries a required connection. Both
are present at both circle resolutions. Retain the original plots
and obtain CAM disposition for the degenerate polygons before release.
Do not manually clean individual Gerbers and break traceability.
