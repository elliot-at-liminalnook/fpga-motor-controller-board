# Suggested edits: board/HANDOVER.md, section 4 ("Decisions waiting for the owner")

Read as an owner new to power electronics. Read-only review: nothing was run and no figure was recomputed
except simple subtraction where noted. Text in [square brackets] is a gap the author must fill from the
cited source; I have not invented any figure.

---

### 1. Unclear term: "supply questions" (line 1382, intro)

- **Original:** "The rest are smaller circuit choices, supply questions and one git question."
- **Problem:** On a motor-controller board, "supply" reads as the power supply (12 V, 5 V, 3.3 V). Section 4.E
  is about buying parts. Sections 4.C (sensors, connectors, cables) are also not mentioned.
- **Suggested:** "The rest are smaller circuit choices (4.D), sensor and cable questions (4.C), whether the
  parts can be bought (4.E), and two questions about the project itself (4.F)."

### 2. Contradiction: what "the trip" is (line 1390, against line 236 and the A1 table, line 1414)

- **Original:** "**The trip** is the board's own over-current comparator. It switches a bridge off without the
  FPGA, at 79.7 A nominal."
- **Problem:** "Words used throughout" (line 236) defines the trip as the over-current **and over-voltage**
  comparators. A1's table then uses "60.3 V (the trip)", a voltage, which the section's own definition does
  not cover.
- **Suggested:** "**The trip** is the board's own comparators. They switch a bridge off without the FPGA.
  The **current trip** acts at 79.7 A nominal; the **voltage trip** acts at 60.3 V on the bus." Then write
  "60.3 V (the voltage trip)" in A1's table.

### 3. Contradiction: where register 32's 70 A reset value is set (line 1388 against line 1592)

- **Original (1388):** "It resets to 70 A (`fpga/dual/rtl/can_regs2.v` line 88 ...)"
- **Original (1592):** "Register 32 resets to 70 A with no time limit (`channel_core.v` line 222)."
- **Problem:** Two different files and lines are given for the same fact. A reader cannot tell which to
  change when B2 asks to lower the default.
- **Suggested (1592):** "Register 32 resets to 70 A (`can_regs2.v` line 88) and `channel_core.v` (line 222)
  applies it with no time limit." [Confirm against the files which line sets the value and which applies it.]

### 4. Unexplained term: "base speed" (line 1428, A1 option 1)

- **Original:** "The motor gives up speed above 1.18 × base speed."
- **Suggested:** "The motor gives up speed above 1.18 × base speed. (Base speed is the fastest the motor
  can turn on the battery's voltage alone, without field weakening: about 13,300 rpm here.) [Confirm that
  15,660 / 1.18 matches the base speed the source uses.]"

### 5. Numbers without their condition: the field-weakening bus voltages (lines 1421 to 1423, A1)

- **Original:** "With 30 A of it the bus reaches 55 V, 52 A takes it to 64.4 V, and 60 A takes it to 69 V
  (66.5 V simulated, held there by the diode)."
- **Problem:** One long sentence with three cases, no speed or motor stated, and two values (69 V, 66.5 V)
  for the last case without saying which is the hand figure.
- **Suggested:** a small table, with the condition in its heading:
  "For the D5065 at the highest speed each field-weakening current allows [speed per row, from audit
  finding 12], with the bridge then switched off and the battery's path open:
  | Field-weakening current | Bus reaches |
  |---|---|
  | 30 A | 55 V |
  | 52 A | 64.4 V |
  | 60 A | 69 V by hand; 66.5 V simulated, because the surge diode holds it there |"

### 6. Unexplained term: "the 95 A corner" (line 1448, A2)

- **Original:** "how is the 95 A corner carried?"
- **Problem:** "Corner" (presumably the worst-case operating point) is not defined anywhere in section 4.
- **Suggested:** "how is the worst case of about 95 A from the battery (both channels at full load at the same
  time, 2 × 47 A, a hand figure) carried?"

### 7. Unclear sentence: the fuse's warm rating (line 1455, A2)

- **Original:** "**When warm (60 °C)** the fuse is sure only of 83 A."
- **Suggested:** "**When warm.** At 60 °C around it, the fuse is only rated to carry 83 A without blowing
  [cite Bel datasheet page]. Two channels at full load take about 95 A ..."

### 8. Unexplained terms and a missing condition: the pre-charge figures (lines 1485 to 1491, A3)

- **Original:** "The gate driver's VDRAIN pin allows 2 V/µs (DRV8353 p10). With 5 mΩ on a short 0.1 µH lead
  the bus rises at 3.56 V/µs and peaks at 80 V." and later "a dwell of at least 5 RC".
- **Problem:** VDRAIN, "5 mΩ" (of what?), the unit µH, and "5 RC" are not explained. It is not said what
  event produces the rise (closing a switch onto empty capacitors).
- **Suggested:** "The gate driver's VDRAIN pin (where it senses the bus) allows the bus to rise by at most
  2 V each microsecond (DRV8353 p10). When the battery is joined to empty capacitors with no pre-charge, the
  bus rises faster than that: with a battery of 5 mΩ internal resistance and a short lead of 0.1 µH (its
  inductance, which lets the current overshoot) it rises at 3.56 V/µs and peaks at 80 V." And: "a dwell of
  at least 5 RC (wait five times the resistor's ohms × the bus capacitance before closing the main contact,
  by which time the capacitors are over 99 % charged)."

### 9. Apparent contradiction: the fuse "breaks 1000 A" but "promises nothing below 350 A" (line 1574, A8, against line 1451, A2)

- **Original (A8):** "The 100 A fuse promises nothing below 350 A, ..."
- **Problem:** A2 says the same fuse breaks 1000 A. A new reader cannot square "breaks up to 1000 A" with
  "does nothing below 350 A". Two different ratings are meant: the most it can safely interrupt, and the
  least current that is sure to blow it quickly.
- **Suggested:** "The 100 A fuse is only sure to blow quickly at 350 A or more [cite Bel's time-current curve
  and the time]; between 100 A and 350 A it may take a long time or not blow at all. (Its 1000 A rating in
  A2 is the other end: the largest current it can interrupt safely.)"

### 10. Numbers without their condition, and an unexplained 76 A (lines 1593 to 1594, B1)

- **Original:** "At 60 A they carry 4.94 A each, at 76 A 6.25 A"
- **Problem:** The sentence before says "both motors at 30 A"; this one does not say whether 60 A and 76 A
  are in both motors. The heading says the FPGA allows 70 A, so a reader does not know where 76 A comes from.
- **Suggested:** "With both motors at 60 A they carry 4.94 A each; with both at 76 A (the highest figure
  `features.md` quotes [confirm]), 6.25 A each. Both are above the 2.98 A rating."

### 11. A sum the reader cannot follow (line 1618, B2)

- **Original:** "with 70 A asked plus 60 A of field weakening, perfect parts reach 78.5 A."
- **Problem:** 70 A "plus" 60 A reads as 130 A to a newcomer. The two currents are at right angles and are
  not added directly, and 78.5 A is presumably a peak seen by the trip, not their sum.
- **Suggested:** "with 70 A of torque current asked and 60 A of field-weakening current (the two are at
  right angles inside the motor, so they do not simply add), the current the trip sees in one winding peaks
  at 78.5 A even with perfect parts [confirm the quantity from lesson 22]."

### 12. Number without its condition (line 1620, B2)

- **Original:** "**Lessons-dual owner-decision-10:** at 76 A the room is 1.97 A nominal and 0.20 A at worst."
- **Problem:** The trip is 79.73 A nominal, and 79.73 − 76 = 3.73 A, not 1.97 A. Something else (ripple,
  field weakening, the amplifier's error) is being subtracted, but the sentence does not say what.
- **Suggested:** "**Lessons-dual owner-decision-10:** with register 32 at 76 A, the gap between the highest
  current the FPGA allows [after which allowance, from the source] and the trip is 1.97 A on nominal parts
  and 0.20 A with every part at its worst tolerance."

### 13. Unclear reference: "the board's 80 A" (line 1698, B5)

- **Original:** "At 175 °C, 0.5 V can trip as early as 79 A, under the board's 80 A;"
- **Problem:** No "80 A" for the board is defined. The trip is 79.7 A; register 32 is 70 A; `features.md`
  quotes 60 to 76 A.
- **Suggested:** "At a MOSFET temperature of 175 °C, a 0.5 V level can trip at as little as 79 A, which is
  below the board's own current trip (79.7 A) [or name the 80 A figure meant and its source]; ..."

### 14. Number without source, and an apparent contradiction with A1 (line 1800, E2)

- **Original:** "The 63 V sister part is not a substitute: it is under the 72.4 V needed."
- **Problem:** 72.4 V appears nowhere else in section 4, with no source. A1 treats the capacitors' limit as
  80 V. A reader cannot tell why 72.4 V is "needed" rather than 60.3 V or 80 V.
- **Suggested:** "The 63 V sister part is not a substitute: the capacitors must withstand 72.4 V [which
  event, and source], and 63 V is below that. The part drawn is rated 80 V (A1)."

### 15. Unclear wording: "a limp appendage falls" (line 1548, A6)

- **Original:** "Keep the hardware cut (safe, but a limp appendage falls)."
- **Problem:** The robot and its limbs have not been introduced in this section. "Safe" and "falls" sit in
  the same short phrase without saying who or what is kept safe.
- **Suggested:** "Keep the hardware cut. The drive stops at once, which is safe for the electronics and for
  anyone near a spinning motor; but a robot joint the motors were holding up will drop under its own weight
  unless it has a brake."
