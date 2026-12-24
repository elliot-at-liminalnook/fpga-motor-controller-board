# A testing environment for the whole robot: plant faults by phase, score them in pairs, and put the stop board in the loop first

**Keep our open simulator. Change what we test with it, and what becomes real first.**

1. **Plant faults where the robot changes what it is doing.** Random moments miss short windows. One drone study found 165 unsafe runs by aiming at mode changes, and 5 by random choice, with two hours for each flight task.
2. **Test what we left out:** a wrong joint name, a missing report, two faults, a dead balance program, and a person who presses stop.
3. **Make the stop board real before the joint.** It is our own design, it is cheap to test without motion, and no simulator can tell us that its wires go to the right joint.
4. **Simulate a load-motor bench before closing stiff foot contact through one.** Message delay can add energy that the real robot does not have. An earlier flat "do not" fell in the [second check](SECOND.md): our sum mixed two joints.
5. **Simulation will not find everything.** Three strong teams at the DARPA Robotics Challenge tested a lot in simulation and on real robots, and still had bugs that caused falls or poor runs.

Reading and hand sums only, 2026-12-23. No simulation or test was run. One command asked for the Python version, which the brief did not allow; it ran no program of ours. Project numbers are simulation or estimates. Nothing has been built or measured.

## Terms

- **Fault injection:** breaking something on purpose, at a known time, to see what the rest does.
- **Scenario:** one written test: robot, task, fault, moment, and what counts as a pass.
- **Hardware in the loop (HIL):** a real part runs against a simulated rest.
- **Load motor:** a second motor on the same shaft. It plays the part of the simulated robot.
- **Paired test:** the same simulated robot, joint and moment, run once with each rule.
- **Flaky test:** the same test sometimes passes and sometimes fails.
- **Limp:** no torque. **Frozen:** the drive's program hangs and its output stays on.

## What it would change in our design

| Today | Change | Why |
|---|---|---|
| The stop rule was tested in its own study program | Turn it into scenario files that the shared runner can play | Finding 11 |
| One moment per robot, drawn by lot | Keep that for rates. Add one run at each change of phase | Findings 1, 2 |
| One joint stops, and the right joint is reported | Add wrong, missing and late names, and pairs of faults | Findings 3, 12 |
| A run ends as "fell" or "did not fall" | Four outcomes: fell, still moving, standing, invalid | Finding 10 |
| Stage 3 (simulated robot) leads straight to stage 4 (a real joint) | Add a stage with the real stop board and a simulated joint | Findings 6, 7 |
| A test of one joint feeds nothing back | A measured value outside its range makes the robot results that used it out of date | Finding 5 |

**Nothing here argues for a custom drive.** The maker of moteus already tests its control code in simulation and on a two-motor bench, and both are open (finding 8). That supports buying. It does not test our stop.

## The design

### Scenario library

Each scenario names a task, a phase, a joint, a fault, its size, what the robot computer is told, and the supply wiring.

| Group | What it holds | Size by hand | When |
|---|---|---|---|
| A. Known answers | Free fall, statue on one foot, nothing stops, a fault that must fell the robot, a planted scoring error | about 20 runs | Every change |
| B. One fault, whole grid | 24 joints × 5 faults × 4 tasks × 3 phases | 1,440 runs for each simulated robot | Every new rule |
| C. Phase changes | Foot lifts, lands, weight shifts, plan stops, brake takes over | 12 leg joints × 5 changes × 5 faults = 300 | Every new rule |
| D. Reports | Wrong joint, no report, late, two reports, a false alarm | Same robots as B | New |
| E. Two faults | A chosen list, not every pair | 24 joints make 276 pairs. With 3 faults each, 276 × 9 = 2,484 runs per robot and moment | New |
| F. Computer and people | Balance program dead, bus lost, stop button pressed, wrong mode ordered | about 10 kinds | New |
| G. Healthy long runs | Hours of ordinary work, counting false stops | see finding 13 | Before each real stage |
| H. Worst case on purpose | Weak brake, soft floor, late news and heavy load together | about 20 | Each new input value |

The five faults in B: frozen, limp, false alarm, wrong torque, slipped angle. [The joint's own fault list](../../../../independent/commercial/joint/cases/faults.py) has many more. Run those on the joint first, and carry only the different *motions* they cause up to the robot.

**Time, roughly.** Two saved result files were written 11 minutes apart, and the second holds 1,898 runs. That is at least 2.9 runs a second, if nothing was reused from an earlier run. Group B would then take 1,440 / 2.9 = 500 s for each robot, or 5.5 hours for 40 robots. Low confidence.

### Scoring

**Check the test before the robot.** A run is invalid if:
- the fault did not take effect. A separate signal must show it, for example the torque really went to zero;
- the same robot falls when nothing is stopped;
- the time step, energy account or solver check fails.

**Then report separate numbers, never one total:** outcome, time until noticed, which joint was blamed, healthy joints lost, hand travel past the plan, speed of hands and head, lean and speed at the end. Give fallen and standing robots separately.

**How many robots?**

| Question | Hand rule | Robots |
|---|---|---:|
| Show that at most 5% fall, one-sided 95% | none falls: ln 0.05 / ln 0.95 | 59 |
| At most 1% | ln 0.05 / ln 0.99 | 299 |
| Show that rule A beats rule B on the same robots | 6 robots change one way, none the other: 2 × 0.5⁶ = 3.1% | as many as it takes |

These count *robots*, not runs. Twelve joints on one robot are not twelve robots.

### From the simulator to a real robot

| Stage | Real | Simulated | Faults allowed | Must be shown before going on |
|---|---|---|---|---|
| 0 | Nothing | 24 joints, with real clock and the maker's serial code | All | Late messages stop the program as written |
| 1 | **Stop board alone**, with a test board that imitates one drive | Joint and drive signals | Every wire broken or stuck, board processor stopped | Each output within its written time. Every planted wiring mistake found |
| 2 | One bare drive, no motor | 23 drives in memory | Data cable out, reset, silence | Reply times. Reset and health wire do what the model says |
| 3 | One joint with a weighed arm and its brake | The robot runs beside it and does not touch it | Planned stop, cable, cut, then a frozen drive | The locked prediction, as in [BENCHDAY](../../topics/BENCHDAY.md) |
| 4 | One joint on a load motor | The other 23 and the body | Same | First replay recorded robot torque. Close the loop only for slow motion (finding 9) |
| 5 | One limb, held by a stand | The rest | One at a time | Each joint's signs and wiring, end to end |
| 6 | Whole robot, held from above | Runs beside it | Start with reading only, then checks that count and cannot act | The [clean hours](../../topics/FALSESTOP.md) |

- **No person within reach of a powered joint at any stage.**
- **Limp and frozen faults on a real robot need the overhead support.** The [support pages](../support/) treat that.
- **Swap only one thing at a time.** The same scenario file runs before and after.
- **A real run has no hidden truth.** Our format already answers "cannot tell" there, which is right ([SPEC](../../../../independent/commercial/openstack/SPEC.md) line 282).

## Findings

**1. Aiming faults at mode changes finds far more than random timing.**
- *Value:* unsafe runs found in 2 hours for each approach and workload: 165 aimed, 70 with a learned guess plus the same aiming, 5 random, 2 learned guess alone. The aimed search found 10 unknown bugs in two open drone programs. It reported no false finds.
- *Source:* Avis, [arXiv 2106.14959](https://arxiv.org/pdf/2106.14959v1), section VI, Tables II and III.
- *Type:* others' simulation of real flight code. *Confidence:* high for drones. Medium for us: a walking robot changes phase far more often.
- *Affects:* `studies/robotstop/study.py`, function `moment`.

**2. Random moments need many runs to hit a short window.**
- *Value:* in Avis one bug sat in 4 s of an 80 s flight, or 5%. By hand, a 98% chance of one hit needs ln 0.02 / ln 0.95 = 77 runs. A 50 ms window in 10 s of walking is 0.5%, which needs 781.
- *Source:* same paper, case APM-16682. It says random search needs nearly 10 hours.
- *Type:* estimate from their numbers. *Confidence:* high for the sum. The 50 ms window is our example.
- *Affects:* `topics/ROBOTSTOP.md`. Its 76 stepping robots give a rate over random moments. They cannot show that no bad instant exists.

**3. Fault-handling code is a weak spot.**
- *Value:* bugs set off by a sensor fault were 20% of 215 reported bugs, but 40% of those that crashed the vehicle. 47% of the 44 sensor bugs appeared under default settings.
- *Source:* Avis, section III, findings 1 to 3.
- *Type:* count of bug reports. *Confidence:* medium: two drone projects, sorted by hand.
- *Affects:* the planned balance and stop program. Test "sensor lies" as often as "joint stops".

**4. Simulation can show most software bugs. It is a poor witness for the rest.**
- *For:* only 10 of 228 fixed ArduPilot bugs needed real hardware to show. 22 depended on surroundings, and 81 on a particular setting.
- *Against:* IHMC, MIT and WPI-CMU all had bugs that long testing missed, in simulation and on real robots in copies of the course. The WPI-CMU authors do not believe that more simulation tests would have changed much. The top six teams all had major operator errors.
- *How both can be true:* the first study sorted bugs that somebody had already found and fixed. It did not count the ones nobody found. Its authors say simple bugs may be over-represented.
- *Source:* [Timperley and others, 2018](https://www.clairelegoues.com/assets/papers/TimperleyCrashing2018.pdf), results 1, 5 and 6, and section VI. [What happened at the DRC](http://chenggang-liu.com/publications/jfr-what.pdf), sections 2.1 and 2.4 and the discussion.
- *Type:* bug count; user reports by teams. *Confidence:* high that both say this, medium for us.
- *Affects:* `STATUS.md` line 44, and any claim that the simulated robot "passes".

**5. A thousand random runs are worthless if one input is wrong.**
- *Value:* the Schiaparelli Mars lander was checked with random runs of a detailed simulator. Its parachute model gave too little rotation. The turn-rate sensor then reported "too fast" for much longer than believed. The team believed 15 ms; the real time had not been recorded at acceptance. The lander hit at about 150 m/s.
- *Also:* the runs had already shown rates above the 150 degrees per second case, and nobody built a worst case around it.
- *Also:* in the hardware test bed the sensor could not be stimulated, so its real behaviour never entered the closed loop.
- *Advice given:* add a planned worst case to random runs, and vary each input by itself.
- *Source:* ESA inquiry DG-I/2017/546/TTN, test-bed limits, 6.3.1, 6.3.2, 6.3.4 and recommendation 4. [ESA page](https://exploration.esa.int/web/mars/-/59176-exomars-2016-schiaparelli-anomaly-inquiry). We read the text in a [copy](https://destination-orbite.net/documentations/1567260317467-ESA_ExoMars_2016_Schiaparelli_Anomaly_Inquiry.pdf), because ESA's own download failed.
- *Type:* accident report. *Confidence:* high.
- *Affects:* our guessed inputs. The brake's grip and time, floor stiffness and gear friction play the parachute's part.

**6. Reversed and wrongly mounted parts survive tests of single parts.**
- *Value:* the TERRIERS satellite was lost to one reversed sign. On TIMED two of four sun sensors were mounted 90 degrees off. During tests they hung beside the satellite, in another position than in flight.
- *Source:* NASA, [GN&C best practices](https://ntrs.nasa.gov/citations/20070032801), practice 18.
- *Type:* accident reports. *Confidence:* high.
- *For us:* a robot has 24 brakes, 24 resets, 24 health wires and 24 angle sensors. By our reasoning, not NASA's, two exchanged brake wires make the board close the wrong brake. A single-joint test shows it only if somebody watches which brake closes.
- *Affects:* `studies/robotstop` (always the right joint), and the wiring test in stage 5.

**7. A watchdog that depends on the computer it watches may die with it.**
- *Value:* Clementine's computer froze during a manoeuvre while its thrusters fired. The timer meant to limit them did not work, because the computer had crashed. The craft spun up to about 80 turns a minute.
- *Source:* same NASA paper, practice 19.
- *Type:* accident report. *Confidence:* high for the event as told there.
- *Supports us:* a separate stop board is the right idea. *Test it:* stop each processor in turn, during a change of phase, in stage 1.
- *Affects:* `topics/STOPBOARD.md`.

**8. The drive's maker already has both halves of a test bench, in the open.**
- *Value:* our stored copy of moteus holds 23 quick checks and one slow check that run on a real two-motor bench. It also holds 27 simulated copies of such bench tests, plus other simulated tests. The simulated ones run the maker's own control code.
- *Why the maker added simulation:* the bench is slow, checks few things at a time and sometimes fails falsely. The simulated motor leaves out iron loss, magnet cogging and angle noise.
- *Source:* `vendor/moteus/utils/firmware_validate.py`; `utils/dynamometer_drive.cc`; `fw/test/simulation_dynamometer_test.cc`. [Maker's post, 2026-06-18](https://blog-575.pages.dev/2026/06/18/host-side-spmsm-simulation-for-regression-tests).
- *Type:* code reading; vendor claim. *Confidence:* high that they exist. We did not run them, and we did not check how well they cover time-outs.
- *Affects:* our firmware additions. Run the maker's simulated tests on every change we make, before our own.

**9. A load motor with a late simulated floor adds energy.**
- *Outside:* a simulated body met virtual walls with 10 ms of delay in the loop. It left each bump faster than it came. On a real robot arm the speed also grew after each contact, until the authors added a correction.
- *By hand:* a spring K that answers T late acts like negative damping K × T.
  - Foot on our simulated floor: 4 corners × 20,000 N/m × (0.3 m)² = 7,200 N·m/rad at the knee. The 0.3 m lever is assumed.
  - Reply age in our real-time trial: 1.8 ms in the middle, 5.2 ms at worst. K × T = 13 to 37 N·m·s/rad.
  - Damping of the drive in our 24-joint test: 6.4 N·m·s/rad. So the delay must stay below 6.4 / 7,200 = 0.9 ms.
  - A hanging arm of 17.3 N·m/rad gives 17.3 × 0.0052 = 0.09. That is harmless.
- *So:* arms and slow motion can use a load motor on the bus. For foot landings the limit is not known: the 6.4 belongs to a small demonstration joint, and the checks gave 0.1 to 3.5 ms for a heavy knee ([count](SECOND.md)). Card 7 comes first.
- *Source:* De Stefano and others, IEEE T-RO, [DLR copy](https://elib.dlr.de/134108/1/de_stefano_tro.pdf), II-A, Fig. 4 and Fig. 23. [`realtime.json`](../../../../independent/commercial/openstack/path/realtime.json); [ENGINE](../../topics/ENGINE.md) line 70.
- *Type:* simulation (theirs, II-A and Fig. 4); measured (theirs, Fig. 23); estimate (ours). *Confidence:* high for the effect. Low for our limit: it ignores damping in the floor and in the gears, and the two project numbers come from different simulated robots.
- *Affects:* stage 4 above, and any plan for a two-motor bench.

**10. "Did not fall" needs a longer look and a third answer.**
- *Value:* our stop runs end after 4 s. The desk review found a robot counted as standing at 0.41 rad of lean, still moving at 0.54 m/s. It moves 22 of 76 to 23.
- *Source:* [review of the robot-stop code](../code-studies/robotstop.md), bug 1.
- *Type:* our simulation; code reading. *Confidence:* high.
- *Affects:* `studies/robotstop/study.py`.

**11. We have two test environments, not one.**
- *Value:* the shared runner plays scenario files on 1, 3 and 24 joints. The stop rule was scored in a separate study with its own faults and scores. It reuses the shared robot and drive model, but not the scenario files, the runner or its checks.
- *Second gap:* the stop study's fault order takes one joint and one kind. Two faults cannot be written today.
- *Source:* `openstack/demo/scenarios/`; `studies/robotstop/__init__.py`, `study.py`; `plant.cpp` line 66.
- *Type:* code reading. *Confidence:* high.
- *Affects:* `STATUS.md` line 44, `OPEN-PATH.md` line 5.

**12. Single failures of our own test bench can hide real ones.**
- *Value:* flaky tests in five driving-simulator setups. The share that both passed and failed over 10 repeats ran from about 0 to 74% (Table 3). The authors' own summary says 1 to 74%. Single runs gave wrong counts, but still ranked methods correctly.
- *Another study:* on average about 47% of the failures found with one simulator also failed in another.
- *Source:* [arXiv 2311.18768](https://arxiv.org/html/2311.18768v1), Tables 3 and 11. [arXiv 2503.08936](https://arxiv.org/html/2503.08936v2), full text. Both were read through a page-summary tool. The first paper's two tables disagree on its top figure (74% or 66%). Its web version prints some digits twice, so an earlier "11%" here was really 1%. The abstract pages give neither range nor the 47%.
- *Type:* others' simulation. *Confidence:* medium for us. Those simulators are complex games engines. Ours repeats exactly in simulated time (70 of 70 comparisons).
- *For us:* repeatable is not the same as right. Repeat the failing cases in a second physics engine. Once a real clock is in the loop, repeat each run 10 times.
- *Affects:* stage 0 onwards.

**13. False stops must be counted for the robot, not for the joint.**
- *Value:* 24 × 0.00307 = 0.074 an hour, or one needless stop in about 14 hours, at the limit one of our studies accepted.
- *Source:* [review of WATCHMORE](../code-studies/watchmore-REVIEW.md) line 113.
- *Type:* estimate from our simulation. *Confidence:* medium: it treats all joints alike.
- *Affects:* scenario group G, `topics/WATCHMORE.md`.

**14. Leaving out the long end-to-end test is a classic mistake.**
- *Value:* Boeing's Starliner missed its orbit because of a wrong clock. Its maker said the mission had been tested in pieces. A longer run would have shown the missed engine burn. Mars Polar Lander's end-to-end landing test was dropped for lack of time.
- *Source:* [Aerospace America](https://aerospaceamerica.aiaa.org/boeing-starliner-error-would-have-been-caught-with-expanded-testing/); NASA paper of finding 6.
- *Type:* report of a maker's statement; accident report. *Confidence:* high.
- *For us:* keep at least one scenario that goes from power-on through walking, fault, stop, a wait, support and switch-off. Our stop runs start in mid-task and end after 4 s.
- *Affects:* scenario group F and `studies/robotstop`.

**15. Papers on walking with a broken joint do not check their simulator with numbers.**
- *Value:* TOLEBI, a humanoid: 4,096 simulated robots, and no count of real trials or falls. A 68 kg four-legged robot: one real demonstration. FailBench lists actuator, sensor, gripper and power failures in MuJoCo, and says only some work today. Its published test only drops an object, in simulation.
- *One with real counts:* a Go2 robot with an arm stayed up in 14 to 20 of 20 real tries, by task and fault. Its faults were made in software: joint torque scaled down, or the ordered angle held within 0.05 rad (Appendix C).
- *Source:* [2602.05596](https://arxiv.org/html/2602.05596v1), V-D; [2608.07328](https://arxiv.org/html/2608.07328), IV-B; [2608.05313](https://arxiv.org/pdf/2608.05313), IV and V; [2606.24466](https://arxiv.org/pdf/2606.24466), Table 3.
- *Type:* others' simulation; measured. *Confidence:* high for these four papers.
- *Affects:* `topics/ROBOTSTOP.md`. We cannot borrow a simulation-to-real error for falls.

**16. Even without faults, simulated success is too kind, though the ranking may hold.**
- *Value:* on a Unitree G1 doing household tasks, real success was on average 23 percentage points lower than simulated. The ranking of three programs did not change. 50 real tries for each of nine pairs.
- *Source:* [arXiv 2612.11498](https://arxiv.org/html/2612.11498), section 5.5.
- *Type:* measured. *Confidence:* medium: other tasks, no faults, only nine pairs.
- *For us:* trust "rule A is better than rule B" more than "2 of 76".
- *Affects:* how ROBOTSTOP's rates are quoted.

**17. Another open moteus robot already has two useful half-steps.**
- *Value:* Upkie runs the same program on a simulated or a real robot. Its real side has a mock mode, which does not talk to the motors, and a read-only mode, which reads them and sends no position orders.
- *Source:* [Upkie, spines page](https://raw.githubusercontent.com/upkie/upkie/main/docs/spines.md).
- *Type:* maker's documentation. *Confidence:* high.
- *Affects:* `openstack/path/live.py`. Add both modes for stages 2 and 6.

## What failed for others, in one table

| Failure | Who | Our guard |
|---|---|---|
| Good model, one wrong input | Schiaparelli | Group H, and out-of-date marks after each measurement |
| Test in pieces only | Starliner, Mars Polar Lander | One full-length scenario |
| Reversed sign, wrongly mounted sensor | TERRIERS, TIMED | End-to-end check of every joint and wire |
| Watchdog died with its computer | Clementine | Stage 1, stop each processor |
| Long testing, still falls; operators' mistakes | DRC teams | Group F, and stages with real hardware |
| Same test, other answer | Driving simulators | Fixed clock, repeats, second engine |

## Contradictions with our pages

| File, line | It says | The evidence says |
|---|---|---|
| `STATUS.md` 44, `OPEN-PATH.md` 5 | One open test environment, one command | True for the demonstration scenarios. The stop rule was tested in a separate program (finding 11) |
| `openstack/SPEC.md` 267 | Level 0 cannot play a frozen drive | [`joint/SPEC.md`](../../../../independent/commercial/joint/SPEC.md) line 85 reports level 0 with the program frozen. The older table is out of date |
| `openstack/SPEC.md` 369 to 372 | From a simulated robot straight to a real joint. The stop board first appears with the limb | Test the board first, by itself (findings 6, 7) |
| `topics/FALSESTOP.md` 186, 187 and `SPEC.md` 371, 372 | One goes from arm to whole robot. The other adds one limb at a time | Two stage lists disagree. Keep the limb stage |
| `library/reality/faults.md` 24 | Hardware in the loop does not check a stop distance | Right when the brake is simulated. In stage 3 the brake and arm are real, so it does, for that joint |
| `topics/ROBOTSTOP.md` 263 | A false or missing report was not tried | Not a contradiction, but a hole. Reversed and wrongly mounted parts are a known way to lose a machine (finding 6) |

## What remains unknown

- **How wrong our fall rates are.** We found no paper that compares simulated and real falls after a joint fault in numbers. We searched for fault injection, locked joints, fall rates and simulation against hardware, and opened four papers. That is a short search.
- **A published bench with one real joint inside a simulated walking robot.** Two searches found none. We did find two-motor benches for industrial drives ([Beschi and others](https://iris.unibs.it/retrieve/ddc633e3-7ad8-4e2e-e053-3705fe0a4c80/AMM.783.43.pdf)), with a load motor of about twice the power as their rule of thumb.
- **Which pairs of faults matter.** The joint study has a few pairs. No robot study has any.
- **What the load motor would cost** for a 15:1 leg joint. Not priced.
- **How long our stop study really takes.** No run time is stored in its result files.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

| # | Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|---|
| 1 | What if the wrong joint is blamed? | The robot could brake a healthy leg joint | 40 robots, stepping, our rule. Report the twin joint, a neighbour, or nothing. Brake either the true or the named joint | Name only: little change, since the angle report did not matter. Wrong brake: a frozen knee keeps pushing, most fall | Wrong brake falls no more often | heavy | 1 |
| 2 | Is there a bad instant that random moments miss? | Our 2 of 76 is an average | 12 leg joints, 5 changes of phase, 10 ms before, at and 10 ms after: 180 runs for each robot, 10 robots | A few instants with over 10% falls, near foot lift | No group above the random rate | heavy | 1 |
| 3 | Does the balance program's death fell the robot? | Decides what the stop board does alone | 80 robots. The program sends nothing from a random moment. Compare drives that hold with all brakes closed | Brakes: about 45 of 76 while stepping, as when everything brakes | Holding drives do clearly better | heavy | 1 |
| 4 | Do the stop scenarios give the same answer in the shared runner? | One environment instead of two | Port 20 saved robots to scenario files | Same falls, times within 0.05 s | Any different fall | light, after the port | 2 |
| 5 | Does the real stop board meet its times? | First real test of our own design | Board on a bench with a small test board that imitates a drive. No motor, no joint supply. Break each wire in turn | The written times of [STOPBOARD](../../topics/STOPBOARD.md) | One fault neither stopped nor reported | hardware | 1 when a board exists |
| 6 | Which two-fault pairs are worse than either alone? | 2,484 runs per robot is too many to do blindly | First 300 random pairs, then all pairs inside one leg | Bad pairs share a leg, or include a weak brake | Pairs across the body are as bad | heavy | 2 |
| 7 | Can a load motor imitate a leg? | Decides whether stage 4 is worth building | Simulate the bench itself: load motor, delays of 0.2, 1, 2 and 5 ms, arm load and foot contact | Arm works at all delays. Foot contact gains energy above about 1 ms | Foot contact is calm at 5 ms | light | 2 |
| 8 | Do our conclusions survive a second physics engine? | Both levels share our floor and friction | Repeat 40 stop robots with the same fault times | Same order of rules, different rates | The order changes | heavy, needs the owner's approval for a new tool | 3 |

## Sources opened

**Read as text, in the parts named:**
- [Avis](https://arxiv.org/pdf/2106.14959v1): sections III to VI in part, Tables II and III.
- [Crashing simulated planes](https://www.clairelegoues.com/assets/papers/TimperleyCrashing2018.pdf): results 1 to 7, threats to validity.
- [Robotics simulators for testing](https://arxiv.org/pdf/2004.07368): survey of 82 developers. About 85% had tested in simulation. Main complaints: results that do not repeat, building scenes, computing cost.
- [What happened at the DRC](http://chenggang-liu.com/publications/jfr-what.pdf): sections 2.1, 2.2, 2.4, 2.6 and the discussion.
- [Schiaparelli inquiry](https://destination-orbite.net/documentations/1567260317467-ESA_ExoMars_2016_Schiaparelli_Anomaly_Inquiry.pdf), in a copy: test bed, section 6.3, recommendations 1 to 4.
- [NASA GN&C best practices](https://ntrs.nasa.gov/citations/20070032801): practices 18 and 19. [NASA integration and test lessons](https://ntrs.nasa.gov/citations/20180003229): the end-to-end part only.
- [De Stefano and others](https://elib.dlr.de/134108/1/de_stefano_tro.pdf): delay sections and results. [An earlier paper of that group](https://elib.dlr.de/112685/1/4487-1232.pdf): only lines on energy from time steps.
- [FailBench](https://arxiv.org/pdf/2608.05313): sections I to V in part. [FT-WBC](https://arxiv.org/pdf/2606.24466): 4.1, 4.3, Table 3.
- [Beschi and others](https://iris.unibs.it/retrieve/ddc633e3-7ad8-4e2e-e053-3705fe0a4c80/AMM.783.43.pdf): first five pages.
- [Repeatable risk testing](https://arxiv.org/pdf/2405.20013v2.pdf): results part. It warns that bigger pushes do not always mean more falls.

**Read through a page-summary tool, so details are second-hand:** [flaky simulators](https://arxiv.org/html/2311.18768v1), [MultiSim](https://arxiv.org/html/2503.08936v2), [TOLEBI](https://arxiv.org/html/2602.05596v1), [adaptive gait timing](https://arxiv.org/html/2608.07328), [Humanoid World](https://arxiv.org/html/2612.11498), [safe sets of legged robots](https://ar5iv.arxiv.org/html/2204.07846), [mapping study of robot testing](https://arxiv.org/html/2602.02293v1), [two car simulators compared](https://arxiv.org/abs/2012.06822) (abstract), [Aerospace America](https://aerospaceamerica.aiaa.org/boeing-starliner-error-would-have-been-caught-with-expanded-testing/), the [moteus simulation post](https://blog-575.pages.dev/2026/06/18/host-side-spmsm-simulation-for-regression-tests) and [bench post](https://blog-575.pages.dev/2025/06/03/improved-dynamometer), [PX4 failure injection](https://docs.px4.io/main/en/debug/failure_injection.html), [PX4 simulation](https://docs.px4.io/main/en/simulation/) and [HITL](https://docs.px4.io/main/en/simulation/hitl.html), Upkie's [front page](https://raw.githubusercontent.com/upkie/upkie/main/README.md) and [spines page](https://raw.githubusercontent.com/upkie/upkie/main/docs/spines.md).

**A model from PX4 worth copying:** its fault command names a part, a kind and an instance, must be switched on by a setting, and refuses combinations it cannot do. The same command works in simulation and on hardware for many sensors. Its hardware-in-the-loop mode is maintained only by the community, and the page does not promise that it works with current versions.

**Could not open:** ESA's own copy of the inquiry (connection dropped); the interview study on robot testing by Afzal and others, ICST 2020 (404); the NASA blog on Starliner (redirect to a front page) and nasaspaceflight.com (403); Renode's time page (time-out), so nothing is claimed about it; NIST's table of how many conditions trigger a failure (an image).

**Project files read:** ROBOTSTOP, ROBOTS, ENGINE and FALSESTOP in part, `openstack/SPEC.md`, `joint/SPEC.md`, `joint/cases/faults.py`, `studies/robotstop/` in part, `studies/benchday/hardware.py`, the reviews of robotstop, and [fall/REPORT](../fall/REPORT.md). The brief named `SIMULATION.md`. We did not find it where we looked, in the pages folder and in `independent/commercial`.
