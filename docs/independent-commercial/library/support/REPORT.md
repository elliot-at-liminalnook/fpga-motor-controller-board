# Holding the robot up while testing: rest the arm on a soft bolted stop, and step on a short slack line

*2026-12-23. Reading and hand sums only. Nothing built, simulated or measured here. Not a safety assessment. Follows [SECOND.md](SECOND.md).*

## The answer

- **One joint:** assume the brake fails. Bolt soft stops below and above the arm. Keep people outside a fixed panel.
- **Whole robot:** hang it with the balance program locked out. Load the feet, start balance, then give a short, measured slack.
- **Open case:** a runaway (a motor that drives on unasked) at full battery current in a wide window. By hand sum, a narrow window and a low current limit bring it inside a listed pad rating.
- **Nobody we found has published** a measured catching force for a free humanoid, or a full bring-up plan with pass marks (about ten searches).

Details: [stand](stand.md), [gantry](gantry.md), [sequence](sequence.md), [review](REVIEW.md), [sources](SOURCES.md). **Where they differ, SECOND.md rules, then this page.**

## What it changes in our design

Eight changes stand after three second reviews. None needs a custom drive.

1. **Padded, bolted stops below and above the arm from the first step.** Holding and lowering: 5° beyond the planned path. Swings: just outside the swing.
2. **A drive current limit per step.** 20 A for holding, more only where needed (brake test: up to 54 A).
3. **No TR76-46 pad for a 60 A runaway through 20°.**
4. **Pad and window chosen to keep the torque sensor under 120 N·m.**
5. **Balance does not start until the feet carry weight.** How the robot knows is undecided: we found no foot sensor in our design.
6. **Step on short, measured slack.** State slack, whole-line stiffness and load together. Put a load sensor in the line. 3 kN is a working load, not a breaking load.
7. **More stages in FALSESTOP:** desk, hanging, feet loaded, slack line, then free, one motion at a time. **Keep the hours.** Add "line never loaded".
8. **6 mm polycarbonate, not acrylic, for the heavy stand.** Copy the tested edge grip and 500 mm sheet. A panel is not a stop.

**Fallen:** "per motion, not per hour", and an end date for each line.

## Findings

**1. A stop close below the arm makes a dead brake dull.**
- Value: 5° gives 17.28 N·m × 0.087 = 1.5 J from rest, and a 35 mm hand drop. From level to hanging it is 17.3 J.
- Source: our sums. German insurers ask for a support or the lowest position during maintenance: [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), Table 1, W1.
- Type: estimate, official guidance. Confidence: high.
- Affects: `topics/BENCHDAY.md`, `steps.py`.

**2. The pads suggested for a runaway have no margin. Less current helps more.**
- Value: through a 20° window at 60 A, 42 to 46 J arrive, squeeze included. The TR76-46 is listed for 34.5 J, or 43 J in an emergency.
- Through 10° it is up to 28 J at 60 A and 13 J at 20 A.
- Source: our sums; [ACE TR sheet](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), pp. 100–101.
- Type: maker's specification, estimate. Confidence: medium. It fails if the drive ignores its limit, so limit the supply too.
- Affects: the stand, `steps.py`, `data.py`.

**3. The stop's peak can break the torque sensor before the gear.**
- Peak force is about 3 times "rated energy ÷ listed stroke", read from one pad's chart.
- The sensor is safe to 120 N·m, and its last limit is 150 ([maker](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm)). The gear's 5:1 stage failed at 240 N·m under a still load. Its [maker](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) warns that shocks can break it lower.

| Case, pad at 0.3 m, motor's push left out | Through gear and sensor: model's arm | Weight at the hand |
|---|---:|---:|
| 5° drop, TR67-40 | 57 N·m | 21 N·m |
| Fall from level, TR67-40 | 178 N·m | 66 N·m |
| TR76-46 at rated energy | 290 N·m | 107 N·m |

- The second arm is closer to one we would build. With the push, its 60 A runaway gives about 170 N·m and fails. At 20 A through 10° it gives about 87 to 95 and passes.
- Type: estimate scaled from another pad size. Confidence: low to medium.
- Affects: `joint/outside/PARTS.md` 13 (add the safe limit), the stand.

**4. Do not start balance with the feet in the air.**
- Value: NVIDIA's guide forbids lower-body control while the robot hangs. In July 2025 a hung humanoid thrashed and its rig came down. The operator blamed a full-body program with the feet off the ground.
- Source: [NVIDIA](https://nvidia-isaac.github.io/GR00T-E2E-Reference-Workflow/real-robot-workflow/real-deployment.html); [VnExpress](https://e.vnexpress.net/news/tech/tech-news/fighter-humanoid-robot-thrashes-violently-sparking-safety-fears-4917778.html), clip not verified. An earlier [report](https://www.foxnews.com/tech/humanoid-robot-malfunctions-sparks-viral-panic.amp) blames a pulling rope.
- Type: vendor instruction; user reports through the press. Confidence: high for the rule, low to medium for the stories.
- Affects: `topics/BALANCE.md`, `library/specs/robot-stop-logic.md`.

**5. The line's stiffness matters as much as the slack.**
- Value, 43.5 kg robot, straight drop:

| Slack | 25 kN/m, climbing rope | 50 kN/m | 124 kN/m, nylon sling |
|---|---:|---:|---:|
| 60 mm, which one 0.3 m side step needs | 1.6 kN | 2.1 kN | 3.0 kN |
| 120 mm, our crouch | 2.1 kN | 2.7 kN | 4.0 kN |

- Swinging is left out, so 3 kN has no proven margin.
- Source: our sums; stiffness worked back from [DMM drop tests](https://dmmshop-staging.azurewebsites.net/Knowledge/June-2010/How-to-Break-Nylon-Dyneema®-Slings) on 0.6 m lines, with a mass of 80 kg that only [another writer](https://sierradescents.com/2010/07/slings-physics.html) states. A line twice as long is about half as stiff.
- Type: estimate. Confidence: medium.
- Affects: `library/standards/SECOND.md`.

**6. Two laboratories used a slack line, not a tight one. One of them was stepping.**
- Value: ATRIAS stepped in place on a cable that goes taut only in a fall. Digit stood on a slack cable while it was pushed, and the gantry caught it. No slack length is given.
- Source: [ATRIAS](https://mime.engineering.oregonstate.edu/research/drl/_documents/hubicki_2016.pdf), PDF pp. 18–19; [arXiv 2309.14546](https://arxiv.org/pdf/2309.14546), p. 3.
- Type: published method, estimate. Confidence: high that they did it, medium as a rule for stepping.
- Affects: SECOND.md, `robot-stop-logic.md`.

**7. One team tried every motion under a gantry first, then some without it.**
- Value: 177 motions, once each. None fell, and the 21 judged unstable recovered without loading the gantry. A subset judged safe was repeated without it. Its size is not given.
- Makers agree: hang first, feet down before balance. Unitree gives slack after balance starts, AgiBot before.
- Source: [arXiv 2609.26420](https://arxiv.org/pdf/2609.26420), pp. 3, 7; [H1 manual](https://www.docs.mybotshop.de/downloads/H1_User_Manual.pdf), pp. 8–10 (printed numbers, PDF pp. 10–12); [X2 guide](https://x2-aimdk.agibot.com/en/latest/operation_guide/start_up_guide.html).
- Type: measured; makers' instructions. Confidence: medium. Their controller was mature.
- Affects: `topics/FALSESTOP.md`.

**8. 6 mm polycarbonate is enough on paper. Acrylic is not.**
- Value: 6 mm stopped 1.25 kg at 50 m/s, 1,562 J. Our worst thrown weight is 247 J, but at 4.40 kg it is heavier than any weight that 6 mm stopped. 12 mm acrylic failed every class.
- Conditions: blunt steel, new 500 mm sheets, edges held 25 mm deep. Sharp corners untested.
- Source: [Mewes and Trapp, 2000](https://portal.ciop.pl/CIOPPortalWAR/file/72548/2013121202733&R2000-V6-N4-str507-520.pdf), Tables 1–3.
- Type: measured. Confidence: high for the tests, medium for us.
- Affects: `library/bench/safety.md` 189, 215; `MEASURE.md` 175.

**9. Evidence against us: lines can slow a team.**
- Value: some 2015 DARPA contest teams banned them early, saying lines made operators too careful.
- Source: [contest paper](http://chenggang-liu.com/publications/jfr-what.pdf), PDF p. 10.
- Type: user report. Confidence: medium.
- Affects: FALSESTOP. A line ends at the stage's pass mark, not on a date.

## Contradictions with our pages

| File, line | Change |
|---|---|
| `library/standards/SECOND.md` 7–8; `library/specs/robot-stop-logic.md` 18, 122 | "Nearly tight" becomes change 6. 1.8 to 2.7 kN is true only for 36 to 54 kN/m |
| `robot-stop-logic.md` 164; `topics/BALANCE.md` 99 | Add change 5 |
| `topics/FALSESTOP.md` 186–188 | Add change 7 |
| `topics/BENCHDAY.md` 43 | Name the padded stops, as `steps.py` 94 does |
| `library/failures/part-12.md` 183 (row S10) | Wording only: "our guess" is the operator's account |

## What remains unknown

- The true catching force, and the stiffness of a real line at 1 to 4 kN.
- What our stop button does to a healthy stepping robot.
- How far people must stay from the walking line. Our 3 m is a guess: 1 m of it is an assumed lurch with no source.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question | Why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| 1. Does the stand catch the arm without a drive? | All rests on it | Arm on own bearings, remote release, 1.1 then 4.4 kg | 1.5 J at 5°, 17.3 J from level | Pad at full stroke | hardware, first |
| 2. How much torque passes the gear at a stop? | Pad, window | Virtual joint, three pads, both arms, stop at 0.3 and 0.15 m, motor off and on | Finding 3 | Under 100 N·m with a steel stop | heavy, high |
| 3. How hard does the line catch? | Hook, rope | 43.5 kg dead weight, 0 to 100 mm slack, nobody near | 0.85 to 2.5 kN at 50 kN/m | Over 3 kN | hardware, before any hung robot |
| 4. Does balance thrash while hanging? | Lock needed? | Simulate feet 50 mm up, then 10, 50, 100 % loaded | No sum possible | Joints below 1 rad/s | light, high |
| 5. Do knees and hands clear the floor after a stop on slack? | Line or button | Simulate 25 to 124 kN/m, 25 to 120 mm | 92 mm drop at 44 kN/m, 50 mm slack | Contact in over 5 % of runs | heavy, high |

## What changed after the reviews

- **Fallen:** "the line comes off per motion, not per hour"; an end date per line; TR76-46 as the runaway pad; a strap with 10 mm of slack; stepping on a "nearly tight" line; a third stand-key position; "our walker would almost surely fail 59 walks" (the 14 of 224 counts robots, not walks).
- **Reworded:** sensor limit 120 N·m, not 150; runaway energy with the squeeze; stops by kind of test; current limit per step; 3 kN as a working load; the two press reports are two events.
- **Undecided:** stop at 0.15 m, loading order of the arm, checks after a hard hit, foot sensing, choice of rope. **Until the loading order is settled, nobody fits a stop under a raised arm.**

## Corrected after the citation audit

*2026-12-23. All ten corrections were checked at the source and applied. None was rejected. For the withdrawn paper we went further than the audit's wording and deleted it.*

- **Finding 6:** ATRIAS pages are 18–19, not 9. ATRIAS stepped in place. Digit stood. Confidence for stepping is medium. `gantry.md` is corrected too.
- **Finding 7:** the pass without the gantry was a subset of unknown size. H1 page numbers are explained.
- **Finding 3:** the sensor's safe limit (120 N·m) and the maker's shock warning for the gear were added.
- **Finding 5:** the line length (0.6 m) and the second-hand mass were added.
- **Line numbers:** `part-12.md` 183, `FALSESTOP.md` 186–188.
- **SOURCES:** Digit, Berkeley Humanoid and OECD rows corrected. Sensor, gear and NVIDIA rows added.
- **Removed from every page here:** one paper that its author withdrew pending a review for public disclosure. The 1 m lurch in our 3 m distance is now our own assumption.
- **Confidentiality search:** a word search of this folder found nothing from the known confidential documents. It does not prove that every source is free of such marks.
