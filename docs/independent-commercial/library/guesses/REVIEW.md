# Review of the guess register

**Verdict: the register is mostly sound, but four of its claims must be changed before anyone acts on them.** The largest result, that the example load is not a weight at the hand, survives. Two files contradict each other about the brake, and the one that is ranked as the conclusion is wrong.

The four:

1. **The brake maker does state ±20 %.** [rank.md](rank.md) finding 4 says it does not. It read the 2022 edition. The 2023 edition, also in our folder, says it in words.
2. **The "normal push" of 113 to 136 N is a maximum effort.** [stops.md](stops.md) S1 calls it normal. The limit it is compared with is also reached far earlier than 100 N, because the sum forgot the gear.
3. **The 95 mΩ battery that switches the clamp on is nine single cells.** [electrical.md](electrical.md) presents that as ordinary hard braking. A robot with 24 joints is unlikely to carry so small a pack (0.6 kg of cells).
4. **"The motor's own drag is missing" partly counts it twice.** [mechanics.md](mechanics.md) adds 0.8 to 2.5 N·m to a friction figure that was measured with a motor inside.

Written 2026-12-23 by a reader who did not write the four files. Nothing was run. Project numbers are our simulation or estimates. Hand sums are shown.

## Words

- **Off its path:** the stop board's rule that the joint may not be more than 0.10 rad from its order.
- **In series:** two springs one behind the other. Their twists add up, so together they are softer than either.
- **Cells in parallel:** cells side by side. Twice as many halve the resistance.

## Claims checked

"Upheld" means that I opened the source and the number is there with its conditions, or that I repeated the sum.

### Would change what is built

| File, finding | Claim | Verdict | Evidence |
|---|---|---|---|
| mechanics 1, 3; rank 1 | 17.28 N·m with 0.18 kg·m² needs at least 17 kg within 10 cm | **Upheld** | (17.28 ÷ 9.81)² ÷ 0.18 = 17.2 kg. 0.18 ÷ 1.761 = 0.102 m. Values in `joint/outside/data.py` 21. The motor origin, 30 A × 0.08 × 8 × 0.9, is in words in `studies/faults/joints.py`. The 0.18 is in `studies/gearing/catalog.py`, JOBS |
| rank, headline | A real arm "lengthens our main stop by about half" | **Corrected: by 30 to 50 %** | +48 % uses the weakest ordinary brake, 4 N·m. With rank's own three steps and a middling 5.5 N·m brake I get 82 mm and 113 mm, +37 %. mechanics gets 93 and 122 mm, +31 % |
| mechanics 2 and rank table | 122 mm and 145 mm for the same case | **Both sums right, not comparable** | Different brake (5.5 against 4 N·m) and different brake start (one step against two). Quote a range, not either number |
| mechanics 4; rank 2 | A 0.7 kg·m² arm needs 63 or 65 A, "over the 60 A limit" | **Corrected** | The sums hold. But 60 A is a setting of ours (`data.py` 34). ODrive's motor page allows **80 A for 3 s**. It is an overload of today's setting, not proof that motor and gear are too small. rank leaves out friction, so its job needs more than 65 A |
| rank 4 | mayr states no ±20 % on brake times | **Refuted** | B.8981.EN of **23/11/2023**, p. 18: "Typical switching time tolerances are ±20 %." Saved as `docs/datasheets/revc/mayr-8981.pdf`. The 15/11/2022 edition in `docs/datasheets/rev-e/` lacks the sentence, so the search was honest but used the old sheet. `brake.py` and `holdarm/parts.py` credit the maker correctly |
| stops S5 | Mean values, typical ±20 %, coil up to 1,200 V, text says warm and table says cold | **Upheld** | Same 2023 page. BFK458 size 06: 15 + 13 = 28 ms, Tab. 10, p. 29 |
| stops S1 | "A normal push" passes the limit; reached at 100 N | **Corrected twice**, see [below](#the-push-in-numbers) | The paper's subjects pushed as hard as they could for 5 s. Our own [WATCHMORE](../../topics/WATCHMORE.md) lines 117 to 119 shows healthy arms leaving the path with pushes of **at most 50 N** |
| stops, design change 1 | Tune the limits with a person pushing 180 N | **Refuted as a target** | 180 × 0.4 + 17.3 = 89 N·m. The drive gives 60 × 1.225 = 74 N·m at 50 °C, the nominal brake 60. The joint cannot hold that push, so no limit can make it healthy |
| stops S2 | A 113 N push can trip the two other angle limits on a soft gear | **Upheld as a sum, incomplete** | 62.5 ÷ 807 = 77 mrad and 45.2 ÷ 807 = 56 mrad are right. Missed: 62.5 N·m is also more than the nominal brake's 60 N·m, so only friction keeps the brake from slipping |
| stops S3 | The angle chip's factory pulse setting | **Corrected later** | MA600 Rev. 1.0: PWMF = 1 is 1 kHz, register 0x08 is 192, whose PWMF bit is 1. But Table 29 puts no pulse on any pin as delivered. The successor chip is unverified: its only sheet found is confidential |
| stops S6 | Test the brake at 1.3 times the load, every 8 hours or shift | **Upheld, with a nuance** | DGUV FBHM-005, points 2.2 and 2.3 (pp. 9 and 10 of our German copy). mayr's own note gives the factor as **1 to 1.3**. So our page's 1.0 is weak, not against the maker |
| stops S13 | The 100 ms "computer quiet" rule never acts before the 20 ms permission | **Upheld** | `watcher.c`, `host_s`; `image/settings.py`, PERMIT_MS = 20; VIRTUALJOINT table: 18.5 ms |
| stops S10 against electrical, contradiction row 1 | 20 ms "can stay"; 20 ms contradicts our 50 ms | **Unresolved conflict** | See [below](#where-the-four-files-disagree) |
| electrical 1 | 15 mΩ a cell is a resellers' figure, unverified | **Corrected: it is the maker's** | Molicel product data sheet 1.2, "DC (50%SOC) 15 mΩ", saved as `docs/datasheets/library/cells_molicel_p45b.pdf`. The same sheet allows **13.5 A** charge. |
| electrical 2, design change 1 | At 95 mΩ the clamp works "in ordinary hard braking" | **Corrected** | See [below](#the-battery-in-numbers) |
| electrical 7 | The joint's current sensors are perfect | **Upheld** | `sense={}` in `data.py` 32; `studies/capstone/joint.hpp` falls back to zero. Worse than reported: `joint/SPEC.md` 109 lists "sensor noise" among the estimates, as if there were some |
| mechanics 5 | Motor drag of 0.8 to 2.5 N·m is missing | **Corrected** | See [below](#the-motor-drag-in-numbers) |
| mechanics 13 | A brake stop can load the gear above the brake's own torque, perhaps 135 to 180 N·m | **Upheld as a warning** | An independent route agrees. Before the brake the gear carries 17.28 − 0.18 × 47.5 = 8.7 N·m. A sudden step to 70 swings a spring up to 70 + 61 = 131. For the heavy arm: 94 + 89 = 183. The brake builds up over some ms, so real peaks should be lower |

### Would change a number or a label

| File, finding | Verdict | Evidence |
|---|---|---|
| mechanics 7 (AK80-9 friction) | **Upheld** | arXiv 2110.01562, III-C: 0.37 N·m, 8.8 %, 95 % of errors under 0.39 N·m, filter at 2 Hz |
| mechanics 8 (Neugart idle torque) | **Upheld** | Catalogue table, two-stage rows: 0.10 and 0.15 to 0.25 N·m |
| mechanics 10; rank 6 (1614) | **Upheld** | arXiv 1806.10632: spring constant "was calculated to be 1614 Nm/rad". Hip ratio 5. Its authors tuned the damping to a test, and the torque then matched. So the value is calculated, but not wholly untested |
| mechanics 10; rank 7 (printed gears) | **Upheld** | arXiv 2510.07197: 242.7 and 201.6 N·m/rad. arXiv 2611.24142, Table II: 822 and 1,394. All four are 3D-printed plastic |
| mechanics 12 (rotor probably too light) | **Upheld as an estimate** | `mpat.html`: MAD 8318, 0.646 kg, 5.85e-4 kg·m². One neighbour out of four that the project's own rule lists. The other three give factors of 0.25 to 0.29, below our 0.30. "Probably low" is too strong; "may be low" fits |
| mechanics 14 (holding current 11.4 to 15.6 A) | **Upheld as a bound** | 16.51 ± 2.57 N·m over 1.225 N·m/A. 15.6 A is the edge, not the expected reading |
| mechanics, contradiction row BENCHDAY 67 | **Partly out of date** | `studies/benchday/marks.json` now passes 0.17 to 1.05 N·m. The page now says the same. The objection stands |
| rank 8 against mechanics 11 | **Both upheld** | 480 N·m/rad is for lowering in 0.4 s, 550 for lifting in 0.3 s. Use 550, the harder healthy job |
| rank 10 ("three rotor inertias, 5 times apart") | **Corrected: two values, 1.7 times apart** | mechanics 12 says the 1.0e-4 is one default for **all** motors in that sheet. It is not a value for this motor and we do not use it. 5.33e-4 and 3.2e-4 (`reve/lab/landing.py`) remain |
| rank 11 (22 and 2 of 76) | **Upheld** | [ROBOTSTOP](../../topics/ROBOTSTOP.md) line 3 |
| rank 12; electrical 7 (0.36 A) | **Upheld** | `simulation_fixture.h`, comment (1): 0.62 ÷ √3. Off by default |
| rank, HOLDARM table | **Upheld** | I repeated all four falls: 53, 56, 453 and 225 mm. The 450 mm case turns by 1.1 rad, where constant gravity no longer holds |
| electrical 4 (battery chip) | **Upheld** | BQ76952: 1.012 to 5.566 V, 10 to 6,753 ms |
| electrical 5 (36 capacitors of 4.7 µF; 4,000 µF limit) | **Upheld** | Schematic values counted; `overvoltage-fault-34.md` 58. The limit is for the maker's own power boards, as the file says |
| electrical 6 (dead time) | **Upheld, confidence medium at most** | Code comment and `fet_thermal_model.h` 181, 689: the 0.33 is per switching edge, so 0.33 ÷ 0.8 = 412 ns is the right division. FDMT80080DC: 0.8 V typical at 36 A. The gate-side sum rests on a 2 V figure from a forum summary |
| electrical 7 (gain and drift) | **Upheld** | DRV8353: 19.4 to 20.6 V/V; 10 µV/°C typical, no maximum |
| electrical 8 (Go2) | **Upheld** | arXiv 2611.22231: 1.90 W an actuator, fitted by the authors, and 43.9 W in total |
| stops S4 (torque not guaranteed) | **Upheld** | B.8981.EN p. 15, notes 1 to 3 |
| stops S7 (2.0 ms) | **Upheld** | `limits.json`: 33.88 and 31.85 ms |
| stops S8 (coil) | **Upheld** | Worked line repeated: 74 ms and 4.0 ms |
| stops S10 (Linux) | **Upheld** | arXiv 2604.19275, Table 4: worst 8.6 to 9.4 ms at ordinary priority. The real-time kernel alone does not help: 9.0 ms. Priority does |
| stops S11 (150 pF/m) | **Upheld** | Beckhoff page, column not named, as stated |
| stops S12 (timer) | **Upheld** | SN74LVC1G123, 5.8 and 5.9: 100 to 110 µs at 10 kΩ and 10 nF |
| stops S14 (85 stops an hour) | **Upheld** | 4.74 ÷ 0.0556 h = 85 |

## The push in numbers

**The rule trips at roughly 45 to 80 N, not 100.** stops divides by the drive's stiffness only. The board uses its own sensor on the joint, so the gear's twist counts too.

- Deflection = push ÷ 400 + (push + 17.28) ÷ gear stiffness + half the play. The robot computer's order allows for the weight but not for the gear's twist (`joint/host.py` 41).
- Nominal gear, 1,614 N·m/rad and 10 mrad: the weight and play already use 10.7 + 5 = 15.7 mrad. The rest, 84.3 mrad, is used up at 84.3 ÷ (2.5 + 0.62) = 27 N·m, or **68 N**.
- With friction helping, about **80 N**.
- Softest gear and most play, 807 and 30 mrad: 21.4 + 15 = 36.4 mrad are gone at once. 63.6 ÷ (2.5 + 1.24) = 17 N·m, or **43 N**.
- This fits our own page. VIRTUALJOINT line 171 says that the arm yields by up to 0.10 rad when somebody leans on it, and its pushes stop at 50 N. rank's card 6 says the same. So stops S1 contradicts rank.

**What this does to the advice.** The conclusion grows stronger: a moderate push is enough. The reason given was wrong. The remedy should be a rule that subtracts the expected twist, as in ROBOTPACK line 5, and a stated largest push. It should not be 180 N.

## The battery in numbers

**With two or more P45B cells side by side, the clamp should stay silent in that braking case.** This counts the cells alone, at the maker's 15 mΩ and room temperature.

| Pack of nine in series | Resistance | Weight of cells |
|---|---:|---:|
| 1 side by side | 135 mΩ | 0.6 kg |
| 2 | 68 mΩ | 1.3 kg |
| 4 | 34 mΩ | 2.5 kg |
| 7 | 19 mΩ | 4.4 kg |

- The crossing at 95 mΩ is right as a sum. It needs 135 ÷ 95 = 1.4 cells side by side, a full battery, and two heavy joints returning 647 W each at once. The register itself calls that power a bound.
- So "20 mΩ is optimistic" stands. "The clamp works in ordinary braking" does not. Leads, connectors, cold and age add resistance, so two cells side by side leaves little room.
- The jumping robot weighs 23.5 kg in all. Its cell count and pack size are not given. Scaling its resistance by cells in series assumes the same number side by side as ours. That gives **one example, not a likely value**.
- **Missed in that same paper:** its battery protection did have timed current limits, and the authors raised them from 4,640 W for 23 ms to 7,356 W for 80 ms. That is published evidence that the battery's own protection must be planned with the robot. It concerns drawing current, not returning it.
- Flat pouch cells, common in small robots, are not considered at all. I could not search for their figures.

## The motor drag in numbers

**The fixed friction is probably too low, but by less than the headline says.**

- The drag figures are on the maker's page as quoted, and the scaling by weight is right: 2.5, 1.6 and 0.8 N·m.
- But 0.37 N·m was measured on a gear **with its motor**. The same paper turned the unpowered output with under 0.5 N·m. So that motor's drag is under 0.5 ÷ 9 = 0.056 N·m at its shaft, and it is already inside our figure.
- mechanics says so itself in finding 6. Its headline, its register row "zero" and its card C then add the full drag on top.
- Fair range for the total fixed friction: between 0.6 and about 3 N·m. The upper end needs the M8325s to drag like the MAD 8318, for which there is no evidence either way.
- Card D, the bare motor on a bench, settles it. Card C must not add its drag to an unchanged G1.

## Where the four files disagree

| Question | File against file | Which to follow |
|---|---|---|
| Does mayr state ±20 %? | rank no, stops yes | **stops** |
| Push that trips the path rule | stops 100 N, rank 50 N or less | **rank**, and the sum above |
| Permission of 20 ms | stops: can stay. electrical: contradicts 50 ms. stops S13 itself proposes about 60 ms | **Open.** stops shows that a measured computer was at most 9.4 ms late in 40 s. electrical shows that a planted 20 ms pause stopped three of three arms ([CAPSTONE](../../topics/CAPSTONE.md) line 103). Neither says how often a real 20 ms pause happens. A longer permission also lets a silent joint run on longer |
| Rotor values for the M8325s | rank three, mechanics two | **mechanics** |
| Distance with a realistic arm | rank 145 mm, mechanics 122 mm | Neither. Run card A with brakes drawn as usual |

## What I would tell the builder

1. **Keep:** describe the arm as a body and make a second prediction before ordering. This is the best result of the register.
2. **Changed later:** name the exact angle chip in the parts list, program its pin setting and pulse rate, and read both back at start.
3. **Keep:** the flange of 100 N·m needs a run with the strongest brake before it is bought.
4. **Change:** strike rank finding 4 and its contradiction row. The brake range of 24.3 to 31.9 ms does have the maker's tolerance behind it. It is still "typical", so a measured brake remains worth its place as number 2.
5. **Change:** tune the path rule for pushes that the joint can hold, and subtract the expected twist.
6. **Change:** choose the pack size first, then its resistance. Do not drop nine cells because of the 95 mΩ sum. The maker's advice on charge level remains the better reason.
7. **Nothing here overturns the bought drive.** I looked for such a point and found none.

## Not checked

- **Contrary evidence by web search.** The shared search budget was used up. I had planned searches on play and efficiency of the REV gear, rotor inertia and drag of the M8325s, and pack resistance of legged robots. "Nobody has published this" in mechanics 9 is therefore **neither confirmed nor refuted**. REV's load page does lack play, efficiency and input speed.
- The push paper, the two Linux papers, the printed-gear papers, the AK80-9 paper, the jumping robot, ODrive's page and Beckhoff's page were read through a page reader, not by eye. mayr, MPS, TI, onsemi, Molicel, DGUV, Neugart, Capler-Leg and the Go2 table were read as text from the PDF.
- The MIT thesis on battery packs for legged robots: only its abstract opened. It is still the best lead for the battery.
- The LAPP capacitance row, the SMCJ warm-diode sum, the Kendrion permanent-magnet sheet, the mjbots bus timing, and the servo logs.
- rank's table "Agreements that prove nothing" and its judgement of which headlines survive. I checked only the ones named above.
- No simulation result was replayed. All peaks and distances here are hand sums.
