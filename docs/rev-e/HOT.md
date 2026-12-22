# A lower-current transmission saves more heat than changing the power switches

**Keep the discrete EPC2361 bridge in the heavy comparison. Test the reduction and cooling together.** At 34.6 N·m stationary output, changing from 8 to 12 motor revolutions per joint revolution cuts modeled winding heat by about **117 W**. Keeping the 8 to 1 geometry and changing power switches instead changes estimated bridge loss by about 38 W. The higher reduction demands 50% more motor speed and reflects 2.25 times the motor inertia to the load. Check [impact](LAND.md), [forced motion](OVERRUN-TEST.md), [cooling](SURFACE-TEST.md) and [gate supply](FLOATING.md) before choosing.

[Protocol](POWER-TEST.md) · [loss boundaries](HOT-TEST.md) · [329 executions](../../reve/evidence/hot-cases.csv) · [1,569 intervals](../../reve/evidence/hot-parts.csv.gz) · [500 µs histories](../../reve/evidence/hot-waves.csv.gz)

## At a standstill the hottest transistor depends on rotor angle

The table averages four matched stationary angles, devices 9750–9753. Each row uses the same 42 V source, 8.8 µH heavy winding, 240 ms effort, 90% assumed gear efficiency, 60 kHz switching and 20 kHz control. These are model estimates at the winding and power terminals. No magnetic or mechanical losses beyond the stated gear factor enter the table.

| Power switches | Reduction | Current amplitude | Motor copper | Switches and drivers | Board path and sensing | Drive subtotal |
|---|---:|---:|---:|---:|---:|---:|
| Silicon CSD19532Q5B | 8 | 60 A | 210.5 W | 51.8 W | 11.9 W | 63.7 W |
| Integrated LMG2100R044 | 8 | 60 A | 210.6 W | 40.5 W | 11.9 W | 52.4 W |
| Discrete EPC2361 | 8 | 60 A | 210.6 W | 13.6 W | 11.9 W | 25.5 W |
| Silicon CSD19532Q5B | 12 | 40 A | 93.6 W | 27.3 W | 5.3 W | 32.6 W |
| Integrated LMG2100R044 | 12 | 40 A | 93.7 W | 19.0 W | 5.3 W | 24.3 W |
| Discrete EPC2361 | 12 | 40 A | 93.7 W | 6.6 W | 5.3 W | 11.9 W |

- On the discrete gallium nitride option at 8 to 1, the hottest switch averaged 4.33–5.49 W across these holds. For the same effort at 12 rad/s on device 9750 the hottest switch averaged 2.36 W. Rotation shares the load. An average over a revolution can conceal local heating when stationary.
- The 1 mΩ cable adds another 5.4 W at 60 A. The drive subtotal includes three series paths of 1 mΩ copper plus 1.2 mΩ combined sensing. It excludes local conversion, logic, isolation, link capacitors, brake and cooling equipment. A balanced 60 A phase amplitude gives 5,400 A² summed across three leads. Multiplying by 39 mΩ predicts 210.6 W of winding loss by hand.
- [Component conditions](../rev-c/STAGES.md) still apply. TI's 125 A example for the integrated device lasts 300 µs under specified conditions. The 240 ms test is 800 times as long. It confers no operating entitlement. Keep the 0.5 mΩ primary and assumed 0.7 mΩ secondary sense drops visible even though an independent implementation is unresolved.

## The ranking survives a simpler calculation

The [first calculation](../../reve/lab/flux_loss.py) combines hot typical resistance, output capacitor charge, overlap of current with changing voltage, reverse conduction, gate supply and an optional silicon recovery penalty. Its turn-off term assumes half the voltage acts during one modeled transition. It clips negative turn-on work from the imposed slew and records the adjustment. Conduction is charged over the whole cycle, which slightly overcounts the time through the switch during free intervals.

Across all twelve 60 A efforts at 8 to 1, including motion, that calculation gave 52.04 W silicon, 40.63 W integrated and 10.80 W discrete. The [separate circuit calculation](../../reve/lab/load_line.py) gave 13.64 W for the discrete implementation. Of the 2.84 W increase, 2.41 W came from higher modeled steady dissipation. Taking out the silicon recovery and turn-off terms still left a minimum 45.13 W. Only the discrete stage has a detailed device calculation here. The comparison does not cover other silicon packages, parallel devices or a different switching rate.

## A landing also returns energy

At 1.2 m/s the [compiled leg controller](../../reve/lab/leg_axis.hpp) used the explicitly separated electrical paths for 81 independent motor, gear, stage and device combinations. For each stage 18 of 27 reached the settling target, 9 exceeded stroke and 9 exceeded the separate impact screen. Keep the 27 truncated records. For example, device 9780 on the M83 with the discrete option gave the following over 400 ms.

| Reduction | Peak ground force | Motor copper | Bridge heat | Energy returned at the drive input |
|---|---:|---:|---:|---:|
| 6 | 308 N | 18.93 J | 2.02 J | 1.49 J |
| 12 | 476 N | 5.25 J | 0.83 J | 4.31 J |
| 16 | 577 N | 3.00 J | 0.63 J | 5.88 J |

All three settle. Only the first stays below four times the nominal supported weight. The 42 V supply accepts the returned energy perfectly. A real supply can refuse it.

## Count rising and falling current separately

[The probe](../../reve/lab/heatmeter.hpp) observes when a leg releases its lower or upper switch. The phase currents at those two times can differ by several amperes. At +60 A the [electrical model](../rev-c/TRANSISTOR.md) adds 27.704 µJ for the rising event and 17.385 µJ for the falling event, after subtracting static power on each side of the command. We apply the signed current for each event and the signed root mean square current during each commanded state. Opposite edges keep equal treatment even during a reversal.

At +50 mA, 24 rad/s on M83 case 243, the two edges had opposite signs in **all 5,400 phase periods**. The edge calculation gave 0.159 W compared with 1.168 W using mean current for both. Current ripple can move the switching node in the desired direction before either switch closes. The difference is a hypothesis about soft switching. It needs a continuously changing circuit load and measured switch waveforms. Low electrical loss does not imply small current ripple.

## Numerical agreement has a defined scope

- [128 circuit events](../../reve/evidence/line-cases.csv.gz) cover 43 signed levels from −72 to +72 A at 42 V, 125 °C, 4.7 Ω gate path, 0.8 nH loop, 59.52 ns gap and 4.6/5 V drive. All [37 earlier pairs](../../reve/evidence/line-replay.csv) reproduced their shared fields and waveform hashes. The [nine cross-checks](../../reve/evidence/line-check.csv) met all eleven numerical tolerances. The maximum 25 ps solver difference was 0.356 mV for drain peak and 0.000113 µJ per pair. Halving the 50 ps step cost up to 8.80 mV and 0.00116 µJ. No warnings appeared. Worst modeled drain voltage reached 55.65 V. The [cold long loop](../rev-c/SWITCH-MAP.md) remains a separate blocker.
- Resolving the two edges transfers stored charge energy between them. [Integrating voltage against charge](../../reve/lab/charge_audit.py) at independent steady endpoints bounds the difference in stored energy over all current levels to 6.18 mW per leg at 60 kHz using a monotone interpolant. The [three withheld currents](../../reve/evidence/storage-omitted.csv) differed by at most 0.00591 µJ on either combined transition. Switching the loss interpolant to straight lines changed a segment average by at most 0.038 W. The circuit conditions are fixed. The moving drive independently varies capacitance, timing, slew and clamp. Applying fixed circuit heat to that drive estimates sensitivity to current and duty. It cannot resolve how a particular parasitic changes both the current and the loss.
- [57 million transitions](../../reve/evidence/hot.json) include 3,148,476 control intervals. An initial peak comparison mismatched by up to 0.394 A because the probe included the previous endpoint. After aligning endpoints and retaining integration midpoints, peak records agree exactly. Separately summing squared phase currents matches the rotating calculation within 8 × 10⁻¹² A². A straight chord approximation differs by at most 5.1 parts per million of each run's peak sum. The 54 historical reruns matched all 2,592 comparisons to the [earlier source values](PUSH.md).
- Static series loss is removed once before adding switch heat. Old cases replace all 5 mΩ with the stated external path and estimated inverter loss in accounting only. The new runs include a proxy switch drop during control and remove just that drop during accounting. The final 50 µs residual stays below 2.4 × 10⁻¹⁰ W on that definition. This identity checks units and double counting. Physical losses, stored energy between unequal edges and actual temperature remain estimates.

The [source and model record](../rev-c/datasheet-log.md#keep-the-epc2361-model-separate-from-its-published-typical-characteristics) identifies Efficient Power Conversion's locally transcribed model and the earlier comparison to measured switching. [Tool identities](../../reve/evidence/line.json) cover ngspice and Xyce. The [reproduction commands](../../reve/README.md) keep both models and documents local.
