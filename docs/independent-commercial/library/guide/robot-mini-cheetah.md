# MIT Mini Cheetah class: what to copy, what to avoid

**Copy the habits, not the parts: simulate the voltage limit, check signs with little torque, count bus time, limit current by winding heat, and finish one joint before repeating it. Do not copy its limp stop or its drive. The stop would drop a loaded arm. The drive's recommended supply ends at 35 V, and our battery is 37.8 V when full.**

*Read 2026-12-23, then challenged the same day. Nothing here was run or measured by us.*

## Against our project

| Lesson | Suits 10 to 60 N·m at 38 V? | Our files |
|---|---|---|
| Voltage and speed limits in the simulator | Yes, with our own motor's numbers | **Followed.** `PACKAGE.md` sizes on a 24.8 V sagging battery |
| Weak first move | The idea yes. Its 5 N·m/rad no | **Followed, in a better form.** `BENCHDAY.md` tests against a closed brake first |
| Three joints per classic CAN bus | Not applicable: moteus uses faster CAN FD | **Followed as a method.** `FLEET.md` counts its own bus times |
| Limit by winding heat | Yes, with a sensor | **Followed on paper.** `PACKAGE.md` starts cutting at 90 °C and faults at 110 °C. **Missed:** the estimate as a cross-check |
| One joint module, proved first | Partly. Our heavy and light joints differ about fivefold in brake torque | **Followed.** One first joint comes before any set |
| Avoid: limp stop | Yes, avoid | **Followed.** Brake, plus hold-position after 50 ms of silence |
| Avoid: start-up in the right turn | Yes, avoid | **Partly missed.** We have a joint sensor, but a slip of one motor turn while off still fools it |
| Avoid: commands shown as torque | Yes, avoid | **Followed on the bench.** `BENCHDAY.md` compares drive, flange and weighed arm |
| Avoid: this drive at 38 V | Yes, avoid | **Followed.** The advice is moteus x1, 54 V limit |

"Followed" means written down or simulated. Nothing has been built.

**How far the sources go.** The main source, the 2018 actuator thesis, could not be read. The university site refused automated access. The 2019 robot paper was also not available in full. This page therefore rests on the designer's own posts, his drive manual, the released code and later papers. Figures that come from the thesis through somebody else are marked **second-hand**.

**Words.** *Soft stop:* software that pushes a joint back like a spring near its limit. *Back-EMF:* the voltage a turning motor makes, which uses up battery voltage. *Rotor inertia:* the motor's own resistance to speeding up; gears multiply it by the ratio squared. *Idler:* the roller that keeps a belt tight. *CAN:* the two-wire bus between computer and drives.

## The robot in numbers

| Item | Value | Evidence and source |
|---|---|---|
| Joints and mass | 12 joints, about 9 kg | Team interview [S1] |
| Gears | 6:1 single planetary stage; 9.33:1 at the knee, with a belt | Code reading [S2]; belt [S3] |
| Actuator | 480 g, 17 N·m peak, 6.9 N·m continuous, 40 rad/s | Robot paper's figures, repeated in a later paper's Table 2 [S4]. The peak's duration was never given |
| Gear play | about 0.005 rad at the output | **Second-hand** [S5]. Low confidence until the thesis is read |
| Joint friction | 0.2 N·m at hip joints, 0.5 N·m at the knee | Reported for the real robot [S6] |
| Control rates | body control 500 Hz, joint loop 40 kHz | Paper, Fig. 1 [S7] |
| Top speed | 3.7 m/s on a treadmill; it fell just after 4 m/s | The robot's own estimate [S7], results section |
| Brake | none found in the code, manual or posts | Absence of evidence, not a maker's statement |

By hand, 0.005 rad at our 0.4 m hand distance is 0.005 × 0.4 m = 2 mm. Do not assume it for our gear. Our model guesses 0.010 rad, with 0.002 to 0.030 rad across machines (`PARTS.md`), because the gear's maker publishes no figure.

## Five things to copy

### 1. Give the simulator the same limits as the robot

- **Rule:** limit simulated joint torque by battery voltage, speed, rotor inertia and friction, not by one peak number.
- **Number:** the released model uses 24 V, 0.173 Ω, a torque constant of 0.05, 3 N·m at the motor and 0.2 N·m dry friction [S2]. Its simulated leg board repeats the robot code's torque caps: 17, 17 and 26 N·m [S8][S9].
- **Why it works:** back-EMF removes torque long before top speed. By hand, no-load speed is 24 / (2 × 6 × 0.05) = 40 rad/s, which matches the published 40 rad/s. At 34 rad/s, 24 − 0.6 × 34 = 3.6 V is left. That gives 1.5 × 0.05 × 3.6 / 0.173 × 6 = 9.4 N·m before friction, not 17. The match is partly built in: the code's factor of 2 is a simplification, and a commented-out line beside it uses 1.732.
- **What they added later:** battery sag. The team reports that battery limits had made simulation and robot differ in fast moves. Their next robot's model includes measured battery resistance [S10, section II.C]. That paper tested its motors on a bench, but the whole robot only in simulation.
- **For us:** voltage is not the tight limit at our speeds. Take an empty 24.8 V battery, 12 rad/s at the joint, 15:1, 60 A peak and a 110 °C winding.
  - Voltage available per phase: 24.8 / √3 = 14.3 V.
  - Magnet constant: 0.083 / 1.5 = 0.0553 V·s/rad. Back-EMF: 0.0553 × 180 rad/s = 10.0 V.
  - Resistance: 0.0271 Ω × 1.33 × 60 A = 2.2 V. Inductance: 180 × 20 × 9.9 µH × 60 A = 2.1 V.
  - Needed: √((10.0 + 2.2)² + 2.1²) = 12.4 V. About 13% is left, before switching losses.
- **When it fails:** it is still only a model. In another group's test a learned controller reached 5.46 m/s in simulation and 3.81 m/s on the robot, 70% [S11, Table IV]. The authors name motor strength and ground friction as possible causes, not proven ones.
- **Strength:** strong for including the limits; medium for these exact values. They are code constants, not a test report.
- **Check in an hour:** compute torque left at our top joint speed with an empty battery.
- **Affects:** `topics/VIRTUALJOINT.md`, `independent/commercial/joint/outside/data.py`.

### 2. Start weak, then ramp

- **Rule:** after power-up, move to the first pose over seconds, with low stiffness, before the real controller runs.
- **Number:** a 3 s ramp at 5 N·m/rad and 0.1 N·m·s/rad [S12]. The robot code also defines a 6 N·m "wimp" cap beside the 17 N·m cap [S8].
- **Soft stops:** the simulated leg board pushes back at 100 N·m/rad past ±1.5 rad at the side joint [S9].
- **Why it works:** a wrong sign or zero then makes a small push, not a full one. At 5 N·m/rad, an error of 1 rad asks for 5 N·m.
- **When it fails:** 5 N·m/rad cannot hold our 17.3 N·m load. It would sag 17.3 / 5 = 3.5 rad, which means it falls. Holding within 0.05 rad needs 17.3 / 0.05 = 346 N·m/rad, close to our 400. The knee also has no soft stop in that code.
- **For us:** limit torque, not stiffness. First push gently against the closed brake to check resistance. Then make a small move with the arm hanging, to check direction. Raise the arm only after the brake has been timed. `BENCHDAY.md` steps 1 to 6 already do this.
- **Limit of the evidence:** the 6 N·m cap is used in two places only: a stand-in leg board for desk tests [S8] and the simulated one [S9]. The released control code sends "on" or "off", never the bit that selects the cap [S13]. So do not cite it as something the robot used.
- **Strength:** medium. One team, code reading.
- **Check in an hour:** list every joint's sign, zero, soft stop and start-up torque cap in one table.
- **Affects:** `topics/FIRSTJOINT.md`, `topics/BENCHDAY.md`.

### 3. Count bus time before choosing joints per bus

- **Rule:** multiply joints by time per exchange, and keep a fifth of the cycle free. The free fifth is our project's planning choice, not theirs.
- **Number:** on classic 1 Mbit/s CAN, one command and reply takes about 220 µs [S14]. Three joints take 660 µs. Six take 1.32 ms. Six therefore miss a 1 ms cycle, but fill only 66% of a 2 ms cycle (500 Hz).
- **Independent support:** a university team put six motors on one bus. Motors responded slowly and messages were wrong. One bus per leg, three motors each, was their fix [S15]. They give no cycle rate, so this supports counting, not the number three.
- **For us:** "three per bus" does not carry over. moteus defaults to 5 Mbit/s data [S16]. Our own count (calculation, `FLEET.md`) allows 11 drives per USB bus at 250 Hz, 4 at 500 Hz and none at 1,000 Hz. Those figures need one broadcast question; asking each drive in turn allows only 3 at 250 Hz.
- **When it fails:** bus time is not the only limit. Bad crimps and missing end resistors also break a bus.
- **Ground wire:** the manual warns against joining CAN ground pins between these non-isolated drives, because motor current can flow there [S14]. This is advice for that board; follow moteus's own wiring guide for moteus.
- **Strength:** strong for counting, which is arithmetic. Medium for three per bus: a maker's figure plus one team's failure.
- **Affects:** `FLEET.md`.

### 4. Limit current by winding temperature, not by a fixed peak

- **Rule:** estimate or measure winding temperature, and cut current before the insulation is at risk.
- **Number:** the designer cut the limit to 14 A at 120 °C. The normal limit was 40 A. His estimate settled in about 16 s from a start about 35 °C wrong, then stayed within about 5 °C of a thermocouple [S17].
- **Why it works:** copper resistance rises 0.393% per °C, so the drive can infer heat from voltage and current.
- **When it fails:** the estimate is poor at low current and high speed. Uncorrected switching dead time skewed his first version, most of all at low current. He trusted the estimate fully only above about 10 A and near standstill.
- **Warning for copiers:** in the current public firmware this estimator is commented out, and the current limit is always the fixed one [S18]. Buying a "Mini Cheetah" drive does not buy this protection.
- **For us:** a real sensor in the winding is simpler, and moteus supports one. It is off as delivered (`servo.enable_motor_temperature`). `PACKAGE.md` turns it on, with a fault at 110 °C. Do not copy 14 A or 120 °C: both belong to his motor.
- **The estimate suits a held load.** Holding 17.3 N·m takes 17.3 / 15 / 0.083 = 13.9 A before friction, at standstill. That is inside his good range. Our winding is 0.024 Ω, so the voltage is only 13.9 × 0.024 = 0.33 V. Dead time matters more for us than for him.
- **Strength:** medium. Measured by the designer on one motor type.
- **Affects:** `topics/PACKAGE.md`. `topics/THERMAL.md` covers the drive board, not the winding.

### 5. Prove one joint module, then repeat it

- **Rule:** use one module for most joints, and finish one complete unit before cutting metal for the rest.
- **Number:** the later batch used 150 stators, 150 ring gears and 450 planet gears. Small mistakes had to be fixed 50 to 150 times. Some sheet-metal holes were 1 mm off [S19].
- **Assembly habit:** every screw was set with an adjustable torque screwdriver, so helpers got the same result [S19].
- **Result claimed:** about 5 hours of use a day, and no mechanical part changed in 12 months [S1]. This is an interview claim, not a wear test. It also sits beside the broken idlers below.
- **When it fails:** one size does not suit every joint. Even this robot needed an extra 9.33 / 6 = 1.56:1 belt stage at the knee. Our joints span 10 to 60 N·m, so expect two sizes: x1 with M8325s, and n1 with a smaller motor. Prove one of each.
- **Strength:** medium. The cost of repeats is first-hand; the durability claim is not measured.
- **Affects:** `RECOMMENDATION.md`, `topics/BUILDOPEN.md`.

## Four things to avoid

### 1. A stop that only goes limp

- **What they do:** when CAN goes silent, the drive commands zero torque [S14]. The default is 1,000 cycles of 25 µs, or 25 ms [S20][S21]. A latched drive fault turns the output stage off [S22]. The remote's stop zeroes all leg commands [S12].
- **Why it suited them:** a 9 kg, 0.3 m tall robot has little height to fall. This reason is our reading, not theirs.
- **Why it fails for us:** our joint holds 17.3 N·m, so a limp joint speeds up at once. The motor's rotor, seen through 15:1, adds 5.69 × 10⁻⁴ × 225 = 0.128 kg·m² to the arm. Free motion before a 32 ms brake grips, at a 0.4 m hand:

| Arm inertia | Speeding up | From rest | Already falling at 6 rad/s |
|---|---:|---:|---:|
| 0.70 kg·m², all weight at the hand: the most a 0.4 m arm can have | 17.3 / 0.828 = 20.9 rad/s² | ½ × 20.9 × 0.032² × 0.4 m = 4 mm | 4 + 77 = 81 mm |
| 0.47 kg·m², an even bar | 17.3 / 0.598 = 28.9 rad/s² | 6 mm | 83 mm |
| 0.18 kg·m², today's model, too light for its load | 17.3 / 0.308 = 56.2 rad/s² | 12 mm | 88 mm |

- **What the table says:** speed at the moment of the fault matters far more than arm weight. The 77 mm is 6 rad/s × 0.032 s × 0.4 m. Gear friction is left out. The brake then still has to slow the arm, which adds more. Without a brake it keeps falling.
- **Do instead:** close the brake on silence, fault and stop. Do not count zero torque as stopped.
- **moteus differs:** after 0.1 s of silence it damps the motion by default (vendor `bldc_servo_structs.h`, `default_timeout_s` and `timeout_mode`). Damping does not hold a load. Our settings use 50 ms and mode 10, which slows down and then holds position (`PACKAGE.md`). That works only while the drive itself is healthy, so the brake is still needed.
- **A second trap:** the released state machine stops on 0.5 rad of body tilt, but only prints and clamps on a bad foot target or force. A comment there still asks whether it should stop [S23][S24].
- **Strength:** strong for what the code does; the arm sum is our estimate.
- **Affects:** `topics/ROBOTSTOP.md`, `topics/WATCHDOG.md`.

### 2. A joint that must be powered up in the right place

- **What they did:** the original had no output angle sensor. It had to be switched on within one rotor turn, which is 60° at the output [S3].
- **Why it fails for us:** at 15:1, one rotor turn is only 360 / 15 = 24°. A wrong turn makes every joint limit wrong by 24° or more.
- **What descendants changed:** the clone added a magnet and Hall sensors at the output, enough to tell which rotor turn applies [S3].
- **Do instead:** fit an output angle sensor whose error is well below half a rotor turn, here ±12°. Refuse motion if the two sensors disagree.
- **What that misses:** an output sensor that slips by about 24° while the power is off agrees with the wrong turn. In our simulation this passed every guard on all 16 machines (`VIRTUALJOINT.md`). Add a check that does not use that sensor: pin the sensor so it cannot slip, or touch a known end stop slowly at start-up. The end stop is untested here.
- **Strength:** strong. First-hand, and changed by a later maker.
- **Affects:** `topics/OUTPUTLOOP.md`, `topics/FIRSTJOINT.md`.

### 3. Commanded torque reported as real torque

- **What happened:** the speed-record plot shows 25.5 N·m at the hip, while the actuator limit is 17 N·m. The paper says plainly that the data are commands, and that the drive cuts them [S7, results section].
- **Size of the error:** 25.5 / 17 = 1.5, so the plot peaks 50% above the stated actuator limit.
- **Why it matters:** the plotted 280 W exceeds the 250 W actuator maximum. It is not proof of extra power. The paper still uses these plots to conclude that the hardware was fully used, which commands alone cannot show.
- **Do instead:** log four separate columns: commanded torque, measured winding current, estimated torque and sensed output torque.
- **Strength:** strong. The authors state it themselves.
- **Affects:** `topics/TELEMETRY.md`, `topics/TORQUECELL.md`.

### 4. This drive on a 38 V battery

- **Rule:** check a drive's voltage steps against the full battery plus the clamp, not against the nominal battery. A clamp is a resistor that burns returned braking energy.
- **Number:** the manual recommends 10 to 35 V. It calls 35 V a margin, not a strict limit, with parts rated for at least 50 V [S14]. Nine full cells give 9 × 4.2 = 37.8 V.
- **Why it fails for us:** the current firmware sets torque to zero above 40 V and latches a fault above 43 V [S18][S21]. That leaves 40 − 37.8 = 2.2 V for braking energy. Our clamp only switches on at 40.8 V (`PACKAGE.md`), so the drive would go limp before the clamp acts.
- **Why that is bad:** voltage climbs while a joint is braking a falling load. The drive would let go at that moment.
- **What suits:** moteus x1 is listed to 54 V (vendor `hardware.md`, Electrical Limits). Our setting trips at 47.8 V. Its rated peak power does fall from 1,000 W at 36 V to 500 W at 44 V. By straight line that is 1,000 − 500 × 1.8 / 8 = 888 W at 37.8 V. That table is for 15 kHz switching; we plan 20 kHz, which allows less.
- **When the rule relaxes:** a 24 V robot, like the original's model, has 16 V of room.
- **Strength:** strong for the thresholds (code and manual). The going-limp sequence is our reading of the code, not a test.
- **Check in an hour:** write battery full, clamp on, torque cut, fault and absolute limit in one column. They must rise in that order.
- **Affects:** `topics/BUILDOPEN.md`, `topics/PACKAGE.md`.

## What broke, and what they changed

| Problem | Change | Source |
|---|---|---|
| First belt idlers, in 6061 aluminium, bent during backflips | Much thicker, in stronger 7075, with a sleeve so the bearing carries the full belt width | [S3], post and author's replies |
| First heat estimate drifted or swung widely | Corrected the drive's voltage error, then trusted the estimate only at useful current and speed | [S17] |
| Upper leg made of three parts (a design change, not a reported failure) | Simpler two-part shell on later robots | [S3][S19] |
| Backflip failed on a nearly empty battery (clone) | Worked after charging | [S3] |
| Clone's supply current limit had to be switched off for backflips | None reported. Size the limit for the real peak, or it will be bypassed | [S3] |
| Supply voltage can climb during braking (a warning in the manual, not a reported failure) | Current firmware cuts torque above 40 V and latches off at 43 V | [S21][S18] |

## Power, calibration and test order

- **Supply:** the drive manual gives 10 to 35 V. Wire inductance can push the input to about twice the supply voltage, so it requires pre-charge through 10 to 100 Ω [S14].
- **Braking energy:** the same manual warns that the supply must absorb it, or a shunt (a resistor that burns it) must [S14]. No shunt is described on the robot.
- **Calibration:** run it with the drive fixed to its motor, and again after any remounting [S14]. The code turns the motor one turn forward and one back, averages both, and stores a 128-entry correction table [S25][S26].
- **Test order they used:** simulate, optimise the backflip offline, then replay the torques with light position control. The designer says it worked on the first hardware try [S27]. Early runs were tethered.
- **Batch robots:** electrical and software tests came before final assembly on at least one robot [S19].

## Licences

| Part | Licence | Note |
|---|---|---|
| Drive hardware, `3phase_integrated` | MIT, 2020 [S28] | Our own `OPEN-HARDWARE.md` notes separate terms on some library parts. Settle those first |
| Drive firmware, `motorcontrol` | MIT [S29] | Newer than the 2018 robot. The date of the last change was not checked |
| Robot and simulator, `Cheetah-Software` | MIT, 2019 [S30] | Bundled third-party folders need their own check |
| Computer-to-CAN board, `SPIne` | **No licence file** [S31] | Read it, do not copy it |
| Thesis | Copyright; written permission needed to redistribute [S32] | Cite it, do not host it |

## What they did not publish

"Not found" means not in the sources listed below, nor in about ten general web searches on failures, gears, batteries and firmware. The unread thesis may answer some of these.

- **Gear play after use.** We found no wear figure for the metal gearbox. The nearest is a different, 3D-printed 7.5:1 actuator driven with Mini Cheetah data. Its play grew 13 mrad per actuator in 57 hours [S4].
- **How long 17 N·m lasts.** A later paper notes that the duration was not provided [S4, Table 2].
- **Measured output torque while running.** Only commands were plotted [S7].
- **Failure counts.** No hours, falls or replaced drives, only the "12 months" interview claim.
- **Stopping time or distance.** No test of a stop, a lost bus or a drive fault on the robot.
- **Bus voltage during hard braking.**
- **Battery details we could open.** A search extract gives 24 V and 120 Wh from a power-tool pack. The document itself refused access, so this is **unverified**.
- **Complete mechanical drawings.** We found electronics and software, but no official release of the leg and gearbox CAD.
- **Leg-board firmware through a working link.** Its old host now redirects elsewhere.

## Experiment card

- **Question:** how far does the hand drop between the last valid command and brake grip?
- **Why it matters:** this robot class accepts a limp gap. A loaded arm cannot.
- **Method:** in the existing joint model, stop the commands at 17.3 N·m load. Compare 25, 50 and 100 ms silence limits, each with 24 and 32 ms brake delay. Set the drive to go limp when the limit passes (mode 0), then repeat with our mode 10. Use arm inertias of 0.18, 0.47 and 0.70 kg·m². Test two last commands: a correct hold, and one that leaves the full 17.3 N·m unbalanced. Start from rest and at 6 rad/s downwards.
- **Expected by hand, limp, from rest, 32 ms:** with a correct hold, 12, 6 and 4 mm for the three inertias, whatever the silence limit. With the wrong command and 0.18 kg·m², the arm speeds up for the limit plus 32 ms: ½ × 56.2 × 0.057² × 0.4 m = 37 mm at 25 ms, and ½ × 56.2 × 0.132² × 0.4 m = 196 mm at 100 ms. Friction and the braking distance are left out.
- **Would change our minds:** a correct-hold drop more than 1.5 times the hand value, or a wrong-command drop that does not grow with the silence limit.
- **Load:** light. **Priority:** medium.

## Sources

All opened 2026-12-23. Web pages and code were read through a text extractor; S4, S7 and S10 were read as PDF text. Code is the main branch on that date, which is newer than the 2018 robot.

- **S1** [Magazine interview with the lab head](https://spectrum.ieee.org/automaton/robotics/robotics-hardware/mit-mini-cheetah-accelerate-research)
- **S2** [`MiniCheetah.h`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/common/include/Dynamics/MiniCheetah.h) and [`ActuatorModel.h`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/common/include/Dynamics/ActuatorModel.h), `getTorque`
- **S3** [Designer's clone teardown, 2022](https://build-its-inprogress.blogspot.com/2022/11/mini-cheetah-clone-teardown.html), with his replies
- **S4** [3D-printed actuators for legged robots](https://arxiv.org/pdf/2202.12395), Table 2, sections 3.5 and 4.5
- **S5** [Gearbox article citing the thesis](https://humanoid.guide/planetary-gearbox-humanoid-joints/), "Inside the motor or beside it"
- **S6** [Concurrent training paper](https://ar5iv.labs.arxiv.org/html/2202.05481)
- **S7** [Whole-body impulse control paper](https://arxiv.org/pdf/1909.06586), Fig. 1, Fig. 4 and the treadmill results
- **S8** [`rt_spi.cpp`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/robot/src/rt/rt_spi.cpp)
- **S9** [`SpineBoard.h`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/common/include/SimUtilities/SpineBoard.h) and [`SpineBoard.cpp`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/common/src/SimUtilities/SpineBoard.cpp). The torque caps carry a "to check" note from the authors
- **S10** [MIT Humanoid paper](https://arxiv.org/pdf/2104.09025), "Actuator and Battery Dynamic Model"
- **S11** [Rapid locomotion paper](https://ar5iv.labs.arxiv.org/html/2205.02824), Table IV
- **S12** [`RobotRunner.cpp`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/robot/src/RobotRunner.cpp)
- **S13** [`LegController.cpp`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/common/src/Controllers/LegController.cpp)
- **S14** [Designer's drive manual](https://docs.google.com/document/d/1dzNVzblz6mqB3eZVEMyi2MtSngALHdgpTaDJIW_BpS4/mobilebasic)
- **S15** [University robot-dog log](https://yanglab.bbe.umn.edu/brushless-robot-dog-updates)
- **S16** moteus `docs/guides/electrical-setup.md`, "Long daisy chains", in our vendor copy
- **S17** [Motor temperature without a sensor, 2019](https://build-its-inprogress.blogspot.com/2019/10)
- **S18** [`foc.c`](https://raw.githubusercontent.com/bgkatz/motorcontrol/master/Core/Src/foc.c)
- **S19** [Building All The Robots, 2019](https://build-its-inprogress.blogspot.com/2019/11)
- **S20** [`main.c`](https://raw.githubusercontent.com/bgkatz/motorcontrol/master/Core/Src/main.c), default settings
- **S21** [`hw_config.h`](https://raw.githubusercontent.com/bgkatz/motorcontrol/master/Core/Inc/hw_config.h)
- **S22** [`fsm.c`](https://raw.githubusercontent.com/bgkatz/motorcontrol/master/Core/Src/fsm.c)
- **S23** [`ControlFSM.cpp`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/user/MIT_Controller/FSM_States/ControlFSM.cpp)
- **S24** [`SafetyChecker.cpp`](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/user/MIT_Controller/FSM_States/SafetyChecker.cpp)
- **S25** [`calibration.c`](https://raw.githubusercontent.com/bgkatz/motorcontrol/master/Core/Src/calibration.c)
- **S26** [`user_config.h`](https://raw.githubusercontent.com/bgkatz/motorcontrol/master/Core/Inc/user_config.h)
- **S27** [Hello There, Mini Cheetah, 2019](https://build-its-inprogress.blogspot.com/2019/03/hello-there-mini-cheetah.html)
- **S28** [Drive hardware licence](https://raw.githubusercontent.com/bgkatz/3phase_integrated/master/LICENSE)
- **S29** [Drive firmware repository](https://github.com/bgkatz/motorcontrol)
- **S30** [Robot software licence](https://raw.githubusercontent.com/mit-biomimetics/Cheetah-Software/master/LICENSE)
- **S31** [Full file list of `SPIne`](https://api.github.com/repos/bgkatz/SPIne/git/trees/master?recursive=1)
- **S32** [Thesis record](https://dspace.mit.edu/handle/1721.1/118671)
- **Project files compared:** `topics/PACKAGE.md`, `topics/BENCHDAY.md`, `topics/VIRTUALJOINT.md`, `FLEET.md`, `independent/commercial/joint/outside/PARTS.md` and `data.py`, and vendor `docs/reference/hardware.md`
- **Still unread:** the 2018 thesis, the 2019 robot paper, and a [2020 thesis on the next actuator generation](https://dspace.mit.edu/handle/1721.1/127165), of which we read only the abstract

## Changed after challenge

The challenger reopened every source except S30 and S32 on 2026-12-23. The 2018 thesis was tried again and refused again.

| Before | Now | Why |
|---|---|---|
| Nothing said about using this drive at our voltage | New "avoid" 4 | 37.8 V is above the recommended 35 V, and torque is cut at 40 V, before our clamp acts |
| Limp drop of 5 mm, from one arm inertia | 4 to 12 mm from rest, 81 to 88 mm if already falling at 6 rad/s | 0.70 kg·m² is the most a 0.4 m arm can have, so it gave the smallest drop. The rotor's inertia and starting speed were missing |
| "Three joints on each classic CAN bus" as the rule | Count bus time | Six joints miss only a 1 ms cycle. They fit in 2 ms, and moteus does not use classic CAN |
| The 6 N·m cap: robot code "defines" it | Used only in a desk stand-in and the simulator | Code reading. The robot's control code never sends the bit |
| Weak start: arm supported or brake closed | Limit torque against the closed brake, then move with the arm hanging | 5 N·m/rad would let our load fall |
| No-load speed "matches" 40 rad/s | Match is partly built in | The code uses a simplified factor of 2 |
| Compute torque at top speed, left to the reader | Worked for our motor: about 13% voltage left | It is not the tight limit at 12 rad/s |
| First heat estimate "useless" without correction | Skewed, mostly at low current | The post does not go that far |
| Winding advice pointed at `THERMAL.md` | Points at `PACKAGE.md` | `THERMAL.md` covers the drive board |
| Output sensor plus a disagreement check | Adds the one-turn slip that passes this check | Our own simulation shows it |
| Experiment card: change our minds above 10 mm | New limits | Today's model gives 12 mm by hand, so the old limit would have tripped at once |

**Checked and left alone:** 40 A and 14 A limits, 220 µs, 25 ms silence limit, 3 s ramp, 25.5 N·m plot, 57-hour wear test, batch numbers, one-turn start-up and the belt idlers.
**Still weak:** the 0.005 rad gear play is second-hand, and the 17 N·m peak has no published duration.
