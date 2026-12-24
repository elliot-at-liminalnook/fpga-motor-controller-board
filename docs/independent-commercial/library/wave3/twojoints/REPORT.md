# Two joints at once: an arm needs its own sums, and lost orders need a run before a new rule

**Answer.**

1. **One-joint distances do not describe our arm.** If both drives die at top speed in a straight forward reach, the hand goes about 0.27 m. The virtual joint, with one frozen drive, gives 0.098 m. For a bent arm we have no agreed figure.
2. **A braking shoulder can overload a healthy elbow.** Stop both joints together, and keep the elbow drive on.
3. **No joint board can see an arm hit its own body.** That takes one distance check in the robot computer.
4. **What to do when orders stop for all joints is unproven.** Keep today's 20 ms rule until card R2 has run.

Nothing here was run, built or measured. Our figures are hand sums (drawn arm, estimated masses, 1 kg in the hand) or our simulation. None is a safe distance for a person.

This page follows the [count of the second reviews](SECOND.md), which holds where [armstop](armstop.md), [selfhit](selfhit.md), [common](common.md) or [REVIEW](REVIEW.md) differ. [Sources](SOURCES.md).

## What it changes in our design

- **Arms:** a shoulder fault also orders a planned stop of the elbow: its brake closes while its drive still holds, until the shoulder is still. Needs a mayr 8982 size 60 brake (finding 1).
- **Elbow end stop:** size it by motion energy plus motor push, then add the braking shoulder (finding 1).
- **Planned arm stops:** plan each for its pose, close both brakes with the order to slow down, and limit speed first (finding 3).
- **Orders gone:** keep the 20 ms permission. One table for all four clocks, saying which acts first (finding 4).
- **Self-hits:** gap shapes first, with covers where they cannot be kept. Later, a distance check that slows the arm (findings 5 to 7).

None of this favours a custom drive.

## Findings

**1. A braking shoulder asks more of the elbow than its drive has.**
- Value: about 27 N·m against 17, straight and level, shoulder brake at its minimum of 60 N·m. The maker allows 75 % more: then 48, or 65 with the stronger 8982 brake.
- *Lowering* a straight forward arm, the end stop takes this load. *Raising*, nothing does: the elbow is thrown 7° or more from 4.7 rad/s.
- Elbow brake (8982 size 60) and drive together hold about 49 N·m. Our listed 7 N·m brake leaves no margin.
- End stop: an elbow at 5 rad/s brings 3.1 J. That sets the size, not 27 N·m.
- One fault can look like two. The elbow's speed rule (2.0 rad/s) trips from about 2.9 rad/s at the shoulder (one reviewer's sum), moteus's speed-error fault from about 3.7.
- Source: [armstop](armstop.md) section 1; [second review 1](SECOND-1.md), A and B; mayr B.8981.EN and B.8982.EN, p. 15; `studies/robotpack/pack.py` 54 (elbow range −2.4 to +0.05 rad); 2.0 rad/s: `studies/watcher/results/limits.json`; moteus's 6 turns/s: `studies/package/spec.py`, `ERR`.
- Type: estimate; maker's specification (brakes). Confidence: high for direction, medium for size (drawn masses).
- Affects: topics/ROBOTSTOP.md, topics/STOPBOARD.md, topics/PACKAGE.md 28, library/guide/mechanics.md rule 3.

**2. Two brakes on one arm stop it later than one-joint sums say.**
- Value: 0.27 m, straight, shoulder at 4.7 rad/s, 28 ms limp (drive off, brake not gripping yet). The end stop makes the arm one body. A prediction for R1, no more.
- **Fallen:** 0.37 m from a 60° bend. It left out the torque that turning links put on each other. One reviewer gets 0.44 m with it. R1 decides.
- Source: [armstop](armstop.md) sections 2 to 4; [second review 2](SECOND-2.md), finding 2.
- Type: estimate. Confidence: medium (gear spring left out).
- Affects: library/followup/brake-sizes.md, library/followup/true-arm.md.

**3. The arm cannot follow our planned stop.**
- Value: 100 rad/s² needs 52 N·m at a straight elbow. The shoulder drive itself allows only about 54 rad/s² (straight, level, lowering).
- **Fallen:** "plan at 16 to 25 rad/s²". It assumed a straight elbow that can still bend down. In front, the end stop prevents that. At 16 the hand travels about 0.7 m, further than with dead drives.
- Source: [armstop](armstop.md) section 6; [second review 3](SECOND-3.md), section 3. Type: estimate. Confidence: medium.
- Affects: topics/PACKAGE.md 142, `joint/host.py`.

**4. No run shows which answer to lost orders is best.**
- Value: today we let go at 20 ms and cut the supply at about 33 ms. No whole-robot run we found tests that.
- In our runs with one broken joint, holding felled 8, 11 and 56 robots (crouch, lifting, stepping). Braking everything felled 3, 2 and 45, of 80, 80 and 76. In those braking runs healthy drives held for 45 ms. Our rule goes limp first.
- An agreed slow path kept 12 of 12 up in a fast crouch, against 9 of 12 without: perhaps chance.
- **Fallen:** "our rule is wrong"; "its own state now".
- Digit, and Spot after a missed check-in, stop under control first, then cut power. Neither text covers a dead balance computer.
- Source: [part 11, review](../../failures/part-11-REVIEW.md), row 1 (20 and 33 ms, one simulated joint); topics/ROBOTSTOP.md, table "rules"; `studies/robotstop/plant.cpp` 30; topics/RECOVER.md 246 to 250; [CONFLICTS](../../CONFLICTS.md) 139 and row 20; [estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto); [Agility](https://agilityrobotics.com/content/built-for-the-real-world).
- Type: our simulation; maker's interface; vendor claim. Confidence: high that it is untested, low for which path is best.
- Affects: topics/VIRTUALJOINT.md, topics/PACKAGE.md 140, topics/RECOVER.md.

**5. A self-distance check is affordable, but its margin must include braking.**
- Value: 302 pairs in 0.3 to 0.4 ms on an old laptop processor. For our arm, one falling shoulder needs about 59 mm from 1.4 rad/s and 0.29 m from 4.7 rad/s (32 ms limp, 60 N·m brake), plus the time to notice.
- 0.29 m would block normal work, so the check must slow the arm near the body. It is needed once an arm can reach a trunk or second arm. Legs: report only at first.
- Source: [Dietrich 2012](https://elib.dlr.de/79360/4/Dietrich_TRO2012.pdf), II-D; [review](REVIEW.md) objection 5.
- Type: measured (time); estimate (margin). Confidence: high; medium.
- Affects: topics/ROBOTSTOP.md, WHERE-CUSTOM.md.

**6. Our whole-robot simulation cannot show a self-hit.**
- Value: links touch only floor and boxes, never each other.
- Source: `openstack/robot/body.cpp`, function `collide`; `openstack/robot/README.md`, "Limits".
- Type: code reading. Confidence: high.
- Affects: topics/ROBOTSTOP.md, topics/STEPPING.md.

**7. Near a joint's axis, shape comes first.**
- Value: before our 0.10 rad rule acts, the heavy joint pushes 400 N at 0.10 m, the elbow about 100 N. The limit for a hand is 140 N.
- The machine standard (1996 edition) asks for a 25 mm gap for a finger, 100 mm for a hand. We could not see these two rows in the 2017 edition, which calls itself a minor revision.
- Source: `studies/package/spec.py`, `KP`; 0.10 rad rule: `joint/outside/boards.py` 26; [ISO 13854:1996](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf), Table 1; [numbers](../../standards/numbers.md), finding 5.
- Type: estimate; published standard. Confidence: medium; high for 1996.
- Affects: library/openmech.

## Contradictions with our pages

| File, line | It says | Problem |
|---|---|---|
| topics/VIRTUALJOINT.md 22; PACKAGE 140, 141; RECOVER 238; STEPPING 283 | Let go at 20 ms; hold after 50; go on for 30; hold, never limp | With the 20 ms permission loaded, the others never act. |
| topics/PACKAGE.md 142 | 100 rad/s² after lost orders | Finding 3 |
| topics/ROBOTSTOP.md 158 | A fast report path is not worth paying for | Tested for falls only. In 100 ms a hand strays about 0.10 m |
| topics/ROBOTSTOP.md 257 to 267 | Limits of the study | Finding 6 is missing |
| topics/HOLDARM.md 158 | With end stops the arm falls "not into the robot" | True for one joint only |
| library/failures/NEWFAULTS.md 112 (N26) | Compares today, hold, second computer | RECOVER's agreed path is missing |
| library/followup/brake-sizes.md 146, 148 | Shoulder and elbow each stop in 20° | One joint at a time only |

## What remains unknown

- Real masses, gear play, end-stop shock.
- How the elbow's board learns of a shoulder fault.
- A dead computer in mid step.
- How often robots hit themselves. One count found: 1 in 20 hand-steered trials ([arXiv 2511.10448](https://arxiv.org/pdf/2511.10448), 3.4).
- How much later two axes stop than one, measured. KUKA (KR AGILUS V12, 4.10.1), Doosan and [ABB](https://www.manualslib.com/manual/3374150/Abb-Crb-1300.html?page=67) warn of it without a size.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Card | Question and why | Method | By hand | Changes our minds | Load, priority |
|---|---|---|---|---|---|
| R1, first | How far does the arm go, does the elbow trip? Decides the brake rule | Three-joint model with speed terms, end stop at +0.05 rad. Raise and lower, elbow 0 to 120°. Shoulder brake 60, 82.5, 105 and 144 N·m, alone and with the elbow's. Also a planned stop with brakes | 0.27 m straight; 0.44 m at 60° (one reviewer); raising trips from 2.9 rad/s | Straight over 0.4 m, or no trip at 4.7 rad/s | light, 1 |
| R2, with N26 | Which rule for a dead computer? Decides finding 4 | All 24 joints lose orders. Today's rule with its real 28 ms limp, brake, agreed path, hold. Stand, crouch, lift, step | Stepping: 45 or more of 76 fall under all | Path no better than braking in slow crouch and lifting (3 and 2 of 80) | heavy, 1 |
| R3 | Do our runs pass through themselves? Decides how far to trust them | Repeat runs with angles recorded: the robotstop results hold none. 14 capsules, 32 pairs | No overlap before a fall | Overlap in over 1 of 76 | heavy, after R1 |

## What changed after review

**First review**
- 0.53 and 0.40 m apply only where the elbow can bend downwards.
- A stronger shoulder brake does help a straight forward arm: 0.21 m against 0.27.
- The 44 and 132 mm margins and 400 N at the elbow belonged to the heavy virtual joint.
- Withdrawn: "bending the elbow is the best cure"; "CAPSTONE's brakes happened to match"; "the KUKA patent would miss 10.5 J".

**Second reviews**
- Fell: 16 to 25 rad/s², 0.37 m, a new "orders gone" state now, "wrong" for today's rule.
- Fell: "a sharply bent elbow is within its drive". At 100° it needs about 22 N·m, not 16.6.
- Corrected: the elbow's speed rule (2.0 rad/s, not 1.5), the end stop's design load, R3's load.

## Corrected after the citation audit

*2026-12-23. The [audit](../../audit/wave3/twojoints.md) was checked at the sources before use.*

- **Dietrich 2012:** section II-D, not IV-A. The paper's text has the 302 pairs and the times in II-D and the limits in V-A. Also corrected in SOURCES and selfhit.
- **20 and 33 ms:** source added. The review of part 11 has them in row 1 of its table. It has no "claim 1".
- **0.10 rad rule:** source added.
- **Rejected, one part:** the source line for a 1.5 rad/s rule at the elbow. `boards.py` 26 holds the heavy joint's limits. The elbow's is 2.0 rad/s.
- **ISO 13854:** finger and hand values are now marked as the 1996 edition's. The 2017 preview shows body, head and leg only.
- **SOURCES:** KUKA patent, Lite3 (1 s) and FAA rows reworded. The FAA text itself does not say "superseded"; only the file name does.
- **1 in 20 trials:** link added.
- **Confidential sources:** a search of all files here for the known cases and for the word itself found none in use. No figure had to go.
- **Private details, home paths, signed links, long quotes:** none found.
- **Other pages here:** armstop, common, selfhit and REVIEW now open with a note on what fell. In SOURCES, two of the three later sums are marked as fallen.
