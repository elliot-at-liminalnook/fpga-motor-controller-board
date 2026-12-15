# Magnetic feedback is less sensitive to sampling time on the heavy drive

**Keep a magnetic primary with seven spread readings in the comparison.** It met the proposed mean limit in all 56 new calibrated motion trials across two sensor models. These tests do not establish accuracy while holding a load. A second sensor, a quiet reference, drift control and a separate trip remain necessary. The [light joint](NOISE.md) has a different noise budget.

## Two plots of the same part call for different timing

The [TI TMCS1133 data sheet, p. 11](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=11) shows sinusoidal response and steps of current. Reading Figures 6-7 and 6-8 at 60 kHz gives a phase lag of 4.14° or 192 ns. Figures 6-11 and 6-12 give delays of 108.5 and 92.3 ns between the current and voltage reaching 90% of their final changes. These are different observables. To compare them the [readback](../../revc/hall_response.py) drives a fitted model with the plotted current and checks the predicted voltage on both edges.

| Model | Equivalent delay at 60 kHz | Root mean square phase error across frequencies | Predicted 90% rise delay | Root mean square error over first 500 ns, rising |
|---|---:|---:|---:|---:|
| Fit to sinusoidal response | 189 ns | 0.70° | 310 ns | 22.2% of step |
| Fit to both steps | 80 ns | 13.56° | 124 ns | 6.7% |
| Single pole at 1.1 MHz | 145 ns | 9.24° | 299 ns | 14.3% |
| Earlier 500 ns response assumption | 494 ns | 9.69° | Did not reach 90% in plot window | 44.0% |

The plotted behavior cannot be represented accurately in both domains by these low-order models. A missing test condition, different signal amplitude, nonlinear response or unmodeled poles could matter. The discrepancy does not establish a component defect. Test both models and seek a response measured with the intended switching signal.

The [fit comparisons](../../revc/evidence/hall-response.csv) use two cascaded filter poles in each fitted model. The sinusoidal model adds a roughly 2.5% increase in gain above a fitted 1.13 kHz transition. Fit 240 logarithmically spaced points from 20 Hz to 2.2 MHz with a relative weight of one degree per 0.1 dB. The [selected frequency points](../../revc/evidence/hall-frequencies.csv) come from vector coordinates relative to the plot borders. The step fit uses the input current interpolated on a 1 ns grid, normalized to each edge's settled values. A unit-ramp check caught a 1 ns indexing error in the initial convolution. The corrected six-reading fast case missed a zero demand at 47.74 rad/s by producing −24.15 mA. All results below include the correction.

## Changing the sensor changes the preferred schedule

The [combined motor test](JOINED.md) now uses three TMCS1133A1AQDVGR magnetic channels as the main measurement. Two INA241A3IDGKR channels across separate 0.5 mΩ shunts check U and V. A third equal shunt keeps the phase paths symmetric in the model. Each path includes 0.7 mΩ magnetic conductor resistance, 0.5 mΩ shunt and 1 mΩ wire. The 5 V outputs map through nominal 0.66 dividers to 3.3 V converters. Each digit represents 48.83 mA. The precision of a mean also depends on noise and the number of independent observations.

The [400 cases](../../revc/evidence/magnetic.csv) run compiled encoder and current calculations with the 48 V, 16 µH motor. Each timing sees two response models, five speeds and four commands at a 38° starting angle. Each cell below counts misses of 20 trials. The limit remains 20 mA plus 0.5% of command. A late update also counts as a miss.

| Groups at 60 kHz | Sinusoidal fit | Step fit | Worst spare clocks | What changed |
|---|---:|---:|---:|---|
| 6, five converter clocks after the extremum | 13 | 1 | 1,105 | Favors fast sensor response |
| 6, ten clocks after the extremum | 0 | 13 | 1,085 | Favors slower response |
| 7, window advanced 10 µs | 0 | 0 | 553 | Seven distinct switching phases |
| 14, advanced 12 µs | 4 | 6 | 281 | More conversions still sample a repeating pattern |
| 20, advanced 12 µs | 20 | 20 | −58 | Current estimate improved, calculation ran late |
| 20, advanced 14.5 µs | 0 | 0 | 362 | Same phases, one group earlier |

The [timing results](../../revc/evidence/magnetic-screen.csv) assume the converter readings are already arranged for the processor. The [buffer comparison](BANKS.md) now tests separate converter streams. Hardware transfer, application scheduling and physical timing remain open. The 20-group option delivers 4 MB/s of 16-bit data per axis versus 1.4 MB/s with seven.

## Motion alone does not settle the question

The [536 further trials](../../revc/evidence/magnetic-test.csv) challenge the two leading schedules. The full calibrated set uses seven positions and speeds through 47.74 rad/s in each sensor model. Seven groups met all 56 means. The worst small-command error was 18.53 mA. Twenty groups missed one at high speed by 0.88 mA. The [12 integration checks](../../revc/evidence/magnetic-refinement.csv) preserve the grades at 12 rad/s with mean changes up to 2.65 mA. Treat near-threshold results as unresolved.

- **A disturbed magnetic sensor can still reverse a command.** A signed 10 mV disturbance at each edge with a 250 ns decay left one miss among 64 trials. A −100 mV disturbance with 500 ns decay produced 30 misses including six reversed means. These are hypothetical disturbances. The [published common-mode test](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf#page=17) cannot bound the error in this installation.
- **Inductance still matters in the backup.** With 0.5 nH and a filter 20% low, there were no stops. With 2.9 nH uncompensated, 26 of 64 tests stopped. The [shunt timing model](EXTREMA.md) explains the sensitivity. An inaccurate backup can disable an otherwise functioning joint.
- **The common failure persists.** Halving or inverting only the primary stopped all eight affected drives on the first fault frame. Halving both signals gave 59.98–60.01 A for 30 A requested in all four cases. Preserving the analog cutoff alone cannot detect every scale error.

The modeled noise uses 130 µA/√Hz integrated through both poles and independent converter noise of 0.5 counts root mean square. Its high-frequency gain includes the entire fitted increase as a conservative estimate. Offset and gain error are explicit trials. The [summary](../../revc/evidence/magnetic-groups.csv) separates calibrated, heated, initial, interference and inductance cases. The data sheet does not guarantee these simulated distributions. A separate channel may share a sensor, supply or clock failure, so the model gives no independent protection credit.

Run `python3 -B -m revc.hall_response --local`, `python3 -B -m revc.magnetic` and `python3 -B -m revc.magnetic_test` in sequence. The [TI source record](datasheet-log.md#the-voltage-taps-and-the-dynamic-current-response-require-separate-evidence) and manifests for [the plots](../../revc/evidence/hall-response.json), [timing](../../revc/evidence/magnetic.json) and [challenge](../../revc/evidence/magnetic-test.json) identify all inputs. An absent PDF skips fresh extraction in the default suite. A run using saved coefficients validates the simulation against those coefficients only.
