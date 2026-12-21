# A motor can help calibrate its own current sensors

**Teach the controller the shape of each channel. Keep a trusted zero and at least one absolute reference.** On a development group of 64 modeled heavy drives at 25 °C, the number passing all 108 static accuracy checks rose from 0 after zeroing alone to 49 after learning from the motor's three currents. Two external reference readings raised that to 59. A different converter model reduced the last number to 53. This is enough to keep the approach in the investigation. It is insufficient for automatic release.

## Use an electrical law without pretending it proves everything

In an isolated three-wire motor, the winding currents add to zero. If the three converters consistently report the wrong sum across many different patterns, we can infer how their readings depend on current. A curve of short straight segments can capture errors that one gain correction misses. The [setup algorithm](../../reve/controller/identify.py) gets only raw readings, a known quiet window, the nominal scale and optionally two measurements on U. The fixture supplies excitation. The algorithm never sees the applied currents or angles.

**There is an unavoidable ambiguity.** If a set of corrected values sums to zero, multiplying every value by 1.10 also sums to zero. Three fixed errors that sum to zero are equally invisible. Swapping U and V preserves the sum. A separate measurement can set scale, while checking phase order and the real zero calls for different evidence. Capacitive currents returning outside the three leads also break the simple law at switching edges.

## The learned correction holds up better than one straight line

Use nine signed current values including zero, at twelve electrical angles each. The heavy example spans zero to ±10 A with 50 mA as the smallest change. The small example spans zero to ±1 A with 5 mA as the smallest change. A miss means an error beyond 20 mA or 2 mA respectively plus 0.5% of reading. Count every refused setup as 108 misses. The challenge uses jagged converter errors on 64 previously unseen devices. Both groups use the [gain-50 shunt option](READOUT.md). The two hardware scales use matched normalized errors, so do not pool them as independent evidence.

| Setup at 25 °C on H | Development misses / 6,912 | Challenge misses / 6,912 | Challenge units passing all 108 | Median per-unit root mean square error on challenge |
|---|---:|---:|---:|---:|
| Known quiet state only | 1,111 | 1,065 | 1 | 31.43 mA |
| One relative gain per channel | 1,214 | 1,349 | 1 | 30.87 mA |
| Relative gains and reference | 1,090 | 1,193 | 1 | 28.20 mA |
| Learn each curve | 97 | 248 | 40 | 20.44 mA |
| Curves and reference | 15 | 70 | 53 | 9.80 mA |

Three linear fits were refused on challenge. Error magnitudes apply only to accepted runs. The curve fits were accepted on all 64. Eleven accepted calibrations still missed at least one point after using the independent reference. **Acceptance is a prediction.** The [static study](../../reve/evidence/calibration.csv) and [challenge](../../reve/evidence/response.csv) give attempts, rejections, sign errors and worst errors separately. The challenge changes converter error shape and lots, retaining the rest of the simulator. It cannot demonstrate performance on a physical population.

## The diagnosis gets weaker as the device warms

Challenge the same 25 °C tables at 60 °C. On H with the reference, only 7 of 64 units passed all 108 checks, with 1,476 misses. Repeating just the quiet measurement at the new temperature reduced misses to 164 and recovered 32 complete units. A fresh zero improved the local offset but left errors in gain and linearity. A robot supporting a load cannot assume that a stationary shaft implies zero current. Retain [the original false-quiet example](../rev-c/ZERO.md).

The small magnetic option failed the initial noise check on all 64 devices in each group. Its assumed full-bandwidth noise is about 32 converter counts per reading. The provisional program refuses more than 12 counts on the 4,096-sample quiet acquisition. This gate is a screening choice. It leaves roughly 0.19 counts of standard error at its boundary if the samples are independent. Filtering or extending that window needs a separate test with the actual correlation and offset stability.

## Some deliberate faults passed the consistency check

| Injection | Relative curve | With phase U reference | Required additional evidence |
|---|---|---|---|
| Swap U and V | Accepted | Refused in this example | Independent phase order and direction |
| Reverse one reading, repeat one unchanged capture, or excite only one direction | Refused | Refused | Confirm acquisition timing and wiring |
| Raise all reported currents by 10% | Accepted | Refused | Current reference with independent gain |
| Same scale error in the reference | Accepted | Accepted | Independent chain and traceability |
| Establish zero with +100, −50, −50 mA flowing | Accepted | Accepted | Independent quiet witness including low residual current |

The [injections](../../reve/evidence/calibration-faults.csv) include a wrong witness claim and a deliberately stale scale. Refusal text guides inspection. No output is a gate authorization. Zeroing requires explicit confirmation of support, no motion, inhibited switching and an independent current witness.

## Reproduce the assumptions and the limits

1. Draw shunt, amplifier, drift and gain variation using [the model](../../reve/lab/relative.py). Include common and channel-specific terms. Use [the catalog](READOUT.md) for ranges and published reference points. Turn white spectral density into an approximate per-reading error using a single 1.1 MHz pole and combine with 0.625 converter counts. The noise model assumes independent samples. Use bounded smooth sums of sines in development. Use a different random curve with vertices every 16 counts, mildly smoothed and normalized to 2.4 counts peak in the [challenge](../../reve/lab/response_check.py). The selected variation distributions and temperature shapes are engineering hypotheses.
2. Average 4,096 quiet readings. Use 600 independently varied settled three-phase patterns up to 20% of the converter half range. Average 512 readings per pattern. A simulated station can supply two reference values near ±14% of half range on U. Assume a shared scale deviation of 0.035% standard deviation and 0.02 counts of additional noise. For the plateau measurements the experiment approximates the mean of a noisy converter. Settling, total heat, actual safe excitation and absolute standard uncertainties remain open.
3. Fit two independent gains with the third constrained by mean slope one. Also test piecewise-linear corrections with knots about 24 counts apart. Penalize offsets away from linearity, insist on monotonic slopes between 0.65 and 1.35, reject excessive correction, and check the sum on every fifth pattern withheld from the fit. An error over three counts root mean square refuses the proposal. These choices limit extrapolation and sensitivity to an underexcited fit. They do not make it a protection channel.
4. Project additional observations onto the independently specified torque direction. Model 150,000 readings per point, corresponding to 100 ms at 1.5 million samples/s. The static current is externally imposed in this test. A moving drive also needs timing, interference, clipping, current ripple, duty changes, contact and feedback checks. Upper current ranges, the 30-repeat signed-change test and real first-assembly success are outside this result.

A complete table of 16-bit corrections for three 12-bit channels occupies 24 KiB. Check processor timing and memory before using it at sample rate. Reproducing the input averages alone takes at least 0.213 s at the assumed rate including the two outside measurements. The time needed for 600 settled current settings could dominate. A user with no fixture needs a pre-characterized path or narrower claims about the result.
