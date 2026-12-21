# Require the same task before comparing motor and controller combinations

**Reject incompatible combinations early.** This experiment screens electrical feasibility and the burden on current sensing. It cannot approve a product. Use the first [E1 rules](EVALUATION.md) and preserve every infeasible cell. Motor labels supply the inputs. Keep additional engineering assumptions visible. Evaluate selected candidates later with a closed loop and real protection logic.

## Compare six motors at the same output

The [ODrive phase tables](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) specify voltage and current conventions. Use their peak-phase torque constants directly. For a balanced motor, the voltage between two open motor leads has peak magnitude equal to motor speed in radians per second times twice the torque constant divided by √3. Keep the 1.5 factor in copper heating. Assume equal phase inductance along both magnetic axes when only one number is available.

Use [C's P, arm and H mechanisms](../../revb/profiles.json) as benchmarks. Replace the motor and use one of 1, 2, 4, 6, 8, 9, 10, 11, 12, 14, 16, 20 and 24 to one reductions. Retain the study's efficiency for externally geared axes and assume unit transmission efficiency for direct drive. The wheel only goes direct. Keep its 110 rpm rating and the 3,000 rpm servo rating as separate comparisons. A bare motor's missing speed limit remains unresolved. A small joint might meet the electrical task with a motor too large to carry. Report mass where available.

| Fixture | Hold at rest | Short peak at speed | Test speed | Fine joint change |
|---|---:|---:|---:|---:|
| Small | 0.28 N·m | 0.70 N·m | 2 rad/s | 0.00070 N·m |
| Arm | 3.20 N·m | 9.60 N·m | 5 rad/s | 0.0080 N·m |
| Heavy | 17.28 N·m | 34.56 N·m | 12 rad/s | 0.0288 N·m |

First screen motor current at the required magnitude and voltage at 90% of ideal linear modulation. Include an illustrative 5 mΩ controller and lead path per phase. Use six, nine, ten and twelve cells. Minimum rail is 2.9 V per cell with another 5% drop. Maximum rail is 4.2 V per cell. These are controller supply hypotheses, never a motor insulation or bearing-speed rating. Require no field weakening. Keep current comparisons to free-air and forced-air ratings separate. A 3 s peak by itself establishes neither remaining duration from a hot start nor a stationary hold.

For the second challenge increase resistance by 30%, reduce torque per ampere by 10%, retain 55% of nominal inductance and take 10 percentage points off external transmission efficiency. This combined test explores an unfavorable environment. It is independent of supplier tolerances. Report separate high-flux and high-inductance voltage stress in the later controller tests.

## Verify the switched waveform as well as the average

Use C's [within-cycle solution](../rev-c/WINDING-CYCLE.md) at full bus voltage for 15, 20, 40, 60 and 100 kHz and a fine change at speed. Keep the zero-current, standing, moving and short-peak cases distinct. Recalculate the peak including ripple and report the largest loss in observing the small change. Record voltage, current, motor winding heat and the lowest nearby gear clearing each test. These rates represent research choices. A specific drive may restrict rates, duty and measurement timing further.

Compare against an ideal stage sized to the [C current goals](../../REQUIREMENTS.md). Screen the 2 / 5 A small stage, 10 / 30 A arm stage and 30 / 60 A heavy stage. Compare H winding peaks against the earlier 72 A example independently. Treat each switching transient above a phase rating as a reason to investigate the waveform. Average phase amplitude and instantaneous switch stress are distinct. Use a second numerical check on selected points before using the result. No profile can grant current from an estimate of rotor speed.
