# How hard a push can a robot of our size survive?

> **Read with the [report](REPORT.md) and the [second review](SECOND.md).** They decide where this page differs. Overtaken here: 6 to 9 N·s as a planning figure. Say 6 to 12 N·s, unknown until tested.

**Yes, our 10 N·s results make sense by hand.** A braked robot should fall from the front or back at about 8 N·s. A balancing one that may not step should fall somewhere between 11 and 14 N·s. Our simulation tried 5, 10 and 15 N·s and gave exactly that order.

**But the gap between the two rests on one guess: how soft the floor is.** On firm ground, theory gives a braked robot almost the same limit as a robot balancing with its ankles alone. Our "balancing is much better" is a result for our soft floor and springy gears.

**Expect less from a real robot: about 6 to 9 N·s, not 10.** Two real robots reached 59% and 74% of the simple sum we use. One real 43 kg robot did stand 12 N·s without a step, so 10 is possible.

**10 N·s is a small push.** In one study, experimenters pushed standing people with 12 to 56 N·s. Neither brakes nor balancing without a step protects the robot, or a person, from an ordinary shove.

Our own numbers are simulation or hand estimates. Nothing of ours was built or measured. Written 2026-12-23.

## Terms

- **N·s (newton-second):** size of a push, force times time. 10 N·s is 100 N for 0.1 s.
- **N·s per kg:** push divided by the robot's mass. It equals the speed the push gives the body, in m/s, if the push is level with the weight centre.
- **Weight centre:** the point where the whole mass balances. In our robot it is 0.71 m up.
- **Simple sum (inverted pendulum):** the robot as one mass on a stick. It can stop itself without a step only if `speed / ω` is less than the distance to the edge of the sole, with `ω = √(g / height)`.
- **Hip swing:** throwing the trunk forward or back to gain a little more.
- **Braked:** every joint locked. The robot is a statue on springs.

## The hand sums for our robot

Inputs come from [ROBOTSTOP](../../topics/ROBOTSTOP.md) lines 186 to 200 and its `hand.py`. Mass 45.5 kg (43.5 kg plus 1 kg in each hand). Weight centre h = 0.71 m. The push lands H = 1.02 m up, for 0.1 s. The sole edge is e = 0.09 m ahead or behind and 0.125 m to the side.

**Step 1. Simple sum, instant push.**
ω = √(9.81 / 0.71) = 3.717 per second.
Speed limit = 3.717 × 0.09 = 0.335 m/s.
Push level with the weight centre: 45.5 × 0.335 = 15.2 N·s, or 0.33 N·s/kg.
Push at the chest: 15.2 × 0.71 / 1.02 = **10.6 N·s**, or 0.23 N·s/kg. To the side: 14.7 N·s.

**Step 2. The push lasts 0.1 s, and the feet push back meanwhile.**
Factor = ωT / (1 − e^(−ωT)) = 0.372 / 0.310 = 1.20.
10.6 × 1.20 = **12.7 N·s**.

**Step 3. The body is not a point.**
The page's own figure "a lean grows by e every 0.36 s" gives the inertia about the floor: (317 − 87) × 0.36² = 29.8 kg·m². We use 29 for tipping forward (estimate). A point mass would be 45.5 × 0.71² = 22.9.
Limit = √(29 × 317) × (0.09 / 0.71) / 1.02 = 11.9 N·s for an instant push.
With 0.1 s (factor 1.17): **14.0 N·s**. This is a best case with perfect ankles and no hip swing.

**Step 4. All brakes closed.**
The soles can resist at most 45.5 × 9.81 × 0.09 = 40.2 N·m. Gravity pulls with 317 N·m per radian. Floor and gears together give 588 N·m per radian.
The soles reach their limit at 40.2 / 588 = 0.068 rad. The robot is lost at 40.2 / 317 = 0.127 rad.
Energy needed to get there = 40.2 × 0.127 − ½ × 40.2 × 0.068 − ½ × 317 × 0.127² = 5.09 − 1.37 − 2.54 = 1.18 J.
Push = √(2 × 1.18 × 29) / 1.02 = **8.1 N·s**.
To the side the same sum (stiffness 1,492, edge 0.125 m) gives 3.87 J and **14.9 N·s**.

**Compared with the simulation** (`robotstop/results/bumps-bumps.json`, counted for this page; braked runs are listed once):

| Push | Braked, front or back | Braked, side | Balancing, front or back, one joint cut / whole limb cut | Balancing, side, same |
|---:|---:|---:|---:|---:|
| hand limit | 8.1 N·s | 14.9 N·s | 11 to 14 N·s | above 14.7 N·s |
| 5 N·s | 0 of 48 fell | 0 of 48 | 0 of 48 / 0 of 48 | 0 of 48 / 0 of 48 |
| 10 N·s | 47 of 48 | 3 of 48 | 2 of 48 / 10 of 48 | 0 of 48 / 0 of 48 |
| 15 N·s | 48 of 48 | 47 of 48 | 48 of 48 / 48 of 48 | 17 of 48 / 24 of 48 |

In every front-and-back cell, most robots did what the hand limit says. The exceptions are the 1 to 10 robots at 10 N·s. The simulation used steps of 5 N·s, so it cannot say where between 5 and 10 a braked robot falls.

**The floor decides the braked limit.** Same sum, other floors:

| Floor stiffness against our guess (20,000 N/m under each sole corner) | Floor and gears together | Braked limit, front or back |
|---|---:|---:|
| four times softer | 249 N·m/rad, less than gravity's 317 | cannot stand at all |
| half | 405 | 5.5 N·s |
| **our guess** | **588** | **8.1 N·s** |
| four times stiffer | 891 | 9.6 N·s |
| rigid floor, our gears | 1,076 | 10.0 N·s |
| rigid floor and rigid gears | no limit | 11.9 N·s |

## What it would change in our design

1. **Keep the rule "keep balancing, do not brake everything" (ROBOTSTOP step 6), but state a smaller reason.** By hand the gain front to back is 3 to 6 N·s on our floor. On a rigid floor with our gears it is 1 to 4 N·s.
2. **Do not present 10 N·s as "a person bumps the robot".** Call it a light knock. The protection near people is a support from above and distance.
3. **Plan with 6 to 9 N·s for the real robot**, until a test says otherwise. That is 59% of 10.6 up to 74% of 12.7 (findings 3 and 4).
4. **Longer soles are the cheapest gain.** 20 mm more at toe and heel raises the simple sum from 10.6 to 10.6 × 0.11 / 0.09 = 13.0 N·s. They also stiffen a braked stance. Cost: the foot catches more easily when stepping.
5. **Delay costs about 3.6% of the push for every 10 ms** before the feet push back: e^(−3.717 × 0.010) = 0.964. A drive that is 1 ms faster gains 0.4%. This gives no reason for a custom drive.
6. **A step is the big reserve.** Published gains are 1.5 to 3.3 times (findings 1, 2 and 4). Our rule forbids a new step after a stop. That is prudent, but it fixes the robot at the low end.

## Findings

"N·s/kg" below is our division, unless marked. The push height differs between studies, and a chest push is harder than a waist push, so compare with care.

| Robot or person | Mass | Largest push reported | N·s/kg | Step? | Evidence |
|---|---:|---:|---:|---|---|
| **Ours, balancing** | 45.5 kg | 10, mostly stands | 0.22 | no | our simulation |
| **Ours, braked** | 45.5 kg | 5 stands, 10 falls | 0.11 to 0.22 | no | our simulation |
| Walker3, legs and torso | 43 kg | 12 | 0.28 | no | measured |
| TUlip, ankles only | 17.9 kg | 3.9 | 0.22 | no | measured |
| TUlip, ankles and hip swing | 17.9 kg | 4.6 | 0.26 | no | measured |
| Sarcos Primus, ankles | 95 kg | not given | 0.23 (author) | no | measured |
| Sarcos Primus, one step | 95 kg | 18 to 24 | 0.19 to 0.25 | yes | measured |
| Valkyrie | 137 kg | 72 | 0.53 | no | simulation |
| Valkyrie | 137 kg | 240 | 1.75 | yes, eight | simulation |
| Adults, ankles | not given | not given | 0.51 | no | measured |
| Adults, with a step | not given | up to 55.5 | 0.76 | yes | measured |

**1. People stop about twice our push per kg without a step.**
- Value: 52 ms with ankles only, 59 with hip swing, 72 with rising on the toes, 77 with a step. Four adults, 60 pushes at the tailbone, 12.1 to 55.5 N·s.
- The unit "ms" fits push divided by weight. Times 9.81 that is 0.51, 0.58, 0.71 and 0.76 N·s/kg. This reading is ours: the paper does not spell it out.
- Source: McGreavy and others, ICRA 2020, section II-C and Table II. [PDF](https://homepages.inf.ed.ac.uk/svijayak/publications/mcgreavy-ICRA2020.pdf)
- Type: measured. Confidence: medium (few people, unit inferred).
- Check: the paper's 0.17 m from ankle to toe, with an assumed 1 m weight centre, gives 3.13 × 0.17 = 0.53 m/s.
- Affects: ROBOTSTOP, "Harder bumps".

**2. Valkyrie in simulation beats the simple sum by a third without stepping, and by 4.5 times with steps.**
- Value: simple sum 53 N·s forward and 78 sideways. A learned program held 72 N·s forward without a step, and 240 N·s with eight steps. Pushes of 0.12 s at the pelvis, 137 kg.
- Source: Yang and others, "Learning Whole-body Motor Skills for Humanoids", equation 6 and Tables II and IV. [arXiv 2002.02991](https://arxiv.org/pdf/2002.02991)
- Type: simulation by others. Confidence: medium.
- Warning: its row of N·s/kg does not match its own masses. 72 / 137 is 0.53, not the printed 0.57. We divide again.
- Affects: BALANCE line 3, ROBOTSTOP step 4.

**3. The closest test to ours: on TUlip, locked joints and ideal ankles have nearly the same limit, and the real robot got 59% of it.**
- Value: 17.94 kg. Locked joints by energy: 6.23 N·s. Ankle strategy, simple model: 6.58. Measured on the robot: 3.9 with ankles, 4.6 with hip swing. Sets of ten pushes at each size, with a load cell.
- Source: Kiemel, MSc thesis, TU Delft, Appendix A (pp. 91 to 92), Tables 9-3 and 10-1 (p. 84). [PDF](https://repository.tudelft.nl/file/File_9753dd3d-005a-4d24-a04d-f3705fc22324)
- Type: measured, and hand sum. Confidence: high for the robot, medium for carrying the ratio over to ours. The locked case was calculated, not pushed. One figure caption says 4.1 where the table says 3.9.
- For our robot the same locked formula gives 45.5 × √(2 × 9.81 × 0.00568) = 15.2 N·s level with the weight centre. That equals step 1.
- Affects: ROBOTSTOP lines 184 and 199.

**4. Sarcos Primus, a 95 kg hydraulic robot, reached 74% of the simple sum.**
- Value, as speed after the push: ankles 0.31 m/s in the model, 0.25 in simulation, 0.23 on the robot. Hip swing 0.43, 0.38 and 0.14. One step 0.54, 0.40 and 0.24. Measured pushes with a step: 18 to 24 N·s.
- Source: Stephens, PhD thesis, Carnegie Mellon 2011, Table 8.1 (p. 158) and p. 78. [PDF](https://www.cs.cmu.edu/~bstephe1/papers/thesis.pdf)
- Type: measured, model and simulation. Confidence: medium. The author says the tests were not meant to find the maximum, and that hip and step tests assumed a half-size foot.
- Affects: BALANCE, "What this does not show".

**5. A real 43 kg robot stood 12 N·s from a swung ball without a step.**
- Value: 12 N·s five times along the front-to-back axis, 5 kg ball at the torso, trunk swing up to 25.7°. The authors say a bigger push would fail at the trunk's joint limit. 1.6 m tall, legs and torso.
- Source: Walker3 paper, section VI-A and Table II. [arXiv 2108.03826](https://arxiv.org/pdf/2108.03826)
- Type: measured, but the push is the ball's mass times speed, not a force reading. Confidence: medium. Foot length and push height were not found in the text.
- Why it matters: almost our mass. It is the best evidence **against** our lowered 6 to 9 N·s.
- Affects: ROBOTSTOP, "Harder bumps".

**6. "Balancing" is not one thing. The same real robot held 69 N or nothing, depending on one part of its program.**
- Value: Unitree G1, sideways hand pushes at shoulder height, steps switched off. Median largest force held: 69 N with a fast "hold" layer, 0 N without it, 12 test blocks each. Between 40 and 80 N: 42 of 49 held, against 0 of 6.
- Delay: about 3.7% of the holdable force per 10 ms, by formula and in simulation. Delay in the drives costs as much as delay in sensing.
- Source: Kim and others, "Hold Before You Step", 2026, Proposition 1 and section VI-F. [arXiv 2611.38538](https://arxiv.org/pdf/2611.38538)
- Type: measured (forces), simulation (delay). Confidence: medium: a recent preprint. No N·s are given for these blocks. The robot without the hold layer was not braked.
- The maker lists about 35 kg for the G1 ([Unitree](https://www.unitree.com/g1)). So 69 N is 2.0 N/kg. A long push on our robot at 1.02 m may reach 45.5 × 9.81 × 0.125 / 1.02 = 55 N sideways (1.2 N/kg) and 39 N forward, by hand.
- Affects: BALANCE, "What the drive needs"; ROBOTSTOP step 6.

**7. Leaning a hand on a wall nearly doubles the push.**
- Value: 15.6 N·s without the wall, 29.4 with a well-chosen contact. Standing, pushed forward at the pelvis, Alex robot. The hardware tests could not measure push size.
- Source: McCrory and others, 2026, Table II. [arXiv 2610.00823](https://arxiv.org/pdf/2610.00823)
- Type: simulation by others. Confidence: medium. The mass was not found in the text, so no N·s/kg.
- Affects: a possible later rule. No change now.

**8. Real shoves are bigger than our test.**
- Value: 12.1 to 55.5 N·s by experimenters on standing people (finding 1). In rows of people, pushes with a punching bag passed 75 and 90 N·s.
- Source for the rows: "Forward propagation of a push through a row of people", results on propagation. [arXiv 2503.19104](https://arxiv.org/pdf/2503.19104)
- Type: measured. Confidence: high that such pushes occur, low as a typical accident.
- Affects: ROBOTSTOP lines 11, 32 and 184.

**9. Our smaller-push results fit the same sums.**
- [ROBOTPACK](../../topics/ROBOTPACK.md) line 105: 6 N·s front or back and 9 N·s sideways survived with stiff joints and no balancing. [RECOVER](../../topics/RECOVER.md) line 343: 5 and 8 N·s, 40 of 40 stood. All lie below the braked limits of 8.1 and 14.9.
- The 16 kg robot of [BALANCE](../../topics/BALANCE.md): 3.6 / 16 = 0.23 N·s/kg, the same as the simple sum for the big robot. Its limit was the ankle motor, not the sole, so the match is partly chance.
- Type: our simulation and hand sums. Confidence: medium.

## Contradictions with our pages

| Page and line | What it says | What we found |
|---|---|---|
| ROBOTSTOP 199 | 10.6 and 14.7 N·s "are upper limits" for a robot that only pushes with its feet | Not upper limits for our 0.1 s push. With the push time it is 12.7, and with the body's inertia about 14.0 (steps 2 and 3). `hand.py` line 34 says the same thing |
| ROBOTSTOP 184 | "Balancing is much better than closed brakes at 10 N·s" | True on our guessed floor. 10 N·s sits just between the two limits, so this one test size shows the largest possible contrast. On a rigid floor the braked limit is 10.0 |
| ROBOTSTOP 11, 32 | Keep balancing near people, because a 10 N·s push fells a braked robot | The rule stands. But 15 N·s fells both from front or back, and people push harder than that |
| ROBOTSTOP 209 | Warns only that a soft floor is bad for closed brakes | It works both ways: a firmer floor than ours helps closed brakes |
| BALANCE 3 | A robot that may not step "cannot do much better" than its result, because of feet and ankles | Hip swing added 18% on real TUlip, and 34 to 39% in two simple models (findings 3 and 4) |

The page's "a braked one fell at 10 already" (line 199) agrees with step 4.

## What remains unknown

- **Nobody seems to have published a push test of a humanoid with all brakes closed.** One general search for locked or frozen joints and pushes gave manuals and fall papers, no such test. The search was short.
- The stiffness of a real sole on a real floor. Our 20,000 N/m per corner is a guess. A search for measured values was not possible: the search budget ran out.
- Where between 5 and 10 N·s our braked robot falls, and where between 10 and 15 the balancing one does.
- How our balance program does after real sensor delay on a 43.5 kg robot. The delay tables in BALANCE are for 16 kg.
- Whether brakes slip in a hard push. By hand the ankles need about 20 N·m each at the sole's limit. The simulated brakes hold 60 N·m or more on heavy joints and 14 or more on the others.
- The foot length of Walker3 and the mass of Alex, needed for a fair comparison.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**Card 1. Does the floor decide "brake or balance"?**
- Question: how do both limits move with floor stiffness?
- Why: the main reason for ROBOTSTOP step 6 rests on a guess.
- Method: repeat the bump study at floor stiffness × 0.5, 1, 4 and 16, pushes of 5 to 14 N·s in steps of 1, front and back, 24 robots.
- Expected by hand, braked: 5.5, 8.1, 9.6 and just under 10.0 N·s. Balancing: 11 to 14 on all but the softest.
- Would change our minds: less than 1 N·s between the two on a firm floor. Then closing the brakes is as good, and simpler.
- Load: heavy. Priority: high.

**Card 2. Push an unpowered dummy.**
- Question: is step 4 right on a real floor?
- Why: it tests floor, sole and locked stance without a drive or a motor.
- Method: a rigid frame with our mass, weight centre and soles. Swing a known weight through a load cell. Tether the frame from above. Nobody inside its fall radius.
- Expected: 11.9 N·s at 1.02 m if everything is rigid and the inertia is 29 kg·m². Less with rubber soles.
- Would change our minds: a limit under 6 N·s, or a stiffness under 317 N·m/rad.
- Load: hardware, no power. Priority: high, once a foot design exists.

**Card 3. How much does delay cost the big robot?**
- Method: add 0, 10, 20 and 40 ms to the balance program's sensing in the bump study, pushes in 1 N·s steps.
- Expected: limits fall to 96, 93 and 86%.
- Would change our minds: more than twice that loss. Then the program, not physics, sets the limit.
- Why: it sets what the bus and computer must deliver. Load: heavy. Priority: medium.

**Card 4. One rescue step after a stop.**
- Question: should a robot with one stopped joint be allowed one step when pushed over its limit?
- Why: a step is the only large reserve in the literature.
- Method: bumps of 10, 15 and 20 N·s. Compare "never step" with "one step if the simple sum says lost".
- Expected: Stephens' model gives 0.54 / 0.31 = 1.7 times, so about 18 N·s. Less if the stopped joint is a knee.
- Would change our minds: more falls than "never step" at 10 N·s.
- Load: heavy. Priority: medium.

**Card 5. Longer soles.**
- Method: sole edge at 0.09, 0.10 and 0.11 m, both rules, stepping falls counted too.
- Expected: simple sum 10.6, 11.8 and 13.0 N·s.
- Would change our minds: more trips while stepping than falls saved.
- Why: cheap, and it helps with brakes open or closed. Load: heavy. Priority: medium.

## Sources

Opened and read in part (the sections named):

- McGreavy and others 2020: experiment, Tables I to III.
- Yang and others 2020 (arXiv 2002.02991): equation 6, results, Tables II, IV and V.
- Kiemel, TU Delft thesis: robot data, chapters 5, 7, 9 and 10, Appendix A.
- Stephens 2011 thesis: section 3.3, p. 78, section 8.1 with Table 8.1.
- Walker3 (arXiv 2108.03826): robot description and section VI-A.
- Kim and others 2026 (arXiv 2611.38538): text through section VI-F and part of the conclusion.
- McCrory and others 2026 (arXiv 2610.00823): results section.
- Push through a row of people (arXiv 2503.19104): method, propagation results, supplement text.
- Unitree G1 product page: weight and size, through a page summary.
- Duburcq and others (arXiv 2203.01148): discussion only. About 190 N·s with steps in simulation, for a 135 kg exoskeleton with a dummy. Not used above.
- HECTOR (arXiv 2409.14342v3), through a page summary: 16 kg robot pulled by a falling 5 kg weight. It gives no push in N·s, so it is not used.
- SURENA-Mini (arXiv 1710.10598): robot table and experiment. No push size given.
- Faraji and others (arXiv 1811.03984): push results only. Up to 200 N·s in simulated walking on Atlas. Not used: not a standing test.
- Our own: ROBOTSTOP and BALANCE in full; RECOVER and ROBOTPACK in part; `robotstop/hand.py`, `__init__.py` and `bumps-bumps.json`; the gear entry in `gearing/catalog.py`.

Could not open: a second TU Delft thesis on Valkyrie and Atlas pushes (page not found); a DLR paper on the robot TORO (refused); Missura 2020 on capture steps (file too large); the NAO push-recovery manual (no answer); an RBQ emergency-stop manual (page not found).

Seen only in search results, not opened: the M2V2 capturability papers, and Mille and others 2003 on when people step.
