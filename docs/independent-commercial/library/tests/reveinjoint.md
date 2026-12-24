# Would the tests catch a wrong claim? `REVEINJOINT.md` against `test_reveinjoint.py`

Desk review, 2026-12-23. **Nothing was run.** I read the page, the test file, the study's own files (`run.py`, `table.py`, `drive.py`, `why.py`, `monitor.hpp`, `native.py`) and stored rows, using text search. All numbers are **our simulation**; nothing was measured. "Would fail" and "would pass" are my reading of the code, not a test result.

## Verdict

**The mechanics are well guarded. The conclusions are not.** Of the 8 main claims, no test fully guards any; 6 are partly guarded and 2 are not guarded at all.

1. **One headline is contradicted by the study's own stored rows.** The page says that second sensors bring most of the gain. A dead, stuck or drifting current sensor was caught in every stored run by a rule that uses **no second sensor**: the drive's own three currents must add up to zero. moteus also reads three phase currents.
2. **The scoring that makes "better" and "worse" has no test.** The page test compares the page with the same functions that wrote the page.
3. **No test reads the sentences.** Only the tables are compared. The second scoring is coming in now, so this matters today.

**State of the files at 17:15 local time.** The page still shows the first scoring (joint `0c5d0fc3bc20`). The result folder holds only part of the second one (joint `eac6b63c191c`), and `faults-confirmation.json` is not there yet. By reading, every test that loads the fault table must stop with a missing file, and `test_all_results_belong_to_the_finished_joint` must fail. That is right: an unfinished update should be red.

Words: **monitor** = Revision E's checking program. **Phase sum** = the three phase currents added together, zero in a healthy motor; the monitor's rule for it is called `RETURN`. **False world** = an invented mistake that makes a claim untrue. **Circular test** = one that checks a result with the code that made it.

## The 8 claims

Page numbers are those of the first scoring. Test names are shortened.

| # | Claim on the page | Tests that touch it | Would they fail if it were false? | A false world that slips through |
|---|---|---|---|---|
| 1 | Same help: Revision E's loop is not better (16 better, 34 worse, 590 ties) | `same_plant`, `same_noise`, `conditions`, `each_drive_got_everything`, `page` | **Partly.** An unequal gear, noise, moment or fault size is caught. A scoring mistake is not | The sign in `verdict()` is turned round. Better and worse swap, `table fill` rewrites the page, all tests pass |
| 2 | Best designs: Revision E caught more (52 against 25; bad runs 66 to 20) | `distances_are_counted_from...`, `planted_fault_of_no_size`, `page` | **Partly** | On warm machines the monitor speaks without cause, and that is booked as "fault noticed". The no-size test uses one default machine, one short job |
| 3 | Most of the gain comes from **second sensors**, which moteus lacks | None. `judges_nothing_but_its_packets` even expects `RETURN` for a dead sensor | **No** | The present one: see hole 1 |
| 4 | The monitor stopped 7 of 14 healthy machines | `what_noise_does`, `silent_monitor`, `page` | **Partly.** Only a held arm is tested, never a warm one in a fast move | The angle rule's limit becomes twice as wide in the packets' scale. Warm machines go quiet, and no test expects them to be loud |
| 5 | The cause is a wrongly believed winding resistance | `page` compares a stored table | **No** | `why.py` changes the wrong field, or runs with other files. Its table is stored and printed, and passes |
| 6 | The unbuilt cutoff helps about as often as it hurts (15 against 13) | `cutoff_is_what_stops_a_deaf_stage`, `frozen_program_does_not_read_its_stop_wire` | **Partly.** That a cutoff acts is well tested. The balance is not | In "without a cutoff" the alarm also reaches the stop board by another way. The cutoff then looks less useful than it is |
| 7 | The monitor needs very quiet readings | `what_noise_does`, `same_noise_in_amperes`, `current_rule_by_hand` | **Mostly.** Best guarded claim: hand formula and run agree | Neighbouring readings share their noise. The formula divides by the square root of 12, and so does the model, so both are wrong together |
| 8 | Without stop boards the drives tie (67 or 68 bad of 88) | `page` | **Partly**, only that the table matches the store | `off='both boards'` also disables the brake in an ordered stop. All drives get worse alike and still "tie" |

## Holes, worst first

### 1. The page credits second sensors for what a sum of three currents did

**Why it is worst: it is a buying decision.** "What it means" tells the reader to add a second pair of current sensors to a bought drive.

- **The rule.** In Revision E's `inspect.h` (commit `00001f2e`), alarm bit 2 is set when `u + v + w` leaves -72 to 72. All three values come from record `a`, the drive's own. Record `b`, the second sensors, is not used. *Code reading, high confidence.*
- **The stored alarms,** drive "own best design", `results/earlier-joint/faults-confirmation.json`. *Our simulation, counted by hand, high confidence:*

| Fault | Runs with `RETURN` in the alarm | Wins of Revision E on the page |
|---|---:|---:|
| one current sensor dead | 8 of 8 | 8 |
| one current sensor drifts | 8 of 8 | 7 |
| one current sensor stuck | 8 of 8 | 4 |
| one current sensor stuck near its end | 8 of 8 | not listed |
| motor angle frozen, one current sensor dead | 8 of 8 | 5 |
| current sensors read too little | 0 of 8, only `CURRENT` | 8 |

- **By hand.** 8 + 7 + 4 + 5 = **24 of the 52 wins** were in faults where the phase sum spoke. Another 7, "current limit lost", came with no monitor alarm at all. Faults that compare against a second sensor: 8 (read too little) + 4 + 4 + 2 (angle slipped, angle frozen, slipped with a frozen joint sensor) = 18. So second sensors can explain **at most about 18 of 52**, not "most". The other 3 wins I did not trace.
- **moteus has the readings.** `vendor/moteus/fw/bldc_servo.cc:1019-1021` computes three phase currents. Our own firmware patch already adds them (`firmware/patches/0001-hooks.patch:360`), with a limit that is off unless set (`ext_supervisor.patch:49`). I found no such limit in the joint's Python files. [WATCHMORE](../../topics/WATCHMORE.md) estimates that a 6 A limit finds a dead sensor in 8 of 8.
- **What this does not show.** Revision E's limit is 0.293 A, about 20 times finer than 6 A. A moteus check would be slower and would miss small errors: the same page estimates 5 of 8 for a stuck sensor. That patch also needs repair before use. Only a run can say how many of the 24 wins it would take back.

### 2. The scoring has no known answer to meet

`verdict`, `compare`, `pairs` and `sign_test` in `table.py` turn rows into every comparison. No test calls them with rows whose answer is known. `test_page` is circular: it calls them again.

False worlds that pass after `table fill`: the sign turned round; the tie width 0 instead of 5 mm; a one-sided sign test, which would print 0.035 instead of 0.07 and turn "could be luck" into "proven".

The present values are right by hand. 1 against 7: 2 x (1 + 8) / 256 = 0.070. 1 against 6: 2 x (1 + 7) / 128 = 0.125. 0 against 8: 2 / 256 = 0.008.

### 3. The sentences can go stale while all tests pass

`test_page` looks for table text only. Numbers in prose are free: "16 of 640", "66 to 20", "7 of 14", "18 to 26 %", "All 56".

This is about to happen. The stored second healthy list has 6 stopped runs with a monitor alarm, on 5 machines. The new `why.json` holds believed resistances from 31 % too low to 20 % too **high**, the latter on a machine at -10 C. "Too low, because copper resists more when warm" would then be wrong, and nothing would fail.

One sentence is already wrong: "A test checks that no other distance changed" (section "One mistake of ours"). The present test file has no such test.

### 4. A false alarm can count as a catch

The score asks whether somebody acted after the fault, not whether for the right reason. In the first scoring:

- "Winding hot" is harmless here. The monitor still spoke on 3 of 8 machines, 170 to 282 ms after the fault. Counted as "worse", correctly.
- "Health wire broken" has nothing to do with the shaft angle. An angle rule spoke on 4 of 8, 24 to 83 ms after it. The stop board had acted first, so no harm was done to the score.

For the current sensor faults this is no problem: the alarm came within 2 ms, or 3 to 11 ms for a drift. For slow or unnoticed faults nobody has counted. **Confidence: high** for these rows, **low** for the effect on the total.

### 5. A machine can vanish from the total

If the monitor stops a machine's undisturbed run, all its faults become "spoiled", and `usable()` drops them. A nervous monitor would then lose its worst machines. `test_every_fault_can_be_done` checks only "not tested". The first scoring had no spoiled row (text count: 0), and each drive shows 640 runs. The second scoring is on new machines.

### 6. The explanation is not tied to its cause

- `why.json` carries files hash `5ae8e4c53513`, the healthy list `e617a1da732e`. The test skips this file, because it searches `*-confirmation.json`.
- Removing all noise can wake another rule: `CONDITIONS.md` says that a reading that never flickers counts as a dead sensor. `why_table` counts any alarm as "still stopped". In the first `why.json` the rule stayed the same, so no harm was done.
- With the right torque constant 5 of 8 stops also went away. The page's table shows this; its conclusion names resistance only.

### 7. Two stored rows stand for thousands

`test_two_stored_rows_again` repeats one moteus row and one "best" row, both on the second machine. No row of "loop only", "without a cutoff", healthy work or "without boards" is ever repeated. If the frozen copy is missing and the joint has changed, the test skips itself, and a skipped test looks green.

### 8. The windings are not compared

`same_plant` lets both arms fall without a program. Its own note says it does not cover resistance, inductance or torque per ampere. The holding test accepts 12.2 to 15.5 A, that is 12 % either way around the middle. A torque constant 8 % too kind to one drive could pass.

## Tests to add, in words

All are light unless marked. Order = priority.

1. **Which rule spoke** (hole 1). From stored rows, for each fault: count runs where the first alarm contains only rules that need a second sensor (`CURRENT`, `BACKUP`, `ANG12`, `ANG48`, `ABS`), only rules that do not, or both. Put the table on the page. Fail if the page says "second sensors" for a fault where a rule without them spoke in the same packet.
2. **Scoring with known answers** (hole 2). Six hand-made pairs: bad against good is +1; good against bad is -1; both bad is 0; 10 against 14.9 mm is 0; 10 against 15.1 mm is -1; the reverse is +1. Then 8 made-up machines, 1 up and 7 down: expect 1 / 7 and 0.0703. Expect 0.125 for 6 / 1 and 1.00 for 3 / 3.
3. **Sentences from the store** (hole 3). Wrap each number in prose in a named marker, filled by the same program as the tables. Fail on any number with a unit or "of" in the opening list that has no marker. Until then, one test that reads the five opening bullets and compares their numbers with the tables.
4. **No machine lost** (hole 5). Each drive must have exactly (faults - 1) x machines usable rows. If one is spoiled, the test fails and names the machine, and the page must show it.
5. **A fault that is none** (hole 4). On every scoring machine at its own moment, plant "readings times 1". Print how often each drive "notices" it. Fail if the page lacks that row. Rule for the total: a catch counts only if it comes before this machine's false alarm would have come. *Heavy: 8 runs for each of 2 drives, plus their reference runs.*
6. **Warm motor, both ways** (claims 4 and 5). One development machine in a fast move. Believed resistance 24 % too low: an angle rule must speak. The right value: silence. 20 % too high: write down what the first run gives, then hold it. Work out the expected angle error by hand first. This also catches a widened angle limit.
7. **Explanation from the same files** (hole 6). Include `why.json` in the test of file hashes. Count "still stopped" only for the same rule, and list new rules apart.
8. **Repeat a random sample** (hole 7). Draw one row for each drive and each list from the hash of the results file, so nobody chooses. Fail, not skip, when the frozen copy is missing.
9. **Same winding** (hole 8). Hold both shafts still, apply the same small voltage, and compare current and torque. By hand: current = voltage / (winding + path resistance). Limit 1 %.
10. **Boards really gone** (claim 8). With both boards off, a frozen program must leave the brake open for the whole run, and an ordered stop must still close it.

## Experiment card: moteus with a sum check

- **Question:** how many of the 24 wins remain when the repaired moteus also watches its phase sum?
- **Why it matters:** it decides between a firmware change and extra hardware.
- **Method:** the same 8 machines and moments as an explanation, then fresh ones as a score. Limits 6 A and 8 A. The five faults of the table in hole 1, all healthy jobs, and "read too little" as the control.
- **Expected by hand:** a dead sensor hides its own phase current. Near 15 A that is up to about 15 A of false sum, 2.5 times the 6 A limit, so it should be found within one electrical turn while moving. A still arm can hide it, if that phase happens to carry less than 6 A. "Read too little" keeps the sum at zero and must stay unnoticed.
- **Would change our minds:** fewer than half of the dead sensors found, or any healthy machine stopped.
- **Load:** heavy. **Priority:** high.

## What is well tested

These would fail in a false world, by my reading:

- Revision E's code is the committed code, byte for byte.
- The monitor judges only its packets: they are judged a second time by the rules alone.
- The drop until the brake grips agrees with a hand calculation within 10 %, for both drives.
- The frozen program and the expiring permission have times worked out by hand.
- Fault sizes, moments and machines are the same for all drives.
- Results of two different joints cannot be mixed in one table.

## Not checked

I did not check the joint's own tests beyond their names and a few bodies, the second scoring's fault rows (not stored yet), or the page's numbers row by row. The alarm counts are text counts over stored rows. A related code review is in [code-studies/reveinjoint](../code-studies/reveinjoint.md). It found the other way in claim 6 (the drive's bus answer) and also the hash mismatch of hole 6 and the dropped machines of hole 5.
