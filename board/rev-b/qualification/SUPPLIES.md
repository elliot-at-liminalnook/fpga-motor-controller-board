# The FPGA supplies fit in normal operation, but the alarms can trip too late

**Keep the supply protection hold on PCB `bffa57f7`.** The estimated steady voltages pass at every tested pin pair. Both module supplies can leave their target range before the board withdraws motor permission. A short inside U902 can also [drive the FPGA above its absolute limit](CUTOFF.md). The alarm cannot disconnect that supply.

## The tightest normal margin is 46 mV

J2501 pin 4, measured relative to pin 59 in the model, reaches 3.181 V. The lower target at the field-programmable gate array (FPGA) is 3.135 V. Confirm the voltage at the device, including its module traces and socket contact losses, before relying on this margin.

| Supply | Pin pairs | Closest pair in the bare copper model | Smallest normal margin, mV | Margin with ideal metal on extra pads, mV |
|---|---:|---|---:|---:|
| 3.3 V | 152 | J2501 4 to 59 | 45.62 | 45.62 |
| 5 V | 44 | J2501 52 to 59 | 63.65 | 63.64 |
| 15 V gate supply | 175 | U302 5 to 3 | 1,950.13 | 1,955.35 |
| 12 V stop circuit | 10 | U1201 6 to 3 | 3,209.78 | 3,210.55 |
| Battery link | 4 | U701 2 to 9 | 17,949.35 | 17,949.45 |

The [test](supply_points.py) checks 115 positions across 35 order codes. It runs two load levels and 19 current paths, giving 14,630 local voltage comparisons per solution. It includes 52 different 3.3 V pairs and 40 different 5 V pairs at the [two module sockets](MODULE.md). It covers the directly connected pins of the listed devices. Floating supplies, isolated outputs, pins behind filters, signal thresholds and the internal module regulators need other tests.

The [primary model](../fields/POWER.md) fixes load currents near the 48 V operating point. The battery probe uses 24 and 50.4 V plus a 60.3 V fault scenario. Internal rails include opposite extremes of regulator error, feedback current and divider resistance. The 5 V calculation now includes up to 150 nA at U901's feedback pin. Across 53.6 kΩ that changes the result by up to 8.07 mV. The [TPS62933 data sheet](https://www.ti.com/lit/ds/symlink/tps62933.pdf#page=6) gives the current in SLUSEA4D, page 6. The 3.3 V calculation includes U902's 70 nA limit.

## Adding ideal metal at the probes changes the answer

The largest disagreement is 5.348 mV at U503 pins 6 and 8 under `high far80`. It affects the gate supply. Both models still leave more than 1.9 V of normal margin on that rail.

- The [read-only method](../fields/voltmeter.py) evaluates the voltage at a land center from the enclosing copper triangle. A current-free island with one contact takes that contact's potential. There is no change at the 143 pin pairs shared with the primary run.
- The second solution adds ideal conducting surfaces across 156 extra lands. That includes the two 14.455 mm² regulator ground pads. These contacts redistribute current even when the voltage probe draws none. At U701, the model moves the controller ground up 0.298 mV and the feedback return down 0.119 mV. The divider multiplies the difference by 11.824. Including the controller ground shift explains 5.224 mV at the regulator.
- Changing the mesh from 0.07 to 0.05 mm shifts the largest local result by 0.264 mV in the first model and 0.259 mV in the second. Both satisfy the 0.5 mV numerical check. The two contact assumptions disagree by at least 0.5 mV on 185 pairs across the 15 V and 12 V rails. Keep that discrepancy separate from mesh error. Confirm solder coverage, package resistance and local ground drop.

Use `local-rails.csv` and `contact-rails.csv` from the [rebuild](README.md) for the detailed ranges, source pages and worst cases. The [source registers](TI.md) pin the semiconductor documents. These are steady estimates. Startup, ripple, transient current and the temperature of an assembled module remain open.

## A divider change alone cannot cover the present 3.3 V range

A working alarm must allow the lowest normal voltage and still catch a failing supply before the FPGA leaves its operating range. [The calculation](alarm_gap.py) intersects both conditions over both contact models and every socket pair. It preserves the relationship between ground shifts and the load that caused them. It includes reference error, comparator offset, input bias and independent resistance errors of ±0.35% for the 100 K temperature study.

| Socket | Normal estimate, V | Low alarm range, V | High alarm range, V | Target range, V |
|---|---:|---:|---:|---:|
| FPGA bank | 3.181–3.365 | 3.030–3.138 | 3.401–3.522 | 3.135–3.465 |
| Module input | 4.814–5.166 | 4.573–4.741 | 5.271–5.463 | 4.75–5.25 provisional |

[Gowin DS1103-1.1.1E](https://cdn.gowinsemi.com.cn/DS1103E.pdf#page=66), table 3-20, specifies the bank voltage for LVCMOS33. The absolute ceiling is 3.75 V on PDF pages 54–55. The source SHA-256 is `109265254224924a2a5d662933fbcfbb95f8248535af8f0e64c863c1a48d78f0`. The [Sipeed 52300 schematic](https://dl.sipeed.com/fileList/TANG/Primer_25K/02_Schematic), page 4, identifies module supply parts. Confirm the fitted version and its allowable 5 V input. The ±5% comparison is a design assumption.

R1317 would have to be at least 2.747 kΩ to protect the lower bound and at most 2.639 kΩ to avoid a false alarm. R1319 could meet the upper constraint between 3.525 and 3.606 kΩ. Even an ideal shift of the regulator setting would need to be at least 27.6 mV and at most 19.9 mV. A separate ±0.5% supervisor at the same sense points leaves only 3.1675–3.1779 V for the low setting, before any delay or ripple. See `alarm-gap.csv` and `alarm-gap.json`.

## A tighter operating mode may help with slow faults

[The 32 alternatives](alarm_options.py) include forcing U902 to switch at light load. The [TPS62830x data sheet](https://www.ti.com/lit/ds/symlink/tps628302.pdf#page=6), SLVSG98B, pages 4–7 and 9–11, gives an upper feedback voltage of 505 mV in forced pulse-width modulation and 510 mV in power-saving mode under the specified conditions. Pin 3 currently selects automatic operation.

With 56 kΩ over 10 kΩ and forced switching, the best tested alarms leave only 1.46 mV at the fitted resistor grade. At a proposed ±0.15% total grade, 2.80 and 3.57 kΩ leave 12.71 mV. The latter assumes the feedback and alarm resistors all meet the tighter grade. Neither result includes ripple or alarm delay. Check source availability, idle loss, stability and the independent cutoff before changing the board. The [startup choice](LOGIC.md) remains fitted.
