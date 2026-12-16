# The extra drive buys force accuracy on both sides

**Keep the fixed-height fingers if the job is a relative 1 gram-force change on the centred loads tested here.** They met that goal on all 24 objects for an estimated $1,610 per pair. Ask for the absolute force on each side within ±0.25 gram-force (gf) as well, and only two qualify. A motor that moves the fingers in opposite vertical directions plus two calibrated marks raised that to 19 at a catalogue estimate of $2,574 per pair.

[Change the job](index.html#increments) · [252 comparisons](../../../revc/force/evidence/grip_price.csv) · [Recalculate](../../../revc/force/grip_price.py) · [Input checksums](../../../revc/force/evidence/grip_price.json)

## What each job pays for

All rows use the same 24 simulated 360 g blocks at 4.5 newtons per side. The two fingers must change by **both** +1 and −1 gf on separate lifts and then return. We always require the change within 25%, successful transport, a valid scan, continued operation and a legal unchanged control. We vary only how accurately each side must hold its own absolute force during the three judged windows. This retrospective comparison leaves the [original ±0.25 gf criterion](LOADED_STEP.md) in place.

| Allowable error on each side | Fixed heights | Motor and marks | Motor and surface texture |
|---|---:|---:|---:|
| ±0.10 gf | 0 | 2 | 0 |
| **±0.25 gf** | **2** | **19** | **13** |
| ±0.40 gf | 4 | 24 | 20 |
| ±3 gf | 15 | 24 | 23 |
| ±4 gf | 22 | 24 | 23 |
| No absolute criterion | 24 | 24 | 23 |
| Installed estimate | $1,610 | $2,574 | $2,627 |
| Allocated mass | 491 g | 628 g | 668 g |
| Qualifying objects per $1,000 at ±0.25 gf | 1.2 | 7.4 | 4.9 |

The worst absolute errors for otherwise successful 1 gf lifts were 5.0664 gf at fixed heights, 0.3513 gf with marks and 0.5080 gf with surface texture. The texture reader lost article 49 even without an absolute criterion. Its 1 gf decrease missed by 0.260 gf after motion of the object. The matched change in a simulation that subtracts the unchanged motion missed by only 0.189 gf. The robot has to live with both.

## A small command changes the choice

The motor can improve the absolute force and still make small increments harder to reproduce. Without the absolute requirement the fixed design made a ±0.5 gf change on 21 grips and a ±0.25 gf change on 15. Marks gave 17 and 11 respectively. With the original absolute requirement, those four counts become 2 and 1 for fixed heights, 16 and 11 with marks. Ask how much force the part can actually tolerate on each side before specifying the mechanism.

The price calculation divides the count by the pair price in thousands of dollars. It gives every simulated object equal weight. It cannot predict production yield or the benefit of avoiding a damaged part. For example, at ±3 gf the fixed design and marks each give about 9.3 qualifying cases per $1,000 but one of them still misses nine jobs.

Use the [catalogue motor estimates](LEVEL.md) for these signed trials. The alternative winding passed the same **positive** full-size cases at a lower estimated price. It did not run this entire set of small and negative steps. The estimates allocate four pairs at $45 per hour. They exclude the arm, independent test references and the cost of marking each object. Fixed fingers still use the study's instrumented lifting mechanism and object preparation. A different object, pose, pickup or slip requirement can change the choice.
