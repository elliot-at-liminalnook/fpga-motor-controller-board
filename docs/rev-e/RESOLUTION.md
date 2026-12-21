# Finer pulse timing buys cleaner holds before a better converter does

**Try 1.49 ns edge increments and retain the same 12-bit current converter for the next control comparison.** On six new device draws across eight motors, this recovered 17 raw step tests. An ideal quiet 16-bit converter at the original timer resolution recovered one on balance. Neither change fixed the moving torque problem. Treat timing accuracy, measurement accuracy and calculation time as separate budgets.

## Move the switching edges in smaller increments

The [step test](EXCITATION.md) found unacceptable settling on low-inductance windings. A 168 MHz counter moves an edge in 5.95 ns. Centering the pulse moves two edges in opposite directions. At 37.8 V on 9.9 µH the change in applied voltage integrated across both increments corresponds to 45.5 mA before accounting for return currents, resistance and switching. That is large compared with the 20 mA band around a 1 A change. Dividing the increment by four cuts this scale to 11.4 mA.

The [fractional-count experiment](../../reve/controller/substep.h) preserves 60 kHz switching, three carriers per decision, the 8% pulse guard, dead time, charge correction and error carried to the next pulse. It changes neither the number of updates nor the physical winding. The [local harness](../../reve/lab/substep.py) generates a disposable copy of the four affected files with exact, checked replacements and records their hashes. It restricts the study to no correction or software prediction. Comparator observations do not feed back. Scale one reproduces the entire original step record on all 48 trials. Separate tests compare every diagnostic on three switched profiles and the physical voltage integral on transparent pulses.

| Simulated edge spacing | Current sensing | Raw steps passed / 48 | Upper 95th percentile of steady ending-current variation |
|---|---|---:|---:|
| 5.95 ns | 12 bits, 0.45 count noise | 25 | 19.82 mA |
| 2.98 ns | Same | 38 | 11.12 mA |
| 1.49 ns | Same | 42 | 6.36 mA |
| 0.74 ns | Same | 42 | 4.84 mA |
| 0.37 ns | Same | 42 | 4.52 mA |
| 5.95 ns | 14 bits, equal input noise | 24 | 20.11 mA |
| 5.95 ns | 14 bits, quarter input noise | 23 | 19.25 mA |
| 5.95 ns | 16 bits, zero added noise | 26 | 19.33 mA |

Variation means standard deviation over the final 5 ms of the upper plateau for the 42 unclipped attempts. Even with ideal encoder stability, exact transition timing or zero random converter noise individually, the original timer passed only 20, 33 or 22. Substituting four times finer increments raised each of those counts to 42. With a quarter-size BotWheel step, all six previously clipped cases passed at the original resolution. Preserve the six original misses. Respect the winding voltage limit separately from the desired current change rate.

Across 144 [moving cases](../../reve/evidence/divider-moving.csv) with the slower 20 kHz estimator, every resolution option achieved the same 72 passes. [A faster disturbance response](CARRIER.md) addresses a different error. The converter comparison keeps the amplifier and timing assumption and omits static nonlinearity, offset, drift and correlated pickup. It cannot overturn the [independent scale and temperature tests](VOLTAGE.md).

## Demand real timing evidence

The STM32G474 high-resolution timer is a candidate. [ST RM0440 Rev 9, Table 231](https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf#page=889) gives the 4× rate at prescaler field 011. At a proposed 168 MHz input that yields a 672 MHz equivalent edge clock. One 60 kHz up-count period is 11,200 counts. Set symmetric edges with two compare events. Retain a synchronized preload boundary across the phases. At 16×, 44,800 counts still fit. A 32× whole period would overflow 16 bits. The timer lacks fractional capture resolution.

[ST DS12288 Rev 6, Tables 59–60](https://www.st.com/resource/en/datasheet/stm32g474re.pdf#page=134) gives typical characterized resolution under stated conditions. It cannot guarantee relative accuracy of the two gate edges through their drivers. [Errata ES0430 Rev 10 §2.11](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=19) identify unwanted updates in particular up-down modes, burst restart issues and a compare-write race with greater-than comparison. Keep ordinary up-counting, no burst and no greater-than immediate compare in the candidate. Require independent permit removal, coherent three-phase updates, driver timing and jitter verification under noise and temperature. A stuck register or processor must have no authority to extend a permit.

[Source receipts](../../reve/evidence/readout-sources.json) · [All stationary choices](../../reve/evidence/divider-changes.csv) · [Individual steps](../../reve/evidence/divider-steps.csv.gz) · [Source and adapter hashes](../../reve/evidence/divider.json) · [Reproduce](../../reve/README.md#change-the-timer-and-converter-independently).
