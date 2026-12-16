# Measure acceleration 5.8 mm behind the end of this forearm

**The elbow can check whether the hand really touched something.** On the simulated arm, subtracting the effect of motion from output torque separated a 2 N contact report from a false report. During the fast lift, moving the accelerometer only 5.8 mm to the wrist caused a false contact warning in all 64 instrument trials. The best position depends on the mass distribution.

This is an independent check for a substantial push. Even with the preferred placement, typical free-motion errors of 0.03–0.05 N correspond to roughly 3–5 gram-force. The [fingertip](ENCOUNTER.md) still needs its own sensor.

## One point accounts for rotation and translation

The sensor must sit where its reading represents the inertial torque of the whole forearm. Imagine a point mass at distance *r* from the elbow. Its tangential acceleration equals the acceleration of the pivot along that direction plus *r* times angular acceleration. A tangential accelerometer includes the opposing effect of gravity. The centripetal term points along the link and exerts no moment about the elbow.

Add the moment of each piece of the forearm. Define *H* as the sum of mass times distance and *I* as the sum of mass times squared distance. With these definitions, a single sensor at *I / H* measures exactly the acceleration needed for the rigid planar model.

~~~text
motion torque     = H × acceleration at the pivot + I × angular acceleration
measurement point = I / H
external moment   = measured output torque − H × specific acceleration there
equivalent push   = external moment / 0.16 m
~~~

The point is the [center of percussion](SOURCES.md#elbow-motion-and-independent-contact-evidence). Its distance from the pivot follows from the empty link, installed finger hardware and wiring. For the regional controller example, *H* is 0.161984 kg m and *I* is 0.024975 kg m². The point lies 154.18 mm along the 160 mm lower link. Mounting controllers at the hand moves the point to 156.34 mm. The one-finger arrangement moves it to 145.08 mm.

Measure torque transmitted into the forearm **after both drive and backup paths join**. Gear friction, brake torque and motor acceleration make a current estimate inadequate here. Carry a separate check on either load path if their common structure can fail. Keep the independent support mechanically intact.

The result gives the force perpendicular to the lower link at the assumed lever arm. A resisting couple of 0.48 Nm gives exactly 3 N equivalent with the hand in clear air. A force through the elbow axis can give zero. The method cannot identify the contact point or recover the complete force vector.

## Independent reconstruction checks the mechanics

The [instrumented arm](../../../revc/force/percussion.py) runs the existing two motor programs, switched electrical model and six-coordinate [mechanism](../FLEX-ARM.md). It integrates both transmitted torques. It derives acceleration from changes in Cartesian velocity at distinct material points. It compares the resulting estimate with a separate integral of the actual wall force projected onto the link tangent.

The 55 cases include all 41 prior trajectories and retain all 48,241 archived rows. The check starts once the external fixture releases at 12 ms. The [ideal reconstruction](../../../revc/force/evidence/percussion.csv) missed a trial limit of 0.1 mN once. The error reached 0.118 mN in `local_fast` at frame 1,215, after the shoulder stopped at 531. Repeating the observation at 2.5 µs intervals reduced this discrepancy to 0.0066 mN with identical arm motion. See the [convergence records](../../../revc/force/evidence/elbow_convergence.csv). The main sensor studies keep the coarser observation and its delay.

## Timing calibration mattered as much as placement

Each calculation uses a torque bridge and an accelerometer. The time each one measures can differ even when the computer receives both together. One 50 µs shift in an otherwise exact fast lift produced a false force up to 6.70 N.

The [instrument model](../../../revc/force/elbow.py) predicts unloaded output torque from the last six acceleration samples and a constant offset. It learns those coefficients in a separate empty 97 ms rise and return. It then freezes them. Each held-out move produces a new stream of measured inputs. The detector averages two consecutive residuals and flags either sign above 1 N. This is a proposed screening threshold.

| Simulated fast lift in free space | Worst apparent contact | Instruments above 1 N / 64 |
|---|---:|---:|
| Nominal mass and time | 5.70 N | 63 |
| Learn gain and offset | 5.58 N | 63 |
| Learn relative timing as well | 0.57 N | 0 |
| Mount at wrist and refit | 1.57 N | 64 |
| Omit backup torque and refit | 5.22 N | 64 |
| Timing changes another 5 µs after fitting | 0.67 N | 0 |
| Timing changes another 25 µs | 1.72 N | 64 |
| Local vibration, 0.05 g peak at 550 Hz | 1.00 N | 1 |
| Local vibration, 0.15 g peak at 550 Hz | 1.92 N | 64 |

The [trials](../../../revc/force/evidence/elbow_grid.csv) vary instruments on common trajectories. The table shows the worst absolute two-sample mean. One sensor placement had no false reports in this set. The count does not predict a field failure rate. Keep the independent [real wrist comparison](WRIST.md) in view. Unmodeled vibration can outweigh electronic noise.

An unannounced 250 g payload produced up to 6.72 N apparent contact in an empty sweep. Accounting for the known mass reduced that result to 0.49 N. [Separating payload from a pull](LOAD_OR_PULL.md) uses a second measurement to test the assumption.

## This observation arrives after some legitimate reversals

On a 24 mm obstacle with the short stroke, the 64 timing trials took a median 463 µs and up to 529 µs from the start of the first 50 µs interval containing contact. The controller had already called for a retreat in 37 of those trials when confirmation arrived. During the fast stroke, the first contact report arrived within 50 µs. None of the 64 independent estimates was ready by then.

Keep a common time base and validate sensor response under motion. A 375 µs alignment reduced median root mean square error over the short stroke after contact from 0.354 to 0.086 N. That comparison estimates the past force. In the fast stroke the present-time error was 6.22 N. The [independent veto experiments](EFFECT.md) check the consequences of that delay.

## Instrument assumptions and cost

- A [TDK ICM-42688-P](SOURCES.md#elbow-motion-and-independent-contact-evidence) model samples at 8 kHz and ±16 g. It uses 2,048 counts per g, 65 micro-g per square root hertz, 2,204.6 Hz noise bandwidth and a 2,096.3 Hz first-order response with 0.2 ms nominal total delay. The simulation varies sensitivity by ±0.5%, offset by ±20 milli-g, the pole time by ±10% and added lag by ±25 µs.
- A 25 Nm full-scale bridge produces an assumed 10 mV with a mechanical pole at 4 kHz ±30%. The ADS131M06 model uses gain 64, 1.69 µV root mean square noise and the response of three successive 125 µs averages. It varies sensitivity by ±0.3%, torque offset by ±0.010 Nm and relative conversion timing by 0–50 µs. Both channels have approximate noise correlation.
- The mounting uncertainty is ±0.5 mm and ±0.01 rad. Both signals incur another 50 µs to use complete simulation intervals. Transport takes 15–35 µs. The sensor phase varies by a sample. The experiment assumes stable paired cadence and a running sensor. The [device draws](../../../revc/force/evidence/elbow_profiles.csv) and [traces](../../../revc/force/evidence/elbow_traces.csv) preserve these assumptions.
- The earlier [installed budget](../../../revc/reference/install-budgets.csv) allows $95 and 55 g for the arm load sensor and attachment. At the single-unit price examples in [sources](SOURCES.md), one accelerometer and a dedicated converter would add $14.42. A second accelerometer brings the addition to $19.28. Do not count a shared converter twice. The $95 allowance has no qualified high-bandwidth transducer behind it. Strain design, mounting, calibration, local processing and robust paired acquisition need a fresh estimate before relying on this cost.
