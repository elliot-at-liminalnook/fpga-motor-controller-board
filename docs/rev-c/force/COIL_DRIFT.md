# A drifting voltage reading can imitate a moving finger

**Keep an independent limit on force and travel.** Motion inferred from voltage can reveal [two failing sensors](COIL_MOTION.md), but small electrical errors can look like missing motion. Subtracting a slow trend recovered most normal operation in this study. It could also miss an actual slow failure.

At an effective motor constant of 2.3 volt-seconds per metre, 1 mV of unaccounted voltage looks like 0.435 mm/s. Over 7 ms it adds 3.04 µm of apparent travel. Our monitor stops on an increase greater than 4.7625 µm. This explains the sensitivity to a fraction of a millivolt.

## The estimate must use old samples

We estimated the rate of change of the discrepancy between the coil and the position scale. We left out the most recent 10 ms, then compared two 12.8 ms averages centred 32 ms apart. We integrated this rate, limited to ±0.8 mm/s, and subtracted the result before the original 7 ms test. The first correction uses earlier motion recorded before contact. A live implementation needs time and memory for that history.

A [separate calculation](../../../revc/force/coil_drift.py) used QR decomposition, which solves a fitted equation without forming the products of columns used by the live C++ monitor. It reproduced the original warning times on usable records. The table varies the reading error in millivolts per second through the entire motion. Negative drift makes actual compression easier to miss. Positive drift increases unwanted stops.

| Added drift | Unwanted stops, fixed estimate / 186 | With correction / 186 | Correctly timed warnings on the five original combined faults |
|---|---:|---:|---:|
| −5 mV/s | 0 | 0 | 3, with two others 6.60 and 0.30 ms late |
| −2 mV/s | 0 | 0 | 5 |
| Zero | 0 | 1 | 5 |
| +2 mV/s | 144 | 1 | 5 |
| +5 mV/s | 186 | 118 | 1, with four stops before injection |

These are [2,065 rechecks](../../../revc/force/evidence/coil_drift.csv) of 413 previous recordings. The 186 prior successes include repeated equipment and motion. We counted only warnings before any prior stop. On a compromised recording a correctly timed warning must come after injection begins and before the first breach of the force ceiling.

Slow disappearances still matter. In [160 idealized count sequences](../../../revc/force/evidence/coil_slow.csv), losing travel at 0.10, 0.20 or 0.35 mm/s escaped both checks for all 16 starting phases, even with over 20 µm eventually missing. Every tested rate from 0.50 through 1.50 mm/s tripped both rules. At 0.35 mm/s the scale can lose just 2.45 µm in 7 ms on average. Making the drift estimate perfect cannot fix a short comparison window.

## A floating drive needs two valid readings

We used the [TI ADS8685 specifications](SOURCES.md#measuring-coil-voltage-needs-a-separate-error-budget) to test the measurement assumptions. One ground-referenced input cannot generally measure directly across a floating coil. For that case we gave two channels 2.5 V plus and minus half the drive voltage. Both sample at the same instant. A real switching waveform, channel skew or changing common voltage could be worse.

We approximated the 15 kHz filter with two identical continuous poles, each with a 6.83 µs time constant. The phase at 10 kHz is about −46°. We integrated the response to the held terminal voltage up to 47 µs into each 50 µs drive interval. An [independent state equation](../../../revc/force/tests/test_terminal_sample.py) checked that filter at three frequencies and three sample times. The calculation uses 0.3125 mV per count. The noise estimate starts from the published 90.5 dB signal-to-noise ratio with the quantization contribution removed. The simulated gain error is ±0.025%, the offset ±1 mV, the drift 3 parts per million of span per kelvin and the smooth code error normally half a count. This is one constructed error pattern, with opposing signs across channels.

For the same trajectory, we estimated the extra voltage a warmer winding would require. The D63 winding's modelled copper heat capacity was 1.13 joules per kelvin. Using 5.51 Ω and a resistance rise of 0.393% per kelvin gave up to 0.112 K of warming without heat removal and up to 0.426 mV of extra voltage. Only the perturbation calculation sees actual current and dissipated heat. The observer sees voltage and current readings. The drive still follows the original trajectory.

| Voltage scenario | Unwanted stops / 186, fixed → corrected | Timely warnings / 9, fixed → corrected |
|---|---:|---:|
| Single input, no warming | 0 → 1 | 9 → 9 |
| Single, warming at 1 K/s plus copper | 2 → 2 | 9 → 9 |
| Two simultaneous channels, same warming | **17 → 0** | **6 → 9** |
| Two, +5 K/s and 1.2 counts of nonlinearity | 72 → 10 | 3 → 8 |
| Two, reversed temperature and code errors | 70 → 15 | 3 → 7 |
| Two, current reading drifts +0.3 mA/s | 0 → 0 | 6 → 8 |
| Two, current reading drifts −0.3 mA/s | 121 → 7 | 5 → 9 |
| Two, add 10 mΩ/s lead resistance after 380 ms | 68 → 0 | 7 → 9 |

The nine faults are the five coordinated count losses and four related errors that the first voltage screen could identify. They use only five arm variants. With both terminals measured, the smallest corrected lead was **0.40 ms**, before allowing for opening the power path and residual motion. With +5 K/s the same arm was 0.10 ms late. Measuring earlier at 23 µs, digitally reversing the nominal filter, changing the filter to 12 kHz and adding one frame of delay in separate single-input comparisons left both counts unchanged. The dominant issue here is drift and channel disagreement.

[All 2,340 replays](../../../revc/force/evidence/terminal_sample.csv) · [Model and assumptions](../../../revc/force/terminal_sample.py) · [Try the voltage scenarios](index.html#twoFaults)

## The moving arm confirms a benefit and a missed limit

The [26 closed loops](../../../revc/force/evidence/trend.csv) used the original 0.5 mV converter model with controlled error ramps. This is a separate test from the two-terminal replay above. Every decision from the [running C++ trend](../../../revc/force/motion_trend.hpp) was checked independently against the recorded inputs.

For arms 0, 24 and 33, the corrected check completed all six healthy visits at ±2 mV/s. All six combined failures stopped 5.20–6.00 ms after injection. The largest peak through withdrawal was 0.03619 gf. On arm 0, without the correction, +2 mV/s stopped both visits before contact. At −2 mV/s the uncorrected arm reached 0.04201 gf and spent 5.05 ms above the ceiling on the compromised visit.

The improvement has a boundary. On arm 0, +5 mV/s still caused a stop 72.95 ms before injection. At −5 mV/s the corrected check stopped 13.45 ms after injection. Contact reached **0.04346 gf**, with 7.00 ms of affected frames above the 0.0375 gf ceiling. Keep the case as a failed containment test.

Without added voltage drift, spreading the combined defect across 90 or 130 ms still gave six stops, 10.65–18.70 ms after onset. This fault removes counts as the force changes. Its rate can rise quickly even during a long fade. The constant-rate counterexamples above remain open.

The key next measurement is time-aligned terminal voltage, current and travel over the actual loading motion, including the response after interruption. Quantify temperature, gain, channel timing and the worst delay from veto to unloading. No result here proves independent physical protection.

[Source and stimuli](../../../revc/force/trend_trial.py) · [Regression tests](../../../revc/force/tests/test_trend.py) · [Owner report](FINDINGS.md)
