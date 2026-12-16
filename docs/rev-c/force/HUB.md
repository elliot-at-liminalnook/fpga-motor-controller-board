# Put the cap on a central post and sense all four sides

**Moving a fingertip load by 3 mm fooled the simulated scale by 2.26 gram-force (gf) at 4 N.** A central load path removes that error in the ideal linear spring. Large grips, sideways forces and real assembly offsets bring it back. [Reading extra signals from the same metal](TAPS.md) helps. Neither calculation demonstrates a manufactured sensor.

## A lighter scale is plausible

The [dynamic tests](DISTAL.md) favor very little moving material between the spring and object. I tried to leave the wires on the frame and suspend just the contact pad. Four flat metal strips connect an 8 × 8 × 1.5 mm centre to a stationary rim. Each strip is 6 × 4 × 0.5 mm. This spans 20 mm before adding the rim. I assumed aluminum with elastic modulus 69 GPa, Poisson ratio 0.33 and density 2.7 g/cm³.

- The four strips and centre weigh **0.389 g** by volume. The signal under gravity is equivalent to 0.327 g concentrated at the centre. A separate calculation counting the centre plus half the strips gives 0.324 g. None includes the cap, stem, skin, stops, glue, sensor grids or wires. Effective weight in a slow test does not determine a vibration mode.
- The beam model predicts 625 N/mm. The independent three-dimensional model gives 592 N/mm with a central post. At this stiffness one gram-force deflects the centre about **17 nanometres**. A grip of 10.5 N moves it around 18 micrometres.
- A centre that rotates a little distorts the applied load. The post bonds the rigid cap to the same 2 × 2 mm patch at every grip. It still transmits tilt and twist. This is easier to correct than a contact moving directly over the flexible metal. Compare the [earlier bending study](BENDING.md).

## An ideal symmetric part gives false confidence

The first calculation integrates eight 0.6 × 1 mm gauge grids on the faces of the strips. A gauge measures stretching along the strip. Summing opposite face differences measures bending. The [3D calculation](../../../revc/force/evidence/radial.csv) compares a moving square pressure patch with a rigid post, with each method calibrated at the centre. The finest mesh gives −2.259 gf for the directly loaded patch when moved 3 mm along a strip. With the post the first-order change cancels by symmetry. Varying stiffness of the four strips by +2.5%, +1%, −2% and −2% brings the error back. These are challenges to symmetry, without measured manufacturing frequencies.

I then allowed a nominal 1 × 1.1 mm grid centred 1.15 mm from each outer clamp and independent placement errors up to 75 micrometres. The assumed strain multipliers vary by ±0.5%. I simulated 96 placements per case, 128 new contact conditions per placement at 10.5 N, and four separate bridge readings. The table gives the 95th percentile across placements of **each placement's worst static error**. See [readout trials](../../../revc/force/evidence/hub_read.csv) at 5 V.

| Strip stiffness | Centre only | Fit normal and two tilt directions | Same fit with residual thermal strain |
|---|---:|---:|---:|
| Equal | 17.00 gf | 0.160 gf | 0.334 gf |
| Varied | 26.42 gf | 0.160 gf | 0.336 gf |

The fit uses 26 cases at 4 and 10.5 N. It uses three independent directions in the voltage data. The final column adds up to a quarter part per million strain per grid. The cold columns include calibration noise. The table excludes output noise during use, about 0.093 gf root mean square per reading in this model. A centre calibration cannot tell the four sensitivities apart.

## The geometry changes under heavy load

I let the strips deform in three dimensions and rotated the point of application with the cap. A fixed force in the laboratory now acts at a slightly different place on the bent part. Even a perfect calibration at the same true centred grip leaves these [simulated residuals](../../../revc/force/evidence/post.csv) on equal strips.

| Test at 10.5 N | Coarse | Refined |
|---|---:|---:|
| Move out 3 mm | −0.229 gf | −0.263 gf |
| Same move and apply 6.3 N sideways along it, 3 mm up | +0.826 gf | +0.789 gf |

The second test is a vulnerability of a bending-only readout. **Sideways load can mimic position.** I compared four separate midpoint readings against two strings of four resistors with six accessible junctions. The latter also sense extension along each pair of strips. On the stiffness challenge, with nonlinear calibration, the 95th percentile held force error dropped from 0.213 to 0.086 gf. The corresponding sideways error dropped from about 519 to 5.35 gf. These [development trials](../../../revc/force/evidence/post_read.csv) cover 48 gauge sets times 120 contacts, using a common assumed 0.37 microvolt noise per channel. [The follow-up](TAPS.md) tests a cheaper way to get both sorts of information on fresh cases.

## Measuring distance has a similar catch

A flat 8 × 8 mm electrode with a 60 micrometre air gap would start near 9.44 picofarads. At 10.5 N and the largest tilt above, a nominal converter noise of 272 attofarads implies only 0.047 gf root mean square. Yet a single electrode would misread the pressure by **102 gf**. The narrow side contributes more signal per micrometre. I integrated the inverse gap on each half, then inferred tilt from the ratio. This removes the purely electrical error in this one-axis ideal example. Actual centre travel still corresponds to **0.826 gf** of error. A common gap drift of 5 nanometres costs another 0.304 gf. See [gap cases](../../../revc/force/evidence/air_gap.csv) and [published conditions](SOURCES.md#measuring-force-at-a-small-flexure).

The calculation omits edge fields, stray capacitance, electrode bending and dielectric changes. Real two-axis tilt needs more electrodes. Nominal converter resolution alone cannot choose the sensor.

## Numerical checks and missing physics

[Run the comparisons](../../../revc/force/README.md#sensing-grip-and-side-load). The beam model includes shear and torsion. The solid model uses 20-node quadratic bricks, 27 integration points and clamped outer faces. The linear tests check equilibrium, gravity, reciprocal work and symmetry against a full solution. Symmetric meshes can split into four reflection classes to limit memory. The varied-stiffness comparison uses the full part.

The linear post meshes with 2,304 and 5,184 elements give 596.71 and 591.68 N/mm. Root sensitivity changes from 1.2260 to 1.2268 millivolts per volt at 14.71 N. The simulated equivalent stress in the edge case is about 74 MPa away from corners. I excluded 0.5 mm near sharp joints. Fillets, local peaks, yield, shock, adhesive strain transfer, creep and fatigue remain open.

The finite-deformation model uses a St Venant–Kirchhoff solid, a rigid rotation and force and moment equilibrium below 10⁻⁸ in N and N·mm. Coarse and refined above mean one and two cells per millimetre with one and two layers per strip. A finer stress mesh, a different material law and cap deformation could change the small residuals. The calculation supports testing this load path. It cannot establish a production tolerance.
