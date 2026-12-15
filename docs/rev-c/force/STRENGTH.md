# How much stronger can the same hand grip?

**A stronger backing makes sense even at 4 N. A 31.4 N squeeze needs a different drive or more travel.** With a 35 mm finger and 8:1 reduction, that larger force asks for about 20 W of winding heat per motor before additional friction. The spring would use up the entire 8 mm motion allowance by itself.

## What counts as a useful grip?

Test 4 N as in the [first transition](GRIP.md), 10.5 N for a broader set of tasks, 20 N as an intermediate stress and 31.4 N as a difficult example. These are normal forces at one contact. [Smaby and colleagues](SOURCES.md#tasks-and-human-touch) inferred less than 10.5 N of lateral pinch for nine of twelve activities. Friction mattered. Their hardest example required 31.4 N with friction coefficient 0.33. Strength alone could not predict who would complete the tasks. These are research examples.

For comparison, the [$150 TF-Gripper](SOURCES.md#low-cost-gripper-reference) reports a 0.45–45 N range and useful manipulation with low-cost hardware. A 1 N command produced 0.95 N on the way up and 1.07 N on the way down after separate calibration. Trial standard deviations were about 6 and 8 gram-force (gf). Those independent gauge results illustrate how far a wide force range can be from sub-gram control. Our calculations use a simulated reference.

## How the load reaches the motor

The [static estimates](../../../revc/force/evidence/strong_static.csv) assume centred pressure and a constant moment arm. The motor torque is finger force times 0.035 m divided by eight. For the [GL30 model](SOURCES.md#magnetic-detents-and-angle-sensing) divide by 0.032909 N·m/A to get the peak amplitude of a balanced sine current. Winding heat equals three times squared effective phase current times 0.765 Ω. This omits temperature rise, transmission losses and magnetic pull. The listed 0.08 N·m at rated speed and 0.28 N·m peak provide scale. The catalogue does not establish continuous torque at rest in a hand.

| Force | Motor torque | Winding heat | Cable tension¹ | Cable stretch at fingertip scale | Energy in this spring |
|---|---:|---:|---:|---:|---:|
| 4 N | 0.0175 N·m | 0.32 W | 13.8 N | 2.50 mm | 4.0 mJ |
| 10.5 N | 0.0459 N·m | 2.24 W | 28.0 N | 4.43 mm | 17.5 mJ |
| 20 N | 0.0875 N·m | 8.11 W | 48.8 N | 6.36 mm | 46.5 mJ |
| 31.4 N | 0.1374 N·m | 20.00 W | 73.7 N | 8.14 mm | 91.8 mJ |

¹ A 16 mm radius finger pulley with 5 N on its return leg needs this much tension in the pulling leg. With one reduction stage the motor drum radius would be just 2 mm. Check cable bending, termination and guide loads. The table shows the compliance of the entire [elastic drive](SPRING.md), expressed as equivalent fingertip travel. The physical cable travel at the 16 mm pulley is 16/35 of that number.

## A stiffer backing keeps the light touch

Both designs use the same [suspended face](PLATE.md). Neither backing engages during the nominal centred 1 gf hold. The strips alone move 167 µm. The alternative support starts at 280 µm, reaches full engagement over the next 220 µm and has final stiffness 155,000 N/m. Matching that stiffness across a 3.3 mm radius and 2 mm depth would require an effective modulus of 9.06 MPa. The equivalent modulus is a target for the whole assembly.

| Centre force | Earlier backing compression | Stiffer backing compression | Earlier peak strip strain | Stiffer peak strip strain |
|---|---:|---:|---:|---:|
| 4 N | 16.6% | 5.3% | 6.3% | 3.0% |
| 10.5 N | 29.4% | 8.6% | 12.2% | 3.9% |
| 20 N | 47.1% | 11.9% | 23.3% | 5.0% |
| 31.4 N | 67.1% | 15.6% | 39.2% | 6.3% |

The calculation balances the [clamped strips](../../../revc/force/spokes.py) against support pressure at the same displacement. Large strains test where the model breaks down. Even small results require a physical check for fatigue, tilt, plate flex, surface damage and [hysteresis on unloading](SOURCES.md#physical-springs-and-friction-during-unloading).

## A wider range avoids overload but needs calibration

**The small sensor reports a believable force even as every 10.5 N grip overloads it.** Its nominal capacity is 7.65 N. The converter still has room to indicate a higher voltage. The model marks the overload and gives the grip no credit. Outside the calibrated range we cannot predict what a real beam will report or whether its zero will recover.

The [strength test](../../../revc/force/strength.py) uses 24 fresh sets of motor, bearing, loading gap and drive properties, seed 1582741. Each of three linear contact springs, 2, 10 and 30 N/mm, meets eight sets. This fixture replaces the biological fits because extending them to this pressure would be speculative. There is no relaxation in this object or the support. The controller never receives the stiffness. The light target, approach and release follow the [earlier cycle](GRIP.md). The strong hold now lasts 300 ms. Ramps last 150, 320, 550 and 800 ms in increasing load order.

The three [sensor models](SCALES.md) use only the nominal voltage range and converter noise. The 7.65 N, 29.42 N and 49.03 N cases correspond to the 3132, FRC4125 and 3133 signal scales. Zero and gain are calibrated perfectly. Thermal drift, hysteresis, mounting and actual mass of those beams are excluded. The 130 mm reference beam would require a test fixture. Treat its signal as a comparison.

The [full trials](../../../revc/force/evidence/strong_grasp.csv) retain the earlier ±0.25 gf requirement on each plateau. All counts are out of 24. The force column ignores travel. A separate, less demanding test allows 0.5% only at the strong hold and keeps the 8 mm travel screen. For 31.4 N that error allowance is 16 gf. All the listed groups meet this looser force test before checking travel. The power column is the median winding loss during the final 45 ms at load. The last column gives the 95th percentile of the worst strong hold error in that window.

| Target | Range | Backing | Force | Force and travel | 0.5% and travel | Max travel | Power | Late error |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| 4 N | 7.65 N | Earlier | 24 | 24 | 24 | 6.75 mm | 0.36 W | 0.18 gf |
| 4 N | 29.42 N | Earlier | 24 | 24 | 24 | 6.75 mm | 0.37 W | 0.18 gf |
| 4 N | 29.42 N | Stiffer | 23 | 23 | 24 | 6.56 mm | 0.38 W | 0.23 gf |
| 10.5 N | 29.42 N | Earlier | 19 | 12 | 16 | 12.13 mm | 2.54 W | 0.75 gf |
| 10.5 N | 29.42 N | Stiffer | 18 | 11 | 16 | 11.78 mm | 2.58 W | 0.90 gf |
| 10.5 N | 49.03 N | Stiffer | 17 | 10 | 16 | 11.78 mm | 2.59 W | 0.63 gf |
| 20 N | 29.42 N | Stiffer | 16 | 0 | 1 | 18.50 mm | 9.41 W | 3.16 gf |
| 31.4 N | 49.03 N | Stiffer | 15 | 0 | 0 | 26.09 mm | 23.38 W | 8.11 gf |

On the [2 N/mm fixture](../../../revc/force/evidence/strong_spring.csv), the object alone moves 5.25 mm at 10.5 N. All eight such trials exceed 8 mm. The code allows motion beyond the screen to show the shortfall. A hard travel stop could alter the force entirely. The stiffer backing brings peak central compression down from 33.7% to 9.5% at 10.5 N. It also raises the 95th percentile error while tightening, from 4.14 to 7.66 gf.

## Averages hide unstable pressure

**Case 23, the same drive on the hardest fixture, has the largest late error at every test pressure with the stronger backing.** At 31.4 N the mean error is only 0.087 gf. The largest error is 12.82 gf. The actual force swings 25.25 gf peak to peak while the fingertip travels just 8.25 µm. A fourfold shorter integration step gives a 12.41 gf maximum. Explicit switching gives 11.52 gf. Earlier at 4 N the strict decision can change with numerical refinement, from a 0.286 gf miss to 0.141 gf success and back to 0.282 gf with switching. Do not rely on a marginal count. See [power and refinement](../../../revc/force/evidence/strong_check.csv).

The guide model loses about 55 mN of friction at the transition into sliding at 31.4 N. Over part of the transition the slope of resistance versus speed reaches −229 N s/m, large relative to the 79 N s/m active damping. The nominal resistance still dissipates power. This slope describes incremental motion and cannot establish stability by itself.

| [Isolated change in case 23](../../../revc/force/evidence/strong_friction.csv) | Largest late 31.4 N error |
|---|---:|
| Original | 12.82 gf |
| Remove angle and force readout noise, 20-bit angle | 10.66 gf |
| Halve the resistance | 6.36 gf |
| Keep dry resistance constant during sliding | 4.15 gf |
| Remove dry resistance | 1.37 gf |
| Raise error integration from 2,486 to 7,300 per second | 141.20 gf |
| Reduce integration to 1,100 per second | 0.87 gf |
| Reduce integration to 1,000, increase damping and holding stiffness and disable slow motion following | 0.11 gf |

The last setting leaves the motor stationary in the scoring window. Dry friction can keep the reading steady while preventing a new adjustment. Test small commanded changes independently. The [seven sets of settings](../../../revc/force/evidence/strong_gains.csv) use eight development cases, including case 23. They have no independent validation credit.
