# Suggested edits: board/HANDOVER.md section 6 (Risks and unknowns)

Read as an owner new to power electronics. Line numbers are from the file as read on 2026-12-10. Nothing was edited or run.

## 1. Contradiction: how much room is left in the FPGA (6.1 e, line ~2371)
- Original: "A trial of 18,759 did not place. \"The room left is at most some 1,300 places\""
- Problem: "Where this stands" (line 193) says `fit.py` has an "18,000-place limit" and the merged design is "about 18,200 places". 17,436 + 1,300 = 18,736 is above that 18,000 limit. "Places" is also never explained.
- Suggested: "A **place** is one unit of FPGA logic as `fit.py` counts it. The design that placed uses 17,436. `fit.py` sets a limit of 18,000 (so about 560 left), and a trial at 18,759 failed to place. Above 18,000 is untested ground. The merged work branches are estimated at about 18,200 (see 'Where this stands'), already over the limit."

## 2. Unexplained term: "seed" (6.1 a item 3, line ~2306; 6.1 c, line ~2342)
- Original: "Seed 1 times the 36 MHz domain at 65.7 MHz"
- Suggested: "On one placement run (nextpnr's 'seed 1'; a seed is the starting number for its random placement, and each seed gives a slightly different layout inside the chip), the 36 MHz logic would still work up to 65.7 MHz."

## 3. Unexplained tools: "apicula", "gowin_pack", "nextpnr" (6.1 a, line ~2283)
- Original: "apicula's `gowin_pack` ignores what the Verilog asks for and writes values of its own"
- Suggested: "apicula is the open-source project that documents Gowin chips; its `gowin_pack` program writes the bitstream. nextpnr is the open-source program that places and wires the design inside the chip. `gowin_pack` ignores the loop-filter values the design asks for and writes its own: ..."

## 4. Number without its condition: the 2^20-clock reset wait (6.1 a, line ~2293)
- Original: "a 16-clock reset pulse after 2^20 clocks without lock"
- Suggested: "a 16-clock reset pulse after 2^20 clocks of the 50 MHz input without lock (about 21 ms)". (The clock that counts is assumed to be the 50 MHz input, since the PLL's own clock is what is missing; confirm in `ca6150a`.)

## 5. Number without its condition: 0.22 V and 0.60 V on the gate lines (6.1 d, line ~2352)
- Original: "hold the 17 gate-chain lines at 0.22 V, and at 0.60 V at most"
- Suggested: "hold the 17 gate-chain lines at about 0.22 V with Gowin's typical pull-up current, and 0.60 V at most with the full 400 uA (400 uA x 1.5 kOhm), against the 0.8 V below which a gate input reads low." (State where the 0.22 V typical current comes from.)

## 6. Contradiction: the proposed gate current (summary item 1, line 2237, against 6.1 g, line ~2427)
- Original: "The fix (300 mA) costs heat. Neither has been settled."
- Problem: 6.1 g ends by suggesting 0.6 A, between the two, and 6.3 a says 300 mA still gives 95 V to 110 V. The summary reads as though 300 mA is the fix.
- Suggested: "One proposed fix is a weaker gate current (300 mA, lesson 08). It cuts the spike to about 95 V, still near the 100 V rating, and adds heat. A middle value such as 0.6 A is also suggested. None has been chosen."

## 7. Sentence unclear: which spike figure belongs to which condition (6.3 a, line ~2504)
- Original: "The spike falls under 100 V only near 1 nH at the reset gate current, and is 95 V at 300 mA (lessons-dual fpga-7). A verifier's estimate that adds the package's source inductance gives about 110 V, \"still slightly over 100 V\""
- Suggested: "At the driver's reset gate current the spike stays under 100 V only if the loop is about 1 nH, far below the assumed 10 nH. At 300 mA and 10 nH it is 95 V. A second reviewer, who also counted the inductance inside the MOSFET package, got about 110 V at 300 mA: over the 100 V rating." (Confirm in fpga-7 that the 110 V is at 300 mA.)

## 8. Unexplained term and formula: "volts per ampere x 86 A + 63.1 V" (6.3 a, line ~2516)
- Original: "The rule: volts per ampere × 86 A + 63.1 V must stay under 100 V before stage 8."
- Suggested: "Measure the overshoot at a small trip current and divide it by that current (volts of overshoot per ampere cut). Multiply by 86 A, the highest current the trip can let through, and add 63.1 V, the highest bus voltage (state its source). The total must stay under the MOSFET's 100 V rating before stage 8."

## 9. Contradiction: the trip window (6.4 c, line ~2637, against section 1, line 383)
- Original: "Expect ±80.2 A, between 74.6 and 86.0 A."
- Problem: Section 1.1 gives lesson 22's figures as "79.73 A with perfect parts, 74.4 to 86.1 A at the corners". "Corner" is not explained either.
- Suggested: "Expect about 80.2 A by hand (74.6 to 86.0 A with part tolerances). Lesson 22's simulation gives 79.73 A with perfect parts and 74.4 to 86.1 A on its worst-case ('corner') boards, where every tolerance is pushed the same way." Or reconcile the two and keep one.

## 10. Contradiction: field-weakening current (6.1 h table, line ~2439, against section 1.1, line 319)
- Original: "Past about 17,800 rpm (reachable with 60 A of field weakening)"
- Problem: section 1.1 says lesson 21 found no fault that harms a part "at up to 30 A of field weakening". The reader cannot tell whether 60 A is allowed. The rpm also depends on which motor.
- Suggested: "Past about 17,800 rpm with the lesson motor (state which), reachable only with about 60 A of field weakening. Lesson 21 tested only up to 30 A, so the range from 30 to 60 A is unchecked."

## 11. Number unclear: rpm for 79.5 % duty against 12,200 rpm (6.3 d, line ~2568 and ~2573)
- Original: "Above about 79.5 % duty (about 8,000 rpm on a full battery)" ... "a reading wrong by 1.4 A at 12,200 rpm and up to 22 A at the top"
- Problem: the reader cannot tell how 12,200 rpm and "the top" relate to 8,000 rpm. Duty alone does not give rpm without the motor and the battery voltage.
- Suggested: "Above about 79.5 % duty (about 8,000 rpm with the lesson motor on a full 58.8 V battery [state the figures]) ... wrong by 1.4 A at 12,200 rpm (with field weakening) and up to 22 A at the highest speed modelled ([state rpm])."

## 12. Contradiction: the two trip-resistor proposals (6.3 d, line ~2585, against 6.4 c, line ~2638 and 6.6)
- Original: "move the trip's middle resistor from 18.7 kΩ to 24.3 kΩ (about ±90.5 A ...), or lower register 32 to about 65 A" and, in 6.4 c, "The 18.7 kΩ middle resistor to 20.5 kΩ (about 83.5 A nominal ...), or register 32 to 66 A"
- Problem: two different new values for the same resistor and two register-32 values (65 A, 66 A), with no note saying they are alternatives for different problems. Section 1.1 also gives 60 A and 66 A.
- Suggested: add to both: "This and the proposal in [6.4 c / 6.3 d] change the same resistor. 20.5 kΩ is enough for the tolerance problem; 24.3 kΩ is needed only if the INA240 pulse proves large. Choose one. Register 32's power-up value has also been proposed as 60, 65 and 66 A (see section 1.1)."

## 13. Contradiction: pre-charge voltage (6.4 d, line ~2647, against 4.A A3, line ~1609)
- Original: "plugging in can pass the driver's 2 V/µs VDRAIN slew limit and ring the bus past 80 V"
- Problem: A3 gives 80 V on a 0.1 µH lead, 95 V on the project's own 0.37 µH lead and 103 V on a 1 µH lead. "Past 80 V" understates it. VDRAIN is also not explained.
- Suggested: "plugging in can make the bus rise faster than the 2 V/µs the gate driver's VDRAIN pin (its connection to the bus) allows, and ring to 80 V on a 0.1 µH lead, 95 V on the project's own 0.37 µH lead and 103 V on a 1 µH lead, over the MOSFETs' 100 V (section 4, A3)."

## 14. Unexplained figures: battery pad currents (6.4 b table, line ~2614)
- Original: "61.7 A (one channel at 60 A, one at 30 A) to 95 A (both at the corner)"
- Problem: 60 A + 30 A is 90 A of motor current, yet the battery figure is 61.7 A. The reader needs to know that battery current is lower than winding current, and what "the corner" is.
- Suggested: "61.7 A from the battery when one motor runs at 60 A and the other at 30 A (battery current is smaller than motor current because the bridge passes on power, not current: at part speed, a high winding current draws less from the battery), up to 95 A when both run at full current and full speed (2 x 47 A, by hand)."

## 15. Unexplained terms: "the half rule", "I²t", "can", "SPx" (6.3 b line ~2539; 6.4 a lines ~2594 and ~2604; 6.3 a line ~2510)
- Original: "The half rule holds only to 73.7 °C"; "A time or I²t limit"; "Each can is rated 2.98 A"; "The driver's low-side sense (SPx) and VDRAIN"
- Suggested, added to "Words used here":
  - "**Half rule:** the project's rule that a part runs at no more than half its rated power. The shunt meets it only while its terminal stays under 73.7 °C; the assumed 82 °C is above that."
  - "**I²t limit:** a limit on current squared times time, which tracks the heat a current builds up. It allows a short burst but not a long one."
  - "**Can:** one bulk (electrolytic) capacitor, named for its shape."
  - "**SPx / VDRAIN:** pins on the gate driver that measure the low-side MOSFET's voltage (SPx) and the bus (VDRAIN). They should have their own track to the MOSFET so that they read the true voltage."
