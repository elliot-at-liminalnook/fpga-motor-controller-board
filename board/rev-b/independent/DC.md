# Compare the same 60 A path on each board

**The test checks copper loss and current sharing between the battery shunt and two upper power switches.** Each motor draws 30 A from the positive rail. It is a single electrical snapshot. The return conductors, motor windings, switches and shunt resistance are outside the test.

## Test conditions

Use the [original feed study](../fields/FEED.md) on the before board `e9a2514`, its revision `291d5ee` and the current board. Compare each solver pair at the same full PCB hash. Keep the board's six 35 µm copper layers and actual filled shapes. Assume 100 °C throughout, a resistivity of 0.0172 mΩ mm at 20 °C, 0.0039/°C temperature coefficient and unfilled 25 µm walls. Treat the nominal hole diameter as the outside of the plated tube. No credit for solder. The 1.60 mm stack puts the outer foil centers 1.565 mm apart.

Drive R1001 pad 2 with 60 A and withdraw 30 A at each of Q301 and Q401 pad 9. All seven surface terminals are ideal conducting pads. The four other drains carry zero net current. J1101 and J1201 are open. A layer can conduct through a connector's plated wall. Joining all its layers with zero resistance would bypass that wall. Rank each via by the largest absolute segment current, excluding the two large connector holes. The current-weighted drop in mV equals the copper loss in W times 1,000 divided by 60 A.

## Test limits

Use **3%** for loss, mean drop and both endpoint drops. The original 0.14 to 0.07 mm refinement changes loss by about 1.1%. Allow two such changes plus polygon approximation. Require the last two meshes of each solver to differ by at most 2% in loss. Local current depends more on the drill shape. Allow 6% peak error, 3% peak change on refinement and 5% for the length of the via-current difference vector divided by the length of the primary vector. Compare all via locations and diameters. Report the largest mismatch in A and flag a different busiest via. Current and power balance must close to one part per million. These numerical comparison thresholds do not establish a current rating.

## Both calculations support keeping the extra copper

**The updated board saves about 1 W in the positive supply path at 60 A.** Relative to the first board, KiPI predicts 1.016 W less loss. The primary calculation gives a 1.017 W reduction. The largest current still passes through a 0.30 mm via next to the battery shunt. Current sharing, wall thickness and local cooling there deserve attention in physical validation.

| Revision | Loss, primary / KiPI (W) | Mean drop (mV) | Busiest via (A) | Matching vias | Difference across all vias |
|---|---:|---:|---:|---:|---:|
| e9a2514 | 6.7688 / 6.7902 | 112.813 / 113.171 | 4.960 / 4.924 | 505 | 1.10% |
| 291d5ee | 5.7463 / 5.7691 | 95.772 / 96.151 | 3.837 / 3.783 | 611 | 1.23% |
| 75b745b | 5.7463 / 5.7691 | 95.772 / 96.151 | 3.837 / 3.783 | 611 | 1.23% |
| e6318867 | 5.7518 / 5.7746 | 95.864 / 96.244 | 3.837 / 3.783 | 611 | 1.23% |

The row for `e6318867` identifies PCB SHA-256 `e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6`. The A-W endpoint drops 100.179 / 100.588 mV and the B-U endpoint drops 91.548 / 91.900 mV. The largest via difference remains 0.0533 A at (31.65, 121.00) mm. The last refinements change total power by 1.11% and 0.29% respectively. Both methods start at the load side of R1001. They exclude the solder and the resistance of R1001 itself.

The two historical boards `291d5ee` and `75b745b` have different hashes. Their calculated losses agree to the precision shown. On `75b745b`, the A-W drop is 100.067 / 100.474 mV and the B-U drop is 91.477 / 91.828 mV. The largest difference in via current is 0.0533 A at (31.65, 121.00) mm. Both solvers identify this via as the busiest. The earlier maximum was at (31.62, 120.40) mm. The raw records identify the board and list every via.

### Two apparent islands come from decimal coordinates

KiPI's direct reader found two pieces of back copper near (174.47, 35) and (250.47, 35) mm on both revised boards. Each covers about 0.0334 mm². Neither holds a pad. Each shares a diagonal with a larger region. At the first site the two ends of the diagonal sum to x + y = 209.47 mm. Floating-point operations separated the outlines by about 4 × 10⁻¹⁵ mm. Joining the original parsed shapes on the 1 nm PCB grid removed both splits. The loss changed by less than 0.000001 W. Both results remain in the report. Keep the copper unchanged for this reason.

### Results depend little on mesh spacing

[The adapter](kipi_dc.py) uses [KiPI](https://github.com/drewsum/KiPI/tree/673743097c83d60bf50ef52761ab4f0bcdb4ba03) for file parsing, filled copper, terminal and via grouping, finite element assembly, solution and current integration. We substitute [CGAL](https://doc.cgal.org/latest/Triangulation_2/index.html) for its default [Triangle](https://www.cs.cmu.edu/~quake/triangle.html) mesher because of the latter's redistribution terms. The local copy in a temporary directory disables Triangle and selects the [CGAL adapter](cgal_mesh.py). It also raises KiPI's direct solve size cutoff to 990,000 unknowns. We used SciPy's SuperLU with serial execution. KiPI sees the board without project net classes. This calculation uses the saved fills and explicit materials.

The three grids start at 1.0, 0.65 and 0.45 mm and refine near holes to one eighth of that spacing. Drill circles use 16, 24 and 32 segments. Polygon simplification limits are 3, 1.5 and 0.8 µm. The [primary mesh](../fields/mesh.py) uses a separate geometry reader, mesher and current assembly. Both numerical stacks use GEOS and SuperLU. Common library errors could affect both.

The current board gave 5.7239, 5.7523 and 5.7691 W. The last refinement moved the loss by 0.29% and the peak via current by 0.07%. The [hand cases](kipi_dc.py) give 32.2377 mV along a 10 × 2 mm strip at 10 A and 5.9955 mV across two 0.4 mm holes on ideal plates at 5 A each. A cut strip fails. The [mesh test](cdt.cpp) uses a real straight edge at (84.43, 200.29) mm. Converting coordinates to integer nanometres keeps the midpoint collinear and avoids a false triangle.
