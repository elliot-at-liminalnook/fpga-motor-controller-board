# Calibrate cooling on the exact assembly

**The 50 kHz calibration transferred much better to another frequency than to another inverter.** Across 36 published points on two boards using EPC2361, the detailed bridge estimate missed the measured case rise by **2.36 °C on average** at the two withheld frequencies. Using the other board's calibration increased average error to 7.16 °C over 54 comparisons. The worst differences were a 20.26 °C underestimate and 38.52 °C overestimate. The same transistor and power source do not determine a continuous current rating.

[Protocol](SURFACE-TEST.md) · [78 observations](../../reve/evidence/benchmarks-case.csv) · [fitted slopes](../../reve/evidence/cooling-models.csv) · [all errors](../../reve/evidence/cooling-values.csv.gz)

## Hold out both 20 and 100 kHz

Use 48 V, 50 ns commanded gap and natural convection from [EPC91124 Figure 8](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91124_qsg.pdf#page=8) and [EPC91202 Figure 9](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91202_qsg.pdf#page=9). The manufacturer reports temperature rise above 26 and 24 °C respectively. A 1 K increase is a 1 °C increase. Fit a single nonnegative multiplier to each board and cooling condition at **50 kHz only**, except for the last model with two multipliers. Use the actual plotted phase root mean square current. Preserve differences from the narrative endpoints. The 25.2 A point on EPC91202 plots about 52 K at 100 kHz without a heatsink even though the text describes 25 A below 50 K.

| Predictor | 20 kHz mean absolute error | 100 kHz mean absolute error | Within 5 K, both frequencies | Worst |
|---|---:|---:|---:|---:|
| Current squared | 5.73 K | 12.04 K | 11/36 | 20.95 K |
| Charge and overlap calculation | 1.49 K | 6.51 K | 23/36 | 11.57 K |
| Circuit power | 1.73 K | 2.99 K | 32/36 | 9.55 K |
| Circuit plus current squared | 1.87 K | 2.62 K | 31/36 | 8.19 K |

The [fit](../../reve/lab/measured_cooling.py) integrates the [Revision C timing profile](../rev-c/SWITCH-MAP.md) with nearest gap, 47.62 ns, 125 °C, 3.3 Ω, equal duty and an evenly rotating sinusoid. Effective slopes for EPC91124 were 8.87 and 6.97 K per modeled watt without and with a heatsink. For EPC91202 they were 8.33 and 4.71. These combine driver, board loss, airflow and temperature observation differences. They are not measured thermal resistances. At 59.52 ns, mean withheld error was 2.45 K at 125 °C and 3.74 K at 25 °C. None of these demonstrations measures Revision E, the 42 V example, or a motor holding one fixed angle.

The manufacturer uses different heatsinks, Alpha Novatech DCC2359L-23B and LPD2790-35BM-3V6, and describes their mounting in the two guides on pp. 7–8. The location and pressure on the electrical insulator matter. A current sensor, local power converter and external mounting structure can change the temperature as well. [Figure 11 on EPC91202](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91202_qsg.pdf#page=10) places its sensor on the underside. Its steady curve already shows about 93 °C on the case at about 84 °C sensor reading at the hot end. It does not establish transient lag.

## The pulse chart mixes two meanings of current

The [EPC91124 text on pp. 8–9](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91124_qsg.pdf#page=9) uses 45.5 A RMS, approximately 65 A peak. The Figure 11 title uses 45 A peak. Its whole-period labels are 18, 21 and 26 A RMS for 15, 20 and 30% of 5 s. If the current between pulses is constant in RMS terms, the square over the entire period equals the time-weighted sum of the two squares.

- A 45 A peak sinusoid cannot explain all three labels under this assumption even allowing 1 A error on each whole-period value. The inferred off-level would need to rise from 14.2 to 23.1 A.
- A 65 A peak sinusoid and about 4.86–5.46 A RMS between pulses explain all three to ±0.5 A. Using exactly 45.5 A RMS works to ±1 A. The [consistency check](../../reve/evidence/cooling-units.csv) supports the higher-current reading but cannot recover the original brake torque or time trace. Keep the six temperature points out of calibration.
- EPC91202 Figure 10 starts at 40 °C and reports ten-second changes in a 26 °C room. Six of eighteen [points](../../reve/evidence/cooling-ten.csv) fit the ±80 A modeled domain without a heatsink and three with a heatsink. Higher currents and the unexplained difference between transient current and published maximum need separate review. No steady-state multiplier applies to these peaks.

## Reproduce the graph readings

[The extractor](../../reve/lab/surface_data.py) reads just the colored marker positions inside the named figure axes. The reader uses Poppler's local vector rendering, checks marker counts and orders, and keeps the page coordinates beside the converted results. Allow about 0.3 A and 1 K to read the plot. Actual measurement uncertainty, test repeatability and choice of operating point remain unknown. The [sources and hashes](../../reve/evidence/surface-sources.json) record Efficient Power Conversion's 2026 guides. Neither document is distributed with the project.
