# Review of the fall and stop files

> **Read with the [report](REPORT.md) and the [second review](SECOND.md).** They decide where this page differs. This is the first review, and it judged the detail files as they stood before correction.

**The numbers are mostly right. Several conclusions drawn from them are too strong.** I opened 18 papers and theses, recounted our stored runs, and redid the main hand sums. Almost every quoted value was on the page named.

**Eight things should change before anyone builds from these files:**

1. **The brake case rests on two joints, not on "every loaded leg joint".** In the humanoid table, a locked joint beats a limp one clearly only at the knee and the hip roll. Without those two, the averages are 82% locked and 79% limp.
2. **"A limp knee cannot be survived" clashes with the same file.** Its finding 2 reports a humanoid limping away with one knee disabled. That is a vendor claim, and nobody says whether the knee was limp or stiff.
3. **The 12 of 12 stops do not test a stop button pressed in mid step.** They were lost connections to an outside safety computer. The paper leaves its stop-button results to later work.
4. **"Lost messages start the same powered stop" works for only one kind of lost message.** If the robot computer dies or the joint bus breaks, nothing can balance the robot.
5. **The story about the maker Agility joins two separate events.** Its powered stop was not a response to the collapse at the show.
6. **"Expect 6 to 9 N·s from a real robot" is not supported.** One of its two ratios comes from slow, springy ankles. The other comes from tests that did not seek a limit.
7. **"Keep the last feed-forward torque" can cause the error it is meant to cure.** It needs a test before it is called a fix.
8. **"People stop twice our push per kg" has a rival number in a source the file itself cites.** That table puts people at 0.24 m/s with ankles alone, about the same as our robot.

Reading only, no code was run. Written 2026-12-23. Our own project numbers are simulation or estimates.

## Terms

- **Limp:** the joint makes no torque. **Locked:** the joint cannot move.
- **Feed-forward torque:** torque the robot computer asks for in advance, to carry weight.
- **Powered stop (category 1):** the robot stops under its own control, then power goes off.
- **N·s:** size of a push, force times time.

## Claims checked

### onejoint.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | Table of locked and limp survival; averages 81% and 53% | **Upheld** | [arXiv 2602.05596v2](https://arxiv.org/abs/2602.05596), Table II. All values I compared match. Success means 20 s, in simulation |
| 1, headline | "This supports our brake on every loaded leg joint" | **Corrected** | Same table. Hip yaw: limp 98%, locked 92%. Ankle roll: 99% and 99.5%. Ankle pitch: 62% and 64%. Hip pitch: 58% and 71%. Only knee and hip roll (0% limp) make a strong case. See sum A |
| 1, headline | A limp knee or hip roll "cannot" be survived | **Corrected** | True for the three programs in one paper. Finding 2 of the same file reports a possible counter-example. Say "was not survived in the one table we have" |
| 1 | 54% still up after 60 s, "a coin toss" | Arithmetic upheld, **use refuted** | 0.8127³ = 0.54. It assumes an even risk. If most falls come just after the fault, the later walk is much safer. The paper does not say when they fell |
| 2 | One knee disabled on Figure 03 | **Upheld as a vendor claim** | [Humanoids Daily](https://www.humanoidsdaily.com/news/vulcan-figure-unveils-ai-balance-policy-that-prevents-death-from-hardware-failure). It names the right knee and describes a stiff, dragging leg. It does not say whether the joint was free or held |
| 3 | Four legs: locked 91%, limp 81% | **Upheld** | [arXiv 2606.24466v2](https://arxiv.org/abs/2606.24466), Tables 2 and 11 |
| 4 | Real robot: weak 59, limp 55, locked 50 of 60 | Counts **upheld**, "leans the other way" **weakened** | Same paper, Table 3: 20+20+19, 20+19+16, 19+17+14. Five falls against ten in 60 can easily be chance, and the joints differ |
| 5 | The bad joint is known in about 0.05 s, so do not pay for a fast fault wire | Value **upheld**, use **corrected** | Same paper, section 4.1. It is one plotted example on a four-legged robot. The section does not say whether it is simulation or the real robot. It does not cover a locked joint. Our own run up to 100 ms is the better reason, and it assumed a correct report |
| 5 | Zeroed readings of one leg joint: 0 falls in 36 | **Upheld** | [Frontiers 1958210](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2026.1958210/full): 12 joints × 3 seeds, 5 s, 0.5 m/s |
| 6 | An elbow limit can switch off the legs in mid stride | **Upheld** | [arXiv 2611.15928v1](https://arxiv.org/abs/2611.15928), section III. The authors describe what would happen. They report no such fall |
| 8 | 11 of 222 fell; ankle pitch 5 of 36; 7 lifted leg, 4 carrying | Counts **upheld**, ranking **not shown** | I recounted all five result files and got the same rows. See sum B: with six joints to pick from, a worst joint like this is not rare by chance |
| 9 | moteus "hold" on time-out sets feed-forward to 0 | **Upheld** | `bldc_servo_control.h`, `ISR_DoPositionTimeout`: the feed-forward argument is 0.0. Our model does the same in `joint.hpp`. The 3.5° sag is right for 24.4 N·m and 400 N·m/rad |
| 9 | Remedy: let the time-out keep the last feed-forward torque | **Not safe as written** | See sum C. The stored torque is right only while the load stays the same |
| 9 | 3 of 24 against 13 of 14 is a contradiction | Counts **upheld**, contradiction **partly real** | 13 of 14 recounted. But the drive holds by its spring in one test, and a brake locks the joint in the other. The pages describe different stops. A note on each page is enough |
| 10 | Warm brake at 12:1 gives 43 N·m, "10% less when warm" | **Corrected** | `joint/outside/PARTS.md` line 22, citing the maker's page 15: 10% off above 60 °C, 20% above 80 °C, 30% above 100 °C. The worst case at 12:1 is 4 × 0.7 × 12 = **34 N·m**. That still holds the 24.4 N·m RMS load, but not the 51.3 N·m peak |

### falling.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Headline, 2 | Agility adopted a powered stop because of a sensor fault and collapse at a show | **Refuted as worded** | [Agility](https://agilityrobotics.com/content/built-for-the-real-world) ties the powered stop to lost communication and does not mention the show. [IEEE Spectrum](https://spectrum.ieee.org/falling-robots) gives a different cure for the show fault: a changed encoder, and an arm that freezes |
| 1 | Digit keeps power until it has stopped without falling | **Upheld** as a vendor claim | [heise](https://www.heise.de/en/news/Agility-Robotics-increases-the-safety-of-its-humanoid-robot-Digit-10337270.html) says so |
| 1 | Spot has two stop levels; Kawasaki has no mechanical brakes and weakens motor braking | **Upheld** | [Boston Dynamics](https://dev.bostondynamics.com/docs/concepts/estop_service); [US 12,113,469](https://patents.google.com/patent/US12113469B2/en), read in part |
| 3 | Real G1: 12 of 12 stood, 0.5 to 1.3 s | Value **upheld**, reach **corrected** | [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), section VII. The trials are scenario S6, communication loss. The paper's stop-button scenarios S4 and S5 are planned, and the remaining reliability and stopping-distance results are called future work. The gait phase at the stop is not given |
| Proposal 1 | 1.3 s as a starting point for our timer | **Weak** | That is the G1's own fast program. Our walk takes 1.87 s a step ([STEPPING](../../topics/STEPPING.md), pace table). By hand, the nearer way down can take up to about 0.9 s before the weight has settled |
| Proposal 1 | "In our own simulation, closing every brake at once felled 45 of 76" | **Upheld with a condition** | [ROBOTSTOP](../../topics/ROBOTSTOP.md) line 47. Those robots also had one frozen joint. A healthy robot whose button is pressed was not run |
| Proposal 3 | Lost messages must start the same powered stop | **Corrected** | See "Main objections", point 4 |
| 4 | 96.4% in simulation; real falls 3, 1, 1, 15, 28 of 30 | Values **upheld**, "speed decides" **corrected** | [arXiv 2609.02358](https://arxiv.org/pdf/2609.02358), sections 5.2 and 5.3. The five real movements are ordered by a computed difficulty score, not by speed. In the matching simulation, the stop was triggered near each movement's riskiest moment. A random press may do better |
| 4 | Second monitor: 94.1% of unsafe and 70.0% of safe moments | **Upheld** | [arXiv 2603.22703](https://arxiv.org/pdf/2603.22703), Table V |
| 5 | Lead 0.41 s at 0.06% false alarms; Digit 1.04 s, false alarms unknown | **Upheld, one omission** | [SafeFall](https://arxiv.org/pdf/2511.18509); [arXiv 2506.01141v3](https://arxiv.org/pdf/2506.01141v3). The Digit text also says that only 4 of 8 abrupt and 3 of 6 slow pushes were judged critical. The page does not say how many of the rest led to a fall |
| 6 | 82 to 113 g bare, about 60 g with pads, 23 g with an airbag | **Upheld, surface unclear** | [IEEE Spectrum](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls). The article does mention a sport mat, for a face-first fall of the full robot. It does not name the surface of the dummy tests. Do not read 82 to 113 g as a hard-floor value |
| 6 | RHP3: about 40 g on a hard floor | **Upheld** | [JSME abstract](https://www.jstage.jst.go.jp/article/jsmermd/2020/0/2020_2A2-G16/_article/-char/en) |
| 7 | VALOR's hip drive lost its message line and held its last order | **Upheld** | [Team reports](https://www.cs.cmu.edu/~cga/drc/events). The best field evidence in the three files for our "hung drive" case |
| 8 | Peak force and torque, limp against damped, frozen and trained | **Upheld** | SafeFall Table IV; [Robot Crash Course](https://arxiv.org/pdf/2511.10635), Fig. 4, which I read from the plot and got the same middle values. "Holding a pose" in SafeFall is a default pose, not joints frozen where they were |
| 8 | Doubt about 286 and 367 N·s | **Upheld** | 35 kg × 3.43 m/s = 120 N·s, doubled for a full bounce, plus 34 N·s of gravity = 274 N·s. Both published values are higher |
| 9 | More than 30 falls with pads, failure within three without | **Upheld** | [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857). The bare robot failed after "one or two" falls in one passage and within three trials in another |
| 10 | Pad squeeze: 35 mm for 23 g at 4 m/s | **Upheld** | 16 / (2 × 23 × 9.81) = 0.035 m |
| 11 | 72 N·m to spin up the rotor, about 130 to 190 with a closed brake | Arithmetic **upheld**, value is a **high-side guess** | 5 × √(1,614 × 0.128) = 72. It assumes the outside of the joint keeps turning at 5 rad/s whatever the torque. A real limb slows down. The 5 rad/s is itself a guess |
| 12 | Stock moteus time-out is mode 12, "zero velocity" | **Upheld** | `bldc_servo_structs.h` and `configuration.md`. But the file leaves out our own result: with the rule "undo or finish", 139 of 288 survived in mode 12 and 229 of 288 in mode 10 ([STEPPING](../../topics/STEPPING.md)) |
| 13 | A G1 recovered after 0.5 s without torque | **Upheld at low confidence** | [FIRM](https://arxiv.org/pdf/2511.07407), Fig. 7 caption. No count |

### pushes.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Steps 1 to 4 | 10.6, 12.7, 14.0 and 8.1 N·s, and the floor table | **Upheld** | I redid every line of steps 1 to 4 and the five numeric floor rows. All agree to the last digit shown |
| Simulation table | Falls by push size and side | **Upheld** | I recounted `bumps-bumps.json`. All cells match |
| Contradiction | ROBOTSTOP's 10.6 N·s is not an upper limit for a 0.1 s push | **Upheld** | The robot can push back during the 0.1 s. The formula in step 2 is right. This one is a real correction to our page |
| Contradiction | Braking against balancing depends on the floor guess | **Upheld by hand, not simulated** | Rigid floor, our gears: 10.0 against 11 to 14 N·s. Card 1 of that file is the right test |
| Headline, change 3 | Plan with 6 to 9 N·s | **Not supported** | See "Main objections", point 6 |
| 1 | People: 0.51 to 0.76 N·s/kg, unit inferred. "People stop about twice our push per kg without a step" | Values **upheld**, conclusion **contested** | [McGreavy 2020](https://homepages.inf.ed.ac.uk/svijayak/publications/mcgreavy-ICRA2020.pdf), Table II. A further check: 55.5 N·s at 0.755 N·s/kg means a 73 kg adult, which is plausible. But the thesis cited in finding 4 lists people at only 0.24 m/s with ankles alone. See "Contrary evidence" |
| 2 | Valkyrie 72 N·s; its printed N·s/kg does not fit | **Upheld** | [arXiv 2002.02991](https://arxiv.org/pdf/2002.02991): 72 / 137 = 0.53, printed 0.57. The printed value fits its sideways limit instead: 78 / 137 = 0.57 |
| 3 | TUlip: 6.23 locked, 6.58 ankles, 3.9 and 4.6 measured | **Upheld** | [Kiemel thesis](https://repository.tudelft.nl/file/File_9753dd3d-005a-4d24-a04d-f3705fc22324), Table 10-1 and Appendix A |
| 4 | Sarcos robot: ankles 0.31 m/s in the model, 0.25 in simulation, 0.23 on the robot; one step 0.54, 0.40, 0.24 | **Upheld** | [Stephens thesis](https://www.cs.cmu.edu/~bstephe1/papers/thesis.pdf), Table 8.1 on p. 158, read from the page image. The 18 to 24 N·s are on p. 78, for ten pushes with a step |
| 5 | A 43 kg robot stood 12 N·s, five times | **Upheld** | [arXiv 2108.03826](https://arxiv.org/pdf/2108.03826), Table II, pushes 4 to 8. There was carpet under the feet |
| 6 | G1: 69 N with the hold layer, 0 without; 42 of 49 and 0 of 6 | **Upheld** | [arXiv 2611.38538](https://arxiv.org/pdf/2611.38538), section VI. The authors call the 42 of 49 count descriptive only. Scores were capped at 80 N |

## Main objections in detail

**1. Brakes: the evidence is joint by joint.** Sum A, locked and then limp, without hip roll and knee:
- Locked: (91.9 + 70.7 + 64.4 + 99.5) / 4 = 81.6%.
- Limp: (97.5 + 57.8 + 61.9 + 98.7) / 4 = 79.0%.

The whole gap in the averages comes from two joints. This does not say that the other brakes are useless: a robot without power still has to stand. But this table cannot be the reason to buy them. The file's own change 1, "knee and hip roll must work", is the sound version. It also fits falling.md, which advises cards 1 and 3 before buying 24 brakes.

**2. The ankle-pitch ranking is not established.** Sum B: 11 falls in 222 runs, 36 of them ankle pitch. If falls landed at random, ankle pitch would get 11 × 36 / 222 = 1.8. Getting 5 or more has a chance of about 2%. But the joint was picked as the worst of six, which raises that to roughly 13%. Also, 72 of the 222 runs reuse 36 robots. Card 3 of onejoint.md is the right next step. Do not design around the ranking.

**3. Keeping the last feed-forward torque.** Sum C: the hip roll carries 24.4 N·m while the robot stands on that leg. The rule then puts the other foot down, and the load on this hip falls. If the drive still pushes with 24.4 N·m against a 400 N·m/rad spring, the joint moves 24.4 / 400 = 0.061 rad = 3.5° the *other* way. That is the same size as the sag it was meant to cure. A torque stored at a bad moment, up to 51.3 N·m, gives 7.3°. A brake has neither fault. If this is tried, the torque should fade out, and card 1 should include the landing.

**4. Which connection was lost matters.** In the G1 test, the link to an *outside safety computer* broke. The robot's own computer stayed alive and kept balancing. Our likely failures are different:
- The stop-button link breaks: a powered stop is possible.
- The robot computer dies, or the bus to the joints breaks: no powered stop is possible. Each drive falls back to its own time-out, and only brakes are left.

The two-step button therefore needs a third branch: no sign of life from the balance program means "close the brakes now". It also has a price that falling.md does not state. People press stop when the program misbehaves, and the first step leaves that program in charge until the timer ends.

**5. Agility.** The two facts are each true and each useful. The show collapse supports "stop one joint, not the robot". The communication problem supports "powered stop". Do not join them.

**6. The 6 to 9 N·s estimate.** It multiplies our hand limits by 59% and 74%.
- The 59% is from TUlip. Its author blames the shortfall mainly on ankle drives with springs, which react at only 5 to 10 Hz (thesis, section 10-1-2). Our joints are not built that way.
- The 74% is from tests which, the author says, were not designed to find the maximum (p. 157).
- The one robot near our weight stood 12 N·s, the largest push tried.

An honest statement is: "between 6 and 12 N·s, unknown until tested". The advice that 10 N·s is only a light knock still stands.

## Where the three files disagree

| Topic | The files say | Which to use |
|---|---|---|
| Value of leg brakes | onejoint: supported on every loaded joint. falling: no walking robot found relies on them, test before buying 24 | falling, plus onejoint's narrower change 1 |
| Brake grip at the joint | onejoint: 43 to 54 N·m warm. falling: 60 to 105. pushes: 60 or more on heavy joints | All are right for their case. Holding needs the lowest value: 34 N·m at 12:1 or 42 at 15:1 when very hot. A hit on the gears needs the highest: 105 at 15:1. Our ROBOTSTOP model draws 1 to 1.75 times the rating, so it never tried a hot brake |
| Drive time-out | onejoint: "hold" sags. falling: the stock "sink" needs no firmware | Our own runs favour "hold" over the stock mode, 229 against 139 of 288. Neither replaces a brake on a carrying leg |
| Healthy robot and the button | falling: stand first, then cut. onejoint and pushes: only cover a robot with a stopped joint | No conflict, but the healthy case has not been simulated |

## Contrary evidence the files missed or underused

- **People may be no better than our robot.** The Stephens thesis, Table 8.1 (p. 158), has a column for people: 0.24 m/s with ankles, estimated from figures in a 1997 study. pushes.md quotes the robot cells of that row and leaves this one out. Its own value is 0.51, from four adults. I opened neither the 1997 study nor its test conditions, so the gap is unexplained. Until it is, say "0.24 to 0.51".
- **A brake maker describes a holding brake inside a humanoid hip module** ([KEB](https://www.kebamerica.com/blog/thin-is-the-new-strong-flat-profile-brakes-for-humanoid-collaborative-and-exoskeleton-robots/)). falling.md cites this page only for watts. It is sales text and names no robot, but it leans against "no one does this".
- **Our own mode 12 result** weakens falling.md finding 12, as noted above.
- **I could not search for more.** The shared web search budget was already used up, so "nobody has published" claims in all three files stand on the researchers' searches alone.

## What I did not check

- The G1 manual, the NAO, Go1 and AgiBot pages, the second clutch patent, the TechCrunch and MIT articles, and the ISO commentary.
- The A1 lock study ([arXiv 2210.00474](https://arxiv.org/abs/2210.00474)): the file was too large to open. The abstract confirms real tests, not the percentages.
- The 68 kg four-legged robot beyond its text: it does report a real knee power-loss test, without a count.
- The one-sided weakness study on a G1 (onejoint 7), the wall-contact paper (pushes 7) and the row-of-people paper (pushes 8).
- The count of 23 falls at the 2015 finals.
- The maker's brake data sheet itself. I used our PARTS page, which cites it.
- Whether any hand sum matches a real floor, sole or gear. Nothing has been built.
