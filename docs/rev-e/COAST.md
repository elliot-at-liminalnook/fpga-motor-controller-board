# The motor's generated voltage can teach a useful current pattern

**Investigate passive calibration for accessible, unloaded shafts. Require a separate wiring and direction check.** In 576 simulated cases, a repeatable angle and amplitude correction reduced median torque error from 4.10% to 0.16% under ideal delivered current. The improvement held on a second, trapezoidal field shape. Two other field shapes failed every trial. Incorrect polarity can give a convincing fit and **reverse the requested torque**.

This is an offline study of reciprocal magnetic conversion. No hardware turned, no winding was driven, and neither measured output torque nor a limit on operating current follows from the estimate. See the [prior screens](COAST-TEST.md), [held-out protocol](COAST-HOLDOUT.md) and [separate measured generator comparison](SHAFT.md).

## Work around a turn is more informative than instantaneous speed

Consider one passive revolution in externally established positive or negative direction \(s\). Call the three measured line voltages \(u=V_U-V_V\), \(v=V_V-V_W\) and \(w=V_W-V_U\). With equal weights, the phase vector including the power scaling factor is

\[
 z=(u-w)/2 + j\sqrt{3}(2v-u-w)/6.
\]

For encoder position \(x\) and candidate signed integer \(m\), the estimator computes

\[
 C_m=\frac{s}{2\pi}\int z(t)\exp(-j m x(t))\,dt.
\]

The strongest spatial frequency estimates signed electrical revolutions per sensor revolution. Its magnitude estimates torque per phase-peak ampere. Its phase gives a first correction for the angle. Because generated voltage grows with rotation speed, an uneven turn contributes according to angular travel. A quiet interval supplies the offset. A third voltage difference tests whether the three add to zero. A common scale or wiring mistake can still pass.

- [The fitter](../../reve/controller/coast.py) uses four independently marked revolutions at mean speeds +5, −5, +13 and −13 rad/s. Two at ±9 rad/s are kept out of fitting. The total is about 4.88 s of synthetic motion, excluding any setup, stops, reversals or handling. A sensed revolution has to agree with the external mark within 3.5%. Ineligible only-partial travel stays ineligible.
- A low-order angular correction makes the voltage perpendicular to the fitted torque direction average to zero in several spatial projections. Encode up to four mechanical orders and their two quadratures. The signed change in observed angle over an 8 ms interval distinguishes a time shift from a repeatable error. Verify the estimated phase and strength on the two unseen turns. The measured delay is relative to the voltage reference. An error in that reference follows the fitted correction.
- The [selection](../../reve/evidence/coast-models.csv) used 12 devices, five motors, three encoder and three voltage profiles. Constant offset alone gave 357 correct proposals in 540. The two-order correction gave 504, but the 95th percentile of the moving root mean square error was 15.78° electrical. Adding timing compensation reduced that to 4.76°. Four spatial orders had a slight advantage in static accuracy. For this selection speed was supplied to the moving diagnostic. The later challenge estimates it from observations.
- The 36 failed full fits were P cases with weak signals on an assumed ±60 V, 12-bit channel with 18 mV root mean square noise. Both the ±30 V, 16-bit case with 2 mV noise and 24-bit case with 0.45 mV noise fit every nominal selection turn group. These are instrument envelopes including hypothetical analog errors. [ADS8353](https://www.ti.com/lit/ds/symlink/ads8353.pdf) samples two pseudo-differential channels simultaneously. It would need a second unit or another solution to witness all three lines. [ADS131M03 Table 7-1](https://www.ti.com/lit/ds/symlink/ads131m03.pdf#page=15) gives 5.35 µV root mean square at gain one, 4 kSPS and 25 °C before input scaling. At 25:1 attenuation this alone would contribute 134 µV. Its filter, loading, isolation, headroom and absolute scale need verification. [ADS131M04](https://www.ti.com/lit/ds/symlink/ads131m04.pdf) adds a fourth channel. None of these parts has been qualified for the fixture.

## Time uncertainty can outweigh extra count bits

Fresh challenge devices 2150–2165 crossed nine motor hypotheses and four sensors. All 576 passed the deterministic position, sign and gain proposal screen with the 16-bit hypothesis. The following [moving comparison](../../reve/evidence/passive-reader.csv) uses a causal rate estimate from samples 1 ms apart at imposed constant speed. It excludes the initial millisecond. Use 144 rad/s mechanical, or 12 rad/s on the wheel. Values are degrees electrical. The physical references are hypothetical, so this table does not rank actual products.

| Sensor profile | Static 95th percentile RMS | Moving 95th percentile RMS | Largest moving error |
|---|---:|---:|---:|
| 14-bit core, about 100 µs fixed delay | 0.14 | 1.62 | 7.31 |
| 12-bit OA-style, 20 µs update assumption | 0.54 | 1.76 | 7.90 |
| 14-bit polled, about 100 µs between updates | 0.13 | 5.12 | 10.86 |
| 12-bit polled, about 25 µs between updates | 0.54 | 1.50 | 5.17 |

The 14-bit polled hypothesis has a more precise count but can return a value from anywhere within the update interval. A fitted constant delay cannot remove the variation. These observations use [native message decoding](ANGLE.md) in calibration. The moving score directly simulates the quantized angle, age and noise. It omits bit transport, missed frames and a controller's actuation latency.

## Modulate current only where the model earns it

The seventh and counter-rotating fifth electrical harmonics appear as a sixth-order strength variation in the torque direction. The eleventh and thirteenth similarly produce a twelfth-order variation. Integrate the voltage again using those signed frequencies. Vary current amplitude inversely with the inferred strength. Clamp it to 80–120% of its fitted sinusoidal value. [Yan et al. §4](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/iet-pel.2018.5647) independently studied reducing a twelfth-order disturbance in a laboratory motor using harmonic currents. Their method and machine differ from this passive estimator.

| [Held-out ideal-current result](../../reve/evidence/passive-responses.csv) | Passes | Median RMS error | 95th percentile peak current multiplier | 95th percentile extra winding loss |
|---|---:|---:|---:|---:|
| Sinusoidal | 144 / 576 | 4.10% | 1.00 | 0% |
| Correct sixth order | 468 / 576 | 1.34% | 1.103 | 1.33% |
| Also correct twelfth | 576 / 576 | 0.16% | 1.128 | 1.44% |

The [plant](../../reve/lab/openrotor.py) synthesizes each phase separately. It draws projected speed-constant variation, mounting, delay and up to 12%, 7.5%, 7%, 2.5% and 2% third through thirteenth selected odd harmonics. The third cancels between leads and in torque with balanced currents. These are challenges, not measured motor spectra. The model checks torque from the three per-phase products at 8,192 evenly spaced mechanical positions. It has no winding time constant or tracking error in this comparison. A vector alternative required more transverse current on the selection set. Test actual voltage and bandwidth constraints before reserving hardware for this algorithm.

## Cases that limit the claim

- [Different magnetic waveforms](../../reve/evidence/passive-abuse.csv). On 48 trapezoid examples the median error fell from 4.43% to 0.58% and all passed. The model missed higher orders in all 48 extra-harmonic cases. It also missed an 8% strength variation once per mechanical revolution in all 48. On a pure sine the extra correction worsened median error from 0.076% to 0.181%.
- [Damage or bad references](../../reve/evidence/passive-exposures.csv). The fit refused all 48 examples per condition with an open lead measurement, missing direction reference, stuck angle, dropped data interval, wrong ratio, a single corrupt bit or limited travel. Yet it accepted all 48 wrong fits per condition for shared voltage inversion, two measurement leads exchanged, a consistently reversed direction mark, and 13% shared voltage-scale loss. Inverting the voltage produced about 200% torque error. A 0.12 rad periodic magnetic angle error looked like an encoder error. The fit accepted 48 models failing the fundamental-angle screen. A fifth mechanical encoder term fooled 24.
- [After fitting](../../reve/evidence/passive-after.csv). Sensor noise reduced the strongest result to 560 of 576. A 1° mechanical sensor shift left 119. A 5% drop in magnet strength left zero. A cogging disturbance set to 1% of the one-amp torque while commanding one tenth of that reference also left zero. The reluctance cases passed under the modeled small transverse errors. None establishes performance under saturated or temperature-shifted magnetic conditions.
- [Independent checks](../../reve/tests/test_coast.py). The same recordings can be produced by reversed voltage polarity and a half-cycle rotation of the torque reference, or two different motor constants and a matching voltage scale change. Adding identical examples cannot resolve these ambiguities. An analytical flux derivative and per-phase power check the numerical signs. Doubling capture and scoring resolution in [20 comparisons](../../reve/evidence/passive-refine.csv) changed no low-speed qualification, with maximum changes 0.010° RMS, 3.09 µs and 0.114 percentage point of torque error. This also redraws sample noise.

Require a separate terminal reference tied to the actual drive, known phase and voltage polarity, independently established positive output direction and an unclipped generator path. Recheck after service. Keep the [staged electrical tests](GUARD.md), post-transmission sensors and independent protection. [Reproduce](../../reve/README.md).
