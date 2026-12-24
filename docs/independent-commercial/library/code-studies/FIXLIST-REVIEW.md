# Second reading of the fix list

**All ten first-page faults are really in the code. Four of the rows need correcting before anyone works from them.** Repair 8's test would pass with the bug still in place. Repair 10 states half of its bug backwards. Repair 4 moves PACKAGE's 14:1 as well, which the list does not say. Repair 3 has one test for two separate gates.

- **Method:** I opened the code for all ten repairs, and checked the "stands" lines that have countable stored rows. Reading, text counts and hand sums only, 2026-12-23, 17:34 to 17:39 local time. Nothing was compiled, simulated or tested.
- **All project numbers are our simulation or estimates.** Nothing was measured.
- Reviewed: [FIXLIST](FIXLIST.md). Paths are relative to `independent/commercial/`. `S/` means `studies/`, and `fw/` means `studies/boardfirmware/fw/`.

## Correct these first

### 1. Repair 8: the test cannot see the bug

- **The list says:** "Locked motor, angle error 0.2 planted: heat equals winding loss within 5%".
- **The source says something else.** [wholeleg.md](wholeleg.md) line 138 asks for a *planted value* of 0.2, with an output stage that ignores "off" and a broken reset. That value is a share of full voltage, not an angle.
- **By hand:** suppose somebody plants an angle error of 0.2 rad (electrical). The torque part of the current is cos(0.2) = 0.980 of the whole. Its heat is 0.980² = 0.961 of the true heat. The miss is 3.9%, inside the 5% allowance.
- **So the faulty code would pass.** `S/wholeleg/study.py:49` sums only `iq_a`.
- **Use instead:** wrong voltage 0.2 of full, stage ignores off, reset broken, rotor locked. Also ask that the old sum fails the same test.
- **Confidence:** high.

### 2. Repair 10: the watcher bug is written backwards

- **The list says** the study "gives no credit to a watcher whose stop is dead". That is the repair, not the bug.
- **The code gives credit it should not.** `S/shake/model.py:158` counts the watcher as 97.6% working (`DEAD = .024`, line 153). It never looks at `reset_ok` or `fix_ok`. `S/shake/by_hand.py:50` does the same.
- **Why it matters:** somebody who follows the sentence would add credit. The $870 would then move the wrong way.
- **The test covers only the 28 mm.** Add: reset line dead and its fix dead, so the runaway rate with a watcher equals the rate without one.
- **One upheld bug is missing from the repair list:** a watcher that is switched off still keeps its shorter distance. It is rank 5 in [shake-REVIEW](shake-REVIEW.md), and it leans toward the bought drive. The "$2,900" is before that repair and before the finger repair.
- **Confidence:** high.

### 3. Repair 4: right, but it also takes PACKAGE's bad day

- **The fault is confirmed.** `S/package/sweep.py:76` adds `iron` to `move` and not to `hold`. The sum is right: 17.28 / 15 + 0.165 = 1.317 N·m.
- **A wrong line.** The copy table gives `sweep.py:73-82` for the ignored 60 A setting. The check is on **line 84**, and it uses the board's 120 A (`S/package/heat.py:18`).
- **The test must say "rest = 1".** `rest` says how much of the friction the motor pays for. At rest = 0 the motor carries the load alone, and the answer should stay 1.152. Drag must be scaled by `rest`, like gear friction. Otherwise every eased row is charged wrongly.
- **Not in the list:** `S/package/passes.csv` holds five bad-day passes for the heavy joint. By hand all five fail on motor heat with 0.165 N·m of drag:

| Ratio, 9 cells | Rows | Hold now, A | Hold with drag, A | Heat margin now | With drag |
|---|---:|---:|---:|---:|---:|
| 14:1 | 2 | 20.6 | 22.9 | +2% | **−8%** |
| 14.5:1 | 2 | 19.9 | 22.2 | +6% | **−5%** |
| 15:1 | 1 | 19.2 | 21.5 | +9% | **−3%** |

- **The sum for 14:1:** (17.28 × 1.193 + 0.811) / 14 = 1.530 N·m. Divided by 0.9 for the weak motor it is 1.700. Drag adds 0.165 / 0.9 = 0.184. The current grows by a factor of 1.11.
- **With the smallest drag** the reviews consider (0.056 N·m), 14:1 is still about −2% and 14.5:1 is about +2%.
- **What this means:** PACKAGE was sized at 14:1, so its bad day has no margin either. 15:1 is still the better choice of the two.
- **Confidence:** high on the code and sums, low on the true drag.

### 4. Repair 3: two gates, one test

- **After a planned stop,** `fw/decide.h:94` drops "too fast". No 45 ms timer is involved there.
- **After a pause by the watcher,** `fw/stopboard.c:101` drops it for 45 ms.
- **The list's test, "pause at 0 ms", does not say which.** A repair of one gate could pass it. Use two tests, one for each way of stopping.
- **More copies of the 45 ms rule** than the list names: `S/guard/snap/watcher.c:19`. The guardpack and falsestop folders hold snapshots of the same file too.
- **Confidence:** high for the code. I did not redo the 54 and 260 mm.

## The other six

| # | Code | Correction |
|---|---|---|
| 1 | **Confirmed.** `joint/outside/boards.py:106-108` closes the brake for a planned stop with the boards "removed" | "8 or 15" and "8 to 29" answer two different questions. 8 or 15 is about who orders the stop ([virtualjoint-REVIEW](../tests/virtualjoint-REVIEW.md)). 8 to 29 is about motors still pushing. Decide first who orders the relay's stop: if line 107 just goes, nobody does |
| 2 | **Confirmed**, step by step. The first reason ("off its path") is kept, so code 66 is not forgiven | The branch cut also needs a movement of one count. A test with a perfectly still angle shows the reset, but not the cut |
| 5 | **Confirmed.** `drive.py:40` returns 400 in "wired" too | `drive.py:52` stores the same code when the stop wire opens. Repair `code()`, not only `report()` |
| 6 | **Confirmed.** 4 calls × 66.7 µs = 266.7 µs, divided by 250 µs = 1.067 | None |
| 7 | **Confirmed.** The tenth step needs over 10 × 450 × 50 µs + 0.02 = 0.245 rad. Half an electrical turn is 0.157 | "Never" is too strong. The fair count is 0 of 60, and one Revision E elbow run did stop on it ([guardpack-REVIEW](guardpack-REVIEW.md)) |
| 9 | **Confirmed.** `loop.cpp:105` returns −12, and `show.py:97` stops only for −10, −11 and −14 | None. I did not redo the noise estimate |

## The "still stands" lines

**No line that I could count is false. Two are worded so that a reader would trust too much, and one page has newer data.**

| Line | Stored rows or code | Ruling |
|---|---|---|
| robotstop: 2 of 76 | 37 + 37 of 76 stood. The two that leaned most (0.286 and 0.297 rad) ended at 0.018 and 0.032 rad, almost at rest | **Holds**, also against the "still falling" bug |
| robotstop: 45 of 76; whole-leg cut 22 | 25 + 20 fell; 12 + 10 fell | **Holds** as stored. 22 becomes 23, as the list says |
| holdarm: 9 of 180 | 9 "falls" of 180. Old board: 112 "falls" + 20 "carries on" = 132 | **Holds** |
| weakout: Revision E quick on machine 31025 | It turned 12.796° against 12.777° in a healthy stop. moteus turned 27.354° against 12.700°, which is 102 mm | **Holds** for that machine |
| shake: about 94% | 0.94022 stored | **Holds** as stored, before the repairs |
| boardfirmware: checksum in 27 ms | About 108 bytes, 4 a step, 0.5 ms a step: 13.5 ms a round, two rounds at worst | **Holds** |
| boardfirmware: only a person can restart | `fw/decide.h:151-160`: needs the button held, let go, and a start order | **Holds** by reading |
| legratio: bad day at 15:1 needs 56.7 A | Stored, in `points.csv` | **Holds** as a current. The pass itself does not, see repair 4 |
| package: "150 listed passes at or below 60 A" | 150 heavy rows, all below 60 A | **Reword.** It is true of the current only. 96 of the 150 have under 10% margin, and the next line tells the reader to wait on those |
| reveinjoint: "bad runs; better or worse than moteus" | See below | **Reword:** first scoring only |

**REVEINJOINT has a second scoring now.** `S/reveinjoint/results/faults-confirmation.json` was saved at 17:35, five minutes after the fix list.

- The page and the list's numbers (207 to 159, 313 to 361, 52 wins) describe the first scoring, in `results/earlier-joint/`.
- The new file has 776 "wired" rows. The old one has 704.
- **The leak is still in the new rows:** "error 400" is the first thing noticed in 72 "wired" rows, the same count as before.
- So do not edit the page to 159 and 361. Count the new file first, and mark "wired" as waiting.

## One more test that would pass today

**Benchday, repair 1:** "an exception in step 3 must still send the stop". `S/benchday/hardware.py:54-57` already catches the error, closes the brake, sends the stop and returns the rows.

- The real gap is line 56: if the brake call itself fails, the stop is never sent.
- **Test instead:** make `coil(False)` raise. The stop must still go out, and the readings must come back.
- This one matters before any hardware is connected.

## Order of work

The list's order is sound, with three changes:

1. Correct the wording of repairs 8 and 10 before anyone writes those tests.
2. Run repair 4 over PACKAGE and LEGRATIO together, and print the margin for drag from 0.05 to 0.17 N·m.
3. Leave the REVEINJOINT page edits until the new rows are counted.

**Rule for every test in the list:** run it on the unrepaired code first. It must fail there. The list asks for this in its order of work, and two of its own tests would not.

## Not checked

- "Stands" lines without a row in the table above: virtualjoint, guardpack, watchmore, wholeleg, showdown, stepping, robotpack, landcatch, thermal, benchday's counts, and "up to 47" in robotstop. I found nothing against them, but I did not test them.
- Most of the "Correct now" table. I confirmed only the rows named here and SHOWDOWN lines 212-213.
- Every predicted result after a repair. Only a run can give those.
