# Citation audit: brakes

*2026-12-23, finished 17:20. Checks [REPORT](../brakes/REPORT.md) and [SOURCES](../brakes/SOURCES.md) as saved at 17:01. Reading and hand sums only.*

**The main advice is correctly cited.** Every maker's number in the nine findings is on the page named. The errors are one patent misread, one brake time with the wrong label, one number without a source, and several stale or loose pointers.

## Score

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 66 | 55 | 10 | 1 |

"Wrong" includes wrong page, wrong label, missing source and out of date. Only W1 and W2 touch what a source says about brakes in the report itself. No wrong entry changes a design decision.

**How each source was opened**

- **Text** = I read the PDF text or the project file directly.
- **Tool** = a web tool answered questions about the page. It can miss a sentence, so patents and web pages carry medium confidence.

## Replacement wording

**W1. Franka patent, US 11,999,056.** `REPORT.md`, "What changed after review", and `SOURCES.md`, Franka row.
- *Problem:* the text places the brake around the rotor, on the drive side or output side **of the drive device**. It does not name a side of the gear. The gear appears once, about lower loads. I asked the tool three times. Medium confidence.
- *Replace in REPORT with:* "Franka's patent puts the brake around the motor's rotor, on either side of the drive device. It does not say which side of the gear."
- *Replace in SOURCES with:* "Brake around the rotor, on the drive side or output side of the drive device. Position relative to the gear not stated".

**W2. The 90 ms in finding 3.** `REPORT.md`, "Why 45 ms".
- *Problem:* B.8981.EN p. 18 labels 90 ms "AC-side switching", not "diode". The diode statement is on p. 21: about 6 to 10 times longer than DC-side switching, so 120 to 200 ms by hand. The DC modules sheet names no brake size.
- *Replace with:* "**Why 45 ms:** mayr's 70 V spark unit is 2 to 4 times faster than a diode (no brake size given). For size 80 he prints 90 ms for *AC-side switching*, which we take as the diode time: 90 / 2 = 45 ms. His p. 21 gives a diode 6 to 10 times 20 ms, which would mean 30 to 100 ms with the unit. So 45 ms is **our choice**."

**W3. 0.0755 N·m/A has no source.** `REPORT.md`, finding 1, "Limit".
- *Problem:* it stands beside the maker's 0.083 as if both were published. It is our own estimate, `topics/BENCHDAY.md` line 79.
- *Replace with:* "we infer torque from current. The data sheet says 0.083 N·m/A. At 0.0755, the lowest value our bench plan accepts (our estimate, `topics/BENCHDAY.md`, "Torque per ampere"), the push is only 1.18 times the load."

**W4. HOLDARM tables "still empty".** `REPORT.md`, contradictions, last row.
- *Problem:* out of date. The tables are filled now. The page was saved at 17:09, after the report.
- *Replace with:* delete the row.

**W5. `STOPBOARD.md` 355.** `REPORT.md`, contradictions, row 2.
- *Problem:* that line is about hidden faults that stop the supply from being cut. It is not a rule for how often to test the brake.
- *Replace with:* "`topics/STOPBOARD.md`, "Test at every start" | Gives no interval for the brake test. Line 355 asks for a daily start test, for supply faults | Add: brake test after 8 hours or a shift at the latest".

**W6. `BENCHDAY.md` 31, 71.** `REPORT.md`, contradictions, row 4.
- *Problem:* the lines have moved. Line 31 is now step 0, and line 71 is about small joints.
- *Replace with:* "`topics/BENCHDAY.md`, step 4 (line 35) and "Brake torque" (line 89)".

**W7. Kbee application, DE 10 2015 116 609 A1.** `SOURCES.md`.
- *Problem:* the times are only in the description. The claims speak of a set dead time without a number. The description gives at least 10 ms, typically 50 to 200 ms.
- *Replace with:* "Description: a planned wait of at least 10 ms, typically 50 to 200 ms. Claims 3, 4 and 10 name a wait without a number. None if a power loss goes unnoticed (claim 1)".

**W8. Kendrion PM line.** `SOURCES.md`, background.
- *Problem:* the times are on p. 37, not p. 38.
- *Replace with:* "Kendrion PM line instructions, p. 37 (times), p. 38 (means, DC-side switching, run-in, oil), p. 21 (ends at 90 % torque) | 14 ms at 2.2 N·m and 19 ms at 3.2 N·m, means".

**W9. Beckhoff AM8000.** `SOURCES.md`, background.
- *Problem:* 8 to 20 ms holds only for the brakes up to 13 N·m. The same manual gives 40 to 50 ms from 20 N·m up.
- *Replace with:* "8 to 20 ms for holding torques of 0.6 to 13 N·m at 120 °C (PDF pp. 30 to 51), 40 to 50 ms from 20 N·m up. End point not defined (p. 26)".

**W10. SEW notes.** `SOURCES.md`, background.
- *Problem:* too strong. SEW forbids it as the *only* safety function, and speaks of helical-worm gears.
- *Replace with:* "Self-locking of helical-worm gears may not be the only safety function in hoists".

## Every citation: used in the report

| # | Citation | Claim checked | Verdict | Opened | Note |
|---:|---|---|---|---|---|
| 1 | B.8981.EN p. 13 | Torque is lost with oil, grease, water | Right | Text | |
| 2 | B.8981.EN p. 15 | Size 80: 4 N·m, "very likely", not guaranteed | Right | Text | Notes 1 and 3. Tolerance +75 % |
| 3 | B.8981.EN p. 15 | 10, 20, 30 % less above 60, 80, 100 °C | Right | Text | Note 2. Ends at 120 °C |
| 4 | B.8981.EN p. 16 | 200 J per stop, 1000 times | Right | Text | Add: up to 2500 rpm, at most 10 stops in a row |
| 5 | B.8981.EN p. 18 | 20 ms DC side, mean, ±20 %, below 1200 V | Right | Text | Text says warm brake, the table's heading says cold |
| 6 | B.8981.EN p. 18 | 90 ms as diode time | **Wrong** | Text | W2 |
| 7 | B.8981.EN p. 21 | His text implies up to 100 ms | Right | Text | 10 × 20 / 2 = 100 ms. Our sum |
| 8 | B.8981.EN p. 19 | Holding brake, not for regular stopping | Right | Text | |
| 9 | B.8981.EN p. 25 | Push up to 4 N·m allowed | Right | Text | He writes "lower tolerance limit". 4 N·m is our reading, from +75 % |
| 10 | Leaflet p. 1 | 5° plus play plus twist | Right | Text | For a brake test only |
| 11 | Leaflet p. 1 | At most 3.2 N·m | Right | Text | 4 / 1.25. It reads as a sizing rule, so "contradicts himself" is our view |
| 12 | Leaflet p. 1 | Cites the insurers for 1.3 | Right | Text | He writes a range, 1 to 1.3 |
| 13 | Leaflet p. 1 | Slow rise, hold 1 to 5 s | Right | Text | |
| 14 | DGUV p. 9, 2.2 | After 8 hours or a shift at the latest | Right | Text | Guidance for vertical machine axes |
| 15 | DGUV p. 9, 2.3 | 1.3 times the load, two brakes 1.0 each | Right | Text | |
| 16 | DGUV p. 3 and 1.6 | Drive should stop the axis | Right | Text | Add: if the risk assessment permits it |
| 17 | DGUV p. 3 | A passed static test does not prove a stop | Right | Text | It speaks of a *slightly* longer stop |
| 18 | DGUV p. 7, E3 | One tested brake, short whole-body stay, set-up mode | Right | Text | Long stays need category 3 |
| 19 | DC modules, PDF p. 11 | 70 V, 2 to 4 times faster than a diode | Right | Text | |
| 20 | B.0286002.EN p. 2 | Monitoring cannot judge torque | Right | Text | |
| 21 | B.0286002.EN pp. 4, 8, 9 | Sees the plate move, about 60 V, up to 20 ms | Right | Text | Written for ROBA-stop, not our ROBA-servostop |
| 22 | Kendrion High Torque pp. 45, 46, 48 | 20 and 25 ms maxima, mechanically closed | Right | Text | Add: DC side with varistor, coil −15 to 120 °C |
| 23 | Same manual | No value for the torque time (tc2) | Right | Text | Whole text searched: definition and figure only |
| 24 | Servostop brochure p. 10 | Lean size 80: 650 J | Right | Text | Size 70 is 550 J |
| 25 | B.8980.EN p. 15 | Size 120: 30 N·m, 2.66 kg | Right | Text | 2.66 / 0.52 = 5.1 times ours. 30 against 60 N·m |
| 26 | UR service page 5.24 | Motors stay on if a brake did not engage, also at an emergency stop | Right | Tool | Exception: when leaving backdrive the motors stay off |
| 27 | UR joint check 10.15 | 1 to 2° | Right | Tool | |
| 28 | US 11,850,736 | Toothed output brake, because a torn gear frees the arm | Right | Tool | Claims 20, 21, 24 now read too. They do not mention teeth, the description does |
| 29 | US 11,999,056 | Either side of the gear | **Wrong** | Tool | W1 |
| 30 | US 5,343,134 | 5 up to 50 pulses of 1024 | Right | Tool | 50 / 1024 × 360° = 17.6°. Preferred: 5 to 10 |
| 31 | DE 10 2015 116 609 | 10 to 200 ms, claims 3 to 5, 10 | **Wrong** | Tool | W7. "Planned wait" is right |

## Every citation: our own files

| # | Citation | Claim checked | Verdict | Note |
|---:|---|---|---|---|
| 32 | `hold.py` 25 | 0.004 rad, 3.4° at the motor | Right | 0.004 × 15 = 0.06 rad |
| 33 | `physics.py` 12, 306 to 309 | 30 N·m, 0.2 kg·m² | Right | |
| 34 | `NEEDS.md` 55 | 32 and 42 mm | Right | |
| 35 | `REVIEW.md` B | 39.4 × t², 16 and 32 mm | Right | My sum: 39.5 × t², same millimetres |
| 36 | `data.py` | 0.083 N·m/A | Right | Peak ampere, data sheet value |
| 37 | None given | 0.0755 N·m/A | **Wrong** | W3 |
| 38 | `brake.py` | 24 to 32 ms. The current pin reads nothing once the switch opens | Right | Rests on a guessed coil inductance, as the report says |
| 39 | `compare.json` | Counterweight: 287 and 28 of 300 | Right | |
| 40 | `STOPBOARD.md` 255 | Test at 17.3 N·m | Right | It says "at least" |
| 41 | `STOPBOARD.md` 355 | Brake test once per working day | **Wrong** | W5 |
| 42 | `STOPBOARD.md` 186 | 20 ms needs up to 1,200 V | Right | |
| 43 | `ARCHITECTURE.md` 93 | Same | Right | |
| 44 | `BENCHDAY.md` 31, 71 | Push to 4, pass at 3.6 N·m | **Wrong** | W6. Values right, lines stale |
| 45 | `RECOMMENDATION.md` 113 | Buy a 20 ms brake | Right | It says "buy a fast one" beside the 20 ms |
| 46 | `PROTECTION.md` 198 | Counterweight for a broken coupling | Right | |
| 47 | `HOLDARM.md` 46 to 101 | Tables empty | **Wrong** | W4 |
| 48 | `HOLDARM.md` 40 | Start of the handover | Right | |

All were read as text.

## Every citation: background list in SOURCES

| # | Citation | Claim checked | Verdict | Opened | Note |
|---:|---|---|---|---|---|
| 49 | Baek 2026 | 15 ms measured, 9 ms in the model | Right | Tool | Sections 4.5, 5.3. Ends when the plate drops, not at 90 % torque. 27 V clamp, about 0.9 N·m |
| 50 | INTORQ BFK458 | 4 N·m: 28 ms, 205 V | Right | Text | Add p. 29. Mean value |
| 51 | INTORQ BFK457 | 4 N·m: 48 ms, 205 V | Right | Text | Add p. 19. Mean value |
| 52 | Kendrion PM p. 38 | 14 and 19 ms | **Wrong** | Text | W8 |
| 53 | Beckhoff AM8000 4.9.1 | 8 to 20 ms | **Wrong** | Text | W9 |
| 54 | Nidec Digitax SF | At most 50 and 70 ms | Right | Text | Add p. 11, 1.27 and 2.39 N·m |
| 55 | Lenze 20033476 | Diode: 6 to 10 times | Right | Tool | |
| 56 | Machine Design 2000 | 28 against 8 ms | Right | Tool | |
| 57 | Blumenthal 2022 | Heat closes the brake sooner | **Could not open** | - | Only the abstract. It gives no time. Keep "unverified" beside it |
| 58 | Siemens S120, 06/2020 | Built-in push test | Right | Text | Add pp. 68, 144 |
| 59 | Lenze i950 | Built-in push test | Right | Tool | |
| 60 | US 10,994,412 | Coil current shows the plate moving | Right | Tool | |
| 61 | US 11,869,713 | Same | Right | Tool | Uses voltage as well |
| 62 | Crane brake paper | Damp changes friction | Right | Text | Read through PubMed, [DOI](https://doi.org/10.3390/ma15196549). Largest single effect, 35.6 % of the variation |
| 63 | Hawthorne 1990 p. 232 | Fell to about 20 % | Right | Text | Of the run-in value, in vacuum, asbestos lining |
| 64 | Franka Production 3 p. 22 | Arm sinks a few centimetres | Right | Text | When power is cut |
| 65 | Plooij 2015 | Toothed locks hard to open under load | Right | Text | PDF p. 7. The file now opens, so "could not open it" can go |
| 66 | SEW notes | Self-locking is not a brake in hoists | **Wrong** | Tool | W10 |

## Links

- **Add two missing links.** Both files match our local copies byte for byte:
  - [B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf)
  - [B.8980.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-classic/b.8980.en_23-11-2023.pdf)
- **Better link for the brochure.** The cited one works, but sits on an event platform. The maker's own copy, [P.898000](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop/p_898000_v06_en_05_10_2023.pdf), also gives 650 J on p. 10.
- **Match our local copies byte for byte:** leaflet, DGUV, DC modules (a reseller's copy), brake checker, Kendrion High Torque, brochure, Siemens.
- **NASA:** the link forwards to a storage address that expires. Keep the link as cited.
- **Not tested:** the PM line, Digitax and Beckhoff have no link in SOURCES. I read the local copies.

## Rules

- **Confidential:** a word search for confidential, preliminary and not-for-distribution marks found none in the makers' and insurers' PDFs I read as text. Marks inside pictures would be missed.
- **Quotes:** the reports quote only a few words per source. All are under 15 words.
- **Privacy:** no names of the owner and no home paths in either file.

## What this audit does not cover

- The four detailed files, the second reviews, and the UR handbook PDF 5.22.
- Whether the sources are right, or whether our simulations are.
- Hand sums, except where the table shows one.
- DGUV table 3, whose tick marks do not survive as text.
