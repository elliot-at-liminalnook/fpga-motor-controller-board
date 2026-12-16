# Shared motor calibration helps on new pushes and still makes false contact look plausible

**Keep a load signal at the finger.** In an independent replay of published robot data, a simple model that shares one current conversion across four drives beat a small neural network on each omitted push direction. It also saw 0.54 N of mean absolute error per component on one free-air motion pair. For scale, 1 gram-force (gf) is 0.00981 N. Use these estimates to anticipate effort, check gross consistency or choose an approach speed. Do not treat them as permission to squeeze.

## How much the motion reveals

The [Neural Actuation Dataset](SOURCES.md) includes 60 pairs of recorded OpenManipulator-X motions. Each pair has the same sequence of position commands at 32-bit floating-point precision. One member pushed a six-axis transducer. The other ran in free air. The actual commands alone cannot tell them apart.

For any common prediction p, the sum of the absolute errors against force f and zero must be at least |f|. On these [37,010 paired frames](../../../../revc/force/affordable/evidence/command_pairs.csv), any deterministic command-only estimator starting from the same state thus incurs **at least 0.554 N mean absolute error per component** over both runs with equal weight per frame. This holds even with the whole future command sequence. Extra timing, measured current, actual motion and information about the environment can break that ambiguity.

The open runs have no transducer reading. We assign zero external force because the authors identify them as free. The loaded runs include all sensor noise, motion and approach frames. A difference from the recorded force is not necessarily physical estimation error alone.

## Pooling helps a motor that saw little training load

Four drives of the same nominal type can constrain each other's calibration. For each pose the arm's geometry maps a three-component contact force to four joint torques. A learned empty-motion baseline predicts motor currents from the command history. We subtract this baseline and fit the current-to-torque map from training pushes. The independent fit learns separate slopes and a residual covariance. The shared fit uses one ratio of root mean squares, offsets per drive, a 75 mA error scale and a 2 N force prior centred on zero. Both combine four past and present frames total, around 51 ms of history.

During exploration, excluding sideways pushes left a yaw current slope of 183 instead of 589 mA per N·m in the matched-replay fit. The pooled version regularizes that weakly excited motor. This comparison bundles the gain fit and weighting. It cannot isolate the benefit of parameter sharing alone.

We froze [the shared estimator](../../../../revc/force/affordable/share.py) in `944ce9f` after studying the upstream **test** set. The table uses the previously unused **validation** recordings for the check. Each omitted pair means we excluded both directions along that axis from training. Other pushes still excite it. The held-out trials use the same arm. The small sample counts do not justify a population claim.

| Gauge comparison | Neural | Current linear | Separate drives | Shared drives | Shared plus exact free replay | Shared error in empty air |
|---|---:|---:|---:|---:|---:|---:|
| All directions trained, six new motions | 0.456 | 0.561 | 0.633 | 0.626 | 0.602 | 0.255 |
| Omit X, two new motions | 1.030 | 0.551 | 1.130 | 0.619 | 0.567 | 0.535 |
| Omit Y, two new motions | 0.865 | 0.818 | 2.052 | 0.742 | 0.622 | 0.367 |
| Omit Z, two new motions | 1.036 | 0.886 | 0.805 | 0.702 | 0.660 | 0.264 |

All entries are [mean absolute errors per component in newtons](../../../../revc/force/affordable/evidence/share.csv), pooling the frames of the specified recordings. The first five columns score loaded trials. Exact free replay substitutes the matching empty-arm currents for the learned baseline. This favorable repeatable-motion condition requires a separate prior run of each motion. It has no independent free-air test, since subtracting the same run would guarantee zero. We charge it no credit on an unfamiliar movement.

## New movements expose shortcuts in learned weight estimates

The payload trials use nominal weights of 200–500 g multiplied by 9.8 m/s² while supported. The SO-101 carries no load cell. We ignore missing labels outside supported intervals and separately check named empty trajectories. The neural baseline uses measured joint position, tracking error, velocity and signed effort with up to nine frames of causal history. It has 24 and 12 hidden units. Its training excludes the test and validation trajectories. We use file labels only to separate records or score them.

| Absolute payload error in N on the original test split | Linear current | Motor neural | Neural without jaw | Temperature only | Quasistatic leverage |
|---|---:|---:|---:|---:|---:|
| SO-101 repeated tasks | 0.945 | 0.484 | 0.494 | 0.195 | 1.162 |
| SO-101 lift to placement | 2.909 | 1.868 | 1.125 | 2.826 | 1.526 |
| OpenManipulator-X repeated tasks | 0.603 | 0.346 | 0.368 | 0.738 | 0.810 |
| OpenManipulator-X lift to placement | 1.102 | 0.864 | 1.053 | 2.214 | 1.469 |

Only 1.46% of loaded SO-101 frames in repeated tasks were within 1 gf for the motor neural baseline. The [temperature shortcut](../../../../revc/force/affordable/evidence/telemetry.csv) shows that recording conditions can predict payloads inside a dataset. We cannot infer the cause from these logs. The [quasistatic model](../../../../revc/force/affordable/evidence/leverage.csv) uses the published [geometry and masses](../../../../revc/force/affordable/notices/Geometry.md), a fitted zero, effort gain and direction correction on three pitch axes. It clips predicted weight to 0–6 N and averages nine frames. Independent derivatives agree with its geometry. It omits acceleration, unknown payload offset and most friction history.

These are new, deliberately small baselines. They make causal predictions from logged streams. They do not reproduce the authors' differentiable motion simulation or score our controller. See the [rebuild instructions](../../../../revc/force/affordable/README.md).
