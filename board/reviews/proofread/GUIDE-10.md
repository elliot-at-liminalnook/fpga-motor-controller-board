# Suggested edits: board/GUIDE.md, section 10 "The control design in the FPGA"

I read this as an owner new to power electronics. Each edit gives the line number in
board/GUIDE.md (as read on 2026-12-10), the original phrase, the suggested text, and why.
I did not open the Verilog or the lesson files. Edits that rely on another section of
the guide say which. Edit 9 contains a hand calculation of my own, marked as such.

## 1. "top of the count" is not explained (line 1197)

Original:
> The currents are read near the top of the count. That is the middle of the time the low-side switches are on.

Suggested:
> The currents are read near the top of the count, when the counter is near 900. Every compare value is below 900, so at that moment all three top switches are off and all three low-side switches are on. The top of the count is the middle of that low-side stretch, and the shunts carry the motor current then.

Why: the reader has to work out from the "compare value" bullet that the top of the count means all low-sides are on. Section 4 calls this the "quiet stretch"; link it.

## 2. The filter delay has no source and is a time constant, not a fixed delay (line 1205)

Original:
> | the fast filter (1 kΩ, 1 nF) | 1.0 µs | |

Suggested:
> | the fast filter (1 kΩ, 1 nF) | 1.0 µs, its time constant R × C | no datasheet: 1 kΩ × 1 nF, design decision |

Why: the source column is blank. 1.0 µs is the time the filter takes to cover 63 % of a step (glossary, "Time constant"), not a delay after which the reading is exact. Say so.

## 3. C_LATE's units are not given, and the consequence is missing (lines 1217-1219)

Original:
> `channel_core.v` assumes the gap is 5.3 µs (`C_LATE = 27`), and lesson 15 says the same. The review confirmed that the real gap is 1.97 µs. So phase C is over-corrected by almost three times

Suggested:
> `channel_core.v` assumes the gap is 5.3 µs (`C_LATE = 27`; this number is not in clock ticks, since 27 ticks would be only 0.75 µs), and lesson 15 says the same. The review confirmed that the real gap is 1.97 µs, the 71 ticks above. So phase C is over-corrected by about 2.7 times (5.3 / 1.97). The proposed value is 10. Phase C is used only for the add-to-zero check. The error uses up 4.3 A of that check's 5 A margin, but no false stop is expected ([4. Current sensing](#4-current-sensing), "Errors, and what is open").

Why: the reader has just learned that one tick is 27.8 ns, so "27" and "5.3 µs" look like they disagree. Section 4 also gives the fix and the effect, but section 10 does not.

## 4. "15 % more voltage" has no source (lines 1240-1241)

Original:
> This gives about 15 % more voltage than plain sine-wave PWM.

Suggested:
> This gives about 15 % more voltage than plain sine-wave PWM: 2/√3 = 1.155 times as much line-to-line voltage from the same bus. This is the textbook figure for this kind of centring, and no lesson in this project checks it.

Why: this is a number with no condition or source. If a lesson does check it, cite that lesson instead.

## 5. The battery-current formula does not say what units vd, id, vq and iq are in (lines 1273-1274)

Original:
> The battery current is worked out from the loop's own numbers as √3/2 × (vd·id + vq·iq), so no extra sensor is needed.

Suggested:
> The battery current is worked out from the loop's own numbers, so no extra sensor is needed. With the voltages vd and vq in the Q15 units above (1.0 = bus ÷ √3) and the currents id and iq in amps, battery current = √3/2 × (vd·id + vq·iq). This is the motor's power divided by the bus voltage, and it ignores the losses in the MOSFETs.

Why: the √3/2 only works with the voltage scale given under "The number format". Also say that switching and conduction losses are not counted, which is why it reads slightly low.

## 6. Two measured figures for one setting are not explained (lines 1274-1275)

Original:
> Lesson 15 measured 15.0 A and 14.7 A drawn with 15 A set, and 8.0 A returned with 8 A set.

Suggested:
> In lesson 15, with the draw limit at 15 A, the battery current was 15.0 A in one run and 14.7 A in another; with the return limit at 8 A it was 8.0 A. [Name the two runs and their tolerance.]

Why: the reader cannot tell what the two figures are (two runs? two moments?), or whether 14.7 A passes.

## 7. The 70 A reset value has no reason here (line 1276)

Original:
> Register 32, 70 A after reset.

Suggested:
> Register 32, 70 A after reset. It is 70 A and not more because the ripple on top of 70 A already reaches 77.9 A when braking, just under the 79.7 A hardware trip ([2. The power stage](#2-the-power-stage)). A motor with less than 12.9 µH per winding needs a lower setting.

Why: sections 2 and 11 explain this limit, but section 10 states it with no reason. The motor-inductance warning is a safety point for anyone who changes motors.

## 8. The reading above 70 A is not explained (lines 1277-1279)

Original:
> The code uses a quick estimate of that: the larger plus 3/8 of the smaller. In lesson 15, run 5, with 70 A asked and up to 60 A of field weakening, the current never went above 73.0 A.

Suggested:
> The code uses a quick estimate of that: the larger plus 3/8 of the smaller. The estimate can read up to about 3 % low (when id and iq are equal it gives 1.375 where the true value is 1.414). So the real current can pass the setting slightly. In lesson 15, run 5, with 70 A asked and up to 60 A of field weakening, the current reached 73.0 A at most, about 4 % over.

Why: "never went above 73.0 A" sounds like a pass, but 73.0 A is over the 70 A limit, and the reader is not told why. The 3 % comes from my own hand calculation, not from the lesson. The other 1 % or so is probably ripple or the slew; please confirm from lesson 15.

## 9. The field-weakening figures have no conditions, and "this motor" is not named (lines 1290, 1293-1294)

Original:
> Lesson 15 reached 15,600 rpm, against 13,300 rpm without it, with 30 A allowed.
> ... Lesson 15 measured 12.5 A at 15,600 rpm. With this motor 30 A is safe; much more is not, and nothing in the FPGA stops it

Suggested:
> With 30 A allowed, lesson 15's simulated motor on a [state bus voltage] bus reached 15,600 rpm, against 13,300 rpm without field weakening.
> ... Lesson 15 measured 12.5 A at 15,600 rpm. For lesson 15's motor, 30 A is safe: 15,600 rpm is just under the 15,660 rpm at which its back-EMF reaches 58 V line to line, the most the board can take ([5. Protection](#5-protection), "No brake resistor"). Much more than 30 A is not safe, and nothing in the FPGA stops it.

Why: rpm figures need the bus voltage and the motor. "Safe" only makes sense next to the 58 V / 15,660 rpm limit in section 5. Without it the reader cannot judge a different motor.

## 10. "nFAULT" is not explained (line 1327)

Original:
> the gate driver's nFAULT line high, which means the driver reports no fault;

Suggested:
> the gate driver's nFAULT line high. The "n" means the line is active low: the driver pulls it low to report a fault, so high means no fault;

Why: new term. The glossary does not have it.

## 11. "status bit 10" does not name its register (lines 1331-1332)

Original:
> If one has not, status bit 10 says so (`fpga/dual/README.md`).

Suggested:
> If one has not, bit 10 of status register 8 says so (`fpga/dual/README.md`).

Why: "status register 8" is first named 20 lines later (line 1353). Give the register here so the reader can find the bit.

## 12. The FPGA's 80 A check is a placeholder, and its timing is not given (line 1336)

Original:
> - more than 80 A on any phase for 3 periods in a row;

Suggested:
> - more than 80 A on any phase for 3 periods in a row, which takes 100 to 150 µs. This is a backup to the board's own trip, and its 80 A is still a placeholder in the code ([5. Protection](#5-protection), FMEA H9);

Why: section 5 says this figure is a placeholder, and the list at line 1376 says so only in general terms ("the trip and timeout figures in safety.v"). The reader should know here that it is slow and provisional.

## 13. The hardware-trip voltage contradicts section 5 (lines 1351-1352)

Original:
> It acts at 80 A, or at about 60 V on the bus (60.3 V at rest, `board/dual/circuit.py`)

Suggested:
> It acts at about 80 A (79.7 A) or at about 60 V on the bus. The bus level is 60.6 V on paper, and 58.2 to 63.1 V once every part's tolerance is counted. The lessons' "60.3 V" is the same sum with the 3.3 V rail at exactly 3.3 V ([5. Protection](#5-protection), "The over-voltage trip").

Why: section 5 (line 653) says 60.3 V is the ideal-rail figure, not a value "at rest". "At rest" is unexplained, and it suggests a different trip level when the motor is running.

## 14. What the FPGA does on a hardware trip is stated two ways (lines 1352-1353 and 1367-1368)

Original:
> The FPGA then only stops its loop and latches `tripped` (`channel_core.v` header).
and
> On a hardware trip the FPGA goes to RAMP, not straight to OFF (`board/reviews/fmea-2026-12-10.md`, H13).

Suggested (replace the first):
> The FPGA then latches `tripped` and goes to RAMP, not straight to OFF (FMEA H13; see "What this section does not cover"). The `channel_core.v` header says only that the loop stops.

Why: "only stops its loop" and "goes to RAMP" read as two different behaviours. Also add the hardware trip to the "What goes to RAMP instead" list, so that list is complete.

## 15. "about 35 A held in both motors at once" is ambiguous (line 1372)

Original:
> - about 35 A held in both motors at once;

Suggested:
> - no more than about 35 A in each motor when both run for a long time. The bulk capacitors' ripple-current rating sets this; up to 60 A each is fine for a few seconds ([2. The power stage](#2-the-power-stage), "Why the bus capacitors are there");

Why: it can be read as 35 A shared between the two motors. Section 1 says "about 35 A in each channel with both running", and section 2 gives the reason and the time limit.
