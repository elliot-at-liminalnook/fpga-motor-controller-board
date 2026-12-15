# A joint sensor caught both near-rest direction errors

**Compare the rotor with the joint, and keep the mechanical position before converting it to electrical angle.** A check in the processor caught both [near-rest failures](ARM-TRIP.md). It missed two sensors reversed together and a joint reading displaced by one electrical revolution. The test also shows that correcting an electrical fault can increase hand motion when a loaded joint has no independent support.

## Time-align the two readings

The [joint check](../../revc/m4/load_check.h) receives one 16-bit output reading per ten 50 µs updates. In the following update it compares this word with the rotor angle from the preceding update. The simulated load sample occurs at the start of that update and the rotor reading about 12.5 µs later. This avoids comparing a new rotor angle with a joint reading that may be almost half a millisecond old.

Project the joint position through the gear ratio and seven electrical turns per rotor revolution. Allow up to 364 of 65,536 mechanical shaft counts, corresponding to 2,548 electrical counts. This is about 2.91 milliradians at the 12 to 1 shoulder and 4.36 at the 8 to 1 elbow. The [existing gear comparison](FORCE.md) motivates the trial value. The circuit and transmission have no measured tolerance yet.

| Injection | With the additional processor check | Remaining concern |
|---|---|---|
| Reverse shoulder angle at 20 ms | Stopped at 32.55 ms, 12.55 ms later | The hand missed by 16.87 mm instead of 5.79 mm over the 80 ms observation. The arm lacks independent support. |
| Reverse at 24 ms | Stopped at 32.55 ms, 8.55 ms later | Direction is unobservable when the rotor and joint are still at their zero. |
| Freeze shoulder angle at 48 ms | Stopped 3.05 ms later | Smaller motion can hide the mismatch longer. |
| Drop the joint reading | Stopped on the next update | Assumes a trusted acquisition time. |
| Reverse the final current command | Both processors rejected the local change immediately | Reversing both copies passed. An elbow reversal missed the hand path by 15.63 mm. |
| Substitute a 100 µs old current window | Its old source frame number stopped the affected drive immediately | A replacement carrying a fresh number escaped. |
| Halve both current gains | The shoulder stayed on and reached 55.71 A | The two readings do not validate a shared scale. |

The [92 runs](../../revc/evidence/arm-witness-results.csv) include a one-quarter electrical revolution displacement that triggered the check. One whole electrical turn is invisible because electrical angle repeats. At 12 to 1 that is 74.80 milliradians at the joint. A second position source must keep its own origin, sign and time. The copies of intent and sample time are simulated witnesses to corruption after publication. They have no proven independence on hardware.

## An aggressive move can trip an otherwise healthy drive

The [fixture](../../revc/m4/witness.hpp) projects a displacement using half the total gear clearance plus the previous 0.5 ms of mean ideal motor effort divided by torsional stiffness. Its sign follows the effort. Only the supervisory reading changes. The servo still sees a rigid arm. This isolates susceptibility to expected shaft deflection. It does not simulate the dynamics of a spring, impact in the clearance or a real encoder.

At the shoulder, 0.05° total clearance and 22,000 N·m per radian stiffness produce a maximum estimated displacement of 2.00 milliradians on the 97 ms motion. It completes. The 68 ms motion exceeds the threshold at 29.55 ms and stops. All five fast shoulder perturbations tripped. The same five elbow cases continued. At 0.15° and 22,000 N·m per radian the slow shoulder test reaches the **exact** 2,548-count threshold. There is no allowance left for additional sensor or timing error in that test.

Reducing the allowed difference from 2,548 to 1,400 electrical counts shortens the first near-rest reversal delay from 12.55 to 10.55 ms. Raising it to 4,000 delays the stop to 15.05 ms. Verify a load-side catch and quantify transmission movement before assigning this limit.

## Six groups make time for the added check

With the [earlier schedule](ARM-CAPTURE.md) and the additional work, the elbow misses its estimated deadline by up to 70 clocks. Enforcing the deadline in that combination inhibits the elbow at startup. The [new timing](SAMPLE-TIME.md) leaves 489 and 485 clocks under the same contention assumptions. A 480-clock injected delay leaves just five clocks on the elbow. A 640-clock delay inhibits it. These are processor estimates. No real bus arbitration was executed.

The candidate schedule yields 0.869 mm peak hand error and 8.347 J into both drives for the original 97 ms lift and return. At half the integration step the peak changes by 0.0022 mm and energy by 0.009 J or less. The trial still assumes fixed supply voltage, a modeled current veto, ideal initial support, a rigid arm and a 2 kHz host position task.

Run `python3 -B -m revc.arm_witness`. The [experiment](../../revc/arm_witness.py) checks the unchanged observation against the capture trial. It executes the new checks inside the same processor function that calculates pulses. [Boundary cases](../../revc/test/load_check.cpp) compare 2,621,440 angle decisions, wraparound and stale samples with independent arithmetic. The [record](../../revc/evidence/arm-witness.json) covers 1,023,360 emulated calls. The [selected traces](../../revc/evidence/arm-witness-samples.csv) contain 12 examples.
