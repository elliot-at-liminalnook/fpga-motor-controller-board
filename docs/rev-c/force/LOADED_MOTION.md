# A 25 micrometre wrist movement can leave a longer force disturbance

**The block sometimes felt its largest force change after the wrist stopped moving.** A 30 millisecond (ms) movement with no change in requested grip altered the actual force by up to 0.537 gram-force (gf). The worst case peaked 74.85 ms after the movement began. The wrist had already been stationary for 44.85 ms.

[All 216 runs](../../../revc/force/evidence/loaded_motion.csv) · [Simulation](../../../revc/force/loaded_motion.py) · [What a small step means](LOADED_STEP.md) · [Extra settling time](SETTLING.md)

## A slow score can miss a consequential peak

We tried the marked height drive on 12 additional 360 g objects, with 4.5 newtons of grip per finger. The movement made little difference to the settled 1 gf result, even though actual force changed between the judged windows. On article 9 the block slipped about 280 micrometres during transport with or without this later movement. Keep that failure in the count.

| Change in grip | Change accurate on both sides, still / moving | Complete grips, still / moving | Cases where motion alone changed force by more than 0.25 gf |
|---|---:|---:|---:|
| ±1 gf | 12 / 12 | 9 / 9 | 9 of 24 |
| ±0.5 gf | 12 / 12 | 9 / 9 | 10 of 24 |
| ±0.25 gf | 5 / 5 | 5 / 5 | 10 of 24 |
| ±0.1 gf | 3 / 1 | 3 / 1 | 9 of 24 |
| No change | Outside the step test | Outside the step test | 4 of 12 |

The first two columns count **objects out of 12**, requiring both signs. The last counts each sign separately. All pulse conditions share the same objects. The 0.25 gf totals hide one success lost and another gained. At 0.1 gf two successes disappeared. Subtracting the unchanged lift would have suggested that the movement actually improved the command's effect from eight to nine successful pairs.

## Check force after the wrist returns

With no commanded change, four objects exceeded 0.25 gf of difference from the stationary run. All four kept their grip without gross sliding. Times below run from the beginning of the wrist movement. The crossing times describe an offline difference between two histories. A physical controller cannot observe the alternate history.

| Article | Maximum change | Time of maximum | First crossing at object | First crossing on reader | Total over 0.25 gf |
|---|---:|---:|---:|---:|---:|
| 19 | 0.263 gf | 55.70 ms | 24.80 ms | 28.00 ms | 11.85 ms |
| 34 | 0.417 gf | 57.50 ms | 46.45 ms | 49.40 ms | 52.85 ms |
| 44 | 0.537 gf | 74.85 ms | 20.35 ms | 23.00 ms | 110.10 ms |
| 49 | 0.284 gf | 40.00 ms | 22.15 ms | 25.00 ms | 10.75 ms |

Across the 108 comparisons with all commands, the largest change came after the movement in 78. The actual difference exceeded 0.25 gf in 42 cases. The reader difference never reached that threshold in six of those cases. Conversely the reader alone crossed it once. A motion interlock based solely on wrist speed would miss substantial delayed effects.

## The controller can often distinguish a larger change quickly

Give the reader the scheduled time but hide the direction and size. Compare each side with its preceding 45 ms mean. Call an increase or decrease only when both change by more than 0.25 gf in that direction. Call no change if both remain within the band. Count disagreements as failures.

With wrist motion the sensor called both signs of the 1 gf change correctly on 11/12 at 20 ms and all 12 at 45 ms. At 0.5 gf those counts were 9 and 11. With no change it correctly called 11/12 and 12/12 respectively. This fixed rule could not reliably identify 0.25 or 0.1 gf steps. The [earlier observer](LOADED_STEP.md) knew the possible size. Neither rule demonstrates the detection of an unexpected event at an unknown time.

## A short movement can change the vertical load substantially

The imposed wrist rise starts 10 ms after the grip command, goes up 25 micrometres and returns in 30 ms. It follows the fourth power of a half sine. Both velocity and acceleration start and end at zero. For a 360 gram mass following the wrist perfectly, the largest upward acceleration would be 0.617 m/s² and the largest downward acceleration 1.097 m/s². Equal vertical support would change from 1.765 newtons per finger to 1.876 and 1.568 newtons. The downward part unloads each side by about 20 gram-force. Those forces act **along** the object. The grip target acts **into** its surface.

That calculation only gives a scale. The simulated block can move relative to the hand. Surface angle, elastic deformation and unequal support couple the two directions. A perfect cancellation based on wrist motion could be wrong if the object stays still or slips. Treat the lift trajectory as part of the force test.

## What each number compares

This is an imposed vertical displacement of the supporting structure. The motor controllers, sensors, shared height drive and block dynamics run as on the original [marked fingers](LEVEL.md). The wrist path itself is prescribed. This experiment does not solve the arm torque required to produce it.

The [216 histories](../../../revc/force/evidence/loaded_motion.json) use seed 9180263 and 12 articles. Each received zero, positive and negative changes at 1, 0.5, 0.25 and 0.1 gf with and without wrist movement. There are two distinct comparisons.

1. Subtract an identical run without the wrist movement at the same command. Look for the maximum absolute change on either finger from motion onset until the end of the 200 ms pulse. The force and the reader each have their own maximum and crossing times.
2. Subtract a run without the **force command** but with the same wrist trajectory. Use this to judge what the command caused. The complete test also requires the force change during a single run, absolute force at the three windows, an accurate return, transport and continued permission.

The simulator verifies identical histories before each event. Neither subtraction is available to the real controller. The [tests](../../../revc/force/tests/test_loaded_motion.py) reconstruct signs, compare motion origins and check the implied acceleration against finite differences. The articles use the original mechanical time step. Earlier [sensitivity cases](LOADED_STEP.md) caution against reading small differences as a precise limit.
