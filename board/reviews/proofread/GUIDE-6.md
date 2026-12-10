# Suggested edits: board/GUIDE.md, section 6 "The supplies" (lines 729 to 825)

Read as an owner new to power electronics. Read-only: nothing in the project was changed. Line numbers are those of GUIDE.md at the time of reading.

## 1. Line 739: unexplained term ("spare current")
- Original: "The 12 V step has the least spare current."
- Suggested: "The 12 V step has the least spare current: the smallest gap between what it is asked to supply and the current at which the chip starts cutting its pulses short (see "The tight rail is 12 V")."

## 2. Line 746: wording contradicts section 5 (D4 is not in the path)
- Original: "VBUS (battery, after fuse F1 and surge diode D4) -> U51"
- Suggested: "VBUS (battery, after fuse F1; surge diode D4 sits across it) -> U51"
- Why: "after ... D4" reads as if the current passes through D4. Section 1 (line 51) and section 5 (line 674) say D4 is a diode "across the bus", not in series.

## 3. Line 758: term used before it is explained ("ripple")
- Original: "this kind of chip switches on at the lowest point of the ripple at its feedback pin"
- Suggested: "this kind of chip starts each pulse when the small saw-tooth wobble on its feedback pin (the ripple, explained in the next part) reaches its lowest point"
- Why: "ripple" is first defined at line 764, six lines later.

## 4. Line 764: number without its reason (why 75 V)
- Original: "(hand figure 1.01 A, worked at 75 V in, more than the bus ever reaches)"
- Suggested: "(hand figure 1.01 A. It was worked at 75 V in, more than the bus ever reaches, because the coil's ripple, and so its peak, grows as the input voltage rises; a higher input is the worse case)"

## 5. Line 766: number without its condition (old coil's 1.75 A)
- Original: "The old coil (Bourns SRN8040TA-680M) saturated at 1.75 A, exactly the highest limit."
- Suggested: "The old coil (Bourns SRN8040TA-680M) saturated at 1.75 A (state whether typical or minimum, and the datasheet and page), exactly the highest limit."
- Why: the new coil's 2.6 A is carefully called "typical, at 10 % inductance drop"; the old figure has no condition or source, so the two cannot be compared on equal terms.

## 6. Line 768: contradiction with the paragraph before it (1 A rating)
- Original: "the module could draw about 680 mA at 5 V, 3.4 times the allowance, before U51 reaches its 1 A rating"
- Suggested: "the module could draw about 680 mA at 5 V, 3.4 times the allowance, before U51's output reaches 1 A. (The paragraph above says the 1 A figure is not to be planned on; the real ceiling is the 1.25 A lowest current limit on the coil's peak, so state which one this room is measured against.)"
- Also: "If the module is measured above that" -> "If the module is measured drawing more than about 680 mA at 5 V". "That" could mean 200 mA, 680 mA or 0.7 A.

## 7. Line 776: claim too broad; contradicts section 9
- Original: "The board's +3V3 feeds three of the module's bank supplies, so every signal on this board is at 3.3 V"
- Suggested: "The board's +3V3 feeds three of the module's bank supplies (VCCIO0/1, 2/3, 6/7). Banks 4, 5 and 10 are fed by the module's own 3.3 V (section 9). So every FPGA pin this board uses works at 3.3 V; the gate drivers, encoders and battery side of course do not."
- Why: section 9 (line 1077) says banks 4, 5 and 10 are fed inside the module, and line 1091 notes bank 5 is driven by a receiver on the board's +3V3. "Every signal on this board" also includes 12 V and 5 V signals.

## 8. Line 786: contradicts section 9's open review point
- Original: "Whether the module minds is not known. Gowin asks for no order between the FPGA's core and pin supplies"
- Suggested: "Whether the module minds is not known. Gowin asks for no order between the FPGA's core and pin supplies, but that covers the FPGA chip, not the module's own regulators. One known risk from the order: motor 1's encoder receiver (on the board's +3V3) may drive bank-5 pins before the module's own 3.3 V has come up (section 9, review point P33)."

## 9. Line 788: number without its battery voltage
- Original: "that is 10.8 W from the battery"
- Suggested: "that is 10.8 W from the battery (at what battery voltage, and with the 85 % efficiency allowance from the table)"
- Why: readers will want to turn this into a current at 36 V and 50.4 V; the conditions of the hand sum should be stated.

## 10. Line 792: sentence too long; thresholds without condition
- Original: "It lets go once the rail is above 95 % of its set voltage. It pulls low below 90 % (typical), when the chip is switched off, and while the chip's input is between 1.4 V and its **under-voltage lock-out** (the input voltage below which the chip refuses to run: 2.45 V at most, falling) (BK3 p7, table 1; p4)."
- Suggested: "It lets go once the rail is above 95 % of its set voltage (typical). It pulls low in three cases: the rail is below 90 % (typical); the chip is switched off; or the chip's input is too low to run. That last case is the **under-voltage lock-out** (UVLO): the input voltage below which the chip refuses to run, 2.45 V at most as the input falls. PG holds low from that point down to an input of 1.4 V (BK3 p7, table 1; p4)."

## 11. Line 794: number without its source (3.6 V)
- Original: "which limits it to 3.6 V / 10 kΩ = 0.36 mA. PG can sink up to 1 mA, and its low level is then 0.4 V at most (BK3 p4)."
- Suggested: "which limits it to 3.6 V / 10 kΩ = 0.36 mA (3.6 V being the highest the 3.3 V rail is allowed to reach, with its source). PG can sink up to 1 mA, and its low level is then 0.4 V at most (BK3 p4). That 0.4 V is below the voltage U44 reads as low (give U44's figure and page), so the gate sees a clean 'stop'."
- Why: the rail is 3.318 V; the reader does not know where 3.6 V comes from, nor whether 0.4 V counts as "low" for U44.

## 12. Line 796: numbers without a source (1.65 V, 1.5 V)
- Original: "the rail is then too low for the logic gates (1.65 V) and the gate driver (1.5 V) to work at all."
- Suggested: "the rail is then too low for the logic gates (lowest supply 1.65 V, SN74LVC1G08 SCES217AA p_) and the gate driver's logic pins (1.5 V, DRV8353 datasheet p_) to work at all."
- Why: CLAUDE.md asks that every rating be cited; these two are the only bare figures in the paragraph.

## 13. Line 800: unexplained unit and unclear direction ("10 ns/V", "at best")
- Original: "RUN's edge into U44 is slower than the 10 ns/V that gate asks for (SN74LVC1G08, SCES217AA p5): 12.1 ns/V at best with the gate's own 4 pF."
- Suggested: "A logic input wants its voltage to change quickly; the datasheet states this as the longest time allowed per volt of change, 10 ns/V (SN74LVC1G08, SCES217AA p5). R159 and the gate's own 4 pF input slow RUN's edge to 12.1 ns/V even with nothing else on the line, so it is too slow. With more capacitance (wiring, PG's pin) it would be slower still."

## 14. Line 804: assumption stated as fact; condition missing for 11 mW
- Original: "It has 18 mV of that ripple with the battery empty (36 V)" and "They still draw about 11 mW together"
- Suggested: "It has 18 mV of that ripple at 36 V, the voltage the lessons take as 'empty' (an assumption, see "The chain")" and "They still draw about 11 mW together (at what bus voltage)"
- Why: line 748 says 36 V is an assumption because features.md gives no lowest voltage; here it reads as fact. Also split this bullet: it covers two different subjects (the DRV8353's own regulator, and U51's light-load behaviour).

## 15. Line 805: number does not match its stated inputs; unexplained term ("stiffer")
- Original: "50.4 V and 0.05 Ω, about 790 A for a tenth of a millisecond. With a much stiffer battery it is not shown to be safe."
- Suggested: "50.4 V and 0.05 Ω of battery resistance: about 790 A peak (less than 50.4 V / 0.05 Ω = 1008 A because of the wiring and capacitor resistance, give the figures), for about a tenth of a millisecond. With a **stiffer** battery (one with less internal resistance, so it can push more current) it is not shown to be safe."
- Why: a reader who divides 50.4 by 0.05 gets 1008 A and will think 790 A is a mistake.

## Also noted (not counted)
- Line 811: "about 32 °C above the board at 48 V in" gives no load; add "at the worst load in the table".
- Line 811 vs section 8 (line 1029): section 6 says a short dips 5 V to 4.1 V or 3.1 V (half-value capacitors); section 8 says it dips only 0.33 V (lesson 19). Both may be right under different assumptions; a sentence linking them would stop a reader thinking they disagree.
