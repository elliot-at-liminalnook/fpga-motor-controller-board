# Read the motor angle locally and check its age separately

**Keep a dedicated differential position link near each motor.** A clock of 2.625 MHz and a cable up to 1 m fit the modeled processor schedule for a single-turn 18-bit read. The sensor needs its own acceptance test for latency, noise and motion between measurements. A valid message can still contain a stale or incorrect angle.

## The motor can move between two real readings

The [RLS AksIM-2](https://cdn.rls.si/documents/datasheets/MBD01.pdf#page=34) allows up to 44,000 single-turn requests a second. It measures the ring 18,000 times a second. The head uses velocity to calculate a position for each request. An encoder is the sensor that reports shaft angle. Its update rate matters as much as the number of positions it can report.

In 3,200 requests at 20 kHz, the [moving trials](../../revc/evidence/readhead.csv) contain 319 or 320 intervals with no new physical observation. We imposed a reversal from +6 to −6 rad/s at the joint over 80 ms on a simulated heavy motor. The 48 V bridge received actual pulse decisions from the emulated processor. The current command was zero. The table gives the largest absolute value of current averaged over each interval. It uses the same initial relationship between both clocks in each row.

| Assumption about the sensor | Peak 50 µs | Peak 1 ms | Result |
|---|---:|---:|---|
| Fresh 18-bit position every request | 147 mA | 44 mA | Ideal comparison |
| Send the last 18 kHz angle unchanged | — | — | Unwanted stop during acceleration at frame 184 |
| Estimate speed from two rounded shaft readings | 151 mA | 48 mA | Continued through reversal |
| Estimate speed before rounding the two readings | 144 mA | 52 mA | Continued through reversal |

The [sensor model](../../revc/m4/read_fixture.cpp) updates from the evolving shaft. Its two predictions extend the last measured speed to the request time. They use no future readings. These are hypotheses about extrapolation. RLS does not specify this internal algorithm. Holding the previous angle produced six early stops out of eight trials. The extrapolating alternatives avoided those six stops. In the slow freeze test with extrapolation, the [motion monitor](CURVATURE.md) needed three control updates, 150 µs, instead of the 100 µs seen with the earlier idealized 16-bit source.

A 0.0004 radian position ripple repeated 16 times per rotor turn and a residual lag of 10 µs raised the one-millisecond error to 70 mA in the rounded-speed model at ±6 rad/s. It reached 296 mA at ±24 rad/s. That ripple is an assumed error shape close to the calibrated accuracy scale. The lag is a sensitivity boundary. The sensor's actual spectrum and its behavior under acceleration need measurement.

## The receiver caught corrupted words but could still accept a wrong angle

BiSS C carries a clock and a response on separate pairs of wires. Each pair uses the difference between its voltages to carry a signal. The proposed read uses three 16-bit words. It includes a response header, 18 bits of position, two active-low status flags, six check bits and trailing zeros. The cyclic redundancy check (CRC) is an arithmetic test for damaged data. It covers the angle and both flags. It cannot establish when the head measured the shaft.

The [receiver](../../revc/m4/biss.h) and [motion checks](../../revc/m4/readhead.h) ran as compiled Arm instructions before the compiled current loop. The test sends the decoded angle to the controller. A bad word inhibits the next pulse. A warning with valid position remains visible to the caller. Implement an explicit response policy for sustained warnings before relying on that behavior. The fixture models the physical line, word transfer, timestamps, fresh-buffer indicator and independent 12-bit shaft reference. It supplies the data words directly. It does not execute a serial peripheral, clock generation or a wiring interface.

- Three [published RLS examples](https://cdn.rls.si/documents/datasheets/E201D02.pdf#page=3) matched the independent calculation. Their position widths were 32, 35 and 19 bits. The [native test](../../revc/evidence/biss-test.json) then exercised all 1,048,576 combinations of 18-bit position and status.
- The test changed one, two or three bits in a fixed 48-bit capture. It rejected all 1,176 single and double changes. Of 17,296 three-bit changes, 35 passed the decoder. We injected those same [35 patterns](../../revc/evidence/biss-faults.csv) into a moving test. Thirty caused a veto in the affected update and one in the next update. Three changed the reported angle by at most seven electrical counts without stopping. One changed only the warning. Which angle passes depends on the motion and the word. The counts describe selected injections, not a probability of failure.
- With both sensors offset by half an electrical turn, the same +15 A command still produced about −15 A. The receiver accepted every packet. Keep startup polarity and zero calibration independent.

## A faster serial clock can miss the data

The [timing table](../../revc/evidence/encoder-link.csv) uses a 168 MHz peripheral clock, an idle-high clock line and capture on the rising edge after a bit launches. Each head receives its own clock. The first falling edge starts communication. The first rising edge is the BiSS latch point. The head responds after 170 ns plus a typical 14 ns per metre round trip. A candidate [THVD1451 transceiver](https://www.ti.com/lit/ds/symlink/thvd1451.pdf#page=11) adds up to 20 ns transmitting and 40 ns receiving under the listed loads. The processor needs 4 ns of stable data before capture. For 1 m this adds to 248 ns.

| Clock | 48 clocks | Margin at the next rising edge, 1 m | Decision |
|---|---:|---:|---|
| 5.25 MHz | 9.14 µs | −58 ns | Exceeds the head's 5 MHz limit |
| 2.625 MHz | 18.29 µs | +133 ns | Candidate for a short link |
| 1.3125 MHz | 36.57 µs | +514 ns | With 13.5 µs timeout, misses the next 50 µs request |

Capturing at the intervening falling edge instead loses about 58 ns of setup at 2.625 MHz. The [head instructions](https://cdn.rls.si/documents/datasheets/MBD01.pdf#page=34) require compensation above 2.5 MHz for cables longer than 1 m. A nominally positive calculation cannot waive that requirement. The supplier gives a typical cable delay. This comparison leaves clock distortion, minimum response, connector loads, terminations, common-mode noise, tolerance and return-to-idle timing open. Verify the proposed 48-clock padding, sampling phase and the physical receiver against the actual head.

The [processor budget](../../revc/evidence/encoder-timing.csv) assumes readout overlaps current sampling. With six groups, 1,152 clocks remain at 2.625 MHz and the link can wait another 7.68 µs before the modeled controller misses its deadline. With seven groups, 612 clocks remain and the link can wait another 5.12 µs. These wait budgets include time when the receiver would otherwise be waiting for current data. Do not add them to the processor reserve. The decoder and history consumed up to 313 modeled clocks. The estimate includes the existing 256-clock entry allowance and 300-clock reserve. It excludes physical interface setup, memory contention outside the cost model and other application software.

## Decide between a ring and a local chip using the installed system

The [MB029 shape F head and MRA029BC010DSE00 ring](https://cdn.rls.si/documents/datasheets/MBD01.pdf#page=2) total 10.4 g before hardware and cable. At 5 V and 130 mA typical with unloaded outputs, each head takes 0.65 W. Forty-eight would draw 31.2 W before interface and conversion losses. It can take up to 200 ms for first valid data after power comes into range. Do not arm on a fixed short startup timer.

The [MT6835](https://www.magntek.com.cn/upload/pdf/202407/MT6835_Rev.1.3.pdf#page=6) offers 21 serial angle bits on a local single-ended link. A 16-bit command and 32-bit response take at least 2.88 µs of clocks at the minimum 60 ns period. Add chip selection, release and processing. A remote connection needs differential conversion. Its calibrated nonlinearity is typically ±0.07°, compared with ±0.023° typical installed accuracy for the calibrated MB029. Its 0.0015° noise figure applies to incremental transitions at one setting. Applying that figure to serial data would overstate the evidence. No MT6835 receiver ran here.

The [angle error comparison](../../revc/evidence/angle-rates.csv) adds the stated error scale, residual lag, quantization and an otherwise ideal independent 12-bit reference. With 10 µs of uncompensated lag and an 8 to 1 reduction, the calibrated ring estimate consumes 227 of 256 permitted electrical counts at 24 rad/s. At 50 rad/s it reaches 379 counts. This estimates a possible nuisance stop. It establishes no rated speed limit. Verify latency alignment before relaxing a disagreement threshold.

## Reproduce the checks

Run the [motion comparison](CURVATURE.md) first. See the [primary sources and hashes](datasheet-log.md#encoder-timing-needs-a-shaft-measurement-and-a-link-model). The [receiver manifest](../../revc/evidence/readhead.json) identifies the programs, inputs and 336,000 simulated updates. The [timing manifest](../../revc/evidence/encoder-link.json) pins the wire calculations.

```sh
python3 -B -m revc.native biss
python3 -B -m revc.readhead
python3 -B -m revc.encoder_link
```
