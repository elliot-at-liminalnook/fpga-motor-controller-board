# Simulation rules, challenged

*2026-12-23. Reading and hand sums only. Nothing was run or measured for this page. Project numbers are simulation or estimates.*

**Conclusion.** No rule from either collector is rejected outright. Two can stay as they are. The rest need a condition, a merge or new wording, because the evidence comes from walking robots and learned controllers, while our main question is how far a braked arm moves.

**The biggest correction is about order.** Both pages put motor, friction and rotor models first. For our emergency stop, the arm's inertia and the brake's torque move the answer far more than friction or rotor inertia do. So the first rule should be: *find which input moves this decision, then measure that one.*

**Both collectors missed five rules** worth having. The best is a one-line check that a load can physically exist. Our own example load fails to describe an ordinary arm.

## How independent is the evidence?

The two pages agree on almost everything, but that is not two confirmations. They share eight sources: Hwangbo, Tan, Xie, PACE, Duclusaud, Acosta, the MuJoCo manual and the NASA standard.

- **Hwangbo and PACE** both used the ANYmal robot. Count them as one robot family for "fit the actuator". PACE's second robot, Tytan, does add something.
- **The fast quadruped (2312.17507) and the one-leg hopper (2505.12222)** share a senior author. Count them as one team for "limit torque by speed".
- **Tan and Xie** are separate, and they partly disagree. See rule 6.
- **Masuda** supports two of B's rules with one robot and three tries per case.

Terms: an **actuator** is the drive, motor and gear together. **Randomising** gives each simulated machine slightly different values. **Rotor inertia** is how hard the motor's spinning part is to speed up.

## Verdicts

| # | Rule (A / B number) | Verdict | Strength after checking |
|---|---|---|---|
| 1 | Fit the actuator to a real one first (A1, B1) | Keep with condition | Strong for legs, medium for our stop |
| 2 | Judge on data held back from the fit (A2, B5) | Keep | Strong |
| 3 | Measure the full delay and model it (A3, B2) | Keep with condition | Strong |
| 4 | Hand sum first (A4, B10) | Keep; drop "margin of 3" and A's 5 mm example | Medium |
| 5 | Limit torque by speed and bus voltage (A5, B7) | Keep with condition | Strong for fast motion only |
| 6 | Randomise only what is uncertain (A9, B6) | Keep with condition | Medium |
| 7 | Vary inputs together (A10) against one at a time (B6) | Merge: screen singly, then combine | Strong |
| 8 | Add rotor inertia × ratio² (A6, B3) | Keep | Strong as physics |
| 9 | Measure friction on your own gear (B4) | Keep with condition | Strong |
| 10 | Halve the time step (A7, B9) | Keep, reword | Strong |
| 11 | Trust contact for motion, not peak force (A8, B8) | Keep with condition | Medium |

### 1. Fit the actuator model to a real actuator first: keep with condition

- **Does the source say it?** Yes. Hwangbo's text gives 3.55 against 0.740 N·m on validation data, and 5.74 against 0.966 N·m on walking data. Both alternative models fell on the first step. ([1901.08652](https://arxiv.org/abs/1901.08652), "Modeling the actuation")
- **Correction to A.** The "under 4 minutes" came from 12 actuators recorded in parallel. That is up to 48 actuator-minutes, not 4. A's "10 minutes from one joint" comes from a different study, of servos.
- **Counter-example.** Xie's robot walked without randomising, with soft gains and under 4 ms of delay. ([2011.02404](https://arxiv.org/abs/2011.02404))
- **Closer evidence, missed by both.** A Unitree Z1 Pro *arm* with strain-wave gears needed a learned torque correction. The authors say motor current was not a reliable measure of torque there. ([2502.10894](https://arxiv.org/html/2502.10894), read by page tool; its errors are only in charts)
- **At our size.** For the frozen-program stop, the drive is off. Brake and load decide it, not the motor model.
- **Condition.** Apply it to *powered* motion. For a stop, measure the brake and the load first.

### 2. Judge the model on motion it was not fitted to: keep

- **Does the source say it?** Yes. Duclusaud split 75/25, and the fifth model fitted the bench better but not the two-joint arm. Hwangbo held back about 10%.
- **Kadian checks out.** The match between simulated and real success rose from 0.18 to 0.844. ([1912.06321](https://arxiv.org/abs/1912.06321)) By path length, a second score, it was already 0.603 before tuning. B quotes only the more dramatic score.
- **Where it fails.** That study compared nine controllers. With one joint and one design there is nothing to rank.
- **Merge A2 with B5.** Best wording: "Hold out whole runs with a different load, speed or gain. Write the pass mark first."

### 3. Measure command-to-motion delay: keep with condition

- **Does the source say it?** Yes. Tan reports 3 ms and typically 15 to 19 ms, and says the controllers did not work without the latency model. ([1804.10332](https://arxiv.org/abs/1804.10332), section V)
- **Correction to B.** Peng's 29% came from *fixing the time between actions*, which the paper calls a simple model of latency. It does not test a missing delay. It tests missing *variation*. ([1710.06537](https://arxiv.org/abs/1710.06537), Table III)
- **Counter-example.** PACE found the delay of a single drive negligible, in microseconds. Its 7.5 ms belongs to the whole robot. ([2509.06342](https://arxiv.org/html/2509.06342v1), sections 3.2.1 and 4)
- **At our size.** Three delays matter, and they differ by about a thousand times: the drive's own loop, the bus with the robot computer, and the brake's 24 to 32 ms. One number cannot stand for all.
- **Condition.** Measure each loop separately, and record the spread. At 0.4 m and 6 rad/s, each millisecond costs 0.4 × 6 × 0.001 = 2.4 mm of hand travel.

### 4. Hand sum first: keep, without the factor of 3

- **Does the source say it?** Partly. The trade article asks for an estimate that does not use the same method. It gives no general tolerance. ([Machine Design](https://www.machinedesign.com/archive/article/21813426/estimating-fea-results)) Choi and others say there is no consensus on when a complex model is needed. ([PMC7817170](https://pmc.ncbi.nlm.nih.gov/articles/PMC7817170/), issue 8)
- **"Margin of 3 or more" has no source.** B says so honestly. Do not print it as a rule.
- **A's worked example misleads.** It lets the arm fall from rest for 32 ms and gets 5 mm. It then concludes that gear play matters as much as brake timing.
  - Our stop starts from motion. From 4.7 rad/s, [rank.md](../guesses/rank.md) gets 98 mm by hand, and the simulation gives 102.9 mm.
  - The slowest against the fastest brake grip changes that by 21 mm. Play of 30 mrad is worth at most 0.030 × 400 = 12 mm.
  - So brake timing matters more than play for this stop. Play matters more for positioning.
- **Best wording.** "Write the expected answer, and its largest uncertain input, before the run."

### 5. Limit torque by speed and bus voltage: keep with condition

- **Does the source say it?** Yes. Table II gives 6.5 m/s with the limit and 4.5 m/s without. Both reached 6.5 m/s in simulation. ([2312.17507](https://arxiv.org/abs/2312.17507))
- **B's open question is answered.** The 34.7 V minimum is a hardware measurement, according to the caption of figure 5 in the humanoid paper. The 51 V is the nominal supply, not a recorded start of that dip. ([2608.29769](https://arxiv.org/html/2608.29769), read by page tool)
- **A trap in A's formula.** (R/Kt) × torque + speed/Kv works if all values describe an equivalent direct-current motor. Our 24 mΩ is entered as a phase value. By our own derivation, if Kv is per volt between two leads, the first term then needs a factor of √3. The source does not discuss this.
- **At our size, by hand:**
  - Top speed in the stop study is about 6 rad/s at the joint. That is 90 rad/s or 859 rpm at the motor, so 8.6 V at 100 rpm/V.
  - Resistance at 60 A costs √3 × 0.0271 × 60 = 2.8 V. Together: 11.4 V of 37.8 V. **The limit is far away.**
  - The drive's speed limit is set at 18 rad/s. That needs 25.8 + 2.8 = 28.6 V. A tired pack under load is estimated at 22 to 28 V ([electrical.md](../guesses/electrical.md)). **There the limit is real.**
- **Condition.** Needed above about 12 rad/s at the joint, or on a sagging pack. Below that, current and heat come first.
- **B's sag sum uses 30 mΩ.** Our own later page suggests a pack of 95 to 120 mΩ is possible. At 100 A that is 9.5 to 12 V, not 3.0 V.

### 6. Randomise only what is uncertain: keep with condition

- **Does the source say it?** Yes for Xie: 1.1 m/s fell to 0.9 m/s, in simulation and on the robot.
- **Counter-example from a source both cite.** Tan found that randomising *narrowed* the gap whichever sensor inputs were used. Its best group trotted in all nine real runs. Neither page says this. Tan's own conclusion is to use it only when necessary, because it costs performance.
- **At our size.** Speed lost by a cautious learned walker does not transfer to us. We do not train a controller. We draw random machines to see how a fixed design spreads, which is a different use of the same tool.
- **Condition.** For a safety limit, keep the wide range and report the worst case. Narrow a range only with a measurement.

### 7. One at a time, or together? The two pages contradict each other

- A says vary inputs together. B says change one at a time. The guide must not print both.
- **The source supports A.** Saltelli shows that with ten inputs, single sweeps leave over 99.75% of the space unexplored. It allows single sweeps if the model is proven linear. ([1711.11359](https://arxiv.org/abs/1711.11359), Figure 4 and text)
- **Its limit.** That is geometry. It does not say the unexplored corners behave differently.
- **B's method still has a use:** it is quick, and it shows which number to measure next.
- **Merged rule.** "Change each input alone to rank them. Then run the top three at their bad ends together."

### 8. Rotor inertia × ratio²: keep

- **Does the source say it?** Yes. MuJoCo's reference gives a default of 0 for this term, and says it also improves stability. ([XML reference](https://mujoco.readthedocs.io/en/stable/XMLreference.html), joint armature) *Modern Robotics* 8.9 gives the same law and warns that the result may not be small. ([page](https://modernrobotics.northwestern.edu/nu-gm-book-resource/8-9-actuation-gearing-and-friction))
- **A and B give different shares, and both depend on the load.** The rotor adds an estimated 5.69e-4 × 225 = 0.128 kg·m².
  - Beside our modelled load of 0.18, it is 42% of the total.
  - Beside a 4.4 kg weight at the hand, 0.705, it is 0.128 / 0.833 = 15%.
- **Where it barely matters.** Changing the rotor from 4.4e-4 to 7.6e-4 kg·m² moves our 98 mm stop by only −2 to +4 mm. ([rank.md](../guesses/rank.md))
- **Where it matters.** Fast powered moves, controller gains, and any torque worked out from current while speeding up.

### 9. Measure friction on your own gear: keep with condition

- **Does the source say it?** Yes. The improvement was 1.51 to 2.93 times on four servos. Those had spur or strain-wave gears. **No planetary gear was tested.** ([2410.08650](https://arxiv.org/html/2410.08650))
- **Masuda is thin.** Without the gear-loss model, balance succeeded 0 of 3 times. With the loss model but only the first fit, it was also 0 of 3. So the loss model was needed but not enough. ([2204.03897](https://arxiv.org/abs/2204.03897), Table III)
- **Flaw in B's bench check.** Half the difference between raising and lowering is friction only if friction is equal both ways. Masuda and Duclusaud both model losses that depend on direction. Treat the result as an average.
- **Second flaw.** Torque read from motor current also carries the error of the torque constant. Lift a known weight to calibrate it first.
- **At our size.** Friction 2.4 times higher, or half, moves the stop by −9 to +4 mm. It matters much more for holding current and gentle force.

### 10. Halve the time step: keep, reword

- **Does the source say it?** Yes. NASA's tutorial applies the method to time as well as space. It recommends three levels, and safety factors of 3 (two levels) and 1.25 (three). ([page](https://www.grc.nasa.gov/WWW/wind/valid/tutorial/spatconv.html))
- **A trap neither page mentions.** In a simulation with a digital controller, do not halve the controller's period with the physics step. That changes the machine, not the accuracy. Our 50 µs exchange step is also one 20 kHz control step of the drive.
- **Already done here.** Both pages ask for this run as a card. The [joint's SPEC](../../../../independent/commercial/joint/SPEC.md) already lists it: 103.01, 102.86 and 102.86 mm at 100, 50 and 25 µs. **Drop the step half of both cards.** It covers one fault on one machine.
- **Counter-example.** Acosta saw no gain below 1/1480 s. Passing says nothing about whether the brake or load values are right.

### 11. Trust contact models for motion, not for peak force: keep with condition

- **Does the source say it?** For motion, yes. Position errors were 13.5, 14.9 and 25.1% of the cube's width. ([2110.00541](https://arxiv.org/abs/2110.00541), Table V)
- **The spread is large.** It was ±8 to ±11 points, so the first two simulators cannot be told apart.
- **"Not for peak force" is an inference.** Acosta never measured force. The paper only notes that one simulator gave longer contacts and lower peaks. A admits this. B's title does not.
- **Best support at our size, used only in passing by B.** A 12.45 kg hopper broke the sun gear of a planetary ankle on its second landing. With a penalty on gear load, it survived eight trials. Its estimated peak fell only from about 21 to 17 N·m at the motor side. ([2505.12222](https://arxiv.org/html/2505.12222), read by page tool)
- **Condition.** For a falling arm or end stop, size the part from an energy sum, then test it.

## Strong rules both missed

### M1. Check that every load can exist: inertia ≥ (weight torque ÷ 9.81)² ÷ mass

- **Why it works.** No body can have less inertia about a joint than the same mass packed at its centre. A simulator does not object to an impossible pair.
- **Source.** Wensing, Kim and Slotine turn physical consistency of mass, centre and inertia into constraints for fitting. ([1701.04395](https://arxiv.org/abs/1701.04395), abstract read) The one-joint form here is textbook mechanics.
- **It catches our own model.** 17.28 N·m ÷ 9.81 = 1.76 kg·m. With 0.18 kg·m², the mass must be at least 1.76² ÷ 0.18 = 17.2 kg, centred within 0.10 m of the joint. The hand is 0.4 m out.
- **It changes a result.** With a 4.4 kg load at the hand, the 98 mm stop becomes about 145 mm by hand ([rank.md](../guesses/rank.md)).
- **B had this** as an example inside rule 10. It deserves its own rule.
- **When it fails.** It finds impossible loads, not merely wrong ones.
- **Strength.** Strong. **Check:** two minutes on paper.

### M2. Keep energy accounts, and let the run fail if they do not close

- **Why it works.** Energy in must equal energy stored plus energy lost. A sign error or a forgotten part breaks the sum even when the plot looks right.
- **Evidence.** MuJoCo's manual shows a pendulum that should conserve energy, yet diverges under two integrators and loses energy under a third. A fourth, RK4, conserves it well. ([computation chapter](https://mujoco.readthedocs.io/en/stable/computation/index.html), read by page tool)
- **Our own evidence.** An open account of up to 1.4 J exposed a wrongly modelled cut supply wire. Nobody noticed until every row stored the number. (SPEC, "Energy")
- **When it fails.** It checks arithmetic. A wrong friction value still balances.
- **Strength.** Strong as physics, medium as documented practice in robotics.

### M3. State a stopping distance at full speed, full load, full reach and moving down

- **Why it works.** Those are the conditions under which robot makers publish. Without them a number cannot be compared with anything.
- **Evidence.** Epson and Doosan both cite ISO 10218-1:2011 for their stop tests, Epson naming Annex B. ([Epson](https://download.epson.biz/robots/us/data/html/VT-B/en/040/040-020/040-020-010.html), [Doosan](https://manual.doosanrobotics.com/en/user-manual/3.5.0/2-a-series/measurement-methods-and-conditions)) That is one standard, so count it once.
- **A yardstick.** The Elite EC66, a 6 kg arm, publishes 0.60 rad and 500 ms for its shoulder, moving down with power cut. Its elbow takes 0.21 rad and 350 ms. ([manual page](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=63), maker's figures; the speed is given as 180, unit missing)
- **At our size.** Our hand sum is 0.245 rad from 4.7 rad/s. That is the same order of magnitude, not a validation: load, reach and brake differ.
- **When it fails.** Legs and falling robots have other worst cases.
- **Strength.** Strong for the conditions, medium for the yardstick.

### M4. For a safety distance, simulate the weakest brake, not the typical one

- **Why it works.** Tolerance, wear and heat change brake torque. Distance after the grip grows in inverse proportion to net braking torque.
- **Evidence.** A robot maker's patent proposes a minimum braking profile per axis, so that the real stop is shorter than the simulated one. ([US 8583285](https://patents.google.com/patent/US8583285B2/en)) It gives no size for the effect.
- **By hand.** A brake 30% weaker turns our 98 mm into 129 mm (rank.md).
- **When it fails.** For gear strength the *strongest* brake is the worst case. Run both ends.
- **Strength.** Medium: one source, clear physics.

### M5. Average the bridge when the question is slower than half the switching frequency

- **Why it works.** The motor's inductance smooths the switching. Slower events see only the average voltage.
- **Evidence.** A 2024 paper states that the usual averaged model is effective only well below half the switching frequency. ([2406.18935](https://arxiv.org/abs/2406.18935), introduction)
- **At our size.** Half of 20 kHz is 10 kHz. Our current loop is set at 600 Hz, about 17 times lower. Joint motion is far slower still.
- **When it fails.** Voltage spikes, dead time, current-sampling faults and switching loss need the edges. Even a switching model can mislead: Wolfspeed's ideal version gave about 45% less loss than the datasheet, until stray inductance was added. ([article](https://www.wolfspeed.com/knowledge-center/article/modeling-common-topologies-with-wolfspeed-silicon-carbide-mosfets/), high-voltage parts)
- **Strength.** Strong for control loops. This fills the gap A left under "never simulate transistor switching".

## Suggested final list for the guide

1. Find which input moves the decision, by hand, before measuring or simulating anything (from 4, 7).
2. Check that the load can exist (M1).
3. Fit powered motion to a real actuator, including its own friction, rotor inertia and delay (1, 3, 8, 9).
4. Judge on whole runs the fit never saw, with the pass mark written first (2).
5. Rank inputs singly, then combine the worst three; use the weakest and strongest brake (6, 7, M4).
6. Close the energy accounts and halve the physics step, not the control period (10, M2).
7. State stops at full speed, load and reach, moving down (M3).
8. Do not take peak force from a general contact model (11).
9. Check the voltage limit above 12 rad/s or on a low pack; average the bridge for slow questions (5, M5).

## Experiment card

- **Question:** Does the frozen-program stop grow from about 98 to about 145 mm with a 4.4 kg load at the hand?
- **Why it matters:** The locked prediction rests on a load that no ordinary arm has.
- **Method:** The existing nominal machine, with load inertia 0.18 and then 0.705 kg·m². Keep the 50 µs step.
- **Expected by hand:** 98 and 145 mm, a ratio of about 1.5. B's card expects the braking part alone to grow "about" 2.7 times. By hand it is 0.224 / 0.097 = 2.3 times, because the heavier arm gains less speed before the brake grips.
- **Would change our minds:** Less than 120 mm, which would mean the hand sum misses something.
- **Load:** light, two runs. **Priority:** high.

## What this page does not cover

- **No published comparison was found** between a simulated and a measured spring-brake stop on a geared joint. I ran two searches aimed at it. The nearest is a 2023 thesis that predicts measured industrial-robot stops with neural networks. Its errors grew notably outside the tested speeds and positions. ([Virginia Tech](https://vtechworks.lib.vt.edu/items/6f1f4534-f584-4373-a631-fdac70cc9307/full), summary page read)
- **How sources were read.** I searched the paper's own text for Hwangbo, Tan, Xie, Peng, Kadian, Acosta, Masuda, the fast quadruped, Saltelli, NASA-STD-7009B and the averaging paper. Other sources were read by a page tool, which is weaker.
- **Checked, with no change to a verdict:** the salamander study (4° of play, no error numbers), the static-friction study (no trial counts), DeepWalk (no inertia values), the contact-method comparison, and microduck_rl (±1° of play).
- **Could not be read:** a 2016 study on why off-the-shelf simulators mislead about feedback control. Only its catalogue entry opened, so nothing here uses it.
- Heat, battery ageing and grasping were not challenged.
