# Do push recovery, stumbles or landings need 12 rad/s at the joint?

> **Partly overtaken, 2026-12-23.** [REPORT](REPORT.md) and [SECOND](SECOND.md) override this page. A flat 20 rad/s limit would miss a powered runaway on eight cells, and "640 W matches 647 W" does not support the clamp.

**Yes, the speed occurs, but seldom together with high driving torque.** People and jumping robots pass 12 rad/s at the knee and ankle. Three different jobs hide behind the one number in our example leg (34.56 N·m at 12 rad/s):

| Job | Published speed | Torque at that moment |
|---|---|---|
| **Free swing:** throwing the leg forward for a catching step | Knee 12 to 14 rad/s, for about 60 ms above 10 | Small, passing through zero |
| **Braking:** ending that swing, or absorbing a landing | Knee about 10 rad/s | High: about 105 N·m in a 71 kg person |
| **Driving:** pushing with the motion | Knee about 11 rad/s in a large human catching step, 12 in a simulated jump | About 35 N·m in the step, about 130 in the jump |

**A robot that only stands, walks slowly and takes small pushes has no published need above 10 rad/s that we found.** A robot that must catch itself after a big shove, or land from about 0.2 m, does.

**No source gives logged joint speed and torque from a real humanoid during a push or a stumble.** We searched for it in several ways (see the end). The best pairs come from one person's recovery step, one simulated 137 kg robot and one real jumping robot.

Written 2026-12-23. Nothing here was measured by us. Values "by eye" are read from a printed curve, about ±10%.

## Terms

- **Driving:** motor torque and motion point the same way. The battery must supply the voltage.
- **Braking:** torque works against the motion. The motor returns energy to the supply.
- **Swing leg:** the leg in the air. **Stance leg:** the one carrying weight.
- **Lean release:** a person leans forward on a rope, the rope lets go, and they catch themselves with one step. It stands in for a trip.
- **Scaling:** to compare bodies, we multiply torque by mass × leg length, and speed by the square root of 1 ÷ leg length. This is a rough rule. We use 43.5 kg and 0.70 m for our robot.

## What it would change in our design

1. **Split the leg requirement into three lines** instead of one peak at 12 rad/s. Our proposal, an estimate, for a robot that must catch itself:
   - driving: about 35 N·m up to about 10 rad/s
   - free swing: 13 to 15 rad/s with little torque
   - braking: about 75 N·m (our 60 A limit) from about 10 rad/s, for tens of milliseconds
2. **The stop board must not trip a leg at a flat 10 rad/s.** It acts after two 1 ms readings. A catching step like the one in finding 1 stays above 10 for about 60 ms, twice. The brake would then close in the middle of the save. Judge a leg against its ordered motion, or give the flat limit much more room.
3. **Eight or nine cells: this gives eight a cost, but does not overturn it.** With no load and a nearly empty battery at 15:1, eight cells reach about 13.5 rad/s and nine about 15.2 (sum below). A large catching step sits right in that gap. A modest robot does not need it.
4. **Braking does not need the ninth cell.** While braking, winding resistance lowers the voltage the drive must supply. Speed that arrives from outside, as in a landing, is mostly a clamp and gear question.
5. **Keep the clamp's 647 W per joint.** A landing can plausibly reach it (findings 5 and 9).
6. **Land with bent knees.** A nearly straight knee turns far faster for the same fall (finding 9).
7. **Do not promise jumping.** The limit there is torque before speed (findings 6 and 7).

**The cell sum, by hand.** Magnet voltage is 0.083 ÷ 1.5 = 0.0553 V per rad/s of the motor, per phase. At 15:1 that is 0.83 V per rad/s of the joint. The [second verdict](../debates/battery-VERDICT2.md) gives 11.2 V per phase for eight cells, so nine have 12.6 V.
- Eight: 11.2 ÷ 0.83 = 13.5 rad/s. Nine: 12.6 ÷ 0.83 = 15.2 rad/s.
- At 12:1: 16.9 and 19.0 rad/s.
- Friction and rotor acceleration are left out, so real values are lower. Field weakening is off.

## Findings

### 1. A large human catching step passes 12 rad/s at the knee, twice

- **Claim:** the stepping knee folds and then stretches faster than 12 rad/s, but torque is small at both speed peaks.
- **Value:** one young man, released from a lean of 32% of body weight. By eye:

| Moment | Speed | Torque | Kind |
|---|---:|---:|---|
| Hip swings forward, 180 ms | 7.9 rad/s | about 90 N·m | Driving |
| Hip, fastest, 210 ms | 8.5 | about 60 to 90 | Driving |
| Knee folds, fastest, 150 ms | 12.6 | near 0 | Changing over |
| Knee stretches, 265 ms | about 11 to 12 | about 35 | Driving |
| Knee stretches, fastest, 290 ms | 13.8 | near 0 | Changing over |
| Knee stopped before contact, 325 ms | about 10.5 | about 105 | **Braking** |
| Knee after contact, 385 ms | about 5 | about 110 | Braking |
| Ankle, fastest, 325 ms | 5.2 | under 15 | Driving, weak |

- **Check by hand:** the paper's power curve shows about 1,100 W of braking at 325 ms. 105 N·m × 10.5 rad/s = 1,100 W. The hip's 720 W ÷ 7.9 rad/s = 91 N·m.
- **Source:** Madigan 2006, J. Applied Biomechanics 22:186–193, [free copy](https://stacks.cdc.gov/view/cdc/185808/cdc_185808_DS1.pdf), Fig. 1 (p. 189) and Fig. 3 (p. 191).
- **Type:** measured motion, calculated torque. **Confidence:** medium. It is one trial, read by eye. The 7 Hz filter flattens short peaks, so true peaks may be higher.
- **For our robot:** by mass alone (43.5 ÷ 71.3 = 0.61) the braking torque becomes about 64 N·m and the driving torque about 21. Shorter legs would turn somewhat faster.
- **Affects:** [LEGRATIO](../../topics/LEGRATIO.md), stop board limits.

### 2. Braking the swinging knee is the hardest part, and it grows with the fall

- **Claim:** across ten young men, the largest power peak was braking the knee at the end of the swing.
- **Value:** 847 W (spread 293) at each man's largest lean. Driving the same knee took 255 W (89), driving the hip 534 W (186). At the smallest lean, 12% of body weight, the knee braked only about 200 W (by eye, Fig. 2). Mean mass 71.3 kg.
- **Source:** same paper, Table 1 (p. 189), Fig. 2 (p. 190), Methods.
- **Type:** measured motion, calculated power. **Confidence:** high for the order, medium for transfer to a robot.
- **Affects:** clamp sizing in [PACKAGE](../../topics/PACKAGE.md). Scaled by mass alone, 847 W is about 520 W.

### 3. Simulated Valkyrie: a landing needs speed at the knee, a push needs it at the ankle

- **Claim:** peaks from a learned balance program on a 137 kg robot. They are peaks of the whole run, not pairs from one instant.

| Case | Knee | Ankle pitch | Hip pitch | Hip roll |
|---|---|---|---|---|
| Limit set in the simulator | 350 N·m, 11 rad/s | 205, 11 | 350, 6.11 | 350, 6.11 |
| Dropped from 0.55 m | 350, **9.95** | 205, **11.0** | 221, 2.01 | 350, **6.11** |
| Push of 240 N·s, eight steps | 350, 5.69 | 205, **11.0** | 187, 1.47 | 350, **6.11** |
| Push of 78 N·s sideways, no step | 264, 1.09 | 117, 0.96 | 147, 0.58 | 103, 0.46 |

- **Bold equals or nears the limit.** Ankle pitch and hip roll were cut off there, so their true need is unknown.
- **Scaled to our robot by hand:** torque × 43.5 × 0.70 ÷ (137 × 1.0) = 0.222. Speed × √(1 ÷ 0.70) = 1.20. The drop becomes 0.39 m, with 78 N·m and 11.9 rad/s at the knee. The big push becomes about 64 N·s, with 6.8 rad/s at the knee and at least 13 at the ankle.
- **Source:** [arXiv 2002.02991](https://arxiv.org/pdf/2002.02991), Table V; tasks in sections on pelvis pushes and landing.
- **Type:** simulation by others. **Confidence:** medium. The paper says it used the real robot's limits. It did not run on the robot.
- **Affects:** LEGRATIO, both battery verdicts.

### 4. A small push without a step is slow

- **Claim:** as long as the feet stay put, joints turn at about 1 rad/s.
- **Value:** 0.46 to 1.09 rad/s at hip, knee and ankle pitch for a sideways change of speed of 78 ÷ 137 = 0.57 m/s. The listed ankle roll still reached 11.0.
- **Source:** as finding 3, Table V.
- **Type:** simulation by others. **Confidence:** medium.
- **Affects:** [ROBOTPACK](../../topics/ROBOTPACK.md). Our robot survives 6 to 9 N·s, or 0.14 to 0.21 m/s, without balance control. That is far below this case.

### 5. A human landing on both feet reaches 11 to 13 rad/s at the knee and 17 to 23 at the ankle

- **Claim:** speed and torque are both high, and the knee is braking.
- **Value:** drop and rebound landing on both feet, one foot on the force plate, eight healthy athletes, 84.5 kg. Torque and power are for one leg. The paper prints scaled numbers. We converted them by hand with √(9.81 ÷ 1.01) = 3.117 rad/s, 837 N·m and 2,610 W.

| Drop | Knee speed | Knee torque | Knee braking power | Ankle speed | Hip speed |
|---:|---:|---:|---:|---:|---:|
| 0.3 m | 10.6 rad/s | 177 N·m | 1,495 W | 17.1 rad/s | 5.0 rad/s |
| 0.5 m | 12.4 | 193 | 1,973 | 21.5 | 6.7 |
| 0.7 m | 12.6 | 213 | 2,231 | 23.3 | 8.4 |

- **What was reached together:** at 0.3 m, 1,495 W with at most 177 N·m needs at least 8.4 rad/s. With at most 10.6 rad/s it needs at least 141 N·m. So the pair is near 8.4 to 10.6 rad/s and 141 to 177 N·m. This uses group averages, so it is approximate.
- **Scaled to our robot:** a 0.21 m drop on both feet gives about 12.7 rad/s, 63 N·m and 640 W at each knee. A one-leg landing should be harder; it was not measured.
- **Source:** [PMC2465350](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/), Tables 2 and 3, healthy group.
- **Type:** measured motion, calculated torque. **Confidence:** medium. The page does not define the listed angular velocity. We take it as the peak. People land stiffly here because they jump again.
- **Affects:** PACKAGE. The 640 W matches its 647 W bound by coincidence, from an independent route.

### 6. A real 45 kg humanoid needed 15.5 rad/s and 286 N·m to jump onto a box

- **Claim:** this is the closest real robot to ours in mass, and it went beyond 12 rad/s.
- **Value:** knee 286 N·m, 15.5 rad/s and 1.5 kW in a 0.5 m box jump, on 72 V. Hip and ankle stayed below 200 N·m, 12 rad/s and 1.2 kW. In the plot the largest torque comes at only about 4 to 5 rad/s and the top speeds come with little torque (by eye).
- **Source:** BHR8-J1, [arXiv 2506.12314](https://arxiv.org/pdf/2506.12314), section V-B and Fig. 13, p. 7. Mass in Table I.
- **Type:** measured. Torque comes from motor current, speed from encoders. **Confidence:** high for the peaks. The paper gives no separate landing figures.
- **Affects:** LEGRATIO. Our 60 A gives about 75 N·m at 15:1, a quarter of this torque. **Torque rules out this jump before speed does.**

### 7. Simulated G1: a jump is the only published case with high driving torque at 12 rad/s

- **Claim:** the curve of highest torque against speed for hip pitch and knee together.
- **Value:** jump about 130 N·m at 12 rad/s, about 80 at 16, about 15 at 20 (by eye). The text gives peaks of 139 N·m and 20.1 rad/s. The robot file limits the knee to exactly 139 N·m and 20 rad/s, so the jump was probably cut off by its limits.
- **Scaled to our robot:** 43.5 × 0.70 ÷ (35 × 0.60) = 1.45, so about 190 N·m at 11 rad/s.
- **Source:** [arXiv 2609.22795](https://arxiv.org/pdf/2609.22795), section II-A and Fig. 3, p. 2. Limits: [maker's robot file](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/g1_description/g1_29dof_rev_1_0.urdf). Mass and leg length: [maker's page](https://www.unitree.com/g1).
- **Type:** simulation by others, takeoff only, no landing. **Confidence:** medium.
- **Affects:** LEGRATIO. The walking and stair curves belong to [walking](walking.md).

### 8. Evidence against a 12 rad/s need

- **ANYmal's own limit is 7.5 rad/s on every joint**, on a later four-legged version that climbs stairs. Source: [arXiv 2208.08373](https://arxiv.org/pdf/2208.08373), joint speed plot and text. Type: limit stated by the authors. Confidence: high.
- **An earlier ANYmal got up from a fall mostly below 6 rad/s.** It used its full 12 rad/s and 40 N·m only to run at 1.5 m/s. On the other side, fall recovery succeeded every time only after the authors relaxed the speed limit in training. Source: [arXiv 1901.08652](https://arxiv.org/pdf/1901.08652), Fig. 3 and Methods. Type: measured. Confidence: high.
- **Booster T1 recovers from pushes with a knee held to 60 N·m and 12.57 rad/s in its simulator.** On the real robot a 10 kg ball gave up to about 50 N·s, by the authors' estimate. Its actual joint speeds are not printed. Source: [arXiv 2606.27813](https://arxiv.org/pdf/2606.27813), Table II and section IV-B. Type: limits from measured motor curves. Confidence: medium.
- **RH5, 62.5 kg, has a knee of only 94 to 139°/s, or 1.6 to 2.4 rad/s.** It walks at up to 1 m/s in simulation, and stepped slowly in hardware. A 10 cm jump was solved with the knee limit raised three times, so about 4.9 to 7.3 rad/s. Source: [arXiv 2101.10591](https://arxiv.org/pdf/2101.10591), Table III and section on jumping. Type: optimisation on a model. Confidence: medium.
- **Affects:** LEGRATIO and the battery verdicts. Slow legs are workable, with modest goals.

### 9. By hand: landing speed at our knee depends on how bent it is

- **Claim:** for two equal links of 0.35 m, joint speed = falling speed ÷ (0.35 m × sin(half the knee bend)). It assumes the foot stops dead, so it is an upper estimate.

| Fall | Speed at the floor | Knee bent 0.4 rad (23°) | 0.8 rad (46°) | 1.2 rad (69°) |
|---:|---:|---:|---:|---:|
| 20 mm | 0.63 m/s | 9.1 rad/s | 4.6 | 3.2 |
| 50 mm | 0.99 | 14.2 | 7.3 | 5.0 |
| 100 mm | 1.40 | 20.1 | 10.3 | 7.1 |
| 200 mm | 1.98 | 28.5 | 14.5 | 10.0 |

- **Power in such a landing:** 75 N·m × 10 rad/s = 750 W. The winding burns 1.5 × 60² × 0.024 = 130 W. **About 620 W goes back per knee**, falling to zero as the body stops. Friction is left out.
- **Energy for a 100 mm hop on two legs:** each leg can push 75 ÷ (0.35 × sin 0.4) = 550 N at 0.8 rad. The body slows at (1,100 − 427) ÷ 43.5 = 15.5 m/s², over 1.4² ÷ (2 × 15.5) = 63 mm. That is about 43 + 27 = 70 J, or 35 J per leg before losses. The lever grows as the knee folds, so the real stop is longer.
- **Source:** link length and the 5 rad/s remark from [WHOLELEG](../../topics/WHOLELEG.md) lines 29 and 38. The sum is ours.
- **Type:** estimate. **Confidence:** medium for the trend, low for each value.
- **Affects:** stop board limits, clamp, landing pose.

## Contradictions with our pages

| Page | It says | What we found |
|---|---|---|
| `library/debates/battery-VERDICT2.md` lines 3, 45 | One top speed of 10 rad/s for job, drive and board | Fine for a cautious robot. Published big recoveries and landings pass it, so it is also a limit on what the robot may survive |
| `independent/commercial/joint/outside/boards.py` line 26 | `over=10.`, "joint too fast" after two readings | Would fire in findings 1 and 5. Suits an arm, not a recovering leg |
| `library/guesses/SECOND-2.md` lines 118, 120 | 647 W "is not ours", because moves peak at 6.3 rad/s | True for planned moves. Findings 5 and 9 give about 620 to 640 W in a landing |
| `topics/ROBOTPACK.md` line 167 | The leg never reaches 12 rad/s in a normal move | Agrees for normal moves. It must not be read as covering a stumble or a drop |
| `topics/LEGRATIO.md` line 78 | The robot's knee turns at under 4 rad/s | True for its crouches only. No push recovery or landing was behind it |
| `library/debates/battery-VERDICT.md` line 3 | 12 rad/s is invented | The number was, but it is a realistic knee speed for a large recovery. The torque joined to it is about right for driving in a large human step |
| `topics/PACKAGE.md` line 151 | `fault_velocity_error` 14 motor turns/s | That is 14 × 6.28 ÷ 15 = 5.9 rad/s of speed error at the joint. A landing with straight knees could exceed it. Not tested |

## What remains unknown

- **Logged joint speed and torque of a real humanoid in a push, trip or missed step.** Not found.
- **Peak joint speeds after a real trip.** King 2019 measured trips and prints angles and torques, but no speeds. Lifting the foot over the obstacle added up to 42° of knee bend and 1.4 N·m/kg of knee torque in the steps it compares.
- **Ankle and hip roll needs in a hard push.** The one simulation hit its limits.
- **Joint speeds in our own walking and landing runs.** The result files we searched store torque, current and energy, but no peak joint speed.
- **How large a shove our robot should survive.** This is the owner's choice, and it decides the speed.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**1. What do our own runs ask for?**
- **Why:** it replaces human and foreign-robot numbers with ours.
- **Method:** log speed and torque of every leg joint in stored walking, push and WHOLELEG landing cases. Keep driving and braking apart. Report the highest torque in each 1 rad/s band and the time spent above 10 rad/s.
- **By hand:** walking under 6 rad/s at the knee. A 50 mm drop at 0.8 rad of bend about 7.
- **Would change our minds:** driving above 30 N·m beyond 10 rad/s in walking or small pushes. Then nine cells or 12:1.
- **Load:** heavy, reruns needed. **Priority:** high.

**2. Does the stop board kill a good recovery?**
- **Why:** a false trip in a save causes the fall.
- **Method:** feed the knee path of finding 1, scaled, through the board's program. Try the flat limit at 10, 15 and 20 rad/s, then plant a runaway joint.
- **By hand:** 10 trips on both swings. 20 does not. A runaway passes from 10 to 20 rad/s in about 40 ms, at (75 N·m) ÷ (0.31 kg·m²) = 240 rad/s². The other rules should act first.
- **Would change our minds:** a runaway caught only by the flat limit.
- **Load:** light. **Priority:** high.

**3. How big a shove fits under 10 rad/s?**
- **Why:** it turns a speed limit into a promise the owner can judge.
- **Method:** a stepping controller on the 43.5 kg robot, pushes from 5 to 65 N·s, joint speed limits of 8, 10, 12 and 15 rad/s.
- **By hand:** without a step, about 1 rad/s. Near 64 N·s, ankles want 13 or more.
- **Would change our minds:** no loss at 8 rad/s, or a clear loss at 10 for pushes under 20 N·s.
- **Load:** heavy. **Priority:** medium.

**4. Open motion data**
- **Why:** free recorded motion of a G1-shaped body, including jumps and falls.
- **Method:** differentiate the joint angles of the LAFAN1 files refitted to the G1, `jumps1` and `fallAndGetUp`. Report speed only: the files hold no torque.
- **By hand:** knee peaks of 10 to 15 rad/s.
- **Would change our minds:** falls and jumps all below 9 rad/s.
- **Load:** light. **Priority:** medium. The licence is non-commercial and forbids changed copies, according to a search result. Read it first.

**5. Landing energy on the bench**
- **Why:** it tests the clamp with a real fast knee.
- **Method:** simulate first. Later, a guarded rig with a falling weight, nobody near, brake and end stops fitted.
- **By hand:** about 620 W at the start, up to 35 J per leg.
- **Would change our minds:** more than 50 J in one clamp.
- **Load:** heavy, then hardware. **Priority:** low until a joint exists.

## Sources

**Opened**

| Source | What we read |
|---|---|
| Madigan 2006 (CDC copy) | Methods, Table 1, Figs. 1 to 3 |
| arXiv 2002.02991, Valkyrie | Push and landing sections, Tables II to V |
| PMC2465350, drop jumps landing on both feet | Tables 2 and 3 and the methods, through a page reader |
| arXiv 2506.12314, BHR8-J1 | Section V, Fig. 13 |
| arXiv 2609.22795, G1 tasks | Section II-A, Fig. 3 |
| Unitree G1 robot file and product page | Leg limits; mass, leg length |
| arXiv 1901.08652, ANYmal | Fast running, fall recovery, Fig. 3 |
| arXiv 2208.08373, ANYmal | Joint speed limit only |
| arXiv 2606.27813, Booster T1 | Table II, push test |
| arXiv 2101.10591, RH5 | Tables I to III, jumping |
| King 2019, [PMC6558741](https://pmc.ncbi.nlm.nih.gov/articles/PMC6558741/) | Text, through a page reader. Figures not seen |
| arXiv 2104.09025, MIT Humanoid | Actuator table: knee 136 N·m, 22.5 rad/s. Its flips are simulated, with no joint speeds in the text |
| [ISB 2005 abstract 109](https://media.isbweb.org/images/conf/2005/abstracts/0109.pdf) | Torque trends only, no speeds |
| arXiv 2511.18509, SafeFall | Fall torques in simulation, no joint speeds |
| arXiv 2302.09450, Cassie jumps | No joint speed or torque figures found in the part read |
| arXiv 2104.14534, iCub push recovery | Commanded speed bounded to ±180°/s (3.1 rad/s). Simulation, no measured peaks. Skimmed |
| LAFAN1 file list for the G1 | File names only. No stumble file in the part shown |

**Could not open**

- Madigan and Lloyd 2005, on peak joint speeds in catching steps: the journal site did not resolve. Another site's abstract has no numbers. **This is the best paper to get next.**
- University of Michigan trip data, 16 people: refused access. A search result says it holds joint angles and knee and ankle torques.
- Human push recovery torques (BIRO16_0271, Tübingen): no answer from the site.
- PeerJ 19490, drop jumps from 0.3 to 0.6 m: timed out, then refused.
- arXiv 2508.08241, BeyondMimic: file too large for the reader.
- WALK-MAN lower body, ICRA 2016: only search results seen.

**How we searched for real-robot data:** about 20 web searches joining push recovery, stumble, trip, missed step, landing and hop with joint velocity, rad/s, torque and hardware. We named Atlas, Digit, Cassie, Valkyrie, TORO, WALK-MAN, Kangaroo, TOCABI, JAXON, LOLA, ANYmal and the Unitree robots.
