# Citation audit: making our own boards

**The numbers hold, but one cause is wrong and must change.** Finding 1 blames the 94-of-100 batch on misplaced chips. The builder's own later update blames an error in his board files. Of the other five faults, four are wrong locations and one is a word the source does not support.

*2026-12-23. Audits [REPORT](../ownboards/REPORT.md) and [SOURCES](../ownboards/SOURCES.md). Read by opening files and pages. Nothing was run, built or measured.*

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 81 | 74 | 6 | 1 |

A row is one source used for one claim or one group of claims. "Right" means that the source exists and says it, for the same part and conditions. It does not mean that our conclusion from it is right.

**How they were read.** PDFs, code and project pages were read directly. Web pages went through a page reader that condenses text, so exact wording there is less certain. The three PDFs behind web links have the same byte count as our local copies, so I read the local ones.

**Not audited:** citations that appear only in the three detail pages and not in SOURCES, and the review and second-opinion pages.

## Replace these six

**1. Finding 1, cause of the 94-of-100 batch: superseded by the source itself.** The log first says that the assembler misplaced the chips. Its June 2020 update says "there was a bug in my kicad design". The solder mask (the coating between pads) was left fully open around the chip. [Testing](../ownboards/testing.md), finding 15, already says this.

- REPORT finding 1, "Causes given", replace with:
  > - Causes given: cracked capacitors; bad driver chips; and, for the 94, a solder-mask error in the builder's own board files. He first blamed chips misplaced by the assembler.
- SOURCES, "FPGA motor board, bad batch", replace the "Supports" cell with:
  > 6 of 100 worked. X-ray showed shorts. First blamed on misplaced chips, then on the builder's own solder-mask export. New bare boards cost about $600, with parts to be reused from the bad ones

**2. Finding 5, "CAN number 1": the cited file does not say it.** `fw/uuid.cc` holds only the identity logic. The zeros are in `fw/uuid.h`, and the number is in another library.

- REPORT finding 5, "Source", replace `fw/uuid.cc` with:
  > `fw/uuid.cc` and `fw/uuid.h` (identity); `mjlib/mjlib/multiplex/micro_server.h:83` and `:126` (CAN number)
- SOURCES, row with `fw/foc.h:104-111`, replace the "Section" cell with:
  > `fw/foc.h:104-111`, `fw/uuid.cc`, `fw/uuid.h`, `transport.py:779-828`; and `mjlib/mjlib/multiplex/micro_server.h:83`, `:126` in the mjlib folder

**3. Finding 8, "3.3 to 11.2 mA": not in SHAKE.** It is a hand sum in [trigger](../ownboards/trigger.md), finding 3. That finding also gives an extreme case of 13.9 mA, which is over the 11.5 mA limit. The report leaves it out.

- REPORT finding 8, "Our paper range" line, replace with:
  > - Our paper range for the c1 is 3.3 to 11.2 mA, with an extreme case of 13.9 mA (`[trigger](trigger.md)`, finding 3). Try a faster motor winding first.

**4. SOURCES, NASA paper: wrong section for 475 V.** That sentence is in section III.C, page 5. It covers one case, 1 µF 50 V parts (figure 6). Finding 2 itself does not use it, and its own citation is right.

- SOURCES, NASA row, replace the "Section" cell with:
  > abstract; section III.C, pp. 4–5; section IV

**5. SOURCES, RM0440: wrong page for PB8.** Page 353 covers analog pins and oscillator pins. "Using PB8 as GPIO" is section 9.3.15, page 354.

- SOURCES, RM0440 row, replace the "Section" cell with:
  > table 5, p. 91; option bytes, p. 111; PB8, section 9.3.15, p. 354

**6. SOURCES, JLCPCB tests: the page does not say "paid".** It calls the function test an optional custom service and names no price for it.

- SOURCES, "JLCPCB tests, own parts" row, replace the "Supports" cell with:
  > Optional function test to the customer's procedure, price not stated; consignment
- The same word is in [assembly](../ownboards/assembly.md), finding 17: change "A paid function test exists" to "An optional function test exists, price not stated".

## Better wording, not errors

| Place | Suggestion |
|---|---|
| REPORT, design item 1 | TI's 50% limit is for the thermal pad of its leadless packages in high-power use. Add "for high-power chips" |
| REPORT finding 4 | The maker says the fault shows "most visibly on the moteus-n1". Add it, so that the x1 does not look like the worst case |
| REPORT finding 4, link | The page changes. Add "read 2026-12-23, when 1.2.1 (2026-12-04) was the newest release" |
| REPORT finding 6 | 3 ÷ n is a 95% limit, for n above 30. Add "at 95% confidence" |
| REPORT finding 6 | 3.2 mm assumes a 32 ms brake and a heavy joint. Add this, and cite [trigger](../ownboards/trigger.md), finding 1 |
| REPORT finding 7, source | Only the current-sensor counts are in the named section. The 91 and 82 are in the first results table, the 96 of 98 at the top |
| SOURCES, change log | Our pinned copy stops at 1.2.0. Only the live page shows 1.2.1 |
| SOURCES, capacitor parts | n1 has no `bulk_capacitance.kicad_sch`. Its part is in `hw/n1/moteus_n1.brd` and `bom.csv` |

## Every citation: report

| # | Used for | Source and place | Result |
|---:|---|---|---|
| 1 | 50% empty solder (item 1) | TI SLUA271C, section 4.4, p. 11 | Right, see wording |
| 2 | 20% of 40, 24 V and 38 V, cracks (1, 2) | Moteus maker's post, 2020-05-15 | Right. "8" is our sum |
| 3 | 25 of 60, driver chip (1) | Forum post 800 | Right |
| 4 | 94 of 100 (1) | FPGA board log | Right: 6 fully worked |
| 5 | Cause of the 94 (1) | same log, June 2020 update | **Wrong**, fix 1 |
| 6 | Most cracked parts pass (2) | NASA paper, abstract and section IV | Right |
| 7 | How currents combine (3) | `fw/foc.h:104-111` | Right. 1.7%, 5% and 10% follow by hand |
| 8 | Three separate currents (3) | `fw/bldc_servo.cc:1019-1021` | Right |
| 9 | Three currents printed (3) | `fw/board_debug.cc:362-368` | Right |
| 10 | Calibration at angle zero (3) | `moteus_tool.py:2054` | Right |
| 11 | 0.36 A of noise (3) | `EVIDENCE-DRIVES.md:30` | Right: maker's figure, no raw data |
| 12 | Current step, boards, unreleased (4) | Moteus change log, live page | Right, see wording |
| 13 | Boot choice from PB8 (5) | RM0440 Rev 9, table 5, p. 91 | Right |
| 14 | Bit 26 set as shipped (5) | RM0440 Rev 9, p. 111 | Right: 0xFFEFF8AA has bit 26 = 1, and bit 23 = 1 selects the factory loader |
| 15 | Boot-option step (5) | `fw/program_option_bytes.sh` | Right |
| 16 | Flash script omits it (5) | `fw/flash.py` | Right |
| 17 | PB8 alone on c1 (5) | `moteus_c1.kicad_pcb`, net 59 | Right: one pad, no track |
| 18 | Two diodes on x1 (5) | `moteus_x1.kicad_pcb`, net 47 | Right: D9, D10 and the processor pin |
| 19 | CAN number 1, zero identity (5) | `fw/uuid.cc` | **Wrong place**, fix 2 |
| 20 | 15 µs, 100 µs (6, card C) | RESETSTOP lines 3, 166 | Right |
| 21 | 1 ms adds 3.2 mm (6) | RESETSTOP line 166, hand sum | Right: 0.25 rad/s × 0.4 m × 0.032 s |
| 22 | 3% and 0.1% (6) | BMJ 1995 | Right, see wording |
| 23 | 91, 82 of 630; 13, 5 of 35 (7) | REVEINJOINT lines 50, 53, 138 | Right |
| 24 | 96 of 98 at 0.145 A (7) | REVEINJOINT line 8 | Right, see wording |
| 25 | 11.5, 8, 7, 4.5 mA, never (8) | SHAKE, step 1 table | Right |
| 26 | 3.3 to 11.2 mA (8) | SHAKE, step 1 | **Not there**, fix 3 |
| 27 | $124, $95, $646 (9) | BUILDOPEN line 158; trigger, finding 6 | Right: $15,500 ÷ 24 = $646 |
| 28 | 25%, 12.5%, 0 in 60 (triggers) | trigger, T3 and finding 4 | Right: our own choice |
| 29 | Omits bad batches | `BUILDOPEN.md:125` | Right |
| 30 | Fixture with a motor | `BUILDOPEN.md:135` | Right |
| 31 | $124 | `BUILDOPEN.md:158` | Right |
| 32 | 2% noise failures | `EVIDENCE-DRIVES.md:35` | Right. The maker's post does not say the 2% fell |
| 33 | Reset fails, then a new drive | `RECOMMENDATION.md:13` | Right |
| 34 | 1 ms against 100 µs | `MEASURE.md:114`, `RESETSTOP.md:166` | Right |
| 35 | Dead current sensor | `WHERE-CUSTOM.md:16` | Right |
| 36 | 20 against 66 | `drive-bought-or-reve-FINAL.md:21` | Right |

## Every citation: only in SOURCES

| # | Used for | Source and place | Result |
|---:|---|---|---|
| 37 | 475 V finds all, one case | NASA paper, "section IV" | **Wrong section**, fix 4 |
| 38 | PB8 behaviour | RM0440 "p. 353" | **Wrong page**, fix 5 |
| 39 | Same boot facts | Unofficial RM0440 copy | Right |
| 40 | Zero check | `fw/bldc_servo.cc:1087-1114` | Right |
| 41 | Two boards on one bus | `transport.py:779-828` | Right |
| 42 | Capacitor part numbers | `hw/*/` drawings, `bom.csv` | Right, see wording |
| 43 | No power-on test | JLCPCB assembly terms | Right |
| 44 | 20 pulls | MEASURE, test 3 | Right: 10 running, 10 halted |
| 45 | Setup cost, 74 to 98% yield | BUILDOPEN; `cost.py:12` | Right: our ranges |
| 46 | Judges' decisions | Three debate pages | Right |
| 47 | Bad boards, refunds, prices | Forum thread pages 5 and 9; posts 717, 786, 812, 829, 831, 837, 862, 933, 966, 986, 1000, 1030 | Right. Pages 7, 8 and 10–12 were not reopened |
| 48 | Prices, pad fault | Cheap FOCer 2 README | Right |
| 49 | Prices, use | VESC6 open hardware | Right: author's claims |
| 50 | About €50, parts only | ODRI driver README | Right |
| 51 | $6,000 to $13,000 for ten | Mini Cheetah issue 6 | Right |
| 52 | Unfilled holes | 2 oz driver board | Right |
| 53 | Tested boards at $45 | Sale thread | Right |
| 54 | X-ray fees | JLCPCB prices | Right |
| 55 | 0.15 mm at 2 oz, inner copper | JLCPCB board limits | Right |
| 56 | Smallest orders | JLCPCB assembly limits | Right |
| 57 | 25% voids | JLCPCB X-ray guide | Right |
| 58 | "Paid" function test | JLCPCB tests | **Wrong word**, fix 6 |
| 59 | Fees, no part tests | JLCPCB own parts | Right |
| 60 | Minimum of 5 | PCBWay limits | Right |
| 61 | Spare parts | PCBWay questions | Right |
| 62 | Test content | Maker's fixture, 2020 | Right: no motor mentioned |
| 63 | About 60 s a test | Maker's fixture, 2022 | Right |
| 64 | n1, motor, over 70 an hour | Maker's fixture, 2023 | Right |
| 65 | 2% noise failures | Maker's post, 2023-07-24 | Right |
| 66 | Efficiency, two CAN footprints | Maker's r4.11 post | Right: 90% against 85% at 36 V, 40 kHz |
| 67 | n1 gate fault | Maker's post, 2026-08-20 | Right |
| 68 | Shortages | Maker's r4.8 posts | Right |
| 69 | Ratings | Maker's r4.5 post | Right: 34 to 44 V |
| 70 | x1 25 and 62 A at 24 V | Maker's ratings post | Right: no air temperature given |
| 71 | 1.2.1 newest | Moteus releases | Right |
| 72 | 5 mm; no screening on a board | Vishay-hosted paper, pp. 1–2 | Right |
| 73 | 14 minutes | Analog Devices test | Right: 8 + 6 |
| 74 | Limits, 1 to 2 minutes; jigs | Two TinyG pages | Right |
| 75 | Test habits | Bitcraze; Exclave | Right |
| 76 | 30 boards, rig unused; fault; test motor | Three ODrive logs | Right |
| 77 | Test program, false one-time memory | ODrive `calibration_test.py`, `board.cpp:26-30` | Right |
| 78 | Open test files claimed; one first-time success | Evertiq; moteus-based board | Right |
| 79 | Stock, lead times | Seven DigiKey UK pages | Right, same figures today |
| 80 | 100 kΩ typical, 70 µA maximum at 5 V | TI DRV8353, logic-level inputs table | Right |
| 81 | Soft termination | TDK sheet at a distributor | **Could not open**, as SOURCES says |

## Other checks

- **Confidential:** a text search for the word found nothing in the TI, NASA and Vishay PDFs or in the opening pages of RM0440. The report uses no sheet known to be barred.
- **Private details:** a search of this folder found no names of the owner and no home paths.
- **Quotes:** REPORT and SOURCES copy no passages.
- **Links:** every web link opened except row 81. The local links I followed exist.
- **Later review:** [SECOND](../ownboards/SECOND.md) also asks for the solder-mask cause. REPORT does not have it yet.
