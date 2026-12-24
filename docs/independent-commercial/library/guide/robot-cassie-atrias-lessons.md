# Lessons from ATRIAS, Cassie and the DARPA challenge teams: stop when a wire breaks, let each drive act alone when orders stop, and grade the stops

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

*2026-12-23. Desk reading only. Nothing was run. Hand sums are ours. Figures for our own robot are simulation or estimates, not measurements. This version has been challenged against its sources; the [changes](#changed-after-challenge) are at the end.*

## The answer

**Most of what went wrong was ordinary: an operator's slip, a hot forearm, one bad wire, a rushed repair.** The six top teams at the 2015 DARPA finals all had a major operator error. We found no fall blamed on slow motor-current control in what we read.

**We already follow the two cheapest lessons on paper.** A broken stop wire stops the motors, and a drive that hears nothing acts by itself after 50 ms.

**Three lessons are missed:**

1. **Our slow-stepping controller needs far better joint zeros than the published Cassie controllers were trained for.** Half our simulated robots failed at a 0.8° spread. One Cassie controller was trained with errors up to ±2.9° (copy 5).
2. **We found no rule that freezes the arms when the robot starts to push itself over.** Two teams had one, and one published its limits: warn at 2 cm, stop at 4 cm (copy 4).
3. **We found no plan to keep the robot computer alive when the motors pull the supply down** (smaller findings).

## Who they are

| Robot | What it is | Useful numbers |
|---|---|---|
| **ATRIAS** (Oregon State) | Two-legged research robot, 6 motors, bought drives | 62 kg with batteries; 50:1 leg gears; 44.4 V nominal, 10 Ah; about 30 min of stepping |
| **Cassie** (Agility Robotics) | Two-legged robot sold to labs, 10 motors | 31 kg, of which about 4 kg battery; about 4 h of walking claimed |
| **DARPA finals teams, 2015** | Large rescue robots, many of them the hydraulic Atlas | One Atlas team saw a failure every few hours, or at most days |

Sources: [ATRIAS design paper, 2016][A16] pp. 1, 7, 8; [ATRIAS show paper, 2018][A18] pp. 6, 12; [Michigan Cassie paper][MI] section II; [DARPA review paper][DR] p. 3. Page numbers are PDF pages.

## Do these suit a 10 to 60 N·m joint at 38 V?

| Idea | Suits us? | Ours today |
|---|---|---|
| Copy 1, stop loop | **Yes.** It is a signal, so motor voltage and torque do not matter | **Followed on paper.** One test missing |
| Copy 2, part that breaks | **Only sideways, at the foot.** Never between brake and load | **Missed**, but no leg is drawn yet |
| Copy 3, one freedom at a time | **Yes** | **Followed** for one joint. **Missed** for the robot on its battery |
| Copy 4, freeze on own mistakes | **Yes** for a robot with feet down. Not applicable to a bench joint | **Missed** |
| Copy 5, Cassie's numbers and sloppiness | **Partly.** Cassie's hip and knee motors are stronger than ours | **Missed** in size; the kinds of error are followed |
| Copy 6, drive acts when orders stop | **Yes** | **Followed** in settings, not on hardware |
| Avoid 1, one harsh stop | **Yes** | **Partly followed** |
| Avoid 2, uncounted rotor inertia | **Yes** | **Followed**, but the arm in the model is too light |
| Avoid 3, going on after a repair | **Yes** | **Partly followed** |

"Missed" means not found by targeted searches of our topic and library pages.

## Six things to copy

### 1. Make a broken stop wire stop the motors

- **Rule:** wire the stop line as a loop that must be held high for the motors to run. One cut wire must stop every drive the loop serves.
- **What they did:** the button, a computer stop and a severed wire all remove the same signal. Motor current then goes off and every interface board enters its stop state.
- **Why it works:** the fault that disables the safety line is itself detected.
- **When it fails:** a short to the high side holds the line up. So opening the wires does not prove everything.
- **Strength:** medium. One team's published design, with no failure count.
- **Source:** [A18][A18] p. 6, "Electrical/Software Overview". *Evidence:* published design. *Confidence:* high that it was described this way.
- **Suits us:** yes. Ours is a 24 V signal, apart from the 38 V motor supply.
- **Our project: followed on paper.** [STOPBOARD](../../topics/STOPBOARD.md) uses a loop of 24 V out and back through two normally closed contacts. The drive's stop wire in [FAULTWIRE](../../topics/FAULTWIRE.md) also stops when opened. That page lists the matching weak point: a stop wire shorted to ground reads as "run".
- **Still missing:** a check that opens **every** connector of the robot-wide loop, not only the button.
- **A conflict to respect:** a loop that cuts all drives fells a stepping robot. [ROBOTSTOP](../../topics/ROBOTSTOP.md) wants "foot down, then stand" first. Keep the loop as the last level (avoid 1).
- **Check in under an hour:** motors disconnected. Open each connector in turn. Every drive must report "stopped" every time.

### 2. Choose the part that breaks sideways, and hang the robot on a slack line

- **Rule:** put one cheap part in each lower leg that breaks under a sideways push before the gear or bearing does. Keep a loose safety line on the torso until falls are proven harmless.
- **What they did:** ATRIAS had 8 "mechanical fuses" at the knees: nylon pins and screws that let the shins break away to the left or right. Strain gauges measured the side load. The line stayed slack, so it did not help the robot balance.
- **Why it works:** the authors say repairs to bearings, gears and carbon legs would halt progress, while the fuses are easy to refit.
- **When it fails:** it protects only the direction it was designed for.
- **Do not copy it into our drive path.** In our joint the brake sits on the motor side. A pin that breaks between gear and arm drops the arm with the brake closed. Our own planned stop can already load that path with 84 N·m ([BENCHDAY](../../topics/BENCHDAY.md), simulation), so a pin set for 10 to 60 N·m would break in a healthy stop.
- **Strength:** medium. One team, with a clear reason. The breaking load is not given.
- **Source:** [A18][A18] figure 2 and p. 4; [A16][A16] p. 9 and figure 7. *Evidence:* published design. *Confidence:* high.
- **Our project: line followed, fuse missed.** [gantry](../support/gantry.md) covers the line. It also reports teams that banned lines, because they made operators too careful; the [DR][DR] review says the same. No leg frame is drawn, so the fuse costs nothing to plan now.
- **Check:** by hand, list the weakest part for a sideways push at the foot. If it is a gear or bearing, the rule is not met.

### 3. Add one freedom at a time, and rehearse on the real battery

- **Rule:** simulation, then a boom that guides the robot, then stepping in place on a slack line, then pushes, then travel. Do not go on after one good run: 20 clean runs in a row still allow a true failure rate of up to 14%.
- **What they did:** ATRIAS followed about that order. It crossed a 15 cm platform in 11 tests out of 11, and gave 7 public shows without a fall.
- **Hand sum:** with no failure in *n* tries, the 95% upper limit is 1 − 0.05^(1/n). For 7 tries that is 35%, for 11 it is 24%, for 20 it is 14%. This assumes the tries are independent and alike.
- **An example of counting:** Cassie's switch from stepping to standing worked in under 10% of tries, on hardware and in simulation. Waiting for the right moment in the step raised it to about 2 in 3. A small speed correction then gave success in all of more than 20 trials. The paper does not say how many of those 20 were on hardware.
- **Why the battery matters:** the WPI-CMU team had to change several well-tested settings slightly at the event. They suspected their first run on a battery.
- **When it fails:** a boom hides sideways balance, so success there says nothing about full 3-D walking.
- **Strength:** strong as common practice. ATRIAS describes the whole order. The Michigan Cassie team went from simulation to a gantry, then stepping in place, then speed. The Berkeley Cassie team used two simulators before the robot. Nobody compared it with another order. The battery point is only a guess by the team.
- **Sources:** [A18][A18] pp. 9 to 11 and 14; [MI][MI] section III.G; [Cassie 100 m paper][C100] section V.C; [DR][DR] p. 2; [Berkeley Cassie paper][BK] section IV. *Evidence:* reported counts, except the battery cause. *Confidence:* high on the counts.
- **Our project: followed for one joint.** [BENCHDAY](../../topics/BENCHDAY.md) gates each step on earlier ones and raises the arm only at step 6. The zero-failure sum is also in [testing-A](testing-A.md).
- **Missed for the robot:** we found no step that repeats the final tests on the real pack. It matters at 38 V, because a pack sags and rises where a bench supply does not.

### 4. Watch for the robot's own mistakes, freeze the arms early, and refuse out-of-order steps

- **Rule:** with the feet down, stop the arms but keep balancing when the balance point drifts. Start from the one published pair of limits: warn at about 2 cm, stop the arms at 4 cm. Let software, not a paper list, refuse the next mode until the last one is off.
- **Term:** the *capture point* is where the robot would have to step to come to rest. It moves towards the edge of the foot before a fall.
- **What WPI-CMU did:** it corrected the capture point for the outside push it estimated. When the point left a safe area, the arms froze **with the balance controller still running**. The team says this saved the robot twice at the finals. In one case a failed forearm was pushing it over.
- **What IHMC did:** a beep from about 2 cm of error, faster as it grew. Above 4 cm, arm motion stopped and the queued actions were cleared. The source says this prevented some falls against walls and fixed objects.
- **The opposite case:** MIT's Atlas fell and broke an arm. One item on a checklist had been skipped: turning off the driving controller.
- **Why it works:** the review says falls were often caused by the robot pushing itself over, not by an outside shove.
- **When it fails:** in mid-step. WPI-CMU says the point moves a lot during walking, and used the rule for arm work. It walked slowly, 4 s a step, so that it could pause anywhere. Its event log also says one freeze should have come earlier.
- **The limits are not ours.** 2 and 4 cm belong to an Atlas, which has bigger feet and much more mass. Scale them to our foot in simulation.
- **Strength:** strong for "operators err": all six top teams. Medium for the freeze: two teams with the same robot, no controlled test.
- **Sources:** [No Falls paper][NF] pp. 2, 3, 6 and 7; [DR][DR] pp. 2, 5; [event log][EV], MIT and WPI-CMU entries. *Evidence:* user reports and logged data. *Confidence:* high.
- **Our project: missed.** [ROBOTSTOP](../../topics/ROBOTSTOP.md) starts from a joint that has already stopped. It has the right reaction, "stop the plan, keep balancing". We found no early trigger for a healthy robot that pushes too hard. In mid-step we agree with the sources: [STEPPING](../../topics/STEPPING.md) found freezing every joint the worst choice.
- **Check in under an hour:** on paper, list every mode change. For each, name the line of code that refuses it while the previous mode is active.

### 5. Use Cassie's published numbers as a sanity check, and make our simulation sloppier

- **Rule:** try joint-zero errors of ±0.05 rad (±2.9°), joint damping (drag that grows with speed) of 0.5 to 3.5 times and link mass of 0.5 to 1.7 times. Try delay up to 30 ms as a separate test. If the robot falls, you have found which quantity must be measured well.
- **Two teams, two recipes. Do not merge them.**
  - *Stairs team:* the three ranges above, plus floor friction 0.5 to 1.1 and a control rate of 37 to 42 Hz. It climbed real stairs blind in 8 of 10 tries and came down in 10 of 10.
  - *Berkeley team:* mass and damping only 0.75 to 1.15 times, friction 0.5 to 3.0, delay 0 to 30 ms, and sensor noise. Its controller kept walking with two weakened motors. The model-based controllers no longer walked reliably on that robot.
- **What that does not show:** both teams *trained* a controller on the ranges. A hand-made controller such as our stepper gains nothing from being tested on them, except a warning. The authors credit the varied damping for the weak-motor result, but did not test that separately on the robot.
- **What to compare from the model file:**

| Cassie joint | Gear | Motor limit | Joint limit, our product | Reflected inertia |
|---|---:|---:|---:|---:|
| Hip pitch, knee | 16:1 | 12.2 N·m | 195 N·m | 0.093 kg·m² |
| Hip roll, yaw | 25:1 | 4.5 N·m | 113 N·m | 0.038 kg·m² |
| Foot | 50:1 | 0.9 N·m | 45 N·m | 0.012 kg·m² |
| **Ours, heavy joint (estimate)** | 15:1 | 5.0 N·m at 60 A | 75 N·m | 0.13 kg·m² |

- *Reflected inertia* is how heavy the spinning motor feels at the joint. It grows with the gear ratio squared.
- **Our row by hand:** 60 A × 0.083 N·m/A = 5.0 N·m, × 15 = 75 N·m, before gear loss. 60 A is the maker's limit with a fan.
- **What the comparison says:** for its rotor inertia, Cassie's knee has about 195 ÷ 0.093 = 2,100 N·m per kg·m². Ours has 75 ÷ 0.13 = 580. So **do not copy Cassie's motor limits or expect its leg speed.** The two limits may not be defined alike: Cassie's file does not say how long 12.2 N·m may last.
- **Copy the status list.** For each drive, Cassie reports temperature, supply voltage, torque and torque limit. For the body it reports battery charge, current and temperatures, and a "bleeder" state. We take the bleeder to be a clamp that burns braking energy.
- **When it fails:** wide ranges can hide a real model error and make motion timid. The Berkeley paper warns that full ranges from the start can teach the robot just to stand. The ranges are choices by the authors, not measured spreads.
- **Strength:** medium. Two teams succeeded on hardware with varied training. Neither ran the same controller on the robot without it.
- **Sources:** [stairs paper][ST] Table II and section IV-C; [BK][BK] Table II, sections III and IV.C; [model file][XM]; [status header][CO]; our inputs in `independent/commercial/joint/outside/data.py`. *Evidence:* reported success counts; model values are from the lab's code. *Confidence:* high for the values, unknown for how well they match a real Cassie.
- **Our project: missed in size.** [STEPPING](../../topics/STEPPING.md) varies friction, play, stiffness, masses, torque and zeros. But its usual zero spread is 3 mrad and its mass spread 5%. With 14 mrad (0.8°) on both sensors, 10 of 24 robots finished.
  - By hand, an even spread of ±50 mrad has a standard deviation of 50 ÷ √3 = 29 mrad. That is ten times our usual value.
  - So either set our zeros to about 0.2 to 0.3°, as STEPPING already asks, or use a controller trained to accept worse.

### 6. Let each drive act by itself when its orders stop

- **Rule:** a drive that hears no new order for 50 ms must slow down and hold by itself. It must never keep the last torque or speed.
- **What happened without it:** team VALOR lost the data line to its left hip pitch motor. The joint's embedded controller went into its fault state and held the last command, a constant torque and speed. The team says this almost certainly caused the fall. It also says such a wire is very hard to find, because the fault comes and goes.
- **What ATRIAS did:** its interface boards count missed messages from the computer and go to the error state after 10.
- **Why it works:** the part that still has power and sensors makes the decision. No message is needed.
- **Hand sum:** at 3 rad/s with the hand 0.4 m out, 50 ms of the old order moves the hand 3 × 0.05 × 0.4 = 60 mm. So the time limit alone is not a fine stop.
- **When it fails:** too short a limit stops healthy joints. Our simulated arms stopped falsely at 20 ms when the computer paused. A frozen drive program cannot run its own timer either; that needs the outside watcher.
- **Strength:** strong. A failure in one team, a working design in another, and the same rule in a drive maker's defaults.
- **Sources:** [EV][EV], VALOR day 1; [state machine][MC], run state; moteus source `fw/bldc_servo_structs.h` lines 644 and 654, and its configuration page, `servo.timeout_mode`. *Evidence:* user report and code reading. *Confidence:* high on the event, medium on its cause.
- **Our project: followed.** [PACKAGE](../../topics/PACKAGE.md) sets 50 ms and mode 10, "decelerate and hold". As delivered it is 100 ms and mode 12, zero velocity. [FAULTWIRE](../../topics/FAULTWIRE.md) already counts the travel when the main loop sticks.
- **Check in under an hour:** bare motor, slow turn. Unplug its data line. It must stop, and stay stopped when the line returns until it is told to start.

## Three things to avoid

### 1. One harsh stop for everything

- **What happened:** ATRIAS had a single emergency stop: all drives off, robot falls. A hot motor, a limit switch and a dangerous controller fault all triggered it. The team disabled many of these checks for the shows, to avoid needless halts. It suggests escalating stops for future robots.
- **What the public code adds.** Of 6 kinds of leg check, 4 are commented out: motor voltage, logic voltage, encoder and amplifier. Limit switches and temperature are still on. A gentler "halt" mode that opposes the motor's motion near its end of travel is written, but its switch is commented out too.
- **What the code does not show.** The paper names temperature and limit switches as causes of halts, and those two are *on* in this version. So this is not the show version, or not the whole story. We read only the default branch.
- **Rule for us:** at least three levels: warn and reduce, stop the task under control, cut power. A check that gets disabled is a design fault. Report every disabled check at power-up.
- **Strength:** medium. One team says it plainly. Its code shows the same habit, but not the same checks.
- **Sources:** [A18][A18] p. 15; [leg settings][LH], `ERROR_CHECK_` lines and `MEDULLA_USE_HALT`; [leg code][LC]; [state machine][MC]. *Confidence:* high on the design, low on which checks were off at the shows.
- **Our project: partly followed.** [GUARD](../../topics/GUARD.md) separates a pause from a loss of torque. [PACKAGE](../../topics/PACKAGE.md) starts cutting current 20 °C before the winding limit. [FALSESTOP](../../topics/FALSESTOP.md) counts false stops, which is the pressure that made ATRIAS switch checks off. We found no power-up report of disabled checks: **missed**.

### 2. A high gear ratio without counting the motor's own inertia

- **What happened:** a small 0.0019 kg·m² rotor behind 50:1 felt like 4.75 kg·m². Two leg motors together made 9.5 kg·m², twice the 4.65 kg·m² of all the parts that do not spin. The authors call it the likely main limit on force control. They also give typical efficiencies of 50 to 80% for such gears, against 94% for the cable drives of earlier robots.
- **Our joint by hand:** about 5.7 × 10⁻⁴ kg·m² (estimate, with brake rotor and gear input) × 15² = **0.13 kg·m²**. That is about 70% of the 0.18 kg·m² arm in our model, but only 18% of a truer 0.70 kg·m² arm.
- **Rule for us:** compute rotor inertia × ratio² for every joint before choosing the gear. If it exceeds the inertia of the limb, do not expect a soft touch from motor current alone. The threshold of 1 is our choice.
- **When it fails:** low inertia is not the whole answer. Gear friction also hides soft forces, and the light wrist and elbow links need their own sum.
- **Strength:** strong for the sum, which is plain physics. Medium for "main limit": the authors' judgement.
- **Sources:** [A16][A16] p. 9 section 3.3.2 and p. 10 section 3.3.3; `independent/commercial/joint/outside/data.py`; [true arm](../followup/true-arm-COUNT.md). *Confidence:* high for theirs, medium for ours.
- **Our project: followed.** [GEARING](../../topics/GEARING.md) counts it and gives a swing test for the true value. The 0.18 kg·m² arm still needs replacing.

### 3. Going back on after a repair, or planning around parts that keep failing

- **Forearms:** IHMC, MIT and WPI-CMU all replaced faulty Atlas forearms during the finals. WPI-CMU rarely had both working. It called its two-handed drill plan a "huge mistake".
- **Repair:** MIT reports that a faulty coolant repair led to almost total replacement of the electrical system. Team Hector replaced some of its wiring and electronics, but not all. Failures then spread from motor to motor on the course.
- **Hidden damage:** the day after its fall, VALOR's arm was misled by a wrist sensor that seemed damaged. It failed only with the arm stretched out under load. The evening check-out had missed it.
- **Known fault left in:** Hector walked with a foot-force sensor problem it knew about, and fell.
- **Repair that changed the robot:** a Cassie came back with lower-friction hips and a changed software environment. The software change broke the lab's controller.
- **Rule for us:** after any fall, repair or firmware change, repeat the power-off check and the first low-power test on **every** joint. Test sensors under load and at full reach, not only hanging. Give every task a version that works with one arm.
- **Strength:** strong. Several teams, separate events.
- **Sources:** [NF][NF] p. 4; [EV][EV], MIT, VALOR and Hector entries; [MI][MI] section III.G. *Evidence:* team self-reports. *Confidence:* high on events, medium on causes.
- **Our project: partly followed.** [service](../upkeep/service.md) lists checks after a fall and after a repair. **Missed:** it does not ask for sensors under load, for all joints after a firmware change, or for one-arm versions of a task.

## Smaller findings worth keeping

| Finding | Source and evidence | Confidence | Our project |
|---|---|---|---|
| Keep computers alive when motors pull the supply down. The winning robot used a supercapacitor for computers, radio and some sensors. Size not given | [IEEE Spectrum][SP], article | Medium: one article | **Missed.** Suits 38 V. Size it by hand once the computer is chosen |
| Heat decides. Atlas forearm motors overheated and shut down. The winner ran motors at 3 to 4 times their listed current with air cooling, and burned several while perfecting one motion | [DR][DR] p. 4; [SP][SP] | High for the first, medium for the second | **Followed:** winding limit 110 °C, [heat](../heat/REPORT.md). Do not copy the 3 to 4 times |
| A light robot can survive a fall. A 31 kg Cassie fell at least 1.5 m onto concrete, with a slight dent in the battery. Energy by hand: 31 × 9.81 × 1.5 = 456 J | [MI][MI] section III.G, user report | High, but one fall | **Not applicable as proof.** Ours is 43.5 kg with unproven gears |
| That battery sat in the torso and was hit. Give the pack its own guard | Our inference from the same event | Medium | Open: no frame is drawn |
| Operator slips continue on newer robots: 2 early falls in the Cassie 100 m attempts, then 3 clean runs (24.4 to 27.4 s) | [C100][C100] section VI, measured | High | See copy 4 |
| Budget for idling. ATRIAS emptied 44.4 V × 10 Ah = 444 Wh in about 0.5 h of stepping in place: roughly 890 W if all of it was used | [A18][A18] p. 12; our sum | Medium: used charge not stated | **Not applicable as a number:** 50:1 gears and no way to stand still. Do our own sum |
| ATRIAS could not start or park itself, and had to keep stepping. Plan these before walking | [A18][A18] pp. 10, 14 | High | Brakes let ours stand. Starting from the floor is not covered here |
| A month of tests did not find an orientation bug that then felled MIT's Atlas | [EV][EV], MIT day 2 | Medium: self-report | Turn the body sensor by hand to known angles before each session |

**Brakes:** we found no holding brake described for ATRIAS or Cassie in the pages opened. That is absence from the text, not proof that none was fitted. So these robots cannot tell us how a brake stop should go.

## What may be reused

| Item | Licence |
|---|---|
| [Cassie simulation headers][CO] | Permissive, "keep the notice" type (Agility Robotics, 2018) |
| [Cassie model in MuJoCo Menagerie][MM] | MIT, according to its readme (not reopened in this check) |
| [ATRIAS software, firmware and hardware folders](https://github.com/osudrl/atrias) | **No licence file at the top level** (first reading). Read it, do not copy it |
| [Medulla interface boards](https://github.com/osudrl/medulla): schematics and layouts, four revisions | **No licence file found** (first reading). Same rule |
| Papers | Copyright of authors or publishers: use facts, not text or figures |

## What they did not publish

"Not published" means not found in the documents listed here, and in about a dozen general web searches made for the first version.

1. **Failure rates.** No hours run and no failures per hour. "Hours or, at most, days" is the only figure, for one Atlas.
2. **Gear play.** The ATRIAS design paper calls its leg gear's play minimal, with no number and no value after wear.
3. **Stop time and stop distance.** No time from button to zero current, and no fall distance.
4. **The fuse's breaking load**, and how often one broke.
5. **Wire gauges, connector types and fuse sizes.** The papers draw the power path, but we saw no wiring list.
6. **Why the Cassie leg was damaged in June 2018**, why two motors weakened in the Berkeley tests, and what either repair involved.
7. **Which safety checks were off** during the ATRIAS shows.
8. **What caused many DARPA falls.** Several entries say unknown. Reports were voluntary, so quiet teams are missing.

**Could not open:** the IHMC final report (refused), ESCHER's journal paper (closed), a news story on Cassie's 5 km run (no connection). Its reported overheated-computer fall is therefore **unverified** here. The event log, the stairs paper, the article and all code were read through an automatic page reader. The papers marked A16, A18, DR, NF, C100, MI and BK were read as text.

## Experiment cards

**Card A. Does every break in the stop loop stop every drive?**
- *Why it matters:* it is the point of copy 1. *Method:* bare drives, no motors, one loop. Open each connector and each wire in turn. Also short the line to the side that means "run".
- *Expected by hand:* every open gives a stop. The short does **not**, unless pulses or a second line are used.
- *Would change our minds:* any open that leaves one drive enabled. *Load:* hardware, small. *Priority:* high.

**Card B. Can a trained controller walk with zeros our stepper cannot take?**
- *Why it matters:* it decides how well 24 joints must be calibrated. Our stepper has already been scanned from 3 to 14 mrad, so do not repeat that.
- *Method:* take a controller trained with zero errors. Test 24 robots at each spread of 3, 14 and 29 mrad, beside our stepper.
- *Expected by hand:* 14 mrad at one hip moves a foot 0.8 m below it by 0.014 × 0.8 = 11 mm; 50 mrad moves it 40 mm. The 0.8 m is an assumed leg length. We expect our stepper to fail in most runs at 29 mrad and the trained one in few.
- *Would change our minds:* the trained controller also fails at 14 mrad. Then fine zeros are needed either way. *Load:* heavy. *Priority:* medium.

**Card C. What capture-point limit suits our foot?**
- *Why it matters:* copy 4 has limits only for an Atlas. *Method:* in simulation, both feet down, press one hand against a wall with slowly rising force. Record the capture point, corrected for the push, and stop the arms at 1, 2, 3 and 4 cm.
- *Expected by hand:* a steady push F at height h shifts the balance by F × h ÷ (m × g). For 20 N at 1.0 m on 43.5 kg: 20 × 1.0 ÷ 427 = 47 mm. So a 4 cm limit answers a push of about 17 N at that height.
- *Would change our minds:* ordinary arm work crosses the limit too. Then the trigger needs the planned motion taken off first. *Load:* heavy. *Priority:* medium.

## Changed after challenge

The papers, event log, code, model file and article were reopened. **Most numbers held.** These did not:

1. **"No numeric limit is published" was incomplete.** IHMC's 2 cm and 4 cm are in the No Falls paper, p. 7. The freeze now rests on two teams, not one.
2. **"The code tells the same story" was too strong.** Temperature and limit switches, which the paper blames for halts, are still on in the code. Strength cut from strong to medium.
3. **Copy 5 had merged two teams' ranges into one recipe.** They are now apart. The page also hid that both teams *trained* on them. Strength cut to medium.
4. **The advice to start from Cassie's numbers was reduced to a check.** Its knee has about 3.6 times our torque for each unit of rotor inertia.
5. **Added copy 6.** The first version told VALOR's broken wire as a wiring story. The cause given is that a controller held its last command.
6. **Copy 2 now warns against a breaking part between brake and arm.** There it would drop the load.
7. **The Cassie standing example** is no longer called fully measured. The paper does not split the last 20 trials between robot and simulation.
8. **Copy 3 has a third team behind its order,** the Michigan Cassie group. The page now also says that nobody compared the order with another.
9. **The broken controller after Cassie's repair** came from the changed software, not from the lower friction.
10. **The Hector story gained its second day:** a partial repair, then failures across the motors.
11. **Old Card B was partly answered already** by our stepping page. It now asks the open part. Card C is new.
12. **Removed:** remarks on an ATRIAS handbook, which had no link and could not be checked.
13. **Added:** followed, missed or not applicable for every idea, and the 38 V and 10 to 60 N·m check.

**Not rechecked:** the licence rows marked "first reading" or "not reopened", and the first version's web searches.

[A16]: https://mime.engineering.oregonstate.edu/research/drl/_documents/hubicki_2016.pdf
[A18]: https://mime.engineering.oregonstate.edu/research/drl/_documents/hubicki_2018.pdf
[DR]: http://chenggang-liu.com/publications/jfr-what.pdf
[NF]: http://chenggang-liu.com/publications/ICHR15_0131_FI.pdf
[EV]: https://www.cs.cmu.edu/~cga/drc/events
[C100]: https://arxiv.org/pdf/2508.03070
[MI]: https://arxiv.org/pdf/1809.07279
[BK]: https://arxiv.org/pdf/2103.14295
[ST]: https://ar5iv.labs.arxiv.org/html/2105.08328
[XM]: https://raw.githubusercontent.com/osudrl/cassie-mujoco-sim/master/model/cassie.xml
[CO]: https://raw.githubusercontent.com/osudrl/cassie-mujoco-sim/master/include/cassie_out_t.h
[MM]: https://github.com/google-deepmind/mujoco_menagerie/tree/main/agility_cassie
[LH]: https://raw.githubusercontent.com/osudrl/atrias/master/firmware/atrias2.1/include/medulla_leg.h
[LC]: https://raw.githubusercontent.com/osudrl/atrias/master/firmware/atrias2.1/src/medulla_leg.c
[MC]: https://raw.githubusercontent.com/osudrl/atrias/master/firmware/atrias2.1/src/medulla.c
[SP]: https://spectrum.ieee.org/how-kaist-drc-hubo-won-darpa-robotics-challenge
