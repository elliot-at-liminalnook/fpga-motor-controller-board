# Learning the mechanism improves position control, even with a poor motor model

**Use a short reversing motion to estimate inertia and friction where a supported service fixture is possible.** In 72 confirmation simulations the simplest controller with learned acceleration and friction cut the 95th percentile position error from 83.46 to 5.89 milliradians. All five policies reached the allowed command on some mechanisms. The [spinning test](SPIN.md) checks how much survives a much more detailed drive.

[Question](DYNAMICS-TEST.md) · [Selection rules](WINDOW-FIT-TEST.md) · [Estimator](../../reve/controller/dynamics.py) · [Local control](../../reve/controller/lesson.h)

## Match the sensor clocks before fitting friction

Inertia is the rotational equivalent of mass. Twice the inertia takes twice the torque to produce the same angular acceleration. Drag grows with speed in this model. Sliding friction changes sign with direction. Fit the current-derived motor torque to four terms, inertia times acceleration, drag times speed, sliding friction times direction and a constant. At rest, static friction can react with either sign. Omit windows near reversals and require both directions. Neither the currents nor this estimate measure external load force.

The reduced drive has a 120 µs current response, a 14-bit encoder with manufacturing distortion and random noise, dry friction, periodic motor torque variations and finite travel. An executable 2 kHz position loop receives scheduled angle, speed and acceleration. The simulator advances mechanical state every 50 µs. An angle reading estimates the shaft 160 µs earlier. The torque average combines 90% of the next half millisecond with 10% of the preceding half millisecond. Its effective time is 200 µs later. Align the records by **360 µs** during offline fitting. The local controller has no future samples.

Moving a derivative onto a smooth weighting curve avoids differentiating a noisy angle twice. For time u normalized from −1 to +1, the weight (1−u²)⁴ and its slope vanish at the ends. Use integration by parts, correct the discrete second derivative to reject a constant and normalize the response to a known quadratic. Fit overlapping windows every 4 ms on the first 68% of each 800 ms record. Validate on disjoint later data. Estimate the speed sign from the smoothed position with extra checks on both sides. Three rounds of least squares reduce the influence of unusual residuals. This assumes one rigid axis with no sustained changing contact.

We drew on [Bortz, Messenger and Dukic on weak derivatives](https://arxiv.org/abs/2302.13271), a [variable-acceleration inertia study](https://www.mdpi.com/1996-1073/14/1/166) and [MathWorks' controlled motor experiment](https://au.mathworks.com/help/simscape-electrical/ug/parameterize-a-pmsm-from-measurements.html). Our independent implementation omits the WENDy errors-in-variables method. [Source records](../../reve/reference/dynamics.tsv) identify the scope.

## The timing error looks like physical drag

[Selection](../../reve/evidence/disk_cases-choices.csv) chose the 14 ms **radius**, a 28 ms full window. Compare 12 new draws each of the D5065, D6374 and M8325s models at two inertia settings. A fit must have acceptable diagnostics and recover both inertia within 5% and sliding friction within 10%. The last column shows a separate median absolute relative error in speed-dependent drag.

| [Confirmation method](../../reve/evidence/disk_cases-fits.csv) | Corrected delay | Both out of 72 | Drag error |
|---|---:|---:|---:|
| Smoothed integrated derivatives | 360 µs | 71 | 7.6% |
| Same method | 0 | 42 | 56.3% |
| Same method using the commanded torque | 360 µs | 65 | 21.6% |
| Local cubic polynomial, same window | 360 µs | 34 | 34.5% |

A finite-difference baseline can also benefit from a shorter window. At 8 ms, the cubic method recovered 55 of 72 on selection versus 34 at 14 ms. That is a separate selection result. [Halving the plant step](../../reve/evidence/disk_cases-steps.csv) on 72 ordinary and disturbed records changed position by at most 0.108 milliradians and relative inertia error by at most 0.133 percentage points. No admission changed.

## Accuracy and current headroom trade places

The second motion changed all three frequencies. At each tick the controller applies feedback and optionally anticipates the current needed to accelerate the load and overcome friction. Limit that contribution to 70% of the available command. Use error in true shaft position, root mean square over a record. Use how often the 8 A command clips, separately from the 12 A simulation stop.

| [Policy on unseen assemblies](../../reve/evidence/disk_cases-tracking.csv) | 95th percentile error | Runs clipping | Samples clipped |
|---|---:|---:|---:|
| Fixed feedback | 83.46 mrad | 11/72 | 404 |
| Learned gains | 31.98 mrad | 12/72 | 1,159 |
| Gains and drag correction | 28.18 mrad | 12/72 | 1,462 |
| Gains and acceleration correction | 19.73 mrad | 12/72 | 471 |
| Gains and both corrections | 5.89 mrad | 12/72 | 504 |

The fixed policy had the fewest clipped samples on [selection](../../reve/evidence/disk_cases-gains.csv). Among adaptations, the 9 Hz acceleration-only setting clipped least. Keep both corrections for further accuracy tests and reduce speed on demanding trajectories. A 9 Hz parameter specifies the proposed response in a simple rigid approximation. It does not guarantee closed-loop bandwidth.

## A wrong slot hides a wrong sensor

If the measured torque is 9% low then inferred inertia should be about 9% low. Compare the change in fitted inertia when a total of 200 g moves from 15 to 55 mm. The predicted change is 0.000560 kg m². Require agreement within 3.5%, reserving 1.5 percentage points of the 5% screen. [All 36 confirmation pairs](../../reve/evidence/disk_cases-pairs.csv) agreed. All 24 low readings alone raised alarms in the challenge.

**Moving the outer mass 2.7 mm farther masked all 24 low readings.** The slot error adds about 11% to the true inertia change. Multiplying by 0.91 gives almost exactly the assumed reference. Separately, ±1.5 mm of positioning variation falsely accused 12 of 24 sound scales. Disturbing the load, moving it during a run, adding spring stiffness or reversing the encoder yielded 24 unresolved pairs each. The next [three-position test](PARABOLA.md) removes the need to know the radii.
