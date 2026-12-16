# A brief movement separates a weight from a pull

**With a 250 g object and a simultaneous 1 N pull, the arm estimated 250.14 g and 1.002 N after six milliseconds of changing acceleration.** Those are medians across 64 simulated instrument sets. The 95th percentile absolute errors were 6.59 g of mass and 0.054 N of force, about 5.5 gram-force. A quietly hanging arm has no way to separate the two from that torque alone.

Use this information to check a payload estimate. Keep a separate force sensor near the contact. Automatically cancelling everything the joint feels as extra weight can hide a real push.

## Rotation supplies information missing at rest

Hold a 250 g object stationary or pull down with 2.452 N. Both produce the same moment at the same reach. Accelerating the arm changes the force required to carry the mass. A constant external pull stays constant.

The [first accelerometer](PERCUSSION.md) measures motion 154.18 mm from the elbow. The unknown object sits 160 mm from the elbow. An extra accelerometer at the pivot lets us estimate the acceleration at the load even as the forearm rotates. A stationary interval from 5 to 11 ms supplies an estimate of the gravity reading. The support releases at 12 ms. There is no extra shake command.

The [estimator](../../../revc/force/estimate_load.py) fits a line to the elbow's unexplained force versus the object's measured acceleration including gravity. Its slope estimates the added mass. Its intercept estimates the sustained external force. The fit uses 48 pairs of readings from 13.5 to 19.5 ms. It refuses constant acceleration, insufficient variation, poorly conditioned equations and clipped input.

| Hidden load | Median estimated mass | Median estimated pull | 95th percentile absolute pull error |
|---|---:|---:|---:|
| 20 g | 20.00 g | 0.002 N | 0.043 N |
| 250 g | 249.67 g | 0.001 N | 0.042 N |
| 2.452 N pull only | −0.40 g | 2.453 N | 0.039 N |
| 250 g and 1 N pull | 250.14 g | 1.002 N | 0.054 N |
| 750 g | 748.51 g | 0.009 N | 0.079 N |
| 1.5 kg | 1,498.01 g | 0.008 N | 0.129 N |

A slightly negative result shows the size of the error around zero. Retain it when judging the estimator. With just the forearm sensor, the median apparent pull on a 750 g load was −0.155 N. The second sensor brought it to +0.009 N. Assuming every force came from a mass would turn the 1 N pull plus 250 g into 396 g during this motion.

## Springs and dragging cables need a longer observation

The [35 physical scenarios in simulation](../../../revc/force/evidence/cargo.csv) use an imposed force on the wrist behind the hand sensor. A spring changes the load with displacement. Viscous drag changes it with speed. The original 6 ms fit has no terms for either effect. It estimated a 250 g mass with 50 N s/m drag as 194 g and failed its prediction test.

The longer estimate integrates acceleration after subtracting gravity. It starts from rest and estimates displacement and velocity over a short, nearly horizontal motion. It fits two extra coefficients for spring stiffness and viscous drag. Over 36 ms the moving arm supplied enough variation for the following comparisons.

| Applied load law | Median inferred coefficient | 95th percentile absolute error |
|---|---:|---:|
| 500 N/m spring | 501 N/m | 53 N/m |
| 5,000 N/m spring | 4,997 N/m | 42 N/m |
| 25,000 N/m spring | 25,006 N/m | 185 N/m |
| 10 N s/m drag and 250 g | 10.00 N s/m | 0.60 N s/m |
| 50 N s/m drag and 250 g | 50.02 N s/m | 0.62 N s/m |
| 150 N s/m drag and 250 g | 150.46 N s/m | 1.38 N s/m |

The springs start with 2.5 N tension and act in either direction. A deformable object can separate, slip or have memory. These results apply to the specified linear load laws. They do not establish that an arbitrary object will yield the same stiffness estimate.

## Challenge the estimate with the next six milliseconds

A 2 N change at 17 ms fooled the simple calculation into giving a median 636 g and −1.93 N. Its residuals caught the failure in every trial. A change at 20 ms arrived just after the fit. All 64 fits looked credible. All 64 failed when asked to predict the next 6 ms. A later change at 32.5 ms passed both early tests because it had not happened yet. The 36 ms fit caught it.

A weaker drag of 10 N s/m reduced the 6 ms estimate to 238 g. It passed both checks in all 64 trials. A good short prediction can still hide a wrong explanation. Preserve the raw residual and keep checking throughout a movement.

The experiment requires a fitted mass between −30 and 1,650 g, root mean square residual no greater than 0.15 N and prediction error no greater than 0.20 N over the next 6 ms. These screens help expose model failures. They confer no motion permission. The identification uses a fresh set of 64 simulated sensor pairs, the [same unloaded calibration movement](PERCUSSION.md) and different noise draws for each trajectory. It cannot separate an added mass from a disturbance that varies exactly like that mass.

[Estimated and actual time series](../../../revc/force/evidence/estimate_traces.csv) · [All model fits including failures](../../../revc/force/evidence/estimate_load.csv) · [Rebuild](../../../revc/force/README.md)
