# Teardown: open robot hands and force-controlled fingers

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Copy how these teams limit and measure a joint. Do not copy their strength, life or current figures.** Their joints are far smaller than ours, and a limp finger drops a cube, not an arm.

**The check found one real gap in our plan: joint angle limits.** Our moteus settings list never mentions them, and our simulation of the real drive firmware switches them off. TriFinger uses two layers of them.

**The best lesson on simulation: set the real controller gains and limits first, then fit friction and rotor inertia.** Together these cut one hand's joint error from 0.80–3.1° to 0.12–0.18°. An earlier version of this page wrongly credited the fit alone.

**None of these hands answers our brake question.** We found no holding brake in the pages we read.

Written 2026-12-23 from papers, repositories and settings files, then challenged the same day against the sources. We built, ran and measured nothing. "Our sum" marks hand arithmetic. Project figures are simulation or estimates. Scope: despite the file name, this page covers hands, not ODrive robots. The ODRI legged robots are in [robot-solo-odri.md](robot-solo-odri.md).

## Terms

- **Current limit:** a cap on motor current, and so roughly on torque.
- **Armature:** the rotor's inertia as felt at the joint. It grows with the gear ratio squared.
- **Homing:** finding the joint's true zero after power-on.
- **Backdrive torque:** the push needed to turn an unpowered joint from outside.
- **RMS:** an average that counts large errors more.

## Do these lessons fit a 10–60 N·m joint at 38 V?

| Lesson | Fits our joints? | Our project |
|---|---|---|
| 1. Five software limits | Yes, but "motor off" needs a brake first | **Partly missed:** no angle limits set |
| 2. Real gains, then fit friction and armature | Yes. One of the two examples is a full-size arm | Followed on paper |
| 3. Match the current cap to the motor fitted | Yes, but a cap does not replace a winding sensor | Followed on paper |
| 4. Home gently, let go, read zero | Only for unloaded joints | Not applicable to the heavy joint, which has an output sensor |
| 5. Planned weak point, timed repair | Repair and spares: yes. Pop-apart joint: no | **Missed:** no spares or repair time in the recommendation |
| Avoid 1. Short lift as a rating | Yes | Followed on paper |
| Avoid 2. Loose cables across a joint | Yes, and our cables are thicker | Followed on paper; exact cable not chosen |
| Avoid 3. A short test called "reliable" | Yes | Followed |

"Followed on paper" means a page plans it. Nothing has been done on hardware.

## The hands at a glance

| Hand | Drive | Longest test we found | What broke or stopped it |
|---|---|---|---|
| [TriFinger](https://arxiv.org/pdf/2008.03596), three fingers of 3 joints | Brushless motor, two belt stages, 9:1 | 79 days, one finger, free air | Belt at 79 days; printed shell at 72 days in a second test |
| TriFingerPro, its industrial version | Essentially the same | One week, two robots, with collisions | Nothing |
| [ROBEL D'Claw and D'Kitty](https://arxiv.org/pdf/1909.11639) | Dynamixel servos; D'Claw is 212.6:1 | About 14,000 training hours over all robots in 12 months | 29 of about 190 motors bought; loose screws |
| [LEAP Hand](https://arxiv.org/pdf/2309.06440), 16 joints | Dynamixel servo in each joint, 288.35:1 | 1 hour | Nothing reported |
| [ORCA](https://arxiv.org/pdf/2504.04259), 17 joints | Servos pulling tendons, cooled by fans | 7 h 17 min run; over 10,000 cycles claimed in all | Fingertip skins and sensor wires |
| [MIDAS](https://arxiv.org/pdf/2607.14487), 13 driven joints | Dynamixel servos, rigid links | 2 h, 5,143 grasps | Motor overheated soon after a 1.2 kg fingertip lift |
| Allegro, as used in [DeXtreme](https://ar5iv.labs.arxiv.org/html/2210.13702) | Geared motors | 10–15 trials, then hours of rest | Ribbon cables broke or burned |

ORCA's summary claims no hardware failure over those cycles. Its own section III-E reports three snapped sensor wires and two worn skins. Read the body of a paper, not its summary.

Sources in the papers: TriFinger 5.5 and Appendix A; ROBEL 5.3 and Table 3; LEAP "Robustness"; ORCA III-A, III-E and IV; MIDAS "Reliability & Repeatability"; DeXtreme 3.3 and Figure 10. The LEAP ratio comes from [MuJoCo Playground](https://arxiv.org/html/2502.08844), C.42. The D'Claw ratio comes from TriFinger's comparison, not from ROBEL.

## Five things to copy

### 1. Stack five software limits, and give each a different job

- **Rule:** use a late-command stop, a second timeout in the drive, angle limits, a current cap and added damping.
- **Numbers:** TriFinger expects a command every 1 ms and shuts down if that is "exceeded substantially". The software can also be set to repeat the last command instead. The industrial version caps current at 2.2 A and adds damping of 0.05–0.09. Its soft limits sit 0.1 to 2.8 rad inside the hard limits. Crossing a soft limit steers the joint back. Crossing a hard limit shuts the robot down.
- **Order matters:** soft limit, then current cap, then damping, then the cap again.
- **Why it works:** each limit catches a different fault. The motor board's timeout still works when the computer has crashed.
- **When it fails:** a loaded arm falls after "motor off" until its brake closes. So on our joints a hard limit must close the brake first. All five also trust the same angle sensor and program.
- **Source:** [TriFinger paper](https://arxiv.org/pdf/2008.03596), 4.6; [settings meanings](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/configuration.html); [order of checks](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/actions_and_observations.html); [trifingerpro.yml](https://raw.githubusercontent.com/open-dynamic-robot-initiative/robot_fingers/master/config/trifingerpro.yml).
- **Type and strength:** maker's description and settings. Medium: no test of each limit is published.

**Compared with our project: partly missed.** From reading the code and pages:

| Limit | moteus as delivered (commit dfd74db) | Our settings list, [PACKAGE](../../topics/PACKAGE.md) |
|---|---|---|
| Lost command | 0.1 s, then mode 12: resists motion but holds no position | 0.05 s, then mode 10: slow down and hold |
| Current cap | 120 A on the x1 | 60 A |
| Motor temperature | Off | On, 110 °C |
| Angle limits, `servopos.position_min` and `position_max` | −0.01 to +0.01 motor turns | **Not mentioned.** Our firmware simulation (level 0) sets them to "none"; we found no setting in the faster model |

- **What moteus does at an angle limit:** it clamps the commanded position. Past the limit, it fades out torque that pushes further out. It refuses to start position control from outside (fault 39).
- **What a limit looks like in our units:** ±70° at the joint is 70 ÷ 360 × 15 = ±2.9 motor turns (our sum).
- **The catch:** after a reset, moteus does not know which motor turn it is on. One turn is 24° at our joint. The limits are right only after the turn has been found again.
- **Source:** `fw/bldc_servo_structs.h` 569–572, 644–654, 673–678 and 784–785; `fw/bldc_servo_control.h` 960–980 and 1727–1733; `fw/bldc_servo_position.h` 814–819; our `independent/commercial/joint/image/chip.py` line 58.
- **Check in an hour:** list all five limits per joint on paper, with the value and what happens next. An empty cell is a finding.
- **Affects:** `topics/PACKAGE.md`, `topics/VIRTUALJOINT.md`.

### 2. Set the real gains, then fit friction and armature

- **Rule:** first copy the drive's true gains, range and limits into the model. Then replay slow, medium and fast single-joint moves and fit two numbers per joint. Judge the result on moves the fit never saw.
- **Numbers, hand:** PyRUA-Dex fitted 44 joints at 10, 50 and 150 °/s. On unseen moves the error was 0.12–0.18° RMS, against 0.80–3.1° with the maker's model. That model also had the wrong gains and at least one wrong joint range, so the gain is not from the fit alone. The real hand missed its own commands by 0.11–0.22°.
- **Numbers, arm:** a team with a UR7e arm aligned its controller, then fitted friction, armature and motor delay. It got under 2° RMS, against about 7° with all three at zero.
- **What 2° means for us:** 0.035 rad × 0.4 m = 14 mm at the hand (our sum). The arm team says small errors still spoiled its harder tasks.
- **Why it works:** friction rules slow moves, and armature rules fast ones.
- **When it fails:** gear play, heat and load can change the fit. Neither team fitted play.
- **Do not copy the guess for friction:** MuJoCo Playground assumed 10% of maximum torque for LEAP. Our cap of 60 A gives about 60 × 0.083 × 15 = 75 N·m, so that rule would say 7.5 N·m. Our own estimate is 0.61 + 0.119 × 17.3 = 2.7 N·m at full load. Both are guesses until measured.
- **Source:** [PyRUA-Dex](https://arxiv.org/pdf/2611.33144), Appendix D.1 and Table 10; [arm team](https://arxiv.org/pdf/2603.15789), Figure 13 and its text; [MuJoCo Playground](https://arxiv.org/html/2502.08844), C.42.
- **Type and strength:** measured. Strong for the method, medium for the size of the gain.
- **Compared with our project: followed on paper.** [BENCHDAY](../../topics/BENCHDAY.md) steps 6, 7 and 9 plan slow strokes, quick strokes and a locked prediction. [excite.md](../identify/excite.md) already notes that slower strokes, under 0.5 rad/s, are still missing.
- **Check in an hour:** compute armature by hand. Ours is 5.69×10⁻⁴ kg·m² × 15² = 0.128 kg·m², a large share next to the link's 0.18.
- **Affects:** `independent/commercial/joint/outside/data.py`, `topics/BENCHDAY.md`.

### 3. Match the current cap to the motor that is fitted

- **Rule:** write one cap per motor type, start with the lowest, and read it back from the drive.
- **Numbers:** LEAP comes with two motor types. Its readme gives about 300 mA for the Lite hand and up to 550 mA for the Full hand, and starts at 300 mA. The Python example sets 350 mA and says to use 550 on the full motors. The paper gives a 600 mA maximum in one test and a 750 mA limit in another.
- **Correction:** this page once read those figures as "start near half". They are limits for two different motors, so that rule had no source.
- **Why it works:** a blocked finger stops pushing harder.
- **When it fails:** a cap does not measure force or heat. It can also leave a loaded joint too weak to hold itself.
- **For our joint:** holding 17.3 N·m needs about 17.3 ÷ (15 × 0.083) = 13.9 A without friction (our sum). The 60 A cap is 4.3 times that, and above the motor maker's 40 A in still air. So the cap cannot protect the winding during a long hold. The winding sensor must.
- **Source:** [LEAP readme](https://raw.githubusercontent.com/leap-hand/LEAP_Hand_API/main/readme.md); [main.py](https://raw.githubusercontent.com/leap-hand/LEAP_Hand_API/main/python/main.py); [paper](https://arxiv.org/pdf/2309.06440), "Robustness"; our [PARTS](../../../../independent/commercial/joint/outside/PARTS.md).
- **Type and strength:** maker's settings. Medium.
- **Compared with our project: followed on paper.** PACKAGE sets 60, 20 and 5 A by joint and switches the winding sensor on. Our bench did not model that sensor. FIRSTJOINT step 8 starts with a low cap.
- **Check in an hour:** read back the cap from every drive and compare it with the written table.
- **Affects:** `topics/PACKAGE.md`, `topics/FIRSTJOINT.md`.

### 4. Home gently, let go, then read the zero, on unloaded joints only

- **Rule:** push lightly to the end stop, release the torque, wait, then record the angle.
- **Numbers:** TriFinger's industrial version searches with 0.2–0.3 N·m. Our sum from the open motor module (2.5 N·m at 12 A) puts its 2.2 A cap near 0.46 N·m, so the search uses about 45–65% of the allowed torque. This assumes both versions share a motor constant.
- **Why it works:** the structure bends while pushed, so the pushed angle varies between runs.
- **Also copy the parking move:** TriFinger ends each run in a pose from which the next homing cannot get stuck.
- **ORCA's version:** it drives each joint to both stops and scales motor travel to the known joint range.
- **When it fails:** a loaded arm falls away from the stop when released. Our 17.3 N·m load is about 58 times a 0.3 N·m push. The maker's guide also asks that a joint at rest without torque stays put.
- **Source:** [homing guide](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/homing.html); [settings meanings](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/configuration.html), shutdown trajectory; [motor module](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/actuator_module_v1/README.md); [ORCA](https://arxiv.org/pdf/2504.04259), II-F.
- **Type and strength:** maker's method. Medium: two teams use stops, but we found no repeat error in degrees.
- **Compared with our project: not applicable to the heavy joint.** It finds its motor turn from the output sensor. [COMMISSIONING](../../COMMISSIONING.md) uses an end-stop push for another job, finding a slipping coupling. The method may suit fingers and wrists.
- **Check in an hour:** home an unloaded joint ten times and record the spread.
- **Affects:** `COMMISSIONING.md`.

### 5. Time a repair and buy spares; keep weak points for fingers

- **Rule:** time a motor swap before building 24 joints, and order spares with the first batch.
- **Repair numbers:** ISyHand's expert took 5 min 8 s on average over five joints, from 3:22 to 7:26. MIDAS swaps a whole finger in under 15 minutes on average. Ours will take longer: a brake, a keyed shaft and a gear must come apart.
- **Failure numbers:** ROBEL logged 29 broken motors in about 14,000 robot-hours, or one per 480. Its robots have 9 or 12 motors, so that is roughly one per 4,300–5,800 motor-hours (our sum). For scale only: 24 such joints would see one failure per 180–240 hours.
- **Limits of that figure:** ROBEL calls its counts approximate. They include early development, and the team says its later version is much more reliable. These are small servos, not our motors.
- **Weak points:** ORCA holds bearings in open grooves, so a finger joint pops out instead of cracking.
- **Check the screws too:** ROBEL's most common upkeep was loose screws, which the team blames on vibration from repeated impacts.
- **When it fails:** a joint that pops apart is unsafe where it carries an arm. For large joints, use padded end stops instead.
- **Source:** [ISyHand](https://arxiv.org/pdf/2509.26236), "Motor repair time"; [MIDAS](https://arxiv.org/pdf/2607.14487), modularity text in the design section; [ROBEL](https://arxiv.org/pdf/1909.11639), 5.3 and Table 3; [ORCA](https://arxiv.org/pdf/2504.04259), II-B.
- **Type and strength:** measured counts and times. Medium for repair, low for our failure rate.
- **Compared with our project: missed.** RECOMMENDATION names no spares and no repair time. [BRUSHED](../../topics/BRUSHED.md) assumes 5% of drives fail a year. ROBEL broke about 15% of the motors it bought in 12 months, though that counts motors, not drives. [HOLDARM](../../topics/HOLDARM.md) does ask for damped end stops.
- **Check in an hour:** time one swap on an unpowered joint, cables and calibration included.
- **Affects:** `RECOMMENDATION.md`, `topics/BRUSHED.md`.

## Three things to avoid

### 1. Do not quote a short lift as a strength rating

- **Rule:** rate a joint by what it holds once its temperature is steady.
- **Numbers:** MIDAS lifted 1.2 kg on one fingertip, and the motor overheated shortly after. Its repeated-grasp test, load not stated, settled near 49 °C. In LEAP's test, Allegro began failing after 15 minutes of lifting a 25 g toy five times a second. The authors blame motor heat. LEAP held 2 kg on a fingertip for an hour at about 250 mA.
- **State the cooling too:** ORCA's steady 2.5 h test used side-mounted fans.
- **Why:** torque appears at once, while heat builds over minutes.
- **When a short figure is fine:** for a push that lasts seconds, with time to cool.
- **Source:** [MIDAS](https://arxiv.org/pdf/2607.14487), Fig. 8 and "Reliability & Repeatability"; [LEAP](https://arxiv.org/pdf/2309.06440), Figs. 7 and 8; [ORCA](https://arxiv.org/pdf/2504.04259), III-A.
- **Strength:** strong for the rule. The Allegro result comes from a rival hand's authors.
- **Compared with our project: followed on paper.** FIRSTJOINT step 15 holds until the heat levels off, and [THERMAL](../../topics/THERMAL.md) separates holds from bursts.
- **Affects:** `topics/THERMAL.md`, `topics/FIRSTJOINT.md`.

### 2. Do not run thin or loose cables across a moving joint

- **Rule:** cycle-test the cable and its connector as a part of the joint.
- **Numbers:** ORCA's thin copper sensor wires snapped in three fingers after about 4,500–7,000 grasps. All breaks were near the two knuckle joints. At its 4 s test cycle, that is only 5–8 hours (our sum).
- **Second case:** DeXtreme's Allegro ribbon cables broke or burned. The team glued the cable ends to keep connectors tight.
- **What to do instead:** choose cable with a published bending life. Our [wear page](../wiring/wear.md) found one guaranteed for 5 to 10 million twists. ISyHand pre-bends and covers its cables, but publishes no cycle test.
- **When it fails:** a covered cable is harder to inspect.
- **Fit to our joint:** only partly. ORCA's wires are far thinner than a 38 V supply cable. Our brake, sensor and stop wires are the closer match.
- **Source:** [ORCA](https://arxiv.org/pdf/2504.04259), III-E and IV-C; [DeXtreme](https://ar5iv.labs.arxiv.org/html/2210.13702), 3.3 and Fig. 10; [ISyHand](https://arxiv.org/pdf/2509.26236), "Cabling".
- **Strength:** strong that thin cables fail, from two teams. Weak on which fix works.
- **Compared with our project: followed on paper.** The wear page covers bend radius, clamping and a bend test. No thin enough robot cable has been chosen yet.
- **Affects:** `topics/PACKAGE.md`, `topics/STOPBOARD.md`.

### 3. Do not call one or two hours "reliable"

- **Rule:** state the hours, the cycles, the load and why the test ended.
- **Numbers:** the headline tests lasted 1 h (LEAP), 2 h (MIDAS) and 2.5 h (ORCA). TriFinger's two breaks came at 72 and 79 days, or about 1,730 and 1,900 hours (our sum).
- **Hours alone mislead:** LEAP's hour at 5 moves a second is up to 18,000 moves (our sum). ORCA's 2.5 hours were 2,250 grasps.
- **Why:** wear needs cycles, and heat needs hours. A short test finds heat and assembly faults only.
- **Limits of the TriFinger figure:** two tests, one finger each, fast motion in free air. The authors say it is not statistically significant.
- **Source:** [TriFinger](https://arxiv.org/pdf/2008.03596), 5.5; the LEAP, MIDAS and ORCA tests above.
- **Strength:** medium. The designs and loads differ.
- **Compared with our project: followed.** [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) states its 0.122 simulated hours and says they give no safe false-stop rate.
- **Affects:** `STATUS.md`, `topics/BENCHDAY.md`.

## Touch and force from current

- **Use current for touch and medium grips, not for gram-level force.** Our [finger page](../sensing/fingers.md) holds the detailed evidence. Its best current-only errors were 0.10 N and 0.17 N RMS, both with a fitted map. This applies to fingers, not to our heavy joint.
- **Low gearing helps, but does not decide it.** TriFinger publishes no force error in newtons.
- **Measure backdrive torque; do not infer it from the ratio.** MIDAS measured about 0.02 N·m on every driven joint, using a force gauge with the motors off. Copy this test on a bare gear. A joint with its brake closed cannot show it.
- **A touch switch is a modest first step.** ORCA's film sensor detected 0.05 N in its first test. On another finger with worn skin, one needed 6.38 N. A third showed no change after thousands of grasps. Recheck the threshold regularly.

## What can be reused, and under which licence

| Part | Licence seen | Note |
|---|---|---|
| TriFinger motor module | [BSD 3-Clause](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/actuator_module_v1/README.md) | The paper says the industrial version is not open |
| TriFinger control software and [simulation](https://github.com/open-dynamic-robot-initiative/trifinger_simulation) | BSD 3-Clause | Best source here for limits and homing |
| LEAP code and [simulation](https://github.com/leap-hand/LEAP_Hand_Sim) | MIT | |
| LEAP CAD | [CC BY-NC-SA](https://raw.githubusercontent.com/leap-hand/LEAP_Hand_API/main/readme.md) | **No commercial use** |
| ORCA control code | [MIT](https://github.com/orcahand/orca_core) | |
| ORCA hardware files | [CC BY 4.0](https://github.com/orcahand/orcahand_hardware) | Credit required; grants no patent rights |
| ROBEL | [Apache 2.0](https://github.com/google-research/robel) | Archived, read-only |
| MuJoCo Playground, with a LEAP model | [Apache 2.0](https://github.com/google-deepmind/mujoco_playground) | Check whether the LEAP model carries its own terms |
| MIDAS, ISyHand | Unverified | The MIDAS paper is CC BY 4.0. That does not cover its design files |

The challenge rechecked the two LEAP licences only. The other rows stand as first written.

## What they did not publish

"Not found" means not in the papers and pages linked here. It does not mean nobody has it.

- **Gear play in degrees.** One extra web search also found no figure for an open hand.
- **Brakes, or how far anything drops at power loss.**
- **Battery and supply protection.** LEAP asks for 5 V. We found no fuse, inrush or returned-energy figures. Nothing here helps with a 38 V battery.
- **How late is too late.** TriFinger's paper gives no number for the delay that triggers a stop, or for the motor board's timeout.
- **Failure rate per motor-hour.** ROBEL gives robot-hours and motors bought, not motors in service.
- **Cable life after the fix**, for ISyHand's covered routing or DeXtreme's glue.
- **ORCA's pop-out force** and how often a joint pops by accident.
- **A staged test order**, from bare motor to full hand. TriFinger offers a [single-finger test](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/hardware_testing.html) but no pass limits.
- **Self-test limits.** The [2022 TriFinger contest paper](https://arxiv.org/html/2308.07741v3), 3.2, reports automatic self-tests after every run, without the limits in the part we read.

## Experiment cards

**A. Switch on moteus angle limits in the virtual joint**

- **Question:** do angle limits shorten a wrong-command fault without stopping healthy work?
- **Why it matters:** our settings list omits them, so nobody has tested them.
- **Method:** set the limits 5° outside the planned path. Repeat healthy jobs, a wild position order, and a restart one motor turn off.
- **Expected by hand:** a wild position order ends near the limit. A restart one turn off moves the limits by 24°, so they give no protection there. A frozen program is unchanged.
- **Would change our minds:** any healthy job stopped, or torque lost while holding a load near the limit.
- **Load:** heavy (simulation). **Priority:** high.

**B. Fit our joint's friction and armature**

- **Question:** do two fitted numbers make our simulated joint follow the real one?
- **Why it matters:** fall and stop results depend on both.
- **Method:** use BENCHDAY steps 6 and 7. Add strokes under 0.5 rad/s, keep some moves out of the fit, and repeat warm.
- **Expected by hand:** armature near 0.128 kg·m². Fixed friction near 0.6 N·m, with BENCHDAY accepting 0.17 to 1.05.
- **Would change our minds:** error on unseen moves stays above twice the joint's own tracking error. Then add gear play or load-dependent friction.
- **Load:** hardware, then light. **Priority:** high, once a joint exists.

**C. Bend-test the joint cable**

- **Question:** does our cable and connector outlive the short tests above?
- **Method:** flex an unpowered cable through the joint's full angle while logging its continuity at low voltage. The wear page holds the full card.
- **Expected by hand:** 10,000 bends at 4 s each take 11 hours, which only passes ORCA's failure range. The wear page's goal of 1.8 million bends takes 500 hours at one a second.
- **Would change our minds:** any momentary break before the goal.
- **Load:** hardware. **Priority:** medium.

## Changed after challenge

Eight papers were reopened as PDF text. TriFinger's web pages, LEAP's code, DeXtreme and MuJoCo Playground were reread through a text converter.

1. **Simulation headline corrected.** The 0.80–3.1° case also had wrong controller gains and limits, so friction and armature did not earn the whole gain.
2. **The "second team" is now named as a UR7e arm.** It is the example closest to our joints.
3. **"Start near half the current" withdrawn.** LEAP's 300 and 550 mA belong to two different motors.
4. **Angle limits found missing** from our settings list and switched off in our firmware simulation. Card A is new.
5. **moteus timeout described properly.** As delivered it does not hold position after a lost command. Our list changes that.
6. **ROBEL's rate restated per motor**, with motors bought and the team's own caution.
7. **Omitted evidence added:** TriFingerPro's clean week, ORCA's fans, the 25 g load in the Allegro test, and MIDAS's 15-minute finger swap.
8. **ORCA's touch figures separated.** The 0.05 N and 6.38 N results come from different tests, so the "128 times" comparison is gone.
9. **Hours and cycles separated** in the reliability rule.
10. **Fit to 10–60 N·m at 38 V and a project comparison added** to every lesson. Homing and pop-apart joints do not transfer to the heavy joint.

**Not rechecked:** the ORCA code page, the 2022 contest paper, the single-finger test page and most licences.
