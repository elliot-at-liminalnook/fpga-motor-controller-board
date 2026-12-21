# Separate the motor's field pattern from the measured angle

**Keep the ordinary pass for ordinary motors.** Offer independent position checks for unusual motors and demanding output motion. A shared light-gate fixture could expose faults that look exactly like an encoder defect during ordinary commissioning. It still cannot establish the direction or scale of three voltage inputs on its own.

## The shape of the magnetic field can matter more than the encoder

In the [passive model](COAST.md), voltage integrated around a full turn gives the electromagnetic work per ampere at each angle. The original correction groups points by the position of the nearest magnet. The new [whole-turn fit](../../reve/controller/spatial.py) allows the magnets on one side to be weaker. It keeps up to four slow changes per revolution plus terms at 6, 12, 18 and 24 times the electrical frequency. It drops small or inconsistent terms and refuses a poor prediction on new turns. It clips the requested current multiplier to 0.8–1.2. The independent test applies those **ideal** phase currents to the original three phases. It never reads predicted torque back as measured torque.

The [first 448 cases](../../reve/evidence/whole-summary.csv) recovered 58/64 on each of two problems where the older approach had succeeded in zero. One had ±8% once-per-turn strength variation. The other added strong 17th and 19th voltage harmonics. With a different magnetic pitch pattern, all 54 proposals failed the angle check. For a fifth-order encoder error 24 of 52 proposals were wrong. [An independent instrument](OPTICAL.md) can sometimes resolve which effect caused the variation.

## Better rejection matters as much as better compensation

The [next 2,880 comparisons](../../reve/evidence/coordinate-summary.csv) use confirmation devices 2450–2465 at each of four pairings. They combine M83 with the AS5047-like core, MJ with the OA-like full frame, GBM with faster 12-bit sampling and N34 with the 14-bit polled model. Those are synthetic field and sensor errors superimposed on the [catalog](MOTORS.md). They share random draws by device ID across motors and methods. No measured occurrence rates are inferred.

The [combined estimator](../../reve/controller/registration.py) uses the 96-position, six-order, 50.3° setup and a separate check near 136°. It retains the original timing and validation checks. The optical map fixes shaft angle. The magnetic integral then estimates phase offset, torque constant and field variation. A discrepancy with the independently registered shaft over six orders triggers refusal.

| Challenge, 64 per row | Original good / wrong | Whole turn good / wrong | With optical angle good / wrong | Optical median torque error |
|---|---:|---:|---:|---:|
| Nominal | 64 / 0 | 54 / 0 | 54 / 0 | 0.191% |
| Unequal strength | 0 / 64 | 55 / 0 | 55 / 0 | 0.069% |
| Added field harmonics | 0 / 64 | 53 / 0 | 52 / 0 | 0.469% |
| Trapezoid | 64 / 0 | 52 / 0 | 51 / 0 | 0.406% |
| Periodic magnetic pitch change | 0 / 64 | 0 / 53 | 0 / 0 | all declined |
| Fifth-order encoder error | 30 / 34 | 30 / 24 | 54 / 0 | 0.168% |
| Sixth-order encoder error | 30 / 34 | 29 / 20 | 53 / 0 | 0.193% |
| Flexible connection to optical reference | 64 / 0 | 54 / 0 | 0 / 0 | all declined |
| Common voltage inversion | 0 / 64 | 0 / 54 | 0 / 54 | 200.003% |

Good counts satisfy both the [orientation and torque criteria](COAST-TEST.md). Wrong counts are issued settings that fail one or both. The balance are refusals. The right column is the median root mean square error of issued settings only. The baseline always issued proposals in this table. In nominal cases all ten optical refusals were M83 cases with good simulated outcomes. High spatial frequencies multiply small angle errors. At 20 pole pairs a 0.068° mechanical sample error means 32.6° of phase uncertainty in the 24th electrical term. Test filtering before adding a sensor.

Three issues prevent a universal setup claim.

1. The 48 accepted cases with a 0.0032 rad twice-per-turn shaft-synchronous optical error met the drive tests, yet **none** met the static shaft position criterion. We need separate evidence for output position and torque.
2. Even after correction, adding the simulated encoder read noise raised the 95th percentile of torque error to 2.45% on the distorted-field case. Dynamic sensing, voltage and actual feedback still need testing.
3. A wrong independent direction mark reproduced the inverted torque. A simultaneous 13% low voltage scale gave approximately 15% too much torque. The test deliberately granted prior wiring assurance in these faults. No software fit can serve as that assurance alone.
