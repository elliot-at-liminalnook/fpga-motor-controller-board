# Our gear friction is the right size at full load, but probably too low at light load and in the cold

> **Corrected later.** [REVIEW.md](REVIEW.md) and [REPORT.md](REPORT.md) replace this page where they differ. Our friction law lies inside the spread, also at light load: a smaller gear in the same document agrees with it. Do not use the "2.4 N·m plus 4%" law. Twice the friction covers the cold only near full load.

Read 2026-12-23. This page is reading and hand arithmetic. We measured nothing and ran nothing.

## The answer

1. **At the 17.3 N·m load our friction law is plausible.** It gives 2.67 N·m of loss. A maker's curve for a comparable 15:1 planetary gear gives about 3.0 N·m (2.6 to 3.5 with our reading error).
2. **At light load it is probably too low.** Our fixed part is 0.61 N·m. The same maker lists 1.1 and 1.8 N·m for its two nearest 15:1 sizes. Our random machines never go above 0.91 N·m, or 1.46 N·m in the cold setting.
3. **The split is probably wrong.** Ours is a small fixed part plus 11.9% of the load. The maker's curve looks more like 2.4 N·m plus 4% of the load.
4. **1.24 N·m is not the friction of the joint we now describe.** It belongs to a one-stage 9:1 gear carrying 8.64 N·m. The virtual joint has two stages, 15:1 and 17.3 N·m.
5. **Cold matters.** From 25 °C down to 0 °C the maker's correction raises the loss about 1.5 times at half load. At a tenth of full load it is about 3 times.
6. **Nobody has published friction for the gear we would buy,** the REV MAXPlanetary, as far as we could find. All of this is borrowed from other gears.

**Words.** *Fixed friction* is there even with no load. *Load friction* grows with the torque carried. *Back-driving torque* is what you must apply at the output to turn an unpowered gear. *Efficiency* is power out divided by power in.

## What it would change in our design

- **Keep 15:1 and keep the "bad day" of twice the friction.** That is 2 × 2.67 = 5.3 N·m. It covers the maker's curve at 0 °C, about 4.7 N·m by hand (finding 5).
- **Widen the fixed part on its own.** Use 0.3 to 2.4 N·m instead of 0.30 to 0.91. Today one random number scales both parts together.
- **Expect worse gentle touch and push detection.** 1.8 N·m at 0.4 m is 4.5 N at the hand. Our 0.61 N·m is 1.5 N.
- **The brake test keeps some room, but not in the cold.** A dead brake looks good while friction alone holds the arm. The board refuses to judge below 3.3 N·m of load (finding 11). Warm, the maker's curve would hold about 2.5 N·m, so that is covered. Cold, about 3.8 N·m, it is not. Set the limit from the measured value.
- **Make friction the first measurement on the first gear.** It needs a lever and a scale, and no motor power.

None of this argues for a custom drive. More friction hides more current error, which supports the present advice.

## How our numbers are built

| Law | Fixed, N·m | Per N·m of load | At 8.64 N·m | At 17.3 N·m | Status |
|---|---:|---:|---:|---:|---|
| One stage, 9:1 | 0.4057 | 0.0965 | **1.24** | 2.08 | Fitted to one AK80-9 |
| Two stages, 15:1 (virtual joint) | 0.6086 | 0.1189 | 1.64 | **2.67** | Our estimate from the row above |

- The paper gives 0.37 N·m and 8.8% of the motor-side torque. Divide both by (1 − 0.088): 0.4057 and 0.0965.
- The second stage adds half as much fixed friction again (0.4057 × 1.5) and 2% of load. **Both additions are ours, not measured.**
- At 17.3 N·m that is 17.3 / (17.3 + 2.67) = 87% efficiency while lifting.

## Compared with other gears

All values are at the output. Curve values were read by eye from a small chart, ±2 points of efficiency.

| Output torque | Our two-stage law | Maker's curve, size 20, 11:1 and 15:1 | Loss from that curve |
|---:|---:|---:|---:|
| 10 N·m | 1.8 N·m | about 78% | 10 × (1/0.78 − 1) = 2.8 N·m |
| 17.3 N·m | 2.7 N·m | about 85% | 17.3 × (1/0.85 − 1) = 3.1 N·m |
| 30 N·m | 4.2 N·m | about 89% | 30 × (1/0.89 − 1) = 3.7 N·m |
| 100 N·m | 12.5 N·m | about 94% | 100 × (1/0.94 − 1) = 6.4 N·m |

A straight line through the last rows: (6.4 − 3.1) / (100 − 17.3) = 0.040 per N·m, and 3.1 − 0.040 × 17.3 = 2.4 N·m fixed. **So our law is low below about 23 N·m and high above it.** The curve is for 3,000 rpm at the input, so its fixed part includes the drag of moving grease.

No-load torque needed to turn a gear from its output:

| Gear | Ratio | Back-driving torque | Evidence |
|---|---:|---:|---|
| CubeMars AK60-6 V1.1 | 6:1 | 0.2 N·m | Maker, method not given |
| Custom knee actuator, Zhu and others | 7:1 | 1 to 2 N·m, from rest | Measured |
| Custom hip actuator, Yu and others | 8:1 | about 0.4 N·m peak, worn, 1 Hz | Measured, includes inertia |
| AK80-9 in M-BLUE | 9:1 | under 0.5 N·m, from rest | Measured by hand |
| CubeMars AK80-9 V3.0 | 9:1 | 0.51 N·m | Maker |
| CubeMars AK10-9 V3.0 | 9:1 | 0.8 N·m | Maker |
| Printed compound planetary (PLA) | about 14:1 | 0.52 N·m (0.60 and 0.43 by direction) | Measured |
| Same, with extra idle gears | about 14:1 | 0.59 N·m (0.65 and 0.52) | Measured |
| Harmonic Drive HPGP size 14 | 15:1 | 1.1 N·m | Maker, from tests of production gears |
| Harmonic Drive HPGP size 20 | 15:1 | 1.8 N·m | Maker, same |
| **Our two-stage law** | 15:1 | 0.61 / (1 − 0.119) = **0.69 N·m** | Estimate |

The first eight rows include the motor's own drag and cogging (the pull of its magnets). The Harmonic Drive rows are the gear alone. **Our value sits inside the spread, near its low end.**

## Findings

**1. The AK80-9 friction law is real, but narrow.**
- Value: 0.37 N·m plus 8.8% of nominal torque. 95% of errors under 0.39 N·m.
- Conditions: 9:1, one stage. Test torques 0, 1, 3, 5, 9 and 25 N·m, speeds up to 300 deg/s, both directions. A 2 Hz filter was applied. No temperature is stated in the parts we read.
- Source: [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), equation 3 and the system identification section.
- Type: measured, one unit. Confidence: high for that unit, low for any other gear.
- Limit: 9 to 25 N·m has no point between, so the value at 17.3 N·m is an interpolation. There is no speed term.
- Affects: `independent/commercial/studies/legratio/parts.py`, `independent/commercial/joint/outside/data.py`.

**2. The same equation gives less friction when lowering than we simulate.**
- The paper ties load friction to motor torque. Our code ties it to the torque carried by the gear, the same both ways.
- Lifting: friction = (0.37 + 0.088 L) / 0.912. Lowering: friction = (0.37 + 0.088 L) / 1.088.
- At L = 17.3 N·m: 2.07 N·m lifting, 1.74 N·m lowering. The ratio is 1.19.
- We use the lifting form both ways, so we overstate the friction that helps a falling or braking arm by up to 19%.
- Effect by hand for two stages: 2.67 / 1.19 = 2.24 N·m. Net falling torque rises from 14.6 to 15.1 N·m, about 3%.
- Source: the same equation 3, and `joint/image/motor.rs` line 93.
- Type: code reading and estimate. Confidence: high on the algebra, medium that real gears follow it.
- Affects: `joint/image/motor.rs`, stopping distances in `topics/VIRTUALJOINT.md`.

**3. A maker's 15:1 planetary has two to three times our fixed friction.**
- Value: back-driving 1.1 N·m (size 14) and 1.8 N·m (size 20). Starting torque at the input is 7.4 and 12 N·cm. Times 15 that is 1.1 and 1.8 N·m, so the two tables agree.
- Conditions: no load. Rated torque is 12 and 32 N·m, backlash 3 arcmin or less.
- Source: Harmonic Drive HPGP engineering data 1019652, 12/2014, tables 10.1, 10.2, 22.1 and 22.2, [PDF](https://harmonicdrive.de/fileadmin/Downloads/Produkte/Projektierungsanleitungen/ED_HPGP_1019652_2014_12.pdf). The HPG document 1019651 prints the same friction figures.
- Type: maker's specification. The maker says the back-driving range comes from tests of production gears.
- Confidence: high for that gear, medium as a guide. It is a precision gear with little play. A loose hobby gear may rub less.
- Affects: `data.py` FRIC and its random range.

**4. Efficiency falls steeply at light load.**
- Value: size 20 at 11:1 and 15:1 gives about 78% at 10 N·m, 85% at 17 N·m and 94% at 100 N·m.
- Conditions: 3,000 rpm input, 25 °C, grease. The tighter backlash class is about 2% lower.
- Source: same document, illustration 21.3 and section 4.3.1.
- Type: maker's specification, read by eye. Confidence: medium.
- Meaning: one efficiency number, such as "97%", describes full load only.

**5. Cold raises friction, most of all at light load.**
- Value: the efficiency is multiplied by about 0.92 at 0 °C and 0.96 at 10 °C for half of rated torque. For a tenth of rated torque it is about 0.5 at 0 °C.
- By hand, size 20 at 17.3 N·m (54% of rated): 0.85 × 0.925 = 0.79. Loss 17.3 × (1/0.786 − 1) = 4.7 N·m, against 3.1 warm. That is 1.5 times.
- By hand at 3.2 N·m, taking 55% warm (uncertain): 2.6 N·m warm, 8.4 N·m cold. That is about 3 times.
- Source: same document, illustration 20.2.
- Type: maker's specification, read by eye. Confidence: medium. It is for 3,000 rpm. A joint standing still will differ.
- Our "cold" state uses 1.6 times friction with the winding at −10 °C. That is reasonable near full load and too low at light load.
- Affects: `joint/cases/work.py` STATES.

**6. Speed: the sources disagree, and our law has no speed term.**
- Size 20 at 15:1 needs 12 N·cm to start and 11 N·cm at 3,000 rpm. Size 14 falls from 7.4 to 3.0. Size 32 rises from 25 to 29 (tables 22.1 and 23.1). The change is small or downward for the two sizes near ours.
- Printed planetary actuators showed efficiency that did not depend on speed ([arXiv 2510.07197](https://arxiv.org/abs/2510.07197), power efficiency test).
- A 47:1 actuator with a chain and two planetary stages rose from about 1 N·m near rest to 4 N·m at 330 deg/s ([Actuators 2021, 10, 203](https://par.nsf.gov/servlets/purl/10292972), section 3.2 and the comparison table). That includes motor and chain drag.
- Its printed equation 5 cannot be right. A slope of 0.14 per deg/s gives 0.96 + 46.2 − 1.4 = 46 N·m at 330 deg/s. A slope of 0.014 gives 4.2 N·m, which matches the paper's own 4 N·m. Do not copy the equation.
- Type: maker's specification and measured. Confidence: medium.

**7. One-stage actuators of the same class differ up to about five times.**
- Value: 0.2 to 2 N·m, see the table above.
- Sources: [AK80-9 page](https://www.cubemars.com/product/ak80-9-v3-0-robotic-actuator.html), [AK60-6 page](https://www.cubemars.com/goods-1147-AK70-10.html), AK10-9 V3.0 data sheet (local copy), [Zhu and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670722), [Yu and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC7971415).
- Type: mixed, as marked. Confidence: high that the spread is real, low on any ranking, because the methods differ.
- Meaning: copying the AK80-9 value picks one of the smoother examples.

**8. Efficiency from commanded torque is not a gear measurement.**
- A printed 14:1 compound planetary gave about 60% in one paper and 90.6% in a later paper from overlapping authors.
- Both divide output power by *commanded* motor torque times speed. Any error in the motor constant lands in the gear figure.
- The designs also differ, so we cannot say how much is the gear.
- Sources: [arXiv 2510.07197](https://arxiv.org/abs/2510.07197), power efficiency test. [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), section on efficiency comparison.
- Type: measured, method weak. Confidence: medium.
- Meaning for us: measure torque per ampere on the bare motor before judging the gear.

**9. Driving and back-driving are close for good gears, but not equal for every tooth pair.**
- An MIT thesis tested pairs of 0.5 mm module gears with 16 to 120 teeth. Loss was greater when the large gear drove the small one. The gap reached 17% for 16 against 120 teeth.
- Source: [A. Wang, MIT, 2012, abstract](https://dspace.mit.edu/handle/1721.1/78190). The full text refused us.
- A search abstract of the follow-up 2015 paper gives 98% and 96% for a 6:1 gearbox. We could not open that paper, so treat it as unverified.
- A theory paper gives a backward efficiency that is always below the forward one and reaches zero near 50% forward ([arXiv 2011.02506](https://arxiv.org/abs/2011.02506), equation 15). For high ratios that is 2 − 1/η. At 87% forward: 85% backward.
- That formula is the same as equal friction torque both ways, which is what our simulation assumes.
- Type: measured (abstract only) and theory. Confidence: medium.

**10. Friction changes during the first hours.**
- Two printed 7.5:1 actuators lost 3.5% efficiency in the first 8 to 10 hours, then recovered. The test ran 57 hours.
- Source: [arXiv 2202.12395](https://arxiv.org/abs/2202.12395), lifecycle section.
- Type: measured on plastic gears, motor losses included. Confidence: low for steel gears.
- Meaning: measure a new gear, run it in, and measure again.

**11. The brake-test limit has some room for a rougher gear.**
- The board calls the load too small when it is below 1.6 × (0.609 + 0.119 L) + 0.1 × 17.28 N·m.
- Solve for L: (0.974 + 1.728) / (1 − 0.190) = 3.3 N·m. That is about 11° either side of straight down.
- A gear with 2.4 N·m fixed and 4% load friction holds up to 2.4 / 0.96 = 2.5 N·m, or about 8°. At 1.5 times friction when cold: 3.6 / 0.94 = 3.8 N·m, or about 13°.
- Between 3.3 and 3.8 N·m a dead brake could then look good. At light load the cold factor may be larger, which widens the gap.
- Source: `independent/commercial/studies/holdarm/hold.py`, `SET` and `verdict`.
- Type: code reading and estimate. Confidence: medium. The 2.4 N·m includes grease drag at 3,000 rpm, so it may be too high at rest.
- Affects: `topics/HOLDARM.md`.

**12. A single greased tooth mesh loses about 1% or less, so most of a small gearbox's loss is elsewhere.**
- Value: meshing efficiency of a module 1 steel spur pair was 99.2 to 99.8% with grease, at 1.15 to 5.5 N·m and 50 to 500 rpm. With the no-load drag included it was 97.0 to 99.4%. Dry running was 0.5 to 1 point worse.
- Source: [IPPT Reports 1/2026, chapter 3](https://prace.ippt.gov.pl/IPPT_Reports_1_2026_ch3.pdf), table 2 and the conclusions.
- Type: measured, spur pair and not a planetary. Confidence: medium.
- Meaning: it fits a gearbox whose loss is mostly fixed drag from bearings, seals and grease. This is our inference, not the paper's.
- Affects: the 11.9% load part in `data.py`.

## Contradictions with our pages

| Page and line | It says | The evidence says |
|---|---|---|
| `WHERE-CUSTOM.md` 37, `STATUS.md` 52 | 1.24 N·m of friction on the heavy joint | True for one stage at 8.64 N·m. The virtual joint's own law gives 2.67 N·m at 17.3 N·m. The conclusion gets stronger |
| `PROTECTION.md` 65 | Gear friction is 0.41 N·m against 17.28 N·m | That is the fixed part only. With the load part it is 0.41 + 0.0965 × 17.28 = 2.07 N·m. If 76 rad/s² used 0.41 alone, it becomes 76 × 15.21 / 16.87 = 69 rad/s² |
| `EVIDENCE-MECHANICS.md` 100 | Friction acts the same both ways: supported, from hobby servos | Fair as a first rule. The AK80-9 equation gives 16% less when lowering than when lifting, and one tooth pair showed a 17% gap |
| `EVIDENCE-MECHANICS.md` 102 | 90% efficient is slightly optimistic | Agrees near full load. At 10 N·m the maker's curve is about 78% |
| `topics/LEGRATIO.md` 117 | The guess for the second stage hardly matters | Tested there for 1 to 2.5 times one stage, up to 1.0 N·m fixed. The maker's size 20 is 1.8 N·m, outside that range |
| `topics/HOLDARM.md`, "The handover" | A hanging arm tests nothing, and the board detects this | Holds for a warm gear, even a rough one. A rough gear in the cold could pass the limit by a little (finding 11) |

## What remains unknown

- **Any friction, efficiency or back-driving figure for the REV MAXPlanetary.** Its system page mentions lubricated cartridges and gives none. A search for the MAXPlanetary, UltraPlanetary and VersaPlanetary found no test. The shared search allowance then ran out, so this was not exhaustive.
- **Friction against temperature for a small robot planetary.** We found only the maker's curve above, for 3,000 rpm and 0 to 25 °C. Nothing covers a hot gear above 25 °C.
- **Friction of a loaded gear at standstill.** Our joint spends most of its time there. Every loaded test above was moving.
- **Friction after a brake shock or after wear.**
- **Unit-to-unit spread.** No planetary source opened here prints the friction spread of several equal units.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Back-driving and starting torque of the bought gear**
- Question: is the fixed friction near 0.6 or near 1.8 N·m?
- Why: it sets gentle touch, push detection and the margin of the brake test.
- Method: gear alone, no motor. Turn the output slowly with a lever and a hand scale. Take 12 positions, both directions, new and after a few hours of running in. Then turn the input the same way.
- By hand: our law gives 0.69 N·m, or 3.5 N at 0.2 m. The maker's comparison gives 1.8 N·m, or 9 N at 0.2 m.
- Would change our minds: above 0.91 N·m warm, which is outside every simulated warm machine.
- Load: hardware, no power. **Priority: first.**

**B. Lift and lower a known weight through the gear**
- Question: how do fixed and load friction split, and is lowering different?
- Why: findings 2 and 3 pull the law in different directions.
- Method: measure torque per ampere of the bare motor first. Then use 5 loads from 2 to 17 N·m, both directions, slow, with a torque sensor at the output. Guarded bench, nobody near the arm.
- By hand at 17.3 N·m lifting: (17.3 + 2.67) / 1.245 N·m per A = 16.0 A. With the maker's curve: (17.3 + 3.1) / 1.245 = 16.4 A. At 2 N·m: 2.3 A against (2 + 2.5) / 1.245 = 3.6 A. **Light loads separate the two laws, heavy loads do not.**
- Would change our minds: more than 3 A at 2 N·m.
- Load: hardware. Priority: high.

**C. Same test cold and warm**
- Question: is 1.6 times enough for a cold start?
- Method: repeat A after a night at about 0 °C, and again warm.
- By hand: 1.5 times near full load, about 3 times at light load.
- Would change our minds: more than 2 times at 17 N·m, because the "bad day" then fails.
- Load: hardware. Priority: medium.

**D. Rerun the virtual joint with a different friction split**
- Question: do stops, false alarms and the handover survive 2.4 N·m fixed plus 4% of load?
- Why: today's random machines never see it.
- Method: two extra settings, (0.3, 0.12) and (2.4, 0.04), and lowering friction divided by 1.19. Keep everything else.
- By hand: at 17.3 N·m the totals are 2.4 and 3.1 N·m, so holding current hardly moves. A nearly hanging arm sticks over about 8° instead of 2.3°.
- Would change our minds: any new fall, or a dead brake reported as good.
- Load: heavy. Priority: high, before the prediction for the first joint is saved.

## Sources opened

- [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), AK80-9 and M-BLUE: back-drive tests, friction test, equation 3. Also [its journal copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC9427014), read through a summary.
- Harmonic Drive HPGP 1019652: tables 10.1, 10.2, 22.1, 22.2, 23.1, pages 20 and 21. Local file `docs/datasheets/library/hd_hpg_2014.pdf`.
- [Harmonic Drive HPG 1019651](https://harmonicdrive.de/fileadmin/Downloads/Produkte/Projektierungsanleitungen/ED_HPG_1019651_2014_12.pdf): tables 26.1, 26.2 and 27.1. Local file `docs/datasheets/library/hd_hpg_us_catalog.pdf`. **Both local names are misleading: the first is HPGP, the second is HPG from the German site.**
- [arXiv 2611.24142](https://arxiv.org/abs/2611.24142): efficiency and back-driving sections.
- [arXiv 2510.07197](https://arxiv.org/abs/2510.07197): efficiency test and table I.
- [arXiv 2202.12395](https://arxiv.org/abs/2202.12395): efficiency and lifecycle sections.
- [arXiv 2011.02506](https://arxiv.org/abs/2011.02506): efficiency relation, equation 15. Theory only.
- [Actuators 2021, 10, 203](https://par.nsf.gov/servlets/purl/10292972): sections 2.2.3, 2.3.2, 3.2, 3.5 and the comparison table.
- [Zhu and others, PMC8670722](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670722) and [Yu and others, PMC7971415](https://pmc.ncbi.nlm.nih.gov/articles/PMC7971415): read through automatic summaries, not line by line.
- CubeMars web pages for AK80-9 V3.0 and AK60-6 V1.1, read through automatic summaries. The AK10-9 V3.0 data sheet, read directly.
- [REV MAXPlanetary system page](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system): no friction or efficiency figure. Read through a summary.
- [arXiv 2410.08650](https://arxiv.org/abs/2410.08650), extended friction models: spur and harmonic servos only, no planetary. Read through a summary.
- [arXiv 2504.17249](https://arxiv.org/abs/2504.17249): cycloidal, about 90%, not used here. Read through a summary.
- [Review of high-ratio planetary gears](https://cris.vub.be/ws/portalfiles/portal/86918899/On_the_potential_of_high_ratio_planetary_gearboxes_for_next_generation_robots_vSubmitted.pdf): section 2.2. Ratios near 100:1, not used for numbers.
- [Stocco, gear conference 2017](https://people.ece.ubc.ca/~leos/pdf/ref/icg2017.pdf): a miniature 20:1 planetary at 71% at 5 W and 5,000 rpm. Too small to compare. The author sells the rival design.
- [Berri and others, Turin](https://iris.polito.it/retrieve/handle/11583/2837051/412856): calculated efficiencies only, not used.
- [Actuators 2025, 14, 173](https://www.mdpi.com/2076-0825/14/4/173): forward and backward efficiency of a preloaded planetary near 98:1. Values are only in charts, so not used. Read through a summary.
- [IPPT Reports 1/2026, chapter 3](https://prace.ippt.gov.pl/IPPT_Reports_1_2026_ch3.pdf): spur gear efficiency, tables and conclusions.
- maxon gear technology pages, 2014 (`docs/datasheets/library/maxon_gear_technology_2014.pdf`): no usable efficiency figure.
- [qdd100 torque test](https://blog-575.pages.dev/2020/03/25/ground-truth-torque-testing-for-qdd100): output torque only, no friction. Read through a summary.

## Could not open

- Wang and Kim, 2015, directional efficiency: the lab's page gives only the title. The 2012 thesis PDF was refused (only the abstract was read).
- A Polish study of planetary gear start-up friction from −50 to +50 °C: timed out, then refused. A search summary says friction rises with temperature, which would contradict finding 5. **Unverified, and worth another try.**
- The AK10-9 paper from Darmstadt: refused. Our earlier page already uses it.
- B&R gearbox pages with no-load torque at 20 °C: no answer.
- Berkeley Humanoid Lite and StaccaToe PDFs: too large. For the first we read a summary of the web version.
- Current maxon efficiency pages: not found or refused by the fetch limit.
