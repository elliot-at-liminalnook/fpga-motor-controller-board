# Static shocks: which parts of a home-built robot need protection

**Cover the logic plugs first. Then join the frame to battery minus through one resistor, and only then add protection diodes to our own board.** The drive's CAN plugs are already hardened against a shock from a person. Its debug plug, its spare signal plugs and the angle chips are not.

Written 2026-12-23. Reading and hand sums only. We built and measured nothing.

> **Read the [report](REPORT.md) first.** It holds the corrected wording after three second reviews and a citation audit. This page is the first draft behind it. Changed since: keep 10 kΩ as the first guess, not 470 Ω; the 470 Ω laboratory test and "drive ignores reset" as the first experiment fell; the reset shock is about 1.5 kV or less, negative, on an earthed drive.

## Terms

- **ESD (electrostatic discharge):** a static spark.
- **Handling rating (HBM):** the shock an unpowered chip survives in a factory test that imitates a finger.
- **System rating (IEC 61000-4-2):** a harder test for finished equipment. Contact levels are 2, 4, 6 and 8 kV. Air-spark levels are 2, 4, 8 and 15 kV (ST AN5612, table 4).
- **Protection diode (TVS):** a part from a signal to ground that conducts only when the voltage gets too high.
- **Latch-up:** a chip fault in which a stray current path stays on until the supply is removed.
- **Bleed resistor:** a resistor from the metal frame to battery minus. It lets charge leak away slowly.

## The answer

1. **A sensor plug near a charged frame is the best-documented way to kill robot electronics.** One test series killed several sensor ports this way, one of them at about 10 kV (finding 1).
2. **A bleed resistor of 120 or 470 Ω had no failures in 40 shocks at 20 kV.** Values from 2 to 200 kΩ failed 11 times in 60 (finding 2). Our wiring page suggests 10 kΩ, inside the worse range.
3. **At our battery voltage, 470 Ω needs a power resistor.** A battery wire touching the frame would put 3.0 W into it. The tested robots ran at 12 V.
4. **A chip can survive a shock and still stop working until power is removed.** One user reports an STM32 that neither its watchdog nor its reset pin could recover (finding 5). Keep the supply cut as the last step of a stop.
5. **A common 24 V CAN protection diode is wrong on our bus.** It conducts below our 37.8 V battery, so it spoils the tolerance of the CAN chips, ±58 and ±70 V (finding 8).
6. **We found no static measurements for a legged robot, and no confirmed static death of a moteus.**

## What it would change in our design

| Change | Why | Status |
|---|---|---|
| Cover the debug plug and unused signal plugs. Keep bare sensor metal over 10 mm from the frame, or insulate it | Findings 1, 3, 4 | Recommend now. Costs almost nothing |
| Use one bleed resistor for the whole robot. Test 470 Ω, rated 10 W or more, against 10 kΩ | Finding 2 | Proposal, needs card 2 |
| Leave the drive's empty frame resistor position (R8) empty on every x1 | 24 of them in parallel make 20 Ω, not 470 Ω | Recommend now |
| Stop board: a low-voltage diode at the plug for the reset, health and angle wires, before the series resistor | Findings 6, 7 | For the first drawing |
| Stop wire: check at every start that a diode has not failed short | A short to ground means "run" | The planned start test already covers it |
| CAN: rely on the chip's own rating. Add no 24 V diode | Finding 8 | Recommend now |
| Choose a stop button with a plastic case | Finding 9 | Recommend now |
| Add "drive ignores reset" to the list of simulated faults | Finding 5 | Card 1 |

## Findings

**1. Moving a sensor plug near a charged frame killed controller ports.**
- Value: at about 10 kV on the frame, with electronics not joined to it, one I2C sensor port died. With a 4.7 MΩ bleed resistor, 10 to 16 kV did no visible harm. A fast 20 kV discharge later killed all sensor ports even with that resistor.
- Conditions: small 12 V wheeled student robot, charged by a Van de Graaff generator. The frame voltages are approximate, as the author says.
- Source: [Chin, FIRST Tech Challenge, 2018](https://ftc-docs.firstinspires.org/en/latest/_downloads/64f2b78ce9343bbd8b61e6e7710b70c9/analysis-esd-mitigation-echin.pdf), tests 12, 13, 15 and 16, pp. 13–14.
- Type: measured. Confidence: high that it happens, low for the exact voltage on our parts.
- Affects: topics/STOPBOARD.md (angle signal, health wire).

**2. Low bleed resistor values did better than high ones.**

| Resistor | Failures, sensor plug near frame, 20 kV | Failures, frame discharged alone, 20 kV |
|---|---:|---:|
| 120 Ω | 0 of 10 | 0 of 10 |
| 470 Ω | 0 of 10 | 0 of 10 |
| 2 kΩ | 1 of 10 | 1 of 10 |
| 20 kΩ | 3 of 10 | 1 of 10 |
| 200 kΩ | 2 of 10 | 3 of 10 |
| 4.7 MΩ | 1 of 10 | 0 of 10 |

- Source: same paper, tests 20 and 21, pp. 16–17. The author picked 470 Ω. [REV Robotics](https://docs.revrobotics.com/duo-control/troubleshooting-the-control-system/troubleshooting-the-control-system#esd-mitigation-techniques) describes a grounding strap with that value.
- Type: measured. Confidence: medium. Ten passes in ten still allow a true failure rate of 26% (0.05^(1/10) = 0.74, at 95% confidence).
- Our check: 0 of 40 against 11 of 60 would arise by chance about 1 time in 400, by hand. We grouped the rows after seeing them, so treat that as a hint.
- **Against:** 4.7 MΩ failed once in 20, so the trend is not smooth. In test 18, 120 Ω did better than 4.7 MΩ (1 fault in 10 against 6 in 10, at 7.5 kV without ferrites).
- Heat at 37.8 V if a battery wire touches the frame:

| Value | Current | Heat |
|---|---:|---:|
| 470 Ω | 80 mA | 3.0 W |
| 2 kΩ | 19 mA | 0.71 W |
| 10 kΩ | 3.8 mA | 0.14 W |

- At the simulated 52.9 V peak with a dead clamp, 470 Ω would take 6.0 W for a moment.
- Affects: library/wiring/grounds.md.

**3. A robot charges itself, but less than those tests used.**
- Value: driving gave 0.5 to 2 kV on a six-wheel robot and up to 3 kV on one with sideways-rolling wheels, at about 40–50% humidity. At about 35% humidity, turning on one untreated tile gave 3.5 kV.
- Source: Chin, tests 3, 9 and 22, pp. 8, 11, 17 and 24. The author warns that drier rooms would be worse.
- Type: measured. Confidence: medium. Wheels on foam tiles are not feet on a floor.
- **This is evidence against heavy protection:** the port deaths needed artificial charging or a person's finger.
- People can carry more. The [ESD Association](https://www.esda.org/esd-overview/esd-fundamentals/part-1-an-introduction-to-esd/) lists 35 kV for walking on carpet at 10–25% humidity and 1.5 kV at 65–90%. It offers the table only as a rough guide.
- Affects: topics/STOPBOARD.md.

**4. Most logic chips here have only a handling rating.**

| Part | Where a finger or spark can reach it | Handling rating | System rating | Source |
|---|---|---:|---:|---|
| STM32G474 (drive and stop board) | Debug and signal plugs | 2 kV | None given as survival | ST DS12288 Rev 6 p. 126 |
| MA600 angle chip | Open sensor boards | 2 kV | None found | MPS MA600 Rev 1.0 p. 5 |
| AS5047P angle chip | Same | 2 kV | None found | ams data sheet, ESD row |
| AksIM-2 encoder | Plug only. The maker says not to touch other parts | 2 kV, RS-422 pins | None found | RLS data sheet p. 22 |
| BQ76952 battery monitor | Cell plugs | 1 kV | None found | TI section 7.2 |
| SN65HVD35 (x1 RS-422 plug) | RS-422 plug | 16 kV | None found | TI p. 7 |
| TCAN1057A-Q1 (x1 CAN) | CAN plugs | 10 kV, bus pins | 8 kV contact, 15 kV air, powered | TI section 5.3, p. 5 |
| TCAN1042HGV-Q1 (stop board CAN) | CAN plug | 16 kV, bus pins | 8 kV contact powered, 15 kV unpowered | TI p. 6 |

- Type: maker's specification. Confidence: high.
- Meaning: a handling rating is not a system rating. TI says there is no correlation between the two in real cases ([SLAA932](https://ti.com/lit/pdf/slaa932), p. 10).
- Affects: topics/STOPBOARD.md, parts table.

**5. A shock can freeze a processor so that only removing power helps.**
- Value: an STM32F407 board froze under shocks somewhere above 1.8 kV. Its watchdog did not act, and pulling reset low did not recover it. Its main contactor stayed closed.
- Source: [ST forum thread, April 2024](https://community.st.com/stm32-mcus-products-25/esd-and-mcu-freezing-131404). A second thread reports the [same symptom on an STM32L562](https://community.st.com/stm32-mcus-products-25/stm32l5-lockup-pulling-nrst-to-gnd-does-not-reset-18023), but nobody showed that static caused it.
- Supporting case: TI traced a suspected latch-up after a system shock. The fault cleared when power was cycled (SLAA932, section 4.2, p. 12).
- Type: user reports, and a maker's case study. Confidence: medium that it can happen, low that it would happen on a moteus.
- ST rates the G474 "3B" for disturbance: a fault appears, then clears by itself (DS12288 p. 125; [AN1709 Rev 5](https://www.st.com/resource/en/application_note/an1709-emc-design-guide-for-stm8-stm32-and-legacy-mcus-stmicroelectronics.pdf) p. 7). ST's own test voltage for level 3 is at most 1.5 kV.
- What helped the F407 user: a defined state on every unused pin, and ferrites near the plugs.
- Meaning: our reset lead may not stop a drive in this state. Rule 4 of the stop board then cuts the branch, which is the right answer. The stop board's own processor could freeze too. Its separate timer chips cover that on paper.
- Affects: topics/STOPBOARD.md, stop rules 4 and 5.

**6. A shock on the debug plug can reset a drive by itself.**
- Value: about 1.5 kV of the wrong polarity, by hand.
- How: the x1 drawing takes plug pin 2 straight to the processor's reset pin, with 0.1 µF to ground and no series resistor. Reset needs a fall from 3.3 V to 0.99 V. That takes 2.31 V × 100 nF = 231 nC. A person modelled as 150 pF holds that at 231 nC ÷ 150 pF = 1.5 kV.
- The dip would last milliseconds, because only 25–55 kΩ refills the capacitor. The chip accepts any pulse over 350 ns (DS12288 p. 133).
- Result: the motor lets go and the drive forgets its turn count. The joint is free until the brake grips, 24–32 ms in our simulation.
- Source: code reading of `vendor/moteus/hw/x1/stm32g4.kicad_sch` and `moteus_x1.kicad_pcb` (SWD1, C11, U4 pin 7).
- Type: estimate. Confidence: medium. It ignores wire inductance and the chip's own diodes.
- A positive 8 kV shock would add 1.2 µC ÷ 100 nF = 12 V, well past the chip's limits (DS12288 table 14).
- Affects: topics/STOPBOARD.md, reset lead.

**7. A 100 Ω resistor alone does not make a plug safe. A diode in front of it does most of the work.**
- Value: an 8 kV contact shock peaks near 30 A ([TI SLVA680](https://ti.com/lit/pdf/slva680), p. 4). The drive's signal plugs have 100 Ω in series and no protection diode in the drawing.
- Example part: [TI TPD4E1U06](https://www.ti.com/lit/ds/symlink/tpd4e1u06.pdf), four lines, 15 kV contact, 0.8 pF, 5.5 V working limit (pp. 1, 4, 5).
- Hand sum at 16 A: breakdown of 6.5 to 8.5 V plus 16 A × 1.0 Ω gives 22.5 to 24.5 V. With the chip pin near 4 V, 100 Ω then passes about 0.2 A.
- Layout: place the diode at the plug, with the shortest possible path to ground. TI's example gives 10 V extra for 0.25 nH of stray inductance (SLVA680 p. 4).
- ST advises protecting only the entry points, and says a series resistor must be tested as protection ([AN5612](https://www.st.com/resource/en/application_note/an5612-esd-protection-of-stm32-mcus-and-mpus-stmicroelectronics.pdf), pp. 5 and 9). It shows protection on push buttons and debug plugs (pp. 13 and 25).
- Type: maker's specification, plus our estimate. Confidence: medium.
- **Diodes usually fail short** (AN5612 p. 10). On our reset, health and angle wires a short is noticed at once. On the stop wire a short means "run", and only the next start test finds it.
- Affects: topics/STOPBOARD.md, wire table.

**8. The usual 24 V CAN diode does not suit a 37.8 V robot.**
- Value: the ESD2CAN24-Q1 family starts to conduct between 25.5 and 35.5 V.
- Source: [TI ESD2CAN24-Q1](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf), p. 6. The stop board's CAN chip survives ±70 V and the x1's survives ±58 V, by their TI sheets, p. 1.
- Meaning: if a CAN wire touches battery plus, the diode conducts and probably fails, while the bare CAN chip should survive.
- Type: maker's specification. The failure is our inference. Confidence: high for the voltages, medium for the result.
- If a finished board fails a shock test, look for a diode with a working voltage above the highest branch voltage.
- Affects: topics/STOPBOARD.md, parts table.

**9. A plastic stop button stands off three times the voltage of an aluminium one.**
- Value: at least 15 kV for the plastic case, at least 5 kV for aluminium, by IEC 61000-4-2 in a plastic panel.
- Source: [EAO series 84 emergency stop](https://media.distrelec.com/Web/Downloads/_t/ds/84_Series_eng_tds.pdf), p. 4.
- Type: maker's specification. Confidence: high for this series only. The Schneider ZBE102 and Schlegel sheets we hold give no such figure in a text search.
- Affects: topics/STOPBOARD.md, emergency loop.

**10. Ferrites help only if they go round every wire of the cable.**
- Value: with a 4.7 MΩ bleed resistor at 7.5 kV, no fault in 7 of 10 with a ferrite on all four wires, 3 of 10 with it on the signal wires alone, and 4 of 10 with none.
- Source: Chin, test 18, p. 15. Type: measured. Confidence: low to medium, because ten tries each cannot separate these. With 120 Ω, the ferrite made no difference at 7.5 kV.
- Affects: library/wiring/SECOND.md.

**11. Separation can matter more than parts.**
- Value: a meter reset when a floating metal strip was struck. Extra capacitance, a supply diode and glue did not cure it. Moving the board 20 mm away did.
- Source: TI SLAA932, section 3, p. 9. Type: measured by a chip maker. Confidence: high for that product.
- User reports agree. Owners of a 3D printer saw resets from static, and one cured them by [joining its coated panels to each other and to supply ground](https://community.prusa3d.com/forum/assembly-and-troubleshooting/static-electricity-causes-printer-reset/).
- Meaning: paint and anodising can leave robot parts floating. Join metal parts to each other before choosing the bleed resistor.
- Affects: library/wiring/grounds.md.

**12. Two legged-robot patents discharge the robot through its feet.**
- Value: the older one says an insulated foot force sensor traps charge in the foot, and that a spark from there can upset the sensor's circuit. It assumes 4 kV and a 1 MΩ floor, so about 4 mA. Its cures are metal inserts or carbon-filled rubber in the sole.
- The newer one describes a path from the body, down the leg, to a foot made of a static-dissipating elastomer. It calls a trailing ground wire impractical.
- Sources: [EP 1637050](https://data.epo.org/publication-server/rest/v1.2/patents/EP1637050NWA1/document.html), paragraphs 3, 4, 34, 37 and 43 to 46; [US 12,263,900 B1](https://patents.google.com/patent/US12263900), background and description.
- Type: vendor claim. The 4 kV is an assumption in the patent, not a measurement. Confidence: medium.
- Meaning: rubber feet may isolate our robot, and a foot sensor on an insulating mount is a likely victim. A dissipative sole is worth testing.
- Affects: no page yet.

## Handling rules

From the ESD Association's [control basics](https://www.esda.org/esd-overview/esd-fundamentals/part-3-basic-esd-control-procedures-and-materials/), except where marked as ours.

1. Wear a wrist strap when handling bare boards. The usual strap contains 1 MΩ. Do not wear one near circuits of 250 V or more.
2. Join the mat, the strap and the bench to one ground point.
3. Grounding does not discharge plastic. Keep foam, plastic bags and tape away from bare boards.
4. Carry boards in shielding bags, not ordinary plastic.
5. *Ours:* touch the grounded frame before touching a plug. Never plug or unplug a sensor on a powered robot.
6. *Ours:* after a shock that causes any fault, remove power fully, then run the whole start test. The Association warns that a damaged part can work for a while and fail later.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `library/wiring/grounds.md` 33 | Join frame to battery minus through 10 kΩ, "our first guess" | 2 to 200 kΩ did worse than 120 to 470 Ω at 20 kV (finding 2). 10 kΩ itself was not tested |
| `library/wiring/REVIEW.md` 158 | No source for a compromise between a direct bond and 10 kΩ | A tested middle value now exists: 470 Ω. It was tested for static, not for motor noise |
| `topics/STOPBOARD.md` 155 and 413 | The list leaves out plugs and one event that breaks several things | A shock is such an event. It can reach several plugs at once |
| `topics/STOPBOARD.md` 167 | A frozen program is ended by reset | Usually. After a latch-up, reset may do nothing (finding 5) |
| `topics/STOPBOARD.md` 157 | The open rail clamp is harmless alone | Still true. That clamp is also part of the static path, so check it after any shock |
| `library/MISSED.md` 13 | Static shocks were not looked at | This page covers them |

## What remains unknown

- **How much a walking robot charges.** Two searches on legged, humanoid and mobile robots found patents, but no measured voltage.
- **Whether static has killed a moteus.** Two web searches found no such report. The maker's chat server is not searchable this way. ODrive helpers name static as one possible cause among several, without proof (seen in search extracts only).
- **Our robot's capacitance to ground,** and so the energy in a spark.
- **Whether 470 Ω also calms motor noise.** The noise page's cure was a direct bond.
- **Whether a floating motor shaft can spark into the angle chip facing it.** One search found no case for our angle chips. A spindle-motor patent (US 9,209,668) appears to treat the shaft as such a path, but we could not read its text.
- **The n1's plug protection.** We read only the x1 drawings.
- **Whether the x1 passes any system test.** We found no such claim in the maker's documents.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. A drive that ignores reset.**
- Question: does the stop still work if the reset lead does nothing?
- Why: finding 5.
- Method: add this fault to the break-by-break walk and to the virtual joint.
- Expected by hand: like a shorted transistor, the push ends at about 13 ms by the supply cut. The brake grips at about 32 ms.
- Would change our minds: any case where the cut is not ordered, or comes after the brake grips.
- Load: light. Priority: **first**.

**Card 2. Bleed resistor value.**
- Question: 470 Ω or 10 kΩ?
- Why: finding 2.
- Method: bench electronics on a metal plate, no motor and no battery pack. A test laboratory applies shocks to the plate with each value. At least 30 shocks per value.
- Expected by hand: with about 100 pF (a guess), 470 Ω settles in 47 ns and 10 kΩ in 1 µs. Expect fewer upsets with 470 Ω.
- Would change our minds: equal failure counts. Then keep 10 kΩ, which wastes less power in a wiring fault.
- Load: hardware. Priority: medium.

**Card 3. Shock on the debug plug.**
- Question: does 1.5 kV really reset the drive?
- Method: circuit simulation of the shock source, wire, 0.1 µF, pull-up and chip diodes, with and without a diode at the plug.
- Expected by hand: reset from about 1.5 kV without a diode. The chip's own diodes may raise that.
- Would change our minds: no reset below 8 kV.
- Load: light. Priority: medium.

**Card 4. How much the robot charges.**
- Question: what voltage does the frame reach?
- Method: a field meter reads an unpowered foot and leg section rubbed on carpet, vinyl and wood, on a dry day. Log humidity.
- Expected: 0.5 to 3.5 kV, from the wheeled robot. Dry carpet may give far more.
- Would change our minds: under 0.5 kV everywhere, which would drop card 2. Over 10 kV would make dissipative feet a requirement.
- Load: hardware, unpowered. Priority: low until legs exist.

## Sources

**Opened and read as text**

| Source | What we read |
|---|---|
| Chin 2018, FIRST Tech Challenge | All 26 pages. Plots not read |
| ST AN5612 Rev 1 | Pages 2 to 26 |
| ST AN1709 Rev 5 | Pages 6 and 7 |
| ST DS12288 Rev 6 | Tables 14, 15, 49, 51 and 58, figure 27 |
| TI SLVA680 | Search extracts of pages 1 to 5 |
| TI SSZB130E | Pages 2, 3 and 5. Background only |
| TI SLAA932 | Pages 9 to 13, and extracts of 2 to 8 |
| TI TPD4E1U06, ESD2CAN24-Q1, TCAN1057A-Q1, TCAN1042HGV-Q1, SN65HVD35, BQ76952 | Rating tables |
| MPS MA600 Rev 1.0, ams AS5047P, RLS AksIM-2 | ESD rows |
| EAO series 84 | Page 4, and part of page 1 |
| moteus x1 board files, commit dfd74db | Aux, debug, CAN and power sheets |

**Read through a page tool that summarises**

- FIRST Tech Challenge static guide; REV Robotics troubleshooting page.
- ESD Association fundamentals, parts 1 and 3. The tool warned that some exponents in part 3 were garbled, so we quote none of those.
- US 12,263,900 B1 and EP 1637050.
- ST forum threads 131404 and 18023. Threads 161828, 69959 and 70281 were read too, but show no confirmed static cause or cure.
- Prusa forum thread on static resets.

**Could not be opened**

- University of Illinois thesis on soft failures (refused); core.ac.uk thesis 186334802 (refused); Tampere study of 42 failure cases (blocked).
- Missouri S&T data-centre humidity papers: abstracts only.
- In Compliance articles on body voltage (empty); Valencia study of static in offices (server error); J-STAGE article on walking voltage (server error).
- The IEC 61000-4-2 text itself. We used ST's and TI's descriptions of it.
