# Desk review: joint/parts.py and joint/recorder.py

**Verdict: no error here moves a published stopping distance.** `parts.py` holds definitions only, and its units and signs agree with the callers we read. The faults are in what is recorded and in what a guest part may assume.

- **One published prediction is wrong in width:** "robot computer silent: 18.5 / 18.5 / 18.5 ms". The project's own fault table contradicts it (bug 1).
- **The board's recorder misses the start of 9 stops** and shows a silent drive as if it were still answering (bugs 2 and 3). The count of short recordings is computed but never printed.
- **The recorder goes on recording when its own board is dead** (bug 4).

Reviewed 2026-12-23 by reading only. Nothing was run. All project numbers below are **our simulation**. File names are under `independent/commercial/joint/` unless a longer path is given. Read completely: `parts.py`, `recorder.py`, `core.py`, `host.py`, `load.py`, `drives.py`, `core.cpp`, `image/level1.py`, `outside/boards.py`, `supply.py`, `brake.py`, `sensors.py`. Read in part: `cases/play.py`, `cases/scoring.py`, `cases/report.py`, `predict.py`, `image/chip.py`.

Words: the **recorder** is the stop board's own memory, one row a millisecond. The **trace** is the simulator's true record, one row each 0.25 ms, used for scoring. The **health wire** is a line the drive toggles while its control loop runs.

## Suspected bugs, most important first

### 1. Trace times are rounded up to 0.25 ms, and a locked prediction rests on one of them

- **Where:** `recorder.py:32-34` (a row every 0.25 ms), read by `cases/scoring.py` `score()` for `push_ended_ms` and `brake_grips_ms`, and by `predict.py` `machine()` for `silent_off_ms`.
- **What it does:** the first row with the transistors off is taken as the moment they went off. That is 0 to 0.25 ms late, never early.
- **What it should do:** store the exact switching time, or print the time as an interval.
- **By hand:** orders leave every 2 ms, so at 0.748 s and 0.750 s. The robot computer falls silent at 0.750 s, before that order is sent. The last order arrives at 0.748 + 0.0003 = 0.7483 s. The permission of 20 ms ends at 0.7683 s, which is **18.3 ms** after the fault. The next trace row is 0.7685 s, so the score says **18.5 ms**.
- **The larger part of the error is the fixed moment, in `predict.py`, not the rounding.** 0.750 s is an exact multiple of 2 ms. All 40 machines therefore get the same delay. A real silence begins anywhere between two orders, so the delay is 18.3 to 20.3 ms.
- **The project's own runs agree.** In `cases/results/level1-confirmation.json` the 16 machines struck at random moments give `push_ended_ms` of 18.50 to 20.36. Fifteen of the 16 lie outside the predicted 18.50 to 18.50.
- **Published result that moves:** VIRTUALJOINT.md, prediction table, "Robot computer silent: drive lets go after". It should read about 18.3 to 20.3 ms. The hand distance in the next row (115 / 131 / 148 mm) was made at the shortest delay, so it should rise. At 4.7 rad/s and 0.4 m, 1 ms more is about 1.9 mm, so up to roughly 4 mm by speed alone.
- **Why it matters:** the prediction calls itself wrong if a bench reading falls outside its range. A good joint would fail this line almost every time.
- **Confidence:** high for the rounding and the fixed moment. Medium for 18.3 ms, because the order in which the drive counts its permission was not traced.

### 2. The recorder can miss the whole start of a fault, and nobody is told

- **Where:** `recorder.py:11` keeps 0.5 s before the board's first action. `cases/report.py:82` counts recordings that are too short as `unrecorded`, but no table prints it.
- **What it does:** a fault noticed later than 0.5 s has already left the memory.
- **Found in the stored results:** `level1-confirmation.json` holds `"unrecorded": 46`. In 9 rows `recorded_before_ms` is negative, from -91 to -188. All 9 are "brake never opened", which is every noticed run of that fault.
- **By hand:** one of them was noticed 622 ms after the fault. 500 - 622 = -122 ms, exactly the stored value. The brake is ordered open at 30 ms, so that moment is lost too.
- **Also uncounted:** 262 rows have no recording at all, because the board never acted. The count of 46 leaves them out.
- **What it should do:** print the count, and add a slow second memory. One row each 20 ms for 10 s is 500 rows, the same size as today's.
- **Published result that moves:** none. VIRTUALJOINT.md should say that the recorder cannot explain a brake that never opened. SPEC.md states "0.5 s before the first action" and is correct as far as it goes.
- **Confidence:** high.

### 3. Old values look like fresh ones

- **Where:** `recorder.py:18-20` and `:22-25`.
- **What it does:** `said_mode`, `said_fault`, `said_rad`, `said_nm`, `order_rad` and `order_rad_s` repeat the last message for ever. The angle and force columns drop the time of their sample. No column gives an age.
- **By hand:** a drive stops answering at 0.7500 s and the board acts at 0.7595 s. All rows up to 1.0095 s still say mode 10, "makes torque as ordered". That is 260 rows of a drive that is silent, or already reset.
- **Same trap for a sensor:** a dead angle sensor and a joint standing still give the same column.
- **What it should do:** store the age of the last order, answer, angle and force sample, as is already done for the health pulse.
- **Published result that moves:** none. The viewer's page for a board memory (`openstack/viewer/bring.py`, `board()`) draws a dead sensor as a still arm.
- **Confidence:** high.

### 4. The recorder survives the death of its own board

- **Where:** `core.py:70` calls `rec.step` and `rec.hear` whatever the board's state. `recorder.py` never asks.
- **What it does:** with "stop board loses power", "watcher dead" or "watcher program frozen" the recording goes on for 0.25 s after the fault. The processor that would write it is off or stuck.
- **Seen in the results:** all 48 rows of these three faults carry a `recorded_before_ms`.
- **By hand:** power lost at 0.6206 s. A real memory has its last row at or before 0.6206 s, and keeps it only if that memory survives without power. The model writes about 250 rows more.
- **Two smaller cases of the same kind.** With the board fault `bus_deaf` the recorder still hears every answer. With `health_open` it still logs the drive's own pulse times (`core.py:69`), so the record shows a healthy wire while the board sees a broken one.
- **What it should do:** the board should own the recorder and feed it the readings it really has.
- **Published result that moves:** none in distance. Any claim that the recording explains a dead board would be too good.
- **Confidence:** high.

### 5. "Everything the watching board can see" is not everything

- **Where:** `parts.py:93` says so of `BoardIn`. `outside/__init__.py` build() also hands the board `brakes=[x.pins]` and `branch=p.pins`.
- **What it does:** brake coil current, clamp gate and the neighbour's exact current reach the board by a side door. They are not in `BoardIn`, so the recorder cannot store them.
- **Also not stored though ordered or heard:** the main contactor, the clamp test, a planned stop request, motor current, speed and bus voltage from the answers, and `Report.limit`.
- **By hand:** coil current is 24 V / 9.55 ohm = 2.5 A while opening, and 8 V / 9.55 ohm = 0.84 A while held. A broken coil wire reads 0 A. That single number separates "coil never fed" from "brake stuck", and the memory does not hold it. (The voltages and 9.55 ohm are the maker's, as cited in `outside/brake.py`.)
- **What it should do:** move the pins into `BoardIn`, and record them.
- **Published result that moves:** none. The exact neighbour current is already admitted in VIRTUALJOINT.md and SPEC.md.
- **Confidence:** high.

### 6. The counter that exposes a repeated answer is made by the simulator

- **Where:** `parts.py:33` `Report.count`. `drives.py` `report()` fills it from the simulator's clock. `image/chip.py` adds 1 for each answer decoded.
- **What it does:** the watcher ignores an answer whose count has not changed (`studies/watcher/watcher.c:45`). That is what turns "drive repeats its last answer" into "drive silent on the bus".
- **What a real drive sends:** neither level's request asks for a counter. Level 0's request (`ASK` in `chip.py`) covers position, speed, torque, current, bus voltage, mode and fault. The board program expects a count in our own register 0x1e0 and does without it if it is absent (`studies/boardfirmware/fw/stopboard.c:61` and `:90`).
- **By hand:** questions come every 2 ms and the watcher allows 4 silent ones, so it acts after 8 to 10 ms. The table says 9.5 ms middle, 11 ms worst, the same as for "drive answers nothing". Without a counter every repeated answer looks new and this rule never fires.
- **Published result that moves:** "drive repeats its last answer", 16 of 16 stopped. It holds only if every drive runs our patch **and** the robot computer asks for register 0x1e0. Without that, other rules such as the motor and joint angle comparison would have to notice it: later in motion, perhaps never at rest.
- **Confidence:** high that the count is ours. Medium on the size of the effect.

### 7. A planted "supply_cut" is accepted and then does nothing

- **Where:** `parts.py:20` `DriveIn.lead` defaults to True, and `core.py:73` never sets it. `drives.py` `inject()` accepts `supply_cut` because it is in the older fault list. `core.cpp` `jc_advance` then sets `bus.open` from `lead` at every step.
- **By hand:** the fault opens the lead at 0.7500 s. The very next call, for 0.7500 to 0.75005 s, closes it before any time passes. The run stays healthy.
- **What it should do:** raise `KeyError`. SPEC.md promises that an unknown kind is "not tested", never "passed".
- **Published result that moves:** none. The published row "drive supply wire cut" uses another kind, `lead_cut` (`cases/play.py`), which sets both `lead` and `lead_on`.
- **Confidence:** high for level 1 by reading. Level 0 has no branch of its own for it in `inject()`.

### 8. The resistance a drive reports is thrown away

- **Where:** `parts.py:61` promises that `solve()` receives each drive's own resistance. `core.py:26` `felt()` works it out. `outside/supply.py` `solve()` reads only items 0 and 2 of each entry, and uses capacitor and lead values from the machine's data.
- **By hand:** lead 0.01 ohm times 1.2 mF is 12 us. Over 50 us, `felt` = 50e-6 / (1.2e-3 x (1 - e^-4.17)) = 0.0423 ohm. That number is correct and unused.
- **When it hurts:** a guest drive with 0.2 mF on its board, plugged in with today's machine data. If its capacitor moves 0.1 V in a step, the supply expects 1.0 mF x 0.1 V / 50 us = 2 A too much. The next step pays that back, so charge is kept but the branch voltage is disturbed.
- **Published result that moves:** none. Every drive we read takes the same 1.2 mF and 0.01 ohm from the same data.
- **Confidence:** high.

### 9. Rotor-side and joint-side columns stand side by side without a label

- **Where:** `recorder.py:19-20`. `said_rad` and `said_nm` are motor side. `angle`, `force` and `order_rad` are joint side. The file holds neither the gear ratio nor the starting turn.
- **By hand:** holding 17.28 N.m, friction left out, the force column reads 17.3 and `said_nm` reads 17.28 / 15 = 1.15. At a joint angle of 0.30 rad with the drive four turns up, `said_rad` is 4.5 + 25.1 = 29.6.
- **What it should do:** put the ratio and the starting turn into the file, or name the columns `rotor_`.
- **Published result that moves:** none. The viewer uses neither column.
- **Confidence:** high.

## Hidden assumptions

- **One recording for each power-up.** The first action ends it for good 0.25 s later (`recorder.py:13`). A planned stop uses it up. A second fault, a slow slide or a long fall is not recorded.
- **There is room for it.** One joint needs 16 columns x 751 rows x 4 bytes = 48 kB. Four joints need 52 x 751 x 4 = 156 kB. The board program's linker file gives 80 kB of memory (`studies/boardfirmware/fw/g474.ld`). A text search found no recorder in that program, so today the recorder exists only in the simulation.
- **Short gaps are mostly invisible.** Pulses come every 0.05 ms and rows every 1 ms. If the health wire pauses for 0.30 ms, only a row in the last 0.25 ms of the pause shows it: about 1 chance in 4. The log still names the stop, but a pause just too short to stop anything leaves no trace.
- **Safe and unsafe defaults are mixed.** `Lines()` starts as brake closed, reset, stop wire open. `DriveIn()` starts as no reset, stop wire closed, and `BranchLines()` as supply on. A guest caller that forgets a field gets a drive that runs. `core.py` always fills the reset and stop fields.
- **Orders carry joint angles that are not on the bus.** The robot computer adds `joint_rad` and `joint_rad_s` for the listeners (`host.py`). A real board must work them out from the motor angle, the ratio and the starting turn. Both sides find that turn from the same sensor, so the answer should be the same in every case we thought through.
- **An answer carries its true time.** `Report.t` is when the drive answered, and the board subtracts it from now. A real board knows only the arrival, 0.3 ms later. At 4.7 rad/s that is 0.0014 rad against a limit of 0.065 rad: harmless.
- **`Report` has no field for the joint.** `core.py:67` adds one from outside, and the readers fall back to joint 0 if it is missing. A guest rig that forgets it would credit every answer to joint 0.

## Checked and right

- **Signs.** Positive lifts on both sides, gravity is negative, current into the drive is positive. `core.py`, `load.py`, `host.py` and `core.cpp` agree.
- **Gear side.** The brake's 4 N.m is on the motor shaft: 4 x 15 = 60 N.m at the joint, against a load of 17.3. No code we read uses it on the joint side.
- **Mean speed handed to the drive** (`core.py:73`): v + h/2 x last acceleration. The worst moment is the brake gripping, about 60 / 0.18 = 333 rad/s2. The mismatch is then 17.3 x 0.5 x (50e-6)^2 x 333 = 7e-6 J in one step. Energy does not leak here.
- **Trigger order.** Rows before the first action go into the ring, later ones into the tail. The ring is not overwritten after the trigger.
- **Freeze time.** The pulse age is taken from the exact last edge, so a lasting freeze can be dated to one control step in spite of the 1 ms rows.
- **Distances from the trace.** Between rows 0.25 ms apart a peak can hide at most a x dt^2 / 8 = 333 x (2.5e-4)^2 / 8 = 2.6e-6 rad, or 0.001 mm at the hand. Rounding harms times, not distances.
- **Truth stays out of the recorder.** No column comes from `truth()`. A test checks the column names. It would not catch bug 4.
- **Random numbers.** Neither file draws any. A fault run and its planned stop share seeds on purpose, so that they differ only by the fault.

## Test proposals (described, not coded)

| Bug | Test | Expected by hand | Load | Priority |
|---|---|---|---|---|
| 1 | Silence the robot computer at 0.7500, 0.7505, 0.7510 and 0.7515 s. Compare the scored time with the drive's own switch-off time | True delays 18.3, 19.8, 19.3 and 18.8 ms. Scored times 0 to 0.25 ms later. A spread under 1 ms would prove us wrong | light | high |
| 2 | Play "brake never opened" once. Demand that the memory holds the release at 0.03 s, or that the report prints that it does not | Fails today: the memory starts about 0.1 s after power-up or later | light | high |
| 3 | Make the drive mute at 0.75 s. Look for a column that differs between "silent" and "answers mode 10" | None differs today | light | high |
| 4 | Take the board's power at 0.75 s. Demand no row later than that | About 250 rows today | light | medium |
| 5 | Break the coil wire. Demand that the memory alone tells it from a brake stuck shut | It cannot today | light | medium |
| 6 | Repeat the last answer with a count that goes on rising, moving and at rest | The "silent" rule never fires. Any stop comes from another rule | light | high |
| 7 | Inject `supply_cut` into `core.Rig`. Demand `KeyError` or a falling capacitor voltage | Neither today | light | medium |
| 8 | Give a drive 0.2 mF and leave the machine data alone. Demand an error, or the same branch voltage as with matching data | They differ today | light | low |
| 9 | Hold still, read one saved file and turn `said_nm` into joint torque using the file alone | Impossible today: no ratio in the file | light | low |

**Do first:** correct the 18.5 ms line by a new prediction under a new name, because the locked file must stay as it is. Then print the `unrecorded` count.
