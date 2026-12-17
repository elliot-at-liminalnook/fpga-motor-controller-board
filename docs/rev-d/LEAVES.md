# A thin guide can lose stability before the spring yields

**Keep the short steel strips as candidates for the two-stage spring. Avoid a pair of 0.10 mm steel strips as the sole support for a hanging load in compression.** Their calculated instability load drops to 1.45 N at 0.09 mm thickness. One finger supporting half of a stationary 360 g object already sees 1.765 N of shear. Only the component along the strips compresses them. Reversing gravity can change a stabilizing tension to compression.

These are study dimensions. We have no measured clamp stiffness, fatigue life, strip flatness or assembled tolerances. An orientation that puts the strips in tension for one lift still needs checks at other orientations.

## A supplier tolerance is wider than it looks

A thin metal strip clamped at both ends can guide a part sideways while keeping the part level. Two strips in parallel share the load. The stiffness varies with the **cube** of thickness. A strip 10% too thin loses 27% of its stiffness. Two strips from one reel may both be thin.

The [301 strip table](https://en.sus-csp.com/product-info/sus-b_301csp.html) gives 193 GPa elastic modulus and the thickness tolerances used below. [Gibbs Interwire](https://www.gibbswire.com/301-spring-tempered-stainless-steel-strip-slit-coil/) lists 965 MPa minimum 0.2% proof stress for full-hard 301. That figure compares static material strengths. Neither a supplier's temper nor the lifetime of a clamped edge follows from a description like “steel shim.”

| Two parallel strips | Free length × width × thickness in mm | Thickness tolerance in mm | Low / nominal / high stiffness in N/m | Nominal compression limit in N |
|---|---|---:|---:|---:|
| Initial guide | 40 × 10 × 0.10 | ±0.010 | 44 / 60 / 80 | 1.98 |
| Wider guide | 40 × 12 × 0.12 | ±0.010 | 96 / 125 / 159 | 4.11 |
| Each half of folded guide | 32 × 10 × 0.10 | ±0.010 | 86 / 118 / 157 | 3.10 |
| First spring | 24.5 × 6 × 0.20 | ±0.012 | 1,046 / 1,260 / 1,501 | 25.39 |
| Second spring after 0.75 mm gap | 21.25 × 6 × 0.30 | ±0.015 | 5,587 / 6,517 / 7,544 | 113.89 |

The last two elements could approximate the [two slopes](DRIVES.md) with independent strips and a second contact. At 1.55 and 0.80 mm imposed bends under 1.765 N axial load respectively, a nonlinear beam calculation gives about 296 and 307 MPa bending stress. A hard engagement, dimensional error, notch, slip at a clamp or an off-axis force still needs testing. Prices must include prepared edges and captive mounts.

## A mirrored pair alone does not cancel vertical error

One 40 mm guide moves almost **1 mm along its length** over an 8 mm transverse stroke. The shorter projection of the bent strips can look like a slipping object. It can also change contact position. This is a full-stroke bound. A particular pinch may use much less travel.

For a pair of mirrored 32 mm stages in series, the simple model predicts equal 4 mm deflections and cancellation at zero axial load. A 1.765 N load compresses one half and stretches the other. The split shifts to 6.25 and 1.75 mm, leaving **0.67 mm** net motion. Constrain the halves to travel together, orient the error away from the sensitive direction or use a different support. A synchronizer has its own error and assembly cost. [Brouwer et al.](https://ris.utwente.nl/ws/portalfiles/portal/6749142/Brouwer_2010_PRE_published.pdf) examine support compliance, misalignment and overconstraint. [Xi and Lai](https://pubmed.ncbi.nlm.nih.gov/32872915/) investigate an extra constraint in a paired mechanism.

## Check forces with two independent calculations

[Source](../../revd/leaf.py) · [numerical cases](../../revd/evidence/leaves.json) · [tests](../../revd/tests/test_leaf.py)

Let E be elastic modulus, L strip length and I the sum of width times thickness cubed divided by 12. Cubic beam deflection with ends held parallel gives stiffness 12EI/L³, shortening about 0.6x²/L at sideways motion x and peak surface stress about 3Etx/L² for thickness t. Subtracting the work of a compressive force P reduces stiffness by approximately 1.2P/L. The first free-translation mode loses stability at π²EI/L² for these boundary conditions. These formulas neglect twist, clamp compliance and axial extension.

The second solver divides the strip into rotating elements, constrains sideways motion and balances bending energy against axial work. It solves for all internal angles and the reaction. For the 0.10 mm guide under 1.765 N compression at 8 mm, 96 and 192 intervals predict 0.06201 and 0.06204 N restoring force and 0.99870 and 0.99856 mm shortening. At 0.09 mm, the solution has negative stiffness in a free mode. Discard that shape as a stable operating point. The tests also differentiate stored energy and check small displacements.

Neither model simulates real fatigue or the interaction of both spring pairs with a flexible printed housing. The historical contact solver assumes a perfect guide with one translational degree of freedom. Keep that limitation visible when comparing it with the physical support screen.
