# Citation audit: wave3/emissions

*2026-12-23. Every source row behind [REPORT](../../wave3/emissions/REPORT.md) and [SOURCES](../../wave3/emissions/SOURCES.md) was opened again where possible. Reading and hand sums only; nothing was run or measured.*

**The measured tables and chip ratings hold. The repairs are one false statement about the brake sheet, one mislabelled NASA table, four missing or wrong page numbers, and one source that can now be read.**

**Score: 95 citations checked. 86 right, 7 wrong, 2 could not be opened.**

- **Right** means the source exists and says it, for the same part, revision, units and conditions. "Note" means correct, but a condition should be added.
- **Wrong** means a false statement, or a page or source that does not carry the claim. No wrong *rating* was found.
- **Confidential:** nothing used is marked confidential. The Molicel P45B sheet used is the public version 1.2. The NPL slides carry a "Commercial" footer, but NPL posts them itself.
- **Privacy and quotes:** no names, home paths or long quotes in the two files.
- **Not covered:** curves the authors read by eye (SLYP697, SSZT988, KEMET) were not read again; only their text and captions were. Numbers that appear only in the three detailed pages were not all checked. "Reader" means seen through a page-to-text tool.

## Repairs, most important first

**1. REPORT finding 1, source line.** The mayr manual does print a humidity figure, on p. 22: below 50 % relative humidity, for *storage*. It prints none for use. Replace the *Value* and *Source* bullets with:

> - *Value:* no torque figure given. After long stops in heat and damp the brake can seize. Near freezing it can freeze shut.
> - *Source:* [mayr B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) p. 13. It asks for storage below 50 % relative humidity (p. 22) but prints no limit for use. 70 % is our choice.

**2. REPORT finding 9, "Against" bullet.** NASA table III is about where the *circuit's ground* joins the chassis. It is not about cable shields or "cable ends". Replace with:

> - *Against:* joining the circuit's ground to the chassis at both ends, instead of one, raised pickup by 24 to 40 dB from 0.05 to 1 MHz. From 10 MHz up the difference was about 6 dB at most, in either direction (NASA table III, 50 cm cable).

**3. REPORT finding 10, value and source.** The ±58 and ±70 V are right, but the cited TI diode sheet does not contain them. Replace the source bullet with:

> - *Source:* diode, [TI ESD2CAN24-Q1](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf) p. 6, at 10 mA. CAN chips: TI TCAN1057A-Q1 section 5.1 (±58 V) and TI TCAN1042HGV-Q1 section 7.1 (±70 V, "H" versions only).

**4. SOURCES, "Not opened", ESD2CAN36-Q1.** The maker's sheet opens now. Its numbers matter: it can start to conduct at exactly our full battery voltage. Delete that bullet and add this row under "Static":

> | [TI ESD2CAN36-Q1](https://www.ti.com/lit/ds/symlink/esd2can36-q1.pdf), SLVSH16B | p. 5 | Working limit ±36 V, below our 37.8 V. Conducts from 37.8 to 44.2 V at 10 mA | Audit | S |

**5. REPORT finding 5, source line.** The ferrite ranking is on p. 24, not pp. 16–17. The report also leaves out test 21, which weakens the trend. Replace with:

> - *Source:* [Chin 2018](https://ftc-docs.firstinspires.org/en/latest/_downloads/64f2b78ce9343bbd8b61e6e7710b70c9/analysis-esd-mitigation-echin.pdf), test 20, pp. 16–17, bench set-up with 12 V student-robot parts. Its author ranks ferrites first (p. 24).
> - *Against the trend:* in test 21 (p. 17, frame charged to 20 kV) 4.7 MΩ failed 0 of 10, the same as 470 Ω. 20 kΩ failed 1 of 10 and 200 kΩ 3 of 10.

**6. SOURCES, TCAN1057A-Q1 row.** Section 5.3 holds the static shock ratings. The ±58 V bus rating is in section 5.1. Replace the "Part used" and "Supports" cells with:

> | Sections 5.1, 5.3 | Bus rating ±58 V (5.1); shock tests to ISO 10605 (5.3) |

**7. SOURCES, Kendrion Servo Slim row.** The 30–80 % humidity range is on p. 43. Page 10 warns about ice and page 33 covers cleaning. Replace the "Part used" and "Supports" cells with:

> | pp. 10, 33, 43 | Ice on the friction disc (10); cleaning (33); 30–80 % humidity (43) |

## Optional notes on right rows

- **Finding 3.** 0.99 V is the highest level ST guarantees as "low" (0.3 × 3.3 V). The pin may trip earlier, so 1.5 and 3.9 kV are upper figures before the chip's diodes are counted. The shock must be negative. Suggested wording: "about 1.5 kV or less, negative".
- **Finding 4.** Section 5.3 supports only the use of 20 kΩ (its minimum is 1 kΩ at 3 V and above). It does not print the trip level, as the report says.
- **Finding 6, Ljubljana.** The 18.6 dB is the *average* reading of one conducted peak. The paper prints its frequency as "57,570 GHz", surely a slip for MHz, so quote no frequency.
- **Finding 9, Vertiq.** The page shows screen pictures from a mock-up with carbon tubes. It gives no drive voltage and no dB figure.
- **SOURCES, Franka row.** Page 18 is about leaking grease and oil, not humidity. Pages 53–54 and 78 carry the rest.
- **SOURCES, UR5e row.** It has no link. The maker's [data sheet](https://www.universal-robots.com/manuals/latest/en/datasheets/ur5e/) is reported by a search extract to say 90 % or less, non-condensing, and IP54.

## Sums checked by hand

| Sum | Result |
|---|---|
| 2.31 V × 100 nF = 231 nC; ÷ 150 pF; ÷ 60 pF (150 in series with 100 pF) | 1.54 kV; 3.85 kV. Right |
| 200 kΩ × 0.103 ÷ 0.23; leak that gives it | 89.6 kΩ; 162 kΩ. Right |
| Same with the 0.17 ms worst case | 121 kΩ; 308 kΩ. Right |
| 200 kΩ × 0.68 ÷ 0.32 | 425 kΩ. Right |
| 37.8² ÷ 470 | 3.04 W. Right |
| Dew point, 22 °C and 50 % | 11.1 °C. Right |
| ln(17 ÷ 3) × 1 to 3 h | 1.7 to 5.2 h. Right |
| 100 nF at 1 MHz; 37.8 V × 1 ÷ 101 | 1.6 Ω; 0.37 V. Right |

## Every citation: REPORT

| # | Finding: claim | Where checked | Verdict |
|---:|---|---|---|
| 1 | 1: oil, grease or water loses the torque | mayr p. 13 | Right |
| 2 | 1: damp can seize or freeze the brake | mayr p. 13 | Right; conditions in repair 1 |
| 3 | 1: "prints no humidity limit" | mayr p. 22 | **Wrong**, repair 1 |
| 4 | 2: dirt can make a powered moteus fail | `mechanical-setup.md` 24; live page | Right |
| 5 | 2: sunlight fails the n1's regulator | `mechanical-setup.md` 30; live page | Right |
| 6 | 3: plug pin 2 is reset, with C11 at 0.1 µF | x1 board file | Right |
| 7 | 3: reset level | DS12288 Rev 6 p. 133, table 58 | Right, note |
| 8 | 4: 0.103 ms, 0.23 ms, 200 kΩ, 1 nF | STOPBOARD 279–280 | Right |
| 9 | 4: timer resistor range | TI SCES586E section 5.3, p. 5 | Right, note |
| 10 | 5: all eight table cells | Chin pp. 16–17 | Right |
| 11 | 5: author ranks ferrites first | Chin p. 24 | **Wrong** page, repair 5 |
| 12 | 5, 9: 10 kΩ to battery minus | `wiring/grounds.md` 33 | Right |
| 13 | 6: 30 to 5 dBµV/m at 35 MHz, 25 times less current | SLVA714D p. 12, table 2-2 | Right |
| 14 | 6: 18.6 dB, 40 W drive | Ljubljana p. 21 | Right, note |
| 15 | 7: 4 to 8 dB worse; twisted 4 to 10 dB better | NASA table I | Right |
| 16 | 8: let cold devices warm up | Franka p. 78 | Right |
| 17 | 9: CAN noise vanished | Vertiq page, reader | Right, note |
| 18 | 9: 24 to 40 dB more pickup | NASA table III | **Wrong** description, repair 2 |
| 19 | 10: 25.5 to 35.5 V | ESD2CAN24-Q1 rev D p. 6 | Right |
| 20 | 10: ±58 and ±70 V | TCAN1057A 5.1; TCAN1042HGV 7.1 | **Wrong** source, repair 3 |
| 21 | 11: 0, 14.9 and 38.3 dB at 10 MHz | NASA table II | Right |
| 22 | 11: high-frequency peak, both ends grounded | APEC 2023, grounding section and Fig. 6 | Right |
| 23 | Contradictions: n1 without light warning | PACKAGE 24 | Right |
| 24 | Contradictions: vote for a cover | `field/SECOND.md` item 6 | Right |
| 25 | Contradictions: shield joining not stated | STOPBOARD 218 | Right |
| 26 | Contradictions: fast temperature changes missing | `brakes/torque.md` 77; mayr p. 13 | Right |
| 27 | Unknown: F407 ignored reset; ST's test disagrees | ST forum, reader; DS12288 p. 125 | Right |
| 28 | Cards: supply cut near 13 ms | STOPBOARD 169 | Right; line not given in the report |
| 29 | Withdrawn 5: 200 Hz | `signals.csv` 6 | Right |
| 30 | Withdrawn 6: stated gaps | STOPBOARD 155, 167, 413 | Right |
| 31 | Rejected: teams reported more charge | Chin p. 26 | Right |

## Every citation: SOURCES

| # | Source | Checked | Verdict |
|---:|---|---|---|
| 32 | TI SLVA714D | p. 12; link opens | Right |
| 33 | TI SLYP697 | Slide titles; link opens; curves not re-read | Right |
| 34 | TI SSZT988 | Captions, figures 2 and 3 (120 and 35 V/µs); link opens | Right |
| 35 | Ljubljana, ERK 2023 | pp. 21–22; link opens | Right |
| 36 | NASA injection tests | Tables I, II, III, V; link redirects to NASA's file store | Right |
| 37 | NASA test cell, part 1 | Abstract; same redirect | Right |
| 38 | Motor cable grounding, APEC 2023 | Text; link opens | Right |
| 39 | Allegro AN296410 | Figures 7 to 11, captions and text; link opens | Right |
| 40 | ST AN6017 | Section 4.1, table 2: 2 dB; link opens | Right |
| 41 | ST AN4694 | Section headings 4.4.2, 4.4.6 | Right |
| 42 | Politecnico di Torino | Captions, figures 11 and 12: simulation; link opens | Right |
| 43 | KEMET ESD-R | Link timed out; saved copy has the impedance charts | **Could not open** link |
| 44 | TI SLLA271 | Tables 1, 2; link opens | Right |
| 45 | Vertiq noise tutorial | Page, reader | Right |
| 46 | ODrive forum 5041 | Thread, reader: bond advised, no result for it | Right |
| 47 | ODrive forum 8809 | Thread, reader: chassis was earthed | Right |
| 48 | ODrive forum 6785 | Thread, reader: helped, no cure | Right |
| 49 | In Compliance, shields | Page, reader | Right |
| 50 | Southwire cable test | Page, reader | Right |
| 51 | 47 CFR 15.23 | Section, reader: five or fewer, personal use | Right |
| 52 | Chin 2018 | pp. 15–17, 23–26; link opens | Right |
| 53 | ST DS12288 Rev 6 | pp. 125, 126, 133 | Right |
| 54 | ST AN1709 Rev 5 | pp. 6, 7: level 3 is up to 1.5 kV, class B recovers by itself | Right |
| 55 | ST AN5612 | Text: protect entry points; diodes fail short | Right |
| 56 | ST forum 131404 | Reader: about 1.8 kV; fixes reached 7 kV | Right |
| 57 | ST forum 18023 | Reader: STM32L562, cause never found | Right |
| 58 | TI ESD2CAN24-Q1 | p. 6; link opens | Right |
| 59 | TI TPD4E1U06 | Ratings; link opens | Right |
| 60 | TI TCAN1057A-Q1 | Sections 5.1, 5.3 | **Wrong** section, repair 6 |
| 61 | TI TCAN1042HGV-Q1, SN65HVD35 | Rating tables | Right |
| 62 | BQ76952, MA600 Rev 1.0, AS5047P | Shock rows | Right |
| 63 | TI SLAA932 | pp. 9–10: 20 mm move passed the test; link opens | Right |
| 64 | TI SLVA680 | Contents and first pages; the full file opens now | Right |
| 65 | EAO series 84 | p. 4: 15 kV plastic, 5 kV aluminium; link opens | Right |
| 66 | ESD Association parts 1, 3 | Pages, reader: 35 kV and 1.5 kV | Right |
| 67 | REV Robotics | Page, reader: 470 Ω | Right |
| 68 | Prusa forum | Thread, reader; panels were also joined to supply ground | Right |
| 69 | EP 1637050, US 12,263,900 | Pages, reader | Right |
| 70 | mayr B.8981.EN | pp. 13, 15, 19, 26; link opens | Right |
| 71 | INTORQ BFK458 | Sections 3.5 (p. 19), 7.1 (p. 59) | Right |
| 72 | Kendrion Servo Slim | pp. 10, 33, 43 | **Wrong** page, repair 7 |
| 73 | mayr B.8.1, KEB COMBISTOP 38 | Oil and grease warnings | Right |
| 74 | moteus `mechanical-setup.md` | Lines 22–32; live page | Right |
| 75 | Franka R02210 | pp. 18, 53, 54, 78 in the saved copy; link too large to fetch | Right, note |
| 76 | UR joint manual | p. 9 | Right |
| 77 | UR5e sheet | Search extract only | Right, note: add the link |
| 78 | RLS AksIM-2 issue 10 | Two humidity rows: 70 % | Right |
| 79 | TI SN74LVC1G123 | Section 5.3 | Right |
| 80 | Piotrowska and Ambat 2020 | Text search; link opens | Right |
| 81 | Joshy 2019 | Text search; link opens; the 25 % figure not re-derived | Right |
| 82 | NPL webinar 2018 | Slides 4, 28, 36, 37; link opens | Right |
| 83 | AMP, Tin Commandments | Text; link opens | Right |
| 84 | JST PH, ZH, GH; Amass XT30U, XT60W-M | Ratings and plating | Right |
| 85 | Molicel P42A, public P45B 1.2 | p. 1: charge at 0–45 °C and 0–60 °C | Right |
| 86 | Unitree G1, Go1; Beckhoff AX8000 | Pages, reader | Right |
| 87 | e-magnets UK; Materials 17, 5927 | Pages, reader | Right |
| 88 | US 4,023,655; Materials 2023 | Pages, reader: one grips more when damp, one less | Right |
| 89 | FANUC US9021873B2 | Page, reader | Right |
| 90 | x1 board file | R8 not fitted, body to ground; reset wiring | Right |
| 91 | `drv8323.*` | Gate tables exist; the loss estimate was not redone | Right |
| 92 | `signals.csv` 6 | Line | Right |
| 93 | STOPBOARD, PACKAGE, `grounds.md`, `torque.md` | Named lines | Right |
| 94 | ESD2CAN36-Q1, "unverified" | p. 5 | **Wrong**, out of date, repair 4 |
| 95 | Clemson CVEL-12-036 | [Link](https://cecas.clemson.edu/cvel/Reports/CVEL-12-036.pdf) still gives a certificate error | **Could not open** |
