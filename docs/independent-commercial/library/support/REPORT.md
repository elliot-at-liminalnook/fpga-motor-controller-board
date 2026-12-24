# Holding the robot up while testing: rest the arm on a soft bolted stop, and step on a short slack line

*2026-12-23. Reading and hand sums only. Nothing built, simulated or measured here. Not a safety assessment.*

## The answer

- **One joint:** assume the brake fails. Bolt a soft stop 5° below the arm and another above it. Keep people outside a fixed panel.
- **Whole robot:** hang it with the balance program locked out. Load the feet, start balance, then give a short, measured slack.
- **A line needs slack, stiffness and load together.** A load alone means nothing.
- **A runaway is the unsolved case.** A runaway is a motor that drives on unasked. Its pad has no margin, and the stop can break our torque sensor.
- **Nobody we found has published** a measured catching force for a free humanoid, or a full bring-up plan with pass marks (about ten searches).

Details: [stand](stand.md), [gantry](gantry.md), [sequence](sequence.md), [review](REVIEW.md), [sources](SOURCES.md). **Where they differ, use this page.**

## What it changes in our design

1. **Movable padded stops, below and above, from the first powered step** (findings 1 to 3).
2. **Lowest current limit that does the step.** At 20 A instead of 60 A, a 10° downward runaway brings 7 J, not 16 J.
3. **"Feet loaded" lock.** Balance does not start until both feet report weight (finding 4).
4. **A line rule:** no stiffer than 50 kN/m, slack only as long as the motion needs, a load sensor in the line (findings 5, 6).
5. **More stages in FALSESTOP:** all joints on a desk, hanging, feet loaded, stepping under a slack line, then free, one motion at a time (finding 7).

None of this needs a custom drive.

## Findings

**1. A stop close below the arm makes a dead brake dull.**
- Value: 5° gives 17.28 N·m × 0.087 = 1.5 J and a 35 mm hand drop. From level to hanging it is 17.3 J.
- Source: our sums. German insurers ask for a support or the lowest position during maintenance: [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), Table 1, W1.
- Type: estimate, official guidance. Confidence: high.
- Affects: `topics/BENCHDAY.md`.

**2. The pads suggested for a runaway have no margin.**
- Value: through a 20° window at 60 A, 32 J arrive. Motor and gravity add 10 to 14 J while the pad squeezes. The total is 42 to 46 J. The TR76-46 pad is listed for 34.5 J, or 43 J in an emergency.
- At 37.8 V full speed the arm meets the pad at 7.9 m/s. The limit is 5 m/s.
- Source: [ACE TR sheet](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), pp. 100–101.
- Type: maker's specification, estimate. Confidence: medium.
- Affects: the stand, `topics/BENCHDAY.md`.

**3. The stop's peak can break the torque sensor before the gear.**
- Peak force is about 3 times "rated energy ÷ listed stroke", read from one pad's chart.
- The sensor's last limit is 150 N·m. The gear broke at 240.

| Case, pad at 0.3 m | Through gear and sensor: model's arm | Weight at the hand |
|---|---:|---:|
| 5° drop, TR67-40 | 57 N·m | 21 N·m |
| Fall from level, TR67-40 | 178 N·m | 66 N·m |
| TR76-46 at rated energy, push left out | 290 N·m | 107 N·m |

- The second arm is closer to one we would build.
- Source: same sheet; `joint/outside/PARTS.md`, parts table.
- Type: estimate scaled from another pad size. Confidence: low to medium.
- Affects: PARTS, the stand.

**4. Balance running with the feet in the air has wrecked tests.**
- Value: in July 2025 a hung humanoid thrashed and its rig came down. The operator blamed a full-body program with the feet off the ground. An earlier report, dated 2 June 2025, blames a program that read the rope's pull as a fall.
- Source: [VnExpress](https://e.vnexpress.net/news/tech/tech-news/fighter-humanoid-robot-thrashes-violently-sparking-safety-fears-4917778.html), [Fox News](https://www.foxnews.com/tech/humanoid-robot-malfunctions-sparks-viral-panic.amp). The clip was not verified, and Fox names no expert.
- Type: user reports through the press. Confidence: medium.
- Affects: `topics/BALANCE.md`.

**5. The line's stiffness matters as much as the slack.**
- Value, 43.5 kg robot, straight drop:

| Slack | 25 kN/m, climbing rope | 50 kN/m | 124 kN/m, nylon sling |
|---|---:|---:|---:|
| 60 mm, one 0.3 m side step under a fixed hook | 1.6 kN | 2.1 kN | 3.0 kN |
| 120 mm, our crouch | 2.1 kN | 2.7 kN | 4.0 kN |

- Swinging is left out, so 3 kN for hook, frame and robot has no proven margin.
- Source: our sums; stiffness worked back from [DMM drop tests](https://dmmshop-staging.azurewebsites.net/Knowledge/June-2010/How-to-Break-Nylon-Dyneema®-Slings).
- Type: estimate. Confidence: medium.
- Affects: `library/standards/SECOND.md`.

**6. Laboratories step on a slack line, not a tight one.**
- Value: the ATRIAS and Digit teams used cables that go taut only in a fall. No slack length is given.
- Source: [ATRIAS](https://mime.engineering.oregonstate.edu/research/drl/_documents/hubicki_2016.pdf), PDF p. 9; [arXiv 2309.14546](https://arxiv.org/pdf/2309.14546), p. 3.
- Type: published method. Confidence: high.
- Affects: SECOND.md, `topics/ROBOTSTOP.md`.

**7. The line comes off per motion, not per hour.**
- Value: one team ran 177 motions under a gantry. None loaded it. The ones judged safe were repeated without it.
- Makers agree: hang first, feet down before balance. Unitree gives slack after balance starts, AgiBot before.
- Source: [arXiv 2609.26420](https://arxiv.org/pdf/2609.26420), pp. 3, 7; [H1 manual](https://www.docs.mybotshop.de/downloads/H1_User_Manual.pdf), pp. 8–10; [X2 guide](https://x2-aimdk.agibot.com/en/latest/operation_guide/start_up_guide.html).
- Type: measured; makers' instructions. Confidence: medium.
- Affects: `topics/FALSESTOP.md`.

**8. 6 mm polycarbonate is enough on paper. Acrylic is not.**
- Value: 6 mm stopped 1.25 kg at 50 m/s, 1,562 J. Our worst thrown weight is 247 J. 12 mm acrylic failed every class.
- Conditions: blunt steel, new 500 mm sheets, edges held. Sharp corners untested.
- Source: [Mewes and Trapp, 2000](https://portal.ciop.pl/CIOPPortalWAR/file/72548/2013121202733&R2000-V6-N4-str507-520.pdf), Tables 1–3.
- Type: measured. Confidence: high for the tests, medium for us.
- Affects: `library/bench/safety.md`, `MEASURE.md`.

**9. Evidence against us: lines can slow a team.**
- Value: some 2015 DARPA contest teams banned safety lines early. They said lines made operators too careful.
- Source: [contest paper](http://chenggang-liu.com/publications/jfr-what.pdf), PDF p. 10.
- Type: user report. Confidence: medium.
- Affects: FALSESTOP. Give each line an end date.

## Contradictions with our pages (rechecked today)

| File, line | It says | Change |
|---|---|---|
| `library/standards/SECOND.md` 7–8 | "Nearly tight", 1.8 to 2.7 kN | Short measured slack. True only for 36 to 54 kN/m |
| `topics/FALSESTOP.md` 187–188 | Arm, then whole robot; tether off after 100 hours | Add the stages above. Add "line never loaded" |
| `topics/BALANCE.md` 99 | Hang the robot in early tests | Add: balance locked out until the feet carry weight |
| `topics/BENCHDAY.md` 43 | A failed brake lets the arm swing back | Name the padded stops, as `steps.py` 94 does |
| `library/bench/safety.md` 189, 215 | Panel unknown | Finding 8 |
| `topics/FAULTTREE.md` 46 | "Hard stops" | Soft stops |
| `library/failures/part-12.md` 181 | "Balance on while hung" is our guess | It is the operator's account |

## What remains unknown

- The true catching force, and the stiffness of a real line at 1 to 4 kN.
- What stops a full-voltage runaway.
- What our stop button does to a healthy stepping robot.
- Whether our estimate of 3 m from the walking line is far enough for people.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question | Why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| 1. Does the stand catch the arm without a drive? | Everything rests on it | Arm on its own bearings, remote release, 1.1 then 4.4 kg | 1.5 J at 5°, 17.3 J from level | Pad at full stroke, a bolt moved | hardware, first |
| 2. How much torque passes the gear at a stop? | Pad, sensor and window | Virtual joint, three pads, both arms, motor off and pushing | Table in finding 3 | Under 100 N·m with a plain steel stop | heavy, high |
| 3. How hard does the line catch? | Sizes hook and frame | 43.5 kg dead weight, 0 to 100 mm slack, nobody near | 0.85 to 2.5 kN at 50 kN/m | Over 3 kN | hardware, before any hung robot |
| 4. Does our balance program thrash while hanging? | Is the lock needed? | Simulate feet 50 mm up, then 10, 50, 100% loaded | No sum possible | Joints stay below 1 rad/s | light, high |
| 5. Do knees and hands clear the floor after a stop on slack? | Line or two-step button | Simulate 25 to 124 kN/m, 25 to 120 mm, random moments | 92 mm drop at 44 kN/m, 50 mm slack | Contact in over 5% of runs | heavy, high |

## What changed after review

**Fixed**
- Pad energy now includes the push during the squeeze. The pad for full 24 V speed, TR100-60, is for emergencies only.
- Peak forces replace averages, and the torque sensor is checked too.
- Slack follows the motion. The old 100 mm did not allow our crouch.
- The thrashing reports are two events.

**Withdrawn**
- TR76-46 as the runaway pad.
- The strap with 10 mm of slack. The stop needs 30 mm plus the pad's squeeze.
- "Our walker would almost surely fail 59 walks." The 14 of 224 counts robots, not walks.
- A third stand-key position. `stop-button.md` 144 already covers a slack line.
- Stepping on a "nearly tight" line.

**Objections rejected**
- "Peak at full stroke." The chart shows it at 42 of 57 mm, near rated energy. The factor of 3 stays.
- "A bigger pad." It takes the energy, not the peak force. Narrow the window and lower the current first.
