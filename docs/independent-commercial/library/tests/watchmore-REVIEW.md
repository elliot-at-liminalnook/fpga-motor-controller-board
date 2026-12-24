# Second reading: the test review of WATCHMORE

**All nine holes hold. Two need a correction (1 and 7), and hole 3 is larger than reported.** I found four more holes, and none of them changes the order of the worst three.

- **Correction to hole 1:** the voltage rule is tested on one side only, but the bug described for it *would* be caught.
- **Hole 3 is wider:** even the proposed checksum test would miss a change in the maker's code or in our motor model.
- **Main miss:** no test shows the torque rule or the standing-number rule stopping the full joint.

Attacks [watchmore.md](watchmore.md). Read 2026-12-23. No test was run and no bug was planted: "would pass" is my reading of the code. All project numbers are **our simulation**.
Code: `independent/commercial/studies/watchmore/`. Tests: `independent/commercial/tests/test_watchmore.py`.

Words: a *planted bug* is a deliberate mistake that a good test must catch. *Full joint* executes the maker's control code. *Live* means the rule runs inside the board model. *Replay* means it runs over a recording.

## Verdict per hole

| # | Hole | Verdict | Confidence |
|---|---|---|---|
| 1 | Three rules tested on one side | **Upheld.** The voltage example is wrong | high |
| 2 | "Torque: drive off" has no test, no data | **Upheld** | high |
| 3 | Stored scores not tied to the code | **Upheld, and wider** | high |
| 4 | Counter that starts again | **Upheld** | high for the code |
| 5 | "Not a number" silences rules | **Upheld for jump and torque.** The voltage rule does the opposite | high for the code |
| 6 | "Sees only readings" checks names | **Upheld** | high |
| 7 | Skipped tests are hidden | **Upheld.** The count is six joint tests, not seven | high |
| 8 | Sentences without a guard | **Upheld** | high |
| 9 | Test limits differ from chosen ones | **Upheld** | high |

### 1. One side only

- **Torque and order jump: as reported.** Take the absolute value out of either line in `rules.c`, and every planted error in the tests is still positive. All would pass.
- **Voltage: the example fails.** The code is `fabs(drive − board)`. Without `fabs`, a cut wire gives a negative number and the rule never fires. `test_volts_by_hand` would then fail.
- The bug that does slip through is `board − drive` without `fabs`. So the hole is real, but the bug to plant is a different one.
- **Ten of 16 checked:** the stored motor torques run from −55.7 to +51.2 N·m, and ten are negative (`results/score.json`).
- **A limit on the harm:** after a new scoring, the table test would show the bug, because the −150 and −90 rows would change. Hole 3 is what keeps it hidden.

### 2. Drive off after a wild torque

- `test_let_go_at_once_or_hold` tries order jumps and voltage only.
- `results/letgo.json` holds seven faults. "Current limit lost and wild orders" is not among them.
- The three runs with a bad angle sensor are right: 7705 and 7710 frozen, 7705 slipped.
- **The proposed experiment needs one change.** Drop +90 N·m. The page's own table shows the torque rule does nothing there, and `numbers.letgo` keeps only runs in which a new rule came first. Those runs would vanish without a message. Use −90, −150 and +150.

### 3. Old scores pass

- Only `score.json` and `hours.json` have their limits compared with `chosen.json`. `wild`, `letgo`, `sweep`, `dev` and `agree` have not even that.
- **The checksum itself has a gap.** `study.joint_files()` reads only the folder `joint/`. The joint also uses `bench/`, `openstack/` (the twin), `adapters/moteus` and `vendor/moteus` (`joint/image/build.py`). A change there leaves the checksum the same.
- The score's folder name keeps only four hex digits of our own files' checksum. The `wild` and `letgo` names keep eight.
- Are the scores stale now? By file dates I see no sign of it. I did not work out the checksums.

### 4. Counter

- `x->order_n <= s->on` calls every number after the restart "old". The stored number is not updated by an old order, so the second one raises the alarm.
- Hand: 65,536 orders / 500 per second = 131 s.
- A restart of the robot computer is less clear than the wrap. If it is silent for long, other rules have stopped the joint already.

### 5. Not a number

- **Jump:** two orders pass unseen, as reported. The maker's text allows such an angle (`vendor/moteus/docs/protocol/registers.md`, register 0x020).
- **Torque:** the answer passes, and it also resets the count of bad answers and clears the force rule's sum.
- **Voltage: the reverse.** `fmin(1e9, not-a-number)` stays 1e9, so three such answers stop the joint. That is the safer side, but no test says it is wanted.
- Whether the drive ever answers with such a torque is **unverified**.

### 6. Names

- I followed the force column from `fit.py` to the sensor model's `read()`. No leak found.

### 7. Skips

- Eight tests are skipped without the joint library: six that run the full joint, the name check of hole 6, and the comparison with the small model.
- The name check needs no library. Moving it out of that class costs nothing.
- "Ran 35" is right for the installed Python 3.14: it counts a test before it decides to skip it (`unittest/case.py`, `run`).
- `bin/check` prints only the line that starts with "Ran", so the skip count is lost.

### 8 and 9. Sentences and limits

- Confirmed line by line. The hand recount uses only the left number of each pair.
- With the chosen limit of **one** answer, a single bad torque answer lets the arm go. No test states that, and neither does the page.

## Holes missed

### A. Two of the four stop rules never stop the full joint in a test

- The live tests let only the jump and the voltage rule act.
- The live test of a hung planner has the standing-number rule on, and checks that it stays quiet.
- **False world:** the alarm of either rule is lost between `rules.c` and the brake. All 35 tests pass.
- **Harm: high.** These rules carry the page's largest gains: 58 / 98 → 11 / 55 mm, and 3 → 16 of 16 repeated orders. Confidence: high.

### B. Nothing tests the rules after a brake order

- `fit.py` acts on an alarm only while no brake order is out (`s.closed is None`).
- A torque that goes wild *during* a planned stop is therefore not caught by the new rule. The [second reading of the code](../code-studies/watchmore-REVIEW.md) found this. No test records it as wanted or unwanted.
- **Harm: high in use, unknown in size.** Confidence: high for the code.

### C. The force warning is checked, its time is not

- `test_the_force_rule_only_warns` asks only whether the warning is in the list.
- The live board does not clear the force sum when it starts to trust the joint. The replay does.
- **False world:** the warning comes at every start, before the fault. The test passes.
- I did not trace whether a normal start builds up such a sum. **Harm: medium.** Confidence: high for the test.

### D. The repaired voltage answer has no test

- The page says the answer is the latest reading, with 1 % error, noise and 0.1 V steps (`fit.py`, `Rig.answer`).
- **False world:** the error, noise and steps are gone. No test looks at them.
- **Harm: medium.** The voltage rule's "19 % of the limit in healthy work" depends on them. Confidence: high.

## The three tests to write first

**1. Both signs** (light). Standing joint, chosen limits, error from tick 100 on. In the test helper, orders come on even ticks and answers on odd ones.

| Planted error | By hand | Must fail when |
|---|---|---|
| Torque at plan − 61 N·m | fires at 101 | `fabs` is taken out |
| Torque at plan − 59 N·m | never | the limit is under 59 |
| Drive 3 V above the board | third answer: 105 | the line reads `board − drive`, no `fabs` |
| Order jump of − 0.05 rad | fires at 100 | `fabs` is taken out |

**2. The torque and number rules stop the full joint** (light, needs the library). It closes holes 2 and A.
- Wild torque of −40 N·m at the motor, −600 at the joint. The torque rule must be in the log and the outputs off 1 ms after the stop. In the 16 scored runs it fired 5.3 to 10.8 ms after the fault.
- One order repeated for ever. The number rule must be in the log and the outputs still on 5 ms after the stop.
- *Must fail when* either rule changes list, or its alarm is not passed on.
- This fixes today's choice in place. It does not show that letting go is right; the experiment does.

**3. Fresh scores** (light). Store full checksums in every results file and compare them.
- Cover our rule, model and scoring files, `joint/`, and the parts of `bench/`, `openstack/`, `adapters/` and `vendor/` that the joint is built from.
- *Must fail when* one character changes in `rules.c`, or in the maker's control source.
- The message should be "score again", not "wrong".

**Next in line:** the counter test. It needs a decision first: how wide the number is, and what a restart means.

## What this reading does not show

- That any test passes or fails today.
- That the list is now complete. I read the tests, the study's code and parts of the stored files. I read only pieces of the joint.
- Anything about hardware.
