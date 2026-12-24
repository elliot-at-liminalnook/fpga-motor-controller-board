# Do the tests guard the recommendation?

**Partly. The tests protect the topic pages well and the two pages people read first poorly.** Of the 8 most important claims, 2 are well guarded, 3 are guarded in part and 3 have no guard on the page itself. One sentence that our own stored runs contradict is still published, and the tests make it awkward to correct.

Read on 2026-12-23. Nothing was run. This review reads test code, so it says what a test would do, not what it did. Every number is our simulation or estimate.

Pages: [RECOMMENDATION](../../RECOMMENDATION.md), [WHERE-CUSTOM](../../WHERE-CUSTOM.md). All tests named here are in `independent/commercial/tests/`.

## What reads these two pages

- **`test_documents.py`** checks only their links. Its agreement checks name other pages.
- **`test_fresh2.py`** is the real guard. With `studies/fresh2/published.py` it checks that 25 fixed sentences are still on the pages, and that the stored values behind them have not moved.
- No other test was found. Method: a search of the test folder for both file names, for whole-folder reads, and for `published`.

**The guard has a gap in the middle.** A person typed each verdict ("holds", "condition missing"). `work()` looks for the sentence and reads the stored value, but never compares the two. When a stored value moves, the test fails once and says to run `published.py` again. That writes the new value next to the old sentence and keeps the old verdict. The test then passes.

Eight of the 25 rows have a second guard. `again.py` holds their numbers as numbers, draws the guesses again and compares. The other 17 rows do not.

## The eight claims

| Claim | Guard | Would it fail if the claim were false? | False world that slips through |
|---|---|---|---|
| 1. Bought drives are the cheapest plan in 94% of draws, 59% with free time | `test_shake`, `test_fresh2` with `again.py` | **Yes** for bought drives and Revision E | The other two rows (1% and 14%, 4% and 6%) are unguarded here. So is "if only Revision E's works, it leads with 53%". Swap the 14% and 6% and all passes |
| 2. Tested arm: 33 months against 70 | `test_schedule`, `test_fresh2` with `again.py` | **Yes**, at 15 and 8 hours a week | The 30 hour row of the page's table, and the first-joint months at 15 hours. "18 / 37" could read "18 / 73" |
| 3. Nobody within reach of a powered joint | None here. `test_first_steps` checks this sentence on 7 other pages | **No** | An edit drops the sentence from RECOMMENDATION, the page most people open first |
| 4. Stop one joint, not the whole leg: 2, 22 and 45 of 76 fell | `test_robotstop` recounts them for ROBOTSTOP only | **No**, not on this page | The page swaps 2 and 22, and so advises cutting the whole leg. ROBOTSTOP stays right and all passes |
| 5. A weak wrong voltage does not decide it: 960 of 960 noticed, hand within 4 mm | `test_weakout` for the count, `test_fresh2` for the sentence | **In part.** The count is guarded. The 4 mm is not in the 25 sentences | The extra distance becomes 40 mm in a new run. The count stays 960 and the page still says 4 mm |
| 6. A frozen drive while lowering: 71 to 106 mm with a 24 to 32 ms brake | `test_fresh2`, one of the 17 rows without a number check | **Once**, then no | New runs give 140 mm. Somebody regenerates as told. The page still says 106 and the verdict stays |
| 7. The leg motor is too small: short by 3% in a fast crouch, 28% in a held half crouch | `test_legratio` checks that the held crouch fails on a bad day | **In part**: only that the held crouch fails in the easier case, where the motor carries the load but not the gear friction (-7%). Neither published figure is checked | The held crouch misses by 2%, not 28%. The topic table prints only "fails", so nothing changes |
| 8. Fingertip is open: a tie only up to about 1 to 7 mA of extra slow noise, and nobody has measured it | `test_showdown` guards the limit on its own page. `test_documents` checks "c1 noise is unmeasured" on six pages, not these | **No**, not on this page | The page says "1 to 17 mA", or says the c1 is quiet. A reader then skips the cheap noise test |

**The stored values behind claim 7 agree with the page today:** -0.031 and -0.279, both at 15:1 on a bad day (`studies/legratio/checks.json`, "bad day, pays all"). The page does not say "on a bad day". Expected conditions pass, with 6% and 3% to spare.

## Holes, worst first

1. **The reach warning can vanish from the main page.** Harm: a person near a powered joint. Evidence: `PAGES` in `test_first_steps.py` leaves out RECOMMENDATION. Confidence high, code reading.
2. **The stop advice can be reversed on the main page.** It is the page's most consequential design rule, and its three counts are guarded only on ROBOTSTOP. Confidence high.
3. **A sentence our own runs contradict is published, and correcting it breaks two tests.** WHERE-CUSTOM says the joint turned up to 86 mm further on moteus. The store holds 102.3 mm, once in 960 runs. `published.py` already marks it "does not hold", and the test passes in that state.
   - `test_planted_errors_in_the_verdicts_are_caught` looks for a row marked "does not hold". Correct the only one and the search finds nothing, so the test stops with an error.
   - `test_an_edited_page_stops_the_tests` plants its error by replacing the words "86 mm further along". Once those words are gone it plants nothing and fails.
   - Confidence high, code reading.
4. **Regenerating hides a changed result** for 17 of the 25 sentences, as described above. These include most of the distances. Confidence high.
5. **"Condition missing" counts as a pass.** 13 of the 25 sentences carry that verdict, for example a distance given without its brake time. The test keeps the list stable. It does not make it shorter. Confidence high.
6. **The 4 mm has lost its condition.** [WEAKOUT](../../topics/WEAKOUT.md) gives it for outputs of 12 to 50% of full voltage, and for distance off the path. RECOMMENDATION puts it beside "all 960 faults", which run from 5 to 100%. Confidence high.
7. **Two arm hazards on the main page have no guard there:** the hand up to 169 and 187 mm off its path with no guard acting, and 44 of 320 runs within 25 mm at top speed. `test_joint_all` guards VIRTUALJOINT, and the numbers agree today. Confidence high.

**The last full check on disk is older than the page.** Its logs are from 2026-12-22, about 15:20, and hold none for `test_fresh2`. RECOMMENDATION was last saved on 2026-12-23 at 16:29. Somebody may have run single tests since. The files do not show it.

## Tests to add, in words

1. **Reach warning.** Add RECOMMENDATION to `PAGES` in `test_first_steps.py`, and require the sentence before the first table. Plant: remove the sentence from a copy. It must fail.
2. **Stop advice.** Count the falls from the stored ROBOTSTOP runs for the three rules. Build the sentence from those counts and require it in RECOMMENDATION. Also require 2 to be the count beside "only the bad joint". Plant: swap 2 and 22.
3. **Numbers, not only sentences.** Give each of the 25 rows the numbers it claims, a rounding step and a rule: equal, at most or at least. Let the program work out "does not hold". A person may still add "condition missing". Plant: change one stored distance by 20%, regenerate, and require a failure.
4. **No known falsehood stays published.** Fail while any row says "does not hold". First change the two planted tests to use a made-up row, so that they no longer need a real error on the page. Then correct 86 to 102.
5. **Conditions.** Allow a "condition missing" row only if a list names it with a reason. Fail when the list grows. Aim for an empty list.
6. **Rows to add to the 25:** the revised finger board and changed copy shares, the 30 hour months and the 15 hour first joint, "within 4 mm" with its 12 to 50%, the leg's 3% and 28% with "bad day", 169 and 187 mm, and 44 of 320.
7. **Fingertip.** Add both pages to the "c1 noise is unmeasured" check, with a wording that fits them. Require the 1 to 7 mA from the stored SHOWDOWN curve.

All seven are light: they read stored files and text. Do 1, 2 and 4 first.

## What this does not show

- Whether any simulation is right. A page can match its store and both can be wrong.
- Whether the tests pass today. None was run.
- The quality of the topic tests beyond the parts these eight claims need.
