# Boards: which rules survive a challenge

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

Written 2026-12-23. This page checks [boards-A](boards-A.md) and [boards-B](boards-B.md) against their sources and against our size: joints of 10 to 60 N.m, 37.8 V, tens of ampere, 24 joints.

**Conclusion.** The 20 rules shrink to 13 different ones. Four can stand as written. Nine need a condition. No whole rule is rejected, but five numbers inside them should not be copied. Both collectors missed three strong rules, and all three concern the stop board we plan to build.

**The five numbers to drop or limit:**

| Number | Problem |
|---|---|
| "Capacitor ripple is 0.7 of motor current" | A peak, not a typical value. By hand we get about 0.17 when our joint holds its load. It also misses what limits a drive built only on ceramics |
| "0.7 of a connector's headline current" | Not cautious enough for an XT30. Its 20 A is stated for up to 85 K of heating. For 30 K, the hand figure is about 12 A |
| "100 to 300 ns edges" as an agreed number | One TI note. The same line gives a second range that means 0.4 to 1.5 µs at our voltage |
| "24 V became 57 V, so 37.8 V becomes 90 V" | The ratio belongs to 10 µF and 1 µH. With 22 µF the same test gave 41 V |
| "15 cm² per watt" | Free air on both sides only. A joint housing breaks that assumption |

Nothing here was built or measured by us. "By hand" marks our arithmetic.

## Agreement between A and B is mostly not independent

The collectors often opened the same document. Two pages quoting one source count once.

| Shared source | Rules resting on it |
|---|---|
| TI SLVAF66 | A3, A4, A10, B2, B3 |
| TI SLVA959B | A7, A9, B1 |
| Linear Technology AN88, one [reprint](https://www.radiolocman.com/review/article.html?di=665593) | A2, B4 |
| moteus manual, blog and firmware | A1, A2, A9, and B2 to B5, B7 to B10 |

Only shunt wiring has several truly separate measurements. Hot-plugging has one measured series, plus one maker's failures without a recorded waveform.

## Verdicts

| Topic | Rules | Verdict | Strength after challenge |
|---|---|---|---|
| Braking energy | A1, B9 | keep with condition | strong |
| Hot-plugging | A2, B4 | keep, change the number | strong |
| Tight switching loop | A3 | keep with condition | strong direction, number not ours |
| Slow gate edges | A4, B2 | keep with condition | strong direction, medium number |
| Shunt wiring | A5, B1 | keep | strong |
| Bus capacitors | A6, B3 | merge, keep with condition | strong |
| Ground | A7, B6 | merge, keep with condition | medium |
| Board area for heat | A8 | keep with condition | medium |
| Connector current | A9 | keep the idea, replace the number | medium |
| First power | A10 | keep | medium |
| Ceramic capacitor cracks | B5 | keep | strong on placement |
| Gate settings after an update | B7 | keep with condition | medium |
| Footprint proof | B8 | keep | medium |
| Loose joints | B10 | keep with condition: measure under load | medium |

The table has 14 rows. Loose joints and connector current are better written as one wiring rule, which gives 13.

## 1. Braking energy (A1, B9): keep with condition

- **Does the source say it?** Yes. [TI SSZTCH8](https://www.ti.com/document-viewer/lit/html/SSZTCH8/GUID-DE5BCF99-20E7-4AEE-9B5E-6868089AF0F8) shows 24 V pumped to 32 V, and 29.6 V with a 27 V diode. The "5 A" in A is the chip's rating. The test current is not given.
- **Independent?** Yes: TI and the moteus manual.
- **Counter-example.** A slow joint returns nothing. By hand, 17.3 N.m through 15:1 at 0.083 N.m/A needs 13.9 A. Winding heat is about 1.5 × 0.0271 Ω × 13.9² = 7.9 W. Falling at 0.45 rad/s gives 17.3 × 0.45 = 7.8 W. Below about 26 degrees per second the motor burns it all. This assumes peak-current units and ignores gear friction.
- **At our size.** Fast falls and several joints braking together still matter. Our [regeneration page](../../topics/REGEN.md) quotes 647 W returned per leg motor, from our model.
- **A detail B leaves open.** The manual advises at most 8 cells when no battery can absorb braking. We plan 9. That advice covers all moteus drives. The x1 is listed at 54 V absolute maximum, so 9 cells leave 54 − 37.8 = 16.2 V. An r4 at 8 cells has 44 − 33.6 = 10.4 V. Nine cells on an x1 is therefore not reckless, but it still needs our clamp. Regeneration already records this conflict.
- **Better wording:** "Name the part that absorbs braking energy with the battery full and with the supply cut. Size it for all joints on that branch."

## 2. Hot-plugging (A2, B4): keep, change the number

- **Does the source say it?** Yes: 57.2 V with 10 µF and 1 µH, from 24 V.
- **A's table needs a note.** The same 30 V diode gave 32 V in one table and 35 V in another. Use "32 to 35 V".
- **Counter-example, same source.** More ceramic lowered the peak: 22 µF gave 41 V, or 1.7 times. Yet the moteus author found that adding capacitance at each converter [made things worse](https://blog-575.pages.dev/2019/05/10/pre-charge-circuit/). So capacitance alone is not a cure.
- **Weak spot in B.** The two dead regulators are the author's own diagnosis. No waveform was recorded.
- **New evidence: speed can matter as well as height.** The DRV8353 gate driver allows its bus-sensing pin to change by at most 2 V/µs ([TI SLVSDY6A](https://www.ti.com/lit/ds/symlink/drv8353.pdf), section 7.1, read in the project copy). The moteus change log lists the x1 among its DRV8353 boards. A hard plug-in can pass that limit even if the peak stays below 54 V.
- **At our size.** Pre-charging 1 mF through 15 Ω starts at 37.8 / 15 / 0.001 = 2,520 V/s, or 0.0025 V/µs. That is far inside the limit.
- **Better wording:** "Never connect a live supply to a drive without pre-charge. The peak can pass twice the supply, and the edge can be too fast for the driver chip."

## 3. Tight switching loop (A3): keep with condition

- **Does the source say it?** Allegro does: transistors, shunt and ceramic in a tight loop, typically 2.2 to 4.7 µF ([AN296215](https://www.allegromicro.com/-/media/files/application-notes/an296215-motor-drive-discrete-mosfet-bridge-design.pdf?sc_lang=en), page 2).
- **What we could not check.** The EPC paper did not load. A search extract confirms 1.6 to 0.4 nH and 100% to 30% overshoot. The 65% figure stays unverified by us.
- **A disagreement A missed.** Allegro puts a copy of the power copper on the *bottom* layer, joined by many vias. EPC returns the current on the *first inner* layer. They are different layouts. EPC's was tested with much faster transistors.
- **At our size.** It matters for a custom drive only. The planned stop boards do not switch at tens of kilohertz.
- **Better wording:** "Keep the ring small and put its return on the nearest layer." Do not promise a percentage.

## 4. Slow gate edges (A4, B2): keep with condition

- **Does the source say it?** Yes, SLVAF66 section 3.1.3. It calls the result a first-order starting point.
- **Independent?** Not for the number. Both collectors cite the same paragraph.
- **The source disagrees with itself.** The next line offers 25 to 100 V/µs as an equal starting input. At 37.8 V that means 378 ns to 1.5 µs. TI's own 54 V example at 100 ns is 540 V/µs. We found no explanation.
- **Counter-example.** Allegro's controlled edge was 30 ns. That circuit let the other transistor turn on slightly, at the cost of some extra loss (page 5). So 30 ns there is not proof that 30 ns is safe elsewhere.
- **B's failure case holds.** The firmware comment says the r4.8 can be damaged by stronger gate drive. It allows about 100/200 mA after a better layout *and* an added resistor. Two changes were made, so neither gets the credit alone.
- **Efficiency case, weak.** The r4.11 is more efficient than the r4.8, but uses more power at idle ([maker's table](https://blog-575.pages.dev/2022/05/11/moteus-r4-11)). The post does not isolate the gate resistor.
- **Better wording:** "Start near 100 to 300 ns, fit a resistor position, then measure the phase pin against the driver's limits."

## 5. Shunt wiring (A5, B1): keep, the best rule in both files

- **Does the source say it?** Yes. ROHM measured 2.36 mΩ from a 2.00 mΩ part, then 2.04 mΩ after cutting the wrong traces ([68AN100E](https://fscdn.rohm.com/en/products/databook/applinote/common/pcb_layout_guide_for_sensing_circuits_using_shunt_resistors_an-e.pdf), pages 3 and 4). Analog Devices saw 22.8%, then 1 to 2% ([reprint](https://www.radiolocman.com/review/article.html?di=655891)).
- **Independent?** Yes: ROHM, Analog Devices and [ODrive](https://discourse.odriverobotics.com/t/current-sense-scale-error/321).
- **Precise cause.** ROHM's error came from sense lines joined to *empty parallel shunt pads*. This is easy to repeat on a board with optional parts.
- **Correction to B.** The [second board](https://build-its-inprogress.blogspot.com/2018/06/integrated-motor-controllers-v2.html) is a grounding mistake through sense vias. It supports the rule, but the repair was not shown working.
- **Inside or outside edge?** The two makers differ. Follow the shunt maker's drawing.
- **At our size it matters more.** Our heavy branch plans a 0.25 mΩ shunt. A 1% error is only 2.5 µΩ of stray copper, half of B's 5 µΩ.

## 6. Bus capacitors (A6, B3): merge, with a condition

- **Does the source say it?** Yes. The [Aalborg paper](https://vbn.aau.dk/ws/files/213686483/Analytical_Method_to_Calculate_the_DC_Link_Current_Stress_in_Voltage_Source_Converters.pdf), figure 10, plots it. The values are read from a graph, as A says.
- **Where A fails: holding.** A joint at rest uses very little voltage. By hand, 13.9 A × 0.0271 Ω = 0.38 V, so the modulation index is 2 × 0.38 / 37.8 = 0.02. The paper's timing equations then give 13.9 × √(0.015 × 0.985) = 1.7 A. That is 0.17 of the 9.8 A rms, not 0.7.
- **Stalled at 60 A.** The same sum gives 14.7 A, or 0.35 of the rms current.
- **Where A is right: speed.** At 180 rad/s our motor needs about 10 V, an index near 0.5. That approaches the graph's peak.
- **Where A may be too low.** The 0.7 comes from a 3 mH filter. Our motor has 9.9 µH, about 300 times less. The paper itself warns that ignoring current ripple causes larger errors.
- **Where A does not apply.** The moteus maker says his boards use only ceramic bulk capacitors. *Voltage* ripple sets their power limit ([post](https://blog-575.pages.dev/2025/03/29/moaar-power)). For those boards B3 is the correct rule.
- **B3 checked.** The [post](https://blog-575.pages.dev/2019/02/01/mlcc-ceramic-capacitor-dc-bias-derating/) supports 20% remaining and 4.2 V. The drop to 0.6 V combined more capacitance *and* 80 kHz.
- **"Half at rated voltage" is not a safe floor.** TI's own example keeps 10 to 30%. The moteus part kept 20% at only 12 of its 35 V.
- **Better wording:** "Size electrolytics by ripple current at top speed. Size ceramics by the maker's curve at 37.8 V. Then measure bus ripple."

## 7. Ground (A7, B6): merge, keep with condition

- **Does the source say it?** [SLYT512](https://www.ti.com/lit/pdf/slyt512) prefers one partitioned plane. It is about data converters, not motor power stages.
- **A understates the disagreement.** SLVA959B recommends a continuous plane in section 1.2. On page 6 it wants the driver's high-current ground physically isolated and joined at one point. One document gives both.
- **B's evidence is better for motors.** ODrive measured [1.2 V between two ground pins](https://discourse.odriverobotics.com/t/grounding-issue-on-the-left-side-of-the-board/161) at 10 A and 12 V. One user still had false steps after the repair.
- **At our size this reaches the stop board.** Our simulated reset lead stops being sure at 0.98 V of ground shift ([STOPBOARD](../../topics/STOPBOARD.md)). ODrive's spikes were larger, on one board. Short spikes may be filtered out. A steady shift would not be.
- **Better wording:** "Give the driver, amplifier and processor one ground reference that no motor current crosses. Between boards, measure the ground shift under load before trusting a logic wire."

## 8. Board area for heat (A8): keep with condition

- **Does the source say it?** Yes, 15.29 cm² ([SNVA419C](https://www.ti.com/lit/an/snva419c/snva419c.pdf), section 3.1).
- **Hand check.** 1 W / (2 × 0.001529 m² × 40 K) = 8.2 W/m²K. The note derives 7.5 and quotes 10, so the sum is sound.
- **Where it fails.** The note requires that no enclosure restricts air on either side. A joint housing does. Use a measured temperature there.
- **A trap in another TI note.** SLVA959B equation 4 gives 5.7 °C/W for one thermal via. SNVA419C gives 261 °C/W for a similar one, 46 times more. The first treats the whole pad ring as solid copper through the board. Use 261.
- **Better wording:** "In open air, plan 15 cm² per watt. In a housing, bolt the hot part to metal and measure."

## 9. Connector current and loose joints (A9, B10): replace the number

- **Does the source say it?** Yes, 14 × 0.68 = 9.5 A ([Tyco](https://smtnet.com/library/files/upload/Specifying-Current-for-The-Real-World.pdf), page 3). The factor covers a multi-pin housing, half loaded, with 20 AWG wire. It is one connector's table.
- **Counter-example at our size.** An XT30U seller's sheet gives 20 A with 16 AWG and a rise below 85 K (project copy, section 1.2). Heating follows current squared. For 30 K: 20 × √(30/85) = 12 A, a factor of 0.6. An Amass XT60W-M sheet also uses 85 K, for 35 A.
- **Why it matters.** Our heavy branch peaks at 77 A for two joints. Peaks are short, but no small connector should be assumed to carry them. Check the rms current.
- **The via figure is fair.** SLVA959B table 3-1 does list 0.81 A for 10 mil. It is for a 10 °C rise.
- **B10 is one maker's support experience.** It names poor wire joints, inrush and weak strain relief. There are no counts.
- **Weak check in B10.** A meter's small test current can miss a joint that fails hot. Pass a few ampere and measure millivolts instead.
- **Better wording:** "Read the temperature rise beside the current rating. Scale to 30 K with the square root. Let no connector carry force."

## 10. First power (A10): keep

- **Does the source say it?** Mostly. [TIDUCL0](https://ti.com/document-viewer/lit/html/TIDUCL0/procedure-for-board-bring-up-and-testing-t4673238-86) uses 6 V without a motor, then 8 V with a current limit. [TIDUF60](https://www.ti.com/document-viewer/lit/html/TIDUF60/GUID-6E4F69FD-8D24-44F6-945B-926BB65AF4B7) says to begin with a lower limit.
- **Counter-example, from B.** A [student board](https://ece4760.github.io/Projects/Fall2025/ej289_mt687/testing_and_results.html) lost all six gate drivers under a current limit, with a loaded motor. The team suspected bus voltage. That supports A's order: limit first, motor later, and watch the bus.
- **Probe advice.** ROHM does estimate 1 nH per millimetre, so 160 nH for a 160 mm lead. Allegro separately asks for a short tip-and-barrel contact.

## 11. Ceramic capacitor cracks (B5): keep

- **Does the source say it?** Yes. [Vishay](https://www.vishay.com/docs/49088/49088_technicalpaper.pdf) says standards usually ask for 5 mm, parallel to the edge. [Murata](https://article.murata.com/article/strain-crack-mechanism-and-preventive-measures-for-mlcc) gives 10 mm as an example.
- **The failure count is small.** About 8 of 40 boards. The cause is the author's judgment, with a photo of one cracked part.
- **Stronger than B says.** Vishay also states that no screening method finds a cracked part after assembly. So the power-up test in B cannot clear a board. Placement is the real protection.
- **Cost at our size, by hand.** On a 40 × 40 mm board, a 10 mm margin leaves 20 × 20 mm, or 25% of the area. A 5 mm margin leaves 56%. Use 5 mm plus flexible-termination parts on the stop boards, and cut the panel without bending it.

## 12. Gate settings after an update (B7): keep with condition

- **Does the source say it?** Yes. The [maker's post](https://blog-575.pages.dev/2026/08/20/moteus-n1-gate-drive-strength-fix/) reports the wrong table, with risk mainly at 36 V or more plus poor phase soldering.
- **Correction.** [Issue 114](https://github.com/mjbots/moteus/issues/114) is a separate table error, in the low-side turn-off current. Do not count it as the same fault.
- **At our size.** It applies directly, because 37.8 V is above 36 V and we plan our own firmware.
- **Condition.** Compare with the maker's current release notes, not only with yesterday's value. The old value can be the wrong one.

## 13. Footprint proof (B8): keep

- **Does the source say it?** Yes. One [unrecoverable board](https://blog-575.pages.dev/2019/12/02/moteus-controller-r4-1/), then [three in-flight boards](https://blog-575.pages.dev/2020/02/03/new-quad-power-distribution-board/) lost to pinout errors.
- **Limit.** It is one maker and one processor family. The reason is general, so keep it at medium.
- **At our size.** Our stop board already found a similar trap on a bought part: drawings and board files disagree about debug pin 2.

## Strong rules both missed

### M1. A switch that cuts current needs voltage protection on both sides

- **Rule.** On any board that opens a supply branch, fit a surge diode and capacitors on the battery side, and a diode to ground on the load side.
- **Why it works.** Wire inductance keeps current flowing after the switch opens. The battery side jumps up. The load side is pulled below ground.
- **Evidence, maker's guidance.** [TI TPS4811-Q1](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), SLUSEE5E section 9.5, asks for both. This is the driver our stop board plans. [TI LM5069](https://www.ti.com/lit/ds/symlink/lm5069.pdf), sections 9.2.1.2.7 and 11, warns that the spike can destroy the chip. Both were read in project copies.
- **At our size, by hand.** We simulate 293 A in a short with 0.5 µH. The wire then holds ½ × 0.5 µH × 293² = 21 mJ. Into 10 µF starting at 37.8 V, that reaches √(37.8² + 2 × 0.0215 / 0.00001) = 76 V, before counting energy the battery adds.
- **When it fails.** The diodes limit height, not speed. Our [short-circuit page](../../topics/SHORT.md) already found the edge too fast for the driver chip, even with ceramics.
- **Strength:** strong. It is physics plus two datasheets, though both are from one maker. We found no published before-and-after measurement in one search.
- **Check in an hour:** multiply branch inductance by trip current squared, halve it, and compare with the diode's energy rating.
- **Affects:** `topics/STOPBOARD.md`, `topics/SHORT.md`. SHORT assumes input capacitors and an output diode. A text search of both pages found no battery-side surge diode.

### M2. Every power switch must be off when its controller is dead

- **Rule.** Fit a resistor of about 5 to 20 kΩ from gate to source, and hold every command input in its safe state without the processor.
- **Why it works.** During start-up, reset or a broken wire, outputs float. A small stray charge can then turn a transistor on.
- **Evidence, maker's guidance.** [TI UCC21330](https://www.ti.com/document-viewer/UCC21330/datasheet/GUID-18D74DA0-8727-4BAE-A55E-4595F522973B) gives 5.1 to 20 kΩ for an unpowered driver. SLVAF66 section 6.2 gives the same purpose and notes that some chips include hundreds of kΩ. The DRV8353 has 150 kΩ inside.
- **When it fails.** "Off" is not always safe. A loaded joint falls when its drive goes off, until the brake grips. Our stop board lists this case as unsolved. The resistor also cannot help a transistor that has already failed short.
- **Strength:** strong. Agreed guidance, simple physics. All sources opened are from one maker.
- **Check in an hour:** hold the processor in reset, with no motor and a low supply limit. Measure every gate and enable line. Repeat with the processor's cable unplugged.
- **Affects:** `topics/STOPBOARD.md`, `docs/rev-e/`.

### M3. Check slow turn-on and pre-charge against a shorted load

- **Rule.** Size the pre-charge path for a short, not only for good capacitors. If a transistor does the slow charging, check its safe-operating-area chart when hot, for one transistor alone.
- **Why it works.** A half-on transistor carries voltage and current together. Its low on-resistance says nothing about surviving that.
- **Evidence, maker's guidance.** [TI SLVA673](https://ti.com/lit/SLVA673) works through the chart and derates it for temperature. Its example falls from 7.3 A to 3.0 A when hot. [TI SLVAE07](https://ti.com/lit/pdf/slvae07), section 2, says each parallel transistor must survive start-up alone.
- **At our size, by hand.** Charging 1 mF puts ½ × 0.001 × 37.8² = 0.71 J in the 15 Ω resistor. Into a short it takes 37.8² / 15 = 95 W, or 10.5 J in 110 ms. That is 15 times more.
- **Supporting failure mode.** The moteus manual warns that an overloaded anti-spark resistor fails silently. Pre-charge is then gone with no sign.
- **When it fails.** A resistor and a separate transistor, as we plan, avoid most of the chart problem. The resistor still needs the pulse rating.
- **Strength:** strong.
- **Check in an hour:** read the resistor's pulse curve at 110 ms. Stop the sequence if the branch has not reached about 90% of the battery voltage.
- **Affects:** `topics/STOPBOARD.md`.

### Smaller miss: reverse polarity

The moteus manual says its power input is not protected against reversed wires, and that damage may be permanent. With 24 joints there are many hand-made cables. Use keyed connectors and measure polarity at every plug before connecting a drive. Strength: medium, from one maker.

## Changes needed in the rejected lists

- **"Always split grounds"** is rightly rejected. "Never split" would be equally wrong (section 7).
- **"Inner traces carry half"** is rightly rejected. The [interview](https://resources.altium.com/p/ipc-2221-vs-2152-truth-about-pcb-trace-current-ratings) also warns that a cooler trace can still waste more power. Budget watts, not only temperature.
- **"Use transistors rated twice the bus"** is rejected on Allegro's extreme case. As a first filter it remains useful at 37.8 V. The measured peak decides.
- **"2 µF per watt"** is rightly rejected. For 1,000 W it asks for 2,000 µF, a value no source we opened justifies for a ceramic-only drive.

## Order of use for our plan

1. **Stop boards:** M1, M2, M3, shunt wiring, ground between boards, capacitor placement.
2. **Bought drives:** braking energy, hot-plugging, wiring, gate settings.
3. **Custom drive only:** switching loop, gate edges, bus capacitors, board heat.

## What this check does not cover

- **Not opened:** the EPC paper, the original AN88, TI SNVA183B and the paid IPC standards. An Analog Devices and a Nexperia page on slow turn-on also refused, so M3 rests on TI.
- **Web pages** were read through a text-extraction tool. PDFs were read as text, so graphs were not measured again.
- **Our hand figures** use the project's model inputs. The motor's current convention is assumed, not confirmed.
- **No failure rates.** We found no dataset that ranks causes of dead motor boards. "Most boards die from voltage" in A is a reasonable reading of these cases, not a measured fact.

## Experiment card: ground shift between stop board and drive

- **Question:** how far does the drive's ground move against the stop board's ground?
- **Why it matters:** a steady shift near 1 V can defeat the reset lead.
- **Method:** a small free motor, low voltage, both boards wired as planned. Measure between the two logic grounds with a short probe contact. Raise current in steps.
- **Expected by hand:** 10 A through 5 mΩ of shared wire gives 50 mV steady, plus short spikes.
- **Would change our minds:** more than 0.3 V steady, or spikes that change the reset pin. Then use a light-coupled or differential lead.
- **Load:** hardware. **Priority:** high, before the reset lead is trusted.
