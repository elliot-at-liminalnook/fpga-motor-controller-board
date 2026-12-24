# Review of the drafted corrections: RECOMMENDATION, WHERE-CUSTOM, REV-E-ADVICE

**Do not paste the [draft](RECOMMENDATION.md) as it stands. Of its 45 rows, 10 can be used as written, 34 need the words below, and 1 belongs to a card.** Its facts are mostly right. Five things would do damage:

1. **It brings back "8 or 9 cells is open".** The [final vote](../debates/battery-FINAL.md) says: plan on 8, buy none.
2. **It withdraws the fast-crouch miss completely.** The 3% was wrong, but by hand that crouch still fails on a bad day at our 60 A setting: 53.6 N·m needed, 48 available.
3. **It quotes a result that its source page no longer holds:** the monitor's "7 of 14" healthy machines, and "5 of 7" at 0.09 A.
4. **It makes REV-E-ADVICE too long.** That page has exactly 700 words, and a test allows no more.
5. **It would fail a test in more places than it says.** Nine of its rewrites remove a sentence that `test_fresh2.py` looks for; it warns about one. Eight of the nine can keep the sentence and add the correction after it.

*2026-12-23. Reading, text search and hand sums only. No test, program or simulation was run, so "would fail" is a reading of the test code. Every distance and count is our simulation unless marked. No main page was edited.*

## How I checked

- **Old text.** Every quoted sentence of the draft still stands word for word in its page, by text search.
- **New text.** Compared with the newest counts, the final verdicts, [CONFLICTS](../CONFLICTS.md), [BRIEF](../BRIEF.md), [MISSED](../MISSED.md) and the topic pages as they are tonight.
- **Cards.** Only cards 2, 4, 5 and 6 of the [apply folder](../guide/apply/README.md) touch RECOMMENDATION. No card touches WHERE-CUSTOM or REV-E-ADVICE.
- **Tests.** I read `test_fresh2.py` with `studies/fresh2/published.py`, `test_latest.py`, `test_documents.py` and `test_first_steps.py`.

**Verdicts.** *Keep*: paste the draft. *Reword*: use my words instead. *Leave to card N*: that card has the text. No row is dropped whole; two lose a part (113 and REV-E-ADVICE 20).

## RECOMMENDATION.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 30, leg | **Reword** | See [A](#a-line-30-the-leg) |
| 31, noise | Keep | SHOWDOWN lines 3 and 58 say the same |
| 34, closed actuators | **Reword** | Keep the bold sentence, a test needs it. After it add: "That holds for low-priced units. At CubeMars list prices the saving disappears." |
| 41, button first | **Reword** | "First bench-test one padded force button, about $111–130 in parts, not counted in this row. It decides whether gentle fingers are worth pursuing." The row's $298 does not include it |
| 44, relay | **Reword** | See [B](#b-line-44-the-stop-boards) |
| 68, shaft | **Reword** | See [C](#c-line-68-the-output-shaft) |
| 70, fingertip | **Reword** | "plus a force sensor in each fingertip. One button costs about $111–130 and senses pressing only. The two-button tip we simulated costs $193–230, and its sideways sensing is unproven. Without one, even a perfect drive passed 0 of 24 gentle-force tests, on a cable finger with friction." The vote was to [buy one button](../sensing/SECOND.md) |
| 71, brake | **Reword** | Add: "This brake holds nothing once the gear or coupling breaks. A heavy arm that could ever come down on somebody also needs a second holder after the gear. Even two are not shown to be enough near people." Without the last sentence it reads like a permission |
| 72, one joint | **Reword** | See [D](#d-line-72-stop-one-joint) |
| 73, branches | **Reword** | "Use 1.0 Ω for two heavy joints. Give a whole leg two branches, each with its own fuse, diodes and clamp: the three hip joints on one, knee and ankle on the other." The split is part of the final verdict. Card 4's new line about the main fuse goes after this line |
| 74, cells | **Reword** | See [E](#e-line-74-the-battery) |
| 74, short | **Reword** | See [E](#e-line-74-the-battery) |
| 80, 40 to 50% | **Reword** | "With that check alone, Revision E is still clearly better between about 40 and 50% of full voltage on a heavy joint. In simulation a second firmware rule closes that gap in distance off the path, but it is not ready (below)." |
| 83, 3 A | **Reword** | "Revision E noticed a sensor 3 A wrong in 48 of 48 simulated runs, and moteus in none, with limits fitted to each drive. The 48 runs are 8 machines. With the same limits on both, neither saw it." The draft puts "on 8 machines" inside the tested sentence |
| 84, monitor | **Reword** | See [F](#f-line-84-the-monitor) |
| 87, 77 mm | **Reword** | Old sentence unchanged. After it add: "That needs a 20 ms brake. With 32 ms a later study gives 124 mm." |
| 87, 960 faults | **Reword** | See [G](#g-line-87-960-faults) |
| 89, believed voltage | **Reword** | Old sentence unchanged. After it add: "A second firmware rule raises moteus to 197 of 240, but 45 of those came after more than 2 ms." It says the same as the draft and keeps the tested words |
| 89, current sensor | **Reword** | See [H](#h-line-89-a-stuck-current-sensor) |
| 88–89, late voltage | Keep | 4,561 cycles needed, 4,250 allowed. The next update comes 25 µs later (170 MHz, 20 kHz). "Probably" must stay: nobody logged the write |
| 97–105, shares | Keep | The [second reading](../code-studies/shake-REVIEW.md) puts the free-time lead over a changed copy near $2,900 instead of $1,677. That is still thin |
| 106, 83 to 85% | **Reword** | See [I](#i-line-106-the-leg-limit). The draft loses "on every route" and the link |
| 110, four faults | Keep | Three votes agree that the lock stays open. Keep the old ending "and not yet tried on a board" after "Those are repaired" |
| 111, pauses | **Reword** | "The outside board stopped 3 of them. All three were pauses: the brake closed and the drive kept its torque. Our stop board, as designed, lets the drive go after 45 ms, so there they would be full stops. All came from noise on the fault wire, and we made up how much noise there is." |
| 112, slips | Keep | Sum repeated: 10 × 450 rad/s × 50 µs + 0.02 = 0.245 rad, against 0.157 rad for the largest slip |
| 113, frozen drive | **Leave to card 5**, except the ending | See [J](#j-line-113-the-frozen-drive) |
| 114, damping | **Reword** | Add: "With 20% less damping and 10% more stiffness, only 111 of 160 were caught at 10 ms." The 111 needs both changes |
| 114, rubber block | **Reword** | Same text, but the link must be `topics/LANDCATCH.md`. The draft's `../../topics/LANDCATCH.md` points outside the folder from the main page, and `test_documents.py` would fail |
| 115, 169 and 187 mm | **Reword** | Leave the sentence, as cards 5 and 14 say. After it add: "The 169 mm is only where our run ended, 0.45 s after the fault. Drifting orders would have gone on." The draft loses "every guard on all 16 machines" |
| 116, top speed | **Reword** | See [K](#k-line-116-a-fault-at-top-speed) |

### A. Line 30, the leg

**The draft is right that 12 rad/s was the wrong speed.** `checks.json` joins 53.55 N·m to 12 rad/s, and the knee's own peak is 3.75. But the [leg load count](../legloads/SECOND.md), row 8, has three votes for this fact: at 60 A about 48 N·m is available on a bad day. That is 48 ÷ 53.6 = 0.90, so 10% short.

- **Old:** `Our 43.5 kg simulated robot misses its worst case by 3% in a fast crouch and by 28% holding a half crouch.`
- **New:** `On a bad day (weak motor, more winding resistance, double gear friction) our 43.5 kg simulated robot misses by 28% when it holds a half crouch, because the motor overheats. If a program eases the motor's torque after each stop, the miss is 7%. Drag inside the motor is not counted, so both may be worse. By hand, a half-second crouch is about 10% short at our 60 A setting, so crouch more slowly. (We first gave 3%, from a speed this knee does not reach.) Do not expect it to climb stairs or catch a hard stumble.`
- The rest of the cell stays. The last sentence also has three votes, and the draft missed it.

### B. Line 44, the stop boards

**The draft says "a small board without a processor may then come first".** The vote was 3 to 0 for naming it as first candidate, under a condition. CONFLICTS 1 has a text; this one adds the count of 13.

- **Old:** from `Start with the one that watches; it can guard a first joint.` to the end of the cell's text.
- **New:** `**Draw neither board yet.** The first candidate for a loaded bench joint is a small guard: a stop board with timers but no processor, if a repaired comparison agrees. In our first comparison 13 of 154 runs were bad with both boards. A plain relay added 1 by our score, but left the motor switched on in 28 more. One fault in that list was never really planted. The board that cuts the supply is real power electronics, and its switch is unproven ([design](topics/STOPBOARD.md), [virtual joint](topics/VIRTUALJOINT.md))`

The draft does not say what happens to the sentence about the supply board. It must stay.

### C. Line 68, the output shaft

**The draft tells the reader to fit a steel shaft, but not that today's advised steels may bend.** CONFLICTS 31 and card 8 say: order no shaft yet.

- **New:** `15:1 gears made from stages of one bought kit. Its aluminium output shaft must be replaced by a short steel one before any brake stop. Do not order that shaft yet: first choose the top speed of the test. By hand, a stop from 4.7 rad/s puts 116 to 165 N·m on it, and the advised steels start to bend at about 147.`

### D. Line 72, stop one joint

**The counts are right.** I opened `plant.cpp`, function `strike`: the joint lets go at 3.5 or 12 ms, and the cut comes at 13 or 21 ms. **"A branch should be cut later" is not settled.** CONFLICTS 3 is newer and says that a late cut after every reset is not decided.

- **Old:** from `In simulation 2 of 76 robots then fell` to `not designed or priced yet`.
- **New:** `In simulation 2 of 76 robots then fell when only the bad joint was stopped, by its brake and reset. 22 of 76 fell when its whole leg also lost its supply within 21 ms (a 23rd was still toppling), and 45 of 76 when every brake closed. So we plan no supply switch for each joint. A short cuts the branch at once. Whether a branch is also cut some time after a reset is not decided`
- The link to ROBOTSTOP stays.

### E. Line 74, the battery

**Two votes to one, about 60% sure: plan on 8.** By hand: 11.20 V per phase available at 10 rad/s, 10.78 V needed, so 0.42 ÷ 10.78 = 4% to spare.

- **Old:** `We chose 9 lithium cells, 37.8 V full, for speed when the battery is low.`
- **New:** `Plan on 8 lithium cells, 33.6 V full, with the legs held to 10 rad/s. By hand that leaves only about 4% of voltage to spare on a bad day. We first chose 9 because our example leg turns at 12 rad/s, a speed we made up. Most of our other pages still use 9.`
- **Old:** `A short could draw 840 A or more and start a fire.`
- **New:** `A short could draw more than 1,000 A and start a fire (estimate: 600 to 2,500 A for a small pack, up to 7,600 A for a stiff one).` The draft's 1,250 A is for 9 full cells. At the same 30 mΩ, 8 cells give 33.6 ÷ 0.030 = 1,120 A.
- **Do not touch** `Steps 2 to 4 use a current-limited bench supply.` Card 6 looks for it and adds the charging rules.

### F. Line 84, the monitor

**The draft says "5 to 7 of 14 healthy machines".** The topic page was refilled this evening and now says 9 of 14: 5 in ordinary work and 6 in a planned stop, 9 different machines ([REVEINJOINT](../../topics/REVEINJOINT.md) line 9; the [code review](../code-studies/reveinjoint-REVIEW.md) counts the same). The 7 is from an older set.

- **New:** `Revision E's separate monitor noticed half of 160 simulated faults within 0.063 ms. It is not usable yet: in our joint it also disturbed 9 of 14 healthy machines, even with very quiet current readings. Our outside board takes 9 to 65 ms for a slipped angle sensor, and up to 86 ms for a weak wrong voltage.`

### G. Line 87, 960 faults

**The draft puts 102 mm beside a sentence about 15:1 gears. That run had 8:1 gears.** CONFLICTS 28 asks for both ratios.

- **New:** `Each noticed all 960 planted faults, of one kind, on joints that were lowering, holding or lifting. At 12 to 50% of full voltage neither let the hand end more than 4 mm further off its path than a healthy stop does. Along its path moteus can go further: 86 mm at 15:1 in a reviewer's run, and 102 mm at 8:1 in one of our 960, against 8 and 7 mm on Revision E.`
- Here the tested words "on a falling joint" are false and must go. See [Tests](#tests).

### H. Line 89, a stuck current sensor

**The counts hold.** In the stored `heavy_con` rows where checks only take notes, the sum check spoke on moteus in 24 of 24 moving runs with a stuck sensor and 2 of 6 while holding. For a zero reading it was 24 of 24 and 5 of 6. Six machines.

**Two conditions are missing.** The check was late in one kind of move: 31 to 43 ms, against under 2 ms in lifts and lowers. And the firmware patch we would load filters the sum differently from the check that scored ([prior 8](../guide/prior-8.md), finding 1).

- **New:** `Our voltage rule cannot see a stuck current sensor. Revision E's second sensors can. In simulation a separate check, that the three currents add up to zero, noticed a stuck or dead sensor in every moving run on six machines, some only after 43 ms. At rest it missed most stuck ones. It can never see all three sensors reading low together. Our firmware version of it must be repaired first: by hand it misses a dead sensor above about 3 rad/s. It is not in our virtual joint`
- The link to WEAKOUT stays.

### I. Line 106, the leg limit

- **New:** `In 83 to 85% of these draws the leg moves further after a fault than the 40 to 250 mm we assumed you would allow, on every route. That was worked out for 8:1 gears and a 20 ms brake, so it is too high for the 15:1 leg advised here. It has not been rerun ([what-if study](topics/SHAKE.md)).`

### J. Line 113, the frozen drive

**Card 5 wins: leave the sentence with 71 to 106 mm.** USEIT quotes it and a test looks for it. Card 5 adds its warning after line 116.

- **Drop the draft's "about 125 mm".** It is the worst moment for the light arm with a 32 ms brake. Card 5's 125 mm is a real arm in place of 98. The same number with two causes, three lines apart, would mislead.
- **Change only the ending** ([three votes](../brakes/SECOND.md)). Old: `With a 20 ms brake it is 53 mm, so buy a fast one.` New: `With a 20 ms brake it is 53 mm. We found no maker that guarantees that time, so fit the fast coil clamp and measure the grip time. These are ten simulated machines: six moteus and four Revision E.`

### K. Line 116, a fault at top speed

**CONFLICTS 21 says: quote no "within 25 mm" figure until the rerun.** The draft still prints both counts in brackets.

- **New:** `- **A fault at top speed.** With faults striking at top speed downwards, 295 of 320 simulated runs still stopped, but far fewer stayed close to the path than at random moments. The exact counts wait for a rerun ([virtual joint](topics/VIRTUALJOINT.md)).`
- The first words are unchanged, so card 5 still finds its place.

## WHERE-CUSTOM.md

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 5, early loop | Keep | Rows 15, 16 and 18 do use other versions |
| 11, 6 to 8 mA | Keep | Put it in place of the first sentence only. "One-gram steps suffer from about 6 mA" stays |
| 11, 46 of 48 | **Reword** | Old sentence unchanged, then: "That is 12 different fingers with four objects each." |
| 14, distances | Keep | 50, 46, 92 and 53 mm agree with the store. The rate is in CURRENTCHECK line 9 |
| 14, 1 of 400 | **Reword** | Keep "It stopped 1 of 400 healthy x1 machines with heavy motors below top speed." Then add: "We chose the limit on the first 200. The other 200 had no stop, which still allows a rate of 1.5%." By hand 3 ÷ 200 = 1.5% |
| 15, brake time | Keep | 124, 159 and 165 mm agree with the store |
| 15, 4 mm | **Reword** | Old: `noticed 960 of 960 on a falling joint and stayed within 4 mm of a healthy stop`. New: `noticed 960 of 960 faults on joints that lowered, held or lifted. At 12 to 50% of full voltage the hand ended at most 4 mm further off its path than after a healthy stop` |
| 15, 86 mm | **Reword** | See below |
| 16, current sensor | **Reword** | See below |
| 18, monitor | **Reword** | Add: "The monitor is not usable yet: it also disturbed 9 of 14 healthy machines in our joint. The 9 to 65 ms is for a slipped angle sensor." Reason in [F](#f-line-84-the-monitor) |
| 41, load cell | Keep | TORQUECELL lines 5 to 11 and 52 |

**Line 15, 86 mm.** The draft's class "wrong now" is half right. 86 mm is a reviewer's worst run at 15:1. 102 mm is our stored worst at 8:1.

- **Old:** `It is slower at its worst: the joint turned up to 86 mm further along its path, against 8 mm on Revision E`
- **New:** `It is slower at its worst. In a reviewer's runs at 15:1 the joint turned up to 86 mm further along its path, against 8 mm on Revision E. Our own stored runs hold a worse one, at 8:1: 102 mm, against 7`
- This keeps the tested words. The two tests named in the draft then need no change.

**Line 16.** Use the draft, with two repairs. "Caught … in all 48 fast-moving moteus runs" becomes `noticed stuck and zero readings in all 48 moving moteus runs, some only after 43 ms, but only 7 of 12 at rest`. And "It must be repaired before use" becomes `The version in our firmware patch filters differently and must be repaired first`. Keep the old sentence "One reviewer's runs, not yet a stored test" behind the 18 of 18. The new last column is fine.

## REV-E-ADVICE.md

**`test_latest.py`, `test_advice_page`, allows at most 700 words. `wc -w` gives 700 today.** The draft adds roughly 80. The set below adds 42 and cuts 44, by hand count. Run `wc -w` after the edit.

| Line | Verdict | Exact new words | Words |
|---|---|---|---:|
| 5 | **Reword** | "All eight still look open at `00001f2e`, the study's close." The named files are unchanged between the two commits: I repeated the comparison and it is empty | +2 |
| 8 | **Reword** | "the hand moves up to 262 mm on moteus and 227 mm on Revision E beyond a healthy stop, planned lowering included" | +5 |
| 10 | **Reword** | After the 7 of 20 add: "Test cold ones and real reading noise too: at 0.145 A it stopped all 7 healthy machines. We estimate 0.104 A for yours, untested. Let the 0.293 A limit grow with current." | +32 |
| 20 | **Reword** | "you list the x1 at 625 W at 15 kHz". The 18 kHz case is true (750 W, 125.2 °C) but changes nothing the team must do | +3 |

**Why line 10 changes.** The draft says "5 of 7 at 0.09 A" and cites REVEINJOINT lines 177 to 188. Those lines now hold another table, and the 0.09 A list is gone from the page. It now has 0.145 A (96 of 98 runs, 7 of 7 machines) and 0.36 A. By hand, at 0.104 A the limit is 0.293 ÷ 0.052 = 5.6 times the flicker of the sum, against 4 times at 0.145 A. So noise alone may trip it far less often at 0.104 A. Nobody has run that.

**Cuts that pay for it.** No test needs these words:

| Line | Cut | Words |
|---|---|---:|
| 8 | ", all on the D50 and D63" | −6 |
| 15 | "Your table shows 0 of 160 … 27 at 500." becomes "See your table." | −16 |
| 22 | The command line; the file is named above it | −8 |
| 27 | The command line; the file is named above it | −8 |
| Item 6 | "(Our "8 of 2,024" mixed versions.)" | −6 |

**Must stay for the test:** "20 of 240", "all 480 faults", "0.27 ms" and "922 W".

**Missed by the draft, no extra words:** line 3 "on a falling joint" becomes "on a heavy joint", and line 9 "*Falling joint, newest loop:*" becomes "*Heavy joint, newest loop:*". Only 320 of the 960 runs lower the load.

## Tests

**`test_fresh2.py` looks for 25 exact sentences on the first two pages.** If one is gone, it fails with "no longer says".

| Sentence the draft removes | With my words |
|---|---|
| RECOMMENDATION 34, 83, 89 (believed voltage), 111, 113 | Stay. No test change |
| WHERE-CUSTOM 11, 14 (1 of 400), 15 (86 mm) | Stay. No test change |
| RECOMMENDATION 87, "Each noticed all 960 faults on a falling joint" | **Must go, it is false.** Change its row in `published.py`, then run `published.py` and `tables` |

- **USEIT lags behind.** Its table will still say "condition missing" for sentences whose condition now follows them. No test fails for that. Correct the verdicts in `published.py` in the same run.
- **Nothing guards** the reach warning or the 2, 22 and 45 of 76 on the main page ([test review](../tests/recommendation-REVIEW.md)). Read those lines again by eye after the edit.
- **Links:** every link in my texts starts from the main page's own folder.

## Voted changes that the draft leaves out

| Page and line | Change | Votes |
|---|---|---|
| RECOMMENDATION 13 | After a failed reset test, try the small wire fix first, then another drive. The fix is untested | [2](../ownboards/SECOND.md) |
| RECOMMENDATION 66 | Buy one M8325s, as a motor on test | [3](../followup/motor-choice-COUNT.md) |
| RECOMMENDATION, new line | "Indoors, dry, clean. After a cold trip, wait overnight." | [3](../wave3/emissions/SECOND.md) |
| RECOMMENDATION 117 | Leave to card 2, which waits for the owner's decision D1 | card |

## What this does not show

- **Not opened again:** the prices, the schedule figures, most of the draft's list "Checked, and still standing", and the landing evidence files.
- **My words are new too.** Nobody has reviewed them. The 10% crouch miss and the 4% voltage room are hand sums.
- **The word counts were done by hand,** and no test was run.
- **A small slip:** to count stored rows I also used `sort`, `cut`, `paste` and `awk` beside `grep`. They only viewed files.
- **Apply only one set.** Where CONFLICTS and this page both give words for a line, these are the later ones. A card still wins over both.
- **None of this makes a joint safe to stand near.**
