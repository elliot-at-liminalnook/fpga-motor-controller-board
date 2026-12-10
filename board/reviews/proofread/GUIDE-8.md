# Suggested edits: board/GUIDE.md, section 8 (CAN and the encoder ports)

Read as an owner new to power electronics. Read-only review; nothing in the project was changed.

1. Line 936 (also 955, 994-995, 1027, 1029): datasheet short names are never explained.
   - Original: "(ISO p29, table 7-2)" ... "(RX p4, p5)" ... "(LIM p16, p17)"
   - Suggested: add once, at the top of the section: "Datasheet pages are cited by short name: ISO is the ISO7763 isolator, RX the AM26LV32E receiver, LIM the TPS2553 load switch. Each is listed in `board/datasheet-log.md`."

2. Line 925 (and 1008, 1031, 1050): the decision-log reference style is unexplained.
   - Original: "(`board/decisions.md`, 42 s)"
   - Suggested: "(`board/decisions.md`, entry 42 s)", and on first use: "Entries in `decisions.md` are named by day number and letter, for example 42 s."

3. Line 944: the 12 µs needs its condition in the same sentence.
   - Original: "**Without the end resistors the bus does not work.** Letting go takes 12 µs, which is twelve bits at 1 Mbit/s."
   - Suggested: "**Without the end resistors the bus does not work.** With no resistor to pull the wires together, letting go takes 12 µs. At 1 Mbit/s one bit lasts 1 µs, so a single recessive bit would be smeared over twelve."

4. Lines 955 and 974: why 1.7 V matters is split across two places.
   - Original: "The far side's rail reaches 1.19 V at most, under the isolator's 1.7 V, so the board stops."
   - Suggested: "The far side's rail reaches 1.19 V at most. Below 1.7 V the isolator treats its far side as unpowered and its outputs go HIGH (ISO p29), which reads as stop."

5. Lines 961-962: the text does not say why the fix closes the "undetermined" band.
   - Original: "So "run" needs two isolator outputs held LOW. The isolator can only do that while it is working."
   - Suggested: "So "run" needs two isolator outputs to be LOW at the same time. In the undetermined band (far side between 1.7 V and 2.25 V) [state here what lesson 18 showed the outputs do, and how long RUN can stay high in that band after the fix]." The old circuit's 2.2 ms is given; the new circuit's figure is not.

6. Line 969: part number differs from section 7.
   - Original: "**D2 (BAS16LT1G)**" (section 8) versus "D2 (BAS16L, a small diode)" (section 7, line 857)
   - Suggested: use "BAS16LT1G" in both, and add "a small diode" here, since this is where D2 is introduced.

7. Line 973: a protection claim with no number.
   - Original: "they keep the far side's 5 V from rising."
   - Suggested: "they hold the far side's 5 V to [X] V at most (lesson 18), within the isolator's absolute maximum of [Y] V (ISO p[n])." Fill in from `sim/18_can/README.md` and the datasheet.

8. Line 976: the 0.8 V threshold is not explained.
   - Original: "RUN falls below 0.8 V within 0.24 µs of the wire going low"
   - Suggested: "RUN falls below 0.8 V, the level the gates downstream are sure to read as low, within 0.24 µs of the wire going low" (cite the AND gate's datasheet for the 0.8 V).

9. Line 979: "not surely read" without the number section 7 gives.
   - Original: "The stop wire must be driven to the cable's 5 V. A 3.3 V logic signal is not surely read as high."
   - Suggested: "The stop wire must be driven to the cable's 5 V. The inverter is only sure to read high above 3.33 V (SN74LVC1G14 p7, with the cable's 5 V at 5.5 V; see section 7), so a 3.3 V logic signal is not enough."

10. Line 985 and 1015: "quarter step" and "lines" are unexplained.
   - Original: "two square waves a quarter step apart (A and B)" ... "A differential encoder with 2048 lines"
   - Suggested: "two square waves offset by a quarter of a cycle (A and B), so the order of their edges gives the direction" ... "A differential encoder with 2048 lines (2048 cycles of A per turn)"

11. Line 1004: the 1.65 V sentence is hard to picture.
   - Original: "Each − wire sits at 1.65 V, halfway between two 4.7 kΩ resistors."
   - Suggested: "Each − wire is held at 1.65 V by two equal 4.7 kΩ resistors, one to 3.3 V and one to ground (a divider)." Also name the resistors, as is done for the + wires.

12. Line 1008: "inputs are unequal" is unclear, and the mV figures lack a condition.
   - Original: "Lesson 19 found that if the receiver's two inputs are unequal, an idle pair could sit at +68 mV, which is in the undefined band. So the + pull-up was changed from 4.7 kΩ to **2.2 kΩ**, which gives at least +479 mV"
   - Suggested: "Lesson 19 found that the receiver's two inputs can draw different currents (RX p[n]). With 4.7 kΩ, an idle pair could then sit at only +68 mV, inside the ±0.2 V band where the output is undefined. With 2.2 kΩ the worst case is +479 mV, well clear of it (worst-case resistor tolerance and input current; `decisions.md`, entry 42 q)."

13. Line 1013: the frequency figures do not say what they measure.
   - Original: "an open-collector encoder on 2 m of cable manages 314 kHz, too slow for the fastest test motor's 464 kHz"
   - Suggested: "an open-collector encoder on 2 m of cable can switch at up to 314 kHz on each of A and B. The fastest test motor at top speed needs 464 kHz with a 2048-line encoder."

14. Line 1029: the 3.6 V limit and the 0.33 V dip lack a source and an end value.
   - Original: "That is under the 3.6 V the FPGA module needs. With them, the rail dips only 0.33 V (lesson 19)."
   - Suggested: "That is under the 3.6 V the FPGA module needs on its 5 V input (Sipeed's module datasheet, p[n]; see section 9). With them, the rail dips only 0.33 V, to about 4.67 V (lesson 19)."

15. Line 1032: one long sentence carrying three ideas, and a puzzling 2 mV gap.
   - Original: "At 610 mA and at high temperature, the encoder gets 4.748 V even if the board's 5 V were exactly 5 V. The 4.75 V it is compared with is an allowance, since no encoder is chosen. Once the regulator's own tolerance is counted, no value of the series resistor gets the encoder 4.75 V at 610 mA. The owner decides."
   - Suggested: "At the switch's highest current limit (610 mA) and at high temperature, the encoder gets 4.748 V, even with the board's 5 V exactly at 5 V. That is 2 mV under 4.75 V, which is an assumed minimum for an encoder (5 V less 5%); no encoder is chosen yet, so it is not a datasheet figure. Counting the regulator's own tolerance, no series resistor value meets 4.75 V at 610 mA. The owner decides whether to accept this, lower the current limit, or wait for an encoder choice."

Also noticed (not counted): line 1038 "about 14 A" has no stated source or condition (5 V across what resistance?); line 1042 says the 5 V supplies have a "Not covered" list, but that list (line 1036) also covers the encoder signal wires.
