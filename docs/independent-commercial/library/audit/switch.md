# Citation audit: switch

*2026-12-23. Every source behind [REPORT](../switch/REPORT.md) and [SOURCES](../switch/SOURCES.md) was opened again where possible. Reading and hand sums only; nothing was run or measured.*

**The datasheet ratings hold. The weak spot is our own page WHOLELEG: it was rewritten at 17:05 today, so three line numbers now point at the wrong text, and one of them never described a shorted drive.**

**Score: 93 citations checked. 82 right (6 of them need a condition added), 9 wrong, 2 could not be opened.** Two of the nine wrong rows, 9 and 47, are the same slip in both files.

- **Right** means the source exists and says it, for the same part, revision, units and conditions. "Right, note" means correct, but a condition should be added.
- **Wrong** means wrong page, line, equation, or a source that does not support the sentence. No wrong *rating* was found.
- **Versions:** the five TI sheets used in the report were fetched again from ti.com today. All five revision letters match.
- **Confidential:** no source used in REPORT or SOURCES is marked confidential. One detailed file uses a marked sheet: see repair 9.
- **Privacy:** no home paths, personal names or long quotes in the two files.
- **Not covered:** project line numbers can move again, because other sessions are editing those pages. Links read through a page-to-text tool are marked "reader". The detailed files were checked only where SOURCES lists their source.

## Repairs, most important first

**1. REPORT finding 4, WHOLELEG 123.** The line is now 217. It describes a knee drive *frozen at full voltage, with its watchdog dead and its reset lead broken*. That is not a drive that shorts the battery. Replace the second bullet with:

> - No run of ours covers a drive that shorts the battery. The nearest case is a knee drive frozen at full voltage, with a dead watchdog and a broken reset lead (WHOLELEG 217, first round). It opened the branch trip in under 1 ms, and 4 of 12 legs fell. A fuse per drive is too slow to protect a transistor (SHORT 122).

Change its file line to: `File: SHORT 121–122; WHOLELEG 217.`

**2. REPORT, contradictions table, "STOPBOARD 177" row, WHOLELEG 127.** Line 127 is now a table header. The rule is in lines 223 to 225, and it has changed: the cut now follows every reset, one second later. Replace the last cell with:

> A loaded joint moves until its brake grips. WHOLELEG 223–225 leaves the branch on at first, then cuts it one second after any reset

**3. REPORT, "What it changes", item 1.** It leaves out that second half. Replace with:

> 1. Normal joint stop: brake, reset, leave the branch on at first (1). WHOLELEG 225 then cuts it one second after any reset. That was simulated for one leg with half the body only.

**4. REPORT finding 2, file line, WHOLELEG 130.** The old rule "cut only if current still flows into the drive" is gone from that page. Replace with:

> - File: STOPBOARD 177. WHOLELEG has already dropped its current rule (now lines 71 and 225).

**5. REPORT finding 2, source line.** The 0.21 A has no source for its inputs, and 0.5 mΩ is not our present resistor. Replace the value and source bullets with:

> - Value: holding 17.3 N·m takes about 0.21 A from 37.8 V, plus the board's own use. Our switch chip's current reading may be off by ±200 µV. That is ±0.8 A at the heavy branch's 0.25 mΩ, or ±0.4 A at the 0.5 mΩ we assume for a joint switch. A drive that brakes wrongly sends current *out*.
> - Source: [TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf) p. 9; STOPBOARD 228; 13.9 A from `studies/legratio/points.csv` (M8325s, 15:1, load only); 0.0271 Ω from `joint/outside/data.py` 21. 1.5 × 13.9² × 0.0271 Ω = 7.9 W. Maker's specification, estimate. Confidence: high for the offset, medium for 0.21 A.

Keep the bullet "Better, untested" between them.

**6. REPORT finding 5, 13.8 µs per nF.** That figure is TI's equation 6, for the *retry* circuit. The latch has its own equation, number 8 (pp. 18–19). By hand, with 100 kΩ and TI's 80 µA: 100 kΩ × 1 nF × ln(1 / (1 − 1.1 V / 8 V)) = 14.8 µs. With the table's typical 87 µA it is 13.5 µs. Replace in the table and in the bullet below it:

> 4 µs only with the timer pin *open*. TI's latch puts a capacitor there: about 14 to 15 µs per nF (equation 8)

> - By hand, 1 nF means about 18 to 19 µs. That gives about 1,150 to 1,200 A at 0.5 µH, for a stiff supply of 12.5 mΩ in all and a trip near 98 A. Two transistors allow 800 A, for pulses up to 100 µs (SLPS414B p. 1).

**7. REPORT finding 5, 0.2 µs for the eFuses.** The value is right but is not on pp. 6–7. It is 214 ns *typical*, with no maximum printed. Replace the two references with:

> [SLVSHA1D](https://www.ti.com/lit/ds/symlink/tps1685.pdf) pp. 6–7, 11; [SLVSHO1B](https://www.ti.com/lit/ds/symlink/tps1689.pdf) pp. 6–7, 12

and write "0.2 µs typical" in the table.

**8. SOURCES, three rows.**

- TPS4800-Q1, "Supports": replace "latch circuit, equations 6 and 7" with "retry (equations 6 and 7), latch circuit (equation 8)".
- Sensata GV24, "Where": replace "p. 1" with "pp. 1–2". The 3,000 A is on p. 1, the 12 ms release time on p. 2.
- Project pages: delete "LATEST" and "RESETSTOP". The report names no line in either. Replace "lines named in the report" with "lines named in the report; WHOLELEG as rewritten at 17:05".

**9. Outside the two files, but it blocks publishing: `mechanical.md` line 162 and its source table, line 236.** The Sensata STPS500 sheet carries "proprietary and confidential" on its drawings and was taken from a reseller. We hold no copy posted by the maker itself, and did not search for one. Delete line 162 and the row at line 236. Nothing else depends on the figure given there.

## Every citation

"Local" means the stored copy was read page by page. "Live" means the public link was also opened today.

### REPORT: makers and other outside sources

| # | Finding | Citation | What was checked | Verdict |
|---:|---|---|---|---|
| 1 | 2 | TI SLUSEE5E p. 9 | Offset ±200 µV, input to monitor output. Local, live | Right |
| 2 | 2 | Inputs of 0.21 A | 13.9 A and 27.1 mΩ carry no source | **Wrong**, repair 5 |
| 3 | 3 | TI SLPS414B p. 3 | Body diode 0.8 V typical, 1 V max at 17 A. Local, live | Right |
| 4 | 5 | SLUSEE5E p. 7 | 60 V/µs, absolute maximum, VS, CS+, CS−, ISCP | Right |
| 5 | 5 | SLUSEE5E p. 10 | 1.6 µs max, 1.16 typical, TPS48111 only, 47 nF. This is until the gate is pulled low | Right |
| 6 | 5 | SLUSEE5E p. 25 | Latch by the same resistor; the short-circuit delay stays 1.2 µs in the text | Right |
| 7 | 5 | SLUSEZ1B p. 5 | No slew limit printed; the whole sheet was searched. Local, live | Right |
| 8 | 5 | SLUSEZ1B p. 7 | 4 µs with "C(TMR) = Open", 47 nF | Right |
| 9 | 5 | SLUSEZ1B pp. 17–19 | 13.8 µs per nF is the retry equation, not the latch | **Wrong**, repair 6 |
| 10 | 5 | SLVSHA1D pp. 6–7 | 500 V/µs absolute; 100 recommended at hot plug; output at most input + 0.3 V. Local, live | Right |
| 11 | 5 | SLVSHO1B pp. 6–7 | 100 V/µs recommended; output at most input + 0.3 V. Local, live | Right |
| 12 | 5 | SLVSHA1D, SLVSHO1B pp. 6–7 for 0.2 µs | It is on pp. 11 and 12 | **Wrong**, repair 7 |
| 13 | 5 | 800 A for two transistors | 400 A each, up to 100 µs, SLPS414B p. 1. No page given in the finding | Right, note: repair 6 |
| 14 | 8 | mjbots launch post | 100 A trip, 4,000 µF, 10–54 V. Reader | Right |
| 15 | 8 | mjbots README | 10–54 V, 45 A steady, 4,000 µF, Apache 2.0; no opening time. Reader | Right |
| 16 | 8 | MAB power stage | 10–54 V, 50 A, bus command, no opening time. The 10 mF holds only once it is fully on, about 60 ms after enabling. Reader | Right, note: add "once fully on" |
| 17 | 9 | Omron G9EN-1 pp. 1–2 | 140 g, 5 W, malfunction vibration 44.1 m/s². Local copy | Right, but the Farnell link did not answer in two tries |
| 18 | 10 | WPI report pp. 11–12 | 3 A fuse "in series with each connection": 12 connections, 10 of them motors. Page 28 says the newly added parts could not be mounted. Live | Right, note: write "a 3 A fuse for each connection; the new parts were not all mounted" |

### REPORT: project files

| # | Finding | Citation | What was checked | Verdict |
|---:|---|---|---|---|
| 19 | 1 | `robotstop/plant.cpp` 18–32 | Lines 21–22: off at 3.5 or 12 ms, cut at 13 or 21 ms. Line 18 skips the struck joint | Right |
| 20 | 1, 8–10 | ROBOTSTOP 128 | "Not designed or priced" | Right |
| 21 | 1 | RECOMMENDATION 72 | Same statement | Right |
| 22 | 2 | STOPBOARD 177 | Rule 4 | Right |
| 23 | 2 | WHOLELEG 130 | Now a table row about crouching | **Wrong**, repair 4 |
| 24 | 3 | regen 1–3 | 704 W, 1.3 ms, 26 rad/s, 43 V. Hand check: 0.89 J / 704 W = 1.27 ms | Right |
| 25 | 3 | STOPBOARD 232 | Backward path to the battery | Right |
| 26 | 4 | `data.py` 17 | 30 mΩ split 20 + 10, marked estimate. 37.8 × 14 / 34 = 15.6 V | Right |
| 27 | 4 | SHORT 121 | Fuse for a failed switch. "Too slow" is line 122 | Right, note: cite 121–122 |
| 28 | 4 | WHOLELEG 123 | Moved to 217, and a different fault | **Wrong**, repair 1 |
| 29 | 5 | SHORT 119, 129 | 1.6 µs; 196 V/µs is the *best* row (line 133). Others reach 1,500 to 10,500 | Right |
| 30 | 5 | ARCHITECTURE 90 | 1.6 µs on a short, "unproven" | Right |
| 31 | 5 | STOPBOARD 322 | No latch named | Right |
| 32 | 6 | `short/branch.py` | Formula, 0.95, 24.795 V, 151.5 W | Right |
| 33 | 6 | `legratio/points.csv` | 56.7 A at 15:1. The printed sum uses 56.9 A, the 14:1 value in `branch.py`. With 56.7 A it is 40.7 A, not 40.9 | Right, note: no change to "41 to 43 A" |
| 34 | 6 | SHORT 113, STOPBOARD 228 | 77 A in both | Right |
| 35 | 7 | failures 6 | 95% and 64% repeat by hand; 320 A assumes 30 mΩ and 2 µH | Right |
| 36 | 7 | STOPBOARD 302 | 110 ms, 15 Ω, 2.4 mF | Right |
| 37 | 7 | RECOMMENDATION 73 | A whole leg on one branch is allowed | Right |
| 38 | Table | ROBOTSTOP 111 | 5 of 39 fell | Right |
| 39 | Table | ROBOTSTOP 201 | "About 0.2 s"; `hand.py` 36 at 60 W gives 4.91 J / 60 W = 0.082 s | Right |
| 40 | Table | WHOLELEG 127 | Now a table header; the rule has changed | **Wrong**, repair 2 |
| 41 | Table | STOPBOARD 169 | Push ends at 13.0 ms by supply cut | Right |
| 42 | Table | FAULTTREE 78 | 24 and 26 N·m, but for another joint: 8:1 gear, 7 pole pairs, 12 rad/s | Right, note: name that joint |
| 43 | Table | ARCHITECTURE 140 | "It must latch" | Right |
| 44 | Table | PACKAGE 48–49 | 1.23 Ω, 0.63 Ω, 647 W; the 15:1 values repeat by hand | Right |
| 45 | Table | FAULTTREE 84 | "No stop path removes the drag" | Right |

### SOURCES: entries not already covered above

| # | Citation | What was checked | Verdict |
|---:|---|---|---|
| 46 | SLUSEE5E pp. 23–24 | Retry after 32 timer cycles; latch with about 100 kΩ | Right |
| 47 | SLUSEZ1B pp. 16–19, "equations 6 and 7" | Those are for retry; the latch is equation 8 | **Wrong**, repair 8 |
| 48 | SLVSHA1D p. 7, 20 A | Continuous, at or below 125 °C | Right |
| 49 | G9EN-1, 20 ms, shock | 20 ms max release; 98 m/s² open, 490 closed | Right |
| 50 | mjbots post, $84 | Launch price, 2024 | Right |
| 51 | mjbots drawing | TPS2490, three PSMN3R7-100BSEJ, one WSLF2512L5000, no processor seen. Reader, last 5% not read | Right |
| 52 | Sensata GV24 p. 1 | 3,000 A at 400 V, one cycle, is p. 1. The 12 ms is p. 2 | **Wrong**, repair 8 |
| 53 | `robotstop/__init__.py` 39–47 | Wiring lists | Right |
| 54 | `hand.py` 36, 44 | 60 W formula | Right |
| 55 | `bldc_servo_control.h` 1786–1793 | Overvoltage fault; fault under 4 V | Right |
| 56 | moteus `hardware.md`, Electrical Limits | x1: 10 V minimum, 54 V absolute maximum | Right |
| 57 | moteus fault 34 page, line 58 | At most 4,000 µF | Right |
| 58 | LATEST, RESETSTOP "lines named in the report" | The report names none | **Wrong**, repair 8 |
| 59 | TPS4810, SLUSEW1C p. 6 | Sense pins −1 to 100 V; no slew limit in the sheet | Right |
| 60 | TPS4816, SLUSFM0 pp. 1, 7, 11 | ±2% at 30 mV, −0.3 to 0.4 V, 3.9 / 5 µs | Right |
| 61 | TPS1211, SLUSEQ9E p. 5 | 40 V working, 45 V absolute | Right |
| 62 | LM74930, SNOSDF6 pp. 1, 4, 5, 8 | 65 V, MODE pin, +16.5 V, 5.5 µs at 4.7 nF | Right |
| 63 | VNF1048F, DS13084 pp. 1, 4, 7, 10 | 60 / 70 V, 5 µs, 2.6 µs at 80 nF | Right |
| 64 | TPS4813, TPS1214 trip times | 4 µs with the timer open; 3.9 typical, 5 max | Right |
| 65 | LM5069, SNVS452G pp. 4–6 | 0.44 / 1.2 µs, 45 / 110 / 175 mA, −1 V for 1 ms | Right |
| 66 | TPS2490, SLVS503F pp. 6–7 | 75 to 250 mA for faults, 1.8 to 2.8 mA on command, 1.2 µs | Right |
| 67 | SFFS364 pp. 4–5, 8 | 9 / 3 / 6 failures per 10⁹ h; 40% stuck low, 13% high. Live | Right |
| 68 | SFFS638 | 9 / 3; 45% low, 10% high | Right |
| 69 | LM5066I section 8.3.9 | Flag above 4 mV while the gate is low | Right |
| 70 | Roboteq HDC24xx v1.5, note 3 | Diode around the fuse, p. 5. Live | Right |
| 71 | Roboteq support page on regeneration | Returns only above battery voltage. Reader. The second page, on the boost effect, was not opened | Right |
| 72 | AN0127 rev. 1.2, pp. 2–3 | A fuse for every drive on a common bus. Live. It is for mains-voltage drives | Right |
| 73 | ODrive clamp and MAB brake resistor | Blocks return, then burns it; neither states a reaction time. Reader | Right |
| 74 | mayr B.8981.EN p. 16 | 200 J, size 80, 1 to 10 stops in a row | Right |
| 75 | Vishay SMCJ, document 88394 | SMCJ40A and SMCJ58A values | Right |
| 76 | Vishay SMBJ-D, document 87606 | Not stored; the address tried gave "not found"; a search did not confirm 81.2 V | **Could not open.** Mark "unverified" |
| 77 | onsemi FDMT80080DC | 80 V, 1,734 mJ from 25 °C | Right |
| 78 | Autoliv PSS-2, 01/2026, p. 1 | 70 V, 300 A at 85 °C, 0.8 ms typical, under 3 ms. Live | Right |
| 79 | ABB 1SBC100226M0201 p. 17 | 73%, motor load at half current. Live | Right |
| 80 | TI SLLA397 p. 1 | Isolation switches on battery side or phases | Right |
| 81 | US 8,169,174 | Phase switches against drag; opened near zero current. Reader | Right |
| 82 | TE notes | 12 V silver arc; 28 or 30 V DC; diode slows release and may weld. Reader | Right |
| 83 | Panasonic AHES4193 | 5 A at 110 V DC. Reader | Right |
| 84 | TE HCR sheet | 12 or 24 V nominal; ask about 42 V. Local | Right |
| 85 | Honda US 7,262,574 | 10–20 ms, then 100–200 ms, then latched. Reader, not to the end | Right |
| 86 | Sony US 7,023,164 | Sums all currents, then shuts down. Reader, not to the end | Right |
| 87 | Kawasaki US 12,113,469 | One shared resistor for all motors. Reader, not to the end | Right |
| 88 | TOLEBI, arXiv 2602.05596v1, Table II | 0.81 locked, 0.53 powerless; knee 0.81 and 0. Reader | Right |
| 89 | Switch quadruped page | One gate driver per leg; monitoring not implemented. Reader | Right |
| 90 | Barkour overview | One plug per leg; separate stop line. Reader | Right |
| 91 | RB-Y1 page | SOURCES gives no link | **Could not open.** Add the link or drop it |
| 92 | Atkeson et al., p. 3 | "hours or, at most, days". Live | Right |
| 93 | University of Maryland thesis | 250 V, 10–80 µF, abstract only. Reader | Right |
