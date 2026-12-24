# Simulation, collector B: what mattered when teams compared simulation with real robots

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

*2026-12-23. Reading and hand arithmetic only. Nothing was run or measured. Project numbers are estimates or simulation.*

**Conclusion: get the joint right before the world.** Teams that failed on hardware mostly had the wrong motor, delay or friction. Finer contact settings and wide random variation did not rescue them. Four of the ten rules below concern the motor and gear.

**A warning about this evidence.** Most of it comes from walking robots run by learned controllers. A learned controller searches for whatever the simulator allows, so it punishes a wrong model harder than a simple position loop does. The order of importance should carry over to our joint. The exact numbers will not.

**How the sources were read.** *[text]* means I read the relevant passages in the paper itself. *[page tool]* means a tool read the web version and reported the figures. Open those once more before quoting them elsewhere.

Terms used throughout:
- **Actuator:** the drive, motor and gear together.
- **Policy:** a controller found by trial and error in simulation.
- **Randomising:** giving each simulated machine slightly different values, so the controller cannot rely on one exact machine.

## The ten rules, best first

### 1. Compare commanded and real joint torque or motion before you simulate the robot

- **Rule:** Replace the ideal motor with a model checked against a recording of your own actuator. Do this before any randomising.
- **Why it works:** An ideal motor gives any torque at once. A real one lags, saturates and rubs.
- **Learned from failure:**
  - ANYmal, four legs with springs in its joints: the ideal model missed torque by 3.55 N·m on average. A model fitted to recordings missed by 0.74 N·m. Policies trained on the ideal model, and on a hand-tuned model, fell on the first step. (Measured; [Hwangbo 2019](https://arxiv.org/abs/1901.08652), actuator comparison in the results, and "Modeling the actuation") *[text]*
  - Minitaur, four legs, nearly direct drive: randomising without a better motor model still did poorly on the robot. (Measured; [Tan 2018](https://arxiv.org/abs/1804.10332), "Narrowing the Reality Gap") *[text]*
- **When it fails:** A Laikago robot walked without a fitted motor model. It had soft position gains and under 4 ms of delay ([Xie 2021](https://arxiv.org/abs/2011.02404), sections IV and VII) *[text]*. A fitted model is also only good for the motions it saw.
- **Strength:** strong. Two teams, two motor types, both with hardware comparisons.
- **Check in under an hour:** Play one recorded command through the model. Plot real and simulated motion on the same axes.
- **Affects:** `topics/VIRTUALJOINT.md`, `topics/FIRSTJOINT.md`.

### 2. Measure the full delay, command to seen movement, and put it in the model

- **Rule:** Send one short pulse. Time it until the controller *sees* the movement. Use that number, plus its spread.
- **Why it works:** Delay turns a correcting push into a late push. By hand, the lag is 360° × frequency × delay. At 5 Hz, 15 ms costs 360 × 5 × 0.015 = 27°.
- **Learned from failure:**
  - Minitaur measured 3 ms in its motor loop and typically 15 to 19 ms in its main computer. Without delay in the model, the controllers did not work on the robot. ([Tan 2018](https://arxiv.org/abs/1804.10332), section V-A) *[text]*
  - A robot arm pushing a puck succeeded in 89% of real tries with everything randomised. With fixed timing it managed 29%, and without sensor noise 25%. Holding link mass fixed still gave 64%. Each case had only 12 to 28 tries. (Measured; [Peng 2018](https://arxiv.org/abs/1710.06537), ablation table) *[text]*
  - Laikago policies trained without delay failed above 17 ms. Trained with up to 20 ms, they coped with 32 ms. ([Xie 2021](https://arxiv.org/abs/2011.02404), section VI-B) *[text]*
- **When it fails:** One fixed number hides jitter, meaning delay that changes from message to message. It matters little when the delay is already far below what the loop tolerates.
- **Strength:** strong. Three independent teams.
- **Check in under an hour:** Do the pulse test on an unloaded bench motor. Do not add up datasheet delays instead.
- **Affects:** `topics/VIRTUALJOINT.md`, `topics/OUTPUTLOOP.md`.

### 3. Add the rotor's inertia times the gear ratio squared

- **Rule:** At the joint, rotor inertia counts as J × N². At 15:1 that is 225 times. Leaving it out is a wrong model, not a simplification.
- **Why it works:** The rotor spins N times faster, so it takes N² times the effort to speed up, seen from the output.
- **Hand sum for our joint:** 5.69 × 10⁻⁴ kg·m² × 225 = **0.128 kg·m²**. The model's load is 0.18 kg·m². So the rotor is 0.128 ÷ 0.308 = **42% of everything that moves**. Both inputs are estimates (`outside/data.py`).
- **Evidence:**
  - One team calls this value decisive for a stable learned gait. Too low a value gave jerky motion. It gives no number. ([DeepWalk](https://arxiv.org/abs/2106.00534), section IV-F) *[page tool]*
  - On a single drive with its compensation off, the value fitted from motion agreed with the calculated rotor inertia within 2%. ([PACE](https://arxiv.org/abs/2509.06342), section 4.1.1) *[page tool]*
  - MuJoCo, a common open simulator, calls it *armature*. The default is zero, so it must be added by hand. ([MuJoCo modelling guide](https://mujoco.readthedocs.io/en/stable/modeling.html), "Model parameters") *[page tool]*
- **When it fails:** The fitted value can absorb other errors. On one leg joint PACE fitted about four times the expected value. The drive's own compensation also acted like extra inertia. Treat a large mismatch as a clue.
- **Strength:** strong. It is basic mechanics, plus a measured check.
- **Check:** Five minutes with the motor sheet. If the maker does not publish rotor inertia, time a spin-up at known torque.
- **Affects:** `outside/PARTS.md` (rotor inertia is still an estimate), `topics/REALITY.md`.

### 4. Measure friction on your own gear, moving, standing still and under load

- **Rule:** Fit friction from a loaded pendulum test with at least two loads. Never copy it from another gear.
- **Why it works:** Gear teeth rub harder when they carry more torque. The usual model has a fixed part and a speed part only, so it misses this.
- **Learned from failure:**
  - Across four servo types, richer friction models cut the error by 1.5 to 2.9 times against the usual one. The method is a weight on a pendulum and about 100 recordings of 6 s. (Measured; [Duclusaud 2024](https://arxiv.org/abs/2410.08650), sections V and VI) *[text for the factors, page tool for the method]*
  - A six-legged robot fell when walking forward until static friction was varied in training. Its friction was 0.98% of peak torque, against 0.13% for a common research quadruped. No trial counts are given. ([Static friction study](https://arxiv.org/abs/2503.01255), table III and section VI-B) *[page tool]*
  - A small geared biped failed to balance when its load-dependent gear loss was left out of the model. ([Masuda 2022](https://arxiv.org/abs/2204.03897), section VI-B) *[text]*
- **Our own evidence agrees:** friction borrowed from another gear was worse on all 36 joint records in [REALITY](../../topics/REALITY.md).
- **When it fails:** The most detailed model is not always best. On the servo arm, one extra term fitted the bench better and the arm worse. The servo study also ignores temperature.
- **Strength:** strong for "measure your own". Medium for which formula to use.
- **Check in under an hour:** Raise and lower one known weight slowly. Half the difference in motor torque is friction at that load. Repeat with a second weight.
- **Affects:** `outside/PARTS.md`, where gear friction is an estimate from a different actuator.

### 5. Withhold a motion, then ask whether the simulator ranks designs correctly

- **Rule:** Fit on some recordings. Judge on others, with a different speed, load or gain. Then check that better in simulation is also better on the bench.
- **Why it works:** A model with enough knobs can match any one recording. We use simulation to *choose*, so the order matters more than the exact value.
- **Learned from failure:** A navigation contest compared nine controllers in simulation and on a real robot. The match between simulated and real success was only 0.18, where 1 is perfect. The simulated robot could slide along walls, and controllers had learned to cheat that way. With sliding off, the match was 0.844. (Measured; [Kadian 2020](https://arxiv.org/abs/1912.06321), section V) *[text]*
- **NASA asks for the same discipline.** Its standard requires a record of the range in which a model was validated. It also recommends recording what was *not* validated. ([NASA-STD-7009B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf), requirement M&S 18 and section 4.2.6 d) *[text]*
- **When it fails:** The 0.844 came after settings were searched for a better match, so it is flattering. Ranking also needs several designs, and we have one joint.
- **Strength:** strong as a principle. The numbers come from one wheeled robot.
- **Check:** Write the pass mark first. Then score one recording that nobody has fitted.
- **Affects:** the locked prediction in `topics/VIRTUALJOINT.md`, which already follows half of this rule.

### 6. Vary only what is uncertain and matters, over a range you can defend

- **Rule:** Change one input at a time across its real uncertainty. Randomise the few that move the answer. Fix or measure the rest.
- **Why it works:** Every needless variation makes the design more cautious, and hides which number to measure next.
- **Learned from failure:**
  - Randomising everything cut a walking robot's top speed from 1.1 to 0.9 m/s. It did not rescue two poor designs, one of them with position gains that were too stiff. (Measured; [Xie 2021](https://arxiv.org/abs/2011.02404), sections V and VI) *[text]*
  - The small geared biped of rule 4 succeeded in 0 of 3 transfers with plain randomising. It succeeded in 3 of 3 once its values were fitted again from its own failed runs. ([Masuda 2022](https://arxiv.org/abs/2204.03897), tables III and IV) *[text]*
- **When it fails:** If a value truly changes in use, such as delay, payload or floor grip, varying it helps. Peng's result under rule 2 shows that. For a safety limit, the worst case matters even when it is rare.
- **Strength:** strong that it cannot replace a missing effect. Medium that it costs performance, since the size depends on the robot.
- **Check in under an hour:** List each input, its range and where the range came from. Any range without a source is a guess, so label it.
- **Affects:** `heavy(unit)` in `outside/data.py`, which draws many values at once.

### 7. Limit torque by speed and by the shared battery, not by one fixed number

- **Rule:** Available torque falls as speed rises, and all joints pull on one supply. Model both before any fast move.
- **Why it works:** A turning motor makes its own opposing voltage. What is left of the battery voltage drives the current. A sagging battery leaves less.
- **Evidence:**
  - Minitaur sank to its feet although the simulation was fine. The model had assumed that torque keeps rising with current. ([Tan 2018](https://arxiv.org/abs/1804.10332), section V-A) *[text]*
  - A hopping leg trained with a fixed torque limit completed its flip in simulation. It failed once the real torque-speed limit was applied. That comparison was simulation only. ([One-leg hopper](https://arxiv.org/abs/2505.12222), section 5.2) *[page tool]*
  - A humanoid's jump drew enough current to shut the robot off. The paper's plot shows a 51 V supply dipping to 34.7 V; I could not confirm whether that trace is simulated or measured. With sag in the model and a penalty for it, none of 15 trials shut off. ([Humanoid traversal, 2026](https://arxiv.org/abs/2608.29769), section V-A and figure 5) *[page tool]*
- **When it fails:** For slow holding, heat sets the limit instead. The battery sag there is one team's result.
- **Strength:** strong for torque and speed. Medium for sag.
- **Check by hand:** Sag = total current × total resistance. With our estimated 30 mΩ, 100 A costs 3.0 V. Compare the lowest voltage with the drive's reset level.
- **Affects:** `topics/SUPPLY.md`, `topics/ROBOTPACK.md`.

### 8. Trust a contact model for the overall motion, not for bounce, twist or peak force

- **Rule:** Use a roughly right stiffness and enough damping. Spend the saved time on friction and on the shape of the foot or fingertip.
- **Why it works:** In a hard landing, momentum decides most of the motion. Bounce and edge hits depend on details that common simulators leave out.
- **Evidence:** One team compared three simulators with a thrown cube and a 22-jump record of a real biped. (Measured; [Acosta 2022](https://arxiv.org/abs/2110.00541), sections V to VII) *[text]*
  - Many stiffness and damping values fitted equally well. The authors conclude that long tuning is unnecessary.
  - The cube's position error was still 13 to 25% of its width.
  - Every simulator had cases it could not match, often edge or corner hits.
  - Best-fit cube friction was 0.10, 0.22 and 0.36 in the three simulators. The measured value was 0.18. **So a fitted friction value belongs to one simulator.**
  - Contact at single points cannot resist twisting, which hurt some landings.
- **When it fails:** Sliding and grasping are sensitive to friction. Peak load on gear teeth needs its own estimate. A hopping robot broke an ankle gear on its second landing trial ([One-leg hopper](https://arxiv.org/abs/2505.12222), section 5.3) *[page tool]*.
- **Strength:** medium to strong. One careful study, two very different objects.
- **Check in under an hour:** Double and halve the contact stiffness. If the decision changes, do not base it on the simulation.
- **Affects:** `topics/LANDCATCH.md`, `topics/FINGERS.md`.

### 9. Halve the time step; if the answer moves, it is not an answer yet

- **Rule:** Repeat one key run at half the step. The change should be far smaller than the margin you are judging.
- **Why it works:** A step that is too long adds or removes energy, most of all at contacts and with stiff springs.
- **Evidence:**
  - The impact study used 1480 steps a second, and shorter steps did not improve the match. After that point, model error dominates. ([Acosta 2022](https://arxiv.org/abs/2110.00541), section III-A) *[text]*
  - A comparison of contact methods found that some change with the step much more than others. In one common type, a sliding cube floats at a height proportional to the step. ([Le Lidec 2024](https://arxiv.org/abs/2304.06372), section IV-B) *[page tool]*
  - MuJoCo's guide wants the contact time setting to be at least twice the step. ([MuJoCo modelling guide](https://mujoco.readthedocs.io/en/stable/modeling.html), "Solver parameters") *[page tool]*
- **Hand sum for our joint:** Rotor and load swing against the gear spring at √(1614 × (1/0.18 + 1/0.128)) = 147 rad/s, or 23 Hz. One swing lasts 43 ms. Our 50 µs clock gives about 850 steps per swing, ample for the gear. This says nothing about faster electrical events.
- **When it fails:** Passing proves that the sums are solved well. It does not prove that the equations are right.
- **Strength:** strong. It is standard numerical practice, with measured support for the point of no return.
- **Check:** One extra run.
- **Affects:** `topics/VIRTUALJOINT.md`.

### 10. Do the hand sum first, and simulate only what it cannot settle

- **Rule:** Write the expected answer before the run. If the hand sum has a margin of 3 or more, stop there. Simulate when parts interact, when timing decides, or when real firmware is involved.
- **Why it works:** A hand sum shows which input matters. It also catches impossible inputs, which a simulator accepts without complaint.
- **Learned from failure, our own:** The virtual joint pairs 17.28 N·m of weight with 0.18 kg·m² of inertia. By hand, such a load needs at least (17.28 ÷ 9.81)² ÷ 0.18 = **17.2 kg, centred within 10 cm of the joint**. A single 4.4 kg weight at the hand gives 0.705 kg·m², four times more. Many simulated runs did not reveal this. Another page of this library found it with one sum ([guesses/mechanics](../guesses/mechanics.md)).
- **Outside view:** A paper by many simulation researchers says there is no agreement on when a complex model is needed. It also warns that too simple a model can mislead. ([Choi 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7817170/), issue 8) *[page tool]*
- **When it fails:** Hand sums miss interactions. [Audit-drives](audit-drives.md), sum E, records one that checked the wrong pin.
- **Strength:** medium. The practice is widely taught. **The factor of 3 is our own judgement, with no source.**
- **Check:** Ten minutes on paper, before the run.
- **Affects:** `outside/data.py` (load inertia), `topics/VIRTUALJOINT.md`.

## Rules I rejected, and why

| Rejected rule | Why |
|---|---|
| "Randomise everything and it will transfer" | Contradicted on hardware by Tan, Xie and Masuda. See rules 1 and 6. |
| "Randomising is never needed" | Xie's robot had under 4 ms of delay and soft gains. Peng's arm needed it. |
| "Always train a neural network on the actuator" | It rescued ANYmal, whose spring joints are hard to model. PACE later reached the same walking speed there with a few physical values and about 20 s of motion, without torque sensors. In the six-legged study a network did worse, perhaps because of narrow training data. |
| "Simulator X is the most accurate" | The ranking changes with the task. In the impact study MuJoCo was worst on the cube and better than Drake on the biped. |
| "Use a 1 ms (or 2 ms) step" | No single value fits all models. Rule 9 replaces it. |
| "Measure link masses precisely first" | Low return in these studies. Fixing mass hurt Peng's arm least of four factors. ANYmal's makers expected up to 20% error in their inertia values and covered it with variation. Payload is a different matter. |
| "Always model gear play" | Plausible but thinly supported. One small-biped project adds ±1° at each joint ([microduck_rl](https://github.com/pollen-robotics/microduck_rl), README). A [salamander robot study](https://arxiv.org/abs/2603.16683) allows 4° in its body joints and reports a better match, without error numbers. I found no hardware test with and without play on a geared arm or leg. For position accuracy, measure play first. |
| "A maker's circuit model predicts switching loss" | Good warning, wrong chapter. Wolfspeed's own ideal simulation gave about 45% less loss than the datasheet until stray inductance was added ([article](https://www.wolfspeed.com/knowledge-center/article/modeling-common-topologies-with-wolfspeed-silicon-carbide-mosfets/)). Those are high-voltage silicon carbide parts. Pass it to the boards chapter. |

## Gaps

- **No published comparison found for our case:** a moteus-class drive, a planetary gear and a spring brake, simulated and then measured through an emergency stop. I ran about a dozen general searches on simulation against hardware, not one aimed at brakes. So this is a weak "not found".
- **Heat is thinly covered.** The servo friction study leaves temperature out, and one search found no thermal model tested on a walking robot.
- **One classic comparison could not be opened:** Erez, Tassa and Todorov 2015, on five simulators. Nothing here relies on it.

## Experiment card

- **Question:** Does the virtual joint's stopping distance survive a possible load inertia and a halved time step?
- **Why it matters:** Rules 9 and 10 both point at the same locked prediction.
- **Method:** Repeat the frozen-program stop for the nominal machine. Use 0.18 and 0.705 kg·m², each at 50 µs and 25 µs.
- **Expected by hand:** Total inertia rises from 0.308 to 0.833 kg·m², 2.7 times. With the same brake, the braking part of the stop grows by about that factor. The fall before the brake grips gets slightly shorter, because a heavier-to-turn load speeds up more slowly. At 2.4 m/s of hand speed, one 50 µs step is 0.12 mm, so halving it should move the answer by well under 1 mm.
- **Would change our minds:** A step effect above 1 mm, or a stopping distance that barely depends on inertia.
- **Load:** light, four short runs.
- **Priority:** high for the inertia, medium for the step.
