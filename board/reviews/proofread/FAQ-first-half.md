# Suggested edits: board/FAQ.md, first half (lines 1-330)

Read as an owner new to power electronics. Nothing was edited or run. Line numbers are from the file on 2026-12-10.

## 1. Contradiction: bulk-capacitor current limit (line 29 vs line 259)
- Line 29: "so the capacitors allow about 35 A each"
- Line 259: "stay inside their all-day ripple rating only up to about 36 A of phase current (lesson 09's figures)"
- Suggested: choose one figure and give its source and condition in both places, e.g. "about 35 A each, both channels running (`sim/09_bus_capacitors/DUAL.md`)". If 35 A and 36 A come from different conditions, name the condition at each.

## 2. Contradiction: hardware trip level called "80 A" (lines 44, 48)
- Line 44: "The 80 A hardware trip looks for too *much* current"
- Line 48: "high enough to set the 80 A trip"
- Suggested: "The hardware over-current trip (about 79.7 A, as low as 77.5 A with worst-case part tolerances; see the current question above) looks for too *much* current". Line 48 likewise: "set the over-current trip (about 79.7 A)".

## 3. Contradiction: the over-voltage trip's nominal level (line 137 vs line 275)
- Line 137: "60.6 V nominal, 58.2 to 63.1 V once part tolerances are counted"
- Line 275: "60.3 V is the bus level at which the board's over-voltage trip switches the bridges off at rest"
- Suggested: check `board/GUIDE.md` section 5 and `circuit.py` block 4, then use the same nominal figure in both answers, or say why they differ (for example, nominal setting vs. level "at rest" with hysteresis).

## 4. Number without its condition: braking bus voltage (line 9 vs line 21)
- Line 9: "braking hard lifts the bus from 50.4 V to about 55.4 V"
- Line 21: "77.9 A when braking lifts the bus to 60.3 V"
- Suggested for line 21: "77.9 A if braking lifts the bus to 60.3 V (the over-voltage trip's level, a worst case assumed for this sum; with a 0.05 ohm battery braking reaches about 55.4 V)". As written, a reader sees two different braking voltages with no reason given.

## 5. Unexplained term at first use: "register" (line 21)
- Original: "The FPGA's current limit after reset (register 32) is 70 A"
- Suggested: "The FPGA's current limit after reset is 70 A. (A **register** is a numbered setting held in the FPGA, which the host can read or write over CAN; this one is register 32.)" The term is only explained at line 200.

## 6. Unexplained term at first use: "gate drive" current (line 19)
- Original: "(16 A with the proposed 0.3 A gate drive)"
- Suggested: "(16 A if the gate drivers are set to push 0.3 A into each MOSFET's gate, as proposed to keep voltage spikes down; slower switching makes more heat)". The meaning is only given at lines 243 and 262.

## 7. Unexplained unit at first use: "°C/W" (line 28)
- Original: "Study d09 aims for 1.0 °C/W from sink to air"
- Suggested: "Study d09 aims for a heatsink that warms 1.0 °C above the air for each watt it carries (1.0 °C/W; smaller is better)". The explanation only comes at line 249.

## 8. Unexplained term at first use: "PWM" (line 29)
- Original: "3,500 mA × 0.85 at the PWM frequency"
- Suggested: "3,500 mA × 0.85 at the PWM frequency (PWM, pulse-width modulation, is the bridge's fast on-off switching, 20 kHz here)". PWM is only explained at line 128.

## 9. Number without its condition: fuse F1 "warm" (line 116)
- Original: "Warm, fuse F1 is sure of only about 83 A (Bel Fuse curve, p2, read by eye"
- Suggested: "At 60 °C, fuse F1 is sure of carrying only about 83 A without opening (Bel Fuse curve, p2, read by eye". Line 280 gives the 60 °C; "sure of" alone is also unclear to a newcomer.

## 10. Number without a source: bulk capacitance (line 112)
- Original: "with its 1.2 mF of bulk capacitors"
- Suggested: "with its 1.2 mF of bulk capacitors (`board/dual/circuit.py` block 4, or wherever the count and value are set)". No source is given for 1.2 mF anywhere in this half.

## 11. Number without a source: "the 30 A per channel it is meant to give all day" (line 239)
- Original: "the board cannot hold the 30 A per channel it is meant to give all day"
- Suggested: "the board cannot hold 30 A per channel all day, the target in `board/features.md` (row ...)". The 30 A target is not sourced; elsewhere (line 30) the feature list is cited for 60 A.

## 12. Number without a source: stage 4 supply limit (line 325)
- Original: "The damage comes at stage 4, behind a 1250 mA limit."
- Suggested: "The damage comes at stage 4, where the bench supply is limited to 1250 mA (`board/dual/BRINGUP.md`, settings table)." 1250 mA appears nowhere else in the document.

## 13. Number without its reason: "58 V line to line" (line 118, also 145)
- Original: "So the FPGA must keep back-EMF under 58 V line to line, at the peak"
- Suggested: "So the FPGA must keep back-EMF under 58 V line to line, at the peak: just below the over-voltage trip's lowest level, 58.2 V, so a free-spinning motor cannot hold the bus at the trip (`board/decisions.md` 41 d)." The reader is not told why 58 V.

## 14. Stale figure, contradicts a later answer: open-collector encoder speed (line 138 vs line 167)
- Line 138: "gives 314 kHz on 2 m against the fastest test motor's 464 kHz; with today's 2.2 kΩ its README gives 648 kHz, but the table has not been redone"
- Line 167: "good to about 415 kHz of A/B signal in the worst case, short of the 464 kHz"
- Suggested for line 138: "An open-collector encoder on 2 m of cable is good to about 415 kHz in the worst case, short of the fastest test motor's 464 kHz (`board/reviews/hand-calcs-2026-12-10.md`, 19_encoder_ports); see the encoder question below." Line 138 omits the newer hand check and leaves 648 kHz looking like the answer.

## 15. Sentence unclear: "A rough figure of mine" (line 40), and unexplained 64.4 V (line 127)
- Line 40 original: "A rough figure of mine, checked by no script:"
- Suggested: "A rough hand figure, written for this answer and checked by no script:" ("mine" has no clear author in a document written by several readers.)
- Line 127 original: "the surge diode's load above 64.4 V in the merged work"
- Suggested: "how much power the surge diode D4 must absorb if the bus rises above 64.4 V (the level where D4 starts to conduct; source: Vishay SMBJ58A datasheet, to be cited)". 64.4 V is not explained anywhere in this half.
