# An arm can hit its own body and none of our layers would know. The usual cure is a distance check in the robot computer, with room to stop

> **Status after the reviews.** [SECOND](SECOND.md) and [REPORT](REPORT.md) hold where they differ. Sums 1 and 4 are for the heavy virtual joint. For our drawn arm the margin is about 59 mm from 1.4 rad/s and 0.29 m from 4.7 rad/s, and the elbow pushes about 100 N at 0.10 m, not 400. Card S1 is heavy: the robotstop results hold no angles.

**Answer.** Our boards each watch one joint. Whether two limbs touch depends on many joints together, so no joint board and no per-joint range limit can answer it. Published robots solve three separate problems in three ways:

1. **Avoiding the hit** is software. The robot is drawn as a few dozen balls and rounded cylinders, and the smallest distance between them is worked out in every cycle. One humanoid checked 302 pairs in 0.3 to 0.4 ms on an old laptop processor (Intel T7400) ([finding 1](#findings)). Free libraries exist.
2. **Stopping in time** needs that check to look ahead over latency *and* braking. A fixed margin works only for slow arms. By hand, our heavy joint falling at 1.4 rad/s already uses up a 45 mm margin, and at 4.7 rad/s it needs about 130 mm ([sum 1](#hand-sums)).
3. **Pinching a finger between two links** is a matter of shape, not of software. By hand, our heavy joint could squeeze with 400 N at 0.10 m from its axis before the "off its path" rule speaks ([sum 4](#hand-sums)). The public limit for a hand is 140 N.

**Our whole-robot simulation cannot show any of this.** Its links pass through each other ([finding 12](#findings)).

**What we did not find:** any count of how often robots hit themselves, or a report of what broke. One small study saw one self-hit in 20 hand-steered trials.

Nothing here was run, built or measured by us. Numbers for our robot are hand sums from estimated sizes. Written 2026-12-23.

## Words

- **Self-hit:** one part of the robot touches another part that it should not touch. Papers say "self-collision".
- **Pair:** two body parts whose distance is checked. Neighbouring links are left out, because they always touch.
- **Capsule:** a cylinder with round ends. Its distance to another capsule is quick to work out.
- **Swept volume:** all the space a link passes through during a movement, here the braking.
- **Margin:** the distance at which the software acts.
- **Pinch point:** a gap between two links that closes when a joint turns.
- **Barrier:** a rule inside the motion program. It lets two parts approach only as fast as the remaining gap allows.

## What it would change in our design

| Change | Why | Evidence |
|---|---|---|
| **Add one distance check for the whole robot.** It reads all joint angles and may refuse an order or ask for a planned stop | No joint board can see two limbs | Findings 1, 2, 3, 5 |
| **Make its margin grow with speed:** latency + braking of both limbs + error of the model | A fixed 28 or 45 mm is too small for our fast, falling arm | Finding 2, sum 1 |
| **Use two layers:** a barrier in the planner that slows and slides past, and an outer check that stops | Stopping alone gives abrupt halts. Avoiding alone has no guarantee | Findings 4, 5, 7 |
| **Tell the robot computer quickly when an arm joint has stopped,** and stop the rest of that arm at once | With 100 ms delay an elbow at 3 rad/s carries the hand 100 mm along a path nobody planned | Sum 2 |
| **Design the elbow, shoulder and knee gaps now, on paper:** either always below about 5 mm, or never below a finger's width, or filled with a soft cover | Force and speed limits come too late close to the axis | Findings 8 to 11, sums 3, 4 |
| **Add links that touch each other to the robot simulation,** at least as a distance that is reported | Today a self-hit looks like a success | Finding 12 |
| **Give a hand-steered robot the same check** | In the only counted case the person did not notice the hit | Findings 6, 7 |

**It costs little hardware.** The check can live in the robot computer. The parts to buy are covers, not electronics. A second, independent checker would need the angles of *all* limbs. In our four-bus robot no limb's watcher has them today.

**It does not argue for a custom drive.** Nothing found here needs a change inside a motor drive.

**Order of work:** gap shapes first, since they are cheapest before a frame exists. Then the report of distances in simulation, then the check itself.

## Findings

**1. A full humanoid's self-distances can be worked out inside a 1 ms control cycle.**
- **Value:** 28 volumes, 302 pairs, 0.3 to 0.4 ms on an Intel T7400 at 2.16 GHz. The robot pushes itself apart from 0.15 m on, with at most 25 or 30 N per pair and with damping. At most 35 pairs act at once.
- **Limits the authors name:** drawing the volumes is manual and not trivial. When several pairs act together the stiffness is not what was asked for.
- **Source:** Dietrich and others, "Integration of Reactive, Torque-Based Self-Collision Avoidance Into a Task Hierarchy", IEEE T-RO 2012, sections II-D and V-A, Tables I and III, [paper](https://elib.dlr.de/79360/4/Dietrich_TRO2012.pdf).
- **Type:** measured on a real robot. **Confidence:** high, one group with long practice.
- **Affects:** topics/ROBOTSTOP.md, WHERE-CUSTOM.md.

**2. The strongest published method asks "if I brake now, will anything touch?"**
- **How:** for every joint it takes the range of angles that could still be reached, from angle, speed, latency, worst braking and sensor error. It sweeps every link through that range and checks all pairs. It brakes while the answer is still "nothing touches".
- **Value, two hands moved towards each other:**

| Closing speed | Gap when braking began | Real braking distance |
|---:|---:|---:|
| 0.22 m/s | 12 mm | 7 mm |
| 0.65 m/s | 41 mm | 25 mm |
| 1.1 m/s | 110 mm | 58 mm |

- **Conditions:** 26 bodies, 0.4 ms on a 2 GHz processor. It assumed 10 ms latency, up to 20 rad/s² speeding up in that time, and at least 20 rad/s² braking.
- **Price:** 27 to 41 mm more room than needed in seven recorded manoeuvres at 0.34 to 0.65 m/s, 31 mm on average. Much of that comes from latency. About 5 mm is kept even at standstill, which the authors call a problem for fine work.
- **Source:** Täubig, Bäuml, Frese, "Real-time Swept Volume and Distance Computation for Self Collision Detection", IROS 2011, section VI, Fig. 8, Fig. 9 and Table I, [paper](https://elib.dlr.de/74467/1/T%C3%A4ubig2011.pdf). The library made from it: [ROBOTIK 2012](https://www-live.dfki.de/fileadmin/user_upload/import/6056_Taubig2012_ROBOTIK.pdf). We found no licence or download for that library in one search.
- **Type:** the braking gaps in the table (Fig. 8) were measured on a real robot. The 27 to 41 mm (Fig. 9, Table I) are simulated. **Confidence:** high for the method, medium for carrying the distances over to us.
- **Affects:** library/orders/ours.md check E (the range box), topics/STOPBOARD.md.

**3. An earlier version of the same idea uses the robot's own brakes as the last step.**
- **How:** push apart first. If the energy of the two closing links is more than the push can take out, push with full force. Engage the mechanical brakes only when the gap falls to the model error plus the overshoot of an abrupt stop.
- **Why not brake sooner:** the authors say that brakes and structure must then absorb the energy.
- **Source:** Dietrich and others, "Extensions to Reactive Self-Collision Avoidance for Torque and Position Controlled Humanoids", ICRA 2011, section on the energy-based emergency stop, [paper](https://elib.dlr.de/69984/1/Paper2.pdf).
- **Type:** published method, shown on a robot without a table of results for the brake step. **Confidence:** high for the logic.
- **Affects:** topics/STOPBOARD.md. It supports our brake as a last step and speaks against using it as the first one.

**4. A barrier needs few pairs, but it can block a needed step.**
- **Value:** 4 balls, 14 capsules and 15 chosen pairs. The motion problem with these rules took about 0.2 ms on average on a desktop i9. Without the rules a forearm went more than 0.1 m into the trunk.
- **Against the older method:** with hands circling at 3.77 rad/s, most settings of the push-apart method still collided. The barrier stayed free with its main setting at 11 per second or more.
- **The catch:** a purely reactive rule could stop the swing leg from passing the standing leg, so the step came late and the robot fell. The authors added a rule that steps faster when the legs come close.
- **Keeping the arms in a tidy fixed pose is not a free way out.** In their push test that robot fell, because its arms could no longer help to balance.
- **Source:** Khazoom and others, "Humanoid Self-Collision Avoidance Using Whole-Body Control with Control Barrier Functions", 2022, sections III-C.3 and IV, Figs. 3 to 6, [arXiv 2207.00692](https://arxiv.org/pdf/2207.00692.pdf).
- **Type:** simulation only. **Confidence:** medium.
- **Affects:** topics/ROBOTSTOP.md rule 2 ("put it down the shortest way").

**5. Commercial arms ship such checks with margins of about 28 to 45 mm. They differ in what follows.**
- **Two Franka arms on one stand:** a node watches all links of both arms with a default margin of 45 mm. Its page says it *publishes a yes/no message*. It does not say that it stops anything. [Package page](https://raw.githubusercontent.com/frankarobotics/franka_ros2/jazzy/franka_selfcollision/doc/index.rst).
- **One Franka arm:** the client library has a separate error for an order that would make the arm hit itself. [`errors.h`](https://raw.githubusercontent.com/frankarobotics/libfranka/main/include/franka/errors.h). Whether it knows about a second arm is not stated.
- **Universal Robots:** a protective stop with the code C403, "danger of clamping" between lower arm and tool flange ([title page of the code](https://www.universal-robots.com/manuals/EN/HTML/SW5_23/Content/prod-err-codes/topics/CODE_403.html)). A user reports the maker's rule: 37.5 mm radius round each part, stop below 28 mm between them. Others in the thread find other shapes and sizes, and one says it cannot be switched off ([forum, 2021 to 2026](https://forum.universal-robots.com/t/error-c403a0-danger-of-clamping-between-the-robot-lower-arm-and-tool/16142)).
- **Spot's arm:** self-hit avoidance against body and payload came with software 3.1.0, for joint trajectories. [Release notes, mirror](https://raw.githubusercontent.com/khssnv/spot-sdk/master/docs/release_notes.md).
- **Type:** maker's documentation; the UR numbers are user reports. **Confidence:** high that the checks exist, low for the UR geometry.
- **Affects:** topics/STOPBOARD.md, topics/ROBOTS.md.

**6. Other robots ship without it, and say so.**
- **Reachy 2,** an open two-armed robot: its maker states that there is no restriction for arm against arm or arm against trunk ([SDK page](https://docs.pollen-robotics.com/developing-with-reachy-2/getting-started-sdk/visualize-fake-robot/)). The safety page tells the user to avoid such motions and to switch the motors off after a contact ([safety page](https://docs.pollen-robotics.com/getting-started/safety-first/safety-guidelines/)).
- **Unitree's open tele-operation program** for seven arm variants keeps joint limits and smoothness, but has no pair and no distance rule ([`robot_arm_ik.py`](https://raw.githubusercontent.com/unitreerobotics/xr_teleoperate/main/teleop/robot_control/robot_arm_ik.py)). Whether the robot's own closed firmware adds one is unverified.
- **Unitree's open walking example** lets links collide in simulation but gives the general collision penalty a weight of zero ([`g1_config.py`](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/legged_gym/envs/g1/g1_config.py)).
- **NAO,** by contrast, had arm-against-body protection with balls and capsules more than ten years ago. It worked for joint orders only, not for hand-position or whole-body orders ([documentation 1.12](https://www.cs.cmu.edu/~cga/nao/doc/reference-documentation/naoqi/motion/reflexes-collision-avoidance.html)).
- **Type:** maker's documentation, code reading through a page converter. **Confidence:** high for Reachy and NAO, medium for Unitree.
- **Affects:** RECOMMENDATION.md. **This is evidence against us needing it on day one:** useful robots are sold without it, with a person ready at the stop button.

**7. The only count we found: one self-hit in 20 hand-steered trials, and the person did not notice.**
- **Value:** 1 of 20, so the true share could be 0.1 to 25 % (exact 95 % limits). The other 19 trials succeeded. The robot's full pose was on the operator's screen at the time.
- **Source:** "Improving dependability in robotized bolting operations", 2025, section 3.4 and discussion, [arXiv 2511.10448](https://arxiv.org/pdf/2511.10448).
- **Related:** a tele-operation paper on a two-armed robot says that simply refusing a self-hitting order "tends to cause abrupt pauses", and puts the distance rule into the arm solver instead. It gives no numbers. [arXiv 2411.07534](https://arxiv.org/html/2411.07534v1), introduction.
- **Type:** measured, very small. **Confidence:** high for the count, low for any rate.
- **Affects:** topics/ROBOTSTOP.md, any page on tele-operation.

**8. A gap that traps depends on the body part. A finger needs 25 mm, a hand 100 mm.**
- **Value, smallest gap that avoids crushing:** finger 25, toes 50, hand, wrist or fist 100, arm 120, foot 120, leg 180, head 300, body 500 mm.
- **How to use it:** take the largest body part that can get in. If the gap cannot be kept, use another measure, such as a cover that keeps the part out.
- **Limits:** crushing only. It does not cover blows, shearing or drawing-in.
- **Source:** ISO 13854:1996, clause 4 and Table 1, [public preview](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf). The current 2017 edition calls itself a minor revision. Its [preview](https://cdn.standards.iteh.ai/samples/66459/46ce3b47790e4526802912dbbd921354/ISO-13854-2017.pdf) shows the same values for body, head and leg. The other rows of the 2017 table were not visible.
- **Type:** published standard. **Confidence:** high for 1996, medium that all rows are unchanged.
- **Affects:** library/openmech, topics/GEARING.md.

**9. For hinges, toy rules give the simplest test: a gap that lets a 5 mm rod in must also let a 12 mm rod in, at every angle.**
- **Conditions:** European rule as quoted for 2014+A1:2018, for hinged parts of 250 g or more. The American rule uses 5 and 13 mm.
- **Source:** a test laboratory's comparison table, [STC](https://stc.group/getfile/index/action/images/name/5f45c27cb428d.pdf), pages 1 and 3. We did not read the standards. A newer EN 71-1 of 2026 was mentioned in a search result.
- **Type:** second-hand summary of a rule. **Confidence:** medium. **It is meant for children's fingers and weak toys,** so 12 mm is not enough proof for a strong joint. The machine value for a finger is 25 mm.
- **Affects:** elbow, knee and finger covers.

**10. Makers of robots for use near people close the gap by shape or with soft skin.**
- **ABB YuMi** (two arms): the data sheet says it has no pinch points between surfaces that open and close with the axes, and it has padding. Top speed 1.5 m/s. [Data sheet](https://library.e.abb.com/public/ac2e1166cbf04ed192493bad15b6bca3/IRB%2014000_YuMi_DualArm-datasheet_digital_20210331.pdf), page 1.
- **A humanoid patent** describes skins with soft rubber zones at the end of a joint's travel. A finger sinks into them. The test finger is about 5 mm thick, a child's. No force value is given. [US10137579](https://patents.google.com/patent/US10137579). Patented, so read the claims before copying it.
- **Type:** vendor claim; patent text. **Confidence:** medium that it works, low for how well. We found no measured force in a covered elbow.
- **Affects:** library/openmech.

**11. One large robot maker says some pinch points cannot be removed.**
- **Claim:** Spot's knees, hips and the gap above the front hips cannot be made free of pinch points without losing mobility. Its arm has them at shoulder, elbow, wrist and gripper. The maker relies on distance, handles, warnings and an arm speed limit of 0.75 m/s (0.5 by default).
- **Also:** joints pinch when the power is **off**, because loose limbs swing.
- **Source:** Spot Arm Safety and Operations Manual 2.0, 2025, sections 2.6.4 and 2.7.4, pages 19 and 26 to 28, [manual](https://d3cjkvgbik1jtv.cloudfront.net/Spot+IFU/Spot_Arm_IFU-v2.0.pdf).
- **Related:** Universal Robots names two zones where the arm squeezes hard, for the UR7e beyond 750 mm and within 200 mm of the base. It advises safety planes and joint limits ([page](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-usr-man/complianceUR7e/H_g5_sections/safety_g5/risk_assessment_pinch.htm)).
- **Type:** maker's documentation. **Confidence:** high. This is evidence **against** promising a pinch-free legged robot.
- **Affects:** library/BRIEF.md (how to free a trapped person), topics/ROBOTPACK.md.

**12. Our simulated robot cannot touch itself, and the stop study does not list that as a limit.**
- **Value:** contact exists only between small balls on the links and a floor or fixed boxes. The arm's inward swing is allowed to 2.5 rad. By the file's sizes the elbow would meet the trunk after about 0.12 rad ([sum 3](#hand-sums)).
- **Source:** `openstack/robot/body.cpp` lines 67 to 80, `openstack/robot/README.md` line 62, `openstack/robot/make.py` functions `arm` and `body`; `studies/robotpack/pack.py` lines 40 to 59 draw the same limbs and use this engine. `studies/robotstop/__init__.py` lines 10 to 11 and 59 to 72 take robot and engine from `studies/stepping`. All under `independent/commercial/`.
- **Type:** code reading. **Confidence:** high for the engine. Whether any scored run really passed one link through another is unknown.
- **Affects:** topics/ROBOTSTOP.md, STEPPING.md, ROBOTPACK.md. WHOLELEG.md was not checked.

**13. Free software for the first layer exists.**
- **Pink:** a self-hit barrier with a default minimum of 20 mm, on the closest pairs only. Apache 2.0. [Code](https://raw.githubusercontent.com/stephane-caron/pink/main/pink/barriers/self_collision_barrier.py).
- **Mink:** a similar rule. Defaults: acts from 50 mm, keeps 5 mm, and closes at most 85 % of the free gap in one step. [Code](https://raw.githubusercontent.com/kevinzakka/mink/main/src/mink/limits/collision_avoidance_limit.py). Its licence was not checked.
- **Careful:** both limit *planned* motion. Neither default knows our brake time.
- **Type:** code reading through a page converter. **Confidence:** high.
- **Affects:** openstack/path, library/fullsim/controllers.md.

**14. When too many distance rules conflict, the newest method gives up the guarantee.**
- **Value:** 19 balls and 29 self-pairs on a Unitree G1, with 10 mm asked between own parts and 50 mm to obstacles. If the rules cannot all be kept, the smallest violation is chosen, and the authors say it then has no bound.
- **Source:** 2025, sections V-A, V-B and VI, Tables I and II, [arXiv 2502.02858](https://arxiv.org/html/2502.02858v1). The real-robot part is described without numbers.
- **Related warning:** a later paper led such filters into collisions on a real humanoid with harmless-looking goals ([arXiv 2610.31923](https://arxiv.org/pdf/2610.31923), Fig. 5; we read parts only). It concerns obstacles, not self-hits.
- **Type:** simulation, with a demonstration. **Confidence:** medium.
- **Affects:** any plan to rely on the avoiding layer alone.

## Hand sums

All for the heavy virtual joint unless stated: turning mass 0.308 kg·m² with the motor, load 17.28 N·m, brake 4 N·m × 15 = 60 N·m, stiffness 400 N·m/rad, hand at 0.4 m. Friction, gear play and heat are left out.

**1. How much gap does a stop need?** The drive lets go, the arm falls for 32 ms, then the brake grips. Time to *notice* is extra.
- Falling: 17.28 / 0.308 = 56 rad/s². Braking downwards: (60 − 17.28) / 0.308 = 139 rad/s². Braking sideways: 60 / 0.308 = 195 rad/s².
- Example, 1.4 rad/s down: 1.4 × 0.032 = 0.045 rad. Falling adds ½ × 56 × 0.032² = 0.029 rad. Speed is then 3.2 rad/s, and braking takes 3.2² / (2 × 139) = 0.037 rad. Sum 0.110 rad × 0.4 m = 44 mm.

| Speed at the start | Hand speed | Falling | Sideways, no gravity |
|---:|---:|---:|---:|
| 1.0 rad/s | 0.4 m/s | 36 mm | 14 mm |
| 1.4 rad/s | 0.56 m/s | 44 mm | 20 mm |
| 2.0 rad/s | 0.8 m/s | 58 mm | 30 mm |
| 4.7 rad/s | 1.9 m/s | 132 mm | 83 mm |

- **Two arms closing need the sum of both.** A hot, weak brake needs more ([orders report, finding 6](../../orders/REPORT.md)).
- A healthy drive that slows the arm itself needs less. So the check should ask for a *planned* stop first.

**2. What does late news cost?** One arm joint stops, and the elbow follows its old plan at 3 rad/s. From elbow to fingertip our example robot has 0.22 + 0.12 = 0.34 m.
- After 100 ms: 3 × 0.1 × 0.34 = 102 mm away from the planned path. After 20 ms: 20 mm. After 2 ms: 2 mm.

**3. How much room has our example robot?** Sizes from `make.py`. They are estimates of masses and rods, not of real covers.
- The arm hangs 0.21 m from the middle, and the trunk's side is at 0.14 m. The elbow motor is drawn with 0.04 m radius. Free gap: 0.21 − 0.14 − 0.04 = 0.03 m.
- The elbow is 0.25 m below the shoulder. It touches after 0.03 / 0.25 = 0.12 rad, or 7°. **A hanging arm can never keep a 45 mm margin on this robot.** Either the margin depends on speed, or the shoulders move outwards.
- **Elbow fully bent** (2.4 rad): the links stand 42.5° apart. At distance s from the elbow their middles are 2 × s × sin(21.2°) = 0.725 s apart. With 30 mm radius each, a 25 mm finger gap is left only beyond s = (25 + 60) / 0.725 = 117 mm. A 100 mm hand gap needs 221 mm, the whole forearm. If the elbow stops at 90°, the finger gap starts at 60 mm.

**4. How hard is a squeeze before we notice?** The "off its path" rule acts at 0.10 rad. By then the drive pushes with 400 × 0.10 = 40 N·m.
- At 0.4 m: 100 N. At 0.10 m: 400 N. At 0.05 m: 800 N.
- To stay under 140 N at 0.10 m, the push must stay under 14 N·m, which is 0.035 rad. But the virtual joint already yields by up to 0.10 rad when somebody leans on it (VIRTUALJOINT, "Healthy work"), so a tighter rule alone would stop healthy work.
- This assumes the hand stops the arm slowly. The other rules may act earlier in a fast closing.
- After the stop the load can still press with 17.28 / 0.10 = 173 N, if gravity closes the gap.
- A light elbow with a smaller motor pushes less. We did not work it out.

**5. Does a self-hit break the gear?** The arm stops dead at 4.7 rad/s. The motor side has 0.308 − 0.18 = 0.128 kg·m².
- Energy of the whole joint: ½ × 0.308 × 4.7² = 3.4 J.
- Gear torque from the motor side: 4.7 × √(0.128 × 1614 N·m/rad) = 68 N·m. The drive can add up to 60 A × 0.083 N·m/A × 15 = 75 N·m. The sum of 143 N·m is under the 240 N·m at which the maker says the gear fails when standing still.
- **So the first thing to break is probably the part that is hit:** a cover, cable, sensor or finger. The stiffness is a guess, and the maker gives no shock rating.

**6. Is the check small enough for our computer?** We count 32 useful pairs: arm to arm 9, forearm and hand to trunk 4, to head 4, to thighs 8, hand to own upper arm 2, leg to leg 5.
- Finding 1 needed about 0.35 ms × 2.16 GHz / 302 = 2,500 processor steps for a pair. 32 pairs are 80,000 steps, or 0.5 ms at 170 MHz.
- So even a small 170 MHz controller may do it at 500 a second. This scales one processor to another and is only a hint. Arm positions come on top.

## Contradictions with our existing pages

| File, line | It says | What we found |
|---|---|---|
| topics/ROBOTSTOP.md, 158 | News of a stopped joint up to 100 ms late did as well as 2 ms, so a fast report path is not worth paying for | True for **falls** in that simulation. The simulation cannot see self-hits. By hand 100 ms lets a hand stray about 100 mm (sum 2). The conclusion should say "for falls" |
| topics/ROBOTSTOP.md, 257 to 267 ("What this does not show") | Lists the limits of the study | Does not say that links pass through each other (finding 12). The rule "put the foot down the shortest way" (line 28) was never tested against hitting the other leg. Finding 4 shows that this matters |
| topics/HOLDARM.md, 158 | With end stops "the arm still falls, but not into the robot" | True for one joint. In an arm with several joints a stop on one joint cannot promise that. Shoulder stops that keep the arm clear in every elbow pose would forbid most useful poses |
| topics/VIRTUALJOINT.md, 117 | Limits for angle and speed stored in the board could help against drifting orders | They cap one joint. They do not keep an arm off the body or off the other arm: each joint can be inside its range while two hands meet |
| library/MISSED.md, 25 | No page works out an arm striking its own body | Confirmed. This page is a first hand sum, not a test |

## What remains unknown

- **How often robots hit themselves, and what breaks.** We ran about 25 general web searches, among them two for damage reports on open humanoids. We found no fleet data and no broken-part report. We did not search issue trackers one by one.
- **The force in a pinched elbow with a soft cover.** Claims exist, measurements do not, as far as we found.
- **Real sizes of our limbs.** Every gap here comes from an example robot with estimated parts.
- **Whether our simulated robots ever pass through themselves** in the scored runs.
- **Whether an outer check would stop healthy work too often.** Finding 2 shows about 30 mm of extra room. Users of finding 5's arm complain about unwanted stops.
- **Who may check independently.** The robot computer plans the motion and would also check it. One wrong joint angle then fools both.
- **A slipped joint sensor.** One motor turn is 24° at the joint, up to 0.17 m at the hand. No margin named here covers that.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**S1. Do our simulated robots already pass through themselves?**
- **Why:** it decides how far the stepping and stop results can be trusted.
- **Method:** replay the stored joint angles of scored runs. Draw 14 capsules from `make.py`. Report the smallest distance for the 32 pairs, before and after the stop. Change no physics.
- **Expected by hand:** arms stay clear, since they hang 30 mm from the trunk and hardly swing. Legs: the feet are 0.18 m apart and 0.09 m wide, so 90 mm are free. Trouble only after a stopped hip roll or yaw, or in a fall.
- **Would change our minds:** any overlap before a fall in more than 1 of 76 runs.
- **Load:** light if angles are stored, else heavy. **Priority:** high.

**S2. One arm joint stops while the others carry on: does the hand reach the body?**
- **Why:** nobody has worked out two joints together, and it tests the 100 ms advice.
- **Method:** the six-joint example arm, reaching and wiping motions near the trunk. Stop each joint in turn. News after 2, 20, 50 and 100 ms. Report the smallest gap and the closing speed.
- **Expected by hand:** 2 to 100 mm of straying for the elbow at 3 rad/s. With 30 mm of room, trouble from about 30 ms on.
- **Would change our minds:** no contact at 100 ms in any motion. Then the slow report is fine for arms too.
- **Load:** light. **Priority:** high.

**S3. What margin must the check have, and how much work does it stop?**
- **Why:** a check that stops healthy work gets switched off.
- **Method:** compare a fixed 45 mm with "latency + braking of both limbs + 10 mm" on healthy two-handed jobs and on drifting orders. Count false stops and hits.
- **Expected by hand:** the fixed margin fails for falling motion above 1.4 rad/s and forbids a hanging arm. The moving margin needs up to about 130 mm for one arm at 4.7 rad/s.
- **Would change our minds:** a fixed margin with no hits at all speeds we use.
- **Load:** light to middle. **Priority:** medium, after S1.

**S4. Squeeze force at the elbow, on a gauge, never on a person.**
- **Why:** sum 4 says 400 N at 0.10 m, above every hand limit.
- **Method:** a force gauge with a finger-like rubber block between the links of a bench joint, inside a closed guard. Slow closing, 0.05 to 0.15 m from the axis, with and without a soft cover. Record peak and remaining force.
- **Expected by hand:** 40 N·m divided by the distance, until the path rule acts.
- **Would change our minds:** under 140 N bare at 0.05 m. Then shape matters less than we say.
- **Load:** hardware, only after the first joint has passed its own tests. **Priority:** medium.

**S5. Paper test of gaps before any frame is cut.**
- **Why:** it is the cheapest moment.
- **Method:** in the drawing, turn each joint through its range. At every pair of facing surfaces test with rods of 5, 12 and 25 mm and a 100 mm block. List every place where the 5 mm rod enters and the 25 mm rod does not.
- **Expected by hand:** on the example elbow, everything nearer than 117 mm fails at full bend.
- **Would change our minds:** no failing place without covers.
- **Load:** light, on paper or in the drawing. **Priority:** high once a frame is drawn.

## Sources opened

| Source | What we read |
|---|---|
| [Dietrich 2012](https://elib.dlr.de/79360/4/Dietrich_TRO2012.pdf) | Model, experiment 1, limitations, Tables I and III |
| [Dietrich 2011](https://elib.dlr.de/69984/1/Paper2.pdf) | Emergency stop section, computing time |
| [Täubig 2011](https://elib.dlr.de/74467/1/T%C3%A4ubig2011.pdf) | Method outline, experiments, Figs. 8 and 9, Table I |
| [Täubig 2012, library](https://www-live.dfki.de/fileadmin/user_upload/import/6056_Taubig2012_ROBOTIK.pdf) | Steps, timing, uncertainty handling |
| [Khazoom 2022](https://arxiv.org/pdf/2207.00692.pdf) | Sections III-C.3 and IV |
| [arXiv 2502.02858](https://arxiv.org/html/2502.02858v1) | Setup, margins, limits, through a page converter |
| [arXiv 2411.07534](https://arxiv.org/html/2411.07534v1) | Introduction, method, conclusion, through a page converter |
| [arXiv 2511.10448](https://arxiv.org/pdf/2511.10448) | Only the passages on self-hits |
| [arXiv 2610.31923](https://arxiv.org/pdf/2610.31923) | Only the passages on the real robot |
| [arXiv 1906.07322](https://arxiv.org/pdf/1906.07322) | Skimmed: arm-against-trunk rule on a small humanoid, about 5 ms for 15 constraints. Not used above |
| ISO 13854, previews of [1996](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf) and [2017](https://cdn.standards.iteh.ai/samples/66459/46ce3b47790e4526802912dbbd921354/ISO-13854-2017.pdf) | Scope, clause 4, Table 1 as far as shown |
| [STC toy table](https://stc.group/getfile/index/action/images/name/5f45c27cb428d.pdf) | Hinge and gap rows |
| [Spot Arm manual](https://d3cjkvgbik1jtv.cloudfront.net/Spot+IFU/Spot_Arm_IFU-v2.0.pdf) | Speed and pinch sections |
| [YuMi data sheet](https://library.e.abb.com/public/ac2e1166cbf04ed192493bad15b6bca3/IRB%2014000_YuMi_DualArm-datasheet_digital_20210331.pdf) | Safety text, speeds |
| [US10137579](https://patents.google.com/patent/US10137579), [US10759064](https://patents.google.com/patent/US10759064B2/en) | Skin patent. The second rounds outer corners and says nothing on gaps, so it is not used |
| UR [pinch page](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-usr-man/complianceUR7e/H_g5_sections/safety_g5/risk_assessment_pinch.htm), [code C403](https://www.universal-robots.com/manuals/EN/HTML/SW5_23/Content/prod-err-codes/topics/CODE_403.html), [forum thread](https://forum.universal-robots.com/t/error-c403a0-danger-of-clamping-between-the-robot-lower-arm-and-tool/16142) | All text. The code page shows only a title |
| Franka [package page](https://raw.githubusercontent.com/frankarobotics/franka_ros2/jazzy/franka_selfcollision/doc/index.rst), [`errors.h`](https://raw.githubusercontent.com/frankarobotics/libfranka/main/include/franka/errors.h) | All text on self-hits. The node's code was not read |
| Reachy 2 [safety](https://docs.pollen-robotics.com/getting-started/safety-first/safety-guidelines/), [fake robot](https://docs.pollen-robotics.com/developing-with-reachy-2/getting-started-sdk/visualize-fake-robot/), [arm control](https://docs.pollen-robotics.com/developing-with-reachy-2/basics/3-basic-arm-control/) | Statements on self-hits |
| Unitree [arm solver](https://raw.githubusercontent.com/unitreerobotics/xr_teleoperate/main/teleop/robot_control/robot_arm_ik.py), [readme](https://raw.githubusercontent.com/unitreerobotics/xr_teleoperate/main/README.md), [walking example](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/legged_gym/envs/g1/g1_config.py) | Constraints, costs, warnings |
| [NAO documentation](https://www.cs.cmu.edu/~cga/nao/doc/reference-documentation/naoqi/motion/reflexes-collision-avoidance.html), [Spot release notes](https://raw.githubusercontent.com/khssnv/spot-sdk/master/docs/release_notes.md) | Self-hit passages |
| [Pink](https://raw.githubusercontent.com/stephane-caron/pink/main/pink/barriers/self_collision_barrier.py), [Mink](https://raw.githubusercontent.com/kevinzakka/mink/main/src/mink/limits/collision_avoidance_limit.py) | Parameters and defaults |

The public limit of 140 N for a hand comes from our own [numbers page](../../standards/numbers.md), finding 5. We did not open its source again.

**Could not be opened:** the 2012 Humanoids paper by Täubig (refused), the full UR5e and UR7e manuals (too large), ABB's safety questions page (no answer), a paper on self-hit limits learned in joint space (EPFL, refused), an industry paper on cobot hazards (refused), the libfranka reference pages (blocked; the source file was read instead).
