# How much do two copies of the same actuator differ, and does one copy change from day to day?

> **Read first:** this is the first draft of the research. The [report](REPORT.md) and the [count of second opinions](SECOND.md) correct it and win where they differ. The knee figures and two citations were corrected in place.

**Our friction range is about wide enough for a warm gear, if its middle value is right. Our torque-per-ampere range is not: the heavy joint draws no difference between motors at all.** Four further gaps: cold gears, wear, friction parts that move separately, and the middle value itself.

**Almost nobody publishes this.** We found one maker's test limits, one test of six gearboxes, and two sets of per-joint fits on legged robots. No source gives the friction or torque per ampere of several equal planetary actuators.

**One of our own pages rests on a misreading.** The "1.5 times between three units of one product" is not a unit-to-unit figure. Those are three different outputs of one leg module (finding 7).

Written 2026-12-23. No program was run and we measured nothing. Sums are by hand. "Fits" are our simulation model fitted to other people's recordings.

## Words

- **Unit spread:** how much several copies of one part differ.
- **Middle value:** the number a range is drawn around. If it is borrowed from another gear, it can be wrong by more than the unit spread.
- **Fixed friction, load friction:** the part that is always there, and the part that grows with the torque carried.
- **SD (standard deviation):** the typical distance from the average.
- **Torque per ampere (Kt):** how much torque a motor makes from one ampere.

## Are the drawn ranges wide enough?

| Quantity | What we draw | What was found | Verdict |
|---|---|---|---|
| Friction, warm, heavy joint | ×0.5 to 1.5, both parts together | ×0.48 to 1.50 over 60 fits on one robot; ×0.68 to 1.28 between legs | **Wide enough**, only around the right middle |
| Friction, cold | Not in the unit draw | Up to 1.7 times the warm value on an industrial arm | **Too narrow** if a cold start counts |
| Split between fixed and load friction | Both scaled by one number | In the fits the two parts move separately | **Too narrow** at light load |
| True Kt between motors, heavy joint | **None.** Only temperature | Maker's limit ±10% on no-load speed; ±1 to 3% (SD) between legs in fits | **Missing** |
| Kt, first joint | ×0.9 to 1.1 | Same | **Wide enough** for a motor that matches its label |
| Play, heavy joint | 2 to 30 mrad | Six printed gearboxes: largest 22.9, SD 4.2 mrad | **Wide enough when new**; wear not covered |
| Order delay | Fixed 0.3 ms | Fits on 12 joints differ by at most one 2.5 ms sample | **No evidence of unit spread**; the size is a separate question |
| Gear stiffness | ×0.5 to 1.5 | No equal units found | **Unknown** |

Our ranges are in [`data.py`](../../../../independent/commercial/joint/outside/data.py) lines 22 to 42 and `SPREAD` in [`predict.py`](../../../../independent/commercial/studies/firstjoint/predict.py).

## What it would change in our design

1. **Give the motor its own Kt spread** in the next virtual joint. Draw ±10% before the motor is measured. After a weighed-lever test, use that test's error instead. The [second opinions](../reality/SECOND.md) already ask for ±10% (change 4). This adds a maker's limit as the reason.
2. **Expect a wider holding current.** The locked prediction is 10.8 to 12.9 A. By hand, ±10% on Kt widens it to about 10.2 to 13.3 A (sum below). So a healthy joint with an ordinary motor can miss the locked range.
3. **The gentler stop with the load at the hand has no spare current in the worst case.** At 60 rad/s², half friction and a motor 10% weak need about 60 A by hand. The limit is 60 A. Plan slower, or measure Kt first.
4. **Draw fixed and load friction separately,** and add cold as its own case, not as a wider unit range.
5. **Keep "middle value unknown" apart from "units differ".** Before a gear is measured, the first is larger. After it is measured, ×0.5 to 1.5 is wider than needed for that same warm gear.
6. **Measure one joint on several days.** In the fits, one joint changed between days about as much as legs differed from each other. One good session is not the joint's value.
7. **Nothing here argues for a custom drive.** The spread sits in magnets, grease and teeth. Every drive would see it.

### The sums

**Holding current, load held at 0.3 rad after lowering.**
- Load 17.28 × cos 0.3 = 16.51 N·m. Friction 0.609 + 0.1189 × 16.51 = 2.57 N·m. Joint torque per ampere at 50 °C: 1.225 N·m/A.
- Middle: (16.51 − 2.57) ÷ 1.225 = 11.4 A.
- Friction ×0.5: (16.51 − 1.29) ÷ 1.225 = 12.4 A. Friction ×1.5: (16.51 − 3.86) ÷ 1.225 = 10.3 A.
- The locked range is 2.10 A wide, so half is 1.05 A. Read as a 90% range, that is an SD of 1.05 ÷ 1.645 = 0.64 A.
- Kt evenly spread over ±10% has an SD of 10 ÷ √3 = 5.8%, or 0.0577 × 11.74 = 0.68 A.
- Together √(0.64² + 0.68²) = 0.93 A, times 1.645 = 1.5 A. Around 11.74 A that gives 10.2 to 13.3 A.
- With a 3.3% SD instead (±10% read as three SDs): √(0.64² + 0.39²) = 0.75 A, so 10.5 to 13.0 A.

**Stop at 60 rad/s² with the whole load at the hand.**
- Mass 17.28 ÷ (9.81 × 0.4) = 4.40 kg. Inertia 4.40 × 0.4² = 0.705, plus rotor 0.128, is 0.833 kg·m².
- Torque 0.833 × 60 + 17.28 = 67.3 N·m. Half friction gives back 0.5 × (0.609 + 0.1189 × 67.3) = 4.3 N·m.
- Current (67.3 − 4.3) ÷ 1.225 = 51.4 A. Motor 10% weak: 57.1 A.
- Our model also loses torque at high current: 1 + (57 ÷ 258)² = 1.049. Result: about 60 A.
- With middle friction and a label motor: (67.3 − 8.6) ÷ 1.225 × 1.04 = 50 A. The plan is fine for a typical motor and has no room for a weak one.

## Findings

**1. One robot's friction fits span ×0.48 to 1.50, almost exactly our range.**
- Value, our fitted friction at each joint's average torque, in N·m. "Leg average" is over five walks between 1 October and 9 December 2024.

| Joint, load | Front left | Front right | Hind left | Hind right | Legs, ÷ their mean | Single fits, ÷ that mean |
|---|---:|---:|---:|---:|---|---|
| Hip sideways, 8 N·m | 1.56 | 1.62 | 2.01 | 1.07 | 0.68 to 1.28 | 0.48 to 1.33 |
| Hip forward, 12 N·m | 2.01 | 1.46 | 2.00 | 2.40 | 0.74 to 1.22 | 0.60 to 1.50 |
| Knee, 29 N·m | 3.93 | 3.90 | 3.83 | 3.87 | 0.99 to 1.01 | 0.85 to 1.20 |

- Hand sum for one cell: front left knee, 1 October, 1.646 + 0.10346 × 29 = 4.65 N·m.
- Source: `fit → joint → law`, entries 3 and 4, in the five `own-*.json` files of [`studies/reality/frozen`](../../../../independent/commercial/studies/reality/frozen/). The recordings are ETH Zurich's GrandTour set, one ANYmal D ([REALITY](../../topics/REALITY.md)).
- Type: our simulation fitted to published measurements.
- Confidence: medium that the span is not larger, low that it is unit spread. The fit can trade friction against drag. Legs also differ in load and mounting. The knee, with the most load, spreads least, which fits "much of this is fit error".
- Limits: one robot, a spring in each joint, not a planetary gear. Load-friction entries printed as millionths were counted as zero.
- Affects: `data.py` line 39.

**2. The same joint changed between days about as much as legs differed.**
- Value: hind right sideways hip 0.75 to 1.31 N·m, a factor of 1.75. Hind right knee 3.73 to 4.12. Front left knee 3.31 to 4.65.
- **Three fits contain a jump in the measured torque** inside their 100 s: both of those knees on 14 November and the front left forward hip on 18 November (`jumps.json`). Without 14 November, the front left knee spans 3.80 to 4.65.
- Source, type and limits: as finding 1. Joint temperature was not in the fit.
- Confidence: medium. Day, temperature and fit error cannot be separated here.
- It agrees with our [calibration study](../../CALIBRATION.md), section 4: a servo's old calibration was 3 to 14% worse after 1 to 7 days, an ankle's 12 to 29% worse after 20 days. Those figures are errors in torque, not changes in friction.
- Affects: FIRSTJOINT step 12, the kit's "measure once" plan.

**3. Fitted torque per ampere differed by 1 to 3% (SD) between legs, and by 1 to 4% between days.**

| Joint | Front left | Front right | Hind left | Hind right | SD between legs |
|---|---:|---:|---:|---:|---:|
| Hip sideways, N·m/A | 3.75 | 3.65 | 3.74 | 3.76 | 1.3% |
| Hip forward | 3.49 | 3.69 | 3.42 | 3.54 | 3.3% |
| Knee | 2.99 | 2.98 | 3.03 | 3.16 | 2.7% |

- The largest gap between two legs is 3.69 ÷ 3.42 = 1.08. Day-to-day SD, worked out for five joints, was 1.0 to 3.8%.
- Source: as finding 1, entry 1 of each fit.
- Type: our simulation fitted to published measurements. **The torque reference is each joint's own spring,** so its calibration error is inside these figures.
- Confidence: medium as an upper estimate for these drives, low for ours.
- Affects: `data.py` line 27, where the true Kt depends only on temperature.

**4. A respected motor maker accepts ±10% on speed and ±50% on no-load current.**
- Value: no-load speed ±10%, no-load current ±50%, at nominal voltage. The specification tests at 22 to 25 °C.
- The speed limit is close to a limit on Kt. An unloaded motor's speed is almost voltage divided by the same magnet constant. That last step is ours.
- The current limit is a limit on the motor's own drag: magnets, bearings, and brushes where fitted. **It equals our ×0.5 to 1.5.** This is a coincidence, but a useful check on the size.
- Source: maxon, [explanation of the catalogue lines](https://support.maxongroup.com/hc/de/article_attachments/360009568900), lines 2 and 3; [standard specification 100/101](https://support.maxongroup.com/hc/de/article_attachments/360009580979), section 2.1.
- The older [key information](https://people.ece.ubc.ca/leos/pdf/datasheets/Maxon/MaxonSpecs.pdf), page 39 (May 2009), names magnet strength and wire resistance as the main causes. It says calibrated motors can be held to 1 to 3%.
- Counter-evidence: the newer specification checks the no-load current against a maximum and gives no ±50%.
- Type: maker's specification. These are limits, not a measured spread. Confidence: high for maxon, low for ODrive's M8325s, for which we found no tolerance.
- Affects: `data.py`, `predict.py` (`kt_share`, marked "design judgment").

**5. Building every part at its worst limit could move a motor's voltage by 13 to 20%.**
- Value: 133 V nominal, 116 to 150 V with strong magnets (±13%). 51 V, 41 to 62 V with ferrite (about ±20%). Magnet strength was varied by ±5%, together with sizes.
- Source: Taran and others 2019, [manufacturing tolerances](https://sparklab.engr.uky.edu/sites/spark/files/2019%20IEEE%20TransOnIAS%20UKSpark%20Manufacturing%20Tolerances.pdf), Table III and conclusions.
- Type: computer model by others. It is the theoretical extreme, not a production spread.
- Confidence: medium. Two motor designs, neither an outrunner like ours.
- Affects: supports ±10% as a working range and shows that it is not an absolute limit.

**6. Six freshly printed gearboxes had play up to 22.9 mrad, with an SD of 4.2 mrad.**
- If the six were bell-shaped, the largest sits about 1.27 SD above the average: 22.9 − 5.3 = about 17.6 mrad. The SD is then about a quarter of the average (estimate).
- Ours is even from 2 to 30 mrad: average 16, SD 28 ÷ √12 = 8.1 mrad. That is wider than the test.
- After 60 h of running, the authors report slightly more play and give no figure that we could read.
- Source: Berkeley Humanoid Lite, [arXiv 2504.17249](https://arxiv.org/html/2504.17249v1), section IV-E (play) and IV-C (60 h run, one unit). The paper does not say whether the SD is between units or between readings.
- Type: measured. Confidence: medium. Printed cycloidal gears, not a bought planetary one, and we read the page through a summary tool.
- Affects: `data.py` line 39.

**7. The MD-300 "three units" are three different outputs, not three copies.**
- The source describes one leg module with three motors in one housing: a side output, an outer coaxial output, and an inner one that works through a rod.
- So their 1.5 times difference contains three different output paths. It cannot show how much equal units differ.
- Source: code reading, `vendor/bam/bam/mangdang/README.md`, opening section. Values: [`bam_result.json`](../../../../independent/commercial/external/mechanics/bam_result.json), holding band 66%, 57% and 43% of the load: 66 ÷ 43 = 1.5.
- **The choice of model moved Kt more than the output did.** For output 1 the fitted Kt is 0.536 N·m/A in model m4 and 0.713 in m6, from the same logs. Across the three outputs m6 gives 0.713, 0.717 and 0.723.
- Type: code reading. Confidence: high for the description, medium for its meaning.
- Affects: EVIDENCE-MECHANICS line 126, the friction limits in `predict.py`.

**8. A separate method found larger differences between legs, and we do not trust all of it as unit spread.**
- Value, ANYmal, legs in the order front left, front right, hind left, hind right:

| Joint | Dry friction (as printed, no unit) | Damping, N·m·s/rad |
|---|---|---|
| Hip sideways | 0.0054, 0.0035, 0.0032, 0.0029 | 4.9, 4.7, 4.9, 5.1 |
| Hip forward | 0.021, 0.027, 0.024, 0.013 | 4.4, 4.3, 4.9, 5.1 |
| Knee | 0.028, 0.036, 0.040, 0.045 | 5.2, 5.3, 5.4, 5.5 |

- Dry friction differs by 1.6 to 2.1 times between legs, damping by 1.06 to 1.19.
- On a second robot, Tytan, the forward hips fitted damping of 0.17 and 0.22 in front, 0.63 and 0.83 behind. Such a front-to-back pattern points to mounting, load or the fit, not to chance between units.
- Source: Bjelonic and others, PACE, [arXiv 2509.06342](https://arxiv.org/html/2509.06342v1), Table 5.
- Type: fit to measurements, by others. Confidence: medium. The table reached us as flattened text; a second reading gave the same ANYmal rows and Tytan damping.
- 1.6 to 2.1 times between legs still fits inside ×0.5 to 1.5, which spans a factor of 3.
- Affects: `data.py`; findings F1 and F2 of [robots.md](../reality/robots.md), which use the same paper.

**9. Temperature is at least as large as unit spread.**
- An industrial arm's friction was up to about 70% higher cold. Its gears went from about 15 °C to 50 or 60 °C, and settled in 1 to 2 h.
- UR3 and UR5 arms lost 9 to 26% of their speed friction after about 30 minutes, joint by joint. The averages are 20% and 17%.
- Cold and unlucky together: 1.7 × 1.5 = 2.55 times the middle, outside our range.
- Sources: [Robotics 2021, 10, 49](https://www.mdpi.com/2218-6581/10/1/49/html), sections 2.4 and 3; [Robotics 2021, 10, 83](https://www.mdpi.com/2218-6581/10/3/83), Table 4.
- Type: measured. Confidence: high for those arms, low for the size on a planetary gear.
- Affects: `data.py` (no friction change with temperature), `joint/cases/work.py` (cold case of 1.6).

**10. The best "two robots of one model" study gives no number for the difference.**
- Two EFORT ER3A-C60 arms showed similar curves and equivalent torque ranges, in words. One had a faulty joint with about 32% more friction. A cold start changed friction by 60 to 70%, twice as much as the fault.
- Source: Robotics 2021, 10, 49, section 3, Figs. 12 and 13.
- A second case: one balancing method ran on two ergoCub robots, one more worn, without retuning. Whose data trained its friction model is not stated, and no friction values are given ([arXiv 2507.10105](https://arxiv.org/html/2507.10105v1), section IV-C3).
- Type: measured, reported in words. Confidence: medium. **This is the best evidence that ×0.5 to 1.5 may be generous for warm, healthy copies of a good product.**
- Affects: the watcher's friction alarm, which must know the temperature first.

**11. Delay shows no unit spread that we can see.**
- Our drive fits found 4 samples (10 ms) on every hip, and 4 or 5 on the knees, over all walks. One sample is 2.5 ms, so smaller differences are invisible.
- Source: [`report.txt`](../../../../independent/commercial/studies/reality/report.txt), lines "drive HAA", "HFE" and "KFE". Type: our simulation fitted to published measurements.
- PACE fits one delay per robot, so it cannot show a spread either.
- Confidence: medium. Affects: `joint/host.py`. It gives no reason to draw a different delay for each unit.

**12. A team that tested its own actuators trained with only ±10% friction.**
- Berkeley Humanoid characterised each actuator separately, then used ×0.9 to 1.1 for friction and ×1.0 to 1.05 for rotor inertia. It publishes no measured spread.
- Source: [arXiv 2407.21781](https://arxiv.org/html/2407.21781), section 4.2 and Table 6. Type: design choice after unpublished measurements.
- Confidence: medium. It suggests that a **measured** joint needs a much narrower range than ours.
- Affects: the range to use after step 12 of FIRSTJOINT.

## Contradictions with our existing pages

| File, line | It says | The source says |
|---|---|---|
| [EVIDENCE-MECHANICS](../../EVIDENCE-MECHANICS.md), 126 | "Their three MD-300 units" differ by 1.5 times | Three different outputs of one module (finding 7) |
| Same line | The BAM authors do not publish raw logs | For the MD-300 the README links a raw and processed log archive. We did not download it. For the other servos the statement was not rechecked |
| `studies/firstjoint/predict.py`, `SPREAD`, `fric_fixed_nm` | Limits divided and multiplied by 1.5, "how much three units of one product differed" | Same misreading. The limits may stay as a guess, but the reason falls. **Do not edit the locked prediction;** correct the reason in the next one |
| [FIRSTJOINT](../../topics/FIRSTJOINT.md), prediction table | Friction range is "published spread" | It is a spread between products, plus that 1.5. No published unit spread was used |
| `joint/outside/data.py`, 27 and 39 | True Kt depends on temperature only. The 0.6% is the drive's own error | A maker allows ±10% on no-load speed (finding 4) |
| [robots.md](../reality/robots.md), friction table | ×0.5 to 1.5 fits "a joint nobody has built" | Agreed for the unit spread. It does not cover a borrowed middle value or a cold gear |

## What remains unknown

- **Friction spread of equal planetary actuators.** About 20 web searches found no table. We searched for unit-to-unit spread, batches, same-model robots, back-EMF, drone motors, servos, wear and legged robots.
- **Kt spread of the M8325s,** or of any outrunner in this class. No tolerance was found.
- **Stiffness between equal gears.** Nothing found.
- **Growth of play with running hours,** in numbers, for a bought planetary gear.
- **How much of findings 1 to 3 is fit error.** Card A would tell.
- **Whether good and bad values come together.** A tight gear may have both high friction and little play. We draw them independently.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Split the 60 fits into legs, days and fit error.**
- Why: it decides whether ×0.5 to 1.5 is unit spread or fit noise.
- Method: refit each walk on two separate 100 s pieces. Compare the change between pieces, between days and between legs. Leave out the pieces with the torque jumps listed in `jumps.json`.
- Expected by hand: between legs, friction SD about 20 to 25% on hips and 1% on knees, before removing fit error.
- Would change our minds: if pieces of one walk differ as much as legs, the fits say nothing about units.
- Load: heavy (60 joint fits, twice). Priority: medium.

**B. Virtual joint with honest spreads.**
- Why: the locked range may reject a healthy joint.
- Method: draw Kt ±10%, fixed and load friction separately, each ×0.5 to 1.5, and one cold case at 1.7. Change nothing else.
- Expected by hand: holding current 10.2 to 13.3 A instead of 10.8 to 12.9 A. The planned stop barely moves unless current reaches its limit.
- Would change our minds: a range under 0.3 A wider, or stops that grow by more than 10%.
- Load: heavy. Priority: high, before the next prediction is locked.

**C. Voltage per speed of every bare motor bought.**
- Why: it is the cheapest unit-spread figure, and nobody has published it for this motor.
- Method: motor alone, behind a guard, turned by a second motor. Record the voltage between its wires and its speed, at one temperature. Use the same meter for all.
- Expected by hand: SD 1 to 3%, all within ±10%. Two or three motors only show gross differences.
- Would change our minds: two motors more than 10% apart.
- Load: hardware. Priority: high, because the motors are on the bench anyway.

**D. One gear, unpowered, on five days, cold and warm.**
- Why: findings 2 and 9 say day and temperature matter as much as the unit.
- Method: no supply connected. Pull the output slowly through a force gauge, both ways, at three loads. Note housing temperature and hours run.
- Expected by hand: warm days within ±20%; cold up to 1.7 times warm.
- Would change our minds: warm days differing by more than ×0.7 to 1.3. Then no single friction number is usable.
- Load: hardware. Priority: medium.

**E. Do the MD-300 logs hold more than one module?**
- Why: the recorder can address four modules, so equal outputs may exist.
- Method: read the module number in each file name or header. Fit only if two modules show up.
- Expected: one module. Load: light to read, heavy to fit. Priority: low.

## Sources

**Opened**

| Source | What was read |
|---|---|
| Five fits in `studies/reality/frozen/own-*.json`, with `model.py` and `report.txt` | All 60 joint fits, names of the entries, delays |
| `vendor/bam/bam/mangdang/README.md` and the MD-300 parameter files | Description of the outputs, models m1, m4 and m6 |
| maxon, three documents (finding 4) | Text of the PDFs: tolerance lines only |
| Taran and others 2019 | Text of the PDF: Table III, conclusions |
| arXiv 2509.06342 | Table 5, twice, and the text on drives and delay, through a summary tool |
| arXiv 2504.17249 | Section IV, through a summary tool |
| arXiv 2407.21781, 2507.10105, 2410.12685, 2612.10060 | Passages on units and friction, through a summary tool. The last two compare no units |
| Robotics 2021, 10, 49 and 10, 83 | Results and tables, through a summary tool |
| arXiv 2110.01562 | Bench section, for whether several units were tested. None is mentioned there |
| arXiv 2610.10905 | Text of the PDF. It groups left and right joints and gives no unit spread |
| Zenodo 19261714, servo play test stand | Page only. No values for several units |

**Could not be opened**

- Sheffield thesis 35563 on motor tolerances: over the tool's size limit. It lists a section on measured voltages and may hold real unit data.
- Two Munich theses (mediatum 1378511 and 1687076): the site refused automated access.
- DTIC report AD1102551 on drone motors: refused (403).
- Bittencourt and others on friction with load and temperature: the copy returned no text. Two Robotica papers showed only abstracts.
- A second look at arXiv 2504.17249 section IV-D and 2501.05204 appendix B: blocked by a rate limit.
