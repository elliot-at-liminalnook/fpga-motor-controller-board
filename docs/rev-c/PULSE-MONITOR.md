# A timing pattern catches old motor commands but repeats every 800 µs

**Use the pattern as a test signal. A monitor needs more information to approve a command.** The independent processor stopped 57 of 63 injected faults. All three delays of exactly 16 updates fooled it. The simulated current then crossed the separate 72 A trip level in all three. The robot needs protection even when the controller requests very little force.

## A familiar pulse can hide a delay

The [late-output test](CORRECTION.md) showed a dangerous case. A control calculation finished on time, but the simulated output circuit kept using an older result. At a 50 mA request, a persistent delay of one update drove a low-inductance winding past 72 A. Checking only the processor's sequence number would accept that error.

This alternative changes all three phase commands by the same small amount. Ideally each winding sees the difference between two commands, so that common change cancels. The independent processor can still see the change on the three logic outputs. It reads the first low pulse on each phase during each 50 µs update. The motor receives three 16.67 µs switching cycles per update.

At a 168 MHz clock each half cycle spans 1,400 ticks. Use shifts of −9, −3, +3 or +9 ticks. Each shift occurs four times per 16 updates. The order differs from the preceding two shifts. To keep at least 8% duty at either end, the usable range shrinks from 84.00% to 82.71% of the supply. That costs about 0.62 V of range at 48 V. Check electromagnetic interference, sensor pickup and switching loss separately.

## Moving the pattern after voltage limiting fixed a real error

The initial implementation applied the shift before reducing a command that demanded too much voltage. Requesting twice the available span halved the shift. All 12,336 commands at that span violated the intended sum. The corrected regulator limits the requested voltage first and then adds the common shift.

A [native regression](../../revc/evidence/marker-limit.json) extracts the arithmetic from both versions. It varies the voltage span, third phase, phase order and pattern position. All 123,360 corrected cases preserved the intended sum within one fine timer step and kept every command in range. The switching fixture also checks that sum before injecting each error into the executed controller's output. The receiver never reads that check.

## A single wrong wire can look healthy

The [151 switching trials](../../revc/evidence/pulse-marker.csv) used the heavy winding, 16 timer subdivisions, gain factor 0.52 and the [angle decoder](PULSE-TIMING.md). The emulator executes the motor processor and the separate [monitor program](../../revc/m0/verify_pulse.c). The test clock supplies the expected update number independently. It reconstructs the edges from the actual simulated schedule before the drivers.

| Change | Monitor stops | What happened |
|---|---:|---|
| No fault, including 27 clock and edge variations | 0/88 | All continued. Tracking accuracy is a separate result. |
| All phases old by 1 to 15 updates | 32/32 | At most 150 µs to the first disabled update. One and two updates took 50 µs. |
| All phases old by 16 updates | 0/3 | Same timing pattern. Peak phase currents reached 72.17 to 72.51 A. |
| One or two old phases for one update | 11/12 | The old U pulse at 6 rad/s still fit the expected range. |
| One or two old phases persistently | 12/12 | The slowest took 1.90 ms. |
| Missing input or wrong expected position in the pattern | 2/2 | Both stopped on the first affected update. |
| Exchange two measured widths or add two ticks to one phase command | 0/2 | Swapping measurements preserves the extremes. The bias caused 200 missed current windows. |

The shortest and longest pulses identify the shift. An error on the middle pulse may leave those two unchanged. Even a detected error can affect the motor for one update. With half the usual 16 µH inductance, the one- and two-update delays now stopped with a 63.4 mA peak phase current. This is one starting condition. A single bad pulse at full supply can have a different consequence.

## The timing reference matters as much as edge precision

The two extreme low pulses should sum to 2,816, 2,792, 2,768 or 2,744 motor ticks including the ten-tick blanking interval on each pulse. Multiply by the locally measured update length and divide by 8,400 to predict the sum in monitor ticks. The acceptance band is ±4.5 monitor ticks. Adjacent sums differ by at least 10.66 ticks for measured periods of 3,733 to 4,001.

The [error calculation](../../revc/evidence/marker-limit.csv) allows one tick of measurement error per width, one tick on the reference interval, one fine step in the half-width sum and 6 ns per measured edge. With steady relative clocks and an ideal reference edge, the total is at most 4.316 ticks. The sweep reached 3.107 ticks. If the message that marks the interval instead moves by ±100 ns at each end as in [the current monitor](ALIGNMENT.md), the bound rises to **9.682 ticks**. Averaging 32 intervals would reduce it to 4.159 if clock rates stay constant. This calculation gives no credit for a real clock tracker, startup synchronization or loss of the reference.

The motor calculation retained at least 503 estimated clocks with a 48-bit position read at 2.625 MHz. The separate check used up to 186 estimated clocks before added waits, or 286 under the slower instruction estimate. The model feeds failure back into the regulator's ready input and checks the latched stop. It assumes capture, data movement and the decision finish in time. It does not sample the second and third cycles, observe gate voltage, confirm transistor conduction or establish independent hardware shutdown.

## Reproduce the comparison

After the [gain tests](CORRECTION.md), run `python3 -B -m revc.pulse_marker` followed by `python3 -B -m revc.marker_limit`. The [run record](../../revc/evidence/pulse-marker.json) identifies the source changes, compiled programs, model inputs and trace. The [arithmetic check](../../revc/marker_limit.py) also enumerates all 16 start positions for each persistent delay and all 18,817 allowed fine pulse counts for a proposed direct report. The tests retain known escapes as regression cases.
