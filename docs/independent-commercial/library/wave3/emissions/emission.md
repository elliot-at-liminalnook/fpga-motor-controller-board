# What a motor drive sends out, and the cheap ways to reduce it

**Keep each drive beside its motor. Give the noise a short way back to that drive. Leave the moteus switching speed alone until a measurement says otherwise.** In published tests on other small drives, slower switching and shorter motor wires each removed roughly 18 to 25 dB. Damping parts across the switches removed about 4 dB. A shield joined at one end did almost nothing against magnetic pickup.

*Written 2026-12-23 by reading only. We built and measured nothing. "Estimate" means hand arithmetic, shown here. Every measured figure comes from someone else's hardware, none of it a moteus.*

> **Read the [report](REPORT.md) first.** It holds the corrected wording after three second reviews and a citation audit. This page is the first draft behind it. Changed since: do not rank edge speed against wire length; join a health-wire shield at the stop board only, not at both ends; the body capacitor is room to leave, not a part to fit.

## Terms

- **Edge:** the moment a motor wire jumps between 0 V and the supply.
- **Common mode:** noise that leaves on all wires of a cable together and returns another way, often through the metal frame. It turns the cable into an aerial.
- **dB:** a ratio. For voltage and field, 6 dB is a factor of 2, and 20 dB is a factor of 10.
- **Ferrite:** a magnetic ring around a cable. It resists fast common-mode current.
- **Snubber:** a resistor and capacitor across a switch that damp ringing.
- **Pigtail:** a shield joined through a short twisted wire instead of all the way round.
- **Bond:** a deliberate, short connection to metal.

## Why a drive disturbs things

1. The edges push charge through the motor's stray capacitance into its metal body.
2. That charge must return to the drive. With no short path, it uses the frame, the CAN cable or the USB cable.
3. Board and wire inductance ring after each edge, often at 30 to 200 MHz.
4. Pulsed supply current makes the supply cable an aerial too, unless capacitors at the drive supply it.

## What our boards and wiring should include

In order of value for money. All are proposals.

| # | Do this | Why | Cost |
|---|---|---|---|
| 1 | Mount the drive on or beside the motor. Keep the three motor wires short, equal and tied or braided together | Findings 1, 2 | None at design time |
| 2 | Run supply plus and minus as one twisted pair. Never use the frame as the return | Finding 3 | None |
| 3 | Keep the planned 1 mF at the drives, and small ceramics at every chip supply pin on our boards | Finding 4 | Already planned |
| 4 | Provide a short bond from motor body to that drive's power minus. **First choice to test: a capacitor, so no steady current can flow** | Findings 5, 6 | One capacitor, one screw, bare metal under it |
| 5 | Leave room for one ferrite ring at the drive end, all three motor wires through it together. Fit it only if tests ask | Finding 7 | About 28 g each (estimate) |
| 6 | If a signal cable needs a shield, join it all the way round at both ends | Finding 8 | Better plugs, a stiffer cable |
| 7 | On our boards: an unbroken ground layer, small switching loops, empty places for a snubber and an input filter | Findings 4, 9 | A little board area |
| 8 | Choose the brake's switching rate and edge speed on purpose. The brake cable is also a switched cable | Finding 10 | A resistor value |

**Do not do these by reflex:**

- No capacitors across the motor wires. ODrive staff advise against them, because they add switching loss ([thread 5041][o5041]).
- No choke in the CAN lines without checking its spikes (finding 11).
- No change to moteus gate current before measuring (finding 12).

## Findings

**1. Switching speed is the strongest single control.**
- *Value:* peak field at 35 MHz fell from 30 to 5 dBµV/m when gate current fell from 250/500 to 10/20 mA. At 65 MHz it fell from 15 to below 0. At 50/100 mA the 35 MHz peak was 12.
- *Hand check:* a TI slide gives rise times of 18 ns at 250 mA and 560 ns at 10 mA. 20 × log(560 ÷ 18) = 30 dB, near the 25 dB seen. The two may not be the same board.
- *Second test:* a small TI motor chip slowed from 120 to 35 V/µs. By eye, the peak near 62 MHz fell from about 38 to 30 dBµV/m. Near 175 MHz it hardly changed.
- *Source:* [TI SLVA714D][slva714] p. 12, table 2-2; [TI SLYP697][slyp697] slide 10; [TI SSZT988][sszt988] p. 2, figures 2 and 3.
- *Type:* measured by the maker. *Confidence:* high for direction, low for our size of effect. The milliamps do not carry over to another transistor.
- *Affects:* `topics/STOPBOARD.md`, `docs/rev-e/GATES.md`.

**2. Shorter motor wires gave as much as slower edges, for free.**
- *Value:* shortening the wires between board and motor cut one conducted peak by 18.6 dB. Later, soldering the motor straight to the board gave another 8.9 dB at 37.7 MHz and 4.2 dB above 70 MHz.
- *Conditions:* 40 W brushless car drive, 13 kHz switching. The paper prints the first peak as "57.570 GHz". We read MHz, because the test ends at 108 MHz.
- *Twisting:* in a TI plot, the lower of two traces is about 5 to 6 dB down at 40 and 65 MHz. The title order suggests that it is the twisted pair, but the plots carry no labels.
- *Source:* [University of Ljubljana, ERK 2023][lj] pp. 21–22; [TI SLYP697][slyp697] slide 25, read by eye.
- *Type:* measured. *Confidence:* medium. One small drive, and the starting wire length is not given.
- *Affects:* `topics/PACKAGE.md`, `topics/FIRSTJOINT.md`. Our word search found no motor wire length or routing rule in either.

**3. A supply wire needs its own return beside it.**
- *Value:* against one wire returning through the metal chassis, a second wire cut pickup by 27.6 dB at 50 kHz and 14.7 dB at 1 MHz. Twisting added under 0.5 dB up to 5 MHz, but about 10 dB at 10 to 50 MHz.
- *Conditions:* 50 cm cable between two metal boxes.
- *Source:* [NASA Langley, current injection tests][nasa1], table I.
- *Type:* measured **pickup**, not emission. A companion [NASA paper][nasa2] says that lower pickup also means lower emission. *Confidence:* high for direction.
- *Affects:* `topics/PACKAGE.md`, `topics/STOPBOARD.md`.

**4. Capacitors work only when they are close, and large ones fix the low frequencies.**
- *Value:* two 100 µF capacitors around the input coil cut noise by up to 40 dB below 200 kHz (Ljubljana, pp. 21–22).
- *Position:* Allegro moved the same supply capacitors from beside the chip to far away on one 10 × 10 cm board. Close passed the strictest car limit, far failed it.
- *Input filter:* ST's motor driver gained about 5 dB more at 0.5 to 1.7 MHz from one capacitor between the input plug and its 1 µH coil.
- *For us:* the x1 carries only ceramic capacitors, 36 of 4.7 µF ([electrical guesses](../../guesses/electrical.md), item 5). So the planned 1 mF also has a noise job.
- *Source:* [Ljubljana][lj]; [Allegro AN296410][allegro], figures 11 to 21; [ST AN6017][an6017], section 4.2.3 and table 2.
- *Type:* measured. *Confidence:* high for direction.
- *Affects:* `topics/STOPBOARD.md` line 233, `docs/independent-commercial/library/guesses/electrical.md`.

**5. The evidence on joining the motor body to ground is mixed.**

| Case | Result | Type |
|---|---|---|
| Drone arm, motor body to power ground at the motor | Spikes on CAN vanished ([Vertiq][vertiq]) | Measured, no error counts |
| Car steering column to system ground | Only 2 dB better, 0.5 to 1.7 MHz ([ST AN6017][an6017], table 2) | Measured |
| ODrive with metal gearbox | About 20 V between body and drive minus. Grounding was "not very successful". An insulating coupling cured the USB dropouts ([thread 8809][o8809]) | User report |
| 12 V brushless drive, body joined to the test plane | **More** low-frequency noise on the supply cable ([Politecnico di Torino][polito], figures 11, 12) | Simulated |

- *Our reading:* a short bond **to the drive** closes the loop. A bond to some distant metal makes the loop larger. The Torino model shows the second case.
- *Catch:* forum advice says that ODrive's own motors are anodised, which insulates them. A screw may not make contact. The M8325s in our joint is an ODrive motor, so check it with a meter.
- *Confidence:* medium. *Affects:* `library/wiring/grounds.md` line 33, `topics/STOPBOARD.md`.

**6. A capacitor could give the noise a path without joining the frame to the battery.** *Our proposal, not a maker's.*
- *Conflict it addresses:* our grounds page wants the frame joined to battery minus only through about 10 kΩ. At noise frequencies 10 kΩ is almost an open circuit.
- *Estimate:* let the motor's winding-to-body capacitance be Cm. The body then moves by V × Cm ÷ (Cm + C). If Cm were 1 nF (**assumed**), 100 nF gives 37.8 V × 1 ÷ 101 = 0.37 V, and 10 nF gives 3.4 V.
- *Rule:* make C about 100 times the measured Cm. Keep it at the motor, with very short leads.
- *Length matters:* at a rough 1 nH per mm, 10 cm of wire is 100 nH. At 35 MHz that is 2π × 35 MHz × 100 nH = 22 Ω.
- *Current:* 1 nF × 37.8 V ÷ 42 ns = 0.9 A for a moment, at every fast edge.
- *Risk:* a shorted capacitor becomes a direct bond, which the 10 kΩ measurement could reveal. Static shocks also pass through this part.
- *A 470 Ω frame resistor does not do this job.* The [static page](static.md) prefers 470 Ω to 10 kΩ for shocks. With the same assumed 1 nF, 470 Ω takes 0.47 µs to settle, against edges of about 0.04 to 0.12 µs. The body would still jump. The two parts can sit side by side.
- *Side effect:* 24 motors with 100 nF each put 2.4 µF between frame and battery minus. With 470 Ω that settles in 1.1 ms. Its effect on static shocks is untested.
- *The x1 already has a place for it.* Empty part position R8 joins the net MOUNT_GND to GNDPWR (`vendor/moteus/hw/x1/moteus_x1.kicad_pcb`, code reading). It is a tiny 0402 pad, about 1 × 0.5 mm. We have not checked that a part this small exists at 100 nF with enough voltage rating. A **resistor** there on every drive would be wrong, as the static page says; a capacitor does not add up in the same way for steady current.
- *Type:* estimate. *Confidence:* low until Cm is measured. *Affects:* `library/wiring/grounds.md`.

**7. A ferrite ring helps, but it is no cure, and 24 of them are heavy.**
- *Value:* for KEMET's bare 28 mm ring, one pass gives about 30 Ω at 10 MHz and 90 Ω at 100 MHz. Three passes give roughly 300 and 900 Ω. Read by eye from the graph.
- *At switching frequency it does almost nothing.* It acts from about 1 MHz up.
- *How to fit it:* all three motor wires through together, near the drive. Their currents add to about zero, so load current does not fill the core. One wire alone would.
- *User reports:* braiding plus a ring ended one I2C fault ([5041][o5041]). A ring helped "little" in [8809][o8809]. Three turns cut noise but did not cure a drive fault in [6785][o6785].
- *Weight, estimate:* 0.785 × (28.2² − 15.8²) × 13.2 = 5,650 mm³. At an assumed 5 g/cm³ that is 28 g, or 0.7 kg for 24 joints.
- *Fit, estimate:* nine passes of an assumed 4.5 mm wire need 143 mm² of a 196 mm² hole. Two turns are more realistic on a heavy joint.
- *Source:* [KEMET ESD-R][kemet] pp. 1, 3, 6. ODrive's shop page seems to advise two or three turns, but we saw only a search summary.
- *Type:* maker's specification, user reports, estimate. *Confidence:* medium. *Affects:* `topics/PACKAGE.md`.

**8. How a shield is joined decides whether it works.**

| Shield joined | Pickup at 1 MHz | At 10 MHz |
|---|---:|---:|
| One end only | −0.3 to 0 dB | −0.1 to +0.3 dB |
| Both ends, pigtails | −12.2 dB | −14.9 dB |
| Both ends, all the way round | −27.6 dB | −38.3 dB |

- *Limit:* this test drives **magnetic** pickup. The authors say that one joined end still stops much of the electric kind, which is what STOPBOARD's health wire model describes.
- *Second source:* an EMC consultant reports that even a 5 mm pigtail loses 10 to 20 dB from 1 MHz to 1 GHz, citing a UK defence standard. We did not open that standard.
- *Cable maker's test:* on industrial drives, a shield joined at neither end was no better than plain wire. No dB figures given.
- *Trade-off:* a shield joined at both ends can carry supply current if a minus wire opens. That adds to the ground path problem in [grounds](../../wiring/grounds.md).
- *Source:* [NASA][nasa1], table II; [In Compliance][armstrong]; [Southwire test, CSE][cse].
- *Type:* measured; second-hand; vendor claim. *Confidence:* high for the ranking.
- *Affects:* `topics/STOPBOARD.md` line 218.

**9. Snubbers were a small help, and moved the problem.**
- *Value:* 2 Ω with 680 pF at each switch gave 4.5 dB. Doubling the capacitor gave 2.4 dB more. The change also raised a peak at 708 kHz by 3.6 dB.
- *Source:* [Ljubljana][lj] p. 22. *Type:* measured. *Confidence:* medium, one board.
- *Meaning:* leave empty places on a custom board. Do not count on them.
- *Affects:* `library/evboard/power.md` item 10, `docs/rev-e/GATES.md`.

**10. Our own stop board adds one switched cable.**
- *Value:* STOPBOARD line 70 opens the brake with 24 V, then switches it to an average of 8 V. We found no switching frequency or edge time for this in STOPBOARD or its circuit file.
- *Why it matters:* the brake cable runs to the joint, as the angle and health wires do. Our noise model includes motor wires only.
- *Fix to study:* a low rate with slowed edges, plus and minus twisted together, and the freewheel diode on the board so that the loop stays small.
- *Type:* code and page reading. *Confidence:* high that the number is missing. *Affects:* `topics/STOPBOARD.md`, `studies/stopspec/circuits.py`.

**11. A CAN choke can create the spike that kills the chip.**
- *Value:* with a bus wire shorted to 12 V, chokes produced 29 to 71 V at the chip pins. TI says that many modern CAN chips need no choke.
- *For us:* a short to the 37.8 V battery could be worse. That was not tested.
- *Source:* [TI SLLA271][slla271] pp. 2, 5, 6. *Type:* measured by the maker. *Confidence:* high for 12 V.
- *Affects:* `topics/STOPBOARD.md` line 72.

**12. Do not slow the x1 yet.**
- *Starting point:* our earlier estimate is 120 ns (high side) and 42 ns (low side) turn-on edges ([noise](../../wiring/noise.md), finding 15). That is about 315 and 900 V/µs, or 2.6 to 7.5 times the faster setting in TI's second test.
- *Gain:* halving all gate currents should halve edge speed, so about 6 dB at high frequency.
- *Cost, estimate:* the high side then takes 120 ns longer to turn on and 180 ns longer to turn off. ½ × 37.8 V × 30 A × 300 ns = 170 µJ per cycle. At our joint's 20 kHz that is 3.4 W in a phase carrying a steady 30 A.
- *Side effects:* longer dead time and new heat figures. The firmware's heat model reads these gate settings, so its limits may move too.
- *Source:* `vendor/moteus/fw/drv8323.h:246-290`, `fw/drv8323.cc:255-272`.
- *Type:* code reading and estimate. *Confidence:* medium. No published moteus edge or emission measurement was found.
- *Affects:* `topics/VIRTUALJOINT.md`.

**13. A private robot needs no radio approval in the US, but a sold one or a kit is different.**
- *Value:* no equipment authorisation if a device is not marketed, not built from a kit, and made in at most five units for personal use. The builder must still use good engineering practice.
- *Source:* [47 CFR 15.23][cfr], read through a page reader. Other countries were not checked. This is not legal advice.
- *Type:* regulation. *Confidence:* high for the text, low for how it treats a shared open design.
- *Affects:* `docs/independent-commercial/RECOMMENDATION.md`.

## Does this change the main advice?

**No. It slightly favours small bought drives at each joint,** because short motor wires were among the strongest free measures. It argues against one central box of drives with long motor cables.

**Against our advice:** we found no published emission test for moteus. A buyer who must pass a formal limit would have to pay for that test. A custom drive could choose its edges and add filter places, but nothing here shows that it would pass either.

## Contradictions with our pages

| File, line | It says | What the source says |
|---|---|---|
| `topics/STOPBOARD.md` 218 | Use shielded wire if a cable comes near the limit | **Incomplete.** It does not say how to join the shield. One end does almost nothing against magnetic pickup (finding 8) |
| `library/wiring/grounds.md` 33 | Frame joined to battery minus only through about 10 kΩ, or a direct bond | 10 kΩ gives noise no useful path. Consider a capacitor at each motor as well (findings 5, 6) |
| `library/wiring/REPORT.md` 89 | No source found for a resistor with a capacitor | **Still true.** Two more searches found none for a small battery drive |
| `topics/STOPBOARD.md` 70 | Brake "switched to an average of 8 V" | No frequency or edge time is given (finding 10) |
| `topics/STOPBOARD.md` 102 | Keep signal wires apart from battery wires | Right, but motor and brake wires belong in the same rule |

## Still unknown

- The edges, ringing and emissions of any moteus or ODrive S1. We found no published test.
- The M8325s winding-to-body capacitance, and whether its body conducts at the screws.
- Motor wire length in our joint.
- What 24 drives do together. Their noise may add, and all switch at nearly the same rate.
- Effects on radio, compass or Wi-Fi parts of a robot. One search found no controlled test.

*How we searched:* 17 web searches in English, on gate speed, cables, shields, ferrites, chassis capacitors, moteus and ODrive faults, and robots with radios. A missing result is not proof.

## Experiment cards

*Proposals only. Hardware steps need the owner's yes first.*

**1. What is the motor's body capacitance, and does the body conduct?**
- *Why:* it sets the capacitor in finding 6.
- *Method:* motor disconnected from everything. LCR meter from the three joined motor wires to the body, at 100 kHz. Ohmmeter between body and mounting screw.
- *By hand:* unknown. The Torino paper used 43 pF for its small motor. Ours is far larger.
- *Would change our minds:* over 10 nF, because the matching capacitor would exceed 1 µF.
- *Load:* hardware, unpowered. *Priority:* **high**.

**2. How much does each measure save on a real drive?**
- *Why:* every figure above comes from other hardware.
- *Method:* uncoupled motor behind a guard, nobody near it. Clamp a high-frequency current probe around all three motor wires, then around the supply pair. Compare: loose wires, tied wires, half length, ring, body bond. Change one thing at a time.
- *By hand:* half length or a ring should each give several dB between 10 and 100 MHz.
- *Would change our minds:* under 3 dB from every measure. Then look at the supply side first.
- *Load:* hardware, powered. *Priority:* medium, after the first bench joint is approved.

**3. Can brake switching look like health pulses?**
- *Why:* finding 10. The model leaves this wire out.
- *Method:* add a 24 V switched wire beside the health wire in `circuits.py`. Sweep 1 to 50 kHz and edges from 20 ns to 5 µs.
- *By hand:* the earlier model gives 0.44 V for three wires at 37.8 V. One wire at 24 V gives 0.44 ÷ 3 × 24 ÷ 37.8 = 0.09 V, far below 1.48 V.
- *Would change our minds:* over 0.5 V.
- *Load:* light. *Priority:* medium.

**4. Does a body capacitor calm the frame without upsetting the signals?**
- *Why:* it could settle the clash between the noise and ground pages.
- *Method:* circuit model of one phase group, motor capacitance, bond wire, capacitor, CAN pair, and a frame resistor of 470 Ω or 10 kΩ. Try 0, 10, 100 and 1,000 nF, with 10 and 100 mm of wire.
- *By hand:* 0.37 V of body movement with 100 nF and 1 nF.
- *Would change our minds:* ringing above 5 V with the short wire.
- *Load:* light. *Priority:* medium, after card 1.

## Sources opened

| Source | What we read |
|---|---|
| [TI SLVA714D][slva714] | Section 2.1.4, table 2-2 |
| [TI SLYP697][slyp697] | All text; slides 10 to 12, 23 and 25 by eye |
| [TI SSZT988][sszt988] | All; figures 2 and 3 by eye |
| [TI SLLA271][slla271] | All |
| [ST AN6017][an6017] | All text; graphs not read |
| [ST AN4694][an4694] | Sections 4.4.2 and 4.4.6 only. Asks for one ground reference, possibly at the chassis joint, and at least one ground layer |
| [Allegro AN296410][allegro] | Text of the advice and the test results |
| [Ljubljana, ERK 2023][lj] | Pages 17 to 23, in Slovenian, our translation |
| [Politecnico di Torino, 2020][polito] | All text. Simulation only |
| [NASA Langley, injection][nasa1] and [test cell, part 1][nasa2] | Tables I and II of the first; the start of the second |
| [KEMET ESD-R, 2013][kemet] | Pages 1 to 6 |
| [Vertiq noise tutorial][vertiq] | Through a page reader |
| [In Compliance, shields][armstrong] | Through a page reader |
| [Consulting-Specifying Engineer, Southwire test][cse] | Through a page reader |
| ODrive forum [5041][o5041], [6785][o6785], [8809][o8809] | Through a page reader |
| [47 CFR 15.23][cfr] | Through a page reader |
| moteus `drv8323.h`, `drv8323.cc`, `bldc_servo_structs.h`, x1 schematics and board file | Gate currents, switching rate, part values, R8 |

**Could not open:** Automation.com cable test, maxon cable article and Kollmorgen shield article (access refused); maxon EPOS4 hardware reference (no PDF returned); TI SLVA989A (no PDF returned); a TI forum thread on DRV8323 noise (refused); ODrive's ferrite shop page (too many requests); Clemson report CVEL-12-036 on motor drive capacitors (certificate error). The Clemson report is the best next read for finding 6.

[slva714]: https://www.ti.com/lit/pdf/slva714
[slyp697]: https://www.ti.com/lit/pdf/slyp697
[sszt988]: https://www.ti.com/lit/pdf/sszt988
[slla271]: https://www.ti.com/lit/pdf/slla271
[an6017]: https://www.st.com/resource/en/application_note/an6017-vnhd7008ay-and-vnhd7012ay-minimizing-electromagnetic-emissions-in--practical-circuit-designs-stmicroelectronics.pdf
[an4694]: https://www.st.com/resource/en/application_note/an4694-emc-design-guides-for-motor-control-applications-stmicroelectronics.pdf
[allegro]: https://www.allegromicro.com/-/media/files/application-notes/an296410-techniques-to-reduce-emi.pdf?sc_lang=en
[lj]: https://erk.fe.uni-lj.si/2023/papers/zan(razvoj_pogona).pdf
[polito]: https://iris.polito.it/retrieve/handle/11583/2834872/392580
[nasa1]: https://ntrs.nasa.gov/api/citations/20090030527/downloads/20090030527.pdf
[nasa2]: https://ntrs.nasa.gov/api/citations/20080021261/downloads/20080021261.pdf
[kemet]: https://www.farnell.com/datasheets/1760506.pdf
[vertiq]: https://iqmotion.readthedocs.io/en/latest/tutorials/motor_noise_debugging.html
[armstrong]: https://digital.incompliancemag.com/?p=33847
[cse]: https://www.csemag.com/articles/testing-shows-drive-to-motor-cables-significantly-influence-system-performance/
[o5041]: https://discourse.odriverobotics.com/t/odrive-causes-huge-electromagnetic-interference/5041
[o6785]: https://discourse.odriverobotics.com/t/axis-error-over-temp/6785
[o8809]: https://discourse.odriverobotics.com/t/shaft-voltage-breaking-the-usb-connection/8809
[cfr]: https://www.law.cornell.edu/cfr/text/47/15.23
