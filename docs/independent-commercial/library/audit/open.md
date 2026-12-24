# Citation audit: open robots, drives and licences

**The sources are real, and nearly all say what the report says. Five entries need new wording. None reverses the advice to buy moteus.** The most important fix is the limp-joint table: its numbers hold only for a walking program trained on failed joints.

Audited 2026-12-23: [REPORT.md](../open/REPORT.md) and [SOURCES.md](../open/SOURCES.md). Reading only. Nothing was run or measured.

## Score

| Checked | Right | Wrong or incomplete | Could not open |
|---:|---:|---:|---:|
| 54 | 49 | 5 | 0 |

One row is one source, or one group of lines that supports one claim. "Right" means the source supports the claim. It does not mean the source itself is correct.

**How each was read.** *Direct* means I read the text or file. *Tool* means a page reader that summarises answered my questions, so its wording may differ from the page.

**Not checked:** totals from the researchers' own surveys. These are "18 robots", "nine drive families" and "three web and three GitHub searches". They have no single source to open.

## Replace these five

**1. Finding 5, TOLEBI (row 20). A condition is missing.** The report gives only the authors' final method, trained with failed joints. The untrained baseline did far worse.
> **5. A limp knee or hip roll was never survived, even by a walking program trained on failed joints.**
> - *Value:* 20 s walks, 100 kg robot, simulation. With the authors' training: knee 81% locked, 0% limp; hip roll 80%, 0%; ankle pitch 64%, 62%; hip yaw 92%, 98%. Without it: locked knee 15%, locked hip roll 0%, locked or limp ankle pitch 0%.

**2. Finding 12, racing paper (row 41). The 130 °C is not a motor temperature.** The runtime limiter in section VI-B watches the hottest transistor in the motor drivers. The fall is in VI-A, which gives a distance and no temperature.
> A Unitree G1 fell after about 50 m of running, when over-temperature protection stopped its motors. The authors saw that cut-off at 130 °C, in a section about motor-driver transistor temperature.
> - *Source:* arXiv 2611.22445, sections VI-A and VI-B.

**3. Finding 11, SnapEDA (row 37). A finished board is not "free of terms".** Section 4.2 lets you choose the terms and drops the credit.
> - *Value:* you may share a finished board under terms of your choice, without credit (4.2). Public files that hold its parts are limited to 10 per location without written permission (5.1(g)). Section 5.1(a) bars uploading part files to another website, unless the agreement allows it elsewhere.

**4. Finding 6, stop study (row 21). The numbers are right, but the 1.6 m/s has no section.** It is the standard's walking speed, not a speed measured in the study.
> - *Source:* arXiv 2608.02809, Table III and section VI (delays, 1.1 s), section VII (0.5 to 1.3 s), section V-F (1.6 m/s, from ISO 13855).

Design change 4 needs the same care:
> 4. **Plan at least 2.1 m, not 1.76 m,** for a person walking toward a robot that takes 1.3 s to stop. Add the robot's own speed and the sensor allowance. Our own stop time is unknown.

**5. Card B (row 52). "A broken lead is silent today" is out of date.** `topics/RESETSTOP.md:128` says so, but `topics/STOPBOARD.md:204` and `studies/boardfirmware/fw/decide.h:82` have the board close the brake on an odd lead reading. That is a design and a program, not a tested board.
> **B. Does the lead check work with a noisy lead?** Our stop-board design already reads a broken or shorted lead while running. No board has shown it.

## Smaller repairs, not counted as wrong

- **Finding 7:** two numbers have no source on the page. Add: "€89 from MARKET.md:89; 6.9 ms from MARKET.md:69, our study's choice, not a requirement."
- **Finding 8:** add "Unitree G1, highest torque in any joint, average over simulated falls". The report does not name the robot.
- **Finding 12:** "screws" has no source on the page. Add the [OpenArm FAQ](https://github.com/enactic/openarm/blob/main/website/docs/faq/index.md) and [Berkeley Humanoid](https://arxiv.org/html/2407.21781), section 5.3. I opened both and they support it.
- **Finding 2:** "The n1's DRV8353 was not reopened" can go. I opened the local sheet: p. 30, Table 2 shows the same states.
- **Card D:** say what the 20 ms is: "20 ms permission time-out + 24 to 32 ms brake". It fits lost messages. Other broken wires may differ.
- **SOURCES.md, moteus issue 124:** the reporter says the fault came after 1.0.0, and gives no byte numbers. The 22 bytes come from the maker's 1.2.1 release note. That 1.0.0 is affected comes from our field team only.

## Every citation

| # | Source | Claim checked | Read | Result |
|---:|---|---|---|---|
| 1 | OpenArm safety guide, section 5 | Held load falls at a stop | Tool | Right |
| 2 | PAROL6 emergency stop | Motors hold; needs the computer; older firmware release | Tool | Right |
| 3 | PAROL6 hazards | No brakes; falls without power | Tool | Right |
| 4 | Reachy 2 stop page | Button cuts motor supply | Tool | Right |
| 5 | AR4 program | Pin interrupt sets a flag; `safeRun` then blocks steps; no enable or brake pin | Tool | Right |
| 6 | DRV8323, p. 32, Table 8-3 | All-off line high, signal low: low transistor on | Direct | Right |
| 7 | `fw/drv8323.h:233` | "3x" mode | Direct | Right |
| 8 | `fw/bldc_servo.cc`, `DoBrake`, `DoHiz` | Same zero outputs; only the all-off line differs | Direct | Right |
| 9 | moteus change log | 1.1.0 and 1.1.1 erroneous; 1.1.2 gate drive; 1.2.1 replies; low-current fix unreleased | Tool | Right |
| 10 | moteus releases | Last 22 of 64 bytes; 1.2.1 is the latest | Tool | Right |
| 11 | moteus issue 124 | Lost replies, fixed in 1.2.1 | Tool | Right, see repairs |
| 12 | Field report, findings 1, 3, 9 | Same three claims; 1.0.0 included | Direct | Right |
| 13 | moteus pull request 112 | Timer 1 merged 2026-04-14; no break input named | Tool | Right |
| 14 | `fw/error.h` | 21 codes, 32 to 52; none for over-current | Direct | Right |
| 15 | `fw/` search for a watchdog | None found | Direct | Right |
| 16 | `fw/drv8323.h:305` | Driver trip latches | Direct | Right |
| 17 | `bldc/timeout.c:50-75` | 141 × 4 = 564 counts: 12.0 ms at 47 kHz, 17.6 at 32, 33.2 at 17 | Direct | Right |
| 18 | ODrive `axis.cpp:165-182`, `axis.hpp:87` | Command watchdog, off by default; no hardware watchdog in use | Direct | Right |
| 19 | ODrive README | Open firmware is for v3; no longer developed | Direct | Right |
| 20 | TOLEBI, Table II | Locked and limp survival | Tool | **Wrong: training condition missing** |
| 21 | arXiv 2608.02809 | 12 of 12; 0.5 to 1.3 s; 1.1 s; delays; 1.6 m/s | Direct | **Incomplete: section for 1.6 m/s** |
| 22 | SOLO PICO manual, p. 34-37 | Open wire is off; over 200 µs | Direct | Right |
| 23 | SOLO MEGA manual, p. 41-45 | Over 7 ms in the table; p. 44 sentence suggests 13 ms | Direct | Right |
| 24 | MARKET.md:89 and :69 | €89; 6.9 ms | Direct | Right, not cited |
| 25 | SafeFall, Table IV | 402 ± 384 and 304 ± 241 N·m | Tool | Right |
| 26 | `PARTS.md:11-20` | 15:1; 100 N·m flange, 150% limit; 105 N·m | Direct | Right |
| 27 | mayr B.8981.EN, p. 15 | 4 N·m, +75%, 0.52 kg, 6.7 W | Direct | Right |
| 28 | Tinymovr README | 3.0.0 last open; closed from 3.1; firmware MIT | Tool | Right |
| 29 | MESC README | Work moved to private repositories | Tool | Right |
| 30 | ODrive USB folder headers | 9 files under SLA0044 | Direct | Right |
| 31 | VESC `stdperiph_stm32f4` headers | 40 matches, 20 files stored twice | Direct | Right |
| 32 | SLA0044 revision 7, clauses 4, 5 | ST processors only; no open-source terms | Direct | Right |
| 33 | Liberty V2 copy, clauses 4, 5 | Same limits | Tool | Right; a third party matched the name to the text |
| 34 | `adapters/vesc/build.sh:41` | Eight ST files compiled | Direct | Right |
| 35 | `fw/stm32g4xx_fdcan_typedefs.h`; build rule | BSD notice; mbed-os 5.13.4 | Direct; tool | Right |
| 36 | mbed-os STM32G4 driver folder, in our build folder | 181 files with the BSD notice; none under the two ST licences above | Direct | Right |
| 37 | SnapEDA terms 4.1, 4.2, 5.1(a), 5.1(g) | Board and file limits | Tool | **Wrong: "free of terms"** |
| 38 | moteus `hw/c1`, `r5`, `x1` | Four SnapEDA parts on each; 4 × 2 = 8 | Direct | Right; two files a part is a guess |
| 39 | VESC 6 project, `hwconf/` | Three headers under the GPL | Direct | Right |
| 40 | K-Bot mechanical page | Wiring is the least reliable part | Tool | Right |
| 41 | arXiv 2611.22445, section VI | Stop at 130 °C and fall | Direct | **Wrong: driver temperature, not the motor's** |
| 42 | ROMOMO repository | 44 N·m rated, 80 rpm; open files | Tool | Right |
| 43 | ROMOMO test report, p. 1, 2, 5 | 44 N·m, 80 rpm, 60 minutes, 24 °C room | Direct | Right |
| 44 | ODRI issue 13 | 2³² / 1000 / 4000 Hz = 1,074 s = 17.9 minutes | Tool | Right |
| 45 | EVIDENCE-DRIVES:57, ARCHITECTURE:212, PACKAGE:24 | "1.1 or newer" | Direct | Right |
| 46 | MARKET:89, ROBOTS:71 | SOLO and Reachy 2 entries | Direct | Right |
| 47 | OPEN-HARDWARE:59 and :109 | 10-file limit; C-QDD | Direct | Right |
| 48 | NOTICE:28, OPEN-PATH:87, CONTROLLERS:281 | ODrive is MIT | Direct | Right |
| 49 | README:150, SUPPLY:22 | VESC 6 project MIT; Tinymovr GPL | Direct | Right |
| 50 | VETO.md:56 | No hardware torque-off on boards sold | Direct | Right |
| 51 | Card A | 2³² µs = 71.6 minutes | Hand | Right |
| 52 | Card B | "Silent today"; 100 Ω × 0.1 µF = 10 µs | Direct | **Wrong on "silent"**; the sum is right |
| 53 | Thor, Dummy-Robot, jrobot, obot, dARM front pages | No holding brake named; dARM's is a resistor | Tool | Right |
| 54 | Braker One; humanoid joint brake guide | Brakes drive joints; no open robot named | Tool | Right |

## Other checks

- **Links:** every web link in the report opened. Local links lead to files.
- **Confidential marks:** I searched the text of every PDF used here (both SOLO manuals, DRV8323, DRV8353, mayr, the ROMOMO report, SLA0044 and both arXiv PDFs) for the word "confidential". None has it. A mark inside a picture would be missed.
- **Quotes:** none over 15 words in the two files.
- **Private details:** a search of the area folder for home paths, email addresses and the owner's name found none.
