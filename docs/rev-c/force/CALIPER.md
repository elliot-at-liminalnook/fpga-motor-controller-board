# A light stroke can measure taper before a stronger grasp

**Use the changing gap between two fingers to check the slope of a smooth, robust part.** In 18 simulated grasps with unfamiliar surface angles, a brief slide improved the number of accurate lifts from 9 to 15. Supplying both angles exactly also gave 15. The light scan can miss parallel tilt altogether. A curved surface can make it confidently wrong.

## Measure width twice with the existing motor encoders

Picture a glass with straight sides that widen toward its rim. Slide both fingers up by 3 mm at 1 gram-force (gf), measure the opening, then slide back. An object can move sideways while both fingers are touching it. Its motion adds travel on one side and subtracts the same amount on the other. The sum still measures the change in width. A one-degree symmetric taper changes the width by about 105 micrometres over this stroke.

The hand reads each motor's position and measured pressure during three 50 ms intervals. It compares the middle measurement with the mean of the other two to cancel a constant rate of drift. It subtracts an estimated 6 micrometres per millinewton of changing pressure from travel. Each move takes 270 ms. Three pauses of 110 ms bring the extra time to 870 ms. The controller uses this estimate only after all the readings and a 4 ms allowance. Every earlier frame must match a run with the correction disabled.

The estimator declines if the three indicated levels leave 0.5–1.5 gf, the indicated closure moves more than 12 µm between start and return, or the inferred taper reaches 6°. The independent check requires continued physical touch, peak contact no higher than 1.5 gf, no denied grasp and no object lift over 0.01 µm during the sweep. The modeled surfaces allow sliding. A finish that scratches, a loose skin, a fragile item or an object that can tip needs separate treatment. The [published haptic experiments](SOURCES.md#a-sliding-finger-can-measure-shape-within-a-limited-range) also show that the fingertip determines which features it can resolve.

## Each motion catches a different mistake

The stroke measures half the sum of the two tangents. Two parallel faces give zero, even if both slope away from vertical. The [squeeze test](PROBE.md) can detect that tilt. It also confuses a hidden change in wrist height with taper. The combined estimator uses width for taper and subtracts the two changes in vertical reaction to find parallel tilt. That subtraction removes a common height error to first order when the pressure changes match. It still needs the flat calibration from the squeeze test.

The [moving cases](../../../revc/force/evidence/caliper.csv) use the [inclined lift criteria](INCLINE.md). For each of 18 pairs of simulated fingers, draw a parallel tilt and a taper between −1.5° and +1.5°. Add them at the left finger and subtract tilt from taper at the right. The 3 mm light stroke kept contact between 0.802 and 1.133 gf. Each pad slid about 6 mm in total. The shorter 1 mm stroke took 465 ms and gave 15 accurate lifts, with a larger 95th percentile taper error of 0.052° versus 0.020°.

Use **both motions** on every row below. Only the estimator changes. The combined movement adds 1.455 s. The pressure error column gives the 95th percentile of each trial's largest error in average pressure across three settled plateaux, including failed grasps. The six cases in the last column repeat just the heavier objects with 1 µm of hidden vertical motion during the squeeze.

| Estimate used | Pressure and task passed | Pressure error | Worst-side angle error at the 95th percentile | Heavy cases with hidden motion |
|---|---:|---:|---:|---:|
| Horizontal only | 9/18 | 3.310 gf | 2.143° | Not run |
| Change of width alone | 15/18 | 0.309 gf | 1.133° | 5/6 |
| Squeeze alone | 15/18 | 0.199 gf | 0.064° | 0/6 |
| Combined | 16/18 | 0.169 gf | 0.045° | 6/6 |
| Exact angles supplied | 16/18 | 0.223 gf | 0° | 6/6 |

All 18 changed average pressure correctly in each nominal comparison. The [weight transfer test](SETDOWN.md) addresses the two failures with 10 g parts. They rose about 19 and 20 µm before the scheduled ascent. Returning the hand to its original height left them above the table when the grip started to open. Only seven of 18 combined trials held both fingers at the same absolute target. Errors can cancel between the estimated angle and pressure gauge. The lower average error with fitted angles does not establish superiority over perfect geometry.

With equal stiffness in both directions, every squeeze estimate was rejected. The combined policy fell back to width alone and met the average goal in six of six. With the human-inspired [partial slip model](TRACTION.md), the same fallback passed five of six. These successes establish average control in those cases. They provide no evidence of accurate knowledge of each angle. The 95th percentile individual angle error remained about 0.93°.

## The direction changes again during pickup

The [circle calculation](../../../revc/force/curvature.py) shows why accuracy on a flat part cannot establish a universal rating. It isolates geometry. The example holds a 230 g object at 4 N per side with equal shares of the weight. At first contact the faces are vertical. Under load the surface moves up relative to the centre of the object by 0.23 mm, a representative change after a [lift](HOIST.md). The normal force acts perpendicular to the surface at that new point.

| Radius of outward curve | Error using the 3 mm stroke on one side of the contact | Error using the initial tangent | Error using a fit at three heights and the new position |
|---|---:|---:|---:|
| 30 mm | +5.38 gf | −0.89 gf | +0.002 gf |
| 100 mm | +1.51 gf | −0.27 gf | below 0.001 gf |
| 500 mm | +0.29 gf | −0.05 gf | below 0.001 gf |

The first three rows assume exact observations. The third estimate fits a parabola through the closing travel at −3, 0 and +3 mm. It evaluates the slope at the shifted contact. The [static stress test](../../../revc/force/evidence/curvature.csv) adds errors in measurement and motion. For each signed radius it varies the starting angle by ±1.5°, the contact shift from 0.12 to 0.36 mm, the motion scale by ±1% and the estimated shift by ±30 µm. The program repeats 8,192 draws per case. It adds independent Gaussian errors to the half-closure readings. These widths come from assumptions.

At 30 mm outward radius, the three-point fit gives a 95th percentile absolute error of 0.138 gf with 1 µm standard deviation in half closure. At 4 µm it misses the entire quarter-gram allowance with 0.259 gf of geometric error alone. The full dynamic simulator uses fixed angles. Rolling, changes in contact area and rotation could invalidate a curve fit. The three-height technique remains a proposal.
