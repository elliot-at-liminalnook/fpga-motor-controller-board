# Learning the load beats refining the winding in the same simulated motor

**Personalize control to the mechanism, then check the price in current.** All 48 confirmation movements tracked better with acceleration and drag correction. The 95th percentile position error fell from 4.61° to 0.34°. Total winding-model loss rose 16.1%. The D5065 hit its commanded limit with every heavier load. Make the timing of the motion configurable before promising precision.

[Protocol](SPIN-TEST.md) · [Rotating bridge](../../reve/lab/shaftmotor.hpp) · [Recorded cases](../../reve/evidence/spin-motion.csv) · [Six histories on three motors](../../reve/evidence/spin-history.csv.gz)

## One machine supplies both the setup and the motion

Start with the [independent review](INTAKE.md). Use the fitted voltage map, shaft direction, encoder offset, mean effective resistance and mean inductance of the connected device. For the three equal-axis model families, use electrical decay compensation in the discrete 3,150 Hz current law. The [field controller](FIELD.md) executes at 20 kHz, the bridge switches at 60 kHz, and the 2 kHz position loop makes one request every ten current periods. The operating timer uses 480 MHz, distinct from the modeled pulse station. The setup identifier itself cannot guarantee physical continuity across the change.

Rotate an attached inertial load with sliding friction, speed-dependent drag, cogging and a bearing bias. Capture the most recently reported position and ten successive measured current updates, with a harmonic correction from the observed rotor map. Align the effective torque interval by 250 µs in the host. Use the [14 ms fit and 9 Hz adaptation](DYNAMICS.md), then change the trajectory. The controller receives measurements and the current scheduled point only. Independent simulated travel, speed and current limits truncate violations.

[33 setups](../../reve/evidence/spin-startup.csv) produced 396 complete 800 ms runs, six per setting. Keep 24 setups unseen until confirmation, eight per motor with both inertia settings. Each completed run contains 16,000 current updates. The difference between delivered electromagnetic work and independently integrated shaft work was below 1.70 µJ in confirmation. Both use the same electromagnetic motor model. This checks integration consistency at these speeds.

## A torque request cannot substitute for all the sensors

With [time-aligned observations](../../reve/evidence/spin-estimation.csv.gz), 47 of 48 estimates met both the 5% inertia and 10% sliding-friction checks. All 48 had acceptable fit diagnostics, so one miss looked credible. Using raw quadrature current without the magnetic correction met both in 42. Using the current command at the same alignment met both in 46, with median drag error of 18% versus 7% from measured current. Using the full estimator but ignoring timing recovered only 42. The [two-setting scale](../../reve/evidence/spin-mass.csv) stayed within 1.56% across 24 ordinary pairs. Its wrong-placement failure still applies.

## Separate accuracy from saturation

Measure true angular error against the new trajectory, root mean square over each record. A milliradian is about 0.057°. Report the 95th percentile across the 48 records. No motion stopped and the bridge never clipped its commanded voltage in this set.

| Controller | Median error | 95th percentile | Reached 8 A command | Highest phase current |
|---|---:|---:|---:|---:|
| Catalog winding and fixed gains | 45.90 mrad | 80.46 mrad | 8/48 | 8.46 A |
| Fitted winding and fixed gains | 45.89 | 80.50 | 8/48 | 8.47 A |
| Plus learned gains | 27.41 | 35.14 | 8/48 | 9.01 A |
| Gains and acceleration correction | 7.29 | 25.16 | 10/48 | 9.01 A |
| Gains and both corrections | 5.38 | 5.98 | 10/48 | 9.02 A |

The catalog comparison changes only the winding coefficients. It still uses the fitted magnetic map. The 8 A limit applies to the commanded force-producing component. Ripple, tracking and vector orientation can make phase current larger. The separate 12 A truncation stayed inactive. The high-accuracy policy spent 530 service samples at the command limit versus 325 for fixed gains. It clipped on eight outer-position D5065 and two outer-position D6374 motions. It also ended with speeds up to 0.754 rad/s. Reaching the last commanded point does not establish safe stopping.

## What the test leaves out

These are synthetic assemblies under an assumed independent service authorization. The rotation model averages the actual three leg resistances, holds inductance constant, approximates a fixed 12 V supply and uses fresh service noise. It shares the captured motor and rotor map with the winding study. The moving converter includes separate gain and bias assumptions. Both settings restart from rest with the same analog draws for paired comparisons. Angle is inferred from the rotor observer. Encoder transport faults, packet loss, loss of support, high-current saturation, evolving temperature, compliance and changing contact remain separate challenges. The [three-setting test](MIRROR.md) changes gravity and fixture geometry.
