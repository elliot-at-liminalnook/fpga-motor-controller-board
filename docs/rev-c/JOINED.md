# At high speed a late current reading can act like a brake

**Use the 60 kHz, six-group schedule as the heavy processor baseline for further comparison.** At 47.74 rad/s and zero demand it produced −4.49 mA. The 100 kHz, ten-group schedule produced −315 mA while reporting −5.98 mA. Both met the modeled processor deadline. Signal quality drove this decision. The lower switching rate has a [winding peak penalty](TRIGGER.md) and still needs a verified path from the shunt to the converter.

## The same loop now runs the position and current functions

The [joint fixture](../../revc/m4/joined.cpp) combines the [early encoder read](SERVICE.md) with the [switching amplifier](INLINE.md), [backup sensors](NOISE.md) and [selected triggers](TRIGGER.md). Both functions execute compiled Arm instructions under Unicorn. The simulated processor reconstructs position and speed from the pulse and timer records, reads three phases and two backup channels, then posts three commands to the switching plant. The fixture checks each actual sampling instant against its assigned window. Some readings belong to the previous 50 µs interval. The first interval assumes a quiet preamble.

The [244 motion and fault trials](../../revc/evidence/joined.csv) use the same force-producing current definition as the [robot trials](TRIALS.md). A moving fixture imposes shaft speed. It scores the final revolution in the holdout. The joint is unloaded by construction. A count-to-angle convention supplies the initial electrical alignment. Circuits, timing, noise, pulse edges, the trip, processor instruction delays, storage and the response to a missed deadline are models. The tests assume zero effective transfer inductance. Physical latency, software scheduling, gain calibration and the stop path remain open.

| Motion set, 24 cases per row | Last sample at processor clock | Minimum spare clocks under extra delays | Worst mean error at zero or small input | Worst mean error at working current | Wrong sign |
|---|---:|---:|---:|---:|---:|
| P, seven spread groups, second shunt | 6,120 | 551 | 0.76 mA | 1.10 mA | 0 |
| Arm, seven spread groups, magnetic backup | 6,120 | 551 | 7.55 mA | 9.69 mA | 0 |
| H, seven spread groups, magnetic backup | 6,120 | 551 | 82.57 mA | 83.14 mA | 2 |
| H, six groups, 60 kHz | 5,632 | 1,091 | 8.46 mA | 13.17 mA | 0 |
| H, ten groups, 100 kHz | 5,916 | 627 | 16.50 mA | 23.80 mA | 0 |

Arm means remain ungraded. The [group results](../../revc/evidence/joined-groups.csv) separate the 120 cases above, 48 initial or drifted offsets, 12 accelerations, 24 fast motions and 40 fault injections. In the 204 trials without injections, processing the encoder first met every modeled deadline in 129,570 control intervals. A serialized order starting after the last reading would miss 39,939. This comparison applies assumed execution costs to the observed paths. It does not simulate how the late controller would move after missing a deadline.

In all four schedules tested for faults, the six forms of corrupted position capture, a blocked processor and two single-path current failures stopped the drive at frame 230, the first affected frame. The modeled deadline veto only runs in the blocked case. **All four common half-scale tests escaped.** The six-group H drive reported 29.998 A and delivered 60.000 A. Removing permission stops further commands. It cannot establish braking or support.

## Changing the hold isolates the source of the bias

A [second 212-case sweep](../../revc/evidence/reach.csv) fixes the starting position at 45 electrical degrees. It changes output behavior, speed and direction, with zero or 15 A requested. It keeps the converter timing, backup physics and random seed fixed for the matched comparison. Each base variant has fourteen trials per rate.

| 100 kHz variant | Mean current at +47.74 rad/s on zero request | Primary readings during a hold out of 7,410 | Misses out of 14 |
|---|---:|---:|---:|
| Nominal 1 µs hold | −315.09 mA | 1,478 | 7 |
| Remove added noise | −307.11 mA | 1,478 | 7 |
| Extend hold to 1.2 µs | −367.01 mA | 1,762 | 10 |
| Shorten hold to 0.8 µs | +19.98 mA | 34 | 2 |
| Let amplifier track continuously | +11.23 mA | 0 | 2 |

The [group comparison](../../revc/evidence/reach-groups.csv) supports a causal role for the hold in this model. Removing it still leaves misses near 42 and 45 rad/s. At 60 kHz the nominal test missed none. Freezing internal amplifier state during the hold led to two misses. Extending the hold to 1.2 µs led to one. The selected delay does not bound the real device.

The [16 step refinements](../../revc/evidence/reach-steps.csv) preserved the grades at +47.74 rad/s. Shrinking the electrical integration step from 27.78 to 6.94 ns changed the mean by up to 14.61 mA, the peak by up to 2.03 mA and the number of readings in a hold by ten. The near-threshold passes need more evidence. The large braking bias persisted.

Run `python3 -B -m revc.joined` and `python3 -B -m revc.reach`. The [combined manifest](../../revc/evidence/joined.json) and [speed manifest](../../revc/evidence/reach.json) include source, instruction and trajectory hashes. The acceleration check includes the initial shaft position. An earlier version incorrectly assumed all ramps started at zero angle. The original seven-group reference results reproduced after the fix.

The [shunt timing correction](EXTREMA.md) and [magnetic primary](MAGNETIC.md) challenge the zero-inductance assumption in different ways. The [stationary comparison](STILL.md) measures bias remaining after a 60 K change.
