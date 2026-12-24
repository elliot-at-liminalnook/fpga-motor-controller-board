# Teardown: Berkeley Humanoid and Berkeley Humanoid Lite

**Copy their order of work: start limp, ramp slowly, find a known angle at power-up, and test the gear before the robot. Do not copy their numbers or the Lite's drive protection.** The Lite's printed gear and its 24 V drive do not suit a 10 to 60 N·m joint at 38 V.

**What we were missing,** most useful first:

1. Touch an end stop at every start. It is a cheap check for one of the two single faults that passed every guard in our [virtual joint](../../topics/VIRTUALJOINT.md).
2. Load-test the bare gear, on more than one unit, before building the joint around it.
3. Put paint marks and thread locker into the first joint's build steps.

Two different robots share the name:

| | Berkeley Humanoid (2024) | Berkeley Humanoid Lite (2025) |
|---|---|---|
| Joints | 12, legs only | 22, plus two grippers |
| Mass | 16 kg | 16 kg |
| Parts cost | $9,955 without arms | $4,312 at US prices |
| Gears | Planetary, 9:1, steel | Cycloidal, 15:1, printed in PLA plastic |
| Peak joint torque | 9.7 to 81.1 N·m (sustained 4.6 to 34.2) | No rating in the paper. Tested up to 20 N·m |
| Drives | Their own | Bought ST board, about 24 V, own open firmware |
| Joint network | EtherCAT, 1 to 4 kHz | Four CAN buses, 1 Mbit/s, 250 Hz |
| Hardware files | We found none | CAD, print files, parts list, wiring diagram |
| Source | [paper B](https://arxiv.org/html/2407.21781), 3.1, Tables 2 and 3 | [paper L](https://arxiv.org/html/2504.17249), III-A, IV-B, Tables I to III |

A *cycloidal* gear uses a wobbling disc with large lobes, so many teeth share the load. The 15:1 ratio is in the [published drive settings](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite-Lowlevel/main/robot_configuration.backup.json) and the [motor page](https://berkeley-humanoid-lite.gitbook.io/docs/in-depth-contents/motor-characterization).

**How this was read.** Papers, web guides and code were opened on 2026-12-23, by a first reader and again by a challenger. Both used a page-reading tool that summarises, so code readings are medium confidence. Plots were not readable. Nothing was run. Numbers about our own joint are arithmetic or simulation, never measurements.

## Does it suit our joint, and do we already do it?

Our example joint: 17.3 N·m load, hand 0.4 m out, 15:1, 37.8 V, moteus x1.

| Point | Suits 10 to 60 N·m at 38 V? | Our project |
|---|---|---|
| 1. Low torque cap at first | The idea yes, the 30% no. Add a speed cap | **Followed** on the bench |
| 2. Damping, ramp, control | Only with a brake or a support | **Followed**, brake instead of damping |
| 3. Known angle at power-up | Yes | **Partly missed**: joint sensor yes, end-stop touch no |
| 4. Measure friction and inertia | Yes | **Followed** as a plan. Randomised training: not applicable yet |
| 5. Test the gear alone, several units | Yes. The printed gear itself does not suit | **Missed** in the build steps, proposed in our library |
| A1. No one-second wait | Yes | **Followed**: 50 ms, or 20 ms with our own firmware |
| A2. Prove each protection | Yes, more so at 38 V | **Followed** in simulation, no hardware test yet |
| A3. Screws and magnet | Yes | **Partly missed**: advised in our upkeep page, absent from the build steps |

## Five things to copy

### 1. Start with a low torque cap and a low speed cap

- **Claim:** both robots walked with torque capped below what the motors can do.
- **Lite:** all 12 leg joints are capped at 6 N·m in the [walking settings](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite/main/configs/policy_biped_25hz_a.yaml), `effort_limits`. Paper L, V-A, calls it 30% of the actuator's limit.
- **2024 robot:** its [README](https://raw.githubusercontent.com/HybridRobotics/isaac_berkeley_humanoid/main/README.md) says torque is "limited for safety reasons". Comparing its [model file](https://raw.githubusercontent.com/HybridRobotics/isaac_berkeley_humanoid/main/exts/berkeley_humanoid/berkeley_humanoid/assets/berkeley_humanoid.py) with paper B, Table 2 gives:

| Joint (motor matched by rotor inertia) | Cap | Peak | Share of peak | Share of sustained |
|---|---:|---:|---:|---:|
| Knee, 10413 | 30 N·m | 81.1 N·m | 37% | 88% |
| Hip pitch, 8518 | 30 N·m | 62.6 N·m | 48% | 115% |
| Other hip joints and ankle pitch, 8513 | 20 N·m | 45.3 N·m | 44% | 106% |
| Ankle roll, 5013 | 5 N·m | 9.7 N·m | 52% | 109% |

- **So 30% is not a rule.** It depends on what you divide by. The Lite's 20 N·m is a [simulator limit](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite-Assets/main/data/robots/berkeley_humanoid/berkeley_humanoid_lite/mjcf/berkeley_humanoid_lite_biped.xml) (`forcerange`). Against the motor's 2.64 N·m × 15 = 39.6 N·m, listed in [a later paper](https://arxiv.org/pdf/2611.24142), Table II, the same 6 N·m is 15%.
- **A pattern, but only one team's:** the 2024 caps sit near the *sustained* rating, not near a fixed share of peak.
- **Why it works:** a wrong command does less damage, and training with the same cap keeps simulation honest.
- **When it fails for us:** a cap also limits braking. Holding takes 17.3 N·m. Suppose the cap is 25 N·m. Then 25 − 17.3 = 7.7 N·m is left to stop a falling arm. With 0.308 kg·m² that is 25 rad/s². From 6 rad/s the arm needs 6² / (2 × 25) = 0.72 rad, or **0.29 m** at the hand. From 1 rad/s it needs only 8 mm. Gear friction, left out here, helps. So cap speed as well.
- **Type:** code reading and maker's statement. **Strength:** medium for the idea, weak for any percentage. The two robots share a laboratory.
- **Check in an hour:** compare the drive's torque limit with the simulator's, joint by joint. Then do the braking sum above.
- **Our project: followed.** [BENCHDAY](../../topics/BENCHDAY.md) limits angle, speed, torque and voltage in every step. [FIRSTJOINT](../../topics/FIRSTJOINT.md) starts with a low current limit.

### 2. Give every start the same steps, and know who holds the load in each

*Damping* means the motor resists motion but does not hold a position.

- **Claim:** the Lite starts in damping, ramps to a start pose in a fixed time, then hands over to the walking controller. The operator asks for each step.
- **Value:** the ramp adds 1/200 per 4 ms cycle, so 200 × 0.004 s = 0.8 s. One Ctrl+C gives damping. The second turns the joints off.
- **Source:** [`real_humanoid.cpp`](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite-Lowlevel/main/csrc/real_humanoid.cpp), control loop and `stop()`; the [low-level README](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite-Lowlevel/main/README.md).
- **Its damping is not a controlled torque.** The firmware sets all three phase outputs to zero duty ([`motor_controller.c`](https://raw.githubusercontent.com/T-K-233/Recoil-Motor-Controller-BESC/main/Recoil-Motor-Controller-B-G431B-ESC1/Core/Src/motor_controller.c), `MotorController_update`). With the timer mode in `main.c`, we read that as all low-side switches on, which shorts the motor. Then speed and winding resistance set the current, not the 20 A limit. Torque is zero at standstill.
- **For our joint:** a shorted motor lets the arm sink. Low-speed estimate: 0.083² / (1.5 × 0.0271 Ω) × 15² = 38 N·m·s/rad, so 17.3 / 38 = 0.45 rad/s, or 0.18 m/s at the hand.
- **Why it works:** a joint never jumps from an unknown position to a commanded one.
- **When it fails:** with a loaded arm, unless a brake or a support carries it. Also, the code ignores the operator's *joystick* exit until the ramp ends, though the README says it works "at any time". Make every state leave for the safe one at once.
- **Type:** code reading. **Strength:** medium. The short is our inference from two files.
- **Check in an hour:** list our states, who holds the load in each, and the way out of each.
- **Our project: followed.** The brake holds the load, and BENCHDAY tests it before the arm is raised.

### 3. Touch a known angle at every power-up, even with a joint sensor

- **Claim:** a sensor that reads one motor turn cannot tell which turn it is on. Behind a 15:1 gear, the reading repeats every 360° / 15 = **24°** at the joint.
- **Their method:** move each leg joint by hand to its mechanical stop, keep the extreme reading, subtract the known stop angle. See [`calibrate_joints.py`](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite-Lowlevel/main/scripts/calibrate_joints.py). The README asks for it after each power cycle.
- **Their exception is too generous for us.** The maintainer says no new calibration is needed if the joint moved less than 24° while off ([issue 48](https://github.com/HybridRobotics/Berkeley-Humanoid-Lite/issues/48)). By geometry, picking the *nearest* turn is safe only within ±12°. A drive that merely restarts within one turn can be wrong after a much smaller move across the zero mark.
- **Better:** a sensor on the output. moteus can use one at power-on to settle which turn it is on (vendor `docs/reference/configuration.md`, `motor_position.output.reference_source`). Our joint does this.
- **Still a gap:** if that joint sensor itself slips by about 24° while off, both sensors agree and are wrong. In our simulation nobody noticed on 16 of 16 machines, and the hand was 173 mm off its path (middle value).
- **Why the stop closes the gap:** it is a third, independent angle. A slip of 24° is 419 mrad. Gear play is about 35 mrad on the worst new kit gear reported to us ([play](../gears/play.md)). So the signal is about 12 times larger than the play.
- **When it fails:** when the stop is missing, soft, moved or not reached. The Lite print files lacked a limit-stop part until [2025-08-23](https://berkeley-humanoid-lite.gitbook.io/docs/releases). The script covers 12 leg joints, not the arms.
- **Type:** maker's statement plus arithmetic. **Strength:** strong for the 24°, because geometry proves it.
- **Check in an hour:** on paper, list where each joint rests when off, and whether a stop is there.
- **Our project: partly missed.** VIRTUALJOINT names the end-stop touch as "not tried". FIRSTJOINT already rests the arm on its lower stop with the supply off. Reading the angle there before opening the brake would cost no extra part. See card A.

### 4. Measure friction and rotor inertia, then check that the number reaches every model

*Reflected inertia* is the rotor's inertia felt at the joint. It grows with the gear ratio squared.

- **Claim:** the 2024 team measured each actuator's friction and put rotor inertia in the model. They did not randomise motor strength or controller gains (paper B, 4.2).
- **They still randomised other things:** ground friction 0.2 to 1.25, link mass ±10%, joint friction ±10%, rotor inertia up to +5% (Table 6).
- **Values:** the paper prints no friction numbers. The model file uses 0.1 to 1.0 N·m static friction. The README blames cogging, the motor's magnetic notchiness.
- **Hand check:** largest rotor 1.5 × 10⁻⁴ kg·m² × 9² = 0.0122 kg·m². The model file has the same product.
- **Result:** forward speed error was 0.058 m/s on hardware and 0.051 m/s in simulation. Sideways it was 0.116 against 0.086 m/s, a third worse. This is one 60 s trial (paper B, 5.2). It does not prove which step helped.
- **When it fails:** when the measurement does not reach the model. The Lite [motor page](https://berkeley-humanoid-lite.gitbook.io/docs/in-depth-contents/motor-characterization) gives 0.0224 kg·m² for the large joint. Its [training model](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite-Assets/main/berkeley_humanoid_lite_assets/robots/berkeley_humanoid_lite.py) uses 0.007 and its MuJoCo model 0.005, which is 3.2 and 4.5 times less. The page treats the rotor as a thin shell, so its own figure is probably high.
- **The Lite does the opposite on gains:** it varies them by ±20% ([training settings](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite/main/source/berkeley_humanoid_lite/berkeley_humanoid_lite/tasks/locomotion/velocity/config/biped/env_cfg.py)). Both robots walked, so the recipe is not settled.
- **Type:** measured result, code reading. **Strength:** strong for "inertia times ratio squared", medium for the rest.
- **Check in an hour:** compute rotor inertia × ratio² by hand and compare it with every model file.
- **Our project: followed as a plan.** `data.py` computes (5.33 + 0.26 + 0.10) × 10⁻⁴ × 15² = 0.128 kg·m². BENCHDAY steps 6 and 7 measure friction and inertia. Until then both are estimates. Randomised training is not applicable while we train no controller.

### 5. Test the bare gear, on several units, before building around it

- **Claim:** the Lite team tested efficiency, stiffness, wear, unit spread and play as separate tests. The paper gives no dates, so "before the robot" is our advice, not their record.

| Test | Result, measured by the authors | Paper L |
|---|---|---|
| Efficiency | About 90% over most of the range, 24 V supply | IV-A |
| Stiffness | 319 N·m/rad, fitted from 4 to 10 N·m | IV-B |
| Wear | 60 h swinging 0.5 kg at 0.5 m; play grew | IV-C |
| Torque error | Within ±0.5 N·m, six units, two printers | IV-D |
| Play | At most 0.0229 rad (1.31°), six new units | IV-E |

- **The printed gear does not suit our joint.** A 17.3 N·m load would twist it 17.3 / 319 = 0.054 rad, or 22 mm at the hand. That extends the fit past its 10 N·m end. Play adds up to 0.0229 rad × 400 mm = 9.2 mm.
- **It would also trip our own guard.** Twist plus play is 0.077 rad. Our stop board allows 0.065 rad between motor and joint angle.
- **Our estimates are looser than they look:** nominal stiffness is 1,614 N·m/rad and nominal play 0.010 rad. Simulated machines already draw play from 0.002 to 0.030 rad, which covers the Lite. They draw stiffness from 807 to 2,421, which does not.
- **When it fails:** the wear test was light. Gravity gave at most 0.5 kg × 9.81 m/s² × 0.5 m = 2.5 N·m. If the swing was a sine of ±67.5° at 0.5 Hz, acceleration adds up to 0.125 kg·m² × 11.6 rad/s² = 1.5 N·m. The sum, 3.9 N·m, is 20% of the 20 N·m tested. It says little about life at full load.
- **Type:** measured. **Strength:** medium, one laboratory.
- **Check in an hour:** with power disconnected and no load on the arm, lock the motor shaft and read play on a dial gauge. Repeat on every unit.
- **Our project: missed in the build steps.** The [friction page](../gears/friction.md) already proposes a gear-alone friction test, but FIRSTJOINT has no such step. BENCHDAY measures play and friction only on the finished joint, and on one unit. The maker of our kit gear publishes no play, friction or stiffness. See card C.

## Three things to avoid

### A1. Do not accept a one-second wait after lost messages

- **Claim:** the Lite drive enters damping 1,000 ms after its last message. Messages normally come every 4 ms, so about 250 are missed first.
- **Source:** `motor_controller.c` sets 1,000; [`app.c`](https://raw.githubusercontent.com/T-K-233/Recoil-Motor-Controller-BESC/main/Recoil-Motor-Controller-B-G431B-ESC1/Core/Src/app.c) acts on it.
- **It watches messages, not the program.** We found no hardware watchdog in `main.c`. If the processor freezes, nothing we read switches the motor off.
- **The computer waits too:** its [CAN read](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite-Lowlevel/main/csrc/socketcan.cpp) allows 1 s, prints an error and carries on. One dead joint could therefore stall the others. That is our reading, not a reported fault.
- **moteus as delivered:** 0.1 s, then damping with at most 5 N·m (vendor `fw/bldc_servo_structs.h`, lines 644 to 654).
- **Watch the units of that 5 N·m.** It is joint torque only if `rotor_to_output_ratio` holds the real gear ratio. Our [settings list](../../topics/PACKAGE.md) leaves that at 1, so it means 5 N·m at the *motor*, or up to 75 N·m at the joint before friction. The cap is then no problem.
- **Damping still lets the arm sink.** With our gains it gives about 15 N·m·s/rad, so 17.3 / 15 = 1.2 rad/s, or 0.5 m/s at the hand, before friction.
- **Our project: followed.** PACKAGE sets 50 ms, then "slow down and hold" (mode 10). The virtual joint adds a permission that ends after 20 ms, and the brake closes. FLEET warns that 20 ms alone stopped healthy arms.
- **Type:** code reading. **Strength:** strong as a rule, medium on exact behaviour.

### A2. Do not take "it walks" as proof that the drive is protected

- **Claim:** over- and under-voltage limits are 0.0 for every joint in the settings file. We found no code that compares bus voltage with them in `motor_controller.c`, `app.c`, `powerstage.c` or [`current_controller.c`](https://raw.githubusercontent.com/T-K-233/Recoil-Motor-Controller-BESC/main/Recoil-Motor-Controller-B-G431B-ESC1/Core/Src/current_controller.c).
- **Also missing there:** a temperature check and a trip on measured current. The 20 A limit clips only the *requested* current. `main.c` switches off both of the timer's hardware break inputs.
- **What it does have:** an encoder read failure leads to damping, and torque is clamped to the set limit.
- **Joint range:** the drive can clamp position, but the published limits are plus and minus infinity. The leg code does not clamp either.
- **The board does not suit 38 V.** An ST employee says it is designed for [up to six lithium cells](https://community.st.com/power-management-53/hi-i-red-the-manual-for-um2516-b-g431b-esc1-it-states-it-can-be-connected-with-a-lipo-s3-to-s6-the-specification-however-states-voltages-up-to-60-v-is-it-possible-to-use-a-lipo-s10-or-is-there-another-development-board-which-i-could-use-instead-19546); the 60 V in its data is the transistor rating. We could not open the board manual.
- **It could not even see 38 V.** The [firmware settings](https://raw.githubusercontent.com/T-K-233/Recoil-Motor-Controller-BESC/main/Recoil-Motor-Controller-B-G431B-ESC1/Core/Inc/motor_controller_conf.h) scale the voltage input as 3.3 V × 187 / 18 = 34.3 V at full reading. Our full battery is 37.8 V.
- **Why it matters:** a braking motor pushes energy back and raises the bus voltage.
- **Do instead:** list each protection, its set value, and a test that makes it act.
- **Our project: followed in simulation.** PACKAGE lists the values and VIRTUALJOINT plays the faults. No protection has acted on real hardware.
- **Limit of this finding:** protection built into the ST board's chips was not checked. We did not read every firmware file.
- **Type:** code reading. **Confidence:** medium. **Affects:** `library/open/drives.md` point 16, which had not read the current-controller file.

### A3. Do not trust glue, unlocked screws or thin solder pads

- **Claim:** the 2024 robot had 38 recorded falls during testing and debugging. Two hardware failures were reported, from "loose screws and glue" (paper B, 5.3 and Table 4). The paper does not say that falls caused them, so do not turn this into a failure rate.
- **Lite weak points:** its [actuator guide](https://berkeley-humanoid-lite.gitbook.io/docs/getting-started-with-hardware/building-the-actuator) calls the drive's CAN pads "very fragile". It fixes the sensor magnet with **hot glue** and does not mention thread locker.
- **Why it matters:** if the magnet slips, the drive has the wrong rotor angle and torque can fall or reverse. This is our reasoning; no slip was reported.
- **Do instead:** hold the magnet mechanically or with a proper structural adhesive, use thread locker with a paint mark, and clamp every cable.
- **Strength:** medium. **Check in an hour:** look at the paint marks after each test session.
- **Our project: partly missed.** The [upkeep page](../upkeep/service.md) asks for paint marks and thread locker, above all on the M3 screws of the motor face. We did not find them in FIRSTJOINT's steps.

## Smaller details worth having

| Detail | Our project |
|---|---|
| **One data bus per limb,** at most six joints on each ([joint table](https://berkeley-humanoid-lite.gitbook.io/docs/in-depth-contents/joint-id-mapping)) | FLEET counts drives per bus. **Do not copy it for power:** a supply branch per limb felled more robots than cutting one joint ([ROBOTSTOP](../../topics/ROBOTSTOP.md), simulated) |
| **Calibrate the motor free first,** about 1 A supply current, then small gains and torque ([setup guide](https://berkeley-humanoid-lite.gitbook.io/docs/getting-started-with-hardware/flashing-the-motor-controllers)) | Followed: FIRSTJOINT step 9 |
| **Power joints:** XT60 on the main cable, XT30 at each actuator. Lever connectors are for debugging ([robot guide](https://berkeley-humanoid-lite.gitbook.io/docs/getting-started-with-hardware/building-the-robot)) | moteus also uses XT30, and its maker asks for strain relief |
| **Print strength:** through-screws and brass posts stop layers splitting. Parts fit a 200 mm cube (paper L, III-C2) | Not applicable to a bought metal gear |
| **Cable life:** the 2024 robot runs cables through hollow shafts to reduce tearing (paper B, 3.3) | Not applicable: our kit gear drives through a hex shaft, and we found no cable passage in it |
| **Battery:** six cells, 4,000 mAh, about 30 minutes (paper L, III-A). At an assumed 3.7 V per cell that is 89 Wh, or about 180 W average | For comparison only |
| **Rates:** Lite policy 25 Hz, messages 250 Hz, position loop 2 kHz, current loop 10 kHz | For comparison only |

**Test order we reconstructed for the Lite:** ping one drive, calibrate the free motor, move one actuator gently, test the gearbox, train, repeat in a second simulator, reference the joints, damp, ramp, walk. No source gives this as one list.

## What broke and what they changed

| Item | What happened | Source |
|---|---|---|
| Lite print files | 6512 files fixed 2025-05-21. Wrong 5010 housing replaced and missing limit stop added 2025-08-23 | [Release log](https://berkeley-humanoid-lite.gitbook.io/docs/releases) |
| Lite parts list | Swapped bearing descriptions and a missing bearing fixed, May 2025 | Release log |
| Lite motor calibration | Procedure description corrected, 2025-07-07 | Release log |
| Lite joint limits | Wrong values in the guide corrected, 2025-11-10 | Release log |
| Lite motion sensor | Hand-wired unit replaced by a USB unit | Robot guide |
| Lite actuators | The lead author said none had broken by November 2025. No hours given | [University article](https://engineering.berkeley.edu/news/2025/11/building-bots-on-a-budget/) |
| 2024 robot | Range, play, weight and strength listed for improvement | Paper B, 6 |

**Lesson:** order one actuator's parts first. The first release was 2025-04-28, and corrections went on for more than six months.

## Licences

| Part | Licence | Use |
|---|---|---|
| Lite main code | [MIT](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite/main/README.md) | Reuse with the notice |
| Lite robot models and other assets | [CC BY-SA 4.0](https://raw.githubusercontent.com/HybridRobotics/Berkeley-Humanoid-Lite-Assets/main/LICENCE) | Credit; shared changes keep the licence |
| Lite CAD and print files | Hosted elsewhere; the licence on those pages is unverified | Check before copying |
| Lite drive firmware | [MIT](https://github.com/T-K-233/Recoil-Motor-Controller-BESC) | Reuse with the notice |
| Lite low-level robot code | **None listed** in its [repository record](https://api.github.com/repos/HybridRobotics/Berkeley-Humanoid-Lite-Lowlevel) | Read for ideas; ask before copying |
| 2024 training code | [BSD-3-Clause](https://raw.githubusercontent.com/HybridRobotics/isaac_berkeley_humanoid/main/LICENCE) | Reuse with the notice |
| 2024 mechanics and drives | No files found | Nothing to reuse |

The challenger rechecked only the low-level code's record. The other rows are the first reader's.

## What they did not publish

"Not found" means not in the two papers, the Lite guide pages opened, or the code files opened. The full parts list is a linked spreadsheet that we did not open.

- **Brakes.** Neither paper mentions a holding brake, nor how a loaded arm is held after power loss.
- **Emergency stop, fuse, pre-charge and battery cut-off.** Not found for the Lite. Paper B names a power board but gives no protection details.
- **Continuous torque and temperature for the Lite.** Paper L, VI, says heat in the printed structure needs more study. Do not turn 20 N·m into a continuous rating.
- **Gear life under real load.** Only the light 60 h test. Final play is plotted, not stated in the text.
- **How play was measured.** No test load is given.
- **Play of the 2024 metal gears.** Listed for improvement, with no number.
- **Lite walking speed, distance and falls.** Not reported.
- **Which screws and which glue failed.** Not reported.
- **Independent rebuild results.** Two general web searches found press reports but no build log with wear, heat or breakage. That is weak evidence, not proof of reliability.

## Two corrections for readers of other pages

- 0.0229 rad is the **maximum** play over six Lite units, and 0.0042 rad is the spread. The later paper [2611.24142](https://arxiv.org/pdf/2611.24142), Table II, prints them as 1.312 ± 0.241°. Its footnote then invites reading 1.312° as a mean.
- Paper L disagrees with itself. The Figure 10 caption says efficiency stays stable. Section IV-C says it fell and then recovered.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Does an end-stop reading at start catch a joint sensor that slipped by one motor turn?**
- *Why:* this fault passed every guard on 16 of 16 simulated machines.
- *Method:* in the virtual joint, start with the arm resting on its lower stop and the brake closed. Compare the joint angle with the stored stop angle. Refuse to open the brake above 0.1 rad.
- *By hand:* the slip is 0.419 rad. Play of 0.035 rad plus some twist stays well below 0.1. So every such slip is caught and no healthy start is refused.
- *Would change our minds:* a healthy machine is refused, or the arm does not reliably rest on the stop.
- *Load:* light. *Priority:* high.

**B. After lost messages, is it better to slow down and then brake, or to let go and brake at once?**
- *Why:* PACKAGE slows down under control. The virtual joint lets go and relies on the brake.
- *Method:* silence the robot computer at 6 rad/s downwards. Compare both on the same 16 machines.
- *By hand, counted from the moment the drive reacts:* slowing at 100 rad/s² takes 6² / 200 = 0.18 rad, or 72 mm. Letting go speeds the arm up at 17.3 / 0.308 = 56 rad/s² for 28 ms, to 7.6 rad/s over 0.19 rad. A 4 N·m motor brake then leaves 60 − 17.3 = 43 N·m, or 139 rad/s², which needs 0.21 rad. The sum is 0.40 rad, or about 160 mm.
- *Would change our minds:* less than 20 mm between them, or the controlled slow-down fails when the drive itself is the fault.
- *Load:* light. *Priority:* medium.

**C. How much do three units of our kit gear differ?**
- *Why:* its maker publishes no play, stiffness or friction, and our whole model rests on estimates.
- *Method:* no motor and no power. Lock the input, load the output with a small known torque both ways, and read a dial gauge. Repeat on three units.
- *By hand:* at 1,614 N·m/rad, 5 N·m twists 3.1 mrad, or 0.31 mm at 100 mm radius. Play of 10 to 35 mrad shows as 1.0 to 3.5 mm.
- *Would change our minds:* play above 35 mrad, or stiffness below 807 N·m/rad.
- *Load:* hardware. *Priority:* high, before the joint's frame is designed.

## Changed after challenge

| Was | Now | Why |
|---|---|---|
| "Cap torque at about 30%" | Low torque cap plus speed cap; no percentage | The same cap is 15% or 30% depending on the rating used. The sister robot uses 37 to 52% of peak. A tight cap also weakens braking |
| 5 N·m moteus timeout torque "would not hold the arm" | It is motor torque in our settings, up to 75 N·m at the joint. The arm sinks because damping holds no position | Vendor code and our PACKAGE settings |
| Old card on message loss | Replaced by card B | It assumed the wrong torque, and the virtual joint already plays a silent computer |
| Old card on 0.0229 rad play | Removed | Our simulated machines already draw play up to 0.030 rad |
| Lite damping taken as a normal damping mode | A shorted motor, by our reading | Zero duty on all three phases |
| "Within 24° no new calibration" passed on without comment | ±12° at best | Geometry |
| 2 failures in 38 falls "= 5%" | No rate | The paper does not link the failures to falls |
| Wear torque 2.5 N·m, 12% | About 3.9 N·m, 20% | Acceleration was left out |
| Friction values credited to paper B | Credited to its model file | The paper prints none |
| Only the better, forward speed error given | Sideways error added | It is a third worse on hardware |
| 14 AWG actuator wire | Removed | Not on the two guide pages we reopened |
| Not covered | Fit with 38 V: six-cell board, voltage reading that ends at 34.3 V, printed gear that would trip our guard | New check |
| Not covered | Followed / missed / not applicable for each point | Asked for in the challenge |

**Confirmed on reopening:** the 1,000 ms wait, zero voltage limits, infinite position limits, 0.8 s ramp, 24° repeat, 319 N·m/rad, 0.0229 rad, the inertia mismatch, and the 38 falls.
