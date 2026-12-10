# Suggested edits: board/FAQ.md, second half (lines 334-658)

Read as an owner new to power electronics. Read-only: nothing in the project was changed. Line numbers are those of board/FAQ.md at the time of reading.

## 1. Line 336: "short" could mean an electrical short (unclear)
- Original: "Three more (the gate driver, the bulk capacitor and the fuse) are short and have alternates that each carry a cost."
- Suggested: "Three more (the gate driver, the bulk capacitor and the fuse) are in short supply. Each has an alternative, and each alternative has a cost."

## 2. Line 338 against lines 382, 400 and 638 (contradiction)
- Original (line 400): "The Tang Primer 25K module is listed as retired by two sellers (SparkFun and Core Electronics); DigiKey's pages disagree"; (lines 382 and 638): "the module is listed as retired by two shops"
- Line 338 says the "Obsolete" mark at DigiKey is for SparkFun's kit, "not Sipeed's own module".
- Suggested (lines 382, 400, 638): "Two shops (SparkFun and Core Electronics) list it as retired. SparkFun's listing is for its own kit, the module on a base board, not for Sipeed's bare module. Whether Sipeed still sells the module is not known."

## 3. Line 342: "92 V against 100 V" has no stated condition, and looks like it contradicts the 80 V rating on line 9
- Original: "It tolerates less over-voltage (92 V against 100 V, TDK p3)"
- Suggested: "Its surge voltage, the short over-voltage it may take now and then, is lower: 92 V against Panasonic's 100 V (TDK p3). Both are rated 80 V for continuous use."
- (Check the 80 V continuous figure for the TDK part against TDK p3 before adopting.)

## 4. Line 498: the ripple frequency is not explained against the 20 kHz switching rate given on line 21
- Original: "3.5 A at 100 kHz times 0.85 for the 30 to 50 kHz range"
- Line 342 also says "its ripple rating at 40 kHz". A reader who knows the bridge switches at 20 kHz (line 21) will not see why 30 to 50 kHz applies.
- Suggested: "3.5 A at 100 kHz times 0.85, the maker's correction for ripple between 30 and 50 kHz. The capacitors' ripple is at 40 kHz, twice the 20 kHz switching rate, because [reason, with source]."
- If the 40 kHz cannot be sourced, say so in the text.

## 5. Line 508: "about 35 A across both motors" contradicts 35 A per channel on lines 29, 485 and 498
- Original: "about 35 A across both motors (row 8.4) is one of them."
- Suggested: "one of them is about 35 A in each motor with both running (row 8.4)." (Check row 8.4 for which one it means. If it is 35 A summed, explain why it differs from the capacitor limit.)

## 6. Line 577: "35 A in both motors" could be read as a total
- Original: "The bus capacitors allow about 35 A in both motors all day"
- Suggested: "The bus capacitors allow about 35 A in each motor, with both running, all day"
- Line 259 (first half) gives "about 36 A" for the same limit. Choose one figure, or explain the difference.

## 7. Line 558 against line 146: two different "steps" of current, neither linked to the other
- Original (558): "Currents are stored as amps / 165 x 32768, so one step is about 5 mA"
- Line 146 says "One step of the current reading is 80.6 mA".
- Suggested addition after line 558: "This 5 mA is the step of the number stored in a register. The current measurement itself is coarser: one step of the converter is 80.6 mA (GUIDE section 4). So setting a limit to the nearest 5 mA does not make the board measure that finely."

## 8. Line 572 against line 23: the trip's worst-case level differs
- Original (572): "Lesson 22 (not merged) finds that part tolerances can put the trip anywhere from 74.4 to 86.1 A"
- Line 23 says the worst corner of 1 % parts takes the trip down to 77.5 A (hand-calcs review), and that GUIDE gives 78.8 A.
- Suggested: add one sentence that states which figure to trust and why they differ, for example: "This is wider than the 77.5 A worst case on line 23 because lesson 22 also counts [what it counts]. Lesson 22 is unmerged and has not been checked by the hand-calcs review."

## 9. Line 458: sentence too long, and "80 A" differs from 79.7 A used elsewhere
- Original: "If the host keeps sending \"run\" and heartbeats and the stop is then released, the gate driver wakes within about 1 ms by itself (DRV8353 datasheet SLVSDY6A, sleep mode, p53) and the bridge restarts at the loop's voltage limit, about 29 V on a 50.4 V battery, with no new command. The 80 A hardware current trip should still cut it, ..."
- Suggested: "Suppose the host keeps sending \"run\" and heartbeats, and the stop is then released. The gate driver wakes by itself within about 1 ms (DRV8353 datasheet SLVSDY6A, sleep mode, p53). The bridge then restarts at once at the loop's voltage limit, about 29 V on a 50.4 V battery, with no new command. The hardware current trip, at about 79.7 A, should still cut it, ..."

## 10. Line 520 against line 523 (small contradiction)
- Original (523): "the diode current (about 12 A at 15,600 rpm) still flows"
- Line 520 gives "12.5 A at most when stopped at 15,600 rpm".
- Suggested (523): "the diode current (up to 12.5 A at 15,600 rpm, line above) still flows"

## 11. Line 627 contradicts lines 632 and 633
- Original: "the two-channel board is fully drawn and checked on paper, but none of it has been built."
- Line 632 says check.py last gave 6 FAIL, and line 633 says the layout is about half done and lacks 22 parts.
- Suggested: "the two-channel schematic is drawn, but its checks do not all pass, the layout is about half done, and nothing has been built."

## 12. Line 629: "Make the work safe" is unclear (safe from what?)
- Original: "**Make the work safe.** This is now mostly done."
- Suggested: "**Save the work in git, so a crash cannot lose it.** This is now mostly done."

## 13. Line 380 (also 364, 454, 462): "my" has no owner
- Original: "**Rough guide, not a quote:** my own guess, from no file, is that ..."
- The opening paragraph says the answers were written from the repository and checked by a second reader, but does not say who "I" is.
- Suggested: "**Rough guide, not a quote:** Claude's own guess, from no file, is that ..." (or name the writer once in the opening paragraph).

## 14. Line 474: "switchable current and phase filters" is not explained
- Original: "voltage sensing on all three phases, and the MkVI's switchable current and phase filters."
- Suggested: "voltage sensing on all three phases, and the MkVI's switchable filters on the current and phase-voltage readings (filters that smooth a measurement; switchable means the FPGA can choose a slower, quieter setting or a faster one)." (Check the meaning against `sim/03_switchable_filter` before adopting.)

## 15. Line 340: VREF and CVREF are not explained
- Original: "VREF (pin 26) taken off 3.3 V and left open or grounded, the capacitor on VREF (CVREF) removed"
- Suggested: "VREF (pin 26, the reference voltage the DRV8353's current amplifiers measure from; the DRV8350 has no amplifiers) taken off 3.3 V and left open or grounded, and its capacitor (CVREF) removed". (Confirm the reason from the DRV8350 datasheet p5 before adopting; it is not stated in the FAQ.)
