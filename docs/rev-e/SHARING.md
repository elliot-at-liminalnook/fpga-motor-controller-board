# Moving heat between switches helps a stationary joint

**Keep heat sharing as an optional optimization.** Changing pulse timing lowered the hottest switch's mean loss on all 40 fresh parked loads. The average fell from 4.50 to 3.88 W. The bank still dissipated about 22.8 W. Peak winding current rose in every hold. Processing the extra control arithmetic erased the [remaining scheduling margin](DELIVERY.md) under the slower transfer assumption.

## Shift time from the hotter switch to its partner

In a floating, three-phase star connection, all three leads rising together leave the ideal voltage differences across the windings unchanged. When one positive phase carries 60 A the other two can each carry −30 A. Which transistor carries the 60 A depends on when that phase connects to the positive or negative rail. An equal change to all three on-times can move heating between upper and lower switches. It still changes the voltage between the motor and the frame, switch transitions, current ripple and the time available to charge the high-side supply.

The [first search](SHARING-TEST.md) evaluated eight settings on six angular positions of the H reference at 0, 12 and 24 rad/s output speed with an 8 to 1 ratio. All 144 tests ran to completion. The [selected rule](../../reve/evidence/sharing-selection.csv) limited the change to 80 of 4,000 counts per pulse, ±720 total. It multiplied the sum of the most positive and most negative measured phase currents by −64 counts/A. Below 32 A absolute demand it returned to center. The largest modeled local temperature rise fell from 38.77 to 33.31 K across the selection set. Peak current in motion increased by up to about 2.2 A. This reduced the distance to the existing 72 A comparison even though no trial reached it.

## Use the encoder to recognize a hold

A first [hold-only variant](PARK-TEST.md) used electrically inferred movement. It correctly left all 80 moving comparisons alone in a [408-run trial](../../reve/evidence/park-trials.csv.gz). In a stationary winding a resistance error can look like rotation. Warm or strong M83 cases got at most 25 adjusted periods in a high effort lasting 6,000. A shorter residual correction can also survive into the next command.

The [revised rule](../../reve/controller/idle.h) checks the measured shaft angle once per millisecond. It requires two successive steps of at most 32 counts out of 65,536. This accepts very slow motion, up to about 3.07 rad/s on the shaft under ideal conditions. It also accepts some stuck readings. It provides no motion permission. The drive still needs [independent observations](RIM.md). Once per millisecond it proposes an offset with the earlier gain and magnitude, without the 80-count ramp. Every pulse then uses the whole offset or zero if any width would cross its guard. An abrupt reversal can retain the old correction until the next decision.

[The new cases](IDLE-TEST.md) use different installations (9970–9977), the 42 V G stage, a 60 kHz carrier, a 20 kHz field controller and the same rotor, sensing and powered-edge models as the [hot switch comparison](HOT.md). Five stationary configurations cover 8 and 12 to 1 H ratios and 8 to 1 M83 at nominal, warm weak and strong conditions. Both changed magnets have 30% extra winding resistance. High effort lasts 100 ms at 60 A or 40 A for H at 12 to 1. The forced cases accelerate externally after 70 ms of a 240 ms push.

| Paired result in fresh holds | Original | Encoder rule |
|---|---:|---:|
| Mean across holds of the hottest switch's average loss | 4.502 W | 3.882 W |
| Mean peak temperature rise with zero local heat storage | 29.63 K | 28.71 K |
| Same with 2 ms spreading time | 29.36 K | 27.64 K |
| Same with 20 ms spreading time | 29.20 K | 25.51 K |
| Mean peak current | 54.93 A | 55.20 A |
| Mean root mean square effort-current error after 2 ms | 33.5 mA | 29.3 mA |

The effective spreading path adds 5 K/W to the intrinsic [board response](BURSTS.md). All three time constants are hypotheses. Across individual parked trials peak current went up by 0.003–0.565 A. Signed release bias changed by at most 0.25 mA. All 80 continuously moving trials stayed identical. In three of 16 forced starts the zero-storage peak **increased**, at most 0.16 K. No trial missed the tracking comparison or the illustrative high-side supply floor. The lowest calculated supply across all adjusted configurations was 4.05 V. Electrical interference, chassis current and local thermal coupling are open.

The compiled [instrument](../../reve/lab/idle.py) verified common displacement and limits for 2,174,400 issued periods with the feature selected. It shifted 272,414. Each of 136 unshifted replays reproduced every original physical record and edge observation. The choice affects the plant, so command equality alone would have been insufficient.

## Treat timing as a separate test

The [Arm emulator](../../reve/lab/idle_cost.py) checked 4,580 calls from two of these devices. For each task the scheduler uses the larger of the original and new observed maxima. For the periodic check it charges the costliest update on every frame. This is conservative. The extra transfer case already fails without that millisecond update.

| Work charged on the middle cycle model | Orders meeting both deadlines and reserve, normal transfers | With extra alignment and setup |
|---|---:|---:|
| Original | 1,843 | 24 |
| Shift, ordinary frame | 412 | 0 |
| Shift, full update | 69 | 0 |

Each column tests 46,656 orders. The best middle-model full-update choice has 30 assumed stressed clocks to spare with normal transfers. The corresponding heavier test misses reload by 192 clocks. The busy model has no passing schedule even at baseline. Keep the original centered algorithm for the processor comparison. Reconsider after measuring transfer cost or moving acquisition out of the pulse task. Physical switching, interference, independent withdrawal and the actual temperature response must be qualified before using any thermal gain.

[Paired measurements in simulation](../../reve/evidence/idle-response.csv.gz) · [Arm calls](../../reve/evidence/idle_cpu-calls.csv.gz) · [schedule results](../../reve/evidence/idle_cpu-plans.csv) · [reproduction](../../reve/README.md#compare-switch-heating-and-the-available-voltage)
