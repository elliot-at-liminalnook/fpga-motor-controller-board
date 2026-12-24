# What walking, stairs, squats and getting up ask of each leg joint

> **Partly overtaken, 2026-12-23.** [REPORT](REPORT.md) and [SECOND](SECOND.md) override this page. The stair range is 58 to 94 N·m, knee speed room is -3 to +13%, and the list goes beside the 12 rad/s line, not in its place.

**High speed and high torque hardly ever come together in ordinary leg work.** The knee is loaded hard while it turns at 0 to 3 rad/s. It turns fast, at 6 to 11 rad/s, while the foot is in the air and the torque is a third or less.

**Our planning point, 34.6 N·m at 12 rad/s, is the wrong shape.** It is too fast for the torque and too weak for the load. For a 43.5 kg robot, plan with two kinds of point instead:

| Joint | Carrying the body | Swinging the leg |
|---|---|---|
| Knee | 70 to 95 N·m at 0 to 3 rad/s | 20 to 25 N·m at 9 to 11 rad/s |
| Hip pitch | 45 to 85 N·m at 0 to 2.5 rad/s | about 20 N·m at 3 to 5 rad/s |
| Hip roll | 50 to 95 N·m at 0 to 1 rad/s | small |
| Ankle pitch | 45 to 85 N·m at 0 to 2.5 rad/s | under 10 N·m at up to 13 rad/s |

These are our estimates, scaled by weight from findings 1, 2, 4 and 5 and from our own walking simulation. They cover slow robot walking, brisk human walking, a steep climb and 15 cm stairs. They leave out running, jumping and falls.

**The best single source is a real robot on real stairs.** Adam Lite (1.6 m, 60 kg) published torque against speed for five joints of each leg while climbing 15 cm steps. Its knee reached 129 N·m at about 0.5 rad/s, and 11.2 rad/s at under 30 N·m.

**Nobody we found has published such pairs from hardware for a robot of 1.2 to 1.5 m and 35 to 55 kg.** The nearest are a simulated Unitree G1 with torque and speed together, and real robots with only one of the two.

Written 2026-12-23. Reading and hand arithmetic only. Nothing here was measured by us. "Read by eye" means taken from a printed graph, good to about 10 to 20%.

**Terms**
- **Pair:** torque and speed at the same instant.
- **Stance / swing:** the foot is on the ground / in the air.
- **N·m/kg:** joint torque divided by body mass. Multiply by 43.5 for our robot.
- **RMS:** the kind of average that sets motor heat.
- **Pitch / roll:** forward and back / sideways.

## What it would change in our design

1. **Replace the one speed of 12 rad/s with a list of pairs.** The table above is a first version.
2. **"Does the leg stay below 9 rad/s?" is the wrong test for eight cells.** A real 30 kg class robot swings its knee at 8 to 9 rad/s while walking at only 0.6 m/s. What counts is the torque at that speed, and it is small. By hand, eight cells still pass at the knee, narrowly (sum A).
3. **Torque is the real gap.** One 15 cm stair, climbed the way Adam Lite did, scales to about 94 N·m at our knee. [Choice](choice.md) puts our joint at about 63 on a bad day. More cells do not help.
4. **Look at hip roll before buying.** It hardly moves but carries the body sideways at every step. On Adam Lite its RMS torque was higher than the knee's. Human tables often leave it out.
5. **Do not size robot walking from human knees.** Robots walk with bent knees. The real Duke Humanoid and our simulation both need about 1.7 N·m/kg at the knee. A person walking fast needs 0.85.

## Findings

### 1. A real robot on stairs: torque and speed together

**Claim.** The knee's hardest work is nearly still. Its fastest motion carries little torque.

Adam Lite, 1.6 m, about 60 kg, 15 cm steps. The ranges are printed in the figure. The pairs are read by eye.

| Joint, left leg | Torque range | Speed range | At the highest torque | At high speed |
|---|---:|---:|---|---|
| Knee | -129.4 to 46.1 N·m | -7.5 to 11.2 rad/s | 129 N·m at about 0.5 rad/s; 105 at 2 to 3 | 35 at 8; under 30 at 10 |
| Hip pitch | -33.1 to 61.9 | -4.4 to 3.2 | 62 near 0 to 1 | about 25 at 3 |
| Hip roll | -44.4 to 128.9 | -1.3 to 1.0 | 129 near 0 | none |
| Hip yaw | -72.0 to 23.1 | -3.4 to 2.1 | 72 near 0 | about 15 at 3 |
| Ankle pitch | -46.6 to 45.7 | -6.5 to 13.3 | 46 at about 1.5 | about 10 at 13 |

- The right leg gave less: knee 88 N·m and 9.8 rad/s, hip roll 109 N·m. The left leg led each step.
- **Each hard push lasts.** The knee stays near 110 to 130 N·m for about half a second per step (Fig. 8). A motor's short burst rating must cover that.
- **RMS, by hand from the printed mean and spread:** left knee √(21.0² + 28.9²) = 35.7 N·m. Left hip roll √(26.1² + 37.2²) = 45.4. Hip pitch 13. Ankle 12.9. The time covered is not stated.
- *Source:* [arXiv 2509.12858](https://arxiv.org/html/2509.12858), section on the real-world environment, Figs. 8 and 9; size in "Experimental Platform".
- *Type:* logged on hardware by its authors. The method behind "actual torque" is not given, so it may be worked out from motor current. We take Fig. 9 to be the same real run, because its -129.4 N·m matches the peaks in Fig. 8.
- *Confidence:* high for the printed ranges, medium for the pairs, low for scaling to us.
- *Affects:* `LEGRATIO.md`, `ROBOTPACK.md`, `battery-VERDICT.md`.

### 2. People: the same pattern, with pairs worked out at the moment of peak power

**Claim.** In daily human tasks the loaded knee turns at 1 to 3 rad/s.

Speed at peak power = power / torque. The last column is N·m/kg × 43.5 kg. **It is not corrected for our shorter leg**, so it leans high.

| Task | Joint | Torque, N·m/kg | Speed, rad/s | For 43.5 kg |
|---|---|---:|---:|---|
| Walk 1.6 m/s, taking the weight | Knee | 0.85 | about 0 | 37 N·m at 0 |
| The same, foot leaving the ground | Knee | 0.28 | 5.8 | 12 at 5.8 |
| The same, late swing | Knee | about 0.2 | 7.2 | 9 at 7.2 |
| Stairs up | Knee | 1.1 | 2.4 | 48 at 2.4 |
| Stairs down, braking | Knee | 1.35 | 3.0 | 59 at 3.0 |
| Stairs, swing | Knee | near 0 | 6.1 | small |
| Sit to stand | Knee | 0.85 | 1.2 | 37 at 1.2 |
| Walk 1.6 m/s, heel strike | Hip | 1.25 | under 1 | 54 at under 1 |
| The same, leg pulled forward | Hip | 0.5 | 2.6 | 22 at 2.6 |
| Stairs up | Hip | 0.55 | 2.0 | 24 at 2.0 |
| Steep slope up | Hip | 1.9 | 2.1 | 83 at 2.1 |
| Squat lift with 15 kg | Hip | 1.35 | 2.3 | 59 at 2.3 |
| Walk 1.6 m/s, push-off | Ankle | 1.2 | 2.5 | 52 at 2.5 |
| The same, highest speed | Ankle | about 0.4 | 5.2 | 17 at 5.2 |
| Steep slope up | Ankle | 1.95 | 2.3 | 85 at 2.3 |
| Stairs down, landing | Ankle | 0.6 | 4.2 | 26 at 4.2 |

- *Example:* stairs up, 2.6 W/kg / 1.1 N·m/kg = 2.4 rad/s. The speed curve shows about 130°/s there, which is 2.3.
- *Source:* Grimmer and others 2020, [Frontiers in Robotics and AI 7:13](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00013/pdf), Figs. 7 to 9, pp. 10–12. Adults, group means of 62 to 82 kg (Table 2).
- *Type:* measured on people, collected from several studies, then read and combined by us. *Confidence:* medium. Group averages hide single hard steps.
- **Cross-check.** Twelve men on 17 cm stairs gave peak knee power of 2.9 ± 0.5 W/kg up and 3.8 ± 0.7 down ([PLOS ONE 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10653464/), results table). The graphs above give 2.6 and 4.1. Their ankles were stronger: 4.0 W/kg walking against 3.0.
- **Limits.** Only forward motion is covered, so hip roll is missing. For the lift and sit-to-stand, we could not settle whether the figures are for one leg or both.
- *Affects:* `LEGRATIO.md`, `PACKAGE.md`.

### 3. A real robot's knee swings faster than ours is assumed to, even at a slow walk

**Claim.** On a real Booster T1 walking at 0.6 m/s, the knee reached about 8 to 9 rad/s and the hip about 5.

| Real robot, read by eye | Knee | Hip pitch |
|---|---:|---:|
| Walking 0.6 m/s | +8, -8 to -9 rad/s | +2.5, -5.4 |
| Running 2.0 m/s | about +12, -12 | about +8.5, -8.5 |

- A person at 1.1 m/s, almost twice as fast, needs about 6.5 at the knee ([Choice](choice.md)). So scaling human walking gives too low a swing speed for a short robot that lifts its feet high.
- The axes print no unit. We take rad/s, because the angles run from 0.2 to 1.5 and the paper's speed limits are in rad/s.
- **No torque is given.** Its simulation allows 60 N·m and 12.57 rad/s at the knee, and 45 N·m and 16.76 rad/s at hip pitch. Those come from measured motor curves (Table II).
- *Source:* [arXiv 2606.27813](https://arxiv.org/pdf/2606.27813), section IV-D, Fig. 7, Table II. Size, about 1.2 m and 30 kg: [a team's robot sheet](https://hsl.robocup.org/wp-content/uploads/2026/03/large_KURA-specs-697cccbb328d5.pdf).
- *Type:* logged on hardware. *Confidence:* medium for the speeds.
- *Affects:* `LEGRATIO.md` line 78, `battery-VERDICT.md` line 3.

### 4. Robots need about twice a person's knee torque to walk

**Claim.** The real Duke Humanoid's knee reached about 50 N·m at only 0.3 m/s. That is 50 / 30 kg = 1.7 N·m/kg.

- Our simulated walk peaks at 73 N·m. 73 / 43.5 = 1.7 N·m/kg. **Two independent robots agree**, one real and one simulated.
- Real peaks read by eye, ordinary controller: knee 50, ankle 50, sideways hip joint 35, hip pitch 25 N·m.
- Real speeds in the same kind of walk: knee up to about 2.5 rad/s, hip about 1.7. These are far below the T1, which walked twice as fast.
- With a controller that lets the leg swing freely, the knee's peak fell to about 35 N·m. **Walking style changes the load as much as hardware does.**
- *Source:* [arXiv 2409.19795](https://arxiv.org/pdf/2409.19795), Figs. 4, 5 and 9, sections III-A and IV. The robot is 1 m from shoulder to foot, 30 kg, without arms.
- *Type:* logged on hardware; how torque was obtained is not stated in the parts we read. The speed and torque plots are separate, so these are **not** true pairs. *Confidence:* medium to low, small graphs.
- *Affects:* `STEPPING.md`. It supports that page's torque.

### 5. The simulated G1 is the only close match in size with true pairs, and it is demanding

**Claim.** Highest torque near each speed, hip pitch and knee pooled, read by eye:

| Speed, rad/s | 0 | 4 | 6 | 8 | 10 | 12 | 14 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fast walk, N·m | 98 | 92 | 65 | 47 | 47 | 49 | 38 |
| Six stairs up, N·m | – | 101 | 83 | 104 | 90 | 45 | 26 |

- Stated highest values: 103 N·m and 16.6 rad/s walking, 109 and 14.3 on stairs. **Those are separate peaks.** The graph shows about 15 N·m at 16.6.
- **Most dots lie low.** Below 50 N·m and 6 rad/s the cloud is dense. The curve is the rare extreme, drawn through maxima.
- **The jump reached the model's limits.** It peaked at 139 N·m and 20.1 rad/s. Unitree's robot file allows the knee 139 N·m and 20 rad/s. So that curve shows what the model permits, not what a jump needs.
- **The highest torques are probably knee.** The same file caps hip pitch at 88 N·m, and walking and stairs passed 100. The paper does not say which model file it used.
- *Source:* [arXiv 2609.22795](https://arxiv.org/pdf/2609.22795), section II-A, Fig. 3, p. 2. Limits: [Unitree g1_29dof_rev_1_0.urdf](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/g1_description/g1_29dof_rev_1_0.urdf). Size, 1.32 m and 35 kg: [arXiv 2502.08378](https://arxiv.org/html/2502.08378v2).
- *Type:* simulation by others. *Confidence:* medium for the curve, low as a requirement. Walking speed and step height are not given.
- **It disagrees with the real stairs of finding 1.** The lighter G1 shows 104 N·m at 8 rad/s. The heavier Adam Lite shows about 35 there. A learned controller spends whatever torque and speed it is allowed. We trust the hardware more.
- *Affects:* `LEGRATIO.md`, [Choice](choice.md).

### 6. Getting up is slow. Its torque is unpublished

**Claim.** A real G1 stood up from the floor with its knees at no more than about 0.3 rad/s. In simulation they reached about 0.55.

- Hip roll reached about 0.36 rad/s on the robot.
- Another G1 controller took about 6 s, and the maker's own about 11 s ([arXiv 2502.12152](https://arxiv.org/html/2502.12152v2)). Neither paper prints joint torque.
- The authors saw a torque gap between simulation and robot, and raised hip and knee stiffness to make it work.
- *Source:* [arXiv 2502.08378](https://arxiv.org/html/2502.08378v2), Fig. 9b. *Type:* logged on hardware. *Confidence:* high that it is slow, for these controllers. A fast get-up would differ.
- **So getting up tests holding torque and heat, not speed.** A person's sit-to-stand, at 1.2 rad/s, is the faster case.
- *Affects:* `ROBOTPACK.md`, heat tables.

### 7. Squats: depth sets the torque, pace sets the speed

- **Our own simulation:** 53.6 N·m peak and 3.75 rad/s peak in a 0.5 s crouch. In a 1 s crouch, 38.9 and 1.87 (`studies/robotpack/results/gear.json`). These are separate peaks.
- **Another group's simulation:** a leg for a 30 kg robot needed 75 N·m at the knee at the lowest point. That assumed 150 N plus 20 N·m at each foot. No speed is given. *Source:* [arXiv 2610.16604](https://arxiv.org/pdf/2610.16604), squat section, Fig. 12.
- **DRACO 3 is our size: 1.35 m, 39 kg.** Its knee is limited to 36 N·m and 15 rad/s. On hardware it did a 17 cm squat and stepped in place. Long steps and stairs were shown only in simulation. *Source:* [PMC10613887](https://pmc.ncbi.nlm.nih.gov/articles/PMC10613887/), Table 1, Figs. 8 and 11. It prints no torque or speed for those motions.
- *Confidence:* medium. *Affects:* `ROBOTPACK.md`.

### 8. One published requirement table should not be used

[arXiv 2511.06796](https://arxiv.org/pdf/2511.06796) offers "human-level" targets.

- It puts ankle push-off at 8 to 12 rad/s. Its own numbers disagree: 2.5 to 3.5 W/kg over 1.2 to 1.9 N·m/kg gives 1.3 to 2.9 rad/s. The curves in finding 2 peak at 5.2.
- It asks 3.0 to 3.4 N·m/kg of the knee for lifting. The study it cites is about the most force people can make against a fixed bar, going by its title. That is strength, not what lifting needs.
- *Type:* our check of its Tables 3 and 4. *Confidence:* high for the mismatch.

## Sums by hand

**A. Do eight cells turn the knee fast enough in swing?** 15:1, battery nearly empty, bad day.
- With no load, eight cells give 11.20 V / 0.0553 V per rad/s = 202 rad/s at the motor. / 15 = 13.5 rad/s at the joint. (Volts from [Choice](choice.md). 0.0553 is 0.083 × 2/3.)
- [The verdict](../debates/battery-VERDICT.md) gives 10.5 rad/s at 34.56 N·m.
- A straight line between them gives, at 20 N·m: 13.5 - 3.0 × 20 / 34.56 = 11.8 rad/s.
- Adam Lite's fastest point, 11.2 rad/s, had under 20 N·m, or under 15 scaled to us. **It fits, with about 5% to spare or a little more.**
- If a shorter leg must swing 13% faster, 12.7 is needed. **Then eight cells miss.** Nine give 15.2 with no load.
- Running at 2 m/s asks about 12 and is not safe to promise on eight.

**B. The stair at our weight.** By mass: 129 × 43.5 / 60 = 94 N·m. If the lever also shrinks by a fifth, 75. Both are above 63.
- **What limits our knee is lever, not speed.** 60 N·m / 427 N = 0.14 m. On one leg, the knee may stay at most 14 cm in front of or behind the line of the floor's push. Our thigh is 0.35 m long.
- So a robot with this joint must climb with a straighter leg, lean forward, push with the rear ankle, or take lower steps.

**C. Heat.** By mass, Adam Lite's RMS becomes 35.7 × 0.725 = 26 N·m at the knee and 45.4 × 0.725 = 33 at hip roll. Our simulated walk gave 29.9 and 24.4. [LEGRATIO](../../topics/LEGRATIO.md) leaves 3% of room at 25 N·m held for ever, at 15:1 on an expected day. **So both joints could overheat in a long walk.** A turning motor shares its heat better than a still one, which helps the knee more than the hip roll.

## Contradictions with our pages

| Page, line | It says | The source says |
|---|---|---|
| `topics/LEGRATIO.md` 78 | The robot's knee turns at under 4 rad/s | True for the crouch. A real T1's knee makes 8 to 9 at a 0.6 m/s walk |
| `topics/ROBOTPACK.md` 167 | The leg never reaches 12 rad/s in a normal move | Holds for the hip: 5 walking, 8.5 running on a T1. **Not for the ankle:** 13.3 on real stairs. The knee came close, at 11.2 |
| `library/debates/battery-VERDICT.md` 3 | Below about 9 rad/s, eight cells are better | The limit ignores torque. Knees pass 9 in swing, lightly loaded. Eight can still pass (sum A) |
| `topics/NEEDS.md` 165 | 34.6 N·m for 0.2 s, at up to 12 rad/s | Too low and too short for stairs: about 94 N·m by weight, for about 0.5 s |
| `topics/LEGRATIO.md` 9 | One leg job for all joints | Hip roll, knee and ankle need very different pairs |

**What our pages have right.** `STEPPING.md` says that carrying the weight, not the landing, is the hard part of a slow walk. Findings 1 and 4 agree. Its 73 N·m knee peak matches a real robot per kilogram.

## What remains unknown

- **Our own pairs.** The stored walking results hold torque, current and watts, but no joint speed that we could find.
- **Hardware pairs at our size.** We searched for torque-speed plots, scatter plots and logs for the G1, T1, Duke, Berkeley, DRACO, iCub/ergoCub, Digit and MIT robots. None gave both together for 35 to 55 kg.
- **Getting up:** joint torque on any real robot.
- **Stairs down on a robot.** People brake hardest there. We have only human numbers.
- **True joint torque.** Not one robot source here says a torque sensor was used.
- **Hip roll in people** on stairs. We did not look for it.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**1. Log torque and speed together in our walk**
- *Question:* which pairs do our 24 joints use, and for how long?
- *Why:* it settles ratio and cell count better than any robot that is not ours.
- *Method:* rerun the stored 15:1 walk and crouches. Save torque, speed and current for each heavy joint every 1 ms. Plot them against the eight and nine cell limits.
- *Expected by hand:* knee 60 to 75 N·m below 2 rad/s, and 5 to 8 rad/s in swing below 25 N·m. Our walk is slow.
- *Would change our minds:* any point above 35 N·m beyond 9 rad/s. That would favour nine cells.
- *Load:* heavy. *Priority:* high.

**2. One 15 cm step up**
- *Question:* can the 15:1 joint lift 43.5 kg up one step, and with what posture?
- *Why:* sum B says the usual posture needs more torque than we have.
- *Method:* first a still-pose sum over knee angle and lean. Then simulate the poses that pass.
- *Expected by hand:* 75 to 94 N·m with an upright trunk. Under 60 only if the knee stays within 14 cm of the load line.
- *Would change our minds:* no pose under 60 N·m. Then the knee needs a bigger motor, or stairs leave the plan.
- *Load:* light for the sum, heavy for the simulation. *Priority:* high.

**3. Hip roll heat**
- *Question:* does the hip roll motor survive a ten minute walk?
- *Method:* feed the stored hip roll torque into the winding heat model, with the motor nearly still, at the unluckiest angle.
- *Expected by hand:* 24 to 33 N·m RMS, close to or above the 25 N·m that 15:1 can hold.
- *Would change our minds:* a winding under 100 °C on a bad day. Then hip roll needs no special motor.
- *Load:* light. *Priority:* high.

**4. Better human numbers**
- *Question:* are our eye-read pairs right within 10%?
- *Method:* take the data files behind Grimmer 2020 or the 2023 stair study. Compute torque and speed at each percent of the step.
- *Expected by hand:* stairs down, 1.35 N·m/kg at 3 rad/s.
- *Would change our minds:* loaded knee speeds above 5 rad/s.
- *Load:* light. *Priority:* low, since robots differ from people anyway.

**5. Replay the pairs on one clamped joint**
- *Question:* does the real joint reach the swing point and hold the stair point for half a second?
- *Method:* joint bolted down behind a guard, no leg, no person in reach. A second motor or a brake supplies the load.
- *Expected by hand:* about 60 N·m near standstill. About 11.8 rad/s at 20 N·m on an empty eight-cell voltage.
- *Would change our minds:* less than 11 rad/s at 20 N·m.
- *Load:* hardware. *Priority:* medium, after the torque-against-current test in LEGRATIO.

## Sources opened

| Source | What we read |
|---|---|
| [arXiv 2509.12858](https://arxiv.org/html/2509.12858), Adam Lite | Text, Figs. 8 and 9 at full size |
| [Grimmer 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00013/pdf) | Tables 2 to 4, Figs. 4 to 9, discussion. Not the data supplement |
| [PLOS ONE 2023, PMC10653464](https://pmc.ncbi.nlm.nih.gov/articles/PMC10653464/) | Peak power table, through a page-reading tool that warned about column order |
| [arXiv 2606.27813](https://arxiv.org/pdf/2606.27813), Booster T1 | Section IV-D, Table II, Fig. 7 at full size |
| [Team sheet for the T1](https://hsl.robocup.org/wp-content/uploads/2026/03/large_KURA-specs-697cccbb328d5.pdf) | Height and weight lines |
| [arXiv 2409.19795](https://arxiv.org/pdf/2409.19795), Duke Humanoid | Pages 5 to 7 with Figs. 4, 5 and 9; actuator paragraph |
| [arXiv 2609.22795](https://arxiv.org/pdf/2609.22795), simulated G1 | Section II-A and Fig. 3 |
| [Unitree G1 robot file](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/g1_description/g1_29dof_rev_1_0.urdf) | Left leg limits, through the tool |
| [arXiv 2502.08378](https://arxiv.org/html/2502.08378v2), G1 standing up | Robot size, gains, Fig. 9 at full size |
| [arXiv 2502.12152](https://arxiv.org/html/2502.12152v2), G1 getting up | Times and energy, through the tool |
| [PMC10613887](https://pmc.ncbi.nlm.nih.gov/articles/PMC10613887/), DRACO 3 | Limits and list of tests, through the tool |
| [arXiv 2610.16604](https://arxiv.org/pdf/2610.16604), coupled leg | Squat section, text only |
| [arXiv 2511.06796](https://arxiv.org/pdf/2511.06796) | Sections 3.4 to 3.6, Tables 3 and 4, reference titles |

**Opened, but no pairs in them:** [PMC6897988](https://pmc.ncbi.nlm.nih.gov/articles/PMC6897988/) (human walking and steps, 50 people, data files only), [arXiv 2605.26991](https://arxiv.org/html/2605.26991) (ergoCub, no joint numbers in the text), [arXiv 2307.11573](https://arxiv.org/pdf/2307.11573) (a 20 kg model walking at up to 1.3 m/s; its peak torques are actuator capability), [Sweaty II, 2015](https://www.ais.uni-bonn.de/humanoidsoccer/ws15/papers/HSR_2015_Scharffenberg.pdf) (knee torque and speed against angle, in graphs we did not read), [Berkeley Humanoid](https://hybrid-robotics.berkeley.edu/publications/ICRA2025_Berkeley_Humanoid.pdf) (16 kg, motor limits only), [arXiv 2612.03747](https://arxiv.org/pdf/2612.03747) (a 1.23 m, 35 kg robot; peak leg torque 52.8 N·m in simulation, joint and speed not named), [arXiv 2511.10021](https://arxiv.org/pdf/2511.10021) (searched for numbers only).

**Could not open:** [arXiv 2612.11355](https://arxiv.org/pdf/2612.11355) (stairs across robot bodies, file too large), the NAO paper (404), a table of stair knee moments in PMC7160724 (blocked), and Mentiplay 2018 on human joint speeds (403; only its abstract was read, and no number is used).
