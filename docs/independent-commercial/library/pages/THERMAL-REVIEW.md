# Review of the proposed corrections in THERMAL.md

**Do not paste the draft as it stands. Of its 36 proposed texts, 17 can go in as written and 19 need other words. None needs dropping, and no edit card touches these four pages.** Three faults matter most: two texts give the wrong reason for the famous "1% left", one text breaks a test, and one false sentence about 14:1 was left standing.

*2026-12-23. A review of [the draft](THERMAL.md), which corrects [THERMAL](../../topics/THERMAL.md), [GEARING](../../topics/GEARING.md), [EVIDENCE-MOTORS](../../EVIDENCE-MOTORS.md) and [EVIDENCE-MECHANICS](../../EVIDENCE-MECHANICS.md). Reading and hand sums only. Tests were read, not run. All project numbers are simulation or estimates.*

**How to read this.** *Keep*: use the draft's words. *Reword*: use the words here. Search for the old text, never the line number. Links inside quoted new text are written for the page they go into.

**Words.** *Motor drag*: torque lost inside the motor. *Bad day*: motor 10% weak, 30% more winding resistance, twice the gear friction. *Eased*: motor torque lowered after a stop until it carries only the load. *Guess*: the drive's own estimate of its hottest switch.

## Faults to fix before anything is applied

1. **The 1% at 15:1 is a battery-voltage margin, not a heat margin (T6, G3).** The draft says that the 1% "left out" motor drag. The stored row says otherwise: 15:1, two stages, bad day, least margin 0.01, limit "battery voltage for speed" (`studies/legratio/points.csv`). That speed check already counts drag. Drag was left out of the *standing heat* margin, which was 3.5% (21.0 A allowed, 20.3 A needed). With drag it becomes 0 to −7%. The conclusion stands; the reason was wrong.
2. **M5 breaks a test if pasted literally.** It writes "[Package]," without the link. Line 44 holds the only `PACKAGE.md` and the only `14:1` in EVIDENCE-MOTORS. `test_documents.py` (`test_the_working_gear_ratio_is_named_where_a_lower_one_is_argued`) needs both.
3. **THERMAL line 5 keeps a sentence that the draft itself refutes.** "A 14:1 gear passes only with one-stage friction" is false once drag counts (G2, G5). T6 skips it with "...".
4. **The MAD8318 verdict ignores a newer vote (G2).** The [motor count](../followup/motor-choice-COUNT.md), change 4, 3 of 3, notes 15 mΩ beside 20.8 mΩ for this motor. By hand, 15 mΩ turns 125 °C into about 96 °C. So "fails" holds only at 20.8 mΩ.
5. **Some quotes stop in mid-sentence.** T3, T6, T8 and T17 would leave a doubled or broken sentence. Whole replacements are below.
6. **The 60 A note is missing under two tables:** the gear table, and in useful form the warmest-air table. One note for the whole page is shorter and safer than four copies.

## Does the old text still stand?

**Yes.** I searched for a quoted piece of nearly every row. Each stands once, apart from "passes, 107 °C", which rightly stands twice (two M8325s rows).

## Tests that read these pages

| Test | What it needs | Effect |
|---|---|---|
| `test_thermal.py`, `test_the_document_quotes_these_results` | The five rows of THERMAL's main table, character for character | Safe: every correction there is a note below the table. Do not edit the cells |
| `test_documents.py`, gear ratio test | `14:1` and `PACKAGE.md` in THERMAL, GEARING and EVIDENCE-MOTORS | Safe with the words here. M5 as drafted fails |
| `test_documents.py`, link test | Every local link and section exists | Safe if no heading changes. `library/` paths need `../library/` from `topics/` |

Other programs name these pages only in comments or source notes.

## topics/THERMAL.md

| # | Verdict | Reason, and exact words if changed |
|---|---|---|
| T1 | **Keep** | `blind.json` and all 56 stored angles agree. The maker's figure also contains a safety margin, so the 30% is not a clean error |
| T2 | **Reword** | Figures match. The limit must be named: "At the delivered 120 A limit, in the pessimistic case, which is probably too harsh, both pad rows reach a simulated 176 °C after 2 s, and the plain fan 172 °C. The switch's limit is 150 °C. The finned sink with fan reaches 128 °C, and the tape to a 40 °C housing 108 °C. So the amps alone do not rank these coolers." |
| T3 | **Reword** | Whole line 3 below |
| T4 | **Reword** | Joined with T6, because both change line 5. The crossing near 8.7:1 stands |
| T5 | **Keep** | The formula in `bldc_servo_control.h:1021-1030` gives 125.7 and 115 °C |
| T6 | **Reword** | Faults 1 and 3. Whole line 5 below |
| T7 | **Keep** | 3.69 W × 1.42 × 1.2 K/W = 6.3 °C. A note only; the test compares the cells |
| T8 | **Reword** | Whole bullet below. The newest heat page plans on a lower figure at our settings |
| T9 | **Reword** | Add the missing 60 A note: "Pessimistic junctions above 150 °C pass the part's limit, although the drive allows the current. By this measure 11:1 is the first ratio here that stays below it for 2 s. The table uses the delivered 120 A limit. With our 60 A limit, by hand, the pessimistic 200 ms pulse is also cut at 8.5:1, and the expected 2 s pulse is cut slightly at 9:1. From 10:1 up nothing changes." |
| T10 | **Keep** | 1.5 × 0.024 Ω × 900 A² = 32.4 W, and 43 W at 110 °C. Replace the whole sentence, up to "in the drive." |
| T11 | **Reword** | The direction was missing: "Our model also gave the custom stage about 5% too little cooling area. That is worth about 2 °C at 30 A, in the custom stage's favour." |
| T12 | **Keep** | 30.83 − 29.60 = 1.23 K |
| T13 | **Keep** | |
| T14 | **Reword** | A bench step must carry its status: "For this test keep the delivered 120 A limit, and wait a few minutes after power-up. Then a cut within 200 ms at 33.6 V, 15 kHz and 40 °C air would prove both our cases wrong. This is a proposal, not an approved procedure." |
| T15 | **Keep** | Read in `moteus_hw.cc:594-603` |
| T16 | **Keep** | Change log, 1.2.0 |
| T17 | **Reword** | One page note and one bullet, below. Leave out the note under each table |

**T3, whole line 3:**

> **With its $32 fan, a moteus x1 holds 30 A at standstill in 40 °C air at 24 to 37.8 V. At the drive's delivered 120 A limit it then gives 60 A for 200 ms in our expected case. In our pessimistic case it still does so up to 33.6 V. At 37.8 V that case gives 55 to 60 A: undecided, because the margin is smaller than our cell-size error.** With the 60 A limit on our [settings list](PACKAGE.md) the drive cuts earlier. By hand, the full pulse then passes in both cases only at 24 V. At 37.8 V the expected case gives about 57 A, and the pessimistic case much less. All of this is simulation or hand sums. Nothing was measured.

**T4 and T6, whole line 5:**

> **The cheapest fix is a little more gearing, not a new board.** For the drive's heat in the 200 ms pulse, 8.5:1 is enough at 37.8 V and the delivered 120 A limit. With our 60 A limit use 9:1, by hand. **The motor needs more.** On a bad day with a real two-stage gear, 15:1 had 1% of battery voltage and 3.5% of standing heat to spare. The heat figure left out the motor's own drag at rest. With drag it is 0 to 7% short, by hand, unless the torque is eased after a stop. If the motor cools worse than we guess, it is short by far more. A 14:1 gear passed only with one-stage friction, and with drag it probably fails too. With one stage, and a motor that carries only the load at rest, 11.5:1 to 16:1 passes ([Package](PACKAGE.md)). On expected values 10:1 was enough without drag. With drag it takes up to about 10.7:1 with one stage, or 11:1 with two, by hand. For the leg, `[start at 15:1](LEGRATIO.md)`. If the joint must push for 2 seconds while stalled, plan on 11:1 for the drive.

**T8, whole bullet:**

> - **Longest stalled hold at 37.8 V and 15 kHz: 42 A expected, 34 A pessimistic** at the delivered limit, with junctions near 131 and 145 °C by hand. With our 60 A limit, about 40 and 32 A by hand. At the 20 kHz on our settings list, about 36 and 28 A, so `[plan on about 31 A](../library/followup/drive-heat-again.md)`. A comment in the maker's code gives 36 A with a fan, or 32 A with a more cautious constant, but no voltage, switching rate or air temperature. It is mild evidence that our expected case is optimistic.

**T17, page note, after the last bullet of "Terms":**

> **Current limit.** Every table on this page uses the drive's delivered 120 A limit and, unless it says otherwise, 15 kHz. Our [settings list](PACKAGE.md) says 60 A. The drive then starts to cut a 60 A pulse at a guess of 115 °C, not 126 °C. By hand, that lowers the 37.8 V row of the warmest-air table by about 10 °C, to about 39 and 29 °C. The tables must be run again. At 15:1 the pulse stays clear of either limit, by hand.

*Check:* the stored guess rises 1.16 °C per degree of air in the expected case (98.4 °C at 25 °C air, 115.8 at 40) and 1.11 in the pessimistic one (110.6, and 127.3 uncut). So 115 °C falls at about 39 and 29 °C air.

**T17, the finned-sink bullet:**

> - **At the delivered limit, a finned sink under the fan passes 200 ms in both cases**, but only up to 41 °C air in the pessimistic one. It keeps the pessimistic junction at 113 °C in that pulse. With our 60 A limit it is cut in both, by hand only to about 56 A in the expected case. Of the coolers in this table, only tape to a 40 °C housing, or the fan with a pad to one, then keeps the full pulse in both cases.

## topics/GEARING.md

**I repeated the draft's heat sums from `front.py`; they are right.** Example, M8325s at 14:1 on a bad day: 21.43 ÷ 14 = 1.53 N·m, 20.6 A, 107 °C. With 0.056, 0.102 and 0.165 N·m of drag it gives 113, 119 and 127 °C.

| # | Verdict | Reason, and exact words if changed |
|---|---|---|
| G1 | **Keep** | The paper was opened again: the constant was calculated from the cable maker's stiffness |
| G2 | **Reword** | M8325s rows: keep the draft's words. MAD8318 row, fault 4: "passed at 106 °C without the motor's own drag; with it, by hand, about 125 °C at 20.8 mΩ, which **fails** unless eased, or about 96 °C at the 15 mΩ that the same drive maker also prints" |
| G3 | **Reword** | Fault 1: "At 15:1 it passes by 1% on battery voltage, which counts as zero. Its standing heat passed by 3.5% before the motor's own drag was counted. With drag it is 0 to 7% short, by hand, unless the torque is eased." |
| G4 | **Reword** | The range left out the smallest measured drag. Under the table: "This table leaves out the motor's own drag at rest. By hand, for heat alone and one gear stage, drag of 0.056 to 0.165 N·m moves the factor-2 column to 10.1:1 to 10.7:1 on printed values and 14.3:1 to 15.4:1 on a bad day." Keep the change to "a harsh reading, though it omits the motor's own drag" |
| G5 | **Reword** | A real 15:1 has two stages: "Its passing range was 14:1 to 15:1 on a bad day with one-stage friction, before the motor's own drag at rest was counted. With drag, by hand, only 15:1 may be left, and only below about 0.13 N·m of drag. A real 15:1 gear has two stages, and there it is 0 to 7% short. The range is 11.5:1 to 16:1 if the motor carries only the load at rest and the gear has one stage." |
| G6 | **Reword** | Calling 2 "the harsh end" may comfort too much. [Prior art 3](../guide/prior-3.md) shows that the total cooling matters more: "We now use 2, the harsh end for sharing heat between phases. A two-part heat model of other motors gives 1.1 to 1.6, and nearer 2 when the case is well cooled. Nobody has published it for this motor. How well the whole motor cools matters more, and is not published either." |
| G7 | **Reword** | Keep the draft's sentence; it respects the [heat vote](../heat/SECOND.md) that 5% is no design input. Its line still claims a bad-day pass, and M5 only mentions that. Also replace "In [Package](PACKAGE.md) a 5% loss passes, but" with "In [Package](PACKAGE.md) a 5% loss passed before the motor's own drag at rest was counted, but" |
| G8 | **Keep** | 191 and 132 °C repeat |
| G9 | **Reword** | Say what was counted: "All pass counts leave out the motor's own drag while standing; the moving checks include it. Some joints would fail with it, for bought and perfect drives alike. The counts must be run again." |

*Check of G4:* the winding reaches 110 °C at 23.95 A on printed values (1.971 N·m) and 21.0 A on a bad day (1.559 N·m). Ratio = 19.35 ÷ (1.971 − drag), or 21.43 ÷ (1.559 − drag). With two stages, 19.94 and 22.61 replace the first numbers: 10.4:1 to 11:1, and 15:1 to 16.2:1.

## EVIDENCE-MOTORS.md

| # | Verdict | Reason, and exact words if changed |
|---|---|---|
| M1 | **Keep** | Replace only "we found no measurement of that motor" |
| M2 | **Keep** | 1.02 ÷ 0.30 = 3.4 and 1.58 ÷ 0.21 = 7.5 |
| M3 | **Keep** | 258 A gives about 5% loss at 57.83 A; 91 to 102 A gives 24 to 29% |
| M4 | **Keep** | |
| M5 | **Reword** | Fault 2. Keep the link: "`[Package](topics/PACKAGE.md)`, sized at 14:1, passed with 5% before the motor's own drag at rest was counted, and fails its bad day with 21–25%." |

## EVIDENCE-MECHANICS.md

| # | Verdict | Reason, and exact words if changed |
|---|---|---|
| C1 | **Reword** | True: the paper was opened again. But the sentence before ends in "the 20 mA limit", so "That limit" points at the wrong thing. Begin with: "The 0.39 N·m comes from the data used for the fit, after a 2 Hz filter." Keep the rest |
| C2 | **Keep** | 0.0965 ÷ 0.0809 = 1.19 |
| C3 | **Keep** | 17.3 ÷ 19.97 = 87% |
| C4 | **Reword** | Name the gear: "0.15° measured on an AK80-9; one user reports about 2.0° on new kit gears with two 5:1 stages". Verdict words as drafted |
| C5 | **Keep** | √(243 ÷ 21,762) × 175 Hz = 18.5 Hz |

## Clashes with cards and other pages

- **Edit cards:** none edits these pages. [Card 12](../guide/apply/win-12.md) names THERMAL and GEARING only to say "No edit".
- **Same fact elsewhere:** the words above agree with [CLAIMS-REVIEW](CLAIMS-REVIEW.md) C2 (57 A, 8.7:1) and with [PACKAGE-REVIEW](PACKAGE-REVIEW.md) lines 3 and 22 (no ratio shown to pass a bad day). Apply them together, or the pages will disagree.
- **Settled mistakes:** none comes back. The 5% torque loss stays a guess.

## What this review does not cover

- Nothing was run. The 60 A figures are hand scaling from 120 A runs.
- The draft's "still stand" lists were not rechecked, except where a sum above uses them.
- Not opened again: the forum posts, the student paper, arXiv 2404.05039, 2510.07197 and 2611.24142. The library audits read the last two.
- Motor drag may be partly counted twice, because the gear friction came from a whole actuator. That would soften every "with drag" figure.
