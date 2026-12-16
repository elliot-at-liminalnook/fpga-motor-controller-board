# The same hand can lift and make a one gram-force change

**All 30 simulated lifts reached the height target and held the loaded adjustment on both fingers. Eighteen passed every test before, during and after the lift.** That required two changes. The motor controller needed to separate squeeze from centring, and the lifting motion needed to take up the weight gently.

## Test the complete grip

We coupled the [two independent drives](OPPOSED.md), [calibrated beams](TRAVERSE.md), [first contact controller](MEETING.md) and [friction model](TRANSFER.md). The [new schedule](../../../revc/force/lift.py) starts with different gaps between 0.21 and 1.70 mm. A guided block can translate in both directions on the table and in the air. It cannot rotate. Each contact has one of three normal stiffnesses from 2,000 to 30,000 N/m. The nominal tangential stiffness parameter is 4,600 N/m. The two zones share an assumed friction coefficient of 0.55, falling to 85% of that during sliding.

Each test uses a different pair of drives and instruments. Six objects weigh 10 g, six weigh 30 g and the remaining groups weigh 70, 230 and 360 g. An external command asks the two fingers to touch at one gram-force (gf), squeeze at 4 N each, lift 20 mm, set down, return to 1 gf and open. [Paired changes](ADJUSTMENT.md) of 0.25, 1 and 0.25 gf respectively occur before the strong grip, in flight and after the return to light touch. Every test includes three repeats that each omit just one change. We score each side independently against the external task, even when the controller decides to redistribute the load.

The block must stay at least 18 mm above the table during the loaded check, including the sham repeat. Height may vary by less than 0.1 mm in the final 50 ms. Check for floor contact before reducing the hold. Require both sides to release fully and stay inside 8 mm of travel. These are research checks for one motion. A real arm still needs independent load support.

## Predict shortening from squeeze only

The earlier centring law sometimes asked one finger to ease off as the other pressed harder. The [compression planner](../../../revc/force/bench/travel.hpp) treated both changes as local changes in object thickness. It asked for up to 32.9 mm/s of predicted motion during a constant hold. The instrument saw acceleration from its own mass. Its estimate dipped to −0.52 gf even though physical pressure stayed above 0.76 gf over the same pre-rise windows. The readiness check blocked 12 strong grips.

We now use the shared squeeze for predicted compression and leave the separate feedback commands intact. That removed the unwanted advance. The lowest pressure estimate rose to 0.74 gf. **All 30 passed the unchanged readiness check.** The check requires observed pressure above 0.0049 N on both sides for the last 15 ms before allowing a larger request. It has no independent source for validating those readings. It cannot certify a safe grasp or authorize movement.

## Control how fast the hand takes the weight

A 360 g object requires 3.53 N upward at rest. Both fingers together have 4.4 N of nominal friction. At lift-off the arm can already be moving faster than the object, stretching both pads and [exciting an oscillation](TRANSFER.md). In case 4 the support disappeared at a hand speed of 32.11 mm/s. A sliding pad needed more force than a stationary pad to recover. The block lost 10.72 mm to sliding. The hand rose 20 mm but the object rose only 8.87 mm.

We compared two slower movements at the same total time. Both use fifth-degree curves with zero end speed and acceleration. **Taking up 0.72 mm over 140 ms before the remaining 19.28 mm over 320 ms cut the worst slide from 0.97 mm to under one micrometre.** This improvement depends on stiffness and friction. A single take-up distance should stay a test case for [feedback during pickup](PICKUP.md).

| Simulation | Readiness denials | Reached height | Minimum rise | All pressure and movement checks on both fingers |
|---|---:|---:|---:|---:|
| Separate compression predictions, 240 ms | 12 | 13 | 0 mm | 11 |
| Common prediction, 240 ms | 0 | 24 | 8.86 mm | 18 |
| Common prediction, 460 ms | 0 | 30 | 18.65 mm | 18 |
| Common prediction, 460 ms in two parts | 0 | 30 | 19.60 mm | 18 |

The [comparison](../../../revc/force/evidence/hoist.csv) keeps contact settings and initial speed fixed at 3 mm/s. The 460 ms tests use a 320 ms descent. All 30 two-stage trials placed the object back on the table, released without residual pressure and stayed under 6.57 mm of finger travel. Two motors dissipated a median 1.19 J in their windings for the entire cycle. This excludes arm energy, drive and converter losses and electronics.

## Individual contacts tell a different story from average squeeze

The two-stage trials passed **30 of 30** for mean squeeze. Scoring both sides independently left 20 successes before the lift, 30 while carrying the object, and 19 afterward. Twelve different pairs missed at least one quarter-gram-force change. All carried 230 or 360 g objects. The separate pressures stayed close to their absolute targets, but the observed change on each side also has to be within 0.0625 gf of the requested 0.25 gf. Small motions of a heavier object matter at this scale.

The loaded 95th percentile absolute error across all 45 ms scoring windows and both sides was 0.131 gf. The 95th percentile error of the change attributable to the command was 0.0631 gf. Median time for average pressure difference from the sham to stay within 25% of the 1 gf increment was 10.4 ms. The approach was far slower. There is no 10 ms claim for finding or gripping an object.

## Check the mechanical exchange

The [beam connection](../../../revc/force/bench/link.hpp) takes the prior 50 microsecond interval's shear, bends the instrument and sends its change in length back to the pad. The controller receives only 1 ms measurements with a further 2 ms delay. The synthetic shear channel has 3 millinewtons of noise and a common scale uncertainty of 1%. These are hypotheses about a separate instrument.

The largest energy discrepancies in the two-stage runs were 8.29 nanojoules for coupling, 5.51 nanojoules horizontally, under 1 nanojoule in either motor model and under 0.003 nanojoule vertically. Motion transfer uses finite time intervals. The one-way comparison omits returned displacement and has no reciprocity check. In a deliberately uncentred run, the horizontal residual rose to 646 nanojoules as the object drifted. Do not extrapolate the two-stage residuals to unstable grasps.

The object has parallel vertical sides, a fixed location on each beam and a frictionless horizontal guide. The position command prescribes vertical motion without arm limits. The orthogonal beam has no independent vibration mode. We omit the contribution of vertical acceleration of the instrument's own mass to shear. A real hand would also need tests under [rotation and gravity](PROJECTION.md), different surfaces, device drift, component tolerances, interrupted support and contact loss.
