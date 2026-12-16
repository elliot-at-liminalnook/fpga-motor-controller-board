# Economics (investigator 9, slug `econ`): what one accepted hinge costs to install

**Status: draft v8 (17:45 EST 2026-12-16). Component prices were fetched today. Labor minutes, yield, the station, the robot infrastructure and most mechanical parts are allowances. Tables come from `tables.py` (`revc/out/affordable/team/econ/tables.md`). Numbers are calculations unless labelled otherwise. No number here is a quote or a measurement.**

## Conclusion

**A finger that passes every protocol floor in simulation can be priced at $140–$159 per accepted hinge at a batch of eight, about one sixth of the reference's $923 on the same boundary.** It is `n20_capstan_cell` with control's creep term: 96.05% retention [94.0, 97.9] on 96 unseen transfer devices, One gram 80% (40 of 50), Squeeze 96.3%, families 1, 2, 4 and 10 at 100% (adversary 17:31, control 17:29). The fix that got it there is software and costs nothing per hinge. Nothing here is measured, and the simulation kept the reference's cable and face.

- **The design: `n20_capstan_cell`, $159.14** on the full boundary (basic station), **$149.17** with a gain-only weight set, **$139.69** with calib's dead-weight station. Without any station it would be $131.14, but calib found that is not enough (next bullets). Parts: a Pololu 10:1 HPCB micro gearmotor with extended motor shaft (#3071, $27.45 at 1, pololu.com 2026-12-16), a magnetic encoder on the motor's back shaft, a 10:1 printed Dyneema capstan, a 2 kN/m catalogue series spring, a crossed-strip steel flexure output pivot (≤ 60–100 N/m, mech 17:30), a Phidgets 3132 bar load cell read directly by a shared ADS131M08, and a shared 8-channel DRV8833 board.
- **With its own spring and pivot (my simulation, 24 development devices, without the creep term):** 94.6% at 2.6 kN/m and 95.8% [90.8, 100] at 2 kN/m, against 95.8% with the reference cable. The priced mechanics cost nothing measurable here; the spring rate is a free choice worth several points (1.5 kN/m 90.0%, 4 kN/m 92.9%).
- **The station is not optional.** On the same design with hidden per-unit variation (cell gain 10% sd), tare alone keeps 29.2%; one station gain step brings 84.3%; adding the own-sensor breakaway friction test brings 92.1% (calib 17:29). Even with a 1%-class cell, tare alone keeps 85.2% on this design against 91.6% with one station gain point (calib 17:40). Phidgets lists the 3132's rated output as 800 µV/V ± 800 nV/V (0.1%, phidgets.com, read 2026-12-16), but its siblings list ±15% and calib treats the figure as a possible typo. Price a station.
- **A cheaper route, $114–$134, is weaker.** `micro_lean_enc` (DFRobot FIT0483 100:1 at $11.90, motor-shaft encoder, load cell on the link, no capstan) is $134.00 full, $114.54 with the dead-weight station. With its stock encoder (`micro_lean`, $125.12) my run gave 92.8% [87.0, 97.5] on 24 development devices, but the creep term then cuts its One gram from 8 to 4 (motors 17:35); with a motor-shaft encoder it keeps 8 of 8 (motors). Its friction band is 1.3 times the load (motors), so it depends on dither more, and friction ×3 drops the FIT0483 to 57.6% (adversary 17:25). Not simulated on transfer as priced.
- **The Hall-spring variant is not worth its $0.87 saving.** Two MLX90393 on a steel spring scored 89.4% (adversary, transfer) and 82.6% on tune with Squeeze 68% (sensing 17:32), needs magnet temperature compensation and a multi-point station curve (sensing 17:18).
- **Cheaper designs fail on physics, not money.** Sensorless designs ($80–$96) fail every bench family (sensing, learn). Smart servos as sold fail with their output encoders (STS3215 0.64, XL330 0.55; motors 17:07).

**Tier answers.**

1. **$25: impossible.** The cheapest built design costs $54.82 at zero labor at batch eight, and $33.38 at zero labor in a production what-if (batch 48, 48 hinges per robot, station over 800 hinges, yield 0.95). Shared station, supply, cutoff, board order and driver board alone exceed $25.
2. **$50: impossible with paid labor.** The cheapest design with a force sensor (`micro_lean`) costs $63.15 at batch eight with zero labor and $68.28 in the production what-if with half the minutes paid. Only production scale with zero labor ($40.64) gets under $50.
3. **$75: only as a production what-if, and only for the weaker FIT0483 route** (`micro_lean_enc` $74.19, `micro_lean` $68.28). The leading design is $91.80 at production scale.
4. **$100: not at batch eight.** The cheapest design that keeps One-gram with the creep term is `micro_lean_enc` at $114.54 with the dead-weight station. `n20_capstan_cell` reaches $91.80 only at production scale.
5. **$150 (primary target): met in simulation, on price with a cheap station.** `n20_capstan_cell` with the creep term passes every floor on 96 transfer devices (96.05%) and costs $139.69 with the dead-weight station or $149.17 with a gain-only weight set; $159.14 with the basic station misses. Over the allowance uncertainty P(≤ $150) is 0.36 with the dead-weight station (median $162). `micro_lean_enc` is $114.54–$134.00 (P(≤ $150) 0.70 with the dead-weight station) but has weaker evidence.
6. **$250: fits with margin** (`n20_capstan_cell` P(≤ $250) 0.88 basic station, 0.96 dead-weight station).
7. **$500: fits the bench's GM2804 finger with the reference's mechanics and sensing** (`cheap_bench`, $420.14; 91.5%, One gram 56%).

**Labor is the largest lever.** Each 10 minutes per hinge costs $8.44 (9 starts per 8 accepted at $45/h). The station choice is worth $19, but some station is required (calib 17:40). The motor is 10–18% of the surviving designs' cost. Batch size above eight moves totals by about $4 or less.

**The reference costs $923.23 on the full boundary**, not $805.02. COST.md left out yield loss ($71.50), station capital ($43.38) and a host share ($3.33). For a 24-hinge robot, hinges only: reference $22,158; `cheap_bench` $10,083; `n20_capstan_cell` $3,819.

**What this does not show.** No priced design has been simulated with its own face, or with its own mechanics on transfer devices. Families 6–9 are in no priced comparison. Geared designs need in-service friction re-identification and dither re-sizing as gears wear (adversary 17:07, motors 17:10). Calib's 1.6 s free-air breakaway test does this from the robot's own sensors (calib 17:08), so I price its labor at zero. Believing a geared One-gram result needs gear presliding identified with a station displacement probe (calib 17:10); calib found a 1 µm dial indicator at $481–$501 (Transcat search), which would add about $6.13 per hinge over 80 hinges (calculation, not in the totals). Manip (17:32) found the leading candidate fails Put-down (F9 0/96) without a placement observable; that remedy is not priced.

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

Full boundary, USD per accepted hinge. Capability is simulated retention on unseen transfer devices (adversary), families 1–5 and 10, unless marked.

| Step | Total | Capability | What is still assumed |
|---|---:|---|---|
| `cheap_bench`: reference hinge and press kits, GM2804, shared TMC6300 board | 420.14 | 91.5% [87.9, 94.9], One gram 56% (48) | Reference mechanics and sensing |
| `bench_cell`: reference sensing package ($80 of bridge, ADS1235, TMP117, IMU, excitation, overload check; 46 min) replaced by a $6 Phidgets 3132 | 300.74 | 91.2% [87.7, 94.6], One gram 52% (48) | Sensor model is the adversary's Phidgets-like rig |
| `gimbal_lean`: bare GM2804 + motor encoder, printed capstan, spring, pivot, Phidgets cell; 80 min | 160.28 | not simulated as priced; 5:1 capstan multiplies cogging (motors) | Cogging map in the controller (control 17:21 has one) |
| **`n20_capstan_cell`**: Pololu 3071 10:1 + 10:1 capstan + back-shaft encoder, spring, pivot, Phidgets cell, **with the creep term** | **159.14** | **96.05% [94.0, 97.9], One gram 80%, all floors pass (96)** | Reference cable and face in that run; dither 3 N; rigid stick |
| same, without the creep term | 159.14 | 93.9% [91.7, 96.1], One gram 66% (96) | |
| same, gain-only weight set | 149.17 | as above | Calib 17:29: station gain step + breakaway friction test 92.1% under hidden unit spread |
| same, calib's dead-weight station | 139.69 | as above | Gravity-fixture friction not simulated (calib) |
| `micro_lean_enc`: FIT0483 + motor-shaft encoder + cell on the link, no capstan | 134.00 | not simulated as priced; One gram 8/8 of dev references with creep (motors 17:35) | Magnet fits the FIT0483 motor shaft (unverified); wear sensitivity |
| `micro_lean`: same with the stock encoder | 125.12 | 92.8% [87.0, 97.5] (24 dev, econ, no creep); creep cuts One gram 8→4 (motors) | |
| *Branch:* Hall spring instead of the cell | 158.27 | 89.4% (48), Squeeze 71% | Fails |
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

**Stock-encoder geared drives with the same priced mechanics** (`priced_sim 24 0 geared`; motors' dither sizes; 2.6 kN/m spring, 150 N/m pivot, Phidgets-like cell, tare): FIT0483 100:1 with its stock encoder and 8 N dither (`micro_lean`, $125.12) 92.8% [87.0, 97.5] (Fragile 22/24, Squeeze 17/20, One gram 8 of 10); Pololu 150:1 with 10 N dither (`hpcb_lean`, $145.31) 90.6% [84.3, 95.7] (Fragile 20/24, Squeeze 16/20). Both are below the N20 capstan drive in the same run (94.6%) and neither was run with the creep term, which motors found halves the stock-encoder FIT0483's One gram. With the 2 kN/m spring (`geared2`): FIT0483 93.5% [87.5, 97.9] (Fragile 23, Squeeze 17/20), Pololu 150:1 91.3% [84.2, 96.9], against 95.8% for the N20 capstan drive at 2 kN/m. Squeeze is where the FIT0483 loses.

**Spring rate is a free choice worth several points** (`priced_sim 24 0 springs`, same priced design C, only the catalogue rate changed): 1.5 kN/m 90.0% [82.5, 96.2] (Squeeze 14/20: the soft spring runs out of the 8 mm travel), **2.0 kN/m 95.8% [90.8, 100]** (Fragile 24/24, Squeeze 19/20), 2.6 kN/m 94.6%, 4.0 kN/m 92.9% (Fragile 22, Track 23). A ±10% catalogue spring around 2 kN/m stays inside the good band; the spring costs the same either way. Sensing (17:24) reached the same conclusion from the other side: Squeeze in this bench is mainly a travel problem.

Touch, Hold and Track are 24/24 in every config of the first table. What this adds to the adversary's transfer result: the priced mechanics cost about one point on these devices, all of it in Fragile, and the 8 mN bearing and the 150 N/m pivot cost the same here. The pivot stays in the bill because it is $5.50 cheaper and mech found bearing friction harmful elsewhere. What it does not cover: transfer devices (reserved for the adversary), the cheap face, spring tolerance, families 6–9. One gram is unresolved (10 reference successes, protocol needs 24). Checks (all runs): `test_priced_sim.py` confirms the profile carries each priced part (sensor fields, 3 N dither through the drive's own N/A, 2.6 kN/m spring, 150 N/m pivot, zero output friction), that the dither is 0.98 of the drive's friction band, that the encoder step at the pad (0.03 µm) times the spring is 78 µN, under the 4.9 mN Touch tolerance, and recomputes every retention from the per-case file within 0.001. Files: `revc/out/affordable/team/econ/priced_sim_24_0{,_springs,_geared,_geared2}.csv` and their `_detail.csv`.

## Capability per dollar

Retention points per $100 per hinge (calculation from simulated retention; families 1–5 and 10 only):

| Design | Retention | Devices | Full $ | Points per $100 |
|---|---:|---|---:|---:|
| reference | 100% by definition | | 923.23 | 10.8 |
| cheap_bench | 91.5% | 48 transfer | 420.14 | 21.8 |
| bench_cell | 91.2% | 48 transfer | 300.74 | 30.3 |
| n20_capstan_cell, no creep term | 93.9% | 96 transfer | 159.14 | 59.0 |
| n20_capstan_cell, creep term | 96.05% | 96 transfer | 159.14 | 60.4 |
| n20_capstan_cell, creep term, dead-weight station | 96.05% | 96 transfer | 139.69 | 68.8 |
| micro_lean (priced mechanics, no creep) | 92.8% | 24 development | 125.12 | 74.2 |

Each row's simulation keeps some reference parts the bill replaces (cable and face for the transfer rows; face for `micro_lean`). The `micro_lean` row is on development devices and gets worse with the creep term, so it is not comparable with the row above it. A lift needs two hinges.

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
| n20_capstan_cell | 159.14 | 250 | 53.32 | 71.25 (80) | 5.22 | 9.79 | 19.56 | 19.35 | with creep term 96.05% [94.0, 97.9], all floors pass (adversary, 96 transfer) |
| n20_capstan_hall2 | 158.27 | 250 | 53.00 | 71.25 (80) | 4.67 | 9.79 | 19.56 | 19.35 | 89.4% [85.7, 92.9], One gram 68%, Squeeze 71% (adversary, 48 transfer) |
| micro_cell | 152.76 | 250 | 39.83 | 75.47 (85) | 8.11 | 9.79 | 19.56 | 11.57 | FIT0483 0/8 tracking without friction compensation (simaudit) |
| n20_cell_enc | 149.48 | 150 | 39.44 | 75.47 (85) | 5.22 | 9.79 | 19.56 | 9.12 | 150:1 efficiency fails |
| hpcb_lean | 145.31 | 150 | 52.14 | 58.59 (65) | 5.22 | 9.79 | 19.56 | 21.85 | 90.6% [84.3, 95.7] priced mechanics, 24 dev (econ) |
| n20_cell | 139.36 | 150 | 34.86 | 67.03 (75) | 8.11 | 9.79 | 19.56 | 9.12 | 150:1 class 88.9%, One gram 52% (adversary, 48 transfer) |
| servo_cell | 139.30 | 150 | 43.30 | 58.59 (65) | 7.43 | 10.42 | 19.56 | 7.37 | STS3215 output encoder 0.64 (motors, 24 dev) |
| n20_cell_direct | 136.47 | 150 | 34.86 | 67.03 (75) | 5.22 | 9.79 | 19.56 | 9.12 | 150:1 fails |
| micro_lean_enc | 134.00 | 150 | 36.61 | 62.81 (70) | 5.22 | 9.79 | 19.56 | 11.57 | FIT0483 + motor enc + 8 N dither + creep: One gram 8/8 rigid, 6/6 presliding of dev refs (motors 17:35) |
| n20_steel | 131.22 | 150 | 34.38 | 62.81 (70) | 4.67 | 9.79 | 19.56 | 9.12 | 150:1 fails |
| micro_lean | 125.12 | 150 | 31.95 | 58.59 (65) | 5.22 | 9.79 | 19.56 | 11.57 | 92.8% [87.0, 97.5] priced mechanics, 24 dev (econ); creep term cuts its One gram 8->4 (motors 17:35) |
| servo_hall | 122.16 | 150 | 42.26 | 45.94 (50) | 3.98 | 10.42 | 19.56 | 7.37 | STS3215 output encoder 0.64 (motors) |
| n20_lean | 119.59 | 150 | 26.43 | 58.59 (65) | 5.22 | 9.79 | 19.56 | 9.12 | proxy: Waveshare gearbox not modelled |
| n20_hall | 114.06 | 150 | 29.88 | 50.16 (55) | 4.67 | 9.79 | 19.56 | 9.12 | 150:1 fails |
| n20_cur | 95.70 | 100 | 24.18 | 37.50 (40) | 4.67 | 9.79 | 19.56 | 9.12 | sensorless fails (sensing, learn) |
| xl330_cur | 86.22 | 100 | 39.36 | 19.38 (20) | 0.62 | 7.29 | 19.56 | 8.75 | sensorless fails; XL330 0.55 even with a bridge (motors) |
| servo_cur | 80.03 | 100 | 33.18 | 19.38 (20) | 0.62 | 7.29 | 19.56 | 7.37 | sensorless fails |

Mechanical choices follow mech: the leading designs use a crossed-strip spring-steel flexure output pivot ($1.50 allowance of feeler stock; mech 17:30 asks for ≤ 60–100 N/m and metal, because printed flexure hysteresis acts as a dead band) and a $1.50 catalogue linear series spring (mech 17:35: a linear 2 kN/m spring beats the reference's progressive cable on 32 tune devices, 0.954 against 0.898). Ball bearings are not an alternative once the creep term is on: 4 mN of hinge friction cuts the candidate's One gram to 36% (adversary 17:39), although without the creep term it cost about one point (mech 17:21). The Hall variant adds $1.50 of guide blades for a folded double parallelogram. The other N20 designs keep two $3.50 ball bearings; they fail for other reasons. Wild's macro-mini trim (about $2 of parts and 15 minutes) would add $14.91 per hinge (calculation: (2 + 15 × 0.75) × 9/8).

## Tier table

`tiers.csv`. Each cell lists the designs that newly fit that tier. Optimistic: half the minutes, 48 hinges per robot, station over 800 hinges. Pessimistic: twice the minutes, yield 0.7. All at the basic station; the dead-weight station takes $19.46 off each. Unmarked designs fail a capability constraint or have no result. ★ `n20_capstan_cell`: passes every floor on 96 transfer devices with the creep term. ◇ FIT0483 route: partial development-device evidence. ◆ above 90% on transfer but One-gram below the floor without the creep term (not re-run with it).

| Tier | Base (batch 8) | Optimistic | Pessimistic |
|---:|---|---|---|
| $25 | empty | empty | empty |
| $50 | empty | servo_cur | empty |
| $75 | empty | + xl330_cur, n20_cur, n20_hall, ◇micro_lean, n20_lean | empty |
| $100 | servo_cur, xl330_cur, n20_cur | + servo_hall, n20_steel, micro_cell, n20_cell, servo_cell, n20_cell_direct, n20_cell_enc, n20_capstan_hall2, hpcb_lean, ◇micro_lean_enc | empty |
| $150 | + servo_hall, n20_hall, n20_steel, n20_cell, servo_cell, n20_cell_direct, n20_cell_enc, ◇micro_lean, hpcb_lean, n20_lean, ◇micro_lean_enc | + gimbal_cell, roller_cell, gimbal_lean, ★n20_capstan_cell | servo_cur, xl330_cur |
| $250 | + micro_cell, gimbal_cell, roller_cell, gimbal_lean, ★n20_capstan_cell, n20_capstan_hall2 | + ◆bench_cell | + servo_hall, n20_cur, n20_hall, n20_steel, servo_cell, ◇micro_lean, n20_lean, ◇micro_lean_enc |
| $500 | + ◆cheap_bench, ◆bench_cell | + ◆cheap_bench | + micro_cell, gimbal_cell, roller_cell, n20_cell, n20_cell_direct, n20_cell_enc, gimbal_lean, ★n20_capstan_cell, n20_capstan_hall2, hpcb_lean |

## Sensitivity

USD per accepted hinge (`scenarios.csv`). "Production" is batch 48, 48 per robot, station over 800, half the minutes and yield 0.95. It is a what-if, not a forecast.

| Design | Original | Full | Gain st. | Dead-wt st. | No st. | Batch 1 | Batch 48 | 48/robot | 8/robot | ½ min | 2× min | Yield 0.7 | Station/8 | Free labor | Production |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| reference | 805 | 923 | 894 | 883 | 880 | 1430 | 919 | 922 | 930 | 809 | 1151 | 1131 | 1314 | 689 | 735 |
| cheap_bench | 334 | 420 | 371 | 362 | 353 | 695 | 420 | 414 | 444 | 363 | 534 | 538 | 811 | 299 | 301 |
| bench_cell | 249 | 301 | 276 | 267 | 258 | 501 | 299 | 294 | 325 | 252 | 399 | 386 | 477 | 199 | 215 |
| gimbal_lean | 124 | 160 | 150 | 141 | 132 | 251 | 158 | 154 | 184 | 125 | 232 | 198 | 336 | 86 | 95 |
| n20_capstan_cell | 123 | 159 | 149 | 140 | 131 | 258 | 155 | 153 | 183 | 124 | 230 | 198 | 335 | 85 | 92 |
| n20_capstan_hall2 | 122 | 158 | 148 | 139 | 130 | 259 | 154 | 152 | 182 | 123 | 230 | 198 | 334 | 84 | 91 |
| hpcb_lean | 111 | 145 | 135 | 126 | 117 | 234 | 141 | 139 | 169 | 116 | 204 | 181 | 321 | 83 | 85 |
| micro_lean_enc | 100 | 134 | 124 | 115 | 106 | 208 | 132 | 128 | 157 | 103 | 197 | 165 | 310 | 68 | 74 |
| micro_lean | 93 | 125 | 115 | 106 | 97 | 193 | 124 | 119 | 149 | 96 | 184 | 154 | 301 | 63 | 68 |
| n20_lean | 88 | 120 | 110 | 100 | 92 | 183 | 118 | 114 | 143 | 90 | 178 | 146 | 296 | 58 | 62 |
| n20_cur | 66 | 96 | 86 | 76 | 68 | 141 | 95 | 90 | 119 | 77 | 133 | 114 | 272 | 55 | 51 |
| servo_cur | 52 | 80 | 74 | 65 | 56 | 119 | 80 | 75 | 101 | 70 | 99 | 97 | 256 | 57 | 46 |

- **"No st." is shown for completeness only.** Calib (17:40) found tare alone loses about 6 points on the leading design even with a 1%-class cell.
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
| cheap_bench | dead weight | 358 | 429 | 527 | 0.00 | 0.00 | 0.00 |
| bench_cell | basic | 291 | 358 | 451 | 0.00 | 0.00 | 0.01 |
| bench_cell | dead weight | 261 | 318 | 395 | 0.00 | 0.00 | 0.06 |
| gimbal_lean | basic | 140 | 190 | 261 | 0.00 | 0.17 | 0.87 |
| gimbal_lean | dead weight | 124 | 165 | 226 | 0.01 | 0.35 | 0.95 |
| n20_capstan_cell | basic | 139 | 188 | 257 | 0.00 | 0.17 | 0.88 |
| n20_capstan_cell | dead weight | 123 | 162 | 224 | 0.01 | 0.36 | 0.96 |
| n20_capstan_hall2 | basic | 140 | 187 | 253 | 0.00 | 0.17 | 0.89 |
| n20_capstan_hall2 | dead weight | 123 | 162 | 222 | 0.01 | 0.37 | 0.96 |
| hpcb_lean | basic | 127 | 170 | 230 | 0.00 | 0.29 | 0.95 |
| hpcb_lean | dead weight | 111 | 146 | 196 | 0.03 | 0.56 | 0.98 |
| micro_lean_enc | basic | 114 | 156 | 218 | 0.03 | 0.44 | 0.97 |
| micro_lean_enc | dead weight | 99 | 132 | 183 | 0.10 | 0.70 | 0.99 |
| micro_lean | basic | 104 | 147 | 206 | 0.07 | 0.53 | 0.98 |
| micro_lean | dead weight | 90 | 122 | 169 | 0.21 | 0.79 | 1.00 |
| n20_lean | basic | 99 | 140 | 200 | 0.10 | 0.61 | 0.99 |
| n20_lean | dead weight | 84 | 116 | 163 | 0.30 | 0.84 | 1.00 |
| n20_cur | basic | 78 | 110 | 155 | 0.37 | 0.88 | 1.00 |
| n20_cur | dead weight | 65 | 86 | 116 | 0.74 | 0.99 | 1.00 |
| servo_cur | basic | 69 | 93 | 135 | 0.60 | 0.96 | 1.00 |
| servo_cur | dead weight | 60 | 76 | 98 | 0.92 | 1.00 | 1.00 |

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
| hpcb_lean | 65 | −18 | 11 | 71 | 189 |
| micro_lean_enc | 70 | 0 | 30 | 89 | 207 |
| micro_lean | 65 | 6 | 35 | 94 | 213 |
| n20_lean | 65 | 12 | 42 | 101 | 220 |
| n20_cur | 40 | 15 | 45 | 104 | 223 |
| servo_cur | 20 | 14 | 44 | 103 | 221 |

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
| reference | 1,732 | 866 | 5,335 | 667 | 17.5 |
| cheap_bench | 1,069 | 534 | 2,366 | 296 | 10.6 |
| bench_cell | 870 | 435 | 1,740 | 217 | 9.6 |
| gimbal_lean | 567 | 284 | 832 | 104 | 8.0 |
| n20_capstan_cell | 539 | 270 | 837 | 105 | 8.0 |
| n20_capstan_hall2 | 548 | 274 | 847 | 106 | 8.0 |
| hpcb_lean | 538 | 269 | 831 | 104 | 7.2 |
| micro_lean_enc | 488 | 244 | 684 | 85 | 7.5 |
| micro_lean | 476 | 238 | 646 | 81 | 7.2 |
| n20_lean | 461 | 231 | 602 | 75 | 7.2 |
| n20_cur | 441 | 220 | 570 | 71 | 6.0 |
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
10. *"A stock-encoder FIT0483 at $125 matches the capstan design."* Not supported: 92.8% against 94.6% on the same 24 development devices, and the creep term that lifts the capstan design to all floors makes the stock-encoder FIT0483 worse (motors 17:35).

## What this does not cover

- No supplier quote, measured assembly time or measured yield. Minutes, yield, station, supply, cutoff, host, board fabrication and mechanical parts are allowances.
- No shipping, duty or tax in the commercial figures. DIY shipping is a $10-per-vendor allowance.
- No station displacement probe for gear presliding (calib 17:10 says it is needed to believe geared One-gram numbers). No cogging-map procedure for the gimbal designs.
- Families 6–9: manip (17:32) found the leading candidate drops every delayed-support object on Put-down (F9 0/96) without a placement observable; finger tilt or a pad sensor is the proposed remedy and is not priced. Obstruction (F8) needs a force sensor of about 2 mN rms at ≤ 2–4 ms (manip 17:25), which the Phidgets-class cell is assumed but not shown to meet.
- Wear: the leading design loses One-gram once gear friction grows about 25–35% unless friction is re-identified and the dither re-sized (adversary 17:29). With the creep term it is more fragile (friction ×1.2: One gram 3 of 16; adversary 17:39); re-identification plus dither re-sizing restores it (96.8%). The robot's own 1.6 s breakaway test does this (calib), priced at zero labor; no wear-rate data exists for these gearboxes, so the interval is unknown.
- Protection is a $60 per robot allowance plus one MSPM0 monitor per board. Whether that meets the independent-protection requirement is the embedded investigator's question.
- The priced design has been simulated with its own spring and pivot only on development devices, without the creep term, with the reference's face. The transfer result with the creep term kept the reference cable and face.
- Ratings of the ST3215, XL330, N20, FIT0483, Pololu 3071, TMC6300, DRV8833, MT6701, MLX90393 and Phidgets 3132 were not checked against datasheets here. No rating or resolution is claimed. Whether the TMC6300 can drive a GM2804, and whether an MT6701 and magnet fit a bare GM2804 rotor, the Pololu back shaft or the FIT0483 motor shaft, are unverified. The Phidgets 3132 ± 800 nV/V rated-output figure is as printed on the vendor page and looks unusually tight; it was not checked against a datasheet or real cells.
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
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.econ.priced_sim 24 0 geared
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.econ.priced_sim 24 0 geared2
```

Price a new design without editing the CSVs (keys from `prices.csv`):

```sh
python3 -B -c "from revc.force.affordable.team.econ import cost; print(round(cost.quote({'gm2804_bare':1,'mt6701':1,'load_3132':1}, {'tmc6300':8,'ads131m08':1,'stm32g431':2}, minutes=70, calib=10)['total'],2))"
```

Outputs in `revc/out/affordable/team/econ/`: `scenarios.csv`, `breakdown_full.csv`, `lines_full.csv`, `minute_budget.csv`, `tiers.csv`, `diy.csv`, `sensing_increment.csv`, `uncertainty.csv`, `uncertainty_deadweight.csv`, `tables.md`.
