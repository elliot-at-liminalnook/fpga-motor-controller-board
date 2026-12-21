# A single processor is still a contender for one fast axis

**Keep a 480 MHz Cortex-M7 as the control comparison. Require timing measurements before trusting it.** The measured instruction traces fit a middle cost model with the [prepared algorithm](PREPARED.md). Under more contention the last slot misses even with 22% of the frame unused. There is no demonstrated timing margin for a production configuration.

## Budget each deadline

One 50 µs frame contains three 16.67 µs switching periods. Clocks per frame are 8,400 on the STM32G474 model and 24,000 on the STM32H743 model. Getting the total under budget is insufficient. A voltage command waiting for an unavailable sample cannot use an earlier idle cycle. The [scheduler](../../reve/lab/pulse_budget.py) assigns a time to every sample and compares ways to divide the accumulation.

- Replay the [compiled control](../../reve/evidence/ahead-tasks.csv) from 256 frames of eight moving windings per variant. Include startup and disturbed movement. On each processor model, 7,680 calls across three designs and another 2,560 after moving the calculation matched native states and outputs. Clang targeted each core separately. The [separate converter workload](../../reve/evidence/gather-chunks.csv) checked 640 sums and invalid combinations including bad codes outside a window.
- Cost each task at the greatest observed value in its group. On the M7 moving historical terms earlier reduces the angle estimate from 3,681 to 1,781 proxy cycles. The second retirement now costs up to 1,636. Each prepare and issue costs up to 961 and 793. This spreads work across the three intervals.
- In the first interval, finish the previous retirement and the remaining samples of the previous carrier before the angle update. Prepare each new voltage calculation while the converter runs. Gather the prefix, the first part of the decision window and the rest when due. The next interval gathers the tail. The full path uses all 25 readings per phase for the slower observer. The reduced paths keep only the fast window.
- Charge the time after the last sample midpoint for conversion, transfer and synchronization. Include one entry per carrier, combining partial results, six timer writes and a guard. Require both 20% free frame capacity and completion after separately increasing execution costs by 20%. These are screens for software headroom and unmodeled memory traffic. They do not establish a maximum execution time.

| Allowance in core clocks | G474 | H743 |
|---|---:|---:|
| Sample midpoint to data ready | 63 | 124 |
| Last transfer and visibility | 28 | 80 |
| Entry and dispatch | 56 | 160 |
| Combining sums | 42 | 64 |
| Write and reload guard | 84 | 240 |

The middle estimates reuse [the M4 instruction penalties](DISPATCH.md) as a common single-issue sensitivity case. The [M7 technical reference, ch. 1](https://documentation-service.arm.com/static/5e906d72c8052b1608760d63) describes dual issue and tightly coupled memory. Parallel issue may save cycles. It cannot guarantee memory access time. The emulator checks arithmetic and reports executed instructions. It does not measure cycles, exceptions, peripheral bus contention, cache invalidation, digital isolation or gate delays. Test real compiler scheduling, converter overrun, interrupts, recorder traffic, source impedance and timer error together before dropping a separate fast path.

## A late calculation breaks the schedule

Numbers are minimum clocks left at a reload. Negative means a missed update. Each cost model may choose its own split. The last column uses the middle model's same split. The busy case adds transfer, branch and floating-point cost.

| Path and short window | Middle frame cost | Middle | Busy | Middle ×1.2 |
|---|---:|---:|---:|---:|
| G474, simplified speed, hardware sum 8 | 7,586 | −460 | −1,925 | −1,114 |
| H743, full observer, fixed gain 12 | 14,646 | 360 | −1,958 | −807 |
| Move history earlier, fixed gain 12 | 14,582 | 676 | −87 | 435 |
| Move history earlier, per-code correction 8 | 17,480 | 759 | −584 | 107 |

At 12 readings with fixed gain, adding the first ten early leaves 676 clocks (1.41 µs). The fast corrected path at eight readings leaves 107 clocks (0.223 µs) in the stretched case. At 12 with correction it misses by 71. The G4 hardware sum is optimistic. It omits raw rail checks, triggers for just the desired readings and lost information from individual codes. The [earlier warning](SPLIT-TEST.md) still applies. Other processors, additional execution resources on [TI's F28P65x](https://www.ti.com/lit/ds/symlink/tms320f28p650dh.pdf) and a less demanding axis remain credible. No costs here include a second fast axis.

## A feasible clock ratio still needs a simultaneous sample

The H7 candidate is **STM32H743ZIT6 silicon V** (revision code 0x2003). [DS12110 rev. 11, §3.28.1 and table 9](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf) identifies possible 144-pin package signals. PF11, PF13 and PF9 on pins 49, 53 and 21 each reach input 2 of a different analog-to-digital converter (ADC). PC6/PC7, PC8/PA8 and PA9/PA10 reach timer pairs A, B and C. These are candidate functions only. No board pin assignment, noise, isolation or simultaneous routing is verified.

- [RM0433 rev. 9 §25.4.3, tables 212 and 307, §37.5.54](https://www.st.com/resource/en/reference_manual/dm00314099-stm32h742-stm32h743-753-and-stm32h750-value-line-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf) supports investigating the CPU clock as the timer source (HRTIMSEL 1, CKPSC 101), 8,000 clocks per pulse and 320 per converter trigger. Trigger 16 selects HRTIM trigger 1 on the regular paths. This crosses clock domains. Verify a common starting epoch and trigger delay on all three converters. Keep the 60 kHz pulses internally aligned without using TIM1 synchronization.
- At a 240 MHz bus clock, synchronous divide by four and revision V's further divide by two give a 30 MHz converter clock. Twelve bits on the fast inputs use 2.5 sampling plus 6.5 conversion clocks, leaving room in 20 clocks. Half the sampling time plus conversion gives the 124 CPU clocks above. Pre-trigger for latency (up to 2.25 converter clocks in the indicated mode). [DS12110 tables 174–176](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf#page=272) give 39 MHz under the indicated fast-channel conditions and limits on the source. Resolve supply tolerance, multiplexing, reference settling and skew. A common trigger alone cannot establish simultaneity.
- [ES0392 rev. 16 §§2.2.16, 2.9 and 2.15](https://www.st.com/resource/en/errata_sheet/es0392-stm32h742x743xig-st32h750xb-and-stm32h753xi-device-errata-stmicroelectronics.pdf) motivates three separate regular streams using direct memory access and avoiding burst mode, injected conversions and internal synchronization. Confirm revision before use. At 16 bits each, three streams need 9 MB/s before metadata. The G4 comparison uses a synchronous 42 MHz converter and 6.5 + 12.5 clocks. Check the prescaler and concurrent trigger limitations in [ES0430 §2.7.11](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf).

[Full slot table](../../reve/evidence/allocation-slots.csv) · [Timing cases](../../reve/evidence/allocation-timing.csv) · [Processor documents](../../reve/reference/processors.tsv) · [Hashes](../../reve/evidence/processors-sources.json) · [Manual hash](../../reve/lab/clock_manual.py) · [Reproduce](../../reve/README.md#schedule-the-prepared-current-loop)

## More memory can keep individual correction affordable in time

**Expand the 24 KiB table once to 48 KiB.** With the [same 12-reading schedule](../../reve/evidence/expanded-timing.csv) this drops estimated frame work from 17,924 to 14,870 middle cycles and changes the timing margin at 1.2 times cost from −71 to +418. It still misses a reload by 131 clocks in the unstretched busy case. The CPU would need protected fast storage for all 48 KiB, signal history and stack in addition to DMA buffers elsewhere. No credit for temperature stability, nonlinear correction quality or cache behavior follows from this change.

[The expanded table](../../reve/controller/expanded.h) maps each of 4,096 raw codes per phase directly to its calibrated signed result in units of 1/32 count. A rejected code contributes 4,194,304. In a group of up to 25, even one such code with 24 maximally negative readings exceeds the largest legal total of 1,638,375. Even 25 rejected codes fit a signed 32-bit sum. Check out-of-range transfer bits separately. A damaged or stale table still needs independent validation.

[240 Arm replays](../../reve/evidence/expanded-calls.csv.gz) matched independent sums and flags. Tests insert rail and malformed values at every position of four lengths. The comparison holds the compact tables' control law fixed and measures the replacement reduction independently. [Code, compiler and input hashes](../../reve/evidence/expanded.json).
