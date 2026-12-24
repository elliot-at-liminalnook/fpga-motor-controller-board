# Second look 1: do the sources say it?

**Most of the report survives. Two readings of sources do not.**

- **The ankle does not "miss by 3%" on eight cells.** In the source plot the ankle is braking at 13.3 rad/s, not driving. The report used a driving limit.
- **The landing figures are not for one leg.** The source had people land on both feet and measured one of them. A true one-leg landing would be harder than the report says.

All four proposed design changes stand, three with a correction.

Written 2026-12-23 by independent reviewer 1. I read [REPORT](REPORT.md), its detail pages, and each source behind a finding that changes the design. I did not read the other second reviews. Nothing was run or measured. "By eye" means read from a graph.

**Terms.** *Driving:* motor torque and motion point the same way. *Braking:* they oppose each other. *Bad day:* motor 10% weak, 30% more winding resistance, double gear friction, battery nearly empty. *RMS:* the average that sets motor heat.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Replace "34.6 N·m at 12 rad/s" with a list for each joint | **Uphold with correction** | All ranges are printed in Fig. 9. The list needs a source for each row and a driving or braking label |
| 2 | Do not promise stairs with this motor | **Uphold** | 58, 68 and 94 N·m all follow from the sources. The low figure depends on a toe push-off |
| 3, knee | Eight cells pass, narrowly | **Uphold with correction** | 12 to 13% on mass scaling, about 4% if speed is also raised 9%. The "5%" mixes two torques |
| 3, ankle | Eight cells are 3% short | **Not upheld** | Braking point, both legs. With no winding current the limit is 13.5 rad/s, above 13.3 |
| 4 | Do not promise a hard catching step | **Uphold with correction** | Figures match by eye. The rotor half of the sum is our own guess |
| 5 | Check hip roll heat before buying leg motors | **Uphold with correction** | Check the knee too. The source plot is captioned as stair climbing, and our 24.4 comes from a 12:1 run |
| 6 | Give legs their own overspeed rule | **Uphold** | `boards.py` 26: `over=10.`, two readings. Real stairs pass 10 on three of four knee and ankle plots |
| 7 | The clamp's 647 W is not proven by landings | **Uphold with correction** | 726 and 640 W are right for one leg of a two-foot landing |
| 8 | The 60 A setting blocks the fast crouch on a bad day | **Uphold** | Our stored run did not finish. See below for a missed point |
| Keep 15:1, buy no pack | No change | **Uphold** | Nothing I opened argues against either |

## Details

### 1. Adam Lite's plot is quoted correctly

- I opened the [paper](https://arxiv.org/pdf/2509.12858) and the full-size image of Fig. 9. Only version 1 exists.
- Printed for the left leg: knee -129.4 to 46.1 N·m and -7.5 to 11.2 rad/s; ankle up to 13.3 rad/s; hip roll up to 128.9 N·m.
- By eye, the knee's torque peak sits within about 1 rad/s of standstill. Near 11 rad/s its torque runs from about 15 N·m through zero. The report agrees.
- **Two limits to state.** The caption does not say "real robot"; the section heading and Fig. 8 do. The text says hip pitch needs among the most torque, but the plot shows hip roll at twice hip pitch.
- **The list needs sources.** The report's findings do not support its hip pitch and ankle rows. The top value of 85 comes from people on a steep slope: about 1.85 and 1.95 N·m/kg by eye, × 43.5 kg = 80 and 85 ([Grimmer 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00013/pdf), Fig. 4, p. 9). Adam Lite's ankle on stairs scales to only 46.6 × 0.725 = 34 N·m.
- *Type:* logged on hardware, torque method unstated. *Confidence:* high for ranges, low for scaling.

### 2. Stairs

- [Henze 2019](https://elib.dlr.de/127671/1/icra_2019_henze.pdf), section III-B: 18 cm steps, 76.4 kg, knee 78% and hip 92% of their limits. In Fig. 8 the curve labelled "knee" is the one near 0.9. The report says this openly.
- [TORO](https://elib.dlr.de/94529/1/TORO_Humanoids2014_FinalSubmission_copyright.pdf), Table I: knee 130 N·m, 176°/s.
- By hand: 0.78 × 130 × 43.5 / 76.4 = 58 N·m. At 92% it is 68. Adam Lite: 129.4 × 43.5 / 60 = 94.
- The long hold is there: by eye the front leg stays high for over 10 s per step. Adam Lite's pushes last about half a second in Fig. 8.
- **Missing condition:** the 58 needs a toe push-off. The authors' simulation puts the knee at 96% without it and 76% with it.
- **"Rated for 3 s" is only the 80 A figure.** The [maker's page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) also gives 60 A continuous with forced air. By the report's own curve that is 59.6 N·m on an expected day, just above 58. On a bad day it is 47.7. So slow stairs are marginal, not ruled out.
- *Confidence:* medium. Scaling by mass ignores posture and leg length.

### 3. Eight cells

**Knee.** At 11 N·m on a bad day I get 12.65 rad/s, so 12.65 / 11.2 = 13% spare.
- The report's "straight-line sum gives 5%" was made at 20 N·m, not 11 ([walking](walking.md), sum A).
- At 11 N·m the same line gives 13.5 - 3.0 × 11 / 34.56 = 12.5 rad/s, or 12%.
- So the honest range is 4 to 13%, and all of it comes from the guessed 9% for leg length.

**Ankle.** In Fig. 9 the points above about 8 rad/s have positive speed and negative torque, about -8 to -10 N·m at the top. The right leg shows the same at 12.6 rad/s.
- Opposite signs mean braking, if the plot uses one sign rule for both. The knee supports that: its large negative torque goes with negative speed while the leg pushes up.
- In braking, gear friction carries much of the load and winding resistance helps. The motor then needs almost no current.
- Limit with no current: 11.20 V / 0.0553 V per rad/s / 15 = 13.5 rad/s. That is 1 to 2% **above** 13.3.
- The report's 12.9 is the driving limit at 7 N·m. It is the wrong side of the curve.
- **This does not prove the ankle passes.** The margin is tiny, and the report's own 9% for a shorter leg would ask for 14.5. It applied that factor to the knee but not to the ankle.
- *Confidence:* medium. The paper does not state its sign rule.

### 4. Catching step

- [Madigan 2006](https://stacks.cdc.gov/view/cdc/185808/cdc_185808_DS1.pdf), Fig. 3, p. 191: by eye about -720 and +800°/s, 140 ms apart. That is -12.6 and +14.0 rad/s, close to the report.
- Peak for a half sine: 13.2 × π / 0.14 s = 296 rad/s². × 0.122 = 36 N·m. The knee's torque there is about 75 N·m by eye, × 43.5 / 71.3 = 46. Sum 82.
- 71.3 kg is the young group's mean, not this person's mass. The caption calls the trial "representative".
- **The conclusion holds even with the lighter rotor** (67 against 62), but only by 8%. That is inside the reading error. Say "probably fails on torque".
- The rotor value is an estimate in `points.csv`. The motor's maker lists none.

### 5. Hip roll heat

- From the printed means and spreads: left √(26.08² + 37.21²) = 45.4 N·m, right √(26.59² + 34.65²) = 43.7. × 0.725 = 33 and 32. Correct.
- **But the caption says stair climbing.** The time covered is not given. It is weak evidence for "a long walk".
- **24.4 N·m is from a 12:1 run,** the worst robot that finished (`STEPPING.md`, "Landing on the gears"). The 25 N·m limit is for 15:1. The load should be similar, but the report should say so.
- **The same table gives the knee 29.9,** above 25. A turning knee shares heat between windings better than a still hip. That is a reason to check both, not to skip one.
- The check costs nothing and comes before a purchase, so the action stands.

### 6. Overspeed rule

- `joint/outside/boards.py` line 26 has `over=10.`; line 27 asks for two readings. `watcher.c` line 54 then stops the joint at once. Readings come every 1 ms.
- Fig. 9 passes 10 rad/s at the left knee (11.2) and both ankles (13.3 and 12.6). The right knee reaches 9.8.
- *Confidence:* high that this rule would trip on that motion. No source here supports a particular new limit.

### 7. Landing power

- According to PubMed, the source is a study of drop jumps in volleyball players ([DOI](https://doi.org/10.1136/bjsm.2006.032565)). I read its [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/) through a page reader.
- **The method says people landed "with both feet on the ground (one foot on the force plate)".** The report, [recovery](recovery.md) finding 5 and [SOURCES](SOURCES.md) call it a one-leg landing. That is wrong.
- The numbers are right as power per leg. Healthy group, 30 cm: ankle 0.649, knee 0.573, scaled by mass × g^1.5 × √(leg length).
- By hand: 43.5 × 30.73 × √0.70 = 1,118 W. × 0.649 = 726 W. × 0.573 = 641 W.
- **What changes:** both legs brake together, so up to four large joints return power in the same landing. A one-leg landing from 0.21 m should load each joint more. Neither case is in the clamp's sums as far as this report shows.
- *Confidence:* high for the two-foot wording, asked twice. Medium for the scaling.

### 8. The 60 A setting

- `gear.json` stores the knee's plan for the 0.5 s crouch: 53.55 N·m and 3.75 rad/s. These are separate peaks.
- **Our simulation already shows the failure.** At 15:1 on a bad day the run did not finish. Both knees left their path at 0.95 s, with 63 A reached.
- **On an expected day the same crouch finished, but touched 59.4 A of 60.** The report leaves this out. The setting has no room even then.
- That torque ran out is the likely cause. The file records only "off its path".
- `PACKAGE.md` calls 60 A just above the bad-day burst. That is true for the example leg, not for this crouch.

## Contradictions table

I checked every quoted line. All are where the report says, with the meaning it gives. One caution: `PACKAGE.md` 21 was written for 14:1.

## Corrections to make

1. Withdraw "the ankle may miss its fastest swing by about 3%", in the summary and in finding 3. Write "about level; not shown either way".
2. Replace "on one leg" by "per leg, landing on both feet" in the report, recovery.md and SOURCES.md.
3. Drop the "5%" straight-line figure, or label it as a 20 N·m case.
4. Add the toe push-off condition and the 60 A forced-air rating to finding 2.
5. Name the 12:1 run in finding 5, and add the knee to the heat check.
6. Mark each row of the joint list as driving or braking, and give its source.

## Not checked

- Unitree, HRP-4, T1, Duke and the simulated G1 sources. No proposed change rests on them alone.
- The motor's torque loss at 60 to 80 A. No published figure was cited, so every bad-day torque here is an estimate.
- The original data behind any graph. All pairs remain readings by eye.
