# Which gear ratio and cell count cover the legs?

> **Partly overtaken, 2026-12-23.** [REPORT](REPORT.md) and [SECOND](SECOND.md) override this page. Fallen here: "at least 50% speed to spare", "a catching step decides the cell count", raising 60 A to 70 A, "full, nine is slower" and "published legs are built faster than ours".

**Keep 15:1. For walking, stairs, sitting down and standing up, eight cells are enough at the knee, with at least 50% speed to spare.** That holds on a bad day, with each human movement's highest torque and highest speed put at the same instant and scaled to our 43.5 kg robot. If speeds are also raised 13% for our shorter leg, about 35% is left.

**A catching step decides the cell count.** A mild one has 23% to spare on eight cells. A hard one, near the limit of what a young man recovers from, peaks near 14 rad/s with almost no torque. On a nearly empty bad day eight cells miss that by 5%, and nine pass by 7%. Eight cells pass too while each cell holds 2.9 V or more under load.

**Nine cells also reach two other points:** the invented example job (34.56 N·m at 12 rad/s), and the fast edge of one simulated Unitree G1 walk (47 N·m at 12 rad/s). On a bad day nine cells have 7% and 0% there. Eight miss by 7% and 14%.

**The bigger gap is torque, and no cell count fixes it.** At the hip, a human catching step or a climb scales to 80 to 102 N·m. Our joint gives about 63 on a bad day, and that needs 80 A for at most 3 s. Jogging and jumping are out of reach at any ratio we tried.

Written 2026-12-23. Reading and hand arithmetic only. Nothing was built, run or measured. Several points are read by eye from published graphs, to about 5 to 10%.

**Terms.** *Bad day:* motor 10% weak, 30% more winding resistance, double gear friction. *Field weakening:* spending current to pass the battery's speed limit; it is off here. *Margin:* spare speed at the same torque, unless the text says torque.

## What it would change in our design

1. **Ratio: no change at the knee.** 12:1 gives at most 50 N·m on a bad day, too little for our own 53.6 N·m crouch. 16:1 is a sound second choice.
2. **Cells: evidence moves toward eight, but does not settle it.** Our own walking speeds are still not logged. Run card 1 before changing the plan. Buy no pack.
3. **Raise `servo.max_current_A` from 60 to about 70 on the heavy joints, or accept a slower crouch.** At 60 A our fast crouch is out of reach on a bad day at 15:1, by about 10%, whatever the battery. Check heat, gear and branch trip first.
4. **Size the hip pitch and ankle on their own.** They need torque more than speed. 20:1 is worth a paper study there.
5. **Stop calling 12 rad/s "the leg's speed".** Give each joint a list of torque and speed pairs.

## The curve, by hand

**Inputs.** M8325s: 0.083 N·m/A, 24 mΩ, 9.9 µH, 20 pole pairs ([ODrive](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html)). Torque lost at high current, iron drag and two-stage friction are the project's estimates (`studies/gearing/catalog.py`, `studies/legratio/parts.py`). Battery nearly empty and sagging: 2.9 × 0.95 = 2.755 V a cell. moteus x1 at 20 kHz uses 88% of it.

**Volts per phase**
- Nine: 24.80 V × 0.88 / √3 = 12.60 V.
- Eight: 22.04 V × 0.88 / √3 = 11.20 V.

**Winding path:** 24 mΩ hot, plus switches and sense resistor: 32.8 mΩ expected, 41.5 mΩ on a bad day.

**Speed at current I** solves (R·I + 0.0553·ω)² + (20 · 9.9 µH · I · ω)² = V².

*Worked example, bad day, 60 A, nine cells.* R·I = 2.49 V. The solution is ω = 179.4 rad/s at the motor. Divide by 15: 11.96 rad/s at the joint. Motor torque is 4.72 × 0.9 = 4.25 N·m, less 0.23 for iron drag. Joint torque is (4.02 × 15 − 1.22) / 1.238 = 47.7 N·m.

**15:1, steady speed, joint pushing**

| Motor amperes | Expected N·m | 8 cells, rad/s | 9 cells, rad/s | Bad day N·m | 8 cells, rad/s | 9 cells, rad/s |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 18.3 | 12.7 | 14.4 | 14.0 | 12.5 | 14.1 |
| 40 | 39.7 | 11.8 | 13.5 | 31.5 | 11.4 | 13.1 |
| 60, the setting | 59.6 | 10.9 | 12.6 | 47.7 | 10.3 | 12.0 |
| 80, 3 s at most | 77.6 | 10.0 | 10.2* | 62.3 | 9.2 | 9.4* |

\* Held down by the drive's own power limit, not the battery. See finding 2.

**Other ratios, bad day**

| Ratio | N·m at 60 A | 8 / 9 cells, rad/s | N·m at 80 A | 8 / 9 cells, rad/s, before the power limit |
|---|---:|---:|---:|---:|
| 12:1 | 38.0 | 12.9 / 15.0 | 49.7 | 11.5 / 13.6 |
| **15:1** | 47.7 | 10.3 / 12.0 | 62.3 | 9.2 / 10.9 |
| 16:1 | 51.0 | 9.7 / 11.2 | 66.6 | 8.7 / 10.2 |
| 20:1 | 64.0 | 7.7 / 9.0 | 83.5 | 6.9 / 8.1 |

**Check against the project's model.** `points.csv` gives nine cells 1.0% to spare at 12 rad/s on a bad day. Its 56.7 A includes speeding up the rotor at 100 rad/s². At 56.7 A my curve gives about 182 rad/s against 180 needed. They agree. My margins are larger elsewhere because a joint at its top speed is not speeding up.

**Sketch, 15:1, bad day**

```
N·m
100 |                G               G         J
 80 |               H
 62 |==================================== 8 9
 57 |               C       D              8   9
 48 |-------------------------U---------------8      9G
 36 |                             F               8  E  9
 22 |                          W           R      K  8      9
  0 +-----------------------------------------------------8--P---9
     0       2       4       6       8       10      12      14  rad/s

8, 9 = speed limit with eight and nine cells    = is 80 A, - is 60 A
W slow walk   F fast walk   U stairs up   D stairs down   C our crouch
R mild catching step   K hard one, pushing   P hard one, top speed
E example job   G G1 simulation   H human hip, climb   J human knee, jog
```

The sketch is rough. Use the table below.

## The points on it

15:1, bad day. Human knee points are peak moment per kilogram × 43.5 kg, joined to the peak speed of the same movement. **That is harsher than life:** knee speed mostly peaks in the swing, when torque is low.

| Point | N·m | rad/s | 8 cells | 9 cells |
|---|---:|---:|---|---|
| Human knee, walk 1.1 m/s | 20 | 6.5 | +86% | +112% |
| Human knee, walk 1.6 m/s | 37 | 7.2 | +53% | +76% |
| Human knee, stairs up | 48 | 6.2 | +66% | +93% |
| Human knee, stairs down | 59 | 5.7 | +66%, needs over 60 A if friction does not help | +86%, same |
| Human knee, mild catching step | 24 | 9.6 | **+23%** | +41% |
| Human knee, hard catching step, pushing | 21 | 11.3 | +7% | +22% |
| The same, top speed, almost no torque | 0 | 14 | **−5%** | +7% |
| Human knee, sit to stand | 37 | 1.6 | large | large |
| Our simulated crouch, 0.5 s | 53.6 | 3.75 | large, needs 67 A | large, needs 67 A |
| Example job, no acceleration | 34.6 | 12 | **−7%** | +7% |
| G1 fast walk, simulated, not scaled | 47 | 12 | **−14%** | 0% |
| G1 fast walk at low speed | 95 | 4 | torque too low | torque too low |
| G1 stairs, simulated | 104 | 8 | torque too low | torque too low |
| Human knee, jog 2.6 m/s | 104 | 10.5 | torque too low | torque too low |
| Human hip, mild catching step | 102 | up to 8.7 | torque too low | torque too low |
| Human hip, 21° climb | 80 | 3.7 | torque too low | torque too low |
| Human ankle, walk 1.6 m/s | 65 | 5.2 | about 3% too low | about 3% too low |

**On expected values** eight cells just meet the example job (0%) and miss the G1 point by 4%. Nine have 14% and 10%.

## Findings

**1a. Everyday human knee points fit 15:1 and eight cells on a bad day.**
- Value: table above. Read from the graphs: catching step 550°/s and 0.55 N·m/kg; stairs down 325°/s and 1.35; fast walk 410°/s and 0.85.
- Source: Grimmer and others 2020, [Frontiers in Robotics and AI 7:13](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00013/pdf), Figs. 2 and 4 (pp. 7, 9), curves in Fig. 8 (p. 11).
- Type: measured on people, scaled and combined by us (estimate). Confidence: medium. Eye-read graphs, and people do not walk like robots with bent knees.
- Affects: `LEGRATIO.md`, `battery-VERDICT.md`.
- **Leg length matters.** Speeds at matching gait grow with 1/√length. Our links are 0.35 + 0.35 m. Against an assumed 0.9 m human leg that is × 1.13. The mild catching step becomes 10.9 rad/s: 9% spare on eight cells, 24% on nine.

**1b. A hard catching step reaches about 14 rad/s, and that is the real case for nine cells.**
- Value: one young man let go from a forward lean of 32% of body weight. His knee stretched at about 800°/s (14 rad/s) as its torque passed through zero and turned to braking. The hardest pushing at speed was about 400 W at 650°/s: 11.3 rad/s and 35 N·m, or 21 N·m scaled by 43.5 / 71.3.
- Source: Madigan 2006, *Journal of Applied Biomechanics* 22:186–193, Figs. 1 and 3, pp. 189 and 191 ([open copy](https://stacks.cdc.gov/view/cdc/185808/cdc_185808_DS1.pdf)). Mean mass 71.3 kg, p. 187.
- By hand, bad day, zero joint torque: friction and iron drag need about 4 A. Eight cells give 199 / 15 = 13.3 rad/s, nine 224 / 15 = 14.9.
- 14 rad/s needs 23.2 V at the drive: 2.90 V a cell on eight. With the × 1.13 leg-length factor it is 15.8 rad/s and 26.2 V: 3.27 V a cell on eight, 2.91 on nine. Then neither count passes near empty.
- Type: measured on one person, eye-read, scaled by us. Confidence: medium for the speed, low for our robot needing it. Falling 5% short means a slightly slower foot, not a stop.
- Affects: `battery-VERDICT.md`, `LEGRATIO.md`.

**2. At high current the ninth cell gives almost nothing, because the drive limits power.**
- Value: the x1 allows 2,000 W up to 36 V, falling to 1,000 W at 44 V, both scaled by PWM rate / 30 kHz. At 20 kHz that is 1,333 W. At 80 A it leaves 1,333 / (1.5 × 80) = 11.1 V, below what nine cells offer.
- At 60 A the limit is 1,333 / 90 = 14.8 V. A supply of 29.2 V already gives that: 3.24 V a cell on nine, 3.64 on eight. Above it, nine add no speed.
- A full nine-cell pack (37.8 V) is limited to 1,183 W. By hand, bad day, 60 A: about 12.8 rad/s on nine, 14.9 on eight. **Full, nine is slower.**
- Source: `vendor/moteus/fw/moteus_hw.cc:573-580`, `bldc_servo.cc:330, 1031-1046`, `bldc_servo_control.h:1105-1123`. The maker's `docs/reference/hardware.md` table agrees: 1000 W and 500 W at 15 kHz.
- Type: code reading plus estimate. Confidence: high for the limit, medium for the speeds.
- Affects: `battery-VERDICT.md`, `PACKAGE.md`.

**3. The ninth cell equals a slightly earlier "empty" on eight.**
- Value: 24.80 V / 8 = 3.10 V a cell under load, against 2.755. Eight cells that stop hard moves at 3.10 V match nine run to the end.
- Source: arithmetic. The project's `library/battery/SECOND-2.md` argues the same for wiring, and puts a 3.2 V stop at roughly 7 to 15% of the charge.
- Type: estimate. Confidence: high for the volts, low for the lost charge. Affects: `battery-VERDICT.md`.

**4. A simulated G1 is the other published case for nine cells.**
- Value: highest torque near each speed, hip pitch and knee pooled. Fast walk: about 95 N·m at 4 rad/s, 47 at 12, 15 at 16.6. Stairs up: 104 at 8, 45 at 12. Jump: 133 at 8, 127 at 12.
- Stated peaks: 103 N·m and 16.6 rad/s walking, 109 and 14.3 on stairs, 139 and 20.1 jumping.
- Source: [arXiv 2609.22795](https://arxiv.org/pdf/2609.22795), section II-A and Fig. 3, p. 2.
- Type: simulation by others. Confidence: medium for the plot, low as our requirement. Walking speed is not given there, and hip and knee cannot be told apart.
- **Scaled to us it gets worse.** The G1 is about 35 kg with a 0.6 m leg ([Unitree](https://www.unitree.com/g1)). Torque × (43.5 / 35) × (0.70 / 0.60) = × 1.45, speed × 0.93. So 47 at 12 becomes 68 N·m at 11.1 rad/s. On expected values nine cells pass by 9% and eight miss by 5%. On a bad day neither has the torque.
- Affects: `LEGRATIO.md`.

**5. No single ratio lets this motor follow the whole G1 envelope.**
- Value: the G1 stair point is 104 N·m × 8 rad/s = 832 W at the joint. By hand our joint can give at most about 850 W expected and 630 W on a bad day, at its best ratio, near 72 A.
- For 100 N·m at 80 A on a bad day the ratio must be (100 × 1.238 + 1.2) / 5.45 = 23:1. Then 12 rad/s needs 275 rad/s at the motor. Nine cells give at most 228 with no load.
- Type: estimate. Confidence: high, since the gap is large. Affects: `LEGRATIO.md`. A dynamic robot needs a bigger motor or more volts, not a ninth cell.

**6. The hip and ankle need torque, not speed.**
- Value, × 43.5 kg: hip catching step 2.35 N·m/kg → 102 N·m. Hip 21° climb 1.85 → 80. Ankle fast walk 1.5 → 65. Our bad-day limit in motion is about 63 at 80 A.
- 20:1 would give about 83 N·m on a bad day, at about 7 to 9 rad/s. That covers the climb, not the catching step.
- Source: Grimmer 2020, Fig. 4, p. 9. The paper itself recommends 2.4, 1.5 and 1.9 N·m/kg for hip, knee and ankle (section 4.3).
- Type: measured on people, scaled by us. Confidence: medium. Affects: `LEGRATIO.md`, `PACKAGE.md`, which use one "heavy joint" for all.

**7. The 60 A setting blocks our own fast crouch on a bad day.**
- Value: 53.6 N·m at 3.75 rad/s. Motor torque needed: (53.6 × 1.238 + 1.22) / 15 + 0.19 = 4.69 N·m. A 10% weak motor needs 67 A for that. At 60 A it gives about 48 N·m.
- Source: `studies/robotpack/results/gear.json`; `PACKAGE.md` line 136.
- Type: our simulation plus estimate. Confidence: medium. The walk also touched 60 A (`STEPPING.md` line 209).

**8. Going down is easier than going up.**
- Value: when the load drives the motor, resistance helps instead of hurting. At 60 A on eight cells: (0.109 + 0.633) / 0.0032 = 232 rad/s, or 15.4 rad/s at the joint, against 10.9 pushing. Friction also carries part of the load.
- So stairs down, where human knee power is about 4 W/kg of braking (Grimmer 2020, Fig. 8), is not the speed limit. It is a job for the clamp.
- Type: estimate. Confidence: medium. Affects: `REGEN.md`.

**9. Published legs are built faster than ours.**

| Robot | Knee ratio | Torque, N·m | Top speed, rad/s | Source |
|---|---:|---:|---:|---|
| HECTOR, 16 kg | 14.1 | 51.9 | 13.6 | [arXiv 2312.11868](https://arxiv.org/html/2312.11868), Table 2 |
| Duke Humanoid, 30 kg | 18 | 72 rated | 20 | [arXiv 2409.19795](https://arxiv.org/html/2409.19795v2), section III-A |
| Unitree G1, 35 kg | 22.5* | 139 | 20 | [maker's robot file](https://raw.githubusercontent.com/unitreerobotics/unitree_ros/master/robots/g1_description/g1_29dof.urdf) |
| MIT Humanoid, 21 kg | 12 | 136 | 22.5 at 60 V | [arXiv 2104.09025](https://ar5iv.labs.arxiv.org/html/2104.09025), Table I |
| Ours, empty pack, no load | 15 | 81 at 80 A, standing | 13.5 on 8, 15.2 on 9 | this page |

- \* 22.5 comes from the maker's [actuator file](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_lab/main/source/unitree_rl_lab/unitree_rl_lab/assets/robots/unitree_actuators.py) (4.5 × 5.0). That it is the knee is our inference.
- Type: maker's or authors' specification, not logs. Confidence: medium. The voltages differ, and ours is the empty-pack figure.
- **This counts against our advice for a dynamic robot.** Only HECTOR's knee is as slow as ours.

## Contradictions with our pages

| File, line | It says | What we found |
|---|---|---|
| `library/debates/battery-VERDICT.md` 3 | Eight is better if real legs stay below about 9 rad/s | The test must use torque and speed together. A mild catching step reaches 9.6 rad/s and still fits eight cells, because its torque is low. A hard one reaches 14 and does not, near empty |
| `library/debates/battery-VERDICT.md` 12 | Nine have 8.7% to spare | Right near an empty pack. Above about 29 V nine add no speed at 60 A (finding 2) |
| `topics/LEGRATIO.md` 46 | 15:1 cannot run on 8 cells on a bad day | True for the example job only. Human walking, stairs and standing up pass |
| `topics/LEGRATIO.md` 51 | 12:1 cannot reach the crouch's 54 N·m on a bad day | Agreed. But 15:1 cannot either at the 60 A setting |
| `topics/LEGRATIO.md` 78 | The robot's knee turns at under 4 rad/s | True for the crouch only. Human knees reach 6.5 in a slow walk |
| `topics/ROBOTPACK.md` 167 | The leg never reaches 12 rad/s in a normal move | Agrees with human walking and stairs. A hard catching step and the simulated G1 fast walk do reach it |
| `topics/PACKAGE.md` 136 | 60 A is just above the bad-day burst | Above the example's 56.7 A, below the crouch's 67 A |

## What remains unknown

- **Our own walking and recovery speeds.** I found no stored joint speeds in the walking or recovery results, by searching their field names.
- **Measured knee torque with speed, from a real walking robot of our size.** Five web searches for robot data found none. One 45 kg robot (BHR8-J1) has it for a jump only: 286 N·m and 15.5 rad/s peaks, not at the same instant. Duke plots speed and torque separately.
- **Real torque of an M8325s at 60 to 80 A.** With the small U8's loss, every torque limit here falls by over 20%.
- **Heat.** This page checks speed and short torque only. Standing in a crouch is a separate limit.
- **Friction of the REV gear.** Doubled friction is a guess at a bad day.
- **Whether the human lift and jump figures are for one leg or two.** The paper's text did not settle it for me.
- **Whether a 20:1 set of bought stages is strong enough.** Not checked.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**1. Log torque and speed together**
- Question: which pairs do our own walk, crouch, catching step and landing ask of each leg joint?
- Why: it decides eight or nine cells.
- Method: rerun one stored robot per task. Save torque, speed and current for each heavy joint every 1 ms. Plot them on the table above.
- Expected by hand: the knee stays under about 8 rad/s and near 50 to 73 N·m. A knee swinging 1 rad in a 0.4 s half-sine peaks at 1 × π / (2 × 0.4) = 3.9 rad/s.
- Would change our minds: any needed point above 35 N·m and 11 rad/s, or above 13 rad/s at any torque. Then keep nine.
- Load: heavy. Priority: high.

**2. Eight cells in the drive's own code**
- Question: does the x1 reach these speeds with eight and nine cells, near empty and full?
- Why: the power limit makes nine slower on a full pack, on paper.
- Method: vendor code on the simulated joint. 60 A order at 22.0, 24.8, 33.6 and 37.8 V. Record the speed where torque starts to fall.
- Expected by hand, bad day: 10.3, 12.0, 14.9 and 12.8 rad/s.
- Would change our minds: any figure off by more than 10%.
- Load: light to heavy, one joint. Priority: high.

**3. Raise the current limit to 70 A**
- Question: does the bad-day fast crouch then finish at 15:1, on both cell counts?
- Why: 60 A is about 10% short.
- Method: repeat the stored bad-day crouch at 60 and 70 A.
- Expected by hand: 70 A gives about 55 N·m against 53.6. Barely enough.
- Would change our minds: no change in falls, which would point to gear stiffness.
- Load: heavy. Priority: medium.

**4. 20:1 at hip pitch and ankle**
- Question: does more ratio there cost more in landings than it gains in torque?
- Method: landing model and walk with 15:1 knees and 20:1 at hip pitch and ankle.
- Expected by hand: torque up by a third, rotor inertia at the joint up by (20 / 15)² = 1.78.
- Would change our minds: landing torque through the gear above its rating.
- Load: heavy. Priority: medium.

**5. Torque against current, one clamped motor**
- Question: how much torque is lost at 60 and 80 A?
- Why: every torque limit here rests on an estimate.
- Method: the clamped test already asked for in `LEGRATIO.md`, nobody near the shaft.
- Expected by hand: 4.72 N·m at 60 A, 6.06 at 80 A.
- Would change our minds: under 4.3 N·m at 60 A.
- Load: hardware. Priority: high.

## Sources

**Opened**
- Madigan 2006, PDF pp. 188 to 192: figures read by eye.
- Grimmer 2020, PDF pp. 7 to 12 and Table 2: figures read by eye. Its data appendix (a ZIP) was not opened.
- arXiv 2609.22795, PDF pp. 2 and 3, and a text search of the rest.
- ODrive motor page: M8325s row. No torque-speed graph is given for this motor.
- Unitree G1 product page, robot file, and actuator file: read through a page-reading tool.
- arXiv 2409.19795, 2312.11868, 2407.21781, 2104.09025 and 2506.12314 (BHR8-J1): tables and text through the same tool, not the graphs. Berkeley Humanoid (2407.21781) lists 81.1 N·m and 27.9 rad/s at 48 V for its largest actuator. It has no walking log.
- arXiv 2511.06796, first third: human torque values for a 75 kg person, no usable torque and speed pairs.
- arXiv 2108.12307 (web version): a human data set with joint angles and moments. The article prints no peak speeds.
- moteus source and hardware page, at the lines given.
- Project pages and models: `LEGRATIO`, `ROBOTPACK`, `battery-VERDICT`, `library/battery/SECOND-2.md` lines 1 to 60, `legratio/points.csv`, `gearing/front.py`, `package/sweep.py`, `robotpack/results/gear.json` in part. `PACKAGE` and `STEPPING` by search.

**Could not open**
- arXiv 0807.3223 (NAO robot, with a speed and torque envelope): not found at the address tried.
- arXiv 2611.29868 (Arcadian humanoid): file too large for the tool.
- Mentiplay 2018, *Gait & Posture* (human joint speeds from 0.4 to 1.6 m/s): only the summary was seen in search results. Not used.
