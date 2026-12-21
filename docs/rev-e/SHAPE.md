# Rechecking zero matters as much as learning a better curve

**Keep the revised setup method for further tests. Never reuse an old zero blindly.** With a separately confirmed quiet reading, the [selected procedure](MATCHED.md) cut missed trials from 960 to 40 in the same 11,880 simulations. Saving the whole room-temperature correction and reusing it without another quiet check missed 1,658. A false claim of zero current can survive every consistency check. Keep independent verification of a supported, motionless and electrically quiet state.

| Procedure | Mean misses | 100 Hz misses | Missed either / 11,880 | Device and converter combinations with a miss / 72 |
|---|---:|---:|---:|---:|
| Prior curve at 25 °C, renewed zero | 0 | 960 | 960 | 48 |
| New curve and zero both frozen at 25 °C | 156 | 1,502 | 1,658 | 59 |
| New curve at 25 °C, renewed zero | 0 | 40 | 40 | 7 |
| Relearn entire curve at the test temperature, renew zero | 0 | 16 | 16 | 1 |

No admission was refused. There were no wrong signs in the 100 ms means. A renewed zero **also** differed from the original quiet capture at 25 °C because of noise. A complete re-fit at 25 °C reuses the same setup as the previous row. The 72 combinations are paired perturbations on 24 devices. Repeated conditions are correlated. These fractions cannot predict the number of working real boards.

## Look at the loaded winding over more than one timescale

The revised method helped slow variation more than total variation. Medians below use the same 72 realizations at 20 electrical Hz and 25 °C, with a renewed zero for both methods. Each cell gives earlier → revised, in mA of **physical torque-producing current**. Total includes every 50 µs average. Worst millisecond is the largest absolute error of 20 consecutive averages within the scored 100 ms.

| Positive request | Slow variation | Total variation | Worst millisecond |
|---|---:|---:|---:|
| Small P at 1 A | 0.974 → 0.282 | 1.168 → 0.632 | 2.412 → 1.342 |
| Heavy H at 10 A | 9.77 → 2.85 | 21.73 → 18.89 | 27.06 → 15.83 |
| M8325s at 10 A | 9.80 → 2.80 | 28.07 → 26.48 | 28.04 → 17.96 |

All 40 remaining failures with a renewed zero occurred at ±1 or ±10 A. Of these, 26 came from [successive approximation](SAR.md). The others were warm smooth or irregular cases. Repeating the complete calibration at each temperature left 16 misses, all on converter 638 with the bit-weight model. Studying these failures can inform a new design. It must then face new devices.

## Deliberate switching disturbances beat the correction

Every stress row contains 432 matched cases at 20 electrical Hz and 25 °C. The common reference has three misses, one per motor, all at working current. Use the precise [sensor assumptions](CLOSED.md). The sizes of the injected errors are hypotheses.

| Change in [the compiled feedback test](../../reve/lab/meter.cpp) | Misses | Consequence |
|---|---:|---|
| None | 3 | Remaining converter error |
| Hold output for 1 µs on selected edges | 122 | Missed mean on 69 of 72 H fine requests and 50 of 72 M8325s |
| Inject a decaying edge transient | 147 | Missed mean on every P and M8325s fine request |
| U pulse 10 ns wider, V pulse 10 ns narrower, 80 ns common delay | 152 | Missed band on 64 of 72 M8325s fine requests |
| Persistent high-voltage sensitivity | 19 | Check against the [higher-speed failure](CLOSED.md) before dismissing the risk |

A correction derived from quiet, settled readings cannot identify errors that depend on the recent switching sequence. A quieter sensor, independent measurement of delivered voltage and a suitable conversion window can address different causes. An equivalent production decision needs evidence from both stationary and switching tests.

## Cost the conditions that made it work

The 1,200 settings average 256 conversion groups each, plus 4,096 at zero and two groups of 4,096 during outside reference measurements. At 1.5 million groups per second, acquiring those 319,488 groups takes at least **0.213 s**. An extra 1, 5 or 20 ms to settle each dynamic setting adds **1.2, 6 or 24 seconds**. Temperature stabilization, station loading and safe shaft restraint can cost more time. Only the response fit uses these settled directions. A builder may have no suitable fixture. An unverified absolute scale must stay visibly unqualified.

## Replay the same held-out motion

[The program](../../reve/lab/shapes.py) uses challenge IDs 620–643. It reuses analog gain, offset, pose and noise draws across alternatives, including a smooth, irregular and a previously unseen binary converter on each device. The [search](../../reve/lab/fit_search.py) used the separate selection stream. The controller receives corrected raw codes, requested current, nominal parameters, perfect timestamped rotor information and a fixed supply reading. It has no access to missing-code locations, simulated currents or future observations.

- Use 0, 25 and 60 °C for the sensor assembly only. Each motor gets five requests, zero and both signs of fine and working current. Use 0, 20 and 60 electrical Hz on P and 0, 20, 106.95 and 305.58 Hz on H and M8325s. Use the [same clocks and terminal model](DYNAMOMETER.md) throughout.
- Compare four calibration modes with an external phase U reference. Add the four separately perturbed cases on the revised, renewed mode, at fine and working positive current. In total, 47,520 ordinary and 1,728 adverse jobs. The separate [increment protocol](INCREMENT-TEST.md) tests the larger operating range, starting angle, paired changes and extrapolation.
- Review the [receipt](../../reve/evidence/shapes.json), [family totals](../../reve/evidence/shapes.csv), [speed](../../reve/evidence/shapes-speed.csv), [disturbances](../../reve/evidence/shapes-stress.csv) and [all 49,248 cases](../../reve/evidence/shapes-trials.csv.gz). The fixture uses a linear motor under imposed motion. It cannot establish actual continuous current, winding temperature, transmitted effort or operator safety.
