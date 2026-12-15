# Finer pulse timing improved low-current control during motion

**Carry a timer with at least eight positions per processor clock into the next heavy-motor comparison.** Use 16 positions as a working point. It cut the worst one-millisecond current error on a moving 50 mA command from 41 to 29 mA. Seven windows still exceeded the proposed 20.25 mA limit. Their start times fell within the first 300 microseconds (µs) of the reversal. A finer timer alone does not solve the reversal.

## One ordinary clock is a large change for this winding

Pulse-width modulation (PWM) controls average motor voltage by varying the fraction of time a switch conducts. The [pulse experiment](../../revc/subpulse.py) retained the 168 MHz processor clock, 48 V supply, 60 kHz switching and 20 kHz current updates. It changed how finely the processor could place both ends of a centered pulse. Both edges move one timing step for a change of one count in pulse width command.

An ordinary 5.95 nanosecond (ns) clock gives 1,400 counts per half-period. One count changes the average voltage of one leg by 34.3 mV. Applying that voltage for 50 µs to a 16 microhenry winding would change the current by 107 mA. With 16 divisions the corresponding values become 2.14 mV and 6.70 mA. These are scale estimates. The motor neutral moves, the rotor generates voltage, and winding resistance and switching losses affect actual current.

## The compiled controller missed fewer windows with finer pulses

The [184 trials](../../revc/evidence/subpulse.csv) run the compiled receiver and regulator. They use the [differential encoder model](BISS.md), the [nonlinear voltage integral](EDGE-CONTROL.md) and the same four-interval speed estimate. Twenty matched trials at one division reproduce the earlier dynamic summary, excluding execution cost. The host also checks each pulse count against the calculated duty and the 8% rail reserves.

For the table, a simulated joint reverses from +6 to −6 rad/s over 80 ms. The command is +50 mA. The shaft sensor uses two rounded 18-bit readings at 18 kHz to estimate the position on request. The controller uses six groups of current samples. The root mean square (RMS) and moving averages refer to errors in the torque-producing current. The test scores all 1,581 overlapping one-millisecond windows, including the start of acceleration.

| Positions per clock | Timing step | RMS of 50 µs means | Largest 1 ms mean | Missed windows |
|---:|---:|---:|---:|---:|
| 1 | 5.952 ns | 44.9 mA | 41.3 mA | 212 |
| 2 | 2.976 ns | 24.6 mA | 40.5 mA | 11 |
| 4 | 1.488 ns | 19.4 mA | 32.1 mA | 7 |
| 8 | 0.744 ns | 17.4 mA | 28.1 mA | 7 |
| 16 | 0.372 ns | 17.3 mA | 28.5 mA | 7 |
| 32 | 0.186 ns | 17.1 mA | 27.3 mA | 7 |

The jump from four to eight positions still cut RMS error by about 10%. Doubling twice more brought less than 2% total RMS improvement and no additional windows inside the limit. Reducing the maximum integration step from 27.78 ns to 6.94 ns preserved seven misses for four, 16 and 32 divisions. Both runs end integration steps exactly at each modeled edge. Their 16-division peak one-millisecond errors differed by 1.20 mA. The 32-division result changed in the opposite direction. Treat the small ranking differences as unresolved.

At rest the worst one-millisecond error fell from 10.8 to 2.2 mA with 16 divisions. At +30 A it fell from 74 to 58 mA during reversal. Both satisfy the proposed 170 mA allowance for that command. The peak one-millisecond error with seven groups and +50 mA was 43 mA, compared with 29 mA for six groups. With the faster command path and nominal link, the smallest scheduled reserves were 1,104 processor clocks for six groups and 562 for seven. These are estimates before other application tasks.

## A real power stage could lose the improvement

The [timing variation](../../revc/evidence/subpulse.csv) changes the first and second edge on one phase in opposite directions and applies the reverse offset to another phase. A repeatable −1 ns shift at 16 divisions increased the peak one-millisecond error to 35.9 mA. The opposite shift reduced it to 21.7 mA. A 3 ns shift plus independently varied edge errors bounded by 3 ns caused 147 misses. Improving a result by accidental cancellation is fragile. Check differential timing through the driver and switches, across current direction and temperature.

Sensor error also matters. At ±24 rad/s with the [position ripple and 10 µs residual](BISS.md), the 16-division zero effort case still missed 1,161 windows. Timing control and position calibration need separate budgets.

## The proposed timer fits the count range on paper

The [STM32G474 high-resolution timer](https://www.st.com/resource/en/reference_manual/dm00355726.pdf#page=915) can count up and down for centered pulses. The [range calculation](../../revc/evidence/timer-room.csv) uses a static period of 22,400 counts for 16 positions per clock, or 44,800 at 32. Each is below the register limit. The counter needs two traversals per switching cycle. At 20 kHz switching the 32-division half-period would require 134,400 counts, outside the register. Retain the modeled 10 ordinary clocks of non-overlap, 59.52 ns, as a separate timing choice.

Test continuous up-down counting, ordinary comparison, synchronized loading at the bottom of the count and an explicit check on which update reached the outputs. The [device errata](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=19) flag unexpected updates on reset for one top-of-count selection, restart after burst idle and an incorrect output level in one comparison mode. Avoid those combinations until their behavior is verified. A write to the next set of timer values cannot establish which pulse reached the driver. The delay calibration, pin selection, cross-triggering, simultaneous three-phase load, startup, watchdog and electrical timing are unverified.

## Reproduce the timing study

Run the [position receiver](BISS.md) first. Then run `python3 -B -m revc.subpulse` and `python3 -B -m revc.timer_room`. See the [input manifest](../../revc/evidence/subpulse.json) and [timer references](datasheet-log.md#high-resolution-edge-timing-needs-a-separate-update-check).
