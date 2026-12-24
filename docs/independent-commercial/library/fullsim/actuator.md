# Putting the detailed joint inside a whole-robot simulation

**Keep the short drive model we already have as the reference for robot tests. Add one cheaper model for training controllers. Before trusting either for stops, check it with a closing brake: the tests we read never do that.**

- **Published robots use far simpler joints than ours.** The usual recipe is one formula per joint: position control, a torque-speed limit, added rotor inertia, friction and a delay. A few add gear play. We found none with drive electronics, gear spring, play and a holding brake together.
- **Our short model is already fast enough for fault studies.** The compiled runner does 24 joints at 4.4 times real time ([ENGINE](../../topics/ENGINE.md)). Only training a controller needs more speed.
- **The robot and the drives can exchange torque every 0.2 ms, not every 1 ms.** Our own table shows why: at 1 ms the wrist's peak gear torque is up to 16.7% wrong.
- **A brake is the hardest part to reduce.** Written as a stiff spring it is at its stability limit near a 1 ms step. Written as MuJoCo's default friction it lets the arm sink about 24 mm a second at the hand.
- **A learned network must not be used for stops.** It only knows the motion it was trained on.

Written 2026-12-23. This is reading and hand arithmetic. No program was run. Project numbers are our simulation or estimates. Nothing was built or measured.

## Words

- **Level 0, 1, 2:** our three drive models. 0 runs the maker's compiled firmware, 1 runs the maker's source with every transistor edge, 2 is our short copy ([twin](../../../../independent/commercial/openstack/twin/README.md)).
- **Exchange step:** how often the drives and the robot body swap angle and torque. Each side may take smaller steps inside it.
- **Reflected inertia** (simulators say *armature*): the rotor's inertia felt at the joint. It is the rotor's value times the gear ratio squared.
- **Play:** the free angle before gear teeth touch. **Twist:** how far the loaded gear bends.
- **Implicit:** the solver uses the force at the end of the step, so stiff parts stay stable. **Explicit** uses the force at the start.
- **Friction budget:** the most torque friction may use. The solver uses only as much as is needed to stop the joint.
- **Actuator network:** a small neural network that predicts joint torque from recent angles and speeds.

## Our joint in numbers

By hand, from [data.py](../../../../independent/commercial/joint/outside/data.py). Gear stiffness, play, friction and rotor inertia there are estimates.

| Part | Sum | Result |
|---|---|---:|
| Reflected inertia | 5.688e-4 kg·m² × 15² | 0.128 kg·m² |
| Link and rotor together | 0.18 + 0.128 | 0.308 kg·m² |
| Gear swing, brake open | √(1614 ÷ (0.128 × 0.18 ÷ 0.308)) = √(1614 ÷ 0.0748) | 147 rad/s, 23 Hz |
| Longest stable explicit step for it | 2 ÷ 147 | 13.6 ms |
| Current loop at 600 Hz | 1 ÷ (2π × 600) | 0.27 ms |
| Twist while holding the arm | 17.28 ÷ 1614 | 10.7 mrad, 4.3 mm at the hand |
| Half the play | 10 ÷ 2 | 5 mrad, 2 mm at the hand |

**The rotor is 42% of what the motor has to move** (0.128 ÷ 0.308). A model without it is wrong in every fast move.

**The gear spring is not the problem for the step size. The closed brake is.** Our friction law is a tiny spring that slips after 2 mrad of rotor angle ([plant.hpp](../../../../independent/commercial/bench/plant.hpp), line 41). That 2 mrad is a model choice, not a brake figure.

| Closed brake | Spring at the rotor | Its swing | Longest stable step |
|---|---:|---:|---:|
| 4 N·m, plus 0.18 N·m gear friction | 4.18 ÷ 0.002 = 2,090 N·m/rad | √(2,090 ÷ 5.688e-4) = 1,917 rad/s | 1.04 ms |
| 7 N·m, the strongest, plus the same | 3,590 N·m/rad | 2,512 rad/s | 0.80 ms |

## The proposed reduction

| | **Level 2, exists** | **Level 3, new** | **Level 4, new** |
|---|---|---|---|
| For | Stops, faults, final verdicts | Wide searches over many robots | Training a controller |
| Drive | Control law every 50 µs, average voltage | Same law. Current as an exact lag of 0.27 ms | One formula, plus delay |
| Motor | Winding, heat, voltage limit | Torque per ampere, 60 A limit, speed limit | Torque-speed limit |
| Rotor | Own angle and speed | Own angle and speed | Only its reflected inertia |
| Gear | Spring with play | Spring with play | Angle error: twist plus half the play |
| Friction | Tiny spring, grows with load | Friction budget, grows with load | Same budget |
| Brake | Ramp from first grip to 90% | Same ramp, as a budget on the rotor | **None. Refuse the run** |
| Supply | Shared branch | Shared branch, returned power as a sum | None |
| Inner step | 50 µs | 200 µs | Engine step, 1 to 5 ms |
| Exchange step | 50 or 100 µs | 200 µs | Engine step |

**Five rules for building it:**

1. **Solve rotor, gear, friction and brake together, inside the joint.** Hand the robot only the mean gear torque. Level 2 does this already.
2. **Count the rotor once.** If the joint model has a rotor, the robot engine's armature must be zero.
3. **Compute friction as "torque needed to stop, cut off at the budget".** This is the published method in finding 5. It cannot push a resting joint.
4. **Read each sensor on its own side of the play.** The drive reads the rotor. The stop board reads the joint.
5. **Refuse what a level cannot do.** A brake at Level 4 must raise an error, as unknown faults already do.

**The Level 4 angle error,** by hand: rotor angle ÷ 15 − joint angle = torque ÷ 1614 + 5 mrad × tanh(torque ÷ small torque). At 17.28 N·m that is 10.7 + 5 = 15.7 mrad, or 6.3 mm at the hand. The tanh form follows finding 4. The twist term is our addition.

**Speed, estimated.** Four times fewer steps than 50 µs gives at most 4 × 4.4 = 18 times real time on one core. Contact may forbid it: our engine's safe step for the quadruped is 0.39 ms, and the 24-joint robot's must be checked.

## Acceptance limits

**Proposed by us, before any run.** Compare each level with the one above it: 2 against 1, 3 against 2. Use the same machines, faults and moments. Most limits are a part of the spread that the unknown joint already causes in the [locked prediction](../../topics/VIRTUALJOINT.md#a-prediction-locked-before-anything-is-bought).

| # | Check | Limit | Why this number |
|---|---|---|---|
| A1 | Planned stop at top speed, hand travel | 3 mm on every machine | Spread is 58 to 71 mm, half-width 6.5. This is about half |
| A2 | Frozen program, hand travel | 5 mm | Spread 81 to 114 mm, half-width 16.5. A third |
| A3 | "Within 25 mm" verdict | Same in at least 95% of runs. List every flip | It is the score of the fault table |
| A4 | "Arm holds" or "arm falls" | Never different | A wrong answer here is the dangerous one |
| A5 | Time to 90% brake grip | 0.5 ms | At 6 rad/s and 0.4 m that is 1.2 mm |
| A6 | Sinking on a closed brake, full load | 0.1 mm in 1 s at the hand | Must not look like a slipping brake |
| A7 | Peak gear torque in a brake stop | 10% | The project's existing limit |
| A8 | Gear swing frequency | 5%, so 23.4 ± 1.2 Hz | It decides ringing after a stop |
| A9 | Energy | Books close to 1% of the energy moved. Friction and brake never give energy | A stop is ½ × 0.308 × 6² = 5.5 J, so 0.06 J |
| A10 | Angle between the two sensors, healthy work | 1 mrad RMS | The 24-joint robot had 7 mrad to spare: limit 20, largest healthy 13 |
| A11 | Highest branch voltage | 0.5 V | The drive stops itself at 47.8 V |
| A12 | Half the step | Changes no verdict, and moves nothing by more than half its limit | Catches a wrong step size |

**At robot scale, compare the same robots in pairs.** Count robots whose verdict changes from "stands" to "falls" or back. With no change in 40 robots, up to 8.8% could still change (exact 95% limit). To claim less than 5% we need 72 robots without a change: ln 0.025 ÷ ln 0.95 = 71.9.

**Level 4 has softer limits,** because it only trains. It must match Level 3 within 10% in peak torque and 10 mrad in joint angle on healthy walking. Those two numbers are our judgement. Every trained controller is then judged at Level 2.

## What it would change in our design

1. **Nothing about buying or building.** The advice to buy moteus drives does not depend on this.
2. **Test the short model's brake first.** [ROBOTSTOP](../../topics/ROBOTSTOP.md) and [ROBOTPACK](../../topics/ROBOTPACK.md) rest on it. Its 58 check scenarios contain no mechanical brake. ROBOTSTOP's tests compare stop *times* with the virtual joint. In the parts we read, they do not compare stop *distances*.
3. **Do not go to a 1 ms exchange with the present friction law.** The reason is torque error. An earlier reason, an unstable brake (0.80 ms by hand), holds only for the inner step, and our code keeps that at 50 µs or less.
4. **Any MuJoCo model of our joint needs its own brake settings** and a creep test (finding 3).
5. **Keep gear stiffness in robot tests of stops.** With a rigid gear, a 105 N·m brake loads the gear with 17.3 + 0.18 × (105 − 17.3) ÷ 0.308 = 69 N·m. [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) reports 84 N·m in simulation with a springy one. At 84 N·m the gear twists by 52 mrad, which is 21 mm at the hand.
6. **Measure the gear before refining the model.** Our own check says so: knowing each gear's friction, play and stiffness was worth more than a better drive model.

## Findings

### How published projects do it

**1. The common published joint is one formula, at a 1 to 5 ms step.**
- Value: legged_gym uses a 5 ms step, a controller every 4 steps, and zero armature by default. A gear-driven humanoid study used 1 ms. The Unitree G1 model in MuJoCo Menagerie gives every joint armature 0.01 and friction 0.3, and no play.
- Source: [legged_gym config](https://raw.githubusercontent.com/leggedrobotics/legged_gym/master/legged_gym/envs/base/legged_robot_config.py), `sim` and `control`; [arXiv 2204.03897](https://arxiv.org/abs/2204.03897), section on system identification; [g1.xml](https://raw.githubusercontent.com/google-deepmind/mujoco_menagerie/main/unitree_g1/g1.xml), default class.
- Type: code reading, and the paper's own statement. Confidence: high for these three, medium as a general picture.
- Affects: Level 4.

**2. Explicit control torque is the known weak point. Three engines say so.**
- Drake warns that a controller outside the engine can lose stability at high gains. It offers one solved inside.
- mjlab says the same of torque computed in user code. It recommends the `implicitfast` integrator.
- MuJoCo gives the limit for explicit springs as a step near 2 ÷ (highest swing in rad/s). Its new `discrete` integrator goes past that limit.
- Source: [Drake MultibodyPlant](https://drake.mit.edu/doxygen_cxx/classdrake_1_1multibody_1_1_multibody_plant.html), actuation; [mjlab actuators](https://mujocolab.github.io/mjlab/main/source/actuators.html); [MuJoCo computation](https://mujoco.readthedocs.io/en/stable/computation/index.html), integrators.
- **What it means for us:** Level 2 is explicit towards the robot. That is safe only because the rotor sits inside it, so the stiff control loop never crosses the exchange.
- Type: maker's specification. Confidence: high. Affects: [ENGINE](../../topics/ENGINE.md) line 146, the planned MuJoCo adapter.

**3. In MuJoCo, a brake written as friction creeps. By hand it is 24 mm a second with default settings.**
- The manual gives a + d × b × v = (1 − d) × a₀ for friction. Here d is 0.9, b = 2 ÷ (0.95 × 0.02 s) = 105 per second, and a₀ is the acceleration without friction.
- Our load: a₀ = 17.28 ÷ 0.308 = 56.1 rad/s². In steady creep a = 0, so v = (0.1 ÷ 0.9) × 56.1 ÷ 105 = 0.059 rad/s. Times 0.4 m that is 24 mm/s.
- With d = 0.9999 and a time constant of 2 ms: v = 0.0001 × 56.1 ÷ 1,000 = 5.6e-6 rad/s, or 0.002 mm/s. That passes A6.
- Source: [MuJoCo modeling](https://mujoco.readthedocs.io/en/stable/modeling.html), solver parameters. The page says friction always uses the first impedance value.
- Type: maker's equation, our arithmetic. Confidence: medium. It assumes a rigid gear, one hinge and the general defaults for joint friction, and was not run.
- Affects: any MuJoCo copy of ROBOTSTOP.

**4. Disney's walking character put play into one line.**
- Value: measured angle = true angle + 0.5 × play × tanh(motor torque ÷ a small torque) + noise. Play was drawn anew per run: 5 to 15 mrad for one actuator type, 2 to 5 mrad for two others.
- The same model has friction by sign and speed, a torque limit that falls with speed, and reflected inertia varied by up to 20%.
- Source: [arXiv 2501.05204](https://arxiv.org/abs/2501.05204), Appendix B, Eq. 14 to 20 and Table VI. Friction and limits were fitted on a test bench.
- **Against it:** the paper gives no error for this model against the bench. Play here moves no mass, so it cannot show a tooth impact.
- Type: maker's model with fitted numbers. Confidence: high for the formula, low for its accuracy. Our 10 mrad (2 to 30) is in the same range.
- Affects: Level 4.

**5. A friction budget is the standard cure for sticking joints.**
- Method: find the torque that would stop the joint within this step. Apply it, but never more than the budget. The budget grows with load.
- Load inside an engine: use the load from the previous step, because load and friction are solved together.
- Source: [arXiv 2410.08650v4](https://arxiv.org/html/2410.08650v4), Algorithm 1 and the section on simulation. The step size is not given. Its accuracy is covered in [actuators](../reality/actuators.md).
- A humanoid study did the same in MuJoCo at 1 ms: gear loss as an extra braking torque, set again each step. The authors warned that this can go unstable, and expected load-free friction to steady it ([arXiv 2204.03897](https://arxiv.org/abs/2204.03897), gear model).
- Type: published method. Confidence: high. Affects: friction at Level 3.

**6. The tiny-spring friction law can be stepped exactly.**
- Google DeepMind's note on MuJoCo's motor model says plain stepping of this law would need steps of about microseconds. Solving it exactly, with the speed held constant over the step, is stable at any step.
- Our law already uses that exact form (`plant.hpp`, lines 41 to 51).
- **But only the friction law is then stable.** The rotor still feels it as a spring, so the limits of 1.04 and 0.80 ms above remain. That conclusion is ours.
- The same note lists what the model leaves out: torque constant falling with current, iron loss, and heating of the magnets.
- Source: [MuJoCo DC motor model](https://mujoco.readthedocs.io/en/latest/_static/dcmotor.pdf), sections 1.4 and 2.4, Eq. 11.
- Type: maker's specification, code reading. Confidence: high. Affects: Level 3 and a MuJoCo copy.

**7. Play as a second small hinge works at a 5 ms step, if its end stops are stiffened.**
- Value: ±1° of play in series with each of 14 servos. The hinge has a small inertia of 0.001. The file's comment says default end stops let the joint pass its limit about twice over under load. They used a time constant of twice the step.
- Source: [add_backlash.py](https://raw.githubusercontent.com/pollen-robotics/microduck_rl/main/src/mjlab_microduck/robot/microduck/add_backlash.py) and the [project's README](https://raw.githubusercontent.com/pollen-robotics/microduck_rl/master/README.md). MuJoCo's manual describes the same two-hinge method.
- Their encoder sits after the play. Our drive's encoder sits before it. **Copying their code unchanged would put our sensor on the wrong side.**
- Type: code reading. Confidence: high. Affects: a MuJoCo copy.

**8. Leaving play out made simulated robots too good.**
- A salamander robot's simulation lifted its feet too high until 4° of free rotation was added at two body joints ([arXiv 2603.16683](https://arxiv.org/abs/2603.16683), kinematic alignment and Fig. 8B).
- A small humanoid's controllers were brittle on hardware without play and compliance in the simulated linkage ([arXiv 2507.00273](https://arxiv.org/abs/2507.00273), ablation on parallel mechanisms).
- Type: measured by comparison, but reported without error figures in the parts we read. Confidence: medium. Affects: keep play at every level.

**9. Tooth contact without a bounce model needs small steps.**
- Value: a model that treats tooth contact as an instant bounce can take steps ten times larger than a spring and damper.
- Source: [MathWorks, gear with backlash](https://www.mathworks.com/help/sdl/ug/gear-with-backlash.html). We used no closed tool, only read the page.
- Type: vendor claim. Confidence: medium. It gives no absolute step.
- Affects: Level 3, if 200 µs fails on light joints.

### Learned models

**10. The best-known actuator network is cheap, but half of a fast simulator's time.**
- Value: 12.2 µs for 12 joints. Robot and networks together ran at nearly 500,000 steps per second. Inputs were the position error and speed now, 10 ms ago and 20 ms ago. Training took under 4 minutes of data at 400 Hz.
- Source: [arXiv 1901.08652](https://arxiv.org/abs/1901.08652), introduction and actuator modelling section.
- By hand, for one drive step: 12.2 ÷ 12 = 1.0 µs per joint. Our Level 2 uses 0.24 s ÷ 24 joints = 10 ms per joint and simulated second, or 0.5 µs for each 50 µs step. The computers differ, so this only shows the same order of size.
- **So a network gains time by taking longer steps, not by being cheaper per step.**
- Type: measured by its authors; our arithmetic. Confidence: high.

**11. Evidence against our kind of model: on ANYmal the detailed analytical model failed.**
- It ran the drive's real control code with identified parameters, and the authors tuned it for over a week. Controllers trained on it could not take one step. Those trained on the network walked.
- The authors blame delays, "probably", in a joint with a spring.
- Source: as finding 10, section on results.
- **What we take from it:** executing the maker's code does not make a model right. Delay and friction must be fitted on the joint.
- Confidence: high for the result, low for transfer to our stiff joint.

**12. Later work points the other way: few fitted numbers match or beat a network.**
- One study fitted inertia, damping, friction and an angle offset per joint, plus one delay, from about 20 s of motion. Both it and a network walked. The network held the joints about 5° off ([arXiv 2509.06342](https://arxiv.org/html/2509.06342v1)).
- Another tested an actuator network that went unstable in simulation and walked unsteadily on the robot. Adding static friction to a simple model worked better ([arXiv 2503.01255](https://arxiv.org/html/2503.01255), section VI-B).
- On a small arm without load, 80 friction numbers gave 0.17° of mean joint error, a network of 1,800 numbers 0.14°, and no friction 0.84° ([arXiv 2612.10060](https://arxiv.org/abs/2612.10060), Table I).
- A master's thesis on a Go1 Air reports knee step error falling from 21.8 to 1.0% after fitting delay, inertia, friction, gear loss, compliance and play. Jump speed was still 10.8% too high ([portfolio page](https://github.com/RyuSangSoo/legged-robot-portfolio)).
- Type: measured by the authors; the last is a user report without method. Confidence: medium to high.
- Affects: Level 4 should be a formula with fitted numbers.

**13. A network has never seen a brake close.**
- ANYmal's error rose from 0.740 to 0.966 N·m on a new kind of motion, 31% more. A dead drive, a cut supply and a closing brake are far further away.
- None of the network papers we opened trains on faults.
- Type: measured, plus our inference. Confidence: high that it is untested, medium that it fails.
- Affects: never use a network in ROBOTSTOP.

### Step size, from our own files

**14. Our own table sets the exchange step.**

| Error in peak gear torque, no play / with play | 50 µs | 200 µs | 500 µs | 1 ms |
|---|---:|---:|---:|---:|
| Shoulder | −0.2 / −0.2% | −0.9 / −0.6% | −1.9 / −0.8% | −2.5 / −3.5% |
| Elbow | −0.1 / −0.3% | −0.5 / −1.2% | −1.0 / −2.3% | −2.1 / −4.2% |
| Wrist | −0.7 / −6.2% | −3.7 / −8.3% | −10.8 / −11.6% | −16.7 / −5.8% |
| Cable finger | −1.1 / +1.5% | −5.0 / +1.0% | −13.4 / −6.3% | −25.2 / −13.9% |

- 200 µs is the longest step in that table where every joint stays inside 10%.
- Source: [openstack/SPEC.md](../../../../independent/commercial/openstack/SPEC.md), lines 418 to 423. Type: our simulation. Confidence: high for those joints. **There was no brake in it.**
- The studies use two steps today: ROBOTPACK 50 µs, STEPPING and ROBOTSTOP 100 µs. The drive inside still takes 50 µs steps.

**15. Our short model has been checked widely, but not with a brake.**
- Value: angle within 0.34 mrad RMS and peak torque within 3.4% of the maker's code, away from its limits, in 58 scenarios.
- `silent_brake` in that list shorts the windings. It is not the mechanical brake. A search of `twin/study.py` for "brake" finds nothing else.
- ROBOTPACK closes the brake in one jump after a fixed 20 ms (`pack.cpp`, line 74). ROBOTSTOP ramps it (`plant.cpp`, line 31). Both add it to the rotor's friction, as the detailed joint does.
- Type: code reading. Confidence: high. Affects: ROBOTSTOP, ROBOTPACK, [RECOVER](../../topics/RECOVER.md).

### Brakes

**16. We found no published whole-robot simulation with a holding brake, its delay, gear spring and play, checked on hardware.**
- We made six searches: for brake models with stopping distance, for legged robots with inverter models, and for elastic joints and play.
- The nearest: [Dietz and Verl](https://search.isc.ac/inventory/49/3414969.htm) simulated an industrial arm's brake stops and compared them with measurements (abstract only). A [patent](https://patents.google.com/patent/US11633858B2/en) simulates a stop with a range of brake torque and friction, and uses the worst case. It gives no delay or gear spring.
- DLR stopped springy joints by control, not with a brake. The springiness was imitated by the controller, and undamped joints swung strongly after a collision ([one-page paper](https://elib.dlr.de/93352/1/hfr2014_braking.pdf)).
- Type: absence of evidence. Confidence: medium. Industrial makers probably have such models and do not publish them; that is a guess.
- **So our brake model can only be checked by our own bench test.**

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| [twin README](../../../../independent/commercial/openstack/twin/README.md) 3 | The fast model can replace the maker's code for whole-robot simulation, except when a joint is at its limits | It also has no check with a mechanical brake (finding 15). Add this to "When not to use" |
| [ENGINE](../../topics/ENGINE.md) 146 | The MuJoCo adapter sets the step and applies torque as joint forces | Right for our drives, but incomplete. The engine's armature must be zero there. A brake must stay inside our joint model or get its own friction settings (findings 2 and 3) |
| [ROBOTSTOP](../../topics/ROBOTSTOP.md) 260 to 261 | Drives are our short copy, and stop times come from the virtual joint | True. It should add that stop *distances* of the two models were not compared, as far as we could find |

We found no published result that overturns a main number.

## What remains unknown

- **Whether Level 2 stops the arm at the same place as Level 1.** This is the first thing to run.
- **Gear damping.** It is zero in our joint. The real gear will calm down faster. No source for a planetary kit was found.
- **How stiff a closed brake is.** The 2 mrad in our law has no source that we found.
- **Whether robots fall differently with rigid gears.** Knee stiffness decided the deep crouch, so for crouches the answer is probably yes.
- **MuJoCo's accuracy with stiff friction, play and contact together.** Not run by us.
- **Turning momentum of rotors carried by a moving leg.** SPEC line 105 says it is left out.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**C1. Does the short model stop the arm where the detailed joint does?**
- Why: ROBOTSTOP and ROBOTPACK depend on it.
- Method: one joint, 16 development machines, planned stop and frozen program, at a random moment and at top speed. Level 1 against Level 2, same brake ramp.
- Expected by hand: the brake and gear laws are the same, so 1 to 2 mm. A 0.5 ms timing difference gives 6 × 0.4 × 0.5 = 1.2 mm.
- Changes our minds: more than 3 mm (A1), 5 mm (A2), or one A4 flip. Then ROBOTSTOP must be run again.
- Load: light. Priority: **1**.

**C2. How long may the step be with a closed brake?**
- Why: it fixes Level 3.
- Method: C1's cases at 50, 100, 200, 500 µs and 1 ms, for inner and exchange step separately. Add a wrist-size link.
- Expected: fine to 200 µs. At 200 µs the strongest brake has 2,512 × 0.0002 = 0.50, against the limit of 2. At 1 ms it has 2.5 and blows up.
- Changes our minds: A7 or A9 fails at 200 µs. Then use the friction budget, or the bounce model of finding 9.
- Load: light. Priority: **2**.

**C3. Do springy gears matter for a robot's fall?**
- Why: a rigid gear would allow a much simpler model.
- Method: ROBOTSTOP's stepping case, 72 fresh robots in pairs: as now, against a gear ten times stiffer without play.
- Expected: few changes while standing, several in deep crouches and single-foot stops.
- Changes our minds: no verdict changes in 72. Then Level 4 with a brake budget could serve for standing stops.
- Load: heavy. Priority: 3.

**C4. Does a MuJoCo brake creep as computed?**
- Why: any second-engine check of ROBOTSTOP needs it.
- Method: one hinge, 17.28 N·m, 0.308 kg·m², friction of 60 N·m. Default settings, then d = 0.9999 and 2 ms.
- Expected: 24 mm/s, then 0.002 mm/s at 0.4 m.
- Changes our minds: more than a factor of 2 away from either value.
- Load: light. It needs the owner's approval to fetch MuJoCo. Priority: 3.

**C5. Is Level 4 good enough to train on?**
- Method: train or tune on Level 4, then score 72 fresh robots at Level 2.
- Expected: joint angles within 10 mrad. Falls may differ, because play and twist move no mass there.
- Changes our minds: more falls at Level 2 than for a controller tuned at Level 3.
- Load: heavy. Priority: 4.

**C6. The real joint.**
- Why: every level shares the same friction, play and brake laws, so agreement between levels proves nothing about them.
- Method: a guarded bench joint, started from a distance, nobody within reach. Slow up and down with a known weight, a fast sweep, then planned stops from rising speeds. Fit on some runs and score on others.
- Expected: planned stop 58 to 71 mm, as locked.
- Changes our minds: a miss larger than A1 after friction, play and stiffness are measured.
- Load: hardware. Priority: 1 once a joint exists.

## Sources opened

| Source | What we read |
|---|---|
| [arXiv 1901.08652](https://arxiv.org/abs/1901.08652), ANYmal | Text on simulator speed, actuator network, comparison of models |
| [arXiv 2501.05204](https://arxiv.org/abs/2501.05204), Disney | Appendix B and timing, through a page summary |
| [arXiv 2204.03897](https://arxiv.org/abs/2204.03897) | Gear and friction model, step size |
| [arXiv 2410.08650v4](https://arxiv.org/html/2410.08650v4) | Algorithm 1 and engine notes, through a page summary |
| [arXiv 2509.06342v1](https://arxiv.org/html/2509.06342v1) | Joint model and comparison, through a page summary. The end was not read |
| [arXiv 2503.01255](https://arxiv.org/html/2503.01255) | Friction and network results, through a page summary |
| [arXiv 2612.10060](https://arxiv.org/abs/2612.10060) | Abstract, method parts, Table I, limits |
| [arXiv 2604.10351](https://arxiv.org/abs/2604.10351) | Simulator settings only: 2 ms data, plain Euler steps. Its results are in [actuators](../reality/actuators.md) |
| [arXiv 2603.16683](https://arxiv.org/abs/2603.16683), [2507.00273](https://arxiv.org/abs/2507.00273) | The parts on play |
| MuJoCo manual: [computation](https://mujoco.readthedocs.io/en/stable/computation/index.html), [modeling](https://mujoco.readthedocs.io/en/stable/modeling.html), [changelog](https://mujoco.readthedocs.io/en/stable/changelog.html) | Integrators, friction equation, play, through page summaries. The changelog only from 4.0.0 on |
| [MuJoCo DC motor note](https://mujoco.readthedocs.io/en/latest/_static/dcmotor.pdf) | Sections 1.4 and 2.1 to 2.5 |
| [mjlab](https://mujocolab.github.io/mjlab/main/source/actuators.html), [Isaac Lab](https://isaac-sim.github.io/IsaacLab/main/source/concepts/actuators.html), [Drake](https://drake.mit.edu/doxygen_cxx/classdrake_1_1multibody_1_1_multibody_plant.html) | Actuator pages, through page summaries. Isaac Lab also warns not to use friction to steady a controller |
| [microduck README](https://raw.githubusercontent.com/pollen-robotics/microduck_rl/master/README.md) and `add_backlash.py`, [legged_gym](https://raw.githubusercontent.com/leggedrobotics/legged_gym/master/legged_gym/envs/base/legged_robot_config.py), [G1 model](https://raw.githubusercontent.com/google-deepmind/mujoco_menagerie/main/unitree_g1/g1.xml) | Settings |
| [MathWorks](https://www.mathworks.com/help/sdl/ug/gear-with-backlash.html), [patent US 11633858](https://patents.google.com/patent/US11633858B2/en), [DLR braking](https://elib.dlr.de/93352/1/hfr2014_braking.pdf), [Go1 Air thesis page](https://github.com/RyuSangSoo/legged-robot-portfolio) | As cited |
| [Siemens blog on quadruped motors](https://blogs.sw.siemens.com/simcenter/how-system-simulation-helps-size-electric-motors-for-quadruped-robots/), [arXiv 2310.05808](https://arxiv.org/html/2310.05808), [arXiv 2306.06525](https://arxiv.org/abs/2306.06525v1) | Opened, not used: no step size, error or brake model for us |
| Our files | ROBOTS, ROBOTSTOP, ROBOTPACK, VIRTUALJOINT, ENGINE, `joint/SPEC.md`, `PARTS.md`, `data.py`, `brake.py`, `plant.hpp`, `joint.hpp`, `pack.cpp`, part of `plant.cpp`, the twin and robot READMEs, parts of `openstack/SPEC.md` |

**Could not open:** core.ac.uk 523305209 (play as a dead zone against a bounce model) and 31017888 (braking elastic joints), both refused. The Isaac Lab paper (arXiv 2511.04831) was too large. `SIMULATION.md`, named in the task, does not exist under that name in the repository.
