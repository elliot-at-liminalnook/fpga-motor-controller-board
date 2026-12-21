# Use a window of real readings and check the fastest errors separately

**Use the new weighted current measurement as a candidate only with a continuously tracking sensor.** It reduced wrong-direction delivery from 207 to 30 on the same 2,880 tests. All 30 involved a modeled sensor that temporarily held its output still. A pass on mean current also hid a 1.00 A error over a millisecond. Keep fast independent protection. These are [E1](EVALUATION.md) development cases with ideal rotor speed measurement, no hardware and no release credit.

## A controller can confidently apply the wrong torque

Ask the [M8325s](MOTORS.md) for +50 milliamperes (mA) of torque-producing current at 96 rad/s with 37.8 V. Use 60 kHz switching, a 20 kHz control loop and 12-bit conversion. Add a filter with a 1.2 µs time constant where 1.0 µs would have canceled the inductive part of the current shunt. The shunt is the small resistor used to measure current. Its voltage can briefly depend on **how fast** current changes as well as the current itself.

| Input to feedback | Controller believes | Actual winding mean | Same filter with a 1 µs output hold |
|---|---:|---:|---:|
| Two readings per pulse | +49.99 mA | −30.86 mA | −31.34 mA |
| Reconstruct from pulse endpoints | +50.02 mA | −35.67 mA | −35.18 mA |
| Average 75 readings | +49.99 mA | +49.75 mA | +107.25 mA |
| Weight readings as the rotor turns | +50.00 mA | +49.72 mA | +107.21 mA |

The last column gives actual mean current. A step from zero using the endpoint estimate still changed current by almost exactly +50 mA. **Calibrating the change alone would miss the reversal.** Check the resting level separately with an independent reference. Motor torque follows from a specified magnetic model. Output torque after friction and force at a fingertip require additional evidence.

## A low-cost controller can sum samples before the final calculation

[The controller](../../reve/controller/observe.h) accumulates the sum and one signed, time-weighted sum per phase. Earlier samples have negative weights and later samples positive weights. Across the window the motor turns slightly. Those weights approximate the same rotation of the current vector without separately evaluating a sine and cosine for every sample. At 60 kHz the 75 groups are evenly spaced over three pulses. This collects information during switching that the two quiet points lose. It also exposes the estimate to switching interference.

In math terms, combine the three phase readings into a stationary two-dimensional vector x. Interpret its components as the real and imaginary parts of a complex number. Let j denote the imaginary unit. For sample k of N, let u = (k + ½)/N − ½. A motor rotating b electrical radians in the window calls for a factor exp(−jbu) before averaging. Use the linear term exactly and approximate u² in the second term by its uniform mean. The result before rotation to the middle angle is

```text
(1 − b² (1 − 1/N²) / 24) mean(x) − j b mean(u x)
```

This approximates the current that reaches the converter. Information lost through a hold, saturation or unknown offset may already be unrecoverable. Under pure unfiltered rotation the leading odd term cancels. Within-pulse ripple, distortion and irregular sampling invalidate a general accuracy claim. Compare [the endpoint formula](../rev-c/CYCLE-MEAN.md) with [the separate physical integral](../../reve/lab/switched.hpp).

## A continuous response matters more than a precisely trimmed input filter here

A miss means the 100 ms true mean is outside 20 mA plus 0.5% of request on the heavy examples, or 2 mA plus 0.5% on the small example. These are single mean screens. They do not establish noise, reliability, bandwidth or the paired 30-repeat test. The [results](../../reve/evidence/aperture.csv) cover six motor cases, four speeds, three requests and four switching rates. The endpoint method uses three rates because waiting for both ends of one 20 kHz pulse leaves no time to compute the next command.

| Change to the experiment | Two quiet samples · /288 | Endpoints · /216 | Full average · /288 | Weighted · /288 |
|---|---:|---:|---:|---:|
| Ideal amplifier, 16 bits | 52 | 0 | 3 | 0 |
| Matched input filter, 12 bits | 45 | 0 | 3 | 0 |
| Filter 20% short | 180 | 135 | 3 | 0 |
| Filter 20% long | 180 | 135 | 3 | 0 |
| Matched with 1 µs hold | 44 | 0 | 114 | 111 |
| Long with 1 µs hold | 180 | 135 | 109 | 105 |
| Wrong motor and voltage estimates | 43 | 0 | 3 | 0 |
| Converter curvature and extra noise | 117 | 54 | 75 | 72 |
| Unequal switching delays | 150 | 162 | 3 | 0 |
| Pulse-edge interference | 47 | 0 | 30 | 27 |

All the weighted misses in the converter curvature and noise test occurred at rest. The artificial converter error has different offsets on different channels. Rotation can hide that pattern in a long mean. A parked robot cannot depend on rotation. Use the [earlier zero calibration warning](../rev-c/ZERO.md).

**Retain short-window error.** With the above unequal delays, at 60 kHz the M8325s example delivered +47.73 mA on average. Its worst rolling one-millisecond error was 441 mA. A controller working only with the mean would hide the alternating force. The most unfavorable reduced-inductance case reached 1.00 A of error. Investigate effective phase voltage and timing asymmetry before assuming that faster switching will help.

## Retain timer fractions before adding more machinery

The [1,296 controller combinations](../../reve/evidence/spin.csv) switch four features independently in [executable C](../../reve/controller/current.h). Bits 1, 2, 4 and 8 respectively enable the [rotation correction](../rev-c/TURN-VOLTAGE.md), [timer carry](../rev-c/PULSE-CARRY.md), a new voltage direction every pulse, and two-axis compensation for motion. The first two formulas adapt the earlier studies. The final one adds the estimated cross voltage from measured current.

For the M8325s with a 20% long filter, the worst one-millisecond error in 27 cases changed from 88.1 mA with all four disabled to 28.3 mA with timer carry alone. Rotation correction alone gave 87.4 mA. Enabling all four gave 44.4 mA. Feedback already corrects much of the steady voltage error. Do not require every feature on the basis of open-loop improvement. Recheck each feature in transients and against compute deadlines.

## Reproduce and challenge the measurement

See [the numerical protocol](DYNAMOMETER.md), [retained inputs and checksums](../../reve/evidence/aperture.json), [all runs](../../reve/evidence/aperture-trials.csv.gz) and [per-rate results](../../reve/evidence/window.csv). The [regressions](../../reve/tests/test_aperture.py) preserve the wrong sign, a misleading step test, the hold and the rolling error. None is a prediction of a named drive's firmware.
