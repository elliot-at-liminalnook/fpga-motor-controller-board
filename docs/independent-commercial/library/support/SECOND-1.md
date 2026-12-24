# Second review 1 of area "support": do the sources say it?

*2026-12-23. Review of [REPORT.md](REPORT.md). I opened each cited source myself. Reading and hand sums only. Nothing built, simulated or measured. Not a safety assessment.*

## Answer

**The quoted numbers are in the sources. Several conclusions are wider than the sources.** All changes survive, six of the eight with a correction. The three corrections that matter most:

1. **The torque sensor has a lower limit than the report uses.** Its maker gives 120 % as the safe overload and 150 % as the ultimate one. For the 100 N·m size that is 120 N·m, not 150, for a stop we expect to hit more than once.
2. **"7 J instead of 16 J" leaves out the push while the pad squeezes.** That is the mistake the report corrected in finding 2. With it, the figures are up to about 13 J and 28 J.
3. **The evidence for stepping on a slack line is one robot marching in place.** Both Digit papers are about a robot that stands. Neither shows it stepping.

## Verdicts

| Finding | Change to what we build, buy, wire, program or test | Verdict | My evidence |
|---|---|---|---|
| 1 | Movable padded stop 5° below the arm, and one above, from the first powered step | **Uphold** | DGUV FBHM-005, Table 1, W1: support, or lowest end position. The sum is right |
| 2 | Drop TR76-46 as the runaway pad. Lowest current limit that does the step | **Uphold with correction** | ACE sheet p. 101: 34.5 and 43 J, 46 mm. The 7 and 16 J are too low |
| 3 | Choose pad and window by peak force, and check the torque sensor | **Uphold with correction** | Chart gives a factor of 3.1. Safe limit is 120 N·m. REV's 240 N·m is a static figure |
| 4 | "Feet loaded" lock before balance starts | **Uphold with correction** | NVIDIA's guide says it directly. The press reports are weak support |
| 5 | Line no stiffer than 50 kN/m, load sensor in the line | **Uphold with correction** | Sums right. The stiffnesses belong to 0.6 m lines only, and rest on a second-hand mass |
| 6 | Slack line instead of "nearly tight" while stepping | **Uphold with correction** | ATRIAS PDF pp. 18 and 19, not p. 9. Digit was standing |
| 7 | More stages in FALSESTOP, line removed motion by motion | **Uphold with correction** | arXiv 2609.26420 p. 7: only "a subset" was repeated, size not given |
| 8 | 6 mm polycarbonate panel, not acrylic | **Uphold** as a starting choice | Tables 1 to 3 read as images. All values match |

Finding 9 changes no part. Its source says what the report says (contest paper, PDF p. 10). "Give each line an end date" is our inference, not the paper's.

## Details

### 1. Stops below and above: uphold

- **Source:** [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), 17 August 2021, Table 1, p. 8. Case W1 lists support or, as far as possible, the lowest end position.
- **Limit:** W1 covers maintenance on vertical machine axes, with the mains switch locked. It does not cover a powered test. The report says "during maintenance", which is fair.
- **Sum:** 17.28 N·m × 0.0873 rad = 1.51 J. 0.4 m × 0.0873 = 35 mm. Both right.
- **The upper stop** is our own reasoning. DGUV does not ask for it.

### 2. Runaway pads and current limit: uphold with correction

- **Source:** ACE TUBUS TR sheet, issue 08.2016, pp. 100–101, project copy. TR76-46: 34.5 J continuous, 43 J emergency stop, 46 mm. Impact speed at most 5 m/s.
- **Newer issue:** the ACE catalogue of 04.2018, also in the project, gives the same figures for TR67-40 and TR76-46. I found no newer change.
- **Missing condition:** ACE says that it should make or approve the choice of damper (p. 101).
- **Correction to design change 2.** The 7 J and 16 J stop at first contact:
  - 20 A: torque is 20 × 0.083 × 15 = 24.9 N·m, plus 17.3 of gravity = 42.2 N·m. Over 10° that is 7.4 J.
  - 60 A: 74.7 + 17.3 = 92 N·m. Over 10° that is 16.1 J.
  - The TR67-40 may squeeze by up to 40 mm. At 0.3 m that is 0.133 rad, which adds 5.6 J and 12.3 J.
  - **Totals: up to 13 J at 20 A and 28 J at 60 A.** The second is over the pad's 23 J continuous rating and under its 33 J emergency rating.
- **The direction of the advice holds:** a lower limit halves the energy. It works only if the drive still obeys its limit.

### 3. Peak force and torque sensor: uphold with correction

- **The factor of 3 is on the chart.** The TR93-57 force curve ends near 5,000 N. Its axis runs evenly from 0 to 44 mm, so the end is at about 42 mm.
- **My check:** the area under the upper curve is about 0.5 × 3,700 N × 0.0355 m + 4,350 N × 0.007 m = 66 + 30 = 96 J. The rating is 92 J. So the peak does belong to rated energy. 5,000 ÷ (92 ÷ 0.057) = 3.1.
- **The factor is only valid at rated energy.** For smaller hits the curve must be read again. The report did that: reading the chart by eye, I get about 50 N·m for its 57 and about 180 for its 178.
- **Correction, sensor:** [ATO's page](https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm) (read through a page reader) lists a safety overload of 120 % and an ultimate overload of 150 %. Our own [TORQUECELL](../../topics/TORQUECELL.md) lines 54 to 58 already use both. **Use 120 N·m as the design limit for the 100 N·m size.** 150 is where it may break.
- **Correction, gear:** [REV](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) (page reader) gives 240 N·m for the 5:1 stage as a *static* load. The page warns that shock loads can break a gearbox even within its steady limits. A stop is a shock, so 240 is not a safe comparison.
- **What this changes:** the 5° drop, 57 N·m, stays well inside. The fall from level with the model's arm, 178 N·m, is over both sensor limits.
- **Still an estimate:** the factor comes from one pad size. ACE offers curves for each type on request.

### 4. "Feet loaded" lock: uphold with correction

- **Better source than the press:** [NVIDIA's G1 deployment guide](https://nvidia-isaac.github.io/GR00T-E2E-Reference-Workflow/real-robot-workflow/real-deployment.html) says to put the feet on the ground first and not to enable lower-body control while the robot hangs. It is a vendor instruction, and it states our rule. The report cites it only in the detailed pages. It belongs in finding 4.
- **Press, July 2025:** [VnExpress](https://e.vnexpress.net/news/tech/tech-news/fighter-humanoid-robot-thrashes-violently-sparking-safety-fears-4917778.html) does quote the operator on a full-body program with the feet off the ground. It also reports speculation about a publicity stunt. The report leaves that out.
- **Press, June 2025:** [Fox News](https://www.foxnews.com/tech/humanoid-robot-malfunctions-sparks-viral-panic.amp) blames the head tether, not feet in the air. It supports "a pulling line can upset balance", not this lock.
- **Beyond the sources:** both makers' orders check the feet by eye. None describes an automatic lock with foot sensors. That part is our design.

### 5. Line stiffness: uphold with correction

- **Source values are there:** [DMM, 2010](https://dmmshop-staging.azurewebsites.net/Knowledge/June-2010/How-to-Break-Nylon-Dyneema®-Slings), 60 cm line, 60 cm fall: nylon 16 mm 11.6 kN, 11 mm semi-static rope 7.3 kN, 10 mm dynamic rope 5.7 kN.
- **My sums agree:** 124 kN/m for nylon and 25 kN/m for dynamic rope. The same rope's longer fall, 7.4 kN from 1.2 m, gives 23 kN/m. That is a useful second check.
- **Correction, length:** these are the stiffnesses of a **0.6 m** line. REPORT.md does not say so. A line twice as long is about half as stiff. "No stiffer than 50 kN/m" must be a figure for the whole installed line, with its length.
- **Correction, material:** the two rope rows are tied climbing lanyards ("cowstails"). Knots tighten and take up energy. A sewn or unknotted rope may be stiffer.
- **Correction, mass:** DMM's page gives no test mass. The 80 kg comes from [another writer](https://sierradescents.com/2010/07/slings-physics.html), who names no source. Our stiffness depends directly on it.
- **So buy by test, not by table.** Card 3, a dead weight on the real line, should come before the line is chosen. The load sensor is right for the same reason.

### 6. Slack instead of nearly tight: uphold with correction

- **ATRIAS:** [the paper](https://mime.engineering.oregonstate.edu/research/drl/_documents/hubicki_2016.pdf) mentions the slack safety cable on PDF pp. 18 and 19. Page 9, which the report cites, only describes a lifting eye for an overhead gantry.
- **What the robot did there:** it marched in place. It did not walk across a floor on that cable.
- **Digit:** [arXiv 2309.14546](https://arxiv.org/pdf/2309.14546), p. 3, does describe a gantry with a slack cable. But its title and text limit the work to *standing*, pushed with a pole. The second paper, [arXiv 2506.01141](https://arxiv.org/pdf/2506.01141v3), p. 4, is also about standing.
- **So "laboratories step on a slack line" rests on one robot, in place.** Confidence should be medium, not high.
- **Makers support slack more directly.** The AgiBot guide wants the rope slack "with extra margin" before force-controlled standing. The G1 manual releases the hook once the robot is stable, before it walks (printed pp. 15 and 16).
- **The geometry is our strongest argument.** With a fixed hook 0.7 m up, a 0.3 m side step needs √(0.7² + 0.3²) − 0.7 = 62 mm more line. A nearly tight line would pull.
- **Not in any source:** how much slack. The report says so.

### 7. Line removed per motion: uphold with correction

- **Source:** [arXiv 2609.26420](https://arxiv.org/pdf/2609.26420), a preprint. P. 3: every clip ran first under a gantry. P. 7: 177 of 177 finished standing, one try each.
- **Correction 1:** the paper repeated "a subset judged safe" without the gantry and gives no size. "The ones judged safe were repeated" reads as if all were.
- **Correction 2:** the paper says that the 21 unstable motions recovered without loading the gantry. For the other 156 it is implied, not stated. No load sensor is mentioned in the passages I read.
- **Correction 3:** the robot and its controller were already mature, and a simulator had passed each motion first. This supports the *order*, not a number of clean runs for us.
- **Makers' order:** confirmed in the [H1 manual](https://www.docs.mybotshop.de/downloads/H1_User_Manual.pdf), p. 10, and the [X2 guide](https://x2-aimdk.agibot.com/en/latest/operation_guide/start_up_guide.html) (page reader). Both put the feet down before balance.
- **The new FALSESTOP stages** are our synthesis. No source has the whole list. The report says that too.

### 8. Polycarbonate panel: uphold as a starting choice

- **Source:** [Mewes and Trapp, 2000](https://portal.ciop.pl/CIOPPortalWAR/file/72548/2013121202733&R2000-V6-N4-str507-520.pdf), Table 2, p. 513. 6 mm polycarbonate met classes A1, A2 and B1. B1 is 1.25 kg at 50 m/s, 1,562 J. 12 mm acrylic met none.
- **It failed** A3 (0.625 kg at 80 m/s, 2,000 J), B2 (2,480 J) and C1 (2.5 kg at 50 m/s, 3,124 J).
- **Our case:** 0.5 × 4.40 × 10.6² = 247 J, about a sixth of the class that passed.
- **Outside the test:** our 4.40 kg is heavier than any projectile tested. The heaviest that 6 mm passed was 1.25 kg. The low speed makes this likely to be fine, but no test shows it.
- **Conditions to copy:** 500 × 500 mm sheet, 25 mm held on every side in a rigid frame, new material. A larger sheet is a different case.

## Contradictions table: checked

Seven of seven quotations are in our pages, at or next to the lines given. One is missing from the report: TORQUECELL lines 52 to 58 ask for *solid metal* stops to protect a load cell. Those guard the sensor housing, not the arm. FAULTTREE's "soft stops" wording should not be applied to them.

## What I did not check

- ATO, REV, NVIDIA, DMM, Sierra Descents, AgiBot, VnExpress and Fox were read through a page reader, not word for word.
- The pad curves for TR67-40 and TR76-46. They are not public in the sheets I opened.
- The sources used only in stand.md, gantry.md and sequence.md, apart from the G1 manual, NVIDIA and arXiv 2506.01141.
- Whether anyone has published a catching force for a free humanoid. I did not repeat that search.
