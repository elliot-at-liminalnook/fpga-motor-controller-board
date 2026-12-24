# Review: noise sent out, static, dust and moisture

**The quoted numbers are mostly right. Several conclusions drawn from them are too strong, and four things need changing before anyone builds from these pages.** Nothing here overturns the main advice to buy open drives.

1. **Do not replace 10 kΩ with 470 Ω on this evidence.** The static page leaves out half of the test it relies on. At 7.5 kV, 20 kΩ, 200 kΩ and 4.7 MΩ failed 0 times in 30. The robot charged itself to at most about 3.5 kV in the same report.
2. **"Grounding was not very successful" is misread.** That user connected the chassis to earth, not to the drive's minus. In another thread the page cites, the same ODrive adviser recommends joining the motor body to drive minus.
3. **The maker does publish a dirt warning, and a sunlight warning for the n1.** The environment page says our copy of the moteus documents has no such statement. It does.
4. **The 1.5 kV reset estimate assumes an earthed drive.** On a floating robot the same sum gives about 4 kV or more.

*Written 2026-12-23 by reading only. Nothing was built, run or measured. Pages reviewed: [emission](emission.md), [static](static.md), [environment](environment.md).*

**Words used here.** *Upheld*: I opened the source and it says this. *Corrected*: partly right, and the fix is given. *Refuted*: the source says otherwise. *dB*: a ratio; 20 dB is a factor of 10 in voltage. *Bond*: a deliberate connection to metal. *NRST*: the processor's reset pin.

## What should change

| Page | Change |
|---|---|
| static, answer 2 and design table | Add the 7.5 kV rows. Say "470 Ω is worth testing", not that 10 kΩ sits in a worse range |
| static, design table | Add ferrite clips on sensor cables. The test's author ranks them first, above the resistor |
| static, finding 5 | Add that ST's own sheet says a reset restores normal operation after its static test |
| static, finding 6 | Say "about 1.5 kV if the drive is earthed, several kV if it floats" |
| emission, finding 5 table | Correct the ODrive row: earth, not drive minus. Add the adviser's recommendation of a bond to DC minus |
| emission, findings 1 and 12 | Show the row where halving the gate current changed nothing at 35 MHz |
| emission, item 6 | Mark "join shields at both ends" as disputed for cables beside motor cables |
| emission, finding 6 | State that a capacitor at every motor gives up single-point grounding at middle frequencies |
| environment, unknowns | Replace "none" with the maker's two warnings. Require a closed, opaque cover for the n1 |
| environment, headline | A coating may lift the encoder's 70 % limit, so "any of these limits" is too strong |
| environment, finding 5 | The waiting time does not match the page's own 3 °C rule. It should be 1.7 to 5.2 h |

## Claims checked: emission.md

| No. | Claim | Verdict | Evidence |
|---:|---|---|---|
| Top | Slower switching and shorter wires "each removed roughly 18 to 25 dB" | **Corrected** | The numbers exist, but they are not alike. 25 dB is a radiated peak on one TI board, after cutting gate current 25 times. 18.6 dB is a conducted average on another maker's 40 W drive. They cannot be ranked against each other |
| Top | Same sentence, what it leaves out | **Corrected** | The largest figure in the Slovenian paper is 40.1 dB, from two 100 µF capacitors, below 200 kHz (p. 22). Each measure works in its own frequency band, and the headline hides that |
| 1 | 30 to 5 dBµV/m at 35 MHz, 15 to below 0 at 65 MHz | Upheld | TI SLVA714D table 2-2, p. 12 |
| 1 | Switching speed is "the strongest single control" | **Corrected** | The same table has a row the page omits: 20/40 mA gives 12, the same as 50/100 mA. TI SLYP697 slide 11 compares 62 mA with ½ mA, and the marked peaks fall by only a fraction of a grid square. The page lists slide 11 as read but does not mention it |
| 1 | 120 to 35 V/µs: 38 to 30 at 62 MHz, little change at 175 MHz | Upheld | TI SSZT988 figures 2 and 3, by eye. The fall near 35 MHz is larger, about 20 dB |
| 2 | 18.6, 8.9 and 4.2 dB from shorter wires | Upheld, with a limit | ERK 2023 pp. 21–22. The later step also changed the capacitors, so 8.9 dB is not cleanly due to the wires. "GHz" is a misprint; MHz is the sensible reading |
| 2 | Twisting: 5 to 6 dB lower, unlabelled plots | Upheld | SLYP697 slide 25, by eye. The page is honest about the missing labels |
| 3 | A second wire cut pickup by 27.6 dB at 50 kHz and 14.7 dB at 1 MHz | Upheld, incomplete | NASA table I. The page omits that an **untwisted** return was worse than none at 50 MHz and above, by 4 to 8 dB. So twisting is required in the band that matters here, not a refinement |
| 4 | Capacitor position decided pass or fail | Upheld | Allegro AN296410, figures 11, 12 and 15. The far capacitors failed on the average reading, in some bands only |
| 5 | Drone arm: spikes vanished | Upheld, incomplete | Vertiq page. It also recommends a resettable fuse in each bond and warns of ground loops from several ground points |
| 5 | ODrive with gearbox: "Grounding was not very successful" | **Refuted as used** | [Thread 8809](https://discourse.odriverobotics.com/t/shaft-voltage-breaking-the-usb-connection/8809). The user tried "to earth the chassis". He asked about joining the body to drive minus and never reported a result. A helper called that sensible |
| 5 | Steering column: 2 dB | Upheld | ST AN6017 table 2 and section 4.1. ST still calls the grounded version preferable |
| 5 | Torino model: more low-frequency noise with the body connected | Upheld | Simulation only, as the page says |
| 6 | Capacitor sums: 0.37 V, 3.4 V, 22 Ω, 0.9 A | Upheld | Repeated by hand. The 1 nF is assumed, as stated |
| 6 | R8 is an empty place from MOUNT_GND to GNDPWR | Upheld | `moteus_x1.kicad_pcb`: value DNP, size 0402, nets 36 and 17 |
| 7 | 28 mm ring: about 30 Ω at 10 MHz and 90 Ω at 100 MHz | Upheld | KEMET p. 6, by eye. Volume repeated: 5,650 mm³ |
| 8 | Shield table | Upheld | NASA table II, 1 and 10 MHz. At 400 MHz the pigtail case was 7 dB **worse** than no connection |
| 8, item 6 | So join the shield at both ends | **Corrected** | See "Missing contrary evidence" |
| 9 | Snubbers: 4.5 dB, 2.4 dB, and a peak raised by 3.6 dB | Upheld | ERK 2023 p. 22. Larger 1 nF parts then gave a further 4.1 dB above 70 MHz, which the page omits |
| 11 | CAN chokes: 29 to 71 V | Upheld | TI SLLA271 tables 1 and 2: 29.0 to 70.5 V |
| 12 | Halving gate current gives "about 6 dB" | **Corrected** | It is theory, not a measurement. TI's table shows 0 dB at 35 MHz for one halving. The loss sum, 170 µJ and 3.4 W, is right |
| 13 | US home-built rule | Upheld | [47 CFR 15.23](https://www.law.cornell.edu/cfr/text/47/15.23) through a page reader |

## Claims checked: static.md

| No. | Claim | Verdict | Evidence |
|---:|---|---|---|
| 1 | Sensor port died at about 10 kV; 4.7 MΩ survived 10 to 16 kV; 20 kV killed all ports | Upheld | Chin, tests 12, 13 and 16, pp. 13–14 |
| 2 | 0 failures in 40 against 11 in 60, at 20 kV | Upheld as counted | Tests 20 and 21, pp. 16–17. The chance figure, about 1 in 400, is also right |
| 2 | So 10 kΩ is "inside the worse range" | **Corrected** | See the section below |
| 2 | 470 Ω: 3.0 W at 37.8 V and 6.0 W at 52.9 V | Upheld | 37.8² ÷ 470 = 3.04 W; 52.9² ÷ 470 = 5.95 W |
| 3 | 0.5 to 3.5 kV of self-charging | Upheld | Tests 3 and 9 and the summary table, pp. 8, 11 and 24. This is the page's own best argument against its answer 2 |
| 4 | Handling and system ratings | Upheld for STM32G474, TCAN1042HGV, TCAN1057A and SN65HVD35 | Data sheets opened. One fix: the TCAN1057A figures follow **ISO 10605**, the car version of the test, not IEC 61000-4-2 as the column says |
| 5 | An STM32F407 froze, and neither watchdog nor reset recovered it | Upheld as a user report | [ST thread](https://community.st.com/stm32-mcus-products-25/esd-and-mcu-freezing-131404). The page omits that at lower levels the watchdog **did** recover it, and that the fixes raised it to 7 kV |
| 5 | A reset may not stop a frozen moteus | **Corrected** | The page cites DS12288 p. 125 but omits a line there: "A device reset allows normal operations to be resumed." That test covers only about 1.5 kV on the pins. Keep the supply cut as the last step, but call the risk unproven for this chip |
| 6 | Reset pin goes straight to plug pin 2, with 0.1 µF | Upheld | `moteus_x1.kicad_pcb`: SWD1 pad 2 and C11 on NRST |
| 6 | About 1.5 kV from a person resets it | **Corrected** | See the section below |
| 7 | Diode sum: 22.5 to 24.5 V at 16 A | Upheld | TPD4E1U06: 6.5 V minimum breakdown, 1.0 Ω typical |
| 8 | A 24 V CAN diode conducts at 25.5 to 35.5 V | Upheld | ESD2CAN24-Q1 p. 6 |
| 10 | Ferrites: 7, 3 and 4 of 10 unaffected | Upheld, underused | Test 18, p. 15. The author's first recommendation is ferrites (p. 24) |
| 11 | Moving a board 20 mm cured resets | Upheld | TI SLAA932 section 3 |

### The bleed resistor: what the page leaves out

A bleed resistor joins the frame to battery minus so that charge leaks away. Test 20 has two halves. The page shows only the second.

| Resistor | Failures at 7.5 kV, ferrites on | Failures at 20 kV, no ferrites |
|---|---:|---:|
| 120 Ω | 0 of 10 | 0 of 10 |
| 470 Ω | 0 of 10 | 0 of 10 |
| 2 kΩ | 1 of 10 | 1 of 10 |
| 20 kΩ | 0 of 10 | 3 of 10 |
| 200 kΩ | 0 of 10 | 2 of 10 |
| 4.7 MΩ | 0 of 10 | 1 of 10 |

- **7.5 kV is already about twice the highest self-charging figure the page quotes.** There, high values did as well as low ones.
- **Two things changed at once:** the voltage and the ferrites. The test cannot say which one mattered.
- **120 Ω is not failure-free.** It failed twice in 30 shocks in test 18, at 7.5 kV. The author calls it probably too small.
- **470 Ω was tried 30 times in all, with no failure.** That still allows a true failure rate of about 10 % (0.05^(1/30) = 0.905, at 95 % confidence).
- **What survives:** test 18 favours 120 Ω over 4.7 MΩ, 1 failure against 6 in ten. Low values may well be better. Nothing measured 10 kΩ, and nothing measured a 38 V robot.
- **"Failure" mostly means an error that needed a restart,** not a dead part. The page does not say so.

### The reset estimate: where the sum goes wrong

- The charge needed is right: 2.31 V × 100 nF = 231 nC.
- The page lets the person's 150 pF deliver all its charge. That needs a return path from drive ground to earth.
- A robot on rubber feet has only its own capacitance to its surroundings. The two then act in series.
- With 100 pF for the robot, the static page's own guess: 150 × 100 ÷ 250 = 60 pF. 231 nC ÷ 60 pF = **3.9 kV**.
- With 20 pF, a bare board (my guess): 150 × 20 ÷ 170 = 17.6 pF, so about 13 kV.
- The 1.5 kV figure holds for a drive tied to an earthed supply or computer. That is the usual bench case, so covering the debug plug is still right.
- The 12 V figure for a positive 8 kV shock shrinks in the same way, to about 4.8 V at 60 pF.

## Claims checked: environment.md

| No. | Claim | Verdict | Evidence |
|---:|---|---|---|
| Top | Torque is lost with oil, grease or water; no outdoor use; may seize or freeze | Upheld | mayr B.8981.EN pp. 13 and 19 |
| Top | "A coated circuit board would not lift any of these limits" | **Corrected** | True for the brake. But the page rests its 70 % limit partly on the RLS encoder. Issue 15 of that sheet (May 2026) allows more with a conformal coating, on request. The page used issue 10 |
| Limits | Kendrion 30 to 80 %; RLS 70 %; Franka 5 °C | Upheld | Sheets opened. mayr gives **no** humidity number, so 70 % is our choice and not a brake limit |
| 2 | INTORQ "says the same": slips or sticks | **Corrected** | The BFK458 manual supports ventilation and freezing. For humid standstill it names **higher** breakaway torque, not slipping (sections 3.5 and 7.1) |
| 3 | Brake dust: H372, no compressed air, FFP2 | Upheld | B.8981.EN p. 26 |
| 4 | UR grease leaks; Franka says stop on a leak | Upheld | UR 738-379-00 p. 9; Franka p. 18 |
| 5 | Dew points 3.6, 11.1, 13.9 and 18.4 °C | Upheld | Repeated by hand |
| 5 | Wait 0.8 to 2.3 h | **Corrected** | That is the time to reach 14.1 °C. The manual text demands "within 3 °C of the room". From 5 to 19 °C in a 22 °C room takes τ × ln(17 ÷ 3) = 1.73 τ, so 1.7 to 5.2 h. "Overnight" still covers it |
| 6 | Clean board unchanged at 80 % humidity; glutaric acid raised currents to mA | Upheld, incomplete | Piotrowska 2020. The dirt was added on purpose at 100 µg/cm². The page does not give that dose. For the smaller temperature drops the current later returned to normal |
| 6 | Failures within minutes; sharp legs fail first | Upheld | NPL slides, text only |
| 7 | Leaks of 570 kΩ and 430 kΩ upset the health timer | Upheld as arithmetic | 200 kΩ, 0.17 of 0.23 ms, and e^−1.15 = 0.317, repeated by hand. The trip level is assumed, as the page says. 1 kΩ minimum is on the TI sheet |
| 8 | Tin contacts: 1 mΩ to over 1 Ω in under 20 minutes at 10 cycles a minute | Upheld | AMP, The Tin Commandments |
| 8 | 1 Ω in the brake plug wastes 6.3 W | **Corrected** | The extra 1 Ω also lowers the current: 24 V ÷ 10.5 Ω = 2.29 A, so 5.2 W. While holding: 0.76 A and 0.58 W. The conclusion stands |
| 10 | Franka: IP20, 20 to 80 %, and 60 or 90 % elsewhere | Upheld | R02210 p. 53 |
| 12 | Brake torque full from 0 to 60 °C, then less | Upheld | B.8981.EN p. 15 |
| 12 | Cell charging limits | Upheld | Public Molicel P42A and P45B sheets. I did not use the confidential one |
| Unknowns | "Any humidity, dust or coating statement for the moteus boards … contain none" | **Refuted** | `vendor/moteus/docs/guides/mechanical-setup.md:24-32`. The maker advises shielding running boards from dirt and debris, because contact can cause failure. It also says that the **n1's regulator fails in sunlight** and needs an opaque housing |

**Why the last row matters.** [PACKAGE](../../../topics/PACKAGE.md) uses the n1 in several arm joints, and the housing is not drawn yet. "Direct sun" appears in the limit-of-use text, but without this reason. Our own [field report](../../field/REPORT.md), finding 6, already had it.

## Do the pages contradict each other?

- **Resistor against capacitor: not a contradiction, but an untested pair.** The static page wants one 470 Ω resistor for the whole robot. The emission page wants a capacitor at each of 24 motors. With both, fast shocks would use the capacitors. Static card 2 tests the resistor alone, so its answer may not carry over. Test the pair.
- **R8:** "leave it empty" and "a possible capacitor place" agree, as long as no resistor goes there.
- **Shields:** emission item 6 joins both ends. Our grounds page tries to avoid second ground paths. The emission page notes the clash but does not settle it.
- **Fan and vents:** environment asks for moving air at the brake and none from the drive's fan. The maker asks for drives shielded from dirt. Together these mean separate spaces for drive and brake, which the page proposes.

## Are the claimed contradictions with our pages real?

| Claimed | Verdict |
|---|---|
| STOPBOARD 218 does not say how to join a shield | Real |
| STOPBOARD 70 gives no brake switching rate | Real for that line. I did not search the circuit file |
| `grounds.md` 33: 10 kΩ gives noise no useful path | Real, and the wiring review had already said so |
| `grounds.md` 33: 10 kΩ is a worse value for static | **Not shown.** 10 kΩ was not tested, and 20 kΩ passed 10 of 10 at 7.5 kV |
| wiring `REVIEW.md` 158: "a tested middle value now exists" | **Not an answer.** That line asks about motor noise. The emission page shows that 470 Ω does not carry it |
| STOPBOARD 167: reset may do nothing after latch-up | Possible, unproven for this chip. STOPBOARD line 177 already cuts the supply if the joint still moves |
| `torque.md` 77 omits fast temperature changes | Real. mayr p. 13 lists them separately |

## Missing contrary evidence

1. **Joining a shield at both ends can make things worse beside a motor drive.** Choksi and others, APEC 2023 ([paper](https://par.nsf.gov/servlets/purl/10565299)), in the grounding section and the conclusion, measured a high-frequency noise peak when their cable was grounded at both load and source. They suspect a ground loop, and say the choice depends on cable length and motor grounding. In the same tests an ungrounded cable was noisier overall. Their shield was on the **motor** cable, so this does not cancel the NASA result for signal cables. A copy is in our data sheet folder, and [noise.md](../../wiring/noise.md) already cites it, but the emission page does not.
2. **The NASA paper also argues for one ground point.** Its tables III and V are not mentioned. Joining both boxes to the chassis raised pickup by 25 to 40 dB at low frequency, compared with one box. A 1 kΩ resistor at one end kept most of that benefit: 38.8 dB at 50 kHz and 24.5 dB at 1 MHz. Above about 10 MHz the benefit was gone.
   - *Meaning for finding 6, my inference:* 100 nF is about 32 Ω at 50 kHz and 1.6 Ω at 1 MHz. So a capacitor at each motor would give up much of the single-point benefit near 1 MHz, and cost little above 10 MHz. That is a reason to try smaller capacitors first. Emission card 4 should include signal pickup at 0.1 to 5 MHz.
3. **ODrive's adviser recommends the bond.** In [thread 5041](https://discourse.odriverobotics.com/t/odrive-causes-huge-electromagnetic-interference/5041), the person whose advice against phase capacitors the page quotes also advises joining the motor chassis to the drive's DC minus. The page uses the first half only. The thread reports no result for it.
4. **Damp linings can grip harder, not only slip.** An elevator brake patent ([US 4,023,655](https://patents.google.com/patent/US4023655A/en)) says that a wet lining's friction **rises**, and the car stops short. It gives no values. A rail-brake test ([Materials 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9961943/)) found lower friction at 95 % than at 55 % humidity, on a metal lining unlike ours. The direction is therefore open. A harder grip loads the gear more, so brake card 1 should also record torque **above** the dry value.
5. **CAN diodes with a higher working voltage exist, but only just.** A search summary of TI's ESD2CAN36-Q1 sheet gives a 36 V working limit and breakdown from 37.8 V. That equals our full battery, with no margin. I could not open the table itself, so treat it as **unverified**. It supports the page's advice to add no diode now.

## Not checked

- Consultant and cable maker pages on shields, and the KEB, Beckhoff, Unitree, FANUC, e-magnets and magnet corrosion sources.
- Emission threads 6785 and the ferrite reports beyond 5041 and 8809.
- Static: the patents, the Prusa thread, the EAO button sheet, the ESD Association pages, BQ76952, MA600 and AS5047P ratings.
- Environment: the Joshy amplifier paper, the UR5e sheet, the JST contact force, and the amplifier error figures.
- The two Clemson reports on motor drive noise. The site's certificate failed for me too. They remain the best next read for the body capacitor.
- Values read from graphs are by eye, mine included.
- No search here proves that something was never published. I ran five searches, in English.
