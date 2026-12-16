# A moving coil deserves an affordable prototype study

**Test the 14.8 mm single-magnet candidate first in simulation.** It needs an estimated $3.34 in magnet and wire and produces 2.78 newtons per ampere at mid-stroke in the model. For comparison, the Moticont LVCM-013-025-03M lists 2.22 N/A at $413.99 complete. A winding is only part of a motor. Its new costs include a guide, former, attachment, flexible leads, protection, workmanship, calibration and qualification. [Nearby magnets and steel](STRAY.md) could rule it out.

## The spring sets the size of the motor

Most of the effort keeps a return spring stretched. It takes about 0.318 N at the upright neutral position before applying the first gram-force (gf) to the object. The [retraction study](RETRACTION.md) explains why that spring matters on loss of power. Here the motor needs a moderate, predictable force over a few millimetres. It does not have to lift a heavy object.

The coil moves axially around a stationary cylindrical magnet. The radial magnetic field points in opposite directions at its two ends. Reversing the winding at the other end makes the forces add. A second option puts two short magnets with like poles facing each other. A central winding then works against two outer windings. These are nonmagnetic housings with no steel return path. All three designs below use 32 American Wire Gauge copper wire.

| Candidate | Magnet | Turns per layer, layers | Winding diameter × height | Moving wire | Centre force per amp | Resistance at 20 °C | Inductance |
|---|---|---|---|---:|---:|---:|---:|
| Narrow D55 | D55-N52 | 25 + 25, 8 | 13.20 × 16.00 mm | 4.30 g | 2.07 N/A | 7.50 Ω | 0.588 mH |
| D66 | D66-N52 | 24 + 24, 8 | 14.79 × 15.98 mm | 4.72 g | 2.78 N/A | 8.22 Ω | 0.683 mH |
| Paired D63 | Two D63-N52 | 4 + 24 + 4, 8 | 14.79 × 15.08 mm | 3.16 g | 2.35 N/A | 5.51 Ω | 0.374 mH |

The [full dimensions](../../../revc/force/evidence/winding_selected.csv) describe the copper winding cells. The housing is larger. D66 uses 15.47 m of wire including 140 mm for leads. Its magnet costs $2.27. The estimated cost of the entire small spool plus one magnet is $15.10. A 0.55 mm radial allowance must accommodate the former, insulation, free space, tilt and assembly errors. No tolerance stack, winding yield or lead life has been demonstrated. The [catalogue notes](SOURCES.md#estimate-a-small-actuator-from-copper-and-magnets) distinguish quoted magnet prices from wire estimates.

## Keep enough force away from the centre

The [search](../../../revc/force/winding_scan.py) evaluated 16,561 feasible combinations of winding geometry, clearance and wire size. **6,529** passed the comparison. A cylinder centred between the windings gives the strongest push at zero, but that push can fall sharply at the ends. We checked 42 points from −2.6 through +1.5 mm. All 24 retained variants also passed on an [821-point grid](../../../revc/force/evidence/windings_fine.csv).

At displacement x in metres, require 0.318 + 120x + 1.25 × 0.00980665 N. At 60 °C, require this load below 3.5 V and at least 0.20 N additional capacity at 5 V and 0.72 A maximum. Keep the weakest coefficient at least 70% of the centre value. Require 40 N/m of restoring stiffness at fixed current after subtracting the local magnetic force slope from the 120 N/m spring. The 4 Ω floor at 20 °C reduces the risk of an excessive correction with the existing 4 V/A sampled current feedback. Only closed-loop tests can establish the actual response.

These are comparison rules. We ranked surviving designs by centre copper loss at a 1 gf hold and 20 °C within each size, magnet, clearance and wire group. D66 needs approximately 114 mW here. At the weakest position its coefficient drops to 73.5% of nominal. The paired D63 saves about 7 mW at centre but needs more voltage near the end of a press.

## The prediction survives three different force calculations

For a uniformly magnetized cylinder, the circulating surface current per metre is the magnetic remanence divided by the vacuum permeability. Each copper turn couples to that surface. The change in magnetic flux through the turn per metre of travel gives its force per ampere. Integrating along the magnet length leaves the difference between two loop couplings evaluated at the ends. The [primary solver](../../../revc/force/ironless.py) uses complete elliptic integrals to obtain that difference. For inductance it sums every signed pair of turns and estimates each turn's own field with a round wire carrying uniform current.

The [independent calculation](../../../revc/force/magnet_pair.py) integrates magnetic poles on two circular faces. Multiplying radial field by the circumference of each turn gives a second force. We also calculated the linked flux at two adjacent positions and divided its change by 0.2 µm.

| Check | Result |
|---|---|
| Nine geometries at five positions, direct pole integration | Worst disagreement 4.74 parts per million on a coarse grid and below 0.001 on the finer grid |
| Difference of integrated flux versus the primary force | Within 0.15 parts per million |
| Interpolation from the 0.1 mm plant table over ±4 mm | Maximum nominal error below 0.00050 N/A |
| Robertson et al., thin and thick winding examples at 1 A | 0.260 and 0.494 N against about 0.26 and 0.49 N read from their plots |
| Magnet face on axis at 1.48 tesla remanence | 6,618.8 gauss versus the listed 6,619 for both equal-aspect cylinders |

These [cross-checks](../../../revc/force/evidence/winding_independent.csv) test the mathematics. The [published examples](../../../revc/force/evidence/winding_reference.csv) have different dimensions. The magnet listings may use the same ideal formula. None establish the grade, installed field, eddy currents, vibration, radial forces, hot resistance or output of a real motor.

## A position correction recovered eight lost contacts

**Use a nominal force curve during both empty calibration and motion.** The paired D63 lost most of its margin near the far end. Five of the 30 smooth trials never reached the object. Another three barely touched it. After correction, all 30 made the small adjustments. That stronger approach also made abrupt impacts worse.

For consistency we replayed the [two-direction test](RESOLUTION.md). Each controller has to reach 1 gf, make both signed changes, come back and release. Each change gets 80 ms. Each trial has an identical unaltered reference. The contact moves across the reinforced pad during the change. Every size uses the same 36 virtual assemblies with 30 smooth and six abrupt surfaces. We repeated the guide calibration after each motor change. The [summary](../../../revc/force/evidence/wind_drive_summary.csv) includes the earlier raw-sample calibration gate and the revised [empty-guide check](GUIDE_FIT.md).

| Actuator | Both 0.025 gf changes on smooth surfaces | Both 0.10 gf changes | Typical copper loss in the 1 gf hold | Estimated draw with linear 5 V drive | Worst abrupt peak |
|---|---:|---:|---:|---:|---:|
| Catalogue-based model | 30/30 | 30/30 | 202 mW | 1.03 W | 11.53 gf |
| Narrow D55 | 29/30 | 30/30 | 414 mW | 1.11 W | 11.17 gf |
| D66 | 29/30 | 30/30 | 250 mW | 0.82 W | 11.34 gf |
| D66 with correction | 30/30 | 30/30 | 250 mW | 0.82 W | 12.24 gf |
| D63 pair | 22/30 | 22/30 | 277 mW | 1.09 W | 8.54 gf |
| D63 pair with correction | 30/30 | 30/30 | 277 mW | 1.09 W | 12.44 gf |

Power columns give medians of the final 20 ms before adjustment on the smooth surfaces. The linear estimate is 5 V times mean absolute current, excluding control and standing losses. The uncorrected D63 median includes missed contacts. Every actuator failed all six abrupt tests. The lower uncorrected peak also reflects lost reach. The linear estimate favours the D66. Copper heating alone favours the commercial model in these extended poses.

The [controller](../../../revc/force/wrist/feather.hpp) uses only a nominal, room-temperature curve at 0.25 mm intervals and a sampled position. It scales the required current inversely with expected force per ampere. The guide calibration also applies this factor to the expected effort. The [moving plant](../../../revc/force/wind_drive.py) instead uses a recalculated 0.10 mm table, applied to both back voltage and force. It varies remanence from 1.42 to 1.48 T, temperature from 20 to 60 °C, dimensions, wire, resistance and inductance. The guide returns with the same nominal preload after the mass change. Keeping the original moving mass for D66 still gave 29/30 without correction.

This comparison changes only the tip in a stationary fixture. The commercial model inherits the original gain, coil and mass variation. The same external arm inertia, magnetic environment, nearby metal, flexible-lead resistance to movement and real thermal paths remain unverified. The comparison supports an experiment, with the [magnetic caveat](STRAY.md), before spending hundreds of dollars on each tip.
