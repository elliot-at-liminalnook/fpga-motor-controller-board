# Test review: do the tests protect the claims of WATCHMORE?

**Partly. The tests hold the page to its stored results very well. They hold the rules themselves less well, and nothing ties the stored results to today's code.**

- **Worst hole:** the torque, volts and order-jump rules are each tested in one direction only. A torque rule that sees only too much torque, never too little, passes all 35 tests. In 10 of the 16 scored wild-torque runs the torque pointed the untested way.
- **Second:** nothing tests that the torque rule switches the drive off. The page has no comparison behind that choice either.
- **Third:** the scores are stored files. Change a rule's code and the old scores still pass.
- **Strong:** the late-message repair, the counting by hand, and "the force rule only warns".

Written 2026-12-23. By reading only: no test was run and no bug was really planted. "Would pass" is my reading of the code, not a result. All project numbers are **our simulation**.
Page: [WATCHMORE](../../topics/WATCHMORE.md). Tests: `independent/commercial/tests/test_watchmore.py`. Code: `independent/commercial/studies/watchmore/`.
Bugs in the study itself are in [the code review](../code-studies/watchmore.md) and [its second reading](../code-studies/watchmore-REVIEW.md). This page asks only what the tests would catch.

## Words

- **False world:** a world where the claim is wrong, made by one planted bug or one changed number.
- **Stored test:** compares the page with a results file. It simulates nothing.
- **Live test:** runs the rule or the joint again.

## The eight claims

| # | Claim | Guarded by | Would it fail if the claim were false? | False world that slips through |
|---|---|---|---|---|
| 1 | Nobody noticed: 144 → 126 of 304; hand off its path 59 → 50 | `test_numbers_in_the_text`, `test_tables_of_the_page…`, `test_unnoticed_is_counted…` | **Only if the stored file disagrees.** The hand recount covers 144 and 59, not 126 and 50 | Break a rule in `rules.c` and do not score again. The page keeps 126 |
| 2 | Wild torque: 58 / 98 → 11 / 55 mm | `test_torque_against_plan` (live, rule only); table (stored) | **Half.** Only torque above the plan is tried: +61, +59, +70 N·m from the plan | Drop the absolute value in the torque comparison. Torque that pulls the arm down is never seen |
| 3 | Cut supply wire: 56 / 281 → 20 / 199 ms | `test_volts_by_hand`, `test_two_bad_voltage_answers…`, `test_let_go_at_once_or_hold`, `test_a_cut_wire…` | **Yes** for a falling drive voltage. The times come only from the stored table | Drop the absolute value here. A drive voltage above the board's, as when a cut-off drive brakes the arm, is never seen |
| 4 | Bad current readings stay the gap: 11 of 64 noticed, 27 warned, 26 unseen | `test_numbers_in_the_text` checks 11 and 26 and "as before"; `test_a_blind_current_sensor…` (small model) | **Yes** against the stored file. 27 is checked only as table cells | The live test tries one fault at 40 %. A rule deaf to a dead, stuck or drifting sensor passes |
| 5 | No false stop on 28 machines, or on 1000 for the torque rule | `test_counts_by_hand`, `test_replayed_hours…`, table | **Only against the stored file.** Healthy work was never played with the rules in charge; they were run over recordings | The live board does not clear the force sum before it trusts the joint; the replay does. A false warning at start would not show |
| 6 | A late message no longer stops a healthy arm (20 of 28 before) | `test_a_late_order_is_no_jump`, `test_a_late_order_in_the_whole_joint`, `test_lost_old_and_missing_numbers` | **Yes.** The best-guarded claim | A 16-bit counter. After 65,536 orders at 500 a second = 131 s it starts again at 0. Every order is then "old" and the second one stops the arm. No joint test lasts that long |
| 7 | Holding is better, except when an order jumps | `test_let_go_at_once_or_hold` (jump, volts); table (stored) | **For two rules of four.** Nothing checks torque or standing number | Take the torque rule off the "drive off" list, or put the standing-number rule on it. All tests pass |
| 8 | From −45 to +90 N·m the torque rule changes nothing | `test_a_small_torque_of_its_own…` | **Not at the ends.** The test covers −30 to +60 only | After new scoring, −45 or +90 changes. The table must follow, the bold sentence need not |

**Also checked:** "today's own board stopped 4 of 28, and late messages are not to blame" is well guarded by `test_todays_false_stops…`. It compares the reason for each stop with and without late orders, but against a stored file.

## Holes, worst first

### 1. Three stop rules are tested on one side only

- **Seen in the tests:** torque is planted at plan + 61 and + 70, never below the plan. Drive volts are planted below the board's, never above. Order jumps are always + 0.05 rad, also in the full joint.
- **Seen in the code:** `rules.c` takes the absolute value in all three, so it is right today.
- **Harm: high.** Ten of the 16 scored wild torques are negative (`results/score.json`). At equal size those throw the hand further: 77 / 94 mm at −150 against 40 / 45 mm at +150 with today's board.
- The force rule does not have this hole. `test_friction_only_takes` tries both signs.
- Confidence: high, from reading every test that uses these rules.

### 2. "Torque rule: drive off" has no test and no data

- **Code:** `rules.py` lists three rules that reset the drive at once (`NOW`): order jumps, torque, and the dropped force rule. Its comment points to `results/letgo.json`.
- **Data:** that file compares seven faults. "Current limit lost and wild orders", the fault this rule is for, is not one of them (`study.py`, `LETGO`).
- **The page disagrees with itself.** The rule table says "drive off, brake". Later it says holding is better except when an order jumps.
- Letting go is probably right when the drive makes a wild torque. That is an argument, not a result.
- The torque rule also fired in three scored runs with a bad motor angle sensor: 7705 and 7710 frozen, 7705 slipped. In the page's table, holding was better for both faults.
- **Harm: high.** This choice decides whether the arm falls freely for about 28 ms.
- Confidence: high.

### 3. Stored scores are not tied to the code

- **What is checked:** the limits in `score.json` and `hours.json` equal `chosen.json`.
- **What is not:** the checksums. The score's folder name already ends in one for our files and one for the joint (`score-9216a97b5b06-d3d3c55db638`). No test compares them with today's files. `hours.json` and `sweep.json` hold no checksum of `rules.c` or `quick.c` at all.
- **Harm: high,** because claims 1 to 5 and 8 lean on stored files. Every other hole is hidden by this one.
- By file dates the scores are newer than the rule code, so I see no sign that they are stale now.
- Confidence: high.

### 4. A counter that starts again stops healthy arms

- Found earlier in [the orders report](../orders/REPORT.md), finding 3. Still without a test here.
- The simulation counts in a number type that never wraps. The page does not state the width of the number.
- A restarted robot computer does the same thing: its count begins at 0 again.
- **Harm: high in use.** All joints that share the counter would stop together, 131 s after the start with 16 bits.

### 5. "Not a number" makes the rules silent

- In `rules.c`, an order whose angle is "not a number" does not count as a jump. The next order is then compared with it and passes too. A torque answer of that kind also passes.
- This can happen: moteus documents that value as a valid order, "use the current position value" ([registers.md](https://github.com/mjbots/moteus/blob/main/docs/protocol/registers.md), register 0x020; read in our local copy).
- The tests try it only for the force sensor and the order number.
- **Harm: medium.** Confidence: high for the code. No run shows what the arm would do.

### 6. "Sees only readings" is a check of names

- `test_the_board_sees_only_readings` counts 20 names and looks for five forbidden ones.
- **False world:** the column `force` is filled with the true torque. The name is allowed, so the test passes and the force rule looks better than it is.
- By reading `fit.py` I found no such leak.
- **Harm: medium.**

### 7. A pass can hide eight skipped tests

- Seven full-joint tests and one comparison are skipped when the joint library is not built.
- `bin/check` then still prints "pass" and "Ran 35". It does not print the number skipped.
- **Harm: medium.** The library was present on the day of this review.

### 8. Sentences without a guard

- These have no test of the sentence itself: the pairs of numbers in the lead for claims 2 and 3; "14 are a current sensor fault, 6 …, 2 …, 1 …"; "6.7 → 18.2 mm"; "399 mm"; "98 %"; "20 to 40 ms".
- For the one run that got worse, the test looks only for the machine number 7701.
- The list "not changed at all" is checked one way. A fault that no longer belongs there may stay.
- I compared the lead's pairs with the table by eye. They agree.
- **Harm: low.**

### 9. Limits in the tests are not always the chosen ones

| Limit | In the unit tests | Chosen |
|---|---:|---:|
| Wild torque answers in a row | 2, once 1 | **1** |
| Force rule: fixed room, N·m | 2.0 | 2.5 |
| Force rule: room for acceleration, kg·m² | 0.1 | 0.12 |

- With the chosen value, **one** bad torque answer switches the drive off. The page does not say so, though it says "three answers in a row" for volts.
- **Harm: low** for the tests, medium for a reader who builds the rule.

## Tests to add

All are light unless marked. "Must fail when" names the bug to plant once, to prove that the test works.

1. **Both signs.** Standing joint, chosen limits. Torque at plan − 61 must fire within 4 ms, plan − 59 must not. Drive volts 3 V above the board must fire at the third answer. An order jump of −0.05 rad must fire in the same millisecond. *Must fail when* any one absolute value is removed.
2. **Who lets go.** Check the list: order jumps and torque reset the drive; volts and standing number do not. Then two full-joint runs. A wild torque of −40 N·m at the motor (−600 at the joint): outputs off 1 ms after the stop. A repeated order: outputs still on 5 ms after. *Must fail when* either rule changes list.
3. **Fresh scores.** Work out the two checksums and compare them with the folder names in `score.json`, `wild.json` and `letgo.json`. Store a checksum of `rules.c`, `rules.h`, `quick.c` and `quick.py` in `hours.json` and `sweep.json`, and compare that too. *Must fail when* one character of `rules.c` changes. This will fail often, and should say "score again", not "wrong".
4. **Counter wrap and restart.** First decide the width and the restart rule. Then feed numbers 65,530 to 65,535 and 0 to 5 with a smooth plan: no rule may fire. Feed the same old number twice across the wrap: the rule must fire. *Must fail when* today's plain comparison is used.
5. **Not a number.** One order without an angle, then one 1 rad away. Decide the wanted answer first; I suggest an alarm on the first. Do the same for a torque answer. Today's code should fail this test.
6. **No leaks.** One full-joint run with a known force sensor error of +2 N·m and a board voltage error of +1 %. The stored columns must differ from the true values by just that. *Must fail when* a column is filled with the truth.
7. **Live equals replay.** One healthy run with all rules in charge. The alarms and warnings must equal those of the replay of its recording. Start with 9 N·m of force sensor error *before* the board trusts the joint and take it away just after. *Must fail when* only one path clears its sum.
8. **The whole band.** Widen the small-torque test from −30…+60 to −45…+90, and build the bold sentence from the rows.
9. **Count skips.** `bin/check` prints the number of skipped tests and marks the suite "incomplete" when it is not 0.
10. **Recount the right-hand side.** Repeat the hand recount for 126, 50, 99 and 23, not only for 144 and 59.

## Experiment card

- **Question:** after a wild torque, is it better to let go or to hold?
- **Why it matters:** the page tells a builder to switch the drive off, without a comparison.
- **Method:** the study's own let-go comparison on development machines 5000 to 5007, with "current limit lost and wild orders" and own torques of ±90 and ±150 N·m.
- **Expected by hand:** letting go wins. A drive that goes on making 300 N·m for 28 ms against a 17.3 N·m load pushes about 17 times harder than gravity.
- **Would change our minds:** holding ends nearer in half the runs or more.
- **Load:** heavy, through the project's queue. **Priority:** high, together with test 2.

## What this review does not show

- That any test passes or fails today. None was run.
- That the listed holes are all there are. I read the tests, the rule code, the study's scripts and parts of the stored files, not the whole joint.
- Anything about hardware.
