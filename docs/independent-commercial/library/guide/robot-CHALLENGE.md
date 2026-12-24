# Whole-robot rules, challenged

**Nothing in the two lists is wrong in direction, but several numbers do not carry to our robot.** The 20 rules collapse to about nine. One is rejected as written (B5, "actuators are about half the mass"). Three need a safety or arithmetic correction before use: braking energy (A4, B2), the one-hour heat test (B6) and mass placement (A10). Both collectors also missed a published torque-margin table; B wrote that no source gave a number.

*Written 23 December 2026. Challenges [robot-A](robot-A.md) and [robot-B](robot-B.md). PDFs were read as extracted text. Web pages were read through a summarising tool, so their wording is second-hand. Sums marked "by hand" are mine. Our own numbers are simulation or estimates; nothing of ours is built.*

## Three warnings that apply to every rule

**A and B agreeing is not two sources.** Both lean on the same seven: the 25 kg chain-driven quadruped, one biped builder's blog, the DARPA challenge paper, Berkeley Humanoid, the Carlson thesis, one post on command rates, and the moteus maker. Count each once.

**Most evidence comes from smaller robots.** The quadruped runs on 22.2 V and its actuators weigh 0.92 kg. ToddlerBot weighs 3.4 kg, and the hopping leg uses small integrated motors. Our simulated robot weighs 43.5 kg and runs at 37.8 V.

**Failure stories prove possibility, not frequency.** I also found no failure count by part for a modern electric legged robot.

## Verdicts

| Rule | Verdict | The condition or reason |
|---|---|---|
| A1 Size for the longest hold | **Keep** | Check motor *and* drive: the key example overheated its drives, not its windings |
| A2, B1 Clamp cables at joints | **Keep, merge** | 100,000 cycles is an entry test from one builder |
| A3 Weight table with growth | **Keep with condition** | 15% comes on top of growth per part. It does not replace it |
| B5 Actuators about half the mass | **Reject as a budget** | Its own table runs from 44% to 86%. Keep its "redo the sums" half |
| A4, B2 Plan for braking energy | **Keep with condition** | Do the sum for one cut-off drive, not the whole robot's capacitors |
| A5, B3 One joint, one limb, robot | **Keep, merge** | Three teams support it, not five. Then run long sessions too |
| A6, B4 Failure every 6 to 20 hours | **Keep with condition** | A starting guess for a first build, not a forecast |
| A7, B8 3 to 6 drives per bus | **Keep, merge** | Six is the top end. "A third empty" is judgement |
| A8 Branch power beyond 3 drives | **Keep with condition** | One maker. The capacitor limit matters more than the number 3 |
| A9 Top speed at sagged voltage | **Keep, merge with B7** | The formula checks out. The robot in the paper was not yet built |
| A10 Next kilogram near the body | **Keep with condition** | True for swinging. It can be backwards for a slow crouch |
| B6 One-hour heat test | **Keep with condition** | Stop on temperature, not on the clock. "Wrong by half" does not carry over |
| B7 Test on the real supply | **Keep** | After low-voltage, low-current first power-up |
| B9 Stock slow-to-replace parts | **Keep with condition** | The one-week line is judgement |
| B10 Keep the computer powered | **Keep** | Only with a fresh enable after power returns |

## The evidence, rule by rule

### A1. Size every joint for its longest hold: keep

- **Source check, quadruped.** It says the *motor drivers* overheated. The cure was thermal paste between the knee heat sink and the hip-to-knee coupling. Run time went from 10 to 30 minutes. ([Paper](https://arxiv.org/html/2503.14255v1), II-C2 and IV-A3.) It supports "cool the drive through the link", not "the winding is the limit".
- **Source check, Valkyrie.** Balancing on one leg brought it to a 75 °C *warning zone* in under two minutes. The test provoked this on purpose, so it is not a failure. ([Paper](https://arxiv.org/pdf/1902.00187), section VII-A.)
- **New independent support.** A DARPA underground-challenge team burned out motors on tracked robots several times. It fitted stronger motors and added a thermal model. ([Team CSIRO paper](https://ar5iv.labs.arxiv.org/html/2302.13230).)
- **When it fails.** "Longest hold" is the wrong test for a repeated lift. Use the root-mean-square torque (square it, average it, take the root) over the motor's warm-up time.
- **At our size:** holds. Our simulated shoulder reaches 110 °C after 74 to 578 s ([ROBOTPACK](../../topics/ROBOTPACK.md)).
- **Strength:** strong.

### A2 and B1. Clamp every cable that crosses a joint: keep, merged

- **Source check.** The maker's guide says it plainly ([electrical setup](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md), "Power Connectorization"). The quadruped and the [hopping leg](https://hackaday.io/project/207264/logs) (log 10) are real disconnections.
- **Weaker than stated.** The [biped blog](https://lupusorina.github.io/blog/2024/connectors) shows a loose plug, but does not link it to its failed drive.
- **The 100,000 cycles.** They come from [one leg test](https://blog-575.pages.dev/2020/10/22/new-leg-cable-management) that ended without visible wear. By hand: an arm lifting every 3 s reaches 100,000 cycles in 83 hours.
- **Counter-example to "wires fail most".** I recounted the [iCub diary](https://mediawiki.isr.tecnico.ulisboa.pt/wiki/ICub_logbook) from an extracted list: about 10 electrical wire or contact faults in 36. Steel tendons account for about 9 more. We have no tendons.
- **At our size:** holds, and matters more. Heavier limbs pull harder and the wires are thicker.
- **Strength:** strong for clamping, medium for any cycle number. Use the cable rules in [mechanics-A](mechanics-A.md) for bend and twist.

### A3. Weight table with growth: keep with condition

- **Source check: correct.** The 2025 Goddard table asks for more than 15% before and at the first requirements review, 10% at preliminary design and 5% at critical design. Spare mass is divided by the *basic* mass, after growth per part is added. ([GSFC-STD-1000 Rev I](https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf), Table 1.06-1, p. 10.)
- **Missed in the same document.** Rule 1.31 says to size actuators for expected mass growth. Its note keeps older advice of 100%, 50% and 25% actuator margin as the design matures (p. 25). It concerns spacecraft attitude control.
- **At our size.** Our drawing grew 45%, from 30 to 43.5 kg. A flat 15% would have failed. One case is not a rule either.
- **Strength:** strong for the method, medium for the numbers.

### B5. "Actuators are about half the mass": reject as a budget

- **Why.** The table behind it gives 44%, 55% and 75 to 86%. That is a spread, not a half. The last robot's total is its builder's [estimate](https://hackaday.io/project/192122/logs), never weighed.
- **Definition problem.** Some of these actuators are also the leg's structure.
- **What survives.** Redo every torque sum when the mass moves. By hand: 5% more mass gives 1.05² = 1.10, so 10% more winding heat. That is a sensible trigger.
- **Useful alarm.** B's sum stands: 24 of our example motor and gear sets would weigh 34 kg. Light joints need smaller parts.

### A4 and B2. Braking energy: keep, but correct the sum

- **Source check: correct.** The maker's guide supports the 75 to 80% charge limit, the 8-cell advice and the warning about lab supplies ("Regenerative braking safety"). The [2019 post](https://blog-575.pages.dev/2019/11/04/flux-braking-with-the-moteus-controller) supports B's story, with the battery cut-off as the author's theory.
- **Both sums are too kind.** They use 4,000 µF. If one fuse or branch switch opens, a single drive may be alone. Our pages use 470 µF as the example for that case ([REGEN](../../topics/REGEN.md)).
  - By hand, 1 J into 470 µF: √(37.8² + 2 × 1 / 0.00047) = √(1,429 + 4,255) = **75 V**, not 44 V.
  - By hand, energy to go from 37.8 V to 54 V: ½ × 0.00047 × (2,916 − 1,429) = **0.35 J**.
- **54 V is not the only limit.** The maker's power_dist r4.5b switch accepts [10 to 44 V](https://github.com/mjbots/power_dist). By hand, 4,000 µF reaches 44 V after ½ × 0.004 × (1,936 − 1,429) = 1.0 J.
- **Missed setting.** `servo.max_regen_power_W` limits the power sent back by heating the motor instead. It is **off by default**. Past the current limit, the rest still goes to the supply. ([Configuration reference](https://github.com/mjbots/moteus/blob/main/docs/reference/configuration.md); read in our vendor copy.)
- **It is not a full cure.** The maker's example motor (0.05 Ω, 40 A) burns 120 W. Our estimate for one heavy joint is 250 W.
- **A trap in B2.** A diode across a fuse does give energy a way out ([Robohub](https://robohub.org/where-to-place-fuses-and-how-to-protect-your-robot-and-motors)). Across a *stop switch* it lets a braking joint feed the rest of the robot.
- **Strength:** strong for the physics.

### A5 and B3. One joint, one limb, then the robot: keep, merged

- **Source check.** [Project Valor](https://www.rs-online.com/designspark/project-valor-phase-2), TOPS and the hopping leg each found real faults on one leg. The [Luna](https://dev.to/nalinangrish/luna-my-journey-building-a-robotic-dog-and-learning-the-hard-way-6ja) and [underwater team](https://robonation.org/app/uploads/sites/4/2019/10/CUBoulder_RS16_Paper.pdf) stories are about missing sums and untested components. They are not limb tests.
- **Counter-example, confirmed.** The TOPS leg jumped in August 2023. The full robot's knee belts skipped in October. One limb can pass and the robot still fail.
- **The battery story is weak.** The DARPA paper says "perhaps" ([PDF](http://chenggang-liu.com/publications/jfr-what.pdf), section 2.2). Do not quote it as a cause.
- **Add a last step.** Two underground-challenge teams found that short tests were not enough. One had not run long missions often enough, and weekly trials did not replace field runs ([CERBERUS](https://ar5iv.labs.arxiv.org/html/2201.07067), section 11). The other met trouble when its fleet grew late (Team CSIRO, above).
- **Strength:** strong practice, no controlled comparison.

### A6 and B4. A failure every 6 to 20 hours: keep with condition

- **Source check: correct, but it is one source.** Both cite the same [2004 abstract](https://digitalcommons.usf.edu/etd/980). It covers 13 studies of ground vehicles, and the answer depends on how "failure" is defined.
- **Counter-examples.** Four ANYmal robots finished the underground final without a fall, and their team calls the hardware mature ([CERBERUS](https://ar5iv.labs.arxiv.org/html/2207.04914)). Team CSIRO ran its platforms for many hundreds of hours, though not without failures.
- **Use it so.** Assume 6 to 20 hours until your own log has about ten failures. Then use the log.
- **The "one hour" swap target** is A's judgement, and A says so.
- **Strength:** medium.

### A7 and B8. Three to six drives per bus, one bus per limb: keep, merged

- **Source check.** [Berkeley Humanoid Lite](https://arxiv.org/html/2504.17249v1) runs one 1 Mbit/s bus per limb at 250 Hz. The quadruped uses three drives per bus.
- **AGILOped's 800 Hz is a ceiling.** The [paper](https://arxiv.org/html/2509.09364v1) divides the most the bus can carry by five motors. By hand, 1,000,000 / 4,000 = 250 bits per exchange, so nothing is left over. With B's third kept free, it would be about 530 Hz.
- **At our size.** 24 joints on four buses is six each, the most the maker tested. Its [post](https://blog-575.pages.dev/2024/05/16/optimizing-moteus-command-rate) says to halve benchmark rates or worse.
- **When it fails.** Six drives on 5 Mbit/s need twisted wires, good crimps and termination. If that fails, the maker's fallback is 1 Mbit/s (electrical setup, "Long daisy chains"). **Check that the robot still works at 1 Mbit/s before fixing the wiring.**
- **Strength:** strong as practice, medium for fault isolation.

### A8. Branch the power beyond three drives: keep with condition

- **Source check: correct,** but one maker only. The quadruped's three-drive chain shows that three can work, not that four fails.
- **The harder limit.** The same maker allows 4,000 µF in total behind its precharge switch. By hand, at 470 µF each: 4,000 / 470 = 8 drives. All 24 would be 11.3 mF. **Our robot needs several switched branches whatever the wiring shape.** Confirm the real capacitance first.
- **Strength:** medium.

### A9 and B7. Use the sagged voltage and the real supply: keep, merged

- **Source check.** The formula matches equation 5 in the [MIT Humanoid paper](https://arxiv.org/pdf/2104.09025), and I repeated both sums. The shortfall was seen in the team's *earlier* work. This paper describes a robot that "will stand" 0.7 m tall, so its results are simulated.
- **Easy mistake.** P is power at the battery, after motor and drive losses, not mechanical power.
- **Independent support.** The FIRST robotics manual says to list every load and plan which may run together ([brownouts](https://docs.wpilib.org/en/stable/docs/software/systemcore-info/systemcore-brownouts.html)).
- **B7's best case is unproven,** as B says: the leg was rebuilt between the failed and good runs ([log 13](https://hackaday.io/project/207264/log/253162-log-13-hand-held-hops-up-to-11-ms-november-6-2026)).
- **Strength:** strong physics, medium reports.

### A10. Put the next kilogram near the body: keep with condition

- **Source check: correct.** The [Tello authors](https://ar5iv.labs.arxiv.org/html/2203.00644) ask how light limbs must be and set no limit.
- **Where it can be backwards.** In a slow crouch, the knee holds up what is *above* it. A motor on the shin does not load that knee much. Move it to the torso and it does. This is my statics argument, not a cited result.
- **Where it clearly holds.** For a horizontal arm, 1 kg at 0.4 m costs 1 × 9.81 × 0.4 = 3.9 N·m. That is 23% of our 17.3 N·m test load.
- **At our size.** Our present limits are holding heat in the crouch and shoulder. Apply the rule to arms first. For legs, compute the crouch and the swing separately.
- **Strength:** strong for arms and fast legs, weak for slow legs.

### B6. The one-hour heat test: keep with condition

- **Source check: numbers correct.** The model said about 40 °C and the motor reached 89 °C ([log 6](https://hackaday.io/project/207264/log/252635-log-6-heat-test-part-two-the-knee-housing-october-29-2026)).
- **Why "wrong by half" does not carry over.** That motor contains its own drive, which used about 3 W at almost no torque. By hand, of 9.3 W about 4.6 W was copper. At twice the torque, copper would be about 18.6 W and the fixed 3 W would matter far less.
- **Safety correction.** Our shoulder may pass 110 °C within minutes. **End the test at a temperature limit set beforehand.** Start at half torque, lock the joint, and keep people out of reach.
- **Strength:** strong for "measure it", weak for the factor of two.

### B9. Stock what takes over a week to replace: keep with condition

- **Source check.** The diary supports the 68, 21, 27 and 4 day figures.
- **Independent support.** Team CSIRO designed two vehicles to share spares and kept duplicate hardware at home.
- **At our size.** Few joint types save spares but add mass. Stock one spare per *type*, starting with the drive.
- **Strength:** medium.

### B10. Keep the computer powered: keep

- **Source check.** [MEVITA](https://arxiv.org/html/2508.17684v1) has a separate 12 V logic battery, and its wireless stop acts on motor power through a relay. The [RoboCup report](https://hsl.robocup.org/wp-content/uploads/2026/03/ZJUDancer-tdp-69b9460e46882.pdf) confirms the reboots.
- **When it fails.** The drives themselves may still lose power and forget their position. Test what each joint reports after a power cut.
- **Strength:** medium.

## Strong rules both missed

### M1. Give each kind of load its own torque margin: 1.5 for gravity, 3 for friction, 1.25 for acceleration

- **This corrects B,** which rejected a twofold margin because no source gave a number, and A, which found one only in hobby tutorials.
- **Source.** [NASA-STD-5017B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/2022-12-06-NASA-STD-5017B-Approved.pdf), Equation 4-1 and Table 1, pp. 19 to 21. (Standard.)

| Where the torque figure comes from | Friction and other variable loads | Fixed loads | Acceleration |
|---|---:|---:|---:|
| Calculation | 3.00 | 1.50 | 1.25 |
| Test of the real unit, worst conditions | 2.00 | 1.25 | 1.10 |

- **Why it works.** Friction changes with age and temperature. Weight does not. Margins shrink as tests replace guesses.
- **By hand, for us.** Counting our 17.3 N·m load as fixed: 1.5 × 17.3 = 26 N·m on paper, plus 3 × friction. After testing, 1.25 × 17.3 = 21.6 N·m, plus 2 × friction.
- **For a holding device such as a brake,** the standard puts disturbing torques in the *variable* column. That is much stricter: 2.0 × 17.3 = 34.6 N·m at the joint, even after testing.
- **When it fails.** It is written for spacecraft mechanisms that cannot be repaired. It does not cover heat. Use it to find weak joints, not as a legal limit.
- **Strength:** medium for robots: one respected standard, and counting gravity as "fixed" is my reading.
- **Check in under an hour.** One row per joint, three torques, three factors.

### M2. After every rebuild, prove which motor is which and which way it turns

- **Why it works.** One crossed wire or number makes a good controller push the wrong way.
- **Evidence.** Goddard rule 1.07 asks for end-to-end sign checks and advises an independent observer (Rev I, p. 11). The hopping leg's hip and knee motors traded places unnoticed (log 13).
- **When it fails.** A sign check does not find a wrong scale.
- **Strength:** strong. It is already rule 4 in [testing-A](testing-A.md); add "after every rebuild". B only mentions it in passing.
- **Check in under an hour.** Motor power off: move each joint by hand and watch its name, sign and size on screen.

### M3. Expect the operator to cause many of the failures

- **Evidence.** All six top DARPA teams reported major operator errors, and the authors call these the biggest enemy (sections 2.1 and conclusions of the PDF above). Separately, Team CSIRO found that most rollovers happened under manual driving.
- **When it fails.** Both were remote, timed contests. A calm bench is easier.
- **Strength:** strong. The remedy is in [safety-B](safety-B.md), rule 10.
- **Check in under an hour.** Count the steps from "something is wrong" to "stopped". It should be one.

### M4. Never let one contact or force sensor decide that a foot is down

- **Evidence.** In 33 Valkyrie runs, 14 failed, and 6 of those came from wrong foot force readings that led to falls. The authors blame temperature and load direction. ([Paper](https://arxiv.org/pdf/1910.00761), results and "Addressing Hardware Issues".)
- **When it fails.** Motor-current estimates, the usual second opinion, are blurred by gear friction at 15:1.
- **Strength:** medium: one robot, but counted.
- **Check in under an hour.** Log the unloaded sensor cold and warm. The drift must stay well below the contact threshold.

## Rejections I agree with, and one I do not

- **Agree:** "wiring is the top cause", "motors should be 40%", "one actuator type everywhere", "simulate enough and it will work". The 40% figure is a passing remark that [cites another paper](https://arxiv.org/html/2307.11573).
- **Disagree:** dropping torque margins because no source gives a number. A flat factor of two is still wrong; a factor per kind of load is sourced. See M1.

## Suggested short list for the guide

1. Size for the longest hold, and cool the drive through the link (A1, B6).
2. Clamp every cable at every joint (A2, B1).
3. Weight table with growth, and redo the torque sums at +5% (A3, B5).
4. Torque margin by kind of load (M1).
5. Name what absorbs braking energy when each switch opens, one drive at a time (A4, B2).
6. One joint, one limb, robot, long runs, on the real supply (A5, B3, B7, A9).
7. One bus per limb, at most six drives, still working at 1 Mbit/s (A7, B8).
8. Assume a stop every 6 to 20 hours, log it, and stock one spare per type (A6, B4, B9).
9. Recheck identity and sign after every rebuild (M2).

A8, A10, B10, M3 and M4 are good second-line rules.

## One experiment card

**Which mass hurts which joint?** *Question:* does moving 1 kg from shin to torso help or hurt our robot? *Why:* it decides where ankle motors go. *Method:* add 1 kg at the shin, thigh and torso in turn; compare knee heat in the half-crouch and hip torque in the swing. *By hand:* the torso kilogram raises crouch knee torque and the shin kilogram barely does; the shin kilogram dominates the swing. *Would change our minds:* the shin kilogram also raising crouch heat clearly. *Load:* light. *Priority:* medium.

## What I did not check

- Goddard's older Rev G, the 2026 control abstract A cites, and the Q8bot, TOPS and Solo details beyond what is stated here.
- The masses behind Berkeley Humanoid's 55%. I saw the unit masses, not the count of each type.
- The real capacitance of a moteus x1. The 470 µF is our pages' example value.
- The full Carlson paper. Only its abstract page was read.
- Whether Table 1 of NASA-STD-5017B has ever been applied to a legged robot. I did not search for it.
