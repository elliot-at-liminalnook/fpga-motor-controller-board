# Open walking and balance controllers we could run in the whole-robot simulation

**Several open controllers can be run now, and our planned 250 messages a second is enough for them. Our stop limits are not ready for them.** Learned walkers decide 25 to 100 times a second. Real humanoids measured 9 to 14 ms from command to effect, and the careful ones train for up to 20 or 25 ms. Our planned links should fit inside that. But the two ready-made programs we would start with show no sign of such training, so they need a test first.

**The real clash is with our own safety limits.** A learned program makes torque by asking for a position the joint never reaches. With one common set of gains it would need about 0.2 to 0.4 rad of "error" for the usual load of our slow walk, and more at the peaks. Our stop board calls 0.10 rad a runaway, and our moteus setting stops at 0.21 rad. By hand sum, both would stop healthy joints.

**With one bad joint, none of these controllers should be trusted as downloaded.** We found no open, licensed controller that handles a failed joint. The published ordinary programs mostly fall. Our own rule, "foot down, then stand", has to sit above whichever controller we choose.

**Start with two:** the Berkeley Humanoid Lite programs (learned, ready to run, 25 and 50 Hz) and our own plain stepper. Add OpenLoong as the classical one. Train a program for our own robot only after those run.

Written 2026-12-23, reading only. No controller was downloaded or run. Project numbers are our simulation or hand estimates.

## Terms

- **Policy:** a walking program learned by trial and error in simulation.
- **Policy rate:** how often it decides. Between decisions the drive holds the last target.
- **Position target, stiffness (kp), damping (kd):** the drive makes torque = kp × (target − angle) − kd × speed. Most policies command joints only through the target.
- **Feed-forward torque:** torque asked for directly, on top of that spring.
- **MPC (model predictive control):** plans the next second or so, many times a second, by solving an optimisation.
- **WBC (whole-body control):** turns that plan into joint torques, usually 200 to 1,000 times a second.
- **Delay randomisation:** training with a different lateness in each trial, so the policy learns to accept it.
- **ONNX:** a common file format for a trained network. It can run without the training software.

## What we could run

"Ready" means trained files or a complete demo are in the repository. We read listings and source. We did not run them.

| Controller | Kind | Licence | Robot | Rate | Ready? | Use for us |
|---|---|---|---|---|---|---|
| [Berkeley Humanoid Lite](https://github.com/HybridRobotics/Berkeley-Humanoid-Lite) | learned | code MIT, other assets CC BY-SA 4.0 | 16 kg, 22 joints | 25 or 50 Hz, messages 250 Hz | Yes: six ONNX files, MuJoCo model files | **First.** Same message rate as our plan |
| [unitree_rl_gym](https://github.com/unitreerobotics/unitree_rl_gym) | learned | BSD-3 | G1 legs, 12 joints | 50 Hz | Yes: `motion.pt` and a short MuJoCo script | Second robot, very small code |
| [Holosoma](https://github.com/amazon-far/holosoma) | learned | Apache-2.0 | G1 and T1 | not stated in what we read | Yes: its guide names bundled ONNX walkers | Alternative for the G1 |
| [isaac_asimov](https://github.com/menloresearch/isaac_asimov) | learned | BSD-3 | Asimov 1, 35 kg, 25 joints | 50 Hz, messages 200 Hz | Training code. No trained file seen | **Best recipe to copy** for our own robot |
| [mjlab](https://github.com/mujocolab/mjlab) | learned | Apache-2.0 | G1 | 50 Hz (5 ms × 4) | Demo fetches a trained file | Training on MuJoCo. Needs an NVIDIA GPU |
| [Booster Gym](https://github.com/BoosterRobotics/booster_gym) | learned | Apache-2.0 | T1 | 50 Hz | Training code | Reference for delay |
| [GR00T-WholeBodyControl](https://github.com/NVlabs/GR00T-WholeBodyControl) | learned | code Apache-2.0, **weights under NVIDIA's own licence** | G1 | 50 Hz | Yes | Avoid as a base: the weights carry extra conditions |
| [OpenLoong-Dyn-Control](https://github.com/loongOpen/OpenLoong-Dyn-Control) | MPC + WBC | Apache-2.0 | AzureLoong, full size | MPC 200 Hz, WBC every 1 ms step | Yes: C++ demos in MuJoCo | **Best classical candidate** |
| [wb_humanoid_mpc](https://github.com/manumerous/wb_humanoid_mpc) | MPC | BSD-3 | G1 | MPC 80 Hz, tracking 100 Hz | Yes, but its listed demos use a "dummy" simulator | Later. ROS 2, 16 GiB of memory to build |
| [lipm_walking_controller](https://github.com/jrl-umi3218/lipm_walking_controller) | plain walking + whole-body fit | BSD-2 | HRP-4, JVRC1 | 200 Hz on HRP-4 | Yes, through mc_mujoco | Good stair walker. Large framework |
| [TSID](https://github.com/stack-of-tasks/tsid), [bipedal-locomotion-framework](https://github.com/robotology/bipedal-locomotion-framework) | building blocks | BSD-2, BSD-3 | any | yours | Parts only | If we write our own WBC |
| [Upkie](https://github.com/upkie/upkie) | MPC or PD balance | Apache-2.0 | two legs on wheels, **moteus drives** | example at 200 Hz | Yes | Not a walker. Read it for its moteus interface |

**A trained policy belongs to one robot.** Its weights expect that robot's masses, gains and joint order. So these files test our *drives, messages and stop rules*, not our robot. Our own robot needs its own training.

## What it would change in our design

1. **Rewrite the stop rules that compare a joint with its order, before any learned walking.** Compare with what the spring law predicts, not with the raw target. This covers "off its path", "faster than ordered", and the newer "order jumps" and "motor torque against plan" (findings 6 and 7, card 1).
2. **Send every joint its target again at 200 to 250 Hz, even if the policy decides at 50.** At 50 Hz two lost messages in a row pass our 50 ms time-out (finding 8). Our proposed running number must then count policy decisions, or it will take a resent target for a hung planner.
3. **Switch off moteus's own path smoothing in each command.** Send a *negative* acceleration limit. "Not a number" brings back the stored 223 turns/s² (finding 9).
4. **Keep stiffness and damping in the drive.** Asimov 1, Berkeley Humanoid and Booster do. Asimov 1 names lateness and lost messages as the reason (finding 2).
5. **Measure command-to-motion time on the first joint.** That number sets the training range (finding 2).
6. **Do not buy a faster link for walking.** Nothing here needs more than 250 messages a second from a policy. A WBC that sends torque is the exception (finding 5).
7. **Give the robot program its own late-data and drive-fault checks.** The open script we read has neither (finding 10).

## Findings

### 1. Ordinary walking policies decide at 25 to 100 Hz, including on a robot of our weight

| Robot | Mass | Policy | Below it | Source |
|---|---:|---:|---|---|
| Digit | about 45 kg | 50 Hz | position loop 1 kHz | [arXiv 2303.03381](https://arxiv.org/abs/2303.03381) |
| Asimov 1 | about 35 kg | 50 Hz | messages 200 Hz, loop in each drive | [arXiv 2612.03747](https://arxiv.org/abs/2612.03747), III-B |
| Berkeley Humanoid | 16 kg | 50 Hz | loop 25 kHz in the drive | [arXiv 2407.21781](https://arxiv.org/abs/2407.21781), 4.1 |
| Berkeley Humanoid Lite | about 16 kg | 25 Hz | messages 250 Hz, four USB-to-CAN adapters | [arXiv 2504.17249](https://arxiv.org/abs/2504.17249) |
| XBot-L (Humanoid-Gym) | not read | 100 Hz | 1 kHz in simulation | [`humanoid_config.py`](https://github.com/roboterax/humanoid-gym) |

- **Evidence:** measured robots and code reading. **Confidence:** high.
- Our robot weighs 43.5 to 45.5 kg, so Digit is the closest in mass.
- **Affects:** `FLEET.md`, `topics/STEPPING.md`. It agrees with both: 250 Hz is enough.

### 2. A real 35 kg humanoid moves 13 to 14 ms after the command, and is trained for 0 to 25 ms

- **Asimov 1:** one exchange with all motors takes 4.6 ms (99th percentile) of a 5 ms cycle. A step command moved the joint after a median of 13 ms, over 5 steps. A slow sine gave 14.3 ms more lag than simulation, over 12 leg joints. Training used 0 to 25 ms. Section III-B.2, Table I.
- **Booster T1:** 9 to 12 ms round trip, trained for 0 to 20 ms. [arXiv 2506.15132](https://arxiv.org/abs/2506.15132), IV-C.
- **A 2026 G1 project:** trained first for 5 to 25 ms, then for 15 to 40 ms. [arXiv 2611.06908](https://arxiv.org/abs/2611.06908), Table VIII.
- **Evidence:** measured (first two), published training settings (third). **Confidence:** high.
- **For us:** the oldest data in our 250 Hz link is 4.5 ms old (`FLEET.md` line 64, an estimate). The sensor filter, the policy's own run time and the motion of the joint come on top. So we expect 5 to 15 ms, inside the trained range.
- **Tipping is slow next to that.** By hand: the weight centre is 0.71 m up, so a fall grows by e every √(0.71 / 9.81) = 0.27 s. In 15 ms it grows by e^(0.015/0.27) = 1.06. Waiting one 20 ms policy step as well: e^(0.035/0.27) = 1.14.
- **Affects:** `topics/STEPPING.md`, `MEASURE.md`.

### 3. How late is too late: 17 to 90 ms on four legs, and it depends on training and rate

| Study | Result |
|---|---|
| [arXiv 2011.02404](https://arxiv.org/abs/2011.02404), VI-B. Four legs, policy 40 Hz | Fails above 17 ms. Trained with up to 20 ms, it copes with 32 ms, simulated and on the robot |
| [arXiv 2209.14887](https://arxiv.org/abs/2209.14887), Table I. Four legs, simulated | Copes with 90, 90, 65, 50, 30 and 20 ms at 5, 10, 25, 50, 100 and 200 Hz |
| [arXiv 1804.10332](https://arxiv.org/abs/1804.10332), V-A and VI-B. Small four-legged robot | 15 to 19 ms through its computer, 3 ms in its microcontroller. Without modelled lateness its policies failed on the robot |

- **A slower policy tolerated more lateness.** A faster decision rate is not automatically safer.
- **Evidence:** published simulation, with real-robot checks. **Confidence:** high for the direction, low for the numbers on two legs. Four legs forgive more.
- **We found no published table of falls against milliseconds for a real humanoid.** The Asimov paper swept 0 to 60 ms in simulation, but reports tracking, not falls. It also says delay was not tested separately on hardware.
- A forum post reports a simulated G1 falling at 40 ms until retrained. The page would not open, so we do not use its numbers.
- **Affects:** `topics/STEPPING.md` line 166.

### 4. Training wider than the measured lateness costs quality

- Asimov 1 compared its narrow ranges with wide ones (delay to 40 ms, plus more friction, mass and gain spread). At 13 ms the wide set had 10% more speed error (0.187 against 0.170 m/s) and 29% more sideways rolling. It was not more robust in their tests. Tables II and III, three trainings each, simulated.
- An earlier four-legged study found the same direction: randomise only what matters. [arXiv 2011.02404](https://arxiv.org/abs/2011.02404), VI-C.
- **Evidence:** published simulation. **Confidence:** medium. Many ranges changed at once, so lateness alone is not shown.
- **For us:** measure the joint first, then train. This supports building one joint before the robot.
- **"Not in the settings file" is not "not trained".** Booster's settings file names no delay, but its code draws 0 to 9 steps of 2 ms, so 0 to 18 ms ([`t1.py`](https://github.com/BoosterRobotics/booster_gym/blob/main/envs/t1.py)). Unitree's training code has none in its settings or its step loop ([`legged_robot.py`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/legged_gym/envs/base/legged_robot.py)). Berkeley Humanoid Lite's robot file uses a plain motor model without delay either, yet that robot walked. So neither ready-made program is known to accept late commands. Card 2 has to show it.

### 5. Controllers that send torque need more speed, and they vary

- **OpenLoong:** MPC every 5 ms, WBC every 1 ms, torque to every joint. Read in [`walk_mpc_wbc.cpp`](https://github.com/loongOpen/OpenLoong-Dyn-Control/blob/main/demo/walk_mpc_wbc.cpp).
- **A torque-controlled point-foot biped** worked only once lateness was brought to about 1 ms, after rewriting drive firmware. [arXiv 1501.02855](https://arxiv.org/abs/1501.02855).
- **HRP-4, 40 kg,** takes joint positions instead. It climbed stairs with a 5 ms loop, of which the program used 1.0 ± 0.4 ms on a laptop. [arXiv 1809.07073](https://arxiv.org/abs/1809.07073).
- **A learned torque policy** on the 100 kg TOCABI worked at 62.5, 125 and 250 Hz with little loss of reward. [arXiv 2304.09434](https://arxiv.org/abs/2304.09434). So torque commands do not always need 1 kHz.
- **Evidence:** measured, plus code reading for OpenLoong. **Confidence:** medium.
- **For us:** 1,000 messages a second does not fit six moteus drives on one bus (`FLEET.md`, "What the wiring gives"). Run OpenLoong with torque and a spring held in the drive, and find by test how low the message rate may go (card 4).

### 6. A learned policy asks for positions the joint never reaches, and commands zero speed

- **Code:** Unitree's hardware script writes the target angle, speed 0, torque 0, kp and kd. Leg gains are 100 (hips), 150 (knee) and 40 (ankles) N·m/rad. [`deploy_real.py`](https://github.com/unitreerobotics/unitree_rl_gym/blob/main/deploy/deploy_real/deploy_real.py) and its `g1.yaml`. Booster uses 200, 200 and 50. Berkeley Humanoid Lite uses 20 for the legs.
- **By hand, the angle error that carries our robot.** Loads are from our own slow walk (`topics/STEPPING.md`, "Landing on the gears"), gains are Unitree's:

| Joint | Usual load (RMS) | Error at that load | Highest load | Error then |
|---|---:|---:|---:|---:|
| Knee, 150 N·m/rad | 29.9 N·m | 0.20 rad | 73.0 N·m | 0.49 rad |
| Hip roll, 100 | 24.4 N·m | 0.24 rad | 51.3 N·m | 0.51 rad |
| Ankle pitch, 40 | 14.4 N·m | 0.36 rad | 41.5 N·m | 1.04 rad |

- **Evidence:** code reading for the commands, estimate for the errors. **Confidence:** high for the commands, medium for the errors. A policy trained for our robot would use other gains and postures.
- **Affects:** `topics/PACKAGE.md`, `topics/STOPBOARD.md`, `topics/WATCHER.md`.

### 7. Our own limits would stop that healthy walk

| Limit of ours | Value | What it means with a policy's command |
|---|---|---|
| Stop board, "off its path" (`joint/outside/boards.py` line 26, `track`) | 0.10 rad | Reached at 15 N·m in the knee, 10 N·m in the hip |
| Stop board, "faster than ordered" (`fast`) | 1.5 rad/s, counted only while moving away from the target | The order says speed 0, so the joint's whole speed counts |
| moteus `servo.fault_position_error` (`PACKAGE.md` line 150) | 0.5 motor turn. At 15:1: 0.5 × 2π / 15 = 0.21 rad | Reached at 31 N·m in the knee, 21 N·m in the hip |
| moteus `servo.fault_velocity_error` (line 151) | 14 turns/s. At 15:1: 5.9 rad/s | The joint's own speed counts as error |
| The wider walking limit in `STEPPING.md` | 0.6 rad | Enough for knee and hip. Reached at 24 N·m in an ankle at 40 N·m/rad |
| Newer rule, "order jumps" (`WATCHMORE.md` line 30) | 0.02 rad from where the last order was heading | With speed 0 ordered, any target change over 0.02 rad counts. Unitree scales the network output by 0.25, so a change of 0.08 in it is enough |
| Newer rule, "motor torque against plan" (line 27) | 60 N·m away from the order's own torque | The policy orders 0 N·m. The knee peak of 73 N·m would trip it |
| Newer rule, "order number stands still" (line 29) | Two orders in a row with an old number | A 50 Hz target sent five times looks like a hung planner, unless the number is redefined |

- **Source:** the lines named, plus `studies/watchmore/rules.c` line 31, `studies/watcher/watcher.c` lines 39 to 58 and moteus `fw/bldc_servo_control.h` lines 1365 to 1378.
- **Evidence:** code reading and hand sums. **Confidence:** high that the rules compare with the raw order. Medium that a real policy trips them. Nobody has run it.
- **Simply widening the limits is a poor repair.** It also hides a joint that really runs away. A better test: work out the torque the spring law should give now, and compare it with the drive's reported torque and the joint's motion.
- **Another way round:** the robot computer sends a target near the present angle and puts the rest in feed-forward torque. The error stays small. But then a lost message leaves an old torque on the motor, which the Asimov authors name as a danger.

### 8. Sending only at the policy's own rate makes false time-outs likely

- Our time-out is 50 ms (`PACKAGE.md` line 140). At 50 messages a second, two lost in a row leave a 60 ms gap.
- **By hand,** with 1 message in 100 lost at random: 50 × 0.01² = 0.005 a second for one joint. For 24 joints 0.12 a second, or one false time-out every 8 s. With 1 in 1,000 lost: one every 14 minutes.
- At 250 a second it takes 12 lost in a row (13 × 4 = 52 ms). By chance alone that does not happen.
- **Evidence:** estimate. **Confidence:** high for the sum, low for real loss rates, which come in bursts.
- **Affects:** `topics/PACKAGE.md`, `FLEET.md`.

### 9. moteus would smooth the policy's jumps unless told not to

- A policy's target jumps at every decision. With a stored acceleration limit, moteus makes its own path to the target. That adds lag the policy never trained with.
- Our package stores `servo.default_accel_limit` 223 and already says that commands with their own path must switch it off.
- **How:** in the command, "not a number" means *use the stored value*. A negative number means *no limit*. Vendor code, `fw/bldc_servo_control.h` lines 283 to 292.
- **Gains per joint, by hand.** 100 N·m/rad at a 15:1 joint is 100 / 15² × 2π = 2.8 N·m per motor turn. The unit is from the maker's `configuration.md`, `servo.pid_position`.
- **Evidence:** code reading. **Confidence:** high.

### 10. The open robot script we read notices neither late data nor a failed motor

- Unitree's `deploy_real.py` checks for a first message at start-up only. After that it uses the newest message, however old. It reads motor angle and speed, not the motor's error state.
- It paces itself with a fixed sleep after the work, so its period stretches with computing time.
- Upkie warns when its loop runs late, and raises an error when its drive process times out ([changelog](https://github.com/upkie/upkie/blob/main/CHANGELOG.md), 9.0.0).
- **Asimov's export file is the better pattern.** It stores joint order, gains and rate beside the network, and tells the robot program to refuse a mismatch. [Export notes](https://github.com/menloresearch/isaac_asimov/blob/main/docs/export.md). It does not cover late data.
- **Evidence:** code and document reading. **Confidence:** high for what these files say.
- **Affects:** `topics/ROBOTSTOP.md`. Our own balance program once sent "not a number" to every drive, so this check matters to us too.

### 11. One bad joint: no open controller claims to handle it

[One failed joint](../fall/onejoint.md) holds the main numbers. In short, on the TOCABI humanoid an ordinary policy survived 8% of 20 s walks with a locked joint and 22% with a limp one. A policy trained for faults survived 81% and 53%, and 0% with a limp knee or hip roll. What we add:

- **No code to run.** The TOCABI paper ([arXiv 2602.05596](https://arxiv.org/abs/2602.05596)) and the four-legged one ([arXiv 2606.24466](https://arxiv.org/abs/2606.24466)) name no code licence, and we saw no code link in the first. Two searches found no licensed repository. A search result says a third project promises code later. We did not open that repository.
- **Its numbers come from another kind of command.** The TOCABI policy sends torque 250 times a second, trained for 0.5 to 1.5 ms of lateness. Ours would send positions at 50 Hz. Do not carry its percentages over as if they were ours.
- **A weak joint is easier than a dead one.** A classical MPC and WBC kept a simulated 12-joint humanoid up with 30% less torque in one knee. One of its four estimator settings fell at the start. On a real four-legged A1 it coped with half the torque in one knee at a time. No code link. [arXiv 2508.13531](https://arxiv.org/abs/2508.13531), VII-C and VIII.
- **Some teams plan for the fall instead.** One policy trained with a joint at zero torque aims to land softly. It does not claim to stay up. [arXiv 2512.01336](https://arxiv.org/abs/2512.01336).
- **Evidence:** published simulation and some hardware. **Confidence:** medium.

### 12. One *late* joint is untested everywhere we looked

- The common training tool draws one delay per robot, and gives it to every joint in the group. Isaac Lab, [`actuator_pd.py`](https://github.com/isaac-sim/IsaacLab/blob/main/source/isaaclab/isaaclab/actuators/actuator_pd.py), `DelayedPDActuator`. Asimov 1 uses this class. Its ankles use a second one, so ankles and the rest may draw different delays. We did not check.
- So a policy "trained for 25 ms" has seen whole groups of joints late together. It has not been shown one joint 25 ms behind its neighbours.
- Booster's own code does the same: one draw per robot.
- One search for per-joint delay found no humanoid study of it. The nearest fits each joint's delay to a real G1 but tests no single late joint.
- **Evidence:** code reading, and an absence after one search. **Confidence:** high for the code, low that nobody has done it.
- **For us:** a sick drive that retries on the bus is exactly this case (card 3).

## Contradictions with our pages

| File, line | It says | What the sources say |
|---|---|---|
| `topics/PACKAGE.md` 150 and 171 | Position limit 0.5 turn, "wider for walking", 0.6 rad worked | Right for our own stepper, which also sends torque. A policy with soft ankles can need more than 0.6 rad |
| `topics/STOPBOARD.md` 175 | Joint not doing as ordered for 12 ms: brake and reset | A learned walker never "does as ordered" in this sense. The rule needs a new definition first |
| `topics/WATCHMORE.md` 27 to 30 | Four more stop rules are worth building, with no false stop in healthy work | That work was one arm with smooth plans carrying angle, speed and torque. A policy sends jumps, speed 0 and torque 0. Three of the four rules would need a second form |
| `topics/STEPPING.md` 166 | Extra delay: "a drive gives under 1 ms" | True for the drive alone. Whole robots measured 9 to 14 ms. The page's own scan did reach 12 ms (11 of 12 finished), so its conclusion stands for slow steps |
| `topics/BALANCE.md` 137 | Extra delay of 0.5 ms or less until our program has a filter | Real walkers accept 10 to 25 ms. This backs the page's own view that the fault is in our program |
| `FLEET.md` 3 and 111 | USB adapters are enough for slow legs | **Two views.** Asimov 1 rejected USB adapters for variable lateness, but gives no measurement. Berkeley Humanoid Lite walks on four of them. Keep USB, and measure its worst case |
| `topics/ROBOTS.md` | Its survey has no Asimov 1 | An open robot with 25 joints, close to our size. Hardware CERN-OHL-S, software GPL-2.0 ([README](https://github.com/menloresearch/asimov-1)) |

**Where the sources agree with us:** 250 messages a second, stiffness inside the drive, one sensor and timing measurement before trusting a model, and no reason yet for a custom drive.

**Against our advice:** we found no walking robot of our size with a published result on moteus drives. The nearest are Upkie (wheels) and the TROT leg in [ROBOTS](../../topics/ROBOTS.md).

## What remains unknown

- Whether a policy can be trained for our robot at all. Its masses, 60 N·m limit and gear play are drawings and estimates.
- How often a trained humanoid falls at each lateness on real hardware.
- What one late joint does to any walker.
- How a policy behaves during our 24 to 32 ms brake closing, or when our stop rule takes over in mid step. The hand-over between two controllers is its own risk.
- Whether MuJoCo results for these controllers survive our gear model with play and friction. Our stepper fell more with a softer floor, so contact settings matter too.
- The rate used by Holosoma, and the licence of mc_mujoco. Neither was stated in the pages we read.
- How much of a policy's skill is lost when its drives limit current because they are hot.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card 1. Do our stop limits trip on a healthy learned walk?**
- *Question:* how far, and how fast, does each joint leave its target in a healthy walk?
- *Why it matters:* a false stop on a walking robot can cause the fall it should prevent.
- *Method:* run the Berkeley Humanoid Lite and G1 policies in MuJoCo with their own models. Record target, angle, speed and torque. Replay the record through `watcher.c` and the moteus error limits.
- *Expected by hand:* error = torque / kp. For Lite, 6 N·m / 20 = 0.30 rad at its torque limit. For our loads at G1 gains, 0.2 to 0.5 rad. The 0.10 rad rule trips within the first steps.
- *Would change our minds:* errors stay under 0.05 rad. Then the limits can stay.
- *Load:* light once the policy runs. *Priority:* 1.

**Card 2. Falls against lateness and message loss**
- *Question:* at what extra lateness does each controller start to fall?
- *Why it matters:* it decides USB, PCIe or a faster link with evidence.
- *Method:* our stepper, Lite at 25 and 50 Hz, and the G1 policy. Extra delay 0, 5, 10, 15, 20, 30, 40 and 60 ms. Then 0.1, 1 and 5% loss, single and in bursts. At least 40 trials per point, with pushes.
- *Expected:* no change to 15 ms. More falls between 20 and 50 ms. The 25 Hz policy holds longest.
- *Would change our minds:* falls rise below 10 ms. Then our link needs work before any walking.
- *Load:* heavy. *Priority:* 2.

**Card 3. One late joint**
- *Question:* is one joint 20 ms behind worse than all joints 20 ms behind?
- *Why it matters:* training does not cover it, and a retrying drive causes it.
- *Method:* as card 2, with the delay on one leg joint at a time, 12 cases.
- *Expected:* hip roll, knee and ankle pitch hurt most, because they carry the load. No hand number.
- *Would change our minds:* no joint matters up to 40 ms. Then a late drive need not be treated as a failed one.
- *Load:* heavy. *Priority:* 2.

**Card 4. How slow may a torque-sending controller be?**
- *Question:* does OpenLoong still walk with 500 or 250 messages a second?
- *Why it matters:* it is the classical option, and our bus cannot carry 1,000.
- *Method:* its own robot in MuJoCo. Hold torque and targets for 1, 2, 4 and 8 ms, with the spring still solved every step.
- *Expected:* fine at 2 ms, doubtful at 4, falls at 8. A guess from finding 5.
- *Would change our minds:* it walks at 4 ms. Then classical control also fits USB.
- *Load:* heavy, but one run is short. *Priority:* 3.

**Card 5. Hand-over from walker to stop rule**
- *Question:* one joint stops in mid step. Who should finish: the policy, or our "foot down, then stand"?
- *Why it matters:* our 2 of 76 falls were scored with our own stepper, not with a learned walker.
- *Method:* brake one leg joint at a random moment. Compare three answers: policy carries on, policy told to stand, our rule takes over within 20 ms. Report by joint and by leg role.
- *Expected:* the untrained policy falls in most trials, as in finding 11. Our rule does better, but worse than 2 of 76, because the walk is faster.
- *Would change our minds:* the policy told to stand survives as often as our rule. Then the simpler answer wins.
- *Load:* heavy. *Priority:* 1, after card 1.

**Card 6. Command-to-motion time of one real joint**
- *Question:* how long from sending a command to the joint moving?
- *Method:* the first bench joint, unloaded and guarded, nobody within reach. A 0.1 rad step and a 1 Hz, ±0.2 rad sine, as in the Asimov paper. At least 100 steps with one clock.
- *Expected:* 5 to 15 ms.
- *Would change our minds:* above 25 ms, or a spread above 10 ms. Then find the cause before training anything.
- *Load:* hardware. *Priority:* 2.

## Sources opened

| Source | What we read |
|---|---|
| Asimov 1 study, [arXiv 2612.03747](https://arxiv.org/abs/2612.03747) | Nearly the full text, Tables I to III |
| [arXiv 2011.02404](https://arxiv.org/abs/2011.02404), four-legged randomisation | All passages on latency and rates |
| [arXiv 2209.14887](https://arxiv.org/abs/2209.14887), low-frequency control | Table I, sections II to IV, through a page reader |
| [arXiv 1804.10332](https://arxiv.org/abs/1804.10332), [2303.03381](https://arxiv.org/abs/2303.03381), [2304.09434](https://arxiv.org/abs/2304.09434), [2407.21781](https://arxiv.org/abs/2407.21781), [2504.17249](https://arxiv.org/abs/2504.17249), [2506.15132](https://arxiv.org/abs/2506.15132) | Rates, delays and tests, through a page reader |
| [arXiv 2508.02194](https://arxiv.org/abs/2508.02194), Bolt biped | 50 Hz policy, 10 kHz loop. Calls delay and friction decisive, gives no fall counts |
| [arXiv 2508.13531](https://arxiv.org/abs/2508.13531), [2512.01336](https://arxiv.org/abs/2512.01336), [2602.05596](https://arxiv.org/abs/2602.05596), [2606.24466](https://arxiv.org/abs/2606.24466) | Fault tests, rates, code and licence statements |
| [arXiv 2611.06908](https://arxiv.org/abs/2611.06908), [2504.06585](https://arxiv.org/abs/2504.06585), [2512.01996](https://arxiv.org/abs/2512.01996) | Delay ranges only |
| [arXiv 2109.14549](https://arxiv.org/abs/2109.14549), [2603.12543](https://arxiv.org/abs/2603.12543) | Checked and not used: camera delay on four legs, and network loss on toy tasks |
| [arXiv 1501.02855](https://arxiv.org/abs/1501.02855), [1809.07073](https://arxiv.org/abs/1809.07073) | Passages on rates and lateness |
| Repositories in the first table | Front pages. Also training code of Unitree and Booster, and the robot file of Berkeley Humanoid Lite. Also the config or source files named above, and the licence files of Booster Gym, Upkie, isaac_asimov and GR00T |
| [ToddlerBot](https://github.com/hshi74/toddlerbot), [whole_body_tracking](https://github.com/HybridRobotics/whole_body_tracking) | Front pages. Code MIT for both. The second is retired in favour of mjlab |
| Our files | ROBOTS, ROBOTSTOP, STEPPING, part of WATCHMORE, `library/fall/onejoint.md`. Parts of BALANCE, FLEET, PACKAGE, STOPBOARD, WATCHER, `joint/SPEC.md`, `boards.py`, `watcher.c`, moteus `bldc_servo_control.h` and `configuration.md` |

**Could not open:** the G1 latency forum post (connection failed). [Delay-robust MPC on TALOS](https://hal.science/hal-04811937v1) (access refused; a search summary says lateness harms it if ignored). MuJoCo Playground's G1 file (moved), so it is not in our table. Upkie's documentation site (connection failed). `SIMULATION.md`, named in our task, does not exist under `docs/independent-commercial/`.

**A limit of this page:** most web pages and code files were read through a page reader that summarises. The Asimov paper, the four-legged randomisation paper, HRP-4 and the point-foot biped were read as text, the last two in extracts. Check a source line before building on it.
