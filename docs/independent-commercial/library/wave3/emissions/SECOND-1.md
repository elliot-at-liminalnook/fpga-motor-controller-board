# Emissions, second look 1: do the sources say it?

**No change was struck out. Five need a correction. Two of those matter: the brake maker does print a humidity number, and the proposed 20 kΩ with 10 nF does not give the timer's present 0.23 ms.**

*2026-12-23. Reading and hand sums only. I opened the sources myself. "Reader" means a page reader that returns a summary. I did not read the other second looks. I read the review page only by text search, after the sources, for overlap.*

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Limit of use: indoors, dry, clean. Keep fan air and dirt off the brake | **Uphold with correction** | mayr B.8981.EN pp. 13 and 19 say it. But p. 22 prints **under 50 % humidity and 20 to 40 °C for storage**. The report says no humidity limit is printed |
| 2 | Shield drives from dirt. Shade the n1 | **Uphold** | moteus `mechanical-setup.md` lines 24 and 30. Line 32 clears the c1, r4, r5 and x1 of the light problem |
| 3 | Cover the debug plug and unused signal plugs | **Uphold** | x1 board file: plug pin 2, C11 (0.1 µF) and the processor's reset pin are the only pads on that net |
| 4 | Study 20 kΩ with about 10 nF for the health timer | **Uphold with correction** | Allowed by TI. But the pulse becomes about 0.20 to 0.22 ms, not 0.23. Start the study at 22 to 24 kΩ |
| 5 | Keep 10 kΩ for now; test 470 Ω against it | **Uphold with correction** | Chin's table is copied correctly. The report leaves out NASA table V, which favours 1 kΩ over 100 Ω for signal noise |
| 6 | Short, tied motor wires. Leave gate settings alone | **Uphold** | TI table 2-2 and the Ljubljana text both hold these values |
| 7 | Twist the supply pairs | **Uphold** | NASA table I. The gain from twisting starts near 10 MHz |
| 8 | Wait overnight after a cold trip | **Uphold** | Franka p. 78 gives the warning, but no time. The sums repeat |
| 9 | Leave room for a capacitor from motor body to drive minus | **Uphold with correction** | Room only. The one success used a direct connection, not a capacitor |
| 5, 9 | Leave room for clip-on ferrites | **Uphold** | Chin tests 17 and 18, p. 15. All wires of the cable must pass through |
| 10 | No 24 V protection diode on CAN | **Uphold, and stronger** | TI p. 6: once triggered, the part holds at about 30 V, which is below our battery |
| 11 | State how a shield is joined (STOPBOARD 218) | **Uphold with correction** | NASA table II holds the values. The opposing test had no motor, only an inductor |
| Card | Simulate a drive that ignores reset, first | **Uphold** | One user report on another chip (reader). Enough for a light simulation, not for new parts |

## Details

### 1. The brake maker does give a humidity number
- **Loss of torque:** p. 13 says torque is lost if oil, grease, water or similar reaches the friction surfaces. Upheld.
- **Buildings:** p. 19 asks for clean, enclosed places. Tropical humidity with long downtimes, and sea air, need special measures.
- **Missed:** section 8.1.1, p. 22, limits *storage* to under 50 % relative humidity, 20 to 40 °C, without large swings. The rooms must also be dry and free of dust and vibration.
- **Meaning:** this is not a running limit, so 30 to 70 % in use may stay as our choice. The report should drop "it prints no humidity limit". Store spare brakes, and preferably an idle robot, under 50 %.
- *Maker's specification. Confidence:* high.

### 3. The debug plug sum holds
- C11 is 0.1 µF from reset to ground. No series resistor sits on the net.
- ST DS12288 Rev 6 p. 133: a low is 0.3 × supply. So the fall is 0.7 × 3.3 V = 2.31 V, and 231 nC ÷ 150 pF = 1.54 kV.
- With 100 pF in series, 150 × 100 ÷ 250 = 60 pF, which gives 3.85 kV. Both match.
- The board names this supply "+3V". I did not confirm 3.3 V. At 3.0 V the result is 1.4 kV, so the conclusion stands.
- *Code reading and estimate. Confidence:* high for the wiring, medium for the voltage.

### 4. The new timer values shift the pulse
- **Rule:** pulse = K × R × C. TI's K depends on the capacitor (SCES586E figure 8-5, p. 15, by eye at 3.3 V).

| Parts | K | Pulse |
|---|---:|---:|
| 200 kΩ, 1 nF (now) | about 1.11 | 0.22 ms |
| 20 kΩ, 10 nF, by the curve | about 0.98 | 0.196 ms |
| 20 kΩ, 10 nF, by the table on p. 7 | 1.0 to 1.1 | 0.20 to 0.22 ms |
| 22 kΩ, 10 nF, by the table | 1.0 to 1.1 | 0.22 to 0.24 ms |

- The table's row is measured at 10 kΩ and 10 nF. Using it at 20 kΩ is our step.
- **Margin:** 0.196 ms less our 25 % is 0.147 ms. That still clears the 0.103 ms healthy gap, but with less room than now.
- **For the change:** TI prints a maximum K of 1.1 near these values. For 1 nF we have only a typical curve. The 1.0 is unclear: the 1.8 V column shows it as typical, the 3.3 V column as a minimum.
- **To check:** the shortest time between two restarts grows from about 0.14 to about 1 µs (figure 5-7, p. 9). Compare that with the narrowest health pulse.
- **STOPBOARD line 280** uses K = 1.15. I read about 1.11 at 3.3 V. That lies well inside its 25 %.
- **Leak sums repeat:** 162 kΩ, 310 kΩ and 430 kΩ. The 430 kΩ still rests on an assumed trip level, which TI does not print.
- *Maker's specification for K, estimate for the rest. Confidence:* medium.

### 5. The bleed resistor
- Test 20, pp. 16–17, matches every row. The 20 kV rows had no ferrite on the sensor wire, but did have one on the servo wires.
- The author does list ferrites first and 470 Ω as a starting value (p. 24). He sets a minimum near 100 Ω and no maximum.
- **Left out:** NASA table V compares resistors at one end of a cable with a direct joint at both ends. At 1 MHz pickup fell 17.8 dB with 100 Ω and 24.5 dB with 1 kΩ. The paper says that above about 1 kΩ the result nears a single ground point. At 10 MHz and above the benefit is mostly gone.
- **Meaning:** static hints at a low value, and signal noise hints at a high one. So 10 kΩ should not change before a test. The report's conclusion stands.
- *Measured, on other hardware. Confidence:* medium.

### 6. Edges and wires
- TI SLVA714D p. 12: 30 dBµV/m at 250/500 mA and 5 at 10/20 mA, at 35 MHz.
- The fall is not smooth. Settings 50/100 and 20/40 both gave 12. Do not scale it to the x1.
- Ljubljana p. 21: 18.568 dB from shorter stator wires alone. It is one *average* reading on a 40 W drive at 13 kHz. The paper prints "57,570 GHz", outside its own test band, so the frequency is a misprint.

### 7. Twisting
- NASA table I, untwisted: +6.8, +4.0, +8.3 and +5.2 dB at 50, 100, 200 and 400 MHz. Twisted: −3.8, −4.5, −5.5 and −10.4 dB. The report is right.
- Up to 5 MHz the second wire does nearly all the work (13 to 28 dB). Twisting adds at most 0.4 dB there.

### 8. The wait
- From 5 °C to 19 °C in a 22 °C room: ln(17 ÷ 3) = 1.73 time constants. For 1 to 3 h that is 1.7 to 5.2 h.
- "Overnight" is our cautious choice. No source gives it.

### 9. The body capacitor
- Vertiq (reader) joined each motor body to power ground close to the power input. The noise then disappeared from its plots. The same page warns about ground loops.
- That supports a short *direct* connection. No source I opened tests a capacitor here.
- NASA table III ties a signal circuit to the chassis at both ends. It is a warning about loops, not a test of a motor body.
- The x1's empty place R8 is real and marked "do not fit" in the board file.

### 10. The 24 V diode
- ESD2CAN24-Q1 p. 6: 24 V working limit, conduction from 25.5 to 35.5 V at 10 mA.
- **Stronger than the report:** the sheet says the part snaps back after it triggers, and holds at typically 30 V. If a CAN wire touches our 24.8 to 37.8 V battery, the battery can keep it conducting. That it then burns out is our inference.
- CAN chips: ±58 V for the x1's TCAN1057A-Q1, and ±70 V for the stop board's TCAN1042HGV-Q1. Both are in TI's absolute maximum tables.
- The x1's CAN drawing shows no protection diode, so the drive adds no such weakness.

### 11. Shields
- NASA table II at 10 MHz: +0.3 and −0.1 dB with one end joined, −14.9 dB with both by short wires, −38.3 dB all the way round.
- Short wires are not always safe: at 400 MHz they were 7 dB worse than no joint.
- The opposing paper drove an **inductor in place of the motor**. Its authors suspect a loop through a long copper plane, and name 1.1 MHz as the affected channel. It is a caution, not a rule.

### Card: a drive that ignores reset
- The user reports that an STM32F407 needed its power removed, and that a low reset pin did not help. Nobody in the thread proved the cause.
- ST DS12288 p. 125 says a reset restores the G474 after its own test. So this is a fault to simulate, not an expected one.
- STOPBOARD line 169 supports the expected 13 ms for the supply cut, from our simulation.

## Not checked

- The brake's behaviour when damp: no source gives a torque figure.
- The Vertiq and ST forum pages in full text.
- The narrowest health pulse of a moteus.
- Sources used only on the detail pages, such as the flux and coating papers.
