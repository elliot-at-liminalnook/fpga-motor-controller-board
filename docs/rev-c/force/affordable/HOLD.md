# Fast feedback needs a different motion limit near contact

**Reserve the first few millimetres of travel for finding the object.** An ordinary motor controller kept accumulating force error in open air. When the object arrived, that stored effort struck it. A small amount of software solved more of this problem than changing motors. All results below are simulations on development devices. The price of the motor excludes the sensor, structure, driver and installation.

## A force request needs a motion budget

The [first controller](../../../../revc/force/affordable/first_drive.py) uses a velocity damper, compensation for friction and an accumulator of force error. On hard surface 5 it sent the [GM2804](DRIVES.md) face into contact at 31.3 mm/s. Its peak was 23.0 gram-force (gf) on a 1 gf request. Disabling the accumulator in a light approach until the reading exceeded 0.004 N reduced that speed to 4.07 mm/s and the peak to 1.18 gf.

The third version integrates the motion of a virtual spring end. It estimates the change in length needed for a force change and uses force error to correct the motion. Position feedback constrains the distance between the target and the observed motor. The program knows the nominal spring and an approximate contact model. It receives no object type, gap, true contact force, load or noiseless motion.

| Simulated motor | Touch before | After accumulator repair | Touch with shaped motion | Fragile | ±1 gf | Hold | Squeeze | Track |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FIT0483 | 3 | 8 | 8 | 8 | 0 | 8 | 6 | 7 |
| Pololu 5219 | 3 | 8 | 8 | 8 | 0 | 8 | 6 | 7 |
| FIT0522 | 0 | 0 | 8 | 5 | 0 | 6 | 2 | 6 |
| GM2804 | 0 | 6 | 8 | 6 | 3 | 8 | 6 | 8 |
| RollerCAN motor model | 0 | 7 | 8 | 6 | 4 | 8 | 6 | 8 |

Each cell counts [successes in eight cases](../../../../revc/force/affordable/evidence/approach.csv). Columns from the third touch onward use the shaped controller. Three 4.5 N cases exceed 8 mm travel even on the original hinge. These first trials give the new motors a well-zeroed sensor, identical progressive mechanics and generous current measurement. The models neither run the manufacturers' firmware nor establish ratings.

The fourth controller caps speed near light pressure and reserves a higher response rate for firm grip. The acceleration of the 2 g load in front of the sensor alone can generate apparent contact. A soft speed cap limits the consequence of this ambiguity. In the [16-case speed sweep](../../../../revc/force/affordable/evidence/approach_speed.csv), 6 mm/s and a correction rate of 42 per second missed two deadlines per motor. At 9 mm/s and 60 per second the FIT0483 and GM2804 passed all 16, with worst peaks of 0.118 and 0.112 N. At 13 mm/s and the same rate the GM2804 peaked at 0.156 N, beyond the 0.15 N test. The cap is on requested velocity. The control law still has to stop the physical load.

## Shaking a stuck gear can recover tiny adjustments, at a price

A gear train can stick even when the controller sees the force error. Add a small alternating component to the ordinary current request. Once the rotor reverses over a tiny arc twice per cycle, a much smaller mean current can move it in either direction. The rotor's inertia limits the distance and the compliant cable isolates the object. [Pervozvanski and Canudas-de-Wit](https://doi.org/10.1016/S0005-1098%2801%2900166-2) show why both frequency and amplitude matter in friction with memory.

These five development objects fit the original travel budget. The first FIT0483 hypothesis has ideal correction of bridge bias and no thermal drift. All passes require an increase, decrease, return and unchanged command. Columns of continuous results are separate medians. Heat and angular travel use 400 ms of unchanged 4.5 N per trial. Absolute angular travel sums both directions.

| Peak extra current | Frequency | Pass / 5 | Worst step error, gf | Ripple, gf peak to peak | Winding heat, mW | Shaft travel, rad/s |
|---:|---:|---:|---:|---:|---:|---:|
| 0 mA | — | 0 | 1.526 | 0.867 | 15 | 0.91 |
| 70 mA | 200 Hz | 2 | 0.444 | 0.694 | 68 | 6.11 |
| 100 mA | 100 Hz | 0 | 0.056 | 6.132 | 124 | 47.32 |
| 100 mA | 200 Hz | 4 | 0.084 | 1.191 | 114 | 20.62 |
| 100 mA | 350 Hz | 2 | 0.308 | 0.460 | 105 | 10.78 |
| 130 mA | 250 Hz | 4 | 0.097 | 0.538 | 166 | 30.31 |

The [full table](../../../../revc/force/affordable/evidence/dither.csv) keeps the failed trials. At 100 Hz the average step looks best, yet the ripple rejects all five devices. Device 2's material relaxes. At 100 mA and 200 Hz it changes by +0.69 gf even without a request. At 115 mA and 239 Hz we varied the initial phase by device. Four passed. Setting the elastic travel before slip to 1 µm cut the pass count to two. Halving and quartering the mechanical step while keeping the current controller and switching clocks fixed retained four passes in the original friction case. Median ripple changed from 0.631 to 0.548 and 0.818 gf. Exact ripple remains sensitive to the gear model.

[Brush and commutator wear](https://www.faulhaber.com/en/know-how/glossary/service-life/) makes service life an open question even when the winding heat looks acceptable. The calculation omits brush micro-motion wear, sound, resonance of a real assembly and cumulative heating outside the short duty. Measure those before choosing continuous vibration. Evaluate a stationary motor with a fine actuator and a direct-drive motor as alternatives.

## Reproduce what changed

The [implementation](../../../../revc/force/affordable/sim/control.hpp) contains each controller. The first three preserve an encoder scheduling error that accumulates the deadline in floating point. Later work selects counted encoder ticks. The two schedules gave the same four passes on the phase-shifted trial. The engine rejects an invalid combination of fully rigid friction and an active elastic slider. An earlier run reached a division by zero for that combination. Use zero elastic travel for rigid friction. See [reproduction](../../../../revc/force/affordable/README.md).
