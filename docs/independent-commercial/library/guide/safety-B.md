# Safety rules learned from things that failed (collector B)

Written 2026-12-23. Reading only: nothing here was built, simulated or measured by us.

**Conclusion.** The accidents we read about rarely needed an exotic fault. People reached into a machine that was stopped but not isolated. A safety check lived inside the thing it was checking. A warning stop was cleared automatically. A brake was trusted without a test. The ten rules below target those causes.

**How the sources were read.** "Text read" means we searched or read the source's own text. "Page summary" means a web tool summarised the page for us, so check the wording before quoting it.

**Our numbers.** Project figures are hand estimates from the virtual joint: 17.3 N.m load, hand 0.4 m out, 15:1 gear, brake closing in 24 to 32 ms. They ignore friction and gear losses.

## The rules

### 1. Before a hand goes in, remove the power and block the joint; a stop or an open gate is not enough

- **Why it works:** a stop is a request to a control circuit. The circuit can be restarted by a sensor, a program or another person. Isolation means the energy cannot arrive.
- **What failed:** a worker entered a robot cage through an interlocked gate, which stopped the robot but did not isolate it. While freeing the arm he tripped a light sensor. The robot cycled, struck his arm and injected it with grease.
- **More evidence:** Korea recorded 369 robot accidents with injured operators from 2009 to 2019. Maintenance made up 43% and installation or preparation 11%. Entering or touching a dangerous part was the direct cause in 148 of them (40%).
- **When it fails:** unplugging does not remove gravity, springs or charged capacitors. A raised arm needs a prop or pin as well. Some fault-finding needs power; then keep people out of reach.
- **Strength:** strong. An accident case, a national data set and combat-robot rules agree.
- **Sources:** [OSHA lubrication-robot case](https://www.osha.gov/etools/lockout-tagout/case-studies/automotive-lubrication-robotics) (page summary). [Korean accident study, Figs. 6 and 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC8640605/) (page summary). [SPARC rules v1.6](https://sparc.tools/SPARC_Robot_Construction_Specifications_v1.6.pdf), 3.4.3 to 3.4.6 and 8.3 (text read): a visible lock on moving weapons, a manual battery disconnect that can be operated within 15 s, and full shutdown in under 60 s.
- **Check in under an hour:** on the drawing, mark for each joint the battery disconnect, the capacitor discharge path and the place for a pin or prop. Any blank is a design gap.

### 2. Test a holding brake at 1.3 times the load torque, at least every 8 hours of use, and before anyone goes under the arm

- **Why it works:** wear or oil can lower a brake's torque without any outward sign. The motor can push against the closed brake and reveal it.
- **Our number:** 1.3 x 17.3 N.m = 22.5 N.m at the arm. Through 15:1 that is 22.5 / 15 = 1.50 N.m at a motor-side brake.
- **When it fails:** a static test does not prove stopping ability; the German sheet says so. A motor-side brake also holds nothing if the gear or coupling breaks. For long or frequent stays under an axis the sheet asks for redundant holding, not only a test.
- **Strength:** strong for the method. It is accident insurers' guidance, written with robot makers and citing accident history. It gives no accident counts. It covers industrial axes, so using it on a small robot is our choice.
- **Source:** [DGUV FBHM-005, English](https://publikationen.dguv.de/widgets/pdf/download/article/4334), sections 1, 3 and 4, and Table 2 items 2.1 to 2.6, p. 9-10 (text read).
- **Project gap:** our [STOPBOARD](../../topics/STOPBOARD.md) proposal tests the brake at each start. That leaves long sessions and "before going under" uncovered.
- **Check in under an hour:** on paper, confirm that the motor can make 1.50 N.m plus losses against a closed brake. The powered test is hardware work, with the arm where a slip cannot hurt anyone.

### 3. Put the watchdog outside the processor it watches, and make every critical task prove it is alive

A watchdog is a timer that forces a safe state unless it is regularly told that all is well.

- **Why it works:** a crashed program cannot be trusted to run its own safety code. A timer interrupt can keep telling the watchdog "all is well" after the important task has died.
- **What failed, 1:** in 1994 the Clementine spacecraft's processor hung with thrusters on. The thruster time limit was in the same software, so it hung too. Controllers sent software resets for 20 minutes, all ignored. A hardware reset worked, but the fuel was nearly gone. The built-in watchdog had been left unused.
- **What failed, 2:** in the Toyota throttle court case, expert testimony said a hardware timer routine fed the watchdog. It could not see the death of the task that held most of the fail-safes. Toyota's side disputed that this caused crashes.
- **When it fails:** a watchdog sees silence, not wrong answers. It does not catch a live program giving a bad command. A reset is also not a safe state by itself: the brake must close and the drive outputs must go off.
- **Strength:** strong. Two well-documented cases and two independent authors agree.
- **Sources:** Ganssle, "Building a Great Watchdog", 2004, opening section and "Summary: What's Wrong With Many Internal WDTs" ([archived copy](https://madness.tmok.com/~sukovic/old_site/repair/www.ganssle.com/watchdogs.pdf), text read; the author's own page redirected us). [Koopman, Toyota case study slides](https://docenti.ing.unipi.it/~a008669/didattica/FMSS/koopman14_toyota_ua_slides.pdf), slides 27, 31, 44 and 45 (text read).
- **Check in under an hour:** list each critical task. Ask of each: "if only this one stops, what notices, and is that thing on another chip?"

### 4. Never clear a protective stop automatically; a person must find the cause first

- **Why it works:** a protective stop is evidence. Clearing it in code hides the evidence and repeats the overload.
- **What failed:** some UR10 arms could loosen at the elbow joint, and the joint could fail. Returned robots had logged thousands of protective stops, each reset within milliseconds. The maker told users to remove automatic resets and to make resuming a deliberate act.
- **When it fails:** a robot that stops falsely many times a day teaches people to click through. Fix the false stops; do not automate the click. A balancing robot may need an automatic recovery, but it should still log and count the event.
- **Strength:** medium to strong. It is one maker's field notice, and the maker had an interest in blaming use. The mechanism is plain.
- **Source:** [Universal Robots safety notice, CB3 UR10, 24 September 2019](https://universal-robots.com/articles/ur/safety/product-alert-safety-notice-for-cb3-ur10) (page summary).
- **Check in under an hour:** search our code and the drive's settings for any path from "fault" to "running" without a person. Moteus already latches its command timeout until it gets a stop command ([configuration reference](https://mjbots.github.io/moteus/reference/configuration/), `servo.default_timeout_s`). A host program that sends that stop command by itself defeats the latch.

### 5. Design out places where a body can be trapped; being clamped is worse than being bumped

- **Why it works:** a free body moves away and limits the force. A trapped body takes whatever the motors and moving mass can give. Near a straight arm, a small torque makes a very large force.
- **What failed:** in 1984 a worker died, pinned between the back of an industrial robot and a steel post. The post stood outside the arm's working zone, where he apparently felt safe.
- **More evidence:** in the Korean data 52% of accidents were catching or crushing, against 36% impact.
- **Numbers:** a DLR simulation of a clamped upper jaw gave 1.2 kN at 2 m/s for a light arm, which breaks it, and 0.6 kN at 1 m/s, which does not. The paper uses 660 N as the breaking force.
- **Our number:** force = torque / lever. At 0.4 m, 17.3 N.m gives 43 N. It reaches 660 N when the effective lever shrinks to 17.3 / 660 = 0.026 m. So a gap closing within about 26 mm of the joint, or an arm nearly straight, can reach a bone-breaking force at ordinary load torque.
- **When it fails:** gaps cannot all be removed from a robot with 24 joints. Then use covers, joint limits that stop short of straight, and distance. Free impacts still hurt: the same paper finds 0.5 to 1.0 m/s enough to break most facial bones with a heavy robot.
- **Strength:** strong for the ranking; medium for the force figures, which are simulated for one bone.
- **Sources:** [NIOSH 85-103](https://stacks.cdc.gov/view/cdc/148644/cdc_148644_DS1.pdf), Background and A.3 (text read). [Haddadin and others, DLR, 2007](https://elib.dlr.de/53004/1/HaddadinSafePhyscalHumanRobotbook_isrr2007.pdf), section 3.3, Table 1 and section 4 (text read). Korean study as in rule 1, Figs. 5 and 6.
- **Check in under an hour:** move the CAD model through its range. List every gap that closes, including those behind the arm and against the stand.

### 6. Decide what each joint does when commands stop, and test it by pulling the cable

- **Why it works:** links fail when it is least convenient. Without a chosen reaction, the robot carries out its last command.
- **What failed:** at the 2015 DARPA Robotics Challenge one team lost contact with its robot for at least six minutes in a zone that promised full contact. The authors report their understanding that another robot, CHIMP, lost contact while driving and crashed the car. It could have been programmed to stop.
- **Our number:** moteus by default expects a command at least every 100 ms. If all torque vanished, a free load would fall 0.5 x 9.81 x 0.1^2 = 0.049 m in that time. In the brake's 32 ms it would fall 0.005 m. These are upper estimates for torque loss, not for a motor driving the wrong way.
- **When it fails:** no single reaction suits every joint. Going limp drops an arm, and freezing can tip a walking robot. Also, moteus uses an endless time limit for commands typed in its diagnostic console, so a bench test there proves nothing about the real link.
- **Strength:** strong. Failures in the field, and SPARC 7.4.2 also requires autonomy to fail to "off" on loss of radio or power.
- **Sources:** [Atkeson and others, "What Happened at the DRC"](http://chenggang-liu.com/publications/jfr-what.pdf), p. 11 (text read). SPARC as in rule 1. Moteus documents in our vendor copy: `docs/troubleshooting/no-motion.md`, `docs/troubleshooting/timeout-mode-11.md` and `servo.timeout_mode` in `docs/reference/configuration.md` (text read).
- **Check in under an hour:** write one line per joint: time limit, reaction, and why. Pulling the cable is a later hardware test on an unloaded, guarded joint.

### 7. Run new code at 250 mm/s or less, from outside the arm's reach, with one person whose only job is the stop

- **Why it works:** new code is when the motion is least known. Low speed buys reaction time, and distance works even if the speed limit fails.
- **What failed:** OSHA describes a worker struck by unexpected motion while programming. He had no enabling device, which is a grip switch that allows motion only while held. Separately, an autonomous robot at an unofficial FIRST event broke through the field border and went through a small crowd. Nobody was hurt.
- **Our number:** 0.25 m/s at 0.4 m is 0.625 rad/s at the arm. Times 15 that is 9.4 rad/s, or 1.5 turns per second at the motor.
- **When it fails:** a limit set in the drive relies on the drive and its angle sensor. With a wrong angle, the limit is wrong too. 250 mm/s is also not a safe speed for a trapped hand (rule 5).
- **Strength:** strong as practice; medium for the number. We found no published origin for 250 mm/s.
- **Sources:** [OSHA Technical Manual, robot chapter](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4), V.4 example 1, VI.4.4 and VIII.1 (page summary). [FIRST, "Rogue Robots", 2016](https://www.firstinspires.org/community-blog/2016-rogue-robots) (page summary). [Illinois robot arm rules](https://robotics.illinois.edu/robot-manipulator-safety-rules/) also ask for a hand on the stop and a second person; that page is marked out of date (page summary).
- **Check in under an hour:** write the 1.5 turns per second limit into the first-run settings file and have a second person read it back.

### 8. Stop with the motor, hold with the brake; use the brake to stop only when the drive cannot

- **Why it works:** every stop from speed wears the brake, and a holding test does not show the lost stopping ability.
- **When it fails:** if the drive itself is the fault, the brake must close at once. So the brake still has to survive some full-speed stops. Count them.
- **Strength:** medium to strong. One authoritative source, which applies it to emergency stops where the risk assessment allows. We found no published failure count.
- **Source:** DGUV FBHM-005 as in rule 2, section 4 and Table 2 item 1.6 (text read). It calls this stop category 1: a controlled stop first, then power off.
- **Check in under an hour:** list every event that closes the brake. Mark each as "motor stops first" or "brake at once", with a reason. Compare the second group with the brake maker's limit for stops from speed.

### 9. Never leave a lithium pack charging alone, and never charge with its protection bypassed

- **Why it works:** the protection board is what catches one bad cell in a pack that looks normal in total. A person or a fire-resistant box covers the case where it does not.
- **What failed:** in June 2016 JPL's RoboSimian robot was destroyed by a battery fire during charging. A UC Santa Barbara lab reported a battery explosion (photos dated October 2024). It was put out and then caught fire again.
- **When it fails:** a person nearby is a lookout, not protection, and should leave rather than fight a pack fire. We found no public test showing that a given charging box contains a pack of our size.
- **Strength:** strong for the hazard. Medium for the RoboSimian cause: press reports disagree between a bypassed or badly set protection system and a damaged cell. NASA's own notice was no longer online.
- **Sources:** [UCSB lessons learned](https://www.ehs.ucsb.edu/sites/default/files/docs/ls/Lithium%20Battery%20Incident.pdf), p. 1 (text read; it does not state the cause). [Engadget on NASA's inquiry](https://www.engadget.com/2016/10/28/lithium-battery-failure-wipes-out-darpa-robot-at-nasa/) and [Gizmodo on the damaged-cell suspicion](https://gizmodo.com/this-is-why-you-should-take-lithium-ion-battery-fires-v-1788281947) (page summaries).
- **Check in under an hour:** confirm on the wiring drawing that the charger cannot reach the cells except through the protection board. Choose the charging place before buying the pack.

### 10. Give the operator one large stop and few choices; plan for operator mistakes

- **Why it works:** people under time pressure make mistakes even after months of practice.
- **What failed:** all six top teams at the 2015 DARPA finals had major operator errors that led to a fall, a reset, a long delay or a failed task. One team's automatic error detector simply froze the robot, which gave the operator time to step in and prevented several falls.
- **When it fails:** a stop button helps only against faults slower than a person. A runaway joint needs the automatic path in rule 3. Freezing suits a robot that is steady at that moment, not one in mid-step.
- **Strength:** strong for "operators err": many teams reported it themselves. Medium for the remedy, which is the authors' opinion.
- **Source:** Atkeson and others as in rule 6, section 2.1 p. 2, and the passages on early detection (p. 5) and operator errors (text read).
- **Check in under an hour:** ask someone new to stop the simulated robot without help. If they search for the control, change the screen.

## Rules rejected, and why

| Rule | Why it was left out |
|---|---|
| "Robots under 250 mm/s are safe" | It is a limit for manual work, not proof of safety. Clamping force can be high at any speed. |
| "At 2 m/s no robot can seriously hurt a head" | The DLR result covers unclamped heads and car-crash injury scales. The same paper predicts broken facial bones at lower speeds. |
| "An emergency stop makes the robot safe" | It may drop an arm or a walking robot, and it does not isolate energy. See rules 1 and 6. |
| "Enough simulation and testing will find the bugs" | Three strong DARPA teams still had bugs that caused falls or poor performance after extensive testing (same paper, section 2.4). |
| "86% of cobot incidents are human error" | It appears on a vendor blog. We could not trace a primary source. |
| "Never run a balancing program while the robot hangs from a tether" | Sensible, but the cause of the 2025 Unitree H1 video rests on a social-media explanation. We found no engineering report. Folklore for now. |
| "Always use a safety tether" | DARPA teams disagreed: some said tethers slowed development. Use one for a first run, but the evidence does not support "always". |
| "Cutting the supply in a stop destroys drives by regeneration" | A real mechanism, but we found only patents and vendor articles, no robot incident report. It belongs in the power chapter. |
| "A buddy must be present" as its own rule | NIOSH recommends it (A.5), and it is folded into rule 7. |

## Findings that affect project pages

| Claim | Value and conditions | Evidence type | Confidence | Page affected |
|---|---|---|---|---|
| Brake test torque | 1.3 x load: 22.5 N.m at the arm, 1.50 N.m at the motor, no losses | insurer guidance plus our estimate | high for 1.3; medium for our figure, since losses are ignored | topics/STOPBOARD.md, topics/VIRTUALJOINT.md |
| A passed holding test does not prove stopping ability | static test only | insurer guidance | high, stated directly | topics/STOPBOARD.md |
| Clamping reaches 660 N at a lever of 26 mm or less | 17.3 N.m, static | our estimate from a published threshold | medium: one bone, one paper | topics/ROBOTSTOP.md |
| Load falls up to 49 mm in the default 100 ms command timeout | torque fully lost, free load | our estimate from the maker's default | medium: upper estimate, ignores motor inertia | topics/VIRTUALJOINT.md |

## Experiment cards

**Card 1: Does the brake test find a weak brake?**
- Why it matters: rule 2 relies on it.
- Method: in the joint model, lower the brake torque in steps and apply 1.50 N.m from the motor with the brake closed.
- Expected by hand: slip appears once brake torque falls below 1.50 N.m, before the load itself (17.3 / 15 = 1.15 N.m) would slip.
- Would change our minds: gear friction hides the slip, or the motor overheats before the test ends.
- Load: light. Priority: high.

**Card 2: What does each timeout reaction do to a loaded arm?**
- Why it matters: rule 6 needs one choice per joint.
- Method: in the joint model, stop commands and compare the moteus modes 0 (off), 10 (slow down and hold), 12 (zero velocity) and 15 (brake), with and without the spring brake.
- Expected by hand: mode 0 without the spring brake falls up to 0.5 x g x t^2; mode 10 holds.
- Would change our minds: mode 10 moves the hand more than the spring brake alone, about 5 mm for torque loss.
- Load: light. Priority: high.

## What we could not find

- **A public accident report from a university robot lab with a powered arm.** Two general searches gave rules and industrial cases only. Labs may keep such reports private.
- **A published case of a small robot's holding brake failing and hurting someone.** Two searches gave service manuals and guidance, not incidents.
- **An open-source drive runaway with an injury report.** One search gave forum threads and a hobby servo log.
