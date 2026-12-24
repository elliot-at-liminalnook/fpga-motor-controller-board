**Status: ready after a named decision.** The edits now apply as written. The owner still has to accept a stricter pass rule (section 5). The brake-time page itself stays **not approved for use**.

# Win 18: judge brake timing by its spread, not by ten passes

**Keep the ten cold closings, but add one sum: the mean plus 4.0 standard deviations must be 23 ms or less. The main edit is one page, `procedures/brake-time.md`. No code and no simulated number changes.**

*2026-12-23, corrected the same day after an attack. Proposal only: no other file was changed. Nothing was run, built or measured. Item 18 of [EASY-WINS](../EASY-WINS.md), rule 51 of the [FIELD-GUIDE](../FIELD-GUIDE.md).*

**Words.** *Click:* the brake's plate landing. *Standard deviation (s):* the usual size of the scatter around the mean. *Bound:* here, mean + k × s. *k:* a multiplier that is larger when there are fewer readings.

## 1. The change and why

**Judge the fast closing by its bound as well as by its longest click.**

- **Today:** ten clicks of 23 ms or less, within 3 ms of each other, pass. Counting passes alone still allows up to 1 − 0.05^(1/10) = 26 % late closings.
- **New:** the ten times also give a mean and a spread. If the bound fits, at least 99 % of closings fit, at 95 % confidence. That holds only for bell-shaped times, on this brake, in this condition.
- **Cost:** three spreadsheet lines. No extra closings.

| Number | Evidence | Confidence |
|---|---|---|
| Exact k: 3.981 for ten, 3.295 for twenty | Handbook CMH-17-1G, as printed in the [cmstatr validation page](https://cran.r-project.org/web/packages/cmstatr/vignettes/cmstatr_Validation.html), section 7.2 (99 % coverage, 95 % confidence). We did not open the handbook itself. It uses the factor for a lower limit; for bell-shaped data the upper limit has the same one | High |
| The same by hand: 3.94 and 3.27 | Formula in [NIST 7.2.6.3](https://www.itl.nist.gov/div898/handbook/prc/section2/prc263.htm). NIST warns about ten or fewer readings. Here it is 1.0 % and 0.8 % low | High, a cross-check |
| A small brake may scatter by about 1 ms | Another brake: 15 ± 1 ms, three samples, ten runs each, reported in [prior-13](../prior-13.md), finding 5. Not reopened here. Our page does not say whether "± 1" is a standard deviation | Low for our brake |

So **4.0 and 3.3 are the exact factors, rounded up.**

**The hand sums.** With 2.326 for 99 % and 1.645 for 95 %:

- Ten: a = 1 − 2.706 / 18 = 0.850; b = 5.412 − 0.271 = 5.141; k = (2.326 + √(5.412 − 4.368)) / 0.850 = **3.94**.
- Twenty: a = 1 − 2.706 / 38 = 0.929; b = 5.412 − 0.135 = 5.277; k = (2.326 + √(5.412 − 4.901)) / 0.929 = **3.27**.

**How much scatter is allowed?** At the expected mean of 19 ms: (23 − 19) / 4.0 = **1.0 ms** with ten, 1.2 ms with twenty. The borrowed 1 ms would sit right on that edge.

## 2. Every place to edit

Find each place by its text; line numbers may move. Each old text in part A was found in the page on 2026-12-23.

### A. `docs/independent-commercial/library/procedures/brake-time.md` (the real change)

**A1, line 5, two replacements.**
Old: `If every fast closing clicks within 23 ms, the test found nothing against`
New: `If every fast closing clicks within 23 ms, and the mean plus 4.0 standard deviations is also within 23 ms, the test found nothing against`
Old: `In between, a click cannot decide.`
New: `In every other case, the clicks cannot decide.`

**A2, line 24, results table.** Insert below the row that starts `| Fast circuit fails |`. The table has no row for "cannot tell" today:

```
| Fast circuit "cannot tell" | Do not call it a pass. Rerun the joint with the larger number from the rule under "Pass, fail, cannot tell" |
```

**A3, line 164.** Old: `Keep the odd ones too.`
New: `Keep the odd ones too. **Ten is fixed now:** do not add closings after seeing the result. The only extra cycle allowed replaces a "bounce" (see "Reading a trace").`

**A4, line 176.** Old: `Ten cycles, one a minute: about 55 s on, 5 s off.`
New: `Ten cycles, one a minute: about 55 s on, 5 s off. Ten is fixed here too.`

**A5, line 245.** Old: `| Longest − shortest | | | | | | |`
New (the old row plus three; only the two fast columns are filled in):

```
| Longest − shortest | | | | | | |
| Mean | – | | – | – | | – |
| Standard deviation s | – | | – | – | | – |
| **Bound: mean + 4.0 × s** | – | | – | – | | – |
```

**A6, line 250.** Old: `Save every trace under its number.`
New: `Save every trace under its number. Write times to 0.1 ms: whole milliseconds can hide the spread. In a spreadsheet use STDEV.S. STDEV.P reads 5 % low for ten values.`

**A7, line 254.** Old: `Judge the **longest** of the ten, not the mean.`
New: `Judge the **longest** of the ten, never the mean alone. For the fast closing, judge the **bound** too. Judge cold and warm separately and never pool them. **Work out a bound only from ten clear clicks.** If one is missing, or is "cannot tell" because of noise or a wrong time zero, there is no bound and the set cannot pass.`

**A8, line 258.** Keep this row and insert one below it. Find: `| Closing click, fast | 23 ms or less |`
New row:

```
| Bound, fast: mean + 4.0 × s | 23 ms or less | over 23 ms, or no bound | – |
```

The bound alone never fails a brake. It is a forecast; a click after 28 ms is a fact.

**A9, line 269.** Old: `- The spread limits are our own choice.`
New:

```
- The limits on longest − shortest are our own choice.
- **Why 4.0:** for ten readings it covers 99 % of closings at 95 % confidence, if the times are bell-shaped. The exact factor is 3.981 ([table, section 7.2](https://cran.r-project.org/web/packages/cmstatr/vignettes/cmstatr_Validation.html)). For twenty readings, fixed beforehand, use 3.3. At a mean of 19 ms, s may be at most 1.0 ms.
```

**A10, line 271.** Old: `Use the longest click + 8 ms in the simulation, and measure torque`
New: `Take the longest click or the bound, whichever is larger, from the worse of cold and warm. Use that + 1 + 8 ms in the simulation. Do the same after a fail. A set with a missing or unclear click gives no number. Also measure torque`

The rest of the old sentence stays. The added 1 ms is the reading error. Line 265 already counts it (23 + 1 + 8 = 32), but line 271 left it out.

**A11, line 272.** Old: `Up to 26 % of closings could still be late (95 % confidence: 1 − 0.05^(1/10)).`
New: `Counting passes alone, up to 26 % could still be late (95 % confidence: 1 − 0.05^(1/10)). The bound says more, but only if the times are bell-shaped. It cannot foresee a brake that sticks once and does not close.`

**A12, line 342, sources table.** Insert below the row that starts `| [bench report](../bench/REPORT.md), card B`:

```
| [cmstatr validation page](https://cran.r-project.org/web/packages/cmstatr/vignettes/cmstatr_Validation.html), section 7.2, and [NIST 7.2.6.3](https://www.itl.nist.gov/div898/handbook/prc/section2/prc263.htm) | The multiplier 4.0 for ten readings. Strong as statistics, medium for brakes |
```

**A13, just above the heading `## What a second person must check`.** Insert, so that nobody thinks the safety review saw this rule:

```
**Added later, not seen by the safety review:** the bound (mean + 4.0 standard deviations), the fixed count of ten, and the added 1 ms in the "cannot tell" rule. They change only how results are judged, not any step at the bench.
```

### B. Pages that would otherwise disagree

| File and line | Old text | New text |
|---|---|---|
| `library/guide/testing.md:3` | `time 20 brake closings instead of 10` | `judge ten brake closings by their spread` |
| `library/guide/testing.md:45` | `Time 20 stops and use their spread;` | `Time at least ten stops and use their spread;` |
| `library/guide/testing.md:47` | `mean + 3.3 standard deviations must be inside the limit.` | `mean + 4.0 standard deviations (ten stops) or + 3.3 (twenty) must be inside the limit. Fix the number of stops beforehand.` |
| `library/guide/testing.md:51` | `(our hand sum: 3.27)` | `(our hand sums: 3.94 for ten, 3.27 for twenty; [exact](https://cran.r-project.org/web/packages/cmstatr/vignettes/cmstatr_Validation.html): 3.981 and 3.295)` |
| `library/guide/testing.md:53` | `**OUR STATUS: partly missed.** [brake-time]` and the rest of that line | `**OUR STATUS: followed on paper.** [brake-time](../procedures/brake-time.md) judges ten fast closings by mean + 4.0 standard deviations. Not approved for use, never carried out.` |
| `library/guide/testing.md:54` | the whole line starting `- **Smallest fix:** 20 fast closings` | `- **Smallest fix:** done in the text. At the expected 19 ms, the standard deviation may be at most (23 - 19) / 4.0 = 1.0 ms.` |
| `library/guide/FIELD-GUIDE.md:457` | `partly followed.** We time ten closings but do not use their spread.` | `followed on paper.** The procedure judges ten closings by their spread; not approved, never carried out.` |
| `library/guide/ALREADY-KNOWN.md:25` | `Shrink: 10 cool clicks per brake` | `Shrink: 10 cool clicks per brake, judged by mean + 4.0 standard deviations` |
| `library/guide/prior-13.md:134` | `Ten good closings still allow up to 26 % late ones` | `Counted as passes only, ten good closings still allow up to 26 % late ones` |
| `library/QUEUE.md:108` | `Ten closings cool, ten warm` | `Ten closings cool, ten warm, each set also judged by its spread` |

All these paths start with `docs/independent-commercial/`. Change the status lines only after part A is in. The testing.md texts `**OUR STATUS: partly missed.**` and `**Smallest fix:**` occur in other rules too, so match the longer text.

### C. Checked and left alone

- **`library/bench/unknowns.md:230`** (20 closings) and **`library/bench/REPORT.md:98`** are earlier cards. They plan a test and do not claim what ten passes prove.
- **`library/guesses/stops.md:217`**, **`library/reality/`** and **`library/followup/learned-lessons.md:29`** ask for ten cool and ten warm. That agrees.
- **`library/specs/small-stop-board.md:97`** (3 brakes, 30 closings each) and **`library/guesses/rank.md:244`** (30 each) are other tests. Neither uses this sum.
- **The QUEUE row names our own clamp circuit** and expects 19 to 27 ms. This page's 23 ms limit belongs to the maker's module. So the new QUEUE text names the spread and no limit.
- **`brake-time-REVIEW.md:87`, `testing-CHALLENGE.md`, `CHECK-USE.md`, `CHECK-SOURCES.md`** are records of past reviews. Their 26 % and 3.27 stay right.
- **`topics/BENCHDAY.md:39`** closes the brake twice while turning. Two readings are far too few for this sum. Do not use 4.0 there.
- **The 24 to 32 ms in the main pages and the model** stay. Only a measurement can change them. Several library pages already say that 32 ms is an expected range, not a limit, and ask for a 45 ms stress case. A pass here does not remove that case.
- **An older disagreement stays open.** ALREADY-KNOWN and prior-13 drop the warm runs; brake-time still has them. prior-13 also uses 34 ms as the slow end, not 32. This change works either way.

**Tests and locked predictions:** a search of the Python, shell and Make files in the joint, studies, tools and site folders found none that names the brake-time procedure or these guide pages. The first author also found no program that judges the procedure. No locked prediction holds the 23 ms or ten-pass rule in the pages searched.

## 3. The check to do first

There is no code to change, so the "failing test" is a paper one. Judge these made-up sets with the old rules, then with the new. **Set 2 must change its verdict.** Not run; worked by hand.

| Set of ten fast clicks (ms) | Mean | s | Bound | Old verdict | New verdict |
|---|---:|---:|---:|---|---|
| 1. Two of 18, six of 19, two of 20 | 19.0 | √(4 / 9) = 0.67 | 21.7 | Pass | Pass |
| **2. Five of 20, five of 23** | 21.5 | √(22.5 / 9) = 1.58 | **27.8** | **Pass** (longest 23, range 3) | **Cannot tell** |
| 3. Nine of 19, one of 29 | 20.0 | √(90 / 9) = 3.16 | 32.6 | Fail | Fail, by the 29 and the range of 10 |
| 4. Nine of 19, one not seen | – | – | none | Fail | Fail, until a longer recording shows the click |

Set 2 is not bell-shaped, so its bound is only a warning. That is the right result: two groups of times deserve a question, not a pass. By A10, the simulation would then use 27.8 + 1 + 8 = 36.8 ms.

If somebody later writes a small program for this table, these four sets are its first test:

```
# sketch, not run
def verdict(ms):                      # ten times; None = no click seen
    assert len(ms) == 10              # 4.0 belongs to ten readings
    if None in ms or max(ms) > 28: return 'fail'
    if min(ms) < 14: return 'cannot tell'   # noise or wrong time zero
    bound = mean(ms) + 4.0 * stdev(ms)      # stdev divides by n - 1
    return 'pass' if max(ms) <= 23 and bound <= 23 else 'cannot tell'
```

It covers only the fast-click rows. The other rows of the page still apply: the range, the module delay, and a click near "current gone".

**A useful by-product, for ten only.** In a set of ten, no value can lie more than 9 / √10 = 2.85 standard deviations above the mean. So a bound inside 23 ms means that the longest click is inside too. With twenty this fails: 19 / √20 = 4.25 is more than 3.3. The longest click stays on the page in any case, because it separates "cannot tell" from "fail".

## 4. What could go wrong, and how to undo it

- **A good brake may come out "cannot tell".** At a mean of 19 ms and a true scatter of 1.0 ms, the bound alone passes about half the time (our estimate, 54 %). The old 3 ms range row already stops about as many such brakes. "Cannot tell" is not a fault: the page then uses the larger number in the simulation.
- **Somebody adds ten closings after a poor result.** Choosing the number after seeing the data makes a pass too easy. Edits A3 and A4 forbid it.
- **The first closing after a night's rest is not in the ten.** Steps 9 to 13 close the brake about ten times before the timed runs. If a rested brake is slower once, neither the old rule nor the new one sees it. Step 13 records one early closing; the page does not judge it. This needs its own change, so it is not in this edit.
- **Reading error is counted partly twice,** once in s and once in the 23 ms limit. That errs on the careful side.
- **An error that is the same every time does not show in s.** Example: a wrong time zero. The 1 ms inside the limit covers only a small one.
- **99 % sounds like a safety figure.** It is not one. It speaks of one brake on one day, and of the click, not the grip.
- **Can it make the joint less safe?** Not by the rule itself: it can turn a pass into "cannot tell", never the reverse. The number passed to the simulation can only stay equal or grow. The remaining risk is too much trust in a pass.
- **Undo:** restore the old lines from Git. No program, drawing or simulated result depends on them. If readings were already taken, keep them; the old rule can be applied to the same ten times.

## 5. The owner's decision

**May the brake-time page use ten closings with the 4.0 rule, accepting that a good brake may often come out "cannot tell" if it scatters by 1 ms?** Yes / no.

Our advice is yes. If no, fix twenty closings and 3.3 beforehand. That takes about 10 minutes more per set at one closing a minute, and allows 1.2 ms of scatter instead of 1.0.

## 6. What stays unproven until hardware

- The real mean and scatter of this brake with this switching module. Both are sums or borrowed figures today.
- Whether the times are bell-shaped. Ten readings can show a gross problem, not prove the shape.
- The 5 to 8 ms from click to grip. Only a torque test can show it.
- Warm, worn, long-rested and other brakes. Each needs its own set.
- Our own stop board. This test uses the brake maker's module.
- A brake that never closes. No timing sum covers it; by the 3/n rule, showing under 1 % by counting needs about 300 clean closings.

## Changed after attack

1. **Exact factors found.** 3.981 and 3.295 replace the guess that the exact value for ten was "about 4.04". The rule's 4.0 and 3.3 were right.
2. **"Do not add closings" clashed with the page's own bounce rule,** which orders one replacement cycle. A3 now allows it. The warm step had no fixed count; A4 adds it.
3. **"A missing click is a fail" clashed with the page's longer-recording rule.** A7 now says that no bound exists and the set cannot pass.
4. **False early clicks could pull the mean down.** A bound now needs ten clear clicks. The sketch checks for clicks under 14 ms and for a count of ten.
5. **Line 5 and the results table had no home for "all clicks fine, bound too large".** A1 and the new A2 give it one.
6. **A10 now names the worse of cold and warm, and covers a fail too.** Before, a failed brake had only "the measured time", without the 9 ms to grip.
7. **A13 is new:** it says that the safety review did not see this rule.
8. **QUEUE text corrected.** That row uses another circuit, so the 23 ms limit must not travel with it.
9. **By-product limited to ten readings.** It is false for twenty with 3.3.
10. **Two honest limits added:** the untimed first closing after rest, and 32 ms not being a guaranteed limit.
11. **Checked and unchanged:** the 26 %, both hand sums, all four example sets, the 5 % STDEV.P error, and the quoted old texts and line numbers.
