# Check each pulse against a marked command

**The combined check caught 66 of 66 injected faults. Its timing margin needs work.** Sending the intended widths alone missed 20 faults. The [timing pattern alone](PULSE-MONITOR.md) missed six of the original 63. A separate monitor should compare each output against a changing command and retain an independent current limit.

## The changing pattern reveals repeated pulses

When a joint holds still, a new command may be almost identical to an old one. Checking the pulse width against a tolerance can then accept the wrong update. A common timing shift makes old values easier to distinguish. Checking each phase separately also exposes changes that leave the shortest and longest pulses intact.

The [comparison](../../revc/evidence/width-report.csv) runs the same 112 mechanical and electrical cases twice. Both builds execute the motor and monitor calculations on emulated processors. Both compare the three measured durations separately. Only the second build adds the four-level pattern to the motor outputs. Its receiver uses the three individual targets without checking the pattern sum.

| Trial | Report only | Report plus pattern |
|---|---:|---:|
| Continued with clean commands, including timing variations | 46/46 | 46/46 |
| Stopped after an injection | 46/66 | 66/66 |
| First disabled update within 50 µs | 36/66 | 64/66 |
| Longest time to stop among detections | 96.90 ms | 2.45 ms |
| Lowest estimated motor processor margin at a 2.625 MHz position clock | 358 ticks | 311 ticks |

The combined check needed 2.15 ms for the small timing bias on U. A persistent delay of 16 updates on the 8 µH motor took 2.45 ms and reached 0.329 A peak phase current. The faster one- and two-update stops in that same test peaked at 0.0634 A. The 16-update pattern still repeats. A delayed output that fits the tolerance indefinitely could evade both checks.

The 50 mA command at 6 rad/s on the six-sample path had a largest one-millisecond mean current error of 13.84 mA without the shift and 13.52 mA with it. At 24 rad/s both exceeded 70 mA. The seven-sample path exceeded the proposed 20.25 mA target even at 6 rad/s. Passing a timing check does not establish torque accuracy.

## A longer report carries the intended outputs

The [sender](../../revc/m4/share_pulse.h) packs seven 16-bit words. It supplies a 32-bit update count, two 12-bit phase readings, three 12-bit pulse counts, a four-bit format and a 16-bit cyclic redundancy check (CRC). The CRC detects transmission errors. It cannot establish that a trusted processor issued the correct command. The [monitor](../../revc/m0/verify_width.c) independently measures the three widths at its own clock rate. It rejects invalid counts, missing edges and differences above 2.75 local ticks.

- The controller rounds each fine half-pulse count divided by eight. The resulting report step is one whole 168 MHz tick in the low-pulse width. The [arithmetic bound](PULSE-MONITOR.md#the-timing-reference-matters-as-much-as-edge-precision) gives 2.5042 local ticks at 6 ns per edge under a steady period reference. A single jittery message reference breaks that bound.
- The [bit-level test](../../revc/test/test_width_report.py) checks the 112 possible one-bit error results and all 6,216 two-bit combinations. Each has a unique nonzero remainder. This excludes every error of weight one through four by linearity. The generator includes the factor x + 1, so it also rejects all odd counts. Six changes can replace current codes 2,048 and 2,048 with 2,115 and 2,050 while retaining valid targets, sequence and CRC. Keep the independent current comparison and a fresh session check.
- The [trace reconstruction](../../revc/width_report.py) takes reference currents at the actual handoff. A first attempt read a buffer after the next acquisition had started. That produced a disagreement at update 29. The test now saves the means before the bank changes. It rebuilds all seven words from the preceding update and checks the monitor's result against the measured edges.

The experiment copies the words into the checking fixture. It assumes the local update count is synchronized and skips the first update. It supplies a fixed CRC seed. It checks the current fields for a valid range. It does not independently measure current in this experiment, implement a serial peripheral, enforce the timed transfer window or check a session change. A correct report can still describe an unsafe action. The edge captures precede the drivers. Preserve [independent shutdown](CLOCK.md) and the [current comparison](SENTRY.md).

## Waiting for every input leaves less than half a microsecond

The [schedule](../../revc/evidence/width-budget.csv) combines measured instruction counts from separate emulations. It replays the 111,720 active heavy-motor updates in the [alignment study](ALIGNMENT.md) for each workload and delay. The two sample counts, two trigger sources, two timer spacings and three clock ratios give 24 profiles. The slots use a proposed 10.5 MHz serial clock. Sending 112 bits takes 10.67 µs before setup and completion overhead. The earlier 72-bit interval of 512–598 monitor ticks would reject every such message. The new estimate spans 805–868 ticks. Test 800–872 ticks in a separate protocol version.

The schedule debits the existing current monitor's data waits even for the replaced decoder. It charges up to 622 clocks plus 311 data waits for the new comparison. It keeps the 120-clock acquisition and 256-clock interrupt and output allowances. Half the latter must fit before the motor processor's last sample. The remainder precedes the current decision deadline at the next 50 µs boundary. The earliest assumed capture delivery is the end of the first switching cycle plus 0.10 µs. The stress adds the indicated delay to local conversion and edge delivery.

| Added delay | Worst pulse margin, monitor ticks | Late pulse decisions | Worst current margin, ticks |
|---:|---:|---:|---:|
| 0 µs | 187 | 0 | 356 |
| 2 µs | 37 | 0 | 206 |
| 4 µs | −113 | 55,860 | 56 |

The 2 µs case leaves about 0.49 µs on the slowest clock. In each direct schedule 111,316 groups started after data became available because the preceding group was still running. All groups finished reading before the modeled buffer reuse. Queueing increases the cost of unexpected stalls. Split the serial check from the pulse comparison to use the time before the last edge. Verify capture routing, memory wait states, data movement, actual timing reference, loss of a clock and response at the output before using this estimate.

## Reproduce both schedules

Run the [alignment study](ALIGNMENT.md), [pulse monitor](PULSE-MONITOR.md) and then `python3 -B -m revc.width_report` and `python3 -B -m revc.width_budget`. The [program record](../../revc/evidence/width-report.json) identifies both compiled variants. The [schedule record](../../revc/evidence/width-budget.json) pins inputs and checks trace hashes before reuse. Run `python3 -B -m unittest revc.test.test_width_report` for packet, overload and fault controls.
