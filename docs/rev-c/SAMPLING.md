# Seven well-spaced readings beat fourteen in the holdout

**Seven simultaneous groups every 50 µs led this idealized comparison.** Adding the [amplifier's output hold](INLINE.md) later reversed a command. Use the [synchronized comparison](TRIGGER.md) for the next heavy-joint test. The group count determines which points on each switching waveform the processor sees. At 60 kHz, six groups saw only two distinct positions. The processor estimated +48.7 mA while the simulated windings delivered **−143.3 mA** on a +50 mA command. This error reverses a gentle interaction.

## Vary timing before paying for a faster converter

The [executed loop](PROCESSOR.md) used the heavy motor H at 38° initial electrical angle and nearly 12 rad/s. The scoring interval spans one electrical revolution in 187 updates. The [144 trials](../../revc/evidence/aperture-sweep.csv) vary group count, timing, carrier frequency and commands of 0, ±0.05 and +30 A. Each group captures all three phases and two additional readings of U and V. The shift moves the whole 50 µs window earlier. The algorithm aligns the midpoint angle to that window after allowing for the filter.

With N equally spaced groups and K switching cycles, there are N divided by the greatest common divisor of N and K distinct sample phases. For 60 and 100 kHz, K equals three and five. Seven groups cover seven distinct phases at both rates. Even spacing alone cannot cancel every harmonic.

| Groups and shift | Largest mean error at 0 or ±50 mA, 60 kHz | Same at 100 kHz | Largest mean error at 30 A | Maximum executed instructions |
|---|---:|---:|---:|---:|
| 6 at 8 µs | 193.34 mA | 38.82 mA | 207.80 mA | 617 |
| 7 at 10 µs | 5.71 mA | 7.53 mA | 11.99 mA | 662 |
| 14 at 12 µs | 13.78 mA | 1.00 mA | 17.06 mA | 879 |

The [300 extra cases](../../revc/evidence/aperture-challenge.csv) use two stationary positions and three moving starts near 6, 12 and 24 rad/s. A miss means a stop or an absolute error greater than 20 mA plus 0.5% of the command. This proposed threshold follows the [common trials](TRIALS.md). Each cell below has 30 cases. The last test combines uniform noise of ±1.5 codes, sinusoidal converter error with amplitude 1.7 codes and a 0.5% reduction in primary gain. These are test disturbances. They do not bound a device.

| Perturbation | 7 groups, misses | Worst error | 14 groups, misses | Worst error |
|---|---:|---:|---:|---:|
| Nominal, 150 ns primary filter | 0 | 11.68 mA | 6 | 23.92 mA |
| 75 ns filter | 0 | 15.94 mA | 6 | 25.17 mA |
| 650 ns filter | 0 | 6.85 mA | 0 | 8.13 mA |
| One code offset on U | 6 | 36.67 mA | 11 | 37.34 mA |
| Combined disturbances | 0 | 13.21 mA | 5 | 24.57 mA |

One converter code can exceed the entire error budget. A larger sample count cannot reliably remove a constant error. See [the calibration tests](ZERO.md). Accuracy in the holdout depends on the particular switching model, sensor transfer function and phase relation. Check realistic switching interference, bus ripple, sample aperture, drift and alternate motors before selecting the path.

## The processor still has to finish before the next pulse

The proposed STM32G474VET6 timing uses 168 MHz for the core and pulse timer. It uses a common synchronous 42 MHz clock for five 12-bit analog-to-digital converters and a divide-by-four trigger timer. [ST's errata and data sheet](datasheet-log.md#motor-processor-timing-depends-on-the-selected-capture-mode) require compatible concurrent clocks and triggers. The 52 MHz converter ceiling applies under the stated 3.3 V conditions. At 25 °C on the 100-pin configuration, the characterized typical values include 4.5 codes of total unadjusted error, 1.7 codes of integral nonlinearity and 10.7 effective bits. Typical performance cannot guarantee the zero-region target.

Seven groups require 700,000 conversions per second in total or 1.4 MB/s of raw 16-bit transfers. The last hold point precedes the update by 1,680 plus 600 system clocks. Reserving 13 converter clocks for 12.5 cycles of conversion leaves **2,228 system clocks**, or 13.26 µs. The midpoint is 35.15 µs old at the update. With a hypothetical 300-clock allowance for transfers and service, the longest observed 662-instruction path can average at most 2.91 clocks per instruction. The [timing table](../../revc/evidence/aperture.csv) also screens an assumed two clocks per instruction.

The emulator counts instructions. Real flash access, floating-point stalls, branches, bus contention, interrupt entry, simultaneous peripheral triggers, correct pin assignment, input impedance and capture-to-latch latency still need verification. A failed or late transfer must not mix two windows. The [clock tests](../../revc/test/test_m4.py) reject incompatible prescalers, clocks and trigger division.

## The digital sensor alternative needs a different clock phase

The TI F280039CSPZ combines a 120 MHz core with a control accelerator, three conventional converters and eight digital filter inputs. The filters accept one-bit sensor streams and support multiple filter orders, oversampling ratios through 256 and a 16-entry queue. This could preserve isolated sensors without a separate FPGA. No TI instructions or filters ran here.

The [interface calculation](../../revc/evidence/stream-clock.csv) pairs that receiver with the AMC1306M05 at 20 MHz. The [TI sources](datasheet-log.md#motor-processor-timing-depends-on-the-selected-capture-mode) give 3.5 ns earliest change and 15 ns latest valid data at 15 pF. For the asynchronous input with a 240 MHz raw clock, setup and hold both need 3 ns plus one raw cycle, or 7.17 ns. Reading the previous bit at the next rising edge misses hold by 3.67 ns even with zero skew. Reading at 25 ns misses setup by 0.17 ns with a ±3 ns allowance. A 33.33 ns offset leaves 8.17 ns setup and 10 ns hold under the same allowance. Prove the phase generator, receiver configuration, clock distribution and pulse shape. Silicon revision 0 also needs the stale-data and filter-reconfiguration workarounds in the errata.

## The chip price alone barely separates the candidates

The following are indicative US distributor index observations on December 14. Direct checkout pages and stock were unverified. The [source register](datasheet-log.md#motor-processor-timing-depends-on-the-selected-capture-mode) covers ordering codes and capabilities.

| Processor or FPGA | USD one | USD per part in the indicated tier | Missing cost or function |
|---|---:|---:|---|
| [STM32G474VET6](https://www.digikey.com/en/products/detail/stmicroelectronics/STM32G474VET6/10231570) | 11.34 | 7.58 at 90 | Current amplifiers and independently protected sensing |
| [STM32G431CBT6](https://www.digikey.com/en/products/detail/stmicroelectronics/STM32G431CBT6/10231567) | 7.04 | 4.53 at 100 | Only two converters. Five simultaneous values need extra circuitry |
| [F280039CSPZ](https://www.digikey.com/en/products/detail/texas-instruments/F280039CSPZ/16186295) | 11.38 | 7.63 at 90 | Isolated digital sensors and verified capture timing |
| [ECP5 for two axes](COMPUTE.md) | 24.04 | 19.36 at 100 | External conversion, clock, rails and configuration |

Two G474 chips cost about $1.36 less than one ECP5 at the single-unit prices. Sensor circuits, communications, independent protection, cooling, test and wiring can easily determine the installed result. Compare those items before ranking the controllers.

Run `python3 -B -m revc.aperture` for the static interface check, sweep and holdout. The [sweep record](../../revc/evidence/aperture.json) and [challenge record](../../revc/evidence/aperture-challenge.json) retain inputs, dependencies, commands and output hashes.
