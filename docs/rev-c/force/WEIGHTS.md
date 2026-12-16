# A tiny change can be real while the absolute pressure is wrong

**Calibrate at multiple loads in both directions. Keep track of the previous squeeze. Only reset zero on independent evidence that the finger is unloaded.** On the virtual weighing stand, all 64 warm examples of a $6 beam with an ideal 2:1 force divider distinguished each small change at 4 N. After a conventional two-point calibration, only 13 stayed within 0.25 gram-force (gf) of every applied load. Fitting load history and measuring zero again before the test brought that count to 64. These are simulated cases with repeatable strain curves. They exclude divider error, variable contact position and unpredictable changes in the beam.

## Test the scale without the controller

I disconnected the motor and finger. The [stand](../../../revc/force/stand.py) applied prescribed loads to the simulated bridge. The [calibration](../../../revc/force/weights.py) used the weight labels and the voltages available after conversion. The [independent test](../../../revc/force/calibration.py) scored against actual applied force. It used different loads, timings, noise and temperature. The controller never saw the true force, material state or true temperature.

- First apply zero and 75% of range at the reference temperature. Subsequent calibration uses 16 plateaus from 0 to 83% of range at each of three temperatures, 0, −6 and +10 K relative to that reference. Include a common ±35 parts per million reference error plus up to ±0.007 gf separately on each nonzero load. Each interval includes 70 ms for loading and 30 ms to settle. Use up to five separate 40 ms averages per interval. The temperature stations start with no previous load. A real fixture needs equilibration and independent reference calibration.
- Test at zero, 1 gf, 1.25 gf, 1 gf, 0.05 N, the chosen heavy grip, an additional 1 gf, the heavy grip again, 0.12 N, 1 gf, 1.25 gf, 1 gf and zero. The first heavy plateau lasts 500 ms. The other 12 last 200 ms each. Score the last 45 ms of each. Require the mean to be within ±0.25 gf everywhere. Separately require both changes in each group to be within 25% of the requested increment.
- For each of 64 synthetic units per sensor use the same converter errors, calibration, mounting shift and thermal history across estimators. In the warm case start 2–9 K above the first calibration temperature. Add a transient approaching up to ±1 K with a 1.4 s time constant. Include a temperature difference of up to ±0.25 K between strain gauge and thermometer, a 350 ms lag, readings every 125 ms and ±0.1 K sensor bias. Allow a shift of up to 20% of the published repeatability scale in zero and full-load gain separately. The gradient challenge uses 60%, ±1.5 K gradient, up to ±3 K change and an 800 ms lag. The stable control case keeps the original mounting and temperature.
- A fresh zero uses the last 100 ms of a **separate, unloaded** 120 ms reading at the starting temperature. A hidden 0.40 gf during this operation makes a true 1 gf look like 0.60 gf even with noiseless, linear electronics. No filter can infer whether an unknown static bias comes from pressure or zero.

## Direction matters more than a higher-order curve

For the 7.65 N beam with ideal 2:1 reduction, the effective span is 15.30 N. Each entry gives passes out of 64 and the 95th percentile of the largest absolute error over all 13 plateaus. Every variant passed the separate step test at both loads.

| Estimator in warm case | 4 N passes | 4 N error | 10.5 N passes | 10.5 N error |
|---|---:|---:|---:|---:|
| Zero and span | 13 | 0.860 gf | 5 | 0.861 gf |
| Same with fresh zero | 34 | 0.453 gf | 23 | 0.544 gf |
| Cubic curve at one temperature | 21 | 0.813 gf | 12 | 0.956 gf |
| Temperature and curve | 39 | 0.432 gf | 37 | 0.431 gf |
| Same with fresh zero | 45 | 0.361 gf | 40 | 0.451 gf |
| Also remember reversal direction | 63 | 0.188 gf | 62 | 0.244 gf |
| Also remember time under load | 64 | 0.182 gf | 63 | 0.192 gf |
| Full fit and fresh zero | 64 | 0.063 gf | 64 | 0.147 gf |

The [plant](../../../revc/force/bench/strain.hpp) adds a curved response, two direction-dependent errors and two time-dependent errors to the mechanical load. A bounded sliding state and a gradual branch change model reversals. The two creep terms can have opposite signs. Loading time constants span 15–450 ms and 0.65–11.05 s. Recovery takes 0.45 to 2.25 times as long. Their amplitudes use 2–15% and 8–65% of the stated hour-scale drift as sensitivity cases. The [NIST results](SOURCES.md#force-calibration-after-reversing-a-load) support distinct time histories. They cannot establish these fast magnitudes or time constants.

The converter uses 5 V excitation, 0.37 µV nominal input noise, a 7,200 sample/s filter and a sinusoidal nonlinearity of up to 2 parts per million of its input span. The published maximum is 10. The simulated zero, gain and temperature terms include separate converter errors. The [estimator](../../../revc/force/weights.py) works from the delivered, noisy voltage and temperature. It fits 15 coefficients by regularized least squares. Four bounded reversal states and four moving averages from 25 ms to 5 s approximate the unknown memory. It knows neither actual time constant. The experiment deliberately favours repeatable, smooth error. The fit may learn the calibration fixture or miss other hysteresis shapes. A temperature fit also needs a local sensor and time to equilibrate, which may dominate the $6 component cost.

## Waiting for a valid sample changes the result

An early simulator version subtracted the full calibration offset from partially filled converter filters. An unloaded compact sensor indicated 33 gf on fixture 2, seed 2071841. This false excursion could also leave the controller remembering a previous squeeze. The [converter data sheet, Table 6](https://www.ti.com/lit/ds/symlink/ads1235.pdf#page=33) gives 564 µs to the first settled result at 7,200 readings/s, first-order final filter, chopping off and 50 µs start delay. For these installed tests the first conversion arrives after another 20 µs of modeled transport, so the first usable control frame begins at 600 µs.

I repeated every stand case after this correction. The 4 N warm beam count changed from 12 to 13 for two-point calibration. It stayed at 64 with the full fit and fresh zero. For the compact 20 N model the full fit improved from 37 to 46. Its 95th percentile worst error dropped from 0.873 to 0.286 gf. Earlier nominal zero-offset comparisons retain their original continuous-filter start. The new timing represents an already powered converter with stable excitation. Supply sequencing, self-calibration and firmware handling of invalid data need separate tests.

## Small size can cost more precision than the electronics

The full fit and fresh zero give these **combined** counts. The 95th percentile refers to the worst absolute mean error at 4 N. Only axial sensor signals change. Installed mechanics remain open.

| Sensing scenario | Range | Warm 4 N | Warm 10.5 N | Gradient 4 N | Warm 4 N error |
|---|---:|---:|---:|---:|---:|
| 3132_0 | 7.65 N | 64 | Overload | 64 | 0.055 gf |
| 3132_0 through ideal divider | 15.30 N | 64 | 64 | 64 | 0.063 gf |
| 3133_0 | 49.03 N | 52 | 52 | 33 | 0.188 gf |
| FRC4125_0, 130 mm bench reference | 29.42 N | 64 | 64 | 64 | 0.046 gf |
| IFFSMLC, representative tension data | 20 N | 64 | 64 | 64 | 0.042 gf |
| LCS30N020, approximately 3 g | 20 N | 46 | 37 | 18 | 0.286 gf |

The 20 N scenarios assume a 600 parts per million creep scale. The tension example assumes ±5% initial gain uncertainty. The 130 mm reference assumes 0.09 gf/K at zero and span. [Source notes](SOURCES.md#force-calibration-after-reversing-a-load) distinguish ratings, missing values and extrapolations. Counts are sensitivity studies, with no inference about the fraction of purchased sensors that would pass.

## Repeat the pressure cycle with the motor running in simulation

The [same 24 stationary fingers](../../../revc/force/evidence/trim_installed.csv) used each measurement path on three centred fixtures of 2, 10 and 30 N/mm. The [paired trials](ADJUSTMENT.md) require each quarter-gram change before and after gripping, a 1 gf change during the grip and the corresponding releases. A separate replay omits each change. The stricter force count also requires every sample of the final 45 ms of each plateau within 0.25 gf, valid contact and instruments, bounded peaks and final release.

| Measurement path | 4 N adjustments | 4 N force | 10.5 N adjustments | 10.5 N force | 10.5 N also within 8 mm |
|---|---:|---:|---:|---:|---:|
| Earlier calibrated signal | 24 | 24 | 24 | 24 | 16 |
| 3132_0 direct, full fit | 24 | 24 | Overload | Overload | Overload |
| 3132_0 through ideal divider, zero and span | 23 | 4 | 22 | 5 | 4 |
| Same, fresh zero | 24 | 5 | 23 | 5 | 3 |
| Same, temperature and fresh zero | 24 | 15 | 23 | 10 | 6 |
| Same, full fit and fresh zero | 24 | 24 | 24 | 24 | 16 |
| 3133_0, full fit and fresh zero | 17 | 14 | 16 | 13 | 10 |
| FRC4125_0 or IFFSMLC, each with full fit and fresh zero | 24 | 24 | 24 | 24 | 16 |
| LCS30N020, full fit and fresh zero | 19 | 12 | 19 | 9 | 7 |

All 4 N force passes also fit within 8 mm. The actual inner controller runs as native C. The estimator and outer force loop run in simulation code. No independent shutdown or implemented device timing is inferred. This comparison keeps the earlier rigid mounting and masses fixed, including for the virtual divider. It isolates the value of the signal. Mounting, beam compliance, shear, assembly variation, drift under repeated grasping and motion of the hand can change the ranking.

[All conditions and failed seeds](../../../revc/force/evidence/calibration.csv) · [Independent feature and creep checks](../../../revc/force/tests/test_stand.py) · [Rerun](../../../revc/force/README.md)
