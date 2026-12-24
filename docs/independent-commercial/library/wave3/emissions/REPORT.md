# Noise sent out, static, dust and moisture

**Keep buying open drives. Put each beside its motor, cover its logic plugs, shade every n1, and use the robot only indoors, dry and clean.** No finding calls for a custom drive.

*2026-12-23. Reading and hand sums only; nothing measured on a moteus. Details: [second reviews](SECOND.md), [emission](emission.md), [static](static.md), [environment](environment.md), [review](REVIEW.md), [sources](SOURCES.md).*

**Terms.** *Bleed resistor*: joins the metal frame to battery minus, so charge leaks away. *20 dB* is 10 times. *Health timer*: the stop board part that notices missing drive pulses.

## What it changes in our design

| Change that stands | Finding |
|---|---|
| Limit of use: indoors, dry, clean. After a cold trip, wait overnight. 5–35 °C and 30–70 % humidity are our advice, not limits | 1, 8 |
| Aim no dusty or drive-exhaust air at the brake, but leave it ventilated | 1 |
| Screen drives from dirt without blocking fans. Shade the n1 | 2 |
| Cover the *mated* debug plug and the unused signal plugs | 3 |
| Study **24 kΩ with 10 nF** for the health timer | 4 |
| Keep 10 kΩ as the first guess for the bleed resistor | 5 |
| Leave room for ferrites on signal and supply cables | 5 |
| Short, tied motor wires. Supply plus and minus side by side, twisted where the wire allows. Leave gate settings alone | 6, 7 |
| Leave room for a body capacitor. On the x1, empty place R8 is that room. Fit nothing yet | 9 |
| No 24 V protection diode on CAN. A note: none is planned | 10 |
| If the health wire needs a shield, join it at the stop board | 11 |

**Fallen (one vote of three each):**

| Proposal | Why it fell |
|---|---|
| "Drive ignores reset" as the *first* experiment | VIRTUALJOINT already ran a close case. Card dropped |
| Test 470 Ω against 10 kΩ in a laboratory now | Wait for a static fault of our own. Card dropped |
| Keep *all* fan air off the brake | Moving air is one of mayr's remedies for damp |

## Findings

**1. Oil, grease or water on the lining takes the brake's torque away.**
- *Value:* no torque figure given. After long stops in heat and damp the brake can seize. Near freezing it can freeze shut.
- *Source:* [mayr B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) p. 13. It asks for storage below 50 % relative humidity (p. 22) but prints no number for use. 70 % is our choice.
- *Maker's specification. Confidence:* high. *Affects:* RECOMMENDATION, PACKAGE.

**2. Dirt can make a running moteus fail, and sunlight makes the n1's regulator fail.**
- *Source:* moteus [`mechanical-setup.md`](https://mjbots.github.io/moteus/guides/mechanical-setup/) lines 22–32.
- *Maker's specification. Confidence:* high. *Affects:* PACKAGE line 24, FIRSTJOINT.

**3. A static shock on the x1's debug plug can reset the drive.**
- *Value:* about 1.5 kV or less, negative, from a person if the drive is earthed. About 3.9 kV or less if the robot floats with 100 pF (a guess).
- *Sum:* 2.31 V × 100 nF = 231 nC, divided by 150 pF or 60 pF. It uses 0.99 V, ST's highest guaranteed "low"; the pin may trip earlier.
- *Source:* x1 board file (plug pin 2, C11); ST DS12288 Rev 6 p. 133.
- *Code reading and estimate. Confidence:* medium; chip diodes are ignored and could raise it. *Affects:* STOPBOARD, reset lead.

**4. A damp film could blind the health timer.**
- *Value, today's 200 kΩ and 1 nF:* a leak of about 430 kΩ across the capacitor could stop it ever timing out. A leak across the resistor causes false stops only below about 160 kΩ (310 kΩ at worst).
- *Better parts:* 24 kΩ needs leaks about 8 times stronger. Pulse: 0.98 × 24 kΩ × 10 nF = 0.235 ms; less our 25 %, 0.176 ms. STOPBOARD's floor is 0.17 ms; 20 kΩ gives 0.147 ms.
- *Source:* STOPBOARD lines 279–280; TI SN74LVC1G123 section 5.3 (allows the resistor), figure 5-6 (0.98, by eye).
- *Estimate. Confidence:* low; the sheet does not print the trip level. *Affects:* STOPBOARD line 280.

**5. Small bleed resistors look better, but 470 Ω is not proven better than 10 kΩ for us.**

| Value | Test 20: 7.5 kV, ferrites | Test 20: 20 kV, no sensor ferrite | Test 21: frame alone, 20 kV |
|---|---:|---:|---:|
| 120 and 470 Ω | 0 of 20 | 0 of 20 | 0 of 20 |
| 2 kΩ | 1 of 10 | 1 of 10 | 1 of 10 |
| 20 kΩ | 0 of 10 | 3 of 10 | 1 of 10 |
| 200 kΩ | 0 of 10 | 2 of 10 | 3 of 10 |
| 4.7 MΩ | 0 of 10 | 1 of 10 | 0 of 10 |

- *Source:* [Chin 2018](https://ftc-docs.firstinspires.org/en/latest/_downloads/64f2b78ce9343bbd8b61e6e7710b70c9/analysis-esd-mitigation-echin.pdf) pp. 16–17, failures on 12 V student-robot parts. Its author ranks ferrites first (p. 24).
- *Against the trend:* 4.7 MΩ matched 470 Ω in test 21.
- *Measured. Confidence:* medium for the trend, low for us: nobody tested 10 kΩ or 38 V.
- *Cost:* 3.0 W in 470 Ω if a battery wire touches the frame. *Affects:* `library/wiring/grounds.md` line 33.

**6. Slower edges and shorter motor wires both cut noise.**
- *Edges:* the 35 MHz radiated peak fell from 30 to 5 dBµV/m for 25 times less gate current ([TI SLVA714D](https://www.ti.com/lit/pdf/slva714) p. 12, table 2-2).
- *Wires:* the average reading of one conducted peak fell 18.6 dB on a 40 W drive ([Ljubljana](https://erk.fe.uni-lj.si/2023/papers/zan(razvoj_pogona).pdf) p. 21). Do not rank the two.
- *Measured. Confidence:* high for direction, low for size. *Affects:* PACKAGE, FIRSTJOINT.

**7. A return wire should be twisted with its partner.**
- *Value:* against a chassis return, an untwisted one was 4 to 8 dB **worse** at 50 to 400 MHz. Twisted, it was 4 to 10 dB better.
- *Source:* [NASA](https://ntrs.nasa.gov/api/citations/20090030527/downloads/20090030527.pdf) table I, 50 cm cable.
- *Measured pickup, not emission. Confidence:* high for direction. *Affects:* PACKAGE.

**8. A cold robot gets wet in a warm room.**
- *Value:* at 22 °C and 50 % humidity, anything below 11.1 °C. Warming from 5 to 19 °C takes 1.7 to 5.2 h for an assumed time constant of 1 to 3 h.
- *Source:* our sums; [Franka R02210](https://franka.de/hubfs/Hardware%20Manual%20Franka%20Research%203_Arm%20v2.1_R02210_1.3_EN.pdf) p. 78.
- *Estimate and maker's warning. Confidence:* low for the time. *Affects:* the manual.

**9. A short path from motor body to drive minus is promising but unsettled.**
- *For:* [Vertiq](https://iqmotion.readthedocs.io/en/latest/tutorials/motor_noise_debugging.html) saw CAN noise vanish on a mock-up. It gives no dB figure.
- *Against:* joining the circuit's ground to the chassis at both ends, instead of one, raised pickup by 24 to 40 dB from 0.05 to 1 MHz. From 10 MHz up the difference was about 6 dB at most, in either direction (NASA table III, 50 cm cable).
- *Our idea:* a capacitor, small values first.
- *Measured; our proposal. Confidence:* low. *Affects:* `grounds.md` line 33.

**10. A 24 V CAN diode conducts below our 37.8 V battery.**
- *Value:* 25.5 to 35.5 V. The bare CAN chips survive ±58 and ±70 V. TI's 36 V part can start at 37.8 V, so it leaves no margin.
- *Source:* diodes, [TI ESD2CAN24-Q1](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf) p. 6 and [ESD2CAN36-Q1](https://www.ti.com/lit/ds/symlink/esd2can36-q1.pdf) p. 5, at 10 mA. CAN chips, TI TCAN1057A-Q1 section 5.1 (±58 V) and TCAN1042HGV-Q1 section 7.1 (±70 V, "H" versions only).
- *Maker's specification. Confidence:* high. *Affects:* STOPBOARD parts.

**11. A shield joined at one end barely stops magnetic pickup, but both ends is not always right.**
- *Value at 10 MHz:* one end about 0 dB; both ends 14.9 dB by short wires, 38.3 dB all round (NASA table II).
- *Against:* a [motor cable test](https://par.nsf.gov/servlets/purl/10565299) saw a high-frequency peak with both ends grounded.
- *For us:* STOPBOARD counts *electric* pickup, so join one end, at the stop board.
- *Measured. Confidence:* medium for us. *Affects:* STOPBOARD line 218.

## Contradictions with our pages

| File, line | Problem |
|---|---|
| `topics/PACKAGE.md` 24 | The n1 has no light warning. [Field](../../field/SECOND.md) voted for a cover |
| `library/wiring/grounds.md` 33 | 10 kΩ gives motor noise no useful path. **Not** shown worse for static |
| `topics/STOPBOARD.md` 218 | Does not say how to join a shield |
| `library/brakes/torque.md` 77 | Omits fast temperature changes (mayr p. 13). One vote so far |

## What remains unknown

- Emissions and shock survival of any moteus (no published test found), and the torque of a damp or oily small brake.
- The M8325s winding-to-body capacitance, and how much a walking robot charges.
- Whether a shocked G474 can ignore reset. One STM32F407 user reports it; ST's own test disagrees (DS12288 p. 125).

## Experiment cards

*Proposals only. Each hardware step needs the owner's decision first.*

| Question (finding) | Method | By hand | Changes our minds | Load, priority |
|---|---|---|---|---|
| Does leakage blind the timer? (4) | Breadboard, 200 kΩ with 1 nF, then 24 kΩ with 10 nF; add leaks | Blind near 430 and 52 kΩ | Still times out at a quarter of those | Small hardware, high |
| Motor body capacitance? (9) | LCR meter, motor disconnected | Unknown | Over 10 nF | Unpowered hardware, high |
| Does a body capacitor help? (9) | Circuit model, 0 to 1,000 nF | 0.37 V swing at 100 nF, if 1 nF | More pickup near 1 MHz | Light, medium |

## Corrected after the citation audit

Checked at the source before changing. All seven repairs were right; none was rejected.

1. Finding 1: mayr does print a humidity figure, for storage (p. 22).
2. Finding 9: NASA table III is about circuit ground, not cable shields.
3. Finding 10: the CAN chip ratings now cite the chip sheets.
4. Finding 10 and SOURCES: the ESD2CAN36-Q1 sheet was opened. It is no longer "unverified".
5. Finding 5: ferrite ranking moved to p. 24; test 21 added.
6. SOURCES: TCAN1057A-Q1 sections and Kendrion Servo Slim pages.
7. Audit notes used in findings 3, 6 and 9, and for the Franka and UR5e rows.

**Not reopened for this repair:** the Vertiq and Ljubljana pages (audit notes taken as written) and timer figure 5-6 (read by eye in the second reviews).

**From the second reviews:** 24 kΩ replaces 20 kΩ; three proposals marked fallen; the wording of every change follows [SECOND](SECOND.md).

**Confidential sources:** every file here was searched. None carries a figure or link from one, so nothing had to be deleted.

**Withdrawn earlier, still withdrawn:** 10 kΩ lies in a "worse range"; 470 Ω solves motor noise; ODrive's failed grounding argues against a bond to drive minus (that user tried earth); the moteus documents say nothing on dirt; no brake switching rate exists (`signals.csv` line 6 says 200 Hz; the edge time is missing); STOPBOARD 155, 167 and 413 are contradictions (they are stated gaps or already covered).
