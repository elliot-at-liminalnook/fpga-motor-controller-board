# Second reading of parts.md: which bugs hold

**All nine reported bugs hold in the code. Three need narrower wording: 2, 3 and 6. No published distance is refuted.**

- **Worth fixing first:** two lines of the locked prediction are too narrow, not one. The second is "program frozen: brake coil off after 0.15 to 0.25 ms". It should be about 0.12 to 0.29 ms.
- **The first reader's cure for "old values look fresh" is not enough.** An age counted from arrival cannot show a drive that repeats its last answer.
- **New:** a guest drive that leaves out the answer counter is stopped as "silent" although it answers. The interface makes that field optional.

Second reading, 2026-12-23. Nothing was run. Every project number is **our simulation** or a hand sum. File names are under `independent/commercial/joint/` unless a longer path is given. Results are from `cases/results/level1-confirmation.json`.

Words: the **trace** is the simulator's true record, one row each 0.25 ms. The **recorder** is the stop board's memory, one row each 1 ms. The **health wire** is toggled by the drive while its control loop runs. The **counter** is a number in each answer that changes when the drive's control loop has run.

## The nine reported bugs

| # | Claim | Verdict |
|---|---|---|
| 1 | Trace times are late by up to 0.25 ms; the 18.5 ms line is wrong in width | **Upheld** |
| 2 | The recorder can miss the start of a fault | **Upheld, narrower**: 9 runs, not 46 |
| 3 | Old values look fresh | **Upheld**, but the cure is incomplete |
| 4 | The recorder survives its dead board | **Upheld** |
| 5 | `BoardIn` is not everything the board sees | **Upheld** |
| 6 | The answer counter comes from the simulator | **Upheld**, but the harm is a hidden fault, not a longer fall |
| 7 | `supply_cut` is accepted and undone | **Upheld** at level 1, latent |
| 8 | The resistance from `felt()` is unused | **Upheld**, latent |
| 9 | Motor-side and joint-side columns are not labelled | **Upheld**, minor |

### 1. Upheld

I tried to break it with the stored random strikes. They fit the first reader's sum.

- Rule: last order sent + 0.3 ms on the bus + 20 ms permission, then the next trace row.
- Machine 0: silent at 0.6206 s. Last order 0.6200, end 0.6403, next row 0.6405. Expected about 19.9 ms, stored 19.902.
- Machine 1: silent at 0.6855 s. Last order 0.6840, end 0.7043, next row 0.7045. Expected 19.0 ms, stored 19.017.
- Machine 5: silent at 0.9775 s. Last order 0.9760, end 0.9963, next row 0.9965. Expected 19.0 ms, stored 19.024.
- All 40 rows of the locked file hold the same 18.50.

**The doubt about the counting is now small.** The patch takes one control period off the permission in each control step (`image/combined/joint.patch`, `ISR_Update`). 20 ms / 0.05 ms = 400 steps. Rounding of the running sum may add one step, 0.05 ms. So the true time is 18.3 to 18.35 ms at the fixed moment, and 18.3 to 20.35 ms at any moment.

**A better thing to predict:** measure from the last order *sent*, not from the silence. Then it is one number, 20.3 ms, and the moment no longer matters. The 0.3 ms on the bus is our own choice, so measure it too.

The extra hand travel is 4.7 rad/s x 0.4 m = 1.88 mm for each ms. That is about 2 mm in the middle and 4 mm at most, against a published range of 115 to 148 mm. Estimate, speed alone.

### 2. Upheld, but "46" and "9" are different things

- The nine negative values are there, -91 to -188 ms. All are "brake never opened". In those nine the start is lost.
- That fault begins at power-up (`cases/faults.py:93`, `at=0.`). "Noticed after 622 ms" therefore means 622 ms after power-up.
- The other 37 of the 46 still hold the start of the fault. They only have less than 0.4 s of history before it (`cases/report.py:82`). They are short, not blind.
- No table prints the count: the word is only in that one line, and in none of the result pages.
- The 262 rows without a value are runs in which the board never acted. The ring still holds their last 0.5 s. A real board would need an outside "save now" order to keep it.

### 3. Upheld, cure incomplete

`recorder.py:22-25` keeps the last message and drops its time. Lines 19-20 write it into every later row.

The proposed cure is the age of the last answer. It works for a mute drive. It fails for "drive repeats its last answer":

- The answers keep arriving every 2 ms, so an age counted from arrival stays under about 2 ms.
- The log says "drive silent on the bus" while the record shows a drive that talks. The reader of the file cannot tell why.
- **Store the counter as well**, or the age of the last answer *with a new counter*.

### 4. Upheld

`core.py:70` calls both recorder functions whatever the board's state. With `power_lost` the board notes "no power" at once (`outside/boards.py:81`), which starts the 0.25 s tail: 250 rows after death. New finding C below belongs here too.

### 5. Upheld

`outside/__init__.py` passes `brakes=` and `branch=` past `BoardIn`. The sum is right: 24 V / 9.55 ohm = 2.5 A, 8 V / 9.55 ohm = 0.84 A. The model reads 0 A with a broken coil wire (`outside/brake.py:26` and `:43`) and still 0.84 A with a brake stuck shut. So the missing column would separate the two.

### 6. Upheld, with a smaller effect than it sounds

- Level 1 makes the counter from the clock (`drives.py:62`). Level 0 counts decoded answers (`image/chip.py:84`). Neither comes from the drive's program.
- The board program uses the counter only if register 0x1e0 is in the answer (`studies/boardfirmware/fw/stopboard.c:90`). The question sent at level 0 does not ask for it (`image/chip.py:17`).
- **What is lost without it:** the drive goes on obeying orders in this fault. Only its answers are stuck. In the 16 stored rows the hand ends 0 to 6.6 mm beyond a healthy stop. Without the counter the fault would mostly be *hidden* until a second fault comes.
- **The simulation also helps the board less than reality in one way.** The planted fault repeats the old time stamp too (`cases/play.py:42`). The board would then compare the old angle with its own old angle. They agree until its 16 stored angles, one a millisecond, run out. A real board stamps the arrival (`stopboard.c:91`).
- By hand, at 4.7 rad/s and a limit of 0.065 rad: a real board sees the gap after 0.065 / 4.7 = 13.8 ms, plus a second answer, so about 16 ms. At rest it never does.
- **So correct the first reader's test:** a rising counter alone is not enough. The time stamp must be the arrival as well.

### 7. Upheld

`supply_cut` sets `P.bus.open` (`openstack/twin/twin.cpp:32`). `core.cpp:25` overwrites it from `lead` at the start of every advance. No case in `cases/faults.py` uses it. Level 0 refuses it correctly: `chip.py:101` ends in `KeyError`. Other readers of this folder found the same bug, so count it once.

### 8. Upheld

`outside/supply.py` reads items 0 and 2 of each entry and never item 1. The sum holds: 50 us / (1.2 mF x (1 - e^-4.17)) = 0.0423 ohm. All drives today take the same 1.2 mF and 0.01 ohm (`outside/data.py`), so nothing moves.

### 9. Upheld

17.28 / 15 = 1.15 N.m, and 0.30 x 15 + 4 x 6.283 = 29.6 rad. Both sums are right. A label is enough.

## What the first reader missed

### A. A second prediction line has the same fault: 0.15 / 0.20 / 0.25 ms

- **Where:** `predict.py:21`, the frozen program at exactly 0.750 s. Published in VIRTUALJOINT.md as "Program frozen: brake coil off after, ms".
- **What happens:** 0.750 s is always the same phase of the health wire. The last pulse is then a full 0.05 ms old, the oldest it can be. The board's timer is also looked at only every 0.05 ms. So only three values can come out. The file holds 6 times 0.15, 20 times 0.20 and 14 times 0.25.
- **By hand:** the timer lapses after 0.17 to 0.29 ms (`outside/data.py`). The last pulse is 0 to 0.05 ms old. So the delay is 0.12 to 0.29 ms.
- **The middle 90 %**, both spreads taken as even: the corner of the sum is 0.0245 ms wide, from the square root of 2 x 0.05 x 0.12 x 0.05. That gives 0.14 to 0.27 ms.
- **Our own runs disagree with the line:** 5 of the 16 random strikes lie below 0.15 ms, the lowest at 0.118 ms.
- **What moves:** that line only. The hand moves 0.2 mm in 0.04 ms.
- **Credit:** `predict.md` in this folder has a similar range, 0.13 to 0.28 ms, in a table. `parts.md` does not list it.
- **Confidence:** high.

### B. The answer counter looks optional and is not

- **Where:** `parts.py:33`, `count: int = 0`. SPEC.md, "Another controller", does not mention it.
- **What happens:** the watcher starts with a stored count of 0 and takes an answer only if the count differs (`studies/watcher/watcher.c:45`). A guest drive that leaves the default never has an answer accepted.
- **By hand:** the watcher arms at 0.15 s. Questions come every 2 ms and four silent ones are allowed. So every healthy run stops at about 0.16 s with "drive silent on the bus".
- **It also blinds two rules:** a reported fault and the comparison of motor and joint angle sit inside the same `if`.
- **What moves:** nothing published. The other drive class we found, `studies/reveinjoint/drive.py`, does fill the counter.
- **What it should do:** have no default, so that leaving it out is an error. Or do as the board program does: without a counter, take every answer as new.
- **Confidence:** high by reading.

### C. The recorder knows about broken wires that the board cannot see

- **Where:** `outside/boards.py:88`. The faults `reset_open` and `stop_wire_grounded` change `Lines` itself, and the recorder stores `Lines`.
- **What happens:** the board orders "stop wire open", the fault forces it closed, and the record shows "closed". The file calls its content "what it ordered". A real board would log its order.
- **It is also uneven:** the same break planted at the drive (`stop_stuck`, `reset_broken` in `cases/play.py`) leaves the order in the record.
- **What moves:** nothing published. The case list uses the drive-side versions. `reset_open` is used in a test (`tests/test_joint_outside.py`).
- **What it should do:** keep two things apart: the order, and the wire after the fault. For the reset lead also record the voltage the board reads back.
- **Confidence:** high.

### D. The recorder stores exact volts and amps

- **Where:** `recorder.py:16` stores `x.branch_v` and `x.branch_a`. The board decides on those values times its own error (`outside/boards.py:109`).
- **By hand:** 1 % of 77 A is 0.8 A, and 0.3 % of 37.8 V is 0.11 V. These are one standard deviation of the errors in `outside/data.py`.
- **What moves:** nothing. But a stop near a limit can look unjustified in the record.
- **Confidence:** high. Low importance.

### E. The recorder needs fields that the interface does not name

`recorder.py:20` and `:24` read `joint`, `joint_rad` and `joint_rad_s` from each order. `parts.py:40` lists the fields of a command without them. The board falls back to a default; the recorder raises `KeyError`. Our robot computer always sends them. A guest one, or a plain "stop" order, would crash the run. Loud, so minor. Confidence: high.

## Claims I tried to break and could not

- **Ring and tail:** 500 rows before, 0.25 s after, trigger row in the tail. No row is lost or doubled.
- **Size:** (4 + 12) x 751 x 4 bytes = 48 kB for one joint, (4 + 48) x 751 x 4 = 156 kB for four. The linker file gives 80 kB. Whether the chip has more memory that it could use was not checked here.
- **Short gaps:** a pause of 0.30 ms shows in a 1 ms row only if the row falls in its last 0.25 ms, so 1 in 4.
- **Energy at the hand-over:** 17.3 x 0.5 x (50 us)^2 x 333 rad/s2 = 7e-6 J. Harmless.

## Final ranking: what is worth fixing

| Rank | Bug | Why here | Work |
|---|---|---|---|
| 1 | 1 and A: two prediction lines at one fixed moment | Published. A good joint would fail them | New prediction under a new name, random moments, exact times |
| 2 | 6: the counter must really be asked for | Decides whether a claimed protection exists in hardware | Ask for 0x1e0 in the order; until then add the condition to VIRTUALJOINT.md |
| 3 | B: counter with a silent default | The next guest drive falls into it | One line and one test |
| 4 | 3: no ages and no counter in the record | The record misleads whoever reads it after a stop | A few columns |
| 5 | 4, C and D: the recorder is not fed by the board | Record too good for a dead board or a broken wire | Let the board own the recorder |
| 6 | 5: coil current not recorded | It separates two brake faults | One column a joint |
| 7 | 2: late faults leave the memory | 9 runs, one kind of fault | Print the count; a slow second ring |
| 8 | 7: `supply_cut` | Not used, but breaks a promise of SPEC.md | Raise `KeyError` |
| 9 | 8, 9 and E | Latent or cosmetic | Labels, one check |

## Experiment cards

**1. Random moments for both prediction lines**
- Question: how wide are the two lines when the moment is not fixed?
- Why it matters: they are the first numbers a bench will test.
- Method: the same 40 machines, each struck at a random moment within 2 ms after 0.75 s. Read the times from the drive and the board, not from the trace.
- By hand: silence to off 18.3 to 20.35 ms. Coil off 0.14 to 0.27 ms for the middle 90 %.
- Would change our minds: a spread of the first line under 1 ms.
- Load: heavy (40 machines). Priority: high.

**2. Repeated answers without a counter**
- Question: who notices a drive that repeats its last answer?
- Why it matters: "16 of 16 stopped" rests on the counter.
- Method: repeat the angle and torque, let the counter rise, and stamp the arrival time. Once at 4.7 rad/s, once at rest.
- By hand: in motion about 16 ms by the angle comparison. At rest never.
- Would change our minds: a stop at rest.
- Load: light. Priority: high.

**3. A guest drive without a counter**
- Question: does a healthy drive with `count` left at 0 get stopped?
- Why it matters: it would make a fair comparison of drives impossible.
- Method: wrap today's drive, set the count to 0, play one healthy job.
- By hand: stopped at about 0.16 s, "drive silent on the bus".
- Would change our minds: a run that ends normally.
- Load: light. Priority: medium.
