# Nine cells fit the drives. The weak point is a battery that refuses to be charged, and eight cells do not fix that

Reading and hand arithmetic only, 2026-12-23. Nothing was built, run or measured. Project numbers are our simulation or estimates.

## The answer

- **Either count is within the drives' voltage rating.** The maker lists 54 V as the absolute maximum for moteus x1 and n1, and says "<= 12S" (12 cells in series). Nine full cells are 37.8 V and eight are 33.6 V.
- **The maker's "at most 8 cells" is conditional.** It applies to sharp braking when no battery that can charge is always attached. The guide gives no test or number behind it.
- **Eight cells buy voltage room.** With a dead clamp and warm diodes, our simulation leaves 6.5 V below 54 V on eight cells and 1.1 V on nine. With a working clamp both have over 11 V.
- **Nine cells buy speed.** The empty battery is 24.8 V instead of 22.0 V, which is 12.5% more.
- **Neither count makes a full, cold, hot or switched-off battery accept braking current.** That depends on charge level, cell temperature, cells in parallel and the battery management system. This system (BMS) is the board in a pack that switches the cells off to protect them.
- **The battery may refuse the current before the cells are in danger.** A TI example BMS trips above 8 A of charge after 160 ms, and above 4.30 V a cell after 500 ms. A long stop can reach both. Our clamp turns on at 40.8 V, too late to prevent the current trip (finding 11).

**Advice: keep nine as the provisional choice and still do not buy a pack.** First choose how the battery is kept out of trouble while braking. If the clamp and diodes cannot be proven on a bench supply, eight cells are the better fallback.

## What it would change in our design

1. **Treat "battery refuses charge" as a normal state, not a rare fault.** It can happen at every full charge, below 0 °C and, with some packs, above 45 °C.
2. **Choose one of two supply arrangements before buying a pack.**
   - **A. The battery takes braking current.** Stop charging near 3.95 V per cell (35.6 V on nine). Lower the clamp to about 38.5 V. Block charging above that level in hardware or in the charger, because on a stiff, full pack a clamp set that low may not switch off (finding 18).
   - **B. The battery never takes braking current.** Put an ideal diode (a transistor that passes current one way) between pack and robot. All returned energy goes to the resistor. ODrive's Regen Clamp works this way. Charge level, cold and the BMS charge switch then stop mattering for braking. The cost is the lost energy and one more part that can fail.
3. **A against B is open.** With B, a dead clamp matters at every strong stop. B needs a test that finds a dead clamp before each session.
4. **Add four lines to the battery specification:** the BMS charge cut-off voltage and delay, its charge-current limit and delay, its charge temperature window, and whether it can report "charging blocked" to the robot.
5. **Correct the reason given for `servo.max_regen_power_W`** (finding 9). The setting is weak on our heavy motor, but it does not remove braking torque in the way our page says.

## Findings

### Drive limits

**1. The x1 and n1 are rated for more than nine cells.**
- Value: 10 V minimum, 24 V nominal, 54 V absolute maximum "(<= 12S)". The c1 is 51 V, the r4 44 V, the r5 34 V.
- Source: `vendor/moteus/docs/reference/hardware.md:15-21`, commit `dfd74db`.
- Evidence: maker's specification. Confidence: high, read directly.
- Affects: topics/PACKAGE.md.

**2. The eight-cell advice has two conditions and no data.**
- Value: 8 cells, 33.6 V peak. It covers uses with sharp braking that also lack an always-attached battery able to charge. The guide's own bad example is 10 cells (42 V). Nine is not mentioned.
- Source: `vendor/moteus/docs/guides/electrical-setup.md:108`. The section says these measures do not replace testing.
- Evidence: maker's advice. Confidence: high for the wording, low for how well eight was chosen, because no reason is given.
- Affects: topics/REGEN.md, RECOMMENDATION.md.

**3. The maker counts a battery as protection only below about 75 to 80% charge.**
- Reason given: near full charge, most BMS boards sharply reduce the allowed charging current.
- Source: same guide, line 106.
- Evidence: maker's advice. Confidence: medium. The percentage is a rule of thumb.
- Affects: topics/REGEN.md:10.

**4. The main power parts on the x1 are rated well above 54 V.**
- MOSFETs FDMT80080DC: 80 V drain to source (onsemi datasheet, p. 1).
- Gate driver DRV8353: supply pin 80 V absolute maximum, 75 V recommended. Its drain-sense pin is 102 V (TI datasheet, absolute maximum table on PDF p. 10, then the recommended conditions table).
- Bulk ceramic capacitors: 36 parts marked 4.7 µF 100 V (`vendor/moteus/hw/x1/bulk_capacitance.kicad_sch`).
- So at 37.8 V the capacitors sit at 38% of rated voltage and the MOSFETs at 47%. At 33.6 V it is 34% and 42%.
- Meaning: cell count is not a capacitor-rating question here. What sets the maker's 54 V is not stated. **Do not read these ratings as permission to exceed 54 V.**
- Evidence: maker's specification and schematic reading. Confidence: high for the ratings, medium that shipped boards match the published files.
- Affects: topics/REGEN.md, last section, which says transistor ratings were not used.

**5. Eight cells leave 20 to 31% more room in the capacitors.**
- By hand, energy to reach 54 V is proportional to 54² − V². Eight cells: 2,916 − 1,129 = 1,787. Nine: 2,916 − 1,429 = 1,487. Ratio 1.20.
- Ceramic capacitors lose capacitance as voltage rises. With our estimates of 60% and 55% left, the ratio is (1,787 × 0.60) / (1,487 × 0.55) = 1.31.
- This matches topics/REGEN.md: 1,679 / 1,397 µs = 1.20 and 733 / 559 µs = 1.31.
- Evidence: estimate. Confidence: medium. The capacitance left is our guess.
- Affects: topics/REGEN.md.

**6. The voltage room, side by side.** Our simulation, from `studies/package/supply.json`, with 24 joints and the battery opening during limit braking at job speed:

| | 8 cells | 9 cells |
|---|---:|---:|
| Full battery | 33.6 V | 37.8 V |
| Peak, 1.0 Ω clamp working | 38.0 V | 42.3 V |
| Room below 54 V | 16.0 V | 11.7 V |
| Peak, clamp dead, diodes at 85 °C | 47.5 V | 52.9 V |
| Room below 54 V | **6.5 V** | **1.1 V** |
| Empty and sagging (2.9 V × 0.95 per cell) | 22.0 V | 24.8 V |

- Evidence: our simulation. Confidence: medium with the clamp, low with warm diodes. A 1.1 V margin is smaller than the model can prove.
- Affects: topics/PACKAGE.md.

**7. ODrive's S1 would also accept either count.**
- Value: 12 V minimum, 16 to 48 V typical, 50.5 V maximum. The page gives no cell-count advice.
- Source: [ODrive S1 datasheet](https://docs.odriverobotics.com/v/latest/hardware/s1-datasheet.html), read through a page-summary tool.
- Evidence: maker's specification. Confidence: medium.
- Affects: topics/GEARING.md.

### What the drives can do about a battery that refuses

**8. VESC can fade out braking as the battery fills. The moteus settings we read act differently.**
- VESC reduces returned current between two pack voltages. As shipped these are 1,000 V and 1,100 V, so the feature is effectively off (`vendor/bldc/motor/mcconf_default.h:71-75`, `mc_interface.c:2509-2518`).
- With a BMS on its bus, VESC can also fade returned current from 4.2 to 4.3 V on the highest cell. That option exists but the default mode of 3 leaves it off, because it needs bit 3 (`bms.c`, "VMAX (regen)"; `mcconf_default.h:648-673`).
- Temperature fading from 45 to 65 °C is on by default, if a BMS reports.
- moteus has a power limit and a voltage-triggered heater, both of which burn energy in the motor.
- Meaning: fading protects the battery by giving up braking. For a joint holding a limb, that trade must be covered by a mechanical brake.
- Evidence: code reading. Confidence: high for VESC. I did not search all of moteus for cell-level inputs.
- Affects: topics/REGEN.md.

**9. The moteus regeneration limit does not reduce braking current. It adds heating current.**
- The maker suggests setting it to bus voltage times the battery's allowed charge current (`docs/troubleshooting/overvoltage-fault-34.md`, "Choosing a value").
- The code leaves the braking current request alone and adds a second current that only makes heat (`fw/bldc_servo_control.h:1434-1494`; comment at `bldc_servo_structs.h:663-669`).
- **It is weak on our heavy motor.** That added current is capped at the drive's limit. At 60 A and 0.024 Ω it burns 1.5 × 60² × 0.024 = 130 W. One heavy joint returns about 647 W in our model.
- With both currents at 60 A, the total is √(60² + 60²) = 85 A, so drive and motor heat about double.
- Torque can still fall when the drive runs out of voltage, because the code serves the heating current first (`:1135-1148`), or when it hits its power limit (`:1107-1125`).
- Evidence: code reading plus estimate. Confidence: high for the code, medium for the watts (cold catalogue resistance).
- Affects: topics/PACKAGE.md:139.

### What the battery and its BMS do

**10. A TI example BMS stops charging at 4.30 V per cell, below our clamp when no current flows.**
- Example settings: overvoltage 4.30 V after 500 ms, charge overcurrent 8 A after 160 ms, charging blocked below 0 °C after 5 s and above 45 °C after 2 s.
- Source: TI BQ76952 datasheet SLUSE13B, Table 16-1, p. 68. The overvoltage delay can be set from 10 to 6,753 ms (section 7.26, p. 21).
- By hand: 4.30 × 9 = 38.7 V and 4.30 × 8 = 34.4 V. Our clamp turns on 3 V above full, at 40.8 V or 36.6 V. Those are supply voltages. Wires and cells lose part of them while current flows, so the cells see less (finding 11).
- **Eight cells do not help here.** The clamp sits the same 3 V above a full pack.
- Evidence: maker's example, not a rating of a pack we chose. Confidence: high for the example, medium that a bought pack is similar.
- Affects: topics/PACKAGE.md:26, topics/STOPBOARD.md:270.

**11. A short stop may be over before the overvoltage trip. The charge-current trip is more likely.**
- Assume 45 mΩ in total (topics/SHORT.md), a full pack, four cells in parallel and 15 mΩ per cell. Four in parallel is my assumption.
- Current into the pack just before the clamp acts: 3.0 V / 0.045 Ω = 67 A, or 17 A per cell.
- Cell voltage then: 4.20 + 17 × 0.015 = 4.45 V.
- The 4.30 V level is passed at 0.10 / 0.015 = 6.7 A per cell, 27 A for the pack, with the rail at 37.8 + 27 × 0.045 = 39.0 V. **That is 1.8 V before the clamp turns on.**
- One quick stop can end within 500 ms. Lowering a load or walking downhill can last longer. 8 A for 160 ms is easy to exceed.
- Evidence: estimate. Confidence: medium. It scales directly with pack resistance, which nobody has measured.
- Affects: topics/PACKAGE.md:26, topics/ROBOTPACK.md.

**12. User reports are thin.**
- One user logged 45.5 V on a 10-cell pack going downhill. That is the supply reading of the controller, not proof of the cell voltage. Another user worried that his BMS might trip near 42.5 V. Nobody in that thread reports a trip.
- In a second thread, one user blames BMS overvoltage cut-outs for three dead VESC drives.
- Sources: VESC forum [thread 3519](https://forum.vesc-project.com/node/3519), March to April 2022, and [thread 803](https://forum.vesc-project.com/node/803), post of October 2023. Read through a page-summary tool.
- Evidence: user reports, no logs checked. Confidence: low that they show a BMS trip while braking, low for the cause of the dead drives.
- Affects: topics/REGEN.md.

**13. TI warns about the same event from the BMS side.**
- With a full battery and both BMS switches off, a braking motor can raise the pack terminals. The BMS chip can be damaged above 85 V at its pins.
- Source: TI SLUAAN9, February 2023, section 3.2, p. 6.
- Meaning: a clamp at the robot also protects the pack's electronics. Without a clamp our model reaches 73 V.
- Evidence: maker's application note. Confidence: high.
- Affects: topics/REGEN.md.

**14. A blocked charge switch can still let the robot run, so the fault can stay hidden.**
- In a common layout the BMS has separate charge and discharge switches in series. With only the charge switch off, discharge current can still flow.
- The BQ76952 turns the charge switch back on during strong discharge, and off again when that current drops.
- So the robot stands and walks normally, and the rail loses its sink just as the current reverses into braking. How quickly the chip does this is not in the passage I read.
- Source: TI SLUSE13B, section 11.5.1, p. 45.
- Evidence: maker's description. Confidence: high for the chip, medium for the consequence, which is my reading.
- Affects: topics/FAULTTREE.md, topics/WATCHER.md.

### Cold, hot and full

**15. Typical power cells may not be charged below 0 °C, and one stops at 45 °C.**

| Cell | Charge temperature | Charge current | DC resistance |
|---|---|---|---|
| Molicel P42A | 0 to 45 °C | 4.2 A standard. Charge curve also shown at 8.4 A | 16 mΩ |
| Molicel P42B | 0 to 60 °C | 12.6 A maximum, with a 70 °C cut-off | 16 mΩ |
| Molicel P45B | 0 to 60 °C | 13.5 A maximum, with a 70 °C cut-off | 15 mΩ |

- Source: Molicel one-page product data sheets for each cell. The resistance is the "DC" row. Only the P42A sheet states 10 A for 1 s.
- Meaning: a robot stored in a cold car starts with a battery that must not take braking current at any charge level. "Stay below 80%" does not cover this.
- The sheets give no separate limit for pulses shorter than a second. I found none in my searches.
- Evidence: maker's specification. Confidence: high.
- Affects: topics/REGEN.md:10.

**16. Stopping at 75 to 80% charge puts nine cells near 35.4 to 35.8 V.**
- VESC's built-in lithium-ion curve gives about 3.93 V per cell at 75% and 3.97 V at 80%. By hand from its polynomial, which covers the 85% of capacity above 3.2 V.
- Nine cells: 35.4 to 35.8 V. Eight: 31.5 to 31.8 V.
- Source: `vendor/bldc/util/utils_math.c:610-622`, `motor/mc_interface.c:1584-1592`.
- Evidence: code reading plus estimate. Confidence: low to medium. The curve is generic and real cells differ.
- Affects: topics/REGEN.md:10.

**17. Even at 80% charge, the pack does not cover the worst braking bound.**
- Four P42B cells in parallel: 4 × 12.6 = 50 A. Rail: 35.6 + 50 × 0.045 = 37.9 V. Power: about 1.9 kW on nine cells.
- Eight cells: 50 A × 33.6 V = about 1.7 kW. **Nine cells absorb more**, for the same cells in parallel.
- Our bound is 1,352 W per branch. Four such branches are 5.4 kW. The clamp is still needed.
- Real motion is much milder in our own runs: [ENGINE](../../topics/ENGINE.md) shows about 10 A returned.
- Evidence: estimate. Confidence: medium. Four in parallel is assumed.
- Affects: topics/PACKAGE.md.

**18. A lower clamp only works with a lower charge limit.**
- Pack at 35.6 V and clamp at 38.5 V: 2.9 / 0.045 = 64 A, or 16 A per cell. Cell voltage: 3.95 + 16 × 0.015 = 4.19 V. The cells stay under 4.20 V, but 16 A is still above the 12.6 A maximum.
- **Do not combine a 38.5 V clamp with a full 37.8 V pack.** It switches off at 37.5 V. With 1.0 Ω and a 45 mΩ pack the voltage sags to 37.8 / 1.045 = 36.2 V, so it does switch off. Below about 8 mΩ the sag is under 0.3 V, so it stays on and burns about 1.4 kW.
- Evidence: estimate. Confidence: medium.
- Affects: topics/PACKAGE.md:26, topics/STOPBOARD.md:270.

**19. A bought clamp already avoids charging the battery.**
- ODrive's Regen Clamp blocks returned current with an ideal diode and sends it to a resistor. It starts when its output is 2.35 V above its input (typical, 2.50 V maximum) and stops at 0.75 V typical. It is rated 10 to 58 V.
- Nine full cells: 37.8 + 2.5 = 40.3 V, before wiring drops. Eight: 36.1 V.
- It measures against its input, so it follows the battery at any charge level. topics/REGEN.md already warns that an open battery wire removes that reference.
- An Analog Devices article on humanoid batteries describes the same choice: blocking reverse current makes the bus rise, so a brake chopper is added.
- Sources: [ODrive datasheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html), [Electronic Design](https://www.electronicdesign.com/55421003). Both read through a page-summary tool.
- Evidence: maker's specification, and vendor claim for the article. Confidence: medium.
- Affects: topics/REGEN.md, ARCHITECTURE.md.

## For and against nine cells

| For nine | Against nine |
|---|---|
| 12.5% more speed on an empty battery | 1.1 V of room instead of 6.5 V if the clamp dies and the diodes are warm |
| Our only count that passes the bad day at every friction reading (topics/PACKAGE.md) | That pass has about 1% to spare at 15:1, so it is not proof |
| For equal power, less current and 21% less wire heat than eight: (9/8)² = 1.27 | Above the maker's advice whenever the battery cannot charge |
| Absorbs about 12% more braking power for the same parallel cells | The r4.11 (44 V limit) has 1.7 V of room with the clamp, against 6.0 V on eight |

## Contradictions with our pages

| File and line | What it says | What the source says |
|---|---|---|
| topics/PACKAGE.md:139 | A regeneration limit takes braking torque away | The code leaves the braking request unchanged and adds heating current. Better reason to leave it off: it burns only about 130 W in a cold heavy motor at 60 A and doubles the heat. Torque falls only if voltage, power or heat limits are reached (finding 9) |
| topics/PACKAGE.md:26 | Clamp on at 40.8 V. No word on what the cells see | About 4.45 V a cell at most, by hand, with four strings. The charge-current trip comes first in a long stop (findings 10, 11) |
| topics/REGEN.md:10 | On nine cells, stop charging at 75 to 80% | Right but not enough. Charging is also blocked by cold, by heat in some cells, and by the BMS current limit. The same rule applies to eight cells (findings 3, 10, 15) |
| topics/REGEN.md, "What this does not show" | Drive transistor ratings were not used | Now read: 80 V MOSFETs on the x1 (finding 4) |

I found no conflict in the statement of the maker's eight-cell advice. Our pages quote its condition correctly.

## What remains unknown

- **Which pack.** No page names a cell, a number in parallel or a BMS. Findings 11, 17 and 18 all depend on them.
- **The voltage budget is tighter than four strings suggest.** See finding 1 of the [report](REPORT.md).
- **How a real BMS behaves at the instant current reverses.** I found no published measurement.
- **Why the maker chose eight cells**, and what sets the 54 V limit.
- **Safe charge pulses under a second**, cold or nearly full. A 2025 Journal of The Electrochemical Society paper on sub-zero charge pulses (DOI 10.1149/1945-7111/ae2839) looks relevant. I could not open it.
- **What other legged robots do.** The search quota ran out before I could compare their cell counts and charge limits.
- **BMS boards sold for 9 cells.** Search extracts for 10-cell boards mention 4.25 V trips and delays of 0.5 to 2 s. I could not open those sheets, so treat this as unverified.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card 1. Does our clamp act before the BMS does?**
- Why: decides between arrangements A and B.
- Method: extend the supply model with a pack that has a rest voltage, resistance and cells in parallel, plus a charge switch that opens by the finding 10 rules. Sweep rest voltage 35.4 to 37.8 V, clamp 38.5 to 40.8 V, resistance 20 to 90 mΩ, and eight or nine cells.
- Expected by hand: full nine-cell pack at 45 mΩ passes 4.30 V per cell at 39.0 V, before the clamp.
- Would change our minds: cells stay under 4.25 V in every run with the clamp at 40.8 V.
- Load: light. Priority: high.

**Card 2. The charge switch opens in the middle of a hard stop.**
- Why: a hidden blocked charge switch is the likely real case.
- Method: same model, but discharge still flows through one diode drop. Open the charge path at the start, middle and end of braking, with the clamp working and dead.
- Expected by hand: about the 42.3 V and 52.9 V of finding 6, because the battery is lost in both cases.
- Would change our minds: a peak above 54 V with the clamp working.
- Load: light. Priority: high.

**Card 3. What does the moteus regeneration limit really do on an M8325s?**
- Why: our settings page gives the wrong reason.
- Method: maker's code in the bench. Brake at 60 A at job speed with the limit off, 300 W and 0 W. Log torque, both currents, supply power and heat.
- Expected by hand: torque unchanged, supply power down by at most about 130 W cold, total current up to 85 A.
- Would change our minds: torque falls more than 5%, or supply power falls by more than 200 W.
- Load: light for one joint. Priority: medium.

**Card 4. A real pack and BMS while current reverses.**
- Why: nobody has published it, and the model's pack is a guess.
- Method: a two-way bench supply on a small fused pack, away from people and with no joint attached. Step from discharge to charge at several charge levels. Log cell voltages, pack voltage and switch state. The owner must review the fire plan first.
- Expected by hand: the charge path opens after its set delay once a cell passes its limit.
- Would change our minds: the BMS tolerates 27 A for a second at full charge.
- Load: hardware. Priority: medium, before any pack is chosen for the robot.

**Card 5. Ask before buying.**
- Why: four numbers decide most of this page.
- Method: read the chosen pack's full specification for the four lines listed under "What it would change".
- Expected: cut-off at 4.25 to 4.30 V per cell and a charge limit far below the discharge limit.
- Would change our minds: a pack that accepts 50 A or more at full charge and reports its state.
- Load: light, reading only. Priority: high.

## Sources

**Opened and read directly**
- moteus at `dfd74db`: electrical setup guide, overvoltage page, hardware table, `bldc_servo_control.h`, `bldc_servo_structs.h`, x1 schematic part fields.
- VESC `bldc`: `mcconf_default.h`, `mc_interface.c`, `bms.c`, `utils_math.c`.
- [TI BQ76952, SLUSE13B](https://www.ti.com/lit/ds/symlink/bq76952.pdf): pp. 21, 45, 68.
- [TI SLUAAN9](https://www.ti.com/lit/an/sluaan9/sluaan9.pdf): section 3.2, p. 6.
- TI DRV8353 datasheet: absolute maximum and recommended voltages.
- onsemi FDMT80080DC datasheet: p. 1.
- Molicel product data sheets: [P42A](https://www.rcscomponents.kiev.ua/datasheets/INR21700P42A-V4-80092.pdf) (distributor copy), [P42B](https://cdn.shopify.com/s/files/1/0908/0796/files/INR21700P42B-V1-80101.pdf) (seller copy), [P45B](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.2_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf).
- RoboteQ AN70614: general regeneration theory. Not used for any number.
- Our pages: PACKAGE, REGEN, and parts of SHORT, ENGINE, ROBOTPACK, ARCHITECTURE and STOPBOARD. Data: `studies/package/supply.json`.

**Read only through a page-summary tool**
- ODrive S1 and Regen Clamp datasheets, VESC forum threads 803 and 3519, Electronic Design article 55421003.
- [ODrive forum 12827](https://discourse.odriverobotics.com/t/odrive-s1-regen-capabilities-charge-battery/12827): returned current goes to the battery up to a set limit, the rest to the resistor. Not used above.
- Patent US10279482, a legged robot: its regeneration is hydraulic, so it does not apply.

**Could not open**
- TI forum thread 1321926, about charge switches damaged while braking. Timed out. Search extracts mention 95 V and 135 V at the pack terminals: unverified.
- The sub-zero charge-pulse paper, at its publisher and at the Warwick repository.
- Freefly ARC200 warnings page.
- 10-cell BMS sheets from Ayaa and Litech.
- A seller's page describing how P42A charge current changes with temperature.
