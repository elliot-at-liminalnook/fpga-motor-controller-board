# A ninth cell buys room for two urgent movements

**Keep nine cells with the 12 to 1 transmission and ten cells with 8 to 1 as the two reference cases.** Both retained enough voltage through about 4 ampere-hours (Ah) of discharge per cell in one 24-motor comparison. Eight cells with 8 to 1 fell short after roughly 1.4 Ah. A robot below that threshold may still move. It loses the ability to promise both urgent movements under this power budget.

## Compare the same two urgent requests

Each of the two heavy joints requests 34.56 N·m. The [supply comparison](RAIL-CHOICE.md) estimates 60 A per motor at 8 to 1 and 40 A at 12 to 1 for that same output torque. The supply current is separate. It covers all 24 motors, shared loads and rounding each allowance up to the nearest 0.125 A. The source offers 150 A of which the budget reserves 5% for uncertainty.

The five-parallel example assumes equal current sharing, a 3 mΩ path inside the source and fresh typical cell curves. The added path ends at the central power hub. The [0.15 mΩ shared meter and isolation path](DISTRIBUTION.md) and downstream wiring are already in the earlier model. The first three rows use the entire available 142.5 A at a raised hub voltage threshold that accommodates both requests.

| Cells in series | Gear ratio | Hub floor | Current allowance | P45B at crossing | P50B at crossing | P45B energy | P50B energy |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8 | 8 | 27.98 V | 142.50 A | 1.47 Ah | 1.38 Ah | 197 Wh | 184 Wh |
| 8 | 12 | 24.32 V | 142.50 A | 3.69 Ah | 3.66 Ah | 489 Wh | 485 Wh |
| 9 | 8 | 27.98 V | 142.50 A | 3.51 Ah | 3.48 Ah | 526 Wh | 520 Wh |
| 9 | 12 | 26.10 V | 133.25 A | 4.04 Ah | 4.06 Ah | 602 Wh | 603 Wh |
| 10 | 8 | 29.00 V | 136.25 A | 4.04 Ah | 4.06 Ah | 668 Wh | 669 Wh |
| 10 | 12 | 29.00 V | 118.75 A | 4.09 Ah | 4.12 Ah | 682 Wh | 686 Wh |

The two cells have different advertised capacities. The 4.04 and 4.06 Ah crossings represent 90% of 4.5 Ah and 81% of 5.0 Ah respectively. The absolute difference is too small to pick a cell. Each energy figure integrates hub voltage times current from 0.10 Ah per cell to the first crossing, assuming the whole allowance is drawn continuously. This artificial demand overstates a brief maneuver and omits changing loads. Do not use it to predict robot runtime, thermal endurance or a permitted pulse.

The nine-cell, higher-ratio case saves 274 g of power wire and five cells compared with the ten-cell, lower-ratio case at five parallel paths. Using maximum cell masses gives a combined difference of about 0.62 kg before structure, wiring inside the source, cooling, protection or the gearbox difference. The [mechanical comparison](GEARBOX.md) and the [disconnect limit](ISLAND.md) can outweigh that advantage.

## Small voltage errors can change a grant

For nine cells with 12 to 1, the mid-discharge estimate drops by 0.77 V for P45B and 0.67 V for P50B when the current allowance increases from 107.5 A to 133.25 A. Using the slower constant-current curves directly instead leaves 0.32 V and 0.22 V more voltage. The two estimates use different time scales. The [277 comparisons](../../revc/evidence/source-step.csv) differ by up to 0.75 V. Eight cells with 8 to 1, eight parallel P45B paths and a 24-motor regional controller produced +0.018 V by the curve and −0.032 V by the incremental calculation. Treat this case as unresolved.

In the [variation study](../../revc/evidence/source-spread.csv) doubling the 3 mΩ path and losing a further 0.10 V per cell cuts the nine-cell 12 to 1 crossing to 3.74 Ah and 3.72 Ah. At three quarters of nominal capacity removed, the P50B estimate falls 0.11 V below the threshold. A 0.05 V change alone shifts the crossing by roughly 0.1 Ah. Neither variation is a verified bound on aging or temperature.

## Use the curves only where there are data

The [source log](datasheet-log.md#cell-discharge-plots-constrain-the-voltage-study) identifies the plots, conditions and file hashes. [The extractor](../../revc/cell_curves.py) uses the native page image, calibrated axes, stroke colors and the median over seven neighboring pixel columns. At least four columns must locate the stroke. Its [186 readings](../../revc/evidence/cell-curves.csv) agreed with eight visual checks within 0.02 V. The check measures graph reading on the same plot. It does not characterize production variation.

The [calculation](../../revc/source_window.py) linearly interpolates between the adjacent plotted currents, then between discharged quantities. Removing a whole current trace or an interior point gave maximum reconstruction errors of [0.025 and 0.030 V](../../revc/evidence/source-omission.csv) over 112 and 164 comparisons. These errors motivate a ±0.05 V sensitivity case. They do not define a confidence interval.

1. Divide the requested supply current by the number of parallel paths. Multiply the loaded cell voltage by the number of cells in series. Subtract the external current times the additional source resistance once.
2. Find the first crossing of the required hub voltage. Interpolate only in the common domain of both curves. The P50B data used here end at 2.50 Ah for 50 A and 2.00 Ah for 60 A. The chart gives no basis to extend those values.
3. For the separate step calculation, begin at the ordinary loaded voltage halfway through typical capacity. Apply the published typical direct-current resistance only to the increase in current. Adding it to a high-current curve would count the drop twice.

Of [576 ordinary and urgent scenarios](../../revc/evidence/source-work.csv), 496 reach a crossing. Another 69 reach the last available data while still meeting the floor. These are limited observations. Eleven lack data at the requested current. The [rebuild](../../revc/README.md) checks both the extracted source identities and the previous supply table.

A usable source guarantee needs measured voltage at the hub during consecutive requests, including cell imbalance, temperature, source protections, cable response, recovery and loss of charging permission. Brake-release margin and a return path for braking current require separate tests. The curves supply no such guarantees.
