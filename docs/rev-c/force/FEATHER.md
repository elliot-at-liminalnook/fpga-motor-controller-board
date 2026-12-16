# Starting from air, 0.05 gram-force depends on stable zero

**Treat an initial 0.10 gram-force (gf) touch as a research target for a stationary, dry, gradual contact.** Two optical sensors with independent drift passed 39 of 40 simulated approaches. If the mounting cancels most of their drift, the model also passes 40 of 40 at 0.05 gf. Only one of eight abrupt contacts passed at 0.10 gf with that mounting. No real sensor assembly has demonstrated the cancellation.

## Approach continuously, without giving a contact flag extra authority

The [moving coil](STYLUS.md) carries a [reinforced spring tip](PIVOT.md). A 60 N/m spring moves about **8.2 µm** under 0.05 gf. The proposed ±25% tolerance gives about 2 µm of travel error for the entire measurement, mounting, feedback and contact process. The [optical model](SHADOW.md) allows each shadow to drift up to 5 µm after zeroing. A few accurate readings at 1 gf cannot resolve this question.

The [new controller](../../../revc/force/wrist/feather.hpp) converts the difference between requested and estimated force into a speed toward or away from the object. It divides force error by 60 N/m and multiplies by 42 per second. The drive follows that moving position. Speed ramps over 30 ms to at most 0.4 mm/s. The reference stays within 100 µm of the measured carriage position and within 0.50 mm forward of the starting reading. Four fresh samples above 30% of the request or 0.03 gf, whichever is smaller, mark contact. Changing only that threshold to an unreachable 2 gf leaves motion and force unchanged. The controller can still deliver an unsafe force after a bad reading. A separate limit remains necessary.

## Moving two sensors in opposite directions helps only if their errors cancel

The [1,172 trials](../../../revc/force/evidence/feather_touch.csv) use the catalogue-based coil. The surface stays at one location on each pad. We compared 40 gradually engaging surfaces and eight with damping at the first instant of contact. The controller receives neither the gap nor the surface law. Simulated clearances were 46–157 µm. Spring rates spanned 50–75 N/m and moving faces weighed 70–88 mg.

| Number passing on the same 40 gradual surfaces | 0.025 gf | 0.05 gf | 0.10 gf | 0.25 gf |
|---|---:|---:|---:|---:|
| Earlier pressure controller, retuned for slow approach | 9 | 20 | 38 | 40 |
| Continuous motion, two independently drifting sensors | 12 | 20 | 39 | 38 |
| Same with an assumed mirrored drift | **38** | **40** | **40** | 38 |
| Centre sensor minus a nearby unloaded reference | 28 | 39 | 40 | 38 |
| Faster continuous motion, independent drift | 12 | 19 | 38 | 40 |

Each optical unit already uses two light detectors. Two units across the face allow opposite tilt errors to average out. The mirrored case replaces the second unit's drift with 85% of the reversed first drift plus 15% of its own drift. The unloaded reference uses 85% of the first drift in the same direction and subtracts its reading. These are hypotheses about construction. Two sensors drifting together in the same direction without subtraction passed only 34/40 at 0.10 gf. A strain channel alone passed 5/40 and declared contact too early in 21.

The faster variant uses 72 per second and 0.8 mm/s. At 0.10 gf the median time to remain in tolerance fell from 315 ms to 166 ms. Its worst abrupt hit rose from 1.15 to 2.04 gf. At 0.025 gf the mirrored case needed a median 648 ms among trials that settled. In one of the two gradual failures the loaded object saw a mean of 0.0313 gf while the readout averaged 0.0249. In the other the peak reached 0.0447 gf. At 0.25 gf two slow trials ran short of time.

A pass requires an actual touch before declaration, no early strike, peak at most 1.5 times the request, uninterrupted pressure within 25% of target throughout the final 80 ms including substeps, then clearance and no pressure for 30 ms. Reject clipping, saturation of the protective readout, mechanical stop or backing contact, and protection trips. The press lasts 1.32 s at 0.025 gf, 0.75 s at 0.05 gf and 0.58 s otherwise after 40 ms at rest. Retraction lasts 80 ms. [Summary](../../../revc/force/evidence/feather_touch_summary.csv) columns use `strict` for this screen. Ten replays at 96 and 192 steps per 50 µs instead of 48 changed no 0.10 gf classifications. The largest peak spread was 0.00433 gf.

## Gravity acts on two different masses

**Correct the weight of the carriage and the weight of the moving face separately.** In [384 static orientation trials](../../../revc/force/evidence/feather_pose.csv), we calibrated upright, then held the tool at a different orientation. The two changes reduce the component of gravity opposing the drive by 35% and 100%. The latter turns the axis horizontal. These trials do not simulate the swing itself.

| Correction for a 0.10 gf touch | Gradual passes at 35% change | Gradual passes after turning horizontal |
|---|---:|---:|
| Reuse the upright setting | 1/40 | 0/40 |
| Adjust carriage effort alone | 2/40 | 0/40 |
| Also correct the zero for the moving face | 40/40 | 40/40 |
| Exact masses and orientation given to both corrections | 40/40 | 40/40 |

After the turn with no corrections, **all 40** hit before the start request. With the carriage correction only, the sensor reported success in all 40 holds. The actual median force was **0.183 gf**. The discrepancy is close to the weight of the face. The practical estimate assumes errors within 0.01 times standard gravity, 5% in moving assembly mass and 10% in face mass. The tool still assumes the same upright guide calibration, phase of sensor drift and a fixed support. Acceleration and moving-contact errors need separate tests.
