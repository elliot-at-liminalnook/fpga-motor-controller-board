# Which open physics engine should carry the 24-joint robot

**Keep our own small engine for joint faults, and add MuJoCo now as an independent second opinion.** Do not wait for grasping. Our main robot results are counts of falls, and they come from one engine that we wrote ourselves. A public study shows that the same controller can succeed in one engine and fail in another.

**No engine we read about has our fault model.** A frozen program, a brake that closes in 24 to 32 ms, and a cut supply branch must stay in our own drive model. That is possible with every engine here, because the hand-over is only "torque in, angle out".

**The floor number matters more than the engine's name.** Our stepping robot needs about 20 kN/m under each corner of the sole. The one fit to a real landing biped that we found gave 9.4 kN/m per contact point in a similar contact law. In our own table, robots at 10 kN/m mostly failed to finish the walk.

Written 2026-12-23. Desk reading only: we ran nothing. Project numbers are our simulation or hand sums. Nothing has been built or measured.

## Terms

- **Physics engine:** the program that moves the bodies and works out contact forces.
- **Contact law:** the rule that turns touching into force. "Compliant" means a spring and damper. "Rigid" means no sinking in.
- **Regularised:** slightly softened, so that the solver always finds one answer. The price is small sinking or creeping.
- **Reflected inertia (armature):** the motor's spinning mass as felt at the joint, multiplied by the gear ratio squared.
- **Friction loss:** an engine's name for dry friction inside a joint.

## The engines compared

| Engine | Licence | Latest release seen | How our faults could enter | Main reason for or against |
|---|---|---|---|---|
| **Ours** (`openstack/robot`) | MIT | this project | Already in | Fast at 50 µs steps. No independent check of contact |
| **MuJoCo** | Apache-2.0 | 4.2.0, 2026-12-16 | Joint torque set between the two halves of a step; or a C plug-in | **Best second engine.** One processor thread, documented, repeatable |
| **Drake** | BSD-3-Clause | 1.60.0, 2026-12-15 | Torque input, a joint lock, and dry friction that can change during a run | Best third opinion on contact. Joint dry friction works only in stepped models |
| **Newton** | Apache-2.0 | 1.9.0, 10 Dec | Own actuator classes. Experimental battery and shared supply | Closest to our supply question, but marked experimental |
| **Genesis** | Apache-2.0 | 1.7.0, 19 Dec | Torque command. Joint friction can be changed | No drive model found. Contact fixes in four of its last five releases |
| **Pinocchio** | BSD-2-Clause | 4.2.0, 23 Dec | You write the loop yourself | A maths library for controllers, not a ready world |
| **Gazebo** | Apache-2.0 | 10 (Jetty), 14 Oct 2025; supported to May 2031 | Plug-ins | A frame around other engines. Its MuJoCo link still lacks joint features |

The licence of Drake and some release years come from our [engine page](../../../../independent/commercial/openstack/robot/README.md), read on 2026-12-22. The release pages opened today show day and month, not the year.

## What it would change in our design

1. **Move MuJoCo forward.** Our pages say "when hands must grasp". Contact already decides our stepping and braking results. The download still needs the owner's approval.
2. **Repeat only the fall verdicts in it.** Use the same robots, drives and moments. Report how many verdicts flip, not whether curves overlap.
3. **Keep the brake and drive outside the engine.** A brake made from MuJoCo's default joint friction lets our 17.3 N·m load creep at about 10 mm/s (finding 4).
4. **Set the floor by measured sinking, not by default values.** MuJoCo's default foot is by our estimate several times *stiffer* than ours (finding 5). An import with defaults would hide our worst weakness.
5. **Press a real sole before arguing about engines.** It is a cheap test without a motor.
6. **Nothing here changes the choice of moteus, the stop boards or the brake.**

## Findings

### 1. Three engines reproduced real impacts roughly, and none won everywhere

- **Claim:** After fitting, Drake, MuJoCo and Bullet all captured the bulk motion of real impacts. The ranking changed with the task.
- **Value:** A 10 cm cube thrown 550 times. Mean position error in % of cube width: Drake 13.5 ± 8.2, Bullet 14.9 ± 8.9, MuJoCo 25.1 ± 10.8. For 22 jumps of the biped Cassie, over 50 ms around landing, the weighted error was 38.0 for Drake and 30.0 for MuJoCo.
- **Source:** Acosta, Yang and Posa, [arXiv 2110.00541v3](https://arxiv.org/pdf/2110.00541v3), Tables V and VI, sections V and VI.
- **Evidence type:** measured, against fitted simulation.
- **Confidence:** high for the numbers. Medium for today: the engines have changed since 2022.
- **Affects:** `openstack/robot/README.md`, ENGINE.md.
- **Note:** Bullet was left out of the Cassie test because it had no built-in reflected inertia. The robot got its *measured* motor torques, so this does not test a drive model.

### 2. Changing the engine can flip a robot from success to failure

- **Claim:** One learned humanoid controller did well in its own engine and badly in others.
- **Value:** Trained in IsaacSim, it succeeded in 95.7% of runs there, 60.0% in Genesis, 14.3% in IsaacGym and 3.6% in MuJoCo. Trained in three engines, it reached 56.4% in MuJoCo.
- **Source:** PolySim, [arXiv 2510.01708v1](https://arxiv.org/html/2510.01708v1), Table I.
- **Evidence type:** the authors' simulation. Their real-robot result has no numbers.
- **Confidence:** medium. Learned controllers adapt to quirks of their engine, and settings differ as well as engines. Our hand-written balance program may be less sensitive. Nobody has checked.
- **Affects:** ROBOTSTOP.md (all fall tables), STEPPING.md, BALANCE.md.

### 3. The fitted biped contact is softer than our floor

- **Claim:** The Drake contact stiffness that best matched Cassie's landings is under half of ours.
- **Value:** 9,400 N/m with dissipation 3.0 s/m, against our 20,000 N/m at each sole corner. The authors suggest rubber foot pads and other give in the robot as reasons.
- **Source:** arXiv 2110.00541v3, Table VI and section VII. Ours: `studies/robotstop/hand.py` line 7, marked as a guess.
- **Evidence type:** fitted to measurements.
- **Confidence:** low to medium for our robot. A wide band of values fitted almost as well. The laws differ in damping. We did not check how many contact points their foot had.
- **Affects:** STEPPING.md lines 83 to 98, ROBOTSTOP.md lines 188 to 200.
- **By hand, all joints locked on two feet:**
  - Floor: 2 feet × 4 corners × 20,000 N/m × (0.09 m)² = 1,296 N·m/rad.
  - Gears: 1,076 N·m/rad. In series: 1 / (1/1,296 + 1/1,076) = 588 N·m/rad, as ROBOTSTOP says.
  - At 9,400 N/m the floor gives 609. In series: 1 / (1/609 + 1/1,076) = 389 N·m/rad.
  - Gravity takes 317. The margin shrinks from 271 to 72 N·m/rad.
- **What it means:** a braked robot would still stand, with little to spare. Stepping is worse: our own table shows 2 of 24 walks finished at 10 kN/m.

### 4. MuJoCo's joint friction does not hold a load still

- **Claim:** Its joint friction is a softened constraint without a spring. Under a steady load the joint creeps, even far below the friction limit.
- **Source:** [MuJoCo modeling page](https://mujoco.readthedocs.io/en/stable/modeling.html), solver parameters and "slow slippage". The [constraint source](https://raw.githubusercontent.com/google-deepmind/mujoco/main/src/engine/engine_core_constraint.c) sets the stiffness of friction rows to zero.
- **Evidence type:** maker's documents and code reading. The numbers below are our estimate.
- **Value, by hand for our joint:**
  - The rule is: acceleration + d (b v) = (1 − d) × free acceleration. Defaults: d = 0.9, b = 2 / (0.95 × 0.02 s) = 105 per second.
  - Load as one mass at 0.4 m: free acceleration = 9.81 / 0.4 = 24.5 rad/s².
  - Steady creep: 0.1 × 24.5 / (0.9 × 105) = 0.026 rad/s, or **10 mm/s at the hand**.
  - With d = 0.9999 it is about 0.00002 rad/s, or 0.01 mm/s.
- **Confidence:** high that it creeps, medium for the size. Adding the rotor's inertia lowers it.
- **Affects:** ENGINE.md line 146, any future MuJoCo adapter.
- **Remedy:** keep the brake on the motor shaft in our drive model, as ROBOTSTOP does. Pass only gear torque to the engine. Our own engine's bearing friction creeps too, and its README says so on line 65.

### 5. "MuJoCo is softer" is wrong for a standing foot at default settings

- **Claim:** By hand, a default MuJoCo foot sinks less than ours.
- **Value:** Ours: 45.5 kg × 9.81 / 8 corners = 55.8 N. Divided by 20,000 N/m, that is 2.8 mm. MuJoCo's rest formula is (1 − d) × 9.81 × (0.95 × 0.02 s)² / d². With d = 0.911 this gives about 0.4 mm.
- **Source:** same modeling page, `solref` and `solimp` defaults (0.02 s and damping ratio 1; 0.9, 0.95, 0.001 m).
- **Evidence type:** our estimate from the maker's formula, treating the robot as one mass on the floor.
- **Confidence:** medium for the direction, low for the exact size.
- **Affects:** ENGINE.md line 146.
- **Limit:** in fast impacts the opposite can hold. The cube study saw softer impacts and deeper sinking in MuJoCo (section VI-A). A second paper reports up to 3.1 cm of sinking for a quadruped at 1 ms steps ([CENIC](https://arxiv.org/html/2511.08771v1), VII-C). Its authors come with a competing method, and call it a speed test only.

### 6. MuJoCo offers the hooks we need

- **Claim:** A drive model can sit outside the engine without tricks.
- **Value:**
  - `mj_step1`, then set the joint torque, then `mj_step2`. This works with its one-stage integrators, not with RK4.
  - The torque field `qfrc_applied` is left untouched by the library.
  - Built-in delay buffers, and a DC motor with resistance, inductance, winding heat, cogging and friction.
  - Plug-ins with their own saved state, through a C interface.
- **Source:** [simulation page](https://mujoco.readthedocs.io/en/stable/programming/simulation.html), [XML reference](https://mujoco.readthedocs.io/en/stable/XMLreference.html) under `actuator/dcmotor`, [extension page](https://mujoco.readthedocs.io/en/stable/programming/extension.html).
- **Evidence type:** maker's documents.
- **Confidence:** high that they exist. Untested by us.
- **Affects:** ENGINE.md, "Adding a second drive or another physics engine".
- **Limit:** the DC motor is not a moteus. It has no watchdog, reset, bus or firmware states. Use it as a cross-check of winding heat at most.

### 7. Newton now has a shared battery, which we thought only we had

- **Claim:** Newton 1.9.0 models several motors on one supply.
- **Value:** A battery with series resistance and charge level, a charge-current limit, and under- and over-voltage cut-offs. After a cut-off the supply gives 0 V until reset. One page example shares a battery between hip and knee.
- **Source:** [Newton actuator page](https://newton-physics.github.io/newton/latest/concepts/actuators.html), [release notes](https://github.com/newton-physics/newton/releases).
- **Evidence type:** maker's documents.
- **Confidence:** high that it is documented. Low that it is ready: the page says it may change without notice.
- **Affects:** ENGINE.md robot test 2, SUPPLY.md, REGEN.md.
- **Limits:** we saw no capacitor at each drive, no firmware and no brake. The page says inertia, friction and heat are not modelled in these parts. It cannot replace our supply model. It could check our voltage-rise sum from outside.

### 8. Drake is the better contact referee, but its brake friction is new

- **Claim:** Drake can lock a joint, and can change a joint's dry friction during a run.
- **Value:** Dry friction read from robot files is applied since 1.60.0, only for single-axis joints and only in stepped models. `Joint::Lock` holds the speed at zero.
- **Source:** [1.60.0 notes](https://drake.mit.edu/release_notes/v1.60.0.html), [Joint class](https://drake.mit.edu/doxygen_cxx/classdrake_1_1multibody_1_1_joint.html).
- **Evidence type:** maker's documents.
- **Confidence:** high.
- **Affects:** `openstack/robot/README.md` line 78, which does not mention the limit.
- **Known flaw:** two of its three stepped contact methods let a sliding body glide slightly above the floor, by the maker's own account ([header](https://raw.githubusercontent.com/RobotLocomotion/drake/master/multibody/plant/multibody_plant.h), "How to choose an approximation"). The third couples friction more weakly in impacts.

### 9. Step size, not engine speed, sets our cost

- **Claim:** At our 50 µs hand-over, ordinary engines run near real time on one thread.
- **Value:** For a simple humanoid with no motors, on an Apple M1 Max, read by eye from a bar chart: MuJoCo about 27,000 steps/s, a Pinocchio-based loop 29,000, Drake 9,000, Bullet 4,000. For Cassie with detailed shapes: about 13,000, 34,000, 13,000 and 9,000.
- **By hand:** 50 µs needs 20,000 steps per simulated second. So MuJoCo would run at about 0.65 to 1.35 times real time, before our drives.
- **Ours:** 0.48 s of processor time per simulated second for 24 joints at 50 µs, about 42,000 steps/s. Different computer and robot, so this is not a ranking.
- **Source:** "From Compliant to Rigid Contact Simulation", [arXiv 2405.17020](https://arxiv.org/pdf/2405.17020), Fig. 6 and section IV-B, called preliminary by its authors. Ours: `openstack/robot/README.md` line 96.
- **Evidence type:** measured by the authors of one of the contestants; our simulation.
- **Confidence:** medium. MuJoCo 4.1.0 claims about 1.4 times faster steps since then ([changelog](https://mujoco.readthedocs.io/en/stable/changelog.html)).
- **Affects:** SPEC.md speed targets.

### 10. Graphics-card engines answer a different question

- **Claim:** They gain by running thousands of robots at once, and repeats may differ.
- **Value:** In a rolling-ball test against 16 real trials, the mean distance from reality was 2.5 cm (ManiSkill), 3.4 (MuJoCo Playground), 4.0 (MJX), 4.2 (MuJoCo Warp), 4.8 (Genesis 0.3.11) and 5.4 (Isaac Lab). MuJoCo Warp also differed from run to run by 2.15 cm.
- **Source:** GPUSimBench, [arXiv 2607.13059v1](https://arxiv.org/pdf/2607.13059), Tables III and IV. Steps of 10 ms in the speed test.
- **Evidence type:** measured, against simulation with best-effort settings.
- **Confidence:** medium. One small scene, no robot in it, and the Genesis version is old.
- **Affects:** choice of engine for a later learning project. Not today's fault study.
- **Why it matters for us:** we compare runs bit for bit. On the processor, MuJoCo states that it repeats exactly within one version on one kind of computer ([computation page](https://mujoco.readthedocs.io/en/stable/computation/index.html), reproducibility).

### 11. MuJoCo's contact is a known compromise, and so is ours

- **Claim:** No engine keeps all three textbook rules of contact and also always converges.
- **Value:** MuJoCo and Drake use a convex method that relaxes the "no force at a distance" rule while sliding. In tests at 1 ms this made a sliding cube bounce and was the most sensitive to step size.
- **Source:** "Contact Models in Robotics", [arXiv 2304.06372v3](https://arxiv.org/html/2304.06372v3), Table II, sections III-B and IV-B, Figs. 10 and 15.
- **Evidence type:** the authors' simulation against exact solutions.
- **Confidence:** high for the direction. The authors re-wrote the methods rather than running the products.
- **Affects:** use elliptic friction cones and small steps in any adapter, as MuJoCo's manual also advises.

### 12. Nobody we found has published our fault in any engine with hardware to match

- **Claim:** Published joint-fault work locks a joint or removes its torque. It leaves out the brake's delay and the cut supply branch.
- **Value:** TOLEBI (100 kg humanoid, Isaac Gym) models a lock as a stiff position hold and power loss as zero torque. Its best controller survived 81% of locks and 53% of power losses in simulation. Hardware walking is shown without success counts.
- **Source:** [arXiv 2602.05596v1](https://arxiv.org/html/2602.05596v1), section IV-C1, Table II, section V-D.
- **Evidence type:** the authors' simulation.
- **Confidence:** medium for the gap. We made two web searches, one on locked joints and one on fall impacts.
- **Affects:** ROBOTSTOP.md. Its results have no outside check of any kind.
- **Mixed hint:** their best controller found lost power harder than a lock. Their plain one found the reverse (8% against 22%). So this neither supports nor weakens our cut-only-the-bad-joint rule.

### 13. Real joints need fitted inertia and friction in every engine

- **Claim:** The joint's hidden numbers matter more than the engine's defaults.
- **Value:** A study of several legged robots fits four numbers per joint and one common delay. The fitted delay was 7.5 ms on two robots. One hip's fitted inertia was about four times the value expected from rotor and firmware alone.
- **Source:** [arXiv 2509.06342v1](https://arxiv.org/html/2509.06342v1), sections 2.2 and 4.1.
- **Evidence type:** fitted to measurements.
- **Confidence:** medium. The authors blame partly the drawings' link inertia. They print no before-and-after joint error.
- **Affects:** `openstack/path` fitting plan; any claim that our robot model is "nominal".

## Evidence against our current advice

- **Against adding an engine:** Acosta found that a wide range of contact settings gave similar landings. If so, a second engine may only confirm what we have, and a measured sole is worth more.
- **Against our own engine:** its contact has been checked against formulas and Bullet. Bullet ignored the requested floor stiffness (our README, line 58). So no independent engine has checked our *soft* floor on a jointed robot, and that is the case that decides our falls.
- **Against MuJoCo as referee:** it was the worst of three on the thrown cube. Agreement between two simulators is not proof. Drake would be the stronger second witness on contact, at the cost of a larger package.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `topics/ENGINE.md` 146 | MuJoCo has "softer contact" | True by design and in fast impacts. At default settings a standing foot sinks less than ours, by hand 0.4 mm against 2.8 mm (finding 5) |
| `topics/ENGINE.md` 146 | Three traps to test | A fourth is missing: brakes made from joint friction creep (finding 4) |
| `OPEN-PATH.md` 95 and `openstack/robot/README.md` 103 | MuJoCo when hands must grasp | `SPEC.md` 315 says once contact matters more than step size. The STEPPING floor table shows that point has been reached |
| `openstack/robot/README.md` 79 | Pinocchio 4.1.0, 2026-07-07 | 4.2.0 appeared on 23 Dec ([releases](https://github.com/stack-of-tasks/pinocchio/releases)) |
| `openstack/robot/README.md` 82 | Gazebo's reference engine is DART | Still the default. A MuJoCo link now exists in the source, but its own to-do list says joint features and contact reports are missing |
| `topics/ROBOTSTOP.md` 259 | The floor's stiffness is a guess | Agrees. The nearest fitted value is about half of it (finding 3) |

## What remains unknown

- How many of our fall verdicts would flip in another engine.
- The stiffness and damping of any sole we would use.
- MuJoCo's real speed with our drives attached at 50 µs.
- Whether MuJoCo keeps energy as well as our engine when a stiff gear spring sits outside it.
- How well any engine predicts a real humanoid fall. We found no direct comparison of simulated and measured fall impacts.
- Why the PolySim engines disagree: contact, joint limits, friction or settings.
- The contested Genesis speed claim. The critical article did not load, and speed does not decide our choice.

## Experiment cards

**A. Do the falls survive a second engine?**
- Question: does "foot down, then stand" beat "brake everything" in MuJoCo too?
- Why: the rule is our main robot result, and one home-made engine produced it.
- Method: a MuJoCo version of `fast_body`. First pass G5, the pendulum, and standing weight within 1%. Fit the contact so the foot sinks 2.8 mm. Then replay 40 stepping robots with the same drives, joints and moments, cutting only the bad joint, under both rules.
- Expected by hand: ROBOTSTOP has 2 of 76 and 45 of 76, so about 1 and 24 of 40.
- Would change our minds: more than 6 of 40 under our rule, or fewer than 12 of 40 braked.
- Load: heavy. Needs approval for a 10 MB download. Priority 1.

**B. Does the stop rule survive a softer sole?**
- Question: how do both rules do at 10, 14, 20, 30 and 60 kN/m per corner?
- Why: the fitted biped value is near 10.
- Method: our existing stop study with only the floor changed. Count robots that fall without any fault separately.
- Expected by hand: at 10 kN/m nearly all fall unprovoked, since only 2 of 24 finished the walk. At 30 kN/m and above, little change.
- Would change our minds: "brake everything" beating our rule at any stiffness where healthy robots walk.
- Load: heavy. Priority 1. No download needed.

**C. How stiff is a real sole?**
- Question: what force and sinking does one corner of a candidate sole give?
- Why: it decides cards A and B, foot choice, and whether step one is allowed.
- Method: press a sole sample with known weights on the real floor. Read a dial gauge at each load, up and down. No motor or powered joint.
- Expected by hand: 55.8 N per corner should sink it 2.8 mm at 20 kN/m, or 5.9 mm at 9.4 kN/m.
- Would change our minds: more than 4 mm at 56 N, which is under 14 kN/m.
- Load: hardware, small. Priority 1.

**D. Does a held load creep?**
- Question: does the 17.3 N·m joint stay still for 60 s with the brake in our drive model and MuJoCo moving the link?
- Why: slow creep could look like a slipping brake.
- Method: one joint. Compare the brake in our model with MuJoCo's default joint friction.
- Expected by hand: under 0.1 mm for ours. About 10 mm/s for the default friction at first.
- Would change our minds: creep above 1 mm in 60 s with the brake in our model.
- Load: light. Priority 2, after approval.

**E. How large a hand-over step is safe?**
- Question: do the verdicts hold at 50, 100, 200 and 500 µs in MuJoCo?
- Why: it sets the cost of every later study.
- Method: the wrist and knee cases from `SPEC.md`, then ten robots from card A.
- Expected by hand: like our own table. The error in the wrist's peak gear torque, without play, grows from 0.7% at 50 µs to 10.8% at 500 µs.
- Would change our minds: any fall verdict changing between 50 and 100 µs.
- Load: light, then heavy. Priority 3.

## Sources opened

| Source | What we read |
|---|---|
| [arXiv 2110.00541v3](https://arxiv.org/pdf/2110.00541v3) | Text from the contact models to the conclusions, Tables I to VI |
| [arXiv 2510.01708v1](https://arxiv.org/html/2510.01708v1) | Tables I to III |
| [arXiv 2607.13059v1](https://arxiv.org/pdf/2607.13059) | Methods, Tables I to V |
| [arXiv 2405.17020](https://arxiv.org/pdf/2405.17020) | Pages 9 and 10, Fig. 6 |
| [arXiv 2304.06372v3](https://arxiv.org/html/2304.06372v3) | Sections III and IV up to IV-C. Not the walking test in IV-D |
| [arXiv 2511.08771v1](https://arxiv.org/html/2511.08771v1) | Sections VII-C, VII-E and VIII |
| [arXiv 2602.05596v1](https://arxiv.org/html/2602.05596v1) | Sections IV and V, Table II |
| [arXiv 2509.06342v1](https://arxiv.org/html/2509.06342v1) | Sections 2 to 6 |
| [ar5iv 2210.00474](https://ar5iv.arxiv.org/html/2210.00474) | Tables I and II on a quadruped with a locked joint. Not used: its hardware table was unclear in our copy |
| MuJoCo manual: overview, modeling, computation, simulation, extension, XML reference, changelog | Parts named above. The changelog only back to 4.0.0 |
| MuJoCo `engine_core_constraint.c` | First half, joint friction rows |
| Drake 1.60.0 notes, `multibody_plant.h`, Joint and contact pages | Parts named above. The contact page describes no experiment |
| Newton actuator, solver and release pages | All parts named above |
| [Genesis repository](https://github.com/Genesis-Embodied-AI/genesis-world), releases, `rigid_entity.py` | Licence, last five releases, joint functions |
| [Gazebo physics guide](https://raw.githubusercontent.com/gazebosim/gz-sim/main/tutorials/physics.md), Jetty notes, [gz-physics](https://github.com/gazebosim/gz-physics), [its MuJoCo notes](https://raw.githubusercontent.com/gazebosim/gz-physics/main/mujoco/README.md), [issue 299](https://github.com/gazebosim/gz-physics/issues/299) | Default engine, support dates, state of the MuJoCo link |
| [Pinocchio README](https://raw.githubusercontent.com/stack-of-tasks/pinocchio/master/README.md) | Licence and scope. It lists two simulators built on it, Jiminy and Simple |
| [SimBenchmark](https://leggedrobotics.github.io/SimBenchmark/) | Summary ratings. Not used: undated, and run by the makers of one contestant |

Most web pages were read through a tool that summarises them, not line by line. The PDF papers 2110.00541, 2607.13059 and 2405.17020 were read as text or page images.

**Could not open:** the article criticising Genesis's speed claim (connection timed out), and the GitHub release interface for four projects (refused; we used the ordinary release pages).

**Not opened:** RaiSim, Isaac Sim and DART's own pages. MJX and Isaac appear only through other people's tests.
