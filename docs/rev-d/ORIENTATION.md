# Rotate an unloaded finger to learn its own weight

**Recalibrate after replacing the pad.** In a closed force loop a six-position fit restored gentle touch on 285 of 288 simulated axes in unfamiliar orientations. Assuming a nominal pad restored only 160. Changing the pad's effective mass by 25% without updating this fit cut the result to 95 or 104. Moving the acceleration measurement 60 mm away during a turn cut it to eight.

[Gravity experiments](../../revd/gravity.py) · [Settled results](../../revd/evidence/gravity.json) · [Feedback experiment](../../revd/pose.py) · [Individual trials](../../revd/evidence/pose.jsonl.gz) · [Counterexamples](../../revd/tests/test_gravity.py)

## Learn mounting errors without a precision level

A pad carrying five grams beyond the bending point can apply five gram-force (gf) of its own weight to the sensor. Turning it over can change the unloaded reading by ten times our tiny 1 gf test. Fit the reading as an offset plus three coefficients times the three accelerometer readings. Each coefficient includes installation angle, axis gain and effective mass. The intercept absorbs stable offsets.

Expose the unloaded assembly in six different directions. They can be approximate. A least-squares fit finds the four numbers that minimize squared errors. Reject configurations with a condition number of four or more, a maximum error at least 0.18 gf or a sensitivity-vector magnitude of 11 gf/g or more. The condition number detects weak coverage, such as rotating on a table with no tilt. These limits are proposed checks. A force applied during one pose can spoil the fit. The simulated coplanar protocol and one 1 gf accidental touch both failed the checks in all 12,000 trials. A constant extra mass that stays attached throughout could be accepted.

**One known external load is still necessary for absolute force.** Twice the mass with half the gain gives precisely the same unloaded readings under gravity. The response to a known 10 gf load would differ by a factor of two. The [two-mass method](DIAGNOSIS.md) checks the gain and helps reject an incorrect primary mass. [Traversaro and colleagues](https://arxiv.org/abs/1410.0885) discuss in-place calibration with accelerometers on six-axis force and torque sensors. Our scalar regression is narrower. It learns the weight contribution, without reconstructing six-axis forces.

## A simple fit survives mild tilt better than a changed load path

The first test simulates 250 groups of 48 axes with the [build model](BUILD.md), seed 912885512. Use log standard deviation 0.2 for effective mass around 5 g and an additional 0.07 radian scale for axis misalignment. Draw settling noise of 0.017 gf per averaged bridge reading. The [ST LIS2DW12 data sheet, page 6](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=6) informs a ±2 g high-performance model. Quantize at 0.244 milligravity, assume about 1% gain variation and model up to 20 milligravity zero error. The 0.0008 g averaged noise and 0.0018 g dynamic noise are engineering assumptions. All fits see noisy measurements.

The table counts estimates within 0.5 gf of a true 1 gf load. The sensor model has an internal memory of the last load. A second fit follows a 200 gf load and release at **each** orientation. The two-fit strategy uses recent commanded load history. This extra routine costs time beyond the single free-turn budget.

| Test /12,000 | One fixed zero | Nominal mass | Fit once | Match loading history |
|---|---:|---:|---:|---:|
| New direction | 1,164 | 6,434 | 11,999 | 11,999 |
| After 420 gf | 1,186 | 6,232 | 11,853 | 12,000 |
| Turn after release | 1,142 | 6,283 | 11,999 | 11,996 |
| Changed mounting orientation | 1,183 | 5,337 | 8,727 | 9,437 |
| 13% more mass | 1,048 | 5,684 | 9,013 | 9,191 |
| Temperature change of 10 °C | 1,156 | 5,865 | 10,389 | 12,000 |
| Cable moment | 1,198 | 6,068 | 11,190 | 11,871 |
| Leakage from 90 gf tangential load | 1,187 | 4,007 | 4,944 | 5,120 |

A change in bridge offset can fortuitously cancel the retained memory term. The perfect count in one warm case cannot establish temperature immunity. Tangential loading is particularly damaging. At 1% leakage, 90 gf sideways appears as 0.9 gf normal to the object. A single accelerometer cannot tell what force a cable applies.

## Test compensation inside the actual simulated controller

Seed 720822771 generates 288 additional devices. Apply the projected acceleration to both the moving mechanism and the sensor mass. Change the sensed correction through the C servo's acceleration input. The controller receives only the fitted coefficients and delayed measured acceleration. Keep the original station and task grading. The simulated object follows a plane fixed to the hand. The trial omits lateral object motion and cross-axis reaction. The previous force benchmark uses a different motion history.

| Correction | Gentle touch /288 | Change strength /288 |
|---|---:|---:|
| Original benchmark | 288 | 244 |
| Fixed calibration under new orientation | 25 | 13 |
| Nominal mass and direction | 160 | 102 |
| Learned direction and mass | 285 | 234 |
| Hold first reading through a turn | 35 | 16 |
| Update while turning | 285 | 238 |
| Same correction, 60 mm displacement | 8 | 6 |
| Direction changed after fitting | 221 | 140 |
| Pad 25% lighter / heavier | 95 / 104 | 54 / 53 |

The turn sweeps 0.84 radians in 0.29 seconds. A 1.6 kHz observation is delayed 2.5 ms plus sampling time. The adverse 60 mm offset supplies an unmeasured tangential component of up to 2.96 m/s². This is roughly 1.51 gf on 5 g of mass. The example aligns that acceleration with the sensing axis and isolates this one component. The controller receives exactly the same signal in the colocated and offset runs. All 5,760 jobs executed without trips.

## Two end sensors can serve four axes on a rigid rail

**Interpolate the predicted weight at the finger, after learning each sensor's own orientation.** Placing a sensor at the wrist detects the common motion. During a turn the fingertips can accelerate differently. Two sensors at the ends of a straight rigid rail determine acceleration everywhere on that line at one instant. For a point at a fixed offset r, add angular acceleration crossed with r and angular velocity crossed twice with r to the common acceleration. Both terms are linear in r. The conclusion holds for arbitrary instantaneous angular velocity and acceleration. It fails for independent bending and timing skew. [Madgwick and colleagues](https://doi.org/10.1016/j.mechatronics.2013.04.003) discuss accelerometer arrays for rigid-body motion. This calculation only needs force projections along one fixed row.

[Simulation](../../revd/rail.py) · [Independent finite differences](../../revd/tests/test_rail.py) · [8,640 outcomes](../../revd/evidence/rail.jsonl.gz)

Use seed 511603972. Place four finger bases 22 mm apart on a line 60 mm from the wrist. Fit each unloaded bridge's weight independently against the three outputs of each sensor on six faces. Interpolate the resulting two scalar predictions. Use 1,600 samples/s, 2.5 ms latency, ±2 g clipping, nominal 1.8 milli-g noise and 0.65 mm sensor placement scatter. Rotate 0.84 radians over 290 ms, starting at 115 ms in each motion. Share the rotation across each four-axis group. Vary the sensor orientation, gain, offset, pad sensitivity and initial gravity. Score all 288 starts per job after clipping checks.

| Input used | Gentle touch | Delicate to strong and back |
|---|---:|---:|
| Wrist | 126 | 111 |
| Center of rail | 177 | 143 |
| Closer end only | 202 | 179 |
| Endpoints, use same fit on both | 228 | 171 |
| Endpoints, separate fits | 281 | 235 |
| One at each finger base | 281 | 234 |
| End labels exchanged | 96 | 72 |
| Both delayed to 8 ms | 254 | 213 |
| Unobserved 0.1 mm vibration at 26 Hz | 25 | 8 |

Exactly the same 281 approaches worked with the paired and individual sensors. On the strength change two trials gained and one lost when sharing. A faster 170 ms turn clipped six paired approach readings and nine paired strength-change traces. This assumes motion on the same rail and a specific force model after calibration. The 26 Hz displacement has peak acceleration 2.67 m/s². Locate the sensors close to the contact row and check for relative modes before claiming the [shared price](COST.md).
