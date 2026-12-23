# Do we need to build our own motor controller?

**Final answer of this round, 2026-12-22 18:11 UTC: no need shown for arms, legs or wheels. Fingertips are open. The stop board is now the weakest part of the plan.** The best open plan is still a bought moteus drive, our own firmware additions, a small stop board, brakes and force sensing at the joint. On identical simulated fingers the two drives tie, unless the bought one has clearly more slow current noise than the custom one. If it does, the fix is a small redesign of the finger board, not a swap of three resistors. Our first stop board, though, stopped healthy arms far too often, and one repaired check did the same on the motors we recommend. A new limit fixes that in simulation. The total false-stop rate is still unknown, because it depends on fault-wire noise nobody has measured. Nothing has been measured on hardware.

**Read the [recommendation](RECOMMENDATION.md) first.**

| | |
|---|---|
| Started | 2026-12-21 21:32 UTC, for 24 hours |
| Starting commit | `b4a964611aa18faf94900b588df1fafdd03a2535` on `codex/rev-e-universal-controller` |
| Newer project input | Committed Revision E work up to `e77d0b5`, named wherever it is used |
| Vendor code | Pinned in [vendor.lock](../../independent/commercial/vendor.lock) |
| Files we own | `independent/commercial/`, `docs/independent-commercial/` |

**Owner direction, 2026-12-21 EST.** They want more control, a simulation and testing environment they develop themselves, and to extend it to the full robot. They said that needs open source hardware and software. Closed actuators such as RobStride are therefore no longer the leading option, even where they cost less.

## Withdrawn after review

**Independent reviewers overturned four headlines that this page or its reports carried.** Do not use the old versions.

| We said | What stands now |
|---|---|
| moteus passed 205 of 228 task runs against 211 for Revision E, so bought is nearly as good | Too many easy tasks were in the count. Bought drives match on arms, legs, wheels, slip and touch detection. Fine fingertip force depends on current noise (finding 2). [Tasks](TASKS.md) |
| Reading current 250 ns later cuts turning error from 120–142 mA to 1–14 mA | The fix was told the answer by our own model. The real size and direction are unknown until a board is measured. [Controllers](CONTROLLERS.md) |
| A supervisor kept faults within 5–10° | True only for joints holding or lifting. A heavy joint caught while lowering turns 25° after a slipped encoder and 57° in the worst fault, with 8:1 gears, 42 V and a 37.8 N·m brake. The brake sets that distance. [Protection](PROTECTION.md) |
| A 60 kHz loop changes no task result | It changes one narrow case, a light direct-drive finger shaken hard on a very stiff wall. Two bought drives with raised settings pass it too. [Fast loop](topics/FASTLOOP.md) |

Two later claims are withdrawn as well. **"Revision E's hand travels less after a cut cable or a dead computer, and more after a slipped sensor"** came from a moteus setting we left at its factory value and a line missing from our own test code. With both repaired, the two drives were within 18 mm of each other in the heavy-joint faults of that study. Later faults show bigger gaps: when a program runs but puts out full voltage, moteus without our check moves the hand 58 to 74 mm further, and Revision E 7 mm. **"95% confident of under 0.60 false stops in 500 hours"** counted clustered failures as if they were independent. [Guard](topics/GUARD.md)

**"A resistor and two small diodes per phase make the larger sense resistors safe"** is withdrawn too. We had checked one part of the driver chip and not another. See finding 2.

**The current-noise test is "hard to fool", wrong in "fewer than 1 in 180" sessions** is withdrawn. A reviewer fooled it in 48 of 105 made-up sessions. After two repairs it was wrong in 0 of 224, and it now needs two agreeing recordings before advising a board change. [First joint](topics/FIRSTJOINT.md)

**"If design time is free, a changed copy of the open board is the cheapest route"** is withdrawn. No route has a clear lead then. The what-if shares of 67, 25, 8 and 0.1% are replaced by the ones in the newest what-if log entry. [What-if study](topics/SHAKE.md)

**"The repaired arrangement took no torque from 1,400 healthy arms"** still stands for the arm we tested, but that arm had other motors and gears. On the recommended ones, its winding check causes 350 to 665 false stops per supply branch in 500 hours. A limit of 1.5 V plus a tenth of the speed gave none in 8,000 simulated arms. [False stops](topics/FALSESTOP.md)

**"Both drives have the same gaps"** was never on this page, but it was in the first version of the stop-check study, and it is withdrawn. They tie only when both use limits sized for moteus. With limits fitted to each drive, on eight fresh simulated heavy joints, Revision E stopped 219 of 432 faulted runs and moteus x1 147. Most of that lead is one fault, a current sensor 3 A wrong. Without it the figures are 171 and 147 of 384, or 187 for moteus if its dead time (the pause between switching two transistors) is 412 ns and not 875. Nobody has published the real value. [Stop checks](topics/GUARDPACK.md)

We also said that heat removes Revision E's advantage on a smooth finger. That test re-zeroed the bought drive's sensors when hot and not Revision E's, so it was unfair and is withdrawn.

## What we have found

**1. The open test environment runs from one joint to a 24-joint robot.** One command runs the same test files on a knee, a three-joint leg and a robot that stands on its feet. The maker's real control code can replace our short model. Six of nine comparisons against that code were within limits; the misses are the peak torque of a lightly loaded ankle. Small sensor slips go unnoticed, and the Python test program is too slow for 24 joints at 500 Hz. A compiled version gives identical results in 70 of 70 runs and uses about 5 of the 2,000 microseconds in each cycle. It has not driven real hardware. If one knee drive drops off the network, the demonstration program lets the standing robot fall. A one-joint bench does not predict force in a leg: the same knee pushed with 9.3 N alone and 2.9 N in the leg. [Open path](OPEN-PATH.md) · [Fast version](topics/ENGINE.md) · [Open hardware](OPEN-HARDWARE.md)

**2. On identical fingers the two drives tie, if the bought one is quiet enough.** It may be about 1 to 7 mA per phase noisier than Revision E in slow current noise. That means 6 to 8 mA against a Revision E assumed to have 3 mA, with a fingertip force loop that answers in 0.25 ms. One-gram steps already suffer at 6 mA. With a 1 ms loop no tie was shown. Our earlier 48 of 48 against 35 came from weaker force-loop settings on the bought drive. **Three larger sense resistors on a moteus c1 passed 48 of 48 fingers from soft to hard objects,** against 35 and 43 for Revision E with its present resistors. That lead assumes both boards have equal noise in converter steps. **The resistors alone are not safe:** in 34 of 36 simulated motor-lead shorts the amplifier was overloaded. A 10 Ω resistor and two small diodes per phase protect the amplifier, but in 5 of 36 shorts another pin of the driver chip still goes past its limit. Adding a 10 A diode from ground to each motor terminal gave 0 failures in 36 cases and in 180 random mixes. Putting the resistors in the motor leads, as Revision E does, needs fewer parts and leaves the driver chip more margin. With its amplifier's noise that copy passes 46 of 48. Either way it is a revised board, the supply reaches up to 46.4 V of 51 V in a short, and nobody has shown that the power transistors survive. [Short](topics/SHORT.md) · [Changed copy](topics/FORK.md) Nobody has measured a c1. [Showdown](topics/SHOWDOWN.md) · [Smallest hardware change](topics/QUIETHW.md) · [Firmware only](topics/QUIETFW.md)

**3. A bought drive can probably be stopped from outside.** Every moteus board brings the processor's reset line to its debug connector. Holding it low should empty the transistor gates in about 15 µs, or 61 µs with worst data-sheet leakage. There is no guaranteed maximum and no board has been tested. Reset cannot stop a drive with a failed transistor, and it is not certified. A saved moteus setting can also lower its built-in current trip. [Reset stop](topics/RESETSTOP.md)

**4. A bare bought drive is not safe enough for a hazardous joint.** Default settings miss a frozen or slipped encoder. Every bought route still needs our own small watcher and stop board, and loaded joints need brakes. **Our first watcher fails:** it wrongly removes torque from a healthy simulated arm. The corrected count is 24 times in 500 hours (likely 19 to 31), or 4.5 (2 to 8) with a calmer rule. The limit is 0.2 to 2, depending on the robot. **A repaired arrangement passed 1,400 simulated arms, then failed on the motors we recommend.** Its limit is now given in volts. It stopped none of 400 new simulated arms with those motors, if the motor angle is known to about 0.14°. The outside board stopped 3 of the 400, all from fault-wire noise we made up, so the total rate is still unknown. The price is a blind spot: a slipped angle can hide in a slow or still joint. If the drive's program freezes while lowering, the hand goes 71 to 106 mm past its path with a 24 to 32 ms brake. [Stop checks](topics/GUARDPACK.md). **The stop board has a full paper design:** of 128 broken wires and parts, none both removes the stop and stays hidden, but three remove it until noticed. [Stop board](topics/STOPBOARD.md) · [False stops](topics/FALSESTOP.md) Some faults still add 50 to 328 mm of travel. In our first study most of that ran along the planned path, at most 43 mm off it. Later faults were worse: a wrong output voltage carried the hand 83 to 128 mm past where it should have stopped. Revision E would need the same watcher. A drive that tells the brakes by wire that it has quit does better, and moteus can do that with firmware and two spare pins: 9 mm against 8 mm for Revision E when a drive freezes. [Protection](PROTECTION.md) · [Watcher](topics/WATCHER.md) · [Guard](topics/GUARD.md)

**5. On geared joints, friction matters more than fine current sensing.** On the heavy example joint a 20 mA error is 0.013 N·m, while measured planetary friction would be 1.24 N·m. A load cell after the gears helps most where its mount hardly sticks. Published recordings from a real walking robot and a real arm are consistent with this but do not test it. On them our joint model beats a straight line from motor current 3 to 5 times, and only ties a simple formula that remembers the last 0.2 seconds. [Mechanics](EVIDENCE-MECHANICS.md) · [Torque sensing](topics/TORQUECELL.md) · [Reality check](topics/REALITY.md)

**6. A three-joint arm behaved the same on either drive.** Reach and pressing errors matched. The worst sensor fault moved it 83 mm on bought drives and 81 mm on Revision E. One extra supervisor check cut both to 29 mm. Revision E did better when a drive froze at full voltage, 20 mm against 49 mm, unless the bought drive had a firmware guard. [Arm](topics/CAPSTONE.md)

**7. Six Revision E features fit in stock moteus hardware.** The maker's own build system produced the image. It answered 500 of 500 messages on time on n1 and x1. The finger board, c1, was late 34 times in 500 at its default 30 kHz. A larger image with eight additions also fits. Its first version stopped a healthy motor whenever all settings were read out; that is fixed. On c1 it needs a slower 25 kHz loop for some modes and message rates. [Firmware](FIRMWARE.md) · [Combined image](topics/IMAGE.md)

A line-by-line safety review then found four dangerous faults in our own additions. All are repaired. The first set may go on a bare board, then an unloaded motor. Nothing is cleared for a loaded joint. [Safety review](topics/PATCHREVIEW.md)

**8. Automatic set-up needs a known weight or an output encoder.** A push against the joint's own end stop finds a slipping coupling. A wrong gear ratio stays invisible from the motor side. [Set-up](COMMISSIONING.md)

**9. Buying is faster, not simpler.** At an assumed 15 hours a week, a tested two-joint arm takes about 33 months (24 to 53) with moteus and 70 (52 to 95) with Revision E, counting both alike. We first said 19 and 53. Without our two stop boards the moteus arm would take about 13, but nothing outside the drive could stop it. With equal protection, moteus and custom cards cost about the same per robot. All are estimates. [Schedule](topics/SCHEDULE.md) · [Cost](ARCHITECTURE.md)

## Strongest points for custom hardware

- **Revision E stops itself sooner when its own program puts out a strong wrong voltage.** Our new moteus current check nearly closes that gap: 10 mm against 7 mm at 70% of full voltage or more. Between about 40 and 50%, Revision E is still clearly better on a heavy joint. [Current check](topics/CURRENTCHECK.md)
- **It stops a weak wrong voltage sooner, and its second sensors catch a dead current sensor.** Its newest loop with its fault monitor noticed 960 of 960 weak or strong wrong voltages on a simulated falling joint. A small firmware rule let moteus do the same, but slower at its worst. Neither has run on hardware, and hot motors can fool both. [Weak wrong voltage](topics/WEAKOUT.md)
- Calmer current on small motors near top speed. That comes from Revision E's control program, not from its hardware.
- Fingertip force if a real c1 turns out noisy, or if noise enters before its amplifier. A revised c1 board with larger resistors and stronger protection may do the same job. Revision E's resistor in the motor lead, read by an amplifier that tolerates ±30 V, avoids the short-circuit problem by design.
- A current trip and stop input that are designed in and can be proved, instead of a lead on a debug connector.
- A tendon or friction-free finger on the programmable-logic path scored 0.33–0.36 gf at converter data-sheet noise, and 0.53 gf at three times that. No unmodified bought drive we ran matched that. We could not explain why that path tolerates coarse sensing. [Smooth finger](topics/SMOOTHFINGER.md)
- Control of supply: the processor on every moteus board we checked shows a 52-week lead time at DigiKey. [Supply](topics/SUPPLY.md)

## Suggested to the Revision E team now

- **Aim at few milliamperes of slow current noise, recorded on all three phases together.** Larger sense resistors help your board as well as a bought one.
- **Treat a reset-line stop plus a lowered built-in trip as the option to beat.**
- **Say how fast torque must end after a fault.** The contract does not. For 5 mm of hand travel, physics gives about 12 ms unloaded, or 10 ms with a load pushing the same way. Both include noticing the fault.
- **Test faults while lowering a load.** Our own first study missed this, and it was the worst case.
- **Dead time slows small signals at rest** on low-inductance motors: 50–73 Hz with 400 ns, over 2,100 Hz with 50 ns, in our simulation of the older Revision E controller.
- **Your newer work already answers several of our earlier criticisms,** including scoring torque after the gears. The newer fault monitor still stopped 8 of 704 healthy runs, all at start-up with one kind of angle reader. [What changed](topics/REVENEW.md)
- **Read [the advice page](REV-E-ADVICE.md) first.** It ranks the eight changes worth most now, checked against commits up to `7cf471c6`, each with a file and a command.
- **Do not stop on one bad angle reading.** Both drives do so today with the settings we ran: Revision E above about 0.2 rad, moteus above about 0.8 rad on a heavy joint.
- **Fourteen of 35 acceptance numbers look tighter than the task needs**, ten follow from it, one is too loose and ten cannot be derived. [List](topics/NEEDS.md)

## Known problems on our side

- **All 104 test suites pass: 2,208 tests, none skipped.** The full run ended at 18:15 UTC with one failure, the advice page being five words over its limit. It was shortened and that suite passed again.
- **A stranger can rerun the main comparisons after 1 to 3 minutes of set-up, but only from a copy of our files.** Nothing here is committed. In the newest clean copy 62 of 94 suites passed, 31 passed with parts skipped and 1 failed because it was still being written. [Fresh copy](topics/FRESH.md)
- Passing means the reports still match their own code and hand calculations. It does not mean the models match real hardware.
- **The leg's gears are not settled.** Start at 15:1, built from stages of one bought kit. Our example leg passes a bad day by about 1%, which counts as zero. Our 43.5 kg robot does not pass: it needs a bigger motor, less weight or no long crouches. 12:1 needs two motor measurements first. The voltage clamp is 1.0 Ω for two heavy joints at job speed, 0.5 Ω for a whole leg on one branch, and fingers need their own 24 V supply. [Leg gears](topics/LEGRATIO.md) · [Package](topics/PACKAGE.md)
- **False stops undo the safety gain of the first stop board.** With even one per supply branch in 500 hours, bare drives came out ahead of every watched option in our [risk model](topics/FAULTTREE.md).
- **The whole robot still falls in some cases.** With the recommended parts it finishes a moderate crouch in 11 of 12 trials and three 1 kg lifts in 11 of 12, but a deep crouch in only 6 of 12. Newer rules finished the deep crouch on 40 of 40 fresh robots, and kept 236 of 240 up after random sensor slips in a moving crouch. Still unsolved on any drive: a knee going limp in a very fast crouch, slips while the leg stands bent and still, and some hip slips nobody notices. [Recovery](topics/RECOVER.md). The first settings stopped 12 of 12 healthy robots by mistake. A robot using only its own sensors took nine slow steps in 22 of 24 trials, but only with stiff soles and careful levelling. [Whole robot](topics/ROBOTPACK.md) · [Stepping](topics/STEPPING.md)
- A consistency pass corrected the reports against each other at 05:44 UTC. The two newest correction lists are not applied to every topic report yet.

## Where each deliverable is

| Deliverable | Page |
|---|---|
| Recommendation | [RECOMMENDATION.md](RECOMMENDATION.md) |
| Benchmark that runs | [Bench guide](../../independent/commercial/bench/README.md) |
| Comparison of real controllers | [CONTROLLERS.md](CONTROLLERS.md) |
| Outside evidence | [Drives](EVIDENCE-DRIVES.md), [motors](EVIDENCE-MOTORS.md), [mechanics](EVIDENCE-MECHANICS.md) |
| Strongest bought design | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Where custom helps | [WHERE-CUSTOM.md](WHERE-CUSTOM.md) |
| Counterexamples and open risks | "Known problems" above, [claims](CLAIMS.md), [measurement plan](MEASURE.md) |
| Advice for the Revision E team | [REV-E-ADVICE.md](REV-E-ADVICE.md) |

## Log

- **21:37.** Pinned vendor sources.
- **21:38.** A stock CAN FD bus carries three or four drives at 1 kHz, or 12–16 buses for 48. [Bus calculation](../../independent/commercial/studies/fleet/fleet.py). The emulator later put command-to-new-voltage delay at 153–204 µs median and 411–632 µs worst, plus time on the wire.
- **22:44.** First round complete: shared bench, five controller adapters, two evidence libraries, market survey and claims audit. All 14 test suites pass, run with one command, `independent/commercial/bin/check`.
- **22:45.** Early result published. We dropped a planned criticism that Revision E ignores dead time: true at our starting commit, already addressed in newer commits.
- **22:48.** Second round started: controllers on equal terms, faults and cut-off times, physical tasks, automatic set-up, stock firmware extended with Revision E features, calibration on real recordings, fleet wiring, and architecture cost.
- **23:09.** Two more tracks running. One reads the 425 decision-relevant Revision B–E notes in full, re-derives five key results blind, and traces drive schematics for a usable cut-off point. The other covers 18 further topics, from board heat to a small change to the open moteus design. Each of those is attacked by a separate reviewer, then repaired. The owner has no motors, drives or instruments, so nothing here will be measured during this run.
- **23:09.** Up to three of our heavy jobs may now run at once, at lowest priority. The owner added swap space and lifted the earlier limit.
- **23:52.** Checking track complete: 425 notes read, five blind re-checks, schematics traced, both sides argued, [measurement plan](MEASURE.md) written. We traced the x1 reset line a second time ourselves. Corrections and deciding experiments started.
- **00:44.** Owner direction recorded: open hardware and software, more control, and a simulation environment that grows to the full robot.
- **02:14.** Second round complete. Results above. Review of those five studies started, along with the design of an open path from one joint to a full robot.
- **04:23.** Reviews of the five deciding studies are back: four published headlines withdrawn, listed above. All 18 topic studies were reviewed and corrected, and none was overturned. The open test environment runs from one joint to 24.
- **04:26.** All 64 test suites pass. Next round started: how quiet an open drive's current sensing can be made with firmware alone, and with the smallest board change; plus a consistency pass over every report.
- **04:27.** A critic compared all the topic studies and found 28 contradictions, the main ones listed above. Started a round to settle them: one finger test on identical units, one voltage and settings list, the supervisor's false stops and stop order, and one firmware image holding every addition.
- **06:58.** Two rounds finished. Quiet sensing: a fairer search made most of the finger gap disappear, and two of our own claims about firmware averaging were withdrawn. Consistency: 73 of 73 suites passed. Four deciding studies were attacked and are being repaired.
- **06:58.** Started a round on the weakest points: a better stop arrangement, a faster test environment for 24 and 48 joints, a blind test against published measurements, the newest Revision E commits, and a trial of the whole framework from a clean copy. [Draft recommendation](RECOMMENDATION.md) written.
- **07:57.** The package round finished, with every reviewer objection accepted. [What-if study](topics/SHAKE.md): over 100,000 draws of our own guesses, a bought drive plus our add-ons was the best robot plan in 67%, quieter finger drives 25%, a changed copy of the open board 8%, full custom about 0.1%. If design time costs nothing and there is no hurry, the changed copy is cheapest on average.
- **07:57.** Started the last test round: all chosen parts together on a whole robot, the leg's gear ratio, a fault wire from the bought drive, and locked predictions for the first real joint.
- **09:45.** Stop board, fast environment, published-measurement check, newest Revision E commits and clean-copy trial finished, attacked and repaired. Two claims withdrawn (above). Started five more: a circuit-level stop board design, a written design for a changed copy of the open drive, a false-stop count on published motor spread, a robot that takes steps, and the 14 newest Revision E commits.
- **09:55.** Three more studies attacked and repaired. The resistor swap is now a board change (above). [VESC](topics/SECONDDRIVE.md), a second open drive, runs in the same environment. It can stand in for moteus only with our stiffness control added inside: as delivered it cannot change stiffness while running or hold a leg after its network is lost. A [balance program](topics/BALANCE.md) that uses only sensors survives shoves about 23% harder backwards, 13% forwards and 6% sideways than stiff joints. When one drive dies while standing, braking every joint with at least 7 N·m kept the robot up in 72 of 72 trials, and going limp dropped it in 36 of 36.
- **10:40.** Whole robot, leg gears, fault wire and first-joint plan attacked and repaired; every objection was accepted. Started a round on what they exposed: the missing current check, a hazard review of all our firmware, recovery from a slipped knee sensor, and a hands-on starter guide.
- **11:14.** Corrections applied across 27 reports, then checked by a hostile reviewer who found 12 problems. The [what-if study](topics/SHAKE.md) had added two distances that start from different places. Repaired, it gives bought drives plus add-ons 92%, a changed copy 5%, Revision E 2% and a revised finger board 1%. With free design time: 53, 7, 27 and 13%.
- **12:16.** Stop board design, changed copy, false stops, stepping robot and the newest Revision E commits attacked and repaired. One of our own checks turned out to stop most healthy arms with the recommended motors; it has a new limit. In the reviewers' last full run 96 of 99 suites passed; the three failures were studies still being edited.
- **13:17.** Current check, firmware safety review, fall recovery and the [first-weekend guide](topics/STARTER.md) attacked and repaired. The reviewer overturned the recovery headline: the first rules did not cure slow crouches with a load in one hand, or medium-sized sensor slips. New rules cured the ones listed above. Advice to lower the driver chip's trip to its lowest level is withdrawn until a real board's trip point is measured. A rerun of our stop checks on the recommended motors is under way, then a review of the recommendation itself.
- **14:26.** Four independent reviewers attacked the recommendation: numbers, the case for custom, the owner's view and the Revision E team's view. All kept the main advice. They found wrong hours, a missing battery warning, wording that could suggest the arm is safe to stand near, and an over-kind leg result. The recommendation was rewritten and shortened, with details moved to [where custom helps](WHERE-CUSTOM.md). The [what-if study](topics/SHAKE.md) now gives bought drives plus add-ons 94%, a changed copy 4%, Revision E 1% and a revised finger board 1%. With free design time: 59, 6, 21 and 14%. That replaces the 11:14 figures.
- **14:26.** While checking the advice for the Revision E team, we ran their newer fault monitor on weak wrong voltages. It noticed most of them, which counts against our own claim that both drives share that hole. Started a falling-joint test of both.
- **14:29.** Stop checks on the recommended motors attacked and repaired. The claim that both drives have the same gaps is withdrawn. A flaw in our fast gear model is fixed. The package's settings file no longer holds two withdrawn values.
- **18:11.** Falling-joint test finished and attacked. Both drives have a fix for a weak wrong voltage in simulation, so it does not decide between them. With both credited and free design time, bought drives win 53% of draws and Revision E 28%. If only Revision E's works, Revision E wins 53%. We had given 79% as its upper limit.
- **18:11.** The owner asked to wrap up. We stopped the follow-up runs on hot motors, other fault forms and longer healthy work. Their unfinished files are in `independent/commercial/build/weakout-unfinished`. The tested version was restored.
- **19:14.** Read all of Revision E again and recounted its main numbers. They hold. It shows that our 24 to 32 ms brakes are too slow for a landing leg, so the recommendation now says so.
- **19:14.** The owner approved a new round: one complete virtual joint, then Revision E in the same joint, then a leg. This study is now saved on its own Git branch, `independent-commercial`.
- **21:10, 23 December.** The [virtual joint](topics/VIRTUALJOINT.md) is complete, attacked by two reviewers and repaired. It plays 97 faults on 16 machines in our simulation around the maker's executed drive program. When nobody ordered a stop, the joint stopped itself in 771 of 992 runs, and 103 went unnoticed. At top speed downwards, only 44 of 320 runs stayed within 25 mm of wrong motion. Orders that drift slowly, and a joint sensor that slips while the power is off, pass every guard. An earlier headline, 1,112 of 1,296 stopped, is withdrawn: 412 of those stops were ordered by the test itself.
- **21:10, 23 December.** In the same joint, a plain relay on the repaired drive's health wire did nearly as well as both our stop boards: 1 against 0 of 154 runs newly turned bad, and 106 with neither. This comparison was made during the repair, so no independent reviewer has attacked it yet. Healthy work was stopped on 1 of 28 machines, in far too little time to give a rate.

[Bench guide](../../independent/commercial/bench/README.md) · [Working rules](../../independent/commercial/RULES.md)
