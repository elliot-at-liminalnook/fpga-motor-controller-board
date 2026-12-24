# Simulation rules, collector A

*The checks and experiment cards on this page are ideas, not approved bench procedures. Do none with motor power until its procedure is approved.*

**Conclusion.** Published teams mostly lost accuracy in the actuator, not in the rigid-body arithmetic. The actuator here means the motor, drive, gear, delay and supply together. So do the hand sum first. Then measure one real actuator, put its delay, friction, inertia and voltage limit in the model, and test the model on motion it was never fitted to. Randomise only what is still uncertain after that.

Nothing in this project has been built or measured. Every project number below is a hand estimate from the project's own inputs.
Strength: **strong** = measured or agreed by several independent sources; **medium** = one good source, or good sources that only partly cover the claim; **folklore** = repeated without evidence.
All sources were opened for this page. "Text read" means the paper itself; "page summary" means an automatic summary of the web page, which is weaker.

## The rules, best first

### 1. Fit the actuator model to a real actuator before trusting any motion result

- **Rule.** Record about 10 minutes of motion from one real joint, then fit friction, inertia and delay to it.
- **Why it works.** An ideal actuator gives any torque instantly. Real ones do not.
- **Evidence.**
  - On a quadruped with springs in its joints, the ideal model's torque error was 3.55 N.m. A model learned from under 4 minutes of data had 0.74 N.m. On walking data the figures were 5.74 and 0.966 N.m. Measured. [S1]
  - The policy (the learned controller) trained on the ideal model could not take one step. A hand-tuned analytical model failed too, after more than a week of tuning. [S1]
  - A second team found its controllers failed on the robot without both an accurate actuator model and latency. [S2]
  - A third found that a robot trained on the design file alone failed forward walking, while two fitted models walked. [S3]
- **When it fails.** The fit covers only the speeds, loads and temperatures recorded. S1 needed foot motion from 1 to 25 Hz; a narrower range gave a model that oscillated.
- **Strength.** Strong: three teams, different robots. All three tested legged robots, not a braked arm joint.
- **Check in an hour.** Needs hardware. S4 used about 100 logs of 6 s per servo, which is 10 minutes of motion, on a weighted pendulum. The fit took under 5 minutes.
- **Affects.** topics/VIRTUALJOINT.md, independent/commercial/joint/outside/data.py.

### 2. Keep a quarter of the recordings out of the fit, and judge the model only on those

- **Rule.** Fit on 75% and score on the other 25%. Then score once more on a different kind of motion.
- **Why it works.** A model with enough free numbers can match its own data and still predict badly.
- **Evidence.**
  - S4 used this 75/25 split. Its fifth friction model beat the fourth on single servos, but not on a two-joint arm. The authors blame probable overfitting.
  - S1 kept about 10% for validation. Its error still rose 31% on real walking data (0.740 to 0.966 N.m).
  - S3 fitted at one set of controller gains and checked at higher gains. (Page summary.)
- **When it fails.** Pieces cut from one recording are not independent. Hold out whole runs, with a different load or gain.
- **Strength.** Strong for the practice. The 75/25 figure is a convention, not an optimum.
- **Check in an hour.** Open any "validated" claim and ask which data the model had not seen. If there is none, call it "fitted".
- **Affects.** topics/VIRTUALJOINT.md, STATUS.md.

### 3. Measure the command-to-motion delay and put it in the model

- **Rule.** Send a one-step pulse, time the first motion, and simulate that delay. Expect milliseconds, not microseconds, once a computer or bus is in the loop.
- **Why it works.** Delay uses up phase margin (the spare timing before a feedback loop oscillates). A model without it accepts gains that shake on hardware.
- **Evidence.**
  - S2 measured 3 ms for the loop on the microcontroller and typically 15 to 19 ms through the main computer.
  - S3 fitted 7.5 ms on two different robots. (Page summary.)
  - In S5, controllers trained without varied delay failed above 17 ms. Training with 0 to 20 ms raised that to 32 ms, in simulation and on the robot.
- **When it fails.** One fixed number hides jitter (variation in the delay) and lost messages. Backlash can also look like delay in a pulse test.
- **Strength.** Strong.
- **Check in an hour.** By hand: phase lost in degrees = 360 x frequency x delay. At 10 Hz and 7.5 ms, that is 360 x 10 x 0.0075 = 27 degrees.
- **Affects.** topics/VIRTUALJOINT.md, topics/ROBOTSTOP.md.

### 4. Do the hand sum first, and skip the simulation if it already settles the choice

- **Rule.** Write the expected answer before running. Simulate only if a plausible error in the hand sum would change the decision.
- **Why it works.** The estimate is independent, so it catches unit and sign errors that a plausible plot hides.
- **Evidence.** An engineering magazine reports this as analysts' standard advice, with an estimate that does not use the same method. [S6, page summary] It gives no general tolerance. NASA's modelling standard asks for the intended use and acceptance criteria to be recorded. [S7, 4.1.1.1 and 4.1.1.5]
- **Worked example.** How far does the arm fall during the brake's slowest 32 ms?
  - Treat the load as a point mass 0.4 m out, level, starting at rest, with no motor torque, friction or rotor inertia.
  - Acceleration = 9.81 / 0.4 = 24.5 rad/s2.
  - Angle = 0.5 x 24.5 x 0.032^2 = 0.0126 rad, or 0.72 degrees. At the hand: 0.0126 x 400 mm = 5 mm.
  - The project's assumed gear play is 2 to 30 mrad, so play alone may move the hand 0.8 to 12 mm.
  - Conclusion: measuring play matters as much as refining the brake timing. A joint already falling at 1 rad/s adds 0.032 rad, or 13 mm, so starting speed matters more than either.
- **When it fails.** Hand sums miss interactions: a loop near instability, repeated impacts, or a supply shared by many joints. Those are the cases worth simulating.
- **Strength.** Medium: wide agreement, but no measured benefit found.
- **Check in an hour.** The rule is itself the check.
- **Affects.** topics/VIRTUALJOINT.md, topics/ROBOTSTOP.md.

### 5. Limit torque by speed and by the real bus voltage

- **Rule.** At every step, enforce |(R/Kt) x torque + speed/Kv| <= bus voltage. R is winding resistance, Kt is torque per amp and Kv is speed per volt. Use motor-side torque and speed in matching units.
- **Why it works.** A spinning motor generates a voltage that opposes the supply. Little is left to push current at high speed.
- **Evidence.**
  - A 45 kg quadruped was trained with and without this limit. Both versions reached 6.5 m/s in simulation. On the treadmill they reached 6.5 and 4.5 m/s, and the version without the limit fell at 5 m/s. Measured, one robot. [S8, Table II and Fig. 9]
  - S2 also had to add torque saturation (less torque per amp at high current). Without it, the real robot sank or could not lift its feet.
- **When it fails.** This simple form ignores winding inductance, field weakening and battery sag. It matters little for a slow holding joint, where heat and current limits come first.
- **Strength.** Strong for fast motion; medium for slow arms.
- **Check in an hour.** Plot the simulated torque and speed points against the line. By hand, for the project motor (100 rpm/V, 15:1, 37.8 V): 3,780 rpm at the motor, or 252 rpm at the joint, is the ideal no-load ceiling. A lower battery voltage lowers it in proportion.
- **Affects.** topics/VIRTUALJOINT.md, data.py.

### 6. Add the rotor's inertia multiplied by the gear ratio squared

- **Rule.** Joint-side rotor inertia = N^2 x rotor inertia. At 15:1 the multiplier is 225. Simulators often call this term "armature".
- **Why it works.** The rotor turns N times faster than the joint, so it stores N^2 times the energy per unit of inertia.
- **Evidence.** S4 states the relation and fits the term when the maker gives no rotor value. MuJoCo has a separate joint setting for it, described as inertia not due to body mass. [S9, page summary] S3 also fits it for every joint.
- **When it fails.** A fitted value absorbs other mistakes. One S3 joint fitted at about four times the expected value; the authors blame, in part, a wrong link inertia in the design file and drive firmware compensation. (Page summary.) Do not count the rotor twice if its spin is already modelled.
- **Strength.** Strong for the physics; medium for the size of the effect on a given joint.
- **Check in an hour.** The project load is 17.3 / (9.81 x 0.4) = 4.41 kg as a point mass, so its inertia is 4.41 x 0.4^2 = 0.705 kg.m2. The rotor adds 10% if its own inertia is 0.0705 / 225 = 3.1e-4 kg.m2. The real rotor inertia is listed as unknown in PARTS.md: ask the maker or measure it.
- **Affects.** independent/commercial/joint/outside/PARTS.md, data.py.

### 7. Halve the time step; if the answer you care about moves, the step was too big

- **Rule.** Run at h, h/2 and h/4. Accept h when the decision number changes by less than your tolerance.
- **Why it works.** Error from finite steps shrinks as the step shrinks. Modelling error does not. Halving separates the two.
- **Evidence.**
  - NASA's fluid-simulation tutorial uses three levels with a ratio of 2, and says the same thinking applies to time steps. For error bars it uses a safety factor of 3 with two levels and 1.25 with three. [S10, page summary]
  - MuJoCo's manual says the workable step depends on the model. [S11, page summary]
  - S12 ran its impact tests at 1,480 Hz and found smaller steps no better at predicting reality. Past that point the model was the limit, not the step.
- **When it fails.** Contact, dry friction and switching are abrupt, so error may not fall smoothly. A chaotic tumble never converges point by point; compare peaks or averages. In MuJoCo, contact time constants should stay at least twice the step, so do not shrink one without checking the other. [S13]
- **Strength.** Strong.
- **Check in an hour.** Three runs of an existing model. This page ran none.
- **Affects.** every simulated number in topics/VIRTUALJOINT.md and topics/ROBOTSTOP.md.

### 8. Trust simulated impacts for overall motion, not for peak force or bounce

- **Rule.** Use the simulator to ask "where does it end up?" Use an energy sum and a drop test to ask "what is the peak force?"
- **Why it works.** General robot simulators replace real material deformation with a convenient contact rule.
- **Evidence.**
  - S12 compared three simulators with real cube tosses. After tuning, mean position error was still 13.5%, 14.9% and 25.1% of the cube's width. Bounce was generally not reproduced.
  - One simulator gave longer contacts with lower peak forces than the others.
  - For a biped landing from a jump, bulk motion was captured well, and a wide range of contact settings fitted about equally.
- **When it fails.** Sliding is an exception: the cube results were sensitive to friction. A detailed finite-element model of a known stop can predict force, but it is a different tool.
- **Strength.** Strong for the motion result. Medium for "do not trust peak force": S12 compared motion with reality, not force.
- **Check in an hour.** Change contact stiffness by 10 times. If the peak force changes a lot but the end position does not, the force came from your setting.
- **Affects.** topics/ROBOTSTOP.md; end stops, falls and brake impacts.

### 9. Randomise only what you could not measure, over the range you measured

- **Rule.** List each uncertain input with a source for its range. Vary those, and leave the rest fixed.
- **Why it works.** Wide variation buys caution, and caution costs performance. It cannot supply physics that is missing.
- **Evidence.**
  - S5 transferred a walking robot without randomisation. Its top speed was 1.1 m/s without and 0.9 m/s with it, an 18% loss.
  - S5 also shows randomisation failing to rescue a poor design, such as too stiff a position gain.
  - S2 set ranges from measurements plus small margins. Random pushes did not make up for its poor baseline model.
  - S3 fitted its actuators and then used no dynamics randomisation. (Page summary.)
- **When it fails.** If parts vary from unit to unit, or no hardware exists yet, wide ranges are honest. That is this project today. The result is then a sensitivity study, not a prediction.
- **Strength.** Strong that indiscriminate randomisation can hurt. The best width is not settled.
- **Check in an hour.** Mark each range "measured", "maker" or "guess". Measure first the guess that moves the result most.
- **Affects.** data.py, PARTS.md.

### 10. Vary uncertain inputs together, not one at a time

- **Rule.** With more than two or three uncertain inputs, sample all of them at once, and always run the worst corners.
- **Why it works.** One-at-a-time sweeps never see two bad values meeting, such as high gear play with long delay.
- **Evidence.** With ten inputs, one-at-a-time sweeps leave over 99.75% of the input space unexplored. This is geometry, not experiment. [S14, text read] NASA's standard asks for sensitivity studies to be recorded, and for a warning on results used outside the validated range. [S7, 4.3.5 and 4.3.1.5]
- **When it fails.** One at a time is fine if the model is proven linear, and it is easier to debug. Random sampling also says nothing about physics left out of the model.
- **Strength.** Medium to strong: the argument is mathematical, but the source is not about robots.
- **Check in an hour.** Take the two inputs that matter most alone, set both to their bad ends, and run once. If the result is worse than the two separate changes added together, they interact.
- **Affects.** topics/VIRTUALJOINT.md, topics/ROBOTSTOP.md.

## Worth merging into another rule

- **Use a load-dependent friction model for geared joints.** Gear friction grows with the torque carried. S4's best models cut error by 1.5 to 2.9 times on four servos against the usual constant-plus-speed friction. Its arms, with spur and strain-wave gears, improved by more than 2 times. No planetary gear was tested. Merge with rule 1.
- **Model gear play when position at the tip matters.** A salamander robot's simulated foot clearance was too high until 4 degrees of passive play was added at each of two body connections. [S15] That play was structural, and its size was chosen by comparison with the robot, so this is support, not proof. Merge with the mechanics chapter's rule on measuring play.

## Rejected rules

| Rule | Why rejected |
|---|---|
| "Always use a 1 ms step" | No source supports one number for all models. Use rule 7. |
| "Randomise everything by 20%" | S5 used 0.8 to 1.2 for mass, but other ranges for other inputs, and found needless variation harmful. |
| "Always train a neural actuator model" | It worked in S1. S3 later matched it for walking with fitted physics and about 20 s of encoder data. The comparison was not fully like for like. |
| "Tune contact stiffness carefully" | S12 says extensive contact identification was not needed for bulk motion. |
| "Pick the most accurate simulator" | S12's ranking covers one cube and one biped. A 2015 five-engine comparison could not be opened, so it is not used. |
| "Use 100 steps per switching period" | Seen only in a search summary of a patent. Maker pages on converter models returned errors. Unverified. |
| "Never simulate transistor switching in a robot model" | Plausible, because the time scales differ greatly. No opened source gave a usable limit. |
| "A simulation within 10% is validated" | No source gives a universal figure. NASA's standard sets no pass level; the project must choose one. |

## Experiment cards

**Card 1. Is the time step small enough?**
Question: do the project's stop angle and peak current change at half and quarter step? Why: every simulated claim rests on it. Method: three runs of the existing joint model. Expected by hand: with a first-order method, each halving roughly halves the remaining change. Would change our minds: a change above 5% at the present step (our choice of limit). Load: light to heavy, depending on the model. Priority: high.

**Card 2. Pendulum fit of one joint.**
Question: what are the real friction, rotor inertia and delay? Why: rules 1, 3 and 6. Method: a guarded bench pendulum with known weights; slow lift, slow lowering and rising-frequency motion; hold out whole runs. Expected by hand: gravity torque = mass x 9.81 x length x sin(angle from hanging). Would change our minds: held-out error no better than with the constant-plus-speed friction model. Load: hardware, only after the owner's own safety review. Priority: high once parts exist.

**Card 3. Do gear play and delay interact?**
Question: is the worst corner worse than the two separate effects added? Method: four runs, with play at 2 and 30 mrad and delay at low and high ends. Expected by hand: play alone gives up to 12 mm at the hand. Would change our minds: sustained oscillation in the corner run only. Load: light to heavy. Priority: medium.

## Sources

- **S1** Hwangbo and others, 2019, "Learning agile and dynamic motor skills for legged robots", results and actuator-network sections, Fig. 6. [arXiv 1901.08652](https://arxiv.org/abs/1901.08652). Text read.
- **S2** Tan and others, 2018, "Sim-to-Real: Learning Agile Locomotion For Quadruped Robots", sections V and VI, Table I. [arXiv 1804.10332](https://arxiv.org/abs/1804.10332). Text read.
- **S3** Bjelonic and others, 2025, sections 2.2, 2.3, 3.2, 4.1 and 4.2. [arXiv 2509.06342](https://arxiv.org/html/2509.06342v1). Page summary.
- **S4** Duclusaud and others, 2024, "Extended Friction Models for the Physics Simulation of Servo Actuators", sections V and VI, Figs. 5 and 7. [arXiv 2410.08650](https://arxiv.org/abs/2410.08650). Text read.
- **S5** Xie and others, 2021, "Dynamics Randomization Revisited", sections IV to VI, Tables II and III. [arXiv 2011.02404](https://arxiv.org/abs/2011.02404). Key passages read; the rest from a page summary.
- **S6** Machine Design, 2001, "Estimating FEA results". [Article](https://www.machinedesign.com/archive/article/21813426/estimating-fea-results). Page summary; trade press.
- **S7** NASA-STD-7009B, 2024, sections 4.1.1, 4.3.1.5, 4.3.5 and 4.3.6. [PDF](https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf). Sections read.
- **S8** Quadruped high-speed running with a motor operating region, 2023, sections II-A and III. [arXiv 2312.17507](https://arxiv.org/abs/2312.17507). Key passages read.
- **S9** MuJoCo XML reference, joint "armature". [Page](https://mujoco.readthedocs.io/en/stable/XMLreference.html). Page summary.
- **S10** NASA Glenn, NPARC tutorial: [grid convergence](https://www.grc.nasa.gov/WWW/wind/valid/tutorial/spatconv.html) and [errors](https://www.grc.nasa.gov/WWW/wind/valid/tutorial/errors.html). Page summaries. The separate time-step page did not load.
- **S11** MuJoCo computation chapter, "Choosing timestep and integrator". [Page](https://mujoco.readthedocs.io/en/stable/computation/index.html). Page summary.
- **S12** Acosta, Yang and Posa, 2022, "Validating Robotics Simulators on Real-World Impacts", sections V to VII, Table V. [arXiv 2110.00541](https://arxiv.org/abs/2110.00541). Text read.
- **S13** MuJoCo modelling chapter, "Solver parameters". [Page](https://mujoco.readthedocs.io/en/stable/modeling.html). Page summary.
- **S14** Saltelli and others, "Why So Many Published Sensitivity Analyses Are False", section on one-at-a-time designs. [arXiv 1711.11359](https://arxiv.org/abs/1711.11359). Passage read.
- **S15** Tian and others, 2026, "Learning Whole-Body Control for a Salamander Robot", kinematic alignment and Fig. 8B. [arXiv 2603.16683](https://arxiv.org/abs/2603.16683). Passages read.

## What this page does not cover

- Nearly all the evidence is from walking robots and learned controllers. No opened source tested a geared arm joint with a spring brake against a simulation. Only a few searches were made, so this is not proof that none exists.
- Thermal models, circuit simulation and battery models were not researched here.
