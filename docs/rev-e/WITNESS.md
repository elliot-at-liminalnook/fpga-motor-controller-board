# Leave moving starts disabled by default

**Retain the passive check for diagnosis.** A longer record rejected large sustained gain errors, but two mistaken instruments can agree exactly. A second test for sudden changes refused every nominal vibrating start in a new group. Neither test can authorize motion.

## Compare inferred travel with voltage over time

A motor voltage integrated over time gives change in magnetic flux when the winding carries no current. The [long-window check](../../reve/controller/witness.py) uses a calibrated magnet map and position to predict this change. Independently sum the three measured voltage differences. One complex ratio tests magnitude and direction. The scatter around it tests whether both instruments saw the same motion. A comparison near one revolution can lose sensitivity because its endpoints almost coincide.

We tested 132 samples over 6.6 ms independently of the final [six-point proposal](ORIENT.md). The adaptive interval spans about 2.3 electrical radians, bounded to 7–60 samples. We also kept fixed spans of 12 and 24. Under the `strict` screen require at least 0.65 electrical radian of total observed range, magnitude within 2.5%, direction within 0.03 radian and relative mismatch at most 0.092. Also check recent direction and repeated voltage. These are simulation settings.

On challenge devices 3000–3015, the six-point estimator alone admitted 115 of 128 ordinary 16-bit starts. The strict comparison admitted 97. All admissions met the first-instant screen. Incorrect admissions for reversed voltage alone declined from four to zero. With 8% lost voltage gain they declined from 79 to zero. A gain change only during the last six readings escaped in 74/128 cases. An opposing 0.30 V change on two inputs escaped in 72. A 35 µs clock error escaped once. [Tests by disturbance](../../reve/evidence/flux_check-issues.csv) · [Routine cases](../../reve/evidence/flux_check-normal.csv).

## Check the transition into the fitted interval

The [continuity test](../../reve/controller/continuity.py) projects the six-point fit backward across 20 samples. It limits both voltage residual and jumps in that residual. The intermediate setting uses 2.5% of the median predicted magnitude plus 1.65 times the summed assumed noise, offset bound and half a converter code. Changing that factor tests sensitivity. It has no formal statistical coverage.

Use confirmation devices 3080–3111. Count every trial at each of eight change times, from 1 to 72 samples before the last observation. Test a sudden 8% gain reduction, ramp to the same reduction and opposite 0.30 V shifts on two channels. A missed error here means an admitted fit missed 3° electrical or 80 mV speed-equivalent error. Some injected faults produced correct initial estimates. We [record those admissions separately](../../reve/evidence/continuity-events.csv).

| Receiver and checks | Nominal admissions / 256 | Missed jump / 2,048 | Missed ramp / 2,048 | Missed offset step / 2,048 | Missed paired polarity / 256 |
|---|---:|---:|---:|---:|---:|
| 16-bit, strict | 199 | 797 | 1,114 | 1,216 | 199 |
| 16-bit, add continuity | 166 | 80 | 180 | 214 | 166 |
| 12-bit, strict | 181 | 1,120 | 1,296 | 1,181 | 182 |
| 12-bit, add continuity | 161 | 90 | 219 | 389 | 170 |

One nominal 12-bit admission still missed the accuracy criterion. With 16 bits, the extra check accepted 166 correct ordinary fits and refused 88 other correct proposals, including all 64 vibrating starts. Two traces had no fit. All 80 remaining incorrect jump admissions occurred [24 or 36 samples back](../../reve/evidence/continuity-lags.csv), outside the recent window. Tightening the continuity screen left 33 incorrect jump admissions and only 136 ordinary admissions. No setting solves matched instrument errors.

A passive check needs reliable independent gain, physical direction, timing and a verified unconducting state. Require external support and a separately validated stop state when any of those conditions is unresolved. Continuous monitoring and overlapping windows merit study only if spinning starts are necessary. A refusal cannot itself trigger active braking or an automatic restart.

[Normal motion classes](../../reve/evidence/continuity-normal.csv) · [Fault matrix](../../reve/evidence/continuity-trials.csv.gz) · [Regression tests](../../reve/tests/test_witness.py) · [Run locally](../../reve/README.md)
