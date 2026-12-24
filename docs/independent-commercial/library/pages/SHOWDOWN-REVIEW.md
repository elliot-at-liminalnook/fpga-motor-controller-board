# Review of the drafted corrections in SHOWDOWN.md

**Most of the corrections are right, but do not paste them as they stand. One would put a new mistake on a page, several would break a test if applied at the line they name, and one belongs to card 8.**

*2026-12-23. Reading and hand sums only. No test was run, so "would break" is a prediction from the test code. Project numbers are simulation or estimates. The draft is [SHOWDOWN.md](SHOWDOWN.md). It covers six pages, not one.*

## The five things to know

1. **FORCESENSOR 33 sends the reader to a 5 V bridge "as in the fingertip test plan". That plan uses 3.3 V.** It was changed after a safety review. At 5 V a low-resistance button can pass the sheet's 1.2 mA limit (5 V ÷ 4.0 kΩ = 1.25 mA).
2. **Tables between `<!-- name -->` and `<!-- end -->` are written by programs.** Tests compare them with stored results, and the next `write` undoes a hand edit. Put a note below `<!-- end -->` instead.
3. **SHAKE's 53% row is line 208, not 209.** Line 209 is the moteus rule, and nothing is wrong with it.
4. **SHAKE 9: the draft drops the sentence that explains why 83 to 85% is too high.** Keep it, as below.
5. **TORQUECELL 62 is [card 8](../guide/apply/win-08.md), edit B5.** The card gives up to 165 N·m. The draft's 105 is the older figure.

**Old text:** the draft shortens most quotes. I found every one in its page, at the line given, except SHAKE 209. No card other than 8 edits these six pages (checked by search). Find the text, not the line number.

**Verdicts:** *keep* = use the draft's words. *Place* = keep the words, but put them where this page says. *Reword* = use the words here. *Drop* = do not apply.

## SHOWDOWN.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 216 | Reword | The draft leaves "Part of it is where damping is calculated" standing without support. Replace the whole line: "**We have not tested damping inside Revision E's drive.** Its code refused that command, and we wrongly scored each refusal as a failed trial. With the simulator working out the damping for both drives, moteus still led by 2.6 and 6.9 points. **I did not find the cause.** So "milliamps decide, not the drive" was too strong." |
| 210–213 | Reword, place | Deleting or renaming columns by hand breaks `test_report_numbers`. Below line 214: "**Ignore the columns "Revision E, in drive" and "both in drive".** Revision E's code refused that command. "In helper" means that the simulator worked out the damping at every drive period, with no helper delay. "As first run" mixes two ways of damping, so do not read it as a drive difference." Later, change `showdown/report.py`, the page and `test_corrected_findings` together. That test still requires a moteus lead "in drive" |
| 207 | Keep | Replaces only the bold sentence. The four leads are 3.1 to 4.4. By the page's rule all four are still ties |
| 3, estimate | Keep | Same words as the [blind comparison](../blind/c1-noise-COMPARE.md) |
| 109 | Keep | 6 to 8 mA × 0.89 = 5.3 to 7.1 mA below 300 Hz |
| 115 | Keep | Replaces "How much of it is slow, nobody knows." |
| 3, 13, slow noise alone | Keep | Agrees with the [repair list](../code-studies/FIXLIST.md), line 96 |
| 21 | Reword | Other tables use 10 and 1,000 Hz, and the draft drops fast noise. "**Slow noise**: error in the current reading that wanders. Unless a table says otherwise, we make it with a simple filter at 100 Hz, so half of its power lies below 100 Hz. **Fast noise**: a new random error at every reading. Both are quoted RMS, per motor phase." |
| 25 | Keep | `loop.cpp:102-103` shows the torque error, the lag and the late period |
| 58 | Keep | 43 ÷ 8 = 5.4 and more than 47 ÷ 6 = 7.8. Write "at least five to eight times", because the bare wall was still a tie at 47 mA |
| 192–202 | Place | Below line 203. 22.9 ÷ 21.1 = 1.085, so 8% is right |
| 14, 17, 54, 55, 58 | Keep, place | I recounted the settings: 11 of 30 at 1 ms and 2 of 30 at 0.25 ms. The sentences for 17 and 58 are fine. Lines 54 and 55 are in a program table: leave them. End line 14 with: "These 1 ms results need a rerun, see below." |
| 397 | Reword | The code still does it. "A refused command still does not stop the run. That spoiled the test of damping inside Revision E's drive." |
| 337 | Keep | Read in the protocol at `b4a9646`: jobs 5 and the 8 mm rule. The scored squeeze ends at 1 gf, not open |
| 205 | Keep | Seven of nine settings recounted. **Line 7** needs no new text |
| 5, 388 | Keep | Eight of nine cells were at the ceiling. Use it once, at line 5 |
| 168 | Place | Line 168 is in a program table. Put the note below line 171 |
| 256, 260 | Place | The labels come from the program. Below line 261: "At 0.25 ms, "2 mN pad" means 4 mN per reading." By hand 2 ÷ √0.25 = 4 |
| 362 | Reword | The table does show the 1.5 and 0.5 mA, so keep them: "Force agrees within 4% for fast noise. The cheap one mostly shows more current noise, by up to 1.5 mA on moteus and 0.5 mA on Revision E. Part of that is because the two programs measure current differently. Slow noise was not compared." |

## SHAKE.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 365–371 | Place | Below line 372 |
| 376 | Keep | The middle columns already show 45% against 26% at 50% |
| 5, lead | Keep, as an addition | $1,677 + $2,050 − $870 = $2,857. A test needs the four dollar figures in the page, so do not remove them |
| 5, 21% | Reword | The draft's sentence does not fit inside the list. "It wins 59% of draws. Plans with Revision E on at least one joint group win 21%. Other plans with a changed copy win 6%, and other plans with a revised finger board 14%." |
| 200 | Keep, as an addition | 0.164 × 0.087 = 1.4 points; 0.164 × 0.137 = 2.2 points |
| 346, 434 | Keep at 434. Place at 346 | Line 346 is in a program table: below line 356 |
| 192 | Reword, place | The label is in `shake/report.py`. Below line 196: "The finger row is a share of a perfect source's own score, 81.7. The bought drive's 19 is about 15.5 jobs out of 100." |
| 419–423 | Reword, place | `test_firstjoint.py` compares this table with the bench program. Leave the numbers. Below line 424: "These limits are somewhat too low, because finger points were counted too heavily. They need a rerun." |
| 36, 37, 57 | Place | Add it as a new line below 37. Leave both definitions and the table. Plan counts are right: 37 + 19 + 7 + 1 = 64 |
| 358 | Keep | Replaces the whole paragraph's first two sentences. Keep its last sentence |
| 219, 232 | Keep, as an addition at 232 only | A test needs the words "55 inputs" |
| 11 and **208** | Reword | Do not delete the 53%, or "The 53%" refers to nothing. Add after line 11, and below the table at 209: "The 53% used monitor limits with no room for a hot motor. With that room the monitor did not help in our leg test. So the 53%, and the 28% when both fixes work, need a rerun." |
| 9 | Reword | "With 15:1 gears and a 20 ms brake the same fault moved the hand about 77 mm on both. With a 32 ms brake, the slow end for our stop boards, other simulated machines reached about 124 mm. The 83 to 85% is probably still too high for a 15:1 leg. A full rerun is not done." At 32 ms the 8:1 figures are 159 and 165 mm |
| 7 | Keep, as an addition | Without that machine: 123.3 and 119.6 mm |
| 428 | Reword | Keep the formula: First joint takes it from here. Add below it: "Use the program in `[First joint](FIRSTJOINT.md)`, not this formula alone. The formula counts even noise twice and reads about 1.7 times too high. The program counts it once, and tries both 9.7 and 5. If they disagree, the answer is "unclear"." |
| 430 | Reword | Only the n1 and r4 drawings say ground. "The maker's drawings of the n1 and r4 call it ground. Every board file we read connects it to reset, so those drawings are very likely wrong. Check it all the same: if it is ground, the reset lead does nothing." Source: [field revisions](../field/revisions.md) |
| 228, 346, label | Reword, place | Program tables. Below lines 230 and 356: ""Reset line" here means the reset line or its backup." |
| 300 | Reword | "Its stop input always works in the model." Add to the changed-copy sentence: "and so does its stop input" |
| 302 | Reword | "The model may also switch the watcher off to save its cost, and still count the shorter distance that the watcher gives." |
| 469 | Reword | Keep the link and the $1 agreement. Add: "It uses the same rules, so it shows that the arithmetic matches, not that the rules are right." |

## FINGERS.md and SMOOTHFINGER.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| FINGERS 3, 39 | Keep, at line 3 only | ±2 mN in the model against ±10 mN in the sheet |
| FINGERS 134 | Keep | Keep the paper link and the rest of the paragraph |
| FINGERS 69 | Keep | Replaces two sentences only. `test_documents.py` needs "4.7" and "For the c1 there is no figure" to stay |
| FINGERS 97 | Reword, place | Below the table: "The ±0.08 N of the GL30 is our estimate, about 0.003 N·m at the joint. One published 8:1 finger of another design read about 0.06 N·m. We are not sure that both are joint torques. Measure ours." |
| FINGERS 140 | Reword | The draft drops the warning about hands. "Set a low speed limit, and keep joint torque well below 0.525 N·m. That torque presses the tip with 15 N, the button's overload limit. The project's 0.70 N·m peak job would press with 20 N, so it does not suit this button. The speed limit must cover impacts, and we have not tested one. Keep hands out of reach." |
| FINGERS 142 | Keep | Three of three readers want the bench test, two of three before the c1 test. The procedure is still "not yet approved" |
| SMOOTHFINGER 98 | Keep | Leave "c1 noise is unmeasured" in place, a test needs it |
| SMOOTHFINGER 105 | Keep | The [noise page](../sensing/noise.md) says "apparently staff" for the thread |

## FORCESENSOR.md and TORQUECELL.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| FORCESENSOR 33 | **Reword** | "A resistor above the sensor fixes it for the TAL221: 200 Ω. Do not use this fix for the FSS005. 910 Ω leaves about 2.8 V, below the 3.3 V where its sheet starts. Our fingertip bench plan feeds the button 3.3 V and reads it with an ADS1220. In our model that converter gives 1,000 readings a second, too few for a 0.25 ms loop. So the fast FSS005 circuit is still open." |
| FORCESENSOR 127 | Keep | 3.3 × 5,000 ÷ 5,910 = 2.79 V |
| FORCESENSOR 24 | Keep | The sheet gives 15 N overforce for the 5 N part |
| FORCESENSOR 84 | Reword | One cell serves two sensors. Row name: "Hysteresis or repeatability (FSS005: repeatability only)". Below the table: "The FSS005's 1.0 gf is typical. Its sheet gives no hysteresis." |
| FORCESENSOR 81–85 | Place | Below the table, joined to the note above |
| FORCESENSOR 90 | Keep | 20 mN ÷ 9.81 = 2.0 gf. Keep the link. The 3.4% was not reopened |
| TORQUECELL 119 | Keep | The model file cites the maker's sheet, p. 3, for both times |
| TORQUECELL 62 | **Leave to card 8** | Edit B5 |
| TORQUECELL 22 | Reword | Too long for a cell. Cell: "**Measure cable drag first.** No sensor only if drag is as low as our guess". Below the table: "With our low guess of cable drag the error is 0.006–0.008 N·m, and grip strength needs no joint sensor. With the drag of one real tendon finger it is nearer 0.03 N·m, and a load cell at the finger end is needed. Light touch needs a fingertip sensor in both cases." Do not touch the row above, "geared servo": a test reads it |

## What the draft missed

- **The 53% and 28% also stand in `topics/WEAKOUT.md:136` and `RECOMMENDATION.md:105`.** Correct all three places together.
- **SHOWDOWN 111 says "1.8 to 4.7 codes" too.** It speaks of several boards, so it is not wrong, but it hides that only one channel reached 4.2 to 4.7.
- **FORCESENSOR 25 still pairs the FSS005 with the ADS131M02.** That pair needs the 2.8 V that line 127 now calls too low.

## Not checked

- No paper or forum post was reopened.
- I did not re-verify the draft's list of claims that "still stand", or its four rerun cards. None of them is replacement text.
- The dollar effects in SHAKE rest on the [second code review](../code-studies/shake-REVIEW.md). I redid its sums from its own inputs, not from the draws.
