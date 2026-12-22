# The sensor wire can consume more time than the vote

**Test both a small logic device and a separate processor.** At the full 83.33 ns return interval, all six logic placements and source combinations on the small device passed a first estimate of data arrival. At 41.67 ns all six missed it. On a 168 MHz processor, the difference between starting early and late cost more time than the check itself. The source must finish a trustworthy reading first.

[Comparison contract](LOGIC-TEST.md) · [hardware decisions](MONITOR.md) · [routing table](../../reve/evidence/monitor-fit.csv) · [signal timing](../../reve/evidence/wiretime.csv) · [processor calls](../../reve/evidence/inspect-calls.csv.gz)

## Distinguish logic speed from reading an external sensor

We synthesized the entire [monitor](../../reve/controller/rtl/monitor.sv) and automatically placed its pins three times per family and edge selection. No board assignment or programming file is involved. We used the existing offline [Yosys](https://github.com/YosysHQ/yosys) and [nextpnr](https://github.com/YosysHQ/nextpnr) packages. The [receipt](../../reve/evidence/monitor_fit.json) records software identities and mapping commands. The internal target is 29 MHz for 24 MHz operation.

| Device and late sampling | Internal maximum clock across three routes | Logic | Memory blocks | Multipliers | Pins in test |
|---|---:|---:|---:|---:|---:|
| iCE40UP5K, SG48 | 32.11–34.50 MHz | 1,302 / 5,280 cells | 2 / 30 | 0 / 8 | 33 / 39 |
| ECP5-25, speed 6, CABGA256 | 88.63–98.78 MHz | 1,061 / 24,288 combinational | 1 / 56 | 0 / 28 | 33 / 197 |

The 16-bit reason output is exposed to the test. A later design could transfer it through the recorder to save pins. The small device already uses 85% of its test pins. Internal resources and clock pass their screens. The hardware test omits command validation, recorder memory, independent acquisition and current control. Its pin count and cost are incomplete.

The initial route screen subtracts the slowest register-to-pin and pin-to-register delays anywhere on the device. A 25 ns external allowance missed the first small-device route by 0.308 ns. The reported paths actually involve command renewal and eligibility. We rerouted the same maps and seeds with endpoint reporting. Each repeated clock, critical path and utilization report had to match. We then charged the specific select and serial clock output delays, kept the larger reported input maximum across all pins, and replaced the external allowance with source-specific times.

## The first bit has its own deadline

The serial peripheral interface (SPI) sends 96 bits per lane at 12 MHz. The source presents the first bit after select. It launches following bits after falling clock edges. The receiver may read at the rising launch edge or wait one more internal clock until the next falling launch edge. The outgoing edge must reach the source before its response can return. The later choice gains 41.67 ns in maximum delay. It needs an independent minimum-delay check to ensure that the following bit never arrives too early.

| Hypothetical source at 3.3 V | Output after select, maximum | Later data, maximum | First bit room, worst of three late routes | Later bit room |
|---|---:|---:|---:|---:|
| [STM32G474, DS12288 Rev 6, Table 89](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=172) | 34 ns | 12 ns | 6.15 ns | 27.17 ns |
| [STM32H743 Rev V, DS12110 Rev 11, Table 195](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf#page=301) | 27 ns | 16 ns | 13.15 ns | 23.17 ns |

For the G474 example subtract 7.213 ns for select, 34 ns for the transmitter, 31.974 ns for the return inside the FPGA and an assumed 4 ns for the two board paths and clock uncertainty from 83.333 ns. An isolator, longer cabling or different load could consume that margin. The 4 ns allowance is a sensitivity input. For the first edge we assume four 168 MHz peripheral clock periods of select setup for the G4 and budget two 120 MHz periods for the H7. The latter is our interpretation of a table with no clear time unit on this entry. The narrowest select margin is 5.66 ns. Verify this interpretation, digital pin configuration, minimum and maximum paths, actual capacitance, startup state, earliest output transitions and hold requirements before using any result. No board-level timing or simultaneous measurement is qualified.

## The same check can run in software

A [second C implementation](../../reve/controller/inspect.h) matched every wire observation, including flags on clipped inputs. We cross-compiled it for Cortex-M4, replayed 3,716 calls including all 192 single-bit corruptions in the [instruction emulator](SCHEDULING.md), and checked state and output against native execution. The middle estimate peaks at 459 clocks, the stressed estimate at 601. Both exclude the permission sequence, electrical trips and command validation. This is deliberately favorable to software.

| 168 MHz processor, two parallel lanes | Transfer starts after boundary | Clocks after transfer and 160 reserved | Middle estimate spare | Busy spare |
|---|---:|---:|---:|---:|
| 10.5 MHz | 5 µs | 264 | −195 | −337 |
| 10.5 MHz | 2 µs | 768 | 309 | 167 |
| 21 MHz | 5 µs | 1,032 | 573 | 431 |

With 10.5 MHz and 5 µs, even omitting the reserved work leaves only 424 clocks. 3,181 middle estimates then miss. Faster transfer must meet the source's first-bit and subsequent-bit timing. At 21 MHz half a clock is only 23.81 ns. H7 data up to 16 ns after the edge plus 4 ns of G4 input setup would leave 3.81 ns for wiring and timing uncertainty. The first bit must be requested early. Separate receive buffers, pin availability, bus arbitration, command proof and a stuck-processor veto remain untested.

[Processor estimates](../../reve/evidence/inspect-timing.csv) · [C and emulator receipt](../../reve/evidence/inspect.json) · [G4 source records](../../reve/evidence/readout-sources.json) · [H7 source records](../../reve/evidence/processors-sources.json)
