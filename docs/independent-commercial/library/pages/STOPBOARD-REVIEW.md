# Review of the draft corrections: STOPBOARD and BOARDFIRMWARE

**Do not paste the [draft](STOPBOARD.md) as it stands. All its old texts are still in the pages, word for word, and most of its findings hold. But 13 of the lines it edits would break an existing test, four texts carry links that break when pasted, and one brings back a settled mistake: a supply cut "about one second later".**

*2026-12-23, one reviewer. Reading and hand sums only. No test was run; "breaks a test" is a prediction from reading the test. Project numbers are simulation or estimates. Nothing here is a decision of the owner.*

**Words.** *Card N*: an edit card in [guide/apply](../guide/apply/README.md). A card wins over the draft. *Made table*: a table that a script writes from stored results. A test compares it with the page letter by letter. *Reset lead*: the wire that switches a drive off. *Clamp*: a resistor that burns braking energy.

## Four things to know first

1. **Never edit a made table by hand.** In STOPBOARD these are the wire table, the part table, the limits table and the safeguard table (`tests/test_stopspec.py`, class `Page`). In BOARDFIRMWARE it is every table between `<!-- name -->` marks (`tests/test_boardfirmware.py`, `test_page`). The draft edits them at STOPBOARD 149, 280, 286, 287, 290, 291, 292, 295, 297, 300, 302 and at BOARDFIRMWARE 117.
2. **Do not change `limits.json` or `walk.py` instead.** The locked prediction stores a fingerprint of both ([card 2](../guide/apply/win-02.md), section 3). So the corrections go into notes below the tables. The words are given here.
3. **Four links break when pasted.** From a topic page, `../../topics/BOARDFIRMWARE.md` leads nowhere. Write `BOARDFIRMWARE.md`. The link to `pins.csv` needs three `../`, not four. Remove the code marks around links. `tests/test_documents.py` checks links. Broken: STOPBOARD 79, 180, 244 and 414. Code marks only: 176, 361, 366.
4. **"68 pins" must stay on the page.** The test looks for those exact words. The draft's row 79 removes them.

## BOARDFIRMWARE

| Line | Verdict | Reason, and exact words if changed |
|---|---|---|
| 1, 7 | **Keep** | 10 + 7 = 17. Correct |
| 29 | **Reword** | The review lists 12 such numbers and I found a 13th (0.15 rad/s): "**The limits in its table are checked against a checksum** all the time. More than ten others, such as the lowest brake current, are plain numbers in the code and are not." |
| 117 | **Reword, move** | The finding holds: `faults.py` 46 gives 0, `more.cpp` 13 reads 0 as "not broken". The row is in a made table. Put this directly below `<!-- end -->`: "**Ignore the row "output stage ignores off".** The fault was planted with strength 0, so it never happened. The row shows seven healthy planned stops. It must be repeated with strength 1." |
| 6 | **Reword** | Counts confirmed in `injoint.json`: error 75 in 7 of 7, error 67 in 7 of 7, error 75 in all 4 stopped slips. The draft leaves "the virtual joint is not final" standing, against its own row 226. Whole bullet: "**Same stops as the modelled board, and the same misses**, on 7 fresh machines and 9 faults. In three of the nine the drive's own check spoke first whenever anybody did, so they say little about our rules. Neither board noticed a slipped motor angle sensor on 2 of the 6 machines where it did something. Provisional: these runs are older than the finished virtual joint." |
| 121 | **Keep** | Confirmed: in these 7 machines no motion rule is stored as first. It was first once among the 3 development machines. Keep the page's last sentence, "They do not show that the rules are good" |
| 5 | **Reword** | "Never run" is more than the source says. Add: "The joint and emulator runs set the wait before judging the brake current to 0. The program's own wait is 0.6 s." |
| 146, both rows | **Keep, as one bullet** | Both change the same bullet. Order: "**Each bad fact leads to its stop** ...", then "A healthy joint keeps running **as long as the facts are right** ...", then the known gap. Code confirmed |
| 147 | **Keep** | `f.warm` does not ask for a readable order |
| 148 | **Keep** | `T_READY`, then the turning test. Code reading, not run: add "(code reading, not run)" |
| 174 | **Keep** | 1,200 × 0.5 ms = 0.6 s. Keep the semicolon at the end |
| 176 | **Keep** | 6.283 ÷ 4,096 ÷ 0.005 s = 0.31 rad/s, limit 0.15 |
| 222 | **Keep, last in line** | Card 2, edit 8, adds text to the end of the same line. Put the card's text first. Say "by nothing in today's program" |
| 219 | **Keep** | |
| 226 | **Keep** | Dates confirmed: comparison 20:33 UTC, joint marked final 21:12 UTC. Keep the page's sentence about hashes |
| Missing item: pause | **Keep** | Chain confirmed: `stop()` keeps the first reason, so the drive's note "stop wire open" is not recognised as our own doing |

Card 16 also adds one bullet after "A flooded bus". It fits beside all of these.

## STOPBOARD: the stop itself

| Line | Verdict | Reason, and exact words if changed |
|---|---|---|
| 177, the cut | **Reword** | "About one second later" fell: the [final verdict](../debates/switch-per-FINAL.md) sets no wait, because motor heat was undercounted. "Clamp on without cause: cut at once" also fails, because a working clamp looks the same. See text A |
| 177, contactor | **Keep** | ±200 µV ÷ 0.25 mΩ = 0.8 A. The TI sheet gives it for 6 to 30 mV, 24 to 120 A. It applies if the board uses the switch chip's current output, as `signals.csv` plans |
| 180 | **Reword** | Link. "The current rule ran only in [VIRTUALJOINT](VIRTUALJOINT.md) and in `[our program](BOARDFIRMWARE.md)`." |
| 110 | **Reword** | The draft drops the neighbours. "With a loaded joint that happens in every fault stop, and the branch's other joints drop onto their brakes too. In the program it probably happens after nearly every reset, loaded or not, because one step of the angle sensor counts as motion (not run)." |
| 108 | **Reword** | The draft warns but leaves the rule in use. Add: "**Not usable yet.** A clamp doing its job looks the same: by hand, more than about 800 W of braking for 20 ms, with a battery that takes nothing, would reset the joints and cut the branch. Proposed, not tested: count the excess only while the branch is below 39 V, where the clamp must be off." |
| 174 | **Reword** | True: 3 votes that the board never asks. "Drive is well" must mean "running". "The board listens for 3 ms for the drive's answer to the robot computer. If the drive says that it is running, only the wire is broken: the joint pauses. If it says anything else or nothing, reset." |
| 176 | **Keep, links** | HOLDARM lines 6 and 8 give 18, 5 and 20 of 20 |
| 361 | **Split** | First sentence: leave to card 2, edit 5. Second sentence: "The careful planned stop in rule 3 is simulated ([HOLDARM](HOLDARM.md)) but not in the program, and 5 of 20 arms with a dead brake still fell." |
| 357 | **Reword** | The paragraph is about the paper model. There the reset comes 45 ms after the brake order (`walk.py` 117 to 120), not after 40. See text B |
| 366 | **Reword** | "0 of 28" is an earlier *scoring* of the same machines, not another set (WATCHMORE 118). "False stops: no rate is known. In simulation today's board stopped 4 of 28 healthy machines, three of them while a person pushed or lifted ([WATCHMORE](WATCHMORE.md)). Another set gave 1 of 28 ([VIRTUALJOINT](VIRTUALJOINT.md)). A stop board that trips often makes falls more likely." |

**Text A, for line 177, first sentence:**

> **After a reset, today's design and program cut the branch** if the joint still moves 9 ms later or the reset lead did not go low. **Proposed, not built:** cut at once only on a short or if the reset lead did not go low. Motion after 9 ms is no reason to cut, because one step of the angle sensor already counts as motion. Whether a late cut follows every reset is **not decided**, and no waiting time is set. In our three-joint runs without the early cut the neighbours moved 0.2 to 3.3 mm farther.

**Text B, for line 357, the sentence "A pause now ...":**

> Without an angle, the model now closes the brake and resets the drive 45 ms later. In other pauses it opens the stop wire and resets the drive if its pulses go on. The compiled program resets a drive without an angle about 40 ms after the signal ends. In other pauses it probably resets a drive that obeys as well (code reading, not run).

## STOPBOARD: breaks, checksum, start test

| Line | Verdict | Reason, and exact words if changed |
|---|---|---|
| 3 | **Keep, place it** | Put it after "None of those 6 weakens the stop by itself." The test needs the count sentences unbroken |
| 9 | **Leave to card 2**, edit 5 | Same content |
| 5 | **Keep** | 13 names in `STORED`, two ways each: 26 |
| 11 | **Keep** | |
| 261 | **Split** | Main sentence: cards 2 and 14, merged as the [index](../guide/apply/README.md) says, clash 6. The draft's "The program does not contain this test." goes at the end of the paragraph |
| 239 | **Leave to card 2**, edits 2 and 3 | |
| 255 | **Leave to card 2**, edit 1 | The draft lets the arm rest "against a stop". Its "22.5 N·m at the heavy joint" also lacks the net rule. On a level arm pushed up, only 1.5 − 1.15 = 0.35 N·m reaches the brake |
| 241 | **Leave to cards 14, 15, 7**, in that order | |

## STOPBOARD: parts and electrical

| Line | Verdict | Reason, and exact words if changed |
|---|---|---|
| 312 | **Keep** | TI table 7-1 opened. This table is not a made one |
| 280 | **Reword, move** | See note 1 below |
| 186, both rows | **Reword as one** | mayr p. 18 and p. 21 opened: 90 ms is AC-side switching; a diode is "approx. 6 – 10 times longer". See text C |
| 190 | **Reword** | The table is our simulation, so a mixed "90–200 ms" is wrong there. Row label: "Diode only, if 90 ms is right". Leave the numbers |
| 321 | **Keep** | Use: "20 ms with peaks below 1200 V, 90 ms with AC-side switching". This table is not a made one |
| 159, 190, 191, 296 | **Reword** | Put below the table at 194: "If the maker's slower diode figure is right, the other times on this page that use this coil are too short as well. By hand the chosen clamp would then give 28 to 41 ms. Only a bench can tell." Source: [compare page](../blind/brake-time-COMPARE.md) |
| 192 | **Keep** | This small table is not a made one |
| 295, 297, 300 | **Move** | See notes 2 and 3 |
| 198 | **Keep, small change** | Sum confirmed: 2.5 + 3 × 0.84 ÷ 3 = 3.3 A; the [count](../followup/brake-low-supply-COUNT.md) has 3.4. Start with "On a four-joint board, with three more brakes held open, ...". A heavy branch has two joints: 2.8 A |
| 265 to 302 | **Reword** | Do not add rows ([card 14](../guide/apply/win-14.md) says the same). Keep the heading. See note 7 |
| 286, 287, 290, 291, 292 | **Move** | See notes 4 to 6 |
| 302 | **Move** | See note 8. Sum confirmed: 110 ÷ 72 gives 78% |
| 240 | **Keep, after card 2** | Card 2 extends the same sentence. The draft's text goes behind it. 37.8² ÷ 15 = 95 W |
| 322 | **Keep** | TI 8.3.3.2 opened: about 100 kΩ |
| 228 | **Keep, plus one sentence** | (4.504 × 180 + 151.5) ÷ 0.95 ÷ 24.8 = 40.8 A, twice is 82 A. Line 224 says "Unchanged from SHORT and PACKAGE". Add there: "except the heavy peak, summed again on 2026-12-23." Change SHORT 113 the same day |
| 34 | **Leave to card 4**, edits A to C | The separate logic feed is right (3 votes) but needs its own change, because it alters the break tables |
| 234 | **Leave to card 4**, edit D | If the cure for the start-up fault is accepted first, use the draft's text and skip edit D. The draft's cure is right: brakes stay behind the contactor |
| 71, 328 | **Keep** | From the MA600 sheet, Rev 1.0. The MA600A stays unverified |
| 68, 69 | **Keep** | 3 votes for the n1, 2 for the c1 |
| 149 | **Move** | Made table. Put below line 155: "**24 V brake rail, "low"** was tried only at 0 V. A rail that only sags was not tried. Proposed: under 21.6 V open no brake and ask for a planned stop; under 14 V close this board's brakes. The delay is open." |

**Text C, for line 186, from "Mayr's 20 ms" on:**

> Mayr measured 20 ms with a circuit that keeps the voltage peaks below 1,200 V. He does not give the voltage he used, and says that other voltage limiters make it slower (B.8981.EN p. 18). His table gives 90 ms for AC-side switching, which we took for a plain diode. His text says a diode takes about 6 to 10 times longer than fast switching (p. 21): 120 to 200 ms by hand.

### Notes to put below the limits table, above "The drive's voltage limit is settled"

> **Read these rows with care.** The table is made from `limits.json`, so corrections stand here. None is simulated.
>
> 1. **health_lapse is too tight.** The timer chip restarts on one edge direction only. A healthy drive then leaves up to 0.206 ms between usable edges, and the timer may end after 0.17. Proposed: 47 kΩ and 10 nF, about 0.44 to 0.55 ms. The program's own 0.23 ms must rise with it.
> 2. **brake_grip is an expected range, not a guaranteed limit.** Try 45 ms as a stress case. The early end of brake_to_reset leaves only 2 ms after it. Set that time again after timing a real brake.
> 3. **brake_open should be 200 ms.** 140 ms is the maker's guideline and the lower end of his range, 140 to 210 ms. The program still uses 140.
> 4. **brake_short** is not checked in the first 0.6 s after opening in the present program. It could be checked from the first step, because a healthy coil never reaches 5 A.
> 5. **reset_acts** ends when the drive's processor accepts the reset. The transistors are off at about 0.014 ms, or 0.073 ms in our slow case (hand sums, not proven limits).
> 6. **reset_ratio:** the program divides by a fixed 3.3 V, not by the drive's own supply. A drive supply a little off, or a shift between the two grounds, can look like a broken lead.
> 7. **Not in this file:** brake current under 0.4 A while holding means coil or wire open; off its path 0.10 rad; faster than ordered by 1.5 rad/s; over speed 10 rad/s; motor and joint angle disagree by 0.065 rad; branch current 85 A. The path and over-speed limits are for arms and standing. They probably stop a walking leg.
> 8. **precharge:** 110 ms fits two heavy drives. Four reach about 78% by hand. End it by the measured voltage, with a time limit.

**Watch note 1.** The newest count, [emissions](../wave3/emissions/SECOND.md), votes to study 24 kΩ with 10 nF. That keeps the *old* floor of 0.17 ms: its shortest pulse is 0.176 ms. It does not cure the one-direction fault, which needs more than 0.206 ms. So 47 kΩ stands here. It also stays under the 50 kΩ that one emissions reviewer wants as a maximum.

## STOPBOARD: things that exist now

| Line | Verdict | Reason, and exact words if changed |
|---|---|---|
| 414 | **Keep, link** | "The real program is written and runs in an emulator (`[BOARDFIRMWARE](BOARDFIRMWARE.md)`). It has not run on a processor, and a desk review suspects faults in it." |
| 79 | **Reword** | See text D. Six signals without a pin: confirmed in both lists |
| 374 | **Keep** | |
| 244 | **Reword, before card 14** | Right by 3 of 3 votes ([orders3](../wave3/orders3/SECOND.md)). "After any stop, a person releases the stop button, holds a separate start button for 100 ms and lets go, and the robot computer asks for the start (`[BOARDFIRMWARE](BOARDFIRMWARE.md)`)." Card 14, edit K, searches for the old sentence. Put its text, from "**The angle record:**" on, behind this one |
| 74 | **Keep** | This wire table is not a made one |
| 393 | **Reword** | The [final verdict](../debates/relay-or-boards-FINAL.md) names a small guard first. "**Proposed: draw nothing yet.** The first candidate for a loaded bench joint is a small guard without a processor, if a repaired comparison agrees. The logic board comes before a joint works unwatched, once its false stops are repaired." Delete the old second sentence too |

**Text D, for line 79.** Keep "We counted 48 pins for two joints and 68 pins for four" with its link. Add after it: "The start button adds two, 70 in all." Replace "We have not assigned pin numbers." with:

> The pins of the 100-pin part are assigned in `` [`pins.csv`](../../../independent/commercial/studies/boardfirmware/pins.csv) ``. Six signals still have none: the test outputs for clamp and power watcher, two temperatures, the switch's fault line and the voltage before the switch.

## What the draft misses

| Line | Add or change | Source |
|---|---|---|
| STOPBOARD 365 | "With loaded joints every fault stop now does this." Add: "In the program probably nearly every reset does (not run)." | [CONFLICTS](../CONFLICTS.md) 3 |
| STOPBOARD 182 | Add: "Waiting is right for a frozen drive and wrong for a wild one. Neither is simulated for a small guard." | CONFLICTS 6 |
| STOPBOARD 205 | "It fails if ..." Add: "The check of the reset lead trips earlier, at 0.09 to 0.23 V of shift by hand, so hard work may stop a healthy joint. Not simulated." | CONFLICTS 34 |
| STOPBOARD 176 | Add: "In a planned stop a healthy drive should first bring the arm to rest, if the risk assessment allows." | [brakes](../brakes/SECOND.md) 6, 3 votes |
| STOPBOARD 289 | The draft lists it under "still stands". The 20 ms and 29 J do. The rating "50 to 72 J" does not: about 170 J in one stop. It is in a made table, so add it as note 9 | CONFLICTS 13 |
| STOPBOARD 72 | Card 17 adds "No end resistor fitted" | [card 17](../guide/apply/win-17.md) |

## What this review does not cover

- **Not opened again:** the field files behind 68 and 69, the MPS tables, the DGUV sheet, the stored HOLDARM runs, and most vote counts' own sources.
- **The merged texts were not tried on the pages.** After pasting, run `test_stopspec.py`, `test_boardfirmware.py` and `test_documents.py`.
- **All program faults are code reading.** Each needs its light test first.
- **A tool slip:** I once typed `python3 --version`, and used `awk` and `paste` to view text. No script was run and nothing else was written.
