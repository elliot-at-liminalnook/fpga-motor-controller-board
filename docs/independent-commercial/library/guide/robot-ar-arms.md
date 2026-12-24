# Teardown: low-cost geared open arms (AR3/AR4, PAROL6, HELENE, Thor and similar)

**Copy how these arms are checked, not how they stop, and not their parts. The best measured builds return to a point within about 0.3 to 1 mm, but one that was also tested for accuracy missed the commanded point by 8.4 mm on average. A repeatability figure is taken from one direction, so it hides most gear play. Slipping hubs and wrong geometry files cause errors that a motor sensor cannot see. We found no holding brake on any of them.**

**Two cheap things we are missing:** a visible alignment mark on every joint, and joint limits stored in each drive.

Written 2026-12-23, challenged and corrected the same day. Everything measured here comes from other people's arms. Our own numbers are simulation or estimates.

How the sources were read: the AR3, LoCoBot and Miskolc papers as extracted text (LoCoBot and Miskolc only in the parts used). Other web pages and code were read through a fetch tool that extracts and summarises. Check a code line at its link before building on it.

## Words used

- **Repeatability**: how closely the arm returns to the same point. **Accuracy**: how close that point is to the one commanded.
- **Play** (backlash): free movement at the output while the motor stands still. 1° = 60 arcmin = 17.45 mrad.
- **Homing**: finding a known joint position after power-up, usually with a switch.
- **Witness mark**: a line across both halves of a joint. The halves line up only at one known angle.
- **Hand error** = angle in radians × distance to the hand. The project's hand distance is 0.4 m.

## Do these arms resemble our joints?

**Only at the low end.** They are 24 V or similar arms with stepper motors. A stepper holds its position when stopped and stalls when overloaded. Our joint has a servo motor at up to 37.8 V, a 17.3 N·m load, and up to 84 N·m on the gear in a simulated brake stop.

| Arm | Size of the loaded joint | How we got it |
|---|---|---|
| PAROL6, joint 2 | at most 13 N·m | 0.65 N·m motor rating × 20:1, before losses. [Drives page](https://docs.source-robotics.com/PAROL-docs/1.1/03-technical-data/drives-and-ratios/) |
| AR3, shoulder | about 11.7 N·m from the payload alone | 1.9 kg × 9.81 × 0.629 m. The arm's own weight is extra |
| Forte, shoulder pitch | 23.6 N·m | The paper's own calculation, not a test |
| HELENE | about 2.1 N·m from the payload alone | 0.5 kg × 9.81 × 0.432 m |
| Printed 25:1 cycloidal gear | 21.5 N·m, then its discs deformed | Measured by its builder: 43 N at 0.5 m |

So their **checks** carry over to 10 to 60 N·m. Their printed gears, set screws and stop circuits do not.

## What was measured

| Arm | Result | Conditions | Type and source |
|---|---|---|---|
| AR3, built by a research institute | 0.22 to 2.33 mm per joint | Each joint alone, mean + 3 standard deviations. Radius, load and number of repeats not given | Measured. [Purdon 2021](https://researchspace.csir.co.za/server/api/core/bitstreams/fca37749-8d61-447c-9495-efdb9dc494d4/content), Table II |
| HELENE | Repeatability 0.87 mm on average, 0.18 to 2.79. **Accuracy 8.4 mm on average, 4.9 to 12.1** | Coordinate measuring machine, 432 mm reach, 30 repetitions at three speeds | Measured. [Herbst 2025](https://mdpi.com/2813-6640/3/3/7), Tables 4 and 5 |
| LoCoBot (hobby-servo arm, for scale) | 0.33 to 0.58 mm | No load, 10 repeats, always coming from the home pose, motion capture | Measured. [PyRobot](https://arxiv.org/pdf/1906.08236), section 4.2, Table 2 |
| Forte (belts and cables) | 0.29 to 0.59 mm by speed, 0.467 on average | Dial indicator, 5 to 10 cycles per speed. The paper calls these "deviations" and does not add three of them | Measured. [Forte](https://arxiv.org/html/2507.15693v1), section V-A |
| ARMADA (10:1 drives, printed links) | 2.63 mm, mean + 3 standard deviations | Motion capture, 30 repeats | Measured. [ARMADA](https://arxiv.org/html/2502.16908), Table II |
| PAROL6 | 0.1 mm | No test method found | Maker's specification. [Specifications](https://docs.source-robotics.com/PAROL-docs/latest/03-technical-data/specifications/) |

These numbers do not rank the arms, because the methods differ.

## Five things to copy

### 1. Test a joint from both directions; a normal repeatability figure hides play

- **Claim.** The ISO 9283 repeatability test returns to a point from the **same direction**. The gear teeth then rest on the same side each time, so play mostly cancels.
- **Why it matters.** An arm can score 0.3 mm and still have several millimetres of free movement. A motor-side sensor misses it too: the AR3 builders found small play that the encoder did not detect.
- **Number.** Our model's middle value of 10 mrad is 4 mm at the hand. A same-direction test could show almost none of it.
- **When it fails.** Gravity can also hold the teeth on one side. Then even a two-direction test shows little until the load reverses.
- **Do not use the AR3 angles.** The paper turns 2.33 mm into 2.95°, and that into about ±30 mm at the hand. That needs a radius of only 2.33 ÷ 0.0515 = 45 mm, which the paper does not state. If the reading was taken at the 592 mm hand, the angle was 0.23°. At our 0.4 m the answer is anywhere from 1.6 to 21 mm.
- **Strength: strong** for the definition, **medium** for the lesson from this one arm.
- **Source.** ISO 9283 as quoted by [Robohub](https://robohub.org/measuring-position-repeatability-of-industrial-robots/) (we did not open the standard itself); [Purdon 2021](https://researchspace.csir.co.za/server/api/core/bitstreams/fca37749-8d61-447c-9495-efdb9dc494d4/content), sections II and III.
- **Check in under an hour.** Dial indicator at a known radius. 10 returns from one side, then 10 from the other. The gap between the two averages is mostly play plus friction twist.
- **Suits 10-60 N·m?** Yes.
- **Our project: followed on paper.** The [gear procedure](../procedures/gear.md) locks the input and loads the output both ways. Not carried out.

### 2. Put an absolute position sensor on the joint's own axle, and check it at every start

- **Claim.** An absolute sensor knows the angle at power-up. HELENE has one on every joint. On joints 1 to 5 the magnet is on the joint's printed axle. Joint 6 has no gear.
- **Number.** Offsets are stored once, and no homing is needed after start-up or a collision. The authors report about 500 hours of use by about 50 students. They give a resolution of 0.05°, which is 0.35 mm at 0.4 m.
- **Why it works.** The sensor sees the output, so play and a slipped hub before it are visible.
- **When it fails.** It does not make an accurate arm: HELENE still missed by 8.4 mm on average. The authors blame imperfect calibration and flex. A magnet that slips on its axle also gives a wrong angle.
- **Strength: medium to strong.** ARMADA supports it from the other side: its relative sensors need a manual start pose at every power-up, and the authors suggest absolute ones.
- **Source.** [Herbst 2025](https://mdpi.com/2813-6640/3/3/7), sections 2.1 to 2.3 and 5; [ARMADA](https://arxiv.org/html/2502.16908), section VI; moteus [dual encoder guide](https://github.com/mjbots/moteus/blob/main/docs/guides/dual-encoders.md).
- **Limit with moteus.** In the guide's first set-up, the output sensor only tells the drive which motor turn it is in. Fine position still comes from the motor sensor, "assuming low backlash". So play is not corrected. The guide's second set-up uses the output sensor for position.
- **Suits 10-60 N·m?** Yes.
- **Our project: followed, with a known hole.** The virtual joint has this sensor. If it slips by one motor turn (24°) while off, every guard passes, on 16 of 16 simulated machines, and the hand is up to 187 mm wrong ([virtual joint](../../topics/VIRTUALJOINT.md)). A paper [start check](../procedures/start-angle.md) would compare the sensor with its last stored value. It is not in the start list of [STOPBOARD](../../topics/STOPBOARD.md) yet.

### 3. Buy metal gearboxes with a stated play for the loaded joints

- **Claim.** PAROL6 uses bought planetary gearboxes on joints 2, 3 and 6. Its designer's earlier plastic gearboxes bent too much and were unreliable.
- **Number.** The designer's log says 10 to 15 arcmin of play. The current manual says **15 to 20**. At 0.4 m, 20 arcmin is 2.3 mm. A printed 25:1 cycloidal gear showed about 2 mm of free play at 150 mm, about 46 arcmin, and 5.5 to 6.5 mm under a larger force. A different printed planetary measured 34 arcmin when new.
- **Why it works.** Steel teeth hold their shape. HELENE's authors say plastic wear increases play over time.
- **When it fails.** "Metal" alone is not enough. The Miskolc paper lists one bought gearbox at 51 arcmin, worse than its printed one at 34.
- **Strength: medium.** Several builders agree on plastic. The PAROL6 figures are the maker's, not a test.
- **Source.** [PAROL6 mechanical log](https://hackaday.io/project/191860/log/222436-parol6-mechanical-structure); [PAROL6 drives](https://docs.source-robotics.com/PAROL-docs/1.1/03-technical-data/drives-and-ratios/); [Miskolc gearbox paper](https://web.uni-miskolc.hu/dms/docs/DMS_vol12_nr1_2022/04_Hrdlicka.pdf), text on assembly and Table 2 (its unit column says degrees; the text shows arcmin); [printed drive test](https://howtomechatronics.com/how-it-works/harmonic-vs-cycloidal-drive-designing-3d-printing-testing); [Herbst 2025](https://mdpi.com/2813-6640/3/3/7), section 2.1.
- **Suits 10-60 N·m?** The rule, yes. The parts, no: these are small gearboxes for small steppers. Printed gears are out, since one deformed near 21.5 N·m.
- **Our project: missed.** Our $100 kit gear has no stated play, stiffness or life. One forum user reports about 2° (120 arcmin, 14 mm at the hand) when new. That is outside our model's 2 to 30 mrad ([gears report](../gears/REPORT.md)). Either buy a gearbox with a stated play, or measure ours before trusting the model.

### 4. Put a witness mark on every joint and look at it at each start

- **Claim.** Compare the joint with a physical line that no sensor or program can move.
- **Number.** PAROL6 homes three times in a row and treats more than **1°** at the mark as a knock, a slip or a moved switch.
- **Why it works.** The mark is independent. It catches a slipped hub or magnet that the electronics believe.
- **When it fails.** One degree is 7 mm at 0.4 m, so it finds damage, not small errors. It needs a person or a camera. It cannot show a slipped **motor** magnet. Do not hide a large error with an offset: the AR4 driver says large ones usually mean a mechanical fault.
- **Strength: medium.** A maker's procedure, and long-standing practice; nobody published how often it catches a fault.
- **Source.** [PAROL6 homing check](https://docs.source-robotics.com/PAROL-docs/latest/07-maintenance/homing-check/); [AR4 ROS driver README](https://raw.githubusercontent.com/Annin-Robotics/ar4_ros_driver/main/README.md), joint offsets.
- **Suits 10-60 N·m?** Yes. Look from outside the arm's reach, with the arm on its rest.
- **Our project: missed.** The [service plan](../upkeep/service.md) marks screws, but we found no joint angle mark in our pages. A 1° mark would show our unnoticed 24° sensor slip at a glance. Cost: a scribed line.
- **Two-speed homing: not applicable.** AR4 firmware 8.2 approaches its switch at speed setting 25, backs off 700 steps at 5, and returns at 2 ([code](https://github.com/Annin-Robotics/ar4-hmi/blob/main/sketches/AR4_teensy41_sketch_v8.2/AR4_teensy41_sketch_v8.2.ino), `calibrateLimits`). It is good practice for switches. With an absolute joint sensor we need none, and a loaded joint should not move before its angle is known.

### 5. Bring joints up one at a time, and inspect on a fixed interval

- **Claim.** The AR3 team followed a simple order: power only; a small jog of each joint both ways; one-joint calibration with each switch tripped by hand first; then full calibration.
- **Number.** The jogs were about **5°**. PAROL6 inspects belts, couplers, switches, fan and printed parts monthly or every **50 hours**, and after any collision, fall or lost step. It tries the stop button before each session.
- **Why it works.** A wrong direction or a dead switch shows up in a small move of one joint.
- **When it fails.** At our scale 5° is 35 mm at the hand, and a wrong sign can run away before anyone reacts. Start with no arm fitted and a low current limit.
- **Do not copy the hand on the switch.** The AR3 team tripped switches by hand while the arm moved. Test ours with the joint unpowered.
- **Strength: medium.** Sensible and used, but nobody published how many faults it caught.
- **Source.** [Purdon 2021](https://researchspace.csir.co.za/server/api/core/bitstreams/fca37749-8d61-447c-9495-efdb9dc494d4/content), section II, "Integration and testing"; [PAROL6 maintenance](https://docs.source-robotics.com/PAROL-docs/latest/07-maintenance/).
- **Our project: followed on paper.** [FIRSTJOINT](../../topics/FIRSTJOINT.md) goes from a board without a motor, to a bare motor, to a small torque. The service plan inspects after 1, 10 and 50 hours.

## Three things to avoid

### 1. A stop button that only asks software to stop

- **PAROL6.** The board reads the button, but the PC software does the stopping. If the PC crashes, the arm can keep moving on its last command. When it works, the motors **stay on and hold the arm**. Cutting the supply is the hard stop, and then the arm falls, because it has **no brakes**.
- **AR4.** The button is read by the controller board, so the PC is not needed. In both firmwares it blocks new steps. We found no line that switches the motor drivers off.
- **Brakes.** The PAROL6 manual states none. HELENE, Forte, ARMADA and the Thor and Faze4 READMEs do not mention any. Silence is not proof.
- **A second trap, from reading the code.** The AR4 input uses a pull-up resistor and treats LOW as pressed. So a broken or unplugged button wire reads as "not pressed". This is our inference and was not tested on an arm.
- **Do instead.** Use a normally closed button circuit, so a broken wire means stop. Do not only cut the power: at 17.3 N·m the arm falls until the brake grips. By hand, with 0.18 kg·m² of arm plus about 0.13 of motor seen through the gear, that is 17.3 ÷ 0.31 = 56 rad/s². In 32 ms it drops ½ × 56 × 0.032² = 0.029 rad, or 11 mm, from rest. A healthy drive should slow the arm while the brake closes.
- **Confidence: high** for PAROL6 (its own manual), **medium** for AR4 (code reading only).
- **Source.** [PAROL6 emergency stop](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/emergency-stop/) and [specifications](https://docs.source-robotics.com/PAROL-docs/latest/03-technical-data/specifications/); [AR4 ROS firmware](https://raw.githubusercontent.com/Annin-Robotics/ar4_ros_driver/main/annin_ar4_firmware/AR4_teensy/AR4_teensy.ino), `estopPressed`, `safeRun`; AR4 firmware 8.2, `EstopProg`.
- **Our project: followed on paper.** [STOPBOARD](../../topics/STOPBOARD.md) uses two normally closed contacts, and its planned stop slows the arm while the brake closes.

### 2. Set screws and thin printed mounts in the torque path

- **What broke on the AR3.** Set screws slipped on the motor shafts; the authors suspect missing threadlocker. A printed motor mount bent under chain tension. It had **25%** infill where the manual asks for at least 50%. Plastic threads wore. Off-centre sprockets upset the chain tension.
- **What changed.** The AR3 design moved from that sprocket to a belt pulley. The builders used through keyways.
- **It is not one bad build.** PAROL6's manual says vibration loosens set screws, and the motor can then turn without moving the joint. It asks for medium threadlocker on metal joints, then **24 hours** without motion. It says to keep threadlocker off printed parts.
- **A motor sensor may not save you.** AR4 firmware compares motor steps with the encoder and flags a gap of 50 steps. At its default 88.888 steps per degree for joint 1, that is 0.56°, or 3.9 mm at 0.4 m. If the encoder is on the motor, a slipped hub after it creates no gap at all.
- **At our size threadlocker is not the cure.** An 84 N·m brake stop is 5.6 N·m on the 8 mm motor shaft, or 1,400 N at its surface. Use a key, a clamp or one solid part ([failure page](../gears/failure.md)).
- **Confidence: high.** Two independent sources describe the same fault.
- **Source.** [Purdon 2021](https://researchspace.csir.co.za/server/api/core/bitstreams/fca37749-8d61-447c-9495-efdb9dc494d4/content), section II; [PAROL6 couplers](https://docs.source-robotics.com/PAROL-docs/latest/07-maintenance/couplers/); [AR4 firmware 8.2](https://raw.githubusercontent.com/Annin-Robotics/ar4-hmi/main/sketches/AR4_teensy41_sketch_v8.2/AR4_teensy41_sketch_v8.2.ino), `checkEncoders`.
- **Our project: decided, not drawn.** The failure page already bans set screws. The flanged shaft and the brake hub do not exist as drawings ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)).

### 3. The same limits and dimensions typed into several programs

- **What went wrong.** PAROL6's firmware, PC program and Python library still carry the **joint limits** of an earlier model. The PC program and the Python library also carry its **dimensions**.
- **Number.** Hand positions are off by up to about **0.65 mm**. In the Python library, tool offsets put the tool point up to about **14 mm** from the documented model. Two of its tools also disagree about which way the tool axis points.
- **Why it matters more for us.** With 24 joints and two limits each, one hand-copied set is 48 numbers.
- **Do instead.** Keep one robot description file. Generate the drive limits, the simulation and the PC limits from it. Read the limits back from each drive at start-up, and refuse to run if they differ.
- **Confidence: high.** The project lists these faults itself, all still open.
- **Source.** [PAROL6 known issues](https://docs.source-robotics.com/PAROL-docs/latest/08-troubleshooting/known-issues/), KI-1, KI-2, KI-10 and KI-11.
- **Suits 10-60 N·m?** Yes.
- **Our project: half followed, one gap.** The simulation's robot file carries each joint's low and high limit, and the robot computer's program uses them. But the drive has its own pair, `servopos.position_min` and `position_max`, and our [recommended settings list](../../topics/PACKAGE.md) does not mention them. The drive arrives with ±0.01 turn, so it will refuse to work at first. The easy fix is `nan`, which means **no limit in the drive at all**.
- **Proposed.** Add the pair to the settings list, generated from the robot file. Mind the units: that list works in motor turns, so 1° at a 15:1 joint is 15 ÷ 360 = 0.042 turn. The limit is only right if the start angle is right. It catches an order beyond the joint's range, not a slow drift inside it.

## Smaller points

- **Wiring.** HELENE daisy-chains its joint boards with four wires: two for CAN (the shared data bus) and two for 24 V. Fine at its size. *Not applicable* to our heavy joints: our estimate for a two-joint heavy branch peaks at 77 A.
- **Control box.** The AR3 builders found theirs cluttered and hard to troubleshoot. (Purdon 2021, section II.)
- **Supply.** ARMADA puts diodes between its 24 V supplies and the drives, to block energy coming back from the motors. That protects the supply. It does not absorb the energy. *Do not copy* on a battery without a clamp, the resistor that burns returned energy: the voltage has nowhere to go but up. Our design lets energy return to the battery and adds a clamp. ([ARMADA](https://arxiv.org/html/2502.16908), section III-A1.)
- **Torque.** ARMADA found the vendor's current-to-torque data inaccurate, and made its own map with a fixture and a scale. *Followed on paper:* our bench plan checks torque with known weights. (Section III-A2.)
- **Position in the workspace matters.** HELENE's repeatability went from 0.18 mm to 2.79 mm between poses. Test stretched out as well as folded.
- **Simulation.** We found no published comparison of the AR4 or PAROL6 simulation models with the real arm.
- **Battery.** The arms whose supply we could identify run from the mains. They teach us nothing about battery protection.

## Licences

| Project | Licence | Can an open robot reuse it? |
|---|---|---|
| AR4 control program and firmware | [Custom, non-commercial](https://raw.githubusercontent.com/Annin-Robotics/ar4-hmi/main/LICENSE.txt) | Not in a project that allows commercial use |
| AR4 CAD | Same file, section 2 | **No.** Redistribution is prohibited |
| AR4 ROS driver | [MIT](https://github.com/Annin-Robotics/ar4_ros_driver) | Yes, with the notice kept |
| PAROL6 | [CERN-OHL-S-2.0 hardware, GPL-3.0 firmware](https://raw.githubusercontent.com/Source-Robotics/PAROL6-Desktop-robot-arm/main/README.md). All GPL-3.0 before 4 November 2026 | Yes, if changes stay under the same terms |
| Faze4 (printed cycloidal gears) | [CERN-OHL-S-2.0](https://github.com/PCrnjak/Faze4-Robotic-arm). MIT before 24 September 2025 | Same condition |
| Thor | [CC-BY-SA-4.0](https://github.com/AngelLM/Thor) | Yes, with credit and the same licence |
| HELENE, Forte, ARMADA | The papers are CC BY 4.0. We found no licence for the design files | Ask, or treat as unverified |

## What they did not publish

- **Play per joint of a finished arm, new and after use.** No source we opened gives it. Forte, ARMADA and Faze4 claim low play without a number.
- **Wear against hours.** HELENE's 500 hours has no before-and-after measurement.
- **Stop time, stop distance or fall distance.** None found.
- **Brake choice or brake test.** None found.
- **Accuracy before and after calibration.** No such pair found for these arms.
- **Joint stiffness and motor temperature.** The AR3 paper says only that the joint 4 motor gets extremely hot.
- **How the 0.2 mm (AR3) and 0.1 mm (PAROL6) claims were measured.** The AR3 authors note that the maker cites no standard.
- **Thor's repeatability.** Its README has none. A 2020 validation paper exists, but we could not open it.

Not opened, so **unverified**: an earlier search result quoted AR4 repeatability of 0.273 mm unloaded and 0.682 mm loaded. A second search for those numbers did not find the paper. Do not use them. Searches used the arm names with repeatability, backlash, calibration, laser tracker and ISO 9283.

## Experiment card: how much play does a same-direction test hide?

- **Question.** On our own gear, how far apart are the one-direction and two-direction results?
- **Why it matters.** Published arm figures are nearly all one-direction. If the gap is large, none of them can be compared with our model.
- **Method.** Not before the [gear procedure](../procedures/gear.md) is approved for use, which it is not yet. Then use its rig and safety steps: no motor power, input locked, output loaded both ways. Then return to one load 10 times from above and 10 times from below. Repeat after 50 hours of running. Paint a line across hub and shaft.
- **Expected by hand.** Model middle: 0.010 × 400 mm = 4 mm between the two groups. Reported kit gear: 0.035 × 400 = 14 mm. Twist at 5 N·m: 5 ÷ 1,060 N·m/rad = 4.7 mrad, or 1.9 mm each way, using the kit shaft's upper limit.
- **What would change our minds.** A gap above 12 mm (30 mrad, the top of the model's range), or any shift of the paint line.
- **Load.** Hardware, unpowered. **Priority: high**, before any tuning.

## Changed after challenge

| Before | Now | Why |
|---|---|---|
| A repeatability spread "mixes play, hubs, flex" | It is a same-direction test, so it mostly **hides** play | ISO 9283 definition, also stated in the AR3 paper |
| AR3 base joint: 2.95°, "21 mm at our 0.4 m" | Withdrawn as a number. 1.6 to 21 mm, depending on an unstated radius | The paper's own millimetres and degrees imply a 45 mm radius |
| Forte's 0.467 mm is one standard deviation, so 1.4 mm for three | An average of "deviations" that the paper does not define | The multiplication was ours, not the paper's |
| PAROL6 play 10 to 15 arcmin, joints 2 and 3 | 15 to 20 arcmin in the current manual, joints 2, 3 and 6 | Newer source from the same maker |
| Published play "gives no reason to change" our model | Our own kit gear is reported at 35 mrad, outside the model | The library's gears report |
| PAROL6 stop: "cutting the supply does stop it" only | Pressing the button keeps the motors holding the arm | The manual's stop page |
| "Cut power and close the brake" | Slow the arm while the brake closes, if the drive is healthy | Our 11 mm hand calculation |
| Two-speed homing as a thing to copy | Not applicable. The witness mark is the part to copy | We plan absolute joint sensors |
| Hand on the limit switch, 5° jogs | Marked as unsafe at our size | 35 mm at the hand, and more torque |
| PAROL6 firmware carries old limits "or dimensions" | Firmware: limits only. PC program and Python library: both | KI-1 against KI-2 and KI-10 |
| No comparison with our files | Followed, missed or not applicable at each item, and a size check | The task |

**Not rechecked:** the PAROL6 simulation models and the Forte and ARMADA play wording. The AR4 firmware was read only up to about four fifths of the file.
