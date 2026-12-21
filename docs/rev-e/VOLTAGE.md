# Checking the current scale again did more than repeating the voltage test

**The station procedure reached all 7,776 simulated targets at 25 °C. Carrying that calibration into the cold and hot tests cost 2,479 failures.** All were slow fluctuations in moving current. Repeating the voltage test alone recovered only 162. Renewing the voltage map and scale together left **one** failure. Temperature changes are part of ordinary use. A cause worth isolating is disagreement in the gains of the three current channels.

## Use all the working levels

The [independent challenge](../../reve/lab/voltage_check.py) uses 18 new devices, IDs 1600–1617, six each from three converter families. Compare [the earlier current-only approach](SHAPE.md) with [the selected voltage and scale test](STIMULUS.md). All methods renew zero at each temperature. The switched model applies the same measurement noise realizations to matched jobs.

| Calibration across 0, 25 and 60 °C | Mean misses | Low-frequency misses | Either / 23,328 | Worst error in any 1 ms |
|---|---:|---:|---:|---:|
| Current only, once | 22 | 5,010 | 5,032 | 380 mA |
| Voltage and scale, once | 0 | 2,479 | 2,479 | 244 mA |
| Renew voltage map only | 0 | 2,317 | 2,317 | 242 mA |
| Renew both | 0 | 1 | 1 | 112 mA |

The one miss occurred on H, unit 1614 with a bit-weight converter. At 0 °C, 20 electrical Hz, angle number 5 and +60 A, the low-frequency result was 10.0126 mA against a 10 mA screen. The delivered mean was 59.9423 A. The rolling 1 ms error reached 79.67 mA and vector ripple reached 475 mA. Keep this marginal failure.

No baseline trial refused or reversed. All four methods encountered limiting in 5,184 P trials each. The simulations use ideal rotor observation, an imposed motion, no contact and a calibrated current reference whose common scale error is fixed over temperature. An actual fixture can drift too. Repeating all checks at operating temperature requires both specialized equipment and a supported stop. The modeled 1.304 s excludes those costs. This research cannot establish field availability.

## Even the new map needs continuous sensing

The additional [1,080 switching tests](../../reve/evidence/voltage-noise.csv) use ±5 mA on P, ±50 mA on H and the catalog M8325s, each at 20 electrical Hz and an application speed. Every comparison below uses the initial test at 25 °C. Each scenario has 216 trials.

| One change at a time | Either miss | Wrong sign |
|---|---:|---:|
| Baseline | 0 | 0 |
| 1 µs output hold | 132 | 18 |
| Common delay 80 ns with opposing 10 ns width errors | 72 | 0 |
| Switching transients | 108 | 0 |
| Sustained sensitivity to the switched voltage | 72 | 0 |

All 18 reversals involved the M8325s at 96 rad/s. A clean quiet calibration cannot certify the operational path. See [transfer hypotheses](READOUT.md), [injection definitions](../../reve/lab/closed.py) and [the actual rotating controller](../../reve/controller/current.h).

## Make the calibration station prove it can transfer

A separate [34-scenario stress comparison](../../reve/evidence/voltage-stress.csv) challenged the setup, no switching, on 24 further H converters. At 25 °C, 218 of 816 procedures refused. Of the 598 that produced a table, **248 missed at least one independent angular test**. These are deliberately chosen disturbances, with no claim about their frequency. A refusal gives no independent result for a map that was never generated.

| Scenario, 24 attempts each | Refused | Accepted with a miss | Interpretation |
|---|---:|---:|---|
| Baseline, or resistors with ±5% scatter | 0 each | 0 each | Absolute branch resistance is unimportant if it stays constant between switch states. |
| All resistances divided by ten | 0 | 24 | Switch resistance now matters more. Reducing the assumed state difference from 1.9 Ω to 0.5 Ω recovered all 24. |
| High branch conductance up by 0.2% | 0 | 24 | The divider reproduces the same [ambiguity](STIMULUS.md) it was meant to catch. |
| Calibration input differs by a 0.1 count wave | 0 | 15 | Characterize the actual pin. A different path on the same converter needs evidence. |
| Synchronous 1,200 Hz interference, one count | 24 | 0 | The sweeps disagreed. |
| +1% reference scale error | 0 | 24 | Each leg agrees with the bad instrument. A +8% error tripped all 24 range checks. |
| Hidden 50 mA during zeroing | 0 | 24 | A false external quiet witness defeats the check. |
| Reversed phase pair in the reference test | 24 | 0 | The test has independent polarity information. |
| One gain moves by +0.1% after setup | 0 | 22 | Differential drift can create a fluctuation at twice the electrical frequency. |
| All gains move by +0.1% after setup | 0 | 0 | No new channel imbalance. The remaining absolute error needs a separate scale budget. |

The static test calculates Gaussian probabilities around each raw code and projects three independent responses into the torque direction. Use the worst angle against the mean-current screen, then separately measure the first five harmonics at 20 electrical Hz. [All cases and refusal reasons](../../reve/evidence/voltage-stress-trials.csv) include leakage, distorted sweeps, input differences, noise, a second pole and changed reference tracking.

## Evidence to retain

[Prerecorded comparison rules](VOLTAGE-TEST.md) · [Setup selection](../../reve/evidence/voltage-search.json) · [Held-out summary](../../reve/evidence/voltage-check.json) · [Temperature](../../reve/evidence/voltage-check.csv) · [Levels](../../reve/evidence/voltage-check-level.csv) · [Families](../../reve/evidence/voltage-check-family.csv) · [All winding trials](../../reve/evidence/voltage-check-trials.csv.gz) · [Readback](../../reve/tests/test_voltage.py).

The family and temperature assignments match throughout each comparison. Every device is simulated. The recorded current is a signed amplitude, separate from mechanical torque or contact force. See [E1](EVALUATION.md) and the [reproduction guide](../../reve/README.md).
