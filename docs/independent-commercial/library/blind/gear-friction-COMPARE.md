# Compared: gear friction, blind value against ours

Written 2026-12-23. Reading and hand sums only. Nothing was built, simulated for this page, or measured.

**The two agree at full load: 2.0 N.m (blind) against 2.7 N.m (ours) at the 17.3 N.m load. Each lies inside the other's range. Keep our middle value, but change its range.**

- **The split differs.** The blind page has about twice our fixed part and under half our load part.
- **Our random machines cannot reach the blind fixed part when warm.** They stop at 0.91 N.m. The blind value is 1.1 N.m.
- **The blind evidence is slightly better at full load.** It includes a two-stage gear on a torque bench at nearly our speed. Ours stretches a one-stage gear to two stages by assumption.
- **Neither describes the gear we would buy.** The REV MAXPlanetary has no published friction that we could find.

"Blind" means [gear-friction](gear-friction.md). "Ours" means the virtual joint's input file `independent/commercial/joint/outside/data.py`. All torques are at the output.

## Terms

- **Fixed part:** friction that is there even with no load.
- **Load part:** friction that grows with the torque carried.
- **Range:** the spread given to simulated machines, because the true value is unknown.

## Both values side by side

| | Blind | Ours, virtual joint |
|---|---|---|
| Law | 1.1 N.m + 5 % of load | 0.609 N.m + 11.9 % of load |
| **At 17.3 N.m** | 1.1 + 0.05 x 17.3 = **1.97 N.m** | 0.609 + 0.1189 x 17.3 = **2.67 N.m** |
| Share of the load | 11 % | 15 % |
| Range at full load, warm | 1.0 to 3.5 N.m, a judgement | 0.5 to 1.5 times: 1.33 to 4.00 N.m |
| Fixed part, warm range | not given | 0.30 to 0.91 N.m |
| Cold | up to 8 N.m for one sealed servo gear at 3000 rpm, 20 °C | times 1.6: up to 6.4 N.m |
| "Bad day" in the sizing pages | not given | times 2: 5.3 N.m |
| Includes the motor's own drag? | No, for its main source | Partly. The fit was to a whole actuator |
| Type | estimate from a bench test | estimate from a fitted actuator |

**[EVIDENCE-MECHANICS](../../EVIDENCE-MECHANICS.md) gives a third number, 1.24 N.m.** It is not a rival. It is one 9:1 stage carrying 8.64 N.m: 0.4057 + 0.0965 x 8.64 = 1.24 N.m. Do not use it for the 15:1 joint.

## Where they part

| Load | Blind law | Our law | Ours / blind |
|---:|---:|---:|---:|
| 0 N.m | 1.10 | 0.61 | 0.55 |
| 3.3 N.m | 1.27 | 1.00 | 0.79 |
| 7.1 N.m | 1.46 | 1.45 | 1.0 |
| 17.3 N.m | 1.97 | 2.67 | 1.4 |
| 54 N.m (crouch peak) | 3.8 | 7.0 | 1.8 |

The laws cross at (1.1 - 0.609) / (0.1189 - 0.05) = 7.1 N.m. **Ours is lower for a nearly hanging arm and higher for a heavy one.** The blind law was fitted only between 10 and 42 N.m, so its 0, 3.3 and 54 N.m rows are extrapolated.

## Which is better supported

**The blind value, slightly, for the total at 17.3 N.m while moving. Confidence: medium.**

- We opened its main source again. The efficiencies it read from Figure 3 look right to our eye as well ([Troha and others, 2025, p. 58](https://www.das2025.fin.kg.ac.rs/wp-content/uploads/2025/09/26-41DAS2025.057T.pdf)). Type: measured.
- That gear has two stages and a ratio of about 19.6. Input torque was measured, not inferred from current.
- Its slower test speed fits us. Our fastest planned move peaks at 4.7 rad/s, or 45 rpm. Times 15 that is 670 rpm at the input, against 750 rpm in the test.
- Its limits: it ran in oil, not grease. Its rated input is 5 N.m, so about 98 N.m at the output. It is a bigger gear than ours.

**Ours has a real measurement below it, and two guesses on top.**

- The base is one AK80-9 actuator: 0.37 N.m plus 8.8 %, with 95 % of errors under 0.39 N.m ([arXiv 2110.01562](https://arxiv.org/abs/2110.01562), section III-C). Type: measured. We read this passage again.
- The second stage is our estimate: 1.5 times the fixed part, and about 2 points more load part. It adds 2.67 - 2.08 = 0.59 N.m at full load, most of the 0.70 N.m gap.
- Because the fit is to a whole actuator, some motor drag may already be inside it.

**One more source points the other way.** The maker's curve in [gears/friction](../gears/friction.md) gives about 3.1 N.m at 17.3 N.m, for a 15:1 greased gear at 3000 rpm. The blind page used that maker's no-load figures but not this curve. It is above both values, so it argues against lowering ours to 2.0. We did not open it again.

**On the split, both outside sources lean the same way:** 1.1 N.m + 5 % (blind) and 2.4 N.m + 4 % (maker's curve). Both include the drag of moving oil or grease, so the fixed part at standstill may be lower. Confidence: medium on the direction, low on the size.

## Should our value change?

**Middle value: no.** 2.67 N.m sits between 2.0 and 3.1 N.m. Replacing one borrowed gear with another would not make it more certain.

**Range: yes.** These are proposals. No model file was changed.

1. **Draw the two parts separately.** Today one random number scales both. Try 0.3 to 2.4 N.m fixed and 4 to 12 % of load. At 17.3 N.m that spans 0.99 to 4.5 N.m, which covers the blind range.
2. **Use the low end for falls and the high end for lifting.** Friction helps a brake and hinders a motor.
3. **Correct line 102 of EVIDENCE-MECHANICS only by adding a case.** It covers one stage at 8.64 N.m. For two stages at 17.3 N.m, efficiency while lifting is 17.3 / 19.97 = 87 % (ours) or 17.3 / 19.27 = 90 % (blind).

## What a change would move

Hand estimates, comparing 1.97 with 2.67 N.m. Type: estimate. Confidence: medium on direction, low on exact size.

| Result | Ours | With the blind value | Change |
|---|---:|---:|---|
| Current to lift 17.3 N.m slowly, at 15 x 0.083 = 1.245 N.m/A | 16.0 A | 15.5 A | -3 % |
| Winding heat while lifting | 1.00 | (19.27 / 19.97)² = 0.93 | -7 % |
| Net torque of a free fall | 14.6 N.m | 15.3 N.m | +5 % |
| Hand travel, 40 ms free fall, then brake | 20.1 mm | 21.4 mm | +1.3 mm, 6 % |
| The same with only 1.0 N.m of friction | 20.1 mm | 23.2 mm | +3.1 mm, 15 % |

**How the travel was worked out.** Inertia is 0.18 + 5.69e-4 x 15² = 0.308 kg.m². The arm starts at rest and level. The brake gives 4 x 15 = 60 N.m.

- Ours: 14.6 / 0.308 = 47.5 rad/s². After 40 ms: 0.0380 rad and 1.90 rad/s. Braking at (60 + 2.67 - 17.3) / 0.308 = 147 rad/s² adds 0.0123 rad. Total 0.0503 rad x 0.4 m = 20.1 mm.
- The 40 ms is only an example. Our simulated stops start from other states, so do not apply these millimetres to them.

**What would not move:**

- **The choice of 15:1.** In [LEGRATIO](../../topics/LEGRATIO.md) its bad-day margin is 1 % whether or not the motor pays for friction. Friction does not set that limit.
- **The bad day.** Twice our friction is 5.3 N.m, above the blind page's likely maximum of 3.5 N.m. It does not cover its 8 N.m extreme.
- **The advice to buy drives.** Either value hides far more torque than the current sensor loses.

**What might move:**

- **Gentle touch and push detection.** A fixed part of 1.1 N.m is 1.1 / 0.4 = 2.8 N at the hand, against 1.5 N for ours.
- **The locked prediction for the first joint.** Its holding current leans on friction, so lower friction would raise it. Do not edit the locked file. Make a new one under a new name.
- **The 14:1 verdict.** It fails the bad day by 3 % on our two-stage friction. The blind total at 17.3 N.m is below even our one-stage 2.08 N.m, with which 14:1 passed by 2 %. It might pass again. No 14:1 gear was found on sale, so this changes nothing now.

## What this does not show

- **Friction at standstill under load.** Neither side has a source, and a holding joint spends most of its time there.
- **Lowering.** Our model uses the same friction both ways. The blind page found no loaded test in that direction.
- **The M8325s motor's own drag.** The blind value leaves it out, and we have no figure for it. At the output it counts 15 times.

## Experiment card

- **Question:** do our stop results survive a different split of the same friction?
- **Why it matters:** no warm simulated machine has a fixed part above 0.91 N.m, and two outside sources suggest more.
- **Method:** rerun the virtual joint with (0.3, 0.04), (1.1, 0.05) and (2.4, 0.04), as fixed N.m and share of load. Change nothing else.
- **Expected by hand:** friction of 0.99, 1.97 and 3.09 N.m at full load. The first gives the longest falls, about 15 % further than our middle value in the example above.
- **Would change our minds:** a new fall, a false stop, or a dead brake reported as good.
- **Load:** heavy. **Priority:** high, before the first-joint prediction is made again.

The bench test on the real gear is already described in [gears/friction](../gears/friction.md), cards A and B. It settles more than any rerun.
