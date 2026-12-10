# Suggested edits: sim/LESSONS.md, first half (lines 1-465, lessons 01 to 09)

Read as an owner new to power electronics. Read-only; nothing was run. Line numbers are from the file as read on 2026-12-10.

## 1. Contradiction: is dual.py in `make check`? (lines 62-63 vs 364-365, 316)
- Original (lesson 01): "dual.py (the board figures) is **not** in `make check` (Makefile line 3 runs only sim/*/run.py)"
- Lesson 07 says: "That is now fixed: Makefile line 4 runs every `sim/*/dual.py`." Lesson 06 says the same.
- Suggested (lesson 01): "dual.py (the board figures) is in `make check` since 2026-12-10 (Makefile line 4 runs every sim/*/dual.py). Its last pass/fail result is not recorded here." Then drop "add dual.py to `make check`" from lesson 01's open items. (Check the Makefile first; one of the two statements is out of date.)

## 2. Contradiction: how many driver register words? (line 95 vs 390, 393)
- Original (lesson 02): "until the FPGA writes the two driver registers (words `16'h1B43` and `16'h2643` proposed)"
- Lesson 08 says: "Five register words, written after **every** enable".
- Suggested: "until the FPGA writes the driver's registers. Lesson 02 proposes the two gate-current words (`16'h1B43`, `16'h2643`); lesson 08 lists all five words needed, including dead time and the VDS trip."

## 3. Contradiction: the switch-off spike, 197 V or 199 V? (line 89 vs 397)
- Original (lesson 02): "puts 197 V (simulated) across a 100 V MOSFET"
- Lesson 08 says: "the spike figures (199 V as built, 81 V proposed)"; lesson 02 gives 95 V at the proposed 300/300 mA.
- Suggested: give one figure for each setting in both lessons, or say why they differ, e.g. "197 V in lesson 02's model, 199 V in lesson 08's (different edge model); both assume 10 nH."

## 4. Contradiction: the "safe bump" limit, 1.55 V or 1.06 V? (lines 87-88 vs 386)
- Original (lesson 02): "the limit is 1.55 V (an estimate for a hot, worst-case part)"
- Lesson 08 says: "over the 1.06 V estimated at 175 C ... crosses the threshold from about 87 C".
- Suggested (lesson 02): "the limit is 1.55 V, the lowest threshold estimated at [state temperature, e.g. 125 C]. Lesson 08 uses 1.06 V at 175 C, a stricter limit." Give the temperature each figure assumes.

## 5. Contradiction / missing condition: which over-voltage trip level? (line 445 vs 249-251)
- Original (lesson 09): "Braking bus 53.0 V + 2.6 V = 55.6 V, below the 60.3 V trip."
- Lesson 04 says 60.3 V holds only "at a rail of exactly 3.3 V" and "the board's lowest trip level is 58.2 V".
- Suggested: "Braking bus 53.0 V + 2.6 V = 55.6 V, below the lowest over-voltage trip level of 58.2 V (60.3 V nominal)."

## 6. Number without condition: the over-current trip (line 12; also 271)
- Original (lesson 01): "the board's over-current trip at 79.7 A"; lesson 05: "under the 80 A over-current trip"
- Suggested: "the board's over-current trip, nominally 79.7 A with every part at its printed value (it can be as low as 77.5 A with part tolerances; see Known errors)". Use 79.7 A, not 80 A, in lesson 05 too.

## 7. Unexplained terms in lesson 01: bus, duty, PWM, dead time (lines 7-18)
- Original: "A half-bridge connects a motor wire either to the bus or to ground" ... "70 % duty" ... "417 ns dead time"
- "Bus" is first explained in lesson 04 and "dead time" in lesson 08.
- Suggested: add after the first sentence: "The **bus** is the battery's positive rail and its capacitors. **PWM** (pulse-width modulation) is the fast on/off switching; the **duty** is the fraction of each period the wire is on the bus. **Dead time** is a short wait with both switches off, so they are never on together."

## 8. Unclear formula and "worst speed" (line 23)
- Original: "Turning at the worst speed, the ripple is bus / (12 x L x f)"
- L, f and "worst speed" are not defined.
- Suggested: "At the motor speed that gives the most ripple, the ripple is V_bus / (12 x L x f), where L is the winding inductance (16 uH) and f the switching frequency (20 kHz)."

## 9. Unexplained "limit after reset" (line 25; also 276, 449)
- Original: "At the 70 A limit after reset"
- Suggested: "At 70 A, the current limit the FPGA uses when it starts up (register 32's reset value)". The register is only named in lesson 09.

## 10. Unclear sentence: "One PWM step" (lines 27-28)
- Original: "One PWM step is 0.88 A with the rotor held still. The FPGA samples the current within 0.03 A of its average."
- Suggested: "The smallest change the FPGA can make to the duty (one count of its PWM counter) changes the current by 0.88 A with the rotor held still. The FPGA's sampling moment catches the current within 0.03 A of its average over the period."

## 11. The "three rules" are never named (line 91)
- Original: "No setting in the table passes all three rules."
- Suggested: "The three rules are: the bump on the held-off gate stays under 1.55 V; the switch-off spike stays under the MOSFET's 100 V; and the gate empties within the FPGA's 417 ns dead time. No setting in the table passes all three."

## 12. Number without condition: conduction heat (line 85)
- Original: "switching heat is 1.8 W, against 25.7 W for carrying 76 A"
- It is unclear whether these are per MOSFET, per half-bridge or per channel, and at what temperature. Line 97 says "per MOSFET" for a different figure.
- Suggested: "switching heat is 1.8 W per MOSFET, against 25.7 W per MOSFET for carrying 76 A (on-resistance at [temperature])."

## 13. Counter-intuitive figure left unexplained (line 299)
- Original: "76 A held still with lesson 15's motor gives **115 °C** (112 °C with the resistance following temperature)"
- A newcomer expects resistance to rise with heat, so the temperature to be higher, not lower.
- Suggested: add a clause saying why it is lower (for example, if the 115 °C figure uses a fixed hot resistance and the 112 °C figure lets it settle lower), or correct it if it is a slip.

## 14. Unexplained terms in lesson 03: cutoff, converter (lines 145, 168)
- Original: "Cutoff | 159 kHz" and "Amplifier noise (34 mA) is already below one converter step (81 mA)"
- Suggested: "Cutoff (the frequency above which the filter starts to weaken a signal)" and "below one step of the analog-to-digital converter, the smallest current change it can tell apart (81 mA)". Lesson 05 gives the step as 80.6 mA; use one figure.

## 15. Number without source: the 75 V ceiling (line 225; also 452)
- Original: "the bus peaks at **67.5 V**, 7.5 V under the 75 V ceiling"
- Where 75 V comes from is not said (MOSFET 100 V, can 80 V, a chosen margin?).
- Suggested: "7.5 V under the 75 V ceiling (the highest bus voltage the board allows, set by [part and rating, with datasheet citation, or "design decision"])."
