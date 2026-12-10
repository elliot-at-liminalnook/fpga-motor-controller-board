# Suggested edits: board/GUIDE.md, section 4 (Current sensing)

Read as an owner new to power electronics. Nothing was run; figures were checked only against other parts of GUIDE.md.

## 1. Contradiction with section 5: how low the trip can fall, and whether a fix is proposed (line 571)
Original: "The shunt's 1 % and the amplifier's 0.2 % gain error can bring the trip down to 78.8 A, leaving about 0.9 A. No change is proposed; the owner decides"
Section 5 (line 644) says lesson 22 puts the trip "anywhere between 74.4 and 86.1 A", that a board at the low end trips at 70 A with field weakening, and that the lesson proposes 20.5 kΩ in place of 18.7 kΩ or a 66 A limit.
Suggested: "Counting only the shunt's 1 % and the amplifier's 0.2 % gain error, the trip can fall to 78.8 A, leaving about 0.9 A. Counting every part's tolerance, lesson 22 (not yet merged) puts it as low as 74.4 A, under the ripple peak, and proposes a fix; see [5. Protection](#5-protection). The owner decides."

## 2. Contradiction with section 5: highest bus voltage (line 557)
Original: "On this board the switch node reaches at most 65.8 V (after both channels trip at the latest bus-trip level)."
Section 5 (line 624) says the simulated worst case holds the bus at 68.0 V. The switch node cannot exceed the bus for long, so one figure is stale or they describe different cases.
Suggested: "In lesson 11's case (both channels trip at the latest bus-trip level), the switch node reaches 65.8 V. Section 5's worst case is 68.0 V, which leaves 12 V under the amplifier's 80 V. [State which case applies, after checking both lessons.]"

## 3. Unclear: why the fast setting reads low, and what "105 Hz" is (line 578, also table row line 592)
Original: "The cost: the fast setting reads 1 % low for any current that changes faster than about 105 Hz, which is about 900 rpm for this motor"
The reader is not told how a resistor across the switch affects the fast setting, nor that 105 Hz is the electrical frequency, nor which motor.
Suggested: "The cost: through the 100 kΩ, the 15 nF still loads the fast filter a little. So the fast setting reads 1 % low for any current that alternates faster than about 105 times a second (the current's own frequency, not the PWM). With lesson 15's motor that is about 900 rpm."

## 4. Unexplained term: "quiet stretch" definition is loose (line 513)
Original: "The part of a period when all three phases are switched the same way, so the current is not being pushed. There are two in each period: one at the middle and one at the start."
Suggested: "The part of a period when all three high sides are on, or all three low sides are on. All three motor wires then sit at the same voltage, so no switching edge is near and the current changes only slowly. There are two in each period: one at the middle and one at the start."

## 5. Number without its condition: Kelvin connection error (line 540)
Original: "Without that, 1 mm of power copper in the sense path would add 14 % to every reading"
Suggested: "Without that, 1 mm of power copper in the sense path (of the width and thickness lesson 10 assumes) would add 14 % to every reading, because that copper's resistance is about a seventh of the shunt's 0.5 mΩ"
[Check the track width and copper weight in sim/10_current_sensing/DUAL.md section 4 and state them.]

## 6. Number without its condition: ripple "40 times smaller" (line 543)
Original: "which makes the regulator's ripple about 40 times smaller"
Suggested: "which, with the capacitor after it, makes the regulator's ripple about 40 times smaller at the regulator's switching frequency [state frequency and capacitor from decisions.md entry 35, row l]"

## 7. Unclear step: why 2.4 mV gives 1.5 counts (line 543)
Original: "The converters' own current drops 2.4 mV across it, so zero current reads 1.5 counts high."
A reader dividing 2.4 mV by one count (0.81 mV) gets 3 counts, not 1.5.
Suggested: "The converters' own current drops 2.4 mV across it, so their reference is 2.4 mV low. A reading is a share of the reference, and zero current sits at half of it, so zero reads half of 3 counts high: 1.5 counts."

## 8. Sign convention not stated (lines 508, 561-562, 597)
Original: "The chain reads −160 to +145 A" ... "largest current into the motor" ... "76 A held still, flowing into the bridge"
Which direction is positive, and that "into the bridge" means out of the motor, is left to the reader.
Suggested (add to "Terms used in this section"): "- **Sign.** Current flowing from the switch node into the motor is positive; current flowing back from the motor into the bridge is negative. The chain reads −160 A to +145 A."

## 9. Unclear phrase: "the 76 A the board holds" (line 567)
Original: "Gain 50 stops at +58 A, under the 76 A the board holds"
Suggested: "Gain 50 stops at +58 A, under the 76 A one channel can push with the rotor held still (section 1)"

## 10. Unexplained jargon: "changes copper layer" (line 556)
Original: "The motor current changes copper layer twice more at each shunt."
Suggested: "The motor current passes through two more sets of vias (plated holes that join the board's copper layers) at each shunt. Each set adds a little resistance and heat."

## 11. Unclear table row: what error is "Readings the loop uses" (line 591)
Original: "| Readings the loop uses (A, B) | 0.24 A at 60 A | same, section 3 |"
Suggested: "| Total error of the A and B readings the current loop uses (tolerance, offset and timing together, as lesson 10 section 3 adds them) | 0.24 A at 60 A | same, section 3 |"
[Confirm which errors section 3 adds.]

## 12. Number without its condition: amplifier offset (line 590)
Original: "| Amplifier offset | ±50 mA | same, results table |"
Suggested: "| Amplifier offset (largest, at 25 °C; the FPGA's zeroing at each bridge start removes most of it) | ±50 mA | same, results table |"
[Confirm typical vs maximum and temperature in DUAL.md; state whether zeroing removes it.]

## 13. Unclear unit: C_LATE (line 596)
Original: "`C_LATE = 27` in `fpga/dual/rtl/channel_core.v` (line 35) assumes C is read 5.3 µs after A and B. The converter link reads it 1.97 µs after. The proposed value is 10."
The reader cannot tell what unit 27 and 10 are in, or check that 27 means 5.3 µs.
Suggested: "`C_LATE = 27` in `fpga/dual/rtl/channel_core.v` (line 35) is counted in [unit, from channel_core.v]; 27 of them is 5.3 µs. The converter link really reads C 1.97 µs after A and B, which is 10 of those units, so the proposed value is 10."

## 14. Sentence too long and unclear: "a part whose gain TI does not state" (line 597)
Original: "All of this rests on one datasheet picture (SBOS662C page 9, figures 7-21 and 7-22), read by eye, of a part whose gain TI does not state. If it is the gain-200 part, both effects are ten times smaller"
Suggested: "All of this rests on one datasheet picture (SBOS662C page 9, figures 7-21 and 7-22), read by eye. TI does not say which of the four gain versions that picture was measured on. The lessons assume gain 20, the one this board uses. If the picture is of the gain-200 version, the jump on our part would be about ten times smaller."

## 15. Unclear word "out" for an error (lines 581, 597)
Original: "it is up to 3.4 A out at 11,000 rpm" ... "a reading is then 0.4 A out at 10,900 rpm"
Suggested: "it is wrong by up to 3.4 A at 11,000 rpm" ... "a reading is then wrong by 0.4 A at 10,900 rpm"
