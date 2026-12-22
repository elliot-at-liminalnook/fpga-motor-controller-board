# Can a temperature observation earn more boost than a timer?

**Test the same 240 ms grant ceiling with a direct boundary measurement.** Keep the original [Revision A timer](../../board/decisions.md) as one comparison. The [thermal waveform test](BURSTS-TEST.md) repeats a prescribed workload. This experiment makes the controller decide whether the next request fits.

## Budget the heat that can still arrive

Use the hypothetical board path with 5 K/W spreading. No credit for air movement is necessary over the next half second. Bound temperature at the plate from a fresh measurement, lag, possible measurement error, maximum heating rate and the time until the next check. Include the switch's full junction-to-board rise plus the stated spreading resistance. This bounds the local response of a passive sum of modes to arbitrary previous switch powers inside the declared ceiling. Independently qualify any intra-carrier margin. Refuse if the preceding temperature state, cooling mass, local contact or maximum loss is unknown.

Use the maxima for devices 9750–9753, rounded upward to the next 0.1 W or 1 W respectively. With 8 to 1 allow 6.4 W per switch, 34 W per card, 79 W in the region. At 12 to 1 use 3.1, 19 and 49 W. Check these bounds on other histories. The plate limit includes ±1 K total measurement error, up to 100 ms sample age, 200 ms sensor time constant, 10 or 40 J/K minimum thermal capacity and 500 ms validity. A missed check withdraws the high authorization. An independent gate is still required even to continue the lower condition.

## Preserve time, service and failures

Request a 240 ms pulse every half second for 120 s, following continuous lower effort at thermal equilibrium. Compare a fixed 58 s recovery after each effort, every request and the measured plate condition. Test both cooling paths, positions, speeds and ambient temperatures. Include loss of heat removal, loss of observation, a plausible frozen or biased measurement, bad contact, and a delayed sensor. Test the decisions on new devices as well as checking against the [carrier calculation](BURSTS-TEST.md). Score extra pulses, service withdrawn and false permission on the temperature target separately. Check the effect of traffic from neighboring axes without letting the controller see future heat. Any increase is conditional on motor, winding, branch current, support, gate and duration limits that the controller must separately satisfy. No validated increase in peak duty is implied.
