# Ground shift between 24 drives and the computer: keep plain CAN FD, and guard the minus wire instead

> **Later checks changed some proposals on this page.** Where they differ, [SECOND](SECOND.md) and [REPORT](REPORT.md) win. Keep the CAN ground wire until the open-minus test, so change 1 below is not adopted. An open minus without a CAN ground does end the health pulses in some cases.

**Keep plain CAN FD on the robot. In normal work our grounds should differ by about half a volt, and the drives' bus chips accept several volts.** By hand, the worst normal shift is 0.50 V on a heavy branch, or 1.0 V between two limbs. The receivers work to ±12 V.

**The real danger is a drive whose power minus wire opens or loosens.** Its current then returns through the thin ground wire in the CAN cable, or through our stop board's signal wires. By hand the bus keeps working, so nobody is told while a small connector overheats.

**Isolation does not cure that.** One isolator at the computer protects the computer. The six drives on a limb still share one bus and one battery minus.

**Our stop board study gets this fault wrong.** It assumes a drive with an open minus is without power. On a moteus with the CAN ground wire fitted, that is false.

Written 2026-12-23. Our numbers are hand estimates. We built and measured nothing.

## Terms

- **Ground shift:** the voltage between two points that are both called "ground", caused by current in the wire between them.
- **Common mode:** the voltage both CAN wires share, seen from the receiving chip's own ground. A ground shift adds to it directly.
- **Isolated:** signals cross a gap with no metal path, so the two grounds may differ.
- **Ground loop:** two ground paths between the same two boards. The current splits between them.
- **Star point:** the one place where all the minus wires meet.
- **Bond:** a deliberate connection from the metal frame to battery minus.
- **PTC:** a resistor that heats up and nearly blocks when too much current flows. It resets when cool.

## What it would change in our design

These are proposals.

1. **Leave pin 3 (ground) out of the CAN cables between drives,** as long as every drive on that bus shares one battery minus. Connect CAN high and low only. Two sources advise this for a shared battery (findings 8 and 9). TI and the ODrive guide prefer a ground wire (finding 7), so test it first (card 1).
2. **Never put a fuse, switch or contactor in a minus wire.** Our branch switch is already in the plus wire. Keep it there.
3. **Measure each drive's ground from the stop board.** The board already has 10 Ω in the lead ground. Reading the voltage across it costs one analog input per joint. A healthy joint should show under about 0.5 V. An open minus should show over 1 V, even at idle.
4. **Raise the stop wire's 100 Ω at the drive to about 1 kΩ.** That wire sits low all the time the robot runs, so it takes the full ground shift (hand sum F).
5. **Feed the computer from the star point,** not from the end of a limb's cable.
6. **On the bench, isolate the laptop's USB.** The maker's own CAN adapter does not (finding 6).
7. **Keep the frame off battery minus, except through one resistor that we measure.** 10 kΩ is our first guess. A direct bond is the other valid choice (finding 12).
8. **Do not use the r4.11 where a minus wire can open.** Its bus pins are rated ±14 V and the battery is 37.8 V.

## Hand sums

**Inputs.** Copper 1.72 × 10⁻⁸ Ω·m at 20 °C, plus 0.393 % per °C. Branch peaks 77 A and 23 A, wire 5.26 and 2.08 mm², all from [SHORT](../../topics/SHORT.md). **We assume** 1 m from star point to drive and two power contacts in the minus wire. Each contact is at most 1.2 mΩ when new (Amass XT60W-M and XT90PW-M sheets).

**A. Normal peak shift**

| Branch | Wire, 1 m | Two contacts | Sum at 20 °C | Copper at 80 °C |
|---|---:|---:|---:|---:|
| Heavy, 77 A | 3.27 mΩ × 77 A = 0.25 V | 2.4 mΩ × 77 A = 0.18 V | 0.44 V | **0.50 V** |
| Arm, 23 A | 8.27 mΩ × 23 A = 0.19 V | 2.4 mΩ × 23 A = 0.06 V | 0.25 V | 0.29 V |

- **Two limbs, one driving and one braking:** 0.50 + 0.50 = 1.0 V, if braking current is as large as driving current.
- **Holding still:** 1.5 × (14.1 A)² × 26.4 mΩ = 7.9 W, or 0.21 A from the battery. The shift is then about 1 mV.

**B. Room on the bus**

- A CAN wire is at most 4.5 V above its sender's ground (ISO figure, quoted in ST AN6590 p. 6).
- Room left: 12 − 4.5 = **7.5 V**, against 1.0 V needed.

**C. Current in a CAN ground wire, everything healthy**

- Assume 1 m of 24 AWG (0.205 mm²): 84 mΩ. Four small contacts at 10 mΩ: 40 mΩ. Total 124 mΩ. The 10 mΩ is the JST PH figure for new contacts.
- 0.44 V / 0.124 Ω = **3.5 A** at the heavy peak, in a signal wire. While holding still it is about 10 mA.

**D. Minus wire open, CAN ground fitted**

- One heavy joint at its share of the peak: 77 / 2 = 38.5 A.
- Shift: 38.5 × 0.124 = 4.8 V. That is under the 7.5 V limit, so **messages still pass**.
- Heat in each 10 mΩ contact: 38.5² × 0.010 = 15 W.
- The wire heats at about 176 °C per second, so a 0.2 s peak adds about 35 °C. A short move survives and hides the fault.
- The 10 Ω in our lead ground carries only 0.124 / 10.124 = 1.2 % of the current. **It does not burn first, as intended.**

**E. Minus wire open, no CAN ground wire, stop board fitted**

- The 10 Ω lead ground is now the main return path.
- An idle drive taking 5 W (assumed) draws 0.13 A. The shift is 1.3 V and the resistor makes 0.18 W. **The drive keeps running.**
- The most power that can pass 10 Ω is 37.8² / (4 × 10) = 36 W. When the motor needs more, the drive's supply collapses.
- Its ground then rises toward 37.8 V. If the board holds a signal wire low, (37.8 − 0.7) / 100 Ω = 0.37 A flows out of the processor pin. The limit is 5 mA (ST DS12288 p. 83).

**F. Our stop signals under a normal shift**

- **Reset lead, drive braking:** the drive's ground sits below the board's. Low must stay under 0.99 V and the 100 Ω adds 0.013 V. So **0.97 V** of shift is allowed, against 0.50 V.
- **Stop wire, drive pulling hard:** the drive's ground sits above the board's, so its pin is pulled up to 0.50 V below its own ground. The sheet's voltage limit is 0.3 V below. The current is at most 0.50 / 100 = 5 mA, exactly the limit. With 1 kΩ it is 0.5 mA.

**G. A shorted drive, before the branch switch opens**

- If half of the cable's inductance is in the minus wire, that drive's ground jumps by about 37.8 / 2 = 19 V.
- With 0.5 µH in all, 180 A is reached after 0.5 × 180 / 37.8 = 2.4 µs. The switch adds up to 1.6 µs. Total 4 µs, or 20 bits at 5 Mbit/s.
- So expect a lost message. 19 V is inside the TCAN1057A's ±58 V and **outside the r4.11's ±14 V**.

## Findings

**1. The drives' bus chips accept far more than our normal shift.**
- Value: receivers work at ±12 V common mode. Pins survive ±58 V.
- Source: [TI TCAN1057A-Q1, SLLSFM8C](https://www.ti.com/lit/ds/symlink/tcan1057a-q1.pdf), p. 8 and p. 5. The x1 and n1 schematics name the TCAN1057A (`hw/x1/can.kicad_sch`, `hw/n1/moteus_n1.sch`).
- Type: maker's specification, code reading. Confidence: high.
- Affects: PACKAGE, STOPBOARD.

**2. The r4.11's chip works to ±12 V but survives only ±14 V.**
- Source: [TI TCAN337G, SLLSEQ7F](https://www.ti.com/lit/ds/symlink/tcan337g.pdf), p. 8 and p. 5. [Revisions](../field/revisions.md) lists this family on the r4.11.
- Type: maker's specification. Confidence: high.
- Affects: PACKAGE, WATCHER.

**3. Our stop board's chip has more room than the drives' chips.**
- Value: the TCAN1042HGV works at ±30 V common mode and survives ±70 V.
- Source: [TI TCAN1042HGV-Q1, SLLSES9D](https://www.ti.com/lit/ds/symlink/tcan1042hgv-q1.pdf), p. 11 and p. 6.
- Type: maker's specification. Confidence: high.
- Affects: STOPBOARD. Keep this part.

**4. TI's test for isolation is a shift larger than the receiver's range.**
- Value: isolate when ground differences exceed the supported common mode, ±12 V in the 2016 standard. TI names long cables and motor drives as causes.
- Source: [TI SLLA486C](https://ti.com/lit/pdf/slla486), section 1.
- Type: maker's guidance. TI sells isolators. Confidence: high.
- Meaning: by hand sums A and B we are well inside, so this rule does not call for isolation.

**5. Losing one minus wire puts battery voltage on the bus. A chip maker measured it.**
- Value: with a 48 V battery, a module that lost its ground pulled both CAN wires up toward 48 V. The path runs through the capacitor in the bus end resistors. It lasts until the module's own supply runs down. In one test with 10,000 µF, a clamp conducted for 12 s.
- Source: [ST AN6590, Rev 1, September 2026](https://www.st.com/resource/en/application_note/an6590-48-v-ground-loss-12-v-can-transceiver-protection-stmicroelectronics.pdf), pp. 2–3 and 7–8. ST says ground loss is test 12 of ISO 21780.
- Type: measured by the maker, on its own setup. Confidence: high for the effect, medium for our boards.
- Meaning: at 37.8 V the pins of an x1, n1 or our stop board should survive. The bus will probably stop for the whole limb, because 37.8 V is far over ±12 V. An r4.11 may die.
- ST's cure is a clamp across that capacitor. ST says a patent is pending.

**6. The moteus side has no isolation, and its CAN ground pin is its power ground.**
- Value: pin 3 of both CAN sockets joins the board's GND net on the r4.11 and n1. The x1 board file shows the same for the socket we checked. The maker says of its USB adapter that "the ground connection is not isolated from USB".
- Source: `hw/controller/r4.11/controller.sch:8412`, `hw/n1/moteus_n1.sch:12676`, `hw/x1/moteus_x1.kicad_pcb`; [mjcanfd-usb-1x page](https://mjbots.com/products/mjcanfd-usb-1x). The [pi3hat reference](https://raw.githubusercontent.com/mjbots/pi3hat/master/docs/reference.md) also puts ground on pin 3 and does not mention isolation.
- Type: code reading, maker's statement. Confidence: high.
- Meaning: a full three-wire daisy chain makes a ground loop at every drive.
- The page calls ±58 V the "common mode range". We read that as survival, not as working range. The adapter's chip is unverified.

**7. The advice on a CAN ground wire conflicts.**
- **For it:** TI calls a third ground wire best practice in noisy systems (SLLA486C, section 7). The same section says two wires work while common mode stays in range.
- **For it, but not through the drive:** the [ODrive CAN guide](https://docs.odriverobotics.com/v/latest/guides/can-guide.html) ties CAN ground to battery minus at the star point. On the S1 and Micro, the ground pin joins only the two CAN sockets and not the drive. That avoids the loop a moteus makes.
- **Against it:** findings 8 and 9.
- Type: makers' guidance. Confidence: high that they differ.
- Our reading: with one shared battery minus, the reference already exists. The extra wire mostly adds a hidden return path.

**8. VESC users report dead CAN chips on two drives with one battery.**
- Value: one user reported in May 2021 that both CAN chips failed, and in June that one side's minus had come loose. A post of 2018 advises connecting only CAN high and low.
- Source: [VESC forum, node 80](https://forum.vesc-project.com/node/80), posts of 2018-09-17, 2021-05-30 and 2021-06-07. A post of 2017-07-05 says drives on one battery differ in voltage under load, and that CAN tolerates more of this than other inputs do.
- Type: user reports, read through a page converter. Confidence: medium. We believe the 2021 posts describe one case. The cause was not proved.
- Affects: STOPBOARD, PACKAGE.

**9. ODrive users report the same pattern.**
- Value: one user counted over 20 lost drives in 8 months, 5 of them during CAN work, with burns near the CAN chip. The computer ran from a separate mains adapter. Responders suspected a missing minus that left the CAN chip as the only ground path.
- Source: [thread 7959](https://discourse.odriverobotics.com/t/can-bus-trouble/7959), October 2021. In [thread 9043](https://discourse.odriverobotics.com/t/isolated-can-bus-layout-with-6xodrives-and-2xbatteries/9043) a member tells a 12-motor quadruped builder to join the battery minus wires and leave CAN grounds open, but the next reply, from the person asked for a second view, says to join all logic grounds at one point. (Corrected.)
- Type: user reports. Confidence: medium that it happens, low on cause. That user also swapped cables under power.

**10. USB is hurt too, when mains equipment joins in.**
- Value: one ODrive user's USB plug melted. The drive's ground lead was poorly connected, so current returned through a mains-powered computer.
- Source: [thread 10795](https://discourse.odriverobotics.com/t/usb-connection-issues-usb-fire/10795), September 2023. The [ODrive adapter sheet](https://docs.odriverobotics.com/v/latest/hardware/usb-can-datasheet.html) puts a 500 mA PTC in its ground wire and asks for a USB isolator or a separate ground tie.
- Type: user report, maker's specification. Confidence: medium.
- Affects: the bench procedures.

**11. A car maker's study shows how hidden a poor ground is.**
- Value: with up to about 1 Ω in its ground, a car module looked normal. As the resistance grew it kept sending, at a raised voltage. It fell silent somewhere near 10 kΩ. The other modules could still talk.
- Source: [Du and others, General Motors, IJPHM](https://papers.phmsociety.org/index.php/ijphm/article/download/3128/2066), sections 2 and 5.2, Figure 16.
- Type: measured on 12 V car modules. They draw far less than a motor drive. Confidence: high for cars, medium for us.
- Meaning: raised bus voltage while one drive sends is a usable warning. "Messages arrive" proves nothing about the ground.
- **Against finding 5:** here the healthy modules kept talking after a full ground loss. These were 12 V systems, so the voltage was lower.

**12. Student robots at this scale keep the frame apart from the battery.**
- Value: the 2026 FRC inspection list asks for over 120 Ω between either battery post and the frame. FTC allows one grounding strap to the frame, with a resistor that limits current if a live wire touches it.
- Source: [2026 FRC checklist](https://firstfrc.blob.core.windows.net/frc2026/Manual/2026FRCInspectionChecklist.pdf), rule R611; [FTC static guide](https://ftc-docs.firstinspires.org/hardware_and_software_configuration/configuring/managing_esd/managing-esd.html). FRC's [CAN wiring page](https://frcdocs.wpilib.org/en/latest/docs/hardware/hardware-basics/can-wiring-basics.html) shows two wires and mentions no ground.
- Type: competition rules. Confidence: high for the rules. They run at 12 V.
- **The other choice:** drive maker [Vertiq](https://iqmotion.readthedocs.io/en/latest/tutorials/motor_noise_debugging.html) bonds motor bodies to power ground, because that removed motor noise from CAN in its bench test. It advises a fuse or PTC in that path, but shows no test with one. So a floating frame may cost us noise.

**13. An isolator would not slow the bus.**
- Value: the ISO1042 needs at most 215 ns there and back, against 210 ns for the TCAN1057A, at normal logic voltages. It works at ±30 V common mode and passes 5 Mbit/s.
- Source: [TI ISO1042, SLLSF09F](https://www.ti.com/lit/ds/symlink/iso1042.pdf), pp. 1, 10 and 11; TCAN1057A-Q1 p. 9.
- Type: maker's specification. Confidence: high.
- Meaning: the cost is a chip and an isolated 5 V supply per bus. It is a fair later addition at the computer. It is no substitute for a sound minus wire.

## Contradictions with our pages

| File, line | It says | What we found |
|---|---|---|
| `topics/STOPBOARD.md` 98, and `studies/stopspec/walk.py` 165 | An open drive minus keeps the full stop and is noticed at once. The code treats the drive as unpowered | False if the CAN ground or the lead ground is connected (sums D and E). The drive runs on, and no rule we read would report it. Its pins are then at risk |
| `topics/STOPBOARD.md` 84–100 | Every wire was broken four ways | The CAN ground wire is not in the list. "Bus wire" is one entry |
| `topics/STOPBOARD.md` 67 | The 10 Ω burns before the drive's plug does | Not if a CAN ground wire runs beside it. It then gets about 1 % of the current |
| `topics/STOPBOARD.md` 109 | No pin sees an open lead ground | Reading the 10 Ω resistor might show it: the reading would no longer follow the load |
| `topics/RESETSTOP.md` 111 | About 1 V of shift can defeat the reset | Confirmed: 0.97 V by hand. Our normal worst is 0.50 V, so there is about 2 times to spare |
| `library/procedures/current-noise-REVIEW.md` 116 | It is unknown whether the CAN adapter is isolated | The mjcanfd-usb-1x is not. Its maker says so |
| `library/failures/part-01.md` 162 | Decide whether the frame joins battery minus | Still open. We suggest one measured resistor |

## What remains unknown

- **Any measured ground shift inside a legged or humanoid robot.** Three web searches for papers, theses and named robots found none.
- **Any moteus damage traced to a ground fault.** Two searches found none. We did not read the maker's chat server or go through its issue list.
- **Real cable lengths and routing.** All sums scale with our 1 m.
- **Contacts after wear.** 1.2 mΩ is for new contacts. See [wear](wear.md).
- **JST PH contacts after wear.** The [sheet](https://cdn.sparkfun.com/assets/0/e/f/7/2/ePH.pdf) gives 2 A with 24 AWG and 10 mΩ when new.
- **How a moteus behaves when its ground rises slowly.** It may reset, fault or be damaged.
- **An open minus while the joint is being driven by its load.** The motor can then feed the drive ([WATCHER](../../topics/WATCHER.md), line 122, for the plus wire). We did not work this out.
- **Whether two-wire CAN is quiet enough at 5 Mbit/s here.** See [noise](noise.md) for coupling.
- **Whether the x1's mounting screws touch its ground.** Its corner mount parts show no copper pad in the board file. Check with a meter.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**Card 1. Does two-wire CAN work as well as three-wire?**
- Why: it decides change 1.
- Method: two drives, one battery or supply, motors with bare shafts, current-limited. Count bus errors for an hour each way at 5 Mbit/s. Measure current in the ground wire with a clamp meter.
- By hand: no errors either way. Ground wire current is a few per cent of the supply current.
- Would change our minds: more errors with two wires.
- Load: hardware. Priority: 1.

**Card 2. Does reading the 10 Ω resistor reveal an open minus?**
- Why: this fault is silent today.
- Method: an electronic load stands in for the drive. Put the 10 Ω path beside a good minus, then open the minus. Repeat with a 124 mΩ path in parallel.
- By hand: 5 W idle gives 1.3 V through 10 Ω, but only 16 mV with the CAN ground fitted.
- Would change our minds: healthy peaks above 1 V, or an open minus below 0.8 V. The second case shows that change 3 needs change 1.
- Load: hardware, no motor. Priority: 1.

**Card 3. Correct the stop board walk.**
- Why: the published count rests on a wrong assumption.
- Method: add "CAN ground" to the wire list. Let an open minus leave the drive powered when either ground path exists. Count again.
- By hand: "drive supply minus, open" moves from "noticed at once" to "never noticed", until a pin fails.
- Would change our minds: a rule we already have catches it.
- Load: light. Priority: 1.

**Card 4. What happens to the bus when one drive's ground is lost?**
- Why: findings 5 and 11 differ on whether the others can still talk.
- Method: circuit simulation of six bus chips, end resistors with 4.7 nF, and one chip whose ground rises to 37.8 V. Use the makers' models if their licences allow.
- By hand: the bus rises toward 37.8 V, and all six joints lose messages until that drive's capacitors are empty.
- Would change our minds: the other five stay within ±12 V.
- Load: light. Priority: 2.

**Card 5. How large is the shift on a real branch?**
- Why: sum A assumes length and contacts.
- Method: use the planned cable and connectors with a dummy load, no drive. Pass 10, 20 and 40 A and measure star point to far end. Repeat after flexing and re-plugging.
- By hand: 5.7 mV per amp for the heavy cable, so 0.23 V at 40 A.
- Would change our minds: over 12 mV per amp. The heavy peak would then pass 0.9 V and use up the reset lead's room.
- Load: hardware. Priority: 2.

## Sources

**Opened as documents, relevant pages read**

| Source | What we read |
|---|---|
| ST AN6590 Rev 1 | All sections: ground loss, clamp, measurements |
| TI SLLA486C | Sections 1, 5 and 7 |
| TI TCAN1057A-Q1, TCAN337G, TCAN1042HGV-Q1, ISO1042 | Limits, common mode, delays |
| ST DS12288 (STM32G474) | Pin voltage and injected current tables |
| Du and others, IJPHM | Sections 2, 5.1 and 5.2, in extracts |
| Amass XT60W-M and XT90PW-M sheets | Contact resistance and current |
| 2026 FRC inspection checklist | Electrical section |
| moteus r4.11, n1 and x1 board files; `docs/guides/electrical-setup.md` | CAN socket nets, chip names, daisy chain advice |

**Read through a page converter, so wording may be lost**

- ODrive: ground loop article, CAN guide, USB-CAN sheet, S1 and Pro sheets.
- ODrive forum threads 5856, 6056, 7959, 9043, 10795, 11370, 13642, 13693 and 14117.
- VESC forum node 80. Vertiq noise tutorial. FTC static guide. FRC CAN wiring page.
- mjbots mjcanfd-usb-1x page and pi3hat reference.
- Roboteq articles on ground loops and on CAN limits. The second gives ±12 V as an absolute limit for its products.
- Duet3D forum post 283789: a CAN chip lost between two floating supplies, by the user's own diagnosis.

**Could not open**

- endless-sphere thread 69381, "damage of vescs connected by can bus" (access refused).
- electric-skateboard.builders threads 49818 and 70441 (no connection).
- TI forum threads 1481840 and 1029925 (refused).
- JST's own copy of the PH sheet. We later read it on a parts seller's server.
- ISO 11898-2 and ISO 21780. We quote them only through ST and TI.
