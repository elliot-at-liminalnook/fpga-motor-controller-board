# One mass and two directions make a useful check on simulated torque scale

**Use mirrored motion as a research candidate for accessible calibration.** The method needs no precise radial marks or exact angular zero in this model. Across 24 new motors in eight conditions it confirmed all 120 sound scales and challenged all 72 bad ones. An incorrect reference weight hid the error in another 12 of 12 attempts. A real installation would still need independently verified mass, clock, attitude, support and measurement.

[Study design](MIRROR-TEST.md) · [Host calculation](../../reve/controller/mirror.py) · [Full simulation](../../reve/lab/mirrored.py) · [Scores](../../reve/evidence/mirrored-scores.csv)

## Take the same path in the other direction

The [earlier estimate](PARABOLA.md) failed if the fixture started at a slight angle. An imbalance then pushes even at the assumed zero. Run each of three stations twice, from the same center in opposite directions. This gives six 800 ms records. Fit both sine and cosine of the shaft angle. The two numbers act like coordinates on a map. Rotating a straight weight carrier rotates the line through those points. The distances along the line should stay the same.

1. Keep the ordered records and fit the two trajectories jointly at each setting. Fit inertia, speed-dependent drag and sliding friction as well. Exclude sign changes from the fit. Retain the 14 ms radius and 250 µs offline time alignment. Test later samples that were absent from the fit.
2. Draw a line from the first to the last gravity estimate. Project each point onto that line. Refuse an axis that points the wrong way or has a middle point more than 0.01 N m off the line. This is a consistency test for the fixture. Three data points cannot independently verify the quadratic law.
3. Apply the [parabola calculation](PARABOLA.md) to those projected distances and apparent inertias. Use the marked order and nominal mass only. Report disagreement if the estimated scale differs from one by more than 3.5%. Distinguish an alarm from an uninterpretable recording. Neither outcome permits automatic correction.

## The result survived changes to the electrical model

The [selection comparison](../../reve/evidence/mirrored-selection.csv) used the same switched motor model for all fits. The forward-only method gave 38.02% scale error at the 95th percentile across five scenarios. Mirroring with sine alone reduced it to 1.33%. Projecting the two coefficients reduced it to 1.14%. The improvement comes primarily from the second direction. Keep the projection because it makes the orientation assumption testable.

The [rotating setup](SPIN.md) supplies the fitted rotor map and winding, 60 kHz switching, observed currents and 20 kHz current updates. The new load model uses the full sine of angle plus mounting error. Each setting restarts with fresh current noise and rearranged encoder noise. It shares the delay trajectory. The hidden motor and load enter the plant and scorer only. The draft coefficient changes in faulty cases. This tests the **inferred motor torque scale**. A separate load path is necessary to measure torque after a gearbox.

| Unseen condition | Scale within 5% of true ratio | Correct interpretation | 95th percentile scale error |
|---|---:|---:|---:|
| Nominal | 24/24 | 24 confirmations | 0.88% |
| 0.06 rad offset | 24/24 | 24 confirmations | 1.03% |
| Unknown location up to ±8 mm | 24/24 | 24 confirmations | 0.97% |
| Mount moves between settings | 24/24 | 24 confirmations | 0.93% |
| Higher friction at last position | 24/24 | 24 confirmations | 1.06% |
| 9% low plus wrong slot | 24/24 | 24 alarms | 0.95% |
| 9% low plus rough locations | 24/24 | 24 alarms | 1.13% |
| 9% low plus wrong zero | 24/24 | 24 alarms | 1.02% |

Across [2,358 motion records](../../reve/evidence/mirrored-episodes.csv.gz) including selection and challenges, 117 reached the 8 A command cap. Peak phase current reached 8.65 A. No simulated 12 A truncation occurred. The fit can still use clipped intervals because it receives the observed current. Four point eight seconds of input data exclude all setup, resetting, repinning, settling, and independent support checks.

## A wrong mass is algebraically indistinguishable

A nominal 200 g mass that actually weighs 220 g multiplies the recovered scale by 1.10. Pair it with a 0.91 coefficient and the product is **1.001**. Every [such test](../../reve/evidence/mirrored-trials.csv.gz) reported 0.991 to 1.018, inside the acceptance band. Independent mass verification remains necessary. A 20° tilt of the shaft out of horizontal instead contributes a factor of cos²(20°), about 0.883. This differs from rotating the carrier within its vertical plane, which the estimator handles.

A heavier mass alone, 4% timebase error, shaft tilt and unaccounted inertia each falsely implicated all 12 sound scales in their challenge. Added contact and too little separation yielded 12 unresolved cases each. Time-varying scale raised 12 alarms, but no single constant estimate recovered the whole variation. Do not replace a steady torque calibration, offset measurement or independent stop with this check.

A future unpowered metrology study should check whether a captive mass can slide without changing the inertia of anything else. Retention, loss of power with the weight above the pivot, out-of-plane motion, shaft compliance and sensor time synchronization require explicit review. The fixture is a simulated idea. There is no approved physical procedure.
