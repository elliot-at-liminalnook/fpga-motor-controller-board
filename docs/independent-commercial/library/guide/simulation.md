# Simulation: eight rules

**Settle what you can on paper, check that the machine can exist, then measure the few inputs that move your decision.** Our biggest miss was a two-minute sum: the main load does not describe a real arm.

*2026-12-23. Project numbers are simulation or estimates; nothing is built or measured. From [A](simulation-A.md), [B](simulation-B.md), [challenge](simulation-CHALLENGE.md). † = read through a page tool.*

**Inertia** is resistance to starting or stopping a turn. An **actuator** is drive, motor and gear together.

## 1. Before a run, write the expected answer, its shakiest input and the decision it could change

- **Why:** it catches wrong units and shows what to measure.
- **Fails:** when effects interact, or real firmware decides.
- **Strength:** medium; benefit unmeasured.
- **Source:** [Machine Design](https://www.machinedesign.com/archive/article/21813426/estimating-fea-results)†, whole article.
- **Check:** ten minutes on paper.
- **OUR STATUS: missed.** An audit found 54 of 116 results already known ([SIMULATIONS](SIMULATIONS.md)).
- **Fix:** put that page's three questions atop each new study. $0, ten minutes each.

## 2. Check that each load can exist: inertia ≥ (level weight torque ÷ 9.81)² ÷ mass

- **Why:** no body has less inertia than its mass packed at its centre.
- **Fails:** finds impossible loads, not merely wrong ones.
- **Strength:** strong; mechanics.
- **Source:** [Wensing 2017](https://arxiv.org/abs/1701.04395), sections III–IV, on physically consistent mass values. The one-joint form is our sum.
- **Check:** two minutes.
- **OUR STATUS: missed.** [data.py](../../../../independent/commercial/joint/outside/data.py) pairs 17.28 N·m with 0.18 kg·m². That needs (17.28 ÷ 9.81)² ÷ 0.18 = 17.2 kg, centred within 0.10 m. A 4.4 kg load at 0.4 m has 0.705 kg·m². By hand, the frozen-program stop grows from 98 to about 145 mm ([rank](../guesses/rank.md)).
- **Fix:** refuse impossible pairs, then lock a second prediction with a real arm, as [specified](../specs/virtual-joint-two.md) (T13). $0; one heavy run.

## 3. Fit powered motion to your own actuator: friction, rotor inertia × ratio², and each delay

- **Why:** real motors lag and rub; ideal ones do not.
- **Evidence, measured:** on a walking robot, the ideal model missed torque by 3.55 N·m, a fitted one by 0.74. Controllers trained on the ideal model fell at once. Another robot's delay was 3 ms in its motor loop, typically 15–19 ms through its computer.
- **Fails:** outside the recorded speeds and loads. With the drive off, brake and load matter more.
- **Strength:** strong for legs, medium for our arm.
- **Source:** [Hwangbo 2019](https://arxiv.org/abs/1901.08652), actuator modelling; [Tan 2018](https://arxiv.org/abs/1804.10332), section V.
- **Check:** needs hardware. Raise and lower a known weight slowly: half the torque difference is average friction.
- **OUR STATUS: cannot tell until a joint exists.** Friction and rotor inertia are estimates ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md)); tests are planned ([BENCHDAY](../../topics/BENCHDAY.md)). Borrowed friction did as well as fitted on 0 of 36 published records ([REALITY](../../topics/REALITY.md)).

## 4. Judge a model on whole runs it never saw, with the pass mark written first

- **Why:** enough free numbers can match any one recording.
- **Evidence, measured:** with 25% of logs held back, a richer friction model won on single servos but not on a two-joint arm.
- **Fails:** when held-back pieces come from the same run.
- **Strength:** strong; the 25% is only a convention.
- **Source:** [Duclusaud 2024](https://arxiv.org/abs/2410.08650), sections V–VI.
- **Check:** ask which data was hidden.
- **OUR STATUS: followed, with a flaw.** REALITY wrote marks first, hid half of each main walk and tried another day's fit. The joint prediction is locked ([VIRTUALJOINT](../../topics/VIRTUALJOINT.md)). But its rule, "two of ten readings outside: wrong", rejects a correct model 26% of the time if readings are independent ([count](../reality/SECOND.md)).
- **Fix:** set the next mark from simulated healthy machines (T24). $0, one run.

## 5. Change inputs singly to rank them, then combine the worst three; try the weakest and strongest brake

- **Why:** single changes never combine two bad values. Weak brakes lengthen stops; strong ones load the gear.
- **Evidence, geometry only:** with ten inputs, single changes leave over 99.75% of the input space unexplored.
- **Fails:** unnecessary for proven linear models.
- **Strength:** strong for combining, medium for the brake.
- **Source:** [Saltelli](https://arxiv.org/abs/1711.11359), Figure 4; [US 8583285](https://patents.google.com/patent/US8583285B2/en)†, minimum braking profile.
- **Check:** one run with three bad values.
- **OUR STATUS: partly missed.** data.py varies inputs together, but its brake never falls below 3.6 N·m. The maker's hot reduction allows 4 × 0.7 = 2.8 (PARTS). By hand, that alone turns 98 mm into 129 (rank).
- **Fix:** two corner machines: weakest, slowest brake with a real arm; strongest, fastest brake. $0, light runs.

## 6. Make the energy add up, and repeat a key run at half the physics step

- **Why:** an energy gap exposes sign errors and forgotten parts; halving exposes a coarse step.
- **Evidence:** MuJoCo's manual shows a pendulum that diverges or loses energy with some solvers.
- **Fails:** checks arithmetic, not friction or brake values. Halving the controller's period too changes the machine.
- **Strength:** strong.
- **Source:** [MuJoCo](https://mujoco.readthedocs.io/en/stable/computation/index.html)†, numerical integration.
- **Check:** one extra run.
- **OUR STATUS: followed for the joint.** One fault on one machine gave 103.01, 102.86 and 102.86 mm at 100, 50 and 25 µs. Four energy accounts are tested; one exposed a wrongly modelled cut wire ([SPEC](../../../../independent/commercial/joint/SPEC.md)).

## 7. Quote a stopping distance with speed, load, reach and direction

- **Why:** without them, numbers cannot be compared.
- **Evidence, maker's figures:** an arm fully extended, full 6 kg load, full speed, moving down: 0.60 rad and 500 ms at the shoulder.
- **Fails:** legs have other worst cases.
- **Strength:** strong for the conditions, medium as a yardstick.
- **Source:** [Elite EC66 manual, p. 63](https://www.manualslib.com/manual/1835562/Elite-Ec66.html?page=63)†; [Epson](https://download.epson.biz/robots/us/data/html/VT-B/en/040/040-020/040-020-010.html)†, citing ISO 10218-1:2011 Annex B.
- **Check:** read one table.
- **OUR STATUS: partly followed.** VIRTUALJOINT struck faults at about 6 rad/s downwards, but its load fails rule 2.
- **Fix:** print "0.18 kg·m², hand at 0.4 m, not clear space" under each distance table. $0, under an hour.

## 8. Use a general contact model for where things end up, not for peak force

- **Why:** it replaces real material with a convenient rule.
- **Evidence:** three simulators missed a thrown cube's position by 13.5–25.1% of its width. One gave lower peak forces.
- **Fails:** a model fitted to a tested stop can predict force.
- **Strength:** medium; real force was not measured.
- **Source:** [Acosta 2022](https://arxiv.org/abs/2110.00541), Table V and cube results.
- **Check:** double and halve contact stiffness; distrust a force that moves.
- **OUR STATUS: followed on paper.** [LANDCATCH](../../topics/LANDCATCH.md) compares energy, at most 14.2 J against the block's rated 34.5 J, and calls its forces rough. No drop test exists.

## Rejected or left out

- **"Skip the run if the margin is 3":** our judgement, no source.
- **"Randomise everything" or "never":** it cannot add missing physics, but some robots needed it.
- **"Always train a neural actuator model":** fitted physics later did as well.
- **"Simulator X is best" or "use a 1 ms step":** both depend on the task.
- **"Within 10% is validated":** no source.
- **"Always model gear play":** thin evidence.
- **"Limit torque by speed and voltage":** true, but matters here mainly above 12 rad/s.
- **"Average the bridge for slow questions":** sound; a control rule.
