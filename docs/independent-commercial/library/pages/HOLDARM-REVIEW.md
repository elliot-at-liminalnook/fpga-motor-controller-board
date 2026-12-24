# Review of the page corrections: HOLDARM, LANDCATCH, WHOLELEG

2026-12-23. This attacks the proposed texts in [HOLDARM.md](HOLDARM.md). Reading and hand sums only: no test, program or simulation was run. All project numbers are **our simulation** or hand estimates. Nothing was built or measured.

## Verdict

**The corrections are mostly right, but the draft cannot be applied as written.** Of 66 rows, 35 can go in as they are, 12 are right but must go through a page program, 18 need other words, and 1 must be dropped.

1. **Many "text only, today" edits would turn a test red.** HOLDARM lines 6 to 12 and all tables on the three pages are written by programs. A test compares page and program. This includes HOLDARM 12, one of the draft's five urgent statements.
2. **Two sentences break a test for another reason.** HOLDARM 154 loses "sinks up to 15 mm". LANDCATCH 9 loses "forces reached about 930 N". Tests search for both.
3. **The new meaning of "Fell" (HOLDARM 33) drops a rule that the counts still use.** An arm that is still moving at the end would no longer count.
4. **Two rows clash with edit cards.** HOLDARM 48 deletes the sentence that card 2 searches for. HOLDARM 165 asks for a steel shaft while card 8 holds that order.
5. **One gap matters.** The draft doubts the one-second wait in WHOLELEG 65 to 84, but leaves it standing as advice in lines 5 and 225.

**Old texts.** I read all three pages beside the draft. The quoted sentences and cells still stand at the lines named, apart from the "..." the draft uses to shorten them.

**Words.** *Marks*: the comments `<!-- name -->` around text that a program writes. *Keep*: apply as drafted. *Program*: the text is right, but change the page program and the page in one step.

## A text that can go in today

HOLDARM 6, 7, 9 and 12 must wait for `report.py`. Until then, put this directly after `<!-- /short -->` (line 13). It lies outside the marks, so by reading no test objects.

> **These counts need a correction that is not in the tables yet.** Two of the 20 arms hang almost straight down. With nothing to hold them they move only 49 and 84 mm, and some rows call that "held". Counted as fallen, the old board loses 20 of 20 arms with a dead brake. Bad runs then go from 138 of 180 to 9, or to 102 with the software alone. 20 of the 138 did not fall: the arm ignored an ordered stop and went on working. Also, in 1 of 20 healthy stops with both brakes and no handover, the board cut the supply for no reason. The arm stayed held.

Remove it when the program prints the corrected counts.

## HOLDARM.md

| Line | Verdict | Why, and exact words where they change |
|---|---|---|
| 6 | Program | Right. Opened: 18 arms went over 100 mm with the old board, 3 with the handover (machines 1000, 1004, 1007). `short()` in `report.py` writes this line |
| 7 | Program | Right. Machine 1009: 48.6 mm. Machine 1014: 84.0 mm, still moving 2.5 mm in its last 0.1 s. The words are fixed text inside `short()` |
| 9 | Program | Sums right: 132 + 3 × 2 = 138, and 98 + 2 × 2 = 102. Change library/BRIEF.md line 42 in the same step; it still says 132 and 98 |
| 12 | Program | Right. Opened: 46 ms without a handover, 330 ms at most with both brakes and the handover, one alarm each on machine 1017. 1 of 20 allows 22 % |
| 20 | Keep | Agrees with CONFLICTS 24 |
| 21 | Keep | Opened: 17 of 20 still powered |
| 23 | Keep | |
| 32 | Keep | 65 + 23 = 88 mm. Agrees with CONFLICTS 21 |
| 33 | **Reword** | The draft drops "not at rest at the end". Stored row: "orders drift away", machine 1027, 78 mm, drive on, still moving. The page counts it as fallen in line 199. Also, "nothing held" must not catch the arm of line 66, whose drive was on. Use: "**Fell:** more than 100 mm further than a healthy stop, or still on its way at the end, or left with the drive off and no working brake connected to it. Two arms that hang almost straight down fall under the last rule although they moved less than 100 mm. We say so beside the number." |
| 41 | Keep | Opened: `hold.py` asks only for 180 ms and a still motor |
| 43 | Keep | 0.004 rad × 15 = 0.06 rad = 3.4° |
| 46 | Keep | 1 + 6 + 8 = 15 runs, by the library's table |
| 48 | **Reword; card 2 wins** | [Card 2](../guide/apply/win-02.md), edit 9, searches for "An earlier version reported a good brake." The draft deletes it. Leave the old text and card 2's addition alone. Add at the end of the paragraph: "By hand, this version can still pass a dead brake when the arm hangs about 74 to 79° below level, and from about 63° with a cold, stiff gear. We have not simulated that." |
| 50 | Keep | The words "caught all ten" stay, and a test needs them |
| 59, 64, 65 | **Reword the note**, then program | The counts are right. The note is not: machine 1014 did not come to rest. It still moved 5.2 mm in its last 0.1 s in line 59. Use, below the closing mark: "In lines with 20 of 20, two arms hung almost straight down. Nothing held them, and they moved less than 100 mm." |
| 66 | Keep | Opened: machine 1002, 71 mm, empty log, drive on. Put it below `<!-- /holding -->`, not inside |
| 72 | Program | Right |
| 73 | Program | Right. Opened: 1004 and 1014 fell, 1009 is unpowered, so 3 of 20 |
| 85 | Program | Right. Opened: 1009, drive off, 48.6 mm |
| 92 | Keep | |
| 101, 102, 104, 111 | Program | Right. Opened: 1014 twice, 1009 twice, all with the drive off. Use the new note of line 59: 1014 still moved 8 and 10 mm in its last 0.1 s |
| 127 | Keep | "14 %" and "it stopped 2 of 10 development" both stay, and tests need them |
| 131 | Keep | |
| 134 | Program | Right. The heading comes from `ways()` |
| 146, 147 | **Reword** | A cell "corrected by hand" fails the table test. Leave the cells. Add below `<!-- /ways -->`: "**Read 0 of 300 for the spring and the counterweight when the coupling breaks,** not 9 and 28. Nothing holds those arms. They were still in the air when the run ended." |
| 154 | **Reword** | A test searches for "sinks up to 15 mm"; the draft writes "sank". The steel is not decided either (card 8). Words below |
| 165 | **Reword; card 8 wins** | A new row inside the marks fails the test. "At least 650 MPa" is also out of date: the later count asks for 690 MPa, and [card 8](../guide/apply/win-08.md) finds even that too weak from 4.7 rad/s. Add below `<!-- /cost -->`: "Not in this sum: a steel output shaft for the second gear. Do not order one yet. Its strength depends on the top speed, which is not decided." |

**Line 154, the whole bullet:**

> - **Second gear with a small brake** (our choice): the shortest drop of the brakes. It is a path of its own only if it has its own shaft, hub and clamp on the arm. It adds about 0.6 N·m of friction. In simulation the hand sinks up to 15 mm while it takes over from a dead motor brake. By hand it is about 25 mm with the 2.0° of play that one user reports for other stages of this kit. It is the same kind of gear as the first, so a design flaw in that gear would hit both. Its aluminium output shaft may be too weak in the same way.

Sum checked: (34.9 + 27.8) mrad × 0.4 m = 25 mm.

## LANDCATCH.md

| Line | Verdict | Why, and exact words where they change |
|---|---|---|
| 6 | Keep | |
| 8 | Keep | Agrees with CONFLICTS 22. Sums repeated: 21.75 × 2.92 − 6.8 = 57 J; 40 × 2.92 − 6.8 = 110 J |
| 9 | **Reword** | A test searches for "forces reached about 930 N". Use: "With the full set nearly every leg hopped more than 10 mm at least once or was still moving at 1.8 m/s. Leg forces reached about 930 N, with a broken gear. That is 11 to 12 times the weight on the leg." |
| 57 | Keep | √(78.5 ÷ 600) = 0.36 m/s |
| 58 | Keep | |
| 63, 68, 69 | Program | Right: I counted the stored hit lists and got 185, 5 and 137. Name the cell: the "4" is planned brake + block at 3.0 m/s. The other "4", planned brake at 1.2 m/s, stays 4. Change `three()` in `page.py` |
| 66 | Keep | Opened: 804 and 521 N. Put it below `<!-- end score -->` |
| 86 | Keep | Matches landing/SECOND, change 1. The words a test needs survive |
| 88 | Keep | No link to the old heading found in our pages |
| 90 | **Reword** | The new sentence is right. The renaming is incomplete: "Held still" heads **three** tables (93, 105, 143), and `held()`, `bounce()` and `adds()` write them. Use "Did not hop" in all three programs |
| 114 | Keep | Matches landing/SECOND, change 2 as narrowed |
| 166 | Keep | 1 − 0.05^(1/48) = 6 % |
| 175 | **Reword** | The headings come from `gait()`. Leave them and add below `<!-- end gait -->`: "The speeds are those 1 to 4 mm above the floor. In the first two columns the legs touch down at about 0.15 to 0.28 and 0.24 to 0.34 m/s, so they are nearly one test." |
| 182 | Keep | Sums repeated: 9.9 + 34.8 = 45 mm, and 0.1 + 4.1 = 4 mm. No test reads this sentence. The test on 35 and 76 mm checks `gait.py` and stays green, so change `pushed_fold()` and that test together, later |
| 191 | Keep | Put the remark below `<!-- end joint -->` |
| 196, end | **Reword** | "The joint model is final now" will not last: cards 5, 7, 14 and 15 change the joint. Use: "This run was made before the joint was finished and has not been repeated. It also needs fresh machines and several moments." |
| 196, start | Keep | 13.9 A × 74 mΩ gives about 1.24 rad/s, or 0.5 m/s at 0.4 m |
| 227 | Program | Opened: 488, 540, 636, 751 and 790 N. Change `fail()` in `page.py` |
| 247 | Keep | 636 ÷ 488 = 1.30 and 751 ÷ 488 = 1.54 |
| 254 | **Reword** | True in our model only. Its hard stop has a rubber face, so "more than with no block" could mislead a builder with a metal stop. Replace "Higher forces, see above" with: "**Do not use it here:** in our model, with a broken gear, the leg force reached 2,209 N, against 1,721 N on the bare stop. That stop is modelled with a rubber face, so a metal one would hit harder" |
| 255 | **Reword** | The pages are 4 and 5, not 3 (landing/SECOND, change 4), and the limit is shown for a hot part. Use: "No part chosen. The onsemi UJ3N065025K3S we first listed falls short when hot: with no gate voltage its typical curve ends near 150 A, and our worst case at 1.8 m/s is 168 A (UJ3N065025K3S/D rev. 4, pp. 4-5)" |
| 256 | Keep | |
| 262 | Keep | |
| 273 | Keep | Replaces the transistor sentence only |
| 321 | Keep | |

## WHOLELEG.md

| Line | Verdict | Why, and exact words where they change |
|---|---|---|
| 7 | Keep | 24.3 ÷ 0.25 = 97 A |
| 65, 67 | Keep | See the gap below |
| 77 | **Reword** | "Hundreds of watts" fits only the highest currents; at 40 A the same sum gives about 72 W. Put above the opening mark: "**These currents and watts are too low.** They leave out the current that makes heat but no torque. By hand, 7 hips, 8 knees and 11 ankles of 12 carry more than 40 A. At 97 A the winding would take about 420 W." |
| 81 | Keep | 1.5 × 32.5² × 0.0264 = 42 W |
| 84 | **Reword** | The draft does not say what happens to the 41.9 A sentence, which makes the same mistake. Replace the whole bullet: "- **Most of these motors probably passed 40 A:** 26 of 36 by hand, some near 100 A. The stored peaks support this. Whether motor and drive can stand that for one second is not shown." |
| 105, 107 | Keep | |
| 115 | **Reword** | One sentence is broken. Last sentence: "The knee result does not depend on this: its distance to the edge was larger with the wait on 12 of 12 legs." The rest stays |
| 118 | Keep | Write `HOLDARM.md` as a link. Apply it together with the HOLDARM counts |
| 154, 155 | Keep | |
| 164 | **Reword** | The drive limits at 60 A; it does not stop there. Replace "and our drive stops at 60 A" with "and our drive's limit is 60 A" |
| 171, 176, 177 | Program | Right. The column comes from `table()` in `page.py` |
| 178 | **Drop** | It edits a cell in the column that the row above deletes. Line 183 carries the result |
| 183 | **Reword** | The hand sum gives 580 − 100 = 480 mm, so no range is needed: "A slipping gear took the foot up to 0.2 m off its plan. A brake that does not grip let it travel up to about 0.5 m too far (hand correction)." |
| 217 | **Reword** | The later vote is firmer ([shorted-drive count](../followup/shorted-drive-COUNT.md), rows 1 to 4). Use: "A fast switch for each drive might protect the other two, but we plan none now: on paper our switch breaks its driver chip's speed limit. A fuse for each drive does not replace the branch trip. Neither was tried here." |

### The gap: lines 5 and 225 still advise one second

The [final verdict on switches](../debates/switch-per-FINAL.md) keeps "later" but not "one second". CONFLICTS 3 adds that a cut after **every** reset is not decided. Proposed for line 225:

> 3. **Do not cut the branch at once, unless there is a short.** We tried one second. How long to wait, and whether every reset needs a cut, is not decided: the motor's whole current during the wait was not counted.

Line 5 may keep its results. Add at its end: "One second is what we tried, not a safe wait."

The draft's "Still stands" list says the need for a later cut got stronger. Read it as: something must end that current. When and how is open.

## Order of work, corrected

1. **Today, page text only:** the text for HOLDARM line 13, all "Keep" rows, and the reworded rows that stand outside the marks. Leave out WHOLELEG 118.
2. **Page programs with their pages, no new runs:** HOLDARM 6, 7, 9, 12, 59 to 111 and 134 with the new line 33; LANDCATCH 63, 90 and 227; WHOLELEG 171 to 177. Then WHOLELEG 118 and BRIEF 42.
   - The program must decide from the planted fault whether a working brake was left. The stored label alone cannot tell.
3. **Runs:** as in the draft.

**Cards.** Card 2 goes before the HOLDARM 48 addition. Card 5 adds a line above HOLDARM 215, and cards 5, 14 and 15 share one line at WHOLELEG 274. The draft touches neither.

## What this review did not check

- **Taken from the library:** the leg counts over 40 A, the healthy knee's 39 to 60 A, the brake leaflet, the walking sums, and the curves in the onsemi sheet.
- **Opened by me:** the HOLDARM rows for machines 1002, 1009, 1014 and 1017, all healthy stops, the LANDCATCH hit lists and forces named above, the three page programs, and the page tests.
- **No test was run.** "Would fail" and "stays green" are predictions from reading.
- **The choice in line 33 is a choice.** The code review would rather give hanging arms a third label. Both ways print the same distances.
