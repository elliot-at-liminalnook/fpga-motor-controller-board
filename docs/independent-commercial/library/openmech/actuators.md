# Complete open actuators: nothing open is ready for our joint, but one published module is worth a bench test

> **Superseded in part; [REPORT](REPORT.md) counts.** The Open-Source Leg does have a hardware licence, CERN-OHL-P v2.0, so change 6 no longer applies to it. For its motor unit, a bought Dephy part, we found no open files. The low-battery speeds given for the RMM8463 are withdrawn: by hand it reaches about 13.7 rad/s unloaded at 27 V. The 50 N·m of the first Open-Source Leg belongs to 10 A, not the tested 8 A. The reset pin does not contradict `RECOMMENDATION.md` 34.

**No complete actuator we found has a clear licence, editable gear drawings, enough strength for our 17.3 N·m load and a brake.** Each candidate misses at least one.

- **Closest on numbers: ROMOMO RMM8463-2E.** Its maker measured 20 N·m for 60 minutes at 60 rpm, with the motor at 71 °C. It has one angle sensor on each side of the gear. The maker publishes the outer shape and a circuit diagram, but no gear drawings, no part values and no control program. We found no price.
- **Closest on evidence at high load: the Open-Source Leg.** Its second version was measured at 98 N·m peaks. We found no hardware licence, its motor unit is a bought closed part, and it is too slow for our 12 rad/s.
- **Clearly licensed and cheap: the printed designs.** They are weak, or were worn in at a small load.
- **Brake: we found none in any of the ten designs below.**

So our advice to build one joint from a moteus drive, a separate motor and a bought gear still stands. The strongest evidence against it is the RMM8463: about 0.83 kg for motor, gear, drive and two sensors, against about 1.42 kg for our motor and gears alone.

Written 2026-12-23, by reading and hand sums only. Nothing was built, bought or measured by us. Printed gears and home-made brakes have their own pages: [printed](printed.md), [brake](brake.md).

## Words

- **Open:** a licence lets you change, make and sell it, and the files are enough to do so.
- **Rated torque:** what the maker says it can give without a time limit, at one stated speed and room temperature.
- **Reflected inertia:** how heavy the motor's spinning part feels at the joint. It grows with the square of the gear ratio.
- **Arcmin:** a sixtieth of a degree, 0.29 mrad.
- **Reset line:** the wire that holds a processor stopped.
- **Second sensor:** an angle sensor after the gear. It sees the joint itself, not only the motor.

## The comparison

"None found" means not in the files and pages we opened.

| Design | Licence on the hardware | Editable gear files | Torque, and how it is known | Second sensor | Brake |
|---|---|---|---|---|---|
| ROMOMO RMM8463-2E, 20:1 | CERN-OHL-W-2.0 | **No.** Outer STEP only listed | 20 N·m for 60 min, 68.7 for 3 s. Maker's test | Yes, 19 bit | None found |
| ROMOMO RMM10062-2E, 22:1 | CERN-OHL-W-2.0 | **No** | 44 N·m for 60 min, 164.5 peak. Maker's test | Yes, 19 bit | None found |
| Open-Source Leg v1, 49:1 knee | **None found** | STEP offered | 50 N·m continuous, **calculated** | Yes, 14 bit | None found |
| Open-Source Leg v2, 41.5:1 | **None found** | STEP, DWG and Onshape offered. Motor unit closed | 98.4 N·m peaks, measured | Yes | None found |
| AgiBot X1, R86-2 | **None. Two requests open** | Robot CAD published, actuator inside not seen | 20 N·m rated, vendor claim | Not stated | None found |
| Michigan printed, 7.5:1 and 15:1 | **None in the repository** | Print files only | 4.4 and 8.8 N·m continuous, from a measured heat model | No | None found |
| Berkeley Humanoid Lite 6512 | CC BY-SA 4.0 (our record) | On Onshape | Loaded to 20 N·m. Worn in at about 2.5 N·m | No | None found |
| ODRI / Solo, 9:1 belts | BSD-3-Clause | Yes | 2.5 N·m at 12 A, maker's page | No | None found |
| Hackaday printed cycloidal (2018) | "Open source" tag, no licence named | STEP | About 10 N·m, builder's report | **Yes, 14 bit** | None found |
| Sensorised elastic actuator (2024) | MIT | STL listed | 3.0 N·m rated | Yes, 12 bit | None found |

## What it would change in our design

1. **Add the RMM8463-2E as a comparison actuator, once a price is known.** Test it beside our own joint. Do not replace the plan with it. Its control program is closed as far as we found, and the watcher board would still be needed.
2. **Correct two statements about ROMOMO.** Its circuit diagram and its play figure are published (findings 1 and 2).
3. **Stop calling a belt second stage unsuitable in general.** The project's hand sum covers a 25 mm wide belt. A 45 mm belt has been measured at 98 N·m peaks (finding 4).
4. **Write the test load beside every wear figure.** "60 h" and "57 h" were run far below our load (findings 5 and 6).
5. **Do not wait for an open design with a brake.** We found none. The brake and its mount remain our own work.
6. **Ask three teams for a hardware licence:** Open-Source Leg, Michigan, AgiBot. The owner must send these.

## Findings

### 1. ROMOMO publishes its drive's circuit, but not enough to build it

- **Claim:** the file named "Hardware-Drawings" is a five-sheet circuit diagram plus two part-placement views, not a mechanical drawing.
- **Value:** board RBE-DRV-MAIN75H-KY, version 1.3.1, for the RMM10062. The RMM8463 file shows a different board, RBE-DRV-MAIN60H-KY. **No part values and no chip names** are printed. We found no board layout file and no parts list. The repository says it holds no code.
- **Source:** [RMM10062 drawings](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/RMM10062-2E-Hardware-Drawings.pdf), all 7 pages; [RMM8463 drawings](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/RMM8463-2E-Hardware-Drawings.pdf), text only; [repository](https://github.com/Roboparty/ROMOMO); [licence map](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/LICENSES.md).
- **Evidence type:** design file reading.
- **Confidence:** high for what the file contains. Medium that nothing more exists: the folder pages may hide files, and we could not read two of its manuals.
- **Affects:** [open/robots.md](../open/robots.md), [OPEN-HARDWARE.md](../../OPEN-HARDWARE.md).

**A possible way to stop it from outside.** Debug connector J4 has the processor's reset on pin 4 (sheet 3). The line GATE_EN has a pull-up resistor, R46, to 3.3 V and goes to the enable pin of the buffer that passes the six transistor signals (sheet 4). The pin is drawn with a bar, which normally means "low = on". So a held reset *should* switch the buffer off. **This is our reading, not a test.** The buffer and gate driver are unnamed, and we saw no resistors that hold the lines between them low. The connector sits inside the module. Confidence: low to medium.

**No brake output.** We found no brake signal, connector or transistor on the five sheets. Confidence: high for this board.

### 2. The smaller ROMOMO module fits our load with little to spare

| | RMM8463-2E | RMM10062-2E | Our example leg needs |
|---|---:|---:|---:|
| Torque for 60 min | 20 N·m at 60 rpm | 44 N·m at 80 rpm | 17.28 N·m, standing still |
| Short peak | 68.7 N·m, 3 s stall | 164.5 N·m | 34.56 N·m |
| Motor after 60 min, 24 °C room | 70.9 °C | 107.4 °C | – |
| Efficiency at that point | 74 to 77% | 81 to 83% | – |
| Play, maker's limit | 15 arcmin (4.4 mrad) | 15 arcmin | – |
| Rotor inertia | 25 kg·mm² | 60.6 kg·mm² | – |
| No-load speed at 48 V | 155 rpm | 141 rpm | 12 rad/s = 115 rpm |
| Weighed mass | 827 g | 1,197 g | – |

- **Source:** spec sheets for the [RMM8463](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/RMM8463-2E-Spec-V1.0.pdf) and [RMM10062](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/RMM10062-2E-Spec-V1.0.pdf); test reports for the [RMM8463](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/test/en/RMM8463-2E-Test-Report-V1.0.en.pdf) (pp. 1, 2, 4, 5) and [RMM10062](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/test/en/RMM10062-2E-Test-Report-V1.0.en.pdf) (pp. 1, 2, 4, 5). Our needs: [LEGRATIO.md](../../topics/LEGRATIO.md), synthetic.
- **Evidence type:** maker's own bench for torque, heat, efficiency and mass. Maker's specification for play, inertia and speed.
- **Confidence:** medium. One maker, and the sheets disagree with each other (below).
- **Affects:** [LEGRATIO.md](../../topics/LEGRATIO.md), [RECOMMENDATION.md](../../RECOMMENDATION.md).

**Room on torque, by hand:** 20 / 17.28 = 1.16, so 16% over. The test turned at 60 rpm. A joint that stands still can heat one winding up to twice as much as the average, so the hold is **not shown**.

**Reflected inertia, by hand:**

- RMM8463: 25 × 10⁻⁶ × 20² = 0.010 kg·m².
- RMM10062: 60.6 × 10⁻⁶ × 22² = 0.029 kg·m².
- Ours: (533 + 26 + 10) × 10⁻⁶ × 15² = 0.128 kg·m². The motor's 533 is our estimate; the brake rotor's 26 is the maker's figure.

So ours is about 13 and 4.4 times heavier to throw around. In a landing that counts against us. It also means our brake has more to stop.

**Speed is the weak point on our battery.** No-load speed falls with voltage. At 37.8 V the RMM8463 gives 155 × 37.8 / 48 = 122 rpm, or 12.8 rad/s, before any load. At 27 V (nine cells at 3.0 V, our assumption) it is 87 rpm, or 9.1 rad/s. So it misses 12 rad/s on a low battery. Our robot's knee turned below 4 rad/s in simulation, which it would meet.

**Where the maker's own papers disagree:**

- RMM8463 mass: "<800 g" on the sheet, 827.2 g on the scale.
- RMM8463 torque per amp: 1.6 N·m/A on the sheet, 5.2 in the test. The definitions are not given.
- RMM10062 torque per amp: 4.4 on the sheet, 3.89 in the test.
- The RMM10062 heat test ran without temperature protection. The RMM8463 report has no such note.

### 3. Fitting a brake to a closed module means braking the output

- **Claim:** neither ROMOMO spec sheet shows a motor shaft end you can reach. The drive board and cover close the back. The central hole is 7.5 mm (RMM10062) or 4.5 mm (RMM8463).
- **Value, by hand:** our 4 N·m brake works because it sits before the gear: 4 × 15 = 60 N·m at the joint, before gear losses. On the output it gives 4 N·m, and the load alone is 17.28. It would be 4.3 times too weak.
- **Source:** the two spec sheets above, drawing views. Brake torque: [PARTS.md](../../../../independent/commercial/joint/outside/PARTS.md), mayr sheet B.8981.EN.
- **Evidence type:** drawing reading and estimate.
- **Confidence:** high for the arithmetic, medium for the shaft. We did not open the STEP file.
- **Affects:** [STOPBOARD.md](../../topics/STOPBOARD.md), [brake.md](brake.md).

**This is the main technical reason to keep motor, brake and gear as separate parts.**

### 4. The Open-Source Leg shows belts at our landing torque

- **Claim:** a one-stage belt drive carried repeated 98 N·m peaks on a test machine.
- **Value:** 98.4 ± 0.8 N·m average peak per step, simulated walking on a dynamometer. The belt is a Gates GT3, 45 mm wide, 3 mm pitch, 4.61:1, after a 9:1 planetary motor unit. A participant also walked on the leg at 1 m/s.
- **Cost of the belt:** ignoring how it stretches gives torque errors of up to 20% at high load. With the authors' model the error was 6.0 N·m RMS, 6.1% of peak.
- **Source:** [Best and others, OSL v2 paper](https://par.nsf.gov/servlets/purl/10562258), sections II, III-A and the simulated walking results.
- **Evidence type:** measured by the authors.
- **Confidence:** high for the load. Low for life: we found no hours or belt failures in it.
- **Affects:** [LEGRATIO.md](../../topics/LEGRATIO.md), line 212.

**It is not a drop-in.** Its web page gives 6.13 rad/s top speed, and the parts for a knee and ankle cost about $23,000, of which $12,630 is motors and batteries ([hardware](https://opensourceleg.org/hardware), [downloads](https://opensourceleg.org/hardware/downloads/)).

**The first version is nearer to our kind of build:** a bare T-Motor U8-16, three belt stages, 49:1.

- *Measured:* 8 A for 70 minutes took the windings to 92 °C, or 83 °C with its metal plate as a heat sink.
- *Calculated by the authors:* 50 N·m continuous. The 73% efficiency behind it is **assumed**, 90% per stage, and not measured.
- *By hand, for our load:* 17.28 / (0.14 × 49 × 0.73) = 3.5 A. That is well under the 8 A tested, if the 73% holds.
- *Speed, rough:* 36 V / 0.14 = 257 rad/s, and 257 / 49 = 5.2 rad/s. Too slow for 12 rad/s, enough for 4.
- *Source:* [Azocar and others, 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510), read through a page tool. Confidence: medium.

### 5. Berkeley's 60 hours were run at about 2.5 N·m

- **Claim:** the wear test load is about a seventh of ours.
- **Value:** 0.5 kg on a 0.5 m arm, −45° to +90°, 0.5 Hz, 60 hours. By hand 0.5 × 9.81 × 0.5 = 2.5 N·m at most from weight. Speeding the weight up adds up to about 1.5 N·m, not at the same moment. 17.28 / 2.5 = 6.9.
- **Play after the test: no number given.** The paper says only that it rose slightly. The 23 mrad is the worst of six *new* units.
- **Source:** [paper, durability section](https://arxiv.org/html/2504.17249v1).
- **Evidence type:** measured by the makers, our arithmetic.
- **Confidence:** high.
- **Affects:** [OPEN-HARDWARE.md](../../OPEN-HARDWARE.md), line 97.

**Its one angle sensor reads the motor.** The project's [change log](https://berkeley-humanoid-lite.gitbook.io/docs/releases) of 2025-08-23 describes mounting the magnet on the motor shaft. So it cannot see gear play or a broken gear.

**No broken gear reported.** We read the titles of 25 of its 38 GitHub issues. None names gears, play or heat. That is weak evidence.

### 6. The Michigan printed gear lost 13 mrad per unit in 57 hours

- **Claim:** play grew steadily and did not level off.
- **Value:** the difference between two back-to-back units went from 56 to 82 mrad. That is 13 mrad each, at 250 ± 30 µrad per hour each. No unit failed.
- **By hand:** another 100 hours would add 25 mrad, if the rate stays the same.
- **Conditions:** recorded Mini Cheetah walking, 420,000 strides, 7.5:1 version only. That version's continuous torque is 4.4 N·m.
- **Source:** [Urs and others, 2022](https://arxiv.org/pdf/2202.12395), Table 2 and the lifecycle results.
- **Evidence type:** measured.
- **Confidence:** high for the test. Low for other loads.
- **Affects:** [OPEN-HARDWARE.md](../../OPEN-HARDWARE.md), lines 102 and 103.

**The paper and the repository disagree on openness.** The paper calls the designs "completely free and open source". The [repository](https://github.com/EMBiRLab/3DP-Actuator) shows only a file folder and a README, with no licence. Table 2 also warns that the tested torques were lower than its listed peaks.

### 7. "Open" often stops at the actuator's shell

- **AgiBot X1:** [the repository](https://github.com/AgibotTech/agibot_x1_hardware) holds robot CAD, parts lists and an assembly guide. No file name mentions the R86 or R52 actuators, circuit boards or firmware. There is no licence file. [Two issues](https://github.com/AgibotTech/agibot_x1_hardware/issues?q=is%3Aissue) ask for one, and we saw no reply to the [newer one](https://github.com/AgibotTech/agibot_x1_hardware/issues/10), of 2026-12-21.
- **ROMOMO:** a licence, an outer shape and a circuit without part values (finding 1).
- **Open-Source Leg:** the motor unit is a bought Dephy part in v2. The LGPL-2.1 in its [software repository](https://github.com/neurobionics/opensourceleg) is stated for the software only.
- **Arcadian humanoid** (November 2026): open files, [bought Damiao actuators](https://arxiv.org/html/2611.29868).
- **Evidence type:** file listing. We did not unpack the archives.
- **Confidence:** medium.
- **Affects:** [OPEN-HARDWARE.md](../../OPEN-HARDWARE.md), "What to publish".

### 8. Published failures are few, and belts lead them

- **Stanford Doggo:** a builder reported [belts skipping teeth](https://github.com/Nate711/StanfordDoggoProject/issues/51) while trotting, only at high speed. Another team blamed tension and alignment. The issue closed without a confirmed fix.
- **ODRI / Solo:** its [known-issues page](https://raw.githubusercontent.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/master/mechanics/general/known_issues.md) has a heading and no entries.
- **Open-Source Leg v1:** the authors chose belt widths to prevent tooth jump, with their own limits per millimetre of width. They report no failure.
- **OpenTorque:** [five open issues](https://github.com/G-Levine/OpenTorque-Actuator/issues), no answer on whether the project continues.
- **Evidence type:** user reports and authors' notes.
- **Confidence:** low as a failure rate. Nobody gives running hours with a fault count.
- **Affects:** [LEGRATIO.md](../../topics/LEGRATIO.md). A belt stage needs a tension check.

### 9. Two small open designs already carry a second sensor

- **Hackaday cycloidal, 2018:** two AS5147 14-bit sensors, one on the motor and one on the joint. About $150 in parts, 25:1, tested to about 10 N·m ([page](https://hackaday.io/project/157812-3d-printed-robot-actuator)).
- **Sensorised elastic actuator, 2024:** a 12-bit AS5600 on the joint, a Hall sensor on the motor and two load cells. About $100, 500 g, 3.0 N·m ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11339055/)).
- **Limit:** in all these designs both sensors feed the same controller. That does not replace our independent watcher.
- **Evidence type:** builder's report, and a paper read through a page tool.
- **Confidence:** medium.
- **Affects:** [STOPBOARD.md](../../topics/STOPBOARD.md). It shows the sensor fits, nothing more.

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| [open/robots.md](../open/robots.md), 224 | "We found no circuit diagram" for ROMOMO | A five-sheet diagram is in the "Hardware-Drawings" PDF. Values, layout and parts list are missing (finding 1) |
| open/robots.md, 224 | No play figure on the pages read | At most 15 arcmin, on both spec sheets |
| [OPEN-HARDWARE.md](../../OPEN-HARDWARE.md), 109 | Only C-QDD publishes 17.28 N·m | RMM8463: 20 N·m for 60 minutes, turning. RMM10062: 44 N·m |
| OPEN-HARDWARE.md, 97 | Berkeley: 60 h | Correct, but at about 2.5 N·m. Play after it is not given |
| OPEN-HARDWARE.md, 102 | Michigan: 57 h | Correct. Add: play grew 13 mrad per unit |
| [LEGRATIO.md](../../topics/LEGRATIO.md), 208 | No open design found is strong enough | Still true for *licensed* designs with gear files. The Open-Source Leg is strong enough, too slow for 12 rad/s, and has no licence we could find |
| LEGRATIO.md, 212 | A belt second stage does not suit this landing | True for the 25 mm belt calculated. A 45 mm belt was measured at 98.4 N·m peaks |
| [RECOMMENDATION.md](../../RECOMMENDATION.md), 34 | We know of no way to stop one closed actuator from outside | ROMOMO's diagram shows a reset pin on a connector. Untested, and inside the module |

## What remains unknown

- **The price of any ROMOMO module.** The launch text promises open pricing and gives none. The order page did not answer us.
- **Whether the RMM8463 holds 17.3 N·m standing still for an hour.** Its test turned.
- **Its highest safe supply voltage, and what it does with returned energy.** The spec sheet gives 48 V only.
- **What it does when messages stop.** We could not read the message manual (a Word file).
- **Whether its STEP file contains the gears.** We did not open it.
- **Who has tested one independently.** Three searches found nobody. It was launched on 2026-12-18.
- **The hardware licence of the Open-Source Leg.** Its Google Drive and Onshape files may state one.
- **Any open actuator with a brake.** We ran five searches for holding, spring, electromagnetic and power-off brakes with open files. They returned only closed products and designs without a brake.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Does the RMM8463 hold our load standing still?**

- *Why:* it decides whether a published module is a real alternative to our joint.
- *Method:* fixed bench, output clamped to a force sensor, no hanging weight and nobody within reach. Command 17.3 N·m for 60 minutes at several output angles. Log its own motor temperature and an outside one.
- *Expected by hand:* the rated test lost 170.2 − 125.9 = 44.3 W and rose 47 K. If all of that were copper loss, our load gives 44.3 × (17.28 / 20)² = 33 W and about 35 K. One winding may rise twice that, 70 K. From 24 °C: 59 °C on average, up to 94 °C locally.
- *Would change our minds:* it trips, or passes 120 °C. Then drop it.
- *Load:* hardware. *Priority:* medium, after our first own joint and only with a price.

**B. Does holding reset turn the ROMOMO transistors off?**

- *Why:* without it, only a supply cut stops the module from outside.
- *Method:* bare module, no load, low-current supply. Hold J4 pin 4 low while it turns slowly. Record the three phase wires.
- *Expected:* switching ends within about 0.1 ms and the motor coasts. This is a guess from the diagram.
- *Would change our minds:* any transistor stays on.
- *Load:* hardware. *Priority:* low, only if card A passes.

**C. Can a wide belt carry our landing?**

- *Why:* a belt puts the motor beside the joint, which may leave room for a brake on the motor shaft.
- *Method:* repeat the LEGRATIO hand sum with 45 mm width and both 3 and 5 mm pitch, from the Gates data sheet. Then compare size and mass with the gear kit.
- *Expected by hand:* the old sum gave 2.2 times the working tension in a 95 N·m landing at 25.4 mm. With 45 mm: 2.2 × 25.4 / 45 = 1.24 times. Still over, but close.
- *Would change our minds:* under 1.0 with a pulley that fits the leg.
- *Load:* light. *Priority:* medium.

**D. What is inside the published CAD?**

- *Why:* "open" depends on whether the gears are in the files.
- *Method:* open the RMM8463 STEP and the AgiBot X1 part archive in a CAD viewer. List gears, bearings and any free motor shaft end.
- *Expected:* a solid shell for ROMOMO, a shell or a named bought part for AgiBot.
- *Would change our minds:* real tooth shapes in a licensed file.
- *Load:* light. *Priority:* high, it costs nothing.

## Sources opened

| Source | What we read | How |
|---|---|---|
| ROMOMO repository, licence map, module and docs folders | File lists, table, terms | Page tool |
| RMM10062 and RMM8463 spec sheets | Whole sheet each | Directly |
| RMM10062 drawings | All 7 pages | Directly, as picture and text |
| RMM8463 drawings | Text search only: board name, sheet names, reset and enable nets | Directly |
| RMM10062 and RMM8463 test reports | All text. The curves were not read | Directly |
| ROMOMO CAN FD quick start | All 6 pages, text | Directly. No stop or timeout described |
| [Launch text](https://technode.global/prnasia/built-for-robotics-romodynamics-launches-romomo-high-performance-and-cost-effective-edu-planetary-actuators/) and a [second copy](https://vir.com.vn/romodynamics-launches-eight-romomo-planetary-actuator-modules-167522.html) | Date, scope, no prices | Page tool. One source, counted once |
| Open-Source Leg v2 paper | Design, drivetrain model, torque results | Directly, in parts |
| Open-Source Leg v1 paper | Actuator, heat, belts, assumptions | Page tool. The last 13% was not read |
| Open-Source Leg hardware and downloads pages, software repository | Ratios, prices, file list, licence | Page tool |
| Michigan paper and repository | Table 2, wear results; file list | Paper directly, repository by page tool |
| Berkeley Humanoid Lite paper, change log, issue list, issue 51 | Durability, sensor mounting, titles | Page tool |
| ODRI actuator page and known-issues file | Ratio, torque, sensor, licence | Page tool |
| ODRI / Solo paper, [arXiv 1910.00093](https://arxiv.org/pdf/1910.00093) | Text search: sensor on the motor shaft, about €4,000 of material for the robot | Directly |
| AgiBot X1 repository, file tree, issues, [product page](https://agibot.com/products/X1) | File names, ratings | Page tool |
| Hackaday cycloidal project; [SpryDrive](https://hackaday.io/project/168521-sprydrive) | Sensors, torque, cost. SpryDrive: 33 N·m in a video, 0.13° play, builder's claims | Page tool |
| Sensorised elastic actuator paper | Table of parts, tests, licence | Page tool |
| Arcadian humanoid paper | Actuator section | Page tool |
| Doggo issue 51; OpenTorque repository and issue titles | User reports | Page tool |
| [PAR6 arm](https://github.com/Source-Robotics/PAR6-Collaborative-Robot-Arm), [OpenLeg](https://github.com/JoeyByrnes/OpenLeg), [obot](https://github.com/unhuman-io/obot/wiki), [anti-backlash cycloidal](https://github.com/geez0x1/2025-cycloidal-drive-antibacklash) | Front pages. PAR6 uses stepper motors. Obot plans a torque sensor and an output sensor. No torque test found on any | Page tool |

**Page tool** means a program summarised the page for us, so exact wording and omissions are less certain.

**Could not open or read:** the ROMOMO order page (no answer), its hardware introduction and message manual (Word files), actuatorlist.com (no answer), the Doggo paper's web version (404), the OpenCycloid guide (title only). We did not open the Open-Source Leg's Google Drive and Onshape files, or any CAD archive.
