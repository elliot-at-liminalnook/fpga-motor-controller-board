# Staggering the checks recovers a narrow timing margin

**Keep a split processor and logic comparison. A fast processor alone still has no demonstrated timing margin.** The previous comparison charged [the CPU for current regulation](SCHEDULING.md) and [the monitor for checking packets](WIRETIME.md). The drive also needs to construct each packet. None of the first 46,656 ways of fitting that job around the control loop passed the middle timing screen. A faster implementation and a different schedule in each of the three switching periods recovered **32 clocks** in a stressed example. At 480 MHz this is about 67 ns. The model with more bus contention still failed.

## Verify what leaves the controller

The [original floating point implementation](../../reve/lab/fixtures/sender_double.h) reproduced 862,088 drive records. The local Cortex-M7 emulator stopped at `vabs.f64`. That result concerns the emulator. It cannot establish a silicon limit. A [first integer replacement](../../reve/controller/sender.h) matched those same records and the emulated implementation agreed on 6,042 individual calls. A value 1.6026743650436401 radians away from electrical zero should produce 16,717 counts and returned 16,716. The opposite sign also failed.

The [revised implementation](../../reve/controller/report.h) represents the radians-to-code factor with seven more fractional bits and accumulates displacement with 30 fractional bits. It checks two 12-bit values in each 32-bit word. Each half has space to add 4,096 before subtracting the prior count. This prevents subtraction in the low half from contaminating the high half. An invalid high nibble triggers a separate alarm. The code still depends on correctly aligned little-endian transfers.

- 438,232 tests span the nearest binary32 values on both sides of every angular rounding boundary in the ±7 radian implementation range, signs, zeros and powers of two. Neither of the old errors recurred. The largest single displacement error on these inputs was below 5 × 10⁻¹⁰ counts. A reading arbitrarily close to an accumulated threshold can still change the last bit.
- 10,000 additional comparisons exercised missing rails, adjacent differences including 95, 96 and 97 counts, changing signs, raw data at either end of the central aperture and repeated values. Independent software generated the expected bytes.
- All 858,284 packets on a new lot (5567) matched. The processor emulator reproduced all 6,036 sampled calls on that lot. Maxima for the two halves fell from 484 + 1,296 to 346 + 953 middle-model clocks, about 27% combined. These timings are estimates from instruction traces on different devices. Neither experiment times a physical controller.

[Baseline calls and receipt](../../reve/evidence/send.json) · [revision and processor replay](../../reve/evidence/report_clock.json) · [updated estimates](../../reve/evidence/report_clock-load.csv)

## Reserve the reload deadline first

A 20 kHz frame has 24,000 clocks at 480 MHz. Each of the three 60 kHz pulses has 8,000. The sender first checks 13 early samples, then the 12 central samples, actual voltage-derived displacement, angle and sensor record. The check uses no samples after number 18 in the most recent pulse. The final packet needs the decision that uses that observation. Any unused part of the slot can publish it. Remaining work delays the next slot.

Choose how many central conversions to process early (0 through 11), then insert the early check before that chunk, after it, or after the motor update. Reusing the same order in all slots [missed the stressed middle-model reload](../../reve/evidence/delivery-summary.csv) by at least 136 clocks. Instead enumerate 36³ schedules with [a periodic calculation](../../reve/lab/slot_order.py). A job chain with fixed release times finishes at the later of its unconstrained finish and the incoming delay plus its work. Carry the resulting unfinished work across each slot and across the frame boundary. Reject growing backlogs. Recheck selected schedules with [the sequential event model](../../reve/lab/combined.py).

| Drive CPU model with the revised sender | Packet deadline after reload | Scheduling allowance per pulse | Passing orders / 46,656 | Worst stressed reload room for selected order | Packet room |
|---|---:|---:|---:|---:|---:|
| Middle | 4.958 µs | 120 clocks | 1,843 | 250 | 926 |
| Middle, extra alignment and transfer costs | 4.958 µs | 276 clocks | 24 | 32 | 521 |
| Middle | 2 µs | 120 clocks | 0 | 64 | −264 |
| Busy | 4.958 µs | 120 clocks | 0 | Unstable | Unstable |

The 4.958 µs deadline is the FPGA select signal. The 2 µs alternative would give the separate software checker more time. Each passing order must fit 19,200 nominal clocks and meet all deadlines under 1.2 times cost. The 276 clocks comprise 240 for transfer setup and 36 for potentially unaligned loads. These are assumptions. The counts include equivalent choices when there is no split. Never interpret pass counts as a manufacturing yield.

The stressed order with the extra costs uses all 12 samples together. It performs the **first** early check after issuing the command to avoid the frame's busiest computation. The other two slots perform the check earlier. In the most loaded slot it finishes motor computation 32 clocks ahead of the deadline, then reports 1,859 clocks into the next pulse. The next motor update starts with that debt.

This remains a processor workload estimate. Supply the three phase buffers coherently and show how a driver exposes halfword-aligned, contiguous histories across a ring wrap. The second witness sender, host authorization, recorder traffic, clock alignment, actuator algorithms, release jitter and real memory system remain open. The difficulty motivates testing a simpler acquisition boundary or shifting work off the main processor.

[Selected orders](../../reve/evidence/periodic-summary.csv) · [individual slot timing](../../reve/evidence/periodic-timeline.csv) · [full single-order failures](../../reve/evidence/delivery-all.csv) · [reproduction](../../reve/README.md#exercise-the-withdrawal-monitor-on-serial-histories)
