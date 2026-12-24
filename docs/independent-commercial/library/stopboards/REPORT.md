# Our two stop boards: draw neither yet

*2026-12-23, corrected after a [second review](SECOND.md) and a [citation audit](../audit/stopboards.md). Reading and hand sums only. Nothing was built or measured. Project numbers are our simulation or estimates.*

**1. The comparison behind our advice has a hole.** The fault "output stage ignores off" was planted with strength zero, so the stage was never deaf. Repair that before choosing between relay and boards.

**2. A small board without a processor is a candidate to simulate, no more.** Nobody has simulated it.

**3. The supply-cutting board stays on paper.** Its driver chip, start-up supply and precharge rule are open.

Details: [watching](watching.md), [cutting](cutting.md), [relay](relay.md), [against](against.md), [REVIEW](REVIEW.md), [SOURCES](SOURCES.md). **Where they differ, use this page.**

**Words.** *Health wire*: the drive flips it at every healthy control step. *Shunt*: a small resistor that measures current. *Precharge*: filling the drives' capacitors slowly. *Handover*: the drive lowers its torque slowly while checking that the brake holds.

## What it changes in our design

Findings 1 to 9 stand. 10 and 11 fell.

- **First:** plant the missing fault with value 1. Send "stop" after a handover. Count "motor off" separately (1, 2).
- **Logic board:** 3, 8, 9. **Cutting board, before it is drawn:** 4 to 7.

## Findings

**1. "Output stage ignores off" was never deaf in the fault tables.**
- Value: the list plants it with value 0, which the code reads as "not deaf". With the relay alone, its "strong wrong voltage" runs ended in 0.15 to 0.38 ms. A deaf stage could not do that.
- Reach: 14 of 154 comparison runs, and three faults of the 16-machine table.
- Source: `joint/cases/faults.py`, `level1.py`, `more.cpp`, `layers-moving-selection.json`.
- Code reading. Confidence: high.
- File: VIRTUALJOINT, RECOMMENDATION 44, STATUS 142.

**2. The simulated relay closed the brake, but in 28 of 154 runs the motor stayed on.**
- Value: four faults, seven machines. The modelled robot computer never says "stop". By reasoning, a bus "stop" should leave 7.
- With finding 1 repaired: up to 21 by hand (7 frozen, 14 deaf). In 7 of them the motor probably beats the brake.
- A blind "stop" is wrong too. With a dead brake it dropped 18 of 20 simulated arms, the handover 5.
- Our boards may miss a deaf stage: the pulses end after a planned stop, so the rules do not reset.
- Source: same JSON; `host.py`; `studies/stopspec/walk.py` 94–98; HOLDARM 6.
- Our simulation, code reading, estimate. Confidence: high for 28, medium for the rest.
- File: VIRTUALJOINT 12, 194, 200.

**3. The health timer restarts on one edge direction only.**
- Value: useful edges come every 133 µs at the x1's default 15 kHz, 100 µs at our joint's 20 kHz. By hand the longest healthy wait at 15 kHz is about 170 µs, 206 at most. Our timer may act at 170.
- New value: 47 kΩ and 10 nF, or 0.44 to 0.55 ms by hand. It forgives three skipped steps (206 + 3 × 67 = 407 µs) and costs about 1.2 mm of hand travel.
- Raise the program's own 230 µs limit to about 0.5 ms too, or the gain is lost.
- Source: [TI SCES586E](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) p. 7 and table 7-1, p. 13; health-wire patch 0002; `stopboard.c` 17.
- Maker's specification, code reading, estimate. Confidence: high for the edge, medium for times.
- File: STOPBOARD 280, 312; `limits.json`; `boards.py`.

**4. Filters on all four fast pins of the TPS48111 are allowed, but not as our table lists them.** Drop that repair, and simulate another driver.
- Value: the chip allows 60 V/µs, and ±0.3 V between its sense pins. Unequal filters turn a 16.2 V jump into 0.20 V as listed, about 0.7 V with normal tolerances. The trip is 0.04 V.
- Alternatives: TPS4800, TPS4810 and TPS4813 print no speed limit and allow −1 to 100 V there. They open in about 4 µs, not 1.6, and lack the current output our rules need. TPS4816 has it, but allows only −0.3 to 0.4 V.
- Source: [SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf) pp. 7, 37–39; [SLUSEW1C](https://www.ti.com/lit/ds/symlink/tps4810-q1.pdf) section 5.1; [silicon](../switch/silicon.md) for the other chips; [REVIEW](REVIEW.md) 11 and 92–93 for the 0.20 and 0.7 V.
- Maker's specification, estimate. Confidence: high for ratings, medium for voltages; a missing limit proves nothing.
- File: SHORT 138, LATEST 103, ARCHITECTURE 139.

**5. The shunt's inductance is missing from our short-circuit model, and the parts list has the wrong shunt.**
- Value: 378 A/µs (0.1 µH of wire) × 3 nH = 1.13 V, against 0.3 V allowed. 3 nH is the maker's upper limit for the listed part. Two in parallel may halve it.
- Also: at 35 mV the listed 0.5 mΩ part trips at 70 A, below the 77 A healthy peak. Fit two side by side for the design's 0.25 mΩ.
- Source: [Bourns CSS2H-3920](https://www.bourns.com/docs/Product-Datasheets/CSS2H-3920.pdf) p. 1; `studies/short/branch.py`; `supervisor_bom.csv` 4.
- Maker's specification, estimate, code reading. Confidence: high that it is missing, medium for size.
- File: SHORT 120, STOPBOARD 228.

**6. A short does not switch off precharge.** Our program also keeps it on in normal running. Order it only while charging.
- Value: 37.8 V ÷ 15 Ω = 2.5 A keeps flowing, 95 W in the resistor.
- Source: SLUSEE5E p. 23, note; `stopboard.c` 217. Maker's specification, code reading, estimate. Confidence: high.
- File: STOPBOARD 240, BOARDFIRMWARE.

**7. As drawn, the cutting board cannot start itself.**
- Value: its 24 V comes after the contactor it must close.
- Change: feed only contactor coil and logic ahead of the contactor, through a fuse. The brake supply stays behind it, so a dropped contactor still closes the brakes.
- Source: STOPBOARD 34–36 and 234; `supervisor_bom.csv` 16 disagrees with 234. Reading our drawing. Confidence: medium; a separate supply may be meant.
- File: STOPBOARD.

**8. The MA600 angle chip sends no angle pulses as delivered.**
- Value: factory setting 000 has no pulse pin; 001, 010 and 111 have. The pulse rate of its successor, the MA600A, as delivered: **unverified**.
- Change: program each chip, read it back, and refuse to start without pulses.
- Source: MPS MA600 Rev 1.0 tables 10, 24, 29. Maker's specification. Confidence: high.
- File: STOPBOARD 71, 328; BOARDFIRMWARE.

**9. One angle wire touching the battery may kill the processor that guards four joints.**
- Value: 37.8 V against 4.0 V on some pins; no resistor or clamp listed.
- Change: resistor **and** clamp on every wire that leaves the board. Add no capacitor on the angle wire.
- Source: ST DS12288 table 14. Maker's specification, estimate. Confidence: medium; nothing is drawn.
- File: STOPBOARD 71, 220.

**10. FALLEN: more reserve in the 24 V supply, second brake diode.** One joint takes 2.5 A. For four, shift the brake pulses in the program.
- Facts kept: one opening and three held brakes take 3.3 A. The LM5013 lists 3.0 A nominal, 3.5 A maximum. If diode D5 opens, Q5 absorbs roughly 0.1 J a pulse; 0.04 J is rated, under other conditions.
- Source: SNVSCB3 p. 6; TPS1H200A-Q1 pp. 4–5. Estimate. Confidence: medium.

**11. FALLEN: a bought brake module instead of our brake drive.** It has no stop memory or reset. It stays a bench part.
- Facts kept: mayr ROBA-switch 24 V, 5 A (up to 45 °C; 2.5 A at 70 °C); our coil needs 2.5 A. Holding voltage ±20 %: 6.4 to 9.6 V at the 8 V setting. It must not be the only safety disconnection.
- Source: mayr B.0181002.EN pp. 2–5. Maker's specification. Confidence: high.

## Contradictions with our pages

| File, line | It says | Evidence |
|---|---|---|
| STOPBOARD 312 | "restarts on every edge" | One direction (3) |
| SHORT 138, LATEST 103, ARCHITECTURE 139 | Filter helps the supply pin only | TI draws them on sense pins, against noise (4) |
| VIRTUALJOINT 12, 194; RECOMMENDATION 44; STATUS 142 | "Plain relay" | Ideal 0.23 ms timer, our full brake drive |
| VIRTUALJOINT 200 | Relay "cannot do a planned stop" | It closes the brake (2) |
| STOPBOARD 71, 328 | MA600 gives 1 kHz pulses | Only once programmed (8) |
| STOPBOARD 255 | Brake test at 17.3 N·m | DGUV guidance: 1.3 times, 22.5 N·m, arm supported |

## What remains unknown

Cards A and D, and whether the timer-chip chain also ends precharge.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question and method | By hand | Would change our minds | Load, priority |
|---|---|---|---|
| **A.** Which guard is enough? Relay, small board (reset after 3 and 45 ms, broken health wire), both boards. Fault at 1, "stop" after handover, fuse modelled | Relay: up to 21 never off | Under 5 | heavy, 1 |
| **B.** Is 0.5 ms long enough? Times between rising health edges, 15 and 20 kHz | 170 µs longest | Over 0.4 ms | light if stored, 1 |
| **C.** Which driver survives a hard short? TPS4800 or TPS4810, TPS4816, filtered TPS48111; shunt 0.2 to 3 nH | up to 1.13 V at the shunt | TPS48111 inside all limits | light, 2 |
| **D.** When does the brake let go? Brake alone on a bench, hot coil | Well under 7 V | Above 6.4 V | hardware, 2 |

## Corrected after the citation audit

- **8:** everything from the MA600A sheet is removed, here and in the whole folder. The sheet is marked confidential.
- **5, card C:** the listed shunt is the CSS2H-3920, below 3 nH. The voltage rises to 1.13 V.
- **7:** the source is STOPBOARD 34–36 and 234, not 249.
- **4:** the 0.20 and 0.7 V come from REVIEW, not from silicon.
- **10, 11:** page range and heat limit added.
- **After the second review:** 10 and 11 fell. 1, 2, 3, 4, 6, 7, 8 and 9 have new wording. The small board is no longer called the leading candidate.
- **Rejected:** no correction. But the audit could not open the GV24 and Eaton 1025 (December 2016) sheets. Copies in the project's raw data confirm both ratings.
- **Withdrawn earlier:** the four-filter table as a repair; 22.6 kΩ with 10 nF; "any edge restarts it" (watching 28).
