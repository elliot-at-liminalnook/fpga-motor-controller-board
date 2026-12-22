# Recheck magnet strength before trusting a fine current correction

**A brief recording can improve control on a warm motor. Leave this update off by default until there is a reliable way to tell when it has expired.** In 60 admissible runs on 12 new simulated M83 motors after a persistent 5% reduction in magnet strength, the average low-demand current error fell from **0.352 to 0.090 A**. If the motor returned to its original state before use, all 60 runs got worse and two failed the existing tracking screen. The three most useful measurements now are independent bus voltage, actual winding current and a repeatable indicator of magnet temperature.

[Experiment](REBASE-TEST.md) · [host estimator](../../reve/controller/refresh.py) · [two-direction observations](../../reve/evidence/rebase-sources.csv.gz) · [paired results including refused motions](../../reve/evidence/rebase-comparison.csv.gz)

## Use existing signals while the motor is nearly unloaded

When the motor is already spinning, most of the applied voltage at low requested effort opposes the motor's own generation. Estimate the voltage left after subtracting resistance times measured current. Integrate it in the direction of torque production and divide by the signed shaft travel. Multiplying by 1.5 gives an estimate of the magnet constant under the [existing current convention](EVALUATION.md). Angle comes from raw encoder words. Voltage comes from supply readings and reconstructed pulse widths. No extra load or force reference enters this calculation. Approximate cancellation of inductive voltage and harmonics depends on the motion, feedback and observation length.

The [simulation](../../reve/lab/rebase.py) supplies independent imposed motion. It uses 31 ms of settled samples at +148 rad/s and 37 ms at −181 rad/s. The entire recording exercise includes 68 ms of acceleration and 4 ms of settling, excluding reversal, preparation and physical handling. The existing controller regulates a 50 mA request. The host checks direction, motion, continuity, limiting, applied voltage and measured load. It requires estimates to agree within 1.5% of the original value and both to stay within 6%. It ignores corrections below 0.5%. These choices allow the 5% experimental challenge plus measurement error. They carry no operating authority. The code offers a new coefficient only. Each speed must remain within both the previous and proposed planning limits. This is an offline replay under separately presumed authority.

## The dramatic original improvement repeated, with smaller typical gains

On [device 9827](OVERRUN.md), two separate test recordings predicted 0.07412 and 0.07420 N m/A. The artificial physical model had 0.07423 N m/A. On the original −26 rad/s joint drive, applying their mean reduced braking error from 2.499 to 0.221 A and low-demand error from 1.410 to 0.228 A. The 40 A interval got worse from 0.536 to 0.586 A. The −24 rad/s motion also passed on replay. These are known failures used for diagnosis.

The new devices 9870–9881 use different initial angles, timing and current noise for calibration and evaluation. Each has six subsequent motions at two gears and their appropriate demands. The two methods see matched data. Between calibration runs and the subsequent drive, the encoder, its geometric distortion, noise stream family and electronic assembly belong to the same device. No future drive data enter the fit. The table averages per-drive root mean square errors over the same admitted tests after the first 2 ms of each segment. Low commands are 33 or 50 mA and push commands are 40 or 60 A.

| Condition | Original / still eligible out of 72 | Low demand, A before → after | Push, A before → after | Braking, A before → after |
|---|---:|---:|---:|---:|
| Nominal | 60 / 60 | 0.079 → 0.079 | 0.109 → 0.109 | 0.091 → 0.091 |
| Warm, strength ×0.95 | 60 / 60 | 0.352 → 0.090 | 0.620 → 0.363 | 0.334 → 0.189 |
| Strong, strength ×1.05 | 60 / 48 | 0.326 → 0.076 | 0.503 → 0.370 | 0.356 → 0.193 |
| Warm and bus reads 3% high throughout | 60 / 60 | 0.160 → 0.091 | 0.382 → 0.310 | 0.185 → 0.169 |
| Restored to nominal after warm fit | 60 / 60 | 0.079 → 0.387 | 0.109 → 0.435 | 0.091 → 0.425 |
| Unknown strength ×1.20 | 60 / 0 | All withheld | All withheld | All withheld |

The first three rows had zero motion failures on the retained subset before **and** after the update. In the strong row the additional 12 refusals included one original failure. Among 60 warm runs, the 40 or 60 A result worsened 28 times. All 60 low-demand errors improved. Mean improvement alone would hide that trade. This test scores per-tick current. It cannot demonstrate fine torque at the output or [increment resolution](INCREMENTS.md).

## Preserve independent measurement and authorization

A common 3% supply error fooled both directions. The resulting estimate differed from the true constant by up to 3.19%, even though regulation often improved. A coefficient that cancels a voltage error would corrupt a torque estimate. Keep the independently established torque and protection profiles separate. A fresh reference with traceable voltage and current, independent speed and the actual thermal state could justify reusing a correction. An untrusted or expired proposal must be discarded and a failing condition reviewed before further motion.

The 20% magnetic change failed the proposal check on all 12 devices. Even this supposedly unloaded exercise reached **15.18 A** in one simulation, prior to the refusal. That is an important cost of asking for a self-test. Do not assume safe excitation, free rotation or access to that speed on a mounted actuator. Check the [passive measurement](COAST.md) first. Neither method sets a safe operating limit.
