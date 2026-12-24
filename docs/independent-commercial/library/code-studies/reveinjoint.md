# Code review: Revision E inside the virtual joint (`studies/reveinjoint`)

Desk review, 2026-12-23. **Nothing was run.** I read every program file of the study, and `joint.hpp`, `core.cpp`, `drives.py`, `level1.py`, `more.cpp`, `play.py`, `scoring.py`, `host.py`, `boards.py`, `reve_now.c` and Revision E's `inspect.h` and `sender.h` (commit `00001f2e`) as far as needed. I skimmed `prepared.h` and `advance.h` only. All numbers are **our simulation**, and nothing here is a measurement. Paths are under `independent/commercial/` unless given in full.

## Verdict

**I found no wrong unit, sign or gear side, and nothing that overturns the main comparison (bad runs, better and worse). Several side results need repair.**

1. **"Who acts first" is wrong for one row.** The monitor without a cutoff seems to make the drive react first in 35 more runs than the bare loop. By my count all 35 come from a labelling rule.
2. **"The alarm only stops the health wire" is not what the code does.** The alarm also travels in the drive's bus answer, to the stop board and the robot computer.
3. **The second current sensors were copied without their delay.** So the monitor is judged on cleaner data than its own designers used.
4. **The topic page is out of date.** It still shows the first scoring. The new files already hold different healthy results (below).

Words: **loop** = Revision E's current control alone. **Monitor** = its second program, which compares two sets of sensors. **Wired** = monitor without a cutoff. **Best** = monitor with a cutoff that opens the transistors directly. **Health wire** = a line that the drive toggles while it works.

## The new results differ from the page

Counted by hand from `results/healthy-confirmation.json` and `results/stops-confirmation.json`, drive "best":

| | Page (first scoring) | Stored now |
|---|---:|---:|
| Healthy machines stopped by the monitor | 7 of 14 | 5 of 14 (6 of 196 runs) |
| Planned stops with a false alarm on the way down | not on the page | 6 of 56, on 6 machines |
| Machines with a false alarm in either list | - | **9 of 14** |

- **With the noise its maker states for the simulated board (0.36 A), 98 of 98 healthy runs with the monitor were stopped.** moteus and the bare loop: 2 of 98 each (`results/x1-confirmation.json`).
- **Not only warm motors.** Machine 47612 had a winding at -10 C. Its drive believed a resistance 20 % too **high**, and the monitor stopped it too (`results/why.json`).
- The page says the cause is a value 18 to 26 % too low. The stored range is now -31 % to +20 %. "Wrong resistance, either way" fits; "warm" does not.
- The fault table of the second scoring was not stored when I looked. Bugs 1, 2 and 4 below use the first scoring's rows (`results/earlier-joint/`). The code behind them is unchanged as far as `CONDITIONS.md` says.

## Suspected bugs

### 1. A let-go by the board or the guard is credited to the drive (row "wired")

- **Where:** `studies/reveinjoint/drive.py:40` (`code`) together with `joint/cases/scoring.py:53` and `:60`.
- **What it does:** after an alarm, `code()` returns 400 for ever. When the transistors go off later for any reason, the scorer sees a non-zero code and books "drive error check". It also moves that moment to just **before** the health timer, if the timer acted less than 1 ms earlier.
- **What it should do:** use 400 as the cause only when the monitor really opened the transistors ("best"). In "wired" the cause is the guard timer, the reset or the health timer.
- **Hand example,** "drive program frozen", machine 47001. The physics is the same in both rows:

| Drive | Health timer | Transistors off | Booked as first |
|---|---:|---:|---|
| Loop only | 0.180 ms | 0.230 ms | health timer (a board) |
| Wired | 0.180 ms | 0.230 ms | drive error check (the drive) |

- **What moves:** the table "Who acts first". In the stored rows I count 35 "wired" runs where code 400 came first and the health timer acted too. Published: 207 drive-first for wired, 172 for the loop. 207 - 35 = **172**, exactly the loop's number.
- **What does not move:** bad runs, distances, better and worse.
- **Confidence: high** on the code and the example. High on the count, which is a text count over stored rows.

### 2. In "wired" the alarm also goes out on the bus

- **Where:** `drive.py:47`. `report()` puts `self.code()`, so 400, into the fault field. `joint/host.py:28` stops the plan on any reported fault. `joint/outside/boards.py:114` and `:132` hand it to the stop board.
- **What it should do:** `drive.py:8` and `CONDITIONS.md` say that the alarm only stops the health wire. The monitor is meant to be a separate chip, and no wire from it to the drive's bus program is described. So the answer should carry only faults the loop knows.
- **Stored evidence:** "motor angle sensor frozen, during a planned stop", machine 47000, wired. First to act: the watcher with "drive reports a fault", at 2.4 ms. The loop's own fault and the law's fault are both 0 in that row, so the reported fault can only be the monitor's.
- **Hand example:** health wire stuck at "healthy", then a monitor alarm. By the written design nobody hears it. In the code the next answer, at most about 2 ms later, tells both the board and the robot computer.
- **What moves:** "What the monitor adds, without a cutoff" (60 better, 12 worse) is a little too good, and the cutoff's own gain a little too small. I expect few runs, because the health wire usually speaks first.
- **Confidence:** high on the code, low on the size.

### 3. The second current sensors have no delay

- **Where:** `monitor.hpp:19` and `:23`.
- **What it does:** it copies gain error, offset and noise from Revision E's own model (`reve/lab/sidecar.py`, function `alternative`). It leaves out the first three values there: lead 0.85 to 1.15 us, filter 1.05 to 1.35 us, amplifier 0.10 to 0.23 us. The first sensors have no delay in this joint either.
- **What it should do:** give both sensor sets their own delay, or say in `CONDITIONS.md` that both are instant.
- **Hand example:** the monitor compares averages over 12 readings, 12 x 0.667 us = 8 us. If the delays differ by 0.3 us and the current changes by 5 A within that window, the averages differ by 0.3 / 8 x 5 A = 0.19 A. Fixed errors already use 0.006 x 20 A + 0.09 A = 0.21 A. Together 0.40 A of the 0.586 A limit, instead of 0.21 A. (0.3 us and 5 A are my examples, not sourced.)
- **What moves:** false alarms would rise, most at high current ripple. The study's result that the monitor stops healthy machines would get worse, not better.
- **Confidence:** high that it is missing, medium that it matters.

### 4. A false alarm during a planned stop counts as noticing the fault

- **Where:** `run.py:62-68` (the reference stop has no monitor) with `joint/cases/play.py:223` and `scoring.py:66`.
- **What it does:** acts that also happen in the healthy planned stop are removed as "no news". The reference stop now has no monitor, so the monitor's own false alarms are never removed.
- **Hand example** (first scoring, wired): "health wire stuck healthy", machine 47001, fault at 0.558 s. The alarm came at 0.6413 s, 83 ms into the planned stop. This fault does not touch the monitor's sensors. The row says noticed after 95.7 ms by "drive error check". Machines 47003, 47005 and 47007 show the same pattern.
- **What it should do:** take distances from the stop without the monitor (that part is a good repair), but take "usual acts" from a planned stop **with** the drive under test.
- **What moves:** "Runs that somebody ended" (520 against 475) and the late times in "Who acts first". Bad runs do not move, because an ordered stop is not judged by who noticed.
- **Confidence: high** for these rows, medium for the total.

### 5. The healthy list and its explanation come from different program states

- **Where:** `why.py:31` stores the hash of the **live** files. The lists store the hash of the **frozen** copy. The test looks only at `*-confirmation.json` (`tests/test_reveinjoint.py:195`).
- **Evidence:** `healthy`, `stops` and `x1` carry `e617a1da732e`; `why.json` carries `5ae8e4c53513`. The joint part is the same (`eac6b63c191c`), so a file of this study changed in between.
- **What it should do:** run `why` from the frozen copy and include it in the test.
- **What moves:** perhaps nothing. Today nobody can tell from the files.
- **Confidence:** high on the mismatch, low on any effect.

### 6. After a trip the drive goes on reporting its last current and torque

- **Where:** `studies/weakout/reve_now.c:84` writes current and torque only while driving. Nothing clears them at line 89. `drive.py:47` passes them on.
- **Hand example:** it trips at 15.5 A. The answers keep saying 15.5 A x 0.083 N.m/A = 1.29 N.m, or 19 N.m at the joint, while the true value is 0. With the shaft falling at -60 rad/s the stop board expects (-77 + 9) W / 37.8 V = -1.8 A. It then sees 1.8 A "too much".
- **What moves:** probably nothing published. The board's limit there is 20 A for 20 ms. The advice "force sensor and motor torque disagree" can appear without cause.
- **Confidence:** high on the code, high that it is small.

### 7. The tie rule stops at the 25 mm line

- **Where:** `table.py:35`. If exactly one of two runs is "bad", the 5 mm tie rule is skipped.
- **Hand example:** 25.2 mm against 24.8 mm counts as a full win, though the difference is 0.4 mm. 24.8 against 20.0 mm is a tie.
- **What moves:** single wins and losses in every comparison, either way. The cutoff is already shown at 20, 25 and 30 mm; the comparison with moteus is not.
- **Confidence:** high on the code. It follows the page's definition, so call it a weakness, not a slip.

### 8. Bad outcomes that a table can hide

- **"Wrong motion, middle / worst"** (`table.py:64`) covers only runs with the outcome "stopped". An arm that was never stopped is not in the worst value, and an unnoticed run has none. The column title should say so.
- **"Spoiled" machines vanish.** If the monitor stops the undisturbed run, all faults of that machine drop out (`table.py:26` and `:43`). That is a false alarm that improves the total. In the first scoring all four rows had 640 runs, so none was lost. The new table should print the number; today only the console does (`table.py:212`).
- **Confidence: high.**

### Small: the planned stops use one set of moments for every stream

`run.py:81` seeds from 4712, the machine and the stop number, not from the stream. A development run on the same machine number would see the scoring moments beforehand. I found no stored file that did this.

## Hidden assumptions

- **Noise is independent from reading to reading.** Revision E averages 12 readings 0.667 us apart and so gains a factor 3.5. A real amplifier is slower than that. If only 4 of the 12 were independent, the noise of the three-phase sum at 0.36 A would be 0.36 x sqrt(3/4) = 0.31 A instead of 0.18 A, against a limit of 0.293 A. At 0.04 A nothing changes (0.035 A).
- **The second sensors keep one noise level,** 0.68 steps or 0.033 A, also in the lists with 0.145 and 0.36 A.
- **No current offset and no gain error on the first sensors.** `CONDITIONS.md` names only the gain. Revision E's monitor adds up **raw** codes without its zero calibration, so a real offset of 0.1 A a phase would use 0.3 A, all of its 0.293 A limit.
- **The angle rule is nearly used up by assumed errors.** Limit: 4608 / 65536 of a turn = 25.3 electrical degrees. Second track: wobble up to 40 arcmin x 20 pole pairs = 13.3, mounting 2.0, half a step 1.8. Together 17.1. The drive's own zero error is 2.9 (one standard deviation). Little is left for a wrong resistance. `why.py` tried resistance, torque constant and noise, but **not** the angle errors.
- **The second track is judged with the motor's true electrical zero** (`monitor.hpp:24`). A real one would need its own calibration.
- **The cutoff acts in the instant of the last reading.** No sending, checking or driver delay. `CONDITIONS.md` says so for the link only.
- **Revision E has no counterpart to the speed limit of moteus** (`servo.max_velocity`). The conditions table does not list this.

## Checked and right

- **Reading order.** The 25 readings end 18 steps into the period. Index 24 maps to (24 + 19) mod 25 = 18. The monitor sums 7 to 18, the same 12 that the loop uses.
- **Amperes.** Revision E: 5 V / 4096 / (0.5 mohm x 50) = 48.8 mA a step. moteus x1: 3.3 V / 4096 / (0.5 mohm x 20) = 80.6 mA. The noise is converted with the right one for each drive.
- **Rule limits.** 144 / 12 x 48.8 mA = 0.586 A, and 72 / 12 x 48.8 mA = 0.293 A.
- **Alarm names** in `drive.py:19` are in the bit order of `inspect.h`.
- **Dead time.** 134 counts x 0.25 / 5600 = 0.60 % of a period. 100 ns / 16.67 us = 0.60 %.
- **Current ceiling.** 72 A / 1.2 = 60 A.
- **Resistance.** 24 mohm x 1.334 + 3.1 mohm = 35.1 mohm at 110 C. Believed 27.1 mohm is 23 % too low, inside the stored range.
- **Gear side.** Position, speed, stiffness and following-error limits are all on the motor shaft for both drives. The two limits are turned from turns to radians.
- **Missing-record rule.** An ordinary switch-off is no alarm: the transistors are already off when the second missing record is counted.
- **Randomness.** The second sensors draw from their own stream (number 21), apart from noise (0 to 2) and angle sensor (5). A silent monitor therefore changes nothing, which justifies the copied rows.
- **No hidden knowledge.** The rules see only packets. The code that fills the packets uses the true shaft angle and true current, as a sensor model must.
- **Unchanged controller code** is checked against the commit, and every text substitution must fit exactly once.

I did not check the energy account, the 60 kHz switching loss, the profile bytes, or Revision E's own observer.

## Tests to add (described, not coded)

1. **Who acted first.** Freeze the program in "loop" and "wired" on one machine. Both must name the same first actor and the same time.
2. **Alarm stays off the bus.** "Wired" with a dead current sensor and the health wire held healthy. No answer may carry a fault that the loop did not raise. "Best" may, if a feedback wire is declared.
3. **Sensor delay.** Equal delays on both sets: no change in alarms. Then 0.3 us difference during a fast move: the difference of the sums must match the hand formula (delay / 8 us x change of current) within 20 %.
4. **False alarm is no notice.** A machine whose monitor speaks in a healthy planned stop, then the same stop with a harmless fault such as a dead force sensor. The row must say that nobody noticed the fault.
5. **One program state.** Every file in `results/`, `why.json` included, carries the same hash.
6. **Silence after a trip.** 1 ms after any trip the reported current must be under 1 A.
7. **Tie at the line.** Made-up rows of 25.2 and 24.8 mm. Decide the wanted answer, write it on the page, test it. Also print the comparison with moteus at 20 and 30 mm.
8. **Nothing disappears.** Runs + spoiled + not tested must equal faults x machines for every drive, and the page must show all three.
9. **Moments differ by stream.** The planned stops of two streams must not share a moment.

## Experiment card

- **Question:** which error uses up the monitor's angle margin: resistance, electrical zero, or wobble of the second track?
- **Why it matters:** the page advises to correct for winding temperature first. That may not be enough.
- **Method:** the 12 false-alarm runs in `why.json` again, each with one thing made perfect: electrical zero, wobble, mounting. Then fresh machines with the resistance right.
- **Expected by hand:** at 40 A and 110 C the resistance is off by 8 mohm, so 0.32 V. Against 3.9 V from the motor at 70 rad/s that turns the angle by about 5 electrical degrees. Wobble gives up to 13. So removing the wobble should quiet several of the "ABS" runs too.
- **Would change our minds:** no run goes quiet without the resistance being right. Then the page's advice stands.
- **Load:** light to heavy (12 x 3 short runs, then a list). **Priority:** medium.
