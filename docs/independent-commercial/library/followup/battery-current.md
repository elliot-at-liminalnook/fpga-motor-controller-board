# Battery current over time: 7 to 13 A in ordinary work, and perhaps 300 to 370 A if many joints peak together

Written 2026-12-23, corrected the same day after a [review](battery-current-REVIEW.md). Reading and hand arithmetic only. Nothing was built, run or measured by us. Project numbers are simulation or estimates.

## The answer

- **Ordinary work is small.** From a pack resting at 32.4 V, standing takes about 7 A, slow walking about 9 to 10 A and a fast squat about 28 A at its highest.
- **The largest motion our simulated robot finished needs about 44 A.** That is a hard kick of both legs with the trunk held.
- **The many-joint peak is a bound, not a prediction.** Eight heavy joints at peak would need about 300 A at mid charge and 320 A nearly empty. With every other joint it is about 360 to 370 A. Nobody has simulated or measured that, and its 0.2 s length is our assumption.
- **Cells: the number side by side depends on one open choice.** Take 8 strings of 9 cells (Molicel P42A, 72 cells, 1.1 kWh, up to 5 kg of bare cells) if the robot must jump. Four to six strings cover every run we read. Buy neither yet.
- **Software must limit power by battery voltage with any of these packs.** Four strings at 32.4 V cannot supply eight joints at all: the voltage collapses.
- **Main fuse: JJN-200 stays the candidate** with 8 strings. JJN-100 fits only if software forbids the eight-joint peak.
- **Contactor: GV24 stays the candidate, but its margin is thin.** A sudden short on 8 strings is about 2,850 A against a 3,000 A limit. It needs the fuse in front of it. Ten strings pass the limit.
- **Clamp: keep 1.0 Ω and at least 154 J on each branch of two heavy joints.** The clamp protects the drives, not the cells (finding 8).

**We found no published battery measurement of a squat, a push or a many-joint peak in a robot like ours.** Those rows rest on our simulation and on one jumping robot.

## Terms

- **Hotel load:** power used whether or not the robot moves: computer, drive electronics, fans and brake coils.
- **RMS current:** the steady current that would heat a wire or fuse as much.
- **Resting voltage:** battery voltage with no load. It sags under load.
- **String:** nine cells in series. Strings sit side by side to share current.
- **Fast and slow resistance:** a cell resists less in the first moments of a load (10 mΩ at 1 kHz) than after a second (16 mΩ). Both are typical values from the P42A sheet, p. 1.

## Current by activity

Hotel load is set at 200 W (hand sum A). There are two cases:

- **Mid charge:** eight strings that *rest* at 32.4 V, 3.6 V a cell. The sag through 20 mΩ is included (hand sum G).
- **Nearly empty:** 24.55 V *at the drives* under load, the least that lets a heavy joint reach its peak at 15:1 ([battery report](../battery/REPORT.md), finding 1).

| Activity | Motors, W | With hotel, W | Mid charge, A | Nearly empty, A | Lasts | Basis |
|---|---:|---:|---:|---:|---|---|
| Standing | 17 | 217 | 6.7 | 8.8 | hours | Our simulation, 14:1 |
| Holding a deep crouch | 96 | 296 | 9.2 | 12.1 | minutes | Our simulation, 14:1 |
| Slow walk, average | 80 to 118 | 280 to 318 | 8.7 to 9.9 | 11.4 to 13.0 | hours | Our simulation, 15:1 and 12:1 |
| Slow walk, highest | 195 to 290 | 395 to 490 | 12 to 15 | 16 to 20 | instants | The same |
| Highest single walking reading of another robot | 1,444 in all | 1,444 | 46 | 59 | one sample | Measured, scaled by weight (finding 2) |
| Squat, 0.5 s each way, highest | 700 | 900 | 28 | 37 | about 0.1 s | Our simulation, 14:1 |
| Both legs kick in 0.35 s, trunk held, highest | 1,189 | 1,389 | 44 | 57 | not stored | Our simulation, 14:1. Finished |
| The same in 0.3 s, highest before it was stopped | 1,560 | 1,760 | 56 | 72 | not stored | Our simulation, 14:1. Stopped for overspeed |
| Push while standing still | 79 | 279 | 8.7 | 11 | under 1 s | Our simulation. The robot may not step |
| Push answered by a hard step, two heavy joints | 1,912 | 2,112 | 68 | 86 | 0.2 s assumed | Hand bound |
| Eight heavy joints at peak | 7,648 | 7,848 | 296 | 320 | 0.2 s assumed | Hand bound |
| All 24 joints and the fingers at peak | 8,893 | 9,093 | 361 | 370 | 0.2 s assumed | Hand bound |
| Braking, hardest motion that finished | -303 | about -100 | -3 | not run | tens of ms | Our simulation, full pack |
| Braking, every branch at its bound | -5,860 | -5,660 | about -139 at 40.8 V | not worked out | 40 ms | Hand bound |

### One example minute, mid charge

| Time | What happens | Current |
|---|---|---:|
| 0 to 20 s | Stand | 7 A |
| 20 to 40 s | Walk | 9 to 10 A, tops of 15 A |
| 40.0 to 41.3 s | Squat and rise, 0.5 s each way | up to 28 A, briefly back towards zero while lowering |
| 41.3 to 50 s | Stand | 7 A |
| 50.0 to 50.2 s | Pushed, one hard step | up to 68 A |
| 50.2 to 60 s | Walk | 9 to 10 A |

The average is about 8.4 A. The highest is about eight times that.

## Hand sums

**A. Hotel load, 200 W.**
- Computer and communications: about 80 W in WANDERER (finding 3).
- Eight heavy brakes held open: 8 × 6.7 W = 54 W ([HOLDARM](../../topics/HOLDARM.md), from mayr's catalogue).
- Sixteen arm brakes: 16 × 6.7 = 107 W at most, if as hungry as the heavy ones. We guess half, 54 W.
- Fans: about 12 W, a guess.
- Sum: 80 + 54 + 54 + 12 = 200 W. Range 130 to 300 W. **Held-open brakes may be half of it.**

**B. Squat, as a check on the simulation.**
- The hip drops 0.70 m × (cos 0.2 − cos 0.7) = 0.70 × (0.980 − 0.765) = 0.151 m.
- About 40 kg moves: 40 × 9.81 × 0.151 = 59 J. Over 0.5 s that is 118 W, and about 1.9 times that at mid-stroke: 222 W.
- With 80% of motor work reaching the body: 222 / 0.8 = 278 W.
- Winding heat in two knees at 61 A: 2 × 1.5 × 0.024 Ω × 61² = 268 W.
- Total 546 W. The simulation gives 18.7 A × 37.5 V = 700 W, and 29.3 A × 23.9 V = 700 W on an empty pack.
- The hand sum is 22% low. It leaves out hip and ankle winding heat and switching loss, and the knee's highest current may not fall at mid-stroke.

**C. Eight joints, 24.55 V at the drives.**
- One heavy joint: 956 W on a bad day. 956 / 24.55 V = 38.9 A.
- Eight: 311 A. Hotel: 200 / 24.55 = 8.1 A. Together 320 A (rounded).
- Arms and fingers: 2 × 23 A + 4.2 A = 50 A ([SHORT](../../topics/SHORT.md)). Total 370 A.
- The [fuse page](../battery/fuses.md)'s 358 A is the same sum without the hotel load, with rounded branches.

**D. Resting voltage a peak needs.** Voltage needed = 24.55 V + current × resistance. Resistance = 9 × 16 mΩ / strings + 2 mΩ for fuse, contactor and shared wire. The 2 mΩ is a guess.

Example, eight strings: 144 / 8 + 2 = 20 mΩ. 320 A × 0.020 Ω = 6.4 V. 24.55 + 6.4 = 30.95 V, or 3.44 V a cell.

**E. RMS current for the fuse.** One eight-joint burst of 0.2 s every 3 s, with 13 A in between: √(320² × 0.2 / 3 + 13²) = √(6,827 + 169) = 84 A. **The rhythm is invented.** It is a harsh example, not a forecast.

**F. Braking bound.** A branch returns 1,465 W at 15:1. Four branches: 5,860 W. Less 200 W of hotel load: 5,660 W. At 40.8 V that is 139 A.

**G. Current from a sagging pack.** A drive that needs a fixed power draws more current as the voltage falls. For resting voltage E, resistance R and power P, the current is [E − √(E² − 4RP)] / 2R.
- Eight joints, eight strings: √(32.4² − 4 × 0.020 × 7,848) = √422 = 20.5 V. (32.4 − 20.5) / 0.040 = 296 A, at 26.5 V.
- All joints: √(1,050 − 727) = 18.0 V. (32.4 − 18.0) / 0.040 = 361 A, at 25.2 V.
- Two joints: 68 A. Loads under 500 W hardly change.
- **Four strings, 38 mΩ:** 4 × 0.038 × 7,848 = 1,193, more than 32.4² = 1,050. There is no answer, so the supply collapses. The most this pack can give at rest 32.4 V is 1,050 / (4 × 0.038) = 6.9 kW, and heavy joints lose their peak well before that.

**H. Current in a sudden short, full pack.** This uses the fast resistance: 90 mΩ / strings + 2 mΩ.
- Four strings: 24.5 mΩ, 1,540 A. Six: 17 mΩ, 2,220 A. **Eight: 13.25 mΩ, 2,850 A.** Ten: 11 mΩ, 3,440 A.

## Sizes, with margins

### Cells

| P42A strings | Slow resistance with wiring | Rest needed for two joints, 86 A | Rest needed for eight, 320 A | Amps a cell at 320 A | Energy | Run time at 300 W, using 80% |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 38 mΩ | 27.8 V, 3.09 a cell | 36.7 V, 4.08 a cell | 80 | 558 Wh | 1.5 h |
| 6 | 26 mΩ | 26.8 V, 2.98 | 32.9 V, 3.65 | 53 | 837 Wh | 2.2 h |
| 8 | 20 mΩ | 26.3 V, 2.92 | 31.0 V, 3.44 | 40 | 1,116 Wh | 3.0 h |
| 10 | 16.4 mΩ | 26.0 V, 2.88 | 29.8 V, 3.31 | 32 | 1,395 Wh | 3.7 h |

- **Voltage is the real reason for eight strings.** They allow eight joints down to 3.44 V a cell. Six stop at 3.65 V.
- **Cell current is not a clear reason.** The sheet's 45 A is a *continuous* figure. It gives no limit for 0.2 s. So 53 A for 0.2 s is unproven, not forbidden.
- **Whether eight joints ever peak together is unknown.** The hardest run that finished is about 1.2 kW of motor power, less than two joints at peak (1.9 kW).
- **No sensible pack gives the eight-joint peak when nearly empty.** At 2.9 V a cell at rest only 26.1 − 24.55 = 1.55 V may be lost. 1.55 / 320 A = 4.8 mΩ, and wiring takes 2 mΩ. The cells get 2.8 mΩ: 144 / 2.8 = **about 51 strings**, or 460 cells and 32 kg.
- **So limit power by resting voltage.** With eight strings: full power above 3.55 V a cell, eight joints down to 3.44 V, two joints down to 2.92 V.
- Cold and ageing raise resistance. We did not include either, so treat these voltages as the best case.
- **The 5 kg is bare cells at the sheet's 70 g limit.** Case, links and protection board add to it. We have not checked that the pack fits the robot model's trunk weight.

### Main fuse

Times are read by eye from the average curve in Eaton Technical Data 1025, p. 3, to about ±15% in current. Below 10 ms we hold current squared times time constant.

| Check | JJN-100 | JJN-200 |
|---|---|---|
| Two joints, 86 A | Melts at 145 A in 300 s. Margin 1.7 | Ample |
| Everything, 370 A for 0.2 s | Melts in about 0.3 to 0.5 s. **Too close**: the curve is steep there | Melts in about 30 to 50 s. Uses about 1% |
| Hard work, 84 A RMS, with Mersen's 1.25 rule: 105 A | **Fails** | Margin 1.9 |
| Short, 8 strings, full: 1,890 A slow, 2,850 A fast | 1 ms or less | about 4 ms, or 2 ms |
| Short, 8 strings, nearly empty, slow: 26.1 / 20 mΩ = 1,305 A | about 2 ms | about 9 ms |
| Short, 4 strings, nearly empty, slow: 26.1 / 38 mΩ = 687 A | under 10 ms | **about 0.5 to 1 s, slow** |

- **Pair them:** eight strings with JJN-200, or four strings with JJN-100 and a two-joint power limit. Do not pair four strings with JJN-200.
- **There is a gap.** Between about 400 and 700 A a JJN-200 takes from about half a second to tens of seconds. A current sensor and the contactor must cover it. Our proposal is to open at 450 A lasting 20 ms: 1.2 times the 370 A peak. It is not simulated.
- The sheet lists JJN-125, 150 and 175, but draws no curve for them. One of them may fit better.

### Contactor

| Check | Need | GV24 sheet | Margin |
|---|---:|---:|---:|
| Carry, hard work | 84 A RMS | 350 A with 2/0 cable | 4.2 |
| Break a full-pack short, 8 strings, slow resistance | 1,890 A | 3,000 A at 400 V, once | 1.6 |
| **The same, fast resistance** | **2,850 A** | 3,000 A | **1.05** |
| 6 strings, fast resistance | 2,220 A | 3,000 A | 1.35 |
| 10 strings, fast resistance | 3,440 A | 3,000 A | **over** |

- **Size by the fast figure.** A sudden short starts nearer to it ([fuses](../battery/fuses.md), Terms and finding 2). Wiring inductance, which we left out, would lower the first peak.
- **The contactor depends on the fuse in every case.** At 2,850 A a JJN-200 melts in 15,100 / 2,850² = 1.9 ms. The contactor may need up to 12 ms to let go.
- The sheet states no breaking current at 37.8 V. It gives best breaking only for current from A1 to A2, and asks buyers to confirm the other direction.

### Clamp, one for each branch of two heavy and two arm joints

| Check | Need | 1.0 Ω, TE HSC100 | Margin |
|---|---:|---:|---:|
| Power, bound | 1,465 W | 40.8² / 1.0 = 1,665 W | 1.14 |
| Power, bound, worst parts | 1,465 W | 1,554 W | 1.06 |
| Energy, one clamp takes a full stop | 154 J | about 360 J, graph read by eye | 2.3 |
| Energy, hardest simulated kick with the battery cut, one clamp | 17.4 J | about 360 J | 21 |
| The same kick, all four clamps' energy put into one | 24 J | about 360 J | 15 |
| Energy, whole robot sinks 0.3 m and all of it returns | 43.5 × 9.81 × 0.3 = 128 J | about 360 J | 2.8 |

A clamp is either off or taking about V² / R. Our runs log up to 1,682 W in one clamp for that reason. So energy is the useful test for real motions, and power only for the bound.

## Findings

**1. Stored results already hold whole-pack current. The battery pages say there is none.**
- *Value,* battery current, lowest and highest, motors only: standing 0.4 to 0.5 A; crouch 1.0 s each way −1.0 to 8.9 A; 0.5 s −3.3 to 18.7 A; the same on an empty pack −5.0 to 29.3 A; both legs kicked in 0.35 s −8.0 to 31.7 A. The strongest return in any file of that folder is −8.5 A (`units-2.json`).
- *The highest value, 41.6 A, comes from a kick that did not finish.* Our joint watcher stopped both legs for overspeed at 0.323 s. The twin run cut the battery instead. So 41.6 A is not the peak of a completed kick, which could be higher.
- *Conditions:* 43.5 kg, 14:1. Switching ripple, iron loss and electronics are left out.
- *Source:* `studies/robotpack/results/ground.json`, `swing.json`, fields `battery_a`, `plan_done`, `stops`; field meaning in `runs.py`, function `report`.
- *Type:* our simulation. *Confidence:* medium. Hand sum B agrees within 22%.
- *Affects:* [fuses](../battery/fuses.md) finding 6, first experiment card of the battery report.

**2. A 30.7 kg wheel-legged humanoid stood on 74 W and stepped on 128 to 173 W. Its true stepping speed is unclear.**
- *Value:* standing 74 W for 5 minutes. Stepping on its feet at commanded speeds of 0.4, 0.6 and 1.0 m/s: 133, 128 and 173 W on average. Highest readings 1,019, 195 and 467 W.
- *The table disagrees with itself.* Average power divided by the printed energy per metre gives the speed at which both would be true:

| Commanded, m/s | On its feet | On wheels |
|---:|---:|---:|
| 0.4 | 133.3 / (8,505 / 16) = 0.25 | 111.3 / (4,480 / 16) = 0.40 |
| 0.6 | 127.6 / (4,926 / 16) = 0.41 | 117.3 / (3,074 / 16) = 0.61 |
| 1.0 | 173.1 / (8,142 / 16) = 0.34 | 122.8 / (1,741 / 16) = 1.13 |

- *What that shows:* the wheeled rows fit and used the same path and round trips. So turning and stopping alone do not explain the mismatch. The simplest reading is that the robot stepped much slower than commanded. The authors say accurate speed tracking was hard. *Against our reading:* they also say the reported average speeds come from measured speeds. We found no separate table of those, so the cause stays our inference.
- *Scaled by weight to 43.5 kg (× 1.42):* 105 W standing, 181 to 245 W stepping slowly, 1,444 W for the highest reading. If the 1.0 m/s row really ran at 1.0 m/s, it would mean 8,142 J / 16 s = 509 W, or 721 W for us.
- *Source:* X2-N, [arXiv 2604.21541](https://arxiv.org/html/2604.21541), supplement section 3.2 and Tables 6 and 8. Voltage times current from the battery's own monitor.
- *Type:* measured; the speed check is ours. *Confidence:* high for the averages, high for the mismatch, low to medium for its cause. We read it through a page-reading tool. No sampling rate was found, so shorter peaks may be missed.
- *Affects:* `topics/STEPPING.md`, `topics/ROBOTPACK.md`.

**3. WANDERER walked for 90 minutes on 453 W, about 100 W of it overhead.**
- *Value:* 453 W average at 0.185 m/s. Overhead: 40 W computer, 40 W logic and communications, 10 W switching, 10 W arms. Without its spring supports its makers estimate 750 W for the legs.
- *Its sister STEPPR, without springs or battery weight:* 750 W at 0.15 m/s and 920 W at 0.3 m/s. Double speed cost 23% more leg power.
- *Scaled:* the slides give no mass. The cost of transport of 2.74 implies about 91 kg: 680 Wh × 3,600 / (2.74 × 9.81 × 1,001 m). That is 5.0 W/kg, or 217 W for our robot. Without springs: 850 W, or 406 W for ours. STEPPR's 920 W gives 440 W for ours, if it weighs the same, which is unverified.
- *Source:* Sandia, [SAND2015-4290PE](https://www.osti.gov/servlets/purl/1256247), slides 2, 4, 5 and 7.
- *Type:* measured for 453, 750 (STEPPR) and 920 W, makers' estimate for the split and for WANDERER without springs. *Confidence:* high for the average, medium for scaling.
- *Affects:* the hotel load, which the whole-robot supply runs leave out (`topics/ROBOTPACK.md`, limits).

**4. A Unitree G1 draws 135 W at rest.**
- *Value:* 135 W for the whole robot, from its battery monitor at about 1 Hz. The experiments used a safety harness and crane, so its legs may not have carried full weight.
- *An oddity:* a second sensor, said to leave out most leg and computer loads, still read 120 W. The paper does not explain what draws it.
- *Do not scale this by weight.* It is mostly electronics, which do not grow with weight.
- *Weak cross-check:* the maker claims about 2 hours from 9 Ah and 13 cells in series. Taking 46.8 V, 421 Wh / 2 h = 211 W for a robot of about 35 kg.
- *Source:* [arXiv 2606.15915](https://arxiv.org/pdf/2606.15915), section III-B and the experiment section. Runtime, mass and battery: [maker's page](https://www.unitree.com/g1). The 46.8 V comes from a search result we did not open.
- *Type:* measured at rest, vendor claim for runtime. *Confidence:* high for 135 W, low for the runtime figure.
- *Affects:* the standing row. It shows our 217 W is of the right size. It does not prove the 200 W hotel load.

**5. Slow walking is cheap in two measured robots. Fast walking is not settled.**
- *Value, scaled to 43.5 kg:* WANDERER 217 W, X2-N 181 to 245 W, both slow. Without springs, 406 to 440 W. Our simulation gives 280 to 318 W with hotel load, but it is not independent evidence. The G1 runtime claim (262 W scaled) is weak.
- *Meaning:* plan on 300 W. Check slow walking at 450 W: 14 A mid charge. Until someone measures a true 1 m/s, check run time at 720 W as well: 23 A, and 1,116 Wh × 0.8 / 720 W = 1.2 h instead of 3.0 h.
- *No fuse or contactor changes.* Both figures are far below the peaks.
- *Type:* estimate from measurements. *Confidence:* medium for slow, low for fast. Weight scaling is crude, and gait and gearing differ.
- *Affects:* `topics/STEPPING.md`. Its 118 W is motors only.

**6. One jumping robot shows that kilowatt bursts of a quarter second are real.**
- *Value:* a 23.5 kg robot drew a 4.5 kW peak within a 0.25 s spike while jumping onto a 1 m table. Its pack, 58.8 V at most, sagged by up to 20 V.
- *Scaling is not proof.* By weight 4.5 kW becomes 8.3 kW for ours, close to our 7.8 kW for eight joints. That is a coincidence: jump height, gearing and joint count all differ.
- *Second lesson:* its makers had to raise the battery protection limit from 4,640 W for 23 ms to 7,356 W for 80 ms.
- *Source:* Ultra Mobility Vehicle, [arXiv 2602.22118](https://arxiv.org/html/2602.22118), "Electronics".
- *Type:* measured by the authors. *Confidence:* high for their figures, low as a size for our robot.
- *Affects:* `topics/PACKAGE.md`. A robot that only walks and squats need not be sized for this. That is a choice of aim.

**7. A bought battery's protection may trip on our peak.**
- *Value:* protection trips on current and time together. That robot's raised limit is 7,356 W, about 125 A at 58.8 V, for 80 ms. Our bound is 300 to 370 A for 0.2 s: more current for longer. In watts the two are similar.
- *Source:* finding 6 and hand sums C and G. *Type:* estimate. *Confidence:* medium. No pack is chosen.
- *Affects:* the order of parts in `topics/STOPBOARD.md`. Ask any pack seller for trip current against time.

**8. With a stiff pack the clamps may never switch on, and the cells take the braking current.**
- *Value:* full eight-string pack, every branch at its bound: 37.8 V + 139 A × 20 mΩ = 40.6 V. The clamp starts at 40.4 to 41.2 V. Each cell would then get 17 A, against 4.2 A standard charge in the P42A sheet.
- *Cell voltage:* 37.8 + 139 × 0.018 = 40.3 V, or **4.48 V a cell**, above the 4.2 V charge limit. TI's example protection stops charging above 4.30 V after 500 ms, and above 8 A after 160 ms. A 40 ms stop ends before either, so that example would not step in.
- *Real motion:* −8.5 A is 1.1 A a cell, a quarter of the standard charge current.
- *Meaning:* the clamp protects the drives when the battery is cut off. Protect the cells by charging to about 3.95 V, and by limiting braking when the pack is full, cold or hot.
- *Source:* hand sums D and F; clamp thresholds in `joint/outside/data.py`; [P42A sheet](https://www.rcscomponents.kiev.ua/datasheets/INR21700P42A-V4-80092.pdf) p. 1; TI BQ76952 sheet SLUSE13B, p. 68, stored copy. *Type:* estimate. *Confidence:* medium. The sheet gives no limit for pulses under a second.
- *Affects:* `topics/REGEN.md`, `topics/PACKAGE.md`.

**9. Our push result says little about battery size.**
- *Value:* at most 2.1 A in the runs we read, because the simulated robot only stands stiffly and falls beyond 6 to 10 N·s.
- *Source:* `studies/robotpack/results/push-0.json` to `push-3.json`. *Type:* our simulation. *Confidence:* high for what it shows, low as a guide to a robot that steps.
- *Affects:* the push row, which therefore uses two joints at peak.

**10. Two published walking costs cannot be used for battery size.**
- *Value:* Duke Humanoid, 30 kg, 0.77 and 1.13 at 0.3 m/s; Unitree G1, 0.41 to 0.62. Both count joint work, not battery power.
- *Source:* [arXiv 2409.19795](https://arxiv.org/pdf/2409.19795), "Energy Efficiency"; [arXiv 2609.35935](https://arxiv.org/pdf/2609.35935), equation 18, Table VIII and its note.
- *Type:* calculated from logged joint data. *Confidence:* high that they leave out heat and electronics. *Affects:* nothing. Listed so nobody uses them by mistake.

## What would change our mind

- **The robot never needs to jump.** Then four to six strings with a two-joint power limit are lighter, and four strings can use a JJN-100.
- **Stepping out of a push needs six or more joints at peak.** Then eight strings are needed even without jumping.
- **Eight-joint bursts last over 0.5 s, or RMS passes 160 A.** Then JJN-200 is too small.
- **Hotel load over 300 W.** Then standing, not walking, decides run time.
- **Measured pack resistance over 26 mΩ with eight strings.** Then the eight-joint limit moves above 3.65 V a cell.
- **A recorded motion returns over 34 A.** That is eight strings at the standard charge current.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| How many joints peak at the same instant in stored motions, and what is the current over time? | We have only lowest and highest. Decides 4, 6 or 8 strings | Rerun crouch, kick and walk at 15:1 with 20, 26 and 38 mΩ packs. Save battery current and each joint's watts every 1 ms. Add 200 W. Let the 0.3 s kick finish with the watcher off | Squat 28 A, walk 9 to 10 A, RMS under 15 A, motors under 2 kW in all | Over 4 kW, or RMS over 40 A | Heavy | 1 |
| How many heavy joints peak together when the robot steps out of a push? | Decides 4 or 8 strings | Stepping controller, pushes of 10 to 40 N·s, count joints over 80% of peak | Two to four, 86 to 160 A | Six or more | Heavy | 1 |
| Does the supply collapse with four strings? | Sag feeds on itself when drives need fixed power | Supply model, 32.4 V at rest, 38 mΩ, ramp the load | Collapse at 6.9 kW | Collapse below 4 kW | Light | 2 |
| Does a power limit by resting voltage keep the robot up? | Allows a smaller pack | Cap total power at 2.1 kW in the crouch and walk runs | No falls: they need under 1 kW | Any new fall | Heavy | 2 |
| What do the brakes and fans really draw? | May be half the hotel load | One brake, one fan, one idle drive on a bench supply, no motor turning | 6.7 W a heavy brake | Over 12 W a joint | Hardware | 2 |
| What is the pack's resistance, new, cold and aged? | Sets every voltage above | Pack maker's test, 1 s pulses, no robot | 18 mΩ at 23 °C | Over 26 mΩ | Hardware | 2 |
| Does the clamp stay off with a stiff pack? | Finding 8 | Supply model at 20 mΩ, all branches at the bound | 40.6 V, clamp at its threshold | Clamp takes over half | Light | 3 |

## Sources opened

- X2-N, arXiv 2604.21541, web version, read through a page tool, twice. The last fifth was only searched.
- WANDERER energy slides, SAND2015-4290PE, text read directly.
- Unitree G1 arm power model, arXiv 2606.15915, and G1 walking, arXiv 2609.35935, text searched and read in part.
- Duke Humanoid, arXiv 2409.19795, text searched and read in part.
- Ultra Mobility Vehicle, arXiv 2602.22118, web version, read through a page tool. The last part was not read.
- Unitree G1 maker's page, through a page tool.
- Stored copies: Molicel P42A sheet; Sensata GV24 sheet, pp. 1 and 2; Eaton Technical Data 1025, pp. 1 and 3; TI BQ76952 sheet, p. 68.
- Project: battery `REPORT.md`, parts of `fuses.md`, `cells.md` and `clamp.md`; parts of ROBOTPACK, STEPPING, SHORT, LATEST, REGEN; result files named above. TE resistor joules and Mersen's rule are taken from the battery pages, not reopened.

**Not read:** a 2025 MIT thesis on battery sag in the MIT Humanoid. The [record page](https://dspace.mit.edu/handle/1721.1/159094) opens, but the file was refused. It is the best lead for a measured pack. ANYbotics' battery slides also failed to load. Both could correct this page.

**Searches that found nothing:** measured battery watts for a full-size humanoid squat or jump; peak battery current of G1, Digit, Cassie, TOCABI, ARTEMIS, Mini Cheetah or ANYmal. Nine general web searches by three readers, 2026-12-23.

## Changed after review

**Corrected, reviewer right:**
- The "half full" column divided by 32.4 V at the drives. It now starts from a pack *resting* at 32.4 V: eight joints 296 A, not 242 A; everything 361 A, not 281 A. Four strings collapse there.
- "29 strings" forgot the 2 mΩ of wiring. It is about 51. The reviewer's 48 left out the hotel load.
- The contactor margin for a sudden short on eight strings is 1.05, not 1.6. Ten strings are over the limit.
- The clamp row "303 W, margin 5.5" is gone. Energy rows replace it: 17.4 J in one clamp, 24 J in all.
- JJN-200 at 687 A takes about 0.5 to 1 s, not 0.3 s. We read the curve again and got about 0.7 s.
- Eight strings is now "if the robot must jump". The 45 A cell figure is continuous, so it no longer rules out six strings.
- "Four independent sources" for cheap walking is now two measured slow robots. The G1's rest power is no longer scaled by weight.
- The title no longer presents 370 A for 0.2 s as a result. Finding 6 no longer treats weight scaling as proof. Finding 7 compares current and time. Finding 8 gives the cell voltage.

**Settled differently from the review:**
- *X2-N energy mismatch.* The reviewer guessed turning and stopping. The wheeled rows used the same path and agree with their commanded speeds, so that guess does not fit. Slower stepping than commanded fits better. We keep 720 W only as a run-time check for fast walking, and use 450 W for slow walking.
- *The 41.6 A kick.* Both earlier texts treated it as the peak of a kick. The stored file shows that our watcher stopped that run for overspeed. The largest finished motion is 31.7 A.
- *Strongest return.* It is −8.5 A, not −8.0 A, once all files of the folder are searched.
