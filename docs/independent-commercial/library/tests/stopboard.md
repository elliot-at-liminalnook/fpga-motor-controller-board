# Would the stop board's tests fail if its claims were false?

**Verdict: the decision rules are guarded very well. What feeds them is not.** A solver, 508 planted mistakes and old bugs kept as switches protect the two functions that start, stop and cut. But no test drives the program with a shorted brake coil, a stuck clamp, a bad rail or a stuck branch switch. The limits stored in the program are also not the limits that the simulated joint tests.

**The paper board's break-by-break table is mostly checked against its own output.** Only three of its 128 results have an exact expected answer written down by hand.

Of the eight claims below, two are guarded, five partly, and one hardly at all.

**How this was made.** By reading only, on 2026-12-23. Nothing was run. "Would slip through" is a prediction from the code. It assumes that whoever makes the change then reruns the stored results and page tables, as the project's scripts do.

- Pages: [STOPBOARD](../../topics/STOPBOARD.md), [BOARDFIRMWARE](../../topics/BOARDFIRMWARE.md).
- Tests: `tests/test_stopspec.py` (T1), `tests/test_boardfirmware.py` (T2) and, where it helps, `tests/test_joint_outside.py` (T3). All are in `independent/commercial/`.
- All project numbers here are simulation or estimates.

## Words

- **False world:** a planted bug or changed number that makes a claim untrue.
- **Fact:** a yes/no or small number that the program works out from raw readings, such as "coil current too high". The rules see only facts.
- **Walk:** the logic model that breaks one wire or part at a time (`studies/stopspec/walk.py`).
- **Flash limits:** the numbers in `sb_default` in `fw/stopboard.c`. They are what a real board would use.

## The eight claims

| # | Claim | Guard | Fails if false? | A false world that slips through |
|---|---|---|---|---|
| 1 | Of 128 breaks, 97 keep the stop, 28 weaken it, 3 lose it | T1 `test_no_hole_and_file_is_fresh`, `test_tables_and_numbers` | **Hardly.** They compare model, stored file and page. All three come from the model | In `look()`, forget that a brake minus wire touching ground keeps the coil fed. Two "weaker" results should become "kept" |
| 2 | 26 wrong stored numbers: the checksum finds all, within a second | T1 `test_wrong_limit_in_memory` | **Partly.** It fails without the checksum. That somebody asks and acts is assumed | The robot computer never asks, or ignores the answer. `judge()` simply writes "noticed at 1000 ms" |
| 3 | The brake grips in 24–32 ms, before the drive lets go at 45 ms | T1 `test_brake`, `test_order`, `test_planted_values_are_caught`. T3 repeats the numbers | **Partly.** The sums and the order are guarded. The maker's times are inputs | A real worn or hot brake that needs 36 ms. Only hardware can show it |
| 4 | Stop times: push ends after 4.0, 12.5 or 13.0 ms | T1 `test_drive_that_lets_go` for one row. T3 for parts of others | **Partly.** No test compares the page's table with `nothing_broken` in `walk.json`, or that block with a fresh run | Someone mistypes 13.0 as 3.0 ms on the page |
| 5 | A stop never becomes weaker without a hand on the start button | T2 `test_proof_again`, `test_a_loose_contact_is_not_a_person`, `test_one_wrong_bit_does_not_undo_a_stop` | **Yes.** Old bugs are switched back on and must be found. A real press must still work | Two wire faults at once. The page says so |
| 6 | Each bad reading leads to its stop | T2 `test_proof_and_searches`, `test_proof_again` | **Partly.** From fact to stop: yes. From reading to fact: no, for eight facts | `.hot_a = 14.5` instead of `1.45`. The converter ends at 6.6 A, so the rule can never act |
| 7 | The compiled code decides exactly like the source | T2 `test_machine_code_gives_the_same_answers`, `test_emulator` | **Yes, where the tools exist.** One changed bit in a recorded order must show | Without compiler or emulator the live test is skipped. A changed compiler flag in `build.py` is not in the program's hash |
| 8 | Same stops as the modelled board, and the same misses | T2 `test_both_boards_in_the_joint`, `test_what_both_boards_miss` | **Partly.** Strict on the stored result: 0.5 mm, 0.55 ms. But only the program's hash is checked | Change a rule in `walk.py` or `watcher.c`. The stored comparison is then old, and nothing notices |

## Holes, worst first

### 1. Eight facts are never tested from the reading

The solver treats every fact as a free input. It proves "coil shorted, so brake and cut". It does not prove that 6 A at the converter becomes "coil shorted".

I found no T2 test and no joint fault in `injoint.py` that makes one of these true on purpose:

- brake current missing, too high or shorted
- 24 V or 12 V rail too high
- clamp on without cause
- reset lead voltage wrong
- drive's 3.3 V wrong
- reset lead still high after a reset
- branch voltage lost while running
- current still flowing after the cut

**What limits this finding:** `flips.py` does hold each bit of these readings at 0 and at 1. Its test then asks only that no *other* stop is missed. How many bits stop the joint is stored and printed on the page (368), but no assertion holds that number.

**Harm:** a dead rule for a shorted coil, a stuck clamp or a stuck branch switch looks exactly like a working one. BOARDFIRMWARE says that the motion watcher is not proved. It does not say this about the other readings.

Evidence: code reading of `prove.py` (`FACT`, `BFACT`), `stopboard.c` (`sb_step`), `injoint.py` (`CASES`). Confidence: high.

### 2. The tested limits are not the flash limits

`board.py` replaces `track`, `fast`, `over`, `cross`, `volts` and `amps` with the modelled board's values before every joint run. It also sets `settle` to 0. The emulator writes the test's limits into the machine code too (`emulate.py`, `patched`).

**False world:** `.cross = .65f` instead of `.065f` in `sb_default`. This is the limit for "motor and joint angle disagree". Every joint run would still use 0.065 rad. The real board would allow ten times more.

`track` is the exception. `test_a_drive_that_moves_against_its_closed_brake` uses the flash value and would fail.

The 0.6 s wait before the coil current is judged (`settle`, 1,200 steps) is never run, because every recording uses 0. The 140 ms of full coil voltage (`full`, 280 steps) has no expected value in a test.

**The checksum does not help.** It protects a wrong number as faithfully as a right one.

Evidence: code reading. Confidence: high.

### 3. The break table agrees with itself

I counted the breaks in T1 with an exact expected result: reset resistor open, U9 stuck high and Q5 stuck on. Four more, the angle signal wire, must only be "not lost". Two "lost" ones are checked through the hole test.

**False world:** the one in row 1. If the minus wire touches ground, the current dies slowly through a diode, and the brake needs up to 108 ms instead of 32. Without that line the walk should say "kept".

**Harm:** the table is the reason for the second brake switch. A wrong "kept" could remove a part that is needed.

Two more stored results are never compared with a fresh run: `sweep.json` ("What each safeguard is worth") and the 590 hidden pairs. Neither carries a hash of `walk.py`.

Evidence: code reading. Confidence: high for the missing checks, medium for the exact new result.

### 4. The joint comparison can grow old, and one part already has

`injoint.json` stores hashes of the joint's files. No test reads them. The hashes also leave out `walk.py` and `watcher.c`, which the modelled board runs.

**Today:** the results were made at 20:33 UTC on 2026-12-23 with `joint_final: false`. The marker `build/JOINT_READY` appeared at 21:12 UTC. The README says to run the comparison again then. The page still says "not final", and no test points this out.

By file date, only `cases/report.py` and `run.py` in the joint folder are newer than the results. So I have no sign that the numbers themselves changed.

Evidence: file dates and code reading. Confidence: high.

### 5. The two pages disagree, and no test compares them

| STOPBOARD says | BOARDFIRMWARE or the code says |
|---|---|
| A brake that does not grip is found by the test at the next start | The program has no start test. **So today nothing finds it** |
| "The real program is not written" | It is written |
| Pin numbers are not assigned | `pins.csv` assigns them |
| 68 pins for four joints | The start button adds 2: 68 + 2 = 70. The 100-pin part has 86, so it still fits |

The first row matters most. It concerns the first of the three dangers at the top of STOPBOARD.

Confidence: high.

### 6. The answer to the trick question has no wire

If the processor runs but decides nothing, the robot computer must notice and stop the joint. A stop order on the bus would go to the same confused processor.

Neither the wire table nor `signals.csv` shows another way from the robot computer to the run latch. In `boards.py` and `board.py` the simulation opens the latch by itself (`self.latch = False`).

**Harm:** "for up to one second" may be "until a person presses stop". This is a question for the design first, then for a test.

Confidence: medium. A wire may be described on a page I did not read.

### 7. Four copies of the limits, tied together by eye

`limits.py` says nothing else may hold its own copy of a number. But `decide.h`, `sb_default` and the table `T` in `prove.py` each hold typed copies.

I compared the main ones by hand, and today they agree. For example, 90 steps x 0.5 ms = 45 ms, and 1,200 x 0.5 ms = 600 ms.

**False world:** raise `clamp_time` in `limits.py` from 20 to 40 ms. By hand the resistor then takes 37.8² V² / 1 Ω x 0.040 s = 57 J, against the 50–72 J it is rated for. The margin at the low end would be gone. STOPBOARD would show 40 ms and the program would still use 20 ms. I expect T1 and T2 to pass.

A changed time in `decide.h` alone is caught, because `prove.py` has its own copy.

Confidence: high for the copies, medium for the prediction.

### 8. Output pins are not compared with the pin list

`test_pins` compares only the converter and angle inputs with `pins.csv`. The brake, reset, permit, stop wire, supply and contactor outputs are checked only between our program and our own emulator model.

**False world:** swap "permit" and "stop wire" in `pins.csv`. Both tests pass, and a board drawn from that list would have the two crossed.

I read the three files. Today they agree: PD0–3 second reset, PD4–7 permit, PD8–11 stop wire, PD12–15 brake minus.

Confidence: high.

## Tests to add, in this order

1. **One raw reading at a time** (hole 1). Use the four-joint recording at rest in "run", with the flash limits and `settle` at 1,200. Start more than 0.6 s after the brake opened, or the coil is not judged yet. Change one reading and name the expected stop:

   | Reading, held | Must happen |
   |---|---|
   | brake current 0.84 A | nothing, for 1 s |
   | 0.3 A, or 1.6 A | brake in the same step, with the matching reason |
   | 5.5 A | brake in the same step, supply cut one step later |
   | 24 V rail at 29 V, or 12 V rail at 15 V | brake |
   | branch current 25 A above the drives' reports | reset and cut after 20 ms, not after 19 |
   | reset lead at 0.80 and at 0.97 of 3.3 V | brake. At 0.89, nothing |
   | drive's 3.3 V at 2.8 V | brake |
   | branch at 19 V | brake |
   | after a cut, 1 A out of the battery | contactor order after more than 1 ms. At 0 A and at -5 A, never |

   Plant `.hot_a = 14.5`. The test must fail.

2. **One table of limits** (holes 2 and 7). Read `sb_default` and the times in `decide.h`. Compare each with `limits.json`, and the six motion limits with `boards.LIMITS`. Allow no difference beyond rounding to a step. Plant `.cross = .65`.

3. **One joint run with untouched flash limits** (hole 2). Change only the number of joints, gear ratio and resistance. Use the motor angle jump and expect the stored notice time within 0.55 ms.

4. **Twenty hand-written break results** (hole 3). A person writes them from the circuit, before looking at the walk. Include both brake wires, both brake switches, the reset lead, the stop wire and Q7. Give result, time of notice and one line of reason. Plant the missing "minus to ground".

5. **Freshness** (holes 3 and 4). Store a hash of `walk.py`, `limits.json` and `watcher.c` with `sweep.json`, the hidden pairs and `injoint.json`. Compare them, and the joint hashes already stored. Fail when `JOINT_READY` exists but `joint_final` is false.

6. **Page against page** (hole 5). While the program has no start test, STOPBOARD must say so beside "found at the next start". Also compare the stop time table with `walk.json`.

7. **All pins** (hole 8). For each output in `pins.csv`, switch on only that order in the emulator and check that exactly that port and pin goes high.

8. **Say when a check was skipped** (claim 7). A full check should fail, or print one clear line, if the solver or the emulator is missing. Add `build.py` and the emulator source to the stored hash.

## Experiment card

- **Question:** do the eight facts work from the raw reading?
- **Why it matters:** they guard against a shorted coil, a stuck clamp and a stuck supply switch.
- **Method:** test 1 above, on the program compiled for the computer.
- **Expected by hand:** 1.6 A is above 1.45 A, so brake. 5.5 A is above 5 A, so brake and cut. Clamp: more than 40 steps x 0.5 ms = 20 ms.
- **What would change our minds:** any row without its stop, or any stop at the healthy values.
- **Load:** light. **Priority:** first.

## What this review does not show

- No planted mistake was run. Each prediction needs one short run to confirm it.
- I did not check whether other test files would catch a false world, except T3 where it is named.
- I did not judge whether the rules themselves are the right ones.
- No test on a computer can show that a real brake grips in 32 ms.
