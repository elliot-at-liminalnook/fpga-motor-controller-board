# The worst power cut hits while the arm is lowering

**The time it takes for a brake to apply changes the result dramatically.** With a 3 ms delay and the faster coil response, the hand on the 40 cm arm moved up to 33.53 mm after shutdown. The alternate shoulder backup reduced this to 28.64 mm. With the slower coil response the original configuration reached 161.19 mm within 120 ms and 228.67 mm within 300 ms. These are model results. The allowable travel for the robot is still unknown.

## A short recording hid another 67 mm of motion

**Use the 300 ms comparison when judging support.** The hand reached its largest recorded displacement 171.46 ms after a cut during lowering. A 120 ms recording missed the peak by 67.48 mm. Neither duration establishes a safe stopping distance.

[Compare both windows](decision.html#loss/base_lowering) · [Read the 14 summaries](../../revc/evidence/horizon-summary.csv) · [Inspect every start](../../revc/evidence/horizon-grid.csv)

| Peak hand travel within 300 ms | Original shoulder backup | Alternate shoulder backup |
|---|---:|---:|
| Fast coils, 3 ms delay | 33.53 mm | 28.64 mm |
| Fast coils, 11 ms delay | 43.39 mm | 37.63 mm |
| Both main brakes fail | 49.18 mm | 37.59 mm |
| Both main shafts separate | 52.59 mm | 41.00 mm |
| Both main shafts separate, 11 ms delay | 65.87 mm | 54.30 mm |
| Both backup brakes fail | 37.04 mm | 37.16 mm |
| Slow coils, 3 ms delay | 228.67 mm | 137.79 mm |

The [extended run](../../revc/horizon.py) repeated all 14,952 starts with the same state, step and mechanics. In 4,098 the largest displacement first appeared after 120 ms. In 1,091 it increased by more than 1 mm. All 1,091 used slow coils. In 43 of them the first peak came before the end of the short record. Looking only at trials that peaked on their final sample would miss those 43.

**The 300 ms scan also has a boundary.** With the alternate backup, broken shafts and an 11 ms delay, the cut at 155.30 ms reached 23.40 mm on the final sample. A later peak remains possible. No model establishes the space, shock loads or allowable travel of a real robot.

Run `python3 -B -m revc.horizon` after `revc.cut_scan`. Each replay checks that extending time preserves the earlier peak or increases it at a later instant. Reducing the integration step from 4 µs to 1 µs at each of 14 largest hand excursions changed the result by at most 0.047 mm, below the earlier 0.5 mm numerical comparison. The [record](../../revc/evidence/horizon.json) identifies the solver and inputs. The [tests](../../revc/test/test_horizon.py) reject changed initial states, shrinking maxima and inconsistent refinement. The same solver runs both windows, so agreement cannot validate the underlying brake model.

## What the original 120 ms window showed

Each [row of the comparison](../../revc/evidence/cut-scan-peaks.csv) uses 1,068 possible cut times spaced by 0.25 ms, from 12.05 through 278.80 ms. The [powered configuration](FLEX-ARM.md) retains the backup rotor inertia of each design. Each run starts with both joint angles and velocities plus the positions and speeds of four shafts. Track the hand for 120 ms after loss of drive.

| Condition | Size 90 through 10 to 1 | Size 80 through 20 to 1 |
|---|---:|---:|
| All four brakes work, 3 ms delay | 33.53 mm | 28.64 mm |
| Same, 11 ms delay | 43.39 mm | 37.63 mm |
| Both main brakes fail | 48.85 mm | 37.42 mm |
| Both main shafts separate | 52.37 mm | 40.82 mm |
| Both main shafts separate, 11 ms delay | 65.66 mm | 54.13 mm |
| Both backup brakes fail | 37.04 mm | 37.16 mm |
| Slower coil switching example | 161.19 mm | 135.90 mm |

**The slow case only gives a lower bound on travel.** It changes all four coil responses. For example, the main shoulder brake reaches 10% and 90% of its modeled resisting torque at 27 and 39 ms with the faster response. The corresponding slow times are 123 and 183 ms. Even the 10% point falls beyond the 120 ms window. The [model](../../revc/flex_arm.py) multiplies each [tabulated time](../../revc/reference/brakes.csv) by 1.2 and adds the 3 ms interruption delay. Those assumptions need verification on the actual release circuit.

In [1,698 of 14,952 trials](../../revc/evidence/cut-scan-grid.csv) the greatest recorded displacement first occurred at the last sample. The [interactive comparison](decision.html#loss/base_lowering) now identifies the affected design at each cut time. This includes 925 original and 259 alternate trials with slow coils. The remaining 514 involve failed brakes or broken shafts. An earlier peak does not guarantee that later movement stays below it.

Each column's largest hand displacements occurred between 188.05 and 190.80 ms into the original move. The worst elbow movement with intact brakes came during lifting, around 70 ms. Checking only the time with most hand movement would miss it.

In the separated case the quicker shoulder backup reduced peak hand displacement but the largest elbow motion increased from 5.44° to 6.70°. Peak spring torque on the main shoulder path reached 78.8 N·m in one intact run. Support selection must consider joint travel, shaft and attachment loads and room around the entire arm. Low brake work alone cannot establish these.

## The earlier sensitivity comes mainly from the powered run

The [58 exact starts](../../revc/evidence/cut-scan-agreement.csv) replay the [electrical shutdown experiment](ARM-LOSS.md) from its last state before drive loss. Remove all powered torque immediately and omit the brief passive winding current. The largest change in hand displacement was 0.074 mm against a 1 mm comparison threshold. This supports using the mechanical approximation for these starts and this supply behavior.

| Alternate shoulder backup with both primary paths separated | Initial shoulder speed | Initial elbow speed | Integrated trial | Mechanical replay from that state |
|---|---:|---:|---:|---:|
| Original step | −1.517 rad/s | −0.908 rad/s | 40.31 mm | 40.31 mm |
| Half step | −1.479 rad/s | −0.992 rad/s | 38.55 mm | 38.55 mm |
| Quarter step | −1.516 rad/s | −0.923 rad/s | 40.37 mm | 40.39 mm |

Holding the starting state fixed reduced disagreement to less than 0.02 mm for these three cases. Switching, sensor quantization and controller history before the cut can change that state. The integrated 1 mm test remains failed. Do not use submillimetre differences to rank these mechanisms.

## Coverage and limits of the 120 ms scan

Run `python3 -B -m revc.cut_scan`. The [program](../../revc/cut_scan.py) compares 14,952 [post-cut trajectories](../../revc/evidence/cut-scan-grid.csv) across 14 scenarios. It integrates at 4 µs and records peaks every 20 µs. It repeats the 58 comparison states and the observed maxima of 14 measures in each scenario at 1 µs. The grid's maximum energy residual was 2.64 mJ. The largest change in hand displacement at the selected maxima was 0.330 mm against a 0.5 mm numerical allowance. A finer search may find a different maximum. This is a finite set of cut times.

The [test](../../revc/test/test_cut_scan.py) checks a 1 ms free fall against initial gravity acceleration and rejects a swap between shoulder speed and elbow position. Every trial checks its initial stored energy against the powered model within 0.5 µJ. The [manifest](../../revc/evidence/cut-scan.json) binds each batch to the previous recordings. This replay shares mechanical equations with the integrated trial. It cannot independently qualify the spring model, gear fracture, brake response or a real stop.
