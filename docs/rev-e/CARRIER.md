# Spending a whole pulse on computation loses most of the benefit

**A faster winding loop earned a hardware investigation.** Computing a fresh voltage every 16.67 µs while leaving the bridge at 60 kHz and the angle algorithm at 20 kHz recovered 254 of 1,008 nominal passes on balance. Giving the computation one additional switching period recovered only 61. The faster case requires a result no later than a microsecond after the final sample midpoint. Feasibility is open.

This is an independent motion challenge with a software bridge. A 95% score across this grid measures neither a manufacturing success rate nor compliance with the ten physical manipulation tasks.

## Hold the machine still to check the new gains

[The experiment plan](CARRIER-TEST.md) retains the two independent voltage cuts. Each 16.67 µs slot uses a mean and first time moment of 25 simultaneous current samples. A 0.35 µs assumed sensor lag changes the weight given to each of the previous two commanded voltages. Subtract resistance times current and the change in estimated magnetic flux. Fit the remaining speed signal with a short, fixed-length weighted history. Use it for voltage and projection. Limit it to 0.035 electrical radians per 50 µs of disagreement with the slower estimate. The slower estimate still supplies the position. The [implementation](../../reve/controller/carrier.h) never observes the simulation's true angle.

At rest on a scalar winding, the filtered prediction contributes through both voltage history and sensed current. [The fitter](../../reve/lab/carrier.py) bounds the closed-loop sensitivity at both points as in the [20 kHz study](LOOP.md). An independent difference equation reproduces frequency-domain gains at seven frequencies within 2 × 10⁻¹¹ absolute plus relative tolerance. The model omits coupling from moving axes and ignores clipping. The zero-tap control used in the comparison inherits electrical speed from the slower path in the executable model. Do not assign it the margins of a pure current loop.

| Selected profile | Gains tuned at | Speed history | Worst phase margin | Lowest bandwidth | Highest step overshoot |
|---|---:|---:|---:|---:|---:|
| Last completed slot, fast_full | 3,820 Hz | 20 slots | 47.43° | 4,588 Hz | 11.42% |
| One additional slot, late_full | 2,070 Hz | 40 slots | 47.13° | 2,655 Hz | 13.46% |

Each cleared 16 nominal and 256 corner tests in two axes. Each failed 30 of 64 **outside** cases. The shortest two fits failed numerically and never ran. Two direct estimates and both over-aggressive settings missed the specified envelope. The remaining ten settings entered [selection](../../reve/evidence/slots-methods.csv) with the original two baselines. A fourfold denser frequency grid changed no decisions in 228 repeated profiles. Maximum changes were 0.000024° and 0.0023 Hz. [All methods](../../reve/evidence/carrier-methods.csv) · [Coefficients](../../reve/evidence/carrier.json) · [Selection record](../../reve/evidence/slots.json).

## Disturb the shaft and include every attempt

Six new device draws, a new starting position and phase per device, eight motors, seven motions and three bridge variants give 1,008 comparisons per algorithm. The 20 kHz torque metric compares the physical electromagnetic torque to a fixed requested value derived from calibrated motor parameters. After the first 20 ms require root mean square error ≤2%, maximum error ≤5%, completed calibration, no control fault and no current-ceiling violation. Keep startup errors separate. The earlier baseline fails the [stationary phase check](EXCITATION.md).

| Result | Earlier 20 kHz | Revised 20 kHz | 60 kHz with extra delay | 60 kHz fast |
|---|---:|---:|---:|---:|
| Total passes | 821 | 704 | 765 | **958** |
| Rest | 144 | 144 | 144 | 144 |
| Positive speed | 140 | 144 | 144 | 144 |
| Negative speed | 135 | 142 | 144 | 144 |
| Reversing | 134 | 141 | 144 | 144 |
| Slow abruptly | 87 | 33 | 42 | **139** |
| Vibration at 417 Hz | 126 | 36 | 71 | **142** |
| One tenth command | 55 | 64 | 76 | 101 |
| Any wrong-direction 50 µs mean, including startup | 22 | 12 | 0 | 0 |
| At least one duty limit | 144 | 162 | 255 | 360 |
| Upper 95th percentile of torque error, root mean square | 4.64% | 9.26% | 3.17% | **1.60%** |

The fastest design incurred 2,213 limited 50 µs updates overall. The torque score includes those trials. Evaluating the same criterion at the 16.67 µs scale disqualifies another 11 fast passes. The worst single-slot error was 18.55%. The independent energy balance closed to within 3.5 × 10⁻¹⁵ J per update in nominal runs. A good balance is necessary but cannot establish the motor model is accurate.

## Faster correction cannot validate a bad observation

The [separate challenges](../../reve/evidence/slots_check-motions.csv) rotate stages across motors and keep 48 attempts per condition. They include 48/48 and 47/48 fast passes with longer amplifier time constants on reversing and collision trials respectively. At 105, 242, 417, 663, 1,000 and 1,660 Hz vibration the fast design passed 47, 47, 47, 46, 36 and 23. Holding vibration velocity at 10% of nominal plus a sinusoid of 5% changes acceleration with frequency. This imposed motion does not show how a mechanism responds to contact.

- At 4% command the fast design reversed torque on 3/48 attempts. With 32% higher resistance and 6% lower magnetic strength, it missed all 48 torque tests. It cannot learn force calibration from a good current trace.
- Frozen angle data with valid timestamps reversed torque on **48/48**, even with **zero** current-ceiling violations. The independent veto needs motion evidence as well as a current bound.
- Frozen current data drove all 48 beyond the test ceiling. The earliest crossing occurred in the fourth 50 µs update after injection. The winding model continues without damage, saturation or an external trip. Disregard numerical extremes after crossing as hardware predictions.

[Comparison](../../reve/evidence/slots_check-methods.csv) · [7,488 individual challenge trials](../../reve/evidence/slots_check-trials.csv.gz) · [Rebuild](../../reve/README.md#compare-one-update-per-carrier) · [Hashes](../../reve/evidence/slots_check.json). The first implementation requires a rapid feedback path. Test whether ending the observation sooner can buy realistic computation time without introducing a bias from switching ripple.
