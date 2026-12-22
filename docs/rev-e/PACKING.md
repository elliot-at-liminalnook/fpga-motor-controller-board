# A single fast drive core fits only with tightly scheduled help

**Keep one fast current loop per motor, a separate permission circuit and shared network service.** Reusing samples and preparing timer choices ahead of time recovered a narrow processor budget. With 20% more time per operation the drive finished as little as **63 core clocks** before the next switching deadline. Increasing the assumed cost of checking sample availability from 24 to 48 clocks per group missed the deadline by 15. This drive has no demonstrated hardware timing margin.

[Question](PACKING-TEST.md) · [Earlier failure](ENDPOINT.md) · [14,688 schedule combinations](../../reve/evidence/free_slots-timing.csv.gz) · [Individual jobs](../../reve/evidence/free_slots-jobs.csv.gz) · [Motion results](../../reve/evidence/bank_motion-loads.csv)

## Move the buffer boundary instead of moving the samples

Start a group of 25 samples six readings before a switching period ends. The new group contains six readings from the prior pulse, seven early readings and the twelve used for the fast decision. Alternate buffers. Reserve one unused halfword at the beginning of each 26-halfword row. The reporter now has one individual reading followed by twelve aligned pairs. The current controller sees all the original information in exactly the same places. This is a proposed use of the [STM32H743 direct memory access controller](https://www.st.com/resource/en/reference_manual/dm00314099-stm32h742-stm32h743-753-and-stm32h750-value-line-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=647), RM0433 rev 9 §§15.3.10–13 and 15.5.6. Use single halfword transfers, no packing or bursts, three streams and two locations per stream.

| Cortex-M7 implementation | Six samples × three phases | Seven | Twelve | Total middle clocks | Compiled bytes |
|---|---:|---:|---:|---:|---:|
| [Original variable groups](../../reve/evidence/expanded-loads.csv) | 340 | 358 | 476 | 1,174 | 1,058 |
| [First fixed groups](../../reve/evidence/strip-groups.csv) | 267 | 413 | 527 | 1,207 | 1,538 |
| [Keep short-lived temporary values](../../reve/evidence/panel-groups.csv) | 203 | 233 | 329 | 765 | 1,478 |
| [Shared buffer and check three writer positions](../../reve/evidence/bank-groups.csv) | 294 | 323 | 424 | 1,041 | 1,784 |

The first version spilled values to memory and left two variable loops. The next forced inlining and separated pairs with compiler constraints. These emit no hardware barrier. In both versions, 378 emulated calls matched the independent signed totals and rejection flags. In the [shared implementation](../../reve/controller/bank.h), 474 calls included rail errors, upper bits, signal validity, sequence and writer position. All 300 malformed or rail groups were refused. The checks require stable visible halfwords. A position counter alone repeats every two pulses. All six trials with an indistinguishable 50-reading displacement passed. A separate timeout and observed transfer progress must prevent that ambiguity.

The [same-buffer replay](../../reve/evidence/bank-streams.csv) exposed the rows in order. It poisoned the unread region before each reuse. On 857,783 new physical-model packets from eight motors and 10,000 synthetic inputs, all 2,603,349 signed group results and all reporter bytes matched separate calculations. The lookup table was synthetic. This comparison tests indexing and agreement. It cannot certify the physical conversion, the DMA handoff, the start-of-stream fill or the processor's response to a stalled writer.

## Give the FPGA the exact boundary

The [timing list](../../reve/controller/patterns.h) stores 17 × 60 periods in 4,080 bytes of protected memory. At each marker, recompute the desired signed pattern and compare **every** word on the chosen page. The [17 choices and 32,640 single-bit corruptions](../../reve/evidence/patterns-bits.csv) matched the expected results. Selecting an intact page cost at most 610 middle clocks versus 4,323 to rebuild. Memory corruption after checking, the actual hardware latch and pointer handoff remain open.

The [scheduler](../../reve/lab/free_slots.py) starts each carrier with unpaid work from the previous pulse. It keeps the earlier 240-clock sender setup, 36-clock alignment allowance, 160-clock dispatch and 240-clock write guard. Add 16 per timer transfer, 24 per group for status collection and 160 per background service slice. Keep the 2,200-clock packet deadline from [the clock study](TEMPO.md). Use a fixed order. Defer the first early report until after the duty decision in slot zero. In slots one and two, report before summing the last group. Require three periods of 60 pulses to settle to a repeating workload. All 17 timing lists had the same final debt at the chosen settings.

The [foreground](../../reve/evidence/free_slots-edge.csv.gz) and [availability](../../reve/evidence/free_slots-read.csv.gz) results assume visibility 44 clocks after each 320-clock conversion interval. Only use the idle time before a future conversion is due. The [background windows](../../reve/evidence/free_slots-windows.csv.gz) include the [2 kHz balance law](../../reve/evidence/patterns-calls.csv), prior and midpoint permission diagnostics, status encoding and timer selection. Costs are maxima of samples in the instruction emulator. Time slices assume preemption with bounded overhead, sufficient memory bandwidth and a regional service that handles network, logs and setup separately.

- The software permission routine could not finish within 5 µs. Use the independent [FPGA reader](RENEWAL.md) on that boundary. The drive processor may replay the captured event diagnostically within 250 µs. It cannot grant or prolong the authority. Preset a behavior update only behind the live veto.
- Sample the inertial and wheel inputs 50 µs early. Require computation to finish 8 µs before each half-millisecond boundary. Prepare the return snapshot from 250 µs before the next epoch, with its original date, ready 20 µs early. This changes telemetry age. Reporting a new state in the first 20 µs failed the middle estimate.
- Require the timing marker by 97 µs before the next epoch and finish the list 25 µs before it. Rebuilding from scratch failed. A separate full software packet precheck cost another 1,519 clocks plus scheduling and failed the capacity screen at these settings.

The selected order passed all 17 periods at normal and stretched middle costs. Minimum stressed margins were 63 clocks (131 ns) for control and 388 (808 ns) for publishing. The 20% utilization screen retained only 416 additional clocks per millisecond. Doubling context-switch cost to 320 erased that margin. The busy-memory estimate passed **no** schedule. No claim follows for another processor, other simultaneous applications or an operating system.

## A slightly older measurement had little effect on this wheel

The [motion replay](../../reve/lab/bank_motion.py) used 16 new installations, a 34 cm inertial sensor mount, 0.6 per second tilt correction, 3° initial lean and 20 or 40 N pushes. It increased the age of both feedback paths by the proposed lead. Each 1.8 s trial used the reduced wheel and a separate switched three-phase model. At 0, 50 and 500 µs extra age all 32 trials per model passed. In the switched case, 50 µs changed peak pitch at most **0.0592°**, peak travel by **0.653 mm** and winding loss by **0.069 J**. At 1,500 µs every trial withdrew on stale data immediately. Losing balance after withdrawal remains a physical problem.

The motion model uses the original numerical current controller with the prescribed feedback ages. The schedule uses measured instruction paths and assumed costs. They do not execute concurrently on a real processor. The next discriminating test is to bound DMA visibility, independent writer evidence, angular capture, timer ownership, local behavior and veto propagation together under traffic. [Reproduce the comparisons](../../reve/README.md).
