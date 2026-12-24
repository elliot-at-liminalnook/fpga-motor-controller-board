# Second review 3 of 3, "fall": would the change really help?

**Two of the five proposed design changes should alter what a builder does, both with corrections. One more is already in our stop board plan and only needs writing down. Two are not upheld.**

**The most important correction:** do not limit the first brakes to knee and hip roll. Our own stored runs show that a limp hip pitch or ankle pitch also fells our robot.

Written 2026-12-23, by reading and hand sums only. I assumed each finding is true and asked: does the change fix it, what does it break, do we already have it, is there something cheaper? I did not re-check the outside papers. Project numbers are simulation or estimates. Nothing was built.

**Limp:** the joint makes no torque. **Hold:** the drive's own time-out keeps the joint near its last angle. **Host:** the robot computer.

## Verdicts

| Finding or change | The change | Verdict | Main reason |
|---|---|---|---|
| Change 1, finding 1 | Button first asks "foot down, stand", a hardware timer does the rest | **Uphold with correction** | Add a separate "stand" request. Keep the red button direct, and do not wire a timer before card A has run |
| Change 2, finding 1 | Balance program shows no life: close all brakes at once | **Not upheld** | The stop board already pauses on a silent host. A later page has a better path for a crouch. In mid step, all brakes felled 45 of 76 |
| Change 3, finding 2 | Knee and hip-roll brakes first | **Not upheld** as a buying order | Our own runs put hip pitch and ankle pitch in the same group |
| Finding 3 | A hot brake may slip | **Uphold with correction** | Changes a test, not a purchase: draw grip from 0.7 up, not from 1.0 |
| Change 4, finding 4 | moteus "hold" is no stop for a carrying leg | **Uphold with correction** | Right, but the stop board already brakes a silent drive. No new firmware is needed for this |
| Finding 5 | A healthy robot's stop can fail | Not upheld as a change | True or not, nothing to build. It supports the stand and the distance rule we have |
| Finding 6 | No push limit can be promised | Not upheld as a change | A wording repair on one page. Our advice near people stays the same |
| Change 5, finding 7 | Reserve room for pads | **Uphold with correction** | Free now, costly later. But 35 mm is squeeze, not thickness |
| Finding 8 | A closed brake may overload the gear | Not upheld as a change | Low confidence, and no change is named. Keep card E |
| Finding 9 | One joint's false alarm should not stop the legs | Not upheld | Already our rule |

## Change 1: the split button

**The problem is real.** The button opens a loop, "run" drops, and brakes, reset and cut follow with no program involved (`topics/STOPBOARD.md` lines 49 and 74). All brakes at once felled 45 of 76 stepping robots, each with one stopped joint (`topics/ROBOTSTOP.md`, first table). A planned stop of one joint under "foot down, then stand" felled 1 of 36. Neither is a button press on a healthy robot.

**The timer brings a new danger.**

- A person presses stop mostly when the robot does something wrong. The timer leaves that same program in charge.
- One step takes 1.87 s (`topics/STEPPING.md`, pace table), so a useful timer is about 2 s.
- By hand: robots that carried on moved their hands at up to 1.6 m/s in 95% of runs. 1.6 m/s × 2 s = 3.2 m of hand path before the brakes. Reach limits it, but a hit is possible. With all brakes at once the hand sank 0.07 m in the lifting runs.
- Wrong orders from the host can pass every guard (`topics/VIRTUALJOINT.md`, title; 11 of 16 machines were stopped, line 82). There the button may be the only stop left.
- A timer in the button's path is also a new part that can stick. It needs its own start test.
- When the timer ends, all brakes close with nobody holding the robot. ROBOTSTOP step 6 forbids that. A knock of 10 N·s then felled 24 of 24.

**The cheaper change.**

1. Add a second control, "stand still". It is an ordinary request to the host. It needs no change to the stop board.
2. Leave the red button as it is, for the bench and for a robot on a stand. The stand catches the fall that the direct chain may cause. `topics/BALANCE.md` line 99 already asks for a stand in early tests, and `topics/FALSESTOP.md` line 187 plans the first whole-robot hours on a tether.
3. Write on ROBOTSTOP: the red button may fell a stepping robot.
4. Decide on a timer only after card A, and only for a robot that walks without a stand.

**Does a delay fit the usual rules for emergency stops?** Secondary sources say yes: power may stay on for a controlled stop if it is then removed ([Control Design](https://www.controldesign.com/articles/2021/standards-and-options-for-e-stops/)). I did not read the standards, so this is **unverified**. "Stand still" alone keeps the power on, so it must never be called the emergency stop.

**Card A needs one more case:** a program that is alive and gives wrong orders. Score hand travel as well as falls. Without it the timer will look better than it is.

## Change 2: no sign of life, brakes at once

**Already there.** With no word from the host for 100 ms the board pauses, and a pause closes the brake first (`topics/STOPBOARD.md` line 285 and stop rule 3).

**A later page does better in a crouch.** RECOVER lets the drives go on for 30 ms, slow down, and closes the brakes when all is still, after 0.25 s. With a dead host in a fast crouch, 12 of 12 stayed up, against 9 of 12 without that path (`topics/RECOVER.md`, "Lost leg bus"). "At once" would undo this.

**In mid step nothing good is known.** All brakes felled 45 of 76, holding still 56 of 76. Brakes are the less bad of two poor choices.

**What is missing is a definition.** A program can hang while its messages go on. "Sign of life" must come from the balance loop itself. The real open point is that STOPBOARD and RECOVER disagree on 100 ms against 30 ms plus a path. Settle that instead.

## Change 3: which brakes first

**The outside table is for another robot with a program trained for faults. We have our own runs, by joint.** They are in `studies/stepping/results/dropconfirm.json`, rule "undo or finish, whichever is nearer". Each cell is robots still up, of 24:

| Joint | Limp, carrying leg | Limp, lifted leg | Hold, carrying leg | Hold, lifted leg |
|---|---:|---:|---:|---:|
| Hip roll | 0 | 0 | 3 | 24 |
| Knee | 0 | 0 | 24 | 18 |
| **Hip pitch** | **4** | **0** | 16 | 19 |
| **Ankle pitch** | **5** | **9** | 15 | 19 |
| Hip yaw | 24 | 24 | 24 | 24 |
| Ankle roll | 21 | 24 | 19 | 24 |

- **The four heavy joints limp:** 18 of 192 stayed up. **Hip yaw and ankle roll limp:** 93 of 96.
- So the line runs between heavy and light joints, not between knee and hip pitch.
- These are 24 trials on 6 robots, not 24 robots. The brake itself was not in this comparison.

**It also breaks change 1.** The timer ends with all brakes closed and all drives off. If hip pitch and ankle pitch have no brake, the standing robot folds. Every robot in our runs that lost all torque fell (`topics/BALANCE.md`).

**What to do instead.** Keep "every loaded joint: a brake" (`RECOMMENDATION.md` line 71). If money must be saved, question the brakes on hip yaw and ankle roll first. Card C should start there. Nobody is about to buy 24: the plan says not to buy for a whole limb before the first real joint is tested.

## Finding 3: the hot brake

- **By hand at 15:1, our chosen gear:** 4 N·m × 0.7 × 15 = 42 N·m hot, 60 cold. The walk peaks at 51.3 N·m in the hip roll and 73.0 in the knee. RMS is 24.4 and 29.9.
- So a hot brake holds the usual load and may slip at a peak. At the knee even a cold one may.
- `topics/PACKAGE.md` already counts only 37.8 N·m for a heavy brake, and `topics/VIRTUALJOINT.md` line 297 names the hot brake as a gap.
- **A stronger brake is not the answer yet.** It adds mass, heat and gear load (finding 8). A short slip is also not a fall.
- **Act:** in card C draw the grip from 0.7 to 1.75 times the rating. At each start, test a leg brake at its own largest standing load. 17.3 N·m is the arm joint's number.

## Change 4: "hold" on a carrying leg

- **The code reading is right.** I read `ISR_DoPositionTimeout`: in mode 10 it passes 0.0 as feed-forward torque.
- **The case is already covered on paper.** The board pauses after 8 ms without a drive's answer (`topics/STOPBOARD.md` line 284), before the drive's own time-out of 30 to 50 ms. A pause closes the brake.
- **So the change is one sentence, not firmware:** a silent drive in a stepping leg gets its brake, and "hold" only bridges the 24 to 32 ms until it grips.
- **One conflict to settle:** RECOVER wants the drives to follow a slowing path with the last torque kept, and the brake only at the end. That was tested with both feet down. The board must know which case it is in, or use one rule for both. Card B should include the 8 ms brake.
- **Keep mode 10.** It is still the best of the three moteus settings we tried: 229 of 288, against 139 and 111.

## Change 5: room for pads

- **By hand:** 4² / (2 × 23 × 9.81) = 0.035 m of squeeze. If half a pad's thickness is usable, that is about 70 mm of pad.
- 23 g was reached with an airbag, not a pad. The knee and hip pads gave about 60 g. That needs 14 mm of squeeze, or about 27 mm of pad.
- **Act:** when the frame is drawn, leave 30 mm at knees, hips, elbows and shoulders, and decide on the head separately. It may hit at 7.4 m/s, where 60 g needs 47 mm of squeeze.
- **New cost:** thicker limbs, less joint travel, warmer motors under foam. Do not cover motors or brakes.
- **The stand comes first.** Pads matter once the robot leaves it.

## Findings that change nothing to build

- **5.** The report draws no change from it. "It may fall, whatever the program does" is already on ROBOTSTOP.
- **6.** The hand sum is right for a push of 0.1 s: 10.6 × 0.372 / (1 − e^−0.372) = 12.7 N·s. ROBOTSTOP line 199 should say that 10.6 is for an instant knock. The rule "hold it from above" does not depend on it.
- **8.** 130 N·m is a one-joint guess that the report itself calls high. Drop tests can wait until a joint exists.
- **9.** We already stop only the bad joint, then put the foot down and stand. A planned stop or false alarm felled 1 of 36. Letting the legs walk on would be weaker: carrying on felled 24 of 76 even with only the bad joint cut. The useful rest is a test: do footsteps trip an arm limit?

## What I did not check

- The outside papers, the standards, and the falls by joint in ROBOTSTOP's own result files.
- Whether 30 mm fits any real limb. No frame is drawn.
- Whether a "stand" request arrives in time over a real radio link.
