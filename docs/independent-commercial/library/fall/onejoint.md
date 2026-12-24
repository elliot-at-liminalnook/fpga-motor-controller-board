# One failed joint: a locked joint can be survived, a limp knee or hip roll was never survived in the one table we have

> **Read with the [report](REPORT.md) and the [second review](SECOND.md).** They decide where this page differs. Overtaken here: the case for brakes on every leg joint from that table, ankle pitch as the worst joint, walking on as a coin toss, 43 N·m as the weakest grip, and "hold" for every carrying leg. The carrying knee stood 24 of 24.

**On the only humanoid with a published table, a locked leg joint was survived in 81% of 20-second walks, and a limp one in 53%.** A limp knee and a limp hip roll were survived in 0%. That is simulation of a 100 kg robot, with a walking program trained for faults. The same program without that training scored 8% locked and 22% limp.

**What kept the robots up was mostly the program, and knowing which joint had failed.** On quadrupeds (four-legged robots) too, programs that had never met the fault mostly fell.

**This supports our brake on every loaded leg joint.** A brake turns a limp joint into a locked one. It does not prove our rule "foot down, then stand". We found nobody who has published that test, on any robot.

**Reading our own stored runs next to this turned up one contradiction.** With the carrying leg's hip roll stopped, [ROBOTSTOP](../../topics/ROBOTSTOP.md) has 1 fall in 14 runs, and [STEPPING](../../topics/STEPPING.md) has 21 in 24. The likely reason is in the drive's code: when moteus times out and "holds", it drops the torque that was carrying the weight. See [finding 9](#9-a-moteus-that-times-out-and-holds-drops-the-carrying-torque).

Written 2026-12-23, reading only. Nothing was run. Project numbers are our simulation or estimates.

## Terms

- **Locked:** the joint cannot move. **Limp:** the joint turns freely and makes no torque. Papers also say "power loss" or "zero torque".
- **Policy:** a walking program learned by trial and error in simulation.
- **Carrying leg:** the leg that holds the weight while the other is lifted.
- **Feed-forward torque:** the torque the robot computer asks for in advance to carry the weight. The drive adds it to its own position spring.
- **Zero-shot:** tried on something the program was not trained for, or moved to the real robot without more training.

## What it would change in our design

1. **Keep the brakes on knee and hip roll. Treat them as the two that must work.** No published program saves a biped with either one limp (finding 1).
2. **Do not count the drive's own "hold" as a stop for a carrying leg.** Close the brake as well. If we write firmware anyway, let the time-out keep the last feed-forward torque, and test that first (finding 9, card 1).
3. **Report falls by joint and by leg role, never only as one pooled number.** "2 of 76" averages over easy and hard joints. Ankle pitch has the most falls in our runs and the lowest locked score in the paper (findings 1 and 8).
4. **Keep "do not step again" for our plain controller.** Walking on with a locked joint is possible, but only with a program trained for it, and it still falls about one time in five in 20 s (findings 1 and 2).
5. **Do not pay for a fast fault wire.** A learned estimator named the bad joint in about 0.05 s from ordinary sensor data (finding 5). Our own runs saw no harm up to 100 ms.
6. **Cut one joint, not the robot.** A team with a full-size humanoid describes how one elbow limit would switch off both legs (finding 6).

## Findings

### 1. Humanoid, one leg joint failed: locked 81%, limp 53%, and zero for a limp knee or hip roll

TOLEBI, a 2026 paper on the TOCABI humanoid (100 kg). Share of simulated walks that lasted at least 20 s:

| Failed joint | Locked, trained for faults | Limp, trained for faults | Locked, ordinary policy | Limp, ordinary policy |
|---|---:|---:|---:|---:|
| Hip yaw | 92% | 98% | 24% | 62% |
| **Hip roll** | 80% | **0%** | 0% | 0% |
| Hip pitch | 71% | 58% | 0% | 0% |
| **Knee** | 81% | **0%** | 15% | 0% |
| Ankle pitch | 64% | 62% | 0% | 0% |
| Ankle roll | 99.5% | 99% | 12% | 72% |
| Average | 81% | 53% | 8% | 22% |
| *No fault* | 96% | 96% | 99% | 99% |

- **Conditions:** Isaac Gym simulator, 4,096 copies, one failed joint, walking commands. "Locked" is a stiff software spring at the angle where the joint failed, not a brake.
- **Not stated:** when in the step the fault began, how fast it was noticed, and what the falls looked like.
- **Source:** [arXiv 2602.05596v2](https://arxiv.org/abs/2602.05596), Table II, sections IV-C and V-B.
- **Evidence:** published simulation. **Confidence:** high that the paper says this, medium that it carries over. One robot, one group, a preprint.
- **Affects:** `topics/ROBOTSTOP.md`, `topics/BALANCE.md`, `RECOMMENDATION.md`.

**By hand, how long is that?** If the risk were the same every second, 81.27% over 20 s gives −ln(0.8127) / 20 s = 0.0104 per second. Over 60 s: 0.8127³ = 54% still up. Without a fault: 0.9624³ = 89%. A constant risk is our assumption, not the paper's. So walking to a repair bench would be a coin toss.

### 2. Real humanoids have walked with one failed joint, but nobody gives a success rate

- **TOCABI, real robot:** walked straight at 0.3 m/s and went down 9 cm stairs with a locked and with a limp joint. The paper does not say which joint, how many tries, or how many falls. Same paper, section V-D, Figures 4 and 5. **Evidence:** measured, without counts. **Confidence:** medium that it happened, low for any rate.
- **Figure 03:** the maker's head says it can lose up to three lower-body actuators and stay up. The demonstration shows one knee disabled on purpose, and the robot limping away. No trial count. [Humanoids Daily, 2026-04-16](https://www.humanoidsdaily.com/news/vulcan-figure-unveils-ai-balance-policy-that-prevents-death-from-hardware-failure). [Another outlet](https://theagenttimes.com/articles/figure-ai-s-reported-vulcan-balance-policy-remains-unverifie-e4c3fa19) could not verify it the same day. We did not open the maker's own post. **Evidence:** vendor claim. **Confidence:** low.
- The same report says that before this program, losing any lower-body joint meant a fall. That is a vendor claim too.
- **Affects:** `topics/ROBOTSTOP.md` line 229, "Do not ask it to walk away".

### 3. Four legs, simulation: locked beats limp, and the lower-leg joint is worst

A 12-joint Unitree Go2 with an arm, 1,000 random trials, walking at 0.4 m/s and reaching. Share that did not fall, full program:

| Failed joint | Locked | Limp |
|---|---:|---:|
| Knee ("calf"), front left | 84% | 67% |
| Knee, one hind leg (right when locked, left when limp) | 85% | 69% |
| Hip pitch ("thigh"), two legs | 91 and 93% | 84 and 87% |
| Hip roll ("hip"), two legs | 96 and 97% | 88 and 90% |
| Average | 91% | 81% |

- The program had trained on weak joints only, never on locked ones. Locked still came out better. The ordinary program scored 56% locked and 29% limp.
- "Locked" means the command may move only ±0.05 rad.
- **Source:** [arXiv 2606.24466v2](https://arxiv.org/abs/2606.24466), Tables 2 and 11, appendices C and E.
- **Evidence:** published simulation. **Confidence:** high for the order, low for bipeds. Three good legs forgive much more than one.
- **Affects:** `topics/ROBOTSTOP.md`, `topics/RECOVER.md`.

### 4. Real four-legged robots: this one leans the other way

The same robot, 60 real pick-and-place tries per kind of fault (20 at each of three table heights):

| Fault | Did not fall |
|---|---:|
| Weakened joint | 59 of 60 |
| Fully limp joint | 55 of 60 |
| Locked joint | 50 of 60 |

- **This is evidence against "locked is always better".** But the joints differ: the text names a front hip pitch for limp and a hind knee for locked. The program had also never trained on locking. So it does not compare like with like.
- At the hardest height, 90 cm, limp survived 16 of 20 and locked 14 of 20.
- **Source:** same paper, Table 3 and section 4.3. Totals added by us. **Evidence:** measured. **Confidence:** medium.

**A smaller robot, locks only.** On a real Unitree A1 a program trained on locked joints lasted the full 20 s in every listed case. The ordinary program lasted 5 to 35% of the time with a hard lock, and the maker's own controller 0%. The number of tries is not given. A printed clamp did the locking, fitted before the run started. [arXiv 2210.00474](https://arxiv.org/abs/2210.00474), Table II, section IV-E. **Evidence:** measured. **Confidence:** medium. The table's heading was hard to read in our copy.

**A 68 kg robot, limp only.** It kept walking on flat ground after a hind knee lost power. The authors found knee faults the hardest in general. No count. [arXiv 2608.07328](https://arxiv.org/abs/2608.07328), section IV-B, Figures 5 and 7. **Evidence:** measured once, plus simulation. **Confidence:** medium.

### 5. Which joint failed can be known in about 0.05 s, without a special wire

- The program of finding 3 names the bad joint among 12 "within approximately 0.05 s". It uses ordinary joint and body sensors at 50 Hz. Section 4.1, Figure 3. **Evidence:** reported by the authors for a four-legged robot: one plotted example, no error rate. The section does not say whether it is simulation or the real robot. **Confidence:** medium.
- TOLEBI's estimator marks a joint as bad but does not tell locked from limp. It reports neither delay nor error rate. Section IV-C.
- **Taking that knowledge away hurts.** Without the estimator, survival in finding 3 fell from 91 to 76% (locked) and from 81 to 53% (limp).
- **Lost angle readings are milder than lost torque.** On a simulated Unitree G1, zeroing the angle and speed reading of any one leg joint caused 0 falls in 36 runs of 5 s. The motors stayed healthy. [Frontiers 2026, 1958210](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1958210/full). **Evidence:** published simulation. **Confidence:** medium.
- **Affects:** `topics/ROBOTSTOP.md`, "How soon must the program know?". It agrees with that page: no difference up to 100 ms, and the stopped joint's angle did not matter.

### 6. One joint's false alarm can fell the whole robot

- A team with a Unitree H1-2 (about 70 kg) capped the elbow torque. Each footstep makes the elbow torque spike above that cap. The safety program would then switch off all motors, legs included, in mid stride, though the arm touches nothing.
- They write that such a false trip "becomes a fall". The paper describes the mechanism and gives no count of falls. A safety line caught the robot in its push tests.
- **Source:** [arXiv 2611.15928v1](https://arxiv.org/abs/2611.15928), sections III, IV-C and VI. **Evidence:** user report. **Confidence:** medium.
- **Affects:** `topics/ROBOTSTOP.md` and `topics/FALSESTOP.md`. It backs the switch per joint. It also warns us: test every arm limit while the robot steps.

### 7. How weak may the motors get? On a simulated G1, about two thirds

- When 13 joints on one side got a smaller command, half the robots fell at 65 to 68% of full command. None fell at 80%, all fell at 40% and below. Eight ordinary programs, 0.5 m/s, 5 s runs.
- This shrinks the commanded movement, not the torque limit. It is not a failed joint. No joint was tried alone.
- **Source:** [Frontiers 2026, 1959239](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1959239/full). **Evidence:** published simulation. **Confidence:** medium.
- **Use for us:** a drive that limits its current when hot is also a fault. Do not assume the balance program covers it.

### 8. Our own runs, sorted by joint: ankle pitch has the most falls, as in finding 1

We counted rows in the stored results of ROBOTSTOP. Rule "foot down, then stand", stepping robots, only the bad joint cut, frozen or limp drive. Five groups: both scored sets, wiring, news and kinds.

| Stopped joint | Fell | Runs |
|---|---:|---:|
| **Ankle pitch** | 5 | 36 |
| Hip roll | 2 | 46 |
| Knee | 2 | 34 |
| Ankle roll | 2 | 35 |
| Hip yaw | 0 | 36 |
| Hip pitch | 0 | 35 |
| All | 11 | 222 |

- In 7 of the 11 falls the stopped joint was in the lifted leg, in 4 in the carrying leg.
- **Hip pitch does not match.** It was TOLEBI's second worst locked joint (71%), and we have 0 of 35. Their robot had to keep walking, ours only had to stop.
- **Source:** `independent/commercial/studies/robotstop/results/`: `final-confirmation`, `final-repeat`, `wires-wiring`, `news-news`, `kinds-extra`. **Evidence:** our simulation. **Confidence:** medium for the counts, low for the ranking. The numbers are small. The 72 runs of "kinds" are 36 robots used twice.

### 9. A moteus that times out and "holds" drops the carrying torque

- **Claim:** in time-out mode 10 the drive brakes to a stop and holds there with its own spring. It sets the feed-forward torque to 0.
- **Source:** `independent/commercial/vendor/moteus/fw/bldc_servo_control.h`, lines 1586 to 1603. The last three values handed over are the torque limit, feed-forward 0.0 and velocity 0.0. **Evidence:** code reading. **Confidence:** high for the code.
- **By hand, what that costs a hip roll:** the walk needs 24.4 N·m RMS and 51.3 N·m at most there (`topics/STEPPING.md`, "Landing on the gears"). That walk used a spring of 400 N·m/rad.
  - Usual load: 24.4 / 400 = 0.061 rad = 3.5° of sag.
  - Highest load: 51.3 / 400 = 0.128 rad = 7.3°.
  - With a closed brake only the gear twists, at 1,614 N·m/rad: 24.4 / 1,614 = 0.015 rad = 0.9°.
- **Why it matters:** a hip that sags by 3.5° tips the pelvis and moves the weight sideways while the robot stands on one foot. That walk needed its body sensor level to about 0.25°.
- **Our simulated drive does the same:** its time-out mode 10 also passes feed-forward 0 (`independent/commercial/openstack/twin/joint.hpp`, line 79). So the sag was present in the STEPPING runs.
- **Is it the reason for 3 of 24 against 13 of 14?** It is our best guess, not shown. The robots, moments and gears of the two studies differ too. **Confidence:** medium.
- **Affects:** `topics/STEPPING.md` lines 283 and 285, `topics/PACKAGE.md`, and the firmware we plan.

### 10. A brake locks a joint only if it is strong enough at that moment

- **By hand:** the brake gives 4 N·m on the motor shaft, 10% less when warm (`independent/commercial/joint/outside/PARTS.md`). At the joint, warm: 4 × 0.9 × 12 = 43 N·m at 12:1, × 14 = 50 N·m, × 15 = 54 N·m.
- The simulated walk peaked at 51.3 N·m in the hip roll and 73.0 N·m in the knee, both at 12:1. Gear friction helps to hold.
- **So a brake that closes at the worst instant may slip.** A slipping joint is neither locked nor limp, and no paper we found covers it.
- **Evidence:** estimate from our simulation and a maker's figure we did not open again. **Confidence:** medium.

## Contradictions with our pages

| File, line | It says | What the sources say |
|---|---|---|
| `topics/ROBOTSTOP.md` 130 | "How the joint stopped matters less than the cut": 1 of 36 fell with a drive that lets go | True only because a brake then grips. In TOLEBI a knee or hip roll that stays limp is survived in 0% of walks. The page should say "if the brake works" |
| `topics/STEPPING.md` 285, against `topics/ROBOTSTOP.md` | Carrying hip roll stopped: survived 3 of 24 | ROBOTSTOP's stored rows: 13 of 14 survived. One used the drive's hold, the other a brake. Neither page mentions the gap |
| `topics/STEPPING.md` 283 | Keep the time-out on "hold", it beats limp and braking | Still the best of the three moteus modes tried. But "hold" sags under load (finding 9), and a real brake was not in that comparison |
| `topics/BALANCE.md` 51 | A limp hip or ankle roll fells nobody: 0 of 16 | Only standing on two feet, at 16 kg. In TOLEBI's walk a limp hip roll is 0% survived. Do not carry the row over to stepping |
| `topics/ROBOTSTOP.md` 30 and 229 | Do not step again, do not walk away | Trained robots do walk on with a locked joint (findings 1 and 2). For our plain controller the advice stands. It is a limit of the program, not of physics |
| `RECOMMENDATION.md` 72 | 2 of 76 fell when only the bad joint lost its supply | Correct, but pooled. Over five groups it is 11 of 222, and 5 of 36 for ankle pitch. Three of those groups were stopped only with a foot in the air, which is harder |

**Where the literature agrees with us:** ordinary controllers fall, limp is worse than locked on a biped, the knee must not go limp, and the news may take 50 to 100 ms.

## What remains unknown

- **Nobody has published "one joint fails in mid step, the robot puts its foot down and stands".** All studies we found ask the robot to keep walking. We ran about 20 searches with words such as humanoid, biped, joint failure, locked, limp, power loss, fault-tolerant, actuator, emergency stop, and robot names. The shared search budget then ran out, so older Japanese and Korean work may be missing.
- **Nobody reports a real humanoid's fall count with a failed joint.**
- **Nobody tested a real spring brake as the lock.** Papers lock by software or with a clamp.
- **No study gives the moment in the step** at which a failure is worst for a biped. In our runs that moment decides a lot.
- **Two traps.** The Digit fall-prediction papers speak of "abrupt faults", but those are pushes on the body, not failed joints ([arXiv 2309.14546](https://arxiv.org/abs/2309.14546)). And a Cassie study with "disabled" joints ([arXiv 2610.41348](https://arxiv.org/abs/2610.41348)) shrinks the commanded movement, which is nearer to holding a joint at its rest angle than to limp. It gives scores, not falls.
- How often a leg joint fails in the field. Not searched, out of budget.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. Does the dropped carrying torque explain 3 of 24?**
- *Question:* does "hold" save the carrying hip roll if the drive keeps its last feed-forward torque?
- *Why:* it decides whether a small firmware change is worth writing.
- *Method:* repeat STEPPING's silent-drive test for hip roll and hip pitch of the carrying leg. Three variants: hold as in the vendor's code, hold plus last torque, brake after 24 to 32 ms. Same robots and moments for all three. The model already drops the torque as the vendor's code does.
- *Expected by hand:* sag of 3.5°, about 0°, and 0.9°. Survival low, high, high.
- *Would change our minds:* all three survive equally often. Then the gap comes from the robots or the moments.
- *Load:* heavy. *Priority:* 1.

**Card 2. A limp joint whose brake does not grip**
- *Question:* how many stepping robots fall when a drive goes limp and its brake fails too?
- *Why:* it shows what the brake is worth, joint by joint.
- *Method:* ROBOTSTOP's "kinds" test with brake torque 0 on the bad joint. All 12 leg joints, both leg roles, at least 20 robots each.
- *Expected by hand:* carrying knee and hip roll nearly all fall. They carry about 30 and 24 N·m RMS with nothing to replace it. Hip yaw (1.1 N·m) and ankle roll (4.2 N·m) mostly survive.
- *Would change our minds:* the carrying hip roll or knee survives often. Then a cheaper joint without a brake is thinkable.
- *Load:* heavy. *Priority:* 1.

**Card 3. Falls by joint and leg role**
- *Question:* is ankle pitch really the worst joint to lose while stepping?
- *Why:* a pooled 2 of 76 can hide a bad joint.
- *Method:* rule "foot down, then stand", only the bad joint cut, 40 robots for each of 12 cases (6 joints, 2 leg roles).
- *Expected:* about 14% for ankle pitch and 3% for the rest, from finding 8: 5 of 36 and 6 of 186.
- *Would change our minds:* the same rate for all joints. Then the pooled number is fair.
- *Load:* heavy. *Priority:* 2.

**Card 4. Brake slip at peak load**
- *Question:* does a warm 4 N·m brake hold a hip roll and a knee at the worst instant of a step?
- *Method:* on a bench joint with a dead weight and an end stop, nobody within reach. Load to 45, 55 and 75 N·m at the joint, close the warm brake, record the slip angle.
- *Expected by hand:* at 15:1 it holds up to about 54 N·m plus gear friction, and slips at 75.
- *Would change our minds:* it holds 75 N·m warm. The maker allows up to 75% above the rating, so some units may.
- *Load:* hardware. *Priority:* 2.

**Card 5. Arm limits while stepping**
- *Question:* do footsteps push any arm joint past its stop limit, as on the H1-2?
- *Method:* take the highest arm torque and angle error from recorded healthy walks and compare them with the watcher's limits.
- *Expected:* unknown. No hand sum without the arm's swing data.
- *Would change our minds:* a margin under 1.5 times. Then arm limits must be wider while stepping.
- *Load:* light, if the records hold arm torque. *Priority:* 3.

## Sources opened

| Source | What we read |
|---|---|
| TOLEBI, [arXiv 2602.05596](https://arxiv.org/abs/2602.05596) v1 and v2 | Method, Tables I to IV, real-robot section, full text |
| FT-WBC, [arXiv 2606.24466v2](https://arxiv.org/abs/2606.24466) | Tables 2, 3 and 11, sections 4 to 6, appendices C and E |
| Adaptive gait timing, [arXiv 2608.07328](https://arxiv.org/abs/2608.07328) | Method, results, conclusion |
| Saving the Limping, [arXiv 2210.00474](https://arxiv.org/abs/2210.00474) | Tables I and II, how joints were locked, through a page reader |
| H1-2 emergency stops, [arXiv 2611.15928v1](https://arxiv.org/abs/2611.15928) | Sections III, IV-C and VI |
| Sensor loss on a G1, [Frontiers 1958210](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1958210/full) | Main text through a page reader, without the last part |
| One-sided weakness on a G1, [Frontiers 1959239](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1959239/full) | Main text through a page reader |
| Joint health, [arXiv 2610.41348](https://arxiv.org/abs/2610.41348) | Tables I, III and IV, protocol, conclusion. Simulation only |
| LocoFormer, [arXiv 2509.23745](https://arxiv.org/abs/2509.23745), and its project page | Fault tests are on wheeled and four-legged robots. A Go2 with a locked knee walked after 2 to 3 s. No humanoid fault test, no counts |
| MS-PPO, [arXiv 2512.00727](https://arxiv.org/abs/2512.00727) | Joint faults on a Go2 only. Its G1 tests have no fault, although a search summary said otherwise |
| Actuator degradation, [arXiv 2312.17606](https://arxiv.org/abs/2312.17606) | Limp faults on an A1, knee hardest, no counts |
| AcL, [arXiv 2503.21401](https://arxiv.org/abs/2503.21401), and [arXiv 2402.08996](https://arxiv.org/abs/2402.08996) | Four-legged, one or two failed joints, real tests without counts |
| Mixture of experts, [arXiv 2606.25965](https://arxiv.org/abs/2606.25965) | Four-legged, whole legs off, scores only |
| Safe-Stop, [arXiv 2609.02358](https://arxiv.org/abs/2609.02358), and the fail-passive gap, [arXiv 2608.02809](https://arxiv.org/abs/2608.02809) | Checked for joint faults: neither tests one |
| Digit fall prediction, [arXiv 2309.14546](https://arxiv.org/abs/2309.14546) and [2506.01141](https://arxiv.org/abs/2506.01141) | What "fault" means there: pushes |
| [DARPA Robotics Challenge notes](https://www.cs.cmu.edu/~cga/drc/events) | Most of the page. Arm and forearm failures are listed. We saw no fall blamed clearly on a failed leg joint |
| Two news pages on Figure 03 and one [on joint brakes](https://humanoid.guide/humanoid-robot-joint-brakes/) | Claims only. The brake page names no humanoid confirmed to have joint brakes |
| Our files | ROBOTSTOP, STEPPING, BALANCE, RECOVER and ROBOTPACK in part, the ROBOTSTOP result files, and moteus `bldc_servo_control.h` |

**Could not open:** [a biped walker with faulty steps, 2024](https://journals.sagepub.com/doi/10.1177/09544062231214701) (access refused). [One-leg balance with a failed ankle motor, 2025](https://link.springer.com/article/10.1007/s40435-025-01782-8) (sign-in page). The maker's own post about Figure 03 (not tried).
