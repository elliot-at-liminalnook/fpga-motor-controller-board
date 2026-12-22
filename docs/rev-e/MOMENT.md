# Measure the separation, then check the working load

**Do not ask a builder to calibrate precision torque from an arbitrary weight and one printed radius.** A two-ended measurement removed most sensitivity to where the bar was mounted. The result depended on knowing the applied force and effective separation much better than a printed marking usually implies. An accurate small test also left a much larger load unverified.

[Design and sources](MOMENT-TEST.md) · [All 4,352 static calculations](../../reve/evidence/moment-static.csv.gz) · [Error by failure](../../reve/evidence/moment-risk.csv) · [Ambiguous calibrations](../../reve/evidence/moment-alias.csv) · [Host estimator](../../reve/controller/metrology.py) · [Virtual fixture](../../reve/lab/moment.py)

## A 1 mm installation error can overwhelm the request

The heavy task holds 8.64 N m with a ±0.0288 N m change. Half the changing signal's root mean square value is 0.01018 N m. A **0.118%** scale error at the hold eats that entire allowance. For the finger and arm the corresponding limit is **0.177%**. These are optimistic limits for static bias alone. Vibration, phase lag and distortion also consume this allowance.

A weight 141 mm from the axis instead of the expected 140 mm introduces 0.714% error. Subtract its reading on the other side, at 139 mm, and both observations still span 280 mm. The assumed pivot can then be wrong without changing the difference. A constant bar weight also disappears. A change in where the weight hangs between the two readings survives.

| Simulated joint | No change met the static limit | Calibrate from one side | Use both sides | 95th percentile of error, prior → both sides |
|---|---:|---:|---:|---:|
| Finger, 200 g | 128/128 | 26/128 | 128/128 | 32.4 → 4.6% |
| Arm, 2 kg | 128/128 | 30/128 | 128/128 | 32.3 → 5.1% |
| Heavy, 10 kg | 122/128 | 19/128 | 128/128 | 49.2 → 7.2% |

Each percentage uses the **small change** as denominator. The limit is 50%. For each direction I solved for the actual torque if a perfect slow loop held the indicated value exactly. I kept the worse direction. No motor or control dynamics entered these numbers. These are 384 matched synthetic installations with 128 per task. I changed the fixture or sensing assumptions and reused the same assemblies in the other 3,968 observations.

## The procedure can check consistency, but needs an independent reference

A restrained, stationary sensor produces two empty readings and 13 loaded or unloaded windows of 720 samples at 7,200 samples/s. The 1.5 s of settled data exclude handling and settling. Check history, polarity, drift, consistency at half and full loading and the supplied uncertainty. Allow a full grade only when the reference reaches the change above bias. Variance provides a warning for stuck readings. Valid clocks, load positions, restraint and settled windows are assumed inputs. The calculation cannot verify their identities.

- **Wrong force.** Adding 0.4% to the actual reference without declaring it fooled all 384 screens. Declaring the error declined all of them. Substituting standard gravity with no buoyancy correction while claiming an accurate weight produced 159 incorrect suggestions. The mass uncertainty of a verified standard is only one part of applied force.
- **Ordinary hardware.** With ±0.5% unknown mass and ±0.5 mm separation error plus loading errors, only 124/384 pairs actually met the static grade. Declaring these uncertainties suppressed every suggestion. Mislabeling them as precise yielded 163 incorrect suggestions.
- **Changing zero.** A return shift of 0.16% of standing load after changing direction caused all 384 screens to decline. A change of up to 0.2% after service fooled 94. Invalidate this calibration on refitting. Repeat an independent unloaded check.
- **Flexible bar.** An assumed 20 by 10 mm aluminium section kept modeled end slope within 0.51°. Thinner material challenged the projection. The heavy 4.75 mm option reached 4.69° and missed all 128. The half-load spacing check suppressed those suggestions. This calculation does not verify yielding, fixture strength or handling safety.
- **Incomplete coverage.** A 2 kg weight on the heavy fixture worked for every linear model. All 128 were declined for insufficient range. Consider a dimensionless torque x/M with M the larger of the working and reference torque, and a = reference/M. Adding 0.015 x [(x/M)² − a²][(x/M)² − a²/4] to the indicated torque gives an increasing response that exactly agrees at zero, both half and both full reference points. The heavy example differs by **0.114 N m** at 8.64 N m. Even a full 10 kg test can hide **0.01135 N m** at that intermediate point. A constant error of that size exceeds the heavy allowance. Test near the operating region as well as the endpoints. This is an existence example. No incidence is implied.

## A calibrated station can cost more than the controller

The [300 mm Pittsburgh 58231](https://www.harborfreight.com/home/hobby-tools/precision-tools/precision-measuring-tools/12-in-digital-caliper-58231.html) listed $54.99 and ±0.03 mm. The [Rice Lake 116203](https://www.scalesplus.com/rice-lake-200-g-stainless-steel-cylindrical-calibration-weight-kit-oiml-class-m1-116203/) listed $118.75 for 200 g. The [116206 page](https://www.scalesplus.com/rice-lake-2-kg-stainless-steel-cylindrical-calibration-weight-kit-oiml-class-m1-116206/) listed $323 for 2 kg and an adjacent 10 kg option from $1,244.50. These US catalog examples total $1,741.24 for the four items, or $17.41 over 100 installations. They omit the stand, restraint, bar, verification, local reference, certificates, labor and shipping. Keep this a shared facility option. A simple motion mode should not require one. A fitted bridge plus traceable reference at the output could replace multiple large weights if it passes a separate uncertainty assessment.

## Assumptions constrain the apparent accuracy

The [source index](../../reve/reference/moment.tsv) identifies the measured quantities the references address. None established this installation distribution. The nominal scenario assumes independent uniform variation in gain ±0.1%, zero ±0.035% of bias, input noise scale 0.25–0.50 µV, center ±1.2 mm, initial pitch ±0.5°, separation ±0.03 mm and ±0.01 mm per effective contact including repositioning. Gravity varies ±0.27% around 9.80665 m/s² and its reported estimate varies ±50 parts per million around that sample. Weight assumes ±50 parts per million mass error and a steel-in-air correction using 1.2 and 7,950 kg/m³. These are assumed known to the station only as a declared effective weight and uncertainty. The fixture uses an elastic beam under a point load and approximate projected length. A separate numerical integral agrees within 0.000002 mm in six signed positions across three cases.

Real errors can be correlated, position dependent, time dependent or outside every stated bound. The check adds a three-standard-error noise estimate and explicit systematic allowances. It is a screening calculation. A suggested result carries no permission. Reproduce with `python3 -Bm reve.lab.moment` and `python3 -Bm unittest reve.tests.test_metrology`.
