# Suggested edits: board/GUIDE.md, section 5 (Protection)

Read as an owner new to power electronics. Each item gives the original phrase, the problem, and the text suggested in its place. No project file was edited.

1. Line 626, the opening summary (unexplained term)
   - Original: "Since the audit of 2026-12-10, the simulated worst case keeps the bus at 68.0 V"
   - Problem: "the audit" is used here and four more times in the section, but is never said to be a review, and its file is not named.
   - Suggested: "Since the audit of 2026-12-10 (a review of the board by ten readers, `board/reviews/audit-2026-12-10.md`), the simulated worst case keeps the bus at 68.0 V"

2. Line 626 (number without its condition)
   - Original: "under the 80 V the parts are rated for"
   - Problem: does not say which parts. Line 661 later names only the gate driver and the bulk capacitors; the reader may assume the MOSFETs too.
   - Suggested: "under 80 V, the highest voltage the gate driver and the bulk capacitors are rated for (see the ladder below)"

3. Line 633 (sentence out of place, term not explained)
   - Original: "The gate driver's **ENABLE** pin must be high for it to work at all."
   - Problem: stands alone after the list of new words, with no reason given. Its point (the trip latch pulls it low) only comes at line 641.
   - Suggested: move it into the list: "- **ENABLE:** a pin on the gate driver. The driver works only while it is high, so pulling it low is a second way to switch the bridge off."

4. Line 637 to 639 (number without its condition)
   - Original: "Those levels are 2.447 V and 0.853 V, which is ±80 A"
   - Problem: the reader cannot get from 2.447 V to 80 A without knowing that the amplifier's output sits at half of 3.3 V (1.65 V) when no current flows. The sum also uses a 3.3 V rail, while line 653 says the real rail is 3.318 V, and line 644 gives the level as 79.7 A, not 80 A.
   - Suggested: "With no current the amplifier's output sits at half the rail, 1.65 V. The two levels are 2.447 V and 0.853 V, 0.797 V either side of it, which is ±79.7 A at 10 mV per ampere (sum with the rail at exactly 3.3 V; `board/dual/circuit.py`, "the hardware trip")."

5. Line 643 (sentence too long, figures unclear)
   - Original: "Before, the comparators read a filter the FPGA can switch to a slower setting, which could make the trip 11 µs late instead of 0.7 µs"
   - Problem: "11 µs late instead of 0.7 µs" reads as if 0.7 µs were also lateness. The opening summary says "within a couple of microseconds"; the reader cannot tell the two describe the same thing.
   - Suggested: "Before, the comparators read a filter that the FPGA can switch to a slower setting. On that setting the trip took 11 µs to act. Now it takes 0.7 µs on every setting (`board/decisions.md` 41 f)."

6. Line 644 (unexplained terms: "merged", "lesson")
   - Original: "With real part tolerances, lesson 22 (not yet merged) puts the trip anywhere between 74.4 and 86.1 A."
   - Problem: "not yet merged" is git language and is not explained in this section; "tolerance" is also new to this reader.
   - Suggested: "Allowing for each part's tolerance (how far a real part may differ from its marked value), lesson 22 puts the trip anywhere between 74.4 and 86.1 A. Lesson 22 is still on a separate branch, not yet part of the main design (see 'What this section does not cover')."

7. Line 645 (missing value, unclear)
   - Original: "but the FPGA never writes its settings, so it runs on its power-up values. Lesson 08 asks for a level of 0.6 V"
   - Problem: the reader is not told what the power-up level is, so cannot judge whether the driver's check fires before or after the board's trip today. "Level" of what is also unstated.
   - Suggested: "but the FPGA never writes its settings, so it runs on its power-up values (power-up level: [value and DRV8353 page to be read from the datasheet]). Lesson 08 asks for a trip at 0.6 V across the MOSFET, so that the driver does not trip before the board's own trip does ([section 3](#3-the-gate-driver), VDS_LVL)."

8. Line 653 (number without its source)
   - Original: "the real rail is 3.318 V"
   - Problem: no source given for 3.318 V, and the reader may ask why a "3.3 V" rail is not 3.3 V.
   - Suggested: "the real rail is 3.318 V, the value the regulator's own resistors set ([section 6](#6-the-supplies); `sim/13_overvoltage_ladder/DUAL.md`)."

9. Line 668 (two worst cases that do not match)
   - Original: "Now the worst case is 68.0 V (`decisions.md` 41 j; lesson 13). Lesson 04 agrees: 82.7 V before, 67.5 V now."
   - Problem: "agrees" next to two different figures (68.0 against 67.5 V, 81.1 against 82.7 V) without saying why they differ. Line 713 later says lesson 04 averages the switching.
   - Suggested: "Now the worst case is 68.0 V (`decisions.md` 41 j; lesson 13). Lesson 04, which averages the switching and so has no ripple, comes within 1.6 V of it: 82.7 V before, 67.5 V now."

10. Line 674 (unexplained terms; condition unclear)
    - Original: "It starts to conduct between 64.4 and 71.2 V, and is rated to hold the bus at 93.6 V while carrying 6.4 A in a surge of 1 ms ... In lesson 04's worst case it takes 22 % of the pulse its datasheet allows from 60 °C."
    - Problem: the datasheet's terms (breakdown voltage, clamping voltage) are not named, so the reader cannot find them in the datasheet. "from 60 °C" is unclear: starting temperature or ambient? And "22 % of the pulse" does not say of what (energy, power, current).
    - Suggested: "Its breakdown voltage, where it starts to conduct (1 mA), is between 64.4 and 71.2 V. Its clamping voltage, the most the bus can reach while it carries its rated surge of 6.4 A for 1 ms, is 93.6 V (Vishay doc. 88392 p2). In lesson 04's worst case it takes 22 % of the pulse power its datasheet allows when the diode starts at 60 °C."

11. Line 684 (number without its working)
    - Original: "Both motors braking at 76 A from top speed lift the bus to 55.4 V (a 50.4 V battery with 0.05 Ω of resistance), and nothing trips. But that pushes about 100 A *into* the battery."
    - Problem: the reader may expect 2 × 76 A = 152 A; the link from winding current to battery current, and where 100 A comes from, is not given.
    - Suggested: "... lift the bus to 55.4 V. The battery (50.4 V full, with 0.05 Ω of resistance) then takes (55.4 − 50.4) / 0.05 = about 100 A. The current in the battery lead is smaller than the 76 A in each winding, because the bridge converts between the motor's lower voltage and the bus voltage."

12. Line 686 (unexplained term; number without reason)
    - Original: "So the FPGA **must** keep each motor's back-EMF under 58 V line to line, at the peak"
    - Problem: "line to line" (the voltage between two motor wires, not from one wire to ground) is not explained. Why 58 V rather than 64.4 V is not said; the reader has to guess that it sits just under the over-voltage trip's lowest level, 58.2 V.
    - Suggested: "So the FPGA **must** keep each motor's back-EMF under 58 V, measured between two of its wires (line to line) at the peak of the wave. 58 V is just under the over-voltage trip's lowest level, 58.2 V, so a coasting motor can never trip it or reach the surge diode (15,660 rpm for lesson 15's motor; ...)."

13. Line 694 (number without its source)
    - Original: "Two channels at their worst-case operating point draw about 95 A from the battery."
    - Problem: no source, and "worst-case operating point" is not defined. This is the figure that makes F1 too small, so it needs one.
    - Suggested: "Two channels at their worst-case operating point ([which current, speed and bus voltage]) draw about 95 A from the battery ([file and item where the sum is])."

14. Line 695 (contradiction with the rest of the section)
    - Original: "A battery that meets `features.md` (0.05 Ω or less, lead included) can push 1206 A or more into a short, and F1 can only break 1000 A."
    - Problem: everywhere else the section uses a 50.4 V battery, and 50.4 V / 0.05 Ω is 1008 A, which looks as if F1 nearly copes. 1206 A is 60.3 V / 0.05 Ω (`features.md` line 185: "at 60 V DC"), the bus at the over-voltage trip. "Break" (the most current a fuse can safely interrupt, its breaking capacity) is also not explained.
    - Suggested: "A battery that meets `features.md` (0.05 Ω or less, lead included) can push 1206 A or more into a short, counted at 60.3 V, the highest the bus is allowed to reach (1008 A at a full 50.4 V battery). F1's breaking capacity, the most current it can safely interrupt, is 1000 A."

15. Line 707 (number without its source)
    - Original: "the comparator's input is pulled far above its 6 V limit"
    - Problem: a part rating with no datasheet page, against the project's own rule; "far above" gives no figure.
    - Suggested: "the comparator's input is pulled towards the full bus voltage, far above the LM339LV's 6 V absolute maximum (TI datasheet, page [n])."
