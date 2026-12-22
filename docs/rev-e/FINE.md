# Use a restrained test for ordinary torque changes and decline an automatic fine rating

**At 50 Hz the proposed calibration correctly predicted 135 ordinary responses in 156 trials. It also admitted one tiny change that failed.** A known restraint and an independent force scale remain prerequisites. A changed transmission, sensor or temperature invalidates the prediction. Keep the 50 Hz signal test distinct from closed-loop bandwidth and independent safety approval.

[Registered procedure](FINE-TEST.md) · [Local analysis](../../reve/controller/verify_effort.py) · [Simulated trials](../../reve/lab/qualify_effort.py) · [Selection](../../reve/evidence/fine_selection-score.csv) · [Adverse cases](../../reve/evidence/fine_challenge-score.csv) · [Fresh assemblies](../../reve/evidence/fine_confirmation-score.csv)

## Measure the behavior at the scale the builder wants

After a [384 ms torque sweep](PRESLIDE.md), compare versions of the controller using an observed 37.5 Hz change. Offer the best one only if it also passes at 62.5 Hz. Use the timestamps and exactly 576 new readings in the last 80 ms of each test. These give three and five complete cycles. A separate calculation uses the actual simulated output at 50 Hz to check the prediction. All alternatives share a device. Each starts from its own reset state. Software reset between these isolated investigations cannot authorize a machine to resume after a fault.

The [selection rule](FINE-TEST.md) allowed 20% normalized error on both checks for ordinary changes, 27.5% for fine changes. The true limits were 20% and 50%, respectively. Compare a test that only tries the original feedback with the best option evaluated on that same assembly. A missing option has no inferred result.

| Fresh 50 Hz outcomes | Ordinary | Tiny |
|---|---:|---:|
| Original feedback met the physical grade | 23 | 5 |
| Earlier fitted response met it | 154 | 50 |
| At least one tested option met it | 154 | 77 |
| Correct automatic admissions | 135 | 18 |
| Incorrect admissions | 0 | 1 |
| Refused with a working alternative | 19 | 58 |
| No tested alternative met the grade | 2 | 79 |
| Median simulated setup motion | 0.864 s | 1.824 s |

The 156 trials per amplitude are 13 mechanisms per draw on 12 new draws, with shared electrical variants. They are dependent observations. Setup time excludes restaging, mechanical stabilization and scale calibration. The extra checks increased selectivity at a cost in missed capabilities. They did not improve a fitted controller on every assembly.

## A small zero error explains the surviving miss

On heavy drive 8705, mechanism 2, the requested change was ±28.8 mN·m on 8.64 N·m, in the negative direction. The high integral gain looked good at both test frequencies (19.71% and 21.16%). At 50 Hz it followed the wave to 96.5% amplitude and within one degree. An average offset of **−10.78 mN·m** contributed almost the entire 10.94 mN·m total error. That is 53.74% of the changing target's root mean square value. Reducing the fitted friction correction by 20% would have scored 40.5%. Picking that result with hindsight would leak the independent test.

The actual simulated load stayed well within its peak envelope. The consequence is false confidence in the smallest controllable increment. The [separate scale study](LOADED-SCALE.md) shows why an independent reference matters even when repeats agree.

## Refuse or repeat after service

The 400 adverse cases exposed more consequential errors. In each group of 20 ordinary changes, five hot and six cold transmission changes fooled the check after calibration. The same two groups also gave one incorrect tiny admission each. A 0.6% sensor gain shortfall or an offset of 0.3% of load fooled two small tests in each group. Missing restraint or scale prevented every offer. The hot and cold changes are stress assumptions about loss, without a measured temperature coefficient.

Keep the measured response curve and tell the builder which tests failed. Clear the claimed resolution when the physical configuration changes. A fresh independent reversal of applied load at the same bias, then a check at the actual requested frequency on a stationary stand, is more valuable than another automatic gain search. No current-only estimator can provide this independent measurement.
