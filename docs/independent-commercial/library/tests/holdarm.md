# Do the HOLDARM tests guard its claims?

Test review by reading only, 2026-12-23. No test was run. "Would slip through" means: by reading, no test in `test_holdarm.py` turns red.
Page: [HOLDARM.md](../../topics/HOLDARM.md). Tests: `independent/commercial/tests/test_holdarm.py`. Study: `independent/commercial/studies/holdarm/`. All numbers are the project's own simulation.

## Verdict

**The stop board's program is guarded well. The scoring, the comparison of 13 holders and two sentences about the machines are not.**

- **Good:** the tests really execute the handover, and most try both a good and a bad case. Any later edit of `hold.py` or `parts.py` turns the page's tests red, because every stored row carries a hash (a fingerprint) of those two files.
- **Weak:** the program that decides "fell" or "held" is outside that hash. So is `compare.py`, which also holds the physics of the second brake.
- **Two statements on the page do not match the stored rows today.** No planted bug is needed for these:
  1. The recommended "both brakes, then handover" gave a false call for help in 1 of 20 healthy stops. The page does not say so.
  2. "Machines not used before" is not true for healthy work.

## The eight claims

| # | Claim on the page | Test that guards it | Red if the claim were false? | A false world that slips through |
|---|---|---|---|---|
| 1 | Second gear, both brakes at once: bad runs fall from 132 to 9 of 180 | `test_nothing_is_left_out_of_the_headline`, `test_tables_come_from_the_stored_rows`, `test_held_means_within_the_line` | **Partly.** The counting is guarded, the judging is not | In `study.measure()`, treat every arm as being at rest. Arms that still sink, but by less than 100 mm so far, become "held". `at_rest()` has its own test, but no test calls `measure()` or `Bay.play()` |
| 2 | Handover alone: 5 of 20 fall instead of 18; 3 pushed, 2 hanging | `test_a_dead_brake_does_not`, `test_a_push_while_the_drive_holds`, `test_a_hanging_arm_tests_no_brake` | **Mostly yes** for the behaviour | A sixth arm falls for a new reason. The sentence would still list only "3 pushed, 2 hanging". Nothing checks that the reasons add up to the total |
| 3 | A brake that lets go after the handover drops the arm; the second gear holds it | `test_a_brake_that_dies_later` | **Yes**, both directions (over 300 mm and under 30 mm) | None found of any weight. It uses one machine and one moment |
| 4 | The first version dropped 6 of 20 when a coupling broke during the stop; now 0 of 20 | `test_a_coupling_that_breaks_inside_the_handover`, planted mistake "late close" | **Yes**, both directions | A second brake about a third slower than modelled, see hole 5 |
| 5 | The handover does not protect a broken drive. "Each rule has its own test", and all ten planted mistakes were caught | Tests for silence, angle, fault, torque and pushing; `test_numbers_in_the_text` | **Partly** | A planted mistake survives. The test only counts ten entries in `mutants.py` and looks for the words "caught all ten". It reads no result |
| 6 | Healthy planned stops end well on 20 of 20 machines | `test_a_good_brake_gets_the_arm`, `test_a_ringing_arm_is_not_a_sinking_arm`, `test_a_person_and_a_fast_arm` | **No** for the recommended arrangement | It is already so: 19 of 20 with both brakes plus handover. See hole 1 |
| 7 | Second gear: shortest drop of the brakes; speed matters more than torque | `test_drop_by_hand`, `test_slide`, `test_small_model_against_the_full_joint` | **Hardly.** One of 13 ways, one of two faults | Belt and second gear change places. See hole 3 |
| 8 | No false stop in healthy work, 0 of 93 runs, on "20 new machines" | `test_hard_work_with_the_second_gear`, `test_scoring_machines_are_new` | **No** for "new" | It is already so. See hole 2 |

## Holes, worst first

### 1. A healthy stop that ends in a call for help is left out

- **Claim:** with both brakes closed and then the handover, 19 of 20 healthy stops ended with the drive let go. One ended in "the arm sinks, the drive keeps it, help needed".
- **Source:** `results/stops-confirmation.jsonl`, machine 1017, job "hard work". The message came 361 ms after the order. The drive was still on when the run ended, and the hand went 0 mm further than a healthy stop.
- **Type and confidence:** our simulation, stored row. High: read directly.
- **Why nobody saw it:** `report.short()` reports only the arrangement "handover only", which is indeed 20 of 20.
- **What it means:** 1 of 20 allows up to 22 % of such machines (95 % sure, one side). By hand, with p = 0.216: 0.784^20 + 20 x 0.216 x 0.784^19 = 0.008 + 0.042 = 0.050.
- **Second effect:** the drive stays on for up to 330 ms with this arrangement. The page's headline gives 293 ms, for "handover only".
- **Harm:** high. This is the row the advice table offers to people who want each stop to test the brake. False calls teach people to ignore real ones.

### 2. "Machines not used before" is wrong for healthy work

- **Claim:** the joint's own healthy runs had already used confirmation machines 1000 to 1027. HOLDARM uses 1000 to 1019 for most tables and 1020 to 1027 for the whole fault list.
- **Source:** `joint/cases/report.py` line 181 (`range(1000, 1000 + healthy)`), and the "healthy" part of `joint/cases/results/level1-confirmation.json`, first made 2026-12-22.
- **Same work too:** for the machines compared by eye (1000 to 1004), every healthy job and state in HOLDARM's table is also in the joint's older file. The old board's "0 of 93" is therefore largely a repeat, not a new sample.
- **Missed neighbour:** that older file has one false stop in ordinary work, machine 1022, "person lifts". HOLDARM's healthy table ends at machine 1019. The joint's program may have changed since, so this is a hint, not a contradiction.
- **Why the test passes:** it carries a hand-written list that says the joint used "0 to 27". It never looks at the joint's files.
- **Not affected:** the fault runs. I found no earlier fault run on machines 1000 to 1027 in the joint's file or in this study's older rows.
- **Type and confidence:** code and stored rows. High for the machine numbers, medium for "largely a repeat".

### 3. The comparison of 13 holders is almost untested

- **One check, one row:** the small model is compared with the full joint only for the second gear and only for a broken coupling. By hand: 51.3 mm / 39.0 mm = 1.31. The limit is 1.35, so it passes narrowly.
- **The other fault would fail the same check.** For a slipping gear the small model's middle is 46.1 mm. The full joint's middle, over the same kind of rows, is 21.7 mm. That is 2.1 times. Counted from the fault instead of from the moment of notice, it is 46.1 / 35.1 = 1.31.
- **The tolerance is wider than the difference it supports.** Second gear 51 mm, belt with mayr Lean 80 66 mm: 1.30 times. A check that allows 35 % cannot confirm which is better.
- **No fingerprint:** `compare.json` stores no hash of `compare.py`. Change the ratchet, damper, spring or gear-slip formula, and the page keeps its old numbers with green tests.
- **Harm:** high, because this table chooses the part to build.

### 4. The judge can change after the verdict

- `study.py` (falls, held, 100 mm rule), `report.label()` and `compare.slide()` (the second brake's grip, used by `hold.py`) are outside the `ours` hash.
- The `joint` hash is stored, but the test only asks that all rows agree with each other. It never compares them with today's `joint/`.
- **This order of events has already happened:** `study.py` was saved at 16:59 on 2026-12-23. The rows for holding, during, stops, hard and healthy work were finished between 16:44 and 16:51. I cannot tell what changed, and neither can the tests.
- **False world:** somebody makes the second brake's `slide()` hold twice its torque. `test_slide` catches the plain version of that. It has no damping and no moving arm in it, so an error in the damping term passes that test.

### 5. A brake one third too slow passes

- `test_how_fast_the_second_holder_must_be` accepts the hand sum plus or minus 35 %, and plants a brake three times slower.
- **By hand,** with 28 ms grip: 21.6 ms to notice, then the fall and the braking give 0.141 rad. With play and give that is 0.159 rad x 400 mm = 64 mm. The band ends at 86 mm.
- The same sum reaches 86 mm at a grip of about 38 ms. If the simulation sat exactly on the hand sum, a 38 ms brake would pass. The model's own range is 24 to 32 ms.
- **Harm:** medium. The page says speed is what matters most.

### 6. "Each rule has its own test" is not so

- The page names missing health pulses first. No test in the file is about that rule, and `mutants.py` has no such mistake.
- It is the rule that acts most. In the rows for faults during a stop it ended 164 of 336 broken-off handovers.
- Three more rules have no test by name: "arm does not stay" (41 times), "arm is not where it was ordered" (24) and "torque does not go down" (39 times in the holding rows).
- **Harm:** medium to low for the pulses. By reading `walk.rules()`, the old board's rule would act about 3 ms later and end the handover anyway.

### 7. Green without having run

- The class `Handover` is skipped when the drive library is not built. That is every test that executes the maker's program.
- A skip is not a failure. On a fresh copy the suite can end "OK" with only hand sums and page checks done.

## Test proposals, in words

1. **All handover arrangements in healthy stops.** For each arrangement with a handover, count the healthy stops that did not end in "let go". Require the page to print that count. Expected today: 0 of 20 and 1 of 20. Then turn machine 1017 into a small case with a known answer before anything is fixed.
2. **Derive the used machines.** Read machine numbers and streams from the joint's stored result files, faults and healthy work apart. Fail if a HOLDARM table shares a machine with the same kind of run. Expected today: red for healthy work. Remedy: score healthy work on unused machines, or change the sentence.
3. **A test for the judge.** Feed `measure()` five made-up arms: stands still, rings, sinks 60 mm and still moves, falls 300 mm, stops at 101 mm. Expected: held, held, falls, falls, falls. This catches the false world of claim 1.
4. **Fingerprint everything that makes a number.** Add `study.py` and `compare.py` to the row's hash, store the same in `compare.json`, and compare the stored `joint` hash with today's. Expected now: red until the rows are scored again or the change is shown to be harmless.
5. **Small model against full joint, twice more.** Add the slipping gear, and add the belt brake with a broken coupling. State which starting point is used, the fault or the notice. Demand a tolerance smaller than the gap between two ways, or let the page say "too close to call".
6. **A tighter speed test.** Plant a brake 1.4 times slower instead of 3 times, and require the difference between the two runs to match the difference of the two hand sums.
7. **Planted mistakes with a stored result.** Let `mutants.py` write, for each mistake, the test that caught it and the hash of `hold.py`. The page test reads that file. Add four mistakes: no pulse rule, no "arm does not stay", no "not where ordered", no time limit on the ramp. Count a mistake as caught only when an assertion failed, not when the program crashed.
8. **Reasons must add up.** Require that the reasons printed for the fallen arms sum to the number of fallen arms, each arm once.
9. **No silent skip.** Before a page counts as checked, require that zero tests of `Handover` were skipped.

## Experiment card

- **Question:** how often does "both brakes, then the handover" call for help although nothing is broken?
- **Why it matters:** 1 of 20 is known. The true share could be under 1 % or over 20 %.
- **Method:** healthy planned stops on 100 unused machines, that arrangement only. Report hard work apart.
- **Expected by hand:** at a true share of 5 %, about 5 calls, give or take 2 (square root of 100 x 0.05 x 0.95 = 2.2).
- **Would change our minds:** no call in 100. The true share is then at most 3 % (1 - 0.05^(1/100)), and the arrangement can stay as it is. With 3 or more calls, "the arm sinks" needs a better rule before the page offers it.
- **Load:** heavy. **Priority:** high.

## What this review does not cover

- It shows what the tests can miss, not that the simulation is wrong.
- Whether each planted mistake above really survives must be confirmed by running it.
- The makers' numbers and the statistics function `exact()` were not checked again here. The latter has its own tests in `test_joint_cases.py`.
