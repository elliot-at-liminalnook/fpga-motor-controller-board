# Attack on the level 1 desk review

Checked 2026-12-23 against [the first reading](level1.md), by reading and hand sums only. Nothing was compiled or run.
All project numbers are **our simulation**. Paths are under `independent/commercial/` unless a link says otherwise.

## Verdict

**All eight bugs are real code faults. Four of the statements about their effects were wrong or too strong.**

- **Bug 1 is the only one that visibly moves a published distance.** Pairing the stored runs machine by machine confirms it: 25 mm should be about 17 mm.
- **Bug 2 is now proved from a stored row**, not only from the code.
- **Bug 6 was placed wrongly.** The published confirmation table does use the bent "full voltage". The first reader said it does not.
- **A new bug:** a planted wrong voltage starts 25 to 75 µs late. It moves the peak currents more than bug 6 does, and the other way.
- **The proposed test for bug 7 would mislead.** Its setting also delays "transistors off", which the real program does not do.
- Nothing here changes the advice to buy moteus drives and add stop boards.

## Words used

- **Control step:** one run of the fast control program, every 50 µs at 20 kHz. The program takes about 27 µs of that.
- **Exchange step:** how often the joint model swaps values with the drive. Also 50 µs.
- **Health wire:** a line the drive toggles at the end of each good control step.
- **Lapse:** how long the stop board waits for a new pulse before it closes the brake. Machines get 0.17 to 0.29 ms (`joint/outside/data.py:42`).
- **Door:** a function we added to the compiled drive library so that a test can plant a fault (`joint/image/shim/doors.h`).
- **Dead time:** the short gap when both transistors of a leg are off.
- **Level 0:** the compiled firmware on a processor model. **Level 1:** the same source compiled for a PC.

## The eight bugs

| # | Bug | Code fault | Stated effect |
|---|---|---|---|
| 1 | Crashed drive still pulses | **upheld** | upheld for "crashes in motion"; **refuted** for "dead at start" |
| 2 | Health edge one step early | **upheld, proved** | upheld |
| 3 | Stop wire read one step late | **upheld** | upheld, but it cancels against bug 2 |
| 4 | Guard timer starts at the wrong moment | **upheld** | too small for half of all freezes; the 50 A is an upper bound |
| 5 | Speed filter 400 against 600 Hz | **upheld** | unclear, as the first reader said |
| 6 | "Full voltage" is cut off | **upheld** | **partly refuted**: wrong table, wrong direction |
| 7 | Voltage delay of the unpatched program | **upheld** | plausible; the test needs a change |
| 8 | "1 is a trip" | **upheld** | wording only |

### 1. A crashed drive goes on pulsing: upheld

- `joint/cases/level1.py:47` plants a crash with `jc_reset` only. That switches the transistors off (`studies/capstone/joint.hpp:72,91`).
- `control()` returns early only for `hang` or `dead_mcu` (`joint.hpp:78`). A crash sets neither, so the program keeps running and toggling.
- `ImageDrive.advance` counts those toggles and drops the correct value from `core.cpp:27`.

**Same machine, same moment** (`joint/cases/results/level1-confirmation.json`):

| Machine | Crash noticed, ms | Frozen noticed, ms | Crash beyond, mm | Frozen beyond, mm |
|---|---:|---:|---:|---:|
| 11, fast lowering | 4.10 | 0.15 | 25.2 | 17.5 |
| 14, fast lowering | 1.20 | 0.20 | 16.5 | 14.5 |
| 6 | 0.65 | 0.15 | 17.9 | 17.2 |
| 0 | 0.85 | 0.20 | 13.9 | 13.4 |
| 15 | 8.86 | 0.16 | 0.0 | 0.0 |

- On machine 15 the board still logs "pulses present" 11.9 ms after the crash. So the pulses can outlast the stated 8.7 ms.
- After the repair the worst case should be about **17 to 18 mm**. This agrees with the first reader and now rests on pairs.
- **Refuted:** "drive dead at start" does not need repair. All 16 rows say "health wire never started" at 40.05 ms. No pulse misled the board there. A rerun is a check, not a correction.

### 2. The health edge is one step early: upheld and proved

- `until()` handles a control step that falls on the end time before it returns (`joint.hpp:92-97`). The formula at `level1.py:48` assumes that it does not.
- **Proof from a stored row.** Machine 9, program frozen, noticed after 0.1179 ms. The board acts on the 50 µs grid, so the freeze came 0.1500 − 0.1179 = 0.0321 ms after a control step.
- The board therefore acted 0.150 ms after the last true pulse. **No board in the study has a lapse below 0.17 ms.** Counted from an edge dated 50 µs too early the age is 0.200 ms, which fits.
- The further 27 µs, because the pin moves at the end of the program, is also right (`ext_wire_.ISR_Done` stands near the end of the step).

### 3. The stop wire is read late: upheld

- The door sets a flag. The input pin changes in `joint_pins()`, called from `sync_pins()`, which runs after the control program (`adapter.cc:203-205`, `build.py:61`).
- **The stored evidence is weaker than claimed.** "Alone", the stop wire takes 0.1 ms at level 0 and 0.2 ms at level 1. A planted full voltage shows the same two numbers and does not touch this wire. Only the code proves this bug.
- **Bugs 2 and 3 cancel exactly for the health timer.** Wire open at 190.00 ms, lapse 0.23 ms:
  - Today the last pulse is at 190.10 and is dated 190.05.
  - Repaired, the last pulse is at 190.05 and is dated 190.05.
  - Both give 190.28, seen at 190.30 ms. **Repairing only one of the two would make this row worse.**

### 4. The guard timer: upheld, and larger for half of all freezes

- `joint.hpp:78` counts from the freeze and looks only at control steps. The real timer is rewound at the end of a good step and needs no program (`ext_watchdog.h:161-172`).
- **What was missed:** a freeze can strike **inside** the program. Then the timer was last rewound one step earlier. That holds for about 27 / 50 = 54% of random moments.

Times below count from the last control step before the freeze.

| Freeze comes | Hardware off | Model off | Model late by |
|---|---:|---:|---:|
| after the program has ended | 27 + 200 = 227 µs | 252 µs | 25 µs |
| inside the program | −50 + 27 + 200 = 177 µs | 252 µs | **75 µs** |

- A freeze exactly on a step still depends on rounding: 202 or 252 µs.
- **The 50 A is an upper bound.** At full voltage the current bends as it rises. End value 20.7 V / 0.0295 ohm = 702 A, time constant 9.9 µH / 0.0295 ohm = 336 µs, motor at rest:
  - 177 µs: 288 A. 227 µs: 345 A. 252 µs: 370 A.
  - So the model is about **26 A** too high for a late freeze and about **82 A** for one inside the program.
- With normal voltage on the motor the effect on the hand is negligible.

### 5. Two speed filters: upheld

- The adapter sets 600 Hz and then applies the pending settings, which hold the factory 400 Hz (`adapter.cc:163,169`; `openstack/twin/__init__.py:32,107`). `chip.py:58` puts its 600 Hz last.
- The trap with `current_bw_hz` is real too. The factory table holds `servo.pid_dq_hz` = 100, and it wins at level 1 unless the joint sets it.
- **Unclear:** the effect on the hand. No stored run separates it from dead time, which level 0 lacks altogether.

### 6. The bent "full voltage": upheld, with two corrections

- The sums are right: 0.933 of the size on average, 13% lost at the worst angle.
- **Refuted: "the confirmation tables use the other, better routine."** `Faults.inject` first tries the drive's own `inject` (`cases/level1.py:42`). `ImageDrive` has its own `wrong_volts` (`image/level1.py:54`), so the door is used. The better routine serves only drives without that door, and "program frozen at full voltage".
- The effect on that table is small. Cutting begins at 0.44 / 0.5485 = **0.80** of full voltage. Of the 16 stored draws, 7 lie above that.
- **Refuted as a net statement: "peaks are too low."** The new bug A below pushes the same peaks up by more.
- The better routine is cut too, a little: 0.5 + 0.475 = 0.975 against 0.94.

### 7. The voltage delay: upheld, medium confidence

- `adapter.cc:117-118` uses 3,316 cycles for every image. The joint image needs 4,554 for the whole step, and half a period is 4,250.
- The second look at the [patches](../patches/REVIEW.md) puts the miss at 94 to 165 cycles. The write itself has still not been logged.
- The sums hold: 0.14 V at 4.7 rad/s and 0.9 V at 12 rad/s. At 12 rad/s the limit is 1.7 + 0.05 × 10 = 2.2 V, so 41%.
- **The proposed test is flawed.** `latch_halves` = 2 delays the whole output of the program, "off" included (`joint.hpp:81`). The firmware clears the "all off" pin at once (`DoHardStop`, `Drv8323::PowerOff`). Only new voltages wait for the half period.
- So the test is good for the *score* of healthy runs. Any *time to off* from it would be 25 µs too long.

### 8. "1 is a trip": upheld

- The rule needs 12 steps in a row (`ext_asked.h:100,113`). The door keeps the largest single value (`doors.h:6`).
- For the voltage score the sentence is right. The weak fault tripped at 1.0007.

## What the first reader missed

### A. A planted wrong voltage starts 25 to 75 µs late

- **Where:** `doors.h:7-11`, called from the adapter's `step()`. The routine in `cases/level1.py:14-17` shares the fault.
- **What it does:** it changes the program's *next* output. That comes at the next control step, 0 to 50 µs later, and acts half a period after it.
- **What it should do:** act at once. The door's own text says the bridge gives this voltage "whatever the program wrote". Level 0 does act at once (`motor.rs:78`).
- **Hand example,** full voltage planted at 190.000 ms, just after a step:

| | Level 1 today | Acting at once |
|---|---|---|
| Voltage starts | 190.075 | 190.000 |
| First step that sees it | 190.100, after 25 µs of it | 190.050, after 50 µs of it |
| Unexplained voltage after one step of smoothing | about 9.7 / 6 = 1.6 V, no trip | about 19 / 6 = 3.2 V, trip |
| Transistors off | 190.175 | 190.075 |
| Full voltage lasts | 100 µs | 75 µs |

- The limit is at least 1.7 V. The stored 0.2 ms for "alone" fits the left column.
- **Moves:** the stored 251 A is probably about a quarter too high, not a tenth too low. Level 0 stored 103 A for the same fault. Times to notice wrong voltages are up to 0.1 ms too long. The hand hardly moves.
- **Confidence:** high for the code, medium for the peak.

### B. Dead time explains the slow weak-voltage row better

- The first reader said the planted −2.49 V lies close to the motor's own −3.9 V. That is only half of it.
- Lowering at top speed needs about −3.9 + 0.4 = −3.5 V. Dead time takes about 0.84 V, so the program already *asks* for about −2.7 V.
- The planted −2.49 V is then only about **0.2 V** away from what the program was sending. Without dead time the gap is about 1.0 V.
- This fits 4.65 ms and 17.9 A at level 1 against 0.95 ms and 35.1 A at level 0.
- **Confidence:** medium. It is an estimate that nobody has run.

### C. The angle sensor is perfect as well

- `outside/data.py:32` gives only the number of steps for each turn. Angle noise and once-a-turn errors are zero. Machines differ only in a fixed offset.
- By hand, an **assumed** 1 mrad once-a-turn error is 20 mrad at the magnet. At 12 rad/s that is 0.02 × 10 V = 0.2 V, about a tenth of the limit.
- It should join the first reader's experiment card on imperfect sensors.

### D. Current-sensor offset and gain look harmless to the voltage rule

- The first reader left this open. The largest factor is inductance over step time: 9.9 µH / 50 µs = 0.2 V for each ampere that jumps from one step to the next.
- A steady offset turns with the magnet. At 3,600 rad/s it moves by 0.18 of its size in a step, so 1 A gives about 0.04 V, plus 0.03 V in the resistance.
- That is under 5% of the 1.7 V limit. The run is still needed.

## Other claims, checked

| Claim | Result |
|---|---|
| Dead time fills half the healthy margin | **Upheld in substance.** The page compares 0.50 without the resistance room to a stored 0.506 with it. Like with like: about 0.53 by hand against 0.578 stored without room (`hot.json`). n1, with 118 ns in place of 875 ns, scores only 0.077 (`n1.json`); its limit is also looser, 2.5 V |
| Noise alone gives 0.08 V | **Upheld:** 0.36 × 0.816 × 1.414 × 0.198 = 0.082 V |
| Motor constant 99.6 rpm/V, gear side, 36 rad/s | **Upheld** by repeating the sums |
| Orders are never read early | **Upheld** (`joint.hpp:64`) |
| The drive does not limit motor temperature | Not checked |

## Bugs worth fixing, in order

| Rank | Bug | Why here |
|---|---|---|
| 1 | Crash still pulses (1) | The only published distance that is clearly wrong, 25 against about 17 mm |
| 2 | Health edge and stop wire (2 + 3), **in one change** | They cancel. Repairing one alone makes rows worse |
| 3 | Voltage delay (7) | It can hide false stops at high speed. Delay new voltages only, never "off" |
| 4 | Planted voltage: start at once (A) and shift all three phases together (6) | Same few lines. Peaks and level comparison depend on it |
| 5 | One settings list for both levels (5) | Without it the level comparison is not like for like |
| 6 | Guard timer (4) | Matters for peak current in "frozen at full voltage" only |
| 7 | Wording of the score (8) | One sentence |

**Tests to change from the first page:**

- **Bug 4:** add freezes at 5 and 20 µs, inside the program. Expected off: 177 µs after the last step began.
- **Bug 7:** delay the voltages and keep "off" at half a period.
- **Bug A:** plant full voltage 10 µs after a step. The motor current must change within 1 µs.

### Experiment card: perfect sensors and dead time together

- **Question:** which of dead time, current noise and angle error uses up the healthy margin of the voltage rule?
- **Why it matters:** today's margin mostly reports one guess, 875 ns.
- **Method:** healthy jobs at 50 and 875 ns, each with and without 4.5 codes of current noise and a 1 mrad once-a-turn angle error. Use the repaired voltage delay.
- **Expected by hand:** 875 ns uses about 0.45 to 0.5. Noise adds under 0.05. Angle error adds about 0.1 at 12 rad/s. The later voltage adds about 0.4 at 12 rad/s.
- **Would change our minds:** a healthy score above 1. The four parts add to about 1.0 at 12 rad/s, so this is a real possibility.
- **Load:** light. **Priority:** high.

## Limits of this review

- Everything is code reading, stored results and hand sums.
- The machine-by-machine table uses the stored confirmation run. Its files changed later for other faults.
- We did not read the whole of the maker's control code, and did not check the thermal claims.
