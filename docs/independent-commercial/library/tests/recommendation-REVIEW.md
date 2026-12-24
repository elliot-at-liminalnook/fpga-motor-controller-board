# Second reading: do the tests guard the recommendation?

**All seven holes are real. One is wider than the first reader said.** When a result changes and the stored files are made again, 21 of the 25 checked sentences can go stale unseen, not 17. I also found six holes that the [first review](recommendation.md) missed. The worst: four more safety warnings on the main page have no test there.

Written 2026-12-23 from reading the test code. No test was run, so "would pass" is a prediction. All numbers are our simulation or estimate. Test files are in `independent/commercial/tests/`.

**Terms.** The *store* is the saved result files. To *plant* an error is to put one in on purpose, to see whether a test notices.

## Verdict per hole

| Hole | Verdict | What the code shows |
|---|---|---|
| 1. Reach warning can vanish from RECOMMENDATION | **Confirmed** | `PAGES` in `test_first_steps.py` has 8 pages. RECOMMENDATION is not one. No row of `published.py` holds the sentence |
| 2. Stop advice can be reversed | **Confirmed** | `test_robotstop.py`, `test_numbers_in_the_text`, counts the falls again, but reads only ROBOTSTOP |
| 3. A sentence our runs contradict is published, and correcting it breaks two tests | **Confirmed** | The page says 86 mm. `numbers.json` holds 102.3 mm, 19% more. After a correction, `next(...)` finds no "does not hold" row and stops with an error. The other test then replaces words that are gone, so it plants nothing and fails |
| 4. Making the results again hides a change, for 17 sentences | **Confirmed, and wider: 21** | See below |
| 5. "Condition missing" passes | **Confirmed** | 13 rows carry it. The test asks only that the verdict equals the stored one |
| 6. The 4 mm lost its condition | **Confirmed, and wider** | WEAKOUT gives 12 to 50% of full voltage. No test checks the 4 mm on WEAKOUT either: `test_page` there looks only for a date, a last heading and "32 ms" |
| 7. Two arm hazards are unguarded on the main page | **Confirmed** | `test_joint_all.py` builds the 169 and 187 mm table and counts the 44 of 320 again, for VIRTUALJOINT only |

Confidence is high for all seven: each follows from a few lines of code.

### Why hole 4 is wider

The first review says that eight rows have a second guard, because `again.py` draws the guesses again. That is true for only four of them.

- **Four rows of shares are guarded.** `test_new_random_numbers_do_not_move_the_guesses` calls `odds()`, which draws the shares again.
- **Four rows of months are not.** The same test never calls `months()`. It only reads the saved `again.json`.
- **What slips through:** the schedule model changes and 33 months becomes 40. `test_schedule.py` fails until `results.json` and SCHEDULE are updated. `test_fresh2.py` fails until `published.py` is run. Its message does not mention `again.py`. After that, everything passes and RECOMMENDATION still says 33.

So claim 2 of the first review ("Yes, at 15 and 8 hours") should read "once, then no".

## Smaller corrections to the first review

- **Claim 7 is weaker than stated.** The 3% and 28% are stored in `checks.json`. `test_checks_come_back` works out only the "synthetic leg" again, never the two robot knee cases. An out-of-date robot knee value would mostly pass.
- **Claim 8 is weaker than stated.** `test_showdown.py` checks that the stored limit lies between 0.5 and 8 mA. It does not check the sentence "1 to 7 mA", even on SHOWDOWN.

## Holes missed

1. **Four more safety warnings have no guard on the main page.** Each could be deleted and all tests would pass.
   - "Nothing is cleared for a loaded joint" (step 4).
   - One bench test needs a helper who has used a debug probe on a motor drive (step 3).
   - "Battery: do not buy it yet", with the maker's advice of at most 8 cells for hard braking.
   - A short could draw 840 A or more and start a fire.
   - `test_first_steps.py` checks the helper and the battery advice, but on other pages. Confidence high.
2. **The cost and hours table of the seven steps is unguarded.** `test_prices_add_up` works out $298, $1,260 and the hours, then reads three other pages. A price change would leave the main page behind. Confidence high.
3. **The leg's 3% miss is not a motor-size miss.** `checks.json` names the first part to give out: "battery voltage for speed" for the 3%, and "motor heat, standing" for the 28%. The page gives one cause for both, "the motor is too small". No test compares the reason. Confidence high on the store. Medium on whether the page's remedy is wrong, because another motor could also need less voltage.
4. **The page counts on a firmware rule that cannot join our main firmware file.** WEAKOUT says the voltage rule must not go on top of `motor-and-check.patch`, because the board would then stop at start-up. RECOMMENDATION says "neither fix is ready" but gives other reasons. `test_patchreview.py` checks the maker's limit of 16 settings groups for our combined files, but none of those holds the voltage rule. Confidence high on the text, medium on "no test": I searched three test files.
5. **A missing source counts as a pass.** `same()` skips any row marked "no source in this copy". Today that can affect one row, the landing catch (159 of 160 legs). In a copy without that Revision E file, the row is not checked and nothing says so. Confidence high.
6. **Presence is not meaning.** Every sentence check asks only whether the words are somewhere on the page. A second sentence that says the opposite would pass. No cheap test fixes this, so a person must reread the page after each edit.

**What is in order today:** all 25 sentences are still on the pages, by text search. Both pages equal their last committed version. The logs of the last full check hold none for `test_fresh2`, as the first review said.

## The three tests to write first

All three are light: they read text and saved files.

### 1. Safety warnings on the main page

- **Do:** in `test_first_steps.py`, require five things in RECOMMENDATION: the reach sentence before the first table, and the four warnings of missed hole 1.
- **Plant:** remove each one in turn from a copy of the text. Each removal must fail.
- **Why first:** it is the only hole that could put a person near a powered joint or a battery fire.

### 2. The stop advice, built from the saved runs

- **Do:** count the falls with the filters that `test_robotstop.py` already uses. Build the whole sentence, with each count tied to its rule, and require it in RECOMMENDATION.
- **Expected today:** 2 of 76 for only the bad joint, 22 of 76 for the whole leg, 45 of 76 for every brake.
- **Plant:** swap 2 and 22. It must fail.

### 3. Numbers against the store, for all 25 rows

- **Do:** give each row its claimed numbers, a rounding step and a rule (equal, at most, at least). Let the program decide "does not hold", and fail on it. Fail on "no source" too, unless the copy is known to lack the file.
- **Also:** compare the months in `again.py` with `results.json`, so that the two cannot drift apart.
- **Plant:** change one stored distance by 20% and one month count from 33 to 40, make `numbers.json` again, and require both to fail.
- **Expect one real failure at once:** 86 against 102.3 mm. Correct WHERE-CUSTOM, and give the two planted tests of hole 3 a made-up row in the same change.

**Difference from the first review:** it puts "no known falsehood stays published" in its first three. I put the number check there instead, because it finds that falsehood and also the next one.

## What this does not show

- Whether any simulation is right, or whether the tests pass today.
- Holes in the topic tests, beyond the parts these claims use.
- That no other program checks these pages. I searched the Python files, scripts and make files of the project folders for both page names, and the tests for whole-folder reads.
