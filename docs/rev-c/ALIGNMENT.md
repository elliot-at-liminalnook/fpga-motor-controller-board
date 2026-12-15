# Align the current monitor to each report and keep an independent timeout

**Try the existing chip-select signal first.** It marks the start of a message. Using that edge to schedule the next set of measurements saved a timing wire in the model. A dedicated timing signal reduced the worst displacement of the readings from 2.12 to 0.87 µs. Both arrangements kept all healthy cases running and caught the same fault types. Both missed a common startup error. Keep independent checks of real speed, current and elapsed time.

## A faster algorithm keeps the monitor from falling behind

Checking each job in isolation gave an incomplete picture. The [first schedule](EXCHANGE.md) started work on every group as soon as the readings were available. The processor can still be finishing the previous decision. The [new schedule](../../revc/alignment.py) charges that delay before starting the next read. It checks the deadline for both the result and reuse of the buffer. A negative margin means the proposed schedule cannot be relied on. Simulated motion continues so the comparison can count later misses.

The software checks 25 readings from each of two motor phases and 25 readings of the zero-current voltage. Each pair occupies two 16-bit halves of a word. The [revised loop](../../revc/m0/packed.c) combines the error bits from all words and checks them once. Arithmetic still rejects zero, the highest code, and values outside the 12-bit range. At most 13 valid readings share a 16-bit total because 13 × 4,094 = 53,222. The last unpaired reading has a separate check.

- The [native test](../../revc/evidence/packed-test.json) classified all 4,294,967,296 possible pairs exactly as two independent comparisons did. Removing the check on the upper half produced 251,543,548 false acceptances. It also checked 10,000 complete groups and rejected 11,125 damaged groups or status words.
- In the [processor replay](../../revc/evidence/alignment.json), the old and new calculations received the same data. The test independently summed each channel, checked invalid codes and compared both results. The new code occupied 908 bytes, down from 1,172. Counting one extra cycle per instruction and literal, the cost fell from 1,519 to 1,301 clocks.
- The proposed monitor uses a processor separate from the motor control processor. Place the decoder, summation and decision together in its fast static memory. Keep the original [independent trip requirements](CLOCK.md). A monitor that stops running cannot withdraw its own permission in software.

## Memory placement changes the timing decision

Reserve **2,676 bytes** of the proposed 32 KiB static memory for these three functions before alignment and surrounding code. Budget the 8,200-byte settings block, 524-byte checksum configuration, both sample banks, state, stack and interrupts separately. Verify conflicts with transfers. The [summary](../../revc/evidence/align-summary.csv) reports 223,644 active updates scored for throughput across 720 scenarios with 260,160 updates in total. A queued frame can still meet its deadline. Repeated overruns in a failing schedule are consequences of one backlog. Avoid treating them as independent faults.

| Monitor workload | Queued | Past deadline | Minimum remaining clocks on feasible schedules |
|---|---:|---:|---:|
| Original sums, one extra clock per instruction and literal | 100,420 | 72,626 | — |
| Revised sums, same delays | 26,115 | 0 | 768 |
| Revised sums, two extra clocks per instruction and literal | 222,924 | 223,224 | — |
| Fast summation alone, two extra clocks elsewhere | 222,860 | 73,706 | — |
| All three in fast memory, extra clock on every data access | 0 | 0 | 1,438 |
| Same, plus 2 µs of arrival delay on local sensor data | 0 | 0 | 1,288 |

All rows include the [per-instruction costs](SENTRY.md), 120 clocks for acquisition and 256 for interrupts, handoff and output. The fast-memory stress charges all additional data access costs before the message can hide any of that work. The slowest flash case assumes no benefit from prefetch. Neither model recreates the device buses. The motor processor had at least 227 clocks left at 168 MHz, about 1.35 µs. It needs its own timing test with all required functions.

The [detailed trial](../../revc/evidence/alignment.csv) had no false veto in 240 ordinary cases or 96 accepted time boundaries. A single zero buffer and 96 report timestamps just outside the two boundaries caused a veto on the first affected update. A reversed command took two more updates to detect. A 10% reduction of all main readings took up to 17 more updates on the intermediate joint. With the modeled actuation delay, the first disabled interval came up to **950 µs** after that error. Treat this as a test result, with no guarantee for a different angle, speed or fault. The 96 shared startup errors in scale or position still escaped. Require independent commissioning evidence.

## A shared marker still allows the clocks to disagree

The model groups 50 alternating current samples around the intended midpoint. It captures the simulated encoder near the same time and compensates for a 1.5 µs input filter. Each control update lasts 50 µs. The previous chip-select starts a delay of roughly 40 µs before the next measurement window. The alternative dedicated signal arrives at the window. Each timer then schedules a fixed number of local ticks between readings. A new marker must leave an ongoing count and the preceding window identity intact.

The [interval calculation](../../revc/evidence/align-periods.csv) stresses the monitor at ±3% and the motor processor at the opposite ±100 parts per million. A free-running window can walk more than 2 µs out of phase after just two updates. Even two clocks each off by 50 parts per million in opposite directions can exceed that displacement in about 20 ms. The 2 µs value is a comparison point from the earlier sensor test.

Test 74 timer ticks per sample with a 72-tick alternative. With a ±0.10 µs alternating marker displacement, the 74-tick setting leaves about 1.46 µs or more between the last sample and the first of the next group in the swept cases. The 76-tick alternative leaves less than 0.2 µs at the slow end and 78 ticks overlap. Check the actual input settling, converter sequence, midpoint capture, data transfers and timer routing before accepting 74. The replay shifts only the monitor sample and encoder times. The electrical plant and motor processor stay on the nominal timebase. It models relative clock error, with no claim of a full oscillator or peripheral simulation.

## Keep the timer armed even when data never arrive

A missing message must expire without calling the receiver. The [event model](../../revc/epoch.py) assumes a running local timer and a separate clock-good signal. It requires two complete updates, a startup check and a fresh restart request. It tests expiry ahead of timer wrap and retains a veto after communication recovers. The [fault table](../../revc/evidence/epoch.csv) includes a delayed report, a repeated edge, stale data, counter rollover and a full missing counter period. These are executable rules. No peripheral, hardware interlock or independent clock detector executes in this model.

- Require successive markers to be 3,733–4,001 local ticks apart under the proposed clock assumptions. That range includes a motor period of 48.5 µs at the nominal monitor speed. Both clocks could also run fast together. A valid marker cannot certify absolute speed.
- The receiver checks a complete 72-bit message in six transfers. At 10.5 MHz the bits alone take 6.86 µs. The old upper limit of 640 ticks plus two ticks of timestamp uncertainty could allow 8.56 µs at the slowest tested monitor speed. The new range is 512–598 ticks. Even with two ticks of adverse uncertainty, 600 ticks at 75.013 MHz fit in 8 µs. The fastest case leaves only 34 counts after the assumed service and synchronization delays. Actual transfer stalls remain a qualification issue.
- Waiting for an absent marker can take up to 53.36 µs from the last marker. [The interrupted-clock experiment](CLOCK.md) found hazardous current growth much earlier in its model. Preserve direct shutdown paths and their independent tests.

## Verify the clock source before enabling motion

The proposed test frequency is 77.333 MHz. A nominal 32 MHz input divided by four and multiplied by 29 gives 232 MHz inside the phase-locked loop. Double that and divide by six. The choice leaves room below the 80 MHz processor ceiling and avoids an integer multiple of 4 MHz. The slower peripheral clock would run at half rate. Use the frequency and memory constraints in [TI's data sheet, pp. 26 and 32–34](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=26) and [clock equations, pp. 248–251](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=248).

[TI's errata, pp. 30–33](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=30) report an oscillator correction problem and a possible wrong startup frequency. Require an independent output-to-reference frequency count before permission and retry only while disabled. Check the absolute timebase separately. The ±3% stress is hypothetical for this clock configuration. The data sheet's uncorrected oscillator tolerance excludes the running loop. Neither the oscillator source nor this divider proposal is qualified.

The [static memory description, pp. 19 and 512](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=19) supports zero wait access and a boundary for executable code. Test copy integrity, memory protection, parity, stack, interrupts, bus arbitration, the remaining firmware and every relevant silicon erratum. See the [document record](datasheet-log.md) for provenance.

Run `python3 -B -m revc.native packed`, `python3 -B -m revc.alignment` and `python3 -B -m revc.epoch` in sequence. The [alignment manifest](../../revc/evidence/alignment.json) includes generated code and trace hashes. The [event evidence](../../revc/evidence/epoch.json) covers 168 wrap and fault combinations plus all 269 accepted marker intervals. The event model remains separate from the emulated receiver and motion replay.
