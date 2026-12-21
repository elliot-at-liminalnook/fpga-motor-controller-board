# A few degrees between shunts can matter at high torque

**For precision builds, check each shunt's temperature or guarantee a small enough gain difference by construction.** A shunt is a small resistor used to measure current. In one simulated 60 A case, 3.5 °C of additional heating on one shunt was enough to fail the slow-variation test. Matching two temperature points helped under uniform heating. Using all three current channels as an automatic correction created new errors when they picked up the same disturbance.

## Current balance can diagnose drift and also invent it

In a three-wire motor, the currents should add to zero. If the reading on one channel increases 0.1%, the sum will have a small alternating error. A 100 ms record at 20 electrical Hz has two complete rotations. The [fitter](../../reve/controller/trim.py) uses sufficiently varied, simultaneous, corrected phase currents from [the controller in operation](../../reve/lab/phase_probe.cpp) to estimate relative gain. It compares two halves for consistency and constrains the overall scale. The recorded data contains no true currents or imposed rotor position. A standstill with unchanging currents cannot support this fit.

In the [preregistered subset](TRIM-TEST.md), all 324 training records passed the checks. The six methods covered the same 18 new devices, two motors, three starting angles, nine levels, rest and movement at 0, 42 and 60 °C. The placement of the 42 °C points between the station temperatures is important. Each evaluation uses new noise.

| Additional information after the initial fit | Slow variation misses / 5,832 | Affected devices / 18 |
|---|---:|---:|
| None beyond a fresh zero | 724 | 18 |
| Current balance in a recording at +1 A or +10 A | 87 | 7 |
| Balance at −2.5 A or −30 A | 24 | 4 |
| Same larger recording with correlated pickup | 1,324 | 18 |
| Interpolate separate 0 and 60 °C station fits | 0 | 0 |
| Repeat the full station procedure | 0 | 0 |

Every method met the mean-current criterion on this subset. Each used a new quiet zero. All remaining 24 clean high-signal misses were on P at ±0.5 A and 60 °C. The interpolation is favored by the model's linear temperature laws. Two of the three tested temperatures were the actual calibration points. Treat only 42 °C as a test of interpolation. See [all temperatures](../../reve/evidence/trim-summary.csv) and [working levels](../../reve/evidence/trim-levels.csv).

**The corrupted example needs no random noise.** Add 0.001 times channel U to every measured channel. The usual two-axis projection rejects that common signal exactly. The three-phase sum instead acquires an error proportional to U. The unique zero-sum gain correction on ideal sensors becomes −0.2% on U and +0.1% on V and W. Its residual is zero, even though the sensors were originally perfect. The [test](../../reve/tests/test_trim.py) checks that identity. Preserve a diagnostic flag and require independent confirmation before changing the map.

## The small ripple budget makes local heating a sensing problem

If U alone changes gain by \(g\), projecting its error back to the torque axis gives \((2/3)g I\cos^2\theta\) for a balanced ideal current of amplitude \(I\). At a constant speed, half this cosine-squared scale is a bias and the other half oscillates at twice electrical frequency. Its root mean square ripple is

\[
  |g|I/(3\sqrt{2}).
\]

At 60 A and 20 electrical Hz, the 10 mA budget permits 707 parts per million **if there is no other error**. At the [candidate shunt](https://bourns.com/docs/product-datasheets/css4j-4026.pdf) limit of 100 parts per million per degree this is 7.07 °C. P at 5 A allows 849 parts per million or 11.31 °C at 75 parts per million per degree. The [independent regression](../../reve/tests/test_thermal_trim.py) calculates the ripple directly at 719 angles. These are analytical sensitivity values, separate from actual shunt temperature and physical ratings.

## Measure how far the temperature reading can lag

A second [switching study](../../reve/lab/thermal_trim.py) uses 12 new devices on each motor, the two station endpoints, 42 °C board temperature, 20 electrical Hz and both signs of full current. Add a known hot spot on U **in the plant only**. The thermal fit sees the board sensor alone, or three neighboring readings with independent ±2 °C errors. A lagging model reports half the true rise plus those same errors. Each cell counts failures among 72 trials.

| Extra U heating | P, board | P, nearby | P, lagging | H, board | H, nearby | H, lagging |
|---:|---:|---:|---:|---:|---:|---:|
| 0 °C | 0 | 0 | 0 | 0 | 0 | 0 |
| 3.5 °C | 0 | 0 | 0 | 7 | 0 | 6 |
| 7 °C | 7 | 0 | 1 | 46 | 0 | 12 |
| 11 °C | 43 | 0 | 12 | 72 | 0 | 30 |
| 15 °C | 69 | 0 | 13 | 72 | 5 | 54 |

We impose shunt temperature coefficients of +1, −0.7 and zero times each part's magnitude limit. Add converter and amplifier gain drift within ±26 parts per million per degree. A separate shunt and converter would respond differently. [The fitted method](../../reve/controller/thermal.py) attributes the entire measured gain slope to the nearby sensor, leaving converter nonlinearity with the board. This deliberate approximation costs accuracy when those temperatures separate. The ±2 °C cases also increase H's worst result at zero extra heating from 8.76 to 9.86 mA. This is a counterexample to blindly adding more sensors.

The model changes gain at an imposed temperature. It omits any change in circuit resistance or heat flow caused by the microscopic shift of shunt resistance. It does not establish how hot a shunt will get. At 60 A a stationary 0.5 mΩ shunt alone dissipates 1.8 W. Determine the temperature of the resistive element relative to a practical sensor under that prior load and after motion resumes. Compare faster thermal models, a lower-coefficient part, local probes and a narrower precision range on cost and drift. A sensor cannot authorize a larger current.

[Drift comparison](../../reve/evidence/trim.json) · [Proposed changes](../../reve/evidence/trim-fit.csv) · [Recorded outcomes](../../reve/evidence/trim-trials.csv.gz) · [Hot spot results](../../reve/evidence/thermal-trim.csv) · [Thermal trial data](../../reve/evidence/thermal-trim-trials.csv) · [Reproduce](../../reve/README.md)
