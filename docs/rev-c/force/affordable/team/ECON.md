# Economics (investigator 9, slug `econ`): what one accepted hinge costs to install

**Status: draft v7 (17:15 EST 2026-12-16). Component prices were fetched today. Labor minutes, yield, the station, the robot infrastructure and most mechanical parts are allowances. Tables come from `tables.py` (`revc/out/affordable/team/econ/tables.md`). Numbers are calculations unless labelled otherwise. No number here is a quote or a measurement.**

## Conclusion

**A hinge that keeps about 94% of the reference's simulated capability can be priced at $140–$159 per accepted hinge at a batch of eight, about one sixth of the reference's $923 on the same boundary. It still fails the protocol's 75% One-gram floor. That failure comes from the controller on relaxing materials, not from money: the bench's own direct-drive finger with the reference's perfect sensor fails the same way.**

- **The design: `n20_capstan_cell`, $159.14** on the full boundary (basic station), **$149.17** with a gain-only weight set, **$139.69** with calib's dead-weight station. Parts: a Pololu 10:1 HPCB micro gearmotor with extended motor shaft (#3071, $27.45 at 1, pololu.com 2026-12-16), a magnetic encoder on the motor's back shaft, a 10:1 printed Dyneema capstan, a catalogue series spring, a crossed-strip steel flexure output pivot, a Phidgets 3132 bar load cell read directly by a shared ADS131M08, and a shared 8-channel DRV8833 board.
- **Its capability (simulation, adversary 17:10):** 93.9% retention [90.4, 97.1] on 48 unseen transfer devices with motors' drive model (rigid gear stick, 3 N dither tuned on tune devices) and a Phidgets-3132-like sensor with free-air tare. Families 1, 2, 4 and 10 at 100%, Squeeze 95.1%, **One gram 68% (17 of 25), below the 75% floor**. The simulation kept the reference's progressive cable and face and a frictionless output hinge. Families 6–9 are not in it.
- **The same design with its priced mechanics (my simulation, 24 development devices):** adding the $1.50 linear 2.6 kN/m series spring and the $1.50 flexure pivot in place of the reference cable keeps 94.6% [90.0, 98.6]. Every family stays at or above 75% on these devices, but One gram rests on only 10 reference successes (unresolved), and the stiffer linear spring costs 3 Fragile cases (87.5%). See *Simulating the priced design*.
- **Why One-gram is not a hardware-price problem.** On the same 48 devices the GM2804 finger with the reference's perfect bridge gets One gram 56% (adversary 17:04). An ideal frictionless motor passes One-gram on 7 of 13 tune devices where the reference passes (motors 17:03). Losses cluster on delayed-relaxation objects, a gap in the mode-4 force law (adversary 17:04). Unit variation is not the cause either (calib 17:08). A control fix costs nothing per hinge.
- **The Hall-spring variant is $0.87 cheaper and worse.** `n20_capstan_hall2` ($158.27; two MLX90393 on a steel spring) scored 89.4% [85.7, 92.9] with Squeeze 70.7% (adversary 17:09), and loses about 3 points per 10 K of uncompensated magnet drift (adversary 16:58). The $1.50 difference does not buy the risk.
- **Cheaper designs fail on physics, not money.** Sensorless designs ($80–$96) fail every bench family (sensing, learn). Smart servos as sold fail with their output encoders (STS3215 0.64, XL330 0.55; motors 17:07). The 150:1 N20 class reaches 88.9% with dither on 48 transfer devices, One gram 52% (adversary 17:07).

**Tier answers.**

1. **$25: impossible.** The cheapest built design costs $54.82 at zero labor at batch eight, and $33.38 at zero labor in a production what-if (batch 48, 48 hinges per robot, station over 800 hinges, yield 0.95). Shared station, supply, cutoff, board order and driver board alone exceed $25.
2. **$50: impossible with a force sensor.** `n20_capstan_cell` has a material floor of $58.19 even at production scale with zero labor.
3. **$75: impossible at batch eight for any design with a force sensor.** At production scale only designs that fail a capability constraint reach it (`n20_hall` $61.64, `n20_cur` $51.06).
4. **$100: only as a production what-if.** `n20_capstan_cell` is $91.80 at production scale ($88.67 with the dead-weight station). Not at batch eight.
5. **$150 (primary target): reachable on price, with 94% simulated retention, failing only the One-gram floor.** $139.69 with the dead-weight station, $149.17 with a gain-only weight set, $159.14 with the basic station. Over the allowance uncertainty, P(≤ $150) is 0.36 with the dead-weight station and 0.17 with the basic one. The median is $162–$188.
6. **$250: fits with margin** (P(≤ $250) 0.88 basic station, 0.96 dead-weight station).
7. **$500: fits the bench's GM2804 finger with the reference's mechanics and sensing** (`cheap_bench`, $420.14; 91.5%, One gram 56%).

**Labor is the largest lever.** Each 10 minutes per hinge costs $8.44 (9 starts per 8 accepted at $45/h). The station choice is worth $19. The motor is 10–18% of the surviving designs' cost. Batch size above eight moves totals by about $4 or less.

**The reference costs $923.23 on the full boundary**, not $805.02. COST.md left out yield loss ($71.50), station capital ($43.38) and a host share ($3.33). For a 24-hinge robot, hinges only: reference $22,158; `cheap_bench` $10,083; `n20_capstan_cell` $3,819.

**What this does not show.** No priced design has been simulated with its own face, or with its own mechanics on transfer devices. Families 6–9 are in no priced comparison. Geared designs need in-service friction re-identification and dither re-sizing as gears wear (adversary 17:07, motors 17:10). Calib's 1.6 s free-air breakaway test does this from the robot's own sensors (calib 17:08), so I price its labor at zero. Believing a geared One-gram result needs gear presliding identified with a station displacement probe (calib 17:10). That probe is not priced.

## Terms

- **Installed cost per accepted hinge**: everything paid to get one working, calibrated hinge into a robot, divided by the hinges that pass. Good hinges pay for failed builds.
- **Batch**: hinges built together. Sets price breaks and whole-pack purchases. Eight, per PROTOCOL.md.
- **Robot**: the hinges sharing driver boards, supply, cutoff and host. 24 by default; 8 and 48 as sensitivities.
- **Station**: a shared calibration fixture. Its capital is spread over the hinges it calibrates in its life, 80 by default.
- **Allowance**: an engineering estimate, not a quote. Marked `allowance` in `prices.csv`.
- **Yield**: accepted hinges divided by starts. 0.9 means 9 starts for 8 accepted.
- **Bridge**: a Wheatstone bridge of strain gauges, as in a load cell. Its output is a small voltage proportional to force.
- **Capstan**: a cable wrapped on a small drum driving a larger sector. A single, efficient, backlash-free reduction.
- **Dither**: a small fast oscillating current added to the motor command so the gears never quite stick.
- **Flexure pivot**: a hinge made of crossed thin steel strips that bend instead of sliding, so it has no sliding friction.
- **Retention**: the protocol score. The fraction of the reference's successes the candidate also completes, averaged over families. The protocol also requires every family to keep at least 75%.

## Boundary

PROTOCOL.md: US dollars, one accepted hinge in a batch of eight, $45/h, shared station and infrastructure charges. Two boundaries, applied identically to every design and to the reference:

| Item | `original` (COST.md's boundary) | `full` (this study's base) |
|---|---|---|
| Parts | Whole packs for the batch / 8 | Same, for 9 starts |
| Labor | Allowance minutes × $45/h | Same, for 9 starts |
| Yield | 1.0 | 0.9 (allowance) |
| Driver and position | Reference: $194.25 board share + $45 position (`revc/evidence/economics-boards.csv`, `revc/reference/install-budgets.csv`). Candidates: own 8- or 24-channel board; chips priced; fabrication an allowance | Same |
| Robot supply, cutoff, board order | Candidates: allowances / 24. Reference: inside its $194.25 | Same |
| Board bring-up, robot integration | 20 min per board, 60 min per robot, / 24 | Same |
| Host computer | none | $80 / 24 = $3.33, both sides (allowance) |
| Station capital | none | Reference and `cheap_bench`: $3,470 fixture (`revc/force/evidence/shop_tools.csv`) / 80. Others: $1,565 basic station (F1 small set $995 from the same file, + $300 fixture + 6 h) / 80. Sensitivities: $1,105 gain-only station (Rice Lake M1 set $820 list + $150 jig + 3 h), 5 operator minutes; calib's $265 dead-weight station (Kern 200 g M1 $60.06 at an assumed 1.27 USD/GBP + $25 fixture + 4 h), 6.2 operator minutes |
| Maintenance | none | Reported per year, not added |

Departures from defaults, and why: the protocol gives no station life. I chose 80 hinges (ten batches) and report 8 and 800. Robot infrastructure is charged per robot of 24 because the reference's drive share came from a 24-axis build. The base keeps the basic station because calib's dead-weight procedure was simulated against a balance-like reference, not as a gravity fixture with its own friction.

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

## The ladder from the bench finger down

Full boundary, USD per accepted hinge. Capability is simulated retention on 48 unseen transfer devices (adversary), families 1–5 and 10.

| Step | Total | Capability | What is still assumed |
|---|---:|---|---|
| `cheap_bench`: reference hinge and press kits, GM2804, shared TMC6300 board | 420.14 | 91.5% [87.9, 94.9], One gram 56% | Reference mechanics and sensing |
| `bench_cell`: reference sensing package ($80 of bridge, ADS1235, TMP117, IMU, excitation, overload check; 46 min) replaced by a $6 Phidgets 3132 | 300.74 | 91.2% [87.7, 94.6], One gram 52% | Sensor model is the adversary's Phidgets-like rig |
| `gimbal_lean`: bare GM2804 + motor encoder, printed capstan, series spring, flexure pivot, Phidgets cell; 80 min | 160.28 | not simulated; 5:1 capstan multiplies cogging (motors), needs a cogging map | Cogging map in the controller |
| **`n20_capstan_cell`**: Pololu 3071 10:1 + 10:1 capstan + back-shaft encoder, series spring, flexure pivot, Phidgets cell | **159.14** | **93.9% [90.4, 97.1], One gram 68%** | Reference cable and face in the simulation; dither 3 N, rigid stick |
| `n20_capstan_hall2`: same drive, two MLX90393 on a steel spring | 158.27 | 89.4% [85.7, 92.9], One gram 68%, Squeeze 71% | Magnet temperature compensation to ~1% |
| `n20_capstan_cell` with a gain-only weight set | 149.17 | as above | Calib 16:49: tare plus per-unit gain gives the oracle's result |
| `n20_capstan_cell` with calib's dead-weight station | 139.69 | as above | Gravity-fixture friction not simulated (calib) |
| *Branch:* 150:1 N20 with a load cell (`n20_cell_direct`) | 136.47 | 150:1 class 88.9%, One gram 52% (adversary 17:07) | Fails |
| *Branch:* no force sensor (`n20_cur`, `servo_cur`) | 80–96 | 0% on bench families (sensing 16:53) | Fails |

## Simulating the priced design (econ, simulation)

`priced_sim.py` builds the priced `n20_capstan_cell` from other investigators' parts without editing them: motors' `n20_10x10` drive (rigid gear stick, 3 N dither), adversary's Phidgets-3132-like sensor rig with the free-air tare, then the priced mechanics the bench can express: a linear series spring (`spring.cable`, 2.6 kN/m) and a flexure output pivot (150 N/m, controller told the value). The compliant face is still the reference's. 24 development devices, nothing tuned. Retention against the reference on the same devices; 95% interval by bootstrap over devices.

| Config | Retention | Fragile | One gram (of 10) | Squeeze (of 20) | Lost cases |
|---|---:|---:|---:|---:|---|
| A: drive + cell, reference cable | 95.8% [90.9, 100] | 24/24 | 8 | 19 | 1-gram dev 2 (delayed), 18; Squeeze 14 |
| B: A + linear 2.6 kN/m spring | 95.3% [90.8, 99.3] | 22/24 | 8 | 20 | Fragile 5, 21; 1-gram 2, 18 |
| **C: B + flexure pivot (priced design)** | **94.6% [90.0, 98.6]** | 21/24 | 8 | 20 | Fragile 5, 13, 21; 1-gram 2, 18 |
| D: B + two ball bearings (8 mN) | 94.6% [90.0, 98.6] | 21/24 | 8 | 20 | same as C |
| E: C with two MLX90393 on a spring | 92.2% [86.7, 97.1] | 20/24 | 8 | 18 | C + Fragile 20; Squeeze 5, 9 |

Touch, Hold and Track are 24/24 in every config. What this adds to the adversary's transfer result: the priced mechanics cost about one point on these devices, all of it in Fragile, and the 8 mN bearing and the 150 N/m pivot cost the same here. The pivot stays in the bill because it is $5.50 cheaper and mech found bearing friction harmful elsewhere. What it does not cover: transfer devices (reserved for the adversary), the cheap face, spring tolerance, families 6–9. One gram is unresolved (10 reference successes, protocol needs 24). Checks: `test_priced_sim.py` confirms the profile carries each priced part (sensor fields, 3 N dither through the drive's own N/A, 2.6 kN/m spring, 150 N/m pivot, zero output friction), that the dither is 0.98 of the drive's friction band, that the encoder step at the pad (0.03 µm) times the spring is 78 µN, under the 4.9 mN Touch tolerance, and recomputes every retention from the per-case file within 0.001. Files: `revc/out/affordable/team/econ/priced_sim_24_0.csv` and `_detail.csv`.

## Capability per dollar

Retention points per $100 per hinge (calculation from simulated retention on 48 transfer devices, families 1–5 and 10 only):

| Design | Retention | Full $ | Points per $100 |
|---|---:|---:|---:|
| reference | 100% by definition | 923.23 | 10.8 |
| cheap_bench | 91.5% | 420.14 | 21.8 |
| bench_cell | 91.2% | 300.74 | 30.3 |
| n20_capstan_hall2 | 89.4% | 158.27 | 56.5 |
| n20_capstan_cell | 93.9% | 159.14 | 59.0 |
| n20_capstan_cell, priced mechanics (24 development devices, econ) | 94.6% | 159.14 | 59.4 |

The simulations behind the last three rows keep parts of the reference that the priced bill replaces (cable, face). Mech found a ±10% catalogue series spring performs as well as the reference cable (0.93–0.96 against 0.96, 16 development devices), which supports the substitution but is not the same run. A lift needs two hinges.

## Candidate architectures

Bills in `revc/force/affordable/team/econ/bom.csv`, minutes and maintenance in `archs.csv`, prices with URL and date in `prices.csv`. Labor includes board bring-up and robot integration shares.

| Design | Total | Tier | Hinge parts | Labor (min) | Boards | Robot | Station | Maint./yr | Capability evidence |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| reference | 923.23 | >500 | 409.46 | 227.81 (270) | 239.25 | 3.33 | 43.38 | 3.30 | baseline |
| cheap_bench | 420.14 | 500 | 243.21 | 114.28 (131) | 9.47 | 9.79 | 43.38 | 2.70 | 91.5% [87.9, 94.9], One gram 56% (adversary, 48 transfer) |
| bench_cell | 300.74 | 500 | 163.11 | 98.25 (112) | 10.03 | 9.79 | 19.56 | 2.70 | 91.2% [87.7, 94.6], One gram 52% (adversary, 48 transfer) |
| gimbal_cell | 205.48 | 250 | 70.86 | 92.34 (105) | 12.92 | 9.79 | 19.56 | 2.70 | cogging needs a map (motors) |
| roller_cell | 180.20 | 250 | 76.39 | 67.03 (75) | 7.43 | 9.79 | 19.56 | 2.76 | HOLD.md, with the reference sensor |
| gimbal_lean | 160.28 | 250 | 49.65 | 71.25 (80) | 10.03 | 9.79 | 19.56 | 1.85 | cogging needs a map (motors) |
| **n20_capstan_cell** | **159.14** | 250 | 53.32 | 71.25 (80) | 5.22 | 9.79 | 19.56 | 19.35 | **93.9% [90.4, 97.1], One gram 68% (adversary, 48 transfer)** |
| n20_capstan_hall2 | 158.27 | 250 | 53.00 | 71.25 (80) | 4.67 | 9.79 | 19.56 | 19.35 | 89.4% [85.7, 92.9], One gram 68%, Squeeze 71% (adversary, 48 transfer) |
| micro_cell | 152.76 | 250 | 39.83 | 75.47 (85) | 8.11 | 9.79 | 19.56 | 11.57 | FIT0483 0/8 tracking without friction compensation (simaudit) |
| n20_cell_enc | 149.48 | 150 | 39.44 | 75.47 (85) | 5.22 | 9.79 | 19.56 | 9.12 | 150:1 class fails |
| n20_cell | 139.36 | 150 | 34.86 | 67.03 (75) | 8.11 | 9.79 | 19.56 | 9.12 | 150:1 class 88.9%, One gram 52% (adversary, 48 transfer) |
| servo_cell | 139.30 | 150 | 43.30 | 58.59 (65) | 7.43 | 10.42 | 19.56 | 7.37 | STS3215 output encoder 0.64 (motors, 24 dev) |
| n20_cell_direct | 136.47 | 150 | 34.86 | 67.03 (75) | 5.22 | 9.79 | 19.56 | 9.12 | 150:1 class fails |
| n20_steel | 131.22 | 150 | 34.38 | 62.81 (70) | 4.67 | 9.79 | 19.56 | 9.12 | 150:1 class fails |
| servo_hall | 122.16 | 150 | 42.26 | 45.94 (50) | 3.98 | 10.42 | 19.56 | 7.37 | STS3215 output encoder 0.64 (motors) |
| n20_hall | 114.06 | 150 | 29.88 | 50.16 (55) | 4.67 | 9.79 | 19.56 | 9.12 | 150:1 class fails |
| n20_cur | 95.70 | 100 | 24.18 | 37.50 (40) | 4.67 | 9.79 | 19.56 | 9.12 | sensorless fails (sensing, learn) |
| xl330_cur | 86.22 | 100 | 39.36 | 19.38 (20) | 0.62 | 7.29 | 19.56 | 8.75 | sensorless fails; XL330 0.55 even with a bridge (motors) |
| servo_cur | 80.03 | 100 | 33.18 | 19.38 (20) | 0.62 | 7.29 | 19.56 | 7.37 | sensorless fails |

Mechanical choices follow mech (17:05): the three leading designs use a crossed-strip flexure output pivot ($1.50 allowance of feeler stock) instead of ball bearings, which still cost One-gram, and a catalogue series spring ($1.50 allowance). The Hall variant adds $1.50 of guide blades for a folded double parallelogram. The other N20 designs keep two $3.50 ball bearings; they fail for other reasons. Wild's macro-mini trim (17:10: about $2 of parts and 15 minutes, gear friction ×3 robustness) would add $14.91 per hinge (calculation: (2 + 15 × 0.75) × 9/8).

## Tier table

`tiers.csv`. Optimistic: half the minutes, 48 hinges per robot, station over 800 hinges. Pessimistic: twice the minutes, yield 0.7. Unmarked designs fail a capability constraint. ★ marks `n20_capstan_cell` (94% simulated, fails only the One-gram floor). ◆ marks a design with simulated retention above 90% but One-gram below the floor.

| Tier | Base (batch 8) | Optimistic | Pessimistic |
|---:|---|---|---|
| $25 | empty | empty | empty |
| $50 | empty | servo_cur | empty |
| $75 | empty | servo_cur, xl330_cur, n20_cur, n20_hall | empty |
| $100 | servo_cur, xl330_cur, n20_cur | + servo_hall, n20_steel, micro_cell, n20_cell, servo_cell, n20_cell_direct, n20_cell_enc, n20_capstan_hall2 | empty |
| $150 | + servo_hall, n20_hall, n20_steel, n20_cell, servo_cell, n20_cell_direct, n20_cell_enc | + ★n20_capstan_cell ($100.55), gimbal_lean, gimbal_cell, roller_cell | servo_cur, xl330_cur |
| $250 | + ★n20_capstan_cell, n20_capstan_hall2, gimbal_lean, micro_cell, gimbal_cell, roller_cell | + ◆bench_cell | + servo_hall, n20_cur, n20_hall, n20_steel, servo_cell |
| $500 | + ◆bench_cell, ◆cheap_bench | + ◆cheap_bench | + the rest, including ★n20_capstan_cell ($292.24), except ◆bench_cell and ◆cheap_bench |

## Sensitivity

USD per accepted hinge (`scenarios.csv`). "Production" is batch 48, 48 per robot, station over 800, half the minutes and yield 0.95. It is a what-if, not a forecast.

| Design | Original | Full | Gain st. | Dead-wt st. | Batch 1 | Batch 48 | 48/robot | 8/robot | ½ min | 2× min | Yield 0.7 | Station/8 | Free labor | Production |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| reference | 805 | 923 | 894 | 883 | 1430 | 919 | 922 | 930 | 809 | 1151 | 1131 | 1314 | 689 | 735 |
| cheap_bench | 334 | 420 | 371 | 362 | 695 | 420 | 414 | 444 | 363 | 534 | 538 | 811 | 299 | 301 |
| bench_cell | 249 | 301 | 276 | 267 | 501 | 299 | 294 | 325 | 252 | 399 | 386 | 477 | 199 | 215 |
| gimbal_lean | 124 | 160 | 150 | 141 | 251 | 158 | 154 | 184 | 125 | 232 | 198 | 336 | 86 | 95 |
| n20_capstan_cell | 123 | 159 | 149 | 140 | 258 | 155 | 153 | 183 | 124 | 230 | 198 | 335 | 85 | 92 |
| n20_capstan_hall2 | 122 | 158 | 148 | 139 | 259 | 154 | 152 | 182 | 123 | 230 | 198 | 334 | 84 | 91 |
| n20_cell_direct | 103 | 136 | 122 | 113 | 213 | 134 | 131 | 160 | 103 | 204 | 168 | 313 | 66 | 74 |
| servo_cell | 106 | 139 | 125 | 116 | 216 | 138 | 133 | 165 | 110 | 198 | 172 | 315 | 77 | 81 |
| n20_cur | 66 | 96 | 86 | 76 | 141 | 95 | 90 | 119 | 77 | 133 | 114 | 272 | 55 | 51 |
| servo_cur | 52 | 80 | 74 | 65 | 119 | 80 | 75 | 101 | 70 | 99 | 97 | 256 | 57 | 46 |

- **Batch size barely matters above eight.** 8 → 48 moves the leading designs by $1.86–$4.13. A batch of one costs 57–67% more, from whole packs and single-unit prices.
- **The station choice is worth $19.** Calib's dead-weight station saves $19.46 per hinge against the basic station (capital $16.25, operator minutes $3.21).
- **Station life matters most for cheap designs.** A $1,565 station serving only 8 hinges charges $196 each instead of $19.56.
- **Minutes and the labor rate dominate.** Doubling the minutes adds $71 to the leading designs; halving saves $35.

### Uncertainty over the allowances

A Monte Carlo draw (2,000 samples per design, fixed seed) varies every allowance at once: labor minutes and allowance prices × lognormal (σ = 0.4), listed prices × 0.9–1.25, yield 0.70–0.97, station life 20–400 hinges (log-uniform), $45/h fixed. The spreads are my guesses, chosen to lean pessimistic (`uncertainty.csv`, `uncertainty_deadweight.csv`).

| Design | Station | P10 | Median | P90 | P(≤ $100) | P(≤ $150) | P(≤ $250) |
|---|---|---:|---:|---:|---:|---:|---:|
| reference | original | 851 | 1047 | 1315 | 0.00 | 0.00 | 0.00 |
| cheap_bench | basic | 407 | 497 | 629 | 0.00 | 0.00 | 0.00 |
| bench_cell | basic | 291 | 358 | 451 | 0.00 | 0.00 | 0.01 |
| gimbal_lean | basic | 140 | 190 | 261 | 0.00 | 0.17 | 0.87 |
| gimbal_lean | dead weight | 124 | 165 | 226 | 0.01 | 0.35 | 0.95 |
| n20_capstan_cell | basic | 139 | 188 | 257 | 0.00 | 0.17 | 0.88 |
| n20_capstan_cell | dead weight | 123 | 162 | 224 | 0.01 | 0.36 | 0.96 |
| n20_capstan_hall2 | basic | 140 | 187 | 253 | 0.00 | 0.17 | 0.89 |
| n20_capstan_hall2 | dead weight | 123 | 162 | 222 | 0.01 | 0.37 | 0.96 |
| servo_cur | basic | 69 | 93 | 135 | 0.60 | 0.96 | 1.00 |

The median stays above $150 for every design with a force sensor and a 90%-class result. $150 is reachable but is not the likely outcome of a first build.

### Minute budget per tier

Largest build plus calibration minutes per hinge that still fits, everything else at base (`minute_budget.csv`). Negative: even zero minutes cannot fit.

| Design | Now | $75 | $100 | $150 | $250 |
|---|---:|---:|---:|---:|---:|
| cheap_bench | 131 | −278 | −248 | −189 | −71 |
| bench_cell | 112 | −156 | −126 | −67 | 52 |
| gimbal_lean | 80 | −21 | 9 | 68 | 186 |
| n20_capstan_cell | 80 | −20 | 10 | 69 | 188 |
| n20_capstan_hall2 | 80 | −19 | 11 | 70 | 189 |

Published benchmark for the minutes: the LEAP Hand authors report that assembly "takes around 4 hours" and cost 2000 USD, and their policy reads 16 joint angles from the motors ([arXiv:2309.06440](https://ar5iv.labs.arxiv.org/html/2309.06440), checked 2026-12-16). That is about 15 minutes per servo axis by the designers, before any force calibration. My 20-minute servo allowance is consistent with it. The 70–131 minute allowances for designs with separate sensors and capstans have no published benchmark. The 80 minutes of `n20_capstan_cell`: motor, back-shaft magnet and encoder board 15; capstan winding and tension 20; link, pad, spring and flexure pivot 15; load cell mounting 10; wiring 10; calibration operator 10. The reference allows 85 minutes for its hinge kit alone.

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

Per-hinge shares at full boundary (`lines_full.csv`). An 8-channel brushed board (4 × DRV8833 at $1.3752, an STM32G431 at $5.63 at quantity 3, an MSPM0 monitor, $12 fabrication and assembly allowance, $1.50 per channel passives) costs $4.67 per hinge; adding an ADS131M08 for load cells makes it $5.22. JLCPCB's published assembly fees (setup $25.56, stencil $8.21, $1.53 per component feeder, [fetched 2026-12-16](https://jlcpcb.com/help/article/pcb-assembly-price)) are consistent with my $60 per-order allowance. The bare board price was not checked. Robot items (supply $35, cutoff $60, board order $60, host $80, all allowances) cost $9.79 per hinge at 24 and $4.90 at 48. Going from 24 to 48 hinges per robot saves $4.58–$6.73 per hinge. Going down to 8 costs $21–$25 ($23.44 for `n20_capstan_cell`). Embedded's lean schedule (17:09: float32, 10 kHz current loop, 5 kHz position loop, 1 kHz force shaping, 0.964 = native) means one MCU per board is plausible; doubling MCUs would add $0.70–$1.05 per hinge in any case.

## DIY cash

A hobbyist building two or eight working hinges with one rejected build, single-unit prices, whole packs, a 5-board PCB minimum, $10 shipping per vendor and calib's dead-weight station ($60.06 Kern 200 g M1 weight at an assumed 1.27 USD/GBP plus a $25 printed fixture). No host (existing laptop). Personal time is reported, not charged (`diy.csv`).

| Design | Cash for a pair | Per working hinge | Cash for eight | Per hinge | Hours for a pair |
|---|---:|---:|---:|---:|---:|
| reference (drive kept at 24-axis allocation) | 1,732 | 866 | 5,335 | 667 | 17.5 |
| cheap_bench | 1,069 | 534 | 2,366 | 296 | 10.6 |
| bench_cell | 870 | 435 | 1,740 | 217 | 9.6 |
| gimbal_lean | 567 | 284 | 832 | 104 | 8.0 |
| n20_capstan_cell | 539 | 270 | 837 | 105 | 8.0 |
| n20_capstan_hall2 | 548 | 274 | 847 | 106 | 8.0 |
| servo_cur | 294 | 147 | 470 | 59 | 5.0 |

For a pair, the fixed robot items (supply, cutoff, PCB minimum, station) are most of the cash. Calib found per-unit gain must be set to about 1% against a reference, so a kitchen scale is not enough. The weight's M1 tolerance was not read from a standard, and the gravity fixture's friction was not simulated (calib).

## Maintenance and computation

Replacement allowances, no field data: brushed motors 50% per year, smart servos 25%, BLDC 5%. That is $19.35 per hinge-year for the Pololu designs, $9.12 for the $7 N20, $7.37 for the servo, $1.85–$2.70 for the GM2804 and $3.30 for the reference. Over three years a Pololu brushed design adds about $58, more than a third of its installed cost; the brushless `gimbal_lean` adds $6. Brush and gear wear is the open question that most separates brushed from brushless designs on lifetime cost: adversary (17:07) found friction ×2 removes One-gram and Track unless friction is re-identified and the dither re-sized. Calib's free-air breakaway test (1.6 s, own sensors) re-identifies it on geared drives (median estimate/true 1.05) but fails on the GM2804 without a cogging map. I price that test at zero labor because the robot runs it itself. Host computation is $3.33 per hinge. Per-hinge learning on an owned workstation is not material unless it takes more than about an hour of exclusive use.

## Price verification

Fetched on 2026-12-16 from vendor pages (LCSC and Pololu read in a browser): DRV8833PWPR $1.5911/1, $1.085/100; TMAG5273A1QDBVR $3.386/1; MLX90393SLW-ABA-011-RE $2.3898/1, $1.5437/100; STM32G431CBU6 $5.6308/1, $4.0541/260; ADS131M08IPBSR $4.4135/1; TMC6300-LA-T $5.596/1 (reference price, out of stock); AS5600-ASOM $1.569/1 (out of stock); MT6701CT-STD-R $1.6427/1 (reference price, out of stock); Waveshare N20 with Hall encoder $6.99/1, $6.31/100; Pololu 2365 $23.95/1; Pololu 3071 10:1 HPCB extended shaft $27.45/1, $25.25/5, $21.38/100 (the HP #2211 is $24.95/1; #3061 without extended shaft $26.45/1); ST3215 $16.99–$21.99 (variant split not shown, $21.99 charged); DYNAMIXEL XL330-M288-T $27.49; K&J D21B-N52 $1.68 per 10; Rice Lake 195671 M1 500 g–1 g set $820 list. The integrator's `prices.csv` (same date) supplied the Phidgets 3132, OPA2388, FIT0483, GM2804, RollerCAN and feeler stock. Reference items come from `revc/force/shop.csv`. DigiKey, Mouser and RS blocked automated reads with a bot check. I did not try to bypass it.

**Search-engine snippets were wrong by 2.5× to 5×.** They gave about $0.64 for both the DRV8833 and the TMAG5273. The vendor pages show $1.59 and $3.39 at quantity one. Do not use search snippets as prices.

## Failed hypotheses

1. *"A $25 finger is possible if the parts are cheap enough."* Falsified on this boundary: $54.82 at zero labor, $33.38 at zero labor and production scale. Calculation.
2. *"Batch size is a major lever."* Falsified above eight: 8 → 48 moves the leading designs by $1.86–$4.13. Calculation.
3. *"Per-finger electronics cost about the same as shared boards."* Falsified at 8 hinges per robot: +$21–$25 per hinge. Calculation.
4. *"A cheap motor is what makes the finger cheap."* Falsified: from `cheap_bench` to `gimbal_cell` the reference sensing package and machined mechanics account for $215 with their labor. The motor change to `gimbal_lean` accounts for $17 of parts. Calculation.
5. *"Current sensing is a free force sensor."* Falsified by sensing and learn (simulation). It would have been the cheapest route ($80–$96).
6. *"The cheapest N20 (150:1, $6.99) with a load cell reaches $150 and 90%."* It prices at $136.47, but its class reaches 88.9% with One gram 52% (adversary). Money was not the binding constraint.
7. *"Two Hall sensors on a spring are as good as a load cell for $1.50 less."* Falsified in simulation: 89.4% and Squeeze 71% against 93.9% on the same drive (adversary 17:09–17:10).
8. *"Run the priced drive and sensor together myself."* I queued a 32-device drive-plus-sensor run at 17:04 and cancelled it unstarted at 17:13, because adversary had run the same pairs on 48 transfer devices. I reused the script for the priced mechanics instead (above).
9. *"Ball bearings at the output cost capability that a flexure pivot saves."* Not seen on these 24 development devices: 8 mN of bearing friction and a 150 N/m pivot gave identical results (94.6%). The pivot is kept on price, not on capability.

## What this does not cover

- No supplier quote, measured assembly time or measured yield. Minutes, yield, station, supply, cutoff, host, board fabrication and mechanical parts are allowances.
- No shipping, duty or tax in the commercial figures. DIY shipping is a $10-per-vendor allowance.
- No station displacement probe for gear presliding (calib 17:10 says it is needed to believe geared One-gram numbers). No cogging-map procedure for the gimbal designs.
- Protection is a $60 per robot allowance plus one MSPM0 monitor per board. Whether that meets the independent-protection requirement is the embedded investigator's question.
- The priced design has been simulated with its own spring and pivot only on development devices, with the reference's face. Families 6–9 are not in the bench. Manip (16:49) found in its reduced model that lift and slip need no extra sensor, release needs a placement observable a pad sensor can provide, and obstruction detection within 15 ms fails for every cheap sensor tried.
- Ratings of the ST3215, XL330, N20, Pololu 3071, TMC6300, DRV8833, MT6701, MLX90393 and Phidgets 3132 were not checked against datasheets here. No rating or resolution is claimed. Whether the TMC6300 can drive a GM2804, and whether an MT6701 and magnet fit a bare GM2804 rotor or the Pololu back shaft, are unverified.
- Temperature compensation of Hall gain (adversary 16:58), presliding identification (simaudit 16:55) and dither tuning per unit (motors 16:56) would add station minutes. At $0.84 per minute per accepted hinge, 10 extra minutes add $8.44.
- A lift uses two hinges. All figures are per hinge.

## Reproduce

```sh
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.econ.cost
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.econ.tables
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.econ.test_cost revc.force.affordable.team.econ.test_priced_sim
# simulation (heavy, about 1 minute each, through the queue):
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.econ.priced_sim 24 0
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.econ.priced_sim 24 0 springs
```

Price a new design without editing the CSVs (keys from `prices.csv`):

```sh
python3 -B -c "from revc.force.affordable.team.econ import cost; print(round(cost.quote({'gm2804_bare':1,'mt6701':1,'load_3132':1}, {'tmc6300':8,'ads131m08':1,'stm32g431':2}, minutes=70, calib=10)['total'],2))"
```

Outputs in `revc/out/affordable/team/econ/`: `scenarios.csv`, `breakdown_full.csv`, `lines_full.csv`, `minute_budget.csv`, `tiers.csv`, `diy.csv`, `sensing_increment.csv`, `uncertainty.csv`, `uncertainty_deadweight.csv`, `tables.md`.
