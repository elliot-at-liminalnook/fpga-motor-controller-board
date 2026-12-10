# Suggested edits: sim/LESSONS.md, second half (lines 466-930)

Read as an owner new to power electronics. Nothing in the project was edited or run.

1. **Lesson 10, Status (line 513): number with a unit the reader cannot work out**
   - Original: "`C_LATE = 27` (5.3 us) where the converter link samples C 1.97 us after A and B (should be 10). ... it uses 4.3 A of the 5 A sum-check margin."
   - Suggested: "`C_LATE = 27` (27 steps of about 0.2 us each, so 5.3 us) where the converter link samples C 1.97 us after A and B (should be 10 steps). ... The FPGA checks that the three phase currents add up to zero and stops the bridge if they are more than 5 A apart (the sum check); this wrong delay uses 4.3 A of that 5 A."
   - Why: the unit of C_LATE is not given (27 clocks at 36 MHz would be 0.75 us, not 5.3 us), and "sum-check margin" is not explained anywhere in the document.

2. **Lesson 11 vs lesson 10: offset contradiction (line 531)**
   - Original: "amplifier offset 50 mA max (lesson 10's was 6 A)"
   - Suggested: "amplifier offset 50 mA max (the old one-channel prototype in lesson 10's README, with the shunt under the low-side MOSFET, had 6 A)"
   - Why: the lesson 10 summary on line 495 gives +/-50 mA for this board, so "lesson 10's was 6 A" reads as a contradiction.

3. **Lesson 10 vs lesson 11: A/B accuracy at full voltage contradicts**
   - Original (line 497): "A/B still within 0.40 A at full voltage."
   - Suggested: "A/B still within 0.40 A at full voltage, with the amplifier's jump at each switching edge left out (see lesson 11: with it included, a reading can be 22 A off at the very top)."
   - Why: lesson 11 (line 547) says a reading can be 1.4 A off at 12 200 RPM and 22 A at the top. A reader comparing the two sees opposite answers unless the condition is stated beside the number.

4. **Lesson 10 vs lesson 11: phase C timing and error disagree**
   - Original (line 498): "Phase C is read 1.97 us later: 2.1 A off at 60 A, 7500 rpm."; (line 558): "one converter reading three phases 2.1 µs apart (up to ~8 A)"
   - Suggested (line 558): "one converter reading phase C 1.97 µs after A and B (lesson 10: 2.1 A off at 60 A and 7500 rpm; up to about 8 A at top speed and full current)"
   - Why: 1.97 us vs 2.1 us, and 2.1 A vs ~8 A, look like contradictions. State the condition for each figure.

5. **Lesson 11, "proves" (line 544): which voltage margin**
   - Original: "voltage margin widened to about 13-14 V."
   - Suggested: "margin between the bus peak after both channels trip and the 80 V part limit: about 13-14 V (the amplifier common-mode margin is the separate 5 V figure above)."
   - Why: the answer section names the thinnest margin as 5 V; two different "voltage margins" with no names read as a contradiction.

6. **Lesson 11 (line 532): unexplained degrees**
   - Original: "The reading is 1.40 µs late: 0.79° at top speed (0.93° with slow settling)."
   - Suggested: "The reading is 1.40 µs late. At top speed the rotor's magnetic angle (electrical degrees) moves 0.79° in that time (0.93° with the slow filter)."
   - Why: "°" here is electrical angle, not shaft angle; neither term is explained, and "slow settling" is called "the slow filter" elsewhere.

7. **Lesson 12 (line 595): unexplained unit and pin**
   - Original: "That puts 30 A²s on the fuse, 0.6 % of what melts it. ... the gate driver's VDRAIN pin"
   - Suggested: "That puts 30 A²s on the fuse (A²s, \"I-squared-t\", is current squared times time, the measure of heat a short pulse puts into a fuse), 0.6 % of what melts it. ... the gate driver's VDRAIN pin (the pin that senses the bus voltage at the high-side MOSFET drains)"
   - Why: A²s and VDRAIN appear with no explanation. (Check the VDRAIN description against DRV8353 datasheet before use.)

8. **Lesson 12 (line 596): formula with no units**
   - Original: "more than 9.64·√L − 1.5 milliohm (4.9 milliohm at 0.45 µH)"
   - Suggested: "more than 9.64·√L − 1.5 milliohm, where L is the lead's inductance in µH (4.9 milliohm at 0.45 µH, about a 0.5 m lead)"
   - Why: the reader cannot tell what L is or which unit to put in.

9. **Lesson 12 (line 595, 600): Crss used before explained**
   - Original: "Three values are read by eye from the MOSFET datasheet: the Crss curve, ..."
   - Suggested: "... the Crss curve (Crss is the small capacitance between a MOSFET's drain and gate; a fast rise on the drain pushes charge through it and lifts the gate), ..."
   - Why: Crss is the whole mechanism of the false turn-on in this lesson and error 3, and is never defined.

10. **Lesson 15 vs lesson 13: over-voltage trip level contradicts**
    - Original (line 692): "it reaches the 60.3 V over-voltage trip at about 0.13 to 0.15 ohm."
    - Suggested: "it reaches the over-voltage trip (60.6 V nominal, as low as 58.2 V with tolerances, lesson 13) at about 0.13 to 0.15 ohm; recheck this resistance against 58.2 V."
    - Why: lesson 13 (lines 617, 638) says this board trips at 60.6 V (58.2-63.1 V) and that 60.3 V is the old reference board's figure which "does not apply to this board".

11. **Lesson 16 (line 718) vs lesson 10: current-sense range**
    - Original: "its current-sense range of 165 A"
    - Suggested: "its current-sense range of -160 to +145 A (lesson 10)"
    - Why: 165 A appears nowhere else; lessons 10 and 11 give -160/+145 A. If 165 A is a different quantity (for example a full-scale magnitude used in the model), say so.

12. **Lesson 16, known error 1 (line 728): unexplained mechanism, long sentence**
    - Original: "`run.py` lines 113-114 divide the hand gains by the halving count the FPGA reports. Applied to the model's 900 uH, the rule needs 3 halvings (kp about 16417, 125 Hz loop)."
    - Suggested: "The FPGA picks its current-loop gain by halving a starting value a number of times (the halving count) according to the measured L. `run.py` lines 113-114 take that count from the FPGA instead of working it out, so the check agrees with itself. Worked out by hand for the model's true 900 uH, the rule gives 3 halvings (kp about 16417, loop bandwidth 125 Hz)."
    - Why: "halving count" is never explained, "125 Hz loop" does not say it is the bandwidth, and the reason the check is not independent is hidden.

13. **Lesson 17 (lines 743, 748, 754): start-up order reads as a contradiction**
    - Original: "come up in the right order" ... "3.3 V starts at 2.4 V on the 5 V rail." ... "The 3.3 V rail rises before the 5 V rail. The chip allows this."
    - Suggested: "3.3 V starts once the 5 V rail passes 2.4 V, so the 3.3 V rail can reach its final value before the 5 V rail does. The TLV62569P allows this (datasheet page to be cited); whether the FPGA module allows it is not known (see \"does not cover\")."
    - Why: the question asks for "the right order", then the answer says 3.3 V rises first with no source for why that is acceptable.

14. **Lesson 18 (lines 785, 787): unexplained terms**
    - Original: "Letting go: the bus is recessive after 32 ns ..." and "1 Mbit/s: one board's loop is at most 314 ns."
    - Suggested: "Letting go: after a sender stops driving, the bus returns to its idle state (\"recessive\", both wires at the same level) after 32 ns ..." and "1 Mbit/s: the time for a bit to go out through one board's transceiver and isolator and come back (its loop delay) is at most 314 ns."
    - Why: "recessive" and "loop" are CAN terms used without explanation; error 2 also refers to "case a", which is never introduced.

15. **Lesson 23, known error 1 (line 921): number with no earlier reference**
    - Original: "In the 2.0 °C/W column, 32 A becomes about 28 to 31 A."
    - Suggested: "On a 2.0 °C/W sink, the README's all-day current of 32 A becomes about 28 to 31 A."
    - Why: no 2.0 °C/W column or 32 A figure appears in this summary; the sentence only makes sense with the README open.
