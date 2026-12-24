# How a robot knows that a foot carries weight

> **Read with [REPORT](REPORT.md) and [SECOND](SECOND.md), which win where they differ.** Sole load cells are a later step, not a condition for the first version.

**Use three things we already have, and add one cheap sensor per sole before trusting "both feet down".**

1. **On healthy legs, estimate the load from knee torque, and check it against the plan and the pose.** By hand, this tells "about half the weight" from "none" on our robot. It cannot replace the plan alone: in one published test a simple torque threshold did worse than the walking clock.
2. **On a stopped leg this fails.** A stopped drive reports zero torque while its closed brake carries the load. A leg without supply reports nothing. That is exactly when our stop rule asks "are both feet down?".
3. **So measure the load in the sole.** Our candidate is four bought load cells per foot, about $28 in cells, powered separately from the leg's motor supply.
4. **A plain switch shows touch, not weight.** It is a good landing signal and a poor "safe to stand" signal.

**A first slow walk on a flat floor under a support can do without the sole sensor.** Our simulated robot walks with no contact check at all: 22 of 24 finished. The case for the sensor rests on uneven floors and on the stop logic, not on that walk.

Project numbers are simulation or hand estimates. Nothing was built or measured. Written 2026-12-23.

## Terms

- **Load:** the push between one foot and the floor, in newtons. The whole robot weighs 427 N ([STEPPING](../../../topics/STEPPING.md), line 228).
- **Load cell:** a metal bar that bends slightly, with gauges that turn the bend into a voltage.
- **FSR:** force-sensing resistor, a thin film whose resistance falls when pressed.
- **Six-axis sensor:** measures push and twist in all directions, usually built into the ankle.
- **False "down":** the robot believes a foot carries, and it does not. **False "air"** is the reverse.
- **Momentum observer:** a program that compares expected and actual motion of the legs. The difference is an outside push.
- **Threshold:** the value above which the program says "yes".

## The methods compared

| Method | What it really tells | Speed | Main false reading | Cost we could read | On a stopped or unpowered leg |
|---|---|---|---|---|---|
| The plan's clock (today) | Where the foot should be | none | Floor higher or lower than planned | $0 | Wrong if the leg stopped in the air |
| Pose: joint angles and tilt | Sole height, to a few mm | one cycle | Touching without load looks the same | $0 | Works if the stop board still reports the angle |
| Motor torque, simple threshold | Load, if the knee is bent | 31 ms in one test (finding 3) | Friction, leg motion, straight knee | $0 | **No** |
| Motor torque with a motion model and the plan | Touch and load | 4 to 5 ms in one test (finding 4) | Model errors, heavy legs | $0 plus work | **No** |
| Switch | Touch above a few newtons | 3 ms (finding 3) | Stuck, bent, dirt, edge contact | Not verified | Yes, if fed separately |
| FSR film | Rough load, small range | 1 to 2 ms rise | Drift, uneven pressing, part spread | Not verified | Yes, if fed separately |
| Four load cells | Load and where it acts | Set by the converter | Zero drift, screws, stops touching | $7 a cell | Yes, if fed separately |
| Six-axis sensor | Everything | Not checked | Offset, overload | Thousands of dollars (listing seen in search only) | Yes, if fed separately |

## What it would change in our design

### 1. Replace "foot down" by three states

All values are **design decisions, no reference**. They come from the hand sums below. Card A or D should correct them.

| State | Enter | Leave | May be used for |
|---|---|---|---|
| AIR | load under 35 N for 50 ms | load over 50 N | Checking that the sensor reads near zero |
| TOUCH | load over 50 N | under 35 N | Stop lowering the foot |
| CARRIES | over 107 N (a quarter of the weight) for 100 ms | under 60 N | Moving weight onto it; "settled" |

A quarter is a compromise. Half (214 N) is what a centred robot shows, and the torque estimate can be wrong by tens of newtons there.

### 2. Make the two mistakes cost different things

- **A false "down" is the dangerous one.** It lets the program shift weight onto air, or lock a robot that stands on one foot. When everything braked with a foot in the air, 34 of 39 simulated robots fell. With both feet on the floor it was 11 of 37 ([ROBOTSTOP](../../../topics/ROBOTSTOP.md), "At the moment of the stop").
- **A false "air" mostly costs time.** The robot keeps balancing and raises the alarm after 3 s.
- **So "settled" needs two agreeing witnesses for each foot, and an alarm needs only one.** Witnesses: sole load, torque estimate, pose with plan. Clock and pose count as one, because the pose follows the clock.
- **Contact is necessary, not sufficient.** Those 11 of 37 robots fell with both feet down, because the weight was still moving. Keep "weight centred" and "body still" as separate conditions.

### 3. Gate the walk

- Do not raise a foot's planned share of the weight until it says TOUCH, and do not lift the other foot until it says CARRIES.
- If the foot has not landed when the plan ends, pause the plan and lower it slowly, with a limit on time and depth. Then go back. *Not simulated: card B.*
- If it lands early, stop lowering it. Do not push it on to the planned height.

### 4. Add a sole sensor in this form

- **Four bar load cells per foot, one near each corner,** as on a published small humanoid (finding 7).
- **Feed and read it from the stop board side (24 V, then 3.3 V), not from the leg's motor branch.** Otherwise a branch cut takes the witness with it. We have not checked for free pins. The small processor is already too small ([STOPBOARD](../../../topics/STOPBOARD.md), line 79).
- **Solid stops must take over above the rating.** The 50 kg cell allows 60 kg, or 589 N. Our hardest simulated push on one foot was 490 N, and it can land on one corner. That leaves 1.2 times.
- **Keep it stiff.** Our walk needs 20 kN/m or more at each corner. If sole and floor give 30, the sensor must be at least 1 / (1/20 - 1/30) = **60 kN/m per corner**. The maker's page gives no deflection. Measure it (card D).
- **Test it on every step, for free.** A lifted foot must read near 0. The standing foot must then read near 427 N. While the robot stands still, both must add up to 427 N. A failed check ends the walk; it does not lock the brakes.
- **The adding-up check fails when a rope or a person carries part of the weight.** That is also a use: upright with both feet near 0 means the robot hangs. Do not use it as permission to unlock anything.

### 5. What we would not do

- **Not a six-axis sensor first.** It answers more than we ask. The listings we saw, only in search results, were thousands of dollars.
- **Not FSR film as the load witness.** Its maker says it is not for precision, and the common part ends at 20 N.
- **Not one switch per foot as the "settled" signal.** Three newtons of touch would satisfy it.
- **No foot signal in the hardware lock chain.** A worn sole must never close or hold off a brake by itself.

## Hand sums

**1. What does the knee feel?** Hip to ankle is 0.66 m in the plan (`stepping/__init__.py`, `height=0.66`), thigh and shin are 0.35 m each. Half the knee angle is acos(0.66 / 0.70) = 19.5°. The knee is 0.35 × sin 19.5° = 0.117 m ahead of the ankle, with the hip taken as straight above the ankle. The floor pushes 0.03 m ahead of the ankle. The lever is 0.087 m. Full weight: 427 × 0.087 = **37 N·m**. The separate [code review](../../code-studies/robotstop.md) uses 36 N·m (line 79).

**2. How wrong can friction make it?** At rest we do not know which way friction pushes. Our model has 0.61 N·m fixed plus 11.9% of the load, and up to 1.5 times that on a bad joint (`stepping/__init__.py`, `TWO` and `SPREAD`). The error at the foot is friction / 0.087 m.

| True load on the foot | Knee torque | Friction, bad joint | Error in load |
|---:|---:|---:|---:|
| 0 N | 0 N·m | 0.9 N·m | ±11 N |
| 107 N (quarter) | 9.3 N·m | 2.6 N·m | ±30 N |
| 214 N (half) | 18.6 N·m | 4.2 N·m | ±49 N |
| 427 N (all) | 37 N·m | 7.5 N·m | ±87 N |

- **A lifted leg also accelerates.** Lifting 40 mm turns the knee 0.29 rad in 0.38 s. The peak is about 5.8 × 0.29 / 0.38² = 11 rad/s². Times 0.12 kg·m² of rotor felt at the joint ([LEGRATIO](../../../topics/LEGRATIO.md), 15:1 row) that is 1.3 N·m, or 15 N, if the program does not subtract it.
- So 11 + 15 = 26 N can appear on a foot in the air. That is why AIR ends above it, at 35 N, and TOUCH starts at 50 N.
- **Left out:** torque scale (3%), errors in leg weight, sideways push and cable drag.
- **A straight knee is blind.** The lever is zero where 0.35 × sin(half angle) = 0.03 m, at a knee angle of about 10°.
- **The hip and ankle help little.** Ankle torque depends on where the push acts, not only on how large it is. It can be zero under full load.

**3. Can the other leg tell us about a dead one?** Yes, coarsely, and only while the robot stands still with nobody holding it. Dead-leg load = 427 N minus the healthy leg's load.

- Dead leg carries half: 427 - (214 ± 49) = 164 to 262 N.
- Dead leg carries nothing: 427 - (427 ± 87) = at most 87 N.
- The two do not overlap. **A quarter against none does overlap:** 107 ± 68 N reaches down to 39 N.
- A support rope that carries 90 N shifts the answer by 90 N. Our first tests all use a support, so this witness is weakest there.

**4. Can the pose tell load?** No. Half the weight presses four corners of 20 kN/m by 214 / 80,000 = 2.7 mm. A 3 mrad zero error in one hip already moves the foot 0.66 × 0.003 = 2.0 mm, and there are three such joints per leg, plus gear play.

**5. Cell drift.** The maker gives 5 g per °C on zero. Four cells and 30 °C: 600 g, or 5.9 N if all drift the same way. That is small against 107 N. A new zero each time the foot is in the air removes most of it.

**6. How many landings?** One step takes 1.87 s, so each foot lands every 3.74 s: about 960 times an hour. Ten thousand landings are only 10 hours of walking.

## Findings

**1. A simple motor-torque threshold can be worse than the clock.**
- Value: on Mini Cheetah, share of time judged correctly for threshold / clock / trained network: 71.3 / 85.1 / 98.2% on concrete, 82.1 / 91.6 / 97.8% on grass, 81.8 / 83.6 / 97.1% in a forest. The threshold said "down" wrongly 27 to 37% of the time, the network 1.5 to 2.8%.
- Conditions: a small quadruped. The torque was the *command*, not a measured current. The reference labels came from foot height in recorded data, not from a force plate.
- Source: [arXiv 2106.15713](https://ar5iv.labs.arxiv.org/html/2106.15713), section 5.2, Table 2.
- Type: measured. Confidence: medium. The labels favour methods that use leg motion.
- Affects: this page's advice; topics/STEPPING.md.

**2. On a heavy biped, the clock was right only 70% of the time, and the best estimate 77%.**
- Value: 77.12% with momentum observers, 70.15% for the planned contact sequence. In simulation with little noise: 98.44%.
- Conditions: 150 kg walking exoskeleton without a person, about 12 s, measured joint torque, labels by hand from video.
- Source: [arXiv 2412.03462v2](https://arxiv.org/pdf/2412.03462v2), section IV-A and IV-B, Fig. 6.
- Type: measured. Confidence: medium. One short run, and the authors name label errors.
- Affects: topics/ROBOTSTOP.md and topics/STEPPING.md, which use the clock. It also warns that 98% in simulation can become 77% on the machine.
- The same paper explains why quadruped methods may not carry over: they assume legs much lighter than the body.

**3. A light switch in the foot beat motor current by ten times in delay.**
- Value: a 10 g optical switch triggers at 3 N within 3 ms. Motor current needed about 31 ms at the threshold that gave no false alarms. A lower threshold gave repeated false alarms when leg length or stiffness changed.
- Conditions: drop tests of one 9:1 leg on a stand, compared with a force sensor.
- Source: [arXiv 1910.00093](https://arxiv.org/pdf/1910.00093), section II-B and "Contact sensor validation", Fig. 8.
- Type: measured by the designers of the switch. Confidence: medium to high.
- Affects: library/specs/robot-stop-logic.md. **For us 31 ms is not the problem:** settling takes seconds, and the lean grows by e^(0.031 / 0.36) = 1.09 in that time. Truth matters more than speed.

**4. With a motion model and the gait plan, joint torque alone reached 99.3% and 4 to 5 ms.**
- Conditions: MIT Cheetah 3, trotting, including unexpected contacts.
- Source: [MIT repository entry](https://dspace.mit.edu/handle/1721.1/120350), abstract. The full text refused access, so we do not know how "accuracy" was scored.
- Type: measured on hardware, but we read only the authors' summary. Confidence: medium.
- Affects: point 1 at the top. It is the strongest evidence *against* needing a foot sensor on healthy legs. We did not compare its gears and leg weight with ours. Finding 2 says that leg weight matters.

**5. A stopped moteus drive reports zero torque, whatever the leg carries.**
- Value: `torque_Nm` is set to 0 in the modes stopped, fault, calibrating and enabling. With `timeout_mode` 0 also after a time-out.
- Source: `independent/commercial/vendor/moteus/fw/bldc_servo_control.h`, lines 529 to 549 and 620.
- Type: code reading. Confidence: high.
- Our step from there: with the brake closed even a *running* drive may read near zero, because the brake holds the load. A reset or unpowered drive does not answer.
- Affects: topics/ROBOTSTOP.md, rule 3; library/specs/robot-stop-logic.md, SETTLE.

**6. In our own simulation "both feet down" is a clock, not a finding.**
- Value: the "close all brakes" timer starts when the plan's speed is zero. It reads no contact force and no foot height. The walking program moves load to a foot by the plan's load column.
- Source: `independent/commercial/studies/robotstop/plant.cpp`, line 38; `studies/stepping/walk.hpp`, lines 79 to 80 and 110; also [stepping code study](../../code-studies/stepping.md), line 96.
- Type: code reading. Confidence: high.
- Consequence: a leg locked in the air would still count as "both feet down" there. The published row that uses this timer had standing robots, so its result is not touched.
- Affects: topics/ROBOTSTOP.md, "What this does not show".

**7. Load cells in the sole beat film sensors by hundreds of times on a small humanoid.**
- Value: mean error in total load 0.022 to 0.023 N for four 50 N load cells per shoe. The robot's own four film sensors per foot had 9.4 to 10.9 N, and 4.5 to 6.7 N after calibration. Error in the position of the push: 1.5 to 1.8 mm against 8.6 to 12.8 mm, both calibrated.
- Cost and weight: parts under $30 and 135 g per shoe. Rate up to 80 Hz.
- Conditions: NAO robot, known weights. Not a walking endurance test.
- Source: [arXiv 2104.06618](https://ar5iv.labs.arxiv.org/html/2104.06618), sections II-B and III-D, Table II.
- Type: measured by the designers. Confidence: medium to high. Our loads are about ten times larger.
- Affects: choice of sole sensor. 80 Hz is one reading in 12.5 ms, enough for CARRIES.

**8. Film sensors are wrong for our loads, by their maker's own words.**
- Value: "not suitable for precision measurements"; force accuracy about ±5 to ±25%; part to part ±15 to ±25%; life over 10 million presses; rise 1 to 2 ms. The common 400 series covers 0.2 to 20 N.
- Source: Interlink FSR Integration Guide, overview, integration note 1 and parameter table (`docs/datasheets/library/adafruit_fsrguide.pdf`); [400 series page](https://www.interlinkelectronics.com/fsr-400-series).
- Type: maker's specification. Confidence: high.
- For scale: a quarter of our weight is 107 N on one foot, five times the 400 series range. As a yes/no touch sensor behind a soft pad it can work; a small quadruped [did that](https://arxiv.org/pdf/2503.01102) (section VI, one foot, shown with a lamp).
- Affects: parts choice.

**9. Load sensors in feet need repeated zeroing.**
- Value: temperature, screw tension and bent mounts shift the reading, so manual calibration must be repeated often. No drift figure is given.
- Source: [arXiv 2202.13064v2](https://arxiv.org/pdf/2202.13064v2), section I.
- Type: authors' experience. Confidence: medium.
- Affects: the self-check on every step.

**10. A 50 kg bar cell costs $7.**
- Value: 50 kg rating, 60 kg maximum, zero shift 5 g/°C, creep 50 g/hour, zero offset up to ±750 g. No stiffness and no life given.
- Source: [Phidgets 3135](https://www.phidgets.com/?prodid=226), read 2026-12-23.
- Type: maker's specification. Confidence: high for price and rating. **Unknown for impact life.**
- Affects: cost. Eight cells are $56. Converter, plates, stops, cable and sealing are not priced.

**11. "Foot sensors break" is repeated everywhere and hardly ever counted.**
- Value: three independent groups give wear or impact damage as the reason to avoid them, without a rate: HyQ, 85 kg ([Camurri and others](https://iit-dlslab.github.io/papers/camurri17ral.pdf), abstract), the biped of finding 2 (section I) and a 2026 encoder-only study ([arXiv 2606.05501](https://arxiv.org/html/2606.05501), introduction). A 2026 pressure-insole paper says durability was not evaluated ([arXiv 2609.28959](https://arxiv.org/html/2609.28959), limitations).
- The only count we found is medical: heel switches failed in 9 of 32 subjects, cited in [PMC2768796](https://pmc.ncbi.nlm.nih.gov/articles/PMC2768796), introduction. The same text lists broken cables, wrong position in the shoe, several triggers per step and missed steps.
- Type: user reports. Confidence: high that it is a common worry, low for any rate. We searched for wear, breakage, replacement and hours of walking, in robots and in drop-foot stimulators.
- Affects: assume the sensor will fail, and design the check first.

**12. Robots on sale and open designs go both ways.**
- Unitree's quadruped message has `foot_force` and `foot_force_est`, a measured and an estimated value. The message for its humanoids has no foot-force field. ([Go2](https://raw.githubusercontent.com/unitreerobotics/unitree_sdk2/main/include/unitree/idl/go2/LowState_.hpp), [humanoid](https://raw.githubusercontent.com/unitreerobotics/unitree_sdk2/main/include/unitree/idl/hg/LowState_.hpp) headers.) Which models fill the first field is unverified.
- Spot reports contact as yes, no or unknown per foot, with no force. How it knows is not stated. ([robot_state.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/robot_state.proto))
- Open Duck Mini, a small open biped, reads one switch per foot, without filtering. ([code](https://raw.githubusercontent.com/apirrone/Open_Duck_Mini_Runtime/v2/mini_bdx_runtime/mini_bdx_runtime/feet_contacts.py), [assembly guide](https://raw.githubusercontent.com/apirrone/Open_Duck_Mini/refs/heads/v2/docs/assembly_guide.md))
- Type: code reading. Confidence: high for the files. A missing field does not prove a missing sensor.

**13. A 68 kg humanoid walks without force sensors, but its makers added floor sensors in the feet.**
- Value: SURENA IV has no force/torque sensors. Four feelers per foot see the floor from 1.5 cm away. Without them the swing foot was off by about 7 cm, from bending and clearance. With them it stepped onto unknown obstacles of 1 cm and slopes of 3°.
- Source: [arXiv 2108.13515](https://ar5iv.labs.arxiv.org/html/2108.13515), section III.
- Type: measured by the makers. Confidence: medium.
- Affects: topics/STEPPING.md. Our plan lifts the foot 40 mm and assumes a perfectly known floor. This is the best evidence that the clock alone will not survive real hardware.

**14. Soft floors break simple thresholds.**
- Value: on foam of 2,400 N/m, a 90 kg quadruped's contact became a matter of degree. Near the threshold the answer flickered. A higher threshold removed that error and lost useful support time.
- Source: [arXiv 2101.02279](https://ar5iv.labs.arxiv.org/html/2101.02279), section IV.
- Type: measured. Confidence: high.
- Affects: use separate "enter" and "leave" values and a hold time, as above. Two values instead of one cut position drift from 1.79 to 0.75 cm per metre in a trot, with no gain in a crawl (Camurri, Table I). **Our walk is slow, so expect less gain.**

**15. For trusting a foot, a high threshold is better than a low one.**
- Value: of 10, 40, 100, 200 and 400 N, 200 N gave the smallest position error for a simulated humanoid. 400 N erased the time on two feet and was worse.
- Source: [arXiv 1709.07472](https://ar5iv.labs.arxiv.org/html/1709.07472), section V-B, Fig. 2.
- Type: simulation by others. Confidence: medium. The robot's mass is not given.
- Affects: our split between TOUCH (50 N) and CARRIES (107 N).

**16. Load is still not grip.**
- Value: on slippery floors a load threshold misjudged unstable contact far more often: 64 to 93% right, against 94 to 98% for stable contact.
- Source: [arXiv 2208.00278](https://ar5iv.labs.arxiv.org/html/2208.00278), Table 1.
- Type: simulation by others. Confidence: medium.
- Affects: "CARRIES" must not be read as "will not slip".

## Evidence against our own advice

- **The sensor may not be needed for a first walk.** 22 of 24 simulated robots finished without it, and findings 4 and 12 show machines that estimate contact. We therefore do not make it a condition for the first supported steps.
- **Every sensor adds ways to be wrong.** The cable crosses two ankle joints. An unchecked sole sensor is worse than none, because the program would believe it.
- **Better contact detection does not always give a better robot.** In finding 11's encoder-only study, more accurate labels did not lead to better position tracking.
- **It would not have saved the worst case.** When a whole leg is cut in mid swing, no program can lower it. The sensor only makes the robot say so, instead of calling itself settled.
- **The friction numbers are guesses.** With half our friction the knee estimate may be good enough for everything except stopped legs.

## Contradictions with our pages

| File, line | It says | What we found |
|---|---|---|
| `topics/ROBOTSTOP.md`, 29 | "Both feet down?" as if the robot knows | In the simulation the plan's clock answers (finding 6). The page should say so |
| `topics/ROBOTSTOP.md`, 263 to 264 | Lists what was not tried | Missing: a wrong or absent "foot down" was never tried |
| `library/specs/robot-stop-logic.md`, 31 and 166 | SETTLE ends when both feet are down and still | No signal, value or source is named for "down". The table above is a proposal |
| `library/specs/robot-stop-logic.md`, 175 | A leg locked in the air never settles | True only with a real contact signal. By the simulation's clock it would settle |
| `library/specs/robot-stop-logic.md`, 272 (test 3) | Tests joint names and a silent leg | Add a false "down", a false "air" and a dead foot signal |
| `topics/STEPPING.md`, 37 | "When it lands, its place is measured" | It is measured when the plan says it starts to carry (`walk.hpp`, 79 to 80) |

Finding 6 agrees with `library/code-studies/stepping.md`, line 96.

## What remains unknown

- **The friction of the chosen gear,** which sets the error of the knee estimate. No figure is published for it ([LEGRATIO](../../../topics/LEGRATIO.md), line 244).
- **How far off a real floor may be** before the clock-driven walk falls. Never tried here.
- **Life and stiffness of cheap load cells under walking impacts.** Not in the pages we read.
- **Prices of a suitable switch and of a six-axis sensor.** A six-axis unit of 500 to 1,400 N was listed at $4,580 to $8,235 in search results. We could not open those pages: unverified.
- **Whether a fall on a bent foot overloads a cell** in spite of solid stops.
- **Free pins and a place for the converter** on the stop board.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Does the knee estimate work on our own runs?**
- Why: it decides whether healthy legs need a sensor.
- Method: from saved or repeated stepping traces, work out foot load from joint angles and the drives' torque, and compare it with the simulator's floor force. Give false "down" and false "air" at 25, 50 and 107 N.
- Expected by hand: within 26 N in the air, 49 N at half load, 87 N at full load.
- Would change our minds: more than 50 N on a lifted foot, or more than 1% false CARRIES.
- Load: light if traces are saved, else heavy. Priority: high.

**B. What if the floor is not where the plan thinks?**
- Why: this is the main case for any contact signal.
- Method: 24 robots. Floor under one landing 5, 10 and 20 mm too high or too low. Compare the clock alone with the gate of section 3, using true contact, then card A's estimate.
- Expected by hand: the feet are 180 mm apart, so a 10 mm error makes a stiff robot lean by 10 / 180 = 0.056 rad, or 3.2°. That moves the weight centre, 0.71 m up, by about 40 mm. The sole reaches only 35 to 45 mm to each side. So we expect the clock alone to lose many robots at 10 mm and nearly all at 20 mm. A controller that bends the legs may do better.
- Would change our minds: the clock alone finishes 20 of 24 at 10 mm. Then the walk needs no gate.
- Load: heavy. Priority: high.

**C. What does a false foot signal cost in a stop?**
- Why: it sets how many witnesses "settled" needs.
- Method: ROBOTSTOP's stepping robots. Feed SETTLE a false "down", a false "air" and a stuck signal. Include a leg cut in mid swing, and a lock after "settled".
- Expected by hand: false "down" with a lock is near 34 of 39 falls. False "air" is near the normal 2 of 76, with an alarm.
- Would change our minds: false "air" also fells robots. Then two witnesses are too strict.
- Load: heavy. Priority: high.

**D. One sole on a scale.**
- Why: cheapest test of drift, stiffness and life. No motor is needed.
- Method: one foot plate with four cells on a floor scale. Put known weights in the middle and on each corner, cold and warm. Measure how far it sinks. Then 10,000 presses by a slow machine behind a guard, and repeat.
- Expected by hand: under 6 N of drift over 30 °C. At 60 kN/m a corner sinks 107 / 60,000 = 1.8 mm under a quarter of the weight.
- Would change our minds: more than 20 N of shift after 10,000 presses, or under 60 kN/m per corner.
- Load: hardware, unpowered. Priority: medium, before the first free steps.

**E. Read the estimate on the first guarded joint.**
- Why: it replaces the guessed friction in hand sum 2.
- Method: during the planned bench day, hold known weights after a rise and after a fall. Compare reported torque with the known torque. Repeat with the brake closed.
- Expected by hand: up to 0.61 + 0.119 × 17.3 = 2.7 N·m of error either way at 17.3 N·m. Zero torque from a stopped drive.
- Would change our minds: an error above 4 N·m.
- Load: hardware, under the bench day's own rules. Priority: medium.

## Sources

**Read directly as text**
- [arXiv 1910.00093](https://arxiv.org/pdf/1910.00093), open legged robot Solo: foot switch and its test.
- [arXiv 2412.03462v2](https://arxiv.org/pdf/2412.03462v2), biped momentum observers: introduction, related work, results, conclusion.
- [Camurri and others 2017](https://iit-dlslab.github.io/papers/camurri17ral.pdf): abstract, related work, Table I, 50 N baseline.
- [arXiv 2202.13064v2](https://arxiv.org/pdf/2202.13064v2), self-calibrating shoes: introduction.
- [arXiv 2503.01102](https://arxiv.org/pdf/2503.01102), film sensor on a small quadruped: contact section and conclusion.
- Interlink FSR Integration Guide, local copy: overview, notes, parameter table.
- Project code and vendor code: files and lines given above.

**Read through a page reader that answers questions, so check a figure before relying on it**
- [arXiv 2106.15713](https://ar5iv.labs.arxiv.org/html/2106.15713), [2104.06618](https://ar5iv.labs.arxiv.org/html/2104.06618), [2101.02279](https://ar5iv.labs.arxiv.org/html/2101.02279), [1709.07472](https://ar5iv.labs.arxiv.org/html/1709.07472), [2208.00278](https://ar5iv.labs.arxiv.org/html/2208.00278), [2108.13515](https://ar5iv.labs.arxiv.org/html/2108.13515), [2609.28959](https://arxiv.org/html/2609.28959), [2606.05501](https://arxiv.org/html/2606.05501): the sections named in the findings.
- [PMC2768796](https://pmc.ncbi.nlm.nih.gov/articles/PMC2768796): heel switches, introduction.
- [MIT repository entry](https://dspace.mit.edu/handle/1721.1/120350): abstract only.
- [Phidgets 3135](https://www.phidgets.com/?prodid=226), [Interlink 400 series](https://www.interlinkelectronics.com/fsr-400-series): product pages.
- Unitree, Spot and Open Duck files linked in finding 12.
- Read but not used as findings: [arXiv 2411.12047v2](https://arxiv.org/html/2411.12047v2) (load estimate on a small quadruped, 6.7 N error on a force plate; it uses cameras and foot contact sensors too), [2611.27061](https://arxiv.org/html/2611.27061) (3 and 9 ms delay, simulation only), [2611.38538](https://arxiv.org/html/2611.38538) (estimates pushes on a humanoid, not foot load), [2608.00500](https://arxiv.org/html/2608.00500) (does not say how contact is sensed), [2303.00538](https://ar5iv.labs.arxiv.org/html/2303.00538) (motion sensor in the foot, no accuracy in per cent), [2602.17393](https://arxiv.org/html/2602.17393v2) (torque threshold, value not given), [2605.21863](https://arxiv.org/html/2605.21863) (reports position error only), [2510.10843](https://arxiv.org/pdf/2510.10843) (contact force from torque on a two-joint leg fixed to a bench).

**Could not open**
- Full text of the MIT paper (refused), ETH's 2016 contact paper and its sensor-foot paper (only a title page came back).
- A UCLA paper on a push-button foot sensor (redirect not followed), a 2026 survey of foot sensing (sign-in), a Munich thesis on a walking robot (blocked).
- The Omron D2F switch sheet and NAO's sensor page (no answer), and the six-axis price pages (refused).
