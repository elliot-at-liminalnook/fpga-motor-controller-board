# Open robots: in 18 projects we found no stop that holds the load with no program running

> Corrected 2026-12-23 after the [review](REVIEW.md), the [second review](SECOND.md) and the [citation audit](../audit/open.md). Where a page differs from [REPORT.md](REPORT.md), use the report.

**We found no open robot whose stop holds the load and also works when the program is wrong.** The AR4 arm, not counted in the 18, stops without its computer but still needs its controller's program. PAROL6's stop button holds the arm, but does nothing if the computer crashes. Asimov 1's one stop that needs no program is the battery button, and it lets every joint go. OpenArm and Reachy 2 cut the motor power, and warn that a held object falls.

We read files or papers of 18 open, or partly open, robots and arms. PAROL6 says that it has no brakes. We found none in the other 17, no way to cut one joint's supply, and no measured stop time.

**So the gap we aim at is real.** Our outside board with a spring brake is meant to do both, and that is shown in simulation only. The gap is there partly because others chose not to fill it. These robots walk, get pushed and fall without brakes. That is evidence against putting a brake on every joint, and our plan should answer it.

**What broke in public reports was mostly wires, screws, heat and falls.** We found no open robot that blames its motor control method. Our design effort is aimed at a drive that goes wrong, which these projects hardly mention. Failures are rarely published, so this is weak evidence, not proof.

Written 2026-12-23 from 16:39 Eastern, reading only. Nothing was run or measured by us. "Our simulation" is marked. Neighbouring pages go deeper: [one failed joint](../fall/onejoint.md), [falls](../fall/falling.md), [shorted windings](../landing/shorting.md), [stop boards](../stopboards/against.md), [open drives](drives.md).

## Words

- **Stop button / emergency stop:** a button that ends motion. It may cut the motor supply, or only tell the program.
- **Relay:** a switch worked by a small current. Here it cuts the motor supply.
- **Limp:** the drive lets go and the joint swings freely. **Locked:** the joint is held where it is.
- **Damping:** the drive resists motion but does not hold a position. The joint sinks slowly.
- **Closed actuator:** a bought unit with motor, gear and drive inside, whose program you cannot change.
- **Kit price, parts price:** not the same thing. A kit includes the seller's work.

## What did nobody solve?

| Problem | What open robots do | Must we solve it? |
|---|---|---|
| A raised arm when the power is cut | It falls, or the stop needs a working program ([1](#1-a-stop-drops-the-load-or-needs-a-working-program)) | **Yes, first.** A brake or slow lowering on each joint that carries a load |
| One joint stops, the others keep balancing | Tried in simulation and on some robots, by program only. No hardware for it found ([8](#8-a-locked-knee-can-be-survived-a-limp-one-was-not)) | **Yes, before stepping.** Our per-joint switch is still not designed |
| A heat limit that does not fell the robot | A closed robot fell when its firmware stopped hot motors ([7](#7-a-heat-limit-that-lets-go-makes-the-robot-fall)) | **Yes.** It is cheap: act on the warning, before the limit |
| Wires and connectors | K-Scale called its harness the least reliable part ([6](#6-wires-screws-and-connectors-are-the-common-failure)) | **Yes.** We have no harness test |
| Knowing how long a stop takes | No figure from any open robot. 0.5 to 1.3 s on a closed one ([9](#9-a-real-humanoid-takes-about-a-second-to-stop)) | **Yes, by publishing ours** |
| Braking energy when the relay opens | One uses a diode, one a "power resistor". Most say nothing ([4](#4-two-projects-publish-a-path-for-returned-energy)) | **Yes.** Planned: clamp and diodes |
| Proof that a balancing robot stops safely | A Siemens team says nobody can certify it today ([9](#9-a-real-humanoid-takes-about-a-second-to-stop)) | **No, and we cannot.** Keep people out of reach |

## What it would change in our design

1. **Test knee and hip-roll brakes first.** Every joint that carries a load keeps its brake, because gravity can drop it.
2. **Test whether leg brakes should close once a fall is certain.** This is a test, not a rule. Two studies found that holding a pose loads the joints more than damping ([10](#10-in-a-fall-holding-the-pose-loads-the-gears-more-than-damping)). Our stop board has no such rule. We have not tested one.
3. **Make the temperature warning an order to stop walking and sit or stand still.** Do not wait for the drive's own limit. At that limit moteus stops all torque.
4. **Keep the drives' logic and the robot computer alive when the motor supply is cut.** ToddlerBot does for its computer. MEVIUS could not, because its motors share one supply for logic and power.
5. **Add a harness test to the bench plan:** flex, pull, and one wire opened while the unloaded joint moves.
6. **Publish stop times, faults and running hours.** We found no open robot that does. It costs nothing extra.
7. **Read the ROMOMO joint module files before settling on a hand-made 15:1 joint** ([11](#11-an-open-licence-joint-module-now-claims-enough-torque-for-our-leg)).

## Evidence against our current advice

- **We found joint brakes on none of the 18, and their robots work as research machines.** Eight size 80 brakes for our eight heavy joints weigh 8 × 0.52 kg = 4.2 kg, about a tenth of our 43.5 kg simulated robot. Holding them open takes 8 × 6.7 W = 54 W. (Maker's figures: mayr B.8981.EN, p. 15.)
- **At least ten of the 18 use closed actuators,** and several got to a walking robot for less money. See the cost table.
- **A closed actuator can be stopped from outside** by switching its own supply. Our advice says we know of no way. See [contradictions](#contradictions-with-our-pages).
- **Falls look more common than drive faults in what is published.** Berkeley Humanoid counted 38 falls. A soft cover may save more hardware than a second stop board.

**What still speaks for our advice.** Our load is heavier than most: 17.3 N·m at the joint. A limp arm at that load is dangerous. ToddlerBot-sized robots can afford to fall. And the only table for a humanoid shows that a limp knee was never survived, while a locked one often was.

## Costs

Hand sums: total divided by the number of motors. The totals cover different things, so use this for order of size only.

| Robot | Published total | Motors | Per motor | What the total is |
|---|---:|---:|---:|---|
| Berkeley Humanoid Lite | $4,312 | 22 | $196 | Parts, US prices, printed gears |
| LeRobot Humanoid, legs | $2,636 | 12 | $220 | Parts, no shipping or tax |
| OpenArm, two arms | $6,500 | 16 | $406 | Complete system |
| AGILOped | $6,380 | 10 | $638 | Parts, without the optional computer |
| Asimov 1 | $20,000 | 25 | $800 | Unassembled kit |
| Roboto Origin | 49,713 CNY | 23 | 2,161 CNY | Parts |
| Berkeley Humanoid, no arms | $9,955 | not counted | – | Parts and machining, small quantity |
| **Ours, moteus** | about $31,000 | 24 | $1,292 | **Estimate**, without frame, battery, computer |

- **Our $31,000 is not a parts price.** Parts alone are roughly $19,000 in [RECOMMENDATION](../../RECOMMENDATION.md), or $792 a joint. That is close to the Asimov kit, and three to four times the cheapest two, which are much smaller and weaker.
- OpenArm's 16 is seven joints and one gripper motor on each arm.
- Roboto Origin's list gives two totals, 49,713 and 49,743.53 CNY. We did not convert the currency.

## Stop systems, robot by robot

"Not found" means not in the pages we opened. It does not mean that the robot has none.

| Robot | Actuators | Stop | Joint brake |
|---|---|---|---|
| Stanford Doggo | ODrive, belts | Button and relay between batteries and power board | Not found |
| MEVIUS | T-Motor AK70-10 | Radio button and relay. Cuts drive logic too | Not found |
| MEVITA | T-Motor AK10-9, AK70-10 | Radio button and relay. Separate 12 V logic battery | Not found |
| ToddlerBot | Dynamixel | Button cuts motor power, computer stays on | Not found |
| K-Bot | RobStride, 20 | Button and "power resistor" on the power board, 80 A battery fuse | Not found |
| Roboto Origin | Damiao, 23 | One emergency stop item, 31.5 CNY. No fuse or contactor listed | Not found |
| RoboParty power controller | – | Radio stop latches 48 V off. Untested, says its page | – |
| Asimov 1 | Closed units, types EC-A | Program stop lets all joints go. Battery button cuts everything, computer too | Not found |
| LeRobot Humanoid | RobStride, 12 | Program checks. Asks the builder to have a hardware cutoff ready | Not found |
| Berkeley Humanoid Lite | Own printed, ST board | Not found in the paper | Not found |
| Berkeley Humanoid | Own | Not found in the paper | Not found |
| AGILOped | MyActuator | Motor stops itself after 100 ms without messages | Not found |
| Duke Humanoid | Motorevo | Not found in the paper | Not found |
| Upkie | moteus | Gamepad button, by program | Not found |
| AgiBot X1 | Own | Wireless power switch. No emergency stop in the guide | Not found |
| OpenArm | Damiao | Button cuts power. Its work cell also cuts power on intrusion | Not found |
| Reachy 2 | Own boards | Button drops a relay in the 24 V motor supply | Not found |
| I2RT YAM arm | Motor maker not checked | Damping after 400 ms without a command | Not found |
| PAROL6 | Steppers | Program stop holds the arm with power on. The supply switch drops it | **None, says its manual** |

## Findings

### 1. A stop drops the load, or needs a working program

- **Claim:** we found two kinds of stop, and each lacks what the other has.
  - *Power cut.* OpenArm says a held load then falls fast, because the arm is easy to push backwards. Reachy 2 warns of falling objects too. An iCub laboratory page says to be ready to hold the robot's upper body.
  - *Program stop.* PAROL6's button leaves the motors on and holding. If the computer crashes or its cable comes loose, the button does nothing, and the last order keeps running.
  - *Both kinds, neither holding.* Asimov 1's program stop makes a free-standing robot fall. Only its battery button needs no program.
- **Value:** no fall height, time or speed given by anyone. OpenArm is rated for 4.1 kg held for one minute at full reach, gripper included.
- **Source:** [safety guide, section 5](https://github.com/enactic/openarm/blob/main/website/docs/overview/safety-guide.mdx): "the load being held will fall rapidly". Payload: [OpenArm 2.0, general](https://github.com/enactic/openarm/blob/main/website/docs/hardware/openarm-2.0/general.mdx). PAROL6: [emergency stop](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/emergency-stop/) and [hazards](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/hazards/), which says "PAROL6 has no brakes". Asimov: [stopping](https://docs.asimov.inc/asimov/1/operate/safety/stopping). iCub: [laboratory page](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_demos).
- **Evidence type:** makers' manuals and warnings.
- **Confidence:** high, these are the makers' own texts. The iCub page is one laboratory's.
- **Affects:** [ROBOTS.md](../../topics/ROBOTS.md), [RECOMMENDATION.md](../../RECOMMENDATION.md).

**OpenArm 2.0** kept the same arm structure, motors and electronics. The changes listed are the gripper, one bracket, covers and cameras ([upgrade page](https://github.com/enactic/openarm/blob/main/website/docs/hardware/openarm-2.0/upgrade-from-1.0.mdx)). So the drop was not designed out.

### 2. Cutting the power can also cut what tells you why

- **Claim:** on MEVIUS the stop relay takes away the drives' logic, because its motors use one voltage for both. MEVITA, the later robot from the same line, has a separate 12 V logic battery. ToddlerBot keeps its computer on.
- **Value:** no times published.
- **Source:** [MEVIUS, II-D](https://arxiv.org/html/2409.14721), [MEVITA, II-D](https://arxiv.org/html/2508.17684), [ToddlerBot, 8.7](https://arxiv.org/html/2502.00893).
- **Evidence type:** design description by the authors.
- **Confidence:** high for MEVIUS and ToddlerBot. Medium for MEVITA: the text implies that logic survives but does not say so.
- **Affects:** [STOPBOARD.md](../../topics/STOPBOARD.md), [TELEMETRY.md](../../topics/TELEMETRY.md).

### 3. Asimov 1's power board has no protection on it

- **Claim:** the battery net runs straight from the input connector to the legs, arms, waist, neck and head. We found no fuse, switch, transistor, clamp or stop on that board.
- **Value:** 25 powered joints, battery 46.8 V nominal, 13 cells in series. The only power part is one 5 V converter, URB4805LD-30WR3.
- **Source:** [power board schematic](https://raw.githubusercontent.com/menloresearch/asimov-1/main/electrical/rpu/power_distribution/board/board.kicad_sch), read to the end in two overlapping parts. Also [the electrical page](https://raw.githubusercontent.com/menloresearch/asimov-1/main/electrical/README.md), both wire lists, and [the manual's electrical page](https://docs.asimov.inc/asimov/1/overview/system-tour/electrical).
- **Evidence type:** design file reading, by a text tool and not in KiCad.
- **Confidence:** high for this board. **It is not the whole robot:** the manual says the battery has its own circuit against overcharge, deep discharge and overcurrent. We found no fuse there either.
- **Affects:** [PROTECTION.md](../../PROTECTION.md).

### 4. Two projects publish a path for returned energy

- **Claim:** a braking motor pushes energy back into its supply. MEVIUS sends it past the relay to the battery through a diode. K-Bot's power board needs a "power resistor" plugged in and beeps without it.
- **Value:** MEVIUS: diode MBRT40040, two 6-cell packs in series. K-Bot: 48 V lines, 80 A fuse. No resistor value or energy given.
- **Source:** [MEVIUS, II-D](https://arxiv.org/html/2409.14721); [K-Bot electrical page](https://github.com/kscalelabs/docs/blob/master/docs/robots/k-bot/electrical.md).
- **Evidence type:** design description. That K-Bot's resistor absorbs braking energy is **our inference**. The page does not say what it is for.
- **Confidence:** high for MEVIUS, medium for K-Bot.
- **Affects:** [REGEN.md](../../topics/REGEN.md), [clamp advice](../../RECOMMENDATION.md).

**By hand, why it matters.** One heavy joint at 12 rad/s turns its motor at 12 × 15 = 180 rad/s. Rotor inertia in our model is 5.33e-4 + 0.256e-4 + 0.10e-4 = 5.69e-4 kg·m². Energy is ½ × 5.69e-4 × 180² = 9.2 J. If all of it reached 2.4 mF of branch capacitors at 37.8 V with the battery cut off, the voltage would be √(37.8² + 2 × 9.2 / 0.0024) = √(1,429 + 7,667) = 95 V. Losses make the real figure lower. It still shows why a relay alone is not a finished stop.

### 5. RoboParty is designing an electronic cutoff for the whole robot, untested

- **Claim:** an open power controller latches the 48 V output off when a radio stop arrives. It stays off until a command or a long button press. This is the nearest open design we found to our supply-cutting board.
- **Value:** 48 V output allowed only between 30 and 60 V, off by default. Fault log in memory. No stop time given.
- **Source:** [roboparty_pmic, README](https://raw.githubusercontent.com/Roboparty/roboparty_pmic/main/README.md).
- **Evidence type:** project's own description. **It says the logic and limits have not been checked on a real board.**
- **Confidence:** high that it is described, none that it works.
- **Affects:** [STOPBOARD.md](../../topics/STOPBOARD.md). It cuts everything at once, which our simulation found harmful while stepping.

### 6. Wires, screws and connectors are the common failure

- **Claim:** four unrelated projects name them, and a fifth lists them first when a motor goes silent.
  - K-Bot: the harness is "still the least reliable part of the robot" ([mechanical page](https://github.com/kscalelabs/docs/blob/master/docs/robots/k-bot/mechanical.md)). Pulling a message plug too hard can tear it off the shoulder actuator ([quickstart](https://github.com/kscalelabs/docs/blob/master/docs/robots/k-bot/quickstart.md)).
  - OpenArm: the wires from elbow to gripper bend often and wear. Vibration loosens the wrist screws ([FAQ](https://github.com/enactic/openarm/blob/main/website/docs/faq/index.md)).
  - Berkeley Humanoid: only two hardware failures in the project, from loose screws and glue ([5.3](https://arxiv.org/html/2407.21781)).
  - A biped with moteus drives: its power plugs worked loose from leg motion until the cables were held in place ([builder's note](https://lupusorina.github.io/blog/2024/connectors)).
  - Asimov 1: for lost motor messages, the manual says to check that joint's cables first ([troubleshooting](https://docs.asimov.inc/asimov/1/operate/troubleshooting)).
- **Value:** no rates or hours anywhere. On AGILOped a motor stops itself after 100 ms without messages ([IV-B](https://arxiv.org/html/2509.09364v1)), so there a bad plug becomes a stopped joint.
- **Evidence type:** makers' and authors' own reports.
- **Confidence:** medium. The reports are direct, but few, and nobody counted.
- **Affects:** [FAULTTREE.md](../../topics/FAULTTREE.md), [FIRSTJOINT.md](../../topics/FIRSTJOINT.md).

### 7. A heat limit that lets go makes the robot fall

- **Claim:** on a Unitree G1, a closed robot, the maker's over-temperature protection stopped the motors after about 50 m of running and the robot fell. The team then added its own limiter that slows the robot first.
- **Value:** firmware stop seen at 130 °C on the drive's transistors. Own limiter from 120 °C, ordered stop at 127 °C. In one 100 m race it reached 120 °C after 22.1 s and peaked at 123 °C.
- **Source:** [arXiv 2611.22445](https://arxiv.org/pdf/2611.22445), section VI and results.
- **Evidence type:** measured by the team from robot logs.
- **Confidence:** high for this robot. It is running, not slow stepping.
- **Affects:** [THERMAL.md](../../topics/THERMAL.md), [PACKAGE.md](../../topics/PACKAGE.md).

**moteus behaves the same way at the end.** It first reduces torque, then faults, and "all torque is stopped" (`docs/reference/configuration.md`, lines 193 to 201 of our vendor copy). Reducing torque does not save a robot that needs that torque to stand. The robot program must act on the warning.

ToddlerBot saw a milder form: hotter motors no longer matched its walking program, and it fell more often ([section 5](https://arxiv.org/html/2502.00893)).

### 8. A locked knee can be survived, a limp one was not

- **Claim:** a walking program trained for faults kept a 100 kg humanoid up with a locked knee, and never with a limp knee or hip roll.
- **Value:** 20 s walks, simulation. Knee: 81% locked, 0% limp. Hip roll: 80% locked, 0% limp. All joints: 81% locked, 53% limp. The earlier method it was compared with survived a locked knee in 15%.
- **Source:** [TOLEBI, Table II](https://arxiv.org/html/2602.05596v1). Hardware tests exist but give no success rate.
- **Evidence type:** other people's simulation.
- **Confidence:** medium. One robot, one program.
- **Affects:** [ROBOTSTOP.md](../../topics/ROBOTSTOP.md). It supports a brake on loaded leg joints. [One failed joint](../fall/onejoint.md) treats this fully.

**The other side:** on the four-legged Go1, a limp joint was followed slightly better than a locked one, 0.203 against 0.226 tracking error on the front leg ([arXiv 2403.00398](https://arxiv.org/html/2403.00398v1), simulation). With four legs, limp can be the better failure. The case for leg brakes rests on having two legs.

### 9. A real humanoid takes about a second to stop

- **Claim:** cutting power is no safe stop for a robot that balances. A Siemens team kept the power on and ordered a balanced standstill.
- **Value:** 12 of 12 lost-message tests ended standing, in 0.5 to 1.3 s. The mechanical stop alone took 0.3 to 1.0 s. Worst whole chain about 1.1 s.
- **Source:** [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), sections IV-C, VII and Table III. Robot: Unitree G1, slow pick and place.
- **Evidence type:** measured by the authors. They say stopping distance and reliability are still to come.
- **Confidence:** medium: 12 trials, one robot, one task.
- **Affects:** [ROBOTSTOP.md](../../topics/ROBOTSTOP.md).

**They describe our rule in words:** with a foot in the air, freezing generally does not work, and the foot must be placed first (section VIII-A). They did not publish a test of it.

**By hand:** their distance formula takes 1.6 m/s for a walking person (section V-F, from ISO 13855). The slowest trial took 1.3 s, so a person walks 1.6 × 1.3 = 2.1 m. That leaves out the sensor and the robot's own motion. Add it to our page's body height plus an arm's length for people who may approach.

### 10. In a fall, holding the pose loads the gears more than damping

- **Claim:** when a fall cannot be avoided, stiff joints are the worse passive choice.
- **Value:** Unitree G1, over 5,000 simulated falls, average peak joint torque: carrying on 613 N·m, holding a pose 402, damping 304, trained fall 132. The spread is nearly as large as the averages.
- **Source:** [SafeFall, Table IV](https://arxiv.org/html/2511.18509v1). A second study, on a legged robot with an arm, also found clearly higher joint forces when freezing, and little gain over damping ([arXiv 2303.05486](https://arxiv.org/html/2303.05486)).
- **Evidence type:** other people's simulation.
- **Confidence:** medium for the order, low for the numbers on our robot. "Holding a pose" is a drive holding, not a friction brake that slips.
- **Affects:** [ROBOTSTOP.md](../../topics/ROBOTSTOP.md), [VIRTUALJOINT.md](../../topics/VIRTUALJOINT.md), [PARTS.md](../../../../independent/commercial/joint/outside/PARTS.md).

**By hand for our joint:** a closed size 80 brake slips at 4 N·m, up to 75% more when strong. Through 15:1 that is 4 × 1.75 × 15 = 105 N·m. Gear friction and rotor inertia add to that. The flange of the chosen bench sensor has a last limit of 150 N·m (PARTS.md, line 13). It is a bench part, so this says nothing about a falling robot.

**Falls break unprotected robots quickly.** A 42 kg humanoid failed after one or two dynamic falls without covers, and took more than 30 with them. Damage was cracked housings, circuit boards and actuators ([arXiv 2601.02857](https://arxiv.org/html/2601.02857v1), measured). ToddlerBot took up to 7 falls, then needed 21 minutes of printing and 14 of assembly.

### 11. An open-licence joint module now claims enough torque for our leg

- **Claim:** RoboParty publishes 3D models, drawings and test reports for four ROMOMO modules with two angle sensors each.
- **Value:** RMM10062-2E: 44 N·m for 60 minutes at 80 rpm, 24 °C room, 47.4 V. The motor ended at 107 °C, the transistors at 108 °C. Peak 164.5 N·m. 22:1 gear, 1.197 kg, 81 to 83% efficient. The next size down is listed at 20 N·m rated and 68 peak.
- **Against our need:** 17.3 N·m, so 44 / 17.3 = 2.5 times on paper.
- **Source:** [repository](https://github.com/Roboparty/ROMOMO), [test report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/test/en/RMM10062-2E-Test-Report-V1.0.en.pdf), pages 1, 2, 4 and 5.
- **Evidence type:** maker's own laboratory test. The heat test ran without temperature protection, so a normal unit may limit earlier.
- **Confidence:** medium for the test, **low for "open"**. The drawings are CERN-OHL-W-2.0. We found no circuit diagram, board file or parts list for the drive, and no link to its program. No play, stiffness or wear figures on the pages read, and no price.
- **Affects:** [OPEN-HARDWARE.md](../../OPEN-HARDWARE.md), [LEGRATIO.md](../../topics/LEGRATIO.md).

### 12. What teams changed from one version to the next

| Robot | Change | Reason given |
|---|---|---|
| MEVIUS to MEVITA (dog, then biped) | Separate logic battery | Not stated |
| ToddlerBot 1 to 2 | Legs 30 mm shorter, stronger arms, less arm gear friction, optional metal gears, one combined power and message board | Stability and impact. No reason for the rest ([changelog](https://github.com/hshi74/toddlerbot/blob/main/CHANGELOG.md)) |
| Roboto Origin 1 to 2 | Separate power and message boards became one | Not found ([hardware page](https://github.com/Roboparty/roboto_origin/tree/main/modules/rpo_hardware)) |
| OpenArm 1 to 2 | Gripper, bracket, covers, cameras | Not stated |
| Asimov legs, during development | Knee plate made simpler, hip motor turned, ankle pivot from aluminium to steel | Easier machining, sitting posture, wear ([100 days](https://asimov.inc/blog/humanoid-legs-100-days)) |

**Nobody lists a brake, a per-joint cutoff or a better stop as a change.** Evidence type: makers' change notes. Confidence: medium, since such notes leave things out. Affects: [WHERE-CUSTOM.md](../../WHERE-CUSTOM.md).

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| [ROBOTS.md](../../topics/ROBOTS.md), line 71 | Reachy 2 stops in software | Its button "will stop the power supply to the motors", through a relay in the 24 V supply ([stop page](https://raw.githubusercontent.com/pollen-robotics/reachy2-docs/main/content/getting-started/setup-reachy2/stop-reachy2.md)). So at least five of the nine cut power, not four |
| ROBOTS.md, line 71 | OpenArm lists a stop button as a work-cell add-on | The arm's own guide covers a stop button that cuts power and drops the load (finding 1) |
| ROBOTS.md, line 135 | Berkeley Humanoid: result "unknown" | The paper gives 38 falls, two hardware failures and a 364 m walk (5.1, 5.3) |
| [OPEN-HARDWARE.md](../../OPEN-HARDWARE.md), line 109 | Only C-QDD publishes 17.28 N·m or more of holding torque | ROMOMO publishes 44 N·m for 60 minutes (finding 11). It turned at 80 rpm, so a standing hold is still not shown. Its files are not complete |
| [RECOMMENDATION.md](../../RECOMMENDATION.md), line 34 | We know of no way to stop one closed actuator from outside | A switch in that actuator's supply should. **This is our reasoning, not a test.** It lets go without holding, so the joint still needs a brake. Two closed types also stop by themselves when messages stop: 100 ms on AGILOped, 400 ms on the [YAM arm](https://github.com/i2rt-robotics/i2rt) |

ROBOTS.md, line 71 also says it found no published stop timing. That still holds for open robots. The figure in finding 9 is from a closed one.

## What remains unknown

- **Whether any open robot has joint brakes.** We read 18, not all. Search ended early (see below), and many full parts lists were not opened.
- **How often anything fails.** Nobody we read publishes running hours with a fault count.
- **What happens to the posture after a stop.** Several manuals warn of a fall. Nobody gives a distance.
- **Whether brakes were tried and dropped.** Failed ideas are rarely written up.
- **What is inside most batteries.** Asimov's has its own protection. Others may too, where we found no fuse.
- **Whether two sensors in a closed actuator means one after the gear.** OpenArm's motor page says two encoders and does not say where.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Brakes open or closed during a fall**
- *Question:* once a fall is certain, should leg brakes stay open, with the drives damping?
- *Why:* two outside simulations found higher joint loads with stiff joints.
- *Method:* our whole-robot simulation, runs that already fall. Compare brakes closed, drives damping, and limp. Record peak torque at each gear flange and hand speed.
- *Expected by hand:* a closed brake reaches its slip torque, 60 to 105 N·m, before the rotor's own inertia is added. Damping stays lower.
- *Would change our minds:* damping gives the same peak torque, or faster hands.
- *Load:* heavy. *Priority:* high.

**B. Sit down on the heat warning**
- *Question:* how much time is there between the first warning and the moment torque no longer carries the robot?
- *Why:* finding 7.
- *Method:* heat model of the knee at 17.3 N·m from a 60 °C winding, with our settings of 110 °C and a 20 °C margin. Then a slow crouch in the simulation, started at the warning.
- *Expected by hand:* limiting starts at 110 − 20 = 90 °C. A crouch takes 2 s in our study. A winding should heat far more slowly than that.
- *Would change our minds:* less than 10 s between warning and loss of the needed torque.
- *Load:* light for the heat model, heavy for the robot. *Priority:* high.

**C. Break one wire at a time**
- *Question:* does each single broken wire end in a braked, reported joint?
- *Why:* finding 6.
- *Method:* bench joint, no load, behind a shield, nobody in reach. Open each wire of the joint's harness in turn through a switch box.
- *Expected by hand:* lost messages stop the joint within the 20 ms permission plus the 24 to 32 ms brake, so 44 to 52 ms.
- *Would change our minds:* any wire whose loss leaves the motor pushing or the brake open.
- *Load:* hardware. *Priority:* high. It needs only the first joint.

**D. Flex the elbow harness**
- *Question:* how many bends does our cable choice take?
- *Why:* OpenArm wires wear at the elbow. No project gives a count.
- *Method:* a small geared motor bends a sample through the joint's real range, with a resistance reading on every wire.
- *Expected by hand:* at one bend each 2 s, 100,000 bends take 200,000 s, or 2.3 days. Pass if resistance rises less than 10% (our choice).
- *Would change our minds:* any broken wire before 100,000.
- *Load:* hardware. *Priority:* medium.

**E. Slow lowering instead of a brake on light joints**
- *Question:* on wrist and elbow, is a joint that sinks slowly good enough?
- *Why:* saves brakes, which we found on no other robot.
- *Method:* arm simulation with tied windings on light joints and brakes on the shoulder only. Compare hand travel and speed after a supply cut.
- *Expected by hand:* use the damping figures in [shorting.md](../landing/shorting.md). That page warns about large currents and about losing the effect when the drive loses power.
- *Would change our minds:* the hand passes our 25 mm mark by more than the load's owner would accept, or needs parts heavier than the brake.
- *Load:* heavy. *Priority:* medium.

**F. Publish a fault log from day one**
- *Question:* how many faults per powered hour does an open joint really have?
- *Why:* nobody publishes it.
- *Method:* one line per powered session: hours, stops, cause, what was changed.
- *Expected by hand:* with zero faults in 300 hours, the true rate could still be up to 3 / 300 = 1 per 100 hours (95% limit).
- *Would change our minds:* wiring faults outnumber drive faults tenfold. Then the next effort belongs in the harness.
- *Load:* hardware, almost no extra work. *Priority:* high.

## Sources

**How they were read.** Most web pages came through a tool that answers questions about a page. "Not found" therefore means that the tool did not find it. Items marked **full text** we read ourselves.

| Opened | What we read |
|---|---|
| [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809) | Siemens stop study, **full text** |
| [arXiv 2611.22445](https://arxiv.org/pdf/2611.22445) | G1 racing, **full text searched**, heat section read |
| [arXiv 1905.04254](https://arxiv.org/pdf/1905.04254) | Doggo, **full text searched**: stop relay |
| [arXiv 1904.03815](https://arxiv.org/pdf/1904.03815) | Blue arm, **full text searched**: no mention of brake or emergency stop. Parts $3,328 an arm. Not counted in the 18 |
| ROMOMO [report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/test/en/RMM10062-2E-Test-Report-V1.0.en.pdf), [repository](https://github.com/Roboparty/ROMOMO) | Report **full text**. README and file lists |
| [2504.17249](https://arxiv.org/html/2504.17249v1), [2407.21781](https://arxiv.org/html/2407.21781) | Berkeley Humanoid Lite and Berkeley Humanoid: tests, cost, failures |
| [2502.00893](https://arxiv.org/html/2502.00893), [changelog](https://github.com/hshi74/toddlerbot/blob/main/CHANGELOG.md) | ToddlerBot: stop, falls, repair, changes |
| [2409.14721](https://arxiv.org/html/2409.14721), [2508.17684](https://arxiv.org/html/2508.17684) | MEVIUS and MEVITA: circuits |
| [2509.09364](https://arxiv.org/html/2509.09364v1), [2409.19795](https://arxiv.org/html/2409.19795) | AGILOped and Duke Humanoid |
| [2602.05596](https://arxiv.org/html/2602.05596v1), [2403.00398](https://arxiv.org/html/2403.00398v1), [2210.00474](https://arxiv.org/html/2210.00474) | Walking with a failed joint |
| [2511.18509](https://arxiv.org/html/2511.18509v1), [2601.02857](https://arxiv.org/html/2601.02857v1), [2303.05486](https://arxiv.org/html/2303.05486) | Falls: loads and damage |
| [2603.22703](https://arxiv.org/html/2603.22703), [2609.02358](https://arxiv.org/html/2609.02358) | Programs that judge whether a humanoid can still stop. Not used for a number here |
| [2601.18963](https://arxiv.org/html/2601.18963) | Fauna Sprout, not an open design as far as we saw. Separate safety processor, stop listed without detail |
| Asimov 1 [repository](https://github.com/menloresearch/asimov-1), [manual](https://docs.asimov.inc/asimov/1), [100 days](https://asimov.inc/blog/humanoid-legs-100-days) | README, power board schematic, wire lists, issue list. Manual: safety, stopping, power, electrical, troubleshooting |
| [Roboto Origin parts list](https://github.com/Roboparty/roboto_origin/blob/main/assets/BOM_EN.md), [RP1 hardware](https://github.com/Roboparty/RP1_hardware), [power controller](https://github.com/Roboparty/roboparty_pmic), [operation guide](https://github.com/Roboparty/roboparty_deploy/blob/main/docs/operation.md) | Prices, stop item, board text |
| [CNX article on RP1](https://www.cnx-software.com/2026/10/23/roboparty-rp1-roboto-01-a-full-stack-open-source-humanoid-robot-with-up-to-30-degrees-of-freedom/) | Second-hand: claims a three-channel stop and a 30 V backup battery for the control parts. No circuit found. It also found no actuator program |
| [K-Bot documents](https://github.com/kscalelabs/docs/tree/master/docs/robots/k-bot) | Electrical, mechanical, walking, quickstart |
| [LeRobot hardware](https://github.com/Virgileboat/lerobot-humanoid-hardware), [runtime](https://github.com/Virgileboat/lerobot-humanoid-runtime) | Parts list, first power-on, program checks. Also the [article](https://huggingface.co/blog/VirgileBatto/lerobot-humanoid): asks for a reliable power cutoff, reports no failures |
| [OpenArm documents](https://github.com/enactic/openarm/tree/main/website/docs) | Safety guide, FAQ, motors, payload, cell, upgrade |
| [Reachy 2 documents](https://github.com/pollen-robotics/reachy2-docs) | Stop page, safety guidelines |
| [PAROL6 manual](https://docs.source-robotics.com/PAROL-docs/latest/02-safety/), [iCub page](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_demos), [moteus biped note](https://lupusorina.github.io/blog/2024/connectors) | Stops, hazards, connectors |
| [I2RT](https://github.com/i2rt-robotics/i2rt), [PAROL6](https://github.com/PCrnjak/PAROL6-Desktop-robot-arm), [Upkie](https://raw.githubusercontent.com/upkie/upkie/main/README.md), [AgiBot X1 guide](https://www.agibot.com/DOCS/OS) | Front pages, plus PAROL6's safety text |
| Also opened, little found | HOPEJr, OpenLoong, Fourier N1, mjbots quad, AgiBot X1 hardware list, ODRI micro driver page |
| Local | mayr B.8981.EN p. 15 (weight, coil power); moteus `configuration.md` |

**Could not open.** The Robot Report article on K-Scale (refused), the ODRI forum (address not found), and Barrett's WAM safety page (gone). Asimov's printed manual in PDF was not opened, only its web pages.

**Leads from search results only, unverified.** Barrett's WAM arm is said to brake by joining its motor supply lines at a stop. An ODRI user is said to have cured message failures under load by raising the supply to 32 V. Check these before using them.

**Search limit.** The shared search allowance ran out at about 16:46. After that we could only open addresses we already knew or could reach by links.
