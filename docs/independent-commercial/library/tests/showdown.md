# Test review: the tests catch old mistakes well, but five headline claims could be wrong and still pass

Reviewed 2026-12-23. Pages: [SHOWDOWN](../../topics/SHOWDOWN.md) and [SHAKE](../../topics/SHAKE.md). Tests: [test_showdown.py](../../../../independent/commercial/tests/test_showdown.py) and [test_shake.py](../../../../independent/commercial/tests/test_shake.py).

**Nothing was run.** This is code reading plus sums by hand. "Would pass" means passing by our reading. Every project number here is our simulation or estimate.

## Verdict

- **We found no wrong headline number.** The holes below are in the tests. They are not proof of an error.
- **SHOWDOWN: the noise test is looser than the result it protects.** It accepts a 20% error in the size of slow noise. The headline margin is only 1 to 7 mA on limits of up to 27 mA, so a 20% error can erase it.
- **SHAKE: the dollar averages are never worked out again.** Tests recompute the shares, not the $145,000 or the "cheapest on average" plan. A recorded change moved the average by $21,900 and the shares by at most 0.4 points.
- **Both pages: tables are guarded, sentences mostly are not.** A test compares each marked table with the stored results. Few sentences are compared with anything.
- **Strong points to keep:** hand sums, planted faults, separate random streams for search and score, exact replay of the first published shares, and a second program that prices whole draws.

## Terms

- **Replay:** run one stored case again and demand the same answer. It catches later changes, not a mistake that was there when the result was stored.
- **False world:** a planted bug or changed number that makes the claim false.
- **Stored result:** a JSON file written by an earlier long run. Most tests read it and do not repeat the run.
- **Slow noise:** current-reading error that wanders below about 100 Hz. **Fast noise:** a new error at every reading.

## The eight claims

| # | Claim | Guarded by | Would it fail if the claim were false? | False world that slips through |
|---|---|---|---|---|
| 1 | SHOWDOWN: the fingers tie while moteus has at most 1 to 7 mA more slow noise | `test_headline`, `test_corrected_findings`, `test_noise_by_hand`, two replays | **Partly.** It fails if the stored passes change. It does not fail if the noise was mis-sized from the start | moteus slow noise is really 20% weaker or stronger than its label. The hand test allows ±20% |
| 2 | SHOWDOWN: the cheap simulator can stand in for the full switched one | `test_matches_full_bench` | **Only for fast noise with a constant force request.** 2 of 12 stored pairs are run again | An error that appears only with slow noise, or only when the force loop is closed |
| 3 | SHOWDOWN: late commands cost at most 2 points after a new search | `test_corrected_findings`, `test_scores_use_the_final_settings`, `test_late_commands_by_hand` | **Partly.** Timing is well tested. The size is only required to stay above -5 at the low end of the interval | The new settings lose 3.5 points. The table updates, "at most 2" stays, all pass |
| 4 | SHOWDOWN: at equal milliamps moteus is not worse, except with fast noise, a 1 ms loop and a bare wall | `test_headline` checks one 0.25 ms case per test set. The table is checked as text | **No, for the sentence.** The exception (-6.4 points) is not named in any assertion | Delete the exception from the summary. This is the mistake corrected on 2026-12-23, and it has no test |
| 5 | SHAKE: a bought drive wins 94% of draws and costs $145,000 on average | `test_results_repeat_with_other_draws`, `test_one_whole_draw_by_hand`, `test_numbers_in_the_text` | **Share: yes, to 1.2 points. Dollars: no.** The text is compared with the stored file only | Change the cost inputs and their hand sums, and forget to write `results.json` again |
| 6 | SHAKE: with free design time the bought drive leads by little (59%, about $900) | The same table test. `test_weakout_credit.py` recomputes the free-time shares to 2 points | **Share: yes. Lead and cheapest plan: no** | Leave out the per-robot board price of the revised finger board. That removes $502 of the $897 lead |
| 7 | SHAKE: no single guess makes another plan cheaper on average | Nothing asserts it. `report.py` works out the list `flips_as_drawn`, and no test reads it | **No** | One of 110 moves changes the plan. The list fills, the sentence stays |
| 8 | SHAKE: a wrong output at 30% of full voltage moves the hand 128 mm (moteus) and 134 mm (Revision E), so 83 to 85% of legs go too far | `test_travel_against_currentcheck` reads the stored rows. `test_currentcheck.py` runs shares of 0.2 and 1.0 again | **Partly.** A copying error fails. A wrong stored 30% row does not. "83 to 85%" is in no test | The 30% rows came from an older build. No test we found runs one again |

Evidence type: code reading. Confidence: high for claims 4, 5 and 7, where we read both whole test files and the report code. Medium for 1, 2, 3, 6 and 8, because a test elsewhere may help. We searched the test folder by name for the stored files, not every test line by line.

## Holes, most harmful first

### 1. The slow-noise check is wider than the headline

**Finding.** `test_noise_by_hand` accepts a measured-to-expected ratio from 0.8 to 1.2 for slow noise. A ratio r means that a labelled limit L is really r × L. Limits are the "tie no longer shown above" column of the page. Revision E is at 2.9, 10.2 and 22.9 mA.

| Test set | Page: moteus limit against Revision E, mA | Page margin, mA | Margin if r = 0.8 | Margin if r = 1.2 |
|---|---|---:|---:|---:|
| five objects | 8 against 2.9 | 5.1 | 3.5 | 6.7 |
| five objects | 13 against 10.2 | 2.8 | 0.2 | 5.4 |
| five objects | 27 against 22.9 | 4.1 | **-1.3** | 9.5 |
| bare wall | 6 against 2.9 | 3.1 | 1.9 | 4.3 |
| bare wall | 11 against 10.2 | 0.8 | **-1.4** | 3.0 |
| bare wall | 26 against 22.9 | 3.1 | **-2.1** | 8.3 |

- **In three of six rows the margin could be negative and the test would still pass.** Example: 27 × 0.8 - 22.9 = -1.3 mA.
- This assumes that only the moteus side is off. An equal error on both drives mostly cancels.
- We read the noise code in `loop.cpp` and saw no size error. The hole is the tolerance.
- **The fast-noise check is looser still, ±45%.** The labelled 43 mA limit could then be 24 to 62 mA.

**The tolerance need not be this wide.** The noise forgets itself in 1 / (2π × 100 Hz) = 1.6 ms. Over the 1.4 s window its variance is known to √(2 × 0.0016 / 1.4) = 4.8%. Its RMS is known to half of that, 2.4%. The mean of three units is good to about 1.4%.

The hand sum also leaves out a known loss. A 1,000 Hz current loop keeps √(1000 / 1100) = 0.953 of 100 Hz noise.

### 2. Slow noise was never tried in the full switched simulator

**Finding.** `bridge.pair` compares the simulators with fast noise and a constant force request. Its settings switch the force correction off. The full simulator's own noise input is `noise_codes`, a fast one. We found no slow-noise input in `bench/`.

**Why it matters.** The headline is about slow noise with the force loop closed. That exact combination rests on the cheap simulator alone.

**The page can mislead here.** It says the tie "held in a harder check". That check, in [FRESH](../../topics/FRESH.md), used small assumed noise on both drives. It supports the tie at small noise, not the 1 to 7 mA limit.

### 3. SHAKE's dollars can go stale without a failure

**Finding.** Three facts combine:

1. `test_results_repeat_with_other_draws` recomputes shares for paid time only, to 1.2 points.
2. `test_numbers_in_the_text` compares the page's dollars with `results.json`, not with the model.
3. `results.json` stores no fingerprint of the inputs or the program that made it.

**The page's own history shows the size.** Step 10 added the second stop board and the slower brake:

| | Before step 10 | After | Would a test notice the old value? |
|---|---:|---:|---|
| Stock share, paid time | 94.07% | 94.02% | No, 0.05 points |
| Revision E share, free time | 21.04% | 21.22% | No, 0.2 points |
| Stock average cost, paid time | $122,660 | $144,588 | **No test looks** |

A missing step name would stop the table code. A changed value inside a step would not.

**The same hole sits one level down.** `extract.py` has a `check()` that lists source studies changed since they were copied. No test calls it. New SHOWDOWN results would leave SHAKE's finger curve old, with all tests passing.

### 4. "Cheapest on average" is asserted nowhere

**Finding.** The paid-time sentence is true in the stored file. The closest of the 110 moves is an hour worth $0, where stock still leads by $9,711. No test states this.

**With free time the lead is $897 on $89,211, or 1.0%.** One pricing slip can use up most of it:

- The per-robot price of own boards averages (300 + 1,221 + 3,000) / 3 = $1,507.
- One joint class pays a third, $502.
- Dropping it for the revised finger board cuts the lead against a plan that uses that board to $897 - $502 = $395.
- The second program, `by_hand.py`, covers stock everywhere and Revision E everywhere. It covers no mixed plan, revised finger board or changed copy.
- The replay of the old published shares would not see it either, because the old rules charged that board nothing.

**`by_hand.py` is also less independent than the page says.** The test hands it three fitted items from the model: the finger curves, the brake curve and the arm's share. An error in a fit reaches both programs. The separate fit tests cover part of this.

### 5. The 30% fault rests on one machine, and no test runs it again

**Finding.** Machine 2407, lowering its load, sets both worst cases: 128.1 mm on moteus and 133.9 mm on Revision E. The next worst runs are 123.3 and 119.6 mm. **Without that one machine the order of the two drives reverses.**

The test pins the maximum exactly, so it guards the copy and not the meaning. The page rightly calls neither drive better here. It also admits that 60 machines cannot give the true worst case.

**A second gap:** SHAKE's likely brake takes 28 ms, but the weak-output runs used 20 ms. The stretch to other brake times was compared with runs of a full-voltage fault, within 13%. This study's tests do not compare it with a weak output.

### 6. The gain from a faster force loop rests on an untested noise rule

**Finding.** `show.params` sets fingertip-sensor noise to 2 mN / √(loop time in ms). That is 2 mN at 1 ms and 4 mN at 0.25 ms. The rule is reasonable, because a faster loop averages less.

No test checks it. If the noise had stayed at 2 mN, the 0.25 ms rows would look too good, and the advice for a loop near 0.25 ms rests on those rows. The replays would agree with the mistake.

### 7. Small: a hand calculation whose words and numbers disagree

`test_finger_on_a_stock_drive_by_hand` explains the fast part as 28.8 mA, worth 2.96 slow, together 6.57 mA. The assertion below it uses 3.83, which gives √(5.87² + 3.83²) = 7.01 mA.

The words remove the noise shared by all three phases from the fast part too. The model removes it from the slow part only: 37.9 × 0.980 / 9.70 = 3.83. **The code follows `params.csv`, so the explanation is what is out of date.** The page's advice to remove the shared part first matches the words, not the model.

## Tests to add

Each needs a planted fault that makes it fail. "Light" means stored files or seconds of arithmetic. "Heavy" means running the finger or joint simulation.

1. **Slow noise to 5% (heavy, short).** In `test_noise_by_hand`, multiply the slow hand value by √(1000 / 1100) for moteus and √(1100 / 1200) for Revision E. Accept ±5%, averaged over the same three units. If a correct run cannot meet this, explain the gap by hand before widening it. Plant: scale the slow noise by 1.15 and require a failure. Do the same for fast noise with ±15%.
2. **Dollars from the model (light, about as long as the existing replay of published shares).** Draw the full 100,000 with the stored seed. Recompute the paid and free cases. Require the same shares, average costs, cheapest plan and lead as `cases.base`, to 9 decimals. Plant: change one stop-board price by 10% and require a failure.
3. **Fingerprints (light).** Store SHA-256 hashes of `params.csv`, `data.json`, `model.py` and `study.py` in `results.json`, and compare them in a test. In the same test require `extract.check()` to return an empty list. Plant: a changed copy of one source must be named.
4. **The sentence "no single guess" (light).** Require `flips_as_drawn` to be empty while the page says "As drawn, none". Recompute the closest move, an hour worth $0, and require stock to lead. Plant: a stored move with another cheapest plan.
5. **The exception at equal milliamps (light).** From the stored passes, collect every equal-milliamp row whose verdict is "Revision E better". Require exactly one: bare wall, 1 ms, fast. Require the summary and the section heading to name an exception while that list is not empty. Plant: the old wording.
6. **SHOWDOWN's summary numbers (light).** Rebuild these from stored passes and look for them in the opening paragraphs: 1 to 7 mA, 6 to 8, 11 to 13, 26 to 27, "up to 8", "15" and "at most 2". For late commands, require the average loss after the new search to be 2.0 points or less in every searched row. Plant: a loss of 3.5.
7. **The 30% case (heavy, two joint runs).** Run machine 2407 at 8:1, share 0.3, for "as sold" and "Revision E". Require 128.1 and 133.9 mm within 0.1 mm. Also require "83 to 85%" to match the stored leg shares, now 82.7 to 84.5%. Plant: a stored row changed by 5 mm.
8. **Sensor noise against loop time (heavy, short).** Use the direct force law with a constant request and `tki` = 30. Each update moves the request by `tki` × loop time × noise. By hand that is 60 µN RMS at 1 ms and 30 µN at 0.25 ms. Without the rule the second would be 15 µN. Accept ±10%.
9. **A mixed plan by hand (light).** Extend `by_hand.py` to a revised finger board with changed copies on arm and leg. Compare eight draws to the dollar. Plant: leave out the board price of the finger class.

## Experiment cards

**Card A. Does the slow-noise limit survive in the full switched simulator?**

- **Question:** With 0.25 ms force control, does moteus still tie at 6 mA of slow noise and lose at 15 mA?
- **Why it matters:** This limit decides the fingertip advice, and only the cheap simulator supports it.
- **Method:** Add a slow-noise input to the full simulator and check its size by hand first. Run the one-gram and staircase jobs on the bare wall with the stored settings. Use the same fingers for both simulators and both drives, with Revision E at 3 mA.
- **Expected by hand:** Slow noise passes the current loop almost whole, 0.95 of it. So both simulators should agree within a few points. The cheap one gives about -3 to -6 points at 6 mA and -63 to -68 at 15 mA on these jobs.
- **Would change our minds:** A limit that moves by more than 2 mA.
- **Load:** heavy. **Priority:** high.

**Card B. How far does the hand go at 30% of full voltage with a 28 ms brake?**

- **Question:** Does SHAKE's stretch from 20 to 28 ms hold for a weak wrong output?
- **Why it matters:** It sets the 83 to 85% of legs that go too far.
- **Method:** Repeat the 60 heavy joints at 8:1 with a 28 ms brake. Then repeat at 15:1, the ratio now recommended.
- **Expected by hand, 8:1:** The fitted healthy stop is 35.5 mm at 20 ms and 62.6 mm at 28 ms. The fault adds 128.1 - 35.5 = 92.6 mm, stretched by 1.029 to 95.3. Total: about 158 mm.
- **Would change our minds:** A worst case outside 137 to 179 mm, which is ±13%.
- **Cheaper first step:** [WEAKOUT](../../topics/WEAKOUT.md) already has 12 machines at 8:1 with a 24 ms brake, worst 110 mm with the check. They are other machines, so this is only a rough comparison.
- **Load:** heavy. **Priority:** medium, because a 15:1 rerun matters more than a better 8:1 figure.

## What this review does not cover

- Whether the judged ranges in `params.csv` are sensible. No test can show that, and the page says so.
- Whether the tests pass today. We did not run them.
- The source studies' own tests, apart from the 30% rows and the free-time shares.
- Real hardware. No test here can show how noisy a real c1 is.
