# Review of the drafted corrections for WATCHMORE, WATCHER, WATCHDOG, GUARD and GUARDPACK

**Of 39 proposed rows, 14 can go in as written, 23 need the words below, and 2 belong to edit card 16. No row is dropped whole.** As written, three would fail an existing test, two contain broken links, and three state something that the code or a newer page contradicts.

*2026-12-23. Review of [WATCHMORE.md](WATCHMORE.md). Reading and hand sums only; no test was run. Project numbers are simulation or estimates.*

**How to use this page.** "Keep" means: use the draft's words. "Reword" means: use the words here instead. Find the old text, not the line number. All old texts still stand in the pages, but the draft shortens some with "..." and drops bold marks, so copy the old words from the page. One quote is misplaced: WATCHDOG 136 says something different from line 47 and needs its own edit.

## What to fix first

1. **Three rows would fail a test.**
   - WATCHMORE 113 changes a table row. `test_watchmore.py` compares that table with the stored results, letter for letter.
   - GUARDPACK 7 loses the words "it goes 71 to 106 mm". `test_guardpack.py` looks for them.
   - GUARDPACK 92 splits "above 2.8 rad/s at the joint, a 90° slip above 1.5 ...". The same test file looks for that whole sentence.
2. **Two rows have broken links.** WATCHER 17 and 194 use `../../topics/GUARD.md`. That works from this folder, not from `topics/`. `test_documents.py` checks every local link there. The right link is `GUARD.md`.
3. **Three statements do not hold.**
   - WATCHMORE 169: "28 %" and "39 %" of motor angles. The drive uses all three current readings, so a dead one makes it push more real current. With that counted it is about 10 % and 13 % ([prior art 8](../guide/prior-8.md), sum B). I repeated the sum and opened the formula in `fw/foc.h:78-87`.
   - WATCHDOG 47: the timeout works "if the order carries a timeout". An order that carries none gets the drive's default, 0.1 s as delivered (`fw/bldc_servo_control.h:280-281`, `bldc_servo_structs.h:644`).
   - WATCHER 185: "7.6 kA from a pack stiff enough for a whole robot". The newest [count](../followup/battery-current-COUNT.md) gives about 2,850 A for eight strings of cells, the largest pack it still considers. 7.6 kA is only the figure SHORT used for sizing.
4. **No new millimetres beside "71 to 106 mm".** The draft adds "20 to 28 mm" in GUARDPACK 7 and "20 to 24 mm" in GUARD 7. The [arm count](../followup/true-arm-COUNT.md), change 6, wants the figure marked for a rerun *without a new number*. [Card 5](../guide/apply/win-05.md) says why: the errors pull in opposite directions.

## WATCHMORE

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 5 | **Reword** | Put in the middle, the addition breaks the next sentence: "59 → 50 of them" would seem to belong to 288 runs. Leave the bullet as it is and add at its end: "13 of the 18 newly noticed runs are one fault, "one order repeated for ever", which its rule was built to find. Without that fault the count is 131 → 126 of 288. The larger gain is in how soon and how far." Checked: 3 + 2 + 13 = 18; 144 − 13 = 131; 304 − 16 = 288 |
| 9 | **Keep** | `hours.json` value and the wording agree with the code review |
| 21, 70 to 73, 176 to 186 | **Reword** | The repair is planned, not done, and the direction is missing. Add after line 21: "**Do not quote "wrong distance" yet.** By hand the healthy stop it is compared with is 8 to 23 mm too long, because the order leaves out the torque that slows the arm. So where the drive lets go, these distances are probably too small. "Past the plan" does not use that stop. Both come from an arm that is lighter than a real one ([VIRTUALJOINT](VIRTUALJOINT.md)), so neither is clear space." |
| 29 | **Leave to [card 16](../guide/apply/win-16.md)** | Its step D has its own text for this line and is ready now |
| 30 | **Keep** | By reading: an order that drifts smoothly keeps counting, keeps its own torque and leaves the voltage alone |
| 54 | **Reword** | The draft loses the second half of the sentence. "The board stops for the four rules, but only until a brake has been ordered to close. From then on it ignores them, and no fault that strikes during a stop was scored. The force rule only writes a warning." |
| 113 | **Reword** | Leave the table row alone. Add a bullet under "28 machines can show very little": "- **The 0.3 % is for about one hour of work each.** For 24 joints like this one, these runs cannot rule out one false stop in about 14 hours. That is the worst the data allow, not what we expect." By hand: 24 × 0.00307 = 0.074 an hour; 1 ÷ 0.074 = 13.6 hours |
| 117 | **Reword** | The next sentence starts with "It has no supply" and would then point at the wrong thing. "On 111 recorded healthy runs of 8 development machines its force rule agreed with the full joint (correlation 0.99 at two tighter limits; at the first, both models hit the cut-off value). Both models share the same machines and friction law, so this checks the program, not our guesses. The small model has no supply, no message delays and no drive program." |
| 119 | **Keep** | |
| 125 | **Leave to card 16** | It adds the 131 s and the stop that clears the number. Do not add both texts |
| 160 | **Keep** | Replaces the whole bullet. Checked: 1.9 × 0.61 = 1.2 N·m; 1.9 × 11.9 % = 23 % |
| 169, 170 | **Reword** | Add below the table: "**The dead and stuck columns are not reliable.** The formula used the wrong electrical angle. By hand, for a level arm held still, a dead sensor stays under 6 A at about 10 % of motor angles and under 8 A at about 13 %. A small movement then exposes it." |
| 188 | **Reword** | The next sentence, "Then the drive would chase the wrong order", must follow the jump. "**Holding is better for these faults, except when an order jumps.** Then the drive would chase the wrong order until the brake grips. The torque rule also lets go at once. That choice was not tested here." |
| 217 | **Reword** | A steady delay passes only up to about 18 ms ([orders](../orders/ours.md), row 3). "Longer silence ends the drive's permission to run, a rule that is already there. Old orders sent again do not end it today. Nor do orders that all become late by the same time, up to about 18 ms." When the code of card 16 is in, the middle sentence must go |

## WATCHER

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 17 | **Reword** | Link, and [conflict 10](../CONFLICTS.md) has settled that there are two rules. "This twist rule is in our `[guard](GUARD.md)` program, with a cap on the torque it believes. The watcher lacks it. The virtual joint's stop board uses a limit of 0.065 rad instead, although this page advises against a wider limit. Carry the twist rule over for a joint in motion, and do not judge while a brake is closing. The check before a brake opens is a different one: it subtracts nothing." |
| 94 to 142 | **Reword** | No vote checked this for WATCHER's tables, and card 5 forbids shortening a distance because of it. Add under line 92: "**The heavy joint's mass sits 0.1 m from the joint,** much like a loaded knee. By hand, an arm with its weight at the hand goes further when a fault strikes above about 2 rad/s, and less far from rest. These tables were not rerun for such an arm. Do not shorten any distance because of this." |
| 185 | **Reword** | "We estimate about 1,250 A (600 to 2,500 A) from a small high-power pack of nine cells in series, until the supply is cut. Eight such strings side by side could give about 2,850 A. No pack has been chosen or measured." Keep the rest. **In the same edit,** delete from SHORT 109: "`[WATCHER](WATCHER.md)` says about 930 A because it starts from 42 V." The review of SHORT keeps that sentence, but it would then be false |
| 194 | **Reword** | The sentence ends in a colon and leads into the table, so add this **below the table**: "The 0.632 assumes that 1 brake in 100 fails when needed. If 1 in 1,000 fails it becomes 6.7. If 1 in 10 fails it becomes 0.030 (`[GUARD](GUARD.md)`)." |

## WATCHDOG

No test reads this page's text, except the link check.

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 9 | **Reword** | "Locks" is not explained on the page. "use `first.patch` from the [safety review](PATCHREVIEW.md), which adds the wires to the brakes, **but change it first: after every start, not only after a watchdog reset, the motor must stay off until the computer sends stop**." Three votes of three |
| 11 | **Keep** | 74 and 62 mm stand in CURRENTCHECK. The next sentence, "cuts that to about 10 mm", still fits |
| 47 | **Reword** | Second cell: "Outputs stay on. In position mode the drive's own command timeout stops the motion, after 0.1 s as delivered. In current, voltage, PWM and zero-velocity mode it does not act" |
| 136 | **Reword** (same row) | After "does not act sooner." add: "It works only in position mode and "stay within bounds", and an order can switch it off." |
| 48 | **Reword** | The newest vote is stricter ([field](../field/SECOND.md), 3 of 3). "4 µs, then silent until power-off. On n1, c1 and x1 firmware before 0.1-20260505 did not switch off. Load nothing older than 1.2.1" |
| 144 | **Keep** | Three votes for comparing settings, two for avoiding address 1 |
| 145 | **Reword** | Right by three votes, but "We checked 1.5 s" would follow the wrong case. "**After a watchdog reset** it stays off and reports fault 63, even with commands still arriving, until the host sends **stop**. We checked 1.5 s of continued commands. **After a reset by the stop board, a deep dip in the supply or a normal power-up, the present patch does not hold it off:** the motor starts off, but a host that is still sending can start it. By code reading." Do not also add the text of conflict 32 |
| 152, 158 | **Keep** | Also change 158 to "All six now have tests, the second for watchdog resets only." |

## GUARD

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 5 | **Reword** | With three limits, "FALSESTOP gives limits that fit" would promise one too many. First sentence: "**Three of these limits do not suit the motors we now recommend.**" Before "`[FALSESTOP](FALSESTOP.md)` gives": "The angle-jump check allows more than half an electrical turn on the new heavy joint, so it cannot see a slip there." Then: "`[FALSESTOP](FALSESTOP.md)` gives limits that fit for the first two: 1.5 V plus a tenth of the speed, and 6 A. A better jump check has not been tried." |
| 7 | **Reword** | Keep the sentence, "71 to 106 mm" included: a test looks for it. Add: "Those runs used an older, weaker brake and a load close to the joint, and did not try the worst moment. They are due for a rerun." |
| 160 to 174 | **Keep** | 17.6 kg at 0.10 m is in `studies/guard/sim.py` |

## GUARDPACK

| Line | Verdict | Exact words, or reason |
|---|---|---|
| 5 | **Keep** | It replaces only the first, bold sentence. A test needs "the checks missed 14 of 24" and "missed in 17 of 24 arm runs" from the rest |
| 7, both rows | **Reword** as one paragraph | "**On the heavy joint a frozen drive is the worst case, and the brake decides it.** The hand of a lowering joint goes 53 mm past the end of its path with a brake that grips in 20 ms. With the 24 to 32 ms that our own [stop board](STOPBOARD.md) expects, it goes 71 to 106 mm. **These figures are due for a rerun.** They come from two moments, an older and weaker brake, and a load close to the joint. By hand, a slightly later freeze goes further. On the arm, half-strength magnets and slipped angles took the hand further than a freeze did." |
| 9 | **Reword** | The 0.23 ms is itself due to change ([conflict 2](../CONFLICTS.md)). "This count used a card that waits 3 ms. Our written stop board closes the brake after 0.23 ms without pulses, and that limit is under review. So its rate of pauses is unknown." |
| 21 | **Keep** | Checked: 10 × 450 × 50 µs + 0.02 = 0.245 rad, against 3.14 ÷ 20 = 0.157 rad |
| 47, 48 | **Keep** | Add it as the first bullet after the table, not between rows |
| 92 | **Reword** | Leave the sentence. After "those were 0.8, 0.4 and 0.3." add: "All six are for a holding current of 14 A. With the new limit a 46° slip needs about 3.2 rad/s at 40 A and 3.4 at 60 A." Sums repeated: 1.788 ÷ 0.564 = 3.17; 1.932 ÷ 0.564 = 3.43 |
| 124 | **Keep** | |
| 239 | **Reword** | The draft would repeat the two sentences after it. Replace from "Nobody knows" to "875 or 412 ns.": "**We found no published measurement of the x1's dead time, but the maker's own fit points to the shorter value.** The maker fitted 0.33 µV·s of loss to heat measurements, then raised it to 0.7 to stay on the safe side (`fw/moteus_hw.cc:600`). With 0.8 V across the diode, typical in its data sheet, that means 412 or 875 ns." Line 600 on the page is right; the draft's 604 is not |
| 275 | **Keep** | |
| 310 | **Keep** | Leave the bold marks. Checked: 54.32 and 54.70 ÷ 51.27 = 5.9 and 6.7 % more; 17 × 0.39 % = 6.6 % |

## One thing the draft missed

**The scores of the three-current check do not carry over to our firmware patch.** The study ignores the sign of the sum. The patch smooths the sum with its sign, so by hand it misses a dead sensor above about 3 rad/s ([prior art 8](../guide/prior-8.md), finding 1). Add to GUARDPACK 32, after "both from `[false stops](FALSESTOP.md)`.": "Our firmware patch smooths the current sum differently and, by hand, misses a dead sensor on a turning joint until that is repaired."

## What this review does not cover

- No test was run. "Would fail" comes from reading the tests.
- Not reopened: stored result rows of GUARDPACK, ST's manual, onsemi's sheet, the builder's log, the maker's release notes. For those I rely on the reviews named.
- The draft's list "claims that still stand" was not checked again.
- Of the edit cards, only card 16 changes one of these five pages. I searched all cards for the page names.
