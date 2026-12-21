# A shared setup instrument can cost less than the drive

**Budget a small independent current check at a service station. Keep full-range verification separate.** [Adafruit 5832](https://www.adafruit.com/product/5832) was $14.95. Its current range includes ±0.6 and ±6 A, the proposed calibration anchors. The vendor's board-level accuracy description alone cannot establish our tighter uncertainty requirement. No product in this comparison constitutes a qualified reference.

## Direct current gives us a scale

If every current is multiplied by the same number, all three still add to zero. A known electrical reference ties that number to amperes. The same low-energy reference could be reused on many drives. This requires an independently controlled, supported setup with a stationary input to measure. A voltage monitor on the battery cannot establish the instantaneous winding current under pulse-width modulation.

The [budget](../../reve/evidence/anchor.csv) compares the quarter-error allowance in [V6](../../VERIFICATION.md#v6--precision-and-dynamics) with selected error contributions in mA. The small P and heavy H paths have different allowances. Blank entries in the data indicate range limits. This arithmetic comparison under stated conditions leaves combined uncertainty open.

| Applied current | Quarter budget | 5832, selected terms | Bench meter | Calibrated shunt with meter | Isolated sensor with meter |
|---|---:|---:|---:|---:|---:|
| P, zero | 0.50 | 0.069 | 0.24 | 0.28 | 9.68 |
| P, 0.6 A | 1.25 | 0.970 | 0.84 | 0.33 | 9.70 |
| P, 5 A | 6.75 | 7.58 | 8.00 | Out of selected range | 9.85 |
| H, zero | 5.00 | 0.069 | 0.24 | 2.80 | 9.68 |
| H, 6 A | 12.50 | 9.08 | 9.50 | 3.65 | 9.89 |
| H, 14 A | 22.50 | Out of range | Out of range | 4.36 | 10.17 |
| H, 60 A | 80.00 | Out of range | Out of range | Out of selected range | 11.78 |

- **5832.** The [board description](https://learn.adafruit.com/adafruit-ina228-i2c-power-monitor/overview) lists a 15 mΩ, 0.1% shunt and a 10 A limit. [TI SLYS021A, page 5](https://www.ti.com/lit/ds/symlink/ina228.pdf#page=5) gives a gain error up to 0.05% at 24 V common input. Offset can reach 1 µV at the two specified common voltages with conversion longer than 280 µs. Multiply the gain factors and add offset and half a raw count. This combines terms measured under different conditions. The shunt-voltage register steps of 312.5 or 78.125 nV imply **20.83 or 5.21 µA** at that resistance. The smaller figures on the product page must not substitute for raw voltage resolution. A configurable digital current scale can differ from a raw voltage increment.
- **Uncertainty still open.** At 6 A the shunt dissipates 0.54 W. A further 570 parts per million of gain error would spend the remaining 3.42 mA. A 20 °C rise at an assumed 30 parts per million per degree is already 600. Verify the actual shunt, its temperature, thermoelectric voltages, reference drift, signal polarity, averaging, settling, offsets, wiring, repeatability and residual nonlinearity. TI quotes typical linearity, which does not bound every unit. A bipolar difference cancels a fixed offset only when it stays fixed.
- **Bench meter.** The [Siglent SDM3065X](https://siglentna.com/digital-multimeters/sdm3065x-6-%C2%BD-digits-dual-display-digital-multimeters/) listed at $857. Apply the [one-year specifications](https://siglentna.com/wp-content/uploads/dlm_uploads/2023/04/SDM3065X_DataSheet_E03A.pdf#page=5) at calibration temperature ±5 °C. Use the 2 A range through 2 A and 10 A above. Observe duty restrictions above 7 A. The quoted conditions include 90 minutes of warm-up and integration for 100 line cycles. Each such reading takes at least 1.67 s at 60 Hz. That setup cannot validate fast switching waveforms.
- **Shunt.** Use [Fluke A40B, manual pages 13 and 15](https://assets.fluke.com/manuals/A40B____imeng0100.pdf#page=13), 2 A on P or 20 A on H, with the Siglent 2 V range. Include the tabulated uncertainty of calibrated resistance, 12-month stability in the stated humidity range, one degree of temperature error, unapplied power correction and the 100 µV offset. The comparison adds magnitudes, mixing a 95% term with other specifications. It assumes calibrated resistance and omits external thermal voltages. Price for a current certificate and instrument remains unknown.
- **Fluxgate.** [Danisense DS50UB-1V](https://danisense.com/wp-content/uploads/DS50UB-1V.pdf#page=2) uses 20 mV/A. Its ±121 parts per million at 23 °C through 10 Hz refers to 75 A direct current, giving **9.075 mA** before readout, even at zero. A sensitivity column explores multiple primary turns. Their fit, frequency performance, allowable current and approval are unknown. The [LEM IT 60-S](https://www.lem.com/sites/default/files/products_datasheets/it_60-s-ultrastab-v4.pdf#page=5) initial offset term alone can reach 15 mA. Both need external supplies. A [TI INA790A](https://www.ti.com/lit/ds/symlink/ina790a.pdf) has its own precision shunt, but a 0.35% gain limit alone spends 21 mA at 6 A.

## Cost only what the evidence covers

**Prefer station electronics over a reference channel on every motor while the need is occasional.** On December 21, the [public assembly offers](../../reve/evidence/anchor-stock.json) showed the following. These are parts-only USD tiers, without overage, setup, cables, supply or delivery. Availability is a snapshot.

| Part and assembly code | One | 100 | Observed inventory | Use |
|---|---:|---:|---:|---|
| [TI TMUX1134PWR, C2866620](https://jlcpcb.com/partdetail/TexasInstruments-TMUX1134PWR/C2866620) | $3.13 | $2.10 | 4,081 | Four independently selected analog paths for the proposed test |
| [TI OPA320AIDBVR, C92494](https://jlcpcb.com/partdetail/TexasInstruments-OPA320AIDBVR/C92494) | $1.19 | $0.71 | 18,548 | Single test buffer. Drive of three simultaneous sample inputs remains open |
| [TI INA228AIDGSR, C2887910](https://jlcpcb.com/partdetail/TexasInstruments-INA228AIDGSR/C2887910) | $4.81 | $3.63 | 4 | Chip alone. The 100 tier exceeded visible stock |

All three were extended components listed for Economic and Standard assembly. A monitor breakout plus one switch and one buffer therefore accounts for **$19.27** in parts. [Source register](../../reve/evidence/voltage-sources.json) · [Calculation](../../reve/lab/anchor.py) · [Receipt](../../reve/evidence/anchor.json). The test also needs a qualified independent source, isolation, connection sequencing, protection, current return, a stable stimulus, fixture, thermal checks and labor. No checkout cost or permission to inject current follows from the subtotal.
