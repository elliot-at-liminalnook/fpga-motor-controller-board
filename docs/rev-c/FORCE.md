# The joint needs its own force measurement for delicate work

**Keep the motor encoder for commutation and the output encoder for position. Reserve a separate force input close to the load.** Motor current tells us how hard the motor tries. Gear clearance, friction and acceleration change what an object feels. Two accurate position readings can still leave too much uncertainty to infer small changes in torque.

These are calculated limits and catalog examples. See the [source log](datasheet-log.md#gear-clearance-and-torque-sensing-set-different-limits) and [file identities](../../revc/reference/load-sources.csv). None of the devices has been qualified for the robot.

## Stiff gears hide small forces

At the heavy joint's illustrative 8 to 1 reduction, a 50 mA change gives 0.05 × 0.08 × 8 × 0.90 = 0.0288 N·m of estimated output torque under the nominal forward model. A gearbox twists when loaded. In principle the difference between rotor angle divided by eight and output angle tells us the twist.

The trial counts 4,096 motor positions and 65,536 output positions per turn. If each rounds by half a count in opposite directions, the difference can be wrong by 0.494 arcminute at the joint. One arcminute is 1/60 of a degree. At 7.2 N·m per arcminute, the low end of Neugart's one-stage PLE080 stiffness range, that's **3.56 N·m of uncertainty**. That is about 124 of the small steps. Calibration, shaft mounting errors, gear play and timing add other uncertainties. Averaging may reveal motion near an encoder transition. It cannot guarantee an extra bit at rest.

| Job and example reduction | Gear mass | Requested continuous / peak | Catalog continuous / maximum | Torque uncertainty from rounding alone |
|---|---:|---:|---:|---:|
| Finger, PLE040 at 10 to 1 | 400 g | 0.28 / 0.70 N·m | 4 / 8 N·m | 0.30–0.43 N·m |
| Arm, PLE060 at 8 to 1 | 900 g | 3.2 / 9.6 N·m | 15 / 28 N·m | 0.99–1.33 N·m |
| Heavy, PLE060 at 8 to 1 | 900 g | 17.28 / 34.56 N·m | 15 / 28 N·m | 0.99–1.33 N·m |
| Heavy, PLE080 at 8 to 1 | 2.1–2.2 kg | 17.28 / 34.56 N·m | 42 / 80 N·m | 3.56–4.94 N·m |

The heavy PLE060 case exceeds both listed torque values. The PLE080 alone weighs more than twice the [AK10-9 complete actuator](ACTUATOR.md) example. Industrial planetary units provide comparison points for stiffness and lost motion. Robot sizing still requires service life, duty cycle, torque and speed together, bearing forces, housing flex, backdrivability and mass. No price or availability follows from these numbers.

## More compliance conflicts with the current safety check

The [seven calculations](../../revc/evidence/planetary.csv) put one limit on each side of the spring stiffness. For the heavy PLE080 example, one small step must twist the spring by at least the rounding allowance. This needs stiffness at or below **200 N·m/rad**. The proposed encoder check rejects more than 364 of 65,536 rotor counts of disagreement. At the joint it allows about 15 arcminutes.

Assume the reference sits at the center of the play. Subtract 3.5 arcminutes for one side of the clearance, 1.30 for motion at 12 rad/s during the 31.5 µs serial read and 0.49 for rounding. To transmit the 34.56 N·m peak in the remaining angle takes at least **12,245 N·m/rad**. The screening calculation combines peak speed and effort to bound the error. It excludes transient impacts and mounting tolerance. Timing the two readings together can remove most of the speed term.

A compliant element with its own high-resolution sensor remains a candidate. It changes the available motion, stored energy, resonance and catch distance. Increasing the allowed angle error also delays detection of shaft failure or a frozen sensor. Test these together before changing the check.

## A small enough electronic noise floor still leaves sensor hysteresis

Hysteresis is the difference between readings when approaching the same load from opposite directions. The [ten signal comparisons](../../revc/evidence/strain.csv) convert the nominal small steps through a resistive strain bridge. At 5 V excitation a 50 N·m TS110a produces nominally 5 mV at its rated load. The heavy step produces 2.88 µV. At 0.1% of full scale the published zero hysteresis term is 50 mN·m. That exceeds the 28.8 mN·m step. A 6 K temperature change at the listed zero coefficient would also exceed one step without correction.

| Sensor example | Proposed small change | Signal at 5 V | Typical ADS1235 noise at 7,200 samples/s | Listed zero hysteresis |
|---|---:|---:|---:|---:|
| K6D27 equivalent torque scale | 0.7 mN·m | 2.10 µV | 0.123 mN·m rms | 1 mN·m |
| TS110a reaction torque | 28.8 mN·m | 2.88 µV | 3.7 mN·m rms | 50 mN·m |

The K6D27 represents the signal scale of a six-axis sensor. The manufacturer quotes moment resolution starting at 1 mN·m. Its six channels and calibration matrix add cost and coupling. The TS110a is a fixed reaction sensor. Its location and structural load path matter during acceleration. Neither is evidence of fingertip force accuracy. The 0.1 N finger example needs the actual lever length and contact geometry.

## The converter must fit the sensor voltage and the response time

The dual ADS131M02 at gain 128 and 3 V supply allows inputs only up to 1.2 V. A bridge excited from ground to 5 V centers both signals near 2.5 V. That fails even at zero torque. At 3.3 V supply and 2.5 V excitation the nominal voltage fits. The heavy step falls to 1.44 µV versus 1.69 µV typical input noise at 8,000 samples/s. Compare lower noise electronics, different bridge drive and remote digital conversion.

One ADS1235 per simultaneously measured channel at gain 128 can accept a centered 5 V bridge in this calculation. At 7,200 samples/s, shorted inputs and 25 °C, the first-order output filter setting has 0.37 µV typical input noise. The preceding fifth-order filter matters. With 921,600 modulator samples/s and a first reduction of 64, the two filters together center the sample 189.5 modulator ticks or 205.6 µs in the past. An [independent frequency test](../../revc/test/test_stiffness.py) compares the impulse weights to the analytic response.

Adding one conversion interval, a full 500 µs control interval and 50 µs for applying duty gives **895 µs**. This is a planning estimate for an already running converter. First conversion takes 564 µs under the data sheet conditions. Transmission, software scheduling, analog filtering, motion of the load and detection thresholds still need explicit tests. Keep startup and data validity separate. Shorted-input noise excludes cables, bridge excitation, thermal drift, sensor noise, vibration and motor switching.

Reproduce the tables with `python3 -B -m revc.stiffness` and the checking calculations with `python3 -B -m unittest revc.test.test_stiffness`. Before choosing the signal path, specify the joint geometry and load range, allowable hysteresis, installed mass, calibration method, temperature range and total response time.
