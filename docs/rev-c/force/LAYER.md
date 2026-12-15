# A light floating surface can soften the first touch

**With an unknown gap, a staged pad and a sensor near the surface, the simulated finger reached a one gram-force (gf) hold in 64 of 64 new trials.** Median time was 64 ms. The worst peak was 1.08 gf. One case exceeded our small-deformation screen. An offset in the sensor still spoils the hold. The very first blow can also escape the sensor entirely.

## A rigid backing can make soft rubber stiff

Press a round object of 5 mm radius against 0.5 mm of rubber bonded to a plate. Take Young's modulus as 60 kPa and Poisson's ratio as 0.49. The latter lets the material bulge sideways while keeping nearly constant volume. The bond restricts that bulging. At 1 gf the model gives only **45 µm** indentation. A thick piece of the same material would give 120 µm.

| Force | Depth | Contact area | Mean pressure | Centre pressure |
|---|---:|---:|---:|---:|
| 0.25 gf | 23 µm | 0.63 mm² | 3.92 kPa | 6.13 kPa |
| 1 gf | 45 µm | 1.34 mm² | 7.34 kPa | 12.23 kPa |

The [432 static combinations](../../../revc/force/evidence/coating.csv) include extrapolations. The same calculation at 4 N predicts 562 µm of indentation through a 500 µm layer. **Reject that result.** We mark depths over 10% of thickness or contact radii over 20% of indenter radius as outside the small-deformation comparison. Those provisional screens bound two approximations. They cannot establish material validity. Strong grips need a separate large-strain and object model.

We spanned 60–420 kPa, 0.25–1.25 mm thickness, 4–16 mm radius and two bonded conditions. This is sensitivity to possible properties. The sevenfold stiffness span is deliberately broad. [Published silicone tests](SOURCES.md#thin-layers) expose the uncertainty in changing speed, load, cycle count and temperature.

## Move little mass before the main finger slows

We ran the [same approach, hold and opening checks](ENCOUNTER.md) with a rigid round target and a coated finger. We modeled 8 mm diameter of moving rubber at 1.07 g/cm³ plus a 30 mg plate. A manufacturing variation of ±20% also applies to this mass. A direct mount moves the main finger and coating together. A suspended mount adds a 46 N/m spring and 0.16 N s/m damping. An extra 7,000 N/m engages after 0.53 mm. These four suspension parameters also vary by ±20%.

The near reading contains transmitted force plus the acceleration of the carrier times **7–9.5% of carrier mass**. The deep version senses 70–95%. The control software sees neither the instantaneous contact force nor the gap. The following [paired comparison](../../../revc/force/evidence/landing.csv) uses seed 2589201. The target stays at 1 gf for 520 ms and allows 150 ms for opening.

| Mount and sensor | Approach setting | Median entry into 30 ms hold | Worst peak | Complete | Complete and small deformation |
|---|---:|---:|---:|---:|---:|
| Direct | 6 mm/s | 190 ms | 5.70 gf | 2/64 | 2/64 |
| Direct | 20 mm/s | 110 ms | 20.00 gf | 0/64 | 0/64 |
| Suspended, deep | 20 mm/s | 144 ms | 1.89 gf | 34/64 | 34/64 |
| Suspended, near | 20 mm/s | 64 ms | 1.16 gf | 64/64 | 64/64 |
| Suspended, zero carrier mass below sensor | 20 mm/s | 72 ms | 1.65 gf | 63/64 | 63/64 |
| Same, 25 N/m and 0.80 mm travel before stiffening | 20 mm/s | 80 ms | 1.21 gf | 64/64 | 64/64 |

A soft face and little downstream inertia complement one another. The direct high-speed peaks are severity flags. Only 23 of those 64 cases stayed inside the geometric screens. Test the suspended mechanism against the [strong-hold results](PLACEMENT.md) before choosing sensor location.

## Sensor drift and hard surfaces still defeat the design

The [new set](../../../revc/force/evidence/collision.csv) uses seed 308415. It varies sensed carrier mass from 0.7 to 1.3 times the near version and adds a speed-dependent contact term from 0 to 2 s/m. The 95th percentile entry time was 98 ms. Final errors stayed under 0.020 gf. All 64 lost contact within the allowed time. Variations in bearing friction and play also gave 64 complete cases, 63 inside the geometric screens.

| Change | Complete | Worst force | Implication |
|---|---:|---:|---|
| Sensor offset and gain variation | 42/64 | 1.44 gf | The late error reached 0.43 gf. |
| Coarser sensor with larger offset | 2/16 | 17.41 gf | Five missed entirely. Four compressed the stage into its stiff range. |
| Heavier surface, 600 mg, damping 0.05 N s/m | 3/16 | 3.43 gf | Ten bounced clear. |
| Extra 0.50 ms control delay | 16/16 | 1.03 gf | The passive stage acts before delayed feedback. |
| Thin 0.10 mm coating, 850 kPa, 20 mm radius | 15/16 | 1.79 gf | At the worst peak the estimate was −0.04 gf. |

The last case shows why an electronic cutoff alone cannot enforce a first-impact limit. Changing material, load path and mass can matter more than processor speed. The model assumes a rigid backing, frictionless normal indentation, small strains, quasi-static pressure shape and no adhesion. It omits lateral load, internal waves, finite plate bending and evolving material memory. [Surface trial records](../../../revc/force/evidence/pressure.csv) include a characteristic shear-wave transit time to compare with collision duration. The pressure field is an equivalent static field at the peak. A fast transient calls for a separate measurement.

## Independent calculations bound numerical error

1. Our [ring solver](../../../revc/force/layer.py) sums exact circular pressure solutions for an elastic half-space. It adds a smooth transformed correction for the backing. It solves the load-bearing radius with nonnegative pressure and separation outside. We checked 63 flat-ended punches against [Forsbach's separate two-dimensional Fourier solver](../../../revc/force/evidence/flat_punch.csv). Both use the same elasticity theory. With 384 rings the maximum stiffness difference was 0.136% or less.
2. On [24 curved contacts](../../../revc/force/evidence/radial_convergence.csv), increasing from 256 to 512 rings and doubling the integration order changed the force by at most 32 parts per million. The [lookup table](../../../revc/force/coating.py) uses eight points per doubling of radius times depth divided by thickness squared. We integrate each interpolated power law exactly for the elastic work. On [separate 384-ring points](../../../revc/force/evidence/interpolation.csv) worst differences were 0.022% in force, 0.60% in radius and 0.20% in centre pressure.
3. We [replayed seven extreme trials](../../../revc/force/evidence/impact_edges.csv) with finer mechanical steps and explicit switching. No trial changed its complete/incomplete result. Bearing case 36 moved between 1.009 and 1.046 gf and its final error changed by 0.032 gf. Keep that spread when interpreting small differences. The deliberately poor current sample phase placed nearly every sample near an edge. Those runs cannot establish that real switching interference is harmless.

Measure several pad geometries against a calibrated force reference with enough bandwidth to capture the first peak. Change object curvature, speed, preload, mounting and temperature. Use a free impact to separate damping and mass from the control law, then compare measured and inferred pressure through repeated strong grips and release. This remains proposed work under the hardware hold.
