# The kit gear we chose starts with more play than our model allows, and may gain much more

> **Corrected later.** [SECOND.md](SECOND.md) and [REPORT.md](REPORT.md) replace this page where they differ. The kit shaft tops out near 1,060 N·m/rad, not 1,240. Keep the 10 mrad middle of the play range. The writer of the 2.0° and 15° posts does not call himself an engineer in the posts we read. The 5 arcmin in finding 6 is a gearbox average, so it is not a clean before and after.

Written 2026-12-23, by reading only. We measured nothing and ran nothing.

**The only number we found for the REV MAXPlanetary is about 2.0° of play when new, with two 5:1 stages.** It comes from one user's forum posts. Our simulated joints draw 2 to 30 mrad of play, and 2.0° is 35 mrad. So the likely new gear lies outside the range we tested.

**The same user reports about 15° after about an hour near 75 N·m.** At our hand, 0.4 m out, that is 105 mm of free movement. He doubts that the gears alone did it, and another poster suggests looking at the output socket. Our steady load is 17.3 N·m, so this is a warning and not a forecast. But our own simulated brake stop puts 84 N·m on that gear.

**About half of the new play is not in the gears.** He puts it in the fit of the hexagonal output shaft. That half can be attacked with a better joint, without buying a better gear.

**Nobody has published a stiffness for this gear**, as far as we could find. Printed planetary gears of similar size measure 200 to 1,400 N·m/rad. A catalogue steel gear, the Neugart PLE080, states about 27,000 to 36,000. The kit's own aluminium output shaft holds the whole joint below about 1,240, and our model assumes 1,614.

## Words

- **Play** (backlash): how far the output turns freely before the gear teeth touch on the other side.
- **Torsional stiffness:** torque needed to twist the output by one radian, after the play is taken up. Low stiffness feels like a spring.
- **Lost motion:** play plus twist under a stated torque. Many "backlash" figures are really this.
- **Hex:** the six-sided output shaft and its socket. A loose fit adds play that no gear can remove.
- **Units:** 1° = 60 arcmin = 17.45 mrad. 1 N·m/arcmin = 3,438 N·m/rad.

## What it would change in our design

| Now | Proposed | Why |
|---|---|---|
| Play drawn from 2 to 30 mrad for the 15:1 joint | 10 to 80 mrad for a kit gear, plus one worn case at 260 mrad. Keep 2 to 30 for a catalogue gear | Findings 1, 2. The upper values are our judgement |
| Kit gear, with Neugart named "if the cheap gear wears or rattles" | Make that a number: measure play when new and after each work block. Change the gear or its shaft joint above a limit set beforehand | Findings 1, 2, 9 |
| The motor angle and joint angle may differ by 0.065 rad | Keep the check, but expect it to stop a healthy new kit joint more often. Add a slow warning that trends play | Arithmetic below |
| Stiffness drawn from 807 to 2,421 N·m/rad | For the kit shaft at full length, nothing above about 1,240. Or fit a short steel shaft and calculate again | Finding 10 |
| Bare hex output | Clamp, pin or bond the hex, and carry the arm on its own bearings | Findings 1, 3 |
| Second gear of the same kit as the holder | Compare a holder without play, such as the belt brake already listed in HOLDARM | A second kit gear brings its own play and the same wear |

**This does not overturn the choice of moteus or of the stop boards.** Play is mechanical, and no drive removes it. It weakens the case for the $100 gear in an arm that must place its hand well. For a leg the case is less clear.

## Arithmetic by hand

**Play at the hand,** 0.4 m from the joint:

| Play | mrad | At the hand |
|---|---:|---:|
| 0.33° (used in several of our studies) | 5.8 | 2.3 mm |
| Model middle | 10 | 4 mm |
| Model upper limit | 30 | 12 mm |
| 2.0°, new kit gear (report) | 34.9 | 14 mm |
| 15°, worn kit gear (report) | 262 | 105 mm |

**When does the "motor and joint angle disagree" rule trip?** The limit is 65 mrad. The largest healthy reading was 42 mrad on 20 development machines, with play up to 30 mrad (`PARTS.md`, "Limits of the watching board").

1. The model centres the play, so at most 15 of the 42 mrad was play. At least 27 mrad was twist and motion.
2. That leaves at most 65 − 27 = 38 mrad for play.
3. If the two sensors are matched in the middle of the play, only half of it shows. The rule trips by about 76 mrad, or 4.4°.
4. If they are matched with the teeth resting on one side, all of it shows. The rule trips by about 38 mrad, or 2.2°.

These are upper limits for that worst simulated machine. More twist than its gear had would lower them. **Case 4 is hardly more than a new kit gear at 2.0°.** The good news is that the rule would catch the 15° gear long before it got there. So write down which side the teeth rest on when the sensors are matched.

**Sinking onto the second holder.** HOLDARM allows for play plus twist at 1.3 times the load. Today that is 30 + 1.3 × 17.28 / 807 = 30 + 27.8 = 58 mrad, or 23 mm. With 2.0° it is 63 mrad, or 25 mm. With 15° it is 290 mrad, or 116 mm. HOLDARM counts more than 100 mm beyond a healthy stop as "fell".

**Falling through the play.** Gravity normally keeps the teeth on one side. They part when the brake stops the motor while the arm still moves upward. The arm then falls back through the play. With the motor side held, no damping, load M and stiffness K:

peak torque = M + √(M² + 2 × K × M × play)

| Play | At K = 1,614 N·m/rad, M = 17.3 N·m |
|---:|---:|
| 10 mrad | 17.3 + √(299 + 558) = 47 N·m |
| 34.9 mrad | 17.3 + √(299 + 1,949) = 65 N·m |
| 262 mrad | 17.3 + √(299 + 14,631) = 139 N·m |

This covers only the fall, not the arm's own speed. It shows how wear could feed itself: more play gives harder knocks, and harder knocks may give more play. That link is our reasoning. We found no test of it on a small steel gear.

## Findings

Files affected are under `docs/independent-commercial/` unless a full path is given.

### 1. A new MAXPlanetary with two 5:1 stages has about 2.0° of play

- **Value:** about 2.0° at the output, on a few new units. About half came from gear and spline clearances, mostly in the last stage. The other half came from the output hex.
- **Conditions:** ratio 25:1. No test torque or instrument is stated. Ours is 3:1 plus 5:1.
- **Source:** [Chief Delphi, thread 505971, page 8](https://www.chiefdelphi.com/t/the-thrifty-bot-2025-2026-product-releases-updates/505971?page=8), post 154, 3 December 2025.
- **Type:** user report of a measurement.
- **Confidence:** low to medium. One person, no method. He had also tested a rival gear and praises it. Against that, he calls the REV gear proven, and corrects his own worse figure.
- **Affects:** `independent/commercial/joint/outside/data.py` lines 14, 22 and 38; `topics/LEGRATIO.md` line 199.

### 2. The same gear showed about 15° after about an hour near 75 N·m

- **Value:** about 15° after about one hour at about 75 N·m. New units had about 2.0°.
- **Conditions:** shown in a video that we did not see. Load direction, cycles and stages are not stated for that unit. He suspects another cause besides the gears.
- **Source:** the same page, posts 151 and 154. In post 153 another poster calls 15° "excessive", and asks whether the play is in the gears or the output cup. In post 155 he offers a teardown. We found no result of it.
- **Type:** user report.
- **Confidence:** low for the number, medium for the direction. Finding 3 is a separate report of the same size.
- **Affects:** `topics/VIRTUALJOINT.md`, `topics/HOLDARM.md`, `topics/LEGRATIO.md`.

### 3. A second team saw 15 to 20° on a MAXPlanetary arm after overload

- **Value:** 15 to 20° of play or offset, at 125:1, coming and going.
- **Conditions:** arm driven straight from the gearbox. It sometimes vanished after taking the gearbox apart and rebuilding it. The poster and one reply suspect the screw that holds the hex. Nobody confirmed a cause.
- **Source:** [Chief Delphi, thread 496363](https://www.chiefdelphi.com/t/excessive-backlash-maxplanetary-intermittent/496363), posts 1 to 3, 20 March 2025.
- **Type:** user report.
- **Confidence:** low for the cause, medium that it happens. Play that disappears on rebuilding points to a loose joint, not worn teeth.
- **Affects:** `topics/HOLDARM.md`. "Coupling breaks" and "gear slips" should be joined by "hex comes loose".

### 4. REV states no play, stiffness or wear for this gear

- **Value:** none given. The ratings are still loads at the stage output. The maker warns that shocks can break a gearbox inside its limits, and that sideways load lowers its strength.
- **Source:** [load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings), [system page](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system), [assembly tips](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/assembly-tips-and-tricks.md). The [UltraPlanetary page](https://docs.revrobotics.com/rev-crossover-products/ultraplanetary/up-gearbox) says nothing about play either.
- **Type:** maker's pages, read in full through a summarising tool.
- **Confidence:** high for these pages, medium for all REV documents.
- **Affects:** agrees with `independent/commercial/joint/outside/PARTS.md` line 11.

### 5. A small metal robot actuator measured 0.15°

- **Value:** 0.15° (2.6 mrad) at the output of a CubeMars AK80-9, against the maker's 0.19°.
- **Conditions:** output clamped, motor turned both ways, motor sensor read. Test torque not stated. Apparently one unit, in the knee of a one-legged robot. Its age is not stated.
- **Source:** StaccaToe, [arXiv 2404.05039](https://arxiv.org/html/2404.05039), section II-D.
- **Type:** measured.
- **Confidence:** medium. The method is sound, but details are missing.
- **Affects:** `independent/commercial/bench/joints.json` line 7. Its 0.33° is an assumption, and this unit had less than half of that.

### 6. A robot joint went from about 5 to about 50 arcmin in service

- **Value:** about 5 arcmin (0.083°) on average for the R52 planetary actuator. About 50 arcmin (0.83°) at the roll joint "after extended usage".
- **Conditions:** 36:1, 20 N·m peak, in a robot that changes shape. Hours, load and method are not given. The authors blame wear and growing clearances, and replace the parts at service.
- **Source:** X2-N, [arXiv 2604.21541](https://arxiv.org/html/2604.21541), supplementary section 5.4.2; ratio and torque in Table I.
- **Type:** reported by the authors, method not given.
- **Confidence:** medium that play can grow tenfold, low for our gear. The joint also has a locking mechanism that takes knocks.
- **Affects:** `CALIBRATION.md` line 157, which says no suitable open data were found on wear and play. This is a published before-and-after figure, though not a data set.

### 7. A printed planetary gear gained 0.25 mrad an hour

- **Value:** 250 ± 30 µrad per hour per actuator, nearly straight for 57 hours. That is about 13 mrad (0.74°) each. The angle difference across two actuators rose from 56 to 82 mrad.
- **Conditions:** two 7.5:1 printed actuators, back to back, replaying torque and speed from a walking robot, about 420,000 strides. No failure.
- **Source:** [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395), sections 3.5 and 4.5.
- **Type:** measured. The split between play and twist is the authors' assumption that stiffness did not change.
- **Confidence:** high for this design. It is the best wear record we found. It does not carry over to steel.
- **By hand:** 250 µrad/h × 57 h = 14.3 mrad, which agrees with 13. At that rate, 30 mrad more takes 120 hours.
- **Affects:** `OPEN-HARDWARE.md` line 102 (Michigan 7.5:1), which gives the 57 hours but not the growth.

### 8. Measured printed gears: 0.11 to 2.6° and 200 to 1,400 N·m/rad

| Gear | Ratio | Play | Stiffness, N·m/rad | How tested | Source |
|---|---:|---:|---:|---|---|
| COMPAct, one stage | 7.2 | 0.59° | 243 | Up to ±20 N·m | [2510.07197](https://arxiv.org/html/2510.07197v2), V-B |
| COMPAct, compound | 14 | 2.6° | 202 | Same | Same |
| Compound, later study | 14 | 0.311 ± 0.004° | 822 ± 10 | Play at ±2, stiffness at ±20 N·m, nine readings | [2611.24142](https://arxiv.org/pdf/2611.24142), VI-B, Table II |
| Same, with idle sun | 14 | 0.213 ± 0.014° | 1,394 ± 167 | Same | Same |
| CO30 | 30 | 0.53 ± 0.21° | 723 ± 71 | By hand without load; stiffness to 25 N·m | [10.1115/1.4071656](https://doi.org/10.1115/1.4071656) ([open copy](https://www.iris.santannapisa.it/retrieve/c966b2af-40d9-4f00-ae12-674c9b95831b/md-25-1816.pdf)), Tables 3 and 4 |
| CFB, bought bearings | 30 | 0.114 ± 0.076° | 972 ± 108 | Same | Same |
| C3D, printed bearings | 30 | 0.195 ± 0.084° | 654 ± 65 | Same | Same |
| Berkeley Humanoid Lite, cycloidal | 15 | 1.3° (22.9 mrad) at most, six new units | 319 | Twist read from 4 to 10 N·m | [2504.17249](https://arxiv.org/html/2504.17249), IV-B and IV-E |

- **Type:** measured. The ratio of the Berkeley gear comes from Table II of 2611.24142.
- **Confidence:** high for each row as a test of that prototype, low for comparing rows, because the methods differ.
- **Two things to learn.** Two compound 14:1 gears with the same motor type, from papers that share authors, differ eightfold in play and fourfold in stiffness. So design, printing and method matter more than gear type. And a printed gear can start with less play than a kit steel gear.
- **Affects:** `OPEN-HARDWARE.md` lines 97 to 99, `EVIDENCE-MECHANICS.md` lines 106 and 107.

### 9. Catalogue steel gears state far better numbers

| Neugart PLE, two stages | Play | Stiffness, maker | Converted, N·m/rad | Mass |
|---|---:|---:|---:|---:|
| PLE060 | under 12 arcmin (3.5 mrad) | 2.3–2.8 N·m/arcmin | 7,900–9,600 | 1.0–1.1 kg |
| PLE080 | under 9 arcmin (2.6 mrad) | 7.9–10.4 N·m/arcmin | 27,200–35,800 | 2.6–2.7 kg |

- **Source:** Neugart PLE catalogue, page 20, table "Gearbox characteristics"; our copy is `docs/datasheets/revc/ple.pdf`. The table gives a service life of 20,000 h, subject to a footnote that we did not check.
- **Type:** maker's specification. The play is a limit for a new gear, and we saw no figure for a worn one.
- **Confidence:** high that the maker states it.
- **By hand:** 7.9 × 3,438 = 27,200. Under 17.3 N·m the PLE080 twists at most 17.3 / 27,200 = 0.6 mrad.
- **Affects:** `topics/LEGRATIO.md` line 201, which gives the play but not the stiffness.

### 10. The kit's shaft makes the joint softer than our model's middle value

- **Value:** our model calls the kit's 76 mm hex shaft steel, at about 3,100 N·m/rad. [kit.md](kit.md), finding 8, reports that the maker calls it aluminium, and gets 900 to 1,240 for the full length.
- **Our check by weight:** a half-inch hexagon has an area of 0.866 × 12.7² = 140 mm². At 76.2 mm that is 10.6 cm³. Steel at 7.85 g/cm³ would weigh 84 g, aluminium at 2.8 g/cm³ 30 g. The maker lists 27 g. So it is aluminium.
- **By hand:** springs in a row add as 1/K, so the joint is always softer than its softest part. With the full shaft free, it stays below about 1,240 whatever the gear. Our model's middle is 1,614 and its upper limit 2,421. Neither can be reached with this shaft at full length.
- **Source:** [REV kit page](https://www.revrobotics.com/rev-25-2109/), shaft length and mass; `independent/commercial/joint/outside/data.py` line 14.
- **Type:** maker's mass and length, then estimate.
- **Confidence:** high for the material, medium for the stiffness.
- **Lesson:** a short steel shaft comes before a better gear. A Neugart joint needs its own range.

### 11. Running-in raises play and lowers friction

- **Value:** in one compound planetary arm actuator, play seen from the input grew from roughly 0.4 to 1.6 arcmin, read from the axis of a figure. Starting friction fell at the same time.
- **Source:** RAIPAL, [arXiv 2611.04334](https://arxiv.org/pdf/2611.04334), "Backlash-Friction Tradeoff" and Fig. 5. Hours are not in the text we read.
- **Type:** measured, on a gear preloaded on purpose.
- **Confidence:** medium for the direction, low for the size.
- **Lesson:** a friction or play calibration made on day one goes stale. Repeat both together.
- **Affects:** `CALIBRATION.md`, `topics/BENCHDAY.md`.

### 12. A cycloidal gear from the same market has less play, and it also wears

- **Value:** the seller's team raised its expected play from 0.3 to 0.6°, with a range of 0.3 to 1°. Users report 1.0 to 1.2°. One of these was measured with a dial indicator 12 inches out, input locked. One robot reached 1.0° on its first day, and wear then seemed to level off.
- **Source:** the thread of finding 1, page 8 post 159, and [page 9](https://www.chiefdelphi.com/t/the-thrifty-bot-2025-2026-product-releases-updates/505971?page=9), posts 172 to 176.
- **Type:** vendor claim, corrected by the vendor, plus user reports.
- **Confidence:** medium. Several people agree, and the correction goes against the seller's interest.
- **Affects:** `topics/LEGRATIO.md`, table "Gears you can get". This gear is missing there. We could not open its product page, so its ratio, strength and price are unverified here.

### 13. Short printed-gear tests end in very different ways

- **Hobby test:** a 16:1 planetary went from about 30 to about 60 arcmin in about 10 hours. A belt drive went from about 25 to 35. A cycloidal failed after about 2 hours. [How To Mechatronics](https://howtomechatronics.com/how-it-works/what-is-the-best-3d-printed-drive-for-your-next-robotic-project/); user report, one unit each, load not stated. Low confidence.
- **Laboratory test:** at up to 19.6 N·m, one printed sun gear broke in about 2 hours. With a machined plastic sun, the printed ring broke after about 46 hours. [Tokyo Institute of Technology](https://t2r2.star.titech.ac.jp/rrws/file/CTT100885960/ATD100000413/), durability section; measured, high confidence for those parts. Play was not tracked.
- **Laboratory test:** the two 14:1 gears of finding 8 ran 12 hours at about 8 N·m with "negligible wear". At peaks near 28 N·m the first sun gears stripped after 45 and 37 minutes. Section VI-E; measured, one unit each.
- **Lesson:** load decides more than hours. Quote a life only with its torque.

### 14. A trade article says 3 arcmin may grow to 10 to 15

- **Source:** [Machine Design, 7 June 2001](https://www.machinedesign.com/archive/article/21816599/flexible-gears-minimize-gearhead-backlash-for-life), about ordinary planetary gearheads.
- **Type:** trade article, no test cited. It presents a competing gear, but does not credit the figure to that maker.
- **Confidence:** low. The direction fits finding 6.
- **Affects:** `topics/LEGRATIO.md` line 210. Do not assume that a catalogue gear keeps its catalogue play.

## Contradictions with our pages

| File and line | It says | The source says |
|---|---|---|
| `independent/commercial/joint/outside/data.py` 22, 38 | Play 10 mrad, drawn from 2 to 30 | About 35 mrad new, for a similar REV gear (finding 1) |
| `independent/commercial/joint/outside/data.py` 14, 22, 38 | Kit shaft is steel, about 3,100 N·m/rad; joint 1,614, half to one and a half | The maker's mass fits only aluminium, about 900 to 1,240 for the shaft alone (finding 10) |
| `topics/FIRSTJOINT.md` 108 | Published spread of play 2 to 45 mrad | Holds for new joints. Worn kit gears are reported at 260 to 350 mrad (findings 2, 3) |
| `topics/GEARING.md` 106 | The springy figure is "the only stiffness measured on a real robot gearbox" | The studies use 1,614. `bench/joints.json` line 7 says it is borrowed from a cable stage, and `EVIDENCE-MECHANICS.md` line 107 calls it calculated. Finding 8 lists eight measured gearboxes |
| `topics/LEGRATIO.md` 199 | REV play "unknown" | Unknown from the maker. Two user reports exist |
| `topics/LEGRATIO.md` 205 | Berkeley play "unknown" | At most 22.9 mrad new. `OPEN-HARDWARE.md` line 97 already has it |
| `topics/LEGRATIO.md` 210 | Use the Neugart "if the cheap gear wears or rattles" | Gives no limit, so nobody knows when to act |
| `topics/HOLDARM.md` 83 | The arm sinks 1 to 2 cm onto the second gear | True up to about 30 mrad of play. About 2.5 cm by hand with a new 2.0° gear at our softest stiffness |
| `EVIDENCE-MECHANICS.md` 106 | 0.33° of play is "plausible" | Yes for a robot actuator (0.15° measured). About six times too small for this kit gear |

One paper disagrees with another: 2611.24142 lists the Berkeley play as 1.312 ± 0.241°, as if that were a mean. The original gives the same number as the **maximum**.

## Evidence against our advice, and for it

**Against the $100 gear:** the two worst reports of play in this file are both about it, in arms, which is one of our uses. It is sold for competition robots that run minutes at a time, not for hours of holding.

**For it:**

- Both reports involve overload or a load about four times our steady one.
- Another user [reports not noticing much play](https://www.chiefdelphi.com/t/planetary-gearboxes-for-falcon-500s/417117) (post 13), without a number.
- Much of the play may sit in the hex, which we can fix.
- The joint angle is measured after the gears, so steady load on one side hides most of the play from the controller.

**Repairs that users suggest:** shim tape on the hex, a gap-filling bonding compound, pushing the mechanism to one side with a spring, or a chain stage after the gearbox ([thread 497884](https://www.chiefdelphi.com/t/day-of-comp-please-help/497884), [thread 430022](https://www.chiefdelphi.com/t/reducing-backlash-in-hex-gear-bore/430022)). Nobody there gives play before and after. By hand, a 2:1 stage after the gear halves the gear's play at the arm but adds its own.

## What remains unknown

- **The stiffness of any REV, WCP or VersaPlanetary gear.** We searched for each family with "backlash", "degrees", "measured" and "slop", and read the REV pages above. We found none. Searching stopped early because the shared search allowance ran out.
- **The play of our own stack,** 5:1 at the motor and 3:1 at the output. Most gear play is reported in the last stage, and ours has a different last stage. The hex half should be the same.
- **Play against hours for any small steel planetary gear at a stated torque.** We found only findings 2, 6 and 14, and none gives a full test.
- **Whether a brake stop wears the gear.** We found no test.
- **The measured stiffness of the AK80-9 or similar metal actuators.** We found none.
- **Mini Cheetah actuator play.** A secondary page gives about 0.005 rad from a 2018 thesis. The thesis would not open, so it is unverified.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**Card 1. How much play and twist does the real gear have?**
- **Why:** it decides the model range, the disagreement limit and the choice of gear.
- **Method:** no motor power. Lock the input shaft. Hang known weights on an arm, on one side and then the other, up to ±17 N·m. Read the angle at the gear's own output **and** at the arm, so that the hex shows separately. Repeat at six output positions. Fit two lines: their gap at zero torque is the play, their slope the stiffness. Keep everybody out of the arm's reach, with an end stop under the weight.
- **Expected by hand:** 35 mrad of play, half of it in the hex. With the kit shaft at full length, twist at 17.3 N·m of at least 17.3 / 1,240 = 14 mrad.
- **Would change our minds:** under 15 mrad saves the present model. Over 60 mrad rules the kit out for arms.
- **Load:** hardware. **Priority:** 1.

**Card 2. Does play grow at our load?**
- **Why:** the 15° reports were at much higher torque.
- **Method:** repeat Card 1 after 1, 3, 10 and 30 hours of slow swinging at 17.3 N·m, unattended behind a guard. Then after 100 brake stops. Mark the hex and its screw with paint to see slip.
- **Expected by hand:** no sound basis for a number. The printed gear's 0.25 mrad/h would give 7.5 mrad in 30 hours, and we expect steel to do better.
- **Would change our minds:** more than 10 mrad in 30 hours, or any jump after a brake stop.
- **Load:** hardware. **Priority:** 2.

**Card 3. Does the finished virtual joint survive honest play?**
- **Why:** all its machines had 30 mrad or less.
- **Method:** rerun the healthy list and the fault list with play of 35, 50, 80 and 260 mrad on new machines. Match the sensors once at mid-play and once with the teeth on one side.
- **Expected by hand:** false stops start by 76 mrad (mid-play) or 38 mrad (one side). Peak gear torque rises with play.
- **Would change our minds:** no false stops at 80 mrad on one side, or faults missed after the limit is widened.
- **Load:** heavy. **Priority:** 1, because it needs no parts.

**Card 4. Can the stop board trend play by itself?**
- **Why:** both angles are already read, so a wear alarm may cost only software.
- **Method:** in simulation, log motor angle / 15 minus joint angle each time the load changes side. Subtract twist from the known load. Plant play that grows from 35 to 80 mrad.
- **Expected by hand:** a change of 10 mrad stands out if both sensors are good to about 1 mrad. An arm whose load never changes side shows nothing.
- **Would change our minds:** an error above 10 mrad with realistic friction and sensor faults.
- **Load:** light. **Priority:** 3.

**Card 5. How much play does a fixed hex remove?**
- **Method:** Card 1 on the same gear with the hex bare, shimmed, and then bonded or clamped.
- **Expected by hand:** from about 2.0° to about 1.0°, if half is in the hex.
- **Would change our minds:** less than 0.3° gained. Then the money belongs in a better gear.
- **Load:** hardware. **Priority:** 2, straight after Card 1.

## Sources opened

| Source | What we read |
|---|---|
| Chief Delphi 505971, pages 8, 9, 10 | Posts on play and wear, through a summarising tool. Page 10 had nothing on play. The video was not seen |
| Chief Delphi 496363, 497884, 499284, 475673, 417117, 430022, 401155 | Whole first pages, through the same tool. 499284, 475673 and 401155 give no play figures |
| REV: kit page, load ratings, system page, assembly tips, UltraPlanetary page | Looked for play, stiffness, wear, shock |
| arXiv 2202.12395 | PDF text: sections 3.5, 4.5 and the conclusion |
| arXiv 2611.24142 | PDF text: sections VI-A to F, Table II |
| arXiv 2510.07197 v2 | HTML: section V-B, tables, through the tool |
| arXiv 2504.17249 | HTML: sections IV-B to IV-E. The play after 60 h is only in a figure that we did not read |
| arXiv 2404.05039 | HTML: section II-D |
| arXiv 2604.21541 | HTML: Table I, supplementary sections 5.4.2 and 5.4.3 |
| arXiv 2611.04334 | PDF text: play and friction section, Fig. 5 axis labels |
| arXiv 2410.16591 | PDF text: section V-B. It gives 7.0 ± 1.3 arcmin for a steel cycloidal and agrees with our page |
| J. Mechanical Design 148(11), 1.4071656 | Authors' copy: test methods, Tables 3 and 4 |
| Tokyo Institute of Technology paper on a printed planetary actuator | PDF text: stiffness and durability. Stiffness is only in a figure |
| Neugart PLE catalogue, our copy | Page 20 |
| How To Mechatronics; Machine Design 2001 | Whole articles, through the tool |
| CubeMars AK80-64 page | States 0.18° of play, no stiffness and no life |
| arXiv 2506.16356; Politecnico di Torino, Actuators 9(35) | Searched for play and stiffness. Neither gives a measured value |

**Could not open:** the MIT thesis of 2018 (server refused), the University of Twente thesis on anti-backlash cycloidal gears (file too large), the MATEC 2025 paper on a low-cost humanoid actuator (refused), the Thrifty cycloidal product page (too many requests). A search summary says the MATEC paper saw no significant growth in play. We could not check it, so we do not count it.
