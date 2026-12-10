# Suggested edits: board/HANDOVER.md, section 2 (lines 761 to 1039)

Read as an owner new to power electronics. Fifteen edits, most important first. Nothing in the project was changed.

## 1. Contradiction: sections 2.9 and 2.10 do not exist (line 787 to 791)
Section 2 ends at 2.8, "What this register does not cover". No 2.9 (HC rows) or 2.10 (owner studies) follows, and 2.8 does not list clashing responses. S2-25 ("HC-01 to HC-03") and S1-20 ("claimed by other proposals (2.8)") point to the same missing places.
- Original: "2.8 lists the places where responses clash with each other." / "2.9 holds 23 new rows (HC-01 to HC-23)." / "2.10 says which scratch study answers which row"
- Suggested: either add sections 2.9 and 2.10 and a clash list, or write: "The clashes between responses, the 23 HC rows and the links to owner studies were planned for this section but not written. Until they are, read `board/reviews/fmea-responses-2026-12-10.md` and `board/reviews/hand-calcs-2026-12-10.md` directly." In S1-20, change "(2.8)" to the place where the clash is actually listed (section 1, line 460, names w03).

## 2. Contradiction: the FMEA responses are called both running and finished (lines 779-780 and 1033-1034)
- Original: "A workflow that answers them (`fmea-responses`) was still running when this was written (`STATE.md`, 15:12 update)." and, in 2.8, "The FMEA responses (workflow `fmea-responses`, still running at 15:12) may change the status of any row"
- Suggested: "A workflow that answers them (`fmea-responses`) finished at about 16:00; its 51 proposed fixes are in `board/reviews/fmea-responses-2026-12-10.md`, none applied." In 2.8: "The FMEA responses propose fixes but change no status: every row that cites F keeps its status until a fix is applied and checked."

## 3. Unexplained term: "WIP" (line 768)
- Original: "All three are commits marked "WIP: stopped by a machine crash at 15:08; unverified"."
- Suggested: "All three end in a WIP commit (work in progress: saved part-way, not finished or tested), marked "WIP: stopped by a machine crash at 15:08; unverified"."

## 4. Sentence unclear: "faults" means two things (lines 763-764)
256 is the count of review findings, 104 the count of distinct problems; both are called faults.
- Original: "Between them they found 256 faults. Once the same fault found by several reviews is counted once, there are **104 rows** below."
- Suggested: "Between them they made 256 findings. Several reviews often found the same problem, so once each problem is counted once there are **104 rows** below."

## 5. Number without its condition: "83 A on a warm board" (S1-11)
- Original: "The 100 A fuse is sure of only 83 A on a warm board, under the 95 A the two channels take at their corner."
- Suggested: "At [board temperature, from the fuse's derating curve and its page], the 100 A fuse is sure to carry only 83 A. The two channels together can draw 95 A at their worst operating point (their "corner": full current at [condition])." Also explain "breaking limit": "the largest fault current the fuse can safely interrupt (1000 A, [datasheet page])".

## 6. Unexplained terms in S1-19 and S1-13: LUT4, ALU, FF
- Original: "It is a scratch draft that synthesised to 57 LUT4, 44 ALU and 36 FF."
- Suggested: "A scratch draft of it used 57 LUT4 (the FPGA's small logic blocks), 44 ALU (adder blocks) and 36 FF (one-bit memory cells). The GW5A-25 has [N] LUT4 and the design already uses [M]." Without the totals the reader cannot judge whether it fits (S1-13 says "may not fit" with no figures either).

## 7. Number without its source: "a 5 W surge diode" (S2-02)
- Original: "on 80 V parts, with only a 5 W surge diode to hold it. Past about 17,800 rpm that diode cannot hold it"
- Suggested: "on parts rated 80 V ([which parts: bus capacitors?]), with only the bus surge diode ([part], 5 W held, [datasheet page]) to hold it. Past about 17,800 rpm the diode would have to absorb more than that ([source of 17,800 rpm])." Also split the long parenthesis about 16,300 and 16,650 rpm into its own sentence: "The audit puts this at about 16,300 rpm. Section 4, A1 puts it at 16,650 rpm once two diode drops are taken off."

## 8. Unexplained terms in S2-05: pre-charge, RC, V/µs
- Original: "Rewrite the requirement: pre-charge through 1 to about 15 Ω, hold at least 5 RC, at every contact that closes (H38)."
- Suggested: "Rewrite the requirement. Pre-charge means connecting the battery first through a resistor, so the bulk capacitors fill slowly instead of drawing a spark of current. Use 1 to about 15 Ω, and hold it for at least 5 RC (5 × resistance × bus capacitance, by which time the capacitors are over 99 % full), at every contact that can close the battery path (H38)." Note also that this row's 15 Ω and FR H38's 10 Ω disagree; say which the register adopts.

## 9. Unexplained terms in S2-16: shoot-through, gate-source resistor
- Original: "No gate-source resistor at any MOSFET: an open gate floats, is turned on by the other FET's edges, and causes shoot-through"
- Suggested: "No resistor from gate to source at any MOSFET (it holds the FET off when nothing drives its gate). If the gate's connection breaks, the gate floats, the other FET's switching edges can turn it on, and both FETs in one leg conduct at once: shoot-through, a short across the battery."

## 10. Unexplained terms in S1-14 and S2-18: VDS monitor, QFN, nFAULT
- Original: "its short-circuit (VDS) monitor is never shown working or even set up"
- Suggested: "its short-circuit monitor is never shown working or even set up. The monitor watches the voltage across each switched-on MOSFET (VDS, drain to source); a high reading means too much current, and the driver turns the bridge off and pulls its nFAULT pin low." In S2-18, "Inspect the QFN joints" becomes "Inspect the driver's joints (a QFN package: its pads are under the chip, so only X-ray shows them)".

## 11. Unexplained term: crowbar (S2-15)
- Original: "Comparator 2 fires a crowbar MOSFET (DMN3404L) on +5V. No fuse or PTC is proposed"
- Suggested: "Comparator 2 switches on a crowbar MOSFET (DMN3404L) across +5V: it shorts the rail on purpose, so an over-voltage cannot reach the parts after it. No fuse or PTC (a resettable fuse) is proposed, so only U51's current limit stops the short from overheating."

## 12. Unclear sentence: "the diode's leakage" (S1-17)
- Original: "One open resistor at the stop wire's input (R103, R102 or U54 pin 2) leaves the input floating, and the diode's leakage pulls it toward "run""
- Suggested: "If one resistor at the stop wire's input opens (R103 or R102), or U54 pin 2's joint opens, nothing holds the input at a level. The leakage current of [which diode: the BAS16 clamp?] then pulls it toward "run". "U54 pin 2" is a joint, not a resistor: list it separately."

## 13. Unexplained terms in S3-22 and S3-25: TCR, Kelvin trace
- Original: "The trip error budget leaves out the shunt's TCR and tap position" / "Kelvin traces for the VDS reference"
- Suggested: "The trip error budget leaves out the shunt's TCR (how much its resistance changes per degree) and the exact point where the sense wires meet it." / "Separate sense traces (Kelvin traces: thin traces that carry no current, run from the MOSFET pins themselves) for the VDS reference."

## 14. Numbers without their condition (S3-01, S3-21)
- Original: "The bulk capacitors allow about 35 A held in both motors" / "A motor of more than about 131 mΩ passes 125 °C"
- Suggested: "The bulk capacitors' ripple-current rating allows about 35 A held in both motors at [ambient temperature, life target; source: lesson 09, Panasonic page]" / "A motor whose winding resistance is over about 131 mΩ takes [which part: the MOSFETs?] past 125 °C at 76 A with the frame at 50 °C ([lesson and line])."

## 15. Sentence too long: S1-05 Finding (line 874)
Five separate faults in one cell, with "brake-first path", "base speed" and "TRIP_OK track" unexplained.
- Original: "The FPGA answers the board's hardware TRIP with a ramp or the brake-first path, not a stop. If the latch's output side fails, the bridge keeps switching. After a trip above base speed, clear-faults is refused until the motor has coasted down. A TRIP_OK track bridged to FPGA_EN shows nothing until a trip"
- Suggested: "(a) When the hardware trip fires, the FPGA slows the motor down (a ramp, or braking first) instead of switching the bridge off at once. (b) So if the trip latch's output fails, the bridge keeps switching. (c) After a trip above base speed (the speed where back-EMF equals the bus voltage), faults cannot be cleared until the motor has coasted down. (d) If the TRIP_OK track is shorted to the neighbouring FPGA_EN track, nothing shows it until a trip is needed." Consider splitting the row into one row per fault, as the Proposed fix already treats them separately.
