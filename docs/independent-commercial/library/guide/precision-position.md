# Position precision: how close can the hand get, and what does each step cost?

Written 2026-12-23 by reading and hand sums only. Nothing was run or measured by us. Our joint's figures are simulation inputs or estimates.

## The answer

**Aim for 1 mm repeatability, and expect 1 to 3 mm absolute accuracy after calibration (our estimate).** That suits an open arm with a good steel gear and a sensor on each joint output.

**The present kit gear does not reach that by itself.** By hand, play and twist can move the hand about 24 mm at one joint. A joint sensor can hide most of this while gravity holds the gear teeth on one side.

**0.1 mm is realistic only as repeatability, and only with better parts.** It needs gears almost without play, better joint sensors, stiff links and a warm robot. Commercial arms at this level are commonly quoted at tens of thousands of dollars. We found no measured absolute accuracy of 0.1 mm over the whole workspace of a serial arm (joints in a chain).

**0.01 mm is not a target for this robot.** One joint at 0.8 m may then be wrong by only 2.6 arcseconds. Warming that arm by half a degree uses up the whole allowance.

**The cheap way past the arm's own accuracy is to sense at the target.** A camera or touch at the workpiece corrects play, twist and bad geometry together. Arms stated accurate to only 5 to 8 mm put a battery in its slot in 96% of tries this way (finding 12).

| Goal at the hand | Repeatability | Absolute, whole workspace | Verdict here |
|---|---|---|---|
| 1 mm | Realistic | Hard: needs calibration and a load model | **Design target for repeatability** |
| 0.1 mm | Costly gears and sensors | Not found in a published serial arm | Only locally, with sensing at the target |
| 0.01 mm | One small commercial arm claims 0.005 mm | Not found | No |

## Words

- **Repeatability**: how closely the hand returns to the same place. The standard test (ISO 9283) approaches from the *same direction*, so it largely hides play.
- **Absolute accuracy**: how close the hand comes to a commanded coordinate it was never taught.
- **Play** (backlash): free movement before the gear teeth touch.
- **Twist**: the gear and shaft winding up under load, like a spring.
- **mrad**: a thousandth of a radian, 0.057°. **Arcminute**: 1/60 of a degree. **Arcsecond**: 1/60 of that.
- **RSS**: square root of the sum of squares. It estimates a typical total when errors are independent. The plain sum is the worst case.

**A teaching robot needs repeatability. A robot sent to computed coordinates needs accuracy.** Published gaps between the two run from about 10 times (HELENE) to about 250 times (Meca500: 0.005 mm stated, 1.27 mm measured) before calibration (findings 1, 2).

## The one formula

**Hand error = distance from joint to hand × joint angle error.**

| Joint error | At 0.4 m | At 0.8 m |
|---|---:|---:|
| 1° | 7.0 mm | 14.0 mm |
| 0.1° | 0.70 mm | 1.40 mm |
| 1 mrad | 0.40 mm | 0.80 mm |
| 1 arcmin (0.291 mrad) | 0.116 mm | 0.233 mm |

Turned round, for one joint 0.4 m from the hand: 1 mm allows 2.5 mrad (8.6 arcmin). 0.1 mm allows 0.86 arcmin. 0.01 mm allows 5.2 arcsec.

## Budget for one joint, hand 0.4 m out

Load 17.3 N·m, which is 43 N if it all hangs at the hand. Three builds:

- **A:** the present kit gear with its aluminium shaft. The drive trusts the motor sensor.
- **B:** the same gear. A calibrated MA600 on the joint output closes the position loop.
- **C:** steel PLE080 gear, AksIM-2 ring sensor on the output, a stiffer 60 mm tube, and a load correction.

| Source of error | A, mm | B, mm | C, mm | Sum by hand |
|---|---:|---:|---:|---|
| Gear play | ±7.0 | 0 if gravity holds one side | 0 likewise | 35 mrad × 0.4 m = 14 mm in all. PLE080: under 9 arcmin = 1.05 mm in all |
| Twist under load | 10 | seen by the sensor | seen by the sensor | 17.3 ÷ 640 to 760 N·m/rad = 27 to 23 mrad = 10.8 to 9.1 mm. PLE080: 17.3 ÷ 7.9 = 2.2 arcmin = 0.25 mm |
| Joint sensor | 0.56 | 0.70 | 0.14 | A: 1.2° ÷ 15 = 0.08°. B: 0.1°. C: 0.02° |
| Sensor drift, 10 K | in the row above | 0.31 | not stated | 0.0045°/K × 10 K = 0.045° |
| Zero and mounting left-over | 0.20 | 0.20 | 0.04 | Assumed 0.5 mrad; C 0.1 mrad |
| Arm bending | 0.31 | 0.31 | 0.02 | Below. C assumes 80% is corrected |
| Heat growth, 10 K | 0.09 | 0.09 | 0.05 | 0.4 m × 23.2 × 10⁻⁶ × 10 K. C: 5 K |
| Control error at rest | 0.40 | 0.40 | 0.04 | Assumed 1 mrad; C 0.1 mrad |
| **RSS** | **12** | **0.95** | **0.16** | |
| **Plain sum** | **19** | **2.0** | **0.29** | |

**How to read it.** The totals are for *absolute* error of one joint at rest. The assumed rows are ours, not measured. Build C is a paper best case and leaves out bearing clearance.

**The order of work follows from the table.** First fix play and twist, then the sensor, then the links. Heat and control matter only below about 0.5 mm.

**Repeatability is much better than these totals.** With the same load, direction and temperature, twist, sensor error and bending repeat. For build A that leaves mostly control and heat: about 0.4 to 1 mm. This is an estimate.

**It fails when the load reverses.** Build A then crosses 14 mm of play and twists the other way: 14 + 2 × 10 = 34 mm. In build B the sensor sees this, but the motor cannot hold the arm inside the play.

### Smaller sums behind the table

- **Bending.** End deflection = force × length³ ÷ (3 × E × I). Aluminium, E = 68.9 GPa. A 40 mm tube with 2 mm wall has I = 43,200 mm⁴. So 43.25 N × 400³ ÷ (3 × 68,900 × 43,200) = **0.31 mm**.
- **A wider tube is the cheapest stiffness.** At 60 mm and the same wall, I = 153,400 mm⁴ and the bend is 0.087 mm.
- **Printed plastic is about 25 times softer.** With E = 2.77 GPa for PLA (30% infill, from the Forte paper), the 40 mm tube bends 7.7 mm.
- **Ring mounted off-centre.** For one reading head, peak error is about offset ÷ ring radius. 0.05 mm on a 25 mm radius is 2 mrad = 0.8 mm at the hand. It repeats once per turn, so a table can remove it.
- **One side warmer than the other.** A 40 mm tube with 2 K across it bends by 23.2 × 10⁻⁶ × 2 × 400² ÷ (2 × 40) = 0.09 mm. That equals 10 K of even warming.
- **Bearing tilt.** 0.02 mm of clearance over a 50 mm bearing spacing is 0.4 mrad = 0.16 mm. The angle sensor may not see it.
- **While moving, control lag dominates.** Our [simulated joint](../../topics/VIRTUALJOINT.md) is 2.6 to 12.7 mm behind its plan on a 1 rad move in 0.4 s.

## Budget for a whole arm of seven joints

**Assumption, ours:** the arm is stretched. Three shoulder joints are 0.8 m from the hand, the elbow 0.4 m, three wrist joints 0.15 m. All errors are counted in the same direction, so this is pessimistic.

For 1 mrad at every joint:

- RSS: √(3 × 0.8² + 0.4² + 3 × 0.15²) = √2.15 = **1.47 mm**
- Plain sum: 2.4 + 0.4 + 0.45 = **3.25 mm**

| Error at every joint | mrad | RSS, mm | Plain sum, mm |
|---|---:|---:|---:|
| Kit gear play, half of 2.0° | 17.5 | 26 | 57 |
| PLE080 play, half of 9 arcmin | 1.31 | 1.9 | 4.3 |
| MA600 as delivered, 0.6° limit | 10.5 | 15 | 34 |
| MA600 calibrated, 0.1° limit | 1.75 | 2.6 | 5.7 |
| AksIM-2 self-calibrated, 0.02° | 0.35 | 0.51 | 1.1 |

**So a calibrated MA600 on every joint gives about 3 mm before any other error.** Its typical value is 0.06°, which gives about 1.5 mm.

**What each goal allows per joint, if the angle were the only error (RSS):**

| Goal | Per joint | In plain terms |
|---|---:|---|
| 1 mm | 0.68 mrad = 2.3 arcmin = 0.039° | Better than a calibrated MA600's limit |
| 0.1 mm | 14 arcsec = 0.004° | The best printed figure for the largest AksIM-2 rings |
| 0.01 mm | 1.4 arcsec | One count of a 19-bit sensor is 2.5 arcsec, already too coarse |

**Bending and heat grow with length.** Even warming by 10 K lengthens 0.8 m of aluminium by 0.19 mm. For 0.01 mm the link must stay within 0.5 K.

## What each level takes

### 1 mm

- **Parts:** an absolute sensor on every joint output, play under about 5 arcmin or always loaded one way, metal links.
- **Procedure:** find the joint zeros by measuring the hand at many poses. Correct for gravity load.
- **Machines that reached it (repeatability):**
  - HELENE, printed, output sensors: 0.87 mm, under €1,000 in parts. Its absolute error was 8.4 mm.
  - Forte, printed, belts and cables: 0.47 mm average deviation, $212 in parts. Dial indicator, not the ISO test.
- **Machines that did not:** ARMADA, 10:1 geared motors like many leg drives: 2.63 mm, $3,040 per arm. Blue, belts: within 3.7 mm, $3,328 in parts.
- **Absolute:** four Franka arms went from 3.3–10.6 mm to 0.24–0.35 mm on test poses, but this checks agreement at fixed sockets, not true coordinates.

### 0.1 mm

- **Parts:** gears with play near zero, ring sensors calibrated in place, stiff metal links, preloaded bearings.
- **Procedure:** warm up, calibrate about 30 parameters with a tracker or probe, correct for load and temperature.
- **Machines that reached it (repeatability):** UR5e, ±0.03 mm by its maker, resellers quote about $30,000 to $45,000. ABB IRB 1600: 0.02 to 0.04 mm measured from one direction, 0.04 to 0.16 mm in random order.
- **Absolute stays worse:** the same IRB 1600 reached 0.33 mm mean and 0.92 mm maximum after a 34-parameter calibration.
- **Exception:** an ABB IRB 4600 reached 0.06 mm mean along *one* straight line in a steady thermal state.

### 0.01 mm

- **Parts:** very small reach, or a different kind of machine with linear scales and no gear chain.
- **Repeatability only:** Meca500, 0.005 mm stated at 330 mm reach and 0.5 kg payload. Price: unverified, no public figure found.
- **Its uncalibrated accuracy is about 250 times worse.** On a linear guide, a Meca500 cell measured 1.27 mm mean, then 0.27 mm after a low-cost calibration.
- **A parallel machine** (several legs share the load) with paired motors returned to 0.003 mm on average, from one direction.
- **The best passive arms do not reach it either.** FARO's measuring arm, with no motors, states 0.024 mm at 2.0 m. Price: unverified.

## Findings

"Read by tool" means a summarising tool read the page for us. "Read directly" means we read the text ourselves.

**1. A printed arm with output sensors repeats ten times better than it hits coordinates.**
- Value: 0.87 mm repeatability, 8.4 mm accuracy error. 0.5 kg load, 432 mm reach, ISO 9283. Worst pose 12.1 mm, fully stretched.
- Source: HELENE, [Hardware 2025, 3(3), 7](https://mdpi.com/2813-6640/3/3/7), section 5, Tables 4 and 5; cost in section 6. Read by tool.
- Type: measured. Confidence: high for this arm. It is the closest published match to our build B.
- The authors blame joint calibration and joint flexing. They also see full backlash error where a joint is unloaded.
- Affects: `topics/VIRTUALJOINT.md`, `OPEN-HARDWARE.md`.

**2. Good industrial arms are out by millimetres until calibrated.**

| Robot | Before, mean / max | After, mean / max | Source |
|---|---:|---:|---|
| ABB IRB 1600 | 0.979 / 2.326 mm | 0.329 / 0.916 mm | [Thesis](https://espace.etsmtl.ca/909/2/NUBIOLA_Albert-web.pdf), abstract. About 1,000 poses. Read directly |
| KUKA KR6 R700 | under 4 mm (authors' statement) | 0.326 / 0.624 mm | [Sensors 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7589031), Table 9. Tool under $5,000. Read by tool |
| Meca500 on a guide | 1.272 mm mean | 0.271 mm mean | [Article, 2025](https://espace2.etsmtl.ca/31044/1/Bonev-I-2025-31044.pdf), abstract. Read directly |

- ABB's own sheet says a real robot can differ from its model by typically 8 to 15 mm, and about 0.5 mm with its accuracy option ([PR10072EN](https://library.e.abb.com/public/931fcb281dbe7fecc1257b1300579a6a/AbsAccPR10072EN_R5.pdf), p. 2, read directly).
- Type: measured; ABB is maker's specification. Confidence: high. The three studies share authors or methods, so they are not fully independent. A separate UR10 study reports 0.348 / 0.467 mm after calibration ([Sensors 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7664413), Table 18, read by tool).
- Affects: any plan to send the hand to computed coordinates.

**3. Finding only the joint offsets gives much of the gain.**
- Value: an 11-parameter model, joint offsets only, was second best to the 34-parameter one.
- Source: the same thesis, conclusions. Type: measured. Confidence: medium, one robot, already well built.
- Affects: `topics/BENCHDAY.md`.

**4. Backlash can cost more than all geometry errors together.**
- Value: mean two-direction error fell from 1.53 to 0.07 mm with backlash compensation. Geometry calibration took one-direction error from 1.39 to 0.06 mm. Thermal scatter fell from 0.15 to 0.05 mm.
- Conditions: ABB IRB 4600, laser tracker, one 6.5-hour straight path.
- Source: [Robotica 2022](https://doi.org/10.1017/S0263574721002022), abstract only, read by tool.
- Type: measured. Confidence: medium, one path, full text not read.
- Affects: `topics/OUTPUTLOOP.md`.

**5. The usual repeatability figure is measured from one direction.**
- Value: approaching from several directions can be twice as bad or worse. IRB 1600: 0.022 to 0.035 mm in fixed order, 0.043 to 0.162 mm in random order without settling time.
- Source: the same thesis, p. 1 and Annex I, Tables A I-2 and A I-3. Read directly.
- Type: measured, plus the author's statement. Confidence: high.
- Affects: how we write any precision claim.

**6. Low-ratio geared arms repeat worse than cobots.**
- Value: ARMADA 2.63 mm (ISO 9283, five points, 30 repeats). Its table lists Franka at 0.1 mm. The arm bends 1.6 to 2.9 mm under 10 N.
- Source: [arXiv 2502.16908](https://arxiv.org/html/2502.16908), Table II, section III-C. Blue: [arXiv 1904.03815](https://arxiv.org/html/1904.03815), section V-A. Forte: [arXiv 2507.15693](https://arxiv.org/html/2507.15693v1), section V-A and Table IV. Read by tool.
- Type: measured; the bending may be calculated. Confidence: high for each arm, low for comparing them, because methods differ.
- Affects: `RECOMMENDATION.md`, if hand precision becomes a goal.

**7. A 3D-printed tool can calibrate an arm, unless the gears have play.**
- Value: mean error 3.3–10.6 mm before, 0.24–0.35 mm after, on four Franka arms' test poses. A Kinova arm with planetary gears stuck at about 2 mm. The authors blame backlash.
- Source: [arXiv 2503.12584](https://arxiv.org/html/2503.12584), Table I, section V. Read by tool.
- Type: measured, but as agreement at each socket, not against an outside reference. Confidence: medium.
- Affects: `topics/BENCHDAY.md`. The method needs an arm that can be moved by hand and has a spare joint.

**8. A cold robot drifts by about 0.2 mm in the first hours.**
- Value: 0.17 to 0.21 mm between cold and warm, steady after about 150 minutes. Temperature correction left 0.02 to 0.03 mm. ABB IRB 1200, 0.9 m reach.
- A UR5 drifted 0.07 mm on average over 8 hours.
- Source: [Applied Sciences 2021, 11, 10813](https://mdpi.com/2076-3417/11/22/10813), sections 3 to 5. [Applied Sciences 2024, 14, 9845](https://www.mdpi.com/2076-3417/14/21/9845/html). Read by tool.
- Type: measured. Confidence: high. Our joints have a motor and brake coil close by, so ours may be worse.
- Affects: `topics/VIRTUALJOINT.md`, which has no heat growth.

**9. Even a commercial arm gives way under our load.**
- Value: UR5, up to 0.0199 mm per newton. At 43 N that is 0.86 mm.
- Source: the same 2024 article. Type: measured; the product is our sum. Confidence: medium, one used robot with a suspected gearbox fault.
- Affects: load correction in any build.

**10. Sensors on the joint outputs improve large robots to about 0.1 to 0.5 mm.**
- Value: average path deviation 0.12 and 0.15 mm RMS, maximum about 0.45 mm. Two milling robots at 5,000 mm/min.
- Source: [SAE 2024-01-1937](https://eprints.whiterose.ac.uk/id/eprint/209994/2/24ATC-0003.pdf), p. 6. Read directly.
- Type: measured. Confidence: high. No before-and-after figure is given.
- Affects: `topics/OUTPUTLOOP.md`.

**11. The output sensor is the limit once play is removed.**
- MA600: 0.6° maximum, 0.1° maximum (0.06° typical) after its 32-point correction at 25 °C. Drift up to 0.0045°/K. Data sheet Rev. 1.0, accuracy table.
- AksIM-2: ±0.15° to ±0.09° worst as fitted. After self-calibration the table (p. 21) gives ±0.014° to ±0.004° by ring size. The text on p. 25 says ±0.02° remains. **These disagree, so we use 0.02°.**
- moteus accepts an AksIM-2 on the output, up to 19 bits, and can use it as the position source (`vendor/moteus/docs/guides/dual-encoders.md`).
- Source: `docs/datasheets/library/angle_ma600_r1.pdf`, `angle_aksim2.pdf`. Read directly.
- Type: maker's specification. Confidence: high for the sheets, medium for our mounting.
- Affects: `WHERE-CUSTOM.md`. No custom drive is needed for better position sensing.

**12. Seeing the target can replace much of the arm's accuracy.**
- Value: arms stated accurate to 5–8 mm, about $5,600 each, slotted a battery in 96% of tries with camera feedback. Threading a velcro tie worked in only 20%.
- Source: ALOHA, [arXiv 2304.13705](https://ar5iv.labs.arxiv.org/html/2304.13705), sections III and V-C. Read by tool.
- Type: measured success; the accuracy is the authors' figure. Confidence: medium. Success is not a position measurement.
- Affects: the priority of cameras against better gears.

**13. Two motors pushing against each other can remove play.**
- Value: a joint with about 2° of play held within 0.05°. On another test rig, movement fell from 607 to 32 µm.
- With one motor the first joint swung by about 2° around its target.
- Source: [Actuators 2024, 13, 291](https://mdpi.com/2076-0825/13/8/291), read by tool. [ICRA 2010](https://www-docs.b-tu.de/fg-regelungssysteme/public/Publications/Precise%20Robot%20Motions.pdf), pp. 5613–5620, read directly.
- Type: measured. Confidence: high that it works. It doubles motors and drives, so it is not advised here.
- Affects: `topics/HOLDARM.md`, `topics/OUTPUTLOOP.md`.

**14. Other machine figures used above.**
- UR5e: ±0.03 mm, 850 mm reach, [maker's sheet](https://a.storyblok.com/f/169662/x/b160692353/ur5e_techsheet_en.pdf), read directly. Price: [competitor's price guide](https://standardbots.com/articles/universal-robot-price), low confidence.
- Meca500: [listing](https://robodk.com/robot/Mecademic/Meca500-R3), repeating the maker. The maker's manual did not load.
- FARO Quantum Max S, 6 axes: 0.024 mm at 2.0 m by ISO 10360-12, [brochure](https://foxvalleymetrology.com/wp-content/uploads/2025/01/quantummax-brochure.pdf), read directly.
- Parallel machine: 0.003 mm mean and 0.007 mm maximum, from one direction, ICRA 2010 paper above, near the limit of its laser tracker.
- PLE080: under 9 arcmin and 7.9 to 10.4 N·m/arcmin for two stages, `docs/datasheets/revc/ple.pdf`. Kit gear: [gears report](../gears/REPORT.md) and [shaft page](../followup/steel-shaft-or-other-gear.md). Its 2.0° is one user's report.
- Aluminium 6061: 23.2 × 10⁻⁶ per °C and 68.9 GPa, [AZoM](https://azom.com/article.aspx?ArticleID=6636).

## Rules worth adding to the guide

**P1. Multiply before you buy: 1 mrad is 1 mm at 1 m, and 1 arcmin is 0.3 mm at 1 m.**
- Why: angle errors grow with distance. Fails: for errors along the arm, such as heat growth.
- Strength: strong, geometry. Check: ten minutes on paper for every joint.

**P2. Never quote repeatability as accuracy. Expect accuracy to be 10 or more times worse before calibration.**
- Why: repeatability hides every error that repeats. Fails: after a good calibration the gap shrinks.
- Strength: strong, findings 1 and 2. Check: ask which of the two a data sheet states.

**P3. Measure repeatability from both sides.**
- Why: a one-sided approach hides play. Fails: it matters little if gravity always loads the joint one way.
- Strength: strong, findings 4 and 5. Check: a dial indicator, ten approaches from each side.

**P4. Fix errors in this order: play, twist, joint zero, sensor, links, heat.**
- Why: for our joint they run from about 14 mm down to 0.1 mm. Fails: printed links can move up to second place.
- Strength: medium, our budget; findings 1 and 4 agree in direction. Check: fill in the one-joint table with your own numbers.

**P5. Put the position sensor on the joint output, but do not expect it to cure play.**
- Why: it sees play and twist, yet the motor still has no grip inside the play. Fails: the loop may hunt back and forth when the joint is unloaded.
- Strength: strong, findings 10 and 13. Check: in simulation first, hold the arm near balance and look for slow swinging.

**P6. Approach the final position from the side that gravity loads.**
- Why: the teeth then rest on the same flank each time. Fails: near balance, or when the hand pushes on something.
- Strength: medium, follows from finding 5; no direct test read. Check: compare one-sided and mixed approaches.

**P7. Calibrate joint zeros first, using at least 30 poses spread over the workspace.**
- Why: offsets alone gave the second-best model in one study. Fails: with play above the error you want to remove.
- Strength: medium, finding 3. The number 30 is the minimum per socket in finding 7. Check: keep 10 poses out of the fit and test on them.

**P8. Warm the robot up before calibrating or measuring below 0.5 mm. Log the temperature.**
- Why: a 0.9 m arm moved 0.2 mm and needed about 150 minutes. Fails: a robot that keeps stopping never settles.
- Strength: strong, finding 8. Check: touch the same dial indicator every ten minutes for an hour.

**P9. Make links wide before making them thick.**
- Why: at the same wall, stiffness grows with about the cube of the diameter. From 40 to 60 mm the bend fell 3.6 times. Fails: when the joint or bearing is the soft part.
- Strength: strong, beam formula. Check: hang a known weight on a supported, unpowered link and read a dial indicator.

**P10. Below 1 mm, sense at the target before buying a better arm.**
- Why: it removes every error between base and hand at once. Fails: when the target is hidden or the camera itself is not calibrated.
- Strength: medium, finding 12. Check: compare the cost of one camera with better gears for seven joints.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**E1. What is the real one-joint error?**
- Why: play and stiffness of the kit gear rest on one user report and borrowed figures.
- Method: joint on the bench, unpowered, brake closed. Known weights at 0.4 m on each side, dial indicator at the arm.
- Expected: about 14 mm of play, plus 9 to 11 mm of twist each way at 17.3 N·m.
- Would change our minds: under 3 mm in all. The kit gear would then suit a 1 mm arm with an output sensor.
- Load: hardware. Priority: high.

**E2. Does an output sensor give 1 mm repeatability with this much play?**
- Why: it decides between a better sensor and a better gear.
- Method: add sensor error, friction and heat to the simulated joint. Compare motor sensor and output sensor, with gravity one way and near balance.
- Expected: under 1 mm when loaded one way. Swinging within the play, up to ±7 mm, near balance.
- Would change our minds: no swinging near balance.
- Load: light. Priority: high.

**E3. How much does calibration recover on a whole arm?**
- Why: published gains come from arms with little play.
- Method: seven joints with random zeros, lengths, play and sensor error. Fit joint zeros only, then all geometry. Test on unused poses.
- Expected: about 3 mm left with calibrated MA600 sensors, about 1 mm with AksIM-2.
- Would change our minds: zeros alone leaving under 1 mm with the MA600.
- Load: light. Priority: medium.

## What we did not find

- **A powered serial arm with 0.01 mm absolute accuracy.** Two searches gave only repeatability figures at that level.
- **A trustworthy split of error into shares** (geometry, stiffness, play). The percentages we saw were second-hand and conflicting, so none is used.
- **Current public prices** for the Meca500, Franka and FARO arms.
- **Any published position test of a moteus-driven arm.** We did not search for this one separately.
- **Not read:** the 2006 KUKA warm-up paper (page missing) and Harmonic Drive's accuracy tables (blocked for now).
- **Left out of the budget:** vibration, cable forces, floor and base movement, tool mounting, and hand orientation.

The earlier [Revision C precision page](../../../rev-c/PRECISION.md) concerns current and torque. It gives no hand position figure, so nothing here replaces it.
