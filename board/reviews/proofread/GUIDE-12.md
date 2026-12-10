# Suggested edits: board/GUIDE.md, section 12 "How we know"

Read as an owner new to power electronics. Nothing was run; line numbers are those of GUIDE.md as read on 2026-12-10.

1. **Line 1500. The "eight reviews" do not match the seven-row table.**
   - Original: "Those checks, and the eight reviews of 2026-12-10, show what the *design* says."
   - Suggested: "Those checks, and the eight reviews of 2026-12-10 (seven in the table below, plus the ship-readiness review), show what the *design* says."

2. **Line 1500. The reader is not told which review lists the unchecked claims.**
   - Original: "one of the reviews below lists the claims that still have no check."
   - Suggested: "the claims review (`board/reviews/claims-2026-12-10.md`) lists the claims that still have no check."

3. **Line 1504 against line 1507. "Each lesson" contradicts "some other lessons".** Line 1507 says not every lesson uses a circuit simulator, and lessons 21 to 23 are never described in this section.
   - Original: "Each lesson in `sim/` works a figure twice."
   - Suggested: "Each lesson in `sim/` (a numbered folder that studies one block, with its own README and script) is meant to work each figure twice."

4. **Line 1507. "ngspice" and "model written in Python" need a line on how they differ.**
   - Original: "Some other lessons use a model written in Python, or run the FPGA's own code."
   - Suggested: "Other lessons use a simpler model written in Python, which follows the averaged behaviour rather than every component, or run the FPGA's own code in a simulator. Which lessons use which is in `board/HANDOVER.md`, section 7.2."

5. **Line 1512. One long sentence carries the formula, the citation and a new term.**
   - Original: "The hand sum uses the regulator's **loop bandwidth** (roughly, how fast its control circuit can react) and the size of its output capacitors: dip = current step / (2 pi x bandwidth x capacitance) (`sim/17_supplies/run.py`, lines 535 to 540)."
   - Suggested: "The hand sum uses two things. One is the regulator's **loop bandwidth**: roughly, how fast its control circuit can react. The other is the size of its output capacitors. The formula is dip = current step / (2 pi x bandwidth x capacitance) (`sim/17_supplies/run.py`, lines 535 to 540)."

6. **Line 1512. The 61 mV and 62 mV figures have no date or run named, and differ from the README's 60 mV with no explanation.**
   - Original: "In one run, the claims review recorded 61 mV by hand and 62 mV simulated"
   - Suggested: "When the claims review reran lesson 17 on 2026-12-10, it recorded 61 mV by hand and 62 mV simulated. The README's "about 60 mV" is the same figure, rounded."

7. **Line 1512. The 40 % tolerance is not related back to the result.** A new reader cannot tell whether 62 against 61 mV is close or only just passing.
   - Original: "The tolerance there is 40 %, a wide one,"
   - Suggested: "The tolerance there is 40 %, a wide one: the simulated dip could be anywhere from about 37 mV to 85 mV and still pass. The run agreed within 2 %,"

8. **Line 1518. "saturated at 1.75 A" reads as if the simulation saw it happen; section 6 (line 766) says it is the coil's rated saturation current. "Exactly the top of the range" is also hard to follow.**
   - Original: "The 12 V regulator's coil **saturated** (stopped acting as a coil) at 1.75 A, exactly the top of the range in which the chip limits its peak current, where TI asks for a coil that saturates "well above" it."
   - Suggested: "The 12 V regulator's old coil was rated to **saturate** (stop acting as a coil) at 1.75 A. The chip cuts each pulse short somewhere between 1.25 A and 1.75 A, depending on the chip (BK12 p6). TI asks for a coil that saturates "well above" that limit (BK12 p18); 1.75 A is only equal to its top."

9. **Line 1518. The 2.6 A figure is given without the condition that section 6 states.**
   - Original: "It was changed to a larger coil that saturates at 2.6 A"
   - Suggested: "It was changed to a larger coil, the Bourns SRR1208-680YL, which saturates at 2.6 A (the maker's typical figure, where inductance has fallen 10 %; no minimum is given)"

10. **Line 1524. "the gate drivers' settings" is not explained here, and the link between the 3 FAIL and the cause is loose.**
    - Original: "Lesson 08 on this board ends with 3 FAIL and 49 PASS because the FPGA does not yet write the gate drivers' settings"
    - Suggested: "Lesson 08 on this board ends with 3 FAIL and 49 PASS. The 3 failures are kept on purpose: the gate driver chip (DRV8353RS, [3. The gate driver](#3-the-gate-driver)) holds settings such as its dead time and overcurrent limits, and the FPGA does not yet send them, so the chip runs on its power-up defaults"

11. **Line 1530. One sentence lists six checks, and "`M1_` read as `M2_`" and "`circuit.py`" are unexplained.**
    - Original: "the schematic against `circuit.py`; that channel 2 is channel 1 with `M1_` read as `M2_`;"
    - Suggested: "that the KiCad schematic matches `circuit.py` (the Python file that describes every part and wire). It also checks that channel 2 is wired the same as channel 1: every net name beginning `M1_` (motor 1) has a matching `M2_` net."

12. **Lines 1531, 1537, 1584. "part 5", "part 11", "part 12" of `check.py` are used without saying what a part is or what part 11 checks.**
    - Original: "Part 11 of `check.py` is skipped when Sipeed's own KiCad file is absent;"
    - Suggested: "`check.py` runs in numbered parts. Part 11 compares the FPGA socket with Sipeed's own KiCad drawing of the module; it is skipped when that file is absent (it is not kept in git);" (confirm the part's purpose against `check.py` before using).

13. **Lines 1532 and 1535. "isolation gap", "places and routes" and "timing" are new terms with no explanation.**
    - Original: "the copper that carries power, the fuse, the sockets, the isolation gap," / "which places and routes the design for the real chip and checks its timing."
    - Suggested: "... the **isolation gap** (the copper-free strip between the CAN side and the rest of the board, which U45 bridges) ..." / "which **places and routes** the design (chooses where each piece of logic sits on the chip and how they are wired) and checks its **timing** (that every signal arrives within one clock tick at the required clock rate)."

14. **Line 1562. The lesson 14 example is hard to follow: "stop check" and "ramp" are not explained.**
    - Original: "lesson 14's stop check has no lower limit, so a driver cut off instantly, with no ramp, would still pass"
    - Suggested: "lesson 14 checks how long the bridges take to switch off after the stop line drops. It sets only an upper limit. So a model that switched off instantly, without the gate driver's own delay of up to 1 ms (section 7), would still pass."

15. **Line 1575. The times have no date, and the sentence about `make check` stopping early is unclear.**
    - Original: "`board/dual/check.py`, run on its own from 14:48 to 14:55, exited with 85 PASS, 6 FAIL, 11 OPEN" / "and two older checks that failed on 2026-12-09 may stop it before that"
    - Suggested: "`board/dual/check.py`, run on its own on 2026-12-10 from 14:48 to 14:55, ended with 85 PASS, 6 FAIL, 11 OPEN" / "`make check` stops at the first step that fails, so it would not reach `check.py`. Two older checks that failed on 2026-12-09 come earlier in the order and may stop it first."

## Wording to confirm before using

- Edit 13: what the "isolation gap" is was inferred from section 1 (U45 isolator), not read from `layoutcheck.py`.
- Edit 15: that `make check` stops at the first failing step was inferred from "would stop earlier still", not read from the `Makefile`.
- Edit 4: the averaged-model wording is a guess at what the Python lessons do; check `board/HANDOVER.md`, section 7.2.
