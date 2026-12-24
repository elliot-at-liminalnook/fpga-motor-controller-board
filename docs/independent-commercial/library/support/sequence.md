# Bringing a legged robot up in stages: hang it, load the feet, then balance, and take the line away last

*2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured for this page. Project numbers are our simulation or estimates. This is a proposal, not a safety assessment.*

## The answer

**Nobody we found has published a complete plan from one joint to untethered walking with a pass mark at every stage.** Good pieces exist. We joined them into one list below. The order is well supported. The pass marks are mostly ours.

1. **The published order is:** boards on a bench, one actuator, all joints on a desk, robot held in the air, feet lowered to the floor, balance on, line slack, line off.
2. **The step to fear most, in our judgement, is the change from hanging to standing.** A Unitree H1 ran a full-body program with its feet in the air. It thrashed and its crane came down (finding 4). Load the feet first, then switch balance on.
3. **Take the line off for one motion at a time.** Two teams ran each new motion under a line and repeated it without the line only after a clean run (findings 6 and 7).
4. **Things break at every stage, often things no simulation contains:** plated holes, a ground wire, a changed spare part, loose screws, a knee, a network filter.
5. **People: 2 m is the clearest published distance, and it is for a four-legged robot.** For our two-legged robot we propose 3 m from the planned walking line. That is a hand estimate (finding 12).

**Our own ladder has a gap.** [FALSESTOP](../../topics/FALSESTOP.md) goes from an arm straight to a whole robot on a tether. It then drops the tether after counting false stops only.

## Terms

- **Gantry:** a frame or crane that holds the robot from above.
- **Slack line:** a line that carries nothing while the robot stands, and catches it if it falls.
- **Gate:** what must be true before the next stage starts.
- **Damping mode:** the motors resist motion but hold no position. The robot sinks.
- **Blend ratio:** a number from 0 to 1 that fades a program's commands in.
- **Balance program:** the part of the robot computer that keeps the robot upright.

## What it would change in our design

**1. Replace FALSESTOP stages 3 to 5 with the finer list below.** Keep its hour counts. They answer another question: how often a healthy robot stops for no reason.

| Stage | What runs | Move on when | Where it comes from |
|---|---|---|---|
| A. Bench | Each board and message link alone. Then one motor, no load | Every planted fault is noticed. A spare drive passes the same test as the first | Findings 1, 2 |
| B. One joint | The guarded joint of [stand.md](stand.md) | Brake, heat and stop tests pass | FALSESTOP stages 1, 2 |
| C. All joints on a desk | Every joint, not yet in the robot, on the final cables and supply | All answer. Each turns the right way. Ten repeats of one motion look the same | Findings 1, 2, 14 |
| D. One leg on a fixture | A leg on a fixed frame, foot free, then foot pressing on a plate | No unexplained stop, no hot part, screws still tight | Finding 3. Gate is ours |
| E. Robot hanging, **balance locked out** | Read only. Then one joint at a time by 1 to 3° | Every sign, zero and limit checked. Tilt sensor agrees with the real tilt | Findings 2, 5 |
| F. Feet loaded, line nearly tight | Lower until the feet carry weight. Only then fade balance in | Feet report load on both sides. Robot stands. Stop button tested here first | Findings 4, 5 |
| G. Stepping under a nearly tight line | One new thing per run | 59 walks in a row in which the line never carried load | Findings 6, 7. The number is ours |
| H. Free, same motion, same floor, empty area | Only motions that passed G | Any fall sends that motion back to G | Findings 6, 7 |
| I. New floor, slope or load | Back to G first | As in G | Findings 7, 8 |

**2. Add a "feet loaded" lock to the balance program.** It must refuse to start unless both feet report weight. Once running, it must go to "hold still" if **neither** foot carries weight, because our slow walk always has one foot down. We found no such rule on the project pages we searched (BALANCE, STEPPING).

**3. Give the stand key three positions, not two.** The [stop button specification](../followup/stop-button.md) knows "on a stand" and "free". Stage G is neither.
- Hanging: brake everything at once. "Foot down" makes no sense in the air.
- Stepping under a line: use the same button action as free walking, because this is where it gets tested.
- The key is read only when the robot is off (its line 143). So going from E to G needs a restart. That is a good thing, and should be written down.

**4. Test the button before the line comes off.** Press it at many moments of the step in stage G.

**5. Log the line's load.** A load cell in the line says whether a run was really clean. Without it, "it did not fall" may mean "the line held it".

**6. Repeat the stage after a repair.** A new drive, cable or program goes back to stage A or C, not to where the robot stopped.

### Why 59 walks

- If the robot falls in 5% of walks, 59 clean walks in a row happen with chance 0.95^59 = 4.9%. So 59 clean walks speak against 5% or more.
- Our simulated walker fell by itself in 14 of 224 runs, or 6.3% ([ROBOTSTOP](../../topics/ROBOTSTOP.md) line 56).
- Its chance of 59 clean walks is (1 - 0.0625)^59 = 2.2%. **Our present walking program would almost surely fail this gate.** That is the gate working.
- The sum assumes that walks are independent and alike. Real ones are not.

## Findings

### 1. Bench tests by subsystem found faults that only showed when parts were joined

- **Claim:** MABEL, a two-legged robot on a boom, was tested in pieces first. The authors call that choice wise.
- **What broke or misbehaved:**
  - Plated holes shorted pins, but only with the connector fitted and the board on its amplifier.
  - Two bought amplifiers died of over-current in an early experiment. Two sets of replacements oscillated, though the maker said they met specification.
  - Motors oscillated only once three or more were connected. A missing earth connection on the supply caused it.
  - Drive cables stretched by about 7° at the joint and upset the leg angle.
  - The walking program overran its 1 ms cycle. A hardware timer cut the power each time, as designed.
- **Source:** Koncsol and others, Humanoids 2010, pp. 2 to 5, [PDF](https://hybrid-robotics.berkeley.edu/publications/Humanoids2010.pdf).
- **Evidence:** user report by the builders. **Confidence:** high that it happened. One robot.
- **Affects:** `topics/FALSESTOP.md` (stages 1 to 3), `OPEN-PATH.md`. Joining parts needs a stage of its own.

### 2. Two open humanoids publish a joint-by-joint order

- **AGIBOT X1:** check each actuator before assembly, give it a number, zero it. Then wire all joints on a desk and run them forward and back. Only then assemble. Check the supply for shorts before power. The guide forbids that desk test on the assembled robot.
- **LeRobot Humanoid runtime:** start in read-only mode. Confirm that every motor answers. Compare the drawn pose with the real one. Move one joint at a time by 1 to 3°. Then test limits and tilt sensor. One person stays on the power cut-off.
- **Its rule for changes:** after any change of a constant, run the whole list again.
- **Sources:** [X1 development guide](https://www.agibot.com/DOCS/OS); [CALIBRATION.md](https://raw.githubusercontent.com/Virgileboat/lerobot-humanoid-runtime/main/CALIBRATION.md), sections 2 to 13. Both read through a page summary.
- **Evidence:** maker's instructions, project instructions. **Confidence:** medium. They say what to do, not what happened.
- **Affects:** `OPEN-PATH.md`, `topics/FIRSTJOINT.md`.

### 3. Figure built outward from a fixed pelvis, with the legs swinging in the air

- **Claim:** the pelvis was bolted to a fixture first. Then came the spine joints, then legs that did not touch the ground, then the torso. Low-level control was tuned at each step before walking was tried.
- **Warning sign they name:** buzzing or a stiff upper body suggests that the low-level control is not ready.
- **Source:** interview with a Figure engineer, [IEEE Spectrum, 2023](https://spectrum.ieee.org/figure-humanoid-robot-2665982283). Read through a page summary.
- **Evidence:** vendor claim. **Confidence:** medium. No failures are told, which is itself suspicious.
- **Affects:** `topics/FALSESTOP.md`. It supports stages D and E.

### 4. Balance switched on with the feet in the air wrecked a test

- **Claim:** in July 2025 a Unitree H1 thrashed while hanging from a crane. The crane came down and equipment was damaged. No injury was reported.
- **Cause:** the operator wrote that they ran a full-body program while the feet did not touch the ground.
- **Sources:** [OECD incident record](https://oecd.ai/en/incidents/2025-07-21-b91f); operator quoted by [VnExpress, 2025-07-23](https://e.vnexpress.net/news/tech/tech-news/fighter-humanoid-robot-thrashes-violently-sparking-safety-fears-4917778.html) and [Dynamic Business, 2025-07-24](https://dynamicbusiness.com/topics/technology/how-a-humanoid-robot-had-a-meltdown-during-lab-testing-session.html). All rest on one video and one post, so they count once.
- **Agreement:** NVIDIA's guide for the Unitree G1 warns against enabling lower-body control while the robot hangs ([deployment page](https://nvidia-isaac.github.io/GR00T-E2E-Reference-Workflow/real-robot-workflow/real-deployment.html)).
- **Evidence:** user report, plus vendor instruction. **Confidence:** high for the event, medium for the cause. No engineering report exists.
- **Affects:** `topics/BALANCE.md`, `topics/ROBOTSTOP.md`, `library/support/gantry.md`. The frame must also survive a thrashing robot, not only a falling one.

### 5. Makers agree on the change-over: lower, load the feet, start, then unhook

| Robot | Order in the manual | When the line goes |
|---|---|---|
| Unitree H1 | Hang, power on, ready pose, lower until the feet touch and the body is steady, start walking mode | After it marches, then stands |
| Unitree G1 | Hang with feet clear, start, lower until the feet touch, start control, let it settle | Once stable |
| AgiBot X2 | Hang, power on, about 1 min untouched, lower, standing-prep mode, lower on until the rope is slack, stable standing | After stable standing |

- **Going down is the reverse:** H1 is hooked up again and the rope tightened **before** damping mode.
- **Sources:** reseller manuals for [H1](https://www.docs.mybotshop.de/downloads/H1_User_Manual.pdf) (pp. 8 to 10) and [G1](https://www.docs.mybotshop.de/downloads/G1_User_Manual.pdf) ("Hang & Power On"); AgiBot's [X2 start-up guide](https://x2-aimdk.agibot.com/en/latest/operation_guide/start_up_guide.html).
- **Fading in:** NVIDIA enables the legs first, then the arms. For an untried program it raises the blend ratio slowly. Isaac Lab limits the fade to 0.3 per second, so it takes at least 1 / 0.3 = 3.3 s ([guide](https://isaac-sim.github.io/IsaacLab/main/source/policy_deployment/07_g1_sim2real/training_and_deploying_a_g1_visual_locomotion_policy.html)).
- **First start of any robot:** Quad-SDK asks for a harness or hoist and a stop within arm's reach ([page](https://robomechanics.github.io/quad-sdk/ros2/getting-started/hardware-bringup/)).
- **Evidence:** maker's and reseller's instructions. **Confidence:** high that this is common practice. These robots were already proven at the factory. Ours is not.
- **Affects:** `topics/FALSESTOP.md`, `library/followup/stop-button.md`.

### 6. The best counted gate: 177 motions under a gantry, then a subset without it

- **Claim:** every motion ran first on a Unitree G1 (35 kg) under a gantry that would stop a fall. Those judged safe were repeated without it.
- **Value:** 177 of 177 finished standing, one try each, over two days. The operator judged 21 unstable. All 21 recovered without loading the gantry. The authors give a 95% lower bound of 0.98 on success.
- **Gate before the gantry:** a simulator run had to pass first.
- **Source:** [arXiv 2609.26420](https://arxiv.org/pdf/2609.26420), pp. 3 and 7. A preprint.
- **Evidence:** measured. **Confidence:** medium. The walking controller was mature. The size of the second pass is not given.
- **Affects:** `topics/FALSESTOP.md` stages 4 and 5. A gate can be per motion, and can count line loads.

### 7. An eleven-step ladder: one change per version, crane first

- **Claim:** each version changed one thing. It ran in simulation, then under a crane, then free only after a clean run under the crane. No trials ran below 30 to 40% battery.
- **What failed:** version 1 fell in all of its three or more trials, though its simulated success was 98.3%. Soft foam floor made every version fall. One hand-over to the robot's own controller collapsed because the ankles were set too soft. Another lurched forward by about 1 m.
- **Source:** [arXiv 2611.11127v1](https://arxiv.org/abs/2611.11127), section 5 and Tables 6 and 7. **The author withdrew this paper in November 2026 pending internal review.**
- **Evidence:** user report. **Confidence:** low, because it was withdrawn and most versions had one or two trials. We use its method, not its rates.
- **Affects:** `topics/STEPPING.md`. A simulated success rate must never open a hardware gate. `OPEN-HARDWARE.md` line 43 already says so.

### 8. Leaving the boom and the lab broke a knee in two hours

- **Claim:** MABEL and its predecessor walked on booms. MARLO (55 kg) then walked across the lab for several weeks. Outdoors, a gantry followed it to catch falls without carrying it.
- **What went wrong:** the sidewalk was too narrow for the gantry. The next place sloped upward, so the settings had to change. It took 15 steps after several tries. After two hours it broke a knee.
- **Sources:** University of Michigan text on [Phys.org, 2013-12-04](https://phys.org/news/2013-12-two-legged-robot-u-michigan.pdf); mass from [IROS 2014](https://grizzle.robotics.umich.edu/files/IROS-final-2014-06-21.pdf), section II. In the experiments of that paper the computer and batteries were off the robot.
- **Evidence:** user report. **Confidence:** high for the event. The cause of the break is not given.
- **Affects:** stage I. A new floor and a new place are a new stage, and the gantry must fit there.

### 9. Evidence against us: a line kept too long also harms

- **Claim:** some two-legged teams at the 2015 DARPA contest banned safety lines early. They held that lines slowed development and made operators too careful.
- **The other side:** two teams had to rehearse without lines, and skipped most tasks for fear of a fatal fall. The authors read that as lack of trust in their own robot.
- **Source:** Atkeson and others, "What Happened at the DARPA Robotics Challenge, and Why?", PDF p. 10, [PDF](http://chenggang-liu.com/publications/jfr-what.pdf).
- **More against us:** Digit (45 kg) ran a week of full days outdoors without a gantry, with no falls reported ([arXiv 2303.03381](https://arxiv.org/html/2303.03381v2)). AGILOped (14.5 kg) is made to be used without one ([arXiv 2509.09364](https://arxiv.org/html/2509.09364v1)). Berkeley Humanoid (16 kg) fell 38 times in testing, with two hardware failures, both from loose screws and glue ([arXiv 2407.21781](https://arxiv.org/html/2407.21781v1), section 5.3).
- **Evidence:** user reports. **Confidence:** medium.
- **For us:** the light robots can afford falls. Ours weighs 43.5 kg in simulation, near Digit, which was a finished product. **We keep the line, but give it an end date per motion.** A small, light robot would let us learn to walk with far less support. That deserves a look before 24 full-size joints are bought.

### 10. Atlas ran hours to days between failures, so long clean runs are a hard gate

- **Claim:** one team's Atlas had a mean time between failures of hours or, at most, days. They often ran it with parts not working.
- **Source:** the same paper, PDF p. 3. **Evidence:** user report, no log shown. **Confidence:** medium. Atlas was hydraulic with electric forearms.
- **By hand:** our stage 4 asks for 100 hours. With failures at random and a mean of 24 h, a clean 100 h has chance e^(-100/24) = 1.6%. With 72 h it is e^(-100/72) = 25%. Stage 5 asks for 395 h: e^(-395/72) = 0.4%.
- **Limit of this sum:** the gate counts unexplained stops, not every failure. But each repair restarts the count if it changes wiring, limits or program.
- **Affects:** `topics/FALSESTOP.md` lines 187 and 188. Plan for several restarts, or let explained and repaired faults pause the count.

### 11. Last-minute changes and untested links failed at the contest

- Three teams had program bugs that long testing in copies of the course had missed (p. 4).
- One team had to change well-tested settings, perhaps because it ran on battery for the first time (p. 2).
- NASA's Valkyrie lost contact on the course. A newly added network filter blocked the operator's data ([IEEE Spectrum](https://spectrum.ieee.org/automaton/robotics/humanoids/update-nasa-valkyrie-robot)). Reviewers asked for long cycle tests.
- **Source for the first two:** the DARPA paper above. **Evidence:** user reports. **Confidence:** medium. The battery cause is the authors' guess.
- **For us:** changing from bench supply to battery is a stage of its own. Do it while still under the line. Do not change supply and remove the line on the same day.

### 12. Published distances: 1.5 to 2 m, none of them derived from a fall

| Robot | Distance | Source | Type |
|---|---|---|---|
| Spot, four legs | At least 2 m at all times, and 2 m clear all round | [Boston Dynamics manual 2.1.2](https://d3cjkvgbik1jtv.cloudfront.net/Spot+IFU/Spot+IFU+v2.1.2.pdf), p. 46 and section 5.14 | Maker's instruction |
| UBTECH Walker S2, 1.76 m tall, 70 kg | At least 1.5 m | [Manual](https://a.storyblok.com/f/298593/x/3ca9617eee/walker-s2-product-manual1011.pdf), section 2.1 | Maker's instruction |
| AgiBot X2, starting from lying down | 0.5 m clear radius | Start-up guide above | Maker's instruction |
| Unitree G1 | "Safe distance", no number | Manual above | Maker's instruction |

- **1.5 m is less than the Walker S2's own height.** If it tips over stiffly, its head lands farther out than that.
- **Ours, by hand:** the simulated head centre is 1.27 m up ([code study](../code-studies/robotstop.md) line 71). Add 0.6 m for a stretched arm (assumed) and 1.0 m for a lurch before the fall (the withdrawn paper of finding 7). 1.27 + 0.6 + 1.0 = 2.87 m. **Round up to 3 m from the walking line, not from the robot's present place.**
- **Evidence:** maker's instructions, then our estimate. **Confidence:** high for the quoted distances, low for 3 m. Thrown parts and a falling frame are not in it.
- **Roles:** NVIDIA asks for two people, one to operate and one only to watch and stop. It also forbids holding the robot back by hand ([safety page](https://nvidia-isaac.github.io/GR00T-E2E-Reference-Workflow/real-robot-workflow/g1-introduction-and-safety.html)).
- **Affects:** `topics/ROBOTSTOP.md` line 226.

### 13. Makers do not agree on what the stop button does

- **UBTECH Walker S2:** the emergency stop locks all motors. The manual says that a locked robot can stand but falls at a touch (sections 4.3.3 and 4.4).
- **Unitree H1:** the stop keys select damping, and the robot sinks to the ground (H1 manual, p. 11).
- **Evidence:** maker's and reseller's instructions. **Confidence:** high for the wording. Nobody gives fall counts.
- **For us:** the Walker text agrees with our simulation, where braked robots fell at a 10 N·s bump. It also means that no maker's rule can be copied. Test ours in stage G.

### 14. One team tuned the gait on hardware until the motors died

- **Claim:** a three-legged walking robot moved differently each time it ran the same motion. The student ruled out messages, data and drives, and blamed prototype motors.
- **What broke:** four motors failed for good while the gait was being tuned. The spares ran out. The whole robot was taken apart and the motors were sent abroad.
- **Source:** Virginia Tech master's thesis, 2014, thesis pp. 45 and 46, [PDF](https://vtechworks.lib.vt.edu/bitstreams/2a8b375b-68ee-4364-b7f4-9eee2f6defb4/download).
- **Evidence:** user report. **Confidence:** high that it happened. The cause was never found.
- **For us:** "same command, same motion" is a gate for stage C, not something to discover while walking. Repeat one test motion ten times and compare the records. Have spare motors and drives in hand before stage G.
- **Affects:** `topics/FALSESTOP.md`, `OPEN-PATH.md`.

## Contradictions with our pages

| File and line | It says | The source says | Proposed change |
|---|---|---|---|
| `topics/FALSESTOP.md` 186 to 187 | From a three-joint arm to the whole robot on a tether | Published orders have a desk test of all joints, legs in the air, and a hanging stage (findings 2, 3, 5) | Add stages C to F |
| `topics/FALSESTOP.md` 188 | The tether goes after 100 hours without an unexplained stop | Teams release it per motion, after clean runs under the line (findings 6, 7) | Add "line never loaded" and "button tested" |
| `topics/BALANCE.md`, advice 3 | The robot should hang from a stand in early tests | Hanging with balance on is the known way to wreck the test (finding 4) | Add: balance locked out until both feet carry weight |
| `library/failures/part-12.md` 181 | No cause is given. "Balance on while hung" is our guess | The operator said exactly that, quoted in the press (finding 4) | Change "our guess" to "the operator's account" |
| `library/followup/stop-button.md` 12 and 143 | A stand key picks one of two behaviours | Stepping under a line is a third case (finding 5) | Add a third position |
| `topics/ROBOTSTOP.md` 226 | Keep a body height plus an arm's length away while it steps | A robot can travel about 1 m before it falls (finding 7, weak source) | Measure from the walking line and add 1 m |

**In agreement:** `OPEN-PATH.md` step 5 brings the robot up one limb at a time. Finding 3 supports that.

## What remains unknown

- **A full plan with pass marks.** We searched for bring-up, commissioning, gantry, test stand, tether and lessons learned, with and without robot names. We found no complete one.
- **How many clean guarded runs others demand.** One paper used one run per motion. No source argues for a number.
- **Failure logs.** We found no public log of hours against failures for any two-legged robot.
- **ARTEMIS.** A 2023 UCLA thesis has a section called "Assembly and Robot Bring-up". The file was too large for our reader. **It is the best next source.** The team's [short paper](https://artemis.romela.org/static/pdfs/artemis_final.pdf) tells of no bring-up steps or failures.
- **LOLA.** The Munich theses may tell of early faults. The site refused automated reading.
- **Whether 3 m is enough.** No published fall-distance measurement was found.
- **What our button does to a healthy stepping robot.** Still not simulated.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**Card 1. Balance on while hanging**
- *Question:* does our balance program thrash if the feet carry nothing?
- *Why:* finding 4. It decides whether the "feet loaded" lock is needed in the program, in the stop board, or both.
- *Method:* hang the simulated robot from a spring line, feet 50 mm clear. Start balance. Repeat with the feet touching at 10, 50 and 100% of weight.
- *Expected by hand:* the program pushes against a floor that is not there. Its ankle and hip commands should run to their limits within about a second. This is reasoning, not a sum.
- *Would change our minds:* joint speeds stay below 1 rad/s in every case. Then a warning is enough.
- *Load:* light to heavy. *Priority:* high.

**Card 2. Button presses under a slack line**
- *Question:* how often does the line catch the robot when the button is pressed while stepping?
- *Why:* it is the missing gate between stages G and H.
- *Method:* simulate 40 robots, one press each at a random moment, with the two-step button and with "brake everything". Record line load.
- *Expected by hand:* braking everything felled 45 of 76 robots, or 59%, after one joint stopped. For 40 robots that is about 24 catches. For foot down, then stand, 2 of 76 fell, so about 1.
- *Would change our minds:* more than 4 catches of 40 with the two-step button.
- *Load:* heavy. *Priority:* high. It overlaps with card A of the stop button page, so run them together.

**Card 3. How far does it travel before it lands?**
- *Question:* is 3 m from the walking line enough?
- *Method:* take the stored falls. Measure the farthest point of head and hands from the planned path at first contact and at rest.
- *Expected by hand:* about 1.27 + 0.6 = 1.9 m without a lurch.
- *Would change our minds:* any fall beyond 2.5 m. Then the distance must grow.
- *Load:* light if positions are stored, heavy if not. *Priority:* medium.

**Card 4. The gate on the present walker**
- *Question:* how many walks does our simulated walker finish before its first unprovoked fall?
- *Method:* 59 full walks for each of 10 robots, no faults.
- *Expected by hand:* at 6.3% per walk the first fall comes after about 1 / 0.0625 = 16 walks.
- *Would change our minds:* most robots pass 59. Then falls belong to a few weak robots, and the gate should count robots, not walks.
- *Load:* heavy. *Priority:* medium.

**Card 5. Hanging joint check on real hardware**
- *Question:* does the read-only and 1 to 3° test find swapped wires and wrong signs?
- *Method:* on the first limb, brakes tested, limb unable to fall, nobody within reach. A second person plants one swap without telling the tester.
- *Expected:* every swap is found before any motion above 3°.
- *Would change our minds:* one missed swap. Then the check must be automatic.
- *Load:* hardware. *Priority:* later, needs the owner's decision.

## Sources opened

| Source | What we read |
|---|---|
| [Koncsol 2010, MABEL](https://hybrid-robotics.berkeley.edu/publications/Humanoids2010.pdf) | Full text |
| [Atkeson, DARPA contest](http://chenggang-liu.com/publications/jfr-what.pdf) | Passages on testing, lines, failures and safety, found by word search |
| [arXiv 2609.26420](https://arxiv.org/pdf/2609.26420) | Passages on the gantry and the hardware runs |
| [arXiv 2611.11127v1](https://arxiv.org/abs/2611.11127), withdrawn | Section 5, Tables 6 and 7, passages on rope and crane |
| [MARLO, Phys.org](https://phys.org/news/2013-12-two-legged-robot-u-michigan.pdf) and [IROS 2014](https://grizzle.robotics.umich.edu/files/IROS-final-2014-06-21.pdf) | Most of the article. Passages of the paper |
| [H1](https://www.docs.mybotshop.de/downloads/H1_User_Manual.pdf) and [G1](https://www.docs.mybotshop.de/downloads/G1_User_Manual.pdf) reseller manuals | Start-up and warnings |
| [Spot manual](https://d3cjkvgbik1jtv.cloudfront.net/Spot+IFU/Spot+IFU+v2.1.2.pdf) | Passages on distance. The file sits on a cloud host, not on the maker's own site |
| [Walker S2 manual](https://a.storyblok.com/f/298593/x/3ca9617eee/walker-s2-product-manual1011.pdf) | Safety, power and mode sections |
| [arXiv 2603.20147, AGILE](https://arxiv.org/pdf/2603.20147) | Passages on hardware. It advises checking every joint's sign in the model before training. No staged hardware plan |
| [Berkeley Humanoid, conference version](https://hybrid-robotics.berkeley.edu/publications/ICRA2025_Berkeley_Humanoid.pdf) | Passages on rope, falls and failures. They confirm the 38 falls and two failures |
| [Virginia Tech thesis, 2014](https://vtechworks.lib.vt.edu/bitstreams/2a8b375b-68ee-4364-b7f4-9eee2f6defb4/download) | Hardware testing passage, pp. 44 to 46 |
| [ARTEMIS paper](https://artemis.romela.org/static/pdfs/artemis_final.pdf) | Word search only |
| [arXiv 2204.07846](https://arxiv.org/pdf/2204.07846) and [HOPPY](https://arxiv.org/pdf/2103.08433) | Word search only. Nothing used |

**Read through a page summary, not word for word:** AGIBOT X1 and X2 guides, LeRobot Humanoid calibration, both NVIDIA pages, Isaac Lab, Quad-SDK, both IEEE Spectrum pages, VnExpress, Dynamic Business, the OECD record, and arXiv 2303.03381, 2407.21781 and 2509.09364. Also read, with no bring-up plan in them: [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249v1), [MEVITA](https://arxiv.org/html/2508.17684v1), [UBTECH Tienkung](https://docs.ubtrobot.com/walker-tienkung/en/docs/V2.0.4.x/user-guide/3), a [Unitree A1 lab page](https://raillab.github.io/robot-docs/docs/a1-dog/a1dog-getting-started) and an [Isaac Sim tutorial](https://docs.isaacsim.omniverse.nvidia.com/latest/robot_setup_tutorials/tutorial_humanoid_workflow_deploy.html).

**Could not open:**
- [UCLA thesis on ARTEMIS](https://escholarship.org/content/qt0qz3p57g/qt0qz3p57g.pdf): too large.
- [Munich LOLA theses](https://mediatum.ub.tum.de/doc/980754/file.pdf): automated access refused.
- NASA's Valkyrie paper, the Italian leg-test thesis and a RoboCup team's Booster T1 page: our reader could not check the sites.
- AgiBot's online manual wiki: needs a login. A search result showed "at least 1 m" there. **Unverified, not used.**
- The IEEE humanoid standards report: refused.
