# A sensor and a network clock were using the same timer

**Move the shaft counter to timer 4 and reserve timer 3 for network time.** The earlier [position reader](TIMERS.md) and [bus study](BUS-TIMING.md) both relied on timer 3. Its count cannot simultaneously represent shaft motion and elapsed time. The [revised assignment](../../revc/evidence/combined-pins.csv) fits 37 roles on one STM32G474VET6. It also avoids a conflict with the voltage reference. This is a capacity check for the architecture study. The actual timing, wiring, firmware and startup remain open.

## Keep motor position and time separate

The motor's incremental encoder produces two pulse trains. Timer 4 counts them in both directions on PD12 and PD13. PE0 receives the index. A separate 32-bit timer 2 timestamps motion. Internal trigger 3 brings the encoder clock from timer 4 to the first capture input of timer 2. Its capture event can return through internal trigger 1 to the third capture input of timer 4. Those two transfers need separate request numbers, 56 and 69. Validate the event order and index timing before using the [paired reader](TIMERS.md#keep-the-timestamp-and-position-together-across-the-sampling-cutoff).

Timer 3 can now run at 4 MHz to timestamp CAN FD packets. The serial gateway alternative uses timer 2 channel 3 to capture a timing edge. Channel 4 can capture the local marker for comparison. A timestamp needs a known clock origin. Do not use an unchecked external pulse to reset the running bridge.

## Four serial ports fit if one only transmits

SPI means serial peripheral interface. Each controller has one clock and one shift register. Set aside separate interfaces for jobs that can overlap. Direct memory access (DMA) moves words without an instruction for each word. The [request list](../../revc/evidence/combined-fit.json) counts one channel for each simultaneous stream.

| Function | Proposed peripheral | DMA channels |
|---|---|---:|
| Three primary currents and two cross-checks | Analog converters 1 through 5 | 5 |
| Encoder count and edge time | Timers 4 and 2 | 2 |
| Absolute output angle | SPI1 | 2 |
| [Report to the separate monitor](REQUEST-REPORT.md) | SPI2, transmit only | 1 |
| Gateway command and simultaneous reply | SPI3, peripheral receives on MOSI and replies on MISO | 2 |
| External force sensor | SPI4 | 2 |
| Gateway timing marker | Timer 2 channel 3 | 1 |
| Optional measurement of the local marker | Timer 2 channel 4 | 1 |
| **Total with the optional measurement** | **All channels occupied** | **16** |

The earlier [absolute rotor study](BISS.md) exercised a different sensor placement. Putting a separate absolute head on both shafts in addition to the incremental encoder needs another interface or a shared schedule. The allocation does not reserve another transfer for diagnostic logging, temperature or rail measurements. Those need a separate path or a bounded processor task. A full-duplex report using another receive channel would also displace the optional marker.

The old PB13 and PB14 phase outputs could disturb the microcontroller's **internal reference buffer**. The manufacturer's workaround includes PB10, PB11, PB13, PB14 and PD14 across device revisions. Reserve all five as steady if using that buffer. The new mapping puts the monitor clock on PF9 and avoids every affected pin. Check reference noise even with external excitation. PA15 starts as a debug pin with a pull-up. Keep gateway selection inactive through startup. The SPI busy flag can stay high in peripheral mode. Check framing and actual receive completion and bound any wait.

## Keep the sample trigger independent of bridge duty

Timer units B, E and F supply three high-resolution pulse pairs. Of [20 combinations](../../revc/evidence/combined-options.csv), this is the only fit with the stated pin choices, quiet pins and unit A reserved. Other pin assignments may give other solutions. Keep two fault inputs and a separate hardware veto. A timer input alone cannot establish protection during clock loss.

Use unit A at one quarter of 168 MHz for the sample trigger. The [device errata](datasheet-log.md#the-combined-interface-uses-all-four-serial-ports) require compatible clock divisors across simultaneous converters and their trigger. Applying the fast pulse prescaler to this trigger would lose that condition. Check the actual clock domain and the reference at the hardware pins.

**Avoid copying the example on page 975 of ST's reference manual.** It calls bit 10 of the first trigger register timer A compare 2. Page 1108 and ST's device definitions both assign that bit to timer **F** compare 2. A pulse-dependent trigger can give the wrong number or phase of measurements. The candidate uses bit 11, timer A compare 3, for which the register table and device definitions agree. Both converter groups accept trigger 1. A regression rejects the example value.

| Group count per 50 µs update | Trigger period at 42 MHz | Compare count for the example | Target hold phase in 168 MHz ticks | First and last holds of the computation window |
|---|---:|---:|---:|---:|
| Six | 350 | 343 | 32 | −1,368 to 5,632 ticks |
| Seven | 300 | 15 | 120 | −1,080 to 6,120 ticks |

The [66 trials](../../revc/evidence/combined-trigger.csv) advance the trigger by 0–128 processor clocks. These two examples use 60 clocks, close to the sum of 12.5 sample periods and the stated maximum 2.125 trigger periods at 42 MHz. The exact aperture needs measurement. Both windows start in the preceding update. Preserve that bank at startup. A compare below three is outside the tested timer register range. Recheck the common phase when the network clock changes.

## Reproduce the comparisons

Run `python3 -B -m revc.combined_fit --local` and `python3 -B -m unittest revc.test.test_combined_fit` from the project root. See the [source record](datasheet-log.md#the-combined-interface-uses-all-four-serial-ports). The first command requires the four pinned local files. It verifies package leads, alternate functions, request numbers, register definitions and trigger choices. The tests deliberately swap phases, encoder directions, serial directions, timers, request numbers and a trigger source. They do not establish output polarity or the availability of enough memory bandwidth.
