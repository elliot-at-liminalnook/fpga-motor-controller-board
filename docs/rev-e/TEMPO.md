# Let a timer align the current samples

**Schedule one period update ahead in hardware.** Two orders of magnitude separate the processor's remaining time from the time available for a preloaded change. The high-resolution timer on STM32H743 silicon V is a credible candidate. Proving that the processor, bus and timer meet the deadlines together remains open.

## Preserve the current measurement grid

A nominal 20 kHz command interval comprises three 8,000-clock pulses at 480 MHz. Each pulse starts 25 conversions per channel at intervals of 320 processor clocks. Change only the middle pulse by one analog-to-digital converter clock, 16 processor clocks or 33.33 ns. A [timing plan](../../reve/controller/rhythm.h) spreads up to eight changes of one sign over the 20 intervals in a millisecond. It leaves the first and last two intervals of each half millisecond untouched. That gives ±266.7 ppm of correction. Reduce the largest half-width from 3,680 to 3,672 everywhere. This keeps at least 320 clocks from either end even in the shortest pulse. The voltage range costs up to 0.2 percentage points of nominal duty at the top.

- A [second calculation](../../reve/controller/pace_table.h) recomputes the expected table independently of the running accumulator. Across 17 possible schedules, the test caught 32,640 individual bit flips in 1,020 period counts. A bad page, generation mismatch or wrong schedule must inhibit loading. This does not detect damage after acceptance.
- In the [event model](../../reve/evidence/timer_table-events.csv), reset the sampling timer every pulse. Let its first compare occur 110 clocks after reset. The shortest distance to the next sample is 304 clocks. Every nominal schedule gives 1,500 triggers, exactly 25 per pulse. The 110 is an example pre-trigger. Actual analog timing depends on measured trigger-to-aperture latency.
- With no reset, shortening eight pulses preserved the 1,500 count yet **52 of 60 pulses had wrong timing**. Lengthening eight even produced a 1,501st sample. Delaying the first compare to 305 clocks lost eight triggers on shortened pulses. Adding one clock to the master period can leave every sample present but move the endpoint 60 clocks per millisecond. Monitor both the boundary and the converter timing.

## The pulse law barely changed mean torque

Test [128 matched drives](../../reve/evidence/tempo-windings.csv) on H, M83, D50 and D63 at rest and up to 24 rad/s through 8:1. Include 60 A for 25 ms and a reversal to −30 A, 55% inductance, or an 8.4 V drop from 42 V. The validated comparison here is to the existing calculation under identical conditions. It grants no operating rating to these motors. No physical sample or actuator was used.

The [simulation adapter](../../reve/lab/slewed.py) changes actual elapsed time for motion, switching, current integration, analog filtering and the sample grid. It keeps the controller's nominal units, encoder latency in sample counts and update index. It compares against the [original pulse model](PUSH.md). All 2,350,080 timer widths agreed with changes off. Summed winding storage matched the integrated power within 10 nJ. All 1,024 comparisons completed, maximum 66.48 A against the 72 A screen. An overdriven or shorted motor can exceed it in [other cases](SAG.md).

| Change from fixed timing | Largest same-index difference in q current | Largest change in RMS current error during last 20 ms at 60 A | Change in mean torque magnitude at most |
|---|---:|---:|---:|
| Reduce only the ceiling | 0.222 A | 0.39 mA | 0.013 mN·m |
| Lengthen eight per ms | 3.234 A | 4.28 mA | 0.49 mN·m |
| Shorten eight per ms | 3.245 A | 18.54 mA | 0.98 mN·m |
| Alternate eight each way | 0.206 A | 3.40 mA | 0.22 mN·m |
| Compensate a −100 ppm clock with three shorter pulses | 0.222 A | 1.76 mA | 0.16 mN·m |

The q current is the current component producing torque in the model. Correcting constantly in one direction moves the motor's physical time by up to 27.2 µs over 102 ms. Different rotor angles and ripple then contribute to the large same-index error. This is a timer sensitivity study. The simulated phase offset does not qualify tiny torque changes at contact.

## The real risk is a late update

Re-evaluate the [processor schedule](DELIVERY.md) using [earlier select timing](PACING.md). Allow 2,200 clocks before the next select versus 2,272 observed in the healthy stress runs. Shorten the middle pulse **every time** as a timing bound. In the middle instruction estimate multiplied by 1.2, no added work leaves 32 clocks before reload and 341 before the serial deadline. Eight added nominal cycles per pulse leave 12 and 321 respectively. Sixteen miss reload by eight. [Full cost sweep](../../reve/evidence/tempo-clocks.csv). Reserving even 12 cycles is not a measured timing guarantee.

The following is a timer experiment proposal based on [ST RM0433 revision 9](https://www.st.com/resource/en/reference_manual/dm00314099-stm32h742-stm32h743-753-and-stm32h750-value-line-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=1430), tables 307, 318 and 329, §§37.5.4, 37.5.6, 37.5.54 and HRTIM_RSTxR. [ST ES0392 revision 16](https://www.st.com/resource/en/errata_sheet/es0392-stm32h742x743xig-st32h750xb-and-stm32h753xi-device-errata-stmicroelectronics.pdf#page=34) describes synchronization, burst entry and delayed protection issues.

1. Preload the master period. Use the repetition request hrtim_dma1 through multiplexer input 95 to transfer the following period from a checked table by direct memory access (DMA). Require completion before the next update. One 32-bit word every 16.67 µs averages 240 kB/s. That tells us little about the worst delay. Separate current acquisition and sensor publishing still need service.
2. Use master rollover to reset timers A–C for the phase edges and timer D for acquisition. Test D compare 2 routed to HRTIM ADC trigger 1 for all three converters. Program edge compares relative to half the **actual** next period. Use normal preloading and verify atomic updates. Avoid TIM1 internal sync, changes during an active pulse, automatic half-period assumptions and burst-idle transitions.
3. Verify register encoding, reset precedence and latency by independent edge capture. The tables express **elapsed clocks**. They are not register writes. Check a missing transfer, stale bank, stalled timer and torn publication before accepting a mechanism. The [fixed oscillator supervision](../rev-c/CLOCK.md) and analog veto are still required. Check against the [480 MHz ceiling](SCHEDULING.md) with actual frequency tolerance and supply conditions. The positive ends of abstract ±100 ppm trials are timing stress only.

A controlled oscillator is another option. [SiT3808](https://www.sitime.com/datasheet/SiT3808) requires closing an analog tuning loop within the guaranteed tuning range after aging. [SiT3521](https://www.sitime.com/datasheet/SiT3521) adds digital programming and differential signaling. A [CDCLVC1110](https://www.ti.com/lit/ds/symlink/cdclvc1110.pdf) distributes one clock locally with 50 ps maximum specified output skew at equal loads under the indicated conditions. It cannot check failure of that common source. No procurement or synchronization claim for these alternatives. [Source records](../../reve/evidence/region-sources.json).
