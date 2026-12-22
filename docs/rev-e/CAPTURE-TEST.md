# Can the independent checker also retain a useful history?

**Try a one-way tap on the actual sensor links before spending main-processor time.** Even 32 clocks of remaining margin in [one possible schedule](DELIVERY.md) cannot pay for a continuously running [Revision C logger](../rev-c/RECORDER.md). Preserve that processor baseline and compare an additional storage block next to the checker. A failed recorder must not keep an axis enabled or prevent a stop.

## Measure complete histories and timing

1. Keep a 150-record history including a trigger, plus 50 subsequent samples, while a host may stall indefinitely. Keep a separate incident sample if the first fault interrupts a manual snapshot. Record recurrent causes and refuse stale acknowledgments. Count unread offers, overlaps and short histories.
2. Collect both 96-bit sensor packets as they arrive, the 32-bit period, alarm level and operating status. Do not call this sufficient to replay control. Compare every returned word against an independently maintained history, including before and after wrap. Challenge delayed and corrupted requests, overlapping failures, resets, startup and saturated readers.
3. Use one 24 MHz clock and time-separate capture, memory writes and readout. Keep the memory local. Test a 2 kHz timeline and a full 60 kHz capture. Support requests while the motor simulation is active. No hardware clock crossing or board is authorized.
4. Compare the exact same drive packets and alarm outputs with and without tracing. Check for feedback paths in the implemented logic. Synthesize and place both versions with the existing tool environment. Count memory, pins, speed, and the serial link budget. Record any timing failure rather than lowering the existing screen.
5. Decide what can be delegated to a bridge processor, and what the drive CPU must still report at a lower rate. Keep command expiration and reset authorization separate from record clear. The optional diagnostics link may drop data, never back-pressure motor control.

Keep the deployment requirements for power retention, event identity on boot, clocks, data validity and physical tests explicit. Local RAM cannot promise survival across a power interruption.
