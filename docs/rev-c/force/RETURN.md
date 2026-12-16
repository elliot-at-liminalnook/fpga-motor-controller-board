# Balance the drive and measure only what reaches the pad

**For the next comparison, keep the weight and its guides on the motor side of the force sensor.** A small mass moving the other way can keep a turning hand from loading and unloading the finger spring. That matters because small reversals repeatedly encounter friction. The weight increases the moving inertia during contact. The fastest and lightest mechanism for one task can lose on another.

## How much does it cost in moving mass?

The [comparison](../../../revc/force/evidence/mirror.csv) uses the same twelve fast turns as the [acceleration study](MOTION.md). An opposing slider moves r times as far as the carrier in the reverse direction. If the mass of the normal moving parts is M and the extra mass is m, acceleration of the platform acts on M − mr. Acceleration of the sliding parts themselves acts on M + mr². Equal travel nearly doubles the moving inertia when the added mass nearly balances the original.

| Arrangement | Mean added weight | All nine holds | Also apparent steps, contact and release | Worst initial contact |
|---|---:|---:|---:|---:|
| Two accelerometers | 0 g | 6/12 | 6/12 | 1.31 gf |
| Same, remove motor dry friction in the model | 0 g | 12/12 | 12/12 | 1.30 gf |
| Same, modeled friction and equal opposing travel | 11.41 g | 12/12 | 12/12 | 1.27 gf |
| Divide the mass across both sides of the sensor, half travel | 22.81 g | 12/12 | 12/12 | 1.35 gf |
| Divided, equal travel | 11.41 g | 12/12 | 11/12 | 1.53 gf |
| Divided, 1.5 times the travel | 7.60 g | 12/12 | 11/12 | 1.75 gf |

Weights exclude linkage, guides and mounting hardware. Gram-force (gf) describes contact here. These are calibrated one-axis simulations on a rigidly carried object. The added mass is a mechanism proposal. A real finger has to withstand side loads and twisting. The model includes neither a complete linkage nor its extra modes.

The divided arrangement balances 97% of the nominal carried mass on both sides of the sensor. It uses one nearby accelerometer. With equal travel, the first trial set dropped from 11 successes to 5 when the opposing mass started 1 mm farther out in y. A 5 mm offset gave zero. The frame's angular acceleration acts on that offset. Even a perfectly matched force balance would not guarantee moment balance.

## A grounded spring can masquerade as a grasp

A real slider needs support. The [beam calculation](../../../revc/force/guide.py) uses four parallel steel strips, 3 mm wide and 40 mm long. They bend sideways. Both ends stay parallel. Each strip has bending rigidity EI, where E is the elastic modulus and I is width × thickness³ / 12. Initial lateral stiffness is 12 EI / length³ per strip. The axial buckling estimate is π² EI / length² for each on this branch, with the parallel moving end free to travel sideways. Both assume equal load sharing.

The [large-deflection solution](../../../revc/force/evidence/guide.csv) uses the proposed dimensions and the [material data](SOURCES.md#motion-compensation-and-return-guides). At 0.10 mm thickness and 4 mm of motion, the strips exert 0.140 N or 14.3 gf, while shortening the projection along their length by 0.241 mm. Calculated bending stress is 139 MPa. A compressive load of 0.5 N reduces the restoring force to 0.079 N. The ideal buckling screen rejects compression at about 1.14 N. Thinner 0.05 mm leaves approach buckling at only 0.143 N. One can put guides in series to share stroke and cancel some sideways motion. This costs parts and adds another moving stage. The calculation cannot establish fatigue or shear capacity.

The [closed loop](../../../revc/force/evidence/guided.csv) uses the initial lateral stiffness, without axial preload. Its purpose is to test the route of the guide forces.

- With 0.10 mm strips and a weight on the drive side, all 12 trials met the screen. No guide load reached the sensor in this topology.
- With the divided arrangement, routing 45% of the restoring force through the sensor gave a median worst error of 3.36 gf. All 12 failed. Even 0.05 mm strips gave zero passing holds.
- Moving 1 millinewton of dry drag from behind the sensor to the measured side left the absolute holds inside 0.25 gf. It reduced the apparent-step score from 12 to zero. Direction matters when the permitted error on a 0.25 gf change is only 0.0625 gf.

Keep a direct path from pad to load cell without a guide force across it. Measure friction and load leakage after assembly. The ideal comparison does not establish that one can package the mass, achieve equal opposing movement and maintain this separation cheaply.

## The counterweight helps on new turns but leaves important failures

The [paired replays](../../../revc/force/evidence/trim_moving.csv) use 32 new fingers at each load and compare three weights. All use the local sensor pair with up to 0.3 mm mount error per axis. The weight sits behind the force sensor. Each trial varies the direction, start time and amplitude of a 1 Hz turn. Additional variation includes 0.2–2 mN of guide drag, 75–130% of the 0.10 mm spring rate and counter offsets up to 2 mm along x and 1.5 mm along y. Temperatures differ by −5 to +8 °C at the accelerometers. The bridge itself still has a calibrated span and zero.

| Grip | Nominal balance | Initial 0.25 gf | Strong 1 gf | Final 0.25 gf | All and release | Also stay inside 8 mm |
|---|---|---:|---:|---:|---:|---:|
| 4 N | None | 26 | 15 | 29 | 12 | 12 |
| 4 N | 55% | 29 | 23 | 31 | 22 | 22 |
| 4 N | 97% | 28 | 31 | 29 | 25 | 25 |
| 10.5 N | None | 26 | 18 | 27 | 12 | 7 |
| 10.5 N | 55% | 29 | 22 | 32 | 20 | 13 |
| 10.5 N | 97% | 28 | 27 | 31 | 25 | 14 |

Each cell has 32 trials. Each adjustment must meet the [paired criteria](ADJUSTMENT.md) for both change and hold. At 97% balance the weight adds 11.65 g per finger on average. This is a material penalty on a moving hand. The weight reduces pressure drift. It does not consistently improve how well the controller makes a small commanded change.

On the 10.5 N grip at 97% balance, case 23 appeared to increase by 0.941 gf and decrease by 1.131 gf. The paired trial without that change revealed a remaining difference of −0.269 gf after the command ended. The limit was 0.25 gf. A visually convincing trace can still fail the causal test. Case 28 also failed. With no counterweight all 32 met the strong causal test, yet only 18 met both the adjustment and the absolute hold requirements.

Measure the improvement against lower-friction actuation and an independently driven fine correction before choosing extra mass. Use the measured trajectory of each sensor, compare a true contact reference outside the finger and repeat the same motion without the small step.
