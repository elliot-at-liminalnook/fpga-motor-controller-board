# Two gates can stop both motors, but a brake cable needs a separate test

**The startup test cannot establish that a brake resistor still works during a stop.** In the simulated permission circuit, either brake cable signal prevents a new start. Neither revokes an existing grant. The signal can also fall during successful braking. Revision C needs to distinguish an open path from a resistor absorbing energy.

## The same input has two meanings

R1109, R1110 and R1111 divide the switched end of the brake resistor by 8.48. U1103 compares that voltage with a nominal 2.5 V reference. The ideal crossing is **21.2 V**. R1209–R1211 and U1203 repeat the circuit on the second branch. The [board-derived record](../../revc/evidence/permission.json) lists the pins. The [comparator drawing](https://www.ti.com/lit/ds/symlink/lm2903b.pdf#page=3) and [reference](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf) establish the input polarity and nominal reference.

When the switch is off, an intact resistor can pull the switched end toward the supply. An open resistor can leave it near ground. When Q1101 is on, it pulls that same end toward ground. A permanent shutdown wired to this signal alone would respond to normal braking. At a supply below 21.2 V the ideal circuit also cannot confirm the connection even with the switch off.

For the architecture comparison, evaluate continuity during a known off interval and check actual energy absorption during a braking request. Count what happens if the only shared sink is lost. Separate a turn-off command from the need to absorb energy after the switches turn off. The present test forces comparator logic levels. It does not simulate the actual cable, contact resistance, resistor failure, analog thresholds or braking energy.

## Which conditions can interrupt a running motor

The [translator](../../revc/circuit.py) follows the archived pin connections on 31 chips. It maps 69 logical functions and six state bits. Another 60 parts fix the input, timing and brake monitor boundaries. It updates gates in dependency order. It samples the state bits together on rising clock edges and repeats until all asynchronous clear paths settle. The [tests](../../revc/test/permission.cpp) use separate expectations. The [record](../../revc/evidence/permission-test.json) lists source hashes and results.

| Stimulus | What the software model did |
|---|---|
| Pull each of 32 running permissions into its fault state | Both gates withdrew permission. Restoring the input, toggling the request or pressing the key alone could not restore the grant. |
| Remove each of two support contacts and two cable indications | Each prevented startup. Removing one after startup dropped the secured indication and left the running permission intact. A support can be deliberately released. It needs an independent state check. |
| Hold any of 12 motor outputs high during restart | No restart. |
| Missing stop test, missing or single-sided restart contact, or held key | No joint permission. One channel can individually allow running with a single key input. The other path still blocks switching. |
| Remove a heartbeat at 180 relative times | The modeled watchdog removed the grant in 97.28–147.00 µs. Only the simulated phase of the interruption varies in this range. |

## The time estimates are provisional

The [timing model](../../revc/plant/permission.hpp) integrates each resistor and capacitor at 36 million steps per second. This clock is a numerical step even when the FPGA clock stops. A heartbeat edge arrives every 50 µs in the tests. The watchdog assumption is 0.98 × 10 kΩ × 15 nF, estimated from the typical curve. The stops and keys use 330 Ω each way with a 4.7 kΩ pull-down. The stop has 1 nF and the key has 1 µF. The clock inputs use a rising fraction of 0.55, the contact inputs 0.57 and falling thresholds 0.31 of supply.

With ideal contacts the model took 3.754 ms to establish stop history. The chosen restart pulse took 608 µs to be recognized and another 4.738 ms to register release after the key opened. The run clock rose 8.00 µs after a request. A fully charged stop contact took 4.89 µs to revoke the grant. No downstream turn-off time is included. These figures omit line faults, component spread, propagation and races. No physical stop time or safety integrity level is established.

| Manufacturer evidence | What was used |
|---|---|
| [TI SCES586E](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf#page=9), pp. 3, 9, 12, 14 | Retriggerable watchdog inputs, figure 5-6 and timing relationship. |
| [TI SCLS782D](https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf#page=3) and [SCLS799F](https://www.ti.com/lit/ds/symlink/sn74hcs14.pdf#page=3), pp. 3, 5 | Clock, clear and inverted outputs. The 3.3 V threshold fractions are trial values. |
| [TI SCLS793B](https://www.ti.com/lit/ds/symlink/sn74hcs21.pdf#page=3), [SCLS794B](https://www.ti.com/lit/ds/symlink/sn74hcs27.pdf#page=3), [SCLS790C](https://www.ti.com/lit/ds/symlink/sn74hcs11.pdf#page=3) and [SCLS778D](https://www.ti.com/lit/ds/symlink/sn74hcs08.pdf#page=3), p. 3 | Pin numbers and logic type. |

All measurements here are simulated times or logical outcomes. No new tests were run on the frozen manufacturing package. The [Revision B checkpoint](../../board/rev-b/HANDOVER.md) remains on hold.
