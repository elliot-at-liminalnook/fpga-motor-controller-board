# Test review: weak wrong voltage

**Verdict: the tests prove how the rules work on one simulated machine. They do not protect the page's distances, its slow cases or its text.** Of the 8 most important claims, one is well guarded, five partly and two not at all.

The page's numbers mostly hold up. I found one wrong sentence, on another page: see hole 1.

Reviewed on 2026-12-23 by reading only. No test or simulation was run. All numbers are the project's own simulation.

- Page: [WEAKOUT.md](../../topics/WEAKOUT.md)
- Tests: `independent/commercial/tests/test_weakout.py` (15 tests) and `test_weakout_credit.py` (4 tests)
- Study: `independent/commercial/studies/weakout/`

## Terms

- **Live test:** runs the simulation again.
- **Saved test:** reads a stored result file. It cannot notice that the program has changed since.
- **False world:** a planted bug or changed number that makes the claim false.
- **Off the plan:** the page's distance. For the heavy joint it counts only movement outside the range the plan still had to cover, plan end included (`studies/watcher/study.py`, `score`).
- **Extra travel:** how much further the joint turned than in a healthy stop, times 0.4 m.

## The 8 claims

| # | Claim | Guard | Would it fail if the claim were false? | A false world that slips through |
|---|---|---|---|---|
| 1 | moteus with the voltage rule, and Revision E's newest loop with monitor, each noticed 960 of 960 | Saved: `test_headline_numbers`, exact. Live: `test_the_hole_and_what_closes_it`, one machine | **Partly.** Yes for the stored count. A later program change shows only on development machine 1, 8:1 gear | `error_ratio` in `limits.json` goes from 0.05 to 0.5. The rule goes half blind on a moving joint. The live voltage-rule fault tests all hold still, and the limits test reads only `error_V` |
| 2 | At 12 to 50%, worst 59 mm off the plan, 4 and 3 mm extra, 0 of 60 machines over 10 mm | Live: under 3 mm extra at 12% reversed, one machine holding | **No**, for the table | Change 4 mm to 40 mm on the page, or let 20 machines pass 10 mm in the stored rows. Nothing fails |
| 3 | Without the additions the hole stays: check alone 539 and 159 mm; early loop with monitor 753 and 165 mm | Saved: 539 and 753, exact. Live: over 45 mm extra with the check alone and with the early loop alone; the early loop's monitor stays silent while lifting | **Partly.** Counts yes, distances no | The stored worst for the early loop with monitor becomes 60 mm. "Does not rescue" is then false, and all tests pass |
| 4 | A wrong voltage the program believes beats both: 103, 118 and 197 of 240, "often late" | Saved: under 120, under 120, over 190. Live: `test_a_program_that_believes_the_wrong_voltage` | **Partly.** The direction yes. Lateness and 161, 165 and 103 mm no | The "asked" rule notices 197, all after 50 ms. The live test sees only 12% reversed, holding |
| 5 | Healthy work: moteus with both rules stopped 0 of 240 on the bench and 0 of 240 in moves | Saved: both zeros exact. Live: one bench machine, plus two limits that are too tight and must trip | **Partly.** The live part is a good test that can fail, but it is one machine and one kind of work | `ext_asked.h` is edited after scoring and now trips at high speed. The stored zeros stay |
| 6 | moteus is slower at its worst: 28 ms and 102 mm extra travel, against 1.0 ms and 7 mm | None. `test_the_hidden_window` asks for under 3 ms, holding still | **No** | The worst grows to 60 ms and 200 mm on a lowering joint. No test looks |
| 7 | Smallest visible fault by hand: 5.6, 7.4, 9.6, 19 and 23% | `test_what_each_rule_cannot_see_at_rest`, `test_limits_are_the_ones_in_their_files`, `test_the_hidden_window` | **Yes.** Worked out separately, with Revision E's limit read from its pinned source | Only the page's text: a typing error there is not caught |
| 8 | It should not decide for Revision E: bought drives 53% and Revision E 28% if both fixes count; 53% for Revision E if only its fix works | `test_weakout_credit.py`: repeats the saved run within 2 points and checks the leg distances against their runs | **Partly.** The arm distances (8.2 + 1.4 and 8.2 + 5.4 mm) are typed in and unchecked | Type 8.2 + 0.4 for Revision E's arm and rerun the script. Saved and repeated shares move together, and all tests pass |

Claim 1 by hand: the limit is 1.7 V plus `error_ratio` times the magnet's voltage. Take a joint at 2 rad/s (my example speed), 15:1 gear, 7 pole pairs and 0.00762 Wb. The magnet gives 2 × 15 × 7 × 0.00762 = 1.6 V. The limit is then 1.78 V at 0.05 and 2.50 V at 0.5. A hot-winding test in `test_joint_image.py` might notice this change; I did not work that through.

## What I checked in the stored results

- **Counts match the page:** 539, 806, 960, 959, 624, 753 and 960 (`results/faults.json`, `heavy_all_shares`).
- **The unguarded column in claim 2 is right today.** I read the rows of the two best drives, 60 machines each. moteus: worst 59.02 mm, largest extra 45.81 − 42.02 = 3.8 mm. Revision E: 59.38 mm and 45.18 − 42.01 = 3.2 mm.
- **Claim 6 is right today.** Machine 31025, 5% reversed: 27.354 − 12.700 = 14.654 degrees. Times π/180 times 400 mm, that is 102 mm.
- I did not check the "over 10 mm extra" counts of the other five drives.

Confidence is high for these: they are direct readings of stored rows. That says nothing about real hardware.

## Holes, worst first

**1. The headline distance cannot see travel along the path, and a main page now misstates it.** *(code reading and stored rows; high confidence)*

- In a healthy stop, 32 of the 60 heavy machines score exactly 0.0 mm: all 20 lifting and 12 of 20 lowering. With the two good drives they also score 0.0 in every fault from 12 to 50%.
- Machine 32001 (15:1, lowering, 12% reversed) scores 0.0 on moteus. Yet the drive took 8.9 ms, and the joint went (15.489 − 11.716) degrees × π/180 × 400 mm = 26 mm further than in a healthy stop.
- WEAKOUT.md says this openly. [RECOMMENDATION.md](../../RECOMMENDATION.md) does not: it says each fix kept the hand within 4 mm of where a healthy stop leaves it. For moteus that is wrong by the project's own rows. It should say "within 4 mm **off its path**", and give 26 mm along the path (12 to 50%) and 102 mm (5%).

**2. No live fault test lowers the joint, and none uses the 15:1 gear.** *(code reading; high confidence)*

- The live fault tests hold still, and one lifts. All use machine 1 with the 8:1 gear.
- The voltage rule took over 2 ms in 10 of 960 runs. Seven of those were lowering, including the six slowest. The other three were holding with 15:1.
- So the weakest cases for the recommended drive are the ones no live test visits.

**3. No test reads the page's numbers.** *(code reading; high confidence)*

- `test_page` checks three things: a date, the last heading and the text "32 ms".
- No script in the study folder makes the columns "worst extra" and "machines with over 10 mm extra". `table.py` stores extra travel for the heavy joint, which is another quantity.
- So nobody can regenerate the page's main table with one command.

**4. Stored results are not tied to the program.** *(code reading; high confidence)*

- The test file says it covers "that the recorded results belong to this program". No test does that.
- The check exists in part. `joint.py` names each run folder by a hash of the program and limits. But `faults.json` does not store that hash, and no test compares the libraries with the hashes in `build.json`.
- The built libraries on this computer are dated 11:44, after the stored fault table (11:07). They may be identical. I did not compare them.

**5. A missing build gives a green result.** *(code reading; high confidence)*

- Without the three built libraries, 9 of the 15 tests are skipped. Those are all the live ones.
- `bin/check` prints `pass` even when a suite skipped everything, as `independent/commercial/README.md` says. The slower runner, `studies/fresh/suites.py`, names each skipped test.

**6. The patch file is not tested here.** *(code reading; high confidence)*

- The simulation compiles `ext_asked.h` with edits listed in `build.py`. The owner would load `0006-asked-and-voltage.patch`. No weakout test compares the two, or the patch with its stored hash.
- "1,624 bytes" and "16 bytes" are stored but not tested.
- **Partly covered elsewhere:** `test_joint_image.py` builds an image from this patch file and requires fault 75 at 12% reversed. That image also has a later patch on top.

**7. The page's corrections have no test, and other pages lean on them.** *(code reading; high confidence)*

- WEAKOUT.md says so itself. The list covers hot motors, half-strength output, a stuck current sensor and a missing fault wire.
- RECOMMENDATION.md repeats two of them: hot motors stop healthy drives, and second sensors catch a dead current sensor.
- The reviewer's scripts do not run from their folder, by its own README.

**8. The credit study uses another moteus setting than the page's tables.** *(code reading; high confidence)*

- Its 33.7 mm comes from "both rules, hot", a version with room for a hot winding. The page's tables use the version without it. The page does not say so.
- The stored shares for "bought, both fixes" and "Revision E, only its fix" are both exactly 0.53224. That may be chance. I did not find a cause, and it deserves one look.

## Proposed tests

Each says what must fail. "Light" means reading stored files.

1. **Along-path travel (light).** From `faults.json`, for moteus with the voltage rule, require: worst notice 28.2 ms, worst extra travel 102 mm over all shares, and 26 mm at 12 to 50%. For Revision E's newest loop require under 1.1 ms and under 7 mm. *Planted fault:* set the travel of machine 31025 to that of its healthy stop. The test must fail.
2. **A lowering joint, live (some minutes).** First find a development machine, 15:1, lowering, 12% reversed, on which the voltage rule takes over 2 ms. Do not reuse a confirmation machine. Require that it is noticed within 15 ms, and that extra travel is under 40 mm. Both limits are my proposal, set above the 8.9 ms and 26 mm of machine 32001. *Planted fault:* `error_ratio` 0.5. If the test still passes, pick a faster motion.
3. **The main table, made by a script (light).** Let `table.py` compute "extra off the plan" and "machines over 10 mm" from the rows. Read the seven table rows out of WEAKOUT.md and compare every cell after rounding. *Planted fault:* change one digit in a copy of the page. The test must fail.
4. **Every limit, not one (light).** Compare the whole `chosen` part of `limits.json` with values written in the test: 50 A, 12 steps, 1.7 V, 0.05, 0.3 ms, and the outside watcher's 12 A and 4 readings. *Planted fault:* any one value changed.
5. **Results belong to the program (light).** Store the run key in `faults.json` and `stops.json`. Work it out again from the libraries and limits, and compare. Compare each library with `build.json` too. *Planted fault:* one changed byte in a copy of a library.
6. **The patch is what was simulated (light).** Apply the patch to a copy of the maker's source. Its `ext_asked.h` must equal the study's file without the test hook, and its hash must equal `build.json`. Check that the hook is absent. *Planted fault:* in a copy of the patch, `config.error_V > 0.0f` becomes `config.error_V > 10.0f`, which switches the rule off at 1.7 V. The test must fail.
7. **Two-sided bounds for the believed fault (light).** Require exactly 103, 118 and 197. Also require 45 notices of the "asked" rule after 2 ms (18 reversed, 27 forward), and worst distances of 161, 165 and 103 mm.
8. **Skips are not passes (light).** Make `bin/check` print "SKIPPED" and a count instead of "pass" when no live test ran, as `suites.py` already names them.
9. **Arm distances in the credit study (light).** Derive 8.2, 1.4 and 5.4 mm from the arm rows of `faults.json`. Leave out machine 33012 by name, because it stopped before the fault. With it, Revision E's worst extra reads 6.1 mm.

## Experiment card: hot motors and half-strength output

- **Question:** do the reviewer's findings repeat on fresh machines?
- **Why it matters:** the main advice quotes them, and only small samples stand behind them.
- **Method:** 60 fresh machines, moteus with both rules and Revision E's newest loop with monitor. Copper resistance 0, 20 and 40% above its set value, healthy work. Then an output at half of what the program asks for, at normal resistance.
- **Expected by hand:** the unexplained voltage is current × extra resistance. At 60 A and 40% of 0.039 Ω that is 0.94 V, below the 1.7 V limit alone. So stops need another error on top, and should be rare at 20%.
- **Would change our minds:** any moteus stop at 20%, or half-strength output that ends more than 60 mm beyond a healthy stop.
- **Load:** heavy. **Priority:** high.

## Not covered by this review

- I did not judge whether the motor, gear or brake models are right.
- I did not read the simulation's C++ line by line, so an error there could pass both the tests and this review.
- The false worlds were worked out by reading. None was planted and run.
