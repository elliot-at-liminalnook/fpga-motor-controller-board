# Second reading: are the holes in the `REVEINJOINT` tests real?

Desk review, 2026-12-23. **Nothing was run.** I followed the code of `test_reveinjoint.py`, `table.py`, `run.py`, `why.py`, `drive.py`, `monitor.hpp`, the joint's `scoring.py` and `play.py`, and Revision E's `inspect.h` (commit `00001f2e`). I counted stored rows with text search. All numbers are **our simulation**. First reading: [reveinjoint.md](reveinjoint.md).

## Verdict

**All 8 holes are real. None is refuted. Holes 1 and 2 needed a correction in detail. I found 4 more.**

1. **Hole 1 is stronger than written.** Of the 52 wins of Revision E's best design, 24 came with an alarm that needs no second sensor. In 13 of those 24, the second current sensors had not spoken yet when the monitor stopped the drive.
2. **The second shaft sensor caused all 14 false alarms in healthy work at quiet noise.** Two of 6 more in planned stops came from another rule. So the page's advice, "borrow the second sensors", points at the part that stops healthy machines.
3. **A table can go stale without any test noticing,** because the test checks only tables whose result file exists. This applies right now.

Words: **phase sum** = the three phase currents added, zero in a healthy motor. `RETURN` is Revision E's rule for it. **Own-reading rule** = a rule that uses only the drive's own sensors. **Block** = a table that `table.py` can write.

## The 8 holes

| # | Hole | Verdict | Confidence |
|---|---|---|---|
| 1 | Page credits second sensors for the phase sum | **Confirmed, numbers refined** | high |
| 2 | Better / worse scoring has no known answer | **Confirmed.** `bad()` does have one | high |
| 3 | Sentences are never checked | **Confirmed** | high |
| 4 | A false alarm can count as a catch | **Confirmed.** No effect on the total shown | high for the code, low for the size |
| 5 | A machine can vanish from the total | **Confirmed.** Has not happened in the first scoring | high |
| 6 | The explanation is not tied to its files | **Confirmed** | high |
| 7 | Two stored rows stand for thousands | **Confirmed** | high |
| 8 | Windings are not compared | **Confirmed for this file** | medium: I did not follow the shared motor model |

### 1. Where the 52 wins come from

I repeated the scoring by hand for the faults in the page's table, machine by machine, from `results/earlier-joint/faults-confirmation.json`.

| What stopped the drive | Faults | Wins |
|---|---|---:|
| `RETURN`, no second sensor needed | sensor dead 8, drifts 7, stuck 4, angle frozen and sensor dead 5 | **24** |
| A rule that needs a second sensor | all currents read too little 8, angle slipped 3, angle frozen 4, slipped with joint sensor frozen 2 | **17** |
| No monitor alarm needed: the bare loop did the same | current limit lost 7, angle slipped on machine 47001 1, supply wire cut 1 | **9** |
| Missing-record rule, which is ours | frozen at full voltage with dead watchdog and reset | **1** |
| Not traced | | 1 |

- **Correction:** the first reading said "at most about 18" for second sensors. It is 17 of the traced wins. On machine 47001 the slipped angle was stopped without a monitor alarm.
- **Stronger evidence:** in all 7 "drifts" wins, all 4 "stuck" wins and 2 of the 8 "dead" wins, the stopping alarm held no second-sensor rule. That makes 13. In the other 11, `CURRENT` (second sensors) spoke in the same packet.
- **Code:** in `inspect.h` the sum uses `u + v + w` from record `a`, the drive's own. moteus computes three phase currents too (`fw/bldc_servo.cc:1019-1021`).
- **Limit of this finding:** these are alarms of Revision E at 0.293 A. moteus would need 6 to 8 A ([WATCHMORE](../../topics/WATCHMORE.md), an estimate). So "moteus could take back all 24" is **not** shown.
- **The claim has spread.** [WHERE-CUSTOM](../../WHERE-CUSTOM.md) line 16 says that a firmware rule cannot see a dead current sensor. WATCHMORE's own estimate says that a sum rule finds it in 8 of 8. One of them must change.

### 2. Scoring

`verdict`, `compare`, `pairs` and `sign_test` of this study are called by no test. `test_page` compares the page with `blocks()`, the function that filled it. **Correction:** `bad()` is guarded: one test compares it with the joint's own `report.far` and with two hand-made rows. The hole is direction, tie width, pairing and the luck test.

### 3. Sentences

Confirmed. "A test checks that no other distance changed" has no matching test in the file.

### 4. False alarm as a catch

The code path is real: `scoring.acts` books whatever acted, right or wrong reason. **A trap for anyone counting old rows:** in the first scoring the list `spoke` also holds alarms from the healthy reference stop, not only from the fault run. Machine 47003 shows an extra `RATES` for that reason. Its `RETURN` alarms are separate entries, so the counts above stand. The present `run.py` takes the reference stop from the bare loop, outside the bookkeeping, and `test_distances_are_counted_from...` guards that.

### 5. Vanishing machine

`play.py:214` returns "spoiled", `usable()` drops it, and `test_each_drive_got_everything` still counts the row as present. So it passes. The totals table would show fewer runs, but nothing fails.

### 6. Explanation

`why.json` holds files hash `5ae8e4c53513`; all four new lists hold `e617a1da732e`. The test searches `*-confirmation.json`, so it never opens `why.json`.

### 7. Repeat test

Both rows are on the second machine. With a changed joint and no frozen copy the test skips itself.

### 8. Windings

`same_plant` lets both arms fall without a program, and its own note excludes the winding. The holding test allows 12.2 to 15.5 A, which is 12 % either side of the middle.

**One smaller correction to claim 8 of the first reading:** a test does exist that the boards are really gone (`test_joint_repairs.py:70`, two faults, one development machine). What it does not check is that an **ordered** stop still closes the brake.

## Holes that were missed

### A. A missing result file makes its table untested

- **Code:** `blocks()` adds a table only if its file exists (`has(k)`). `test_page` checks only what `blocks()` returns.
- **Today:** `alone-confirmation.json` and `believed-confirmation.json` are not in `results/`. The page still prints both tables from the first scoring. Once the fault list arrives, all tests could pass with these two old tables on the page.
- **Also:** the page has a marker `noise` (the 0.09 A table). `table.py` has no block of that name any more. `fill` will not touch it and no test will read it.
- **Confidence: high** (code reading).

### B. Nothing asks which sensors are needed

The drive has a switch for this: `drive.py` accepts `mask`, which turns single rules off. **No run and no test uses it.** The page's main advice rests on a comparison that was one argument away.

### C. The false alarms are never split by rule

I counted the monitor's false alarms in healthy work at 0.04 A:

| List | Runs stopped by the monitor | Rule |
|---|---:|---|
| First scoring | 8 | `ANG48` 7, `ABS` 1 |
| Second scoring | 6 | `ABS` 4, `ANG48` 2 |

- **All 14 come from the second shaft sensor.** None comes from the phase sum or the second current sensors.
- In healthy **planned stops** the second list has 6 more: `ANG48` 3, `RATES` 2, `ABS` 1. `RATES` uses the drive's own angle.
- **The other side:** at 0.36 A noise, the maker's figure for this board, all 98 healthy runs were stopped by `RETURN`. Its limit must grow with the noise.
- The page says "wrong resistance". It does not say that the shaft-angle rules are the ones that react.

### D. "Who acts first" has no test on this drive, and one row is wrong

- Machine 47001, "drive program frozen": loop only and "monitor without a cutoff" have the same times (health timer 0.18 ms, transistors off 0.23 ms). The first is booked as "health timer", the second as "drive error check".
- **Cause:** after an alarm `code()` returns 400 for ever, and the scorer reads any code as the drive's own check.
- The joint's `test_who_was_first` uses made-up traces and never this drive. The [code study](../code-studies/reveinjoint.md) found the slip; the first reading did not list it as a test hole.
- Bad runs, better and worse do not move.

**Small:** `test_silent_monitor_changes_nothing` skips a signal whose name is not in the trace, without saying so. It justifies all copied rows, so it should fail instead.

## The three tests to write first

1. **Which rules are needed** (holes 1, B, C).
   - *Light part, stored rows:* split wins and false alarms by "needs a second sensor", "own readings only", "no alarm". Expect 17 / 24 / 9 on the first scoring, plus 1 missing-record win and 1 to trace. Fail if the page credits second sensors for a win where an own-reading rule spoke in the same packet.
   - *Then the run in the card below.*
2. **Scoring with known answers** (hole 2). Made-up rows:
   - bad against good +1, the reverse -1, both bad 0;
   - 10 against 14.9 mm 0, 10 against 15.1 mm -1, 15.1 against 10 mm +1;
   - 1 machine up and 7 down gives 2 x (1 + 8) / 256 = 0.070; 3 and 3 gives 1.
   - The rows must go through `compare`, with the drives named, so that a swapped order fails too.
3. **Nothing missing, nothing old** (holes 5, 6, A).
   - The marker names on the page equal the block names exactly.
   - Every expected result file exists; a missing one fails and is never skipped.
   - All files, `why.json` included, carry one files hash.
   - Usable + spoiled + not tested = faults x machines for each drive, and spoiled is 0 or printed on the page.

Fourth: the sentences (hole 3), because test 3 already stops the worst case, a page that mixes two scorings.

## Experiment card: the monitor without its second sensors

- **Question:** how much of the gain is left when only own-reading rules may speak?
- **Why it matters:** it decides between a firmware check and extra hardware.
- **Method:** `best` with the rule mask 1 + 2 + 128 + 256 + 512 + 2048 = 2947 (`PRIMARY`, `RETURN`, `RATES`, `JUMP`, `STUCK`, `FRAME`). The angle and current-sensor faults and all healthy jobs, same machines as the finished second scoring. That is an explanation, not a new score.
- **Expected by hand:** the 24 `RETURN` wins stay. Most of the 17 go; a frozen angle may still be seen by `STUCK`. The healthy-work false alarms go to 0 at 0.04 A; the 2 `RATES` alarms in planned stops stay.
- **Would change our minds:** fewer than 18 of the 24 stay, or healthy machines are still stopped.
- **Does not show:** what moteus would do at its own noise with a 6 A limit. That is the first reading's card, and it comes second.
- **Load:** heavy. **Priority:** high.

## Not checked

The second scoring's fault rows (not stored when I looked), one of the 52 wins, the shared motor model behind hole 8, and whether the proposed tests pass. The hand scoring covers the faults in the page's "each at its best" table and a few others, not all 640 pairs.
