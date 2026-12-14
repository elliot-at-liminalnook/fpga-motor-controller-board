# The controller needs the supply voltage and the motor's resistance

**Use verified voltage and resistance estimates when tuning the current loop.** With fixed gains the same controller could be too slow on a warm motor or overshoot on a cold one. Calculating two gains for each operating point cleared three proposed response criteria in six detailed stationary cases. A delayed sensor still made the drive overreact. The tests use known inputs. Estimation and safe changes while running remain open.

## Both motors followed small changes faster under load

The [controller replay](../../revc/evidence/response.csv) executes the control logic with both simulated shafts stationary. The [matched-angle receiver](ROTATION.md) supplies current feedback in the comparisons below. Axis A holds about +12 A while B holds about −12 A. A small changing command reveals how quickly the drive responds. Bandwidth is the first frequency where the amplitude falls below 70.7% of the requested change. Phase margin estimates how much more delay the loop can tolerate at the frequency where the returning change equals the original in magnitude. Smaller margin means less room for delay.

| Axis A trial | Fixed bandwidth | Adjusted bandwidth | Adjusted phase margin | Overshoot for a 12 to 16 A step |
|---|---:|---:|---:|---:|
| 25 V | 651 Hz | 1,617 Hz | 69.6° | 1.0% |
| 33.6 V | 1,040 Hz | 1,634 Hz | 70.0° | 1.1% |
| 50.4 V | 2,185 Hz | 1,615 Hz | 70.4° | 2.2% |
| 25 V, 77 mΩ, 19.2 µH | 264 Hz | 1,415 Hz | 67.1° | 2.6% |
| 50.4 V, 8.8 µH | 4,372 Hz | 3,556 Hz | 70.0° | 2.9% |
| 50.4 V, 27 mΩ, 8.8 µH, 5 µs additional delay | 4,453 Hz | 3,796 Hz | 62.5° | 6.0% |
| 33.6 V, 120 µs additional delay | 1,782 Hz | 1,995 Hz | **27.8°** | **57.8%** |

Unless shown, the winding has 39 mΩ and 16 µH. The bridge, current shunt and wire contribute another 8.2 mΩ in the linear comparison. The hot case represents higher resistance. There is no live winding temperature sensor here. The proposed [response criteria](../../REQUIREMENTS.md) are 1 kHz bandwidth, 45° phase margin and 15% overshoot. Excessive gain near the bandwidth limit can make the bandwidth number look better while control gets worse. In the delayed case the response peak reached 2.82 times the request on A and 2.89 times on B. Permission stayed active. The added delay is a fault, outside the proposed normal operating conditions.

## Crossing zero remains slow even with good bandwidth

The [time histories](../../revc/evidence/response-trace.csv) distinguish a change under load from starting or releasing force. At 33.6 V the adjusted axis A reached 90% of a 4 A change above 12 A in 275 µs. Going from zero to 12 A took 1,125 µs to reach 90%. After reversing to −12 A and then releasing, A still averaged about −30 mA over the final millisecond of a 20 ms wait. The nominal feedback arrives, yet the zero-region residual exceeds the proposed 20 mA scale in this interval. This is a transient test. Repeat stationary trim and contact tests separately.

Compare the time both transistors stay off to avoid simultaneous conduction, sensor offset, effective phase voltage and switching frequency before relying on a fast small-signal result. Keep the independent shutdown path. No measured joint force or mechanical response follows from a stationary current experiment.

## Only voltage and resistance together covered the full numerical grid

The [independent linear model](../../revc/frequency.py) uses the exact exponential response of a resistance and inductance to a held voltage. It evaluates feedback over the digital filter weights, then applies the resulting duty at the next boundary. A separate recurrence generates a step response. A direct transform of the resulting impulse verifies the frequency equation in [the unit tests](../../revc/test/test_frequency.py). The model ignores individual switching edges, terminal capacitance, voltage drop during changes of conduction mode, changing speed and magnetic saturation within a step.

[Seven settings](../../revc/evidence/gain-options.csv) each cross 216 conditions. Test 25, 33.6 and 50.4 V with winding estimates of 27, 39, 59 and 77 mΩ. Vary total actual resistance by −10%, 0% or +10%. Independently vary inductance over 8.8, 16 and 19.2 µH and add zero or 5 µs of delay. These are deliberate combinations of uncertainties. The counts describe a grid, with no probability assigned to a point.

- Fixed gains miss at least one criterion in 122 cases. Using voltage and a single 39 mΩ winding estimate misses 51.
- The [tuning formula](../../revc/tune.py) uses a nominal 16 µH and an estimated total resistance. The proportional term corrects the present error. The integral term accumulates error. Their ratio compensates for the exponential current rise. The scale sets how much correction to attempt per cycle. With scale 0.31 the full grid gave at least 1,262 Hz, at least 59.7° and at most 6.65% overshoot. Scale 0.28 left only 92 Hz above the proposed bandwidth. Scale 0.36 approached 15% overshoot.
- The [complete grid](../../revc/evidence/gain-screen.csv) preserves the cases and coefficients. The 0.31 choice leaves room on both criteria in this model. It does not establish a safe gain for every motor. Applying an old resistance estimate to a different cable, ignoring a saturated winding, using the wrong bus voltage or silently shifting the sample time can change that conclusion.

## The independent model caught an ambiguous voltage scale

The [arithmetic source](../../fpga/dual/rtl/foc_core2.v) contains an older half-bus description and a newer centered modulation formula. The actual multiplier uses 519 counts for the normalized phase voltage over 900 counts per half-period. Using 450 produced an error of roughly 15% in the inferred gain. The independent model now calculates the correct conversion. A test checks against the geometric ratio derived from three phases. The frozen implementation was unchanged.

The [input waveform](../../revc/excite.py) includes 39 simultaneous frequencies from 125 to 7,925 Hz. Each term has 0.28 A amplitude before rounding. Two 800-period blocks use the same phases within each motor and different phases between motors. The [score](../../revc/tracking.py) uses actual accepted words. It aligns the result of the controller arithmetic to the preceding calculation, compares it with each physical period mean and records the difference between independent blocks. Divide the complex response from command to reported current by one minus that response to estimate the loop gain. This requires unity feedback, a small perturbation, stable periodic operation, limited coupling to the perpendicular axis and no separate command feedforward. Check the full [frequency table](../../revc/evidence/frequency.csv) where those assumptions are weak. Interpolated crossings apply only at this operating point.

For the non-delayed and 5 µs tests, each repeated response and the analytical prediction agreed within 0.10 in absolute complex gain from 250 to 3,000 Hz. The margin estimates agreed within 3°. These are retrospective reproducibility checks sized around quantization, block variation and the omitted switching waveform. They leave the product criteria unchanged. The 120 µs case on B reached 0.245 repeat difference and 0.158 model difference. Its precise gain is unreliable. Both calculations and both executed axes agree it fails.

[Source and stimulus hashes](../../revc/evidence/response.json) identify four configurations. The original and two receiver variants use the fixed coefficients. The adjusted variant passes trial coefficients directly to each simulated arithmetic core and keeps them constant during one run. No physical inputs were added. A real voltage measurement, resistance identification, allowed rate of change, integrity check, stale-data response and smooth transfer of accumulated error are still needed. The test bypasses transport, commissioning, external power management and thermal equilibrium. No physical operation is authorized.
