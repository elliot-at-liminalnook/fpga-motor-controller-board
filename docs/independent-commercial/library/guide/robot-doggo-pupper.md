# Teardown: Stanford Doggo and Stanford Pupper

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Conclusion.** Copy how these teams tested torque and heat, and how they limit joints in the lowest software layer. Copy the methods, not the numbers: their joints peak below 5 N·m, and ours need 10 to 60. Do not copy how they start up or stop. These robots weigh 2 to 5 kg and may fall over. An arm holding a load may not.

**The gap this found in our own work:** the drive we plan to buy has built-in joint limits, and our joint model switches them off ([copy 3](#3-put-soft-limits-inside-the-hard-stops-in-the-lowest-software-layer)).

Read and challenged on 2026-12-23. No code was run. The two papers were read in full text. Web pages and code were read through a page-reading tool that summarises, so open the linked line before copying any code value. "Hand sum" marks our own arithmetic. All figures about our joint are simulation inputs or estimates. Nothing of ours was built or measured.

## Scorecard: does each point suit our joint?

Our joint: 17.3 N·m load, 15:1 gear, 37.8 V full, about 6 rad/s top speed.

| Point | Suits 10 to 60 N·m at 38 V? | Our project |
|---|---|---|
| Copy 1. Torque on a scale, moving and still | Yes. More important with more gear friction | **Followed on paper.** Friction is in the model, and a force flange is in the parts list |
| Copy 2. Rate by temperature | Method yes. The 30% ratio no | **Followed.** Heat is modelled for motor and drive. Nothing is measured |
| Copy 3. Soft limits in the lowest layer | Yes, but 0.1 rad is too small at full speed | **Missed.** Drive limits are set to "none" in the joint model |
| Copy 4. Same controller in simulation and on the robot | Yes | **Followed for the drive.** Its code runs in the model. A shared start-up fade was not found |
| Copy 5. One repeatable test on every build | Yes, as a lift instead of a sprint | **Partly followed.** The bench kit repeats steps, but has no fixed "ten lifts" score |
| Avoid 1. Homing by hand or into a stop | Avoid even more strongly | **Followed.** An angle sensor after the gears is planned |
| Avoid 2. Stop by power cut or damping alone | Avoid | **Followed.** Every loaded joint gets a brake |
| Avoid 3. A fork that stops following its source | Avoid | **Partly followed.** The source is pinned, but its version number does not identify our patches |
| Belts, printed pulleys, small connectors | Not shown at our torque | **Not applicable** |

## The robots

| | Doggo (2019) | Pupper, torque version (paper 2021) | Pupper v3 (current) |
|---|---|---|---|
| Joints, mass | 8, 4.8 kg | 12, 2.1 kg | 12, 3 kg |
| Drive | ODrive v3.5, T-Motor MN5212 | DJI C610, M2006 | Steadywin GIM4305 with built-in drive |
| Reduction | 3:1 belt | 36:1, two planetary stages | 10:1 planetary |
| Torque, continuous / peak | 1.51 / 4.8 N·m, measured at the motor, then multiplied by 3 | 1.0 / 1.8 N·m driving, measured | about 1.0 (air cooled) / 3.5 N·m, stated |
| Torque bandwidth | about 150 Hz | 17 Hz | not found |
| Supply | 6-cell lithium packs | not checked | not stated on the specification page |
| Holding brake | none described | none described | none described |
| Cost claimed | under $3,000 | $2,000 | not read |
| Source | [D] Tables I, II; II-A; II-C; III; [D-readme] | [P] Tables I, II; III-E | [V-spec] |

"Torque bandwidth" is how fast a torque command can wiggle before the output stops following it. The two tests used different rigs and torque ranges, so they are not a ranking. Doggo's test swung between 4 and 12 N·m. That is above two motors at the listed 4.8 N·m peak (hand sum: 9.6), and the paper does not explain it.

An older hobby-servo Pupper (v1) also exists. Its documents are cited only where named.

## Five things to copy

### 1. Check torque on a scale, moving and at standstill

- **Rule:** Do not trust motor current as a torque sensor at standstill to better than the gear's friction share, about one minus its efficiency.
- **Evidence:** Pupper's corrected model commanded torque within 1% at constant speed. At zero speed the error reached up to 28% ([P] III-E). Measured, one actuator type.
- **Why it works:** In the paper's equations 3 to 5, friction takes 10 parts of every 36 of motor torque. Hand sum: 10 / 36 = 28%. At standstill nobody knows which way that friction points.
- **Second check in the same paper:** friction helps when the load drives the motor. Hand sum: (36 + 10) / (36 - 10) = 1.77. The measured peaks are 3.2 N·m backwards and 1.8 N·m forwards, a ratio of 1.78.
- **Contrast:** Doggo's 3:1 belt leg was 2.8% wrong for steps and 5.3% for slow sine waves, against a load cell ([D] II-C, III). One light belt stage is not evidence for a 15:1 gear.
- **When it fails:** Seals and preload add a fixed part, so the percentage grows at light load.
- **Strength:** medium. The 28% is measured. Extending it to other gears is our inference.
- **For our joint (hand sum from model inputs):** friction is 0.61 + 0.119 × 17.3 = 2.7 N·m, or 15%. The motor gives 0.083 × 15 = 1.25 N·m per amp at the joint. So the arm can stand still anywhere from 11.7 to 16.0 A. Current alone cannot tell where in that band the load is.
- **Check in an hour:** Lever on a scale. Approach the same current from above and below, and record both readings.
- **Project:** followed on paper. The friction is estimated from another maker's actuator (`independent/commercial/joint/outside/data.py`). REV publishes none for our gear. Step 6 of `topics/BENCHDAY.md` would measure it.

### 2. Rate the actuator by temperature, not by its peak

- **Rule:** Size a holding joint on a continuous figure measured in its own housing. Never derive it from a peak figure.
- **Evidence:** Doggo raised current until the motor settled at 125 °C, in 22 °C air with no cooling. Peak was the best force over one second ([D] II-C).
- **Why no fixed ratio works:** makers define peak differently. Continuous over peak, by hand:

| Actuator | Ratio | Source |
|---|---:|---|
| Pupper v3 | 1.0 / 3.5 = 29% | [V-spec], stated |
| Doggo | 1.51 / 4.8 = 31% | [D] Table I, one-second peak |
| Mini Cheetah | 6.9 / 17 = 41% | [P] Table II, quoted there |
| Pupper | 1.0 / 1.8 = 56% | [P] Table II |
| Our M8325s, still air | 40 / 80 A = 50% | [M8325s], 80 A for up to 3 s |
| Our M8325s, forced air | 60 / 80 A = 75% | [M8325s] |

- **Why peak misleads:** winding heat rises with current squared. Hand sum: half the current makes a quarter of the heat.
- **When it fails:** a turning motor spreads heat over three windings. A motor that holds still may heat one more than the others, so test at standstill.
- **Strength:** strong for the method. The earlier "30%" rule is withdrawn.
- **Check:** use the finished housing and a sensor on the winding. Allow longer than an hour to reach a steady temperature.
- **Project:** followed. The weakest part sets the limit, and here that may be the drive. A project estimate gives the x1 with a fan about 31 A while holding still in 40 °C air (`library/followup/drive-heat-again.md`). That is below the motor's 40 A.
- **Cautions:** 125 °C is Doggo's choice, not a limit for our motor. Doggo's torque was measured before the belt, so belt loss is missing. Its table also lists 840 W continuous with no test described, so do not reuse it.

### 3. Put soft limits inside the hard stops, in the lowest software layer

- **Rule:** Clamp position, speed, torque and gains just before the drive, whatever the planner asks. Set the margin from stopping distance, not from habit.
- **Evidence:** On all 12 Pupper v3 joints, one soft limit sits 0.10 rad (5.7°) inside the stop used for homing. Example: stop at -1.22, limit at -1.12 ([V-lim]). The file gives no stop position for the other end, so its margin there is unknown.
- **Other clamps:** feed-forward torque 3.0, speed 30, stiffness 10, damping 1.0. The file does not state units.
- **The torque clamp is partial.** It limits only the added torque command. Torque made by stiffness times position error is not limited in this layer ([V-hw]). The motor's own firmware may limit it; we did not read that.
- **When it fails:** the position clamp works only when stiffness is above zero, so pure torque commands pass it ([V-hw]). It is also switched off during homing.
- **Why 0.1 rad is too small for us (hand sum):** assume the drive is off, the brake takes 32 ms and holds 3.6 N·m at the motor, and friction is ignored. Total inertia at the joint is 0.18 + 0.13 = 0.31 kg·m². The load then speeds the arm up by 17.3 / 0.31 = 56 rad/s². The brake slows it by (54 - 17.3) / 0.31 = 119 rad/s².

| Speed when the drive lets go | Travel before standstill |
|---:|---:|
| 1 rad/s | about 0.09 rad (5°) |
| 2 rad/s | about 0.15 rad (9°) |
| 6 rad/s | about 0.48 rad (27°) |

- **So:** reduce the allowed speed near a limit, or widen the margin. A real arm may have about 0.70 kg·m² instead of 0.18 (`library/BRIEF.md`), which changes these figures.
- **Strength:** strong on the stopping sum, medium on the practice. Code reading, no published test.
- **Check in an hour:** with the output unloaded, command past each limit in every control mode, including torque only.
- **Project: missed.** moteus has this fence: `servopos.position_min` and `position_max`. In position mode it holds the target inside, and fades out current that pushes further outside (`vendor/moteus/fw/bldc_servo_position.h:814`, `bldc_servo_control.h:955`). Its torque limit also covers the stiffness part (`bldc_servo_control.h:1380`). Our model sets both position limits to `nan`, meaning none (`joint/image/chip.py:58`).
- **Two traps before switching it on:** starting outside the range is a fault. The fence can also be one motor turn off, 24° at the joint, unless the output sensor sets the turn first. We did not trace whether current mode obeys it.

### 4. Run the same controller in simulation and on the robot, and start it gently

- **Rule:** One launch switch should choose simulator or hardware. Everything above the hardware interface stays the same.
- **Evidence:** Pupper v3 uses one launch file, with `sim:=True` for MuJoCo, an open physics simulator. The guide's examples simulate first, then run on hardware ([V-dev]).
- **Start-up numbers:** move to the start pose over 1 s, then fade the policy in over 1 s ([V-cfg]). Not-a-number values stop the controller. Body tilt beyond 1.5 rad latches a stop ([V-nc]).
- **When it fails:** the simulated joint has 0.01 friction loss, 0.01 damping and a ±3 torque clamp ([V-mj]). It has no load-dependent gear friction, the effect behind the 28% error on the earlier Pupper. We did not read the training notebook, which may add variation.
- **Strength:** medium. Good practice, but we found no measured gap between simulation and robot.
- **Check in an hour:** replay one recorded command file through both paths and compare the messages sent to the drive.
- **Project:** followed for the drive, whose real code runs in the joint model. Our model also includes load-dependent friction and play, which Pupper v3's lacks. Do not copy the 1 s fade directly: a loaded arm needs holding torque *before* its brake opens. Our own review found torque returning as a 26.8 A jolt after a gap (`topics/PATCHREVIEW.md`), so a tested ramp is still needed.

### 5. Prove a design with a second build and one short, repeatable test

- **Rule:** Fix one timed task, repeat it on every build, and log electrical power as well as the score.
- **Evidence:** Three Puppers built at three universities ran the same 5 m sprint. The average score was 0.66 with a standard deviation of 0.025 ([P] VI). Hand sum: 0.025 / 0.66 = 3.8%.
- **Unit trap:** the paper calls the score average speed, then describes it as time over length. Metres per second fits, because 1 / 0.66 = 1.5 m/s would exceed the 0.8 m/s top speed it reports.
- **When it fails:** three light robots say little about spread between gears or brakes. A pass says nothing about life.
- **Strength:** medium. Measured, but only three robots.
- **Project:** partly followed. `topics/BENCHDAY.md` has fixed steps and saves every recording. We found no single score to repeat after each change. Suggestion: one fixed lift, ten repeats, logging time, peak current and energy.

## Three things to avoid

### 1. Finding joint position by hand placement, or by pushing until something stops

- **Doggo:** the top links had to be set level before power-on. The motors then turned about 120° and back. The team calls calibration "a sore spot" ([D-readme]). They used a physical jig ([issue 40]).
- **Pupper v3:** joints drive into their stops at 1.5 rad/s, knees first. A stop is assumed when estimated torque reaches 2.0 ([V-lim]). That estimate comes from command error, not measured current ([V-hw]).
- **It keeps pushing after contact.** Hand sum: with stiffness 5.5 and damping 0.2, the command must run about (2.0 - 0.3) / 5.5 = 0.31 rad ahead. At 1.5 rad/s that takes about 0.2 s.
- **Fault path:** the homing loop ends only when every joint reaches its threshold. It has no time or travel limit, and we found no check that motor feedback is fresh ([V-hw]). The motor firmware may have its own timeout; we did not read it.
- **Why it is worse for us:** gravity looks like a stop. The threshold must exceed the 17.3 N·m load plus about 2.7 N·m of friction, so real contact would be pressed with more than 20 N·m. At 0.4 m that is about 50 N at the hand (hand sums).
- **Do instead:** use an absolute sensor after the gears. If homing is unavoidable, unload the joint, limit speed, and add both a time and a travel limit.
- **Strength:** strong that hand placement caused trouble (the team and one detailed user report). Medium for the code reading.
- **Project:** followed. `RECOMMENDATION.md` asks for a second angle sensor after the gears on every loaded joint. The remaining hole is ours: if that sensor slips by about one motor turn while power is off, nobody notices (`topics/VIRTUALJOINT.md`). One mechanical reference mark, checked by eye at start, would be a cheap independent check.

### 2. A stop that only cuts power or only adds damping

- **Doggo:** a relay between batteries and power board disconnects the robot ([D] II-A). The control program also has a software stop command ([D-code]).
- **Pupper v3:** a switch on the back cuts power ([V-safe]). A separate software stop sets position, speed, torque and stiffness commands to zero and leaves damping of 0.1 ([V-cfg], [V-nc]).
- **The software stop is not obeyed during the first second.** The start-up move returns before the stop flag is read, and it keeps commanding stiffness ([V-nc]). After that, the flag is read only on policy steps. Hand sum: 10 cycles at 520 Hz is up to 19 ms. Code reading, not tested. The power switch does not depend on this.
- **Old commands:** we found no age check on the walking commands, so the last one stays in force ([V-nc]).
- **Why damping fails for us:** it resists speed, not load. Hand sum, taking N·m·s/rad: holding 17.3 N·m to 0.5 rad/s would need 17.3 / 0.5 = 35 N·m·s/rad, and the arm would still sink.
- **Energy:** Doggo's setup script sets ODrive's brake resistance to 0 ([D-setup]), which suggests no brake resistor. Opening the battery relay while motors return energy could then raise the supply voltage. This is our inference; we found no report of it happening.
- **Do instead:** keep a brake on every joint that carries gravity. Read the stop first in every control cycle, in every state, including start-up.
- **Strength:** strong on physics, medium on the code.
- **Project:** followed on brakes, clamps and command age (orders expire after 20 ms). This supports having a brake and something to close it. It does not show that our stop boards are the right something: `library/BRIEF.md` says to draw neither board yet.
- **New test to add:** order a stop at every stage of start-up, not only during motion.

### 3. A private firmware fork that stops following its source

- **What happened:** Doggo needs a custom ODrive firmware. One user saw motors spin at full speed on it and on the 0.4.0 version it was based on, but not on 0.4.11 ([issue 41]).
- **Outcome:** the user had run a calibration that includes index search (finding the encoder's once-per-turn mark). The team's setup script skips it, and then all motors worked. The maintainer had never got index search working with that firmware. So the trigger was a setup step, on an old base whose fault later versions no longer showed.
- **Later cost:** in 2021 a user could not compile the firmware, and nobody answered ([issue 52], still open). The project is now marked end-of-life ([D-readme]).
- **Rule:** keep our changes to moteus small and separate, pin the compiler version, and re-test after each upstream update.
- **When it fails:** a pinned old version is reasonable for a robot that is finished.
- **Strength:** medium. User reports, not reproduced.
- **Project:** partly followed. The source is pinned at `dfd74db`. But our patched build reports the maker's own version and says "unchanged" (`library/upkeep/updates.md`). Give patched firmware its own readable name before a second drive is loaded.

## Smaller build facts

| Topic | Fact | Source, type | For our joint |
|---|---|---|---|
| Belt tension | Bracket spacing had to be 0.5 mm over nominal to stop skipped teeth. More tension meant more friction and worse touchdown sensing | [D-readme], team report | Not applicable: no belt |
| Belt wear | Hours of running and about 40 jumps needed only belt adjustment | [D] IV, team report | Not applicable |
| Belt failure | A builder's belts skipped at speed. Another team suggested re-tensioning or fixing alignment. No confirmed cure | [issue 51], user reports | Not applicable |
| Printed pulleys | Print upright; angled layers distort the teeth | [D-readme], team report | Not shown at 10 N·m or more |
| Printed legs | One builder found printed fibreglass legs much weaker than 6061 aluminium | [issue 21], user report | Do not print the load path without a load test |
| Connectors | About 40 A peak and 5 A average; the team accepted 30 A bullet connectors | [issue 9], team statement, no trace shown | **Do not copy.** A holding arm draws steady current, so rate connectors for the hold |
| Runtime | 60 to 90 min of standing, slow walking and small hops | [issue 13], team statement | Not applicable |
| Battery | Pupper v3 has no hardware low-voltage cut-off. The guide says to stop by 40 min | [V-op], maker's instruction | **Do not copy.** Use a voltage alarm, then a planned stop |
| Encoder jitter | Suggested causes were a magnet gap outside 0.5 to 3 mm, or too much gain. Never confirmed | [issue 23], user report | Use our own sensor's datasheet gap |
| Wiring | Do not lift the robot by its cables | [V-safe], maker's instruction | Suits any size |

A timer is weak battery protection, because heavy work empties the pack sooner. But a sudden cut-off is also a power cut, so a loaded arm must close its brakes first.

**Test order worth copying.** A course lab checks motor IDs on the bare bulkheads, before the body is built. Instructors check again before the first power-up and walk ([lab 6]). The hobby-servo guide checks for shorts with a meter, then powers one servo before the rest ([v1 build]). **Followed:** `topics/FIRSTJOINT.md` checks for shorts first, and `topics/BENCHDAY.md` tests the brake before raising the arm.

## Licences

| Part | Licence found | Meaning for us |
|---|---|---|
| Doggo project repository | MIT, 2019 ([D-lic]) | Reusable with the notice |
| Doggo Teensy code (separate repository) | None seen on its front page ([D-code]) | Treat as not reusable until checked |
| Pupper paper's design | Paper says MIT ([P] IV-B) | Confirm in each design file; the project page did not load |
| Pupper paper text and figures | CC BY-NC-SA 4.0 | Do not copy into our pages |
| Hobby-servo Pupper code | MIT ([v1 code]) | Reusable with the notice |
| Pupper v3 main repository | GPL-3.0 ([V-repo]) | Shared copies of derived code must stay GPL. Copy the idea, or accept the licence |
| Pupper v3 CAD and boards | Not found | Ask or check before reuse |

Some v3 subfolders carry their own licence files, which we did not open. The licence rows were not re-checked in the challenge, except the Teensy code.

## What we did not find published

This means not found in the two papers, the pages linked here, the Doggo issue titles and selected threads, or our web searches. It does not prove that nobody has the data.

- **Gear or belt play, measured.** Doggo's team wanted "less slop" but gave no angle. A search result showed 15 arcminutes (4.4 mrad) for one version of v3's gearbox. The seller pages refused us, so treat it as unverified.
- **A stop test.** No stopping time, fall distance or supply-voltage trace.
- **Holding a load with power off.** No brake is described on any version.
- **Life.** No hours to failure, tooth wear or counts of failed parts beyond Doggo's 40 jumps.
- **Communication faults.** No measured result for a lost cable, dropped message or frozen drive.
- **Battery protection.** No fuse sizing, inrush figure or fault test in what we read.
- **Simulation error.** No joint-by-joint comparison of simulated and measured torque or position.
- **A finished Doggo wiring diagram.** Users asked; the team offered a pin table ([issue 33]).
- **Heat in a real gait.** Where a test is described, the continuous rating comes from a bench, not walking.

**Not read:** Doggo's parts sheet, the v3 parts sheet and slide-deck build guide, the v3 training notebook, v3 motor and board firmware, and the community chat. The v3 failure history may be in that chat.

## Experiment cards

**A. Standstill torque error**
- Question: how wrong is current-based torque through our 15:1 gear at zero speed?
- Why: it decides whether current can detect contact or a slipping brake.
- Method: locked output on a load cell; step current up and then down through five levels.
- Expected by hand: ±2.7 N·m around 17.3 N·m, or 15%. The model draws friction from half to one and a half times that, so 1.3 to 4.0 N·m.
- Would change our minds: under 3% both ways (no output torque sensor needed), or over 23% (outside the model's range).
- Load: hardware. Priority: high.

**B. Joint limits on, in the drive**
- Question: do the drive's own limits stop a target that drifts away, without causing new faults?
- Why: the virtual joint obeyed slowly drifting orders on every machine, and these limits were off.
- Method: set both limits just outside the planned range. Repeat the drifting-order fault, normal work, and a start with the turn count one turn wrong.
- Expected by hand: the target stops at the limit, so drift is bounded there. Drift inside the allowed range is still obeyed. The wrong-turn start either faults or moves the fence by 24°.
- Would change our minds: healthy work faults at a limit, or the drift passes it.
- Load: light if only the compiled control source is used; heavy with the full firmware image. Priority: high.

**C. Stop order during start-up**
- Question: is a stop obeyed in every start-up state?
- Why: Pupper v3's code ignores its software stop for the first second.
- Method: order a stop at each step from power-on to first motion, including while the brake opens.
- Expected by hand: with the stop read every cycle, the brake order leaves within one 2 ms message period, and the brake grips 24 to 32 ms later.
- Would change our minds: any state where the order waits longer than 20 ms.
- Load: light. Priority: high.

## Sources

- [D] Doggo paper, ICRA 2019: <https://arxiv.org/pdf/1905.04254>
- [D-readme] <https://github.com/Nate711/StanfordDoggoProject>, mechanical, electronics and FAQ sections
- [D-lic] <https://github.com/Nate711/StanfordDoggoProject/blob/master/LICENSE>
- [D-setup] `init_odrive`, master branch; the version Doggo pins may differ: <https://raw.githubusercontent.com/Nate711/ODrive/master/tools/doggo_setup.py>
- [D-code] Doggo Teensy code, README: <https://github.com/Nate711/Doggo>
- [P] Pupper paper, version 2: <https://arxiv.org/pdf/2110.00736v2>
- [M8325s] ODrive motor page: <https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html>
- [V-spec] <https://pupper-v3-documentation.readthedocs.io/en/latest/learn_more/tech_specs.html>
- [V-safe] <https://pupper-v3-documentation.readthedocs.io/en/latest/using_pupper/safety.html>
- [V-op] <https://pupper-v3-documentation.readthedocs.io/en/latest/using_pupper/operation.html>
- [V-dev] <https://pupper-v3-documentation.readthedocs.io/en/latest/development/modifying_code.html>
- [V-repo] <https://github.com/Nate711/pupperv3-monorepo>
- [V-cfg] <https://github.com/Nate711/pupperv3-monorepo/blob/main/ros2_ws/src/neural_controller/launch/config.yaml>
- [V-nc] `update()`, `on_activate()`: <https://github.com/Nate711/pupperv3-monorepo/blob/main/ros2_ws/src/neural_controller/src/neural_controller.cpp>
- [V-hw] `do_homing()`, `copy_actuator_commands()`; the header beside it sets the position limits off by default: <https://github.com/Nate711/pupperv3-monorepo/blob/main/ros2_ws/src/control_board_hardware_interface/src/control_board_hardware_interface.cpp>
- [V-lim] <https://github.com/Nate711/pupperv3-monorepo/blob/main/ros2_ws/src/pupper_v3_description/description/components.xacro>
- [V-mj] joint and actuator defaults: <https://github.com/Nate711/pupperv3-monorepo/blob/main/ros2_ws/src/pupper_v3_description/description/mujoco_xml/pupper_v3_complete.xml>
- [lab 6] <https://github.com/stanfordroboticsclub/pupperv3-independent-study/blob/main/docs/course-material/lab-6-spr22.rst>
- [v1 build] PCB steps 5 and 6: <https://pupper.readthedocs.io/en/latest/guide/assembly.html>
- [v1 code] <https://github.com/stanfordroboticsclub/StanfordQuadruped>
- Our joint: `independent/commercial/joint/outside/data.py` and `PARTS.md`

[issue 9]: https://github.com/Nate711/StanfordDoggoProject/issues/9
[issue 13]: https://github.com/Nate711/StanfordDoggoProject/issues/13
[issue 21]: https://github.com/Nate711/StanfordDoggoProject/issues/21
[issue 23]: https://github.com/Nate711/StanfordDoggoProject/issues/23
[issue 33]: https://github.com/Nate711/StanfordDoggoProject/issues/33
[issue 40]: https://github.com/Nate711/StanfordDoggoProject/issues/40
[issue 41]: https://github.com/Nate711/StanfordDoggoProject/issues/41
[issue 51]: https://github.com/Nate711/StanfordDoggoProject/issues/51
[issue 52]: https://github.com/Nate711/StanfordDoggoProject/issues/52

## Changed after challenge

1. **Withdrawn: "plan continuous torque at 30% of peak".** Five actuators span 29 to 75%, depending on cooling and on how peak is defined. The rule is now to measure continuous torque in the real housing.
2. **Corrected: Doggo's torque figures.** They were measured at the motor and multiplied by 3, so belt loss is not included.
3. **Corrected: the 0.1 rad margin.** It is known at one end of each Pupper v3 joint, not both. By hand our joint would need about 0.48 rad at full speed.
4. **Corrected: "torque is clamped at 3.0".** Only the feed-forward part is clamped in that layer.
5. **Strengthened: the 28% standstill error.** The paper's forward and backward peak torques agree with the same friction term.
6. **Added: Pupper v3's software stop is ignored during the first second of start-up** (code reading).
7. **Softened: the ODrive fork story.** The runaway was triggered by a calibration step, not simply by an old fork.
8. **Softened: support for our stop boards.** These robots support a brake, not a particular board.
9. **Replaced: experiment B.** Our model already has load-dependent friction. The new card tests the drive's own joint limits, which our model leaves off. Card C is new.
10. **Added: the scorecard**, with followed, missed, partly followed or not applicable for each point.

**Not re-checked:** the licence rows (except the Teensy code), the text licence of the Pupper paper, and Doggo's figures as drawn.
