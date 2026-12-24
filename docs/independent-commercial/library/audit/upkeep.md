# Citation audit: upkeep

*2026-12-23, finished 19:32. Checks [REPORT](../upkeep/REPORT.md) and [SOURCES](../upkeep/SOURCES.md) as saved at 18:49 and 18:01. Reading and hand sums only. The detail files (trends, service, updates) were used to trace numbers, but not audited themselves.*

**The main advice is correctly cited.** Every line of code and every maker's page behind the findings says what the report claims. The four errors are one wrong item number and three numbers without their source. None changes a design decision.

## Score

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 65 | 60 | 4 | 1 |

"Wrong" includes a wrong item number and a missing source. "Could not open" is one sheet that opens, but whose cited section I could not find in its text.

**How each source was opened**

- **Text** = I read the file or the PDF text directly.
- **Tool** = a web tool answered questions about the page. It can miss a sentence, so confidence is medium.

**Other checks**

- No used source that we hold as a file is marked confidential. The MA600 Rev. 1.0 footer says "Proprietary Information"; the brief allows that for sheets the maker posts publicly.
- No private names, addresses or home paths in the two pages. No quote is over the limit.
- Every external link in the two pages was opened. All work. The mayr and DGUV links deliver files identical, byte for byte, to our local copies.

## Replacement wording

**W1. The 1.3 times load is in item 2.3, not 2.2.** `REPORT.md`, finding 5, "Source", and `SOURCES.md`, DGUV row.
- *Problem:* item 2.2 gives only the interval, 8 hours or a shift. The factor stands in item 2.3.
- *Replace in REPORT:* "DGUV FBHM-005, item 2.2" with "DGUV FBHM-005, item 2.2 (8 hours or a shift) and item 2.3 (1.3 times the load)".
- *Replace in SOURCES, second column:* "item 2.2" with "items 2.2 and 2.3".

**W2. The 5.7 s and 11.3 s have no source for their inputs.** `REPORT.md`, finding 1, "Source".
- *Problem:* they rest on our program size and on the maker's published message rate. Neither is named in REPORT or SOURCES. The sum itself is right.
- *Replace "Value" sentence 2 with:* "By hand, writing takes at least 5.7 s, or 11.3 s with read-back: 290,480 bytes in blocks of 32 make 9,078 writes and as many reads, at 1,600 exchanges a second."
- *Add to "Source":* "Size: `studies/patchreview/results/build.json`. Rate: maker's published figure for one drive, `topics/TELEMETRY.md:46`."

**W3. "One 45-joint humanoid has about 246 tickets" cannot be checked from the link given.** `REPORT.md`, finding 8, and `SOURCES.md`, tracker row.
- *Problem:* the link shows all robots, 2,359 tickets today. The robot is not named, and the 45 joints have no source. The numbers are right: I got 245 and 36.
- *Replace the link in REPORT with:* "[tracker, search "ergoCub 1.1 S/N:001"](https://github.com/robotology/icub-tech-support/issues?q=is%3Aissue+%22ergoCub+1.1+S%2FN%3A001%22); [joint count](https://mesh-iit.github.io/ergocub-software/quickstart_guide/)".
- *Replace in SOURCES, second column:* "search counts" with "search "ergoCub 1.1 S/N:001": 245 to 246 tickets, 36 with "neck" in the title. Joint count from the robot's quick-start guide".

**W4. "About 35 mrad of estimated play" is a user report, and has no source.** `REPORT.md`, finding 6, and experiment card D.
- *Problem:* 35 mrad is 2.0°, from one person's forum post about new kit gears with two 5:1 stages. Ours is 15:1. Our own model uses 10 mrad, with a range of 2 to 30.
- *Replace in finding 6:* "against about 35 mrad of estimated play" with "against about 35 mrad of play that one user reports for a similar new kit gear ([gear report](../gears/REPORT.md), finding 3; low to medium confidence). Our model uses 10 mrad".
- *Replace in card D:* "35 mrad play, 2.5 mrad twist" with "10 to 35 mrad play, 2.5 mrad twist (4 N·m ÷ 1,614 N·m/rad, our estimate)".

## Better wording, not counted as wrong

- **U1. Release 1.2.1 can now be cited directly.** I opened its `bldc_servo_structs.h` at the tag: no `default_jerk_limit`. The pin has it (`fw/bldc_servo_structs.h:626`, `:750`). *Replace in the contradictions table:* "(change log only)" with "(settings list compared at tag 1.2.1 and at the pin)". *In SOURCES:* drop "The 1.2.1 source was not opened" and the line under "Not opened".
- **U2. The 2019 notice.** It speaks of loosening elbow joints and of checking and tightening all joints yearly. *Replace* "asks for yearly screw checks" *with* "asks for a yearly check and tightening of all joints".
- **U3. Table in finding 4.** With one copper factor (0.0039 per °C) the 120 °C row is 1.64 A, not 1.63 A. With 0.00393 the 60 °C row is 1.96 A, not 1.97 A. The voltages do not change. State the factor used.
- **U4. 9.5 Ω.** It is 24² ÷ 60.6 W from p. 15. The sheet gives no temperature for that power. The report rightly says "taking"; add "the sheet does not say at what temperature".
- **U5. I-RIM 2022.** The paper says cold friction "can be" 70% higher than the final value. "Up to" is fair. The joint is joint 3 of a factory arm, measured after 8 h of rest at about 20 °C.
- **U6. Harmonic Drive 1019644** is not in our local folder. The maker's link opens. *Replace in SOURCES:* "(local)" with "(local, except 1019644: maker's site)".

## Every citation: used in the report

| # | Citation | Claim checked | Verdict | Opened | Note |
|---:|---|---|---|---|---|
| 1 | `moteus_tool.py` `do_flash` | Reads all settings, then starts the bootloader, then writes | Right | Text | Lines 1364 to 1383. Skipped with `--no-restore-config` |
| 2 | Same, `write_flash` | Writes all blocks, then reads all back | Right | Text | Blocks of 32 bytes, line 53 |
| 3 | None given | 5.7 s and 11.3 s | **Wrong** | Text | W2 |
| 4 | `fw/bootloader.h` | Working firmware starts the bootloader | Right | Text | |
| 5 | `fw/can_bootloader.cc` | A page is erased at the first write to it | Right | Text | `MaybeEraseSector` |
| 6 | `fw/stm32g474.ld` | Start table first, program after the bootloader | Right | Text | Comment and `.isr_vector` |
| 7 | `multiplex.py:39-41` | Tool uses other message types, 0x40 to 0x42 | Right | Text | |
| 8 | `Runner` | Without `--target`, acts on every drive found | Right | Text | Lines 2767 to 2795 |
| 9 | `write_config_stream` | Refused settings raise no error | Right | Text | Lines 1316 to 1325 |
| 10 | `fw/moteus_hw.h`, `RELEASING.md` | The version number is not the release | Right | Text | Lines 107, 214; "Firmware ABI version vs release version" |
| 11 | `CHANGELOG.md` | The pin's `servo` group differs from 1.2.1 | Right | Text, Tool | U1 |
| 12 | mjlib `persistent_config.cc` | A group with another layout is skipped silently | Right | Text | Lines 381 to 387 |
| 13 | mjlib `micro_server.cc` | Unknown register: error entry, rest goes on | Right | Text | Lines 673 to 677 |
| 14 | `electrical-setup.md:54` | 1,000 insertions | Right | Text | Only "genuine" plugs |
| 15 | `aux1.kicad_sch:4551` | The x1 has an MA600 | Right | Text | |
| 16 | `moteus_controller.cc:512-517` | Family 3 uses the MA600 | Right | Text | `moteus_hw.h:29`: family 3 is the x1 |
| 17 | `stopboard.c` `hear` | Any message to a drive counts as a question | Right | Text | |
| 18 | `stopboard.c` `regs` | The tool's answers count as silence | Right | Text | Type 0x41 fails the check |
| 19 | `stopboard.c` `watch` | About five milliseconds, after 150 ms | Right | Text | The fifth missed one gives the reset request |
| 20 | Same | Bus quiet for over 100 ms, then the same after a pause | Right | Text | The first reason stays "host", so the exception for silence does not apply |
| 21 | `decide.h` | "Ready" ends in a reset, at 10 s at the latest | Right | Text | `T_READY`, 20,000 steps of 0.5 ms |
| 22 | `board_g474.c:75` | No filters, the board hears all traffic | Right | Text | |
| 23 | `stopboard.c`, `out->say` | The answer holds no angle | Right | Text | Line 218 |
| 24 | `wire.elf` | Maker's hash, flag "unchanged" | Right | Text | Search repeated: hash found, flag 0 |
| 25 | `all.elf` | Maker's hash | Right | Text | Flag 1 |
| 26 | `faultwire/build.py` | Relinks finished stock parts, with the hash | Right | Text | Links `libgit_info.a` |
| 27 | B.8981.EN p. 15 | 24 V, 60.6 W, so 9.5 Ω | Right | Text | U4 |
| 28 | B.8981.EN p. 26 | At most 90 % on a brake at its hottest | Right | Text | Table: U3 |
| 29 | B.8981.EN p. 18 | Opening time doubles at the largest gap | Right | Text | |
| 30 | B.8981.EN p. 25 | Rubbing in may be needed | Right | Text | Also after long storage or standstill |
| 31 | mayr static test p. 1 | Load times 1.0 to 1.3 | Right | Text | |
| 32 | mayr static test p. 2 | Rub in after a failed test | Right | Text | He adds "if necessary" |
| 33 | B.8.1.EN p. 19 | Regular rubbing in, holding use | Right | Text | Another brake, as stated |
| 34 | Kendrion BA 14.0168 p. 59 | The same | Right | Text | "Reactivated regularly" |
| 35 | DGUV FBHM-005, 2.2 | 8 hours or a shift | Right | Text | For vertical machine axes |
| 36 | DGUV FBHM-005, 2.2 | 1.3 times the load | **Wrong** | Text | W1. Sum: 1.3 × 17.3 ÷ 15 = 1.5 N·m, right, without gear losses |
| 37 | ABB CRB 15000 p. 142 | Every 8 to 48 hours | Right | Tool | |
| 38 | arXiv 2202.12395, 4.5 | 250 ± 30 µrad/h, 57 h, friction without a trend | Right | Text | Per actuator. It measured damping; efficiency dipped 3.5 % and came back |
| 39 | Machines 13, 918; 4.1, 5.1 | Play uneven, stiffness fell in every test | Right | Tool | Five gears, overloaded, failing in hours |
| 40 | I-RIM 2022 p. 2 | Up to 70 % more friction cold | Right | Text | U5 |
| 41 | iCub tracker | About 246 tickets, 36 on the neck | Right | Tool | 245 and 36 |
| 42 | Same link | 45 joints, and which robot | **Wrong** | Tool | W3. The robot's guide does say 45 |
| 43 | UR notice, 24 Sept 2019 | Elbow joints, yearly check | Right | Tool | U2 |
| 44 | XT60W-M 2025V0 | 100 times | Right | Text | |
| 45 | XT30U manual | 100 matings | Right | Text | Importer's text, as stated |
| 46 | US 10,994,412 | 4 to 8 ms is the time until the dip | Right | Tool | No width given |
| 47 | MA600 Rev. 1.0 p. 24 | Error bits, no field reading | Right | Text | |
| 48 | None given | 35 mrad of play | **Wrong** | Text | W4 |
| 49 | None given | 12-bit joint signal, 1.5 mrad | Right | Text | Add "`topics/STOPBOARD.md:328`". 6.283 ÷ 4,096 = 1.53 mrad |

## Every citation: contradictions with our pages

| # | Citation | Verdict | Note |
|---:|---|---|---|
| 50 | `library/field/issues.md:11`, `:36`; `field/REPORT.md:11`; `open/REPORT.md:16` | Right | All four lines tell the reader to use the git hash |
| 51 | `library/brakes/detect.md:86`, `:89`; `brakes/REVIEW.md:121` | Right | Still uncorrected at 19:28 |
| 52 | `library/patches/whole.md:100` | Right | |
| 53 | `topics/STOPBOARD.md:246` | Right | It is the section heading |
| 54 | `topics/TELEMETRY.md:148`, `:160`, `:216` | Right | |

## Every citation: used in the detailed files only

| # | Citation | Claim checked | Verdict | Opened | Note |
|---:|---|---|---|---|---|
| 55 | ODrive update page | Restarts in update mode, erases settings, CAN from 0.6.11 | Right | Tool | Boards from before Q3 2024 need a one-time step |
| 56 | ODrive change log | 0.6.8 and 0.6.9 defaults | Right | Tool | Speed ramp 1 to 10, bus number 0 to 63 |
| 57 | SEC 34-70694 | One server of eight on old code | Right | Text | Paragraphs 15 to 17, 26 and 27 read |
| 58 | Robotics 10, 83, table 4 | Friction after warm-up | Right | Tool | 9 to 26 % lower |
| 59 | IFAC 2014, 1574 | Temperature disturbs wear detection | Right | Text | Simulated, as stated |
| 60 | Sheffield AMRC, table III | 28 weeks, 8 of 9 from vibration | Right | Text | The ninth is a motor current |
| 61 | Applied Sciences 10, 7883, table 2 | A dragging brake doubles torque | Right | Tool | 2.0 to 2.2 times, one faulty wrist |
| 62 | Hyundai check sheet | Screws, cables, play at 3 months | Right | Tool | |
| 63 | AS5047P, "Automatic Gain Control" | A field reading exists there | Right | Text | |
| 64 | Harmonic 1019644 5.5.4; Neugart PLE 2026-05; Loctite 243 | Grease interval, life grease and 20,000 h, medium strength | Right | Text | U6 |
| 65 | Harmonic 1019651, 4.8 | Factory grease, none needed later | Could not confirm | Text | Our copy opens, but its searchable text has no such section. It does say "lifetime lubricated gears" |

## Limits

- I did not read the patent, the ABB page, the Machines paper or the web pages word for word.
- `first.elf` was not in the build folder, so the report's "medium" for it stands.
- Links and numbers that appear only in trends, service, updates or REVIEW were not all checked.
