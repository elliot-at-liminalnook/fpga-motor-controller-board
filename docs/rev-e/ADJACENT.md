# The size of a reading matters as much as the speed of a check

**Compare adjacent current readings and retain a separate shaft reference.** A sudden change in current cannot normally outrun the winding inductance. A step in the reported value may indicate a broken connection or a change in scale. On a new sample of eight machines this test and two shaft displacement checks prevented every simulated reversal or peak in the challenge set if permission could actually be removed one period later. The same checks missed all 800 repeats of an abrupt factor-of-two loss at a lighter load.

## The second shaft signal earns its place under persistent errors

We fixed [thresholds](ADJACENT-TEST.md) after a small exploratory draw. Eight device lots from 5100, each with eight motor profiles and 43 disturbances or ordinary histories, exercised seven monitoring choices. Each choice monitored the same trajectory. Count a miss if a reversed or excessive pulse begins before the first opportunity to suppress it. Here the monitor spends one extra switching period communicating its decision.

| Checks | Late on 416 primary hazards | Late on 128 common hazards | Late on 245 additional hazards | Ordinary refusals / 704 | Changed device refusals / 512 |
|---|---:|---:|---:|---:|---:|
| Previous 200 µs with absolute check | 0 | 27 | 0 | 0 | 44 |
| Index, 200 and 800 µs, continuity and two backup leads | 0 | 0 | 0 | 0 | 35 |
| Omit the absolute angle difference | 0 | 0 | 2 | 0 | 14 |
| Keep backup currents and remove optical comparison | 0 | 0 | 4 | 0 | 13 |
| Rely on drive signals alone | 35 | 0 | 6 | 0 | 0 |

The 35 refusals comprise 21 shifted mounts, 13 changed current paths and one altered motor. No direct safety label is available for those changes. A refusal may prompt correct maintenance. A passed test can still conceal a defect. The indexed check missed 64 frozen stationary readings, 64 at creeping speed, one slow failure and all 64 disconnected Hall inputs, which it does not use. The optical disk exceeds its acceleration or speed screen in 16 of the 789 hazardous histories.

## The same gain step becomes invisible at a lighter load

We changed the conversion scale **inside the feedback loop** rather than replaying a saved reading. We injected a factor of 0.5 at each of the 25 sample offsets on lots 5260–5263. The same fault affected both current paths. At ordinary effort the monitor issued an alarm by the next decision after the affected period in 800/800 histories. At one tenth effort, neither the discontinuity nor the electrical estimates caught it in 800/800. All 800 then delivered three consecutive pulses with torque more than 25% away from demand. None reversed or exceeded its current ceiling. A 5 ms ramp at ordinary effort escaped 26 times in 32 attempts. Changing the scale over just four samples escaped 15 times in 32.

The load, gain and timing distribution is deliberately structured. These are exposure counts, not failure rates in use. A 25% discrepancy is an extra diagnostic. It can include errors from the ordinary controller or motor model. An overcurrent cutoff alone cannot establish effort accuracy.

## Keep the acquisition assumptions visible

Each decision reads samples 7–18 from the preceding 25-sample switching period. A 25-sample flat test and a 96-count step check include the previous tail. Startup assumes a zero current history before the first measured sample. Compare movement on the electrical circle, where a whole missed turn can hide. The voltage estimate and the main position telegram belong to the drive and can fail together. See the [previous sensor models](DISAGREEMENT.md) and [independent reference comparison](SCALE.md).

The [held outcomes](../../reve/evidence/adjacent_held-modes.csv), [fault episodes](../../reve/evidence/adjacent_held-episodes.csv), [phase sweep](../../reve/evidence/gain_held-episodes.csv) and their compressed individual records retain unsuccessful configurations. The table uses `plus`. The undelayed decision uses `unsafe`. Delays are in switching periods of 16.67 µs. The [replay](../../reve/README.md#check-fault-detection-before-interruption) hashes inputs for all these runs.
