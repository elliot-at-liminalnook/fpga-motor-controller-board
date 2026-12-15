# Check every pulse and compare the first one with the command

**Keep both tests for the high-current candidate.** The separate motor monitor can spot a wrong command in the [first cycle](EDGE-COVERAGE.md). The new programmable logic caught 1,242 out of 1,242 symmetric 95 ns width changes in individual cycles, including the previously invisible third cycle. It missed all 207 identical changes repeated three times. The two checks cover different failures.

This is a proposed external veto. Neither check sees a driver or transistor that fails after the sampled pins. Keep the independent current cutoff, rail protection, clock supervision, physical stop, startup qualification and load support.

## The missing first pulse needed a faster check

Three switching cycles fit in one 50 µs control interval. The [monitor](../../revc/rtl/repeat_guard.sv) checks each transition against the preceding one on the same wire. An independent 96 MHz clock should count 1,598–1,602 ticks between successive rising edges. The final falling edge can shift with the [small clock correction](EDGE-COVERAGE.md#the-monitor-needs-a-limit-on-how-quickly-time-can-change). It gets a range of 1,596–1,604. Each phase must leave both outputs off for 4–7 samples at every change of side.

Counting occurrences alone sometimes took **49.48 µs** to find a missing first pulse. The revised logic also checks the state of all six commands at seven instants when every allowed pulse agrees. The [calculation](../../revc/evidence/repeat-levels.csv) covers all 18,817 timer settings from 8% to 92% nominal duty. The smallest margin is 10 monitor clocks. With these checks the longest missing or held-pulse response was **7.81 µs**. A damaging current rise can still precede detection.

The [bounds](../../revc/evidence/repeat-bound.csv) include 100 parts per million on each clock in opposite directions, 6 ns error at each switching edge, 100 ns of marker motion and integer sampling. They assume the synchronizers have no further uncertainty. A missing marker, a short glitch, a failed monitor clock and an actual switching fault have different consequences. Verify analog timing and each independent stop path.

## How the checker failed and where it helped

The [compiled logic](../../revc/test/repeat.cpp) saw 9,204 cases for each of two counter implementations. [All results](../../revc/evidence/repeat-trials.csv) match between implementations. Timing counts begin at the first potentially affected edge or missing marker. One tick is about 10.42 ns. The result ends at the digital veto.

| Test | Vetoes | Consequence |
|---|---:|---|
| Nominal clock range, sensor and marker displacement | 0/1,242 | No unwanted stops in this set. |
| One symmetric width error of 95.24 ns | 1,242/1,242 | A bad first cycle may wait for the following one. |
| Symmetric error of 47.62 ns or 11.90 ns | 621/1,242 and 41/1,242 | Small errors can fit the allowed timing range. |
| Advance one whole pulse by 47.62 ns | 621/621 | An equal width can still be misplaced. |
| Move only the falling edge by 47.62 ns | 518/621 | The last edge has a wider timing allowance. |
| All three widths wrong by 95.24 ns | 0/207 | Require comparison with the intended command. |
| Missing or extended high command | 621/621 each | Check known states as well as timing. |
| Both sides switch together or both stay off too long | 621/621 each | The independent gate interlock is still essential. |
| Missing marker | 207/207 | The timeout starts at the last valid marker. |
| Stopped, slower or faster system clock | 32/32 each | Up to 8, 12 and 6 ticks respectively. |

## Two motors can share one checker with a shared failure risk

The [two-motor trial](../../revc/test/repeat_two.cpp) replays the captured outputs of two 42 ms Arm simulations, one commanding 50 mA and the other 30 A. Each includes both directions. Both use the six-sample heavy winding. Verilator runs the [two sets of digital logic](../../revc/rtl/repeat_two.sv) together. At three clock ratios both continued. A third-cycle substitution on either motor affected only that motor's permission in all six [negative trials](../../revc/evidence/repeat-pair.csv). The veto took 8–9 ticks, about 83–94 ns. Replay starts from recorded commands and does not feed the veto into the earlier motor simulation.

The [placement runs](../../revc/evidence/repeat-fit.csv) include the [fast clock check](RELOCK.md), startup authorization and status outputs. The smaller counter starts at an offset so rollover indicates a late edge. Each row uses 20 starting placements. Reserve requires 20% free cells and 20% of the 96 MHz period remaining on the slowest internal path.

| Device and counter | Motors | Logic cells used | Estimated maximum clock | Routes meeting 96 MHz | With reserve |
|---|---:|---:|---:|---:|---:|
| HX1K ordinary | 1 | 513/1,280 | 105.7–123.3 MHz | 20 | 5 |
| HX1K offset | 1 | 375/1,280 | 120.3–142.5 MHz | 20 | 20 |
| HX1K offset | 2 | 741/1,280 | 116.7–132.9 MHz | 20 | 18 |
| LP384 offset | 1 | 375/384 | Placement failed | 0 | 0 |
| UP5K offset | 1 | 375/5,280 | 49.3–55.6 MHz | 0 | 0 |

At the [earlier $8.09 device listing](CLOCK.md), sharing reduces the logic device estimate to $4.05 per axis. Include the clock source, configuration storage, power, assembly, routing and test separately. The two-motor case uses 34 pins. One clock, package or configuration loss can affect both motors. Keep indispensable supports in separate failure domains. Place and route here estimates internal paths only. External pins, link timing, configuration startup, metastability and the rest of a production system remain open.

## Move a current measurement to expose the real clock

The processor's system clock can drive PA8 at one sixteenth of its 168 MHz rate. The [38-role alternative](../../revc/evidence/repeat-pins.csv) moves the V phase magnetic measurement to PA9 on converter 5. The 16 transfer channels are unchanged. The check compares pin function, package lead, clock source and divisor with [ST's original tables](datasheet-log.md#forward-the-processor-clock-without-giving-up-a-fast-converter). Check USB reset behavior and noise on the analog input between the clock and the U phase output. A working system clock does not establish that the switching timer or software is running.

## Reproduce the result and keep the limits visible

Run `python3 -B -m revc.repeat_pins --local`, `python3 -B -m revc.repeat`, `python3 -B -m revc.formal_run repeat` and `python3 -B -m revc.repeat_fit`. The [test record](../../revc/evidence/repeat.json) and [placement record](../../revc/evidence/repeat-fit.json) identify the sources and tool versions. The [formal results](../../revc/evidence/formal-repeat.json) check equivalence of both full-width edge counters, direct veto, sticky faults and qualification for a new arm command. Both deliberately broken counters failed. The sequencer supplies the synchronous arm and proof inputs. No assertion proves a physical startup test or asynchronous stop circuit. The [same tool and license record](CLOCK.md) applies. Release remains blocked.
