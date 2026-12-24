# Win 9: answer three questions before any run

**Status: ready after a named decision.** The owner must say yes to a new standing rule (section 5). Edits C, D and F are corrections and can go in without it. Edits A, B and E wait for the yes.

**Add one working rule and one copyable block. Then point the job queue at the shorter jobs we already worked out. It costs $0 and about a dozen small text edits.**

**The benefit is smaller than our ranking says.** The one job that supplies most of the saved runs would have taken roughly 9 to 22 minutes of computing at the usual stored rates. The real gain is work we do not repair, write up and review.

*2026-12-23, corrected the same day by a second reader. Proposal only: no existing file was changed and nothing was run. Project numbers are simulation or estimates. Paths starting with `library/` or `topics/` are under `docs/independent-commercial/`.*

## 1. The change, and why

**Change:** before a new simulation study starts, its page states what is already known, the expected number, and the decision that could change.

**Why:**

- Our working rules already ask for a hand calculation. They do not ask the other two questions.
- Our audit found 54 of 116 results already known ([SIMULATIONS](../SIMULATIONS.md)). That is our own count, and 27 of its labels are provisional.
- Checking 15 queued jobs this way dropped one and shrank 13 ([ALREADY-KNOWN](../ALREADY-KNOWN.md)). The queue page does not mention this, so a reader would still start the long versions.

**Outside support:**

| Question | Source | What it supports | Confidence |
|---|---|---|---|
| Decision; partly the hand sum | [NASA-STD-7009B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf), 4.1.1.1, requirement M&S 40 | The requirement is to keep a record of a model's intended use. Its rationale says this includes the results expected and the decisions informed. It does not ask for a predicted number, or say "before the run" | High for the text, read directly. It is NASA's practice, not a measured benefit |
| Hand sum | [Machine Design](https://www.machinedesign.com/archive/article/21813426/estimating-fea-results), read through a page tool | An independent estimate is a sanity check on a wrong answer. The tool found no claim that it cuts the number of runs | Medium: trade article about stress and heat models |
| Already known? | None opened for this page | Our own experience only | Medium |

### How much computing does it save?

| Step | Value | Basis |
|---|---:|---|
| Runs no longer planned in job 7 | 1,232 − 61 = 1,171 | [prior-7](../prior-7.md) |
| Fast stored rate | 862 s ÷ 1,814 = 0.48 s a run | `superseded/first-level1-confirmation.json`: 1,408 fault runs and 406 healthy or overload runs |
| Slow stored rate for a full table | 1,380 s ÷ 1,232 = 1.12 s a run | `layers-moving-selection.json` |
| **Computing saved** | **556 to 1,312 s, or 9 to 22 minutes** | Estimate: it assumes the new runs take as long as the old ones |
| Slowest stored rate, a later repair run | 950 s ÷ 224 = 4.2 s a run, so about 83 minutes | `level1-confirmation.json`, "patched": 176 new rows and 48 replayed |

The files are in `independent/commercial/joint/cases/results/`. These are clock times on a shared computer, with up to four pieces at once. The program also reuses finished pieces after an interrupted run (`joint/cases/report.py`, function `small`), so a stored time can be too short.

Job 10 drops 249 whole-robot runs. I found no stored time for those, so their saving is unknown. Job 1 grew from 6 runs to 10.

## 2. Edits

Line numbers were read on 2026-12-23 at about 18:29 local time. Other sessions are editing, so search for the old text. **Copy each file before editing it:** `RULES.md` and the whole library are not in Git, so Git cannot bring back the old text.

### Edit A. The working rule (needs the owner's yes)

`independent/commercial/RULES.md`, after line 26. That line stays as it is. Find:

> Every failure found becomes a small test with a known answer. Keep negative results.

Insert this new line below it:

```markdown
- Before a new simulation study, fill in the "Before the run" block from `docs/independent-commercial/library/guide/SIMULATIONS.md`: what is already known, the expected number, and the decision that could change. Date it with `date -u`. Test suites, and reruns that check a repair, need no block, but they still need their hand calculation.
```

### Edit B. The gate itself (needs the owner's yes)

`library/guide/SIMULATIONS.md`. **Keep the heading on line 86 unchanged**, because FIELD-GUIDE links to it.

| Line | Old text | New text |
|---:|---|---|
| 88 | "Write the answers at the top of the study page **before** running." | "Write the answers near the top of the study page **before** running. When the result is known, its conclusion goes above them. Test suites, and reruns that check a repair, need no block." |
| 90 | "one paper and one other open drive or robot that you checked." | "one paper and one other open drive or robot that you checked. If you found nothing, write \"not found\" and the words you searched." |
| 96 | "The sum clears the limit by 3 times either way: do not run. *(The 3 is our judgement.)*" | "The sum clears the limit by 3 times either way: do not run. *(The 3 is our judgement.)* This never closes a question about stopping, holding or protecting a person: there, a sum may shrink the run but not replace the test." |
| 97 | "One unmeasured input decides it: measure that first." | "One unmeasured input decides it: measure that first. With no hardware yet, run the two ends and the middle of its range, and call the answer open." |

The `\"` marks in row 90 are plain quotation marks in the file.

After line 99, "run the smallest case that can decide.", insert:

````markdown

**Copy this block:**

```markdown
## Before the run
- **Known:** ...
- **Hand sum:** ...
- **Decision:** ...
- **Verdict:** ...
```

- *Known:* sources opened, or "not found" and the search words.
- *Hand sum:* the number, its unit, and the unmeasured input that moves it most.
- *Decision:* what would change, and at which result.
- *Verdict:* run, shrink, measure first, or do not run. Add the UTC date.
````

**Why the exemption:** job 1 is "mostly known", yet its ten runs are still needed to check a repair. Without it, the gate would forbid them.

**Why the safety line:** our own hand sums and simulation shared an arm that cannot exist. With a real arm, the frozen-program stop grows by hand from 98 to about 145 mm ([rule 2](../simulation.md)). A sum must not be the last word on a stop.

**Why the middle:** the worst case need not lie at an end of the range.

### Edit C. The queue

`library/QUEUE.md`.

**Line 5.** Old: "All project numbers are simulation or estimates.*" Keep it, and insert below it:

```markdown

**Read [ALREADY-KNOWN](guide/ALREADY-KNOWN.md) before starting any job.** It checked these 15 against outside sources, dropped one and shrank 13. Where the two pages differ on size or order, follow that page, also against the first line above. Every "Repair first" below still applies.
```

Without the last two sentences, a reader meets two orders. Line 3 says to run the six light jobs first, while ALREADY-KNOWN lets jobs 2 and 6 wait.

**Line 7.** Several run times are stored, not one.

- Old: "Only one run time is stored: 862 s for the full table of joint faults"
- New: "A few run times are stored, such as 862 s for the first full table of joint faults"

**Under "What this page does not show".** The same claim appears again.

- Old: "Nobody timed these jobs, except the one table above."
- New: "Nobody timed these jobs. Only some earlier joint tables have a stored time."

### Edit D. The same time claim elsewhere

| File and line | Old text | New text |
|---|---|---|
| `library/code-joint/FIXLIST.md:18` | "The one stored time is 862 s for the full fault table." | "One stored time is 862 s for the first full fault table." |
| `library/guide/SIMULATIONS.md:65` | "No run times were logged, so I rank by" | "Few run times were stored, so I rank by" |
| `library/guide/ALREADY-KNOWN.md:43` | "We give no hours, because these runs were never timed." | "Job 7 supplies 1,171 of them. Similar full tables took 0.5 to 1.1 s a run, so that is roughly 9 to 22 minutes of computing. The robot runs of job 10 were not timed." |

### Edit E. Status lines in the guide

Make these only after edits A to C are in. Before that, they would be false.

| File and line | Old text | New text |
|---|---|---|
| `library/guide/simulation.md:16` | "**OUR STATUS: missed.** An audit found" | "**OUR STATUS: partly followed.** The rule is written; no new study has used it yet. An audit found" |
| `library/guide/FIELD-GUIDE.md:59` | "Asking \"is it already known?\" is not, and 54 of 116 results were." | "Asking \"is it already known?\" is now a working rule, but no new study has used it yet. 54 of 116 earlier results were known." |
| `library/guide/FIELD-GUIDE.md:58`, at the end | "a 100 Hz filter really cut off at 248 Hz." | "a 100 Hz filter really cut off at 248 Hz. [NASA-STD-7009B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf), 4.1.1.1: a model's recorded intended use includes the results expected and the decisions informed." |

Again, `\"` means a plain quotation mark. Today `simulation.md` says "missed" and FIELD-GUIDE says "partly followed" for the same rule. This edit ends that.

### Edit F. The ranking

`library/guide/EASY-WINS.md`:

| Line | Old text | New text |
|---:|---|---|
| 46 | "Saves computer time only" | "Saves mostly work, and perhaps 9 to 22 minutes of computing" |
| 87 | "One job supplies most of it. It is runs, not hours." | "One job supplies most of it: 1,171 runs, by estimate only 9 to 22 minutes of computing. The larger gain is work not repaired, written up and reviewed." |

**The score looks too high.** Benefit 4 means "saves an expensive part, a wrong purchase or weeks", and we cannot show weeks. Benefit 3 gives 3 × 0.8 × 1 ÷ 1 = **2.4**, below items 10 to 13 and 15. I suggest correcting the score at the next full re-sort. Doing it now would renumber items that other proposals name.

### What was searched

`docs/independent-commercial` and `independent/commercial`, without vendor, build and raw data folders, for "three questions", "1,582", "862" and the run-time claims.

- `library/guide/CHECK-USE.md` lines 64 and 128 describe the earlier state. It is a dated check, so leave it.
- `library/specs/virtual-joint-two.md:303` uses 862 s ÷ 1,552 runs = 0.56 s. The true divisor is 1,814, so that rate is about 17% high, which is the careful side. Its "6 to 10 minutes" still holds at full-table rates: 768 × 0.48 = 365 s. No edit.
- `library/fullsim/environment.md:245` says that the stop study stores no run time. That is about another study. No edit.
- The course pages use "Three questions" as a quiz heading. That is unrelated.
- The root `CLAUDE.md` also requires a hand calculation for every simulation. It agrees with this rule and needs no edit.
- No other proposal in this folder edits the same sentences.
- I found no test that reads `RULES.md` or the library pages, and no stored fingerprint of them. No locked prediction changes.

## 3. The test to write first

**This part is optional.** It proves that the block is filled in, not that the answers are good. I would add it only if a new study skips the block.

**In words:** give a checker three small made-up pages. One is complete, one leaves the decision as "...", and one has no block. It must name exactly what is missing. Then apply it to every page in `topics/` that did not exist on the day the rule began.

It goes in `independent/commercial/tests/test_documents.py`, which already loads those pages. `pages_before_gate.txt` is a new list of the 65 file names in `topics/` today. Make the list on the day the rule starts.

**Two gaps.** A study written outside `topics/` escapes the check. A new page in `topics/` that is not a study must be added to the list by hand.

```python
# SKETCH, NOT RUN. Step 1: a stub, so that the test fails first
def unanswered(text):
    return []

class Gate(unittest.TestCase):
    FULL = ('# T\n\n## Before the run\n- **Known:** not found; searched "x"\n'
            '- **Hand sum:** 48 mm\n- **Decision:** quote it or not\n- **Verdict:** run\n\n## Words\n')

    def test_a_missing_answer_is_named(self):
        self.assertEqual(unanswered(self.FULL), [])
        self.assertEqual(unanswered(self.FULL.replace('quote it or not', '...')), ['Decision'])
        self.assertEqual(unanswered('# T\n\n## Words\n'), ['Known', 'Hand sum', 'Decision', 'Verdict'])

    def test_new_study_pages_have_answers(self):
        old = set((BASE / 'tests/pages_before_gate.txt').read_text().split())
        for p in DOCS.glob('topics/*.md'):
            if p.name not in old:
                with self.subTest(p.name): self.assertEqual(unanswered(p.read_text()), [])
```

Step 2: replace the stub, in the same place, with the real checker.

```python
def unanswered(text):
    m = re.search(r'^## Before the run\n(.*?)(?=^## |\Z)', text, re.S | re.M)
    part = m[1] if m else ''
    return [n for n in ('Known', 'Hand sum', 'Decision', 'Verdict')
            if not re.search(rf'^- \*\*{n}:\*\* *[^\s.]', part, re.M)]
```

**Expected by hand:**

| Stage | First test | Second test |
|---|---|---|
| Stub | Fails at its second line: `[]` is not `['Decision']` | Passes, but proves nothing |
| Real checker | Passes | Passes: all 65 pages are on the old list |
| Real checker, one new page without the block | Passes | Fails and names four missing answers |

## 4. What could go wrong, and how to undo it

| Risk | Guard |
|---|---|
| The block becomes a ritual with empty answers | Require a source or "not found", a number with a unit, and a result that changes the decision |
| **A safety run is skipped because a sum looked good** | The new sentence on line 96. "Known" may shrink such a run, never remove it |
| "Known" stops a run that real firmware or several effects would decide | The last line of "Then choose" still says to run the smallest case |
| The sum and the simulation share a wrong input. Our 0.18 kg·m² arm did | Take the expected number from outside our code, and check that the load can exist (rule 2) |
| Somebody fills in the block after the run | The date is typed by hand and proves nothing. Only an earlier commit would, and these folders are not in Git today |
| A useful surprise is never found | Real, and we cannot measure it. A later run is always allowed if somebody names the decision |
| The factor of 3 is treated as a standard | It is our judgement, and the page says so |

**Undo:** put back the copies made before editing, or delete the inserted lines and restore the old text from the tables above. No program, setting or stored result changes. If the test was added, delete the class, the function and the name list.

## 5. The owner's decision

**Should a new simulation study wait until its page answers these three questions: yes or no?**

My advice is yes, without the automatic test at first.

If no, apply only edits C, D and F.

## 6. What stays unproven

- **Hardware cannot prove this rule.** It is about how we work.
- **Hardware can test the hand sums.** Until a joint exists, a sum and a simulation that agree may share one wrong input.
- **The benefit is unmeasured.** To check it, note the verdict and the time spent for the next five studies. If no study shrinks or stops, drop the rule.
- **The factor of 3 has no source.**
- **The 9 to 22 minutes are an estimate** from similar runs, not a timing of job 7.

## Changed after attack

| What was wrong or missing | Now |
|---|---|
| **The fast rate used the wrong count.** It subtracted 176 later rows and got 1,376 runs. The kept first table has 1,408 fault runs, because 32 of the 176 replaced old rows. The 862 s also covered 406 healthy and overload runs | 862 ÷ 1,814 = 0.48 s, not 0.63. The saving is 9 to 22 minutes, not 12 to 22, everywhere |
| A slower stored rate was not mentioned | 4.2 s a run in the repair run, or about 83 minutes for job 7 |
| The second joint plan was called 13% too low | It is about 17% too high, on the careful side |
| **The gate could cancel a safety run on a hand sum alone** | A new sentence on line 96 forbids that |
| "Run only the two ends" can miss a worst case in the middle | Two ends and the middle |
| The exemption seemed to excuse repair reruns from a hand sum, against the root rules | It says the hand sum is still needed |
| Machine Design was said to support fewer runs | Withdrawn: the page tool found no such claim |
| NASA's rationale was presented as the requirement, and as support for a predicted number | Split, and the limit stated. The FIELD-GUIDE wording follows |
| Two places kept old claims: the end of QUEUE and EASY-WINS line 46 | Added to edits C and F |
| The queue would have shown two different orders | The inserted note says which one wins, and keeps the repairs |
| Undo assumed Git could help | It cannot: these files are not in Git. Copy them first |
| The sketch defined the checker twice in one block, and its reach was not stated | Two steps, two gaps named |

**Not checked:** no test was run. The other quoted sentences were compared with the files by eye and matched.
