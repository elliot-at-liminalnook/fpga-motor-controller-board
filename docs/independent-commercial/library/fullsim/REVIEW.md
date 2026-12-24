# Review: from one joint to the full robot in simulation

**The four files are mostly sound, and nearly every quoted number we could open is on its page. Six conclusions need repair before anybody builds on them.** None of them changes the choice of drive, brake or stop boards.

1. **Two files give different answers to the same sum.** The arm on a MuJoCo friction brake creeps at 10 mm/s in one file and 24 mm/s in the other. They used different arms. For the project's present inputs, 24 is right.
2. **The detailed joint in `actuator.md` is not a real arm.** Its inertia is too small for its load. Sister pages already found this, and the file does not say so. Its "42% rotor", "23 Hz" and "69 N·m" all move with a real arm.
3. **"9.4 kN/m, half of our floor" is weak evidence.** The fit had its damping at the edge of the allowed range. Use it as a reason to press a real sole, not as a floor value.
4. **"Our limits would stop a healthy walk" depends on borrowed gains.** The loads are also the worst robot's, not the usual ones. The clash is likely, but its size is not known.
5. **"Foot landings cannot use a load motor on the bus" is too wide.** The damping used belongs to a small demonstration joint. The limit depends on the joint tested.
6. **Two "nobody has done it" statements have counter-examples.** Brake stops of a whole industrial arm were simulated and compared with measurements. Random lateness for each joint was used in training a humanoid.

Written 2026-12-23. Reading and hand sums only; nothing was run. Project numbers are our simulation or estimates. Nothing has been built or measured.

**How sources were read.** "Text" means we read the words of the PDF. "Reader" means a tool that summarises a web page, so details are second-hand.

## Claims checked

### `engines.md`

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| 1 | Cube errors 13.5, 14.9 and 25.1%. Cassie loss 38.0 and 30.0 | **Upheld** | [arXiv 2110.00541v3](https://arxiv.org/pdf/2110.00541v3), Tables V and VI, text |
| 2 | One controller: 95.7% at home, 3.6% in MuJoCo | **Upheld, but it does not carry over to falls** | [PolySim](https://arxiv.org/html/2510.01708v1), Table I, reader. "Success" there means following a recorded motion within 0.5 m. It is not a count of falls. Another row of the table, trained in IsaacGym, kept 50% in MuJoCo. The file shows the harshest row |
| 3 | The fitted landing stiffness is under half of ours | **Number upheld, use corrected** | See objection A |
| 4 | Joint friction creeps in MuJoCo | **Upheld** | [Source code](https://raw.githubusercontent.com/google-deepmind/mujoco/main/src/engine/engine_core_constraint.c): the stiffness of friction rows is set to zero. Reader |
| 4 | The creep is 10 mm/s | **Corrected to 24 mm/s for our inputs** | See objection B |
| 5 | A default MuJoCo foot sinks 0.4 mm, ours 2.8 mm | **Arithmetic upheld, size not usable** | The formula treats the robot as one mass on one contact. Eight contacts share the load, and MuJoCo scales each contact by the inertia it feels at the foot. These push in opposite directions. Only a run can settle it. The file rightly says "low" for the size |
| 5 | A quadruped sank up to 3.1 cm in MuJoCo at 1 ms | **Upheld** | [CENIC](https://arxiv.org/html/2511.08771v1), VII-C, reader. The robot was dropped, and the authors call it a speed test only |
| 7 | Newton has a shared battery with cut-offs | **Upheld** | [Newton page](https://newton-physics.github.io/newton/latest/concepts/actuators.html), reader. By default there is no upper voltage limit, so the over-voltage cut-off must be set |
| 8 | Drake reads joint dry friction since 1.60.0, stepped models only | **Upheld** | [Release notes](https://drake.mit.edu/release_notes/v1.60.0.html), reader |
| 9 | MuJoCo 27,000 and 13,000 steps/s | **Plausible, chart only** | [arXiv 2405.17020](https://arxiv.org/pdf/2405.17020), Fig. 6, text. The axes and the "preliminary" remark are there. The bar heights are not printed, and we did not measure them |
| 9 | Ours needs 0.48 s per simulated second for 24 joints | **Out of date** | That is the robot body alone, called through Python (`openstack/robot/README.md` 96). The compiled runner *with drives* does 4.4 times real time, or 0.23 s ([ENGINE](../../topics/ENGINE.md) line 19). `actuator.md` uses the newer figure |
| 10 | 2.5 to 5.4 cm from reality; MuJoCo Warp varies by 2.15 cm | **Upheld** | [arXiv 2607.13059](https://arxiv.org/pdf/2607.13059), Table IV, text. The measured things are cubes hit by the ball, not the ball. MuJoCo Playground also varies, by 1.39 cm |
| 11 | MuJoCo and Drake relax one contact rule while sliding | **Upheld** | [arXiv 2304.06372v3](https://arxiv.org/html/2304.06372v3), Table II, reader |
| 12 | 81% of locks and 53% of power losses survived | **Upheld** | [arXiv 2602.05596](https://arxiv.org/html/2602.05596v1), Table II, reader. Version 2 has the same averages |

### `actuator.md`

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| Table | Rotor 0.128, swing 23 Hz, twist 10.7 mrad | **Arithmetic upheld, meaning corrected** | See objection C |
| Table | A closed brake is stable up to 1.04 and 0.80 ms | **Slightly too kind** | These limits ignore the friction law's own damping (0.3 of critical, `plant.hpp` line 49) and the way the short model steps (`joint.hpp`, `mech`). By our hand sum the limit is 1.67 ÷ swing, not 2 ÷ swing: 0.87 and 0.66 ms. Medium confidence. The advice "not 1 ms" gets stronger, and 200 µs stays fine |
| Top, 14 | Drives and robot can exchange every 0.2 ms | **Weaker than stated** | See objection D |
| 3 | 24 mm/s creep | **Upheld for our inputs** | 0.1 ÷ 0.9 × 56.1 ÷ 105.3 = 0.059 rad/s. Times 0.4 m = 24 mm/s |
| 4 | Play 5 to 15 and 2 to 5 mrad | **Upheld** | [arXiv 2501.05204](https://arxiv.org/html/2501.05204), Eq. 19, Table VI, reader |
| 10, 11, 13 | 12.2 µs; policies on the analytical model could not take a step; 0.740 to 0.966 N·m | **Upheld** | [arXiv 1901.08652](https://ar5iv.labs.arxiv.org/html/1901.08652), reader |
| 12 | "Few fitted numbers match or beat a network" | **Heading refuted by its own third example** | [arXiv 2612.10060](https://arxiv.org/html/2612.10060), Table I, reader: the network was better in all three settings, 0.17 against 0.21°, 0.14 against 0.17°, 0.15 against 0.19°. The file quotes only one of the three. Say "come close to". The advice for Level 4 can stand, because a formula is easier to check |
| 12 | A network failed where added static friction helped | **Upheld** | [arXiv 2503.01255](https://arxiv.org/html/2503.01255), VI-B, reader |
| 15 | No mechanical brake in the 58 checks | **Upheld** | `twin/study.py` line 75 is the only "brake", and it shorts the windings. The jump in ROBOTPACK and the ramp in ROBOTSTOP are in the code as described |
| 16 | No published robot simulation with a brake, checked on hardware; the nearest is a patent | **Corrected** | See objection E |

### `environment.md`

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| 1 | 165 unsafe runs against 5 | **Number upheld, reading corrected** | [Avis](https://arxiv.org/pdf/2106.14959v1), Table III, text. One bug can cause many unsafe runs, as the authors say. The 165 are not 165 problems; the new bugs were 10. The tool also skips redundant tests, so aiming is not the only cause |
| 2, 3 | 5% window; 20% and 40%; 47% | **Upheld** | Same paper, section III and case APM-16682, text |
| 4 | 10, 22 and 81 of 228 bugs; three teams still had bugs | **Upheld** | [Timperley and others](https://www.clairelegoues.com/assets/papers/TimperleyCrashing2018.pdf) and [DRC paper](http://chenggang-liu.com/publications/jfr-what.pdf), section 2.4, text |
| 8 | 23 quick checks, one slow, 27 simulated | **Upheld** | Counted in our stored moteus copy |
| 9 | Late contact adds energy | **Upheld** | [De Stefano and others](https://elib.dlr.de/134108/1/de_stefano_tro.pdf), II-A and Fig. 23, text |
| 9 | The delay must stay below 0.9 ms; foot landings cannot use the bus | **Corrected** | See objection F |
| 12 | Flaky tests "from 11% to 74%" | **Lower end wrong** | [arXiv 2311.18768](https://arxiv.org/html/2311.18768v1), reader. The introduction says 1% (the web version prints the digit twice, which we first read as 11%). Table 3 has setups at 0 and about 1%. Say "from about 0 to 74%". We could not confirm "60% in four of five": Table 11, as read, shows three above 60% |
| 12 | About 47% of failures also fail elsewhere | **Upheld** | [arXiv 2503.08936](https://arxiv.org/html/2503.08936v2), reader |
| 15 | A Go2 with an arm stayed up in 14 to 20 of 20 tries | **Upheld** | [FT-WBC](https://arxiv.org/pdf/2606.24466), Table 3, text, first of its two result columns. The task itself succeeded in only 9 to 19 of 20 |
| 16 | Real success 23 points lower, same ranking | **Upheld** | [arXiv 2612.11498](https://arxiv.org/html/2612.11498), 5.5, reader |
| Sizes | 1,440, 300, 2,484, 59, 299, 77 and 781 runs | **Upheld** | Repeated by hand |

### `controllers.md`

| Finding | Claim | Verdict | Our evidence |
|---|---|---|---|
| Table | Berkeley Humanoid Lite has six ready ONNX files | **Upheld** | [Checkpoint folder](https://github.com/HybridRobotics/Berkeley-Humanoid-Lite/tree/main/checkpoints), reader |
| Top, 2 | "Real humanoids measured 9 to 14 ms from command to effect" | **Corrected** | Asimov 1 measured motion: 13 to 14 ms ([text](https://arxiv.org/pdf/2612.03747), over 5 steps). Booster's 9 to 12 ms is a round-trip *message* time ([IV-C](https://arxiv.org/html/2506.15132), reader). So only one robot stands behind "command to motion" |
| 3 | Fails above 17 ms, or 32 ms after training | **Upheld** | [arXiv 2011.02404](https://ar5iv.labs.arxiv.org/html/2011.02404), reader |
| 4 | Wider training cost 10% speed error and 29% more rolling | **Upheld** | Asimov paper, tables, text |
| 6 | Gains 100, 150 and 40; speed 0, torque 0 | **Upheld** | [`g1.yaml`](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_gym/main/deploy/deploy_real/configs/g1.yaml) and `deploy_real.py`, reader |
| 6, 7 | Our limits stop a healthy walk | **Direction upheld, size corrected** | See objection G |
| 8 | One false time-out every 8 s at 1% loss | **Upheld** | 24 × 50 × 0.01² = 0.12 a second |
| 9 | A negative limit switches the smoothing off | **Upheld** | moteus `bldc_servo_control.h` lines 288 to 292 |
| 10 | The script notices neither old data nor motor faults | **Upheld** | `deploy_real.py`, reader |
| 11 | No open, licensed controller for a failed joint | **Upheld so far** | We found one more candidate, for a four-legged robot. [Its repository](https://github.com/ACT-legmotion/ACL-ActionLearner) promises code after acceptance and shows no licence |
| 12 | One late joint is untested everywhere | **Corrected** | See objection H |

## The main objections

### A. The 9.4 kN/m floor

- **The damping sat at its limit.** The search allowed Drake's dissipation from 0 to 3 s/m (Table III). The answer was 3.0 (Table VI). The paper also shows that stiffness and dissipation trade against each other. So a wider search could give another stiffness.
- **The better fit had no opinion on stiffness.** MuJoCo had the lower error, 30.0 against 38.0, and hardly reacted to its stiffness.
- **The number holds more than the sole.** The authors name rubber pads and other give in the robot. Our model already has separate gear springs, so using 9.4 would count some softness twice.
- **It is per contact point of another robot.** We found no count of contact points in the text.
- **What stands:** our floor is a guess near an edge. That comes from our own table (2 of 24 at 10 kN/m, 23 of 24 at 20), not from Cassie. Cards B and C of `engines.md` are the right answer.

### B. 10 or 24 mm/s

- `engines.md` takes a 4.4 kg mass at 0.4 m: 0.705 kg·m², without the rotor.
- `actuator.md` takes the project's inputs: 0.18 + 0.128 = 0.308 kg·m².
- With the mass at 0.4 m *and* the rotor: 17.28 ÷ 0.833 = 20.7 rad/s², so 8.8 mm/s.
- **Use 24 mm/s to check a copy of today's model, and about 9 for a real weight at the hand.** The two test cards (D and C4) must name the inertia, or a correct run will look like a failure.
- Both files reach the same advice, and it holds: keep the brake in our own drive model.

### C. The arm behind `actuator.md`

- 17.28 N·m with 0.18 kg·m² needs at least 17 kg within 10 cm of the joint. The [guess review](../guesses/REVIEW.md) and [true arms](../followup/true-arm.md) say so. `actuator.md` builds its tables on it without a warning.
- By hand, with 4.4 kg at 0.4 m instead:

| Quantity | In the file | With the weight at the hand |
|---|---:|---:|
| Rotor's share of the inertia | 42% | 0.128 ÷ 0.833 = 15% |
| Gear swing | 23 Hz | √(1614 ÷ 0.108) = 122 rad/s, 19 Hz |
| Energy at 6 rad/s | 5.5 J | ½ × 0.833 × 36 = 15 J |
| Gear torque, 105 N·m brake, rigid gear | 69 N·m | 17.3 + 0.705 × 87.7 ÷ 0.833 = 92 N·m |

- **Consequence:** limits A1, A2, A8 and A9 are tied to the old arm. Set them again from whichever arm the [true-arm page](../followup/true-arm.md) leads to.
- The method, comparing each level with the one above it, is not affected.

### D. The 0.2 ms exchange

- The wrist with play is wrong by 6.2, 9.0, 8.3, 11.6 and 5.8% at 50, 100, 200, 500 and 1,000 µs (`openstack/SPEC.md` lines 418 to 423).
- The error does not shrink steadily, so this row has not settled even at 50 µs. `actuator.md` leaves out the 100 µs column, where that shows.
- At 200 µs the step alone uses 8.3 of the 10% that limit A7 allows.
- **So 0.2 ms is a candidate for searches, not a proven setting.** Keep 50 µs for wrist verdicts until card C2 has run. That table had no brake in it, as the file says.

### E. Brake stops have been simulated and measured

- Dietz and Verl (2011) simulated the braking of a whole industrial arm and compared it with measurements. The behaviour was right in general, but the match was not yet good enough for them. They asked for better masses and better brake torque curves ([record](https://search.isc.ac/inventory/49/3414969.htm), abstract, reader). An earlier paper with Pott (2010) used a KUKA KR16, by a search summary only.
- Our own [reality page](../reality/faults.md) line 102 already lists it. `actuator.md` names a patent as the nearest work.
- We saw no sign of a gear spring, play or grip delay in the abstracts. So the narrow gap may be real.
- **Why it matters:** the one published check we know says the brake curve and the masses decide the error. Those are exactly the inputs we guess.

### F. Load motor and foot contact

- **The damping is from another joint.** 6.4 N·m·s/rad belongs to the small demonstration robot. The heavy joint's stored setting is 0.4787 N·m per turn/s at 14:1. That is 0.4787 ÷ 6.283 × 196 = 14.9 N·m·s/rad.
- **Knee:** 14.9 ÷ 7,200 = 2.1 ms, not 0.9. Our trial had 1.8 ms in the middle and 5.2 ms at worst. So it passes on average and fails at the worst moment.
- **The 0.3 m lever is assumed.** A knee stands nearly above the foot, so the upright springs act on a short lever. The *sideways* springs of our floor (10 kN/m per corner, `body.cpp` line 51) act on about 0.41 m: 4 × 10,000 × 0.41² = 6,700 N·m/rad. So the size is about right, for another reason.
- **Ankle pitch:** 4 × 20,000 × 0.09² + 4 × 10,000 × 0.06² = 790 N·m/rad. The delay limit becomes about 19 ms.
- **Better wording:** "Do not close a stiff knee landing over the bus. An ankle may work." Card 7 should test both. All of this is a rough sum that ignores gears and current limits.

### G. Stop limits against learned walkers

- **The loads are not "usual".** The [STEPPING](../../topics/STEPPING.md) table is the worst robot that finished, at 12:1.
- **The gains are borrowed.** With our own stored gains (400 N·m/rad, ankle pitch 600), the same loads give:

| Joint | Error at RMS load | Error at the peak |
|---|---:|---:|
| Knee | 0.075 rad | 0.18 rad |
| Hip roll | 0.061 rad | 0.13 rad |
| Ankle pitch | 0.024 rad | 0.07 rad |

- So the 0.10 rad rule would trip at peaks, not at the ordinary load. A learned walker usually wants softer gains, so the file's case remains the likelier one.
- **The drive limit is slightly off.** [PACKAGE](../../topics/PACKAGE.md) says to scale turns by 15/14 at 15:1. That gives 0.22 rad and 6.3 rad/s, not 0.21 and 5.9.
- **The top of the file leaves out that PACKAGE already forbids 0.5 turn for walking** and names 0.6 rad. The table further down does say it.
- **What stands without any run:** the rules "faster than ordered", "order jumps" and "motor torque against plan" compare with a speed and torque that these programs always order as zero. Those rules need a second form. Card 1 comes first.

### H. Lateness of single joints

- [ULC](https://arxiv.org/html/2507.06905) trains a Unitree G1 with a random hold drawn for *each joint* at each step, with probability 0.5. Reader.
- It is not one joint that stays late, and the paper does not test the effect by itself.
- **Better wording:** "Random lateness per joint has been trained. One lastingly late joint is untested in what we found." Card 3 stays worth running, and ULC's method is a cheap thing to copy.

## Where the files disagree with each other

| Topic | One file | The other | Suggested answer |
|---|---|---|---|
| Creep on a friction brake | 10 mm/s | 24 mm/s | 24 for today's inputs (objection B) |
| Speed of our own simulation | 0.48 s, body only, through Python | 4.4 times real time with drives | The second |
| When to add MuJoCo | Priority 1, "now" | Priority 3 in `environment.md` and `actuator.md` | After the floor scan and the true arm. Both need no download, and both change the inputs of every later comparison |
| Robots needed for "under 5%" | 72, two-sided | 59, one-sided | Both sums are right. Choose one rule before scoring |

**On "MuJoCo now".** The direction is reasonable: one home-made engine decides our falls. But the main support is a study of learned motion copying, and learned programs adapt to their own engine. Our program is written by hand. The stronger argument is the file's own: no other engine has checked our *soft* floor on a jointed robot.

## What we did not check

- MuJoCo, Newton, Genesis, Gazebo and Pinocchio version numbers and dates.
- MuJoCo's delay buffers and motor model. The part of the reference that describes them did not load.
- The four-legged and simulator studies behind `engines.md` finding 13 and `actuator.md` findings 5 to 9, beyond the fitted delay of 7.5 ms, the inertia about four times the expected value, and the 5° offset, which the reader confirmed.
- The Mars lander, satellite and Starliner reports in `environment.md`. We only confirmed that the NASA paper exists.
- The classical controllers in `controllers.md`, except OpenLoong's rates (200 Hz and 1 kHz, confirmed by reader).
- The run times derived from file dates in `environment.md`. Two dates are thin evidence.
- Full texts of the two Dietz papers. The Fraunhofer page refused us.
- Any published stiffness of a humanoid's sole. One search gave no usable figure.
- Whether any claim here survives a run. We ran nothing.
