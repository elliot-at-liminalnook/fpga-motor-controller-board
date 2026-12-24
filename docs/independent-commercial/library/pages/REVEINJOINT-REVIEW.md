# Review of the proposed corrections in pages/REVEINJOINT.md

**Do not apply the REVEINJOINT part as written. The page was rewritten at 17:39 EST on 2026-12-23, before the proposals were finished at 18:44, so 26 of its 30 rows aim at text that is gone. One of them would now add a false label.** Eight rows still have a point: two can stay, six need the new words below. The parts for REVENEW, WEAKOUT and CURRENTCHECK still match their pages. All of those can go in, ten of them with changed words.

*2026-12-23. By reading, text search in stored results and hand sums. Nothing was run, built or measured, and no page was edited. All project numbers are our simulation or estimates.*

**Three things to know first**

1. **Fix the links.** The proposals write `../../topics/WEAKOUT.md`. That is right for the library and broken on a topic page. There it must be `WEAKOUT.md`, or the link check in `tests/test_documents.py` fails.
2. **Keep the tested sentences of REVEINJOINT.** `tests/test_reveinjoint.py` looks for every table and for several sentences word for word. The new words below leave them alone.
3. **15 kHz is not a settled way out.** It got one vote ([patches/SECOND](../patches/SECOND.md), "Undecided"). Two proposals offer it as if it were.

**Words.** *Sum check:* a healthy motor's three phase currents add up to zero, so a large sum means a bad sensor. *Yardstick:* the healthy planned stop that every faulty stop is compared with. *Voltage rule* and *"asked" rule:* our two added moteus checks, fault codes 75 and 74.

## REVEINJOINT.md

"Line" is the line number that the proposal gives. It fits the old page only.

| Line | Verdict | Why |
|---|---|---|
| 1; 3, 42; 5; first row of 6 | **Drop** | Old text gone. The new page has the second scoring: 10 better, 26 worse, 594 tied; then 23, 24, 583 |
| 6, second row ("second sensors see and moteus cannot") | **Reword**, R1 | Old sentence gone, but the same idea stands in the third bullet |
| 7, both rows | **Drop** | Now "9 of 14 healthy machines", 5 in work and 6 in planned stops. A test reads that sentence |
| 8, both rows | **Drop** | Gone. The cutoff is now 11 better, 15 worse |
| 13 | **Drop** | Done. The page names the joint `eac6b63c191c` |
| 44–160 | **Drop**, except the yardstick sentence: R2 | All tables are refilled |
| 53, 145 (13 mm) | **Leave to card 5** | [Card 5](../guide/apply/win-05.md) adds a "Clear space" line. New millimetres got no majority ([true-arm count](../followup/true-arm-COUNT.md)) |
| 62, 66 | **Reword**, R3 | The alarm still reaches the bus (`drive.py:40`), and the page does not say so |
| 77 | **Keep**, new place | Put it below the table "Who acts first": "In the third row some stops of the boards are booked to the drive." |
| 145 (current readings) | **Drop** | Gone. R1 covers the missing sum check |
| 146 | **Reword**, R4 | The second half of the old text changed. Counts repeated: moteus 0 of 7, loop 3, best design 5 |
| 153–162, 164–171 | **Drop** | Refilled |
| 173 | **Drop** | It says the error is not only temperature. In `why.json` the healthy-work alarms are five runs at 110 °C and one at -10 °C, so temperature fits all six |
| 177–186, 188 | **Drop** | Refilled at 0.145 and 0.36 A |
| 195–203 | **Drop. Now false** | "First scoring, older joint" would label a table that was refilled from `alone-confirmation.json`, stored at 17:38 |
| 207–216 | **Drop** | Refilled with the same numbers |
| 218 | **Reword**, R5 | Its first half still stands on the page. The second half is gone |
| 223 | **Reword**, R6 | It says "first the sum check, then second sensors". The [final verdict](../debates/drive-bought-or-reve-FINAL.md) sides with testing both together |
| 224, 232–237, 241, 246 | **Drop** | Done or gone |
| 247 | **Keep** | Old text stands: "and the link had no delay." New: "and neither the link nor the second current sensors had a delay." |
| "Add to the page", both items | **Drop** | Both are there: 6 of 56 planned stops, and 30 against 38 bad runs |

### New words

**R1.** Third bullet. Old: "It sees wrong current and angle readings, because it has **second sensors**. moteus has none." New:

> It sees wrong current and angle readings. Part of that needs its **second sensors**, which moteus does not have. Part comes from adding up the drive's own three currents. moteus could check that sum too, with a coarser limit, but our check was left out of this test.

Keep "35 better, 12 worse" in front of it: a test reads it. Do not print the proposal's "6 and 6 of 18" here. They belong to another comparison, and I did not recount them.

**R2.** New paragraph above the totals table:

> **Distances are provisional.** The planned stop we compare with probably runs 8 to 23 mm too far (hand estimate). So wrong motion is probably too small for every drive that lets go, and more stops would pass 25 mm.

The proposal states this as a fact. It is a hand estimate ([fix list](../code-joint/FIXLIST.md), F3). [CONFLICTS](../CONFLICTS.md) 21 agrees with it.

**R3.** After "so one value of 0.03 is weak evidence.":

> The third row has a flaw: the monitor's alarm also reached the stop board over the bus, which we did not intend. The board then reset the drive sooner. We do not know which way this moves the row. It must be run again before anyone trusts it.

It also touches the third row of the two-sets table, with its 0.0001.

**R4.** Old: "a noisy angle sensor did moteus no harm. Revision E's monitor stopped the arm." New:

> a noisy angle sensor did moteus no harm. It stopped Revision E's loop on 3 of 7 machines and its best design on 5 of 7.

**R5.** Old: "The voltage rule we added there cannot see this fault either (`[Weak voltage](WEAKOUT.md)`)." New:

> The voltage rule we added there sees this fault only sometimes (`[Weak voltage](WEAKOUT.md)`).

**R6.** Last section, second bullet, after "We have not simulated that.":

> Test it together with the sum check that moteus can do with its own three currents. That check misses all three sensors reading low together.

## REVENEW.md

All four old texts stand word for word.

| Line | Verdict | Why |
|---|---|---|
| 3 | **Keep** | PACKAGE and LEGRATIO both start at 15:1. The page's landing table has no 15:1 row. The ratios are right: 698 ÷ 627 = 1.11 and 698 ÷ 549 = 1.27 |
| 124 | **Keep** | Same reason |
| 28, 48 | **Keep** | CONFLICTS 22 says the same about 8 kg |
| 133 | **Keep** | STATUS 81 credits the project |

`tests/test_revenew.py` reads the landing rows and fixed phrases. None of these edits touches them.

## WEAKOUT.md

All old texts stand. `tests/test_weakout.py` reads only the date, "32 ms" and the last heading, so no edit here breaks it.

| Line | Verdict | Why |
|---|---|---|
| 21 | **Reword**, W1 | Counts repeated: fault 75 on 5 of 8, then 5 of 7 machines, after 1.8 to 375 ms. "Many" for the sum check is a hand figure: 5 of 8 |
| 23 | **Keep** | Sums repeated: 6 deviations at 60,000 checks a second is one in about 2.3 hours; 0.145 A ÷ 48.8 mA = 3.0 steps |
| 42–50 | **Reword**, W2 | It leaves out that the count is for 12 to 50% only. Much of the distance is the ordered move going on |
| 47 | **Keep** | `monitor.hpp` repeated: 266.7 ÷ 250 = 1.067. Upheld by the [code review](../code-studies/weakout-REVIEW.md) |
| 66 | **Keep** | Patch 0006 read: both statements hold |
| 76 | **Reword**, W3 | Right, but the row says "blind" twice, and the second one is not quite right either |
| 77 | **Reword**, W3 | The sum check does not belong in the column of the voltage rule. The rule also saw a slipped angle sensor |
| 81 | **Keep** | 6 + 2 + 95 = 103. Upheld by the code review |
| 101–103 | **Keep** | 33.5 ÷ (15 × 0.08) = 28 A; 28 ÷ 60 = 47% |
| 111, first | **Keep** | 90 ÷ 160 = 56% |
| 111, second | **Keep** | `timing.json`: x1, 15,000, fault 75 |
| 120 | **Reword**, W4 | As written it could replace the whole sentence and lose the other two faults |
| 136 | **Reword**, W5 | The 53% and 28% for "both" use the same cold figure. The proposal calls those two sound |
| 138 | **Reword**, W6 | It offers 15 kHz as an equal choice and drops the page's last sentence |
| 142 | **Keep** | 1.7 ÷ 0.044 = 39 A; 1.7 ÷ 0.029 = 59 A |
| 145 | **Reword**, W7 | The emulator's clock counts are "not a measurement", says the stored file. The late voltage was never logged |

### New words

**W1.** Replace the whole bullet:

> **In the reviewer's runs the moteus rules did not see a stuck current sensor.** Revision E's monitor stopped 18 of 18 almost at once. With moteus, 7 of 18 runs were never stopped. In a later joint test the voltage rule did notice it, on 5 of 8 and then 5 of 7 machines, after 2 ms to 0.4 s. Adding up the drive's three currents would by hand find about 5 of 8, with a limit of 6 to 8 A.

**W2.** Below the table:

> Extra counts distance off the path only. At 12 to 50%, moteus with the voltage rule went over 10 mm further **along** its path than a healthy stop on 3 of 60 machines, and on 7 of 60 with the 5% faults. Revision E's newest loop did so on none. Part of that distance is the ordered move going on.

**W3.** Two whole table rows:

> | Wrong voltage worked out and believed | sees some, for a reason only partly explained | sees many, some late | sees few; the newest loop's own checks stop more |

> | Wrong current or angle reading | sees some, often late (later joint test) | never acted in that test | has second sensors for this; not tested here |

For the first row, the newest loop with monitor noticed 118 of 240. In 12 of those the stored row names a monitor rule, in 106 it does not (counted in `faults.json`). **New:** the proposal corrected only the moteus cell.

**W4.** Keep the page's text. After "We ran only the first table's faults." add:

> Our code cannot show the dead-program case, because the simulated watcher runs in step with the drive.

**W5.** Keep the page's text. After "it wins 53% (`[Shake](SHAKE.md)`)." add:

> Revision E's distance in these sums is its cold-motor result, while moteus got room for a hot motor. With a hot motor Revision E's hand ended up to 134 mm off, not 34. So both results that credit its fix must be worked out again.

**New:** `credit.py` uses 34.2 mm for Revision E in "both" as well as in "only Revision E". So the proposal's line "136: 53% bought and 28% Revision E when both fixes count" should leave the list of claims that still stand. SHAKE quotes the same table.

**W6.** Replace the first sentence only:

> **Next step:** the patch has run in the emulator, as part of the joint image. Keep both rules off for the first unloaded motor test. Before a loaded joint, make the voltage rule stop on "not a number" and work both rules out after the new voltage is written. Running x1 at 15 kHz instead is undecided.

Then keep "For the fault that the program believes, look at the outside watcher."

**W7.** Replace the two sentences after the bold words:

> It has run in the emulator, not on a chip. There both rules take about 5 µs of each step; the emulator's clock is no measurement. At 20 kHz the new voltage is then probably 25 µs late (estimate, never logged).

## CURRENTCHECK.md

All old texts stand. `tests/test_currentcheck.py` reads table rows and "65 processor cycles", which none of these edits touches.

| Line | Verdict | Why |
|---|---|---|
| 20 | **Keep** | Source opened: the two parts are limited one by one. √(1² + 1²) = 1.41 |
| 31 | **Keep** | Source opened: a waiting stop changes the mode first, then the fault number is cleared |
| 39 | **Reword** | The amplifier on x1 is unverified. New: "The converter ends at 165 A. At 140 A a drive with a large zero error may already read too low (hand estimate, amplifier not confirmed)." The rest of the line stays |
| 217 | **Keep** | The clamp at 40.4 to 41.2 V acts before 44.8 V. Two votes keep "2 times, field weakening off" |
| 218 | **Reword** | Leave out its last sentence, the one on 15 kHz. The rest agrees with the vote |

## Cards

[Card 5](../guide/apply/win-05.md) is the only one that touches these four pages. It adds one line to REVEINJOINT, before "A safe rate. 7 machines and one moment". That text still stands, and nothing above touches it. Apply the card as it is.

## Not checked

- The 6, 6, 5 and 1 split of the 18 saved runs, and the 48 wrong labels.
- The library figures marked [L] in the proposals, except where a second reader is named above.
- Whether the tests pass today. I only read them.
