# Review of the VIRTUALJOINT and REALITY corrections

**Do not paste [VIRTUALJOINT.md](VIRTUALJOINT.md) as written. Nearly all of its facts are right, but 17 of its 50 VIRTUALJOINT rows would break a test, because they change generated tables or sentences that a test looks for.** The same facts can go in as notes beside the tables. The words are below. Four rows belong to edit cards. No row brings back a settled mistake, but one REALITY sentence settles a question that the votes left open. Four voted changes are missing from the draft.

*2026-12-23. By reading code, stored rows and tests, and by hand sums. Nothing was run, no page was edited. Joint numbers are our simulation or estimates.*

**Three things to know first**

1. **All old sentences still stand on both pages.** Some quotes in the draft are shortened with "…", so search for a few words, not the whole quote.
2. **Never edit between `<!-- name -->` and `<!-- /name -->`.** `report.py` fills eight such blocks from stored runs: points, kinds, fastest, missed, ordered, healthy, layers, levels. `test_every_table_of_the_page_comes_from_the_stored_runs` fails on any hand change there. The first four headline bullets are such a block too.
3. **Some sentences outside the blocks are tested word for word** (`tests/test_joint_all.py`). Keep these pieces:
   - `106 of 154 runs turned bad. With a plain relay on the health wire in their place, 1 did`
   - `stopped on 1 of 28 machines`, `with about 27 A`, `falls 128 mm, against 59 mm without`
   - `the branch reached 46.8 V`, `three of the 40 machines`
   - the row `| Corrected | 39 mm | 10 mm | 38.7 V | stays |`, and the numbers of the prediction table. Its row names are free.

**Words.** *Yardstick*: the healthy planned stop that every faulty stop is compared with. *Card N*: an edit card in [guide/apply](../guide/apply/README.md). A card wins over the draft.

## VIRTUALJOINT.md, row by row

"Line" is the draft's number. R1 to R14 are the new words further down.

| Line | Verdict | Why |
|---|---|---|
| 12 | **Reword**, R1 | True, but it breaks the tested sentence. The [final verdict](../debates/relay-or-boards-FINAL.md) also wants the strict count: 42 against 13 |
| 92 | **Leave to card 5**, then add R2 | Card 5 replaces this sentence. The 413 mm is right: machine 3 moved 413.4, of which 324.1 beyond |
| 144 | **Reword**, R6 | Fact right (`faults.py:46` gives 0, `more.cpp:13` reads 0 as healthy). The row is generated |
| 8, 58, 60 (428 of 448) | **Reword**, R3 and R4 | Sums right: 444 − 16, 464 − 16, 434 − 16 = 418, 226 − 16 = 210. All three places are generated |
| 57, 47 (16 and 16 runs) | **Keep**, inside R4 | Already meant as a note below the table |
| 153 | **Reword**, R7 | "Was not played" is too wide: the back-up table lower on the page does play it, with strength 1 |
| 55 | **Reword**, R4 | Right: 8 arms moved 35 to 82 mm and scored 0.02 to 13 mm. Generated row |
| 6, 47 (691) | **Reword**, R3 | 699 − 8 = 691. The old words are generated and tested |
| 53, 85 | **Keep**, inside R4 and R5 | 302.9 − 162 − 95 = 46 mm. Medium: a hand sum |
| 194, 193 | **Reword**, R8 | Right: 7 + 21 = 28, and 106 + 21 = 127. Generated rows |
| 200 | **Reword**, R9 | True. But it drops why the table shows 1 when four machines missed wrong orders, and it leaves out the false health signal |
| 209 | **Keep** | 12.5 + 1 + 12 + 17 = 42.5, about 43 ms. This table is hand-written and its text is not tested |
| 214 | **Reword**, R10 | Right, but it loses `with about 27 A`. [CONFLICTS](../CONFLICTS.md) 26 points to the draft: use R10 instead |
| 245 | **Keep** | Checked: level 0 sends `hang`, which jumps to an empty address (`joint.rs`) |
| 239, 240 | **Reword**, R11 | Counted again: 11 differences, 4 of them frozen rows. So 44 of 44 and 37 of 44. Generated rows |
| 22 | **Leave to card 16** | Step D has the text |
| 7 | **Reword**, R3 | Generated, and tested word for word |
| 47–61, 80–89 (notes) | **Keep**, inside R4 and R5 | [FIXLIST](../code-joint/FIXLIST.md) F3: 8 to 23 mm, most likely 8 to 15 |
| 127–151 | **Keep**, inside R6 | `play.py:213` starts the yardstick at the order |
| 139, 156 | **Reword**, R6 | 0.45 × 16 = 7.2. Generated row; line 156 can stay as it is |
| 136 | **Reword**, R6 | "Resistor open" is only half right. Before the order the model reads like an open resistor, after it like an open lead. [No single break does both](../code-joint/boards-REVIEW.md) |
| 183–197 | **Keep**, inside R8 | |
| 257–258 ("about, to be repeated") | **Reword**, R12 | Words inside the cells break the tested rows |
| 258 (clamp) | **Reword**, R12 | Right: 38.7082 V with and without the clamp. But the row is tested, and card 5 searches for it |
| 270, 274 | **Keep**, inside R13 | |
| 6, 102–110 (watch time) | **Reword**, R3 and R5 | Right: 0.45 s, and 0.99 to 1.60 s for "brake never opened". Generated title and rows |
| 119 | **Keep** | Stored notices 591 to 688 ms, less 550 = 41 to 138 ms. 0.10 rad × 0.4 m = 40 mm |
| 201 | **Keep** | Machine 11 is the only spoiled one, and only with everything in place |
| 8 (80 stops) | **Keep**, inside R3 | |
| 52 | **Keep**, inside R4 | One fixed seed, 79 |
| 13 | **Keep** | The tested words survive. Leave the next sentence, "That is far too little work…", in place |
| 171 | **Keep** | WATCHMORE lines 10 and 118 agree. Three of the four had a person pushing |
| 117 | **Leave to card 16** | Same content, step D |
| 120 | **Keep** | 11 + 27 + 26 = 64 |
| 118 | **Keep** | It changes another sentence than card 14, and leaves the words that card 7 will look for |
| 96, 157 | **Keep** | All six counts are in HOLDARM's tables |
| 34 | **Leave to card 5** | Card 5 has a whole section. Do not add "weakest brake": the [index](../guide/apply/README.md), clash 8, wants "a 4 N·m brake" |
| 215 | **Keep**, without its last sentence | 87 and 29 mm are stored. The page already says "One moment, so not a reason to remove it" |
| 216 | **Reword**, R14 | 44.4 to 49.1 V is not "our estimate". It is the data-sheet range at 25 °C, by the [supply review](../code-joint/supply.md). The maker's sheet was not opened |
| 260 | **Reword**, R14 | Right in substance. "We assumed" hides that it is the middle of the same range |
| 224 | **Keep** | 200 µV ÷ 0.25 mΩ = 0.8 A. The chip value is from the library |
| 268 | **Keep**, inside R13 | (16.51 − 2.57) ÷ 1.225 = 11.4 A; (16.51 + 2.57) ÷ 1.225 = 15.6 A. Three votes |
| 273 | **Keep** | The test accepts any row name |
| 279 | **Keep** | Commit `f9445748` of 2026-12-22 holds the same checksum. If card 7 is applied, it changes a later sentence here |
| 293 | **Keep** | Write "In healthy runs the current sensors are perfect". Cards 5 and 10 add bullets around it; all fit |

## New words for VIRTUALJOINT.md

**R1.** Line 12. Replace the last two sentences, from "With a plain relay" on:

> With a plain relay on the health wire in their place, 1 did. **Do not read that as "a relay is enough".** It was an ideal, very fast relay, and in 28 more runs the motor stayed powered behind the closed brake: 7 with a frozen drive, and 21 in planned stops, where nobody told a working drive to let go. If a powered motor counts as bad, the relay has 42 bad runs of 154 and both boards have 13. This comparison must be repeated before it can say what our boards are worth.

**R2.** Line 92, after card 5's new text:

> The column also leaves out the healthy stop itself. In the worst of these runs the hand moved 413 mm in all.

If card 5 is not applied, use the draft's own text for line 92.

**R3.** Four new bullets directly after `<!-- /points -->`:

> - **Do not quote the 25 mm counts above.** Eight of the 699 runs were compared from the wrong place, so 691 is the right count of these runs. Our healthy stop is also about 8 to 23 mm too long by hand. When that is repaired, 691, 44 and 249 will probably fall.
> - **444 of 464 includes 16 empty runs.** The fault "output stage ignores off" was planted with strength zero. Without them it is 428 of 448. In at least 80 of these the broken part was never needed, so they show only that a planned stop works without it.
> - **"Stopped" means that the brake had closed or the motor was off.** It does not prove both.
> - **"Unnoticed" and "no effect" hold only for the time we watched,** 0.45 s after most faults.

**R4.** After `<!-- /kinds -->`. Card 5's label goes there too, in either order:

> **Do not quote the 25 mm and "beyond" columns.** Our healthy stop is about 8 to 23 mm too long by hand, so most of these distances are too small. A few are too large (cut supply wire, lost battery). For faults during a planned stop the direction is open.
>
> - **Joint sensor slipped while off:** 0 within 25 mm, not 8. The comparison began in the wrong place.
> - **Stop parts:** 16 of the 256 runs never had their fault. Without these the row is 15 faults, 240 runs, 220 stopped, 210 within 25 mm. The row above it becomes 28, 448, 428 and 418.
> - **Two or three at once:** in 16 runs an output stage that should ignore "off" was healthy by mistake. 16 more repeat another row.
> - **Messages:** "orders lost" used one random pattern for all machines, so count it as about one test, not 16.

**R5.** After `<!-- /fastest -->`, and the second sentence also after `<!-- /missed -->`:

> **Do not quote the "beyond" columns** (our healthy stop is too long, see the note below the first table). The 244 mm for a cut supply wire is mostly the ordered move itself; by hand about 46 mm are wrong motion.

> These distances are where the hand was when our runs ended. Drifting orders were still growing.

**R6.** After `<!-- /ordered -->`:

> - **Output stage ignores off: not tested.** The fault was planted with strength zero.
> - **Reset lead broken: no real break.** Before the stop our model reads the lead as healthy, after it as low. No single break does both. A broken lead should be noticed at once; that was not played.
> - **Watcher decides nothing:** the test question came at whole seconds. At a random phase about 7 of 16 would be caught within our 0.45 s by hand, the rest within 1 s.
> - **For parts whose failure the board notices at once, the distances are too small:** the comparison starts 50 ms late.

**R7.** Line 153, first sentence only. The sentences after it stay:

> **Several dead parts stay silent until they are needed:** the branch switch, the force sensor, and a reset lead whose resistor is open. An output stage that ignores "off" was not really played in this table. By reading the code it would stay silent too, with the motor still on.

**R8.** After `<!-- /layers -->`:

> **These counts will be repeated.** They hide a motor that stays powered behind a closed brake: 28 more runs with the relay, and 21 more with both boards gone. The relay in this table is ideal: it has our own 0.17 to 0.29 ms timer and fast brake circuit, not a relay contact. One fault in the list was never planted.

**R9.** Line 200, the whole bullet:

> - **The fast relay closed the brake nearly as often as both boards, but it cannot switch the motor off.** In 28 runs the motor stayed powered behind the closed brake. In 21 of these a robot computer that says "off" should cure it. In the 7 with a frozen drive only a reset or a supply cut can. In those 21 our simulation also closed the brake for the relay, on an ordered stop.
> - **The relay believes the drive.** It needs our changes in the drive, because they make the health wire go quiet. With a health signal that always looks healthy, it is no better than having no boards: 119 bad runs of 154.
> - **It misses wrong orders.** Four of the seven machines no longer noticed them at all. Three of those four were already past 25 mm with the boards, so the table counts only one. A real relay contact is slower, and that was not played.

**R10.** Line 214, the whole bullet:

> - **Cutting the supply is the last resort, and it can be done in two places.** The test took away the branch switch and the main contactor together. The motor was then still pushing against the closed brake when our run ended, 0.45 s after the fault, with about 27 A that makes torque. The whole current is about 77 A by hand. That needs five things broken at once: the three in the table and both switches. The contactor alone should end it after about 43 ms by hand, but it stops every joint.

**R11.** After `<!-- /levels -->`:

> Eight of the 52 pairs compare a crash with a freeze (next point). Without them it is 44 of 44 with the same outcome, and 37 of 44 with the same part first. Four of the seven differences left are the silent robot computer.

**R12.** Below the three-joint table, after card 5's label:

> The three distances use the healthy stop that is too long, so they will be repeated. The 38.7 V says nothing about the clamp. It starts at 40.8 V, and the run with a working clamp gives the same 38.7 V.

**R13.** Below the prediction table, before "Made 2026-12-22":

> **No distance here is clear space.** They were made with 0.18 kg·m², and without a working brake the arm falls all the way.
>
> - The planned stop is about 8 to 23 mm too long by hand, because our robot computer did not order the torque for slowing down. "Further than the planned stop" is too small by the same amount.
> - The holding current depends on how the arm arrived: about 11.4 A after lowering, up to 15.6 A after lifting, by hand. Read it both ways.

**R14.** Lines 216 and 260. The sentence on 47.8 V in line 216 stays:

> Line 216, after "48 V instead of 41 V.": That value mostly returns the voltage of the protective diodes in our model, drawn between 44.4 and 49.1 V.

> Line 260: replace ", only 1 V under the drive's own limit." by ". That is the diode voltage in our model, 46.75 V, so the 1 V of room under the drive's own limit is not a result."

## REALITY.md, row by row

`tests/test_reality.py` checks this page's tables and a few counts. None of the four edits touches them.

| Line | Verdict | Why |
|---|---|---|
| 115 | **Reword**, R15 | The numbers are right: Table 5 gives 4.3 to 5.5, mean 59.7 ÷ 12 = 4.98, beside a setting of 0.6 (read through a page tool). But "So it is probably real" goes too far: [reality/SECOND](../reality/SECOND.md) lists this as undecided |
| 119 | **Reword**, R16 | Sums right: 1.3, 1.5 and 2.9 N·m. But the draft leaves the bold headline, which says the opposite of its new text. The table row for conclusion 5 (line 127) says it again |
| 113 | **Keep** | The paper says 70 % less static friction without the sealing rings, in one robot's joint motor. Its table prints the unit as N |
| 131 | **Keep** | 1.1 ÷ 0.37 = 3.0, 1.8 ÷ 0.37 = 4.9. The maker's sheet was not reopened here |

**R15.** Replace "We do not know why; the units may differ." by:

> Another study found a similar gap on this kind of robot: 4.3 to 5.5 beside a setting of 0.6. That makes a mix-up of units less likely. The cause is not known.

**R16.** Replace the bold headline by "**In our fit of a walking leg, the motor's own inertia took more torque than dry friction.**" Then add the draft's text at the end of the paragraph, but with "Another whole-robot fit found about two to three times less inertia". In line 127, "rotor inertia was larger" becomes "rotor inertia was larger in our fit".

## Missing from the draft

| Place | Add | Votes |
|---|---|---|
| Line 230, "Still open" | "The 9 ms rule behind this is under repair: a joint at rest can trip it too. Whether a late cut follows a reset is not decided." The draft calls this line "still standing" | [CONFLICTS](../CONFLICTS.md) 3 |
| Words | "**Health wire stuck healthy:** false pulses go on. A wire stuck at one level goes quiet and closes the brake." | 3, [smallest stop](../followup/smallest-stop-COUNT.md) 8 |
| Under the prediction | "No distance here is clear space": now in R13 | 2, [reality](../reality/SECOND.md) 7 |
| Words, "Permission" | One table of the four clocks (20, 30, 50, 100 ms), saying which acts first. No text exists yet. Keep 20 ms | 2, [two joints](../wave3/twojoints/SECOND.md) 4a |

## Order

1. Card 5's labels, card 20's sentence and card 16's step D.
2. R1 to R14 and the rows marked "keep".
3. `test_joint_all.py`, then the link check in `test_documents.py`. By reading, both should pass.

## Not checked

- No test was run.
- The estimate that up to 45 runs may cross 25 mm, the 0.8 A, the 107 mrad and the 77 A come from library reviews. I repeated the last step of each sum at most.
- The 28 and 21 runs were not recounted from the stored rows. The stop board and scoring reviews counted them.
- Whether other main pages repeat the old sentences.
