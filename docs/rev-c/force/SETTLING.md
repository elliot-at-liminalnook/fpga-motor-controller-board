# Waiting helped more than holding the height command still

**An extra 200 milliseconds before the small change raised the number of successful 0.1 gram-force (gf) grips from 2 to 10 out of 24.** Only one of those ten kept the force fluctuation within 0.05 gf in both directions. The extra time improved the settled average. The object could still feel the variation.

[Earlier comparison](LOADED_STEP.md) · [360 added trials](../../../revc/force/evidence/quiet_step.csv) · [Input and signal hashes](../../../revc/force/evidence/quiet_step.json) · [Source](../../../revc/force/quiet_step.py) · [Tests](../../../revc/force/tests/test_quiet_step.py)

## Compare a pause in height adjustment with a longer hold

We repeated the original 360 g lift at 4.5 newtons per finger using the two optical marks. Once the block leaves the table it can turn. A motor raises one contact as the other moves down. Holding the reference fixes the requested height difference starting 70 ms before the small change. The position controller still responds to disturbances. Waiting instead gives the supported grip another 200 ms before the pulse. A fourth test combines both changes.

| Strategy | Complete at ±0.25 gf | Complete at ±0.1 gf | Typical error of 0.1 gf change | Typical error after subtracting an unchanged lift |
|---|---:|---:|---:|---:|
| Original | 11/24 | 2/24 | 0.0554 gf | 0.0093 gf |
| Hold the height reference | 13/24 | 3/24 | 0.0405 gf | 0.0102 gf |
| Wait 200 ms | 14/24 | 10/24 | 0.0291 gf | 0.0091 gf |
| Do both | 14/24 | 10/24 | 0.0252 gf | 0.0094 gf |

Each score requires both directions and both fingers, a change within 25%, a successful return, absolute force within 0.25 gf during the judged windows, continued contact and transport within the original limits. The error columns show the median of 48 signed trials. Each takes the largest error across the two fingers and the onset and return. The last column also checks the residual after return. An unchanged lift is available to the simulation only.

## The command was often more accurate than the grip

The 0.1 gf signal needed to stay within 0.025 gf of the requested change. Comparing against an unchanged lift gave 16 successful changes out of 24 originally and 18 after waiting. But the actual grip includes other motion. Waiting reduced the median worst absolute error from 0.180 to 0.127 gf. Median peak-to-peak fluctuation in a judged window fell from 0.142 to 0.089 gf.

Freezing the height command after that wait reduced the typical vertical motion of the carriage across windows from 1.86 to 0.25 micrometres. It also reduced the median peak change in angle from 0.00346° to 0.00045°. Two articles traded places between the successful and failed groups. The total stayed at ten. Even with height fixed, both fingers could drift in the same direction.

Only five of the ten successful 0.1 gf cases after waiting looked accurate on the two controller readings as well. No 0.1 gf case also met ±0.025 gf absolute accuracy. At 0.25 gf, waiting added four complete cases and lost one relative to the original. Requiring ±0.0625 gf absolute accuracy left just two.

## A longer wait also changes the noise

The script keeps the digital and mechanical histories through the common approach. It extends the temperature history, measurement noise and optical updates with the same initial offsets. The fingers still close their feedback loops throughout. The unchanged, positive and negative cases share identical histories until the scheduled command. The wait changes the samples and thermal state at the decision. These 24 objects have already informed development. The result alone cannot establish that a particular waiting time works on a new load.

## The delay helped on other objects, but a quiet reading was a weak predictor

Another 12 simulated objects repeated the test at 0.1 gf. These are the [wrist motion fixtures](LOADED_MOTION.md) with no added disturbance. We replayed both signs and the unchanged lift at four times. All original-rate, zero-delay histories reproduced exactly. Before each decision the two fingers have identical histories across all later choices.

| Extra time | Complete grips | Median absolute error in judged windows | Median error of the change |
|---|---:|---:|---:|
| 0 ms | 3/12 | 0.177 gf | 0.049 gf |
| 100 ms | 3/12 | 0.142 gf | 0.027 gf |
| 200 ms | 5/12 | 0.125 gf | 0.035 gf |
| 400 ms | 4/12 | 0.117 gf | 0.029 gf |
| Wait for stable readings, up to 400 ms | 5/12 | 0.127 gf | 0.026 gf |

We proposed a simple decision before testing these delays. Compare the two most recent 45 ms averages of measured force on each finger. If both have changed by at most 0.025 gf, issue the correction. Otherwise check the next time in the table. The test issues the request after 400 ms even if it never sees a quiet reading. This timeout is a research condition and grants no safety permission.

The rule waited 167 ms on average. Nine objects triggered the quiet check. Only four of those nine completed the task. One more succeeded after the timeout. Compared with 200 ms fixed delay, the rule gained article 29 and lost article 59. One block slipped before the decision on every schedule. The experiment supports allowing time for motion to decay. It provides little evidence that a quiet 90 ms sensor history identifies a grip that can execute the next change.

[All 144 trials](../../../revc/force/evidence/hold_timing.csv) · [Observation rule](../../../revc/force/hold_timing.py) · [Tests for identical histories and signed decisions](../../../revc/force/tests/test_hold_timing.py)
