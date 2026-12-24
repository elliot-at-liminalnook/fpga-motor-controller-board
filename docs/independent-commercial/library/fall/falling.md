# When somebody presses stop on a walking robot, and when it falls anyway

> **Read with the [report](REPORT.md) and the [second review](SECOND.md).** They decide where this page differs. Overtaken here: the timer as something to build now, 1.3 s as its start, 35 mm of squeeze as a requirement, and speed as the deciding factor in finding 4.

**A walking robot's stop button should first ask for a powered stop. Brakes and the supply cut should come second, on a timer.** Agility, the maker that explains its stop best, ties its powered stop to lost communication. On a real Unitree G1, twelve lost-connection stops ended in balanced standing within 0.5 to 1.3 s.

**As described, our stop board does the opposite.** Its button starts a fixed chain: brakes closed, drives reset, supply cut (`topics/STOPBOARD.md` line 49). In our own simulation, closing every brake at once felled 45 of 76 stepping robots.

**A stop cannot always work, so the robot also needs a plan for falling.** Measured falls of a stand-in for a life-size robot reached 82 to 113 g. In two simulation studies a trained fall cut the peak force to less than half. Pads have been tested on a real 42 kg robot, which then survived more than 30 falls.

**Nobody we found has published the torque inside a joint during a real fall.** That is the number we need most, because our joints have a brake and a gear that must survive it.

Reading only, no code was run. Written 2026-12-23, 21:39 to 21:53 UTC. Our own project numbers quoted here are simulation or estimates. Nothing of ours has been built.

## Terms

- **g:** acceleration compared with gravity. 100 g on a 1 kg part is a force of about 981 N.
- **Damping:** the motors resist motion but hold no position. The robot sinks.
- **Limp:** no torque at all, also called zero torque.
- **Freeze:** the joints hold their last angle stiffly. Closed brakes do about the same, until they slip.
- **Stop category 0:** power is removed at once. **Category 1:** power stays on until the machine has stopped, then goes off. These names come from EN 60204-1, which we read only through finding 3's paper.
- **Lead time:** how long before the impact a program knows that the robot will fall.
- **Peak contact force:** the largest force between the robot and the floor.

## What this would change in our design

These are proposals. None is tested.

1. **Give the robot a two-step stop button.** Step one, power on: foot down, stand, and if possible sit. Step two, on a hardware timer that no program can extend: close the brakes, wait for the grip, reset, cut. The 1.3 s of finding 3 is a starting point for "stand". Nobody has published a time for "sit".
2. **Keep the direct cut as a second control** for a robot that hangs from a stand or lies down, and for a single joint on a bench. Spot offers both levels.
3. **Losing the messages must start the same two-step stop, not a cut.** Agility reports that an outside safety controller could make the robot fall when communication failed.
4. **Plan to sit before a person arrives.** A robot on the floor cannot fall on anybody. Our rule "keep balancing while people are near" is for a robot that already has a stopped joint. It should not become the normal rule.
5. **Add a "falling" state to the robot program.** A fall that is certain needs different orders from a fall that can be prevented. Which orders suit joints with brakes is open (finding 8).
6. **Reserve room for pads** at knees, hips, elbows, shoulders and head. By hand, about 35 mm of real squeeze is needed at 4 m/s to stay near 23 g (finding 10).
7. **Check the joint angle again after every fall.** Gears or a clutch can skip, and a sensor on the motor does not see it.

## Findings

### 1. Most makers let the robot sink. Agility keeps the power on

| Robot | What the stop does | Source | Evidence |
|---|---|---|---|
| Unitree G1 | Remote buttons L2 + B, or L1 + A on other firmware: damping. The robot sinks to the ground | [G1 manual by a reseller](https://www.docs.mybotshop.de/downloads/G1_User_Manual.pdf), "Emergency Stop", printed p. 17, and "Concept Descriptions" | Reseller's instructions |
| Unitree H2, about 70 kg | Same. The manual says it has no hardware emergency stop | [H2 manual by the same reseller](https://www.docs.mybotshop.de/downloads/H2_User_Manual.pdf), sections 4.3 and 16.5 | Reseller's instructions |
| Unitree Go1, four legs | Remote stop cuts motor power. The robot drops | [Weston Robot guide](https://westonrobot.github.io/docs-legacy/robot_user_guide/unitree/go1.html) | Reseller's instructions |
| AgiBot X2 | "Immediate stop": straight to zero torque. For a normal shutdown at least two people lower it | [AgiBot shutdown guide](https://x2-aimdk.agibot.com/en/latest/operation_guide/shutdown.html) | Maker's instructions |
| Spot, four legs | Two levels: cut at once, or stop, sit, then cut | [Boston Dynamics, E-Stop service](https://dev.bostondynamics.com/docs/concepts/estop_service) | Maker's specification |
| NAO, small | Falls in a prepared pose, then goes limp | [Fall manager](https://www.cs.cmu.edu/~cga/nao/doc/reference-documentation/naoqi/motion/reflexes-fall-manager.html) | Maker's specification, for a fall, not a button |
| Kawasaki humanoid | No mechanical brakes. The stop weakens the motors' braking on purpose, so knees and shoulders do not lock and the robot crouches gently | [US 12,113,469 B2](https://patents.google.com/patent/US12113469B2/en) | Patent. A described method, no test data seen |
| Agility Digit | Power stays on until the robot has stopped without falling | [heise, 2025-04-02](https://www.heise.de/en/news/Agility-Robotics-increases-the-safety-of-its-humanoid-robot-Digit-10337270.html) and [Agility](https://agilityrobotics.com/content/built-for-the-real-world) | Vendor claim |

- **Value and conditions:** no maker gives a time or a success rate for its stop.
- **Confidence:** medium. The text is clear, but the Unitree pages are a reseller's and we could not open Unitree's own.
- **Against our advice:** none of these pages describes closing brakes on the legs. Kawasaki deliberately avoids locked knees. We did not find a walking robot that stops the way our board would.
- **Affects:** `topics/STOPBOARD.md`, `topics/ROBOTSTOP.md`.

### 2. Agility learned three lessons on real robots

- **A fault in one arm sensor dropped the whole robot.** Digit collapsed at a trade show in 2023. The cause was an encoder (angle sensor) in the arm. Its co-founder said there should have been no emergency stop in that case. Now the arm freezes and the robot stays upright. Source: [IEEE Spectrum, 2023-07-22](https://spectrum.ieee.org/falling-robots).
- **An outside safety controller made falls possible.** It stood outside the robot, so a lost connection could fell it. Agility then put a safety controller on board and added the category 1 stop. Source: [Agility](https://agilityrobotics.com/content/built-for-the-real-world).
- **Digit 5 is designed to sit before people are close.** It stops its task, sets down the load, sits on the floor and cuts motor power before anyone can touch it. Source: [its co-founder in IEEE Spectrum, 2026-10-19](https://spectrum.ieee.org/agility-robotics-digit-5-redesign).

**Value:** no numbers published. **Evidence:** user report by the maker for the first two, vendor claim for the third. **Confidence:** medium, because all three come from the maker itself. **Affects:** `topics/ROBOTSTOP.md`. The first lesson supports its main advice: stop one joint, not the robot.

### 3. A real G1 stood still in 0.5 to 1.3 s, 12 times out of 12

- **Claim:** when the safety connection was broken, the robot stopped in balance and did not topple.
- **Value:** 0.5 to 1.3 s from break to standstill. Four ways of breaking it, three trials each. The mechanical stop itself took 0.3 to 1.0 s.
- **The message chain is short beside that.** Sensor 11 ms, input 4 to 10 ms, safety computer 15 to 40 ms, radio 30 to 39 ms, reception 5 to 20 ms. By hand: 65 to 120 ms together.
- **Conditions:** one cell of 3 × 1.5 m, carrying a cube. Walking speed at the stop is not stated.
- **Source:** [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), table III and section VII.
- **Evidence:** measured, a mix of measured and configured values in the chain. **Confidence:** medium. 0 of 12 still allows a true fall share of up to about 26% (exact 95% limits, by hand: 1 − 0.025^(1/12)).
- **Affects:** `topics/ROBOTSTOP.md` lines 144 to 158. Its finding that news within 100 ms is soon enough fits this chain.

**The same paper gives the reason why freezing in mid-step fails.** With one foot down the robot must finish the step first (section VIII.A). It also says that this stop cannot be certified today: the balancing program is not a certified part, while a plain supply cut can be. That is a real price of the two-step button.

### 4. A trained stop works most of the time, and speed decides

- **Claim:** a stop order given to a moving humanoid sometimes fells it, and a program can often tell beforehand.
- **Simulation:** 173,259 of 179,650 stops succeeded, 96.4%. Above 94% below 2 m/s. The limit lies around 2 to 3 m/s.
- **Real G1, 30 stops for each of five movements:** falls were 3, 1, 1, 15 and 28 of 30, from the easiest movement to the hardest. By hand: 5 of 90 for the three easy ones (5.6%, 95% limits about 2 to 12%) and 43 of 60 for the two hard ones (72%).
- **Its rule:** stand if standing is still possible, otherwise switch to damping.
- **Source:** [arXiv 2609.02358](https://arxiv.org/pdf/2609.02358), sections 5.2 and 5.3, figure 5.
- **Evidence:** measured for the 150 trials, simulation for the rest. **Confidence:** medium. The real falls were read from the program's own estimate, because the robot's pose was not recorded.
- **Affects:** `topics/ROBOTSTOP.md`. Even a healthy robot's stop is no guarantee.

A second group predicted on a real G1 whether a stop would work. It recognised 94.1% of the unsafe moments and 70.0% of the safe ones ([arXiv 2603.22703](https://arxiv.org/pdf/2603.22703), table V). So a careful monitor stops the robot often for nothing.

### 5. A program sees a fall coming 0.3 to 1 s ahead

| Robot | Lead time | False alarms | Conditions | Source |
|---|---:|---|---|---|
| Unitree G1 | 0.41 s | 0.06% of stable states | Simulation. No false alarm in real push tests, number not given | [SafeFall](https://arxiv.org/pdf/2511.18509), table III and IV-D |
| The same, set to be more careful | 0.29 s | 0.04% | Simulation | the same |
| Digit, 48 kg, standing only | 1.04 s, *predicted*, not timed | unknown on the real robot | 13 real runs, pushed with a pole, slack safety cable | [arXiv 2506.01141v3](https://arxiv.org/pdf/2506.01141v3), section on hardware |

- **Correction to its own summary:** the Digit paper's abstract claims zero false alarms. Its text says the rate on the real robot is unknown.
- **What it means for us:** our simulated robots first fell 1.1 to 1.3 s after a joint stopped (`topics/ROBOTSTOP.md` line 226). A 24 to 32 ms brake is fast enough to act inside any of these lead times.
- **Evidence:** simulation and measured, as marked. **Confidence:** medium.
- **Affects:** `topics/ROBOTSTOP.md`, `topics/BALANCE.md`.

### 6. Real falls: 82 to 113 g bare, 23 g with an airbag

| Case | Peak | Source |
|---|---:|---|
| Stand-in robot of AIST, no protection | 82 to 113 g, then a second hit of up to 40 g | [IEEE Spectrum](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls) |
| Knee and hip pads | about 60 g | the same |
| Airbag vest for riders, about $500 | 23 g | the same |
| RHP3, life-size, air-damped covers and a falling motion, hard floor | about 40 g | [JSME Robomec 2020, abstract](https://www.jstage.jst.go.jp/article/jsmermd/2020/0/2020_2A2-G16/_article/-char/en) |

- **Conditions:** HRP-2Kai is 1.71 m and 65 kg. The article does not say where the sensor sat or how many falls there were. It names a sport mat for its opening example (well over 100 g), and no floor for the 82 to 113 g tests.
- **The airbag needs about 0.2 s to fill.** That fits the 0.41 s of finding 5, with little to spare.
- **After its airbag fall** HRP-2Kai had one bent neck part and one loose computer card. The control computer had hung, so no log exists.
- **Evidence:** measured, reported by a journalist. A search result of the 2016 paper's abstract gave the same picture, over 100 g and 20 to 30 g, but we could not open the paper. **Confidence:** medium.
- **Affects:** no page. The project has no page about falls onto the body.

### 7. Falls break real robots, but not every time

- **DARPA finals, 2015:** we count at least 23 described falls in two days, from 15 teams. For most, no damage is noted.
- **Damage that is noted:** a broken arm (MIT), a hydraulic leak (TRACLabs), a loose head (ROBOTIS), a damaged wrist sensor (VALOR).
- **One cause is our own fault case.** VALOR's hip drive lost its message line, held its last order, and the robot fell. Our pages call that a hung drive.
- **Another may have been a stop.** WALK-MAN collapsed in front of a door. The page's author suspects its emergency stop. That is a guess.
- **Source:** [team reports collected at Carnegie Mellon](https://www.cs.cmu.edu/~cga/drc/events). **Evidence:** user reports. **Confidence:** medium for the causes, low for the count, which we made from a machine-made extract of a long page.
- **How often robots fall at work:** Spot about once every 100 to 200 km, said its maker's chief in 2024. At the 70,000 km a year he also gave, that is 350 to 700 falls a year. Digit took "a couple of falls" in about 20 hours of shows ([TechCrunch](https://techcrunch.com/2024/04/28/humanoid-robots-are-learning-to-fall-well/)). Vendor claims.
- **Affects:** `topics/ROBOTSTOP.md`, and the plan to buy spare joints.

### 8. Once the fall is certain, limp is the worst or shares last place. Whether to freeze is not settled

Peak contact force, all **simulation**:

| Study and robot | Limp | Damping | Holding a pose or frozen | Trained fall |
|---|---:|---:|---:|---:|
| [SafeFall](https://arxiv.org/pdf/2511.18509), G1, over 5,000 falls, table IV, mean | not run | 3,138 N | 3,132 N | 1,279 N |
| [Robot Crash Course](https://arxiv.org/pdf/2511.10635), 16.2 kg, 0.84 m, 32,768 falls, figure 4, middle value read from the plot | about 10,000 N | about 9,500 N | about 7,000 N | about 3,000 N |

- **Freezing costs joint torque.** In SafeFall the largest joint torque was 402 N·m when holding a pose and 304 N·m when damped, a third more. The trained fall gave 132 N·m. Carrying on with walking was worst: 613 N·m and 4,036 N.
- **So the two goals pull apart.** Stiff joints did no worse at the floor, or better, but load the gears more.
- **A third study** found limp worst for acceleration and joint force ([FIRM](https://arxiv.org/pdf/2511.07407), section on damage, figure 4). It calls limp "freezing", which is easy to misread.
- **What it means for us:** closed brakes are a kind of freezing. These studies do not say that closing them makes the hit on the floor worse. They do warn about the gears.
- **Evidence:** simulation. **Confidence:** low for exact values, because contact force in these programs depends on how the floor is modelled. The spread is as large as the mean. Medium for the order. No study modelled a brake that slips.
- **Affects:** `topics/ROBOTSTOP.md`, `topics/PACKAGE.md`.

**One real measurement exists for a trained fall.** SafeFall reports 286 N·s against 367 N·s when damped, 22% less, taken from cameras over 0.1 s. **We doubt the absolute values.** By hand: a 35 kg robot whose weight centre drops 0.6 m arrives at √(2 × 9.81 × 0.6) = 3.4 m/s, which is 120 N·s. Gravity adds 35 × 9.81 × 0.1 = 34 N·s. Even a full bounce gives only about 275 N·s. The paper does not say how it worked out the figure or how many falls it used. Trust the direction, not the numbers.

### 9. Pads kept a real 42 kg robot working through more than 30 falls

- **Claim:** thin pads that stiffen on impact let a real robot survive repeated falls.
- **Value:** more than 30 falls with pads. Without them the robot "typically" failed within three and needed repair.
- **Pressure on the floor** under the body fell from 122.8 to 71.6 MPa (42% less).
- **Pad alone, 5 kg dropped 1 m:** 86.8 kN bare, 25.8 kN with 6 mm, 11.2 kN with 12 mm.
- **Conditions:** EngineAI PM01, 1.38 m, 42 kg. Causes included power interruptions, pushes, slips and obstacles.
- **Source:** [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857), impact section, figure 6 and "Full-body robot testing".
- **Evidence:** measured by the material's own developers. **Confidence:** medium. The number of bare robots and falls is not given.
- **Affects:** the parts list of the robot, which has no pads.

### 10. By hand: the pad thickness that a fall asks for

Even braking from speed v over a distance s gives a = v² / (2 s). Our simulated robots touched the floor at up to 4 m/s, and the head point reached 7.4 m/s (`topics/ROBOTSTOP.md` line 226).

| Target | Squeeze needed at 4 m/s | At 7.4 m/s |
|---:|---:|---:|
| 113 g | 7 mm | 25 mm |
| 60 g | 14 mm | 47 mm |
| 40 g | 20 mm | 70 mm |
| 23 g | 35 mm | 121 mm |

Example: 4² / (2 × 23 × 9.81) = 0.035 m.

- **A real pad must be thicker,** because no pad squeezes flat at an even force. If half its thickness is usable, 23 g at 4 m/s needs about 70 mm.
- **This agrees with Agility.** Its co-founder said that protecting the electronics would take several inches of padding, so Digit catches itself with its arms ([IEEE Spectrum](https://spectrum.ieee.org/falling-robots)).
- **Evidence:** estimate. **Confidence:** medium for the physics, low for our robot. **Affects:** the robot's frame, not yet drawn.

### 11. Two makers patented a clutch that slips when a joint is hit

- **Boston Dynamics:** a clutch in the joint's gear for impacts and falls, also with the power off. As an example, stopping the motor within 1 ms may take four times what the gear can carry ([US 12,320,400](https://patents.google.com/patent/US12320400), about figures 13A to 13C).
- **Agility:** the same idea, for a limb that is stopped abruptly by an obstacle ([US 12,416,334](https://patents.google.com/patent/US12416334)).
- **Neither gives a torque,** and neither says which robot has it. **Evidence:** patents, not tests. **Confidence:** high that the makers see the danger, low on size.

**Our joint, by hand.** The outside of a joint is forced to turn at 5 rad/s when a limb hits the floor. That speed is our guess: a point mass 0.71 m up, toppling freely, arrives at √(2 × 9.81 / 0.71) = 5.3 rad/s.

- Motor and brake rotor seen through the gear: 5.69 × 10⁻⁴ kg·m² × 15² = 0.128 kg·m².
- Spinning them up through a gear of 1,614 N·m/rad needs 5 × √(1,614 × 0.128) = **72 N·m**. With the gear half or one and a half times as stiff: 51 to 88 N·m.
- A closed brake adds its slip torque: 60 N·m, or 105 for the strongest one.
- **Together about 130 N·m, and up to about 190.**

The gear's output socket broke at 250 N·m under steady load, and the maker warns about shocks ([gear page](../gears/kit.md)). So one such hit leaves little margin with the strongest brake. A closed brake is also a torque limiter, because it slips. **Confidence:** low. The model has one joint, one hit and no limb of its own. **Affects:** `topics/PACKAGE.md`, `library/gears/kit.md`.

### 12. Stock moteus already has a "sink" for lost messages

- **Claim:** if orders stop arriving, moteus goes to "zero velocity" unless told otherwise. It then resists motion but holds no position, much like damping mode.
- **Value:** `servo.timeout_mode` = 12 by default. Others: 0 lets go, 10 slows down and holds position, 15 is "brake".
- **Source:** `independent/commercial/vendor/moteus/fw/bldc_servo_structs.h` line 654, and `docs/reference/configuration.md` lines 361 to 375.
- **Evidence:** code reading. **Confidence:** high for the setting, low for how our robot would sink with it.
- **Affects:** `topics/PACKAGE.md`, `topics/RECOVER.md`. Damping needs no new firmware.

### 13. A robot can survive half a second without torque

- **Claim:** a G1 whose torque was zero for 0.5 s got its balance back when the torque returned.
- **Source:** [FIRM](https://arxiv.org/pdf/2511.07407), figure 7. **Evidence:** a picture series. The caption does not say how many trials, or clearly whether it was the real robot. **Confidence:** low.
- **Affects:** `topics/BALANCE.md` line 5, where a limp 16 kg robot always fell in about 0.4 s. The two do not clash: ours never got its torque back. It hints that a quick drive restart may be worth testing.

### 14. The coming standard exists only as a draft we could not read

- ISO 25785-1 is for machines that must balance actively. A search result showed it as a committee draft. ISO's page did not open.
- [One commentary](https://www.i-scoop.eu/iso-25785-1-explained-and-what-it-means-for-humanoid-robot-safety/) says the draft asks for a controlled way down and a defined stop. It cites no clause, so we treat that as **unverified**.
- Its example of a fall zone, about 2 m for a 1.7 m robot at 1.5 m/s, has no source either. Our rule of a body height plus an arm's length is at least as wide.
- The chair of the IEEE study group says that cutting power does not work for a humanoid, because it will probably fall ([MIT Technology Review](https://www.technologyreview.com/2025/06/11/1118519/humanoids-safety-rules/)).
- **Evidence:** commentary. **Confidence:** low on content. **Affects:** any claim that our stop boards meet a standard. They cannot claim it.

## Where this disagrees with our pages

| File and line | It says | The sources say |
|---|---|---|
| `topics/STOPBOARD.md` 49 and 74 | The button opens the loop, "run" drops, and the timer chain closes brakes, resets and cuts | Right for one joint on a bench. Wrong for a walking robot, by finding 3 and by our own `topics/ROBOTSTOP.md` line 47: 45 of 76 fell |
| `topics/ROBOTSTOP.md`, whole page | Rules for one stopped joint. No rule for a person pressing the button on a healthy robot | This is the commonest stop, and every maker above defines it |
| `topics/ROBOTSTOP.md` 11 and 36 | Keep balancing while people are near | Agility sits and cuts power before people are near. Ours holds only when sitting is impossible. Line 50 shows why it may be: with a whole limb cut, "foot down, then crouch" felled 76 of 76 |
| `topics/ROBOTSTOP.md` 227 to 229 | Never asks for a sit on a healthy robot | Sitting is the end state for Spot and Digit |
| `topics/ROBOTPACK.md` 42 | One shared wire closes all brakes, only for a robot that does not step | Agrees, now with outside support |
| `topics/ROBOTS.md` 71 | No published stop timing, among 54 open robots | Still true for those. A timing for a G1 now exists (finding 3) |
| `library/landing/published.md`, PM01 line | "Real power-loss falls" | Power loss was one of several causes. The paper does not split the results |

**Where the sources support us:** stop only the bad joint (finding 2), finish the step before standing still (3), a fast report path is not worth much (3), and a stand during early tests (1).

**Evidence against brakes on every joint.** No walking robot we read about relies on them. A robot that sits before the cut needs no brake to stay down. A brake may add 60 to 105 N·m to a hit (finding 11). One brake maker gives 40 to 50 W for 12 joints as an example of what open brakes draw ([KEB](https://www.kebamerica.com/blog/thin-is-the-new-strong-flat-profile-brakes-for-humanoid-collaborative-and-exoskeleton-robots/)). **For them:** a damped robot always goes down, while our braked standing robots stayed up in simulation. A dead robot computer cannot sit down. We would keep the brakes in the plan and test cards 1 and 3 before buying 24.

## What remains unknown

- Torque inside any humanoid joint during a real fall. We found simulation only.
- How often real falls break gears, brakes or drives. Makers say that parts break, and give no rates.
- How long a real robot needs to sit, and how often it falls while sitting down.
- What a falling robot does to a person. We found no measurement. Do not read finding 6 as an injury limit.
- What Unitree's own manuals, the ISO draft and the full IEEE report say.
- What figures Tesla, Figure, 1X and Apptronik have. One search found nothing from them.
- Whether a stop board would take the shock of a fall for a fault, and what its cut would do then.

How we searched: 20 web searches on 2026-12-23 before the shared limit was reached, then links from those results. Papers behind paywalls were not read.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. The two-step button.**
- *Question:* how many healthy stepping robots fall when the button means "foot down, stand, then brakes and cut after a timer", against today's "brakes, reset, cut"?
- *Why:* it decides how the stop board's button is wired.
- *Method:* the ROBOTSTOP simulation, 80 fresh robots, a random moment, timers of 0.5, 1, 1.5 and 2 s.
- *Expected by hand:* about 59% fall today (45 of 76). With 1.5 s, 1 to 5%, close to the 1 of 36 for a planned stop.
- *Would change our minds:* more than 10% falls at every timer.
- *Load:* heavy. *Priority:* 1.

**Card 2. Sit down before the cut.**
- *Question:* can the robot reach a pose that needs no torque, and how long does it take?
- *Why:* it would remove the danger of a standing robot without power.
- *Method:* plan a slow crouch to a seat or to hands and knees, healthy and with each single joint stopped. Then make all joints limp.
- *Expected by hand:* lowering the weight centre 0.45 m at 0.15 m/s takes 3 s. A stopped knee or ankle pitch fails, as in the crouch table.
- *Would change our minds:* the joints cannot reach a stable seat, or more than 5% of healthy robots fall.
- *Load:* heavy. *Priority:* 1.

**Card 3. What should joints with brakes do in a certain fall?**
- *Question:* brakes closed, damping or limp: which gives the lowest gear torque and floor force?
- *Why:* finding 8 leaves it open, and nobody has modelled a slipping brake.
- *Method:* start from the stored falls. Switch 0.3 s before impact. Model brake slip at 42, 60 and 105 N·m. Record the torque in each gear.
- *Expected by hand:* 60 to 190 N·m with brakes closed, about 50 to 90 N·m limp. Floor force about equal.
- *Would change our minds:* closed brakes stay under 100 N·m, or limp exceeds them.
- *Load:* heavy. *Priority:* 2.

**Card 4. When does our robot know that it is falling?**
- *Question:* what lead time and false-alarm rate does a simple tilt rule give?
- *Why:* everything in cards 2 and 3 needs that time.
- *Method:* read stored ROBOTSTOP runs, falls and non-falls. Try tilt plus tilt speed against one limit.
- *Expected by hand:* the lean grows e-fold every 0.36 s. From 0.1 to 1 rad takes 0.36 × ln 10 = 0.83 s.
- *Would change our minds:* under 0.2 s at one false alarm an hour.
- *Load:* light if tilt is stored, otherwise heavy. *Priority:* 2.

**Card 5. Does a fall set off the stop boards?**
- *Question:* do impacts look like runaway joints, and does the returned energy lift the supply too far?
- *Why:* a cut in the middle of a recovery or a trained fall would undo it.
- *Method:* feed joint angles and currents from simulated falls to the board's program.
- *Expected by hand:* yes, many stops. A joint forced to 5 rad/s passes 0.05 rad in 10 ms, and the board's limit is 12 ms of unordered motion.
- *Would change our minds:* no stop before the second impact.
- *Load:* light to heavy. *Priority:* 2.

**Card 6. Drop one joint, with and without pads.**
- *Question:* what torque and acceleration does one built joint see, and does the gear survive?
- *Why:* the missing measurement.
- *Method:* unpowered joint with a dummy limb in a guided drop, brake closed and then open. Accelerometer and strain gauge. Start at 50 mm, raise in steps to 0.8 m. Nobody near the drop.
- *Expected by hand:* 0.8 m gives √(2 × 9.81 × 0.8) = 4.0 m/s. Bare: about 100 g. With 35 mm of real squeeze: about 23 g.
- *Would change our minds:* damage below 0.3 m with pads, or no damage bare at 0.8 m.
- *Load:* hardware. *Priority:* 3, once a first joint exists.

## Sources

**Opened as full text, read in the parts named:**

- [2608.02809](https://arxiv.org/pdf/2608.02809), Ding and others, 2026: stop categories, table III, sections VII to IX.
- [2609.02358](https://arxiv.org/pdf/2609.02358), Long and others, 2026: abstract, sections 5 and 6, appendix C.
- [2603.22703](https://arxiv.org/pdf/2603.22703), Sun and others, 2026: abstract, tables IV and V, discussion.
- [2511.18509](https://arxiv.org/pdf/2511.18509), Meng and others, 2025, SafeFall: predictor, tables III to V, real tests, limits.
- [2511.10635](https://arxiv.org/pdf/2511.10635), Strauch and others, 2025: robot, figure 4, table VI, real tests (10 poses, no visible damage).
- [2511.07407](https://arxiv.org/pdf/2511.07407), Xu and others, 2025, FIRM: results, table V, figure 7.
- [2506.01141v3](https://arxiv.org/pdf/2506.01141v3), Prabhakaran and others: hardware part.
- [2601.02857](https://arxiv.org/pdf/2601.02857), 2026, soft materials: impact tests, figure 6, whole-body tests.
- G1 and H2 manuals by a reseller: start, stop and shutdown chapters.

**Opened through a tool that extracts answers from the page, not read word for word:** both Boston Dynamics and Agility patents (the first only in part), the Kawasaki patent (in part), the Spot E-Stop page, the NAO, Go1 and AgiBot pages, the Carnegie Mellon event page, IEEE Spectrum (four articles), heise, Agility, MIT Technology Review, TechCrunch, KEB, i-SCOOP, and the JSME abstract.

**Also opened, little used:** [2612.08058](https://arxiv.org/html/2612.08058v1), a 32 kg robot, simulation, 32% less peak force than a passive fall. [Biomimetics 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10604852), a 50 kg robot, simulated 1.5 m drops, about 5,800 N on the hand. [Machine Design](https://www.machinedesign.com/markets/robotics/article/55375922/fort-robotics-beyond-the-collision-why-dynamic-stability-is-the-next-frontier-in-humanoid-safety), opinion by a safety vendor.

**Could not open:** ISO's page for 25785-1 (no connection), the IEEE study group's report (refused), Kajita's 2016 airbag paper (not free, abstract page gone), Fujiwara's papers on HRP-2P's falls (empty file), the DARPA paper "What Happened" (no connection, second copy refused), Unitree's own documents (a mirror failed), Rainbow's stop page (gone).
