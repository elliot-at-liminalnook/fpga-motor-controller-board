# Suggested edits: board/HANDOVER.md, section 5 (lines 1865-2225)

Read as an owner new to power electronics. Nothing in the project was edited or run.

1. **Contradiction: stage count (line 1867, also the table at line 217).**
   Original: "there are twelve stages. The first five are design work and can be done here. ... The last six happen on the bench"
   Problem: the stages are numbered 0 to 12, which is thirteen. Stages 0 to 5 (six) are desk work. Stage 7 is ordering, so only stages 8 to 12 (five) are at the bench.
   Suggested: "there are thirteen stages, numbered 0 to 12. Stages 0 to 5 are design work and can be done here. Stage 6 is the owner's own review, and stage 7 is ordering. The last five (8 to 12) happen on the bench". Change "Twelve stages" in the line-217 table to match.

2. **Sentence too long, unclear (line 1896).**
   Original: "(`git status` at about 15:15; six then, seven with ship-readiness). At 15:28 the count was 143 paths, 95 untracked: this file and ship-readiness had been added."
   Suggested: "There were six review files at 15:15 and seven once `ship-readiness-2026-12-10.md` was added. At 15:28 `git status` showed 143 paths, 95 of them untracked; the two new ones were this file and the ship-readiness review."

3. **Unexplained term: "LUT4", and a missing qualification (line 1959).**
   Original: "It is 78 % full (18,028 of 23,040 LUT4). The most it was seen to place leaves about 1,300 places at most"
   Problem: LUT4 is not explained. Section 1.1 (lines 519-520) adds that the studies, counting against `fit.py`'s 18,000 limit, find only about 560 to 640 places left; section 5 quotes only the larger figure.
   Suggested: "It is 78 % full: 18,028 of 23,040 LUT4 (a LUT4 is the FPGA's smallest logic cell, a small table with four inputs). The largest design seen to place leaves about 1,300 more cells. Measured against `fit.py`'s 18,000-cell limit, only about 560 to 640 are left (section 1.1, "FPGA design")."

4. **Unexplained term: "hunks" (line 1930).**
   Original: "using the hunks in `fpga/dual/DRV8353.md` section 6"
   Suggested: "using the code changes written out in `fpga/dual/DRV8353.md` section 6 (pieces of a patch, called hunks)"

5. **Unexplained terms: W3/W4/W5 and "base speed" (lines 1942 and 1947-1948).**
   Original: "'clear' refused above base speed" and "dead time W5 (owner-decision 3); gate current W3/W4"
   Suggested: "the 'clear' command refused above base speed (the speed at which the motor's back-EMF reaches the battery voltage)" and "dead time, the driver's register word W5 (owner-decision 3); gate current, register words W3 and W4 (section 4, B4 and B5)"

6. **Number with no condition (line 1933).**
   Original: "BRINGUP's hazards table works that out as a ceiling of 30 A on 50.4 V"
   Suggested: "BRINGUP's hazards table works that out as a ceiling of 30 A on a 50.4 V bus, assuming 10 nH of stray inductance in the power loop (not yet measured; stage 10 measures it)". Line 2169 already links the 30 A to the 10 nH; saying it here too makes the two agree.

7. **Number with no condition: "1206 A" (lines 1982 and 2113).**
   Original: "a fuse at the battery that breaks 1206 A or more"
   Problem: "breaks" (breaking capacity) is not explained, and in the same section "1206" is also a resistor package size ("R104 to 1206", line 2033).
   Suggested: "a fuse at the battery able to break (safely interrupt) a short-circuit current of 1206 A or more. That is the current a battery of 0.05 ohm or less, as `features.md` allows, could drive into a short (section 4, A2)."

8. **Number with no source or condition (line 2159).**
   Original: "The bus capacitors hold charge for up to 111 s after power-off (hazards table)."
   Suggested: "After power-off the bus capacitors take up to 111 s to fall to a safe voltage on their own (`BRINGUP.md`, hazards table; that table states the voltage taken as safe). Measure the bus before touching the board, or use the discharge resistor."
   Note: the reviewer did not open BRINGUP.md to confirm the threshold; check it before editing.

9. **Unexplained term and number with no condition (line 2166).**
   Original: "Fit 1.5 kΩ across R43 and R92 to bring the trip down from 80.2 A to 10.8 A."
   Suggested: "Solder a 1.5 kΩ resistor across R43 and across R92 (one trip resistor in each channel). This lowers the hardware trip from its nominal 80.2 A to 10.8 A, so a fault on the first test can only drive a small current." Also note that 80.2 A is the nominal figure; section 2 (S2-25) gives 77.6 A on the lowest-tolerance board.

10. **Unexplained term: "nFAULT" and "statically" (lines 2152 and 2166).**
   Original: "nFAULT high (rows 5.1 to 5.11)" and "Prove the trip statically"
   Suggested: "nFAULT high (the gate driver's fault output; it pulls low when the driver sees a fault, so high means no fault)" and "Prove the trip with a steady applied signal, before any switching"

11. **Sentence unclear: OPEN-line rule (line 1878-1879).**
   Original: "A line marked OPEN passes only while the owner has accepted that item (decisions.md 42, introduction)."
   Problem: "Words used throughout" (line 248) says an OPEN line passes while its entry is in `circuit.py`'s OPEN list. Being in the list and being accepted by the owner are not the same, and stage 2's exit check (line 1990) depends on the difference.
   Suggested: "A line marked OPEN passes while its entry is in the OPEN list in `board/dual/circuit.py`. Stage 2 is where the owner confirms which entries may stay in that list."

12. **Unexplained terms in stage 5 (lines 2083-2084).**
   Original: "a fabrication spec (stack-up, finish, via fill), a stencil thickness, fiducials, a reflow profile"
   Suggested: "a fabrication spec (stack-up: the order and thickness of the copper and insulating layers; finish: the coating on exposed pads; via fill: whether the small plated holes are filled), a stencil thickness (the sheet that sets how much solder paste goes on each pad), fiducials (marks the assembly machine aligns to), and a reflow profile (the oven's temperature against time)"

13. **Unexplained terms in stage 7 (line 2113).**
   Original: "pre-charge (an anti-spark plug or 1 Ω or more), an isolator switch"
   Suggested: "pre-charge, which fills the bulk capacitors slowly through a resistor before the full battery is connected, so the first contact does not spark or weld (an anti-spark plug, which has the resistor built in, or a separate resistor of 1 Ω or more); an isolator switch, a heavy switch that disconnects the battery"

14. **Numbers with no condition in stage 12 (lines 2193-2194).**
   Original: "battery draw under 83 A; set the charge limit, which is **no limit** after reset (8.6); over-voltage 58.2 to 63.1 V"
   Suggested: "battery current under 83 A (the limit for the fuse and wiring; source as in row 8.5); set the charge limit, the most current the board may push back into the battery while braking, which is **no limit** after reset (8.6); the over-voltage trip acting between 58.2 and 63.1 V (its band across part tolerances)"
   Note: the source and meaning of 83 A and the 58.2 to 63.1 V band were not checked against BRINGUP.md; confirm before editing.

15. **Number with no source; "continuous figure" undefined (line 2196).**
   Original: "how long any current above the continuous figure may last"
   Suggested: "how long any current above the held (continuous) limit may last. That limit is about 35 A across both motors, set by the bulk capacitors (section 4, B1)."
