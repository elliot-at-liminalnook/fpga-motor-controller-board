# One processor has enough peripheral functions for the test

**The STM32G474VET6 has room for the proposed fast inputs and outputs.** The [26 roles](../../revc/reference/processor-roles.csv) and eleven transfers use distinct resources in the 100-pin package. This makes an active processor at each motor plausible. The [input timing](SAMPLING.md), analog behavior and response deadlines still determine whether it is useful. The assignments test capacity only. The [executed reader](SERVICE.md) subsequently missed its proposed deadline in the original task order. Starting capture processing at the current window midpoint avoided that failure in the moving test.

## A common pin choice would lose the fifth fast input

Pin PA8 can connect either the first upper switch command or the first fast input of converter 5. Moving the timer function to PE9 leaves PA8 available for the fifth current reading. The lower switch command on PB15 needs alternate function 4 even though the other two use 6. Losing either input or one half of a switch pair invalidates this comparison.

| Function | Proposed allocation for the capacity test |
|---|---|
| Three primary currents and two cross-checks | Converters 1–5 on PA0, PA1, PE13, PE14 and PA8. All use inputs 1–5, which ST lists as fast. Test 12.5 sampling clocks with low source impedance. |
| Three complementary pulse pairs | Timer 1, plus its two inhibition inputs. Actual permission still needs separate hardware. |
| Encoder position and speed | Timer 3 on PC6 and PC7 after the differential receiver. Reserve PD2 for the index. Timer 2 supplies a 32-bit timebase. |
| Sample trigger | Timer 6 has a common regular conversion trigger for both converter groups. Test a synchronous divisor of four throughout. |
| Output encoder and independent force | Separate serial peripheral interfaces 1 and 4. Four data transfers total. Verify actual selection timing, data-ready signals and link delays. |
| Network | Controller area network with flexible data rate on PD0 and PD1. The transceiver, network capacity and clock synchronization remain separate. |

The [publisher readback](../../revc/evidence/resource-fit.json) checks the package lead numbers, converter roles, alternate functions and direct memory access (DMA) request identifiers. Pin availability leaves unresolved the actual bus loading, transfer order, break input polarity, maximum input impedance, peripheral startup, power diagnostic inputs, independent clock and shutdown. There is no C schematic or layout.

## Keep the timestamp and position together across the sampling cutoff

The [timer reference](datasheet-log.md#the-processor-comparison-needs-a-complete-timer-path) allows a quadrature timer to signal motion to a second timer. Consider passing the encoder clock from timer 3 to timer 2 over internal trigger 2. Timer 2 channel 1 records time. Its capture pulse can return on internal trigger 1 to capture the position in timer 3 channel 3. The return path latches the count without advancing the encoder. This proposed pairing needs a physical timing test. Confirm the edge count in each direction, relative delay and whether another event can overwrite a capture.

ST prohibits two active DMA channels from sharing the same nonzero request number. Separate requests 56 and 63 serve the time and count buffers. Use a separate counter read to check the two streams. Do not reprogram a running request path. Check the device errata, transfer error state and both overcapture flags before relying on the valid indication.

The [software reader](../../revc/m4/pairing.h) uses two 64-slot circular buffers. It pairs records through a specified cutoff, leaves subsequent events for the next frame and reconstructs the midpoint angle. It checks the encoder count through a separate read bracketed by timestamps. One change inside the bracket can agree with either adjacent position. A frame with missing evidence latches a fault through the [period checker](CAPTURE.md).

## A shared freeze can still deceive both checks

The [native test](../../revc/test/pairing.cpp) generated 1,641,552 snapshots. All returned the expected midpoint and final count, including 89,040 with unequal transfer positions and 17,384 with a possible transition during the check. Eighteen damaged inputs caused persistent faults. Two deliberately wrong inputs escaped. A simultaneous freeze of the source and counter mimicked rest. A one-clock shift at the midpoint changed the inferred angle by one count even though the end position agreed.

The test assumes a 168 MHz clock, transfers complete for edges through 150 or 360 clocks after the cutoff, and a counter read 40–64 clocks after it with up to eight clocks of timing skew. These values explore races. They do not bound the device. Intervals range from 350 through 28,700 ticks at constant velocity in both directions. Time and buffer indices wrap. The service must complete before either buffer laps, observe a coherent pair of transfer heads and treat an overrun as a loss of permission. A separate source of position is still necessary for common motion failures.

Rebuild with `python3 -B -m revc.resource_fit --local` and `python3 -B -m revc.native pairing`. The first requires the pinned publisher files. The second compares with the [recorded result](../../revc/evidence/pairing-test.json). The [mutated resource tests](../../revc/test/test_fit.py) include incorrect clock division, pin conflicts and the wrong alternate function or request. All results describe a modeled controller.
