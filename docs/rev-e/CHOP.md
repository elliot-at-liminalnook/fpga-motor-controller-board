# Interrupting each pulse fixed the current peak only with a timing condition

**Prioritize a continuously observed current limit on the small drive. Leave the implementation open.** A 0.54 A detector with at most 3 µs assumed response kept all 115 new stressed grasps below 0.75 A. A second inductor with the integrated limiter also worked on a later 132 attempts. An extra half microsecond brought three known failures back on that cheaper path. Neither result proves shutdown or catches most slipping objects.

[Initial selection](CHOP-TEST.md) · [Adverse combinations](TIMING-TEST.md) · [Added inductor](SERIES-TEST.md) · [Known failures](../../reve/evidence/rechop-tests.csv) · [Implementation](../../reve/lab/chop.hpp) · [Independent timing check](../../reve/evidence/chop_time-crossings.csv)

## Compare the same grip with a shorter pulse

The [original drive](BRUSH.md) issued one voltage request for four 12.5 µs switching cycles. A fast detector can end the active part of any one cycle. It can only shorten the requested pulse. The model keeps the leading edge and ends drive when the declared delay has elapsed after threshold crossing. It then lets current circulate through a shorted winding. No estimator in the controller sees the motor's true resistance, speed or current.

For the [TI DRV8213DSGR](https://www.ti.com/lit/ds/symlink/drv8213.pdf), see pp. 7–8, 16–17. The chip's low gain setting gives nominal current scaling of 205 µA/A. A 4.12 kΩ resistor converts it to 0.510 V at 0.604 A. The detector ignores initial transitions and brief crossings. These delays are nominally 1.8 and 2 µs. Test sequential and overlapping delays. The 20 µs off interval exceeds the pulse period. The changing input resets that interval. This assumes every new pulse has an intervening state change. Verify the actual pin sequence, suppression of short pulses and renewed drive on the chosen package.

For comparison model a separate, continuously available limit signal crossing in the commanded direction. Its thresholds, gain error, offset and delay are **targets**. A normal filtered shunt sample cannot establish this response. Neither mode replaces a separate latching cutoff for a broken controller, wiring fault or power switch. The drive uses a circulating current path. It cannot exclude a high current sustained by motion with no command.

## The nominal comparison overstated confidence

1. The [first ten pairs](../../reve/evidence/chop_selection-summary.csv) reproduced every original no-limit result. A 4.12 kΩ internal setting reduced the worst peak from 0.915 A to 0.668 A. The 0.66 A external case reached 0.692 A. Of [20 separate attempts](../../reve/evidence/chop_confirmation-summary.csv), one refused commissioning. The two candidates achieved 3 and 4 actual recoveries of 19 with the nominal electronics. At high internal threshold and low inductance the [peak rose to 0.787 A](../../reve/evidence/chop_challenge-summary.csv).
2. Combine weak current sensing with a slow response. The [new selection](../../reve/evidence/interrupt_selection-summary.csv) moved the internal resistor to 4.99 kΩ and external comparison to 0.54 A. Even this internal option missed one peak during selection. Of 24 new pairs, one refused setup. All [115 internal attempts](../../reve/evidence/interrupt_confirmation-summary.csv) held the unchanged object. Three exceeded current, worst 0.844 A. The 0.54 A external option held all 115 controls and peaked at 0.711 A. Only one of the 23 nominal disrupted grasps recovered under each policy.
3. Add series impedance without a new sensor. [Two SWPA8040S680MT parts and 4.53 kΩ](../../reve/evidence/series_selection-summary.csv) were the highest-ranked internal variant, with a worst selection peak of 0.744 A. Of 24 more pairs, two refused setup. Across the 22 × 6 [adverse and weak-bus cases](../../reve/evidence/series_confirmation-summary.csv), the two-inductor path peaked at 0.732 A. All alternatives passed the electrical screen on these particular objects. Nominal combined filter heat over 2.8 s rose from a median upper estimate of 0.089 J for one part with 4.99 kΩ to 0.153 J for two with 4.53 kΩ. Both recovered just one nominal grasp. The [extra part](https://jlcpcb.com/partdetail/Sunlord-SWPA8040S680MT/C36418) adds $0.1366 at quantity one before assembly, wiring and loss.

## Return to the three failed cases

Repeat the **same devices and objects** with one and four integration steps per switching period. For each test the maximum below includes both resolutions. Repeat again at the original resolution with extra delay. The final two trials deliberately exceed the original response assumptions.

| Candidate | Original challenge timing | 0.5 µs later | 1.0 µs later |
|---|---:|---:|---:|
| Internal 4.99 kΩ, one inductor | 0.844 A | 0.875 A | 0.873 A |
| Internal 4.53 kΩ, two inductors | 0.722 A | 0.810 A | 0.834 A |
| External target 0.54 A, one inductor | 0.711 A | 0.731 A | 0.747 A |

All three two-inductor cases exceeded 0.75 A with 0.5 µs added delay. Even the last external result leaves only 3 mA. The most consequential peaks in these [original records](../../reve/evidence/interrupt_confirmation-grips.csv.gz) came about 39 ms after the surface changed. The first pressure increase alone cannot validate protection. Changing cutoff time can change the subsequent motion enough to break monotonicity.

The event solver predicts the first crossing using speed at the beginning of each carrier period. The electromechanical solver then computes actual work using the coupled mean movement. The first [challenge](../../reve/evidence/chop_challenge-summary.csv) had a largest equivalent constant-speed current discrepancy under 0.55 mA. A second algorithm located the same ideal cutoff by bisection in 22,680 cases with under 0.00001 ns numerical difference. This agreement does not bound real input transients, comparator error, propagation time or the driver's recovery. Validate those independently before claiming a usable range. Retain the [original manipulation results](GRIP.md) and [support experiments](DRIVEN.md) without changing any scores.
