# Compare current sensors at the same electrical speed

**The two heavy motors gave nearly the same low-frequency error at 20 electrical turns per second.** On the [earlier setup](CLOSED.md) the simulated M8325s looked better. More magnetic pole pairs moved its error outside the scoring band at a given shaft speed. Don't use that result to relax the sensor requirement.

## The 100 Hz screen can miss a disturbance

These medians use the **actual torque-producing current** in 2,000 consecutive 50 µs intervals. The slow component includes 10 Hz bins through 100 Hz. Total variation uses all the interval averages after subtracting their mean. Within-interval switching ripple still matters for loss and stress. The last column uses the worst rolling millisecond of each case.

| 10 A request | Electrical Hz | Over 10 mA in band / 16 | Slow, mA | Total, mA | Worst ms, mA |
|---|---:|---:|---:|---:|---:|
| H synthetic winding | 20 | 10 | 17.77 | 26.39 | 34.23 |
| M8325s | 20 | 10 | 17.82 | 31.25 | 37.90 |
| M8325s | 100 | 10 | 17.31 | 32.33 | 35.49 |
| M8325s | 120 | 0 | 1.03 | 31.97 | 35.79 |

At 120 Hz the last two measures hardly changed. Whether the mechanism transmits or damps a particular frequency depends on its inertia, elasticity and load. None of these rows measures fingertip force. The 100 Hz band still applies under the [frozen comparison rules](EVALUATION.md).

## The remaining error follows the response of the electronics

A single change points toward a better setup test. On H at 20 Hz, removing static channel errors and using the true scale brought the 17.77 mA median slow component down to **1.00 mA**. Keeping the errors and removing random reading noise gave 17.84 mA. Rotating the voltage within each update with magnitude correction gave 17.78 mA. A quiet-zero correction alone gave 43.38 mA. Removing random noise *and* the static errors left 0.23 mA. The two ideal cases are diagnostic interventions unavailable to deployed software.

The [matched study](../../reve/lab/matched.py) repeats six configurations on 16 paired selection devices (200–215) at 25 °C. It includes 7 electrical rates on P at 1 A and 15 on each heavy winding at 10 A. All 3,552 trials completed. The factory row uses the previous curve, outside reference and renewed quiet reading. The other motion, clock, sensor and feedback assumptions follow [the first test](CLOSED.md). The [frequency table](../../reve/evidence/matched.csv) and [receipt](../../reve/evidence/matched.json) retain the unsuccessful cases. The physical signal related to sensor gain is plausible. [Sensors 24, 1538](https://www.mdpi.com/1424-8220/24/5/1538) investigates current errors from shunts, while [Energies 18, 6298](https://www.mdpi.com/1996-1073/18/23/6298) considers voltage-command diagnostics. Neither establishes the size of the errors in this fixture.

## Change how we collect calibration data

**Collect a variety of orientations and deliberately include many near a phase crossing.** The [comparison plan](CURVE-TEST.md) asks the host to fit a relative correction per channel. At a known zero, each curve must pass through its quiet reading. Adding a large number of nearby examples makes it difficult for two wrong corrections to cancel each other. Retain varied directions. Exciting only one pair at a time makes a shared odd distortion invisible. Absolute scale continues to require independent evidence.

| Setup and [fit](../../reve/controller/shape.py) | Settled settings | Misses / 128 | Largest fraction of error budget |
|---|---:|---:|---:|
| Earlier method | 600 | 66 | 2.558 |
| Earlier method, 25% near zero on one leg | 600 | 17 | 1.239 |
| Earlier method, 50% near zero on one leg | 600 | 1 | 1.034 |
| Penalize curvature, same 24-count spacing, ordinary directions | 600 | 3 | 1.179 |
| Penalize curvature, 16-count spacing, 25% near zero | 1,200 | 0 | 0.376 |

[Search results](../../reve/evidence/fit-search.csv) cover 244 alternatives with equal counts of dynamic samples. The host discourages abrupt changes in slope, includes a small penalty on correction size and reserves every fifth setting to check the sum. It rejects implausible slopes or a held-out sum above 1.5 counts root mean square. The retained setting uses weight 0.8 on second differences. Its 24 KiB table has the same runtime cost as the previous table.

This was a static **selection** exercise on H, eight levels on each of 16 devices. It includes held-angle errors and the first five harmonics of electrical rotation at 20 Hz. No averaged result across these levels substitutes for the [new moving challenge](SHAPE.md). The [search receipt](../../reve/evidence/fit-search.json) pins the rules and winning configuration.
