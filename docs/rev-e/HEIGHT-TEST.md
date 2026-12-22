# Can software discover the sensor height without a measuring jig?

**Start with an estimate of height from existing signals. Challenge it with tire slip that looks just like a different mounting.** In [Balance](BALANCE.md), moving the sensor 24 cm higher on the chassis made two estimators fail all 32 tests. The gyro won over 1.8 s. That short duration gives bias little time to accumulate.

## Fit a physical parameter from slow, marked movement

Assume signed wheel counts, inertial measurements, a known wheel diameter and free rolling on level ground in an unpowered cradle. Simulate low-amplitude rocking at two rates. The experiment never requests torque or assumes that motion is safe to perform. A horizontal accelerometer on the body measures axle acceleration projected onto the sensor, plus mounting height times pitch acceleration, less the horizontal component of gravity.

Estimate the height without taking two derivatives of the noisy counts. Integrate against smooth functions that vanish with their first derivative at each end. Move differentiation onto these known functions. Compare early and late estimates and require evidence of rotation. Preserve weak excitation, slipping wheels, timing disagreement and geometry errors as negative controls. A fit alone cannot exclude a correlated movement of the axle.

## Judge the control response separately

Use new development assemblies 8300–8307, selection 8320–8335 and challenge 8350–8381. Keep the previously selected gyro-only, slow gravity and height-corrected programs as baselines. Test the original fixed 6 cm setting, the fitted height, a builder-entered height rounded to the nearest centimetre with ±1 cm reading error, and slower correction. Test whether lowering the correction bandwidth beats learning the exact height. Preserve the same outer gains and 2.7 A per wheel command limit for the height variants. Test a fixed upper bound on height if supported by physics.

Assume a stationary initial measurement. Simulate 12 s instead of 1.8 s on the same 20 N displacement challenge. Keep the 15° pitch, 0.50 m travel, positive load, traction, current and 2° recovery checks for the full interval. Score the stationary end and absolute tilt error separately. Include a constant gyro error, high placement, a mechanical departure and poor input data. Count shutdown and unavailable estimates. Require the chosen controller to preserve authority and existing monitoring requirements. Keep estimation accuracy and controller robustness separate. Do not expand deadlines or release criteria.
