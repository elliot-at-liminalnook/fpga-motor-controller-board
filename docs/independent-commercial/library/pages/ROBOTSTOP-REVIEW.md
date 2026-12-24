# Review of the proposed corrections for ROBOTSTOP, STEPPING and BALANCE

**Do not paste the [draft](ROBOTSTOP.md) as it stands. Most of its facts hold, but three texts would break an existing test, one sends the reader back to an undecided supply cut, and one leaves out a condition that can reverse it.**

*2026-12-23. Reading, text search in saved result rows and hand sums. Nothing was run, and no page was edited. Robot numbers are our simulation. "Checked" means that I opened the source.*

The five that matter most:

1. **ROBOTSTOP 128** says the branch is cut "afterwards". The [final verdict](../debates/switch-per-FINAL.md) and [CONFLICTS](../CONFLICTS.md), conflict 3, leave a late cut undecided. New words below.
2. **ROBOTSTOP 201**: 0.06 to 0.08 s needs 1.2 mF at each drive. That is our model's value. The x1 drawing has 0.169 mF ([count](../followup/smallest-stop-COUNT.md), change 6), which by hand gives only about 0.01 s.
3. **STEPPING 77**: "8 of the 24 trials stayed up" breaks `test_stepping.py`, which looks for "8 of 24 stayed up".
4. **STEPPING 5 and 77**: the links `../../topics/FALSESTOP.md` lead nowhere from `topics/`. `test_documents.py` would fail.
5. **STEPPING 276**: renaming the column breaks the test that compares the table with the saved results.

**Old texts.** Every quoted sentence still stands in its page, but many quotes are cut short. Where the rest of the sentence matters, I give the full old text. **Find the text, not the line number.**

**Cards.** No card in [guide/apply](../guide/apply/README.md) edits these three pages, so nothing is left to a card. [Win 3](../guide/apply/win-03.md) changes the brake line in PACKAGE that BALANCE 43 would quote. Win 1 and win 3 name ROBOTSTOP 228 and BALANCE 82 only to say that they stay.

**Notes under tables** go below the `<!-- end -->` line. Inside the markers, a test compares every character with the saved results.

## topics/ROBOTSTOP.md

| Line | Verdict | Exact words, or why |
|---|---|---|
| 1, title | Keep | No link or test uses the old title |
| 3, "22 of 76" | Keep | Checked: repeat robot 1 ends at 0.414 rad and 0.54 m/s. The tested words "22 of 76 fell under the same rule" survive |
| 11 | Reword | "Closed brakes stop the hands sooner, but on our assumed floor a push of 10 N·s then knocks the robot over. On a hard floor we expect the two limits to be only 1 to 4 N·s apart, by hand. That was not run." |
| 30 | Reword | Keep the draft's text (checked: 0.155 to 0.204 rad is 8.9 to 11.7 degrees). Add: "If it is not certain which joint stopped, do not crouch. Never crouch deeply on one leg." Sources: [verdict](../debates/stop-near-people-FINAL.md); [holding count](../followup/holding-stop-COUNT.md), change 3, 3 votes |
| 31 | Keep | Recounted: leg 11 of 19 and 8 of 25, arm 0 of 21 and 0 of 15. Three more were toppling |
| 32, 36 | Keep | In line 32 the rest of the sentence, "from at least one side, and 2 or 10 of 24 balancing ones", stays |
| 40 | Keep | Replace the whole old sentence, including ", and a frozen program." |
| 48 | Keep | Below the end marker |
| 49, 51 | Reword | "A run ends 4 s after the stop. By our count, up to 3 robots in a cell were still toppling then and count as standing." The 3 are in "lower the hands", lifting |
| 71 to 78, speed | Reword | "Where the first column says 1.1 m/s, it shows the speed the hands already had at the stop. It does not compare those rules." ("This column" is unclear below a table) |
| 71 to 78, energy | Reword | "The energy column includes what the legs did while falling. Under our rule, with the whole limb cut, runs that stayed up pushed in at most 16 J." Checked: 16.1 J. With only the bad joint cut it is 27.9 J, so the condition is needed |
| 81 | Reword | Replace the one sentence "So a stopped arm joint … first four rows." with: "The speed column cannot show whether a stopped arm joint dropped its load. In the arm stops alone, the farthest hand sank 0.06 m with every brake closed and 0.19 m under our rule. When the task carries on it is 0.49 m, but that task lowers the hands on purpose." The draft compared arm and leg stops together |
| 122 | Reword | "**Best: only the bad drive stops, and its neighbours keep their power.** Braking and resetting the bad joint with the branch left on should give these same counts: in the model its drive is already off, and its brake already ordered, before the cut." The brake is not closed yet: the cut comes at 13 ms, the grip at 24 to 32 ms. This is code reading, not a run. The next two sentences stay |
| 128 | Reword | Replace the **whole paragraph**, see [below](#line-128) |
| 142 | Reword | "In these runs a planned stop or a false alarm cuts nothing, so both columns are the same runs. In our simulated stop board, a joint sensor that goes dead or slips does cut the branch, although the drive is healthy." No board exists, so "today's board" misleads |
| 176 to 182 | Keep | Checked: 0.1 s, and 0.66 + 0.05 + 0.06 + 0.25 = 1.02 m |
| 184 | Reword | Change only the bold part: "**On our assumed floor, balancing is much better than closed brakes at 10 N·s,**". The rest stays |
| 192 | Keep | In the page, find "588 N·m/rad forward, 1,492 sideways". The draft's old text is a paraphrase |
| 197 | Keep | Replace **both** old sentences, or "The simulation gives 0.33 s" appears twice. Sum repeated: √(28.7 / 23) = 1.1 s |
| 199 | Reword | Keep the draft's text, but end it: "All of this assumes perfect ankles, so expect less from a real robot. A braked one fell at 10 already, on our assumed floor." Sums repeated: 10.6 × 1.2 = 12.7; 14.7 × 1.2 = 17.6 |
| 200 | Reword | Keep the draft's text. Then replace the last sentence, which would now follow the 45 ms case: "If the drive went limp unseen, the gap is 44 ms with the 32 ms brake, and free fall 9 mm." 0.5 × 9.81 × 0.0439² = 9.45 mm, so 9 and not the page's 10 |
| 201 | Reword | "**A cut leg's healthy drives** live on their capacitors for about 0.06 to 0.08 s, by hand, if each drive has the 1.2 mF that our model assumes. With only the capacitors on the x1 board it would be about 0.01 s. They must hold for 45 ms until their brakes grip." Sums: 6 × 0.5 × 1.2 mF × (37.8² − 8²) = 4.91 J, over 60 to 80 W; the same with 0.169 mF is 0.69 J |
| 205 | Keep | The tested words "94 of 173" survive, and so must the list of six groups behind it. Checked: the two are repeat robot 1 and wiring robot 1 |
| 210 | Keep | Checked: 1 + 1 + 5 + 0 + 3 + 2 = 12. The tests need the counts in line 205, not these |
| 226, all three rows | Reword | One text, see [below](#line-226). Pasted one by one, the head speed would appear twice |
| 255 | Keep | Checked: `after`, `choose`, `kinds` and `wires` carry the older code stamp, the other seven the newer one |
| 261 | Keep | The next sentence, "We gave the smaller arm brakes the same times", stays |

### Line 128

"**We plan no switch per joint.** Leaving the branch on does the same job, as long as the reset works. The present plan is two branches per leg, as above. Cut a branch at once on a short, or if the reset lead did not go low. Whether a branch is also cut later, after every reset, is not decided, and no waiting time is set. Our simulated board still cuts when the joint seems to move 9 ms after a reset. One step of its angle sensor already counts as moving, so it probably cuts after nearly every reset ([STOPBOARD](STOPBOARD.md))."

- The old paragraph also offers "a board that cuts only when the joint really runs away". Conflict 3 says that motion is no reason to cut, so that sentence must go too.
- Sum repeated: 6.283 / 4,096 / 0.005 s = 0.31 rad/s, against a limit of 0.15.
- A single bench joint may have its own switch ([count](../followup/smallest-stop-COUNT.md), change 9, 3 votes).

### Line 226

"**It may fall, whatever the program does.** In our runs the head point moved at up to 7.4 m/s. The landing speed itself is not known: our code recorded 4 m/s, but at a point that reads too low when the head lands first. Leaving out robots known to fall by themselves, the first ones counted as fallen about 1 s after the stop, under our rule too. Keep a body height plus an arm's length away while it steps. If people may walk towards it, add their walking speed plus the robot's, times the stopping time, and an allowance for the sensor. We do not know our stopping time. This is an estimate, not a safe distance."

- Checked: 0.958 s (`choose`, robot 12), 1.117 s (`news`, robot 18), 7.413 m/s (confirmation robot 23).
- The draft's distance text left out the robot's own speed and the sensor. [open/SECOND](../open/SECOND.md), change 4, has both, 3 votes.

### What the draft misses on this page

These have votes behind them and no row in the draft.

| Line | Add or change | Source |
|---|---|---|
| 3 | "With our rule, and only the bad joint stopped, 2 of 76 fell: one in each set, true share 0.3 to 9%." Keep "2 of 76 fell: one in each set", a test needs it | CONFLICTS 7: brake and reset earned the count, not the cut |
| 5 | "**So keep the healthy joints powered.** A supply cut within 21 ms that also took them did more harm than the stopped joint itself." | Same |
| 29 | "**Both feet down, by the plan's clock?** The program does not feel the floor." | [tilt count](../wave3/tilt/SECOND.md), change 4, 3 to 0 |
| 32 | Add: "Two exceptions, neither simulated: the stop button asks for steps 2 and 3, and then a timer closes all brakes. If the balance program falls silent, the brakes close too." | [stop button count](../followup/stop-button-COUNT.md); [verdict](../debates/stop-near-people-FINAL.md) |
| 158 | Replace "So a fast report path is not worth paying for on this evidence." with: "This holds only without a rule that locks the robot when a drive goes silent. With such a rule the report must arrive sooner, 20 ms at most in the present proposal, or one silent joint must be excused." | CONFLICTS 8 |
| 264 | Add a line: "**The robot cannot hit itself here.** Its arms and legs pass through each other, so a self-hit would not show." | [two joints count](../wave3/twojoints/SECOND.md), change 6, 3 votes |

## topics/STEPPING.md

| Line | Verdict | Exact words, or why |
|---|---|---|
| 3 | Keep | As its own sentence after "22 finished." |
| 5 | Reword | Old text: "Revision E at `e77d0b5` stops on one bad angle reading (`[FALSESTOP](FALSESTOP.md)`)." New: "Both drives, as set up in `[FALSESTOP](FALSESTOP.md)`, stop on one badly wrong angle reading. Revision E stops on smaller errors, and on a missing reading. We did not work this out for the wider limits used here." |
| 12 | Keep | Keep it bold. 59.8 / 1.054 = 56.7 |
| 64 to 75 | Keep | Below the end marker |
| 77, both rows | Reword | "**One bad angle reading would matter far more.** Either drive may then stop. We let one leg drive let go in mid walk: 12 cases, each on two robots. With the rule for a silent drive, 8 of 24 stayed up. We did not walk a moteus on wrong angles. `[FALSESTOP](FALSESTOP.md)` has the odds." |
| 102 to 114 | Keep | Checked: 0.2 mg/K × 20 K = 4 mg = 0.23°. Below the end marker |
| 166 | Keep | Row name only. This table is written by hand, so no test compares it |
| 184 to 192 | Keep | Below the end marker |
| 226 | Keep | The old text to replace runs to "with 1.5 times our friction." Otherwise those words appear twice. (56.7 + 0.9) / 0.822 = 70.1 |
| 228 | Reword | "In the middle robot the fastest landing was about 0.7 m/s, sideways motion included, and the hardest push on one foot was about 490 N. Without foot placement the landing was about 0.4 m/s." The draft would have cut the 490 N loose |
| 237 | Reword | Use the draft's text for the middle cell. The last cell must change with it: "Below breaking, but the kit's shaft has less room than the listed parts. Fit a steel one. Life unknown". Source: [gears count](../gears/SECOND.md), change 1, 3 votes |
| 244 | Keep | Bold the first sentence only |
| 264, 272 | Keep | |
| 276, column name | **Drop** | The table is made from the saved result names. `test_stepping.py` compares it, and looks up "hold where it is (10)" by name. Changing it needs `study.py`, the saved files and the test together |
| 283 | Reword | Use the draft's text and add: "The tables call this 'hold where it is', which is not quite right. Do not count on it for a carrying hip roll or hip pitch." Second sentence: [fall/SECOND](../fall/SECOND.md), change 5, 3 votes. Line 285 has the counts, 3 of 24 and 16 of 24 |

Also missing here: the self-hit limit from ROBOTSTOP 264 belongs in "What this does not show" as well. That section must stay the last one, a test checks it.

## topics/BALANCE.md

| Line | Verdict | Exact words, or why |
|---|---|---|
| 5 | Keep | Checked in the page's table: whole robot braked 0 of 24, whole robot limp or shorted 24 of 24. Change only that sentence |
| 43 | Reword | "A brake grips 20 ms after that with 7 N·m, the estimate used then. The [package](PACKAGE.md) now expects 24 to 32 ms, and stronger brakes for heavy joints." Win 3 takes the 37.8 N·m out of PACKAGE's brake line, so the draft's number would be stale at once |

`test_openstack_balance.py` reads only the table rows of this page. Neither edit touches one.

## The draft's own summary

- **Its count is right:** 10 rows WRONG NOW and 7 NEEDS RERUN.
- **"A robot can be past saving about 1 s after the stop"** says more than the rows. They show when a robot counted as fallen, not when it could no longer be saved. Say "can count as fallen".
- **Its headline 2 is fair.** I found no toppling robot in the "2 of 76" cell.

## What this review did not check

- No test was run. "Breaks" and "survives" come from reading `test_robotstop.py`, `test_stepping.py`, `test_openstack_balance.py` and `test_documents.py`.
- I did not reopen moteus's time-out code, the gear maker's page or the brake maker's sheet. There I rely on the counts and on the draft's two readers.
- The floor sums (8.1, 10.0 and 11 to 14 N·s) were compared between library pages, not worked out again.
- The replacement counts for the NEEDS RERUN rows are still unknown.
