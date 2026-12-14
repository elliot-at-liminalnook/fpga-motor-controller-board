# Current can keep flowing after the drive turns off

**A spinning motor or a charged winding can return energy through the diodes.** An architecture needs somewhere for that energy to go after shutdown. In a separate low-current example the time to move charge between the transistor terminals exceeds the switching gap. The same model must cover both effects to compare abrupt stops and delicate contact.

## The model passes electrical, speed and energy checks

The [motor model](../../revc/plant/motor.hpp) integrates three identical phase windings with a common isolated neutral. It solves for the neutral voltage that makes the three currents add to zero. A commanded transistor connects a phase through a resistance. With both switches off, the terminal can float or conduct into either rail. Each step uses the mean of the initial and final winding currents. The torque calculation uses the component of current perpendicular to the rotor magnet. The induced voltage has the same power constant. For the sinusoidal motor model, peak phase voltage is two thirds of the torque constant times shaft speed.

The rotor turns through a rigid gear. The specified inertia is at the joint. The model applies gearbox efficiency once for a driving motor and its reciprocal for braking. It integrates shaft position, speed, winding and conduction heat, magnetic energy and delivered work separately. Torque is a model output. It excludes cogging, dry friction, gear backlash, iron loss, saturation, temperature change and structural resonance unless a test says otherwise.

| [Software check](../../revc/evidence/motor-test.json) | Result |
|---|---|
| Clamped shaft, 3 V across one high and two low switches | Within 9 nA of the analytical resistance and inductance step over 2 ms |
| Constant joint speed of 4.9 rad/s, three low switches on | Within 21 pA of the steady-state rotating-frame current after 10 ms |
| Gates open at 24, −12 and −12 A with a 48 V ideal sink | Returned 94.66% of the initial winding energy. This is a single electrical transient with no terminal capacitance. |
| Gates open at a deliberately imposed 90 rad/s joint speed | The model returned energy to the 48 V source. This is a stress example, outside the normal joint speed target. |
| Every possible six-bit command | 27 valid combinations, 37 overlaps rejected |
| Moving load at 24 V for 3 ms | Reducing the step from 27.78 to 6.94 ns changed final rotating current by 0.51 mA. Relative energy residual fell from 2.53 to 0.63 parts per million. |

The numerical tolerances test the equations only. A small error against those equations does not bound error against a real motor.

## Capacitance matters at gentle contact

The [charge solver](../../revc/plant/charge.hpp) uses one equivalent capacitance per pole, the switched connection between two transistors. For each free interval the mean winding current discharges this capacitor until the terminal reaches a diode clamp. The solver integrates the partial ramp up to the exact clamp time for constant current. It solves for current and the common neutral together. An active transistor drives the remaining voltage difference to the rail. The model records the associated charging loss separately.

At 48 V the [existing charge curve](../../board/rev-b/fields/device.py) estimates 151 nC per transistor. Two devices give a charge-equivalent capacitance of 6.30 nF. The fit returns 226.09 nC at 100 V against the 226 nC typical value on p. 4 of [Infineon revision 2.1](https://www.infineon.cn/assets/row/public/documents/24/49/infineon-ipt067n20nm6-datasheet-en.pdf). At a constant 50 mA the ideal rail-to-rail transfer takes 6.04 µs. Actual current and capacitance vary during transfer. An ideal diode model with instantaneous rail changes can give the wrong low-current result.

The [charge checks](../../revc/evidence/charge-test.json) covered 10,005 separate clamp points. In an unclamped 0.2 A oscillation the largest error over 2 µs fell from 0.613 to 0.038 mA when the step fell by a factor of four. A switched locked-shaft trial gave a 0.31 mA final difference. Both are numerical convergence checks. Constant capacitance preserves total estimated charge at one voltage. Device energy, reverse recovery, ringing and voltage spikes need a separate circuit model. Never add both a complete switching-energy estimate and the capacitor loss for the same transition.

## The held power path adds about a microsecond to turn-on

The [bridge model](../../revc/plant/bridge.hpp) applies the two wired permissions, the fitted resistor and capacitor on each interlock, and both polarities of the gate-driver inputs. The provisional Schmitt thresholds are 57.25% and 30.45% of supply. They approximate interpolation between device tables. The trial uses a 90 ns driver delay and the [archived switching results](../../board/rev-b/qualification/SWITCHING.md). The [reduction](../../revc/analog.py) selects 36 cases across twelve switches at 15, 30 and 60 A and 50.4 V. It linearly interpolates with current and holds the endpoints outside this range. The times to 10% drain voltage on turn-on and to 1 V gate voltage on turn-off stand in for switch timing. They are deliberately distinct from the digital interlock and the driver propagation time.

In the [30 A test](../../revc/evidence/bridge-test.json) the A-U high switch took 1.2891 µs to conduct. The test calculates threshold crossings inside the numerical step. That removed the previous 10 ns difference between clock-step and 32-fold refinement. All 12 paths rejected 660 ns pulses. Each of three ways to inhibit each path turned it off. This model does not resolve narrow pulse distortion or a partially enhanced transistor.

The [shunt and limit evidence](../../revc/evidence/analog.json) retains separate upper and lower contact assumptions. The nominal case uses the design shunt value for feedback. Alternative tests use the archived effective resistance. The trip thresholds use the archived nominal contact at 100 °C, with early and late variants. The assumed comparator and logic delay is 320 ns. A ±60 A pair of test currents tripped the early case and passed the nominal and late cases. This is uncertainty about available current. It does not justify raising a protection threshold. See the [pin and device assumptions](BOUNDARY.md).

## A falling rail must receive charge from the switch nodes

The moving-supply test initially failed at tick 97,452 on the second channel. The supply fell from 34.05565 to 34.03774 V. Its W terminal started at the previous upper diode clamp of 34.85565 V. The free ramp calculation assumed that the starting voltage was still inside the allowed range. The sum of three simulated winding currents reached 3.63 mA instead of zero.

The [phase solver](../../revc/plant/motor.hpp) now accounts for the excess capacitor charge before integrating an open phase against the new rail. It sends charge at the upper clamp back to the supply. It counts the forward diode drop and the energy lost on the voltage step separately. An ideal instantaneous step cannot predict physical peak current.

The [regression](../../revc/test/charge.cpp) drops the rail by 20 V under three identical open poles. No winding current should result. The exact returned charge equals three times the pole capacitance times 20 V. Another 20,000 steps vary the gates and supply together. The [largest residual](../../revc/evidence/charge-test.json) was below 0.6 pA with the original current-balance assertion intact. The steady-source fault cases and small-current outputs reproduced unchanged.
