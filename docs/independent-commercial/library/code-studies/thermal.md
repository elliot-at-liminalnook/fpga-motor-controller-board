# Code review: the x1 heat study (studies/thermal)

Written 2026-12-23 by a desk reviewer. Reading and hand sums only. Nothing was run, built or measured.

Read completely: every Python, C++ and small JSON file in `independent/commercial/studies/thermal/`, and `results.json`. The three board files (`.npz`) are binary and were not opened. Read in part: `tests/test_thermal.py`, `studies/package/heat.py`, `topics/THERMAL.md`, `topics/PACKAGE.md`, and the maker's `fet_thermal_model.h`, `moteus_hw.cc`, `bldc_servo.cc`, `bldc_servo_control.h`. Paths are relative to `independent/commercial/` unless they start with `topics/` or `revc/`.

All temperatures and amps below are our simulation or hand estimates, unless marked as the maker's.

## Verdict

**The physics code is sound.** We found no error in units, signs, phase order or time stepping that changes a main result. Our hand sum gives 8.30 W for a 30 A stall at 37.8 V. The file says 8.29 W.

**The expected case at 200 ms and 37.8 V has room.** The drive's guess peaks at 115.8 °C. With the delivered 120 A setting, cutting a 60 A pulse starts at 125.7 °C.

**The pessimistic "55 A at 37.8 V" is not a settled result.** It rests on about 1.5 °C. The study's own cell-size check moves the thermistor by more than that, and THERMAL.md does not mention it.

**Two published statements need correcting.** One table row hides a simulated junction of 176 °C. One line about agreement with the maker names the wrong switch.

| # | Problem | Kind | Moves a published result? | Confidence |
|---|---|---|---|---|
| 1 | The 55 A cut is smaller than the cell-size error | numerical | Yes: 55 A could be a full 60 A | high for the gap, medium for the size |
| 2 | The cooling table leaves out junction temperatures | scoring | Yes: "full / 59 A" goes with 176 °C | high |
| 3 | "The hottest is within 1%" names the wrong switch | reporting | Yes: the hottest one is 30% high | high |
| 4 | A pulse correction is also added to endless holds | modelling | Yes: pessimistic holds about 6 °C too hot | high for the code, medium for the size |
| 5 | The current limit is fixed at the delivered 120 A | hidden setting | Yes, if our own 60 A setting is used at 8:1 | high |
| 6 | The custom stage loses cooling area and has fixed heat | unfair comparison | Slightly, against the custom stage at 30 A | high for the code, low for the size |
| 7 | A fault does not latch, and only the last instant is scored | scoring | No, in the rows we checked | high |
| 8 | Saved models are not tied to the code that made them | bookkeeping | Unknown | low |

## Words

- **Junction**: the hot spot inside a power switch.
- **Thermistor**: the board's one temperature sensor. It sits beside switch 0, the high-side switch of phase A.
- **Guess**: the drive's own estimate of its hottest junction. The maker's code computes it from the thermistor and the current.
- **Cell**: one small square of the simulated board.
- **Pessimistic**: 1.42 times the heat, plus 1.2 °C per watt at each junction.
- **K/W**: degrees of warming per watt.

## Suspected bugs

### 1. The pessimistic cut at 37.8 V is inside the cell-size error

- **Where:** `studies/thermal/mesh.py:12-17`, `mesh.json`, and `topics/THERMAL.md`, table "Can you trust the model?".
- **What it does:** the check halves the cells with fixed heat. THERMAL.md reports only the hottest junction, which moved by less than 0.5 °C. It leaves out the thermistor.
- **What it should do:** report the thermistor too. The drive's guess starts from the thermistor, so the thermistor decides the cut.

| Cells | Hottest junction, rise | Thermistor, rise |
|---:|---:|---:|
| 1 mm | 47.48 K | 29.47 K |
| 0.5 mm | 50.27 K | **30.83 K** |
| 0.25 mm | 50.43 K | **29.60 K** |

*30 A stall with the hot switch beside the thermistor, fan. From `mesh.json`.*

- **The thermistor has not settled.** It goes up 1.36 K, then down 1.23 K. The finest result is close to the 1 mm one.
- **THERMAL.md says 1 mm cells "hid the cut".** For the thermistor, the 0.25 mm result sides with the 1 mm cells.

**Hand example, pessimistic, 37.8 V, hot switch beside the thermistor:**

1. Thermistor while holding: 89.5 °C, a rise of 49.5 K.
2. The finer cells lower that rise by 1.23 / 30.83 = 4.0%, or 2.0 K.
3. The first cut comes at 172 ms, when the guess passes 125.7 °C.
4. From 30 to 60 A, switch 0 goes from 3.6 to 10.1 W by the drive's formula. Its junction stage (4.284 K/W, 0.129 s) heads for 27.9 K more. At 172 ms that climbs at 27.9 × e^(−172/129) / 0.129 = 57 K/s, and at 200 ms at 46 K/s. We use 52 K/s.
5. Without a cut it would reach about 125.7 + 0.028 × 52 = 127.2 °C at 200 ms.
6. Take off 2.0 K: **125.2 °C. That is below 125.7 °C, so the full 60 A passes.**

- **Result that moves:** "full / 55" at 37.8 V would become "full / full". The 38 °C air limit would rise by about 2 °C. The 42 V and 48 V cuts are larger and should stay.
- **Limit of this sum:** the air coefficient would have to be fitted again on finer cells. That could cancel part of the change.
- **The heat scale is no sharper.** The cut starts at 1.38 times the heat, and the maker's table implies 1.40. That table gives its square term as 0.010, to three decimals. At 60 A the rounding alone is ±0.0005 × 3600 = ±1.8 W of about 44 W, or ±4%.
- **Confidence:** high that the page leaves this out. Medium that the cut would vanish.
- **Test proposal:** build the fan case at 0.25 mm, fit the air coefficient again, and repeat the 36 pessimistic pulses at 37.8 V. Pass mark: the amps at 200 ms change by less than 1 A. Also store the thermistor in the cell-size test, with a limit of 0.5 K between the two finest grids. Load: heavy, because the grid has 300,378 nodes.

### 2. The cooling table hides junctions above the part's limit

- **Where:** `run.py:132-133` saves `hot_C`. `topics/THERMAL.md`, table "Cooling choices at 37.8 V", does not print it.
- **What it does:** it ranks cooling by the amps the drive allows. More amps look better, even when the drive is fooled.
- **What it should do:** print the true simulated junction beside the amps, and mark any value above 150 °C.

| Row in THERMAL.md | Printed, 2 s | Junction in `results.json`, expected / pessimistic |
|---|---:|---:|
| Fan and pad under the board, housing 40 °C | full / 59 A | 118 / **176 °C** |
| The same, housing 60 °C | 50 / 49 A | 136 / **176 °C** |
| 12 V fan | 53 / 46 A | 138 / **172 °C** |
| Finned sink and fan | 53 / 49 A | 88 / 128 °C |
| Tape to a 40 °C housing | 59 / 57 A | 75 / 108 °C |

- **Why it happens:** a pad under the board cools the thermistor more than the junction. In the first row the pessimistic guess is 125.9 °C while the simulated junction is 176.1 °C. The drive is 50 °C too low.
- **The endless hold has the same gap.** The page prints 42 / 34 A for the fan and no temperature. By hand, before the 1.42 factor and at pessimistic temperatures, switch 0 makes 3.69 W at 30 A and 4.48 W at 34 A. Scaling 86.2 K by 4.48 / 3.69 gives **about 145 °C** in the pessimistic case. The same method gives about 131 °C at 42 A in the expected case.
- **Result that moves:** the order of the cooling choices. A finned sink or tape on the switch tops is safer than a pad under the board, although the pad row shows more amps. THERMAL.md does state 154 and 172 °C for the plain fan, in its text.
- **Confidence:** high. Both numbers are in the project's own files.
- **Test proposal:** a document test that fails if any published row has a stored junction above 150 °C without a mark. Load: light.

### 3. "The hottest is within 1%" is about the wrong switch

- **Where:** `topics/THERMAL.md`, "Can you trust the model?", and the comment "5 is the far, hottest one" in `tests/test_thermal.py`.
- **What it says:** five of six junctions agree within 11%, one is 30% high, and the hottest is within 1%.
- **What the files show:** the 1% belongs to switch 5, which has the largest rise per watt. The switch that gets hottest in use is switch 0. All 56 stalled rows in `results.json` have `hot_angle` 0, where phase A carries the full current outwards. **Switch 0 is the one that is 30% high.**

| Switch | Ours above thermistor | Maker's network | Ratio |
|---|---:|---:|---:|
| 0, beside the thermistor | 5.6 K/W | 4.3 K/W | **1.30** |
| 5, at the far end | 14.7 K/W | 14.6 K/W | 1.01 |

*From `blind.json`.*

- **Hand check that switch 0 is hottest:** it makes 3.59 W at angle 0. 74.1 + 5.56 × 3.59 = 94.1 °C, against 94.9 °C in the file. The rest is heat from its neighbours. Switch 5 as a low-side switch makes about 2.2 W. With the thermistor near 51 °C that gives about 51 + 14.65 × 2.2 = 83 °C.
- **The mismatch is probably larger than 30%.** The maker's comment says each junction stage was made 22 to 44% worse than fitted (`vendor/moteus/fw/moteus_hw.cc`, x1 block). Undoing that gives 3.0 to 3.5 K/W for switch 0, against our 5.56.
- **Result that moves:** junction temperatures at switch 0, downwards. In the expected 30 A hold the change is 3.59 × (5.56 − 3.25) = about 8 °C, so 95 °C would be about 87 °C. The amps hardly move, because the cut uses the drive's guess.
- **Confidence:** high that the sentence is wrong. Medium on the 8 °C, because the maker's other constants were made worse too.
- **Test proposal:** find the hottest switch from the hold result, then compare that switch with the maker's network. Load: light.

### 4. A correction meant for pulses is also added to endless holds

- **Where:** `drive.py:75` (steady state) and `drive.py:106-109` (pulse). The value is set in `run.py:16`.
- **What it does:** it adds 1.2 K/W between each switch's heat and its junction, for ever.
- **What it should do:** THERMAL.md gives a pulse reason: our junction warms 1.7 K/W in 200 ms, against about 3 for the maker. In steady state our network already sits within 11% of the maker's, or 30% above it at switch 0. The addition should therefore fade out over the pulse.
- **Hand example:** pessimistic 30 A hold, switch 0: 3.69 W × 1.42 = 5.2 W. 5.2 × 1.2 = **6.3 °C**. So 126 °C would be about 120 °C.
- **Result that moves:** the pessimistic junction column, down by about 6 °C at 30 A. The amps barely move. The file shows the same cut threshold, 1.38, with and without the correction.
- **Confidence:** high for the code. Medium that a fading form is better.
- **Test proposal:** compare each junction's rise at 200 ms and at steady state with the maker's network, for both cases. The pessimistic model should exceed the maker by a similar share at both times. Load: light.

### 5. The current limit is fixed at the delivered 120 A

- **Where:** `firmware.cpp:40-46` and `drive.py:89`.
- **What it does:** it lowers the limit from 120 A to −20 A across the cut band. That is right for a drive as delivered.
- **What it should do:** take `servo.max_current_A` as an input. Our own settings list uses 60 A (`topics/PACKAGE.md`, settings table). The maker's formula starts from that value (`vendor/moteus/fw/bldc_servo_control.h`, `derate_current_A`). [Another desk page](../heat/drive.md) found the same gap for the smaller drives.
- **Hand example, 60 A pulse:** the limit becomes 60 − 80 × f, where f runs from 0 at 115 °C to 1 at 140 °C. So 60 A is cut from 115 °C, not 125.7 °C. The expected guess at 37.8 V is 115.8 °C, so f = 0.032 and the limit is **about 57 A**. The table says "full".
- **At 15:1 it still passes.** The bad-day need is a 19.2 A hold, then twice that ([same page](../heat/drive.md), finding 5). The cut would start at 115 + 25 × (21.6 / 80) = 121.8 °C. PACKAGE's stored limit is 25.6 A at 20 kHz, where the guess is 127.3 °C. Scaling the rise by (19.2 / 25.6)^1.4 gives about 98 °C.
- **Result that moves:** the 8:1 row, if anyone uses our 60 A setting there. The advice to start at 15:1 does not move.
- **Confidence:** high for the formula, medium for the amps.
- **Test proposal:** add the setting as an input. Check that 120 A reproduces today's table, and that 60 A gives a limit of 57.4 A at a guess of 115.8 °C. Load: light.

### 6. The comparison with the custom stage is slightly unfair

- **Where:** `parts.py:67-80` and `run.py:37,163-175`.
- **Cooling area:** the code removes an 8 × 8 mm patch of cooled board around every switch. The custom part's own top is only 15 mm². So 49 mm² per switch cools nothing. Six switches × 49e-6 m² × 96.3 W/(m²·K) = 0.028 W/K. The whole fan-cooled board has about 1 / 2.1 = 0.48 W/K. The loss is about **6%**.
- **Fixed heat:** the custom heat comes from a table made with the 125 °C device curve (`revc/contact_heat.py:44`, `docs/rev-c/CONTACT-HEAT.md`). It does not fall when the part is cooler. The x1's heat follows its own temperature.
- **Result that moves:** the custom stage's 84 °C at 30 A is probably a little too hot. We estimate 2 to 3 °C from the area alone. Above 125 °C the fixed heat works in its favour instead.
- **Already stated on the page:** the pessimistic x1 also carries the 1.2 K/W penalty and the custom stage does not.
- **Confidence:** high for the code, low for the size.
- **Test proposal:** sum all links to air for both parts on the same board. They should differ only by the parts' own tops. Load: light.

### 7. A fault does not latch, and the score reads one instant

- **Where:** `firmware.cpp:43` and `run.py:63`.
- **What it does:** at the fault temperature the limit becomes 0 A, and the current may return when the guess falls. The score reads the current at exactly 200 ms and 2000 ms, not the lowest value before.
- **What it should do:** the code comment itself says a real drive would latch the fault. The torque then stays at zero and the load falls. The score should show that.
- **Hand check of today's rows:** with the 140 °C setting, the highest guess we saw in a scored pulse is 130.4 °C. With the 180 °C setting it is 166.2 °C. The lowest scored current, 21 A, means a thermistor of about 90 + 15 × (99 / 140) = 100.6 °C, below its 105 °C fault. **So no row we read contains a hidden fault.**
- **Result that moves:** none now. It would matter for hotter housings, a dead fan, or a lower current setting.
- **Confidence:** high.
- **Test proposal:** plant a case that must fault, such as 105 °C housing air. Require the result "faulted", and require the lowest current over the window to be stored. Load: light.

### 8. Saved models are not tied to their code

- **Where:** `run.py:42-46` and `fan_model.npz`.
- **What it does:** it reuses a saved model by name. The only guard is a comment asking the user to delete old files.
- **Evidence:** `fan_model.npz` is dated 19:39 on 2026-12-21, and `parts.py` 19:45. Git holds one commit for this folder, so we cannot see what changed in those six minutes. It may have been only text.
- **Partial guard:** a test checks the saved model's idle figure within 1%, but its junctions only within 13%.
- **Who depends on it:** `studies/package/heat.py:87` loads this file for the x1 limits in PACKAGE.md.
- **Confidence:** low that anything is wrong.
- **Test proposal:** store a hash of `parts.py`, `conduct.py`, the case inputs and the board file inside each saved model. Refuse to load on a mismatch. Load: light.

## Hidden assumptions

- **Where the idle heat sits.** The fit assumes 70% in the switches. THERMAL.md says so. At 50% the pessimistic pulse gives 48 A, and at 90% it is full. This matters as much as bug 1.
- **The maker's test air is unknown.** The 1.42 factor compares our model in 40 °C air with the maker's table. The [maker's post](https://blog.mjbots.com/2025/06/26/measuring-thermal-parameters-empirically/) gives no air temperature. In 25 °C air our switches would make about 2% less heat, so the factor would rise to about 1.45.
- **The maker's table is treated as "motor turning".** The post does not say clearly that the shaft turned.
- **Heat leaving through wires and mounts is counted as air cooling.** One air coefficient is fitted, 21.65 W/(m²·K) in still air. Heat radiation gives only about 7: 4 × 0.9 × 5.67e-8 × 330³. Natural air flow would have to supply about 14, which looks high for so small a board. We did not check that against a source. In a joint, the motor wires may bring heat in instead.
- **Cooling does not depend on temperature.** Real still-air cooling improves as the board gets hotter. This makes our hot still-air rows somewhat too hot.
- **The finned sink with fan has two unknowns and one measurement.** The code keeps the full fan coefficient on the back and fits only the plate (`coolers.py:17-19`). If the sink disturbs the air at the back, the fitted plate would have to be better, and the switch tops cooler.
- **All extra resistance heats the junction.** The maker's 0.605 mΩ includes copper outside the switch. Placing it all in the junction errs hot.
- **"From cold" means powered and idle for minutes.** The code turns off the firmware's hot start (`firmware.cpp:37`). The delivered setting is on (`bldc_servo_structs.h:564`). Just after power-up the drive assumes its switches are at 115 °C, so it cuts a heavy pulse early. The maker's comment speaks of a minute or so.
- **The other two boards' switches were guessed.** `parts.py:12` says their 1 and 2 K/W are assumptions. This affects only the blind check.
- **No random numbers are used.** Pessimistic is one fixed combination, not a chance of failure.

## What is right, and how we checked it

| Item | Check | Result |
|---|---|---|
| Loss formula | Read line by line against the maker's `Update()` | Same terms, including which switch of a leg takes the hard switching |
| Total heat, 30 A, 37.8 V, angle 0 | Hand sum: 3.59 + 1.28 + 2 × 1.28 + 0.33 shunts + 0.53 control = 8.30 W | File: 8.29 W |
| Control electronics heat | 1.301 − 3 × 15000 × 4.51e-7 × 37.8 = 0.53 W | Switching heat is not counted twice |
| Shunt heat | Taken from the low switch and given to the shunt | Energy is kept, in both the steady and the pulse code |
| Phase and switch order | Q1 to Q6 and R14 to R16 against the net names in the maker's board file | Correct. The thermistor R23 is at the Q1 end |
| Start of cutting at 60 A | 120 − 140 × f = 60, so f = 0.429 and 115 + 10.7 = 125.7 °C | THERMAL.md says about 126 °C |
| Current ramp | 10 A per 1 ms step = 10,000 A/s | Matches the firmware default |
| Order of updates | The guess uses the current from the step before | Fair: a real drive has the same information |
| What the guess knows | Current, voltage, switching rate, duty and thermistor only | It never sees the true junction |
| Time step | Board: exact 1 ms step. Maker's model: 1 ms, as in the drive | Its warm-up uses 4 ms, below the 9 ms limit implied by the maker's comment |
| Housing heat | Folded in as a fixed offset | Correct for a linear board |
| Copper gaps and plated holes | Rows add side by side. Holes join only layers with their own net | Correct. Hole wall area is slightly low, which errs hot |
| Pad figures | 24.7 / 187 = 0.132 W/K. 1e6 / 561 / 2 = 891 W/(m²·K) | Units correct |

**Not checked:** the binary board files, the published transient curve read by eye (`parts.py:23`), and the switch datasheet's 0.8 and 1.6 K/W. We could not open the official datasheet. A search summary of a reseller copy gave the same two values, which is weak evidence.

## What to change first

1. Print the junction temperature in every cooling row (bug 2). It needs no new run.
2. Correct the "hottest is within 1%" line (bug 3). It needs no new run.
3. Say that 55 A at 37.8 V is undecided until the 0.25 mm pulse has been run (bug 1).
4. Add `servo.max_current_A` as an input before anyone uses these tables with our settings (bug 5).

None of these changes the advice to start the leg at 15:1. At that ratio the x1's pessimistic heat limit is 25.6 A at 20 kHz, against a bad-day need of 19.2 A.
