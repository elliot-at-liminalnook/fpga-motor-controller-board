# Economics (investigator 9, slug `econ`): what one accepted hinge costs to install

**Status: draft v4 (17:00 EST 2026-12-16). Component prices were fetched today. Labor minutes, yield, the station, the robot infrastructure and most mechanical parts are allowances.**

## Conclusion

**The cheapest priced design that meets every constraint the other investigators have found so far costs $155–$165 per accepted hinge, just above the $150 target. The only design with simulated evidence near 90% costs $420.** Both are calculations from fetched prices plus labelled allowances. Neither has a measured price or a measured capability.

- **Evidence anchor, $420.14.** The bench's cheap finger (`common.cheap()`) keeps the reference's cable, face and bridge and swaps in a GM2804 motor. Priced with a shared TMC6300 driver board instead of the reference's $194.25 drive share, it is $420.14 on the full boundary and $334.12 on the reference's original boundary (`cheap_bench`). The adversary found 92.1% retention for it on 16 transfer devices, families 1–5 and 10 only.
- **Constraint-meeting minimum, $164.78 ($154.81 with a gain-only station).** `gimbal_lean`: a bare GM2804 gimbal motor with its own magnetic encoder, a printed capstan, a Phidgets 3132 bar load cell read directly by a shared converter, a shared driver board and 80 minutes of build and calibration. It is the cheapest design here that has (1) a force sensor after the transmission (sensing), (2) a backdrivable transmission that can plausibly reach 80% efficiency (mech), (3) a fine motor-side position sensor (motors) and (4) only sensor gain set on a station (calib). It fits $150 if build plus calibration takes at most 62 minutes, or at production scale ($98.88).
- **Cheaper designs are priced out by physics, not by money.** N20 gearmotor and smart-servo designs with a load cell cost $128–$142, but their multi-stage gears are likely too inefficient. Mech simulated 0.79 retention at 50% efficiency and 0.92 at 80%. The integrator's fit to the Pololu 150:1 published curve gives 57.5% (DRIVES.md). Control found the FIT0483 gear non-backdrivable at 4.5 N. Sensorless designs ($80–$88) are ruled out by the sensing result (16–72 gf RMS error).

**The price ladder from the evidence anchor down** (full boundary, USD per accepted hinge):

| Step | Total | Change | What must be shown before it counts |
|---|---:|---:|---|
| `cheap_bench`: reference hinge and press kits, GM2804, shared TMC6300 board | 420.14 | | Simulated 92.1% retention (16 transfer devices, families 1–5, 10; adversary 16:35) |
| `bench_cell`: replace the reference sensing package ($80 of bridge, ADS1235, TMP117, IMU, excitation, overload check; 46 min) with a $6 Phidgets 3132 on a shared ADC | 300.74 | −119.40 | The Phidgets meets the adversary's sensor limits. Its listed hysteresis maximum, 0.39 gf (BRIDGE.md), is above the ~0.2 gf the adversary found Squeeze needs |
| `gimbal_cell`: printed capstan, link and pad instead of machined parts and the reference guide; 105 min | 205.48 | −95.26 | Printed mechanics keep the progressive cable, the compliant face and ≥80% efficiency (mech) |
| `gimbal_lean`: bare GM2804 + $1.64 MT6701 encoder, one combined harness, no amplifier; 80 min | 164.78 | −40.70 | The MT6701 is fine enough for One-gram (motors found 14-bit 5/6, 12-bit 3/6 on the GM2804); 1 gf per-sample noise is harmless (sensing 16:37) |
| same, with a gain-only station (M1 weights $820 + jig; 5 operator minutes) | 154.81 | −9.97 | Calib 16:42: only sensor gain to <1% needs a reference. Zero is a runtime tare |
| *Branch:* `n20_cell_direct`, N20 gearmotor instead of the GM2804 | 128.59 | | **Likely fails** on gear efficiency (mech, DRIVES.md, control), not yet simulated as a priced design |
| *Branch:* `n20_cur`, no force sensor | 87.82 | | **Falsified** (sensing 16:37) |

**Tier findings** (calculation unless stated):

1. **$25 is impossible on this boundary, even with free labor.** The cheapest built design (N20, current only) is $46.95 at $0/h. Station share ($16.19), robot supply, cutoff, host and board order ($9.79) and driver board ($4.67) already exceed $25. Even a production case (batch 48, 48 hinges per robot, station over 800 hinges, half the minutes, yield 0.95) gives $43.62 (`test_free_labor_floor_exceeds_25`).
2. **$50 is empty for any design with a force sensor**, even in the production case ($66.94 for the cheapest). **The constraint-meeting `gimbal_lean` has a material floor of $65.26** even at production scale with zero labor: parts $49.38 (the bare motor $21.99, two bearings $7, the load cell $6), driver and converter board $9.37, robot items $4.90, station $1.62.
3. **$75 is empty for constraint-meeting designs.** Only geared designs with a bridge reach it, and only at production scale.
4. **$150 is close but unlikely.** `gimbal_lean` is $10–$15 over at batch eight. Over allowance uncertainty, P(≤ $150) is 0.12 and P(≤ $250) is 0.85.
5. **$250 holds the constraint-meeting designs with margin** (`gimbal_lean`, `gimbal_cell`). **$500 holds the evidence anchor.**
6. **Labor is the largest lever.** Every 10 minutes per hinge costs $8.44 (9 starts per 8 accepted at $45/h). The motor is 6–9% of an N20 design's cost and 15–36% of a servo or BLDC design's cost. Batch size above eight barely matters ($2 or less).
7. **For a whole 24-hinge robot** on the full boundary: reference 24 × $923.23 = $22,158; `cheap_bench` $10,083; `gimbal_lean` $3,955. These count hinges only (calculation).
8. **The reference itself is $923.23 on the full boundary.** COST.md left out yield loss ($71.50 at 9 starts per 8), station capital ($43.38) and a host share ($3.33).

**What this does not show.** A tier entry means the design fits the price. It does not mean the design does 90% of the work. No price here is a quote, and no assembly time is measured.

## Terms

- **Installed cost per accepted hinge**: everything paid to get one working, calibrated hinge into a robot, divided by the hinges that pass. Good hinges pay for failed builds.
- **Batch**: hinges built together. Sets price breaks and whole-pack purchases. Eight, per PROTOCOL.md.
- **Robot**: the hinges sharing driver boards, supply, cutoff and host. 24 by default, 8 and 48 as sensitivities.
- **Station**: a shared calibration fixture (reference weights, jig, reference load cell). Its capital is spread over the hinges it calibrates in its life, 80 by default.
- **Allowance**: an engineering estimate, not a quote. Marked `allowance` in `prices.csv`.
- **Yield**: accepted hinges divided by starts. 0.9 means 9 starts for 8 accepted.
- **Bridge**: a Wheatstone bridge of strain gauges, as in a load cell. Its output is a small voltage proportional to force.

## Boundary

PROTOCOL.md: US dollars, one accepted hinge in a batch of eight, $45/h, shared station and infrastructure charges. Two boundaries, applied identically to every design and to the reference:

| Item | `original` (COST.md's boundary) | `full` (this study's base) |
|---|---|---|
| Parts | Whole packs for the batch / 8 | Same, for 9 starts |
| Labor | Allowance minutes × $45/h | Same, for 9 starts |
| Yield | 1.0 | 0.9 (allowance) |
| Driver and position | Reference: $194.25 board share + $45 position (`revc/evidence/economics-boards.csv`, `revc/reference/install-budgets.csv`). Candidates: own 8- or 24-channel board, chips priced, fabrication an allowance | Same |
| Robot supply, cutoff, board order | Candidates: allowances / 24. Reference: inside its $194.25 | Same |
| Board bring-up, robot integration | 20 min per board, 60 min per robot, / 24 | Same |
| Host computer | none | $80 / 24 = $3.33, both sides (allowance) |
| Station capital | none | Reference and `cheap_bench`: $3,470 fixture (`revc/force/evidence/shop_tools.csv`) / 80. Others: $1,565 basic station (F1 small set $995 from the same file + $300 fixture + 6 h) / 80. Sensitivity: $1,105 gain-only station (Rice Lake M1 set $820 list + $150 jig + 3 h) with 5 operator minutes |
| Maintenance | none | Reported per year, not added |

Departures from defaults, and why: the protocol gives no station life. I chose 80 hinges (ten batches) and report 8 and 800. Robot infrastructure is charged per robot of 24 because the reference's drive share came from a 24-axis build.

## Reference re-derived

`cost.reference()` re-implements `revc/force/shop.py` on `revc/force/shop.csv` and matches `shop.bill('lift')` within $0.005 (`test_matches_frozen_shop_model`).

| Part of the reference | USD | Source |
|---|---:|---|
| Parts: kits hinge + press + side + mixed, whole packs / 8 | 363.27 | shop.csv: $153.27 listed prices, $210.00 budget allowances |
| Labor: 270 min at $45/h | 202.50 | shop.csv allowances |
| Drive share, 24-axis P-m4 board | 194.25 | economics-boards.csv |
| Motor and output position sensing | 45.00 | install-budgets.csv |
| **Original total** | **805.02** | COST.md |
| + yield 0.9 (9 starts): parts +46.19, labor +25.31 | +71.50 | calculation |
| + station $3,470 / 80 | +43.38 | shop_tools.csv |
| + host share | +3.33 | allowance |
| **Full total** | **923.23** | |

The reference is $1,430 at a batch of one and $1,314 if its station serves only eight hinges. Its drive and position allocation alone ($239.25) exceeds every cheap design.

## Candidate architectures

Full boundary, base allowances. Bills in `revc/force/affordable/team/econ/bom.csv`, minutes and maintenance in `archs.csv`, prices with URL and date in `prices.csv`. Labor $ includes board bring-up and robot integration shares.

| Design | Full $ | Tier | Motor $ | Labor $ (hinge min) | Station $ | Force sensing | Capability evidence |
|---|---:|---:|---:|---:|---:|---|---|
| servo_cur: ST3215 servo, its load reading only | 80.03 | 100 | 21.99 | 19.38 (20) | 19.56 | none | Ruled out: sensorless 16–72 gf RMS (sensing 16:37) |
| n20_cur: N20 gearmotor, shunt current only | 87.82 | 100 | 6.99 | 37.50 (40) | 19.56 | none | Ruled out, same |
| xl330_cur: XL330, current only | 86.22 | 100 | 27.49 | 19.38 (20) | 19.56 | none | Ruled out, same |
| n20_hall: N20 + printed flexure + TMAG5273 Hall | 106.19 | 150 | 6.99 | 50.16 (55) | 19.56 | Hall deflection | Adversary 16:44: matches baseline if flexure hysteresis ≤ ±0.1 gf and ΔT ≤ 10 K since calibration; 0/8 in four families at ΔT 20 K. Likely fails on gear efficiency (mech η sweep; DRIVES.md 57.5% for a 150:1 Pololu) |
| servo_hall: ST3215 + printed flexure + Hall | 122.16 | 150 | 21.99 | 45.94 (50) | 19.56 | Hall deflection | Same sensor caveat. Servo gear efficiency unknown, likely low |
| n20_cell_direct: N20 + Phidgets 3132, no amplifier | 128.59 | 150 | 6.99 | 67.03 (75) | 19.56 | bridge | Likely fails on gear efficiency (mech η sweep; DRIVES.md 57.5% for a 150:1 Pololu) |
| n20_steel: N20 + steel flexure + Hall + bearings | 131.22 | 150 | 6.99 | 62.81 (70) | 19.56 | Hall deflection | Likely fails on gear efficiency (mech η sweep; DRIVES.md 57.5% for a 150:1 Pololu) |
| n20_cell_enc: n20_cell_direct + AS5600 on the motor shaft | 141.61 | 150 | 6.99 | 75.47 (85) | 19.56 | bridge | Encoder need from motors 16:40. Likely fails on gear efficiency (mech η sweep; DRIVES.md 57.5% for a 150:1 Pololu) |
| n20_cell: N20 + Phidgets 3132 + OPA2388 | 131.49 | 150 | 6.99 | 67.03 (75) | 19.56 | bridge | Likely fails on gear efficiency (mech η sweep; DRIVES.md 57.5% for a 150:1 Pololu) |
| servo_cell: ST3215 + Phidgets 3132 | 139.30 | 150 | 21.99 | 58.59 (65) | 19.56 | bridge | Motors 16:40: STS3215 One-gram 0/6 with its output encoder. Gear efficiency unknown |
| micro_cell: FIT0483 + Phidgets 3132 | 152.76 | 250 | 11.90 | 75.47 (85) | 19.56 | bridge | Control 16:45: FIT0483 gear non-backdrivable at 4.5 N, One-gram ≤1/8 after retuning |
| roller_cell: RollerCAN module + Phidgets 3132 | 180.20 | 250 | 43.90 | 67.03 (75) | 19.56 | bridge | HOLD.md, same caveat |
| gimbal_lean: bare GM2804 + MT6701 + printed capstan + Phidgets direct | 164.78 | 250 | 21.99 | 67.50+3.75 (80) | 19.56 | bridge | Meets the stated constraints on paper. Not simulated as priced |
| gimbal_cell: GM2804 + printed capstan + Phidgets 3132 | 205.48 | 250 | 38.99 | 92.34 (105) | 19.56 | bridge | Motor as in `cheap()`; sensor and mechanics differ |
| bench_cell: reference mechanics + GM2804 + Phidgets 3132 | 300.74 | 500 | 38.99 | 98.25 (112) | 19.56 | bridge | Motor and mechanics as in `cheap()`; sensor differs |
| cheap_bench: what `cheap()` models | 420.14 | 500 | 38.99 | 114.28 (131) | 43.38 | reference bridge | 92.1% retention on 16 transfer devices, families 1–5, 10 (adversary). Families 6–9 unresolved |
| reference | 923.23 | >500 | 50.99 | 227.81 (270) | 43.38 | bridge + side flexure | Baseline |

## Tier table

Which designs fit each tier (calculation; `revc/out/affordable/team/econ/tiers.csv`). Optimistic: half the minutes, 48 hinges per robot, station over 800 hinges. Pessimistic: twice the minutes, yield 0.7. Sensorless designs are in brackets because the sensing result rules them out for force work.

| Tier | Base (batch 8) | Optimistic | Pessimistic |
|---:|---|---|---|
| $25 | empty | empty | empty |
| $50 | empty | [servo_cur, n20_cur] | empty |
| $75 | empty | n20_hall, n20_cell, n20_cell_direct, [xl330_cur] | empty |
| $100 | [servo_cur, xl330_cur, n20_cur] | + servo_hall, n20_steel, micro_cell, servo_cell, n20_cell_enc | empty |
| $150 | + n20_hall, servo_hall, n20_steel, n20_cell, n20_cell_direct, n20_cell_enc, servo_cell | + gimbal_lean, gimbal_cell, roller_cell | [servo_cur, xl330_cur] |
| $250 | + gimbal_lean, micro_cell, gimbal_cell, roller_cell | + bench_cell | N20 and servo designs except n20_cell_enc |
| $500 | + bench_cell, cheap_bench | all | + n20_cell_enc, gimbal_lean, micro_cell, gimbal_cell, roller_cell, bench_cell |

## Sensitivity

Full-boundary totals, USD per accepted hinge, rounded (`scenarios.csv`). "Production" is batch 48, 48 per robot, station over 800, half the minutes, yield 0.95. It is a what-if, not a forecast.

| Design | Original | Full | Batch 1 | Batch 48 | 48/robot | 8/robot | ½ min | 2× min | $90/h | Yield 0.7 | Station/8 | Station/800 | Free labor | Production |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| reference | 805 | 923 | 1430 | 919 | 922 | 930 | 809 | 1151 | 1158 | 1131 | 1314 | 884 | 689 | 735 |
| cheap_bench | 334 | 420 | 695 | 420 | 414 | 444 | 363 | 534 | 541 | 538 | 811 | 381 | 299 | 301 |
| bench_cell | 249 | 301 | 501 | 299 | 294 | 325 | 252 | 399 | 402 | 386 | 477 | 283 | 199 | 215 |
| gimbal_cell | 165 | 205 | 330 | 204 | 199 | 231 | 159 | 298 | 301 | 258 | 382 | 188 | 110 | 128 |
| gimbal_lean | 128 | 165 | 259 | 163 | 158 | 189 | 129 | 236 | 239 | 204 | 341 | 147 | 90 | 99 |
| servo_cell | 106 | 139 | 216 | 138 | 133 | 165 | 110 | 198 | 201 | 172 | 315 | 122 | 77 | 81 |
| n20_cell_enc | 107 | 142 | 222 | 139 | 136 | 165 | 104 | 217 | 220 | 175 | 318 | 124 | 63 | 75 |
| n20_cell_direct | 96 | 129 | 199 | 127 | 123 | 152 | 95 | 196 | 199 | 158 | 305 | 111 | 58 | 67 |
| n20_hall | 76 | 106 | 161 | 105 | 100 | 130 | 81 | 156 | 160 | 128 | 282 | 89 | 53 | 54 |
| n20_cur | 59 | 88 | 127 | 87 | 82 | 111 | 69 | 125 | 129 | 104 | 264 | 70 | 47 | 44 |
| servo_cur | 52 | 80 | 119 | 80 | 75 | 101 | 70 | 99 | 103 | 97 | 256 | 62 | 57 | 46 |

- **Batch size barely matters above eight.** 8 → 48 changes every cheap design by $2.03 or less. Batch one costs 44–66% more, from whole packs and single-unit prices.
- **Station life matters most for cheap designs.** A $1,565 station serving only 8 hinges charges $196 each instead of $19.56, more than doubling every cheap design.
- **A gain-only station** (`full_gain_station`: $970 capital + 3 h, 5 operator minutes per hinge) saves $5.75–$14.19 per cheap design. The station's share falls from $19.56 to $13.81; most of the saving is operator time.
- **Minutes and the labor rate dominate.** Doubling minutes adds $19–$92 to the cheap designs.

### Uncertainty over the allowances

A Monte Carlo draw (2,000 samples per design, fixed seed) varies every allowance at once: labor minutes and allowance prices × lognormal (σ = 0.4), listed prices × 0.9–1.25, yield 0.70–0.97, station life 20–400 hinges (log-uniform), $45/h fixed. The spreads are my guesses, chosen to lean pessimistic, not measured (`uncertainty.csv`).

| Design | P10 | Median | P90 | P(≤ $100) | P(≤ $150) | P(≤ $250) |
|---|---:|---:|---:|---:|---:|---:|
| servo_cur (sensorless) | 69 | 93 | 135 | 0.60 | 0.96 | 1.00 |
| n20_cur (sensorless) | 69 | 100 | 145 | 0.49 | 0.92 | 1.00 |
| n20_hall | 86 | 125 | 177 | 0.23 | 0.75 | 1.00 |
| n20_cell_direct | 106 | 152 | 210 | 0.06 | 0.49 | 0.97 |
| n20_cell_enc | 116 | 164 | 229 | 0.03 | 0.38 | 0.94 |
| servo_cell | 121 | 162 | 220 | 0.01 | 0.38 | 0.97 |
| gimbal_cell | 183 | 241 | 326 | 0.00 | 0.01 | 0.57 |
| gimbal_lean | 145 | 195 | 266 | 0.00 | 0.12 | 0.85 |
| bench_cell | 291 | 358 | 451 | 0.00 | 0.00 | 0.01 |
| cheap_bench | 407 | 497 | 629 | 0.00 | 0.00 | 0.00 |
| reference | 851 | 1047 | 1315 | 0.00 | 0.00 | 0.00 |

**For a cheap motor with a bridge sensor, $150 is a coin flip on today's allowances and $250 is nearly certain.** The flip is decided by measured assembly minutes and station life, not by component prices.

### Minute budget per tier

Largest build plus calibration minutes per hinge that still fits, everything else at base (`minute_budget.csv`). Negative: even zero minutes cannot fit.

| Design | Minutes now | $50 | $75 | $100 | $150 | $250 |
|---|---:|---:|---:|---:|---:|---:|
| n20_cell_enc | 85 | −24 | 6 | 36 | 95 | 214 |
| n20_cell_direct | 75 | −18 | 12 | 41 | 100 | 219 |
| n20_cell | 75 | −22 | 8 | 38 | 97 | 216 |
| servo_cell | 65 | −41 | −11 | 18 | 78 | 196 |
| gimbal_cell | 105 | −79 | −50 | −20 | 39 | 158 |
| gimbal_lean | 80 | −56 | −26 | 3 | 62 | 181 |
| bench_cell | 112 | −185 | −156 | −126 | −67 | 52 |
| cheap_bench | 131 | −308 | −278 | −248 | −189 | −71 |

Published benchmark for these allowances: the LEAP Hand authors report that assembly "takes around 4 hours" and cost 2000 USD, and their policy reads 16 joint angles from the motors ([arXiv:2309.06440](https://ar5iv.labs.arxiv.org/html/2309.06440), checked 2026-12-16). That is about 15 minutes per servo axis by the designers, before any force calibration. My 20-minute servo allowance is consistent with it. The 75–131 minute allowances for designs with separate sensors have no published benchmark. JLCPCB's published assembly fees (setup $25.56, stencil $8.21, $1.53 per component feeder, [fetched 2026-12-16](https://jlcpcb.com/help/article/pcb-assembly-price)) are consistent with my $60 per-order board allowance; the bare board price was not checked. The 75–131 minute allowances for designs with separate sensors have no published benchmark.

## Capability per dollar where both are known

Only two designs have both a price and a retention figure. Retention points per $100 per hinge (calculation from the adversary's simulated retention, families 1–5 and 10 only):

| Design | Retention | Full $ | Points per $100 | Original-boundary $ | Points per $100 |
|---|---:|---:|---:|---:|---:|
| reference | 100% by definition | 923.23 | 10.8 | 805.02 | 12.4 |
| cheap_bench | 92.1% (16 transfer devices) | 420.14 | 21.9 | 334.12 | 27.6 |

The bench's cheap finger delivers about twice the retained capability per dollar of the reference. Families 6–9 are missing from both, and a lift needs two hinges.

### Minutes behind the `gimbal_lean` allowance

80 minutes per start: motor mount, encoder magnet and sensor board 15; capstan winding and tension 20; link, pad and bearings 15; load cell mount 10; wiring and crimping 10; calibration operator time 10. These are engineering guesses. The reference allows 85 minutes for its hinge kit alone (shop.csv).

## The price of knowing the force

Adding a sensor to an otherwise identical drive (full boundary; `sensing_increment.csv`):

| From → to | Added cost | Parts and board | Labor |
|---|---:|---:|---:|
| n20_cur → n20_hall (printed flexure + Hall) | 18.36 | 5.71 | 12.66 |
| n20_cur → n20_cell (Phidgets + amplifier + ADC share) | 43.66 | 14.13 | 29.53 |
| servo_cur → servo_hall | 42.13 | 12.44 | 26.56 |
| servo_cur → servo_cell | 59.27 | 16.93 | 39.22 |

Two thirds of the price of a force sensor is the labor to mount, wire and calibrate it. The chips are cheap: one ADS131M08 serves eight bridges for $0.55 each.

## Sharing infrastructure across 24–48 motors

Per-hinge shares at full boundary (`lines_full.csv`). An 8-channel N20 board (4 × DRV8833 at $1.3752, an STM32G431 at $5.63 at quantity 3, an MSPM0 monitor, $12 fabrication and assembly allowance, $1.50 per channel passives) costs $4.67 per hinge. The bridge amplifier (one OPA2388 dual per bridge, $2.89) costs more per hinge than the converter. Dropping it, as the sensing noise result permits, saves $2.89. Robot items (supply $35, cutoff $60, board order $60, host $80, all allowances) cost $9.79 per hinge at 24 and $4.90 at 48. Going from 24 to 48 hinges per robot saves $4.58–$6.73 per hinge. Going down to 8 costs $21–$25.

## DIY cash

A hobbyist building two or eight working hinges with one rejected build, single-unit prices, whole packs, a 5-board PCB minimum, $10 shipping per vendor and a $60 home station allowance. No host (existing laptop). Personal time reported, not charged (`diy.csv`).

| Design | Cash for a pair | Per working hinge | Cash for eight | Per hinge | Hours for a pair |
|---|---:|---:|---:|---:|---:|
| reference (drive kept at 24-axis allocation) | 1,707 | 854 | 5,310 | 664 | 17.5 |
| cheap_bench | 1,034 | 517 | 2,331 | 291 | 10.6 |
| gimbal_cell | 629 | 315 | 1,007 | 126 | 9.3 |
| gimbal_lean | 554 | 277 | 843 | 105 | 8.0 |
| servo_cell | 510 | 255 | 741 | 93 | 7.3 |
| n20_cell_direct | 418 | 209 | 562 | 70 | 7.8 |
| servo_cur | 268 | 134 | 445 | 56 | 5.0 |

For a pair, the fixed robot items (supply, cutoff, PCB minimum) are most of the cash. The $60 home station is a placeholder for a kitchen-scale reference. It would not meet the gain-error limit the adversary found (|gain error| < 1.5% after calibration) unless its weights are checked. Access to a traceable station ($1,295–$3,470 capital) is the main reason to share calibration.

## Maintenance and computation

Replacement allowances, no field data: brushed N20 and FIT0483 50% per year, smart servos 25%, BLDC 5%. That is $9.12 per hinge-year for N20 designs, $7.37 for the servo, $2.70 for the GM2804 and $3.30 for the reference. Over three years the brushed designs add about $27. Brush and gear wear under dither (HOLD.md) is the open question. Host computation is $3.33 per hinge. Per-hinge learning on an owned workstation is not material unless it takes more than about an hour of exclusive use.

## Price verification

Fetched on 2026-12-16 from vendor pages (LCSC read in a browser): DRV8833PWPR $1.5911/1, $1.085/100; TMAG5273A1QDBVR $3.386/1; STM32G431CBU6 $5.6308/1, $4.0541/260; ADS131M08IPBSR $4.4135/1; TMC6300-LA-T $5.596/1 (reference price, out of stock); AS5600-ASOM $1.569/1 (out of stock); Waveshare N20 with Hall encoder $6.99/1, $6.31/100; Pololu 2365 $23.95/1; ST3215 $16.99–$21.99 (variant split not shown, $21.99 charged); DYNAMIXEL XL330-M288-T $27.49; K&J D21B-N52 $1.68 per 10. The integrator's `prices.csv` (same date) supplied the Phidgets 3132, OPA2388, FIT0483, GM2804 and RollerCAN. Reference items come from `revc/force/shop.csv`. DigiKey and Mouser blocked automated reads (bot check). I did not try to bypass that.

**Search-engine snippets were wrong by 2.5× to 5×.** They gave about $0.64 for both the DRV8833 and the TMAG5273. The vendor pages show $1.59 and $3.39 at quantity one. Do not use search snippets as prices.

## Failed hypotheses

1. *"A $25 finger is possible if the parts are cheap enough."* Falsified on this boundary. With free labor the floor is $46.95 (sensorless) and $58.19 (with a bridge). Calculation.
2. *"Batch size is a major lever."* Falsified above eight: 8 → 48 moves totals by at most $2.03. Calculation.
3. *"Per-finger electronics cost about the same as shared boards."* Falsified at 8 hinges per robot: +$21–$25 per hinge. Calculation.
4. *"A cheap motor is what makes the finger cheap."* Falsified: going from the GM2804 to the N20 saves $32 of parts, while the reference sensing package and machined mechanics cost $215 more, with their labor, than the printed and Phidgets substitutes. Calculation.
5. *"Current sensing is a free force sensor."* Falsified by the sensing investigator's simulation (16–72 gf RMS). It would have been the cheapest route ($80–$88).

## What this does not cover

- No supplier quote, measured assembly time or measured yield. Minutes, yield, station, supply, cutoff, host, board fabrication and mechanical parts are allowances.
- No shipping, duty or tax in the commercial figures. DIY shipping is a $10-per-vendor allowance and counts the reference's shop.csv items as one vendor.
- Protection is a $60 per robot allowance plus one MSPM0 monitor per board. Whether that meets the independent-protection requirement is the embedded investigator's question.
- Capability is established for no design below $420. Families 6–9 are not in the bench.
- Ratings of the ST3215, XL330, N20, TMC6300, DRV8833, MT6701 and Phidgets 3132 were not checked against datasheets here. No rating or resolution is claimed. Whether the TMC6300 can drive a GM2804, and whether an MT6701 and magnet can be fitted to a bare GM2804 rotor, are unverified.
- Hall-flexure designs assume a simple flexure. Mech (16:45) found a single parallelogram reads 4.3% of force wrong per 1.8 N side load and recommends a folded double parallelogram (about $0.30 more blade, labor not priced here).
- MCU count per board (two STM32G431 per 8 BLDC channels) is an assumption. Embedded (16:44) found the force loop needs about 4 kHz without retuning. Doubling the MCUs adds $0.70–$1.05 per hinge (calculation at LCSC price breaks), so the price conclusion does not depend on it.
- A lift uses two hinges. All figures are per hinge.

## Reproduce

```sh
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.econ.cost
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.econ.test_cost
```

Price a new design without editing the CSVs (keys from `prices.csv`):

```sh
python3 -B -c "from revc.force.affordable.team.econ import cost; print(round(cost.quote({'gm2804_bare':1,'mt6701':1,'load_3132':1}, {'tmc6300':8,'ads131m08':1,'stm32g431':2}, minutes=70, calib=10)['total'],2))"
```

Outputs in `revc/out/affordable/team/econ/`: `scenarios.csv`, `breakdown_full.csv`, `lines_full.csv`, `minute_budget.csv`, `tiers.csv`, `diy.csv`, `sensing_increment.csv`, `uncertainty.csv`.
