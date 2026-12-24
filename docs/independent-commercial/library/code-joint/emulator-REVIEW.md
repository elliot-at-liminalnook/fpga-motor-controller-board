# Attack on the desk review of the emulated drive (level 0)

**Verdict: all eight reported bugs exist in the code. None is refuted. Bugs 1 and 2 need new numbers, the effect of bug 6 is unclear, and the first reader missed the most important one.**

The missed one: at level 0 the fault "program frozen" is not a freeze. It is a crash, and the maker's own crash handler switches the motor off at once. So our 200 µs guard is not what ends that run, and a published sentence explains the result wrongly.

Written 2026-12-23 by reading code and doing sums. **Nothing was run.** All project numbers are our simulation. Nothing is measured on hardware. This reviews [emulator.md](emulator.md), whose words (level 0, load point, control step) are used here.

## Each reported bug

| # | Report | Verdict | What changes |
|---|---|---|---|
| 1 | Motor reacts before the program has decided | **Upheld** | The corrected peak is a range, about 110 to 195 A, not "about 140 A" |
| 2 | Voltage may be written too late for the load point | **Upheld, and more likely than reported** | Probably late in most steps, but the loop can afford it |
| 3 | Factory settings after a restart | **Upheld** | Nothing |
| 4 | Health wire never comes back | **Upheld** | Nothing. Harmless today |
| 5 | Angle error and start angle dropped | **Upheld** | Nothing |
| 6 | "Limit lost" changes every matching word | **Upheld as a risk, effect unclear** | The stored currents show that the levels do not run the same fault |
| 7 | Gear torque in one lump | **Upheld** | Also happens after a restart, without any fault moment |
| 8 | Two rules for a dead processor | **Upheld** | Nothing. Low |

### 1. Missing delay: upheld, with a wider range

- **Code.** `step_motor()` runs at the current sample. It uses the voltage registers and the off pin as they are then, for the whole 50 µs before it. Those registers were written after the *previous* sample. So a decision acts from the sample it was based on. The delay is zero.
- **Sum repeated.** 704 − 692 × e^(−50/336) = 108 A after one period. The stored value is 103 A. Another 22 µs from 103 A gives 704 − 601 × 0.9366 = 141 A. The first reader's sums are right.
- **What was missed: the moment of the fault.** The rig always plants this fault 25 µs from a sample, and level 0 then counts a full 50 µs. A real fault comes at any moment.
- **When does the rule trip?** It smooths over 0.3 ms, so one step counts for 50/300 = 0.167. Its limit here is about 1.7 + 0.05 + 0.28 = 2.0 V. One reading must therefore miss by about 12 V of the 20 V. That needs about 30 µs of full voltage before the sample.
- **Best case:** 30 + 22 = 52 µs of full voltage, 704 − 692 × 0.857 = **111 A**.
- **Worst case:** just under 30 µs, so the first sample lets it pass. Then 30 + 50 + 22 = 102 µs, 704 − 692 × 0.738 = **193 A**.
- **Confidence:** high for the missing delay. Medium for the range: stiff supply, average voltage, 22 µs to switch off.
- **"Voltage rules off", 240 → about 270 A:** upheld. 704 − 464 × 0.9366 = 269 A, for a fault that starts at a sample.
- **Level 1's 251 A stays unexplained.** One part is visible in the code. Level 1 runs the control step at a mark before the rig plants the fault at that mark (`joint.hpp`, `until()`), so the fault enters one step later. That shifts the start. It does not by itself raise the peak.

### 2. Late voltage: upheld, stronger, but less harmful

The first reader added 870 cycles to a range taken from other modes of the maker's image. The joint's own runs give a better sum.

- **From step length to write time.** In the maker's image the write comes 137 to 143 cycles before the end of the step. The emulator README gives both ends: 3,339 − 143 = 3,196 for holding, 3,946 − 137 = 3,809 for the slowest mode.
- **Latest possible.** The middle control step of the joint image is 4,561 cycles. If all our additions run before the write, it comes at 4,561 − 137 = **4,424**.
- **Earliest possible.** Our additions other than the "asked" rule cost about 330 cycles (3,686 with that rule off, 3,363 for the maker's image, small differences between runs). If all of them ran after the write, it would come at 4,561 − 143 − 330 = **4,088**.
- **Which is nearer?** The order in `bldc_servo.cc` shows that nearly all run **before** the write: current check, stop wire, watchdog check, "asked" rule, permission. After it come only a step counter, the health pulse and the feeding of the watchdogs. If those cost up to 100 cycles (our guess), the write is near **4,320 to 4,420**, past the load point at 4,250.
- **The slowest 1 % of steps** take 4,740 cycles or more. Even the most favourable split gives 4,267, which is late.
- **So the delay is probably one whole period in most steps,** and the jump between two values that the first reader feared is rarer.
- **Harm, by hand.** At 600 Hz, 75 µs is 16.2 degrees. A loop of this kind starts with about 90 degrees of reserve, so about 74 remain, against 79 at level 1. That is not a stability problem.
- **What does suffer:** level 1's fixed 3,316 cycles in `adapter.cc` are wrong for this image, and the voltage rule assumes the shorter delay (new bug B).
- **Confidence:** medium for "usually late": the margin is only about 70 to 170 cycles. The write itself was never logged. The first reader's experiment card is the right test and stays the top one.

### 3. Factory settings after a restart: upheld

`joint.rs` sends only `conf set`. `system_reset()` copies flash and starts a new processor. Nothing calls a save. After any restart the drive has no pole count and none of our rules. Published distances do not depend on it.

### 4. Health wire: upheld

`if resets == 0` never becomes true again, because `m.resets` only grows. It fails to the safe side.

### 5. Dropped differences: upheld

`chip.py` reads `current_bw_hz`, `r_err` and `kt_err` from `config`. `data.heavy(unit)` also sets `elec_offset_err_rad` and `theta_e0_rad`, and nothing refuses them. The sums hold: 1 − cos 0.15 = 1.1 %, 13.7 × sin 0.15 = 2.05 A. So "0 of 14 healthy runs stopped" at level 0 did not test angle errors or noise.

### 6. "Limit lost": the numbers do not fit one fault

- The wild order asks for 200 N.m, or 2,400 A. The feed-forward part of the maker's loop then asks for full voltage at once.
- At full voltage the samples would read about 108, 190 and 261 A. The current check needs two samples in a row above 120 A. So a trip by code 68 should leave a peak near the 240 A of the "voltage rules off" row.
- Level 0 stored **137 A** and code 68. So the motor did not get full voltage there. Something else held it back.
- **Unclear** whether the memory search did that. Print the count and the addresses first.

### 7. Lumped gear torque: upheld

17.3 × 50 / 30 = 28.8 N.m and then 0. The push is right. The same lump appears after a restart: the motor then moves in steps of 33.3 µs, and later 66.7 µs at the factory 15 kHz, while the rig asks every 50 µs. Single steps then report between 0 and 1.33 times the true torque.

### 8. Dead processor: upheld

`joint.rs` uses 8 V on the branch. `joint.hpp` uses 5 V on the drive's own capacitor. No published run lies between the two.

## New bugs

### A. "Program frozen" at level 0 is a crash, not a freeze (missed, most important)

- **Where:** `chip.py`, `inject('hang')` sends `hang`. `joint.rs` calls `jump_nowhere()`, which jumps to address 0x6000_0000, where there is nothing.
- **What happens:** the processor raises a hard fault, its alarm for impossible instructions. The maker's handler (`moteus_hardfault_handler.cc`) calls `MoteusEnsureOff()`, which switches the bridge off, and then blinks a lamp for ever.
- **What the fault list promises:** "program frozen, timers keep their last output" (`cases/faults.py:13`). In a real freeze the outputs go on until our 200 µs guard acts.
- **Evidence in our own results** (`levels.json`, drive alone): `hang` is off within **0.05 ms**. `masked`, a true freeze that level 0 can also do, is off within **0.25 ms**. Level 1 needs up to 0.30 ms.
- **What it explains:** in all four "drive program frozen" rows of `levels-confirmation.md` the drive acts first at level 0 and the health timer first at level 1. That is 4 of the 11 rows where the first actor differs.
- **What is wrong in print:** VIRTUALJOINT.md says a frozen program "is seen by two parts within 0.2 ms of each other, and either may win". For these rows the reason is a different fault, not a tie.
- **What moves:** distances hardly. 0.2 ms at 1.3 rad/s and 0.4 m is 0.1 mm. But these rows give **no evidence for our guard**. "Same outcome in 52 of 52" includes eight rows with this fault: four alone and four during a planned stop.
- **Fix:** let `hang` do what `masked` does, and keep the crash as a fault of its own. Both are worth testing.
- **Confidence: high.** The code path, the handler and the stored times agree.

### B. The voltage rule assumes a delay that level 0 does not have and hardware may not have

- **Where:** `ext_asked.h`, rule 2. It takes half of each of the last two voltages between two samples. That is right only for a delay of half a period.
- **At level 0** the newer voltage acts alone. **With a late write** (bug 2) the older one acts alone.
- **By hand:** either way one reading misses by half of the change in voltage. Smoothed, that is 0.167 × 0.5 = 1/12 of the change. A jump from 0 to 20.7 V gives 1.7 V, against a limit of about 1.75 V plus the share for current.
- **In normal work it is small:** the loop gives 3,770 × 9.9 µH = 0.037 V for each ampere of error. A 60 A jump is 2.2 V, or 0.2 V after smoothing.
- **What it means:** level 1's "nearest to a trip: 0.51" was measured with exactly the delay that the rule assumes. It should not be quoted as the reserve on hardware. A hard, fast order could cause a false stop.
- **Confidence: high** for the mismatch, medium for its importance.

### C. The level 0 peak is one phase, read once a period

- **Where:** `motor.rs`, last line of `go()`. `peak` takes the largest of three phase currents at the end of each 50 µs.
- **Effect:** with the rotor nearly still, the largest phase is between 0.866 and 1 times the true amplitude. A stored 103 A can hide up to 119 A. Ripple is missing too.
- **What moves:** `peak_a` in every level 0 row, by up to 13 %. It never reads too high.
- **Confidence: high.**

### D. Small ones

- **Permission length is lost.** `inject('no_permission', on=False)` restores the standard 20 ms, not the length this drive was given. Level 1 restores its own. No run takes the fault back today.
- **`off_ms` in fault rows is coarse.** `core.py` stores the trace every 0.25 ms. So "0.25" means "at most 0.25". Use the "alone" rows, at 0.05 ms, for the time to switch off.
- **A line that does nothing.** In `joint.rs`, `x.t.max(now.min(x.t))` is always `x.t`. The clock check it seems to make does not exist. Harmless.
- **The memory search skips 32 kB.** It covers 0x2000_0000 to 0x2002_0000. The fast memory at 0x1000_0000 is a separate store in the emulator, so a copy of the limit there would be missed.

## Checked and not a bug

- Motor equations, signs, the factor 2/3 and the torque constant (8.27 / Kv) are right.
- The energy sum in the capacitor is right: 0.0267 J lifts 1.2 mF from 37.8 to 38.4 V.
- The order of the 23 answer values matches `chip.py`.
- The register numbers in `ASK` and `position()` fit the widths they are sent with.
- Rounding of the current readings loses half a count on each phase alike. That cancels in the motor's own frame.
- The emulator copy holds the same `joint.rs` and `motor.rs` as the source folder.

## Bugs worth fixing, best first

| Rank | Bug | Why | Work |
|---|---|---|---|
| 1 | **A.** Freeze is a crash | Published rows test another fault than they name | Small, then rerun eight rows |
| 2 | **2.** Log when the voltage is written | Decides whether level 1 has the right delay and whether 20 kHz is a good choice | One short emulator run |
| 3 | **1.** Missing delay | Peak currents in faults are too low by up to half | Medium: split the motor step at the load point and at the off pin |
| 4 | **B.** Voltage rule and its delay | The false-stop reserve is not known | Follows from rank 2 |
| 5 | **5.** Dropped differences | Healthy runs at level 0 are easier than they look | Small: use them or refuse them |
| 6 | **6.** Limit lost | The two levels do not run the same fault | Small: print count and addresses |
| 7 | **3 and 4.** Restart | Needed before any recovery test, not before | Small |
| 8 | **C, 7, 8, D** | Labels and corner cases | Small |

## Experiment card: a true freeze at level 0

- **Question:** does our 200 µs guard end a true freeze in the full joint at level 0?
- **Why it matters:** the present rows show the maker's crash handler instead.
- **Method:** repeat the eight frozen rows with `masked` in place of `hang`. Then repeat them as a crash, under its own name.
- **Expected by hand:** off after 0.20 to 0.25 ms. The hand moves at most about 0.1 mm more than now. The first actor becomes a real tie between guard and health timer.
- **Would change our minds:** off later than 0.3 ms, or a restart while the board still thinks the drive is alive.
- **Load:** heavy by our rules (eight level 0 runs of 5 to 30 s each). **Priority: high.**

## Experiment card: full voltage at any moment

- **Question:** how high does the current go when full voltage starts at different moments within a period?
- **Why it matters:** one fixed moment gives one number, and it is not the worst one.
- **Method:** after the delay is repaired, plant the fault at 0, 10, 20, 30 and 40 µs after a sample, at both levels. Record the amplitude, not one phase.
- **Expected by hand:** between 111 and 193 A at the terminals. The worst case is a fault about 20 µs after a sample.
- **Would change our minds:** above 215 A, or the two levels still more than 15 % apart.
- **Load:** light at level 1, heavy at level 0. **Priority: medium.**

## What this review does not cover

- It did not check the emulator's clock counts, the board logic or level 1's motor.
- The sums use average voltages and a stiff supply.
- The cause of level 1's 251 A and of level 0's 137 A is open.
