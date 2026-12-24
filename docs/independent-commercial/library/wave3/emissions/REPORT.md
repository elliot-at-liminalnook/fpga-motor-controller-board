# Noise sent out, static, dust and moisture

**Keep buying open drives. Put each beside its motor, cover its logic plugs, shade every n1, and use the robot only indoors, dry and clean.** No finding calls for a custom drive.

*2026-12-23. Reading and hand sums only. No measured figure comes from a moteus. Details: [emission](emission.md), [static](static.md), [environment](environment.md), [review](REVIEW.md), [sources](SOURCES.md).*

**Terms.** *Bleed resistor*: joins the metal frame to battery minus, so charge leaks away. *Bond*: a deliberate connection to metal. *dB*: a ratio; 20 dB is 10 times. *Health timer*: the stop board part that notices missing drive pulses.

## What it changes in our design

| Change | Finding | Cost |
|---|---|---|
| State a limit of use: indoors, dry, clean, 5–35 °C, 30–70 % humidity; overnight wait after a cold trip | 1, 8 | Text |
| Shield drives from dirt. Shade the n1, not its fan. Keep fan air off the brake | 1, 2 | Housing walls |
| Cover the debug plug and unused signal plugs | 3 | Almost none |
| Study 20 kΩ with about 10 nF for the health timer | 4 | Two parts |
| Short, tied motor wires; twisted supply pairs. Leave drive gate settings alone | 6, 7 | None |
| Leave room for clip-on ferrites and a capacitor from motor body to drive minus | 5, 9 | Small |
| Add no 24 V protection diode to the CAN wires | 10 | None |

## Findings

**1. Oil, grease or water on the lining takes the brake's torque away.**
- *Value:* no figure given. Damp can also seize or freeze the brake shut.
- *Source:* [mayr B.8981.EN](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) p. 13. It prints no humidity limit; 70 % is our choice.
- *Maker's specification. Confidence:* high. *Affects:* RECOMMENDATION, PACKAGE.

**2. Dirt can make a running moteus fail, and sunlight makes the n1's regulator fail.**
- *Source:* moteus [`mechanical-setup.md`](https://mjbots.github.io/moteus/guides/mechanical-setup/) lines 22–32.
- *Maker's specification. Confidence:* high. *Affects:* PACKAGE line 24, FIRSTJOINT.

**3. A static shock on the x1's debug plug can reset the drive.**
- *Value:* about 1.5 kV from a person if the drive is earthed; about 3.9 kV if the robot floats with 100 pF (a guess).
- *Sum:* 2.31 V × 100 nF = 231 nC, divided by 150 pF or 60 pF.
- *Source:* x1 board file (plug pin 2, C11); ST DS12288 Rev 6 p. 133.
- *Code reading and estimate. Confidence:* medium; chip diodes ignored. *Affects:* STOPBOARD, reset lead.

**4. A damp film could blind the health timer.**
- *Value:* about 430 kΩ across its 1 nF capacitor could stop it ever timing out. A leak across the 200 kΩ causes false stops only below about 160 kΩ (310 kΩ at worst).
- *Sum:* healthy gaps last 0.103 ms; 200 × 0.103 ÷ 0.23 = 90 kΩ, reached with a 162 kΩ leak.
- *Source:* STOPBOARD lines 279–280; TI SN74LVC1G123 section 5.3.
- *Estimate. Confidence:* low; the trip level is assumed. *Affects:* STOPBOARD line 280.

**5. Small bleed resistors look better, but 470 Ω is not proven better than 10 kΩ for us.**

| Value | Failures, 7.5 kV, ferrites | Failures, 20 kV, no sensor ferrite |
|---|---:|---:|
| 120 and 470 Ω | 0 of 20 | 0 of 20 |
| 2 kΩ | 1 of 10 | 1 of 10 |
| 20 kΩ | 0 of 10 | 3 of 10 |
| 200 kΩ and 4.7 MΩ | 0 of 20 | 3 of 20 |

- *Source:* [Chin 2018](https://ftc-docs.firstinspires.org/en/latest/_downloads/64f2b78ce9343bbd8b61e6e7710b70c9/analysis-esd-mitigation-echin.pdf), test 20, pp. 16–17, 12 V student robot. Its author ranks ferrites first.
- *Measured. Confidence:* medium for the trend, low for us: nobody tested 10 kΩ or 38 V.
- *Cost:* 3.0 W in 470 Ω if a battery wire touches the frame. *Affects:* `library/wiring/grounds.md` line 33.

**6. Slower edges and shorter motor wires both cut noise.**
- *Edges:* the 35 MHz radiated peak fell from 30 to 5 dBµV/m for 25 times less gate current ([TI SLVA714D](https://www.ti.com/lit/pdf/slva714) table 2-2).
- *Wires:* one conducted peak fell 18.6 dB on a 40 W drive ([Ljubljana](https://erk.fe.uni-lj.si/2023/papers/zan(razvoj_pogona).pdf) p. 21). Do not rank them.
- *Measured. Confidence:* high for direction, low for size. *Affects:* PACKAGE, FIRSTJOINT.

**7. A return wire must be twisted with its partner.**
- *Value:* against a chassis return, an untwisted one was 4 to 8 dB **worse** at 50 to 400 MHz. Twisted, it was 4 to 10 dB better.
- *Source:* [NASA](https://ntrs.nasa.gov/api/citations/20090030527/downloads/20090030527.pdf) table I, 50 cm cable.
- *Measured pickup, not emission. Confidence:* high for direction. *Affects:* PACKAGE.

**8. A cold robot gets wet in a warm room.**
- *Value:* at 22 °C and 50 % humidity, anything below 11.1 °C. Warming from 5 to 19 °C takes 1.7 to 5.2 h for an assumed time constant of 1 to 3 h.
- *Source:* our sums; [Franka R02210](https://franka.de/hubfs/Hardware%20Manual%20Franka%20Research%203_Arm%20v2.1_R02210_1.3_EN.pdf) p. 78.
- *Estimate and maker's warning. Confidence:* low for the time. *Affects:* the manual.

**9. A short path from motor body to drive minus is promising but unsettled.**
- *For:* [Vertiq](https://iqmotion.readthedocs.io/en/latest/tutorials/motor_noise_debugging.html) saw CAN noise vanish.
- *Against:* joining both cable ends to the chassis raised pickup by 24 to 40 dB up to 1 MHz (NASA table III).
- *Our idea:* a capacitor, small values first. At 1 MHz 100 nF is only 1.6 Ω.
- *Measured; our proposal. Confidence:* low. *Affects:* `grounds.md` line 33.

**10. A 24 V CAN diode conducts below our 37.8 V battery.**
- *Value:* 25.5 to 35.5 V. The bare CAN chips survive ±58 and ±70 V.
- *Source:* [TI ESD2CAN24-Q1](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf) p. 6.
- *Maker's specification. Confidence:* high. *Affects:* STOPBOARD parts.

**11. A shield joined at one end barely stops magnetic pickup, but both ends is not always right.**
- *Value at 10 MHz:* one end about 0 dB; both ends 14.9 dB by short wires, 38.3 dB all round (NASA table II).
- *Against:* a [motor cable test](https://par.nsf.gov/servlets/purl/10565299) saw a high-frequency peak with both ends grounded.
- *Measured. Confidence:* medium for us. *Affects:* STOPBOARD line 218.

## Contradictions with our pages

| File, line | Problem |
|---|---|
| `topics/PACKAGE.md` 24 | Lists the n1 without the light warning. [Field](../../field/SECOND.md) voted for a cover |
| `library/wiring/grounds.md` 33 | 10 kΩ gives motor noise no useful path. **Not** shown worse for static |
| `topics/STOPBOARD.md` 218 | Does not say how to join a shield |
| `library/brakes/torque.md` 77 | Omits fast temperature changes (mayr p. 13) |

## What remains unknown

- Emissions and shock survival of any moteus: no published test found.
- The M8325s winding-to-body capacitance, and how much a walking robot charges.
- Torque of a damp or oily small brake. Card in [environment](environment.md).
- Whether a shocked G474 can ignore reset. One user reports it for an STM32F407; ST's own test disagrees (DS12288 p. 125).

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question (finding) | Method | By hand | Changes our minds | Load, priority |
|---|---|---|---|---|
| Does the stop survive a drive that ignores reset? (3) | Add the fault to the virtual joint | Supply cut near 13 ms | Cut not ordered, or after the brake | Light, **first** |
| Does leakage blind the timer? (4) | Breadboard, 1 MΩ to 100 kΩ | Blind near 430 kΩ | Times out at 100 kΩ | Small hardware, high |
| Motor body capacitance? (9) | LCR meter, motor disconnected | Unknown | Over 10 nF | Unpowered hardware, high |
| Does a body capacitor help? (9) | Circuit model, 0 to 1,000 nF | 0.37 V swing at 100 nF, if 1 nF | More pickup near 1 MHz | Light, medium |
| 470 Ω or 10 kΩ, with and without it? (5) | Test laboratory, 30 shocks each | Fewer upsets at 470 Ω | Equal counts | Hardware, medium |

## What changed after review

**Fixed:** the "18 to 25 dB each" headline; "strongest single control"; shields always joined at both ends; the missing 7.5 kV rows; the reset voltage; the waiting time; brake plug heat (5.2 W, not 6.3); "coating lifts no limit"; INTORQ's damp warning; the TCAN1057A test standard. Our own fix: a 570 kΩ leak does not cause a false stop.

**Withdrawn (6):**
1. 10 kΩ is in a "worse range" for static.
2. 470 Ω answers the wiring review's noise question.
3. ODrive's failed grounding argues against a bond to drive minus. That user tried earth.
4. The moteus documents say nothing on dirt.
5. No brake switching rate exists. `signals.csv` line 6 says 200 Hz; the edge time is missing.
6. STOPBOARD 155, 167 and 413 are contradictions. They are stated gaps or already covered.

**Objections rejected (2):**
- *"One halving of gate current gave 0 dB."* Those rows are 2.5 times apart. "6 dB" stays as theory only.
- *"7.5 kV is twice what a robot reaches."* The author says teams had reported more charge (p. 26).
