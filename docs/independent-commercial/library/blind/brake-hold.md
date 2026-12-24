# Blind repeat: how far a 17 N.m arm falls before a 4 N.m motor-side brake stops it

**Answer.** From rest the joint turns about **1.2 degrees**. Already lowering at 2 rad/s, it turns about **7.4 degrees**. These are hand calculations, not measurements.

| Start | Best value (0.5 kg.m2) | Range from inertia alone (0.3 to 0.7) | Likely range on real parts | Hand travel at 0.4 m, best value |
|---|---|---|---|---|
| At rest | 1.2 degrees | 0.9 to 2.0 degrees | 0.6 to 2.3 degrees | 8.5 mm |
| Lowering at 2 rad/s | 7.4 degrees | 7.35 to 7.6 degrees | 5 to 9 degrees | 51 mm |

The likely range assumes the brake coil loses power at the same instant as the drive, and that the coil is switched the fast way. If either is untrue, the fall is larger than the table: see "What breaks the answer".

**Confidence.** High in the arithmetic for the stated problem. Medium in the likely range, because no measured fall for a comparable joint was found.

Written on 2026-12-23. No project page was opened. The inputs (17 N.m, 0.3 to 0.7 kg.m2, 4 N.m, 15:1, 30 ms, 2 rad/s) came with the question. The hand distance of 0.4 m came from the task's short description of the joint.

## Method

The fall has two parts.

1. **Free fall.** For the delay t = 0.030 s nothing holds the arm. It accelerates at a = T_load / J, where J is the inertia (resistance to speeding up) seen at the joint.
2. **Slipping stop.** The brake then slips at full torque. At the joint that is 4 N.m x 15 = 60 N.m. Gravity still pulls with 17 N.m, so only 60 - 17 = 43 N.m slows the arm.

With w0 the starting speed:

- angle in the delay = w0 t + a t^2 / 2
- speed at grip: w1 = w0 + a t
- slowing rate: d = 43 / J
- angle while slipping = w1^2 / (2 d)

From rest this reduces to (17 t^2 / 2J) x (60 / 43).

Assumptions: gravity torque stays at 17 N.m, there is no gear friction, the motor windings give no drag, and J includes the motor rotor. The first is safe: turning 8 degrees from horizontal changes the torque by about 1%.

## Working

| Step | J = 0.3 | J = 0.5 | J = 0.7 |
|---|---|---|---|
| a = 17 / J | 56.7 rad/s2 | 34.0 rad/s2 | 24.3 rad/s2 |
| d = 43 / J | 143.3 rad/s2 | 86.0 rad/s2 | 61.4 rad/s2 |
| **Rest:** angle in delay | 0.0255 rad | 0.0153 rad | 0.0109 rad |
| speed at grip | 1.70 rad/s | 1.02 rad/s | 0.73 rad/s |
| angle while slipping | 0.0101 rad | 0.0060 rad | 0.0043 rad |
| **total** | **0.0356 rad = 2.04 deg** | **0.0213 rad = 1.22 deg** | **0.0152 rad = 0.87 deg** |
| **2 rad/s:** angle in delay | 0.0855 rad | 0.0753 rad | 0.0709 rad |
| speed at grip | 3.70 rad/s | 3.02 rad/s | 2.73 rad/s |
| angle while slipping | 0.0478 rad | 0.0530 rad | 0.0606 rad |
| **total** | **0.1333 rad = 7.63 deg** | **0.1283 rad = 7.35 deg** | **0.1315 rad = 7.54 deg** |
| total time to stop | 56 ms | 65 ms | 74 ms |

Energy check at 0.7 kg.m2, lowering. Motion energy is 0.5 x 0.7 x 2.73^2 = 2.61 J. Gravity adds 17 x 0.0606 = 1.03 J. The brake absorbs 60 x 0.0606 = 3.64 J. The two sides agree.

**Inertia barely matters when lowering.** A light arm speeds up more in the delay, and a heavy arm takes longer to stop. The two effects nearly cancel between 0.3 and 0.7 kg.m2.

**From rest, inertia matters most.** The fall is proportional to 1/J. A point load giving 17 N.m at 0.4 m is 4.33 kg, which alone has 4.33 x 0.4^2 = 0.69 kg.m2. If the load really is at the hand, the 0.7 column (0.9 degrees) fits better than the 0.3 column.

## How the likely range was built

Each row changes one thing from the 0.5 kg.m2 case.

| Change | At rest | Lowering at 2 rad/s |
|---|---|---|
| Base case | 1.22 deg | 7.35 deg |
| Torque builds up before 30 ms, equal to a step at 26 ms (estimate) | 0.92 deg | 6.4 deg |
| Brake at its strong limit, 7 N.m | 1.05 deg | 5.8 deg |
| Brake 20% weak (hot), 3.2 N.m | 1.36 deg | 8.5 deg |
| Gear loses 10%, which helps the brake (60 / 0.9 = 66.7 N.m) | 1.18 deg | 6.9 deg |
| Whole system 10 ms later (40 ms) | 2.2 deg | 9.9 deg |
| Slow coil switching, 90 ms | 11 deg | 27 deg |

The low ends combine 26 ms with 7 N.m: 0.6 degrees from rest (0.7 kg.m2) and 5.0 degrees lowering (0.5 kg.m2). The high ends use a 3.2 N.m brake at 30 ms: 2.3 degrees from rest (0.3 kg.m2) and 8.9 degrees lowering (0.7 kg.m2). The last two rows are outside the likely range on purpose.

## Findings

**1. A public 4 N.m robot brake is faster than 30 ms, if switched the fast way.**
- Value: size 80 reaches 90% torque 20 ms after switch-off, and begins to grip (10% torque) at 15 ms. This is for DC-side switching, meaning the switch sits directly in the coil circuit. The typical tolerance is +/-20%, so 24 ms at the slow end.
- Effect: a 24 ms step gives 0.8 degrees from rest and 6.0 degrees lowering at 0.5 kg.m2. The question's 30 ms is therefore mildly cautious for this part.
- Source: [mayr B.8981.EN, 23 Nov 2023][m1], section 5.2.5, page 18. Definitions are on page 3.
- Type: maker's specification, mean values. Confidence: high for the sheet, medium for a real circuit.
- Affects: topics/VIRTUALJOINT.md, topics/ROBOTSTOP.md.

**2. Slow coil switching multiplies the fall.**
- Value: with AC-side switching the same brake needs 60 ms to begin gripping and 90 ms to reach 90% torque. In that arrangement the coil current dies away slowly.
- Effect: 11 degrees from rest and 27 degrees lowering, by the same method at 0.5 kg.m2. That is about 77 mm and 187 mm at 0.4 m.
- Source: same page of [B.8981.EN][m1]. The sheet also warns that other voltage-limiting parts lengthen both times. An independent article gives the same trend: 28 ms with a plain diode and 8 ms with a Zener diode ([Machine Design][md]).
- Type: maker's specification, plus our estimate for the angles. Confidence: high in the direction, medium in the angles.
- Affects: topics/ROBOTSTOP.md.

**3. The rated 4 N.m is close to a floor, not a middle value.**
- Value: the torque tolerance is given as +75%, so up to 7 N.m, or 105 N.m at the joint before gear effects. The maker says the nominal value is very likely reached but not guaranteed. Reductions are 10% above 60 C, 20% above 80 C and 30% above 100 C.
- Effect: a strong brake shortens the fall but loads the gear harder.
- Source: [B.8981.EN][m1], section 5.2.1.1, page 15.
- Type: maker's specification. Confidence: high.
- Affects: topics/VIRTUALJOINT.md.

**4. Speed and heat are not a problem for one stop.**
- Value: 3.70 rad/s at the joint is 55.5 rad/s, or 530 rpm, at the brake. Full nominal dynamic torque is stated up to 2500 rpm. One stop takes about 4 J against a 200 J limit.
- Limit: the maker allows only a limited number of emergency stops. It is a holding brake, not a service brake.
- Source: [B.8981.EN][m1], section 5.2.3 page 16, and section 6.1 page 19.
- Type: maker's specification, plus hand calculation. Confidence: high.
- Affects: topics/ROBOTSTOP.md.

**5. The common stopping-distance formula is too kind to a gravity load.**
- Value: the usual formula holds speed constant during the delay. For this case it gives 2 x (0.030 + 0.0233 / 2) = 0.083 rad, or 4.8 degrees. The full calculation gives 7.4 degrees.
- Source: [Machine Design, choosing servomotor brakes][md], stopping-travel equation.
- Type: article formula, plus our estimate. Confidence: high.
- Affects: any page that uses starting speed x time.

**6. Gear friction helps the brake, but only a little.**
- Value: one 6:1 gearbox is reported at about 98% stepping down and 96% stepping up. A printed 14:1 planetary measured about 60%.
- Effect: at 90%, the lowering fall drops only from 7.4 to 6.9 degrees. Friction does little during the delay, because an unheld motor puts little load through the teeth.
- Source: [abstract page for "Directional efficiency in geared transmissions"][we] and [COMPAct, arXiv 2510.07197][co], hardware results, power efficiency test.
- Type: measured by others on different gearboxes. The first was read as an abstract only. Confidence: medium.
- Affects: topics/VIRTUALJOINT.md.

**7. Gear play should not add to this fall.**
- Value: a comparable 16:1 two-stage gearbox lists up to 12 arcmin, or 0.2 degrees, of play.
- Reason: gravity pushes the same tooth faces before, during and after the fall. Play adds only if the motor was pushing the arm downward when it died.
- Source: [Beckhoff AG2250 PLE60, ratio 16][be].
- Type: maker's specification, plus reasoning. Confidence: medium.
- Affects: topics/VIRTUALJOINT.md.

**8. No measured fall for a comparable joint was found.**
- Search: four web searches covering vertical-axis stopping distance, German guidance on gravity-loaded axes, robot arm drop after power-off, and maker manuals on brake sag. They returned fault reports and general advice only.
- The [DGUV sheet FBHM-005][dg] on vertical axes was opened and searched by keyword. No fall-distance figure or formula was found. It asks for a brake test at 1.3 times the load torque (table 2, item 2.3). Here 60 / 17 = 3.5.
- Type: literature gap. Confidence: medium, because the search was short.

## What breaks the answer

- **The clock starts at coil switch-off, not at drive failure.** Time spent noticing the failure adds directly. The first extra 10 ms adds about 1 degree from rest and 2.6 degrees when lowering.
- **Motor rotor inertia is unverified.** No maker figure was found for the M8325s, and [ODrive's motor page][od] does not give one. If J covers only the arm, the rotor adds 225 times its own inertia. An added 0.14 kg.m2, a guess for scale only, changes the 0.7 lowering case from 7.5 to 7.8 degrees. It would reduce the fall from rest.
- **Shorted windings would shorten the fall.** This page assumes open windings and takes no credit for motor drag.
- **Stretch in the gear and arm is left out.** The arm may dip further for a moment and spring back. No stiffness figure for a suitable metal gearbox was confirmed.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**Card 1: brake delay in the real circuit**
- Question: how long after coil switch-off does the chosen circuit reach 90% torque?
- Why it matters: delay is the strongest influence on both falls.
- Method: brake alone on a bench fixture, with no arm. Log coil current and torque.
- Expected by hand: 16 to 24 ms with fast switching, 72 to 108 ms with slow switching (the maker's means +/-20%).
- Would change our minds: more than 30 ms with the intended circuit.
- Load: hardware. Priority: high.

**Card 2: fall with a time-varying brake torque**
- Question: how much do torque build-up, gear stretch and rotor inertia change these numbers?
- Why it matters: this page uses a sudden step and rigid parts.
- Method: a small two-inertia time simulation, with torque rising from 15 to 20 ms and then from 22 to 30 ms.
- Expected by hand: 0.4 to 1.3 degrees from rest and 4.5 to 7.5 degrees lowering at 0.5 kg.m2, treating the ramps as steps at about 18 and 26 ms.
- Would change our minds: more than 9 degrees lowering at a 30 ms full-grip time.
- Load: light. Priority: medium.

## Sources and limits

Opened and read as text: [mayr B.8981.EN][m1] and, by keyword, [DGUV FBHM-005][dg] and [COMPAct][co]. Read through a page summariser, not word for word: [Machine Design][md], [the gear-efficiency abstract][we], [Beckhoff][be] and [ODrive][od].

Also opened but not used for a result: the [mayr ROBA-stop-M catalogue, 2015][m2], a different brake family. Its 4 N.m size lists 18 ms fast and 160 ms slow to 90% torque (table 6), which supports findings 1 and 2.

Two mayr PDFs were saved in docs/datasheets/library/, outside Git: the manual above and the maker's brochure P.898000. The manual shows no confidentiality marking in a text search.

[m1]: https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf
[m2]: https://portalimages.blob.core.windows.net/products/pdfs/2eueqznp_Mayr-Roba-Stop-M_Catalogue_16_10_2015_Drive-Systems-1.pdf
[md]: https://www.machinedesign.com/technologies/choosing-servomotor-brakes
[we]: https://manuscript.isc.ac/Inventory/49/716306.htm
[co]: https://arxiv.org/pdf/2510.07197v1
[be]: https://www.beckhoff.com/en-au/products/motion/planetary-gears/ag2250-planetary-gear-units-for-servo-and-stepper-motors/ag2250-ple60-m02-16.html
[dg]: https://publikationen.dguv.de/widgets/pdf/download/article/4334
[od]: https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html
