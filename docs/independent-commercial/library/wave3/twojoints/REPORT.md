# Two joints at once: an arm needs its own sums, and lost orders need their own answer

**Answer.**

1. **One-joint distances do not describe our arm.** If both drives die at top speed in a forward reach, the hand goes about 0.27 m with a straight arm and about 0.37 m with the elbow bent 60°. The virtual joint, with one frozen drive, gives 0.098 m.
2. **A braking shoulder can overload a healthy elbow.** Close both brakes together.
3. **No joint board can see an arm hit its own body.** That takes one distance check in the robot computer.
4. **When orders stop for all joints, we let go of healthy drives and cut their supply.** That is wrong, but no replacement is proven.

Nothing here was run, built or measured. Our figures are hand sums (drawn arm, estimated masses, 1 kg in the hand) or our simulation. None is a safe distance for a person. Details: [armstop](armstop.md), [selfhit](selfhit.md), [common](common.md), [review](REVIEW.md), [sources](SOURCES.md).

## What it changes in our design

- **Arms:** a shoulder fault closes the elbow brake too. The elbow drive stays powered (finding 1).
- **Elbow end stop:** design it as a loaded part, about 27 N·m plus shock (finding 1).
- **Planned arm stops:** plan both joints together, at 16 to 25 rad/s² when straight, not 100 (finding 3).
- **Orders gone:** give this its own state in drive and board, and choose one time-out (finding 4).
- **Self-hits:** gap shapes on paper first, then a distance check whose margin grows with speed (findings 5 to 7).

None of this favours a custom drive.

## Findings

**1. A braking shoulder asks more of the elbow than its drive has.**
- Value: about 27 N·m against 17, straight and level, 60 N·m shoulder brake. When *lowering* a forward arm, the end stop takes it. When *raising*, nothing does: the elbow is thrown about 7° from 4.7 rad/s. Our 1.5 rad/s board rule then trips from about 2.3 rad/s, moteus's speed-error fault from about 3.7.
- Source: [armstop](armstop.md) section 1; elbow range −2.4 to +0.05 rad in `studies/robotpack/pack.py`. The 7° and trip speeds are [new sums](SOURCES.md#new-sums-not-reviewed), not reviewed.
- Type: estimate. Confidence: high for direction, medium for size (drawn masses).
- Affects: topics/ROBOTSTOP.md, topics/PACKAGE.md.

**2. Two brakes on one arm stop it later than one-joint sums say.**
- Value: 0.27 m straight (the end stop makes the arm one body). About 0.37 m from a 60° bend ([new sum](SOURCES.md#new-sums-not-reviewed), not reviewed). 0.53 m only where a straight elbow can still bend downwards, as when held out sideways. Start 4.7 and 5 rad/s, 28 ms limp.
- Source: [armstop](armstop.md) sections 2 to 4.
- Type: estimate. Confidence: medium (gear spring and change of pose left out).
- Affects: library/followup/brake-sizes.md, library/followup/true-arm.md.

**3. A straight arm cannot follow our planned stop.**
- Value: 100 rad/s² needs 52 N·m at the elbow. Its drive allows 25 with the shoulder alone, 16 with both joints.
- Source: [armstop](armstop.md) section 6. Type: estimate. Confidence: medium.
- Affects: topics/PACKAGE.md, `joint/host.py`.

**4. Our answer to lost orders is wrong for a whole robot, and "hold" is not yet the cure.**
- Value: we let go at 20 ms and cut at about 33 ms. In our runs with one broken joint, holding felled 8, 11 and 56 robots (crouch, lifting, stepping). Braking everything felled 3, 2 and 45, of 80, 80 and 76. An agreed slow path kept 12 of 12 up in a fast crouch, against 9 of 12 without: perhaps chance.
- Two makers of walking robots stop under control first, then cut power: Digit, and Spot after a missed check-in.
- Source: [common](common.md) findings 1 to 5; topics/ROBOTSTOP.md, table "rules"; topics/RECOVER.md 246 to 250; [estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto); [Agility](https://agilityrobotics.com/content/built-for-the-real-world).
- Type: our simulation; maker's interface; vendor claim. Confidence: high that the case needs its own state, low for which path is best.
- Affects: topics/VIRTUALJOINT.md, topics/STOPBOARD.md.

**5. A self-distance check is affordable, but its margin must include braking.**
- Value: 302 pairs in 0.3 to 0.4 ms on an old laptop processor. For our arm, one falling shoulder needs about 59 mm from 1.4 rad/s and 0.29 m from 4.7 rad/s (32 ms limp, 60 N·m brake), plus the time to notice.
- Source: [Dietrich 2012](https://elib.dlr.de/79360/4/Dietrich_TRO2012.pdf), IV-A; [review](REVIEW.md) objection 5.
- Type: measured (time); estimate (margin). Confidence: high; medium.
- Affects: topics/ROBOTSTOP.md, WHERE-CUSTOM.md.

**6. Our whole-robot simulation cannot show a self-hit.**
- Value: links touch only floor and boxes, never each other.
- Source: `openstack/robot/body.cpp`, function `collide`; `openstack/robot/README.md`, "Limits".
- Type: code reading. Confidence: high.
- Affects: topics/ROBOTSTOP.md, topics/STEPPING.md.

**7. Near a joint's axis, only shape protects a hand.**
- Value: before our 0.10 rad rule acts, the heavy joint pushes 400 N at 0.10 m, the elbow about 100 N. The limit for a hand is 140 N. The machine standard asks for a 25 mm gap for a finger, 100 mm for a hand.
- Source: `studies/package/spec.py`, `KP`; [ISO 13854:1996](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf), Table 1; [numbers](../../standards/numbers.md), finding 5.
- Type: estimate; published standard. Confidence: medium; high.
- Affects: library/openmech.

## Contradictions with our pages

| File, line | It says | Problem |
|---|---|---|
| topics/VIRTUALJOINT.md 22; PACKAGE 140, 141; RECOVER 238; STEPPING 283 | Let go at 20 ms; hold after 50; go on for 30; hold, never limp | With the 20 ms permission loaded, the others never act |
| topics/PACKAGE.md 142 | 100 rad/s² after lost orders | Finding 3 |
| topics/ROBOTSTOP.md 158 | A fast report path is not worth paying for | Tested for falls only. In 100 ms a hand strays about 0.10 m |
| topics/ROBOTSTOP.md 257 to 267 | Limits of the study | Finding 6 is missing |
| topics/HOLDARM.md 158 | With end stops the arm falls "not into the robot" | True for one joint only |
| library/failures/NEWFAULTS.md 112 (N26) | Compares today, hold, second computer | RECOVER's agreed path is missing |
| library/followup/brake-sizes.md 146, 148 | Shoulder and elbow each stop in 20° | One joint at a time only |

NEWFAULTS 20 already calls a dead computer a robot fall.

## What remains unknown

- Real masses, gear play, end-stop shock.
- A dead computer in mid step, no broken joint.
- How often robots hit themselves. One count found: 1 in 20 hand-steered trials.
- How much later two axes stop than one, measured. KUKA (KR AGILUS V12, 4.10.1), Doosan and [ABB](https://www.manualslib.com/manual/3374150/Abb-Crb-1300.html?page=67) warn of it and give no size.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Card | Question and why | Method | By hand | Changes our minds | Load, priority |
|---|---|---|---|---|---|
| R1 | How far does the arm go, does the elbow trip? Decides the brake rule | Three-joint model, end stop at +0.05 rad. Raise and lower, elbow 0 to 120°, brakes alone and together | 0.27 m straight, 0.37 m at 60°; raising trips from 2.3 rad/s | Over 0.4 m, or no trip at 4.7 rad/s | light, 1 |
| R2 | Which rule for a dead computer? Decides finding 4 | All 24 joints lose orders. Today, brake, agreed path, hold. Stand, crouch, lift, step | Stepping: 45 or more of 76 fall under all | Path no better than braking in slow crouch and lifting (3 and 2 of 80) | heavy, 1 |
| R3 | Do stored runs pass through themselves? Decides how far to trust them | Replay angles, 14 capsules, 32 pairs | No overlap before a fall | Overlap in over 1 of 76 | light if angles are stored, 1 |

## What changed after review

**Fixed**
- 0.53 and 0.40 m now apply only where the elbow can bend downwards.
- A stronger shoulder brake does help a straight forward arm: 0.21 m against 0.27.
- Trip speeds now belong to raising. The old 0.7 to 1.7 rad/s were for lowering.
- The 44 and 132 mm margins, 400 N at the elbow and 128 mm belonged to the heavy virtual joint.
- A time-out in moteus drops the load torque: about 17 mm more, unless one firmware line changes.
- Täubig's 27 to 41 mm of spare room is simulated.

**Withdrawn**
- "Bending the elbow is the best cure."
- "CAPSTONE's brakes happened to match": its arm was bent.
- "The KUKA patent would miss 10.5 J."
- "None of the seven cuts its supply because orders stopped", as a general lesson. Spot and Digit do, after a controlled stop.

**Objections rejected, in part**
- *"0.27 m, not 0.40 or 0.53" in a forward reach.* Only when straight. A bent elbow has room to open, hence 0.37 m.
- *A bent arm gains little.* True at 90° (19 N·m). But with gravity the elbow needs only 16.6 N·m at 100° and 11 at 120°, under its 17.
- *The patent may hold cross terms.* Its text (page summary) adds up single axes. It assumes largest inertias, so our number stays withdrawn.
