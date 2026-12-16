# Calibrate surface motion while checking the shape

**A 3 mm measuring stroke recovered 13 accurate grips out of 24 when one optical reader lost 10% of its sensitivity.** Without correction, only one passed. On 12 new objects with uneven internal mass, the correction raised that score from 2 to 7. Two calibrated marks on the workpiece still gave 11. For a fixture, prefer registered marks. Where external marks are impractical, test a surface scan before adding another instrument.

These are simulations of a 360 g block with 4.5 N on each side. The height drive adjusts the angle after the block leaves the table. Each case includes a 1 gram-force increase and return and an otherwise identical lift without the change. The [criteria](LEVEL.md) require transport, a valid measurement, the correct change and both forces within ±0.25 gram-force (gf) over three 45 ms windows. [Explore the comparison](index.html#balance).

## Correcting a stable error is different from preventing the next one

The table gives complete grips and the median of each grip's worst individual force error. A dash means that combination was not included here. All 216 pairs carried the block in this comparison. [More extreme offsets](OFFCENTRE.md) caused slip.

| Observation | Original 24 | Median worst (gf) | New 12 | Median worst (gf) |
|---|---:|---:|---:|---:|
| Fixed finger heights | — | — | 0 | 2.467 |
| Workpiece with two calibrated marks | — | — | 11 | 0.175 |
| Nominal surface readers | 13 | 0.226 | 6 | 0.238 |
| Right reader 10% low | 1 | 0.425 | 2 | 0.503 |
| Correct each scale after the 10% error | 13 | 0.236 | — | — |
| Also set the origins again | **13** | **0.232** | **7** | **0.233** |
| Same correction, then further 3% sensitivity loss on right | 10 | 0.272 | 5 | 0.286 |
| Repeat correction on nominal readers | 12 | 0.243 | — | — |

Correcting both scale and origin lowered the error on 20/24 old and 11/12 new objects compared with the impaired reader. The right channel's residual scale error after correction stayed below 0.17% in this model. On the original set, the same 13 objects passed as with nominal readers. However, applying the procedure to already nominal readers lost one pass. Measurement noise, quantization and motion during the scan can all perturb a correction.

The original articles are the [prior texture experiment](LEVEL.md). The 12 new articles use seed 8165467 and the same stiffness and tilt distributions. We drew a horizontal centre-of-mass shift between −1 and +1 mm, separately for each. The actual range was −0.592 to +0.973 mm. Nine shifts went right, three left. This is a small test of new hardware and geometry with unchanged settings. It does not bound the worst possible shift.

## Reuse a motion the hand already makes

A surface tracker estimates how far a patch of the object moves past it. If the right tracker reports only 90% of the true distance, vertical motion shared by both fingers can look like rotation. The nominal distance between readers is 60 mm. With a common 1 mm shift and a 10% scale error, the apparent angle changes by about 0.095°. The [static calculation](PROJECTION.md) puts that above the 0.080° angle budget for two equal forces on the 360 g parallel-sided example.

The [light scan](CALIPER.md) already slides both pads 3 mm along the supported object and back at about 1 gram-force (gf). Two 270 ms moves and three 110 ms pauses take 870 ms. The [calibration code](../../../revc/force/flow_gain.hpp) uses only the following information.

1. Count each optical timestamp once. Average each reader's last 50 ms at each stop. The modeled readers report every 8 ms with 6 ms of delay, in 8 micrometre increments.
2. Average the first and last positions. Subtract the middle reading. Reject a difference outside 2.25 to 3.75 mm or fewer than five readings at any stop.
3. Multiply future displacements by 3 mm divided by the measured difference. Where indicated, set the average of the two endpoints as the origin. Wait 16 ms after the last stop to use the correction. The initial angle still comes from the [separate shape and motion estimate](ALIGNMENT.md).
4. Use the same [finger drives, weight correction and travel limits](LEVEL.md). The height drive has 30 millinewtons of guide friction, 3.175 micrometre carriage readings and an extra 50 microseconds of delay in the texture cases. The independent assessment checks the actual forces on each side of the object, transport and angle. No true force, tracker gain or object orientation enters the scale correction.

The shape estimate also needs the 585 ms squeeze test. The combined 1.455 seconds would dominate a rapid pickup. A previously learned scale cannot be assumed to remain valid after a surface change.

## How the comparison could be wrong

The simulated calibration assumes the programmed 3 mm travel is accurate relative to the object. It assumes a readable surface, no tipping during the scan, a linear response and a stable sign. The tabletop supports the block. The study does not model image formation, texture loss, skin stretch, surface damage or a slowly moving table. A constant common travel error would scale both readings. A different texture partway up the block can invalidate just one reader. Rejecting a bad span in software terminates the simulation. Real handling of a failed inspection needs an independent test.

The [Python readback](../../../revc/force/flow_gain.py) reconstructs raw optical positions at acquisition time and checks when the sensor reports become available. It refits the scale from those readings and verifies each angle and requested height change. For every old article the two uncorrected methods must reproduce all ten original signal hashes. For each new article, all six methods must start from identical finger and body movement. This does not validate the optical model against physical measurements.

[Individual lifts](../../../revc/force/evidence/flow_gain.csv) · [Sensor and motion records](../../../revc/force/evidence/flow_gain.json) · [Regression tests](../../../revc/force/tests/test_flow_gain.py) · [Sources and limitations](SOURCES.md#surface-motion-has-an-affordable-price-example-and-a-difficult-calibration)
