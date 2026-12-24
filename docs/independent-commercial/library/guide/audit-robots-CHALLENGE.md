# Challenge to the whole-robot audit

**The audit's main advice survives: do a page of hand sums before the next whole-robot run. Five of its 21 labels do not.** We agree with 16. After our changes, 9 results were already known, 12 were a known idea with an unknown number, and none is new in principle.

**Three findings matter most:**

1. **Neither "genuinely new" result is a new idea.** Cutting only the faulty circuit is what electricians call selective coordination. Keeping power on until the robot has stopped is Stop Category 1, and a commercial humanoid has it. Our fall counts are still our own.
2. **Sum A is used too widely.** Its headline "294 is less than 317, so it falls" describes a slow forward creep. The fast fall is sideways. It also does not explain why loaded legs fell in WHOLELEG.
3. **"The brake is too late above about 1.2 m/s" is too kind.** That holds only if the motor goes limp. If it pulls the wrong way, the brake already failed on 162 of 200 legs at 1.2 m/s.

Written 2026-12-23. It checks [audit-robots.md](audit-robots.md). "Ours" means our simulation. Nothing of ours was built or measured, and no code was run here. Row numbers are the audit's.

## Terms

- **Gravity stiffness:** m·g·h, the torque per radian with which gravity pulls a leaning robot over.
- **Growth time:** how long an uncorrected lean takes to grow 2.7 times.
- **Limp:** the motor gives no torque. **Locked:** the joint cannot move.
- **Branch:** one supply cable feeding several drives.
- **Selective coordination:** only the protective device nearest the fault opens. Everything else stays powered.
- **Stop Category 1:** stop under power first, then remove power. **Category 0** removes power at once.

## Labels, one by one

| # | Result | Audit | Ours | Why |
|---|---|---|---|---|
| 1 | Foot down, then stand | Known | **Agree** | T1 says freezing on one foot is generally infeasible. Correct the sum, see below |
| 2 | 10 to 15 N·s fells a robot that may not step | Known | **Agree** | The page's own hand sum gives 10.6 N·s |
| 3 | No safe crouch on a stopped knee or ankle pitch | Known | **Agree, narrower** | Known for a crouch *straight down*, the only one tried. "No safe crouch" is not shown |
| 4 | News of the stop may take 100 ms | Worth checking | **Agree** | 19 of 35 fell at 2, 20 and 100 ms. No sum gives the limit |
| 5 | Cut only the bad joint | New | **Changed: worth checking** | The principle is standard in power distribution (T2). 2 against 22 of 76 is ours |
| 6 | Cut the branch 1 s after braking a knee | New, weak | **Changed: worth checking** | Stop first, remove power later: T1, T3, T4. The one second is ours |
| 7 | A locked leg cannot hold the full robot | Known | **Changed: worth checking** | The page's own planned stops contradict it |
| 8 | Healthy landings and swings trip copied limits | Worth checking | **Agree** | 57 ÷ 807 = 0.071 rad, over 0.065 |
| 9 | The watcher stopped healthy deep crouches | Known | **Agree** for the cause | The sum does not give "24 of 24" |
| 10 | Holding a crouch overheats | Known | **Agree** | Heat follows current squared |
| 11 | Stiffer joints plus twist correction | Worth checking | **Agree** | Sum D redone: 321, 535, 429, 586. All correct |
| 12 | Lean against a one-sided load | Known | **Agree** | 1 × 0.27 ÷ 44.5 = 6.1 mm |
| 13 | Voltage check is blind at low speed | Known | **Agree** | The page's sum: 0.52 V made, 0.83 V needed. We did not reopen S6 |
| 14 | The sole must be stiff | Known by hand | **Changed: worth checking** | Direction known, threshold fitted afterwards |
| 15 | Body sensor within 0.25°, joint zeros within 0.2 to 0.3° | Worth checking | **Agree** | S5 has closer outside numbers than the audit says |
| 16 | About 60 N·m at the heavy joints | Worth checking | **Agree** | The outside figure gives 74 N·m, not 60 |
| 17 | Walking on with a limp joint fails | Worth checking | **Changed: known**, for an ordinary controller | T5 published it. A trained controller changes the answer for four of six joints |
| 18 | Brake too late, end block catches | Known by hand | **Agree**, headline too kind | Sum below |
| 19 | Tied windings halve the force, then the brake makes the leg bounce | Worth checking | **Agree** | One search found no published leg test |
| 20 | Ankle torque limits the push; 15:1 lands harder | Worth checking | **Agree** | √(14.1 ÷ 11.9) = 1.09, redone |
| 21 | No detector softens a fast bare hit | Worth checking | **Agree** | S8 says so for fast *and* rigid hits. The newtons are ours |

## The five changed labels

### Row 5: cutting only the bad joint

- The audit searched for wiring *and falls*. It missed the older field that owns the idea.
- T2 defines selective coordination: only the nearest upstream device opens. A fault behind its 100 A device leaves the 200 A and 800 A devices closed.
- Our two searches also found no study that counts falls against supply wiring. So the counts may still be the first.
- **Limit of the comparison:** T2 is about overcurrent. Our cut is ordered by a stop board after a reset. The shared idea is a small fault region, not the trigger.
- **What stays useful:** a switch per joint against two branches per leg was 5 against 9 of 39 falls. The page itself says that may be chance.

### Row 6: waiting one second before the cut

- T1 describes a humanoid stop with power maintained until the stop is achieved, and likens it to Stop Category 1.
- T3 reports the same for a commercial humanoid in 2025. It gives no delay in seconds.
- T4 shows an industrial drive option that closes the brake just before torque is removed, with a separate timer that removes torque whatever the speed.
- **The audit is also too hard on our evidence.** Falls were 0 against 2 of 12, which can be chance. But the weight stayed further from the sole edge on 12 of 12 legs. By a sign test, chance gives that 2 × (1/2)¹² = 0.0005 of the time.
- So the direction is fairly firm in our model. The benefit in falls and the length of the wait are not.
- **A cost the audit leaves out:** [the code review](../code-studies/wholeleg-REVIEW.md) found that the page counts only part of the motor current. It expects 7 to 11 of 12 legs above 40 A if the branch is never cut. The heat of the one-second wait must be worked out again.

### Row 7: a locked leg and the full robot

The audit compares one column of WHOLELEG's weight table with sum A. The next column breaks the match. A planned stop also brakes all three joints:

| Above the hip | Gravity against 294 N·m/rad | Frozen knee, cut after 10 ms: fell | Planned stop, all three locked: fell |
|---|---:|---:|---:|
| 14.8 kg | 152 | 0 of 8 | 0 of 8 |
| 29.6 kg | 255 | **7 of 7** | **0 of 7** |
| 36.7 kg | 304 | 6 of 6 | 2 of 6 |

- **Same stiffness, opposite result.** So stiffness did not decide the 29.6 kg row. How the leg was moving when it locked did. The page says the knee sinks a little before its brake grips.
- **The sum cannot rank these rows anyway.** Gear stiffness varies by half either way, and h = 0.71 m is the audit's assumption for a different body.
- At 36.7 kg the shortfall is only 10 N·m/rad. With an inertia of at least 43.7 × 0.71² = 22 kg·m², the growth time is √(22 ÷ 10) = 1.5 s. A 3 s watch then allows a growth of only 7 times. Six quick falls need another cause.
- **Better sentence:** "A fully loaded leg can stand locked if it is calm when it locks. It fell when the knee failed first."

### Row 14: sole stiffness

- The sum gives 303 ÷ (4 × 0.09²) = 9.4 kN/m per corner. The arithmetic is right.
- **It is not the same sum as A.** A puts three gears in series with the floor. Row 14 leaves the gears out. With them, 20 kN/m gives 294, below gravity, yet 23 of 24 robots walked.
- **It fails sideways,** as both the page and the audit say: 98 N·m/rad against 303, and the robot walks.
- So the forward sum lands near the edge, but nobody could have trusted it before the runs. The walking threshold of 14 to 20 kN/m came from the scan.
- **Outside support for the direction:** T6 finds that one standard controller walks stably only down to 174 kN/m of ground stiffness, and another design down to 30 kN/m. Ours is 4 × 20 = 80 kN/m per foot. The models differ, so do not compare the values closely. The lesson is that the limit belongs to the controller as well as the sole.

### Row 17: walking on with a limp joint

T5, Table II, share of simulated walks that lasted 20 s:

| Limp joint | Ordinary controller | Trained for faults |
|---|---:|---:|
| Hip yaw | 62% | 98% |
| Hip roll | 0% | **0%** |
| Hip pitch | 0% | 58% |
| Knee | 0% | **0%** |
| Ankle pitch | 0% | 62% |
| Ankle roll | 72% | 99% |

- The audit quotes only the ordinary controller. It should add the last column.
- **The useful rule is sharper:** no controller in that table walked on a limp knee or hip roll. Those joints need a brake first. [Our fall report](../fall/REPORT.md) reached the same two joints.
- T5 also walked a real 100 kg robot with failed joints. The success rates above are simulation.

## Sums redone

### Sum A: the direction of the fall is wrong

- One foot, forward: 317 − 294 = 23 N·m/rad short. With 28.7 kg·m² ([the code review's figure](../code-studies/robotstop-REVIEW.md)), the growth time is √(28.7 ÷ 23) = **1.1 s**.
- One foot, sideways: 317 − 87 = 230 short. The growth time is √(28.7 ÷ 230) = **0.35 s**. We used the same inertia for both directions.
- In the 4 s watch, a forward lean grows about e^3.6 = 37 times. A sideways lean grows about e^11 times.
- **So the sideways line should be the headline.** The forward line is within 8% of standing, and the floor stiffness is a guess. On a floor four times stiffer it flips to 445, "stands". Sideways, the same change gives at most 4 × 98 = 392 from the floor and 1 ÷ (1/392 + 1/538) = 227 with the gears, which still falls.
- This makes row 1 stronger. It also changes the audit's first experiment card: a firm floor should *not* save a braked robot on one foot.

### Sum B: add the motor that pulls the wrong way

The audit's two rows are correct: 52 mm and 87 mm against 65 mm. Both assume a limp motor. Now let the motor pull with 42 A for 10 ms, then the brake grip 28 ms later, at 1.2 m/s:

1. Pull: 42 A × 0.083 N·m/A × 12 ÷ 0.14 m = 299 N. With 78 N of weight, on 12 kg: 31.4 m/s².
2. After 10 ms: 0.80 + 0.31 = 1.11 m/s, folded 9.6 mm.
3. After 28 ms more at 6.5 m/s²: 1.30 m/s, folded 43 mm.
4. Braking at 22 m/s²: 1.30² ÷ 44 = 38 mm. **Total 81 mm. It does not fit in 65.**

Ours: 162 of 200 hit the stop. So the sum predicts this too. It supports the label and corrects the headline.

### Sum C: right cause, wrong certainty

- 35 ÷ 1,614 = 0.0217 rad, over the limit of 0.020. Correct for the nominal gear.
- A gear 1.5 times stiffer twists only 0.0145 rad, and does not trip on this sum. Any gear above 35 ÷ 0.020 = 1,750 N·m/rad stays inside.
- So the sum predicts "most", not "24 of 24". Friction, play and faster moments must supply the rest. The page's largest reading was 0.051 rad.

### Row 3: why "no safe crouch" is too strong

- Take a stopped ankle, a flat foot and 0.35 m links, with the knee starting at 0.4 rad. That start angle is our assumption.
- The shin cannot turn, so the thigh must do all the folding. Lowering the hip 0.12 m needs a thigh angle with cosine (0.566 − 0.343) ÷ 0.35 = 0.637, or 50°.
- The hip then sits 0.35 × sin 50° − 0.07 = 0.20 m behind the ankle. The heel is only 0.06 m behind it.
- A straight-down crouch therefore cannot work. A crouch with the trunk leaning far forward was not tried. **Unknown, not impossible.**

### Row 15: the outside numbers are closer than stated

- S5 trains with joint zeros off by up to ±0.01 rad. If spread evenly, one sigma is 0.01 ÷ √3 = 5.8 mrad, or 0.33°.
- Ours finished 21 of 24 at 5 mrad and 17 of 24 at 8 mrad. That is the same region.
- S5 also trains with an accelerometer offset of ±0.1 m/s². As tilt that is 0.1 ÷ 9.81 = 0.0102 rad, or 0.58°; one sigma 0.34°. Ours held at 0.25° and failed at 0.5°.
- These are training ranges for a small robot, not proven limits. They still say a quarter to a third of a degree is ordinary.

## Studies it skipped

| Study | Result | Our label | Why |
|---|---|---|---|
| [ENGINE](../../topics/ENGINE.md), robot test 1 | One lost wrist drive made the program stop every drive. The standing robot fell after 0.31 s | **Already known** | T1's main point: removing power is itself the hazard for a biped |
| ENGINE, robot test 1 | A lost knee drive that only damps lets the knee sink; one that holds keeps the robot up | **Already known by hand** | The page's sum gives 0.12 rad/s, its simulation 0.13 |
| ENGINE, robot test 2 | Six braking arm joints raised a shared supply to 53.3 V | Belongs with the supply studies | We did not judge it |
| [CAPSTONE](../../topics/CAPSTONE.md) | A three-joint arm did the same work on both drives | Not a whole robot | No audit page names it. Someone should judge it |

**It also skipped our own code reviews.** They change numbers that the audit repeats:

- **ROBOTSTOP:** 22 of 76 should be 23, because one robot was still falling when the clock stopped. "Hold still" sends a wrong angle, so that row is an unfair trial.
- **ROBOTPACK:** a robot leaning 33° counted as "stayed up".
- **WHOLELEG:** "stood" and "rocked" depend on when the run ends. The falls are safer to quote.
- **STEPPING:** the time-out called "hold where it is" pulls the joint to its last *ordered* angle.

We took these from the [reviews](../code-studies/FIXLIST.md) and did not check the code again.

## Changes to the audit's rules

| Rule | Verdict | Change |
|---|---|---|
| 1. Foot down first, then hold | **Agree, strong** | Quote the sideways sum |
| 2. Stiffness at twice m·g·h | **Weaken to folklore** | The factor 2 comes from one scan of ours, and the walking robot breaks it sideways |
| 3. Push limit from speed × √(h/g) | **Agree, strong** | Give the push height. Ours was 1.02 m up, not at the weight centre ([comparison](../blind/push-COMPARE.md)) |
| 4. Subtract load ÷ gear stiffness | **Agree, medium** | Measure each gear: the catalogue figure still left 0.021 rad |
| 5. Delay × speed before choosing a brake | **Agree, medium** | Add the wrong-way motor, or the sum is too kind |
| 6. Pad for fast hits | **Agree, strong** | Keep the word "rigid" |
| 7. Watch for at least 3 s | **Change** | See below |
| 8. No failures in n trials | **Agree, strong** | Say one-sided or two-sided. 0 of 12 allows 22% one-sided and 26% two-sided. Our pages mix both |

**Rule 7, corrected: watch for six growth times, not 3 s.**

- **Why:** from 0.2 mm to a 60 mm heel is ln(300) = 5.7 growth times. Active balance lost at 0.27 s needs 1.5 s. A locked robot near its limit, at 1.1 s, needs 6.3 s.
- **Fails when:** stiffness equals gravity stiffness. Then the growth time has no limit, and the last motion must be checked instead.
- **Strength:** medium. Plain mechanics, and our 4 s runs did miss slow falls.
- **Check:** growth time = √(inertia ÷ (m·g·h − stiffness)). Ten minutes by hand.

**One rule to add: remove power last.**

- **Rule:** stop the robot under power, let it settle, then cut. Cut only the faulty circuit if you must cut sooner.
- **Why:** a biped needs torque to stay up.
- **Fails when:** the balance program is the fault, or a drive is burning energy. Then cut at once.
- **Strength:** strong for the order, from T1 and T3. Weak for any number of seconds.
- **Check:** draw a time line of brake, reset and supply cut for each fault.

## Sources we opened

| | Source | What it supports | Type, how read |
|---|---|---|---|
| T1 | [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), the Category 1 passage before section V, and VIII-A (the audit's S2) | Freezing on one foot is "generally infeasible"; power kept on through the stop; too hard a stop can cause a fall | Safety analysis. Text searched |
| T2 | [IAEI Magazine, July 2010](https://iaeimagazine.org/2010/july2010/selective-coordination-enforcement-overcurrent-protective-device-basics) | Definition of selective coordination, with a 100/200/800 A example | Trade journal. Page reader |
| T3 | [heise, 2 April 2025](https://heise.de/-10337270) | A commercial humanoid keeps actuator power until it has stopped. No time given | Press report of a vendor claim. Page reader |
| T4 | [ABB FSO-21 manual, p. 85](https://www.manualslib.com/manual/1438047/Abb-Fso-21.html?page=85) | Brake closed just before torque is removed; separate timer for torque removal | Maker's manual on a third-party site. Page reader |
| T5 | [arXiv 2602.05596v1](https://arxiv.org/html/2602.05596v1), Table II (the audit's S4, which used v2) | Success for limp and locked joints, before and after training | Others' simulation, plus real walks. Page reader |
| T6 | [arXiv 2203.07471](https://arxiv.org/abs/2203.07471), abstract | Ground stiffness limits of 174 and 30 kN/m for two controllers | Others' simulation. Abstract only |
| S5 | [arXiv 2504.00614](https://arxiv.org/pdf/2504.00614), Table IV | ±0.01 rad joint zeros, ±0.1 m/s² accelerometer offset, 0 to 10 ms delay | Training ranges. Text |
| S8 | [Haddadin and others 2007](https://elib.dlr.de/53004/1/HaddadinSafePhyscalHumanRobotbook_isrr2007.pdf) | No detection is fast enough for fast, rigid impacts; soft covering helps | Statement checked in the text |

## Findings for the project

| Claim | Value and conditions | Source | Type | Confidence | File affected |
|---|---|---|---|---|---|
| A locked leg can hold the full body | 0 of 7 fell in planned stops at 29.6 kg above the hip; 2 of 6 at 36.7 kg | WHOLELEG weight table | Our simulation | Medium: few legs, one plane only | `topics/WHOLELEG.md` |
| The brake fails at 1.2 m/s if the motor pulls the wrong way | 81 mm needed, 65 mm there; 162 of 200 hit | Sum B above; LANDCATCH | Estimate; our simulation | High for the 8 kg model | `topics/LANDCATCH.md` |
| A braked robot on one foot falls sideways first | Growth time 0.35 s sideways, 1.1 s forward | Sum A above | Estimate | Medium: same inertia used both ways | `topics/ROBOTSTOP.md` |
| Per-joint cutting follows an established principle | Only the nearest device opens | T2 | Trade journal | High for the principle, low for falls | `topics/ROBOTSTOP.md`, `topics/STOPBOARD.md` |
| A limp knee or hip roll was not saved by training | 0% for both, before and after | T5 | Others' simulation | Medium: one robot | `topics/STEPPING.md` |

## Experiment cards

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Does the knee's sink or the leg's stiffness decide the loaded falls? | It decides whether a faster knee brake helps more than a longer wait | Full body on the leg. Lock all joints at once from rest, then with 0, 2, 4 and 8 mm of knee sink | Few falls at 0 mm, most by 4 mm | The same number of falls at every sink | Heavy, high |
| Which way do braked robots fall? | It checks the corrected sum A | Read the lean direction of the 45 stored falls, if it was stored | Mostly sideways with a foot in the air | Mostly forward | Light, high |
| Can the robot crouch with a stopped ankle if the trunk leans? | It would give a way down without help | Search poses by hand first, then try one path | The hip goes 0.20 m back; the trunk must bring the weight forward again | A pose with the weight over the soles | Light, then heavy; medium |

## What this page does not show

- **That the changed labels are final.** "Known" and "worth checking" overlap when the idea is old and the number is ours.
- **A full literature search.** We ran about ten searches. We found no fall counts against supply wiring, and no landing test with a dead motor, tied windings and an end block. That is weak evidence of a gap.
- **A check of every source.** We did not reopen S1, S3, S6, S7 or S9 to S12.
- **That sum B covers all wrong-way faults.** We used one notice time and one brake time.
