# How fast can the joint feel a small request?

The measured quantity here is simulated motor current at one point in each switching cycle. There is no real finger, motor, force sensor or mechanical friction in this test.

A delicate request can be lost even if the electronics can see it. The bridge must pause briefly between turning one switch off and the other on. During this gap, the motor's existing current influences which way electricity continues to flow. The resulting voltage error depends on direction. The controller accumulates a correction, but at very small currents that can take many cycles.

## Experiment

[Two-axis logic](rtl/pair.sv) instantiates two unchanged field-oriented control engines and PWM units from the A reference. [Test plant](rtl/plant.cpp) clocks them at 36 MHz, with a 1,800-clock period, while updating the windings every clock. The rotor is locked. Phase A lies on the magnet axis at zero angle. The two motors receive opposite requests. Feedback is sampled 24 clocks before the carrier peak. All three values and the angle are committed together. The digital sample is ideal except for quantization. The actual converter, cable, amplifier, temperature, analog noise and time uncertainty still need integration.

For a resistance R and inductance L the constant voltage solution over a time step h is i_next = a i + (1 − a) V/R with a = exp(−Rh/L). The floating neutral equals the mean of the three terminal voltages. For each disconnected terminal, solve for the voltage that would bring its current to zero and clamp to the rails. Bisect on neutral voltage for 40 iterations. Check winding currents sum to within 10 nA of zero. This is an ideal diode approximation. A real commutation needs capacitance, reverse recovery, device voltage drops, switching delay and source impedance.

- **Earlier model.** [Short window](evidence/short-window.csv) at commit 2bf2276 used the previous sign at each time step to select a freewheel rail. It can chatter through zero. Keep for comparison only. The column midrail=1 forces half bus on disconnected phases and serves as an optimistic control.
- **Improved model.** midrail=2 handles the open phase as above. Compare [30 ms](evidence/30ms.csv) with [400 ms](evidence/plant.csv) before the same 100 ms measurement. Each series starts at zero, moves through +1 A and −1 A, returns to zero, then commands opposite small efforts. Only the small steps receive the extended wait. Axis 0 at 30 ms reached +3.64/−3.22 mA on the precision model and +10.35/−8.48 mA on the heavy model. At 400 ms those became +5.30/−4.80 mA and +51.70/−46.72 mA. The long wait is a diagnostic, unsuitable as an interaction target.
- **Correction study.** Assume 25 clock intervals of lost pulse per cycle. Normalizing voltage to half the bus, a starting quadrature correction at zero rotor angle is 32768 × 2 × 25/1800 × 2/√3 ≈ 1051 codes. [Sweep](evidence/study.csv) tests six amplitudes at 12 electrical angles. Each 10 ms command is evaluated over the last 8 ms. Both polarities and both axes count. The first 2 ms are excluded from this metric. The test does not establish peak error, settling by 2 ms or the specified 100 ms repeatability.
- **Interpolation.** [Additional angles](evidence/validate.csv) use 900 + 151 sin²(3θ) on P and 1051 on H. For three inductances at 80%, 100% and 120%, 48 angles, both directions and two axes, 576/576 P and 570/576 H met the ±20% mean step target. These are deterministic simulations, not independent hardware trials. The off command checks residual current separately.
- **RTL candidate.** [Correction logic](rtl/correction.sv) uses a symmetric table, with signed output tapered to zero near zero and above the test band. One input code is 1/32768 of current full scale. This is built only for the compensation study. Do not apply a sign-based correction to moving joints without checking direction reversals, torque injection, sign uncertainty, hot switches, phase lag and closed-loop stability.

The [sensing calculation](measurement.py) is separate. With synthetic offset, nonlinearity, deterministic pickup, converter noise and a temperature estimator 2 K in error, compare raw zero trim against temperature correction. The 30 randomized pairs at each angle, temperature, switching condition and polarity test the readout. Those results cannot prove the closed-loop drive or mechanical contact response.

## Does it work in the FPGA logic?

In the [RTL sweep](evidence/compensate.csv) the voltage correction was computed directly in the simulated digital design. The P table is the rounded sector-center interpolation above. H uses 1051 + 35 sin²(3θ) as a sensitivity test. The trial includes 48 angles at each of three inductances. Of 576 nonzero observations per profile, P met the mean criterion in 576, H in 574. The two H misses were roughly −39.45 and −39.68 mA against −50 mA. The worst sample magnitudes were 7.43 mA for P and 186.42 mA for H. All currents in these summaries are sampled at the control epoch. They do not bound the maxima between samples.

**Leave correction disabled in the reference build.** The test uses a stationary shaft, ideal timing and a narrow range of command magnitudes. Voltage correction depends on actual current direction. Validate at speed, across bus voltage and switching delay, under reversal, with noise and load backdrive, before drawing conclusions about real behavior. The 30 ms and 400 ms trials retain the standard controller with zero added correction.

## Between control samples

The [full-cycle run](evidence/intersample.csv) on the restart-fixed logic monitors every one of the 1,800 winding updates per period. Each of 1,728 rows covers 160 periods after discarding the first 40 of that request. The original ten columns match the archived experimental correction study exactly. The added average, RMS and maximum use all 288,000 updates per row. Phase peak is the largest absolute current in any of the three windings. The rotor stays locked and the ideal diode model still omits switching transients.

| Profile | Request magnitude | Epoch mean within 20% | Full-cycle mean within 20% | Highest epoch magnitude | Highest full-cycle magnitude |
|---|---|---|---|---|---|
| P | 5 mA | 576/576 | 576/576 | 7.43 mA | 7.90 mA |
| H | 50 mA | 574/576 | 576/576 | 186.42 mA | 248.66 mA |

[Worst H row](evidence/ripple.json) occurred at 80% inductance and 90 electrical degrees. Its q current averaged 50.30 mA with 71.39 mA RMS. The average alone conceals heating and ripple. These peaks exclude the initial 40 periods, do not bound real hardware and cannot establish contact force. Retain the original sampled acceptance score and keep correction experimental. Investigate minimum pulse voltage and motor inductance before tuning solely to the average.

## Motor matching

[All 8,064 H rows](evidence/motor.csv) and the [28-setting comparison](evidence/motor-summary.csv) vary only supply voltage and winding inductance. Resistance stays at 39 mΩ and the experimental compensation and loop gains remain fixed. Each setting includes 192 signed ±50 mA cases and 96 returns to zero. All 864 overlapping observations agree exactly with the original between-sample results after matching by case identity. The first comparison failed because the two sweeps listed inductance in different orders.

At 48 V, moving from 16 to 19.2 µH lowered worst absolute q current from 203 to 172 mA and improved the sampled score from 190 to 192 out of 192. Both full-cycle scores were 192. Doubling to 32 µH reduced the worst peak to 110 mA but only 185 full-cycle means passed. More inductance can also make reversal slow. At 24 V and 64 µH the peak reached 258 mA and only 81 full-cycle means passed. The worst tested combination across all settings was 261 mA at 50.4 V and 12.8 µH.

Keep the original requirements. Investigate tuning with identified winding parameters and bus voltage before proposing extra inductors or restricting the motor range. A lower supply limits speed and a real motor change also alters resistance and back EMF. These locked-rotor, settled-window trials cannot establish either high-speed response or transient current limits.

## Gain scaling tradeoff

**Keep scaling experimental.** [Raw results](evidence/tuning.csv) and [summary](evidence/tuning-summary.csv) repeat the H grid with proportional gain scaled by inductance and inverse bus voltage. The integral gain scales with inverse bus voltage. This keeps nominal fixture gains at 16 µH and 48 V, where all 288 rows matched exactly. Gains are supplied only by a [test wrapper](tuning.py).

Scaling increased full-cycle mean passes from 4,566 to 4,806 out of 5,376 nonzero commands. Sampled passes increased from 4,562 to 4,821. It also produced severe regressions. At 48 V and 64 µH, peak magnitude rose from 81 to 228 mA with only 79 full-cycle passes either way. At 24 V and the same inductance the peak fell from 258 to 136 mA while passes rose from 81 to 153. A uniform gain formula cannot be accepted from the aggregate score. Preserve the 48 V, 64 µH case as a negative control.

## The first two milliseconds

**Reject the current H correction for quick reversals.** The [early window](evidence/early-summary.csv) covers every simulated clock of the first 40 switching periods starting at acceptance of the new request. The first cycle can still reflect the old command. The original settled window includes cycle 40, so the two measurements overlap by one period. Every original column in all [1,728 observations](evidence/early.csv) matched the settled study byte for byte.

| Transition | Highest absolute q current in first 2 ms | First ms mean within 20% | Second ms mean within 20% |
|---|---|---|---|
| P start, 5 mA | 8.16 mA | 249/288 | 274/288 |
| P reversal, 5 mA | 10.40 mA | 91/288 | 121/288 |
| H start, 50 mA | 834 mA | 0/288 | 4/288 |
| H reversal, 50 mA | 1,644 mA | 0/288 | 0/288 |

The worst reversal came in period four at 67.5 electrical degrees and 12.8 µH. The command changed from +50 to −50 mA. The first millisecond averaged −749 mA, the second −142 mA, then the original 8 ms scoring window averaged −50.69 mA. A good late average can hide a large transient. For a return to zero the largest initial magnitudes were 5.73 mA P and 170 mA H. No relative accuracy score applies at zero.

These are locked-rotor simulations of experimental correction. The default build disables it. A two-millisecond score is diagnostic, with no new owner requirement. Compare against correction off and try limiting the change in compensation during reversal. Preserve the separate settled score, the transient failures and the physical sensing hold.

## Why the correction overshoots

The original 1,051-code estimate used a 450-count scale. The [dual control engine](../fpga/dual/rtl/foc_core2.v) actually multiplies by HSV = floor(900 × 18919 / 32768) = 519 counts before computing the compares. At zero electrical degrees, 1,051 codes therefore ask for a 28.83-clock separation between the largest and smallest phase compares. The [carrier](../fpga/trial/rtl/pwm3.v) leaves 25 clocks off. A few extra clocks can produce substantial current in a low-inductance winding.

[The new estimate](projection.py) divides 25 × 32768 by 519 and by the difference between the highest and lowest of the three unit phase sines. At 0° the result is 911.30 codes, at 30° it is 1,052.28. Folding the angle into ±30° gives the same result using √3 times the cosine. Both calculations agree within 10⁻⁹ codes at all 1,024 sine ROM addresses. The [candidate table](rtl/projected.sv) uses 64 entries after symmetry, with maximum nominal approximation error 2.69 codes. It retains the original small-command taper and both polarities. It never changes the required switch dead time.

This estimates the first overlap from zero current. The actual voltage also depends on conduction history, current direction, pulse quantization and device delays. Test the nominal result and offsets of ±8 and ±16 codes against the original and correction off. Include every initial and settled observation. The candidate remains outside the default build. Do not assume the P table, which was already fitted separately, needs the same change.

## Reversal with the corrected compare scale

In the stationary H model the zero-offset table reduced the worst early reversal peak from 1.644 A to 0.220 A, an 86.6% decrease. The second millisecond improved from zero to 273 of 288 reversals within 20% of the command. The settled score worsened. The correction remains experimental.

| Bias | Early reversal peak mA | First ms within 20% | Second ms within 20% | Settled sample within 20% | Settled cycle mean within 20% |
|---|---|---|---|---|---|
| Earlier | 1,644 | 0 | 0 | 287 | 288 |
| Off | <0.001 | 0 | 0 | 0 | 0 |
| Projected −16 | 134 | 0 | 0 | 249 | 267 |
| Projected −8 | 172 | 1 | 132 | 274 | 286 |
| Projected | 220 | 223 | 273 | 275 | 287 |
| Projected +8 | 291 | 1 | 256 | 278 | 287 |
| Projected +16 | 397 | 0 | 170 | 282 | 287 |

Every denominator is 288. The off case failed to produce the requested response during this short test. The new estimate also reduced the early peak from rest from 834 to 215 mA. The largest settled peak across both command transitions remains 249 mA. The [5,184 injected trials](evidence/projection.csv) and [comparison](evidence/projection-summary.csv) retain the start and return-to-zero cases. The parser initially rejected 24 exact-zero windows because there was no peak index. Index zero is now valid only for an entirely zero window. No sample changed.

This isolates a scaling error in a model, with no measured interaction, no high-speed validation and no change to dead time. The ±8-code trials show sensitivity to small voltage errors. Do not use this result as a reliable force or motion limit.

The [independent component test](rtl/projected_test.cpp) exercised all 65,536 angle words and 99 requests per angle. Maximum error versus the exact overlap calculation was 2.6864 codes. The [H-only Verilator run](evidence/projected.csv) with the generated table reproduced every measured field of all 864 zero-offset trials. These runs used the 06c8a5a RTL and stimuli with the parser fix described above. The standalone test gives no timing credit. See the separate placement below.

## Angles between the original tests

Shift all 48 angles by 3.75 electrical degrees and repeat both [earlier](evidence/mid-original.csv) and [revised](evidence/mid-projected.csv) H correction runs. The [second grid](evidence/mid-summary.csv) confirms a reduction from 1.638 A to 0.211 A on reversal. First-millisecond passes rose from zero to 214 of 288 and second-millisecond passes from zero to 263. Settled sampled passes fell from 268 to 240 and cycle-average passes fell from 278 to 263. Nominal zero-offset scaling alone does not provide uniform accuracy.

The [new table in the paired H timing fixture](evidence/projected-timing.json) passed a separate seed 2 internal check with 16 calibrated segments, 182.18 MHz reported logic frequency and 7.501 and 7.334 ns audited multiplier paths. It retained 27 routing warnings. This uses nominal acquisition and the original gains. The original correction's calibration failure still stands. No external timing, upgraded sensor range or powered test is implied.

## Gain checks using the actual voltage scale

The earlier 63° phase margin and 2.1% overshoot describe an ideal controller tuned to a 1 kHz crossover. They cannot establish the response of the integer gains in the fixture. The [new calculation](response.py) uses the 519-count scale, a signed ±80 A conversion, 39 mΩ winding resistance, 20 kHz updates and three inductances from 12.8 to 19.2 µH. The applied volts per ampere of error are the bus voltage times 519/(900 × 80), multiplied by the proportional code divided by 4096. The integral code divided by 32768 uses the same voltage scale and integrates the current sample.

The discrete winding pole is exp(−R/(L × 20000)). The calculation checks open-loop crossover and the first closed-loop −3 dB crossing separately, then simulates 500 samples of an unclipped unit step. Each gain pair faces six one-extra-sample combinations at 48 and 50.4 V. The screen uses [the existing targets](../REQUIREMENTS.md) of at least 1 kHz bandwidth, at least 45° phase margin and at most 15% overshoot. It also checks that the final error is below one part per million. This is a linear estimate. It omits dead time, voltage correction, saturation, sensor poles and actual sampling delay.

| Proportional code | Integral code | Lowest bandwidth Hz | Lowest margin ° | Highest overshoot % | Cases meeting screen |
|---|---|---|---|---|---|
| 964 | 1000 | 1310 | 64.52 | 3.44 | 6/6 |
| 964 | 1333 | 1501 | 57.30 | 10.71 | 6/6 |
| 1285 | 1000 | 1985 | 57.70 | 8.80 | 6/6 |
| 1285 | 1333, current | 2134 | 52.99 | 15.72 | 5/6 |

The unmodified gain pair crosses the overshoot target at 50.4 V and 12.8 µH. None of the 96 extra-delay cases with two additional periods met all targets. [All 192 results](evidence/response-linear.csv) retain the failed cases. In the separate switched simulation with the projected table, the fastest gains achieved 184 of 192 first-millisecond means at 16 µH but failed every one-delay linear corner. Keep the [4,608 switched observations](evidence/response.csv) and [summary](evidence/response-summary.csv) separate from the linear estimate.

## Comparing the four gain candidates

Repeat the three pairs that passed all six one-delay calculations and the baseline on [the original grid](evidence/gain-grid.csv) and [the shifted grid](evidence/gain-mid.csv). Each score counts 1,152 nonzero requests across both angle sets, both signs, both directions of transition and three inductances. The zero command is a separate check. All baseline fields matched the projected simulations at corresponding angles.

| Integer gains | First ms | Second ms | Settled samples | Settled cycle means |
|---|---|---|---|---|
| 964, 1000 | 741 | 1038 | 1040 | 1097 |
| 964, 1333 | 828 | 1070 | 1058 | 1119 |
| 1285, 1000 | 828 | 1066 | 1033 | 1103 |
| 1285, 1333 | 909 | 1085 | 1055 | 1117 |

[Original](evidence/gain-grid-summary.csv) and [shifted](evidence/gain-mid-summary.csv) scores suggest testing 964, 1333 next for overshoot headroom. It loses 81 first-millisecond passes against the baseline and gains only two settled cycle means. Keep the default unchanged. None of these clocked tests includes a moving motor or demonstrates physical interaction bandwidth.
