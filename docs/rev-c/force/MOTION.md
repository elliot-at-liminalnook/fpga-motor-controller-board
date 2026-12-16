# Keep the support loads out of the contact reading

**The force sensor can report a grip even when the finger has missed the object.** Gravity acting on a 5 g pad alone can add or subtract 5 grams-force (gf) as the hand turns. Estimate that load from a nearby accelerometer. Separately account for how the entire moving finger bends the drive spring. The [counterweight comparison](RETURN.md) tests a mechanical way to reduce this second problem.

## The same finger needs two mass estimates

The [moving platform](../../../revc/force/inertial.py) rotates in a plane. Both the hand and the object fixture move together. The positive x direction closes the finger. A positive base acceleration in that direction pulls the load back. A downward pointing finger feels the opposite.

At a point (x, y) measured from the rotation centre, the local x accelerometer should indicate

```text
a = g sin(angle) + translation − angular acceleration × y − angular speed² × x
```

The [physical finger](../../../revc/force/bench/axis.hpp) includes the extra distance that the sliding carrier and cover move in x. The simulated bridge sees the cover reaction plus the force needed to accelerate any mass on the far side of the bridge. For example, if 5 g sits beyond the bridge and the whole assembly weighs 12 g, subtract the equivalent of 5 gf from the upward reading. The transmission still has to lift 12 g.

The [compensator](../../../revc/force/bench/gravity.hpp) filters a separately sampled acceleration. It multiplies by the first mass to correct the raw reading and by the second to estimate the extra pull on the drive. It predicts the change in extension of the nominal nonlinear spring for this extra pull. The reference advances by this distance with a speed limit of 8 mm/s. The controller compensates motion of the base. It retains local acceleration of the pad in its feedback because the [placement tests](PLACEMENT.md) showed that this can prevent a bounce.

## When the finger points up, gravity looks like contact

The [first comparison](../../../revc/force/evidence/motion.csv) uses 12 electrical and mechanical variations on 2, 10 and 30 N/mm fixtures. Each starts in a horizontal pose and tries to touch at 1 gf, grip at 4 N, lighten and release. The finger also requests an extra 0.25 gf during both light phases and 1 gf during the strong phase. The contact target at a strong grip is about 408 gf per finger.

| Motion and controller | Continuous contact | All nine holds within ±0.25 gf | Also apparent steps and cycle |
|---|---:|---:|---:|
| Up, previous controller | 0 | 0 | 0 |
| Up, correct reading and spring | 12 | 12 | 12 |
| Down, previous controller | 12 | 0 | 0 |
| Down, correct reading and spring | 12 | 12 | 11 |
| Slow turn, correct reading alone | 12 | 10 | 0 |
| Slow turn, correct both | 12 | 12 | 4 |
| Fast turn, correct both | 12 | 4 | 0 |
| Vibrating base, correct both | 12 | 7 | 6 |

All rows have 12 cases. Up and down use a 340 ms turn around the pad. Without correction the downward turn reached 12.92 gf at the first touch in one case. Each hold checks every 50 µs frame of the last 45 ms. During motion even a small change in the baseline can hide a real step. The final column checks the change in **actual force** relative to the preceding and following holds. It requires both comparisons within a quarter of the requested step, a light first touch, uninterrupted contact, no excessive squeeze or recorded overload and complete release. This screen does not check the 8 mm travel budget or compare to paired no-step trials.

## The accelerometer has to see the same motion

The two turns use angle = amplitude × sin³(2π × frequency × time). The slow case uses 55° at 0.45 Hz and the fast case uses 35° at 1 Hz. The slide origin sits at (12, 58) mm. The separate vibrating case translates with a 1.3 m/s² peak at 4 Hz. At the fast reversal, a 3 mm difference in y alone changes acceleration by up to 0.217 m/s². For 6 g at the pad, that is 0.133 gf.

The [sensor placement comparison](../../../revc/force/evidence/mirror.csv) uses the fast turn. The numbers below are medians of each trial's largest error in the nine windows. The second column isolates the residual base term. The third includes the entire closed loop. The controller has a nominally calibrated pressure bridge in this study.

| Reference | Residual base load | Actual grip error |
|---|---:|---:|
| At the rotation centre | 2.49 gf | 2.47 gf |
| Same, add a measured turn rate and inferred angular acceleration | 0.151 gf | 0.275 gf |
| Two local accelerometers, symmetrically placed | 0.059 gf | 0.196 gf |
| Same pair plus an opposed drive mass | 0.059 gf | 0.082 gf |

The controller averages the two aligned readings, one at each side of the slide origin, 1 mm away in x and 3 mm in y. The angular contributions cancel their **placement errors** to first order. They still include the true acceleration at the origin. The correction projects forward 2.3 ms using a two-pole, 90 Hz estimate of the rate of change. This covers a modeled 0.4 ms input lag, about 0.5 ms waiting for a sample and transmission, and 1.74 ms at the extra 90 Hz filter, less about 0.3 ms in the pressure channel. Limit extrapolation to 1 m/s². The unpredicted pair reached 0.311 gf median worst grip error with the slower 27 Hz spring correction. The predicted pair uses 45 Hz for spring correction. These two changes were tuned together.

## Where a physical test could overturn the result

The [source register](SOURCES.md#motion-compensation-and-return-guides) identifies the accelerometer and gyroscope parameters. The [tests](../../../revc/force/tests/test_motion.py) differentiate an independent Cartesian trajectory, compare force and impulse at each mass, reconstruct the sampled predictor and check that future readings cannot change earlier outputs.

- Model the accelerometer as a 1,600 Hz instrument, 400 Hz one-pole input filter, 50–250 µs delivery and ±2 g range. Include noise, quantization, scale and cross-axis errors up to 1%, mounting error up to 1.5°, offsets up to 20 mg of acceleration and temperature effects. These are test ranges. Some use typical values and others are assumptions. The gyroscope comparison uses a 2,000 Hz update, a 300 Hz filter, backward differences after 75 Hz smoothing and lever errors up to 0.5 mm.
- Fit the closing direction and offset from eight indexed orientations, each with up to 0.12° placement error. The second fit uses 100 ms simulated weighings of the unloaded pad and includes 0.01 gf random placement error in addition to converter noise. The drive estimate assumes parts weighed within 3% plus 0.1 g. The ideal comparison supplies exact masses and true acceleration at the base of the slide. Exclude it from deployable candidates.
- Measure installed transfer functions and mounting motion before trusting these delays. The simulation constrains out-of-plane motion, ignores housing flex, and assumes a balanced rotor. It does not establish reliability under shocks, temperature gradients, a slipping load or a failed acceleration reference.
