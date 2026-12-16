# A level pickup can tilt once the guide lets go

**Keep tracking the object during a lift.** Once a 360 g block could turn, perfect starting alignment gave 9 accurate grips in 24 simulated lifts. A guide that prevented rotation gave 14. A small motor that changes the fingers’ relative heights can [correct the tilt in motion](LEVEL.md).

The distinction matters even for a small adjustment. On the initial presentation with the mass centred, all 24 pairs carried the block and changed each finger's force by one gram-force (gf). Just **two** kept both fingers within 0.25 gf of the requested force.

[Explore the grip](index.html#balance) · [Replay case 34](index.html#replay/level_locked) · [All 324 pairs](../../../revc/force/evidence/turning.csv) · [Source and signal hashes](../../../revc/force/evidence/turning.json)

## A millimetre of imbalance can change the outcome

The same [24 objects](ALIGNMENT.md) experience 4.5 newtons (N) per finger, about 459 gf, with a friction coefficient of 0.50. Each gets the same light surface scan, squeeze and 20 mm lift. The guide permits sideways movement at all times. It holds the block against rotation until the bottom clears 1 mm. Only the first row keeps the guide throughout.

| Freedom during transport | Original pose | Reposition from a scan | Exact starting alignment |
|---|---:|---:|---:|
| Guide stays on | 1 / 2.600 | 10 / 0.282 | 14 / 0.235 |
| Free, mass centred | 2 / 2.593 | 7 / 0.363 | 9 / 0.331 |
| Free, mass 1 mm left | 1 / 2.225 | 11 / 0.339 | 6 / 0.357 |
| Free, mass 1 mm right | 1 / 2.377 | 6 / 0.359 | 6 / 0.323 |

Each cell gives **complete lifts out of 24 / median worst force error in gf**. The sample includes 12 earlier and 12 additional objects. Each result pairs an actual pressure change with the same simulated pickup without the change. All model states matched until that command. The guided comparison reproduced every logged drive and block sample in the 72 prior pairs.

All 288 pairs above passed the change test. Three lost transport. All three had the mass 1 mm left in their original pose. On articles 19, 29 and 49 of the additional set, the main contacts slipped 5.01, 3.31 and 4.73 mm. All three started with a similar taper, between −1.38° and −1.29°. The weight offset alone adds 3.53 millinewton-metres of torque. Transferring that torque across two 30 mm arms needs a support difference of about 0.118 N, or 12 gf. The **direction** of the shift matters for the specific taper and pad stiffness. There is no general advantage to loading the right side.

## Why the readings disagree

As the block rotates, a finger that pushes sideways and carries weight also pushes into the changing slope. For a parallel-sided object at rest, the two inward pushes must differ by the weight multiplied by the sine of the tilt. At 360 g and 1°, this alone imposes at least 3.14 gf error on one side. A [static calculation](DISTRIBUTION.md) cannot tell us the angle that the block will reach.

We reconstructed the two contact forces in world coordinates at every scored sample. The largest finger error at any instant equals the magnitude of the average error plus half the absolute difference between the finger forces. The following terms are the **median absolute sizes in gf at each pair's worst sample**. They have signs in the calculation. The medians cannot be added.

| Cause | Original pose, mass centred | After repositioning | Exact alignment at pickup |
|---|---:|---:|---:|
| Tilt of the block under load | 2.380 | 0.185 | 0.181 |
| Unequal support on tapered faces | 0.001 | 0.002 | 0.001 |
| Sideways acceleration | 0.020 | 0.017 | 0.019 |
| Using the estimated face angles for the average | 0.041 | 0.026 | 0.025 |
| Instrument readings, including delay | 0.108 | 0.092 | 0.080 |
| Gap between indicated pressure and command | 0.077 | 0.067 | 0.060 |

Tilt contributed the largest term in 21 of 24 original pickups and 17 of 24 initially level pickups. Even after perfect alignment, the median absolute tilt at the worst sample reached 0.056°. The steepest reached 0.252°. Small differences in how much each pad stretches move the block. These figures allocate an existing error. Changing one component can also change the other terms.

## What a complete lift required

- Both fingers must increase and decrease by 1 gf within ±0.25 gf. Compare the final 45 ms of three successive levels before, during and after the 200 ms pulse. Check the observed change and subtract the matched run without the pulse. Require continuous contact, no overload and a return to within 0.25 gf of that matched run.
- Each 50 microsecond frame average for each finger must lie within 0.25 gf of the external command during those three windows. The held pressure, averaging both fingers, passed on 21 of 24 centred pickups in the original pose. Checking each finger exposed the other 19 failures.
- In both runs the object must stay at least 18 mm above the table throughout the loaded check. Height variation must stay below 0.1 mm in the final 50 ms. Main contact sliding must stay below 0.1 mm and drive travel within 8 mm. Require a successful scan, no revoked command and valid contact geometry. This test ends after the loaded check. [Putting an object down](CHECK_SUPPORT.md) requires separate evidence.

## What the moving-body model establishes

The [contact calculation](../../../revc/force/turning.hpp) turns the two local contact frames with the object. The kinematics use a 60 mm wide, 80 mm tall body with nominal moment of inertia 0.000300 kg·m². The applied torque is the signed sum of horizontal lever arm times vertical force minus vertical lever arm times horizontal force. Each integral includes gravity, measured floor reaction in the model and the two time-varying contact forces as applicable. Release once above the threshold. The guide has zero angular velocity while engaged and contributes no work.

We checked lever arms, both translations, angular momentum, rotational energy and the friction bound in [separate code](../../../revc/force/free_lift.py). A [second test](../../../revc/force/tests/turning.cpp) rotated the contact points back into the object's frame and differentiated their displacement to recover the torque. Across 324 pairs the largest residual in the linear force balance was below 2 × 10⁻¹³ N. The largest horizontal work discrepancy was 0.291 microjoule. Neither check bounds errors in the assumed contact law.

Four more challenging objects supplied 20 checks after repositioning. Move the release to 0.2 mm, scale the radius of gyration to 0.72 or 1.25 times nominal, or move the centre of mass up or down 10 mm. Two of four passed in each group. On 16 other repeats, increasing the mechanical integration rate fourfold changed the worst pressure error by at most 0.0086 gf and the paired average response by at most 0.0196 gf. No complete-lift decision changed. The controller and contact geometry still update every 50 microseconds.

The object rotates in one plane. It cannot twist out between the fingers, land on one corner or roll across a changing curve. We withheld credit if contact came within 5 mm of a face edge or if a conservative corner clearance reached zero after release. Neither occurred. The three severe slip failures deserve a separate corner and slip model. The 16 refinement cases did not include their leftward mass offsets.
