# The locked leg can still be airborne

**A stopped motor is insufficient evidence of a successful emergency response.** In the [brake study](HOLD.md) 32 of 196 early power interruptions left the shaft locked within travel. In 27 of these the foot lost contact during some or all of the last 40 ms. In one case it ended 37.38 mm above the floor. The leg and body moved together. The modeled brake was still holding.

## Follow only the motion that survived

The [independent calculation](../../reve/lab/after.py) follows all 32 early and 100 late captures from 360 ms, checking required holding torque at the contact force peaks. Each score requires continuous contact and less than 30 mm/s body speed throughout the 40 ms ending at the listed time. Times start with the falling body. The later columns are a diagnostic extension of [the original test](AFTER-TEST.md). They leave every previous miss intact.

| Event | 400 ms | 1 s | 2 s | 4 s | 8 s |
|---|---:|---:|---:|---:|---:|
| Power lost at 15 ms, settled of 32 locked | 0 | 0 | 6 | 20 | 28 |
| Power lost at 250 ms, settled of 100 locked | 3 | 13 | 57 | 88 | 100 |
| Early group with half the damping after 360 ms | 0 | 0 | 2 | 7 | 20 |
| Early group with double damping after 360 ms | 0 | 4 | 17 | 28 | 32 |
| Early group with four times the damping after 360 ms | 0 | 12 | 27 | 32 | 32 |

During flight the ground supplies no damping. During contact the model damps only compression. The air time and repeated bounces depend strongly on floor stiffness and loss. Four early captures still failed at eight seconds on the original floor. Increasing damping after 360 ms demonstrates sensitivity to energy loss. It does not show that an altered shoe, floor or brake would have captured the same cases. The 164 early failures to capture still need a different mechanical strategy.

## Check the simplified motion against the original model

The maximum simulated body-to-foot speed difference was below 10⁻¹² m/s over the original final window. Replace the stuck joint by a single mass under gravity. Solve ballistic motion in flight and damped or undamped spring motion on the ground. Switch at contact, maximum compression, rebound and liftoff. Evaluate force and speed at endpoints and internal extrema. For a rigid locked rack, the body fraction of the normal force determines the required brake torque through the configured lever and reduction. The calculation rejects extrapolation past the assumed nominal torque.

At 400 ms, the greatest disagreement with the coupled solver was 0.042 µm in position and 0.71 µm/s in speed across the 132 cases. The [time extension](../../reve/evidence/after.json) shares the original contact law. Agreement supports the numerical solution. Actual ground damping, shoe friction, transmission play, brake response and the robot's other supports remain unknown. For an indispensable load require a separate check of the load's position, motion and support after a motor stop.
