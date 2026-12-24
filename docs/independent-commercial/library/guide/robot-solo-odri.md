# Teardown: Solo and Bolt (Open Dynamic Robot Initiative)

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

Written 2026-12-23. Challenged and corrected the same day ([list](#changed-after-challenge)). "ODRI" below means the Open Dynamic Robot Initiative.

**Conclusion.** Copy ODRI's habits, not its numbers. The habits are a pinned zero, limits that are tested, measured friction, room for wires, and checking the supply during the hardest move. Do not copy its stop, its motor-side-only sensing or its missing motor temperature sensor.

**Why the numbers do not carry over.** Solo weighs 2.2 to 2.8 kg, and we found no brake on it. Our joint must hold 17.3 N·m, over six times what one Solo joint can give (17.3 ÷ 2.7 = 6.4). Its power board is rated 32 V and our full battery is 37.8 V.

**The two most useful facts for us.**

1. **A torque-limited "gentle" stop drops a heavy arm.** ODRI leaves only damping after an error. Stock moteus does much the same when commands stop, with at most 5 N·m. Our load is 17.3 N·m. Our simulated joint already uses another setting.
2. **A motor can melt its mount without tripping a 10 A limit.** It happened to a student team's Solo8 while it stood still.

## Does each lesson suit us, and do we follow it?

"Suits" means a joint of 10 to 60 N·m at 38 V. "Followed" means in our pages or models. Nothing has been built.

| Lesson | Suits us? | Our project | Where |
|---|---|---|---|
| Copy 1: pinned zero | The habit, yes. The index search, no | **Partly.** A zero mark and an output sensor are planned. We found no pin or fixture | COMMISSIONING.md lines 106 and 129 |
| Copy 2: limits and a silence timeout | The habit, yes. Their values and their damping, no | **Followed in the model.** 50 ms timeout, mode 10 (stop and hold). The first-joint plan tests the timeout by pulling the data cable | joint/outside/data.py lines 33 and 34; topics/FIRSTJOINT.md step 10 |
| Copy 3: measure friction | Yes. Their value, no | **Planned, not done.** The model uses another actuator's friction, scaled | COMMISSIONING.md step 4; PARTS.md |
| Copy 4: room for wires | Yes, with more room | **Partly.** Our wiring pages cover bending, twisting and clamping. We found no rule for the size of the passage | library/wiring/wear.md |
| Copy 5: supply at the worst moment | Yes. Their board, no | **Partly.** The model includes a shared, sagging supply. No measurement at the farthest drive is planned that we found | topics/VIRTUALJOINT.md |
| Avoid 1: current limit as heat protection | Yes | **Followed, with a known fault.** A sensor is planned, but moteus misreads it by about 15 °C | library/heat/REPORT.md, finding 1 |
| Avoid 2: motor-side sensing only | Yes | **Followed.** The joint has an output sensor | topics/VIRTUALJOINT.md line 118 |
| Avoid 3: power cut as the whole stop | Yes, strongly | **Followed.** Spring brake plus stop boards. A slipping gear still drops the arm | topics/VIRTUALJOINT.md; topics/HOLDARM.md |

## The robots in numbers

| Item | Value | Evidence | Source |
|---|---|---|---|
| Solo8 | 8 joints, 2.2 kg, about €4,000 of material | authors' figures | [paper], II-C and IV-3 |
| Solo12 | 12 joints, 2.5 kg, about €6,000 of material | authors' figures | [Solo12 page], [issue 17] |
| Solo12 with batteries | 2.8 kg | authors' figure | [v1.1 page] |
| Bolt | 6 joints, two legs, 1.34 kg | authors' figure | [Bolt page] |
| Joint module | 150 g, 9:1 in two belt stages, 2.7 N·m at 12 A | calculated from 0.025 N·m/A; the build page says 2.5 N·m | [paper], II-A; [module page] |
| Position sensor | optical, 5,000 lines, on the motor shaft only | maker's part, code wheel | [paper], II-A |
| Control rates | 10 kHz current loop, 1 kHz robot loop | authors' figures | [paper], II-A and II-D |
| Link delay, there and back | 0.2 ms by Ethernet; about 1.1 ms by WiFi with about 4% of packets lost | measured | [paper], II-D |
| Leg stiffness | 266 N/m measured for 360 N/m commanded | measured on a test stand, no damping | [paper], III-A |
| Jump | 65 cm body height, from a 24 cm stance (a rise of 41 cm) | authors' figure | [paper], Fig. 1 |

## Five things to copy

### 1. Give every joint a pinned zero

**Rule: hold the joint at a mechanical zero when you store its offset, and know how far off the start pose may be before the software picks the wrong motor turn.**

- **What they do.** Printed tools with steel pins hold the legs at zero. The software finds an index mark, applies a stored offset and moves to zero. (An index mark is one pulse per motor turn.) The offsets must be measured again after a module is repaired, replaced or modified. Source: [calibration page].
- **Number.** At 9:1, marks are 360° ÷ 9 = 40° apart at the joint. At our 15:1, one motor turn is 24°.
- **The margin is not automatically half a turn.** The page says the software finds the closest mark. The Solo12 example instead searches in one fixed direction per joint ([Solo12 settings], `search_methods`; [calibration code]). The safe window is still 40° wide, but it is not centred on zero.
- **By hand, from their settings.** The largest stored offset is 0.602 rad, or 34.5°. If that is the distance from zero to the mark, the start pose may be off by 34.5° one way but only 40 − 34.5 = 5.5° the other. This is our reading of the sign, not a test.
- **When it fails.** A wrong start pose picks the wrong turn, and every later angle is wrong by 40°. If no mark appears, the calibrator keeps searching with no time limit. One search can sweep 4 × 1.5 × π ÷ 9 = 2.1 rad, or 120° (code reading).
- **For us.** Do not copy the search: it moves the joint before it knows where it is, which is wrong for a loaded arm. An output sensor can pick the motor turn with the joint still. Its error plus gear play and twist must stay under ±12° at 15:1.
- **What the sensor does not solve.** If it slips while the power is off, both sensors agree on a wrong angle. Our virtual joint found this. A pinned zero would reveal it.
- **Strength:** medium. One project's method; the spacing is exact.
- **Check in under an hour:** with the supply off, pin an unloaded joint at zero, note the output angle, remove and refit the pin five times, and compare.
- **Affects:** COMMISSIONING.md, topics/VIRTUALJOINT.md.

### 2. Set limits per joint, and a time limit on silence

**Rule: before first motion, set current, position, speed and command-timeout limits. Then prove each one acts, and that what it does can hold your load.**

- **What they do.** The Solo12 example sets 8 A, sideways hip ±0.9 rad, forward hip ±1.45 rad, knee ±2.8 rad and 80 rad/s. Source: [Solo12 settings]. Position and speed are checked at the joint side of the gears ([joint code]).
- **The limits differ in kind.** The current limit caps the command. Crossing a position or speed limit is an error that stops the whole robot, and the error stays set. Source: [joint code]; [robot code].
- **On an error,** the software zeroes all commands and leaves only damping, which resists speed. Source: [joint code], `RunSafetyController`.
- **On silence,** the driver board disables itself after 5 ms, or five missed 1 kHz commands. Source: [joint code], `Enable`; unit from the [SPI page].
- **Watch the defaults.** Over [CAN] the timeout is off by default. In the [SPI page], 0 means never.
- **Check their numbers.** 8 A gives 0.225 × 8 = 1.8 N·m, two thirds of the 2.7 N·m maximum. The speed limit is much looser. At 24 V (our assumption) a 300 rpm/V motor turns at 7,200 rpm, or 84 rad/s after 9:1. So 80 rad/s is 95% of the no-load speed and catches little.
- **Do not copy damping as the safe state for a loaded arm.** Their setting is 0.2, which we read as N·m per rad/s. Under 17.3 N·m that settles at 17.3 ÷ 0.2 = 87 rad/s. It would not slow our arm in any useful way.
- **Stock moteus has the same weakness.** Its defaults are 0.1 s, mode 12 ("zero velocity") and at most 5 N·m (`fw/bldc_servo_structs.h` lines 643 to 654). Mode 12 only damps (`fw/bldc_servo_control.h`, `ISR_DoZeroVelocity`). The cap is at the output when the gear ratio is set. It can carry at most 5 ÷ 17.3 = 29% of our load.
- **What our model uses.** 50 ms and mode 10, which stops and holds. Mode 10 ignores the 5 N·m cap (maker's `configuration.md`, `servo.timeout_mode`). A fresh drive with factory settings does not have this.
- **5 ms is not a target for us.** It suits a 1 kHz robot loop on a light robot. A shorter timeout also trips on fewer lost messages.
- **Strength:** strong that they do it (code). Low that the values suit another robot.
- **Check in under an hour:** on an unloaded motor, stop sending commands and time the reaction. Read back `servo.timeout_mode` on every drive.
- **Affects:** topics/FIRSTJOINT.md, COMMISSIONING.md, topics/ROBOTSTOP.md.

### 3. Measure joint friction before trusting a simulation

**Rule: put your own gear's measured friction in the model, both the fixed part and the part that grows with load.**

- **Value one.** 5.3 × 10⁻³ N·m of dry friction, seen at the motor. Times 9 that is 0.048 N·m at the joint. Source: [Fadini 2021], section on scaling, citing earlier measurements. The [Solo12 learning paper] uses the same figure, 0.0477 N·m, so the two count as one source.
- **Value two.** About 0.07 static friction, estimated separately by another group. They print no unit; we read it as N·m. Source: [estimator paper], load-estimation section.
- **In proportion.** That is 2 to 3% of the module's 2.7 N·m peak.
- **Our gear is a different animal.** Our model has 0.61 N·m fixed plus 11.9% of the load (`joint/outside/data.py` line 22). At 17.3 N·m that is 0.61 + 2.06 = 2.7 N·m, or 15%. It is scaled from another actuator, not measured on our gear.
- **Why it matters.** The [Bolt learning paper] (section IV-F) says the robot "collapses immediately upon deployment" without accurate friction. The paper shows no comparison that tests this. It varied friction from 0.01 to 0.1, with no unit, and delay from 0 to 2 simulation steps.
- **When it matters less.** The Solo12 paper's simulation left out joint friction, varied only the controller gains, and worked on the first try. Our guess: four feet forgive more than two. Neither paper tests that.
- **Strength:** medium. Two estimates agree within a factor of 1.5. How much a controller needs friction depends on the robot.
- **Check in under an hour:** on an unloaded joint, raise the current slowly each way and record where it first moves. Half the gap between the two torques is the static friction. This does not show the part that grows with load, which dominates on our joint. That needs a known weight, as in COMMISSIONING.md step 5.
- **Affects:** topics/VIRTUALJOINT.md, independent/commercial/joint/outside/PARTS.md.

### 4. Leave room for wires in every joint, and make them replaceable

**Rule: test the wire passage with real connectors and the sharpest bends in place before printing the final part.**

- **What broke.** A company building Solo12 reported cables torn by two 90° bends in a row at the shoulder. It asked for 3 to 5 mm more. ODRI widened the passage by 3 mm, from 4 mm to 7 mm. Nobody reported back on whether that cured it. Source: [issue 36].
- **What broke next.** Twisted cables stripped each other's insulation in the hip, and each repair meant taking the joint apart. ODRI added the builder's roomier shell to its files. Source: [issue 38].
- **Their fitting order.** Pull the sensor connector through first, then the three motor wires one at a time. Ribbon cable had given bad results. Source: [issue 38].
- **Their wire.** 0.50 mm² for motor phases and 0.14 mm² for sensors. Source: [wiring page]. Do not copy the phase wire: it fed at most 12 A, and our model's limit is 60 A.
- **Turn limit.** Wires through the hollow joints limit rotation to about three turns each way. Source: [paper], II-C. That is a range of travel, not a life test.
- **When it fails.** The 3 mm is one repair on one small joint. It is not a design allowance. Twisting needs free length, not only width: our wiring page finds 0.5 m of robot cable for ±90° within one maker's guarantee.
- **Strength:** medium for the failures (one builder, accepted by the designers), low for the 3 mm.
- **Check in under an hour:** pull a dummy harness with real connectors through a printed, unpowered joint and turn it end to end.
- **Affects:** library/wiring/.

### 5. Check the supply during the hardest move, not the average

**Rule: check the lowest supply voltage at the drive during the hardest move. Average current will mislead you.**

- **Numbers.** Solo typically draws about 3 to 5 A from a 30 A supply. A jump can still pull the voltage down. Below 8 V the driver processors reset. For high jumps the team used two supplies, one for the front legs and one for the hind legs. The maintainer blames slow response, not the current rating. Source: [issue 42].
- **What they added for batteries.** A 16 g board watches voltage and current, limits the switch-on surge and reads the stop button. Source: [v1.1 page]. It is rated 40 A at 32 V, with adjustable shutdown on low voltage or high current. Source: [power board].
- **Do not copy that board.** Our full battery is 37.8 V, above its 32 V.
- **Do not copy the shutdown without a brake.** Cutting power on low voltage drops a loaded arm.
- **Their pack.** Two 3-cell 850 mAh packs in series: 22.2 V × 0.85 Ah = 18.9 Wh. At 3 to 5 A and 24 V (72 to 120 W) that is 9 to 16 minutes at best. This is our estimate.
- **For us.** The moteus README lists 10 V as the minimum input for every board. From 37.8 V that is a wide margin, so a loose plug or a cut branch is a likelier cause than ordinary sag. This is our judgement. A drive that resets cannot hold a load, so the brake must close by itself.
- **When it fails.** Reading the voltage at the battery misses the drop in the cable.
- **Strength:** medium. Maintainers' experience, no published waveform.
- **Check in under an hour:** record bus voltage at the farthest drive while several unloaded motors accelerate together. This is an easy case. It does not prove the loaded one.
- **Affects:** topics/ROBOTSTOP.md, library/battery/.

## Three things to avoid

### 1. Do not treat a current limit as heat protection

- **What happened.** A student Solo8 build used ODrive boards limited to 10 A. The robot stood in its walking stance on cobblestones, between two tests. One hip motor overheated, melted its printed PLA mount and broke free. The robot collapsed. Source: [student report], pages 71 to 74.
- **It was not the only case.** Earlier, two knee motors began to overheat while the robot tried to carry its own weight in a wide stance. Source: [student report], page 49.
- **Their explanation.** The authors say they are confident it was *not* current overload, because the ODrive would have shut down first. They blame one leg taking extra weight, and little airflow. They think PC-ABS, the plastic ODRI uses, might have survived.
- **Our reading differs.** Extra load heats a motor through its current. A limit of 10 A can allow damaging heat if it is held long enough. Nobody published the current or the winding temperature, so this is an inference.
- **By hand.** 10 A is 0.225 × 10 = 2.25 N·m, or 83% of the module's 12 A figure, with no time limit.
- **ODRI warns of the same thing.** The designer advised against using the module in a 6-joint arm, because long holds overheat the motor. Source: [issue 9].
- **The gap on their board.** The driver has an error code for motor temperature, listed as unused because the board senses no temperature. Source: [CAN].
- **The gap on ours.** In moteus, `enable_motor_temperature` is false by default (`fw/bldc_servo_structs.h` line 569). Our heat pages also found that a real 110 °C on our motor would read about 95 °C.
- **How close is our joint?** Less close than Solo's. See Card 1: about 10 °C of rise at 17.3 N·m, by hand. Heavier leg loads are the open case ([heat report](../heat/REPORT.md)).
- **Rule: fit a winding temperature sensor on every joint that holds a load for long, check its reading against a second thermometer, and set a continuous current limit as well as a peak one.**
- **Strength:** strong that it failed (reported with photos), medium for the cause.
- **Affects:** topics/VIRTUALJOINT.md, library/heat/.

### 2. Do not rely on motor current and a motor-side sensor for output accuracy

- **Stiffness.** At 360 N/m commanded, the leg gave about 266 N/m: 26% low. Below 150 N/m the match was very good. This was slow pushing with no damping. The authors name friction, flexible transmission and motor-side sensing as likely causes. Source: [paper], III-A1.
- **Touch.** With a threshold set to avoid all false alarms, current sensing noticed ground contact about 31 ms late. A 10 g foot switch took about 3 ms at most. Source: [paper], III-A4.
- **Position.** The designer says transmission stretch causes position error at the hand, because there is no sensor on the output. Repeatability was never measured. Source: [issue 9].
- **What this means.** 20,000 counts × 9 = 180,000 counts per joint turn, or 0.002° each. That is resolution, not accuracy. The sensor cannot see play or stretch after the motor.
- **For us it is probably worse.** Current sensing works best with little gear friction. By our model, friction is about 15% of our load torque, against 2 to 3% of peak on Solo.
- **Rule: put a second angle sensor on the output of any joint that must place a hand, and a contact sensor where touch must be noticed within about 10 ms.** The 10 ms line is ours, set between their two results.
- **When it fails.** An output sensor shows play but does not remove it.
- **Strength:** strong for their leg (measured against separate sensors), medium for ours.
- **Affects:** topics/OUTPUTLOOP.md, topics/FORCESENSOR.md.

### 3. Do not copy "cut the power" as the whole stop

- **What they do.** The stop button makes the power board disconnect the battery. Source: [v1.1 page]. We found no brake in the paper or on the build pages we opened.
- **Why it can work for them.** A 2.5 kg robot falling its 0.24 m hip height releases 2.5 × 9.81 × 0.24 = 5.9 J, spread over four legs.
- **Why it fails for us.** Our joint carries 17.3 N·m at 0.4 m, which is 43 N or about 4.4 kg at the hand. Swinging from level to hanging releases 43 × 0.4 = 17 J through one joint.
- **A second gap.** Their damping needs a working link. If the computer goes silent, the driver times out and disables itself, so the joint has no drive torque. If the master board goes silent instead, the computer's library gives up after 50 ms and must be reset by hand ([master board code]; [master board header]). This is our code reading, not a test.
- **Rule: any joint that can drop a load needs a brake that closes when power is lost.** Ours is modelled at 24 to 32 ms.
- **When it fails.** A brake on the motor side holds nothing if the gear slips or a coupling breaks ([HOLDARM](../../topics/HOLDARM.md)).
- **Strength:** strong for the physics.
- **Affects:** topics/ROBOTSTOP.md, RECOMMENDATION.md.

## Smaller lessons

- **Unset limits in a robot model are easy to miss.** The Solo leg model file gives every joint 1,000 for torque, 1,000 for speed and zero friction ([leg model]). The real module gives 2.7 N·m. Read these fields before trusting any downloaded model.
- **Belts were chosen for tooth skipping.** Several were tested. The winner was a steel-cord polyurethane AT3 belt, for low friction and play under high load ([issue 8]). No play figure was given.
- **Stiffness mattered more than strength in the lower legs.** As of August 2022 none had broken, but low sideways stiffness could cause vibration ([issue 48]).
- **A sensor check guards against bad code wheels.** The firmware compares counts at every index pulse and stops with an error if they differ by more than a couple of ticks ([issue 49]).
- **Noise on the index wire looked like a calibration fault.** The student team fixed it with 47 nF from index to ground on their ODrive boards ([student report], page 42).
- **Buying is often right.** The team's newer driver project says off-the-shelf drives are often easier and cheaper, and that building suits specific needs ([driver project]). That supports our current advice.

## Test order

ODRI has no written module test procedure: the [testing page] is empty. The order below is pieced together from their pages.

1. Spin the motor by hand, feel for end play, and check that the code wheel touches nothing ([assembly page]).
2. Connect one module and run the example that moves it in a slow sine. Watch position, speed, current and index detection ([issue 49]).
3. Test one leg on a vertical slide with a force sensor: slow pushes first, then 0.24 m drops, repeated ten times ([paper], III-A).
4. Calibrate the full robot, then balance, walk and jump ([paper], III-B).

## Licences

| Part | Licence | Source |
|---|---|---|
| Mechanics, driver board, wiring and calibration tools | BSD 3-Clause | [hardware repository] |
| Master board | BSD 2-Clause | [master board] |
| Power board | BSD 2-Clause | [power board] |
| Control interface, with limits and calibration | BSD 3-Clause | [control interface] |
| Robot model files | BSD 3-Clause | [model repository] |
| Newer driver boards | BSD 3 | [driver project] |
| Driver firmware (`udriver_firmware`) | **None found** on the repository page. Ask or check file headers before reuse | [firmware repository] |

## What they did NOT publish

"Not found" means it is absent from the paper, the pages listed here and the issue titles, plus about ten general web searches.

- **Gear play.** No figure in degrees, only a description of it as low.
- **Position repeatability.** The designer says it was not measured ([issue 9]).
- **Continuous torque or a heating curve.** Only the 12 A peak figure.
- **Torque accuracy of one module on a bench.** Only leg stiffness was published.
- **Belt life, hours run or failure counts.** The Bolt learning paper names "hardware fragility" but gives no detail.
- **A module test procedure.** A builder asked for it in 2022; the page is still empty.
- **Belt tension.** The assembly page gives no value.
- **What the motors do when the link fails.** The [state machine page] does not say. We had to read code.
- **Battery run time.** The parts page still lists the pack as untested ([parts page]).
- **Power board trip values.** Described as adjustable, with no numbers.
- **A maintained fault list.** The [known issues page] has no entries.

## What we could not check

- The ODRI forum did not load. A repository issue also reports it down. Search listings show threads on a broken Solo-12 leg and on belt friction. They are the best lead on failures.
- The Solo-12 walking paper (ICRA 2021) was blocked by its archive and is not used here.
- A 2024 paper on Solo12 friction ([IEEE 10645148](https://ieeexplore.ieee.org/document/10645148)) did not load. Its values are unverified.
- Repository pages, code and the two learning papers were read through a tool that summarises pages. The main paper, Fadini 2021, the estimator paper and the student report were read as text. Recheck a code line before copying it.

## Experiment cards

**Card 1: does a held 17.3 N·m load overheat our motor?**
- **Why it matters:** this kind of failure dropped the student robot.
- **Method:** hold the load on a real motor with a separate thermometer on the winding. The heat pages already plan the motor test.
- **Expected by hand:** 17.3 ÷ 15 = 1.15 N·m, and 1.15 ÷ 0.083 = 13.9 A before friction. Heat is 1.5 × 13.9² × 0.024 Ω = 7.0 W. At our estimated 1.27 K/W that is 9 °C of rise. At a pessimistic 2.55 K/W with 30% more resistance it is 23 °C.
- **Would change our minds:** a rise above about 40 °C. Then our cooling estimate is wrong by a wide margin.
- **Load:** hardware. **Priority:** medium. The hand sum already answers the simulated version, so a simulation adds little.

**Card 2: does a loaded arm fall with factory timeout settings?**
- **Why it matters:** a replaced or reset-to-factory drive would have mode 12 and the 5 N·m cap, not our settings.
- **Method:** in the joint model, make the robot computer silent while holding 17.3 N·m, with the stop board disabled. Compare factory settings with ours (50 ms, mode 10).
- **Expected by hand:** factory settings leave 17.3 − 5 = 12.3 N·m unopposed at best. For 4.4 kg at 0.4 m (0.70 kg·m²) that is 17.5 rad/s², or 7 m/s² at the hand. It sinks about 35 mm in the first 100 ms after the timeout. Gear friction and rotor inertia, left out here, slow this. Mode 10 should hold.
- **Would change our minds:** the arm holds with factory settings.
- **Already known:** with the stop board working and the arm at top speed, our model's drive lets go 18.5 ms after the computer goes silent and the hand moves 131 mm (VIRTUALJOINT.md, our simulation).
- **Load:** light. **Priority:** high.

## Changed after challenge

1. **Index search.** "Within half a motor turn" was wrong for their own example. It searches one way, so the margin can be about 5.5° on one side.
2. **Index search on a loaded arm** is no longer advised. The habit to copy is the pinned zero.
3. **Damping after an error** was listed as something to copy. For our load it is unsafe, by hand calculation.
4. **moteus timeout.** The page compared only the times. The 5 N·m cap and the mode matter more. Our model already uses mode 10 at 50 ms.
5. **Student motor failure.** The page hid that the authors rule out current overload. Our different reading is now marked as an inference. A second overheating case was added.
6. **Silent computer.** The page said the library stops sending. That happens when the *master board* is silent, after 50 ms.
7. **Friction.** Their value is no longer in the rule. The part that grows with load, which dominates on our joint, was missing. The Bolt claim has no published comparison behind it.
8. **"Add at least 3 mm"** was dropped from the wire rule. It was one repair, with no report that it worked.
9. **Power board.** It is rated 32 V, below our 37.8 V. The page did not say so.
10. **Issue 9** names transmission stretch, not belts.
11. **Card 1** was mostly answerable by hand, so it became a hardware check. **Card 2** now tests the factory settings.
12. **Added:** the table of what suits us and what we follow.

**How it was checked.** The main paper, Fadini 2021, the estimator paper and the student report were searched as text for the figures used here. Repository pages, issues, code and the two learning papers were read through a tool that summarises pages. Not reopened in this check: the parts page, the known issues page, the testing page, the driver class, and most licence entries. "We found no" means targeted searches of our pages, not a full reading.

[paper]: https://arxiv.org/abs/1910.00093
[hardware repository]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware
[module page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/actuator_module_v1/README.md
[assembly page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/actuator_module_v1/details/details_actuator_module_assembly.md
[testing page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/actuator_module_v1/details/details_actuator_module_testing.md
[calibration page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/general/robot_calibration.md
[known issues page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/general/known_issues.md
[Solo12 page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/quadruped_robot_12dof_v1/README.md
[v1.1 page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/quadruped_robot_12dof_v1.1/README.md
[Bolt page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/biped_6dof_v1/README.md
[wiring page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/electronics/details/details_wiring.md
[parts page]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/electronics/details/details_components.md
[issue 8]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/issues/8
[issue 9]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/issues/9
[issue 17]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/issues/17
[issue 36]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/issues/36
[issue 38]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/issues/38
[issue 42]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/issues/42
[issue 48]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/issues/48
[issue 49]: https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/issues/49
[control interface]: https://github.com/open-dynamic-robot-initiative/odri_control_interface
[Solo12 settings]: https://github.com/open-dynamic-robot-initiative/odri_control_interface/blob/main/demos/config_solo12.yaml
[joint code]: https://github.com/open-dynamic-robot-initiative/odri_control_interface/blob/main/src/joint_modules.cpp
[robot code]: https://github.com/open-dynamic-robot-initiative/odri_control_interface/blob/main/src/robot.cpp
[master board]: https://github.com/open-dynamic-robot-initiative/master-board
[master board code]: https://github.com/open-dynamic-robot-initiative/master-board/blob/master/sdk/master_board_sdk/src/master_board_interface.cpp
[driver class]: https://github.com/open-dynamic-robot-initiative/master-board/blob/master/sdk/master_board_sdk/src/motor_driver.cpp
[SPI page]: https://github.com/open-dynamic-robot-initiative/master-board/blob/master/documentation/BLMC_%C2%B5Driver_SPI_interface.md
[state machine page]: https://github.com/open-dynamic-robot-initiative/master-board/blob/master/documentation/masterboard_state_machine.md
[CAN]: https://open-dynamic-robot-initiative.github.io/udriver_firmware/can/can_interface.html
[firmware repository]: https://github.com/open-dynamic-robot-initiative/udriver_firmware
[power board]: https://github.com/open-dynamic-robot-initiative/power-board
[driver project]: https://github.com/open-dynamic-robot-initiative/open-motor-driver-initiative
[model repository]: https://github.com/open-dynamic-robot-initiative/robot_properties_solo
[leg model]: https://github.com/open-dynamic-robot-initiative/robot_properties_solo/blob/master/src/robot_properties_solo/resources/xacro/leg.xacro
[Fadini 2021]: https://iris.unitn.it/retrieve/1e741b92-4e6b-482f-9908-e6d34a717224/ICRA21_fadini.pdf
[Solo12 learning paper]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10366154/
[Bolt learning paper]: https://arxiv.org/html/2508.02194v1
[estimator paper]: https://arxiv.org/pdf/2305.11573
[student report]: https://digital.wpi.edu/downloads/h128nh66c
[calibration code]: https://github.com/open-dynamic-robot-initiative/odri_control_interface/blob/main/src/calibration.cpp
[master board header]: https://github.com/open-dynamic-robot-initiative/master-board/blob/master/sdk/master_board_sdk/include/master_board_sdk/master_board_interface.h
