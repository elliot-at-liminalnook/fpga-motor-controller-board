# Vote 2 on battery-current.md: keep the parts as candidates, buy no pack, and move the peak sums to 15:1

Written 2026-12-23 by reviewer 2 of 3, without opening the first review. Reading and hand arithmetic only. Nothing was run, built or measured. Project numbers are simulation or estimates.

**Result:** 3 upheld, 7 upheld with correction, 2 not upheld. No correction changes a part to buy today.

**The main correction.** The page takes 956 W a joint. That figure belongs to 14:1 gears, but our joint is 15:1.

- `studies/short/branch.py` (`JOB`, `draw`) uses gear 14 and 56.9 A. `studies/latest/near.json` gives 41.12 A × 23.25 V = 956 W from it.
- At 15:1 the peak is 56.7 A (`studies/legratio/points.csv:875`).
- Motor torque: 0.083 × 56.7 / (1 + (56.7 / 258)²) = 4.49 N·m.
- Shaft power: 4.49 × 15 × 12 rad/s = 808 W.
- Winding heat: 1.5 × 0.024 × 1.3 × 56.7² = 150 W.
- Supply power: (808 + 150) / 0.95 = **1,009 W, or 41.1 A at 24.55 V**.

| Peak at 24.55 V, with 8.1 A hotel load | Page | At 15:1 |
|---|---:|---:|
| Two heavy joints | 86 A | 90 A |
| Eight heavy joints | 320 A | **337 A** |
| Everything (arms and fingers 50 A) | 370 A | **387 A** |

## Votes

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| Cells: 8 strings if the robot must jump, 4 to 6 otherwise | Pack size | **Uphold with correction** | Conditional only. See A |
| Buy neither pack yet | Buying | **Uphold** | No finished run needs over two joints' power, and the pack resistance is a typical figure plus a guessed 2 mΩ |
| Four strings "collapse" with eight joints at 32.4 V | Pack size | **Uphold with correction** | They cannot supply the peak. "Collapse" is not shown. See B |
| Limit power by resting voltage | Software | **Uphold with correction** | Needed, but the stated voltages rise a little and the method is missing. See C |
| JJN-200 with 8 strings, JJN-100 with 4 strings and a two-joint limit | Main fuse | **Uphold with correction** | Pairing holds as a candidate. See D |
| Open at 450 A lasting 20 ms | New sensor and trip | **Not upheld** as a setting | The need is real, the number is not. See D |
| GV24, behind a fuse | Contactor | **Uphold** | Sheet p. 1: 3,000 A at 400 V for one cycle, 4,000 A for 20 ms. P. 2: lets go in 12 ms at most. 37.8 / 13.25 mΩ = 2,853 A |
| "Ten strings pass the limit" | Bars a larger pack | **Not upheld** as a hard bar | See E |
| Clamp 1.0 Ω and at least 154 J a branch | Resistor | **Uphold with correction** | 1.0 Ω holds. The energy should be about 165 J. See F |
| 8. Charge to about 3.95 V and limit braking when full, cold or hot | Charging, software | **Uphold with correction** | Needed for the bound, not for any stored motion. See G |
| 1. Largest finished motion needs 44 A | First test | **Uphold with correction** | Use 56 A at mid charge. See H |
| First experiment: battery current against time, counting joints at peak | Tested first | **Uphold** | The files hold only lowest and highest. This count decides the pack |

## Evidence

**A. Cells.** The P42A sheet p. 1 confirms 10 mΩ at 1 kHz, 16 mΩ at 10 A for 1 s, 45 A continuous, 15.5 Wh typical and 70 g at most. It gives no pulse limit.

| P42A strings | Resistance | Rest for two joints, 90 A | Rest for eight, 337 A | Most joints at once from 32.4 V |
|---:|---:|---:|---:|---:|
| 4 | 38 mΩ | 28.0 V, 3.11 a cell | 37.4 V, 4.15 | 4.8 |
| 6 | 26 mΩ | 26.9 V, 2.99 | 33.3 V, 3.70 | 7.1 |
| 8 | 20 mΩ | 26.4 V, 2.93 | 31.3 V, 3.48 | all 8 |

- Last column: current is (32.4 − 24.55) / resistance. Six strings: 302 A × 24.55 V = 7,412 W. Less 200 W, that is 7.1 joints of 1,009 W.
- **Six strings nearly do the eight-joint job at mid charge.** So eight strings rest on two unproven things: that eight joints peak together, and that they must do it below 3.70 V a cell.
- The public Molicel P45B sheet 1.2 gives 15 mΩ at DC. Changing cell would save almost nothing.
- The jumping robot is real: 23.5 kg, about 4.5 kW over 0.25 s, sag up to 20 V ([arXiv 2602.22118](https://arxiv.org/html/2602.22118), "Electronics", read through a page tool). It shows that such bursts happen. It does not size ours.

**B. Collapse.** 4 × 0.038 × (8 × 1,009 + 200) = 1,257, more than 32.4² = 1,050. So the fixed power cannot be delivered.

- But a drive is a fixed-power load only while it has voltage to spare. Below about 24.55 V it runs out of voltage, and the joint loses torque at speed.
- The moteus undervoltage fault is at 4.0 V (`fw/bldc_servo_control.h:1790`).
- So lost torque comes first. Whether the voltage then settles or keeps falling needs the page's own light simulation.

**C. Power limit.** With 15:1 watts and eight strings: everything needs 24.55 + 387 × 0.020 = 32.3 V, **3.59 V a cell** (page: 3.55). Eight joints need 3.48 V (page: 3.44). Two need 2.93 V.

- Resting voltage cannot be read under load. Software must estimate it: measured voltage + current × resistance.
- `servo.max_power_W` is a stored setting for one drive (`docs/reference/configuration.md:177`). It does not share a budget between eight.
- The live handle I found is register 0x025, maximum torque (`docs/protocol/registers.md:387`). The robot computer would have to set it for every joint.

**D. Main fuse.** I read Eaton 1025 p. 3 again by eye.

- JJN-200 melts at about 290 A in 300 s, 400 A in 20 s, 670 A in 1 s and 1,220 A in 10 ms. At 387 A it lasts roughly 25 to 30 s, so a 0.2 s peak uses about 1%.
- JJN-100 melts at about 340 A in 1 s and 390 A in 0.3 s. At 387 A for 0.2 s it is too close. The page is right.
- Four strings nearly empty give 687 A. A JJN-200 takes about 0.9 s there, a JJN-100 about 8 ms. **Do not pair four strings with a JJN-200.**
- The 84 A RMS load is invented, as the page says. At 15:1 it becomes 88 A. It cannot settle a size.
- **The uncovered gap is wider than stated.** The page names 400 to 700 A. Between 200 and 400 A the JJN-200 takes from 20 s to for ever, and a 450 A trip never acts. The main cable must carry that current, or a second, slower trip level is needed.
- 450 A is only 1.16 times the corrected 387 A peak. No sensor, tolerance or false-trip check stands behind it.

**E. Contactor and ten strings.** Ten strings give 37.8 / 11 mΩ = 3,436 A.

- A JJN-200 melts there in about 15,100 / 3,436² = 1.3 ms. That is before a contactor told to open by the same fault is likely to part.
- The current is also below the 4,000 A, 20 ms figure for closed contacts.
- If the contactor takes its full 12 ms, it only has to break what the fuse leaves: below √(15,100 / 0.012) = about 1,120 A.
- What remains is a contactor that happens to open during the first 1 to 2 ms. The sheet gives no shortest release time. So the 1.05 margin matters only in that case, for eight strings as for ten.
- These are melting times. Eaton prints no DC clearing time, so arcing adds an unknown amount.

**F. Clamp.** 40.8² / 1.0 = 1,665 W against 1,465 W is a margin of 1.14. Worst parts: 40.4² / 1.05 = 1,554 W, margin 1.06. Both repeat.

- The 154 J is a 14:1 figure. At 15:1 the inertia at the motor is 0.18 / 225 + 5.43 × 10⁻⁴ = 1.343 × 10⁻³ kg·m². At 180 rad/s that holds 21.8 J.
- A gentle 15 A stop lasts 195 ms and burns about 1.8 J in the winding. So 20.0 J returns a joint, 160 J for eight, and about **164 J** with the arms.
- TE's graph (1773035, 2011 edition, p. 3) reads about 350 to 370 J for the HSC100 at 1 Ω. The margin is about 2.2. That edition states no pulse length beside the graph.

**G. Cells while braking.** 5,660 W / 40.6 V = 139 A, or 17 A a cell. The cell reaches 37.8 + 139 × 0.018 = 40.3 V, 4.48 V a cell. With the fast 10 mΩ figure it is 4.37 V. A 40 ms stop lies between them.

- TI's example values repeat (SLUSE13B p. 68): 4.30 V for 500 ms and 8 A for 160 ms.
- The strongest stored return is −8.5 A. That lifts a full cell by 8.5 × 0.018 / 9 = 0.02 V.
- Starting at 3.95 V, the bound gives about 147 A and 4.24 V a cell. That is under 4.30 V but still over the 4.2 V charge limit.
- So charging to 3.95 V costs run time to guard against a bound no run has reached. The page's run times do not subtract that cost.

**H. The kick.** The page says 41.6 A is not the peak of a completed kick, because the watcher stopped it at 0.323 s. The stored twin run answers this.

- The twin has no watcher. Its battery stays connected until 0.35 s, the middle of the swing (`runs.py`, `swing`). It also shows 41.6 A.
- In all six kicks that finished, the cut run and the full run have the same highest current. So the highest current came before mid-swing each time.
- 41.6 A is therefore very likely the true peak of the 0.3 s kick: 1,560 W of motor power, or 56 A at mid charge and 72 A nearly empty.
- That is still under two joints at peak, so no part changes.

## Findings that change nothing we build

I spot-checked these and did not vote on them.

- **Findings 2 and 3:** the X2-N table and the WANDERER figures (453 W, 680 Wh, about 100 W overhead, STEPPR 750 and 920 W) repeat.
- **Finding 4:** the 135 W at rest, the 1 Hz sensors, the 120 W second sensor and the harness repeat.
- **Finding 9:** the 2.1 A push maximum repeats in all four files.

## Not checked

- Findings 6 and 7 beyond the figures quoted in A, and finding 10.
- Mersen's 1.25 rule, the G1 runtime and the brake watts.
- Whether 24.55 V is right. I took the 1.0% margin from the stored 15:1 row.
