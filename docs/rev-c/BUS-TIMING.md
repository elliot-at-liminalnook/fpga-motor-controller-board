# Plan short motor buses for two drives at a time

**Use two motors as the starting point for one CAN FD motion link.** CAN FD is a shared bus that switches to a faster speed while sending data. Three motors, one clock packet and one diagnostic packet could occupy 1,018.2 µs of a 1,000 µs period under the frame bounds below. Two occupy 747.4 µs. Neither number includes time in the gateway or processor. This is a sizing test for the [current command proposal](COMMANDS.md).

## The packet contents change the time on the wire

At 1 megabit per second for priority arbitration and 5 for data, the [160 simulated commands](../../revc/evidence/bus-time.json) took 117.2–122.6 µs each. Reserve 135.4 µs without relying on convenient data. A run of repeated bits forces the sender to insert a bit of opposite polarity so receivers can keep time.

| Proposed transfer | Bytes | Longest at 1/5 Mbps | At 1/4 | At 1/2 |
|---|---:|---:|---:|---:|
| Clock | 16 | 70.4 µs | 80.0 µs | 128.0 µs |
| Independent power allowance or receipt | 32 | 103.4 µs | 121.25 µs | 210.5 µs |
| One command, state or diagnostic message | 48 | 135.4 µs | 161.25 µs | 290.5 µs |
| Discovery, outside motion | 64 | 167.6 µs | 201.5 µs | 371.0 µs |

These are 11-bit identifiers. The [frame counter](../../revc/bus_time.py) varies all identifier and payload bits, with an active transmitter, successful acknowledgment, standard checks and the intermission. A longest frame need not be a legal application packet. Summing individual maxima also discards correlations. It gives a conservative capacity bound. A missed bound calls for a tighter schedule or test.

- A frame with 64 data bytes has 29 slow and 550 fast bits before variable insertion. A 29-bit identifier adds 19 slow bits. The two rate transitions together cost one slow bit and one fast bit when both phases sample at the same fraction of a bit.
- Count inserted bits from the start through the payload. After the final payload bit, fixed stuffing takes over. Count four check-count and parity bits, 17 or 21 checksum bits and six or seven fixed bits. Include the acknowledgment, its delimiter, seven end bits and three idle bits.
- Track the last bit and run length. Retain the longest route to each state at each step. The rate switch follows the fixed sequence 10, so all paths meet at the same state. A second counter replays a [concrete bit pattern for each maximum](../../revc/evidence/bus-time.csv). Tests also enumerate all 2,048 base identifiers for a zero-byte packet and all one-byte payloads for selected identifiers. No electrical receiver or error retransmission ran here.

The [moteus register protocol](https://mjbots.github.io/moteus/protocol/can/) can use smaller messages. The example writes mode and [five control values](https://mjbots.github.io/moteus/protocol/registers/) at 0x020–024. It requests mode through quadrature current and three one-byte values for voltage, temperature and fault. With 16-bit values for the two groups of five, allow 24 bytes out and 20 back after padding. With floating point values allow 32 each way. Use extended identifiers for both directions in this comparison. These messages omit our future execution time, session and independent allowance. We have no proof of simultaneous application on a commercial drive.

## Change the timing source and avoid sharing a startup pin

The [earlier monitor](PULSE-CAPTURE.md) ran at 77⅓ MHz from a 232 MHz oscillator inside its clock multiplier. No allowed even divider on the secondary output creates an integer number of clocks per 5 Mbps bit. With the original clock tree, the monitor cannot use this timing. The motor processor's 84 MHz divided clock also misses 5 Mbps.

Try a separate **30 MHz crystal on each processor**, with the bus peripheral taking the crystal frequency directly. Divide by 5, multiply by 56 and halve for 168 MHz on the STM32G474. Divide by 4, multiply by 31, double and divide by 6 for 77.5 MHz on the MSPM0G3507. At 40 MHz, use 5, 42 and 2 for the first processor and 8, 31, double and 4 for the second. Retain independent supplies and startup checks.

| Bus clock | 1 Mbps segments | 5 Mbps segments | Sampling point |
|---|---|---|---:|
| 30 MHz | 1 + 19 + 10 | 1 + 3 + 2 | 66.67% |
| 40 MHz | 1 + 24 + 15 | 1 + 4 + 3 | 62.5% |

Read each row as one clock to synchronize, then the clocks before and after sampling. These are durations, not encoded register values. The 30 MHz case matches [mjbots' timing guidance](https://mjbots.github.io/moteus/integration/can-fd/). Check the synchronization correction limits on the selected controller. The [clock table](../../revc/evidence/network-clock.csv) only tests integer feasibility.

The [12 timing replays](../../revc/evidence/clock-change.csv) substitute 77.5 MHz into the previous 74-bit prefix workload. Assume up to 100 parts per million on each independent clock in opposite directions, 4 µs delay and 64 clocks per copy. The minimum time left to save the rising and falling edges was 281 and 255 monitor clocks. Pulse and current checks retained at least 405 and 615 clocks. This reuses a workload. It does not rerun the motor or establish that a crystal starts, settles or survives a fault.

The [32-pin search](../../revc/evidence/network-clock.json) found no external clock solution that avoided default boot communications under the existing reservations. Moving the midpoint input and sharing boot receive pin 15 with the serial clock would give three crystal choices. Prefer the 48-pin MSPM0G3507SPTR for further work. One mapping fits all 22 functions, keeps all four boot pins clear and leaves 15 unassigned after reservations. Check the independent veto, startup levels, routing and electrical loads before relying on it. [DigiKey's indexed price](https://www.digikey.com/en/products/detail/texas-instruments/MSPM0G3507SPTR/22106901) was $1.7216 at 100, about $0.15 above the [smaller monitor](SENTRY.md).

## Timestamp the start of each frame on a fixed clock

On the STM32G474, reserve timer TIM3 for this job. The bus controller's own counter counts variable bit times. [ST RM0440, pp. 1990–1991](https://www.st.com/resource/en/reference_manual/dm00355726-stm32g4-series-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf#page=1990) explains how to capture the timer at the start of transmission and reception. At 4 MHz, 16 bits wrap every 16.384 ms. Resolve the nearest epoch only with independent evidence that the reference and event are less than 8.192 ms apart. Read at least once a millisecond in normal service and refuse stale epochs after a reset or clock loss. [TI's interface clock counter](https://www.ti.com/lit/ug/slau846g/slau846g.pdf#page=1836) also uses 16 bits. Keep the power path independent.

The [epoch check](../../revc/network_clock.py) reproduced 5,000 samples across wraps and rejects an ambiguous half-period. If a whole wrap passes unnoticed, equal low bits are indistinguishable. A second time source and a tested timeout path are necessary. Check ST's [edge filtering and transmission order errata](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=30) before claiming ordered reception or bounded queues.

## Compensate for the time it takes to hear the transmitted bit

At 5 Mbps one bit lasts 200 ns. With a 30 MHz clock, the transmitter would ordinarily check its own signal after 133.3 ns. Either candidate can exceed that delay. Both processors support measuring the time to hear a falling edge. Add an offset to that measurement and check each transmitted data bit at the resulting time. The [38 combinations](../../revc/evidence/bus-edge.csv) compare this check separately from reception at the far end.

| Transceiver at 3.3 V logic | Maximum loop delay | 30 MHz local / remote margin | 40 MHz local / remote margin | Absolute bus pin limit | Price at 100 |
|---|---:|---:|---:|---:|---:|
| [TCAN1044AVDRQ1](https://www.ti.com/lit/ds/symlink/tcan1044a-q1.pdf#page=8) | 210 ns | 30 / 17.9 ns | 40 / 19.6 ns | ±58 V | [$0.6010](https://www.digikey.com/en/products/detail/texas-instruments/TCAN1044AVDRQ1/18788431) |
| [TCAN1042HGVDRQ1](https://www.ti.com/lit/ds/symlink/tcan1042hgv-q1.pdf#page=12) | 175 ns | 20 / 7.9 ns | 30 / 9.6 ns | ±70 V | [$1.3475](https://www.digikey.com/en/products/detail/texas-instruments/TCAN1042HGVDRQ1/5967664) |

The [timing calculation](../../revc/bus_edge.py) assumes the manufacturer's pattern of five dominant bits and one recessive bit. The test load is 60 Ω, 100 pF on the bus and 15 pF at the receiving pin. Assume constant delays for each transition direction in this pattern.

1. For the local check use the minimum and maximum received pulse widths. Allow up to one clock of downward rounding in the measured delay. Four additional clocks at 30 MHz or six at 40 MHz maximize the smaller of the two edge margins. Each sum stays within the controller's 127-clock limit and below six data bit times.
2. For two different units of the same model, combine the bus pulse limits of one with the receiver timing error of the other. A shorter recessive pulse moves its start later relative to the falling edge. Allow one clock of uncertainty in either direction and 0.4 ns for 200 parts per million of relative drift over ten data bits. At 40 MHz, sampling at 75% instead of 62.5% takes the higher-voltage option down to −0.4 ns.
3. These residuals must cover any additional uncertainty. The model omits cable reflections, thresholds on the actual boards, resynchronization across rate transitions, offsets between grounds, filtering, arbitration round trips and errors on the acknowledgment. The vendor pattern cannot establish every receiver transition. Measure both directions on the intended loaded harness before relying on 5 Mbps.

The ±58 V part cannot claim survival if its signal pin directly contacts a 60 V disturbance. That is a combined fault to assess if power and communication share vulnerable routing. A 60 V rail excursion does not by itself put 60 V on a data pin. Separate the paths or qualify fault protection before paying for the higher rating everywhere. Neither rating guarantees communication during a fault. [Sources and exact document versions](datasheet-log.md#short-bus-timing-depends-on-the-clock-and-transceiver).
