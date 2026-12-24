# Attack on the repair list

**The list names the right bugs in the right order. But seven of its 15 main repairs would go wrong, or prove nothing, if done exactly as written.** Correct those seven lines before anybody edits code.

This page tests [FIXLIST](FIXLIST.md) against the code. Written 2026-12-23. Code reading, stored rows and hand sums only. **Nothing was run.** All project numbers are our simulation or estimates; nothing was measured on hardware. Paths are relative to `independent/commercial/joint/`.

## The seven corrections

**1. F4b brings its own bug back.** (`cases/play.py:206-215`, `host.py:39-42`, `core.py:38`)
- It says: play the healthy comparison from where the arm really stands, with a good sensor.
- But the job stays the same. The robot computer still orders the job's own start angle. So the healthy arm is pulled across the same gap, and the free corridor is back.
- Stored rows show this pull. Machine 0: sensor off by 0.1867 rad = 74.7 mm at the hand, arm moved 66.6 mm. Machine 12: 40.4 mm and 34.8 mm.
- **Change instead:** move the job's start and all its targets by the same offset, for the comparison run only.
- **The proposed test misses it.** It uses made-up traces, so it checks the scorer only. Add: the healthy comparison run moves **less than 10 mm** before the first ordered move. (By hand the sag is about 6 mm.)
- Confidence: high on the code, medium on the 10 mm.

**2. F7's companion would crash the run, and the crash would be hidden.** (`recorder.py:20`, `cases/play.py:217`, `outside/boards.py:114`)
- A plain "stop" order has no joint angle in it. The recorder reads `o['joint_rad']` and raises `KeyError`.
- `play.py:217` books every `KeyError` as "not tested". The rows would silently disappear.
- The board would read the missing angle as "go to 0 rad". `cases/play.py:99-100` also needs `pos_rad`.
- **Change instead:** the stop order carries the joint number, last angle and speed 0. Test: the number of "not tested" rows does not change.
- Second gap: the robot computer learns of a stop only through the board's message. If `boards.py:107` is removed for the relay, **nobody** carries out a planned stop. The robot computer must then order it itself.
- Confidence: high.

**3. F9b cannot be done where the list says.** (`outside/boards.py:138`, `../studies/stopspec/walk.py:114`, `:128`)
- The list says all F9 parts are in `outside/boards.py` and independent of each other.
- `rules()` gets one number, `branch_V`. The clamp rule (line 114) and the contactor rule (line 128) both use it.
- Handing over the true voltage makes the contactor drop after every good cut, because the capacitors hold about 37 V. An existing test guards exactly that (`../tests/test_joint_outside.py:108-114`).
- **Change instead:** a second reading in `walk.py`, used by line 128. Do it **with F10**, which edits line 114. If F10 lands alone, the false 0 V after a cut always counts as "below the clamp voltage".
- Confidence: high.

**4. F5 warns about the wrong function.** (`core.cpp:19`, `drives.py:65-66`, `cases/level1.py:47`, `:54`)
- It says "not inside `stop_gates`", but names `core.cpp:19` as the place. That line is `jc_reset`, and **four** callers share it: reset lead, the older drive's stop wire, crash, and stopped clock.
- So a repair in `jc_reset` also stops the older drive's program when only its stop wire opened.
- **Change instead:** a new door for "in reset", called only at `drives.py:65` and `cases/level1.py:47`. It must act at the ordered time (11 us later for the lead), not at the call.
- The conflict table says the older drive "must keep answering code 66". Today it answers **nothing** after its stop wire opens (`core.cpp:27`, `drives.py:61`). There is nothing to keep.
- The test is right: it fails today and passes after.
- Confidence: high.

**5. F4a's hand answer of 46 mm breaks its own rule.** (stored top-speed rows)
- 87.7 mm is the healthy stop from the **strike**, not from the first reaction. The board reacted 3.0 ms later.
- In 3.0 ms the plan moves 6.27 rad/s x 0.4 m x 3.0 ms = 7.5 mm. So the answer is 133.9 - 87.7 - 7.5 = **about 39 mm**.
- The same correction takes machine 15 from 34.0 to 26.5 mm, 1.5 mm above the 25 mm line. "48 becomes 32 of 64" still holds, but only just.
- F3 lands first and shortens the healthy stop. So use a made-up trace for this test, not a replay.
- Confidence: high on the 3.0 ms, medium on the result (it assumes that the healthy stop is equally long 3 ms later).

**6. F6's "refuse value 0" breaks a good test.** (`../tests/test_wholeleg.py:176-182`)
- That test plants a deaf stage with value 0 **on purpose**, to show that 0 means "healthy".
- **Change instead:** refuse 0 in the fault list and in `play.aim()`, or rewrite that test in the same change. `../tests/test_joint_cases.py:73` also needs value 1, because its default is 0.
- The leg study already found this bug and plants 1 (`../studies/wholeleg/study.py:23`). The list does not say so.
- Everything else in F6 is right: line, cause, and a test that fails today.
- Confidence: high.

**7. F1's new numbers belong to another repair.** (`cases/report.py:166`)
- The change says: average only pairs in which both runs have a wrong motion.
- But +3.2 mm (permission) and +1.9 mm (relay) are sums divided by all 154 pairs, with the old fallback kept where a value is missing.
- By the code, a missing value means that nobody acted. The moving layer file holds 102 such rows. Leaving them out drops the unnoticed faults, so a layer that hides faults would look **better**.
- **Change instead:** print two numbers: the mean over real pairs, and the count of pairs lost because nobody acted. Do not quote +3.2 or +1.9 for the new rule.
- The test (+10, today -290) is right.
- Confidence: high.

## The 15 repairs, one by one

"Test" means: would it fail today and pass afterwards?

| Repair | Line right? | Change right? | Test | Hand answer |
|---|---|---|---|---|
| F1 mean | yes | needs a second number (7) | yes | right for the test, wrong label on the effects |
| F2 healthy stops shown | yes | yes | yes | right |
| F3 slow-down torque | yes | yes | yes | 30.8 and 2.05 N m right. **Range too narrow, see below** |
| F4a first reaction | yes | yes | yes, with a made-up trace | **39, not 46 mm** (5) |
| F4b true place | yes | **no** (1) | passes without curing the bug | "8 to 0 of 16" fits the stored movements |
| F4c no jump | incomplete | yes | yes | 302.9 - 162 - 95 = 46 mm, right |
| F5 reset | **shared function** (4) | yes, elsewhere | yes | right |
| F6 deaf stage | yes | yes, but see (6) | yes | right |
| F7 motor let go | yes | scorer yes, companion **no** (2) | yes | 8, 29 and 127 add up |
| F8 supply cut | yes, one user missing | yes | yes | 12.5 + 1 + 12 + 17 = 42.5 ms; 77 A right |
| F9a reset lead | yes | yes | **half: "lead open" passes today** | 4 to 4.5 ms, because the rules run each 0.5 ms |
| F9b voltage after a cut | **no** (3) | not possible there | yes | right |
| F9d dead processor speaks | yes | yes | yes | **37 mm is the plan, not the arm** |
| F10 clamp rule | yes | yes, with F9b | yes | 806 W right |
| F11 lost orders | yes | yes | yes | right |

Notes to the table:

- **F3.** The top of the list says "8 to 15 mm too long". Its own third source says a stop of 40 to 48 mm, against 63 today: **15 to 23 mm** shorter. The honest range is 8 to 23 mm. With "8 to 15" as the expected answer, a correct 18 mm would look like a mistake.
- **F4c.** A second jump sits one line higher: `play.py:226` changes the method when the first reaction comes after **5 ms**. At 6.3 rad/s that is up to 12.6 mm. Remove it too. Test: reactions at 4.9 and 5.1 ms, scores less than 1 mm apart.
- **F8.** The same switch is used in `leg.py:15`, "corrected, branch never cut". Its stored log says "branch switch did not open" 13.5 to 14.0 ms after the fault, at all three moments. After F8 the contactor would really drop about 12 ms later, and that row changes meaning. The list does not mention it.
- **F9a.** "Lead open" already exists as the board fault `reset_open`, and a test covers it (`../tests/test_joint_outside.py:126`). Only the fault **list** lacks it. The new model work is "resistor open".
- **F9c.** 16 even phases, 62.5 ms apart, in a window of 450 ms give 7 **or** 8. A test for exactly 7 can fail by chance.
- **F9d.** The brake starts to grip about 30 ms after the freeze, so the arm moves less than 37 mm further. [boards-REVIEW](boards-REVIEW.md) says so; the list dropped it.
- **F13.** The same late start is in the older routine, `cases/level1.py:14-17`. The list names only `doors.h`.

## Upheld bugs that the list leaves out

None changes the count of 771 stopped runs. The first two are holes in the **design**, not only in the model.

| Missing | Where | Why it matters | Found in |
|---|---|---|---|
| The board's checksum does not cover the motion limits | `../studies/stopspec/walk.py:23` holds 13 numbers; track, fast, over, cross, volts and amps are not among them | A spoiled motion limit goes unseen | [boards-REVIEW](boards-REVIEW.md) E |
| The fast clamp rule has 0.1 V of room | `walk.py:114`: fires under 39.3 V. The lowest healthy clamp switches off at 39.4 V. One standard deviation of the reading is 0.12 V | False stop while braking. Same line as F10, so do both at once | [supply-REVIEW](supply-REVIEW.md) B |
| The board is not told that the brake opens slowly | `outside/__init__.py`, `build()` | False stop about 64 ms after release in any honest start-up run | [brake-REVIEW](brake-REVIEW.md) A |
| The answer counter has a silent default of 0 | `parts.py:33` | A guest drive without it is stopped as "silent", by hand at about 0.16 s. Matters for comparing drives | [parts-REVIEW](parts-REVIEW.md) B |
| Repeated answers are caught only through that counter, and our question does not ask for it | `image/chip.py:17` | A claimed protection may not exist in hardware | [parts-REVIEW](parts-REVIEW.md) 6 |
| The watcher ignores later findings once the brake is closed | `outside/boards.py:120` | Hides strong evidence for up to 45 ms | [boards-REVIEW](boards-REVIEW.md) 8 |
| The motor burns braking energy above 44.8 V | maker's flux braking, `bldc_servo_structs.h:658` | F17 and the "48 V" row name only the diode | [load-REVIEW](load-REVIEW.md) A |
| `run all NAME` ignores the name and opens the reserved confirmation machines | `run.py:38`, `:55` | Someone may open them by mistake during these reruns | [predict-REVIEW](predict-REVIEW.md) 9 |
| The bench-day page does not state the brake's coil circuit | BENCHDAY | A good brake on a plain relay would fail the first real test | [brake-REVIEW](brake-REVIEW.md) 8 |
| The recorder keeps old values without their age, and records after its board has died | `recorder.py` | The record misleads whoever reads it after a stop | [parts-REVIEW](parts-REVIEW.md) 3, 4 |

## Suggested changes to the order

1. Write the seven corrections into the list first. No code is needed for that.
2. Move the 0.1 V clamp margin into F10, and F9b with it. All three touch the same rules, and a changed rule needs fresh machines.
3. Repair `run all NAME` before step C of the reruns.
4. Keep the rest. F3 before everything else that measures distance is right.

### Experiment card: does the repaired comparison stand still?

- **Question:** does the healthy comparison for "slipped while off" stay where it starts?
- **Why it matters:** if not, F4b changes the code and leaves the bug.
- **Method:** machine 0, start 0.1867 rad off, good sensor, no fault. Once with the job unchanged, once with the job moved by the same offset.
- **Expected by hand:** job unchanged: the arm is pulled up to 75 mm, or the board stops it as "off its path" (0.187 rad against a limit of 0.10). Job moved: under 10 mm.
- **Would change our minds:** under 10 mm with the job unchanged.
- **Load:** light, two short runs. **Priority:** high, before F4 is coded.

## Limits

- F12, F14 to F21 were read, not worked through. In F14 the needed fault (`masked`) already exists in `image/chip.py:96`, so that repair is small.
- Not redone: the maker's control code, the emulator timing and the binary rounding in F3.
- Most line numbers above were opened today. Other sessions edit this code, so check them again before use.
