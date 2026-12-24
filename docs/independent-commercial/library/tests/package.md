# Do the tests guard PACKAGE and LEGRATIO?

**Mostly yes for the arithmetic, no for three things that matter: the drive's 60 A setting, the joint sagging while eased, and the 15:1 joint we now recommend.** The worst case is already real. LEGRATIO says 12:1 has 8% to spare on a bad day when eased. That pass needs 65.8 A, and our own settings list caps the drive at 60 A. No test compares the two.

Read on 2026-12-23. No test was run, so every "would pass" below is code reading. All project numbers are calculation or simulation, not measurement.

Files read: `tests/test_package.py` (29 tests), `tests/test_package_runs.py` (10), `tests/test_legratio.py` (27), and the code and stored results in `studies/package/` and `studies/legratio/`. All paths start at `independent/commercial/`.

## Terms

- **False world:** a world where the claim is wrong. A good test fails there.
- **Stored result:** a JSON or CSV file saved by an earlier run. A test that only reads it cannot notice that the code changed since.
- **Eased:** the drive lowers its torque after a stop, until it carries only the load.
- **Sag:** how far the joint sinks after it has stopped.

## The eight claims

| # | Claim | Guard | Fails if false? | False world that slips through |
|---|---|---|---|---|
| 1 | 15:1 passes the bad day, by about 1% (LEGRATIO) | `test_verdicts`, `test_checks_come_back` (recalculates 12:1 and 15:1), table check | **Yes** for the sums | The inputs are guesses the tests share: friction of the real gear, cooling, battery sag to 2.9 V per cell. No test asks how small an error uses up the 1% |
| 2 | 12:1 passes the bad day by 8% when eased (LEGRATIO) | The same tests | **No** | The drive is set to 60 A, as in our own list. This is today's state. See hole 1 |
| 3 | Only 9 cells pass the bad day. The chosen 14:1 joint has 15% and 2% (PACKAGE) | Hand sums for current, heat, speed and supply. `test_tracked_result` | **Yes for the code, no for the page** | Type 5% instead of 2% on the page: it passes. A changed input file: the tests skip. See holes 4 and 5 |
| 4 | A 1.0 Ω clamp holds 42.3 V and the diodes hold 52.9 V (PACKAGE) | `test_hand_clamp`, `test_hand_diodes`, `test_makers_code_agrees`, a planted 6 Ω clamp | **Yes**, at 14:1 | The resistor energy, 50 and 72 J, is compared with nothing. Double it on the page and all tests pass |
| 5 | One settings list fits the joint (PACKAGE) | `test_files_match_the_code`, `test_every_setting_is_listed_with_its_value`, a bench run | **Partly** | The joint is built at 15:1 and the list is loaded as it stands. See hole 3 |
| 6 | Easing leaves the motor at most 1.083 times the load on fresh joints, and is harmless (LEGRATIO) | `test_fresh_joints` (stored), `test_live` and `test_last_settling_movement_is_not_a_slip` (7 live runs) | **Yes** for torque, **no** for movement | Some of the 288 varied joints sink 50 mrad. The live runs check sag on only three joints. See hole 2 |
| 7 | The $100 gear survives: 111 N·m in our landing at 15:1, against 240 N·m at failure (LEGRATIO) | Hand sums for landing force and gear torque. The 111 is checked against the stored result | **No** for strength | The 5:1 stage fails at 100 N·m, not 240. No test reads any gear's strength |
| 8 | Stop order and brake: reset only after the brake grips if the drive went silent; grip takes 24 to 32 ms (PACKAGE) | None in these three files. `test_guardpack.py` checks only the 71 to 106 mm quoted beside it | **No** | `studies/package/spec.py` still says 20 ms and one fixed order. It writes that into `spec.json`, and nothing objects |

**What is good.** The hand sums are real: they use typed numbers, not the code's own answer. `test_planted_faults_are_caught` and `test_planted_worse_friction_fails` do plant faults. LEGRATIO's main tables are compared cell by cell with the stored results. Known gaps, such as the encoder that freezes at rest, are kept as expected answers.

## Holes, worst first

### 1. The 60 A setting is left out of the ratio choice

**The 12:1 "8% to spare" is about 8% short with our own settings.**

- The stored pass needs 65.8 A: `studies/legratio/points.csv`, two-stage planetary, M8325s, 12:1, 9 cells, 20 kHz, bad day, load only.
- The list sets `servo.max_current_A` to 60: `studies/package/spec.py`, `JOINT`.
- The sweep checks the motor's 80 A and the x1 board's 120 A, never the 60 A.
- `test_current_covers_the_bad_day` does compare with 60 A, but only for the 14:1 joint with one-stage friction (56.9 A).

By hand, bad day at 12:1, lifting the load at 100 rad/s²:

- Joint torque: 17.28 + 0.18 × 100 = 35.28 N·m.
- Through doubled two-stage friction: (35.28 × 1.2377 + 1.217) / 12 = 3.740 N·m at the motor.
- Iron drag 0.220 and the motor's own inertia 5.43e-4 × 12 × 100 = 0.652. Total 4.612 N·m.
- The motor is 10% weak, so it needs the current of 4.612 / 0.9 = 5.125 N·m.
- At 60 A it makes 0.083 × 60 / (1 + (60/258)²) = 4.725 N·m. 4.725 / 5.125 = 0.92.

Two more places have the same fault.

- **The "robot's 54 N·m peak, expected" row gives 12:1 a 12% margin.** By hand it needs 60.53 / 12 + 0.220 = 5.264 N·m, and 60 A gives 4.725. That is 10% short.
- **`test_the_robots_knee_by_hand` says "60 A" in its comment and uses 80 A in its code** (`m['imax']`). With 60 A the weak motor makes 4.25 N·m. The test's line that 14:1 is enough, at 4.82 N·m, would then fail.

**15:1 is not hurt on the example leg.** Its bad day needs 56.7 A. So this strengthens the advice to start at 15:1. Raising the limit for 12:1 is possible, but nobody has checked what that does to heat, the clamp and the stop checks.

Confidence: high. The current is stored, the setting is in the code, and the hand sum agrees. Affects LEGRATIO, and any page that repeats the 8%.

### 2. An eased joint may sink and still pass

**`test_fresh_joints` checks torque, errors and fault codes. It never reads the sag stored beside them.** A sinking joint can need less motor torque, so the main score does not object.

- **The stored result already holds something the page leaves out.** On the 48 fresh 15:1 joints the worst sag is 10.7 mrad, about 4 mm at a hand 0.4 m out (`studies/legratio/ease.json`, `confirm`, seed 7106).
- Two of the 48 sank more than 10 mrad, the level at which `check` counts a fall. Five sank more than 5 mrad, the limit in the study's own `good()`.
- **We cannot say that easing caused it.** The same 15:1 joints were not run without easing. In the wider mix, a similar sag came with and without easing.
- **The return of full torque after a push is untested.** The page gives 8.6 mrad for a 5 N·m push. No test reads the stored `push` runs. If someone deleted the `shove` line in `ease.c`, every test in the file should still pass.

Confidence: high for the missing checks and the stored sag. Affects LEGRATIO.

### 3. The recommended joint is 15:1, and the settings file is for 14:1

**The tests hold the file to 14:1 values.** PACKAGE says in words to rescale. `settings.csv`, the file someone would load, has no ratio in it.

If the 14:1 values are loaded on a 15:1 joint, by hand:

| Setting | Meant | At 15:1 |
|---|---:|---:|
| Stiffness, `kp` 12.823 | 400 N·m/rad | 12.823 / 6.283 × 15² = 459 |
| Position limit, 0.5 turn | 0.224 rad | 0.209 rad, tighter |
| Slow-down limit, 223 turns/s² | 100 rad/s² | 93 rad/s² |

None of these is dramatic. But no test in these files covers the settings of the joint we tell people to build.

**The 1.0 Ω clamp does hold at 15:1, by hand.** One leg returns 4.725 × 180 − 1.5 × 0.0271 × 60² = 704 W. The branch returns 2 × 704 + 58 = 1,466 W. The resistor burns 40.8² / 1.0 = 1,665 W.

Confidence: high. Affects PACKAGE, `spec.py`, `settings.csv`.

### 4. A changed input turns 18 of 29 package tests off

**If any of ten input files changes, the tests marked `@fresh` skip instead of failing.** Among the ten are the motor list and the heat formula. All of `Sweep` and `Supply` skip, and so do the four live bench tests.

- Plant a bug in `studies/gearing/front.py`: the hand sums that would catch it do not run.
- `bin/check` then prints `pass`. The README says so, and its other runner, `studies/fresh/suites.py`, does name the skips.
- **LEGRATIO's tests have no such switch** and recalculate 12:1 and 15:1, so many such bugs would be caught there.
- On 2026-12-23 all ten hashes matched, so the tests are active today.

Confidence: high. The harm is limited while LEGRATIO's tests run in the same check.

### 5. PACKAGE's numbers are searched for anywhere on the page

**`test_quoted_numbers` asks whether the text "2%" occurs somewhere.** It also finds it inside "12%". Every digit from 0 to 9 stands before a % sign somewhere on the page, so any one-digit margin passes. A change to a failing margin is caught, because "-7%" is not on the page.

- The heavy-joint table of cells against ratios is compared with nothing.
- The headline "9% expected, 1% bad day" for 15:1 is compared with nothing in these files.
- Most rows of the bench table are compared with nothing.
- I checked the 7- to 10-cell rows at whole ratios, expected values, against `passes.csv` by eye. They agree.

Confidence: high. This is about future mistakes. I found no wrong number there today.

### 6. Gear strength and the brake have no test

**None of these tests reads the gear strengths in `parts.py`.** The saved REV page does say that the 5:1 stage fails at 240 N·m and the output socket at 250, under a still load ([REV load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings)). So the number is right today. The same page warns that shocks can break the gearbox inside those limits. A test can guard the copy, not the gear.

**`spec.py` disagrees with PACKAGE on the brake.** It says 20 ms and one order for every fault. PACKAGE says 24 to 32 ms and two orders. A person or program that reads `spec.json` gets the older, more hopeful version.

Confidence: high.

## Tests to add

All are light: they read stored files or call the existing calculation. Each needs a planted fault that must fail.

1. **Current limit in every quoted pass.** For each LEGRATIO table cell that is not "fails", take the larger of the burst and move currents. Require it to be at most `servo.max_current_A`. *Expected today: fails at 12:1 bad day eased (65.8 A) and at 12:1 with the robot's 54 N·m peak.* Plant: raise the setting to 70 A and the first of these must pass.
2. **The robot's knee at the set current.** In `test_the_robots_knee_by_hand` replace the motor's 80 A with the 60 A setting. Expected: 14:1 no longer passes the bad day. Correct the page, not the test.
3. **Sag of eased joints.** In `test_fresh_joints` also require a stated sag limit and print the count above it on the page. *Expected today: 15:1 exceeds 10 mrad.* Plant: set one stored sag to 50 mrad.
4. **Push.** Run one eased joint live with a 5 N·m push. Require that full torque returned once and that the joint moved less than 10 mrad. The stored run gives 8.6. Plant: set `shove` to 1 rad, and the return count must be 0.
5. **Settings at the built ratio.** Write the ratio into `settings.csv`. Work back from `kp` and the ratio to 400 N·m/rad within 1%. Plant: 14:1 values with ratio 15 give 459 and must fail.
6. **The clamp at 15:1.** Repeat the supply hand sum at 15:1. Expected 1,466 W, under 1,665 W. Plant: 1.5 Ω burns 1,110 W and must fail.
7. **No silent skip.** When an input hash differs, fail with "rerun studies/package" and still run the hand sums, which need no stored file.
8. **Read tables by row.** Compare PACKAGE's heavy-joint table and "As chosen" row cell by cell, as LEGRATIO's test does. Plant: change 2% to 5%.
9. **Gear strength.** Compare the strengths in the page's table with `parts.py`. Require the weakest part at 15:1, 240 N·m, to exceed the stored landing torque of 111 N·m by a stated factor. Plant: 100 N·m.
10. **One brake story.** Require the brake time and both stop orders in `spec.json` to match PACKAGE. *Expected today: fails.*

## Experiment card: which ratios survive a 60 A limit?

- **Question:** which cells of LEGRATIO's tables still pass when the drive is held to its set current?
- **Why it matters:** 12:1 is offered as the upgrade, and its bad-day pass needs more than 60 A.
- **Method:** give the sweep the setting as a limit. Run 60, 70 and 80 A. At 70 and 80 A also repeat the clamp and drive-heat checks.
- **Expected by hand:** at 60 A, 12:1 fails the bad day by about 8%. 15:1 keeps its 1%.
- **Would change our minds:** 12:1 passing at 60 A, or 70 A passing every other check.
- **Load:** light. **Priority:** high, before anyone buys the 4:1 stage for 12:1.

## What this review does not cover

- Nothing was run, so I have not seen any test pass or fail.
- I did not check the motor's resistance, torque constant or cooling against the maker's pages.
- I read other suites only where they name these two pages.
- PACKAGE's arm, finger and field-weakening claims were not among the eight.
