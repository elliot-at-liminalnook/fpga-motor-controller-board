# A short voltage correction helps the drive follow a changing command

**Test a gain of 1 first. Keep 1.5 for the comparison where tracking a ramp matters most.** With 1, the modeled motor reached 90% of a small current change in at most 200 µs, down from 300 µs. Worst overshoot stayed near 3%. With 1.5 the same drives took at most 150 µs and peaked up to 7.14% beyond target. Neither setting solves the error at very low current.

## Correct the command without guessing the next one

[Adding voltage in proportion to current](ANTICIPATION.md) improved the ramp but extended settling on the precision drive to 1.6 ms. The [new experiment](../../revc/shaped.py) adds this voltage to the ordinary proportional and integral controller once per 50 µs update.

```text
extra voltage = gain × (Kp × (request − previous request) + Ki × request)
```

Kp is the immediate voltage change per ampere of error. Ki is the additional voltage per ampere accumulated in one update. The first term briefly increases the voltage when the requested current changes. The second changes the voltage less and persists while holding. The feedback still integrates measured error. The drive uses a four-byte history entry and never differentiates a noisy measurement.

In the unsaturated linear model the correction is the one-period difference of the controller's response to the request. It preserves the feedback stability margin. A [separate calculation](../../revc/test/test_anticipate.py) checks that identity. Real voltage limits break it. The compiled variant freezes its integrator when limited and still saves the new request.

The [1,728 linear comparisons](../../revc/evidence/lead-grid.csv) cover four drives, six correction gains and 72 cases each. Conditions include nominal, hot, cold and 55% inductance, zero or 5 µs additional delay, and ±5% or zero error on each fitted winding parameter. The lowest phase margin was 64.03°. Every gain through 1.5 passed the [frequency and step screens](ANTICIPATION.md). At gain 1.5 predicted overshoot reached 12.58%. Gain 2 failed 185 of 288 cases and reached 23.69%. These screens assume a linear motor and sampled delays.

## Compare the same motors with the compiled code

Each cell with three values gives **original / gain 1 / gain 1.5**. The first column of results averages root mean square error across the five [electrical conditions](TUNED.md) in the moving drive. The remaining columns show worst values over separate abrupt changes, both directions and four rotor positions.

| Drive and typical command | Tracking error, mA | Time to 90%, µs | Overshoot, % | Settle within 5%, µs |
|---|---:|---:|---:|---:|
| Precision P, 2 A | 43.02 / 30.64 / 24.51 | 300 / 150 / 150 | 3.08 / 3.10 / 7.14 | 350 / 200 / 300 |
| Arm, 10 A | 222.60 / 161.86 / 132.08 | 300 / 150 / 150 | 2.20 / 2.09 / 6.15 | 350 / 200 / 250 |
| Heavy H6, six shunt readings, 30 A | 679.46 / 501.03 / 414.69 | 300 / 150 / 150 | 1.56 / 1.56 / 5.01 | 350 / 200 / 250 |
| Heavy H7, seven magnetic readings, 30 A | 699.98 / 521.40 / 434.61 | 300 / 200 / 150 | 2.23 / 2.22 / 3.82 | 400 / 250 / 150 |

In [120 moving trials](../../revc/evidence/lead-motion.csv), gain 1.5 improved tracking in all 20 typical cases and 15 of 20 small-command cases. The average error over the whole 50 mA H6 command changed from 67.45 to 67.46 mA. The improvement primarily concerns changes in current. For the 30 A H6 command, mean error during steady windows changed from 34.46 to 34.47 mA.

All [288 abrupt changes](../../revc/evidence/lead-steps.csv) remained below the 15% screen. This fixture replaces interpolation and supplies a separate authorization to expose the raw response to a step. It uses the same [step sizes and settling window](ANTICIPATION.md) and [captures both changes](../../revc/evidence/lead-traces.csv). All baseline scores checked by the script matched the prior study.

## Peak commands still need independent protection

The [168 higher-current cases](../../revc/evidence/lead-limits.csv) use a 71° starting angle and both signs of one quarter of each job's speed. They include calibrated nominal, hot and lower-inductance motors, then nominal calibration retained across heat, low inductance, a 20% supply drop and cold. The controller tracks all 56 ramps better at gain 1.5. None triggered the simulated veto. The table gives the mean tracking error across 14 jobs per drive and the highest individual phase current found during switching.

| Drive | Command, A | Tracking error, A, original / 1 / 1.5 | Highest phase current, A, original / 1 / 1.5 |
|---|---:|---:|---:|
| P | 5 | 0.101 / 0.070 / 0.055 | 5.007 / 5.010 / 5.020 |
| Arm | 30 | 0.608 / 0.423 / 0.332 | 30.078 / 30.079 / 30.079 |
| H6 | 60 | 1.261 / 0.894 / 0.715 | 61.552 / 61.547 / 61.629 |
| H7 | 60 | 1.302 / 0.935 / 0.755 | 61.526 / 61.526 / 61.542 |

A 60 A command does not bound transistor current. The H6 case with the highest phase current uses the calibrated low-inductance motor moving backwards. The maximum magnitude of its frame-mean torque-producing current was 60.13 A. Heat, winding saturation, supply rejection and the independent hardware cutoff still need separate tests.

In the [36 pulse fault cases](../../revc/evidence/lead-faults.csv), all 24 wide or missing first pulses led to shutdown in the next frame. All 12 changes to the third pulse escaped the [first-pulse check](EDGE-COVERAGE.md). Keep the [separate repeated-pulse check](REPEAT.md) in contention. Its logic is outside these drives.

The tightest computed schedule retained 166 clocks at 168 MHz after allowing 64 clocks for other traffic. The compiled drive uses emulated Arm instructions, a switched plant, imposed speed, modeled acquisition and independent command checks. Real execution timing, restart state, rail clipping, rapid variations in inductance, position response and force remain open. Reproduce with `python3 -B -m revc.shaped` and `python3 -B -m revc.lead_limits`. Both the [motion and step builds](../../revc/evidence/lead.json) and the [peak runs](../../revc/evidence/lead-limits.json) record input hashes.
