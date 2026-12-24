# Open printed gears suit the elbow, not the leg

> **Superseded in part; [REPORT](REPORT.md) counts.** Play in the Twente gears about doubled in the 10-hour test, and the authors blame uneven printed disc edges. We found finished CAD of the pinwheel type only, not of the stiffer non-pinwheel type praised below. Test the gear beside the Berkeley one; do not rank it first. The rule against any motor brake behind a printed gear (change 4) fell: it holds for our 4 N·m brake. The 35 mrad limit in card A is our choice.

**Keep steel gears in the leg.** The one published cyclic test near leg torque destroyed two printed gears in 37 and 45 minutes, at peaks of about 28 N·m. Our leg needs 34.56 N·m at its peak.

**For the arm, a better open gear exists than the one we recommend.** It is the 11:1 "non-pinwheel" cycloidal gear from the University of Twente. It is 4.6 times stiffer than the Berkeley gear. Two gears of that study ran 10 hours at over 15 N·m. Its CAD is under the MIT licence. Our ranking does not list it.

**Nobody has published a life for an open gear at our leg load.** This holds for printed, machined and belt gears, in the searches listed below.

Written 2026-12-23 by reading only. We built and measured nothing. Project loads and brake torques are simulation or estimates.

## Terms

- **Play:** how far the output turns before the gear touches. 1° is 17.5 mrad, and 1 arcmin is 0.29 mrad.
- **Stiffness:** torque needed to twist the gear by one radian, after the play is used up.
- **Planetary gear:** small wheels running between a centre wheel (the **sun**) and an outer ring. A **compound** one has two linked sets.
- **Cycloidal gear:** a wobbling disc that rolls inside a ring. **Non-pinwheel** means the ring is one shaped part instead of many rollers.
- **PLA:** the common printing plastic. **PA6-CF** and **PA12-CF** are nylons with short carbon fibres.
- **Creep:** slow bending under a steady load.
- **Glass transition:** the temperature at which a plastic starts to soften.

## The measured gears side by side

"Longest test" gives the load, because hours without a load mean little.

| Gear | Ratio | Highest torque shown | Play | Stiffness, N·m/rad | Longest test | Reuse licence |
|---|---:|---|---:|---:|---|---|
| **Twente non-pinwheel**, PA6-CF | 11 | 40 A, stated as 36.4 N·m | 0.20–0.25° typical, 0.30° most | 1,468 | **10 h, over 15 N·m, survived** | MIT |
| Twente pinwheel, PA6-CF | 11 | Same | 0.20–0.25°, 0.35° most | 1,271 | Same | MIT |
| Berkeley Humanoid Lite, PLA | 15 | 20 N·m | 1.3° most | 319 | 60 h, but about 2.5 N·m | Assets CC BY-SA |
| Compound planetary (CPG), PLA | 14 | 36.2 N·m for 6 s | 0.311° | 822 | 12 h at 8 N·m peak; **37 min at 28** | Files linked in the paper, not opened |
| The same with an idle sun (BiPathCPG), PLA | 14 | 36.5 N·m for 6 s | 0.213° | 1,394 | 12 h at 8 N·m peak; **45 min at 28** | Files linked in the paper, not opened |
| Michigan planetary, PLA and resin | 7.5 | 19.1 N·m for 2 s, predicted from heat | grew 13 mrad | not given | 57 h of small-robot walking | None |
| COMPAct planetary, PLA | 7.2 / 14 | 20 N·m | 0.59° / 2.6° | 243 / 202 | None | MIT |
| Pisa planetaries CO30, CFB, C3D, PLA | 30 | 25 N·m | 0.53 / 0.114 / 0.195° | 723 / 972 / 654 | None | CAD offered, licence not checked |
| C-QDD cycloidal, **alloy steel** | 10 | 89.9 N·m | 7.0 arcmin (0.12°) | not given | None | No files found |

The rows used different methods. Compare them only roughly. Sources are in the findings.

## What it would change in our design

1. **Leg: no change to steel, but a stronger reason.** Until now we rejected printed gears because nobody had tested them above 20 N·m. Now a test above that shows them failing within about 900 load cycles.
2. **Elbow or wrist: try the Twente gear before the Berkeley gear.** The light arm joint holds 3.2 N·m and peaks at 9.6. The Twente pair ran 10 h at over 15 N·m. The Berkeley gear ran its 60 h at about 2.5 N·m. The Twente housing is made for another motor, so ours needs a new mount.
3. **Shoulder at 21 N·m: still open.** That is above every gear endurance test that survived.
4. **Do not put a motor-side brake behind a printed gear.** Such a brake holds and stops the arm through the gear. Our 4 N·m brake gives up to 105 N·m at the joint at its upper tolerance (4 × 1.75 × 15). No printed gear here was measured much above 36 N·m; an older Twente design claims 40 or more.
5. **Keep plastic gears away from the hot motor.** Our winding limit is 110 °C. PLA and one printed nylon soften near 60 °C.
6. **Give the watcher the gear's real twist.** The Berkeley gear at 21 N·m would twist 21 ÷ 319 = 66 mrad and add up to 23 mrad of play. That is 89 mrad, over our 65 mrad limit, with nothing broken. The Twente gear gives 14 + 5 = 19 mrad.

## Findings

**1. Printed planetary gears stripped in under an hour at 28 N·m.**
- Value: sun gear stripped after 37 min (CPG) and 45 min (BiPathCPG). One gear of each type.
- Conditions: PLA, 14:1. A 1 kg load on a 0.75 m arm, swinging +45° to −90° at 0.34 Hz. Gravity gave about 11 N·m. Reversals raised the measured peak to about 28.
- By hand: 0.34 × 37 × 60 = 755 cycles, and 0.34 × 45 × 60 = 918 cycles. At one loading a second, that is about 13 to 15 minutes.
- Source: [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), VI-E. Type: measured. Confidence: high for these two gears, low as a general life.
- Affects: `topics/LEGRATIO.md`, `OPEN-HARDWARE.md`.

**2. A short stall test says nothing about life.**
- Value: the same two designs held 36.22 ± 0.86 and 36.49 ± 0.74 N·m for 6 s, over three trials. At about 8 N·m peak they ran 12 h with negligible wear.
- By hand: 0.3 Hz × 43,200 s = 12,960 cycles at 8 N·m, against fewer than 920 at 28.
- Source: same paper, VI-C and VI-E. Type: measured. Confidence: high.
- Affects: any page that quotes a "tested to" torque.

**3. The Twente nylon cycloidal gears are the best-supported reusable design we found.**
- Value: non-pinwheel 1,468 N·m/rad, play 0.20 to 0.25° typical, friction 0.53 N·m, 360 g, parts €65. Pinwheel 1,271 N·m/rad, 0.62 N·m, 377 g, €98.
- Conditions: PA6-CF on a consumer printer, 11:1, T-Motor 8012 motor. Torque was worked out from motor current, not from a load cell.
- Endurance: 10 h and 1,390 cycles each, with a 2.66 kg, 0.5 m pendulum, over 15 N·m. The motion curves overlapped from hour to hour. Play after the test is not given.
- What it proves by hand: no failure in 2 × 10 = 20 unit-hours still allows 3.0 ÷ 20 = 15% failures an hour (95% confidence). This is a good start, not a life.
- Not measured: efficiency under load. The authors list it as future work.
- Source: Roozing and Roozing, "Experimental comparison of pinwheel and non-pinwheel designs", ICRA 2024, sections III-B, IV-A to IV-E, tables II to IV ([copy we read](https://files.energiazero.org/cartelle/meccanica/riduttori/2023_cycloidal_drive_nonpinwheel.pdf)). Files: [2023 repository, MIT](https://github.com/geez0x1/2023-cycloidal-drive-nonpinwheel).
- Type: measured. Confidence: medium. One gear of each kind, tested by its designers.
- Affects: `OPEN-HARDWARE.md` ranking, `openstack/path/actuators.toml`.

**4. The Berkeley gear's 60 hours were at a light load.**
- Value: 0.5 kg on a 0.5 m arm, −45° to +90° at 0.5 Hz. By hand: 0.5 × 9.81 × 0.5 = 2.5 N·m, plus the arm's own weight and swing.
- Also: about 90% mechanical efficiency; 319 N·m/rad fitted from 4 to 10 N·m; play at most 22.9 mrad on six new units. Efficiency fell at first, then recovered. Play rose "slightly", and we did not read the figure's value.
- Source: [arXiv 2504.17249](https://arxiv.org/html/2504.17249), IV-A to IV-E. Type: measured. Confidence: medium, read through a page extractor.
- Affects: `OPEN-HARDWARE.md` line 97.

**5. The 57-hour Michigan test was also far below our leg load.**
- Value: two 7.5:1 actuators, about 420,000 strides, no failure. Play grew 13 mrad each, at 250 ± 30 µrad an hour. Efficiency dipped 3.5% in the first 8 to 10 h, then recovered.
- Conditions: replayed Mini Cheetah walking data. The actuator is rated 4.4 N·m continuous with fans. The peak torque of the replay is not in the parts we read.
- Heat: the fans cut thermal resistance about 3.5 times. Parts near the motor were a high-temperature resin, because PLA would soften.
- Source: [arXiv 2202.12395](https://arxiv.org/abs/2202.12395), 2.2, 2.3, 4.3, 4.5 and Table 2. Type: measured. Confidence: high.
- Affects: `library/gears/failure.md` finding 8.

**6. Heat shortens the life of printed nylon sharply.**
- Value: PA12-CF samples reached 0.2 mm of permanent deformation after 30,000 cycles at 70 °C and 5,000 at 90 °C. At 27 °C they had not reached it after 100,000.
- Same paper: a printed cycloidal disc failed after 48 min and 95,040 cycles, with the housing at 70 °C after 40 min. The damage was beside the bearing hole, not on the teeth. The disc had 30% infill, so a solid one may last longer.
- Caution: the load is given as 32 N·m "on the input shaft" at 2,000 rpm. By hand that is 32 × 209 = 6.7 kW, which is hard to believe. Do not use the 32 N·m.
- Source: [Applied Sciences 2026, 16, 2866](https://www.mdpi.com/2076-3417/16/6/2866), 2.3, 2.4, 3.2, 3.3. Type: measured. Confidence: medium for the trend, low for the torque. Read through an extractor.
- Affects: any printed gear on the M8325s.

**7. Printed nylon can work beside a motor if it is cooled and lightly loaded.**
- Value: a 30:1 printed cycloidal gear ran 10,000 steps (7 h 13 min) in a one-leg walking rig without breaking. The rig weighed 3.5 kg and carried 6 kg.
- Conditions: nylon with potassium titanate fibre, greased, with a fan. In a separate 25-minute run the motor winding reached about 57 °C and the ring gear about 45 °C. The authors give 60 °C as the plastic's glass transition.
- Missing: the joint torque.
- Source: Okubo and others, "Part 8", in Japanese, sections 3 to 5 ([PDF](https://t2r2.star.titech.ac.jp/rrws/file/CTT100915505/ATD100000413/)). Type: measured. Confidence: medium.
- Affects: finding 6, by showing the other side.

**8. Printed parts creep under a steady load, even at 25 °C.**
- Value: after 1,600 h, printed nylon beams had sagged 0.7 mm (continuous carbon fibre), 1.7 mm and 3.8 mm. Machined nylon stopped at about 0.2 mm after 500 h. Aluminium showed almost none.
- Conditions: 42.08 kg at 292 mm, which is 120 N·m of bending. The printed beams had only 37% infill. They were beams, not gears.
- Source: Tsukamoto and others, 2024, sections III, VI and VII ([PDF](https://t2r2.star.titech.ac.jp/rrws/file/CTT100910166/ATD100000413/)). Type: measured. Confidence: high for beams, low for gears.
- Why it matters: our leg job holds 17.28 N·m "for ever". No gear test here held a load still for hours.
- Affects: `topics/GEARING.md`, "The job".

**9. Printed gears can have little play. Plain cycloidal ones often do not.**
- Value: Pisa planetaries at 30:1 gave 0.53 ± 0.21, 0.114 ± 0.076 and 0.195 ± 0.084°. Their printed cycloidal gears gave 1.85° at 30:1 and 1.89 to 8.41° at 80:1.
- Back-drive torque at the output: 0.42 to 1.18 N·m at 30:1. Three of their five 80:1 gears needed over 35 N·m, so they lock in practice.
- Sources: [Mechanical Design 148, 113501](https://www.iris.santannapisa.it/retrieve/c966b2af-40d9-4f00-ae12-674c9b95831b/md-25-1816.pdf), tables 3 and 4; [Robotics 2024, 13, 168](https://mdpi.com/2218-6581/13/11/168), Table 7 ([copy we read](https://iris.santannapisa.it/retrieve/79e4ad29-fbf1-494e-be79-fc973472e59e/Design%20and%20Experimental%20Evaluation%20of%20Multiple%203D-Printed%20Reduction%20Gearboxes%20For%20Wearable%20Exoskeletons.pdf)). Neither tested life.
- Type: measured. Confidence: high for the prototypes.
- Affects: `library/gears/play.md` finding 8.

**10. Efficiency depends on the build more than on the gear type.**
- Value: about 90% (Berkeley), 90.6 ± 0.3% (CPG), 87.3 ± 0.3% (BiPathCPG), 60 to 80% and about 60% (COMPAct 7.2:1 and 14:1). COMPAct's formula had predicted 96 and 93.8%.
- Sources: findings 1 and 4; [arXiv 2510.07197](https://arxiv.org/html/2510.07197v2), hardware results. Type: measured. Confidence: medium. The two 14:1 papers share authors and still differ by 30 points.
- Affects: the 87 and 84% estimates in `topics/LEGRATIO.md` line 214. They are plausible but not safe for a printed gear.

**11. The steel C-QDD figure of 82.3% is not a gear efficiency.**
- Value: 82.3% is the peak from electrical input to mechanical output, so it includes motor and drive.
- Also: 37.5 N·m continuous and 89.9 peak, both against a locked output. The peak was limited by the drive's current. We found no test time or temperature for the 37.5, and no wear or life test.
- Source: [arXiv 2410.16591](https://arxiv.org/abs/2410.16591), III-A, III-C, V-A, V-B and Table I. Type: measured. Confidence: high on the wording.
- Affects: `OPEN-HARDWARE.md` line 104, `actuators.toml` (`efficiency = 0.823`), `topics/STEPPING.md` line 236.

**12. Open belt drives are proven only at small torque.**
- Value: the Open Dynamic Robot Initiative module gives 2.5 N·m at 12 A through 9:1. Its paper and README give no belt efficiency, stiffness or life.
- Stanford Doggo (3:1): 1.51 N·m continuous, 4.8 peak. It did hours of running and about 40 jumps, with belt tension adjusted.
- One hobby test: a 16:1 printed belt drive went from about 25 to 35 arcmin of play in roughly 10 h. A planetary went from about 30 to 60. A PLA cycloidal failed after about 2 h. Peak torques were 1.6 to 3.6 N·m.
- Sources: [module README](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/actuator_module_v1/README.md); [arXiv 1910.00093](https://arxiv.org/abs/1910.00093), III and discussion; [arXiv 1905.04254](https://arxiv.org/abs/1905.04254), Table I and discussion; [How To Mechatronics](https://howtomechatronics.com/how-it-works/what-is-the-best-3d-printed-drive-for-your-next-robotic-project/).
- Type: maker's specification, measured, user report. Confidence: medium; low for the hobby test, one unit each.
- Affects: `topics/LEGRATIO.md` line 212. We found nothing that rescues the belt for the leg.

**13. Rope drives have the best published endurance near our torque.**
- Value: a 6:1 synthetic-rope drive ran 247,614 cycles at 60 N·m peak, at about 95% efficiency. At 125 N·m peak a rope lasted 32,500 cycles.
- A steel-cable leg hopped for half a million cycles.
- Sources: [SAND2016-12664J](https://www.osti.gov/pages/servlets/purl/1340266), VI and VII; [arXiv 1806.10632](https://arxiv.org/abs/1806.10632), longevity test. Type: measured. Confidence: high.
- Cost: large pulleys, limited turning angle, careful rope ends and tension checks. We found no open files.
- Affects: nothing yet. It is an option for a second stage.

**14. Open machined gears are used, but their gears are not measured.**
- Value: a 25 kg quadruped uses bought KHK gears, re-machined, 6:1 inside a T-Motor U10, with a moteus r4.10. The paper gives no play, efficiency or gear life. Better cooling of the knee raised run time from 10 to 30 minutes.
- Source: [arXiv 2503.14255](https://arxiv.org/abs/2503.14255), II-A and "Design Principles Results". Type: authors' report. Confidence: high that the figures are missing from this paper.
- Affects: `OPEN-HARDWARE.md`. It is a useful pattern: open housing, bought steel gears.

## Evidence against our current advice

- **On paper, good printed gears beat our bought kit in play and stiffness.** They show 0.11 to 0.53° and 650 to 1,470 N·m/rad. For the kit we have one user's 2.0° and our own estimate of 640 to 700 with its aluminium shaft ([SECOND](../gears/SECOND.md)). The kit still wins on strength: its 5:1 stage failed at 240 N·m.
- **The comparison is not fair to the kit.** Its stiffness includes a long shaft, and nobody has measured it.
- **Printed gears support our friction guess.** The model uses about 0.61 N·m of fixed friction. Of ten printed gears from 11:1 to 30:1, nine measured 0.41 to 0.67 N·m and one 1.18 (findings 3 and 9, and 2611.24142, VI-D).

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| `OPEN-HARDWARE.md` 5 | Berkeley ranks first of the reusable designs | The Twente 11:1 gears are missing. They have MIT CAD, 4.6 times the stiffness and an endurance test at six times the torque |
| `OPEN-HARDWARE.md` 97 | "60 h" | True, but at about 2.5 N·m. The load should be stated |
| `OPEN-HARDWARE.md` 100 | "We did not get the numbers" for the anti-backlash gear | A later paper lists 13:1, 0.647°, 300 N·m/rad, 1,350 g for one variant (2611.24142, Table II). Second-hand |
| `OPEN-HARDWARE.md` 104 | C-QDD "82%" beside gear efficiencies | Electrical to mechanical, motor included |
| `OPEN-HARDWARE.md` 109 | Only C-QDD publishes 17.28 N·m | For continuous torque, still true of what we read. Two printed designs held 36 N·m for 6 s |
| `topics/LEGRATIO.md` 205 | Berkeley play "unknown" | At most 22.9 mrad. Already noted in `library/gears` |
| `topics/LEGRATIO.md` 208 | Open designs were tested to 20 N·m or less, or publish no files | Now tested to 36 N·m briefly. The conclusion stands, for a better reason: they strip at 28 |
| `library/gears/failure.md` 142 | Printed gears survive days of "leg-like load" | Leg-like for a small robot. At 28 N·m they lasted under an hour |
| `library/gears/play.md` 138 | 0.11 to 2.6°, 200 to 1,400 N·m/rad | Wider: up to 8.41° and 1,468 N·m/rad |

## What remains unknown

- **The life of any open gear at 17 N·m steady or 35 N·m peak.** We searched the web for endurance, wear, durability and failure of printed, nylon, machined and belt robot gears, and followed the references of the papers above. We may have missed theses and videos.
- **Creep of a loaded gear tooth.** Only beams were tested.
- **What a brake stop or a fall does to a printed gear.** No source tests either.
- **Spread between units.** Most papers built one or two. Berkeley measured play on six.
- **The Twente anti-backlash gear's real strength.** Table II of 2611.24142 lists 156 N·m as both "experimental" and "predicted" peak. That equals 12 × 13 exactly, so it may be arithmetic. The original refused us.
- **Whether the Twente files are complete.** We saw the repository list and licences, not the CAD.
- **Field failures of Berkeley robots.** The first page of their issue list names no broken or worn gear. That is weak evidence.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Does the Twente gear survive an elbow's work?**
- Why: it decides whether an open gear goes into the first arm.
- Method: print two in PA6-CF. Swing a guarded weight for 9.6 N·m peaks. Measure play and stiffness at 0, 10, 30 and 100 h.
- By hand: twist at 9.6 N·m is 9.6 ÷ 1,468 = 6.5 mrad. Play starts near 4.4 mrad (0.25°). At the Michigan growth rate it gains 25 mrad in 100 h.
- Would change our minds: a break before 30 h, or play above 35 mrad.
- Load: hardware. Priority: high, if the arm is built.

**B. Does a plastic gear creep while holding still?**
- Why: our joints hold loads for hours, and no source tests that.
- Method: lock the input. Hang 3.2 N·m, then 9.6, for 100 h each, at 25 and 45 °C. Log the output angle.
- By hand: elastic twist 2.2 and 6.5 mrad. No sound basis for the creep.
- Would change our minds: creep larger than the elastic twist, or teeth that mark.
- Load: hardware. Priority: high, with A.

**C. Which side should the brake sit on with a weak gear?**
- Why: the brake may be what breaks a printed gear.
- Method: run the virtual joint as a new named set, with the brake at the motor and then at the joint. Record peak gear torque.
- By hand, no spring or play: load inertia 0.18 kg·m², rotor 5.69e-4 × 15² = 0.128. A 54 N·m brake slows the falling arm at (54 − 17.28) ÷ 0.308 = 119 rad/s². The gear then carries 17.28 + 0.18 × 119 = 39 N·m with a motor-side brake, and 0.128 × 119 = 15 N·m with a joint-side one. Springiness can raise both.
- Would change our minds: less than 20% difference.
- Cost of the joint side: a brake of about 54 N·m instead of 4.
- Load: light. Priority: medium.

**D. Does the watcher raise false alarms with a soft gear?**
- Why: play and twist look like a broken gear.
- Method: put 319 N·m/rad with 23 mrad, then 1,468 with 5 mrad, into the watcher study at 9.6 and 21 N·m.
- By hand: 30 + 23 = 53 and 66 + 23 = 89 mrad for the soft gear; 7 + 5 = 12 and 14 + 5 = 19 for the stiff one. The limit is 65.
- Would change our minds: no alarm at 89 mrad.
- Load: light. Priority: medium.

**E. Are the Twente files enough to build from?**
- Method: read the 2023 and 2025 repositories: parts list, CAD formats, raw test data, licence files.
- By hand: not a calculation. We expect STEP and STL files, as the paper promises.
- Would change our minds: missing parts, or a licence that differs from the listing.
- Load: light, reading only. Priority: high, because it costs nothing.

## Sources opened

| Source | What we read |
|---|---|
| [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), BiPathCPG | PDF text: section VI, Table II, conclusion |
| Roozing and Roozing, ICRA 2024 ([copy](https://files.energiazero.org/cartelle/meccanica/riduttori/2023_cycloidal_drive_nonpinwheel.pdf)) | PDF text: all sections. The copy is on a third-party site |
| [Repository list of the Twente author](https://github.com/geez0x1?tab=repositories) and [2025 README](https://github.com/geez0x1/2025-cycloidal-drive-antibacklash) | Names, descriptions, licences. No CAD opened |
| [arXiv 2504.17249](https://arxiv.org/html/2504.17249), Berkeley | Sections III to VI, through an extractor. The PDF was too large |
| [Berkeley issue list](https://github.com/HybridRobotics/Berkeley-Humanoid-Lite/issues?q=is%3Aissue) | First page of titles, and issue 31 |
| [arXiv 2202.12395](https://arxiv.org/abs/2202.12395), Michigan | PDF text: design, thermal, efficiency and life sections, Table 2 |
| [arXiv 2510.07197](https://arxiv.org/html/2510.07197v2) and its [repository](https://github.com/singhaman1750/COMPAct) | Hardware results and README, through an extractor |
| [arXiv 2410.16591](https://arxiv.org/abs/2410.16591), C-QDD | PDF text: parts of III and V |
| [Mechanical Design 148, 113501](https://www.iris.santannapisa.it/retrieve/c966b2af-40d9-4f00-ae12-674c9b95831b/md-25-1816.pdf) | PDF text: methods and results |
| [Robotics 2024, 13, 168](https://mdpi.com/2218-6581/13/11/168), university copy | PDF text: Table 7, 5.3 to 5.5, limitations |
| [Applied Sciences 2026, 16, 2866](https://www.mdpi.com/2076-3417/16/6/2866) | Sections 2.3, 2.4, 3.2, 3.3, 4, through an extractor |
| [Okubo and others, Part 8](https://t2r2.star.titech.ac.jp/rrws/file/CTT100915505/ATD100000413/) | PDF text, Japanese: sections 3 to 5 |
| [Tsukamoto and others, 2024](https://t2r2.star.titech.ac.jp/rrws/file/CTT100910166/ATD100000413/) | PDF text: method, results, conclusion |
| [arXiv 1910.00093](https://arxiv.org/abs/1910.00093), [1905.04254](https://arxiv.org/abs/1905.04254), [2503.14255](https://arxiv.org/abs/2503.14255) | PDF text: actuator and test passages |
| [SAND2016-12664J](https://www.osti.gov/pages/servlets/purl/1340266), [arXiv 1806.10632](https://arxiv.org/abs/1806.10632) | PDF text: efficiency and endurance passages |
| [Polymers 2022, 14, 2064](https://www.mdpi.com/2073-4360/14/10/2064) | Through an extractor: PLA glass transition 60 °C, Table 1. Spur gears at 1.5 N·m |
| [How To Mechatronics](https://howtomechatronics.com/how-it-works/what-is-the-best-3d-printed-drive-for-your-next-robotic-project/) | Whole article, through an extractor |
| [ODRI module README](https://github.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/blob/master/mechanics/actuator_module_v1/README.md) | Whole page, through an extractor |

Opened, but with little for this question: [arXiv 2609.03623](https://arxiv.org/abs/2609.03623) (8:1 printed, 5 N·m, no gear test); [arXiv 2506.16356](https://arxiv.org/abs/2506.16356) (design study); [arXiv 2507.15693](https://arxiv.org/html/2507.15693v1) (belt and cable arm, play not measured); [arXiv 2302.11240](https://arxiv.org/abs/2302.11240) (abstract: PLA creeps well below its glass transition); a [student 19:1 actuator](https://scferro.github.io/projects/03-actuator) (over 12 N·m still load); a [GT-2 belt stiffness paper](https://www.mdpi.com/2218-6581/7/4/75) (units unclear); a second [How To Mechatronics test](https://howtomechatronics.com/how-it-works/harmonic-vs-cycloidal-drive-designing-3d-printing-testing) (PLA discs cracked, then skipped near 21.5 N·m).

**Could not open:**
- The Twente anti-backlash [thesis](https://essay.utwente.nl/essays/103595) (file too large) and its journal page (refused).
- The Tokyo planetary-gear paper with the 2 h and 46 h breakages. The server now returns a closing notice, so we did not recheck `library/gears/play.md` finding 13.
- An Okubo paper that a search extract credits with about 176 h of running. Unverified.
- A [2019 cycloidal reducer paper](https://link.springer.com/article/10.1007/s12541-019-00215-9) (login wall). A search extract gives 766 g, over 155 N·m and over 90%. Unverified.
- The 2018 MIT low-cost actuator thesis (refused).
