# Guess register: motor, gear, load and friction of the virtual joint

**The least noticed guess is the load, not the gear.** The model pairs 17.28 N·m of weight with 0.18 kg·m² of inertia. A hanging body can only do that if it weighs at least 17 kg and sits within 10 cm of the joint. A 4.4 kg weight at the 0.4 m hand gives the same torque with four times the inertia. No machine of the virtual joint ever varied this pairing.

Five more results matter:

- **The motor's own drag is missing.** Three measured motors of similar type, scaled by weight, suggest 0.8 to 2.5 N·m at the joint. The model's whole fixed friction is 0.61 N·m.
- **The gear stiffness was borrowed from a cable drive.** Its authors calculated it. No stiffness, play or friction figure for the chosen gear was found.
- **The rotor inertia is probably guessed low.** A lighter motor of about the same diameter is published above our middle value.
- **The shock of a brake stop can pass the brake's own torque.** The 100 N·m force flange may be too small for the strongest brake. This needs a run.
- **The locked holding current is only right for one way of arriving.** After a lift, the same healthy joint could read about 15.6 A, outside the locked 10.8 to 12.9 A.

**What does not move:** stop distances at top speed barely depend on friction or rotor inertia. By hand, each moves them by less than about 6 %. Nothing found here overturns the advice to buy the drive. It does mean that several published distances belong to a load nobody has described.

Everything about the joint is **our simulation or an estimate**. The new numbers on this page are **hand calculations**. No program was run. Written 2026-12-23.

## Words

- **Inertia** (kg·m²): how hard something is to spin up or stop. A rotor's inertia counts at the joint multiplied by the gear ratio squared, here 225.
- **Fixed friction:** the part of friction that is there without load. **Load friction** grows with the torque carried.
- **Play:** how far the output moves before the teeth touch.
- **Stiffness** (N·m/rad): torque needed to twist the gear by one radian.
- **Drag:** torque lost inside the motor when it turns, from bearings and from its iron being magnetised back and forth.
- **Spread:** the range from which each simulated machine draws its value.

## The register

Paths are under `independent/commercial/`. `data.py` means `joint/outside/data.py`. "Listed" says whether [PARTS](../../../../independent/commercial/joint/outside/PARTS.md) line 26 names it as an estimate that matters.

### Motor

| # | Input | Value | Spread between machines | Where | Stated source | Listed? |
|---|---|---|---|---|---|---|
| M1 | Rotor inertia, bare motor | 5.33e-4 kg·m² | 4.44e-4 to 7.64e-4, even | `data.py` 21, 39 | **Guess:** 0.30 × mass × radius² (line 11) | yes |
| M2 | Gear's input inertia | 1e-5 kg·m² | none | `data.py` 21 | **Guess** (line 11) | no |
| M3 | Inertia of the shaft and hub one must make | left out | none | `PARTS.md` 18 names the parts | not counted | no |
| M4 | Torque lost at high current | halves the magnet strength at 258 A | none | `data.py` 33 | **Guess** from torque per motor volume (line 11) | no |
| M5 | Winding temperature | 50 °C | 20 to 110 °C, even; states use -10 and 110 °C | `data.py` 36, 39; `joint/cases/work.py` 30 | **Guess**; 110 °C is our own ceiling | yes |
| M6 | Magnet weakening | -0.107 % per °C, magnets at 0.6 of the winding's rise | none | `data.py` 27 | first number: one motor measured by others; 0.6: **guess** | no |
| M7 | Motor drag and cogging (magnetic notchiness) | **zero** | none | absent from `data.py` 33 | **not stated anywhere** | no |
| M8 | 24 mΩ, 9.9 µH, 0.083 N·m/A | maker's values | only temperature; part-to-part spread not drawn | `data.py` 21, 33 | maker | not a guess, but the missing spread is |
| M9 | Drive's error in its own torque per ampere | 0 | 0.6 % standard deviation | `data.py` 39 | **no source given** | no |

### Gear and friction

| # | Input | Value | Spread | Where | Stated source | Listed? |
|---|---|---|---|---|---|---|
| G1 | Fixed friction, at the joint | 0.609 N·m | × 0.5 to 1.5 | `data.py` 22, 38 | One bought actuator (0.4057), times 1.5 for a second stage: **guess** | yes |
| G2 | Load friction | 11.9 % of the torque carried | same factor as G1, never separate | `data.py` 22, 38 | Same actuator, plus 2 % for a second stage | yes |
| G3 | Friction when cold and hot | × 1.6 and × 0.8, on top of G1 | none | `joint/cases/work.py` 23, 31 | **Guess** | no |
| G4 | Extra friction from rest | none | none | `bench/plant.hpp` 41 | a default, not stated | no |
| G5 | Friction does not depend on speed, and is the same in both directions | assumed | none | `bench/plant.hpp` 217 | not stated for this joint | no |
| G6 | Stiffness | 1614 N·m/rad | × 0.5 to 1.5 (807 to 2421) | `data.py` 22, 38 | Labelled estimate, **origin not named** | yes |
| G7 | Play | 10 mrad | 2 to 30 mrad, even | `data.py` 22, 38 | **Guess** inside a published range of 2 to 45 | yes |
| G8 | Damping of the gear's spring | about 0.95 N·m·s/rad | follows stiffness and rotor only | `openstack/twin/__init__.py` 82 | **Guess:** "Our estimate" in the code | no |
| G9 | Torque ripple from the teeth | zero | none | `bench/plant.hpp` 55 | not stated for this joint | no |
| G10 | Torque at which a faulty gear slips | 8 N·m | 4 to 14 | `joint/cases/faults.py` 85 | "OUR CHOICE" (line 4) | no |
| G11 | A healthy gear never breaks | assumed | none | no limit in the model | maker's standing load only | in part |

### Load and work

| # | Input | Value | Spread | Where | Stated source | Listed? |
|---|---|---|---|---|---|---|
| L1 | Weight torque, level | 17.28 N·m | 3 % standard deviation | `data.py` 21, 39 | "Example job". Really **30 A × 0.08 × 8 × 0.9**, an older motor's current (`studies/faults/joints.py` 9) | no |
| L2 | Inertia of the load | 0.18 kg·m² | **same factor as L1**, so the ratio never changes | `data.py` 21, 39 | Example job: 90 % of an invented 0.2 (`studies/gearing/catalog.py` 127) | no |
| L3 | Hand distance | 0.4 m | none | `data.py` 36 | Example job | no |
| L4 | Air and bearing drag of the arm | zero | none | `data.py` 36 | not stated | no |
| L5 | One stiff arm, no end stops | assumed | none | `joint/load.py` 1, 10 | stated on the page | partly |
| L6 | Moves | 1 rad in 0.4 or 0.3 s, so 4.7 or 6.3 rad/s at the peak | none | `joint/cases/work.py` 13 | "OUR CHOICE" (line 3) | no |
| L7 | Pushes | ± 20 N·m person, 12 table, 15 knock, 10 hard work | none | `joint/cases/work.py` 16, 18 | "OUR CHOICE" | no |
| L8 | The robot computer knows the nominal load and inertia, not the friction | assumed | none | `joint/host.py` 41 | stated in the file | no |

The controller's damping is also worked out from M1 and L2 (`data.py` 31). If the true inertia is larger, the joint is less damped than intended.

## What each guess moves, and which way

| If this is wrong | These published conclusions move | Direction |
|---|---|---|
| **L2 load inertia too low** | Frozen-drive distance at top speed; planned stop; all falls; shock on the gear; current in moves; the locked prediction | Stops **at speed** get longer. Faults **at rest** get shorter. Falls get much slower. Shock and current rise |
| **L1 weight too low** (a knee may need 35) | Stop distances; whether a hot brake holds; motor heat | All worse |
| **L6 real moves are faster** (the job itself says 12 rad/s) | Every distance at top speed | Much longer |
| **M7 motor drag missing** | Holding current band; pass mark for friction on bench day; force sensing from current; motor and drive heat | Friction readings rise. Stops get slightly **shorter** |
| **M1 rotor heavier than guessed** | Landing shock, acceleration current | Both worse. Shock from a brake stop probably falls a little. Stop distance hardly moves |
| **M4 torque lost sooner** | "Hard work" at 38 to 60 A; the 1 % spare of 15:1 on a bad day | Both worse. Nothing at the locked 12 A changes |
| **M5, M6 hotter winding** | Holding current, heat | At 110 °C torque per ampere is 5.5 % lower than at 25 °C, so current is 5.8 % higher |
| **G1, G2 friction higher** | Holding current after a lift, distance behind the plan | Both worse. Stops get slightly shorter |
| **G3 friction changes with heat** | The 0-of-28 and 1-of-28 false-stop counts | Unknown. The states are wide, but their source is a guess |
| **G4 sticks harder from rest** | Slow moves and small force steps | Worse. Not in any table |
| **G6 gear softer** | False stops by "motor and joint angle apart" (limit 0.065 rad) | More false stops. Below about 550 N·m/rad a healthy quick lift can cross the limit |
| **G7 more play** | The same limit; distance behind the plan | More false stops. 30 mrad is 12 mm at the hand |
| **G8 more damping** | How long the arm rings after a stop | Calms sooner. The page already says ours rings too long |
| **G11 gear breaks in a shock** | "Nothing left to hold the arm" becomes more likely after a hard stop | Worse. Not simulated |

## The hand calculation behind the directions

The drive freezes at top speed, 4.7 rad/s downwards. The arm falls freely for 28 ms, then the brake holds with a constant torque.

- Friction near level: 0.609 + 0.119 × 17.28 = **2.66 N·m**.
- Inertia at the joint: 0.18 + 5.69e-4 × 225 = **0.308 kg·m²**.
- Falling: (17.28 - 2.66) ÷ 0.308 = 47.5 rad/s². After 28 ms the speed is 6.04 rad/s and the arm moved 0.132 + 0.019 = 0.151 rad.
- Braking with a middling brake, 5.5 N·m × 15 = 82.5 N·m: (82.5 + 2.66 - 17.28) ÷ 0.308 = 220 rad/s².
- Braking distance: 6.04² ÷ (2 × 220) = 0.083 rad.
- Total: 0.233 rad × 0.4 m = **93 mm**. The locked simulation says 98 mm in the middle, so the sum is good enough for directions.

The same sum with one input changed:

| Changed input | Frozen at top speed, mm | Frozen while holding still, mm |
|---|---:|---:|
| As modelled | 93 | 9 |
| Rotor inertia 0.43 rule, 7.64e-4 kg·m² | 95 | 8 |
| Friction × 0.5 / × 1.5 | 96 / 91 | 10 / 8 |
| Motor drag of 2.9 N·m at the joint added | 88 | 7 |
| **Load inertia 0.53** (5.9 kg at 0.3 m) | **111** | **4** |
| **Load inertia 0.70** (4.4 kg at 0.4 m) | **122** | **3** |
| Load inertia 1.35 (whole leg at the hip) | 163 | 2 |
| Weight torque 35 N·m, inertia unchanged | 134 | 24 |
| Speed 12 rad/s | 303 | 9 |
| Brake 4 / 7 N·m, for scale | 110 / 85 | 10 / 9 |

The last column assumes that the arm starts from rest, and it leaves out play. The simulation gave 14.3 mm there on one machine (`joint/SPEC.md` 93), so read that column for direction only.

## What it would change in our design

1. **Describe the load as a body, not as two numbers.** Give mass, balance point and inertia. Then run the stop tables with at least three pairings. This is the cheapest correction with the largest effect.
2. **Make a second prediction before anything is bought.** Name the bench arm. If it is a weight on a lever, the present locked prediction does not describe it.
3. **Write how the arm arrives before the holding current is read.** "Brake closed, then opened" and "lifted, then stopped" are two different readings.
4. **Widen the friction pass mark on bench day, or measure the bare motor first.** As written, a healthy joint could fail.
5. **Check the 100 N·m flange again before buying it.** The bounce of the arm on its gear can exceed the torque of the brake (finding 13). A strong brake, and even more a heavier load, may pass the flange's limits.
6. **Do not change the stop boards for this.** Their order of events does not depend on these inputs. Only their distances and motion limits do.
7. **Do not buy a custom drive for this either.** All of these guesses sit outside the drive and would be the same for any drive.

## Findings

**1. The load cannot be a weight at the hand.**
- Value: any body with weight torque G and inertia J has its balance point at most J × g ÷ G from the axis: 0.18 × 9.81 ÷ 17.28 = 0.102 m. Its mass is then at least 17.28 ÷ (9.81 × 0.102) = 17.2 kg. A weight at 0.4 m would be 17.28 ÷ (9.81 × 0.4) = 4.40 kg with 4.40 × 0.4² = 0.70 kg·m².
- Source: `data.py` 21, 36, 39; `joint/load.py` 14. The limit follows from the parallel-axis rule of mechanics.
- Type: code reading and our calculation. Confidence: **high**, because it is pure geometry. It holds for hanging loads. A leg pressed on the floor carries force without that mass, but then a released joint does not fall like this model either.
- Affects: [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), [HOLDARM](../../topics/HOLDARM.md), [BENCHDAY](../../topics/BENCHDAY.md), the locked prediction.

**2. With a weight at the hand, faults at speed go further and falls are slower.**
- Value: frozen at top speed about 122 mm instead of 93 mm, +31 %. A free fall after a broken coupling starts at 17.28 ÷ 0.70 = 24.5 rad/s² instead of 96, a quarter as fast.
- Source: table above. Type: estimate by hand. Confidence: **medium**. The sum matches the simulation within 5 % for the present load, but nobody has run the other loads.
- Affects: VIRTUALJOINT lines 268 to 276 and "Nothing left to hold the arm".

**3. The weight torque comes from a motor, not from a robot.**
- Value: 30 A × 0.08 N·m/A × 8 × 0.9 = 17.28 N·m.
- Source: `studies/faults/joints.py` line 9, in words. Type: code reading. Confidence: **high**.
- Our own robot study needs about 35 N·m per knee in a deep crouch and estimates 1.2 to 1.5 kg·m² at the hip ([ROBOTPACK](../../topics/ROBOTPACK.md) lines 44 and 167, our simulation and estimate).
- Affects: every page that calls 17.3 N·m "the load".

**4. A realistic load also needs more current.**
- Value: raising 1 rad in 0.3 s peaks at 5.77 ÷ 0.3² = 64 rad/s². With 0.18 kg·m² that needs about 40 N·m, or 32 A. With 0.70 it needs about 77 N·m, or **63 A, over the 60 A limit**.
- Source: `joint/cases/work.py` 14 for the move, `data.py` 34 for the limit. Assumes the peak comes near 0.4 rad below level. Type: estimate by hand. Confidence: **medium**.
- Affects: the healthy-work table. "Fast up" would become an overload.

**5. Drag inside the motor is left out, and it may be larger than the fixed friction.**
- Value, measured by the drive maker on its own motors: 0.1272 N·m plus 0.001829 N·m per turn/s (MAD 8318, 0.646 kg), 0.0300 (be8108, 0.230 kg by our catalogue), 0.0129 (mj5208, 0.192 kg).
- Scaled by weight to 0.84 kg and multiplied by 15: **2.5, 1.6 and 0.8 N·m** at the joint before the speed part. The model's fixed friction is 0.61, and 0.91 at most in the ordinary draw.
- Source: `vendor/moteus/docs/mpat.html` lines 2786, 2814, 2870, comments "Measured on 2025-07-10" and 2025-07-11; formula at line 1902. The maker calls it iron loss. Whether bearing drag is inside is not stated.
- Type: maker's measurement for the three motors, **our estimate** for the M8325s. Confidence: **medium** that it is not zero, **low** on the size. Two other motors in the same file, a gimbal motor and a hoverboard hub, scale to only 0.5 and 0.3 N·m.
- The project already uses this drag elsewhere: `studies/gearing/catalog.py` line 21 and `studies/legratio/sweep.py`.
- Affects: `data.py` 33, VIRTUALJOINT, BENCHDAY.

**6. The "1.5 times" for a second stage hides the question of whose friction it is.**
- Value: the measured 0.37 N·m belongs to a gear **and its motor**. If all of it came from the motor, it would be 0.37 ÷ 9 = 0.041 N·m at the shaft, and 0.041 × 15 = 0.62 N·m behind our gear. That already equals our 0.61, with nothing left for two gear stages.
- Source: Nesler and others, [arXiv 2110.01562](https://arxiv.org/abs/2110.01562), section III-C. Type: published measurement, our arithmetic. Confidence: **medium**. The split between motor and gear was not measured.
- Direction: our fixed friction is more likely too low than too high.

**7. The friction source itself is sound, within its limits.**
- Value: 0.37 N·m plus 8.8 % of nominal torque; 95 % of errors under 0.39 N·m; 0 to 25 N·m and 0 to 300 degrees/s; a 9:1 actuator, AK80-9.
- Source: same paper, sections III-B and III-C, equation 3. Type: measured, with a torque sensor. Confidence: **high** for that actuator, **low** for ours. The data were smoothed at 2 Hz, and no temperature or second unit is given.
- The same paper turned the unpowered output by hand with under 0.5 N·m from rest. That agrees with G1 and gives no sign of strong sticking.

**8. A cheap industrial gear drags more at idle than our model.**
- Value: 0.15 to 0.25 N·m at the input for the two-stage Neugart PLE080, and 0.10 for the PLE060. Times 15 this is 2.3 to 3.8 and 1.5 N·m at the joint.
- Source: Neugart PLE catalogue p. 20, "Average idle torque". Type: maker's specification. Confidence: **medium**. The catalogue gives a range over all ratios and refers to a reference input clamp, and sealed gears drag more than open ones.
- Affects: [LEGRATIO](../../topics/LEGRATIO.md), which names the PLE080 as the fallback gear.

**9. Nobody has published friction, play, stiffness or efficiency for the chosen gear.**
- The REV product page, load-rating page and feature page give ratios, weights, 0.65 module, 72 ring teeth and standing loads. They give no efficiency, play, stiffness or top speed.
- Four web searches for tests by users found none. Type: absence after search. Confidence: **medium**. Team forums were reached only through a search engine.
- REV also warns that shock loads can break a gear whose steady torque is within limits.

**10. The stiffness of 1614 N·m/rad belongs to a cable drive.**
- Source: Hwangbo and others, Capler-Leg, [arXiv 1806.10632](https://arxiv.org/abs/1806.10632), text on the transmission's spring constant. The authors **calculated** it from the cable and pulley shape. Type: published calculation. Confidence: **high** about the origin.
- What was measured on planetary gears at 14:1, all 3D-printed: 202 N·m/rad ([COMPAct](https://arxiv.org/abs/2510.07197), Table II), 822 ± 10 and 1394 ± 167 ([BiPathCPG](https://arxiv.org/abs/2611.24142), Table II).
- What a maker states for steel: 7.9 to 10.4 N·m per arcminute, two-stage PLE080 (catalogue p. 20), or about 27,000 to 36,000 N·m/rad.
- The kit's own steel output shaft allows about 3,100 (`data.py` 14, our calculation). So a value from 807 to 2421 is believable, but **no measurement supports the middle**.

**11. A soft gear would cause false stops.**
- Value: a quick lift puts about 27.5 N·m on the gear with the present load. With the worst play, 15 mrad each way, the 0.065 rad limit is reached at 27.5 ÷ 0.050 = **550 N·m/rad**. With 0.70 kg·m² the gear carries about 61 N·m, and even 807 N·m/rad gives 76 + 15 = 91 mrad.
- Source: limit in `joint/outside/boards.py` 26; the board compares the raw angles (`studies/watcher/watcher.c` 47). Type: estimate by hand. Confidence: **medium**.
- [ROBOTPACK](../../topics/ROBOTPACK.md) line 5 found the same trap in a crouching robot and cured it by subtracting the expected twist. The virtual joint's board does not do that.

**12. The rotor inertia is more likely too low than too high.**
- Value: the MAD 8318 is given as 5.85e-4 kg·m² at 0.646 kg. The project's own rule factor of 0.43 for it implies a diameter of about 92 mm, the same as the M8325s. The M8325s weighs 0.84 kg, yet our middle value is lower, 5.33e-4. Scaled by weight it would be 7.6e-4, the top of our spread.
- Source: `vendor/moteus/docs/mpat.html` 2804; `studies/gearing/catalog.py` 14. Type: maker's value for another motor, our scaling. Confidence: **medium**.
- ODrive's motor page and shop page do not give inertia. ODrive's public selection sheet has 1.00e-4, but as one default for **all** motors. Do not quote it for the M8325s.
- Effect: motor inertia at the joint rises from 0.128 to 0.180 kg·m². Landing shock rises. The frozen-drive distance rises by about 2 mm.

**13. The shock on gear and flange can be larger than the brake's own torque.**
- Value: a nominal machine's brake gives 4 × 15 = 60 N·m at the joint. The page reports 84 N·m in simulation without naming the brake, but the matching test uses the nominal machine and demands more than 75. A stiff gear would carry only 44 N·m by hand. The arm's bounce on the springy gear makes it 1.9 times more.
- With the strongest brake, 7 × 15 = 105 N·m, the stiff-gear sums are: 70 N·m with today's inputs, 62 with the heaviest rotor, 80 with a rotor factor of 0.18, and 94 with a load of 0.70 kg·m².
- **If the bounce factor stayed 1.9, that would be about 135 N·m today and 180 N·m with the heavier load.**
- Limits: flange 100 N·m, safe to 120 %, 150 % at most (`joint/outside/sensors.py` 5). Gear 240 N·m, standing only.
- Source for the 84 N·m: `PARTS.md` 20, and the test with the nominal machine in `tests/test_joint_outside.py` 198 to 200. We read the test but did not run it.
- Type: estimate by hand on top of one simulated value. Confidence: **high** that the brake's torque is not an upper limit, **low** on 135 and 180. The bounce changes with stiffness, play and how long the brake slips.
- Affects: `PARTS.md` 20, [BENCHDAY](../../topics/BENCHDAY.md) 215, the choice of the flange.

**14. The locked holding current assumes that friction helps.**
- Value: at 0.3 rad the load is 16.5 N·m and friction 2.57 N·m. One ampere gives 15 × 0.0817 = 1.225 N·m at 50 °C. So the motor may rest anywhere from **11.4 to 15.6 A**. The locked range is 10.8 to 12.9 A, which is the lower end.
- Likely reason: in the simulation the brake opens under a loaded, resting arm. The arm sinks a little, and friction then carries part of it. This is our inference from the numbers. We did not look at a recorded run.
- Evidence that arrival matters: servo logs in LEGRATIO lines 131 to 139 show friction working against the motor after 67 to 79 % of its range when lifting, and helping by 67 to 93 % after lowering.
- Type: estimate by hand and code reading (`joint/core.py` 40, `joint/predict.py` 21). Confidence: **high** for the band, **medium** for how a real bench arrives.
- Heat: 15.6 A heats the winding (15.6 ÷ 11.7)² = 1.8 times more than the locked reading suggests. Both are far below the maker's 40 A in still air.

**15. Torque lost at high current is a guess, but only matters above about 40 A.**
- Value: our rule loses 1 % at 26 A and 5 % at 60 A. The smaller motor in the AK80-9 went from 0.147 to 0.125 N·m/A by 20 A, a 15 % loss.
- Source: `data.py` 33 with the formula in `studies/gearing/catalog.py`; arXiv 2110.01562 section III-C. Type: estimate against a measurement on another motor. Confidence: **low** for the M8325s, because no curve was found.
- Affects: LEGRATIO line 79 already asks for this measurement.

## Contradictions with our pages

| File and line | It says | The source or sum says |
|---|---|---|
| `topics/VIRTUALJOINT.md` 34 | The load is 17.3 N·m "with the hand 0.4 m from the joint" | A reader will picture a weight at the hand. The inertia used rules that out (finding 1) |
| `topics/VIRTUALJOINT.md` 268 | Holding current 10.8 to 12.9 A | Up to about 15.6 A if the arm arrives by lifting. LEGRATIO lines 127 to 129 already say that arrival decides |
| `joint/predict.py` 43 | Two readings outside the range mean an estimate or the model is wrong | One of them can leave the range by procedure alone |
| `topics/LEGRATIO.md` 109 | Back-drive torque at 15:1 is **3.1 N·m** (0.61 plus motor drag) | The virtual joint uses 0.61 N·m. Two of our own models disagree by five times |
| `topics/BENCHDAY.md`, table row "Fixed gear friction" (line 83 on 2026-12-23) | Fixed friction passes from 0.17 to 1.05 N·m | With motor drag, a healthy joint could show 1.4 to 3.1 N·m and fail |
| `topics/BENCHDAY.md` 60 to 72 and 156 | Arm inertia is measured, but it has no pass mark and is not compared with the 0.18 behind the prediction | The locked distances depend on it |
| `joint/outside/PARTS.md` 20 | 105 N·m on the flange "by hand with the strongest brake" | That is the brake's torque through the gear, not an upper limit. The matching test uses an ordinary brake of 60 N·m and already demands more than 75 (finding 13) |
| `topics/GEARING.md` 166 | Test with 5.9 kg at 0.3 m | That is 0.53 kg·m², three times the model's load. Fine for a heat test, wrong for comparing stops |
| `joint/outside/PARTS.md` 26 | Lists the estimates that matter | Leaves out load inertia, motor drag, gear damping, torque lost at high current, and the origin of 1614 |
| `EVIDENCE-MECHANICS.md` 107 | 1,614 is "calculated for a cable leg" | Correct. `data.py` 14 should say so too |
| `studies/landcatch/model.py` 15 | Rotor factor 0.18 to 0.43 | `data.py` 39 draws 0.25 to 0.43 for the same motor |

## What remains unknown

- Rotor inertia, drag, cogging and high-current torque of the M8325s. We looked at the maker's documentation page, shop page, selection sheet and forum threads.
- Friction, play, stiffness, wear and top speed of the REV kit with both stages.
- What the bench arm will really be.
- Whether more load inertia would raise or lower the count of "within 25 mm". Faults at speed get worse and faults at rest get better, so only a run can tell.
- How a planned stop changes with a heavier load. The direction is longer. We give no figure, because drive and brake act together.
- How gear friction changes with temperature. Our ± factors are guesses.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**A. Three loads instead of one**
- Question: do the stop tables survive a realistic load?
- Why: finding 1 touches almost every published distance.
- Method: in `heavy()`, set inertia to 0.18, 0.53, 0.70 and 1.35 kg·m² at 17.28 N·m, on 8 development machines. Give the robot computer the right load. Play frozen, planned stop, silent computer, broken coupling, and all healthy jobs. Record the highest gear torque, also with a 7 N·m brake.
- Expected by hand: frozen at top speed 93, 111, 122, 163 mm; at rest 9, 4, 3, 2 mm. "Fast up" reaches 60 A at 0.70. Highest gear torque with the 7 N·m brake about 135 N·m today and up to 180 at 0.70, both rough.
- Would change our minds: less than 10 % change at top speed, or gear torque under 120 N·m in all cases.
- Load: heavy. Priority: **1**.

**B. Holding current by way of arrival**
- Question: how far apart are the readings after a lift and after the brake opens?
- Why: a healthy joint could fail the locked prediction.
- Method: one nominal machine. Lift 0.2 rad to 0.3 rad, wait 0.5 s, read. Repeat from above.
- Expected by hand: up to 15.6 A and down to 11.4 A.
- Would change our minds: both within 0.5 A.
- Load: light. Priority: **1**.

**C. Motor drag switched on**
- Question: what changes with 0.055, 0.11 and 0.17 N·m of drag at the motor shaft?
- Method: set the unused `coulomb_nm` motor input, which the model already reads (`openstack/twin/__init__.py` 94). Replay healthy work, a frozen drive and the bench-day fit.
- Expected by hand: frozen distance about 5 mm shorter at the top value. Friction reading 1.4 to 3.1 N·m, so the pass mark fails.
- Would change our minds: the bench-day fit still passes.
- Load: light for one machine, heavy for a table. Priority: **2**.

**D. Bare motor on the bench**
- Question: rotor inertia and drag of one M8325s.
- Method: motor clamped, no gear, no lever, nobody in reach, low current limit. Record current at several steady speeds, then during a known acceleration.
- Expected by hand: 0.055 to 0.17 N·m of drag, which is 0.7 to 2.0 A. Inertia 4.4e-4 to 7.6e-4 kg·m².
- Would change our minds: drag under 0.02 N·m (0.24 A), or inertia under 3.5e-4.
- Load: hardware. Priority: **1** once a motor exists.

**E. Gear alone**
- Question: play, stiffness and friction of the 15:1 kit.
- Method: input shaft locked, known weights on a lever at the output, angle read at the output, both directions. Before any power.
- Expected: 2 to 30 mrad; 807 to 2421 N·m/rad. At 20 N·m the twist would be 8 to 25 mrad.
- Would change our minds: under 550 N·m/rad, which breaks the watching limit, or play over 30 mrad.
- Load: hardware, unpowered. Priority: **1** once a gear exists.

**F. Softer gears against the watching limit**
- Question: at which stiffness do healthy jobs stop?
- Method: 250, 400, 550, 807 and 1614 N·m/rad with 30 mrad of play, all healthy jobs, with and without subtracting the expected twist.
- Expected by hand: false stops start near 550 without the correction.
- Would change our minds: none at 400.
- Load: heavy. Priority: **2**.

**G. Torque against current up to 60 A**
- Question: how much torque does the M8325s lose?
- Method: shaft locked, torque flange, short pulses, winding temperature logged.
- Expected: 5 % loss at 60 A by our rule, up to 25 % if it behaves like the small U8.
- Would change our minds: over 10 %. Then the 15:1 bad-day margin is gone.
- Load: hardware. Priority: **2**.

## Sources opened

| Source | What was read |
|---|---|
| `joint/outside/data.py`, `PARTS.md`, `SPEC.md`, `load.py`, `brake.py`, `sensors.py`, `boards.py` (limits), `cases/faults.py`, `cases/work.py`, `predict.py`, the locked prediction | Values, spreads, labels |
| `bench/plant.hpp`, `bench/joints.json`, `openstack/twin/__init__.py`, `studies/watcher/watcher.c` | Parts on friction, play, damping and the angle comparison |
| `studies/gearing/catalog.py`, `studies/legratio/parts.py`, `studies/faults/joints.py`, `studies/landcatch/model.py` | Where the guesses began |
| VIRTUALJOINT, FIRSTJOINT, BENCHDAY, EVIDENCE-MECHANICS; parts of LEGRATIO, GEARING, ROBOTPACK, PACKAGE, HOLDARM, WATCHMORE | Published conclusions |
| [Nesler and others, arXiv 2110.01562](https://arxiv.org/abs/2110.01562) | Section III: tests, friction, inertia |
| [Hwangbo and others, arXiv 1806.10632](https://arxiv.org/abs/1806.10632) | The stiffness passage only |
| [COMPAct, arXiv 2510.07197](https://arxiv.org/abs/2510.07197) | Results section, Tables I and II |
| [BiPathCPG, arXiv 2611.24142](https://arxiv.org/abs/2611.24142) | Table II and test method, **through a page summary**, not line by line |
| moteus `docs/mpat.html`, local copy | Motor entries and the drag formula |
| Neugart PLE catalogue, saved text | Page 20: stiffness, play, idle torque |
| [ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), [ODrive shop page](https://eu.odriverobotics.com/shop/motor-with-encoder-magnet-m8325s-100kv) | M8325s values, through page summaries |
| [ODrive forum 11435](https://discourse.odriverobotics.com/t/m8325s-specifications/11435), [11547](https://discourse.odriverobotics.com/t/motor-caracteristics-m8325s-100kv-minimal-speed/11547), ODrive's public selection sheet | No inertia, drag or cogging figure for this motor |
| REV [load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings), [features](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/system-features), [product page](https://www.revrobotics.com/rev-21-2100/) | Through page summaries. The chart of allowed stage combinations is a picture and was **not read** |

**Not opened:** the test program behind the maker's drag figures, which is not in our copy; the MAD 8318 data sheet; REV's manual as a PDF; the servo logs behind LEGRATIO's friction table, quoted from our own page.
