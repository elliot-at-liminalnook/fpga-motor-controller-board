# Desk review: the "weak wrong voltage" study code

**Verdict.** The simulation core of this study holds up on reading. No unit, sign, gear-side or energy error was found in its own files, and the main ranking stands: the moteus voltage rule and Revision E's newest loop with monitor both catch a planted weak voltage quickly. The problems are in the scoring, the healthy-work test and one sentence of attribution. Three matter:

1. The headline "extra" distance cannot see most of the extra fall while lowering. On the along-path measure, moteus with the voltage rule passes 10 mm on at least 7 of 60 machines, not 0 of 60.
2. One third of the "field weakening" and "voltage at its limit" healthy machines never reach those conditions. The field weakening stop rate is 90 of 160, not 90 of 240.
3. The page calls the voltage rule blind to a fault the program believes. The stored rows show it firing there.

Reviewed: `independent/commercial/studies/weakout/`, with the parts of `studies/watcher`, `studies/currentcheck` and `studies/faultwire` it calls. Method: reading, hand arithmetic, and text search in result files already on disk. **Nothing was run.** Every number below is from our own simulation or from hand arithmetic. No hardware exists. Date: 2026-12-23.

## Terms

- **Share:** the planted voltage as a part of full voltage. Full is 0.95 × 42 V / √3 = 23.0 V.
- **Past the plan:** how far the hand leaves the range that the rest of the planned move would still cover.
- **Along-path extra:** the extra joint turn after the fault, compared with a healthy stop, times 0.4 m. One degree is 6.98 mm. The code calls it `beyond_stop`.
- **Believed fault:** the program itself works out the wrong voltage, so its records agree with the motor.

## Suspected bugs, most important first

### 1. The headline distance is blind along the path

- **Where:** `studies/watcher/study.py:213-220` (`score`), used through `studies/weakout/joint.py:83`. The first table of WEAKOUT.md takes its "worst extra" and "machines with over 10 mm extra" from this measure.
- **What it does:** for the heavy joint it counts only distance outside the remaining planned range, with the end of the move added to that range.
- **What it should do:** report the along-path extra beside it, in the same table and with the same 10 mm threshold.
- **Hand example, slack:** a fault at 0.26 s in the 0.3 s lowering move. Move fraction u = 0.06 / 0.30 = 0.2. Planned progress is u³(10 − 15u + 6u²) = 0.058. The joint is at 0.442 rad and the end is −0.5 rad. The hand can fall 0.942 rad × 400 mm = 377 mm before the score leaves zero.
- **Evidence in the rows:** 32 of 60 healthy stops score exactly 0.0 mm past the plan (all 20 lifts, 12 of 20 lowerings).
- **Hand example, result:** voltage rule, reversed faults, lowering, from `results/faults.json`:

| Machine | Share | Turn after fault | Healthy stop | Along-path extra | Published measure |
|---|---:|---:|---:|---:|---:|
| 31025 | −5% | 27.354° | 12.700° | 102 mm | 0 |
| 32001 | −12% | 15.489° | 11.716° | 26 mm | 0 |
| 31013 | −5% | 17.033° | 13.604° | 24 mm | 0 |
| 32025 | −12% | 14.678° | 11.405° | 23 mm | 0 |
| 32013 | −12% | 14.633° | 11.740° | 20 mm | 0 |
| 31001 | −5% | 16.137° | 13.651° | 17 mm | 0 |
| 31004 | −5% | 29.776° | 27.973° | 13 mm | 0 |

- **What would move:** "0 of 60" for the voltage rule becomes at least 3 of 60 at 12 to 50%, and at least 7 of 60 over all shares. Revision E's newest loop stays at 0 of 60: its worst along-path extra in the stored tables is about 7 mm. The gap between the two drives widens in Revision E's favour.
- **Already disclosed:** the page's correction list gives the 26 and 102 mm cases. The table and its "0 of 60" were not changed.
- **Confidence:** high. The rows are on disk. Only shares −5, −12 and −20% were read one by one for lowering, so 7 is a lower bound.

### 2. A third of the "field weakening" machines never enter field weakening

- **Where:** `studies/weakout/stops.py:33`. Speed is `min(share × base, 2π × 1000 / pole_pairs)`.
- **What it does:** it caps the electrical frequency at 1,000 Hz, silently, after choosing a speed that should reach the voltage limit or pass it.
- **What it should do:** leave such a motor out of those kinds of work, or lift the cap, and count only machines that really got there.
- **Hand example:** motor M83 has 20 pole pairs and 0.083 N·m/A. Base speed at 42 V is (42 / √3) / (0.083 / 1.5) = 438 rad/s. The cap is 6283 / 20 = 314 rad/s, which is 72% of base. "Field weakening" asks for 102 to 115%. At 60 A the motor needs √((17.4 + 1.7)² + 3.7²) = 19.5 V of the 23.0 V available. It is not at the limit.
- **Evidence in the rows:** machines 36002, 36005, 36008 and 36011 (all M83) ran both kinds of work at exactly 314.159 rad/s. Field weakening stops by motor, all four result files: H 63, H-low 27, M83 0. Together 90.
- **What would move:** "stopped 90 of 240 healthy machines" becomes 90 of 160, or 56% instead of 38%. "0 of 240" at the voltage limit covers 160 machines there, so its 95% upper bound rises from 1.2% to 1.9% for that kind of work. The advice (do not combine the check at 2 times with field weakening) gets stronger.
- **Also:** on the n1 board, motor mj5208 has a base speed of 1,142 rad/s and the same cap of 898 rad/s. Its "limit" and "field weakening" runs are the same speed. Machine 38001 shows −897.598 rad/s in both. The page's statement that every n1 machine was stopped still holds.
- **Confidence:** high.

### 3. The voltage rule is not blind to a believed fault, and the page gives the wrong cause

- **Where:** WEAKOUT.md, "Which program faults also fool the check": it calls the voltage rule blind and says the 103 of 240 it noticed are "the drives' own current limits at work". The code cannot support that sentence. `joint.py:85` stores `drive_fault`, which comes from a reply. When the fault wire acts first, the reset ends the replies and the stored code stays 0.
- **Evidence in the rows:** of the 103, only 8 kept a code. Six are code 75, the voltage rule itself. Two are code 68, the current check.
- **Hand example:** the current check needs 2 × 60 A = 120 A in a phase. In 57 of the 103 rows the highest phase current stayed below 120 A, so the check cannot have fired. Holding still at −30%, the check alone noticed the ordinary fault after about 4.2 ms with a 111 A peak. With the voltage rule, the believed fault was noticed after 0.9 to 1.6 ms at 100 to 113 A.
- **What it should do:** record which rule fired inside the drive, at the step it fires (`own_fault()` is already called there).
- **What would move:** the count of 103 stays. Its explanation changes, and "blind" becomes "sees some, for a reason we have not explained". The remaining voltage error probably comes from dead time, resistance error and the bus reading at high current, but that was not checked. Do not lean on it as protection.
- **Limit of this evidence:** some of the 57 may be the maker's own speed-error limit (code 50), which also acts below 120 A. Only the six code 75 rows prove that the voltage rule fired.
- **Confidence:** high that the current check is not the cause in 57 rows, and that the rule is not fully blind. Low on why it fires.

### 4. Half of the "fast moves" are planned for the wrong gear

- **Where:** `studies/watcher/study.py:122` (`random_move`), used by `stops.py:86`. The torque test uses fixed numbers for an 8:1 gear: rotor inertia × 64 and motor torque × 8.
- **What it does:** odd-numbered machines run at 15:1, but their moves are slowed until they fit an 8:1 joint.
- **Hand example:** at the 60 rad/s² ceiling the joint needs 17.3 + 0.20 × 60 = 29.3 N·m plus the rotor. At 8:1 that is 30.5 / (8 × 0.08) = 48 A, or 79% of 60 A. At 15:1 the rotor adds 3.1e-4 × 225 × 60 = 4.2 N·m, and the current is 33.5 / (15 × 0.08) = 28 A, or 47%.
- **What it should do:** use the joint's own ratio, and raise the acceleration ceiling for 15:1, or say that the 15:1 half is gentle work.
- **What would move:** "0 of 240" and "10 of 80" in fast moves. Half of each sample is easier than its label. False stops could rise. The size is unknown.
- **Confidence:** high on the code, medium on the effect.

### 5. Late lowering was never tested on the arm

- **Where:** `joint.py:98`. The arm's moment is `ts[k // 9 % 4]` with k from 0 to 17, so only the first two of four lowering moments (0.30 and 0.38 s) are used. The moments 0.46 and 0.54 s never occur.
- **Why it matters:** on the heavy joint, the late lowering moments are the ones where a healthy stop already goes 36 to 57 mm past the plan.
- **What would move:** "at most 1 mm extra" and "at most 5 mm" on the arm. They cover 6 lowering machines, all in the earlier part of the move. Direction: probably up.
- **Confidence:** high on the code, low on the size.

### 6. A tuning run ends when the older check fires

- **Where:** `stops.py:66-73` (`needed`). A run counts as "bad" only for codes 74 and 75. The current check at 2 times is always on, and `rig.cpp:15` ends the run at the first fault of any kind.
- **What it does:** if code 68 comes first, the new rule's limit is recorded as wide enough, although the hard part of the run was never reached.
- **Sign of it:** on c1, field weakening "needs" only 0.4 V (0.5 ms filter, eased), less than the 1.2 V needed at the voltage limit. All 60 c1 machines are stopped in field weakening.
- **What it should do:** tune the new rules with the current check off.
- **What would move:** nothing in the x1 headline. The n1, c1 and field weakening rows of `results/tune.json` are lower bounds, not needs.
- **Confidence:** high on the code, medium that it changed a recorded value.

### 7. The outside watcher dies with the drive it watches

- **Where:** `joint.py:20` puts `outside()` at the end of the drive's own control step. `watcher/joint.hpp:78` returns before that point when the drive's processor hangs or loses power.
- **What it should do:** run on its own clock.
- **What would move:** no published number, because no hang was planted with this watcher. The page's claim that it covers "a dead program" follows from its design only. In this code it would fail that test.
- **Confidence:** high.

### 8. The credit study mixes a typical and a worst distance on the arm

- **Where:** `credit.py:13`, 8.2 mm for a healthy arm stop. In `faults.json`, 8.2 mm is the typical stop of Revision E's early loop with a 32 ms brake. The table it replaces holds worst distances at 20 ms, where the worst healthy arm stop is 14.1 mm (`studies/shake/arm_weak.json`).
- **Hand example:** worst plus worst extra is 14.1 + 1.4 = 15.5 mm for moteus and 14.1 + 5.4 = 19.5 mm for Revision E. The code uses 9.6 and 13.6 mm.
- **What would move:** nothing, by hand. The model takes the largest distance over all faults, and "host stops" already sets 24.6 mm on the arm. All four values lie below it.
- **Confidence:** medium. The origin of 8.2 is inferred from the matching value. The masking was checked by reading `studies/shake/model.py`.

### 9. The credited moteus rule is not the delivered patch

- **Where:** `credit.py:12`. 33.7 mm is the worst row of "both rules, hot" in `results/leg_20ms.json`. That variant has an extra setting, `ext_asked.error_ohm`, found only in the unfinished build. `ext_asked.h` and patch 0006 do not contain it. Revision E is credited cold, at 34.2 mm.
- **What would move:** probably little on the leg, because full-voltage faults already set 37 to 38 mm there. The label is the problem: the "both" case credits a moteus rule nobody can load yet, and a Revision E monitor that failed badly when hot (the credit test itself expects over 130 mm).
- **Confidence:** high on the source of the numbers, medium on the effect.

### 10. Small ones

- `table.py:19` and `table.py:22` count a machine that stopped before the fault as "noticed". For arm machine 33012 the stored table says 17 of 18, and the page corrected it by hand to 170 of 170 runs. The 18th machine should be left out in the code.
- `faultwire/live.py:17` sets the drive's "told" time only when a fault is planted. In healthy moves a false stop by moteus would therefore be labelled "watcher". It would still be counted, so 0 of 240 stands.
- No script in the folder produces the table's "worst extra" (off the plan) and "machines with over 10 mm extra". `table.py` writes only the along-path extra for the heavy joint. The spot checks agree: 45.81 − 42.02 = 3.8 mm for machine 32007.
- `joint.py:21` caps Revision E's duty at 0.92. At 100% share one leg asks for 0.975, so its "100%" is a little weaker than moteus's. Shares up to 70% are not touched (0.5 + 0.5 × 0.7 × 0.95 = 0.83).
- `results/tune_hot.json` says "machines: 0". It holds no result and should not be cited.

## Hidden assumptions

- **The output stage obeys the stop.** Once the drive declares a fault, the planted voltage ends (`faultwire/live.py:17`). A fault in the output stage itself might not. The page's correction list covers this.
- **moteus gets extra help.** Its rows have position and velocity error limits, set in `watcher/sim.py`. Revision E's rows have none. This favours moteus in the rows without a monitor.
- **The error limits do not scale with the gear.** They are in motor turns. 0.25 turn is 11.3° of joint at 8:1 and 6.0° at 15:1, so the 15:1 joint is watched almost twice as tightly.
- **The monitor's stop is free.** No link delay, no fault in its own chip, and an alarm that opens the gates at once. The README states all three.
- **The outside watcher shares the drive's torque constant** (`monitor.hpp:44`) and uses the true magnet angle for its currents. A real one has its own errors in both.
- **The second current sensors stay quiet** at 0.68 converter steps even when the drive's own noise is raised to 9.4.
- **Three levels of noise, one level in the fault runs.** Every fault run uses 0.6 steps.

**A useful hand result on noise.** The monitor's RETURN rule adds 36 readings and allows 72 steps. Random noise of 2.0 steps, with rounding, gives √36 × 2.02 = 12.1 steps. The limit is then 5.9 standard deviations away, about 3 chances in 10⁹ per pulse. At 60,000 pulses a second that is roughly one false stop every two hours. The page says noise "below about 2 steps" is quiet enough. For long work, 1.7 steps or less is safer: 72 / (6 × 1.72) = 7 standard deviations. This assumes bell-shaped, independent noise and no zero error. *(estimate, medium confidence)*

## Read and found right

- **Voltage scale and sign.** The planted vector is share × 0.95 × supply / √3 on the torque axis. A positive share pushes the way the holding torque does.
- **Hand table.** Holding current 17.27 / 8 / 0.08 = 27.0 A, and 27.0 × 0.044 = 1.19 V. RATES: 1,408 / 65,536 of a turn in 0.8 ms = 169 rad/s, times 0.00762 = 1.29 V. Dead time: 4/π × 42 V × 875 ns × 15 kHz = 0.70 V, or 3.0%.
- **Voltage rule.** Resistance, inductance and magnet terms carry the right signs. The filter step is correct. Averaging the last two voltages fits the one-step delay.
- **"Asked" rule.** The motor model updates current before voltage, so it keeps the drive's one-step delay.
- **Monitor inputs for the early loop.** The back-calculated motion balances: average voltage, less L × change, less R × average current. The 12 readings, the half-carrier angle shift and the "per 50 µs" unit agree with `sender.h`.
- **The monitor sees no hidden truth.** It gets converter codes, sensor words and the drive's own numbers.
- **Random numbers.** Machines are the same for every drive on purpose. Noise, second sensors and outside watcher use separate streams. No seed overlap was found between fault, bench and move machines.
- **False stops are counted against the drive,** and runs that crash are counted as stops.

## One test for each bug (described, not coded)

| Bug | Test | Must show |
|---|---|---|
| 1 | Score a made-up trace: a lowering joint that falls 10° further than a healthy stop but stays short of the planned end | Along-path extra 69.8 mm; the table's "over 10 mm" count rises by one |
| 2 | For every bench case named "limit" or "field weakening", compare speed with base speed | Fails for M83 (72%) and mj5208 on n1 (79%) |
| 3 | Store the drive's own code at the step it stops, then repeat the 240 believed faults | Codes add up to the noticed count; share of code 75 is reported |
| 4 | Work out the peak motor current of 100 random moves at each gear | Both gears reach a similar share of 60 A, or the page says they do not |
| 5 | List the arm's motion and moment pairs before running | Every moment in the list appears at least once |
| 6 | Tune one c1 field weakening machine with the check on and off | The needed limit may not fall when the check is on |
| 7 | Freeze the drive's program with the outside watcher on | Watcher stops the joint in about 1 ms; today it stays silent |
| 8, 9 | Compare each credited distance with the worst healthy stop at the same brake time, and with a named, delivered patch | No credited value lies below the healthy worst; variant names match |
| 10 | Feed the table one row with a stop before the fault | The row is left out of both counts |

All are light, except test 3 (240 joint runs) and test 7 (a few joint runs).

## What this review does not cover

- The motor, bridge and gear physics in `bench/plant.hpp`, and the maker's and Revision E's own control code. They were used as given.
- Whether the monitor's sensor error ranges match the files they were copied from.
- Any rerun. A result quoted here is as good as the stored file it came from.
