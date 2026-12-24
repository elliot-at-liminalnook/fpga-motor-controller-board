# Reset is on debug pin 2 in every moteus revision we could read, but the spare-pin wires depend on the board

**The reset lead is on firmer ground than our pages say.** Pin 2 of the debug connector is the reset net in all four published n1 revisions, four r4 revisions, all three c1 revisions, and the only x1 and r5. The maker's own written pin list from April 2024 also says pin 2 is reset ("NRST"). The later drawing that calls it ground on n1 and r4 is therefore very likely a drawing mistake. Keep the meter check: a sold board has still not been measured.

**The two spare-pin wires (health and stop) are less uniform than our pages say:**

1. **On c1, the AUX1 connector is not fitted.** It is four small bare holes. Our "same pins on all three boards" is true of the processor, but a c1 needs soldering.
2. **On n1 r1.2, neither a broken stop wire nor a stop command would end the pulses while running.** The start test should refuse the board. About 4 kΩ on the board joins the stop pin to the health pin. The r1.3 board added diodes that remove this path. By hand calculation, our patch would not see the break.
3. **On x1, both wires plug in, and we found no such path.**

**The x1, our current choice, has one published revision (r1, June 2024).** We found no hardware change and no published hardware errata for it. That means "none published", not "none exist".

Nothing here was measured. Board facts come from reading the maker's design files at commit `dfd74db` (2026-12-04). "Reset net" means the wire that restarts the processor when pulled low.

## What it would change in our design

| Change | Why | Finding |
|---|---|---|
| Say "very likely a drawing error" about pin 2, and keep the meter check | The maker's older text agrees with the board files | 1, 2 |
| Name the revision when buying: x1 r1, n1 **r1.3**, c1 **r1.2**, r4.11 | n1 r1.2 and r4.8 have known weaknesses | 5, 6, 9 |
| Read the silkscreen (the printing on the board) of c1 and x1 | Firmware always reports revision 0 for them | 8 |
| Reject an n1 r1.2 for the health and stop wires, or use AUX2 pins A and D | The 4 kΩ path | 5 |
| Budget soldering on c1, or use AUX2 pins A and D, which have a connector | AUX1 is unfitted | 4 |
| Treat a shorted 5 V sensor lead as a stop of the whole drive on n1, c1, x1 and r5 | The processor supply is made from that 5 V | 7 |
| Do not use r5 on the 9-cell pack | 34 V limit against 37.8 V | 11 |

**None of this favours a custom drive.** Every problem found is avoided by choosing a revision or a connector. The strongest point against bought boards is finding 8: a silent change on a c1 or x1 could not be seen from software.

## What changed between revisions

| Board | Revision, date in the maker's repository | What changed |
|---|---|---|
| r4.8 | 2021-08-02 | Gate driver moved from DRV8323 to DRV8353. 3.3 V regulator changed |
| r4.9 | 2021-11-09 | Second CAN chip footprint, wider gate traces, larger ground plane, bridge capacitors |
| r4.10 | 2021-12-13 | Gate resistors (0 Ω), gate pull-down and clamp diodes, corrected version pins |
| r4.11 | 2022-02-04 | Snubbers removed, gate resistors 7.5 Ω, CAN part numbers fixed |
| r4.11 variant | 2022-11-04 | Same board with the other CAN chip fitted (TCAN334 for TCAN337) |
| n1 r1.1 | 2022-11-27 | Rerouted, processor pins reassigned, RS-422 connector added, supply clamp part changed |
| n1 r1.2 | 2023-01-09 | Labels, pads and spacing |
| n1 r1.3 | 2023-03-13 | New 3.3 V regulator at a fixed switching rate, better converter reference, **diodes in the I2C pull-ups**, extra AUX2 header, gate-supply capacitor changed |
| c1 r1.0 | 2023-09-19 | First version. The maker lists its faults (finding 10) |
| c1 r1.1 | 2023-12-05 | 3.3 V regulator enable fixed and package enlarged, gate resistors removed, supply clamp one step lower (limit 54 to 51 V) |
| c1 r1.2 | 2024-02-01 | Spacing and trace moves. Schematic files differ from r1.1 only in the revision text lines |
| x1 r1 | 2024-06-18 | First and only published version |
| r5 | 2026-10-29 | New NEMA17-size board based on c1, with r4-style transistors and current sensing |

Sources: the maker's commit messages (S2 to S8) and our reading of the files. The commit messages for r4.9 and n1 r1.1 and r1.2 were read as summaries.

## Findings

**1. Debug pin 2 is reset in every design file we could read.**
- Value: connector pins 2 = reset, 3 = data, 4 = ground, 5 = clock, 6 = 3.3 V, 1 = not connected. The reset net has three pads only: connector pin 2, a 0.1 µF capacitor and processor pin 7.
- Checked: reset net on r4.3, r4.5, r4.8, r4.11; n1 r1, r1.1, r1.2, r1.3; c1 r1.0, r1.1, r1.2; x1 r1; r5. All six pins on r4.11, n1 r1.3, c1 r1.2, x1 and r5. The debug connector is marked as fitted on r4.11, n1 r1.2 and n1 r1.3, and is not marked unfitted on c1 r1.2 or x1.
- Source: `hw/controller/r4.*/controller.brd`, `hw/n1/r1*/moteus_n1.brd`, `hw/c1/r1.*/moteus_c1.kicad_pcb`, `hw/x1/r1/moteus_x1.kicad_pcb`, `hw/r5/moteus_r5.kicad_pcb` (S1).
- Type: code reading. Confidence: high for the files, medium for sold boards, because nobody has metered one here.
- Not checked: r4.9 and r4.10, which have no folder of their own.
- Affects: VETO.md, topics/RESETSTOP.md.

**2. The maker's written pin list also says pin 2 is reset.**
- Value: heading "JST ZH-6 SWD": 1 NC, 2 NRST, 3 SWDIO, 4 GND, 5 SWCLK, 6 3.3V. It names no board, so it reads as common to all.
- Source: [reference.md at tag 0.1-20240430](https://raw.githubusercontent.com/mjbots/moteus/0.1-20240430/docs/reference.md), Electrical / Pinout.
- The drawings with "GND" in that place arrived with a documentation rewrite [dated 2025-10-29](https://github.com/mjbots/moteus/commit/42d1708). The c1, x1 and r5 drawings say NRST. The n1 and r4 drawings show two GND labels on this connector and no NRST. One sits where pin 4 belongs, between the clock and data labels, which is right. The other follows the data label, where pin 2 belongs.
- Type: maker's specification. Confidence: high that the text says this. High that the drawing is the odd one out.
- Affects: VETO.md, MEASURE.md, topics/MINCUSTOM.md, topics/STOPBOARD.md, topics/SCHEDULE.md.

**3. The reset input matches our stop-board numbers.**
- Value: internal pull-up 25 / 40 / 55 kΩ (min / typical / max). Low is below 0.3 × supply, so 0.99 V at 3.3 V. Pulses up to 70 ns are filtered. Pulses of 350 ns or more are not.
- By hand: a 100 Ω pull-down against 25 kΩ leaves 3.3 × 100 ÷ 25,100 = 0.013 V, far below 0.99 V.
- The pin also works as an output. In the delivery setting the processor pulls it low for at least 20 µs when it resets itself. A stop board may therefore see a short dip that it did not cause.
- Source: ST DS12288 Rev 6, Table 58, p. 133; RM0440 Rev 9, p. 270 to 271.
- Type: maker's specification. Confidence: high. We did not read the option setting on a sold board.
- Affects: topics/STOPBOARD.md, topics/RESETSTOP.md.

**4. On c1 the AUX1 connector is an unfitted footprint.**
- Value: four holes at 1.27 mm spacing: 3.3 V, pin D, pin E, ground. The part is marked not fitted. On n1 and x1, AUX1 is a fitted 8-pin JST GH connector: 5 V, 3.3 V, A, B, C, D, E, ground.
- r5 is like c1. The c1's fitted 7-pin AUX2 carries A to D.
- Source: `hw/c1/r1.2/aux1.kicad_sch` (AUX1, `POPULATE` 0), `hw/n1/r1.3/moteus_n1.sch`, `hw/x1/r1/aux1.kicad_sch`, and the c1 pinout drawing, which labels AUX1 only as 0.05 inch.
- Consequence: an output sensor that uses SPI with its own select line needs all four AUX2 pins. A c1 with such a sensor and both wires needs soldering.
- Type: code reading. Confidence: high for the files.
- Affects: topics/FAULTWIRE.md, topics/STOPBOARD.md.

**5. On n1 r1.2 the stop pin and health pin are joined through two 2 kΩ resistors.**
- Value: R33 (pin E) and R34 (pin D) meet at one net that the firmware leaves floating when I2C is off. That is 4 kΩ from D to E. On r1.3, diodes D13 and D14 sit in that path. x1 has the same diode arrangement (D9, D10). c1 has no such resistors on AUX1.
- The maker's r1.3 commit message gives the same reason: the pull-ups no longer form a permanent resistive path.
- By hand, stop wire broken, health pin low, internal pull-up 25 to 55 kΩ: pin D sits at 3.3 × 4 ÷ 29 = 0.46 V to 3.3 × 4 ÷ 59 = 0.22 V. Both are below 0.99 V, so the firmware reads "run".
- Our patch needs **two high readings in a row**. The health pin changes level every control step, so pin D follows it: high, low, high, low. Two highs never come. The break stays hidden.
- With the wire intact there is no problem: 3.3 × 100 ÷ 4,100 = 0.08 V, still "run". That assumes about 100 Ω in the wire.
- Source: `hw/n1/r1.2/moteus_n1.brd`, `hw/n1/r1.3/moteus_n1.brd`, `hw/x1/r1/moteus_x1.kicad_pcb`; `fw/aux_port.h:838-845`; our `studies/faultwire/patches/0003-stop-input.patch`; [n1 r1.3 commit](https://github.com/mjbots/moteus/commit/f206f62).
- Type: code reading plus hand estimate. Confidence: high for the path, medium for the behaviour, which nobody has run.
- How many r1.2 boards were sold is unknown. The [n1 beta notice](https://hackaday.io/project/179234/log/216699-moteus-n1-beta) carries the same date as the r1.3 commit, so beta boards were possibly r1.2. That is our inference.
- Affects: topics/FAULTWIRE.md.

**6. r4.8 has a gate-drive weakness that the maker's firmware works around.**
- Value: the firmware caps gate current on this revision at 50 mA on and 100 mA off (high side). A comment says stronger settings can damage it, and that r4.10 improved the layout and added a gate resistor.
- Source: `fw/drv8323.cc:274-290`; [r4.10 commit](https://github.com/mjbots/moteus/commit/1d0e055), [r4.11 commit](https://github.com/mjbots/moteus/commit/0d4217b).
- The maker's [r4.11 article](https://blog-575.pages.dev/2022/05/11/moteus-r4-11) reports 95% against 92% efficiency for r4.8 at 36 V and 15 kHz.
- Type: maker's specification and maker's measurement. Confidence: high.
- Affects: buying rules. Avoid second-hand r4.8 boards.

**7. The processor supply is a chain on four of the five boards.**

| Board | How the 3.3 V is made | AUX current allowed, 3.3 V / 5 V |
|---|---|---|
| r4.11 | Straight from the battery input (MAX15062A) | 100 mA / none |
| n1 r1.2 | Battery to 5 V (MAX15062B), then XC9265 | see r1.3 |
| n1 r1.3 | Battery to 5 V (MAX15062B), then ADP5301 | 100 / 200 mA |
| c1 r1.2, r5 | Battery to 5 V (MAX15062B), then a linear TLV70233 | 50 / 100 mA |
| x1 r1 | Battery to 12 V (MAX17760), then 5 V, then 3.3 V (two TPS629203) | 100 / 200 mA, plus 150 mA at 12 V |

- Consequence: on n1, c1, x1 and r5, a short on the 5 V AUX pin also takes down the processor. The six transistors should then turn off, as with a reset, and the drive forgets its turn count.
- On x1, a shorted 12 V fan lead does the same.
- Pin 6 of the debug connector is this same 3.3 V. A stop board that senses it sees all these failures.
- Source: the power sheets in S1; `docs/reference/hardware.md`, Electrical Limits; TI TPS629203 datasheet, Table 6-1, p. 3, for the regulator pins.
- Type: code reading and maker's specification. Confidence: high for the chain. Medium for "turns off", which rests on our reset study.
- Affects: topics/STOPBOARD.md, topics/RESETSTOP.md.

**8. Software cannot tell one c1 or x1 revision from another.**
- Value: the firmware sets the revision to 0 for every c1, x1 and r5. It separates n1 r1.2 (0) from r1.3 (1). On the r4 family, r4.5b to r4.8 share code 7, and r4.10 and r4.11 share code 8.
- Source: `fw/moteus_hw.cc:26-53` and `:243-262`.
- Type: code reading. Confidence: high.
- Affects: receiving inspection. Photograph the silkscreen of every board.

**9. The n1 gate-drive error was in firmware, not in a board revision.**
- Value: from the introduction of the c1 until firmware 1.1.2, n1 firmware used stronger gate settings than the board was qualified for. The maker warns of failures with poor phase-wire solder or above 36 V.
- Source: `CHANGELOG.md`, firmware 1.1.2 (2026-08-04); `lib/python/moteus/moteus_tool.py:172-186`.
- An r1.3 board is **not** protected by its revision. Check the firmware as well.
- Type: maker's specification. Confidence: high. EVIDENCE-DRIVES.md already covers it.

**10. The maker publishes an errata list for c1 r1.0 only.**
- Value: the 3.3 V regulator's enable pin was undriven, the CAN resistor pad was too close to the power connector, a capacitor blocked the AUX holes, one gate trace was too thin, and the version divider floated.
- r1.1 fixes these. The limit dropped to 51 V because the supply clamp went from SMBJ51D to SMBJ48D.
- Source: `hw/c1/DESIGN.md`; [r1.1 commit](https://github.com/mjbots/moteus/commit/a68ce26).
- Type: maker's specification. Confidence: high.
- We looked for the same list for n1, x1 and r4: every `hw/*/DESIGN.md`, `CHANGELOG.md`, and issue searches for "pinout" and "hardware revision", both with no results. We found none.

**11. Two protection differences matter to our wiring.**
- **CAN chip.** n1, c1, x1 and r5 use the TCAN1057A, rated ±58 V on the bus pins. r4.11 uses the TCAN337G, rated ±14 V. A 37.8 V battery wire touching the CAN lead is outside the r4.11 rating and inside the others.
- **Supply clamp.** n1 and x1 have an SMBJ51D across the battery input, c1 an SMBJ48D, r5 an SMBJ33D. **r4.11 has none.** Its battery net holds only transistors, capacitors, the driver, the regulator and a sensing resistor.
- **r5 voltage.** The hardware table gives 34 V maximum. Our 9-cell pack is 37.8 V when full.
- Source: S1; [TCAN1057A-Q1](https://www.ti.com/lit/ds/symlink/tcan1057a-q1.pdf), absolute maximum table; [TCAN337G](https://www.ti.com/lit/ds/symlink/tcan337g.pdf), section 5.1.
- Type: code reading and maker's specification. Confidence: high. The SMBJ51D starts to conduct at 57.6 to 61.8 V and reaches 81.2 V at 7.4 A ([Vishay 87606](https://www.vishay.com/docs/87606/smbj5cdthrusmbj120cd.pdf), p. 2).
- Affects: topics/RESETSTOP.md, topics/FAULTTREE.md.

**12. The spare pins fall the safe way while the processor is in reset.**
- Value: during and after reset, pin D (PA15) is pulled up, which our design reads as "stop". Pin E (PB3) floats, so the 1 kΩ on our stop board holds it low and the pulses end.
- We looked for a conflict with the RS-422 chip, which shares both wires on n1 and x1. Its receiver output goes to high impedance when its enable pin is high **or open**, and its driver when its enable is low or open. So it should not fight the stop wire during reset.
- Source: RM0440 Rev 9, section 9.3.1; [SN65HVD35](https://www.ti.com/lit/ds/symlink/sn65hvd35.pdf), Tables 8-1 and 8-2; `hw/x1/r1/rs422.kicad_sch`.
- Exception: for about 10 µs at each start, the n1 and x1 firmware pulls those enable pins both ways to identify the board (`fw/moteus_hw.cc:105-121`). The motor is off then.
- Type: maker's specification. Confidence: high for the tables, medium for the whole behaviour.
- Affects: topics/FAULTWIRE.md. This supports the current design.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| topics/MINCUSTOM.md:41 | Treat n1 and r4 pin 2 as unconfirmed | The maker's 2024 text and every board file agree on reset. Only a meter reading is missing |
| VETO.md:77, topics/RESETSTOP.md:130, topics/STOPBOARD.md:77, topics/SCHEDULE.md:120, ARCHITECTURE.md:127 | The drawing says ground, the files say reset | True but incomplete. Add the maker's written list as a third source |
| topics/FAULTWIRE.md:39 | "Same pins on all three boards" | Same processor pins. On c1 the AUX1 connector is not fitted |
| topics/FAULTWIRE.md:39 | Traces followed on n1 r1.3 only, revision not required | On n1 r1.2 a broken stop wire can stay hidden |
| topics/STOPBOARD.md:68-69 | Health and stop wires go to AUX1 | Needs soldering on c1. Plug-in on n1 and x1 |
| topics/RESETSTOP.md, rule 2 table | Supply can pass 200 V until the transistors break down | A text search of its motor model found no clamp. n1, c1 and x1 carry one, so the real peak should be lower while it survives. topics/REGEN.md:35 already counts it. The rule itself stands |

## What remains unknown

- **Whether a sold n1 or r4 matches the files at pin 2.** Nobody has published a meter reading that we found.
- **Which revision the shop ships today.** The shop refused our requests.
- **How many n1 r1.2 boards were sold.**
- **Whether the maker changes parts without a new revision.** The r4.11 CAN variant shows it has happened once.
- **x1 field faults tied to hardware.** We found no list. Another page in this library covers issue reports.
- **r4.9 and r4.10 wiring.** The repository has no folders for them.
- **The delivered option setting of the reset pin.** The maker's setup script (`fw/program_option_bytes.sh`) writes only the boot bit, so the reset setting should stay at its default.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card A. Is pin 2 reset on the board we receive?**
- Why: the whole reset stop depends on it.
- Method: board unpowered, no battery, no motor. Measure resistance from debug pin 2 to pin 4, then pin 2 to pin 6. Photograph the silkscreen.
- Expected by hand: pin 2 to pin 4 is not a short. The 0.1 µF capacitor makes the reading drift upward at first.
- Would change our minds: under about 10 Ω from pin 2 to pin 4.
- Load: hardware. Priority: 1.

**Card B. Does the n1 r1.2 path hide a broken stop wire?**
- Why: a hidden failure in a safety wire.
- Method: in the existing emulator setup, join PA15 and PB3 with 4 kΩ and open the stop wire while the drive runs.
- Expected by hand: no fault 66 on r1.2. Fault 66 within 0.10 ms on r1.3, as in our earlier n1 result.
- Would change our minds: fault 66 appears on r1.2 too.
- Load: light if the emulator can model a resistor between pins, otherwise hardware. Priority: 2, or drop it if we buy only r1.3.

**Card C. Can the stop input catch the break on any revision?**
- Why: a software fix would remove the revision rule.
- Method: change the patch to stop when the pin is high in any two of four steps, then rerun the noise and false-stop tests.
- Expected by hand: on r1.2 the pin reads high in two of every four steps, so it stops within four steps. That is 0.2 ms at 50 µs a step.
- Would change our minds: more false stops than the present rule.
- Load: light. Priority: 3.

**Card D. What does a shorted 5 V AUX lead do?**
- Why: finding 7 predicts a full drive reset and a lost turn count.
- Method: bench supply with a current limit, small free motor, no gearbox. Short the 5 V AUX pin through a switch. Record debug pin 6, pin 2 and one phase current.
- Expected by hand: 3.3 V falls, the phase current ends, and the drive restarts in its stopped state.
- Would change our minds: the motor keeps being driven.
- Load: hardware. Priority: 3.

## Sources

**Opened**

| Mark | Source | What we read |
|---|---|---|
| S1 | moteus repository at `dfd74db`, `hw/` | Board files of r4.3, r4.5, r4.8, r4.11, n1 r1 to r1.3, c1 r1.0 to r1.2, x1 r1 and r5: reset, debug, AUX, RS-422 and supply nets, part numbers, fitted marks |
| S2 | [List of hardware commits](https://api.github.com/repos/mjbots/moteus/commits?path=hw&per_page=100) | Dates and message summaries. Truncated before August 2021 |
| S3 | [n1 r1.3 commit](https://github.com/mjbots/moteus/commit/f206f62) | Full change list |
| S4 | [c1 r1.1 commit](https://github.com/mjbots/moteus/commit/a68ce26) | Full change list |
| S5 | [x1 commit](https://github.com/mjbots/moteus/commit/777b133) | Differences from n1 |
| S6 | [r4.10](https://github.com/mjbots/moteus/commit/1d0e055) and [r4.11](https://github.com/mjbots/moteus/commit/0d4217b) commits | Full change lists |
| S7 | [r5 commit](https://github.com/mjbots/moteus/commit/832b5a4) | Origin and main parts |
| S8 | [Documentation commits](https://api.github.com/repos/mjbots/moteus/commits?path=docs/reference&per_page=60) and [the n1 drawing's history](https://api.github.com/repos/mjbots/moteus/commits?path=docs/reference/n1&per_page=30) | One commit touches the n1 drawing. None mentions the debug pins |
| S9 | [Reference text of 2024-04-30](https://raw.githubusercontent.com/mjbots/moteus/0.1-20240430/docs/reference.md) | Connector pin lists and AUX supply limits |
| S10 | `fw/moteus_hw.cc`, `fw/moteus_controller.cc`, `fw/aux_port.h`, `fw/drv8323.cc`, `CHANGELOG.md`, `hw/*/DESIGN.md`, `docs/reference/` in S1 | Revision detection, pin tables, errata, limits, label text of the five pinout drawings |
| S11 | ST DS12288 Rev 6 and RM0440 Rev 9 | Reset pin table, pin notes, pin states after reset |
| S12 | TI datasheets: SN65HVD35, TPS629203, TCAN1057A-Q1, TCAN337G | Function tables, pin table, bus voltage limits |
| S13 | [r4.11 article](https://blog-575.pages.dev/2022/05/11/moteus-r4-11), a mirror of the maker's blog | Changes and efficiency table |
| S14 | [n1 beta notice, 2023-03-13](https://hackaday.io/project/179234/log/216699-moteus-n1-beta) | Ratings and CAN limits. It does not name the revision |
| S15 | Our stop-input and health-wire patches in `studies/faultwire/patches/` | The two-readings rule and the per-step pulse |

Web pages and commits were read through a summarising tool, so we give their content in our own words.

**Could not open**

- The mjbots shop page for the x1: too many requests, tried twice. The n1, c1 and r4.11 pages were blocked by the same limit.
- The maker's own blog address: connection timed out. We used the mirror for one article.
- The x1 folder's own commit list: refused. The full hardware list covers it.
- The Vishay supply-clamp datasheet, at first. It was read later, see finding 11.
- Further web searches: the shared search budget ran out.
