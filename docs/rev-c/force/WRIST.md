# A quieter wrist can hide a real push

**Keep a fast local touch sensor and an independent way to limit the drive.** Combining wrist force with turning moment reduced false tool contact on a moving robot. It also nearly erased a push through the moving tool’s center of mass. A second calculation recovered most sustained pushes. It missed almost all brief, light ones.

These are new results from [Aleksander Skrede’s public KUKA wrist recordings](https://doi.org/10.5281/zenodo.11075230) and loads added numerically. The robot, instrument and tasks differ from ours. The data test a weakness in the *method*. They do not rate our arm or imply that every wrist sensor has the same noise.

## Timing and orientation matter before adding a controller

The [24 static poses](../../../revc/force/evidence/wrist_calibration.csv) imply a 0.932 kg tool with center of mass 43.90 mm outward from the wrist. At rest, fitting how force changes with gravity gives the mass. Fitting how the three measured moments change gives mass times the three coordinates of the center. Predicting force from accelerometer readings while leaving each pose out of its own fit leaves 0.108 N vector root mean square (RMS) error, about 11 gram-force.

The data record combines an ATI Gamma force and torque sensor, an MPU6886 accelerometer and robot orientation data. We use the supplied rotation as a right multiplier on row vectors and reverse the accelerometer sign to recover gravity. After removing biases, this leaves 0.129 m/s² of vector disagreement. Reading the matrix as a left multiplier on columns gives 13.85 m/s². The calibration poses and measured rotation matrices determine the convention. The record’s gravity vector has magnitude 9.82085 m/s². Standard gravity defines gram-force separately.

The motion records include large static offsets despite conflicting descriptions in the metadata. We fit the offsets using the static data, then assume known free motion for a short initial zero correction in each trial. [The free-motion timing scan](../../../revc/force/evidence/wrist_lag.csv) minimizes centered force error at a relative shift of 6.5 ms across a −5 to 18 ms scan. Using the stated 8.416 ms gives 1.246 N compared with 1.080 N at the fit. Different measurement locations and dynamics can affect the fit. It cannot replace a clock measurement.

A force estimate using an accelerometer value stamped 6.5 ms later must wait for that value and the next sample bracketing the requested time. We charge the wait to detection, up to 10.52 ms here. The pose-only method uses the last orientation already received. It leaves 1.41 N RMS in the first free recording. An initial exploratory calculation without the zero adjustment, using interpolated pose over 0.1–6.1 s, gave 1.45 N.

## The largest error reduction came with a blind spot

A force at an assumed point produces that force and a predictable moment. Fit a linear combination of the six channels to minimize variance on free motion while reproducing all three unit forces exactly at the expected point 100 mm outward. The [coefficients](../../../revc/force/evidence/wrist_weights.csv) use the free trial and a 3% addition to the covariance diagonal to limit poorly determined weights. The direct force estimate ignores moment. The region estimate mixes in just enough direct force to keep vector gain error at or below a proposed 20% through a box 40–120 mm outward and ±5 mm sideways. The maximum occurs at a vertex by convexity. This bound covers geometry alone.

| Body-tap trial, seven readings averaged | Apparent force RMS | Apparent peak | Reading from 1 N sideways through the center, same direction |
|---|---:|---:|---:|
| Pose and force | 1.175 N | 10.71 N | 1.000 N |
| Pose and point | 0.381 N | 3.22 N | **0.014 N** |
| Aligned acceleration and force | 0.534 N | 5.77 N | 1.000 N |
| Aligned acceleration and point | 0.275 N | 4.74 N | **0.063 N** |
| Aligned acceleration and region | 0.465 N | 4.95 N | 0.822 N |

The [measured records](../../../revc/force/evidence/wrist_estimates.csv) include taps on the arm body. They are real disturbances with no intended contact on the tool. A body contact could itself be important. The third trial includes a manual push with no measured reference. Its 9.14 N RMS aligned force signal is an estimate, never an accuracy score.

## A second time scale recovered sustained loads

We [added 1 N pushes](../../../revc/force/evidence/wrist_injections.csv) to the recorded force and the corresponding moment. The assumed tool stays on its recorded path. Each of 114 tests uses one new push at a different time on the **same** body-tap record. The location and true force never enter the estimator. The first method triggers on three consecutive x readings above 0.5 N. The pose and point method caught 111 of 114 at the expected tip, zero at the center, and already crossed threshold on the other three intervals. The aligned region method caught 104 at both locations and produced 11 spurious runs, making ten test intervals ambiguous.

We then tried [two time scales](../../../revc/force/evidence/wrist_pair.csv) using the same instrument. The quick path checks the two lateral components from pose and moment over 24 readings. The slower one tests all three components of direct, acceleration-corrected force over 12 readings followed by a 35-reading running median. Either responds at four successive readings of the same component and sign above 0.5 N in magnitude. Each synthetic load includes 5 ms to rise and 5 ms to fall.

| Added load along x | Detected within 50 ms at the tip | Median time among detections | Detected through center of mass |
|---|---:|---:|---:|
| 1 N for 85 ms | 114/114 | 26.0 ms | 96/114 |
| 1 N for 25 ms | 104/114 | 26.0 ms | 34/114 |
| 1 N for 10 ms | 1/114 | 30.4 ms | 1/114 |
| 5 N for 10 ms | 114/114 | 10.8 ms | 7/114 |

**This setting used the same recording for adjusting windows and testing.** It produced zero crossings on unmodified body taps. Shifting alignment by just 2 ms produced two or five spurious events. A diagonal 1 N push near the center met the deadline only 25 times. More time helps with sustained forces. Even a successful response after the peak can be too late.

The record covers about six seconds. Samples overlap. A zero during the first 100 ms after pre-roll assumes the tool is clear. A live controller must establish that independently. Test new motions, tools and timing errors with a synchronized force reference and physical contact at different points before relying on these estimates. Two filters on one sensor share failures.

[Methods, code and source license](SOURCES.md#recorded-motion-pressure-and-slip) · [Reproduction](../../../revc/force/README.md) · [Causal estimators](../../../revc/force/wrist.py) · [Second test](../../../revc/force/wrist_pair.py).
