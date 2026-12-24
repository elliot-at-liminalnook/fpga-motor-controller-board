# Citation audit: wrong orders

2026-12-23, 17:15 to 17:25 Eastern. Covers [REPORT.md](../orders/REPORT.md) and [SOURCES.md](../orders/SOURCES.md). Reading and hand sums only; nothing was run.

**The sources exist and mostly say what is claimed. Five statements in the report need new wording. The hot brake figure matters most: the maker's page allows 42 N·m, not 54.**

## Score

One table row below is one citation. A row may hold several files.

| | Checked | Right | Wrong | Could not open |
|---|---:|---:|---:|---:|
| REPORT | 25 | 20 | 5 | 0 |
| SOURCES | 55 | 52 | 3 | 0 |
| **Together** | **80** | **72** | **8** | **0** |

- "Wrong" includes a missing condition or a wrong label. No source was invented and no link was dead.
- One error counts twice: the missing largest torque is in both files.
- Six rows were only partly read. They are marked "part".
- The word "confidential" does not occur in the text of any of the 13 cited PDFs searched for it, nor in the brake sheet. The scanned NASA report was not searched for it.
- A search of the `orders` folder for home paths, e-mail signs and the owner's name found nothing.
- "Converter" means a tool answered from the web page, so exact wording was not checked.

## Replacement wording

**1. REPORT finding 1, confidence line.** The program compares the number first, then sets the time whatever the result.
> Type: code reading. Confidence: high. The number is compared first, but the result only decides whether a trip ends. The time is set in every case.

**2. REPORT finding 5, "Missing fields default to the values we send."** True for the gain scales. For the largest torque the maker's page and code disagree.
> Missing gain scales become 1.0, the value we send. A missing largest torque becomes 100 N·m in the code (`bldc_servo_structs.h:363`), although `registers.md` says "not a number". By hand our motor gives about 60 A × 0.083 N·m/A = 5 N·m, so 100 N·m limits nothing. That the current limit then holds was not traced.

**3. REPORT finding 6, brake pull and table.** 54 N·m is the weakest brake in our *model*, which takes off 10 %. The maker takes off 30 % above 100 °C: 4 × 0.7 × 15 = 42 N·m (mayr B.8981.EN, page 15, note 2).
> Weakest hot brake 42 N·m at the joint, 32 ms, friction left out. Our model stops at 54 N·m.

| Reaction | Room needed at 4.41 rad/s | Room left | Short by |
|---|---:|---:|---:|
| Drive off, brake | 0.41 rad | 0.16 rad | 0.25 rad, 98 mm |
| Drive follows a steady order until the grip | 0.26 rad | 0.16 rad | 0.10 rad, 40 mm |

- Inertia: 0.18 + 5.69e-4 × 15² = 0.308 kg·m². Slowing: (42 − 17.28) / 0.308 = 80.3 rad/s².
- Drive off: 0.169 + 6.20² / (2 × 80.3) = 0.169 + 0.239 = 0.408 rad.
- Drive on: 0.141 + 4.41² / 160.5 = 0.141 + 0.121 = 0.262 rad.
- The report's own sums for 54 N·m are right. [SECOND.md](../orders/SECOND.md) gives 104 mm and 40 mm for 42 N·m; the 6 mm gap is not explained there.
- Card 3 replays the model, so its 0.17 and 0.06 rad stay the right expectation. Add: "the model has no brake below 54 N·m".
- In "What changed after review", replace "hot it is 0.17" with "0.17 in our model's hottest case, 0.25 at the maker's 42 N·m".

**4. REPORT finding 6, cross-check.** 4.7 × 0.0319 + 0.0285 = 0.178 rad; 6.49² / 238 = 0.177 rad; together 0.355 rad × 0.4 m = 142 mm.
> Both are pessimistic: at 4.7 rad/s the drive-off sum with 54 N·m gives 142 mm, our locked prediction for a frozen drive 81 to 114 mm.

**5. REPORT finding 8, value.** A condition is missing. Both sizes come from a test without an alarm limit. Table III lists "none" for all three patterns in the reported position once false alarms are limited.
> Value: without a limit on false alarms, the smallest step found in the orders is 0.29 mm at the tip, and no ramp at any size tried. In the *reported position* a ramp is found from 1.30 mm. With a fixed limit on false alarms, nothing in the reported position was found reliably. So neither size is a usable alarm threshold.

**6. SOURCES, row `registers.md`, "Supports".**
> Values of missing fields, except the largest torque: the code uses 100 N·m (`bldc_servo_structs.h:363`); range can be ignored

**7. SOURCES, row Mutter and Hartwich, "Evidence type".** It is a conference paper, not a specification.
> conference paper by the chip maker

**8. SOURCES, row CAN in Automation, "Evidence type".** The publisher is an industry association, not a maker.
> industry association's explanation

**Worth adding, not an error.** AUTOSAR table 6.4 lists the counter against delay, which looks like a contradiction of finding 7. Section 6.3.5 explains it: the receiver must run on its own clock. `protocols.md` says so, the report does not.

## REPORT, every citation

| # | Finding, source | Result | What the source shows |
|---|---|---|---|
| 1 | 1, `0102-permission-latch.patch`, `Arm` | **wrong** | Any number renews, up to 65,535 ms: right. The stated order of steps is not. Wording 1 |
| 2 | 2, `moteus_controller.cc:617-635` | right | With `discard_all_`, the order is made invalid and the message dropped |
| 3 | 2, `micro_server.cc:241-247` | right | Only an accepted message is answered |
| 4 | 2, `stopboard.c:117-129` | right | Stops at the fifth unanswered order: 5 × 2 ms = 10 ms |
| 5 | 3, `rules.c:25-26` | right | "Old" is a plain "not larger". 65,536 / 500 = 131 s |
| 6 | 4, `stopboard.c`, `hear`, `watch` | right | Order without an angle is skipped but restarts the silence count; limit 1.5 rad/s |
| 7 | 4, moteus `control-modes.md` | right | Position "not a number" is the maker's way to control speed |
| 8 | 5, `chip.py:23-27` | right | 7 + 3 + 3 + 24 + 6 + 9 = 52 bytes |
| 9 | 5, `registers.md`, 0x023 to 0x025 | **wrong** | Page and code disagree on the largest torque. Wording 2 |
| 10 | 6, `data.py:20-40` | **wrong** | Gives 3.6 × 15 = 54 N·m, not the maker's weakest hot brake. Wording 3 |
| 11 | 6, VIRTUALJOINT prediction table | **wrong** | 81 to 114 mm is right, the 144 mm beside it is not. Wording 4 |
| 12 | 7, OPC 10000-15, table 2 | right | Only the time limit is marked for delay. Version 1.05.04, converter |
| 13 | 8, arXiv 2609.33951, tables II, III | **wrong** | Sizes right, condition missing. Wording 5 |
| 14 | 9, Universal Robots table | right | SF15 stopping time, SF16 stopping distance. Converter |
| 15 | 9, Franka limits | right | FR3: 10 rad/s² on all joints. 5.77 / 0.3² = 64 rad/s² for our move. Converter |
| 16 | 10, `deploy_real.py`, `run` | right | Speed field 0; sleeps one step time after sending. Converter |
| 17 | WATCHMORE:29 | right | Line says there is no number today |
| 18 | WATCHMORE:125 | right | Line says two old ones in a row are an alarm |
| 19 | WATCHMORE:217 | right | Line speaks of gaps only |
| 20 | VIRTUALJOINT:22 | right | "20 ms after the last one" |
| 21 | VIRTUALJOINT:117 | right | Names a counter and limits as untried help |
| 22 | PACKAGE:140 | right | 0.05 s is the maker's time limit, not the permission |
| 23 | WATCHMORE:73, VIRTUALJOINT:102 | right | 3 → 16 of 16; 5 is the count nobody noticed |
| 24 | guesses, finding 8 | right | Leaves the 20 ms question open |
| 25 | Card 1, `chip.py` `command`, `build.py:65` | right | Both raise the number by themselves |

## SOURCES, outside sources

| # | Source | Result | Note |
|---|---|---|---|
| 1 | OPC 10000-15, 5.3, 7.2.2, 9.4 | right | An unchanged number is ignored and the timer keeps running (transition T17). Converter |
| 2 | AUTOSAR E2E R22-11 | right | Profile 5: 8 bit counter, 16 bit checksum. Table 9.1 says "Suggested" |
| 3 | PROFIsafe 2016, 4.1, 4.2 | right | Timer restarts for "a new subsequent Monitoring Number" |
| 4 | Rufino 1998, 2.2, table 2 | right | About 29 to 2,840 duplicates an hour, bit error rate 1e-6 to 1e-4, 1 Mbit/s, 90 % load |
| 5 | Mutter and Hartwich 2015 | **wrong label** | Content right: up to 5 flipped bits found. Wording 7 |
| 6 | CAN in Automation | **wrong label** | Content right. Wording 8. Converter |
| 7 | ST slides, STM32G4 | right | Slide 16: when full, new messages are dropped by default |
| 8 | CANopenNode `CO_SRDO.c` | right | Inverted copy, two timers. Converter |
| 9 | Cyphal `abstract.tex` | right | Each transfer accepted at most once. Converter |
| 10 | DroneCAN | right | 5 bits, 0 to 31. Converter |
| 11 | FSoE, three articles | right | Checksum covers the last checksum, connection and sequence number. Converter |
| 12 | Student project, defect 2A | right | A forgotten program sent zeros at 10 Hz. Converter |
| 13 | RAVEN II 2026 | right | "No ramp in the orders" is right; see wording 5 for the report |
| 14 | RAVEN II 2015 | right | A bad packet after the check broke cables (table 3, vi) |
| 15 | Dash 2019 | right | 8 to 15 m off on 35 to 50 m |
| 16 | PID-Piper 2021 | right | Took over for nothing in 7, 4, 6 and 3 of 30 |
| 17 | SAVIOR 2020 | right, part | Title and venue only. The page uses no number from it |
| 18 | Black-Box Simplex 2021 | right, part | Definitions 2 to 4 seen, proof not checked |
| 19 | NASA report 1986 | right | Text of the first pages opened: 27 programs, a million tests, 0.995 |
| 20 | Ron and others 2026 | right | 429 shared failures against 115 expected |
| 21 | libfranka, two files | right | Limits and jump errors. Converter |
| 22 | Franka FR3 | right | 2.62 to 5.26 rad/s, 10 rad/s², 5,000 rad/s³. Converter |
| 23 | Franka troubleshooting | right | Lost packets can cause jump errors. Converter |
| 24 | opendbc `safety.h` | right | +1/−1, limit 5, wants exactly the next number. Converter |
| 25 | opendbc `lateral.h` | right | 3.6 m/s³, below 5.0. Converter |
| 26 | opendbc `toyota.h` | right | Steps of 15 up, 25 down. Converter |
| 27 | `declarations.h`, README, `SAFETY.md` | right | Structure and aims as described. Converter |
| 28 | Universal Robots | right | As REPORT 14 |
| 29 | US Federal Register | right, part | First half read. 5.5° limit, once per event |
| 30 | Flight Safety Australia | right | Wrong angles passed as valid. Converter |
| 31 | Ground-collision report | right | 98.5 % and "over 30%", summary page only |
| 32 | US 9,511,760 B2 | right | 500 ms usual, under 100 ms for skids. Converter |
| 33 | DVCon paper | right, part | Exists. The page uses nothing from it |
| 34 | arXiv 2608.19740 | right | Abstract blames loop timing and jitter |
| 35 | `deploy_real.py` | right | As REPORT 16 |
| 36 | `g1.yaml` | right | 0.02 s, 0.25. Converter |

## SOURCES, our files and saved copies

| # | File | Result | Note |
|---|---|---|---|
| 37 | `0102-permission-latch.patch` | right | Fault 67 at the end of the permission |
| 38 | `0002-health-wire.patch` | right | Time-out is not in its list of healthy states |
| 39 | `0001-hooks.patch` | right | 0x180 calls `Arm` |
| 40 | `moteus_controller.cc` | right | Today only a wrong board identity triggers the discard (line 849) |
| 41 | `micro_server.cc` | right | As REPORT 3 |
| 42 | `bldc_servo_control.h` | right | Fault and time-out return without acting |
| 43 | `bldc_servo.cc`, 896 to 899 | right | A new order restarts the time |
| 44 | `registers.md` | **wrong** | Wording 6 |
| 45 | `can.md`, `moteus.cc`, two Python files | right, part | Source field and retry seen; `transport.py` not read |
| 46 | `control-modes.md`, `configuration.md`, `bldc_servo_position.h` | right, part | First two right; the third not opened |
| 47 | ODrive `can_simple.cpp`, `comm_can.c` | right | Any order for the axis feeds the ODrive timer |
| 48 | `stopboard.c`, `stopboard.h` | right | Read in the `.c` file |
| 49 | `rules.c`, 23 to 38 | right | As REPORT 5 |
| 50 | `chip.py`, `build.py:65`, `host.py` | right | As REPORT 8 and 25 |
| 51 | `data.py`, `part.c`, `boards.py` | right | 3.6 N·m and 31.85 ms are the model's values; see wording 3 |
| 52 | `play.py`, `faults.py` | right | Drift adds its speed at once |
| 53 | WATCHMORE, VIRTUALJOINT | right | As REPORT 17 to 23 |
| 54 | PATCHREVIEW:42 | right | 98 to 128 ms |
| 55 | PACKAGE:140, guesses 8 | right | As REPORT 22 and 24 |

## What this audit does not cover

- Numbers that appear only in `protocols.md`, `plausible.md` or `ours.md`, unless a row above names them.
- Whether the code does what it reads like. Nothing was run.
- The sources listed under "Could not be opened" in SOURCES. They were not tried again.
