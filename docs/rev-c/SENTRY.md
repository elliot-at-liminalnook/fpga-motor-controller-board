# A small independent processor can check all 75 samples in the timing model

**Advance paired reads with an exact comparison of the phase totals.** The proposed check ran alongside the motor controller in emulation. In the slow memory estimate it used 3,077 of 4,000 available clocks. That leaves 11.54 µs for communication and other activity. The calculation fits this budget. Overall response time still depends on data arrival and output timing.

## One rounding operation delayed a real stop

The [running test](../../revc/m4/sentry.cpp) sends 25 samples each of U current, V current and the source midpoint into a second processor. It also supplies the controller's reported phases, signed permission, encoder count and transfer status as model inputs. The compiled [observer](../../revc/m0/watch.c) alone issues the additional veto. The [double-precision monitor](REFEREE.md) observes the same trial in parallel. A separate Python calculation checks phase conventions and expected decisions.

With the intermediate arm stationary at 10 A, all five controller readings fell by 10% in update 180. On V the monitor saw 9.91015625 A against the controller's 9.033203125 A. The 0.876953125 A difference exceeded the 0.87640625 A warning by only 0.547 mA. Rounding before comparison lost the first warning. Two successive warnings were required. The integer implementation stopped at update 182 and the reference stopped at 181.

The correction compares the sums in integer units. The assumed 8 A and 40/80 A spans correspond to 16,384/11 and 8,192/5 converter codes respectively. Both become integers after multiplication by 55. Keep the separate angle calculation in eighths of a code. The maximum difference between its rotating current components and the reference was 11.58 mA rounded up. The observer makes coarse protection decisions. The zero-region control targets apply to a different calculation.

## Pairing measurements saves more time than compiler changes alone

The [build comparison](../../revc/evidence/sentry-summary.csv) ran six configurations on 176 scenarios each. The underlying 72,480 updates repeat for each build. The five corrected builds all matched the first stop and individual warning decisions through the latch. The old rounding code retains its one disagreement.

| Armv6-M calculation | Code bytes | Extra data delays, clocks | Extra instruction and literal delays, clocks |
|---|---:|---:|---:|
| Single samples, optimize size | 1,108 | 3,378 | 5,309 |
| Single samples, optimize speed | 1,364 | 3,210 | 4,925 |
| Separate channel loops with early exit | 2,992 | 2,615 | 3,890 |
| Paired reads, optimize speed | 2,564 | 1,926 | 3,077 |
| Paired reads, optimize size | 1,188 | 2,424 | 3,944 |

The [emulator](../../revc/m0/processor.hpp) executes Armv6-M code compiled for Cortex-M0+ using Unicorn's Cortex-M0 instruction model. It counts fetched instructions, data words and actual changes to the sequence of instruction addresses. The data-delay estimate charges one clock per instruction, two extra clocks per data word and three per redirection. The slow version adds another clock for each instruction and literal load. Those are cost assumptions. Neither gives a worst-case guarantee or measures hardware.

An aligned word carries two readings. Adding all 25 pairs together could carry from U into V. The algorithm sums groups of 12 and 13 separately. The highest valid 13-reading sum is 53,222, below 65,536. It checks both 16-bit lanes using the [previous exhaustive comparison](BANKS.md). The [regression](../../revc/test/test_referee.py) bounds the fixed-point products. The tests also inject 319 bad inputs, including rail and damaged readings in every slot, and exercise a single positive and negative 64-code jump at each of the 75 slots at rest. All 319 invalid inputs kept the stop latched. No single jump triggered a warning in those resting tests.

## Keep excess current and failure to support a load separate

The first run labeled all healthy starts as ordinary. The four heavy starts at zero and +50 mA on two sensor configurations reached roughly −6 rad/s in 3 ms. The monitor saw more than 2 A and latched a stop at update 40. That acceleration is twenty times the proposed 100 rad/s². The repeated [trials](../../revc/evidence/sentry.csv) retain those stress results. The matched starts at 100 rad/s² had winding peaks below 0.76 A through the acceleration and no veto. The separate check still misses the common calibration errors at rest.

## The candidate chip needs a peripheral review

[TI's MSPM0G3507SRHBR](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=1) offers an 80 MHz Cortex-M0+, two 12-bit converters and a timer capable of reading a quadrature encoder. The [DigiKey listing](https://www.digikey.com/en/products/detail/texas-instruments/MSPM0G3507SRHBR/21769329) indexed $2.59 each or $1.5725 at 100 on December 15. These are indicative bare-part prices. Allow for the separate supply, reference, signal buffering, timing source, independent veto, communication and test. Stock remains unconfirmed.

The 32-pin package has a possible set of nonoverlapping functions on paper. Converter 0 inputs 0 and 1 occupy pins 31 and 30. Converter 1 input 0 uses pin 19. Reference positive and negative use 27 and 25. Timer G8 can read pins 2 and 1. Serial peripheral 0 can use select 6, clock 10 and input 9. Confirm all functions together, including boot, debug, index, voltage domains and analog channel settling. No board or pin assignment has been made.

The [data sheet, pp. 39–40](https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf#page=39) quotes conversion accuracy under specific test conditions and gives a 3.3 pF sampling capacitor. The 62.5 ns tracking example uses a 50 Ω source and 10 pF external capacitance. Verify the filter and source impedance. The [errata, pp. 6–7 and 12](https://www.ti.com/lit/er/slaz742h/slaz742h.pdf#page=6) include pre-enable queued triggers, 64-code jumps and simultaneous processor and transfer-controller access across clock domains. Enable conversion before the trigger, check freshness independently and review the specified ADC result-register exceptions. The [document record](datasheet-log.md) pins the issues inspected.

Run `python3 -B -m revc.sentry` for the [manifest](../../revc/evidence/sentry.json) and original traces. Each compiled build must agree with a scalar host implementation on the identical input and state. That comparison checks implementation consistency. The independent reference tests the separate math. Neither exercises real interrupts, peripheral setup, timeouts, actuator wiring or the physical stop path.
