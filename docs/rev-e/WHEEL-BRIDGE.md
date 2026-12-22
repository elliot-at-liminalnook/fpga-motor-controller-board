# Balance judgments survived the switching model. The margin moved.

**Use the reduced wheel to search, then replay near-limit cases with a real current algorithm.** Of 40 matched challenges, 39 met the motion criteria with the reduced drive. The same 39 met them with either switching model. One failed the tilt limit with all three. It would be easy to change that conclusion with small installation differences.

## A successful motion still needs an operating envelope

The [trial plan](WHEEL-BRIDGE-TEST.md) covers eight new synthetic upright assemblies. Each pair shares one calculated wheel drive by exact symmetry. Every half millisecond, the [local balance routine](../../reve/controller/balance.h) requests up to 2.7 A per wheel. The [compiled controller](PREPARED.md) estimates angle every 50 µs. It commands the three half bridges every 16.67 µs. Each request uses delayed motion and reconstructed current. The model includes terminal charge, drive rise and fall, noisy 14-bit angle and a varying magnet map. Both the inertial and rolling readings include delay. There were 3,096,000 drive updates across 86 detailed runs, including six motion-extrapolation controls.

| Signal | Median absolute change | Largest absolute change |
|---|---:|---:|
| Peak tilt | 0.066° | 0.3635° |
| Peak current indication | 0.072 A | 0.206 A |
| Winding energy per pair in 1.8 s | 0.040 J | 0.346 J |
| Positive terminal energy | 0.087 J | 0.436 J |
| Peak absolute wheel speed | 0.73 rpm | 4.15 rpm |
| Time until it stayed within 2° | 4 ms | 48.5 ms |

[Differences against reduced drive](../../reve/evidence/wheel_feedback-differences.csv). The reduced peak is the magnitude of a single rotating current. The detailed peak uses physical phase currents, including ripple. Peak current reached 2.906 A. Voltage limiting reached 27.98% of slots at 16 V. The reduced and full clipping indicators have different time bases and logic. The angular-acceleration extrapolation affected peak tilt by up to 0.183° against constant speed on six repetitions.

Assembly 8001 under 40 N exceeded the wheel's listed 110 rpm under **both** control laws, including the one that kept tilt below 15°. The detailed maximum was 122.89 rpm. The rated speed is a review flag. No full speed envelope or thermally sustained operating point has been established. See [motor evidence](MOTORS.md).

## The 15° decision depends on the installation

With gyro only, assembly 8001 peaked at 15.0906° in the reduced study. The two detailed results were 15.0159° and 15.0178°. Keep all three failures. [Refining the load equation](WHEEL-LIMIT-TEST.md) from 50 µs to each actual slot and then half-slots left the detailed result between 15.015° and 15.023° for this program. The original height correction stayed below 14° on these refinements. The torque impulse mismatch stayed below 10⁻¹² N m in mean torque.

| Intervention on 8001 | Gyro only | Original height correction |
|---|---:|---:|
| 1% less force | 14.80° | 13.54–13.96° |
| 1% more force | 15.23° | 14.10–14.27° |
| 1% lower center of mass | 14.99° | 13.88–14.00° |
| 1% higher center | 15.06–15.07° | 13.91–13.92° |
| Sensor raised from 42.53 mm to 80 mm | 15.02° | **16.00–16.09°** |

[All 44 variations](../../reve/evidence/wheel_limit-study.csv). Changing the push start by ±0.5 ms did not rescue gyro only. The response varies discontinuously with count crossings and clipping. Refinement covers the load update alone. It leaves current-controller scheduling, mechanical extrapolation and the tire assumption intact. The [height investigation](HEIGHT.md) addresses the sensor dependence.

## Separate numerical agreement from independent physics

- [Controller match](../../reve/evidence/rotary-match.csv) reproduced 95,040 duty codes exactly on 16 static runs using four machines. The arithmetic shares the controller. The imposed rotating shaft test recomputed magnetic gradients from three individual phase functions. The worst normalized discrepancy was below 8 × 10⁻¹⁶. All synthetic encoder words matched. Both sensor and winding polarities occurred.
- [Independent momentum check](../../reve/lab/wheel_bridge.py) differentiates total horizontal and vertical momentum over 0.5 ms and removes the push. Allowing either sign of rolling resistance bounded the coefficient of friction required by each mean impulse. Minimum mean normal force was 95.54 N. The assigned friction exceeded the upper bound by at least 0.054. The plant's within-step tire estimate exceeded the reconstructed mean by up to 0.0122. Sliding, compliant tires, steering, wheel separation and asymmetric motors remain untested.
- The mechanical energy check closed below 1.2 × 10⁻¹⁴ J. The electrical solver's local energy discrepancy stayed below 4 × 10⁻¹⁵ J. The separate time steps disagreed by up to **5.05 mJ** over a run at the shaft. The terminal energy columns split the signed average power per half millisecond. They omit converter, supply and shared braking losses. Winding resistance includes the assumed 5 mΩ contact.
- [All runs](../../reve/evidence/wheel_feedback-results.csv) use the external absolute reader for commutation and assume valid permission. The 25 ms delay cases isolate latency. Production must reject stale authority. Loss of drive here substitutes zero applied motor torque. [Passive current and bus hazards](WITHDRAWAL.md), falling after loss of authority, and the need for independent support remain open.
