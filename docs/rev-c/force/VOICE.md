# The fast actuator needs two different leverage points

**Pressure changes get through different parts of the finger as the grip tightens.** In a light touch the cushion moves easily. A small actuator can adjust pressure by squeezing the cushion. Once the backing posts carry the load, that path loses most of its leverage. An actuator pulling across the main spring then has the advantage. Keep both effects when comparing one motor with two.

## The same coil has ten times the effect in the right place

I held the motor still in a linear test fixture. The [continuous calculation](../../../revc/force/voice.py) uses a carrier, beam end, contact plate and moving coil, each with its own mass. A magnet exerts force on the coil. A rod with finite stiffness couples it to a lever. The load has stiffness 4.3 N/mm. The finger suspension is 0.082 N/mm at light touch or 14.5 N/mm on the backing. The main spring changes from 3 to 6.7 N/mm.

The numbers below are the calculated peak change in force at 80 Hz in gram-force (gf). I capped sinusoidal current at 180 mA peak and coil motion at 70% of the excursion from centre. This calculation centres each test at its operating point. A real grip consumes part of that travel. Contact must remain closed for this calculation to apply. A light preload of 1 gf cannot support a swing below zero force.

| Moving coil and mechanism | Light suspension | Firm suspension |
|---|---:|---:|
| PMT20 on the frame, lever ratio 0.045 | 0.074 | 0.276 |
| PMT20 across main spring, 0.20 | 0.317 | 1.211 |
| PMT20 vibrating a free mass on the carrier | 0.070 | 0.413 |
| PMT20 across fingertip cushion, 0.25 | 3.238 | 0.513 |
| PMT20 driving both springs, 0.115 each | 1.722 | 0.944 |
| DMA45 across main spring, 0.95 | 3.015 | 14.151 |
| DMA45 driving both, 0.60 each | 22.307 | 12.780 |
| LVCM-013-013 across main spring, 0.75 | 2.360 | 7.191 |

A lever ratio of 0.20 means a millimetre of axial spring movement drives the coil by 0.20 mm. Virtual work then gives 20% of the rod force back to that spring. For the two-path option one lever adds fractions of the two spring travels and pushes across both springs. It reacts on **both ends** of each spring. In particular, the path across the cushion pushes oppositely on the beam end and contact plate, so the beam still carries the net external load. This ideal differential lever has no friction or play. Its feasibility is an important uncertainty.

The [full calculation](../../../revc/force/evidence/voice_limit.csv) includes 10–400 Hz and three object stiffnesses. We use [published moving-coil parameters](SOURCES.md#short-stroke-actuator-options), including the [20 mm transducer](SOURCES.md#precision-feedback-and-vibration). Electrical resistance and inductance, speed-induced voltage, moving mass, passive suspension and a rod with stiffness 80 N/mm and damping 0.36 N s/m all affect the result. I inferred 0.164 g from compliance and resonance of the PMT20. Its data sheet rounds moving mass to 0.2 g. I used the stated 1.3 g for the DMA45. A moving magnet housing adds its own mass. All models include estimated attachment mass. I omitted air loading beyond the audio parameters, guide friction on the linear motors, magnetic interference, tilt of the voice coil, amplifier clipping beyond the simulated voltage bounds and changes in field strength over travel. Neither speaker has a continuous direct-current rating for this task.

## A separate solver checks the force and the reactions

The [time-domain circuit](../../../revc/force/bench/voice.hpp) integrates winding current under a held terminal voltage and solves for the mean velocity of the coil and both reactions within each mechanical step. A matrix solution instead replaces time derivatives with complex frequency and solves the five coupled equations directly. The comparison uses 60 mV peak, continuous contact, and a fixed rotor. I accounted for the held voltage and the averaging of actual force over 50 microseconds.

The largest complex force difference was 0.0082% over [44 combinations](../../../revc/force/evidence/voice_check.csv) of placement, frequency and time step. Stroke differed by at most 0.076%. The regression allows 0.3% for sample images and integration error. Separate [tests](../../../revc/force/tests/test_voice.py) use static compliance, momentum without contact and energy balance. These checks support the implementation of the assumed circuit. They cannot validate a mechanism.

## A fixed voltage per gram fails on a different object

I returned to the full finger, including the existing current controller, drag, torque ripple, instrument calibration, pressure feedback and the [tilting cover](ROCKING.md) with contact 3 mm from centre. The force request changes 32 times before returning to its original level. Smooth ramps last 1 to 12 ms. Holds last 2 to 19 ms. Each change starts from the previous value. Only the current request is available. An extra drive uses a quantized terminal command at 20 kHz and waits another 50 microseconds. Its first setting leaves the main pressure loop active while suppressing the main motor's prediction of tiny changes in spring compression.

At 4 N preload the command ranges from −1 to +1 gf relative to the grip. A single motor gave 0.386 gf median root mean square (RMS) error on the six development fingers. Adding the DMA45 across both springs reduced the median to 0.188 gf. **Its worst case grew from 0.429 to 0.487 gf.** The same setting supplied too little extra force to the softer object. See the [initial comparison](../../../revc/force/evidence/flick.csv) and [individual cases](../../../revc/force/evidence/flick_cases.csv).

At 1 gf preload the command ranges from 0.75 to 1.25 gf. The earlier single motor reached **6.38 gf** on finger 2. One backing post engaged while the tilted surface moved. The initial two-path actuator reduced that excursion, but also reproduced very little of the desired motion. Always check gain, peak error within a frame, RMS error and retained contact together. The 0.25 gf screen alone can reward a completely stationary finger here.

[Prior experimental results](SOURCES.md#moving-force-through-more-than-one-path) motivated this comparison. The central question is how quickly force can change accurately at the object. Acceleration bandwidth on a vibrating display does not answer it.
