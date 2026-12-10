# Suggested edits: board/GUIDE.md, section 2 "The power stage"

Read as an owner new to power electronics. Read-only review: nothing in the project was changed or run. Arithmetic checks below are by hand from the guide's own figures; no source file was opened to confirm them.

## 1. Take-away: "35 A in both motors" reads as a total (line 173)

- Original: "the bulk capacitors allow only about 35 A in both motors at once, all day;"
- Suggested: "the bulk capacitors allow only about 35 A in each motor, with both running, all day;"
- Why: section 1 (line 72) says "about 35 A in each channel with both running". "In both motors" can be read as 35 A shared between them. The same wording recurs at line 225 ("about 35 A in both motors all day") and line 244 ("about 23 A in both motors at once"); change those too.

## 2. Take-away: "three big things are still open" leaves out open items the section itself raises (line 170)

- Original: "The circuit is drawn and has been simulated, but three big things are still open:"
- Suggested: "The circuit is drawn and has been simulated, but four big things are still open:" and add two bullets: "- no MOSFET has a resistor from gate to source (proposed, not made);" and "- without a heatsink the board holds only about 23 A in each motor all day, and the FPGA does not yet read the temperature sensors."
- Why: the section has a heading of its own, "Open: no resistor from gate to source" (line 212), and line 244 gives the 23 A heat limit, lower than the 35 A capacitor limit in the take-away. A reader who reads only the take-away would think 35 A is the all-day limit.

## 3. On-resistance: "Hot, it is higher." gives no size (line 181)

- Original: "Hot, it is higher."
- Suggested: "Hot, it is higher: [factor] at [temperature] (IPB027N10N5 datasheet, page/figure N)." If no one has read that figure yet, say "how much higher has not been read from the datasheet yet."
- Why: a number with no condition. The heat figures later in the section depend on the hot resistance, so the reader should be able to see what value was used.

## 4. "D2PAK package" is not explained (line 180)

- Original: "in the D2PAK package (Infineon's name for it is PG-TO263-3)"
- Suggested: "in the D2PAK package (the **package** is the part's plastic body and its leads; D2PAK is a flat surface-mount body with a large metal tab soldered to the board, which is the main way heat leaves the part. Infineon's name for it is PG-TO263-3)"
- Why: new term. The heat table at line 237 then depends on "the metal tab" without having said there is one.

## 5. Duty-cycle step: "1/900 of the bus" and "0.88 A" have no bus voltage (line 189)

- Original: "So one step of the duty cycle is 1/900 of the bus. With lesson 15's test motor (39 mΩ and 16 µH a winding) held still, one step is about 0.88 A"
- Suggested: "So the smallest change the FPGA can make to a leg's average voltage is 1/900 of the bus voltage (56 mV on a full 50.4 V battery). With lesson 15's test motor held still (39 mΩ a winding), that step changes the current by about 0.88 A at [bus voltage] (`sim/01_half_bridge/DUAL.md`, part 2)."
- Why: the current step depends on the bus voltage, which is not given. The 16 µH does not matter for a held-still motor and confuses the point. Check the figure too: 56 mV across one 39 mΩ winding is about 1.4 A, and across two in series about 0.72 A. Neither gives 0.88 A, so the condition behind 0.88 A should be stated.

## 6. Ripple formula: inputs and source missing (line 191)

- Original: "It is largest when the motor turns at about half speed. There its height from bottom to top (\"peak to peak\") is bus ÷ (12 × L × f), where L is one winding's inductance and f the PWM frequency. On a full 50.4 V battery that is 13.1 A."
- Suggested: "It is largest when the average voltage is about half the bus, which happens at about half speed. There its height from bottom to top (\"peak to peak\") is bus ÷ (12 × L × f), where L is one winding's inductance and f the PWM frequency. With lesson 15's motor (L = 16 µH), f = 20 kHz and a full 50.4 V battery, that is 13.1 A (`sim/01_half_bridge/DUAL.md`, [part])."
- Why: 13.1 A only follows with L = 16 µH, which was given two paragraphs back for a different purpose. The paragraph cites no source, and "half speed" is not linked to the half-on duty cycle that causes the peak.

## 7. "after reset is 70 A and not 76 A" (line 193)

- Original: "This ripple is why the current limit after reset is 70 A and not 76 A."
- Suggested: "This ripple is why the FPGA's current limit, as set at power-up, is 70 A and not the 76 A the full battery could drive into a held-still motor (section 1)."
- Why: "after reset" (reset of what?) and "76 A" (why that number?) are both left for the reader to work out. 76 A is the stall figure from section 1, line 70.

## 8. Dead-time loss: the numbers do not subtract (line 201)

- Original: "Settings that would give 90 A with no dead time give only about 76 A with it: 13.5 A lost."
- Suggested: "Settings that would give about 89.5 A with no dead time give only about 76 A with it: 13.5 A lost." (or "90 A ... 76 A: about 14 A lost"; use whichever `sim/01_half_bridge/DUAL.md` gives)
- Why: 90 - 76 = 14, not 13.5. A careful reader will stop on this.

## 9. "the gate driver's own pause" is not introduced (line 202)

- Original: "If the gate driver's own pause adds to the FPGA's, that becomes about 2.2 W; the datasheet does not say which, so this is unverified"
- Suggested: "The DRV8353 also inserts a dead time of its own (DRV pN). If that pause adds to the FPGA's instead of overlapping it, the heat becomes about 2.2 W. The datasheet does not say which, so this is unverified"
- Why: this is the first mention that the driver has its own dead time. "Says which" has nothing for "which" to refer to.

## 10. "the highest gate resistance the datasheet allows" and the threshold, uncited (line 209)

- Original: "Worst case (the highest gate resistance the datasheet allows) the lift is 1.8 V; a typical part gets about 1.1 V. The lowest threshold (the gate voltage where a MOSFET starts to conduct) is 2.2 V at 25 °C"
- Suggested: "Worst case (the MOSFET's internal gate resistance at the maximum the IPB027N10N5 datasheet gives, page N) the lift is 1.8 V; with the typical value it is about 1.1 V. The lowest **threshold** (the gate voltage where a MOSFET starts to conduct) is 2.2 V at 25 °C (IPB027N10N5 datasheet, page N)."
- Why: the reader cannot tell whose resistance or which datasheet. The threshold is a rating stated with no citation, and the project rules require one.

## 11. "stays low" here contradicts "goes low" in section 3 (line 210)

- Original: "The driver forgets its settings whenever its ENABLE pin stays low, which happens at every stop and every trip."
- Suggested: "The driver forgets its settings whenever its ENABLE pin is held low for longer than [time] (DRV pN), which happens at every stop and every trip."
- Why: section 3 (line 286) says "every time its ENABLE pin goes low". "Stays low" suggests a time condition but does not give it. Use one wording in both places, with the datasheet's figure.

## 12. "the gate floats" is not explained (line 214)

- Original: "If the connection to a gate breaks, the gate floats, and the other MOSFET's edges can lift it enough to turn it on"
- Suggested: "If the connection to a gate breaks, the gate floats (it is joined to nothing, so nothing holds its voltage down), and the switching edges of the other MOSFET in the leg can lift it enough to turn it on"
- Why: new term. "The other MOSFET" is also clearer as "the other MOSFET in the leg".

## 13. "covers less than first said" and "bring-up checks" (line 216)

- Original: "The review's own check found that it covers less than first said. ... For those, only the bring-up checks catch it, and only at assembly."
- Suggested: "A second reading in the review found that it covers fewer faults than the first draft claimed. ... For those, only the **bring-up checks** (the step-by-step power-on tests of a newly assembled board, `board/` [bring-up plan file]) catch it, and only once, at assembly, not a joint that cracks later in use."
- Why: "first said" has no referent, and "bring-up" is not explained in this section. "Only at assembly" hides the takeaway: a crack that forms in service is not caught at all.

## 14. "cut the ripple by 79 %" has no source or condition (line 227)

- Original: "Starting one channel's counter a quarter of a period later would cut the ripple by 79 %."
- Suggested: "Starting one channel's counter a quarter of a period later would cut the capacitor ripple current by 79 % at [current, both motors] (`sim/09_bus_capacitors/DUAL.md`, [part])."
- Why: a number with no source, and it is not clear whether this is the RMS ripple current in the cans or something else, or at what load.

## 15. 125 °C limit, the 95 W total and the 30 A target have no source (lines 242 and 244)

- Original: "With both motors turning at 60 A, one MOSFET makes 5.27 W and the whole board makes about 95 W (34 W at 30 A). Our own limit for the junction is 125 °C." and "That is below the 30 A the board is meant to give all day."
- Suggested: "With both motors turning at 60 A, one MOSFET makes 5.27 W (12 × 5.27 = 63 W); with the gate drivers, shunts and [rest] the whole board makes about 95 W (34 W at 30 A). Our own limit for the junction is 125 °C, a design decision (`board/decisions.md`, [entry]), which leaves margin under the 175 °C the datasheet allows (p3)." and "That is below the 30 A each motor is meant to give all day (`board/features.md`, [row])."
- Why: twelve MOSFETs make 63 W, so the reader cannot reconcile that with 95 W without being told what else is counted. The 125 °C limit and the 30 A target are stated with no source. If none exists, the rules say to log the limit as "no reference, design decision".
