# Page corrections: HOLDARM, LANDCATCH, WHOLELEG

**Proposal only: needs the owner's yes. Nothing applied.**

2026-12-23, third version, after the [review](HOLDARM-REVIEW.md). All project numbers are **our simulation** or hand sums. Nothing was built or measured. No program, test or simulation was run for this page.

**The main advice on all three pages survives.** Four things should change first:

1. WHOLELEG advises cutting the supply after one second. That second is not shown to be safe for motor and drive.
2. WHOLELEG says no leg passed 40 A. By hand, 26 of 36 did.
3. LANDCATCH's limit of 1.8 m/s holds for 8 kg on the leg, not for the whole robot.
4. HOLDARM counts two arms as held that nothing held, and does not report a false supply cut in 1 of 20 healthy stops.

## How to read and apply this

- **Old** is the exact text on the page today. **New** replaces it. "Add after" keeps the old text and puts the new text behind it.
- **[page]**: edit the page only.
- **[program]**: the text stands between `<!-- name -->` marks and is written by a program. Change program and page in one step. Otherwise the test that compares them fails.
- **Evidence words.** *Opened*: seen in the stored rows, code or page for this version. *Review*: opened by the reviewer. *Library*: taken from the named file. *Hand*: a sum.
- Library paths are relative to `docs/independent-commercial/library/`. Result files are under `independent/commercial/studies/`.

**Order.** First all [page] items, except 5, 12 and 14, which wait for the HOLDARM program (items 6 to 11). Item 4 is a stopgap: leave it out if items 5 to 12 are applied at the same time.

---

## A. Most important

### 1. WHOLELEG 225, 1, 5, 71: do not promise that one second is safe [page]

**Line 225**
- Old: `3. **Cut the branch one second after any reset,** whether or not the fault seems to be over.`
- New: `3. **Do not cut the branch at once, unless there is a short.** We tried one second. How long to wait, and whether every reset needs a cut, is not decided: the motor's whole current during the wait was not counted.`

**Line 1** (the review missed the title)
- Old: `brake the knee first and cut the supply a second later. Even so,`
- New: `brake the knee first and do not cut the supply at once. Even so,`

**Line 5**, add after
- Old: `The weight stayed further from the edge of the foot on 12 of 12 legs.`
- New: `One second is what we tried, not a safe wait.`

**Line 71** (the review missed this one too)
- Old: `So the cut has to come after **every** reset, needed or not.`
- New: `So after a reset the board cannot be sure that the motor is off. Whether a later cut must follow every reset is not decided.`

- **Why:** by hand up to about 120 A can flow unseen during the wait. The motor's maker allows 80 A for 3 s.
- **Source:** `debates/switch-per-FINAL.md`, "Where the judges differ"; `CONFLICTS.md`, conflict 3; `code-studies/wholeleg-REVIEW.md`, bug 3. Hand sum, medium confidence for the ampere figure, high for "not shown".

### 2. WHOLELEG 7, 77, 84, 65: the current was counted only in part [page]

**Line 7**
- Old: `One known fault keeps a motor pushing against its own closed brake, with up to 33 A, until the branch opens.`
- New: `One known fault keeps a motor pushing against its own closed brake until the branch opens. By hand its whole current can be about 100 A.`

**Line 73**, put above the mark `<!-- current -->`
- New: `**These currents and watts are too low.** They leave out the current that makes heat but no torque. By hand, 7 hips, 8 knees and 11 ankles of 12 carry more than 40 A. At 97 A a warm winding would take about 420 W.`

**Line 84**
- Old: `- **None of these 12 legs passed 40 A.** The reader who checked our first round saw 41.9 A on one of seven other legs. For one second either is short.`
- New: `- **Most of these motors probably passed 40 A:** 26 of 36 by hand, some near 100 A. The stored peaks support this. Whether motor and drive can stand that for one second is not shown.`

**Line 65**, add after
- Old: `After a second of balancing it has mostly come to rest, and then locking does little harm.`
- New: `Whether motor and drive survive that second at the real current is not shown.`

- **Why:** the study stores only the torque-making current. A motor that stands still also carries current that only heats.
- **Source:** `code-studies/wholeleg-REVIEW.md`, bug 3. Hand: 24.3 A ÷ 0.25 = 97 A; 1.5 × 0.030 Ω × 97² = 423 W, where 0.030 Ω is a warm winding. The page's 26.4 mΩ would give 373 W. Stored peaks above 60 A name the same 26 legs (library). High confidence that the page is wrong, medium for single currents. The table itself needs a new run.

### 3. LANDCATCH 8, 166: the speed limit is for 8 kg [page]

**Line 8**
- Old: `- **Use this up to 1.8 m/s, a drop of 165 mm.** There the full set`
- New: `- **Use this up to 1.8 m/s, a drop of 165 mm, with 8 kg on the leg.** By hand, if the gear breaks, this block is doubtful with half of our 43.5 kg simulated robot on the leg and too small with nearly all of it. With 8 kg the full set`

**Line 166**
- Old: `- **Up to 1.8 m/s:** good enough in simulation, if the leg's structure survives the forces in the table above.`
- New: `- **Up to 1.8 m/s, with 8 kg on the leg:** good enough in simulation, if the leg's structure survives the forces in the table above. 0 of 48 still allows 6 % of healthy legs to touch the stop.`

- **Why:** the page says so first at line 200.
- **Source:** `blind/leg-landing-COMPARE.md`, table; `CONFLICTS.md`, row 22. Hand: 21.75 kg × 2.92 − 6.8 = 57 J and 40 kg × 2.92 − 6.8 = 110 J, against 34.5 J allowed per hit. The same sum is about 1.7 times too high for our own leg, hence "doubtful" for half the robot. 1 − 0.05^(1/48) = 6 %. Medium confidence.

### 4. HOLDARM 13: a stopgap until the tables are corrected [page]

Add directly after the mark `<!-- /short -->`:

- New: `> **These counts need a correction that is not in the tables yet.** Two of the 20 arms hang almost straight down. With nothing to hold them they move only 49 and 84 mm, and some rows call that "held". Counted as fallen, the old board loses 20 of 20 arms with a dead brake. Bad runs then go from 138 of 180 to 9, or to 102 with the software alone. 20 of the 138 did not fall: the arm ignored an ordered stop and went on working. Also, in 1 of 20 healthy stops with both brakes and no handover, the board cut the supply for no reason. The arm stayed held.`

- **Why:** lines 6 to 12 are written by a program, so they cannot be corrected by hand today.
- **Source:** as items 5 to 8.

---

## B. HOLDARM counts: one step, with `studies/holdarm/report.py`

**The rule for the program.** The stored label alone cannot tell a held arm from one that hung. `report.py` must decide from the planted fault. An arm counts as fallen when the drive is off at the end and no working brake is connected to it:

| Fault | Arrangement |
|---|---|
| brake does not grip; frozen, brake does not grip; frozen, stop board stuck at run | Old board, handover only |
| brake lets go (during a stop); any drive fault with a dead brake | Old board, handover only |
| coupling broken, second holder does not close; brake and second holder do not close | All |

All changed cells below come from machines 1009 and 1014. I opened every such row: the drive is off in each.

### 5. HOLDARM 33: what "fell" means [page, but in this step]

- Old: `- **Fell:** more than 100 mm further than a healthy stop, or not at rest at the end.`
- New: `- **Fell:** more than 100 mm further than a healthy stop, or still on its way at the end, or left with the drive off and no working brake connected to it. Two arms that hang almost straight down fall under the last rule although they often moved less than 100 mm. We say so beside the number.`
- **Why:** the same end counts as "held" with the old board and "fell" with the handover. "Still on its way" must stay: machine 1027 in the whole fault list moved 78 mm with the drive on and is counted as fallen.
- **Source:** opened: `hold-confirmation.jsonl`, machine 1009 (48.6 mm under both labels); `all-confirmation.jsonl`, machine 1027; `study.py`, `measure()`. High confidence. The rule is a choice; a third label would also be honest.

### 6. HOLDARM 6, 7: one dead brake [program, `short()`]

**Line 6**
- Old: `the arm fell on 18 of 20 machines with the old board and on 5 of 20 with the careful handover (between 10 and 46 % of such machines).`
- New: `nothing held the arm on 20 of 20 machines with the old board and on 5 of 20 with the careful handover (between 10 and 46 % of such machines). It dropped more than 100 mm on 18 and on 3 of them.`

**Line 7**
- Old: `2 hung almost straight down, where the brake cannot be tested, and swung to the bottom.`
- New: `2 hung almost straight down, where the brake cannot be tested. With nothing holding them, one sank 49 mm and stopped on gear friction, the other swung 84 mm, past the bottom.`

- **Source:** opened: the 5 fallen arms are machines 1000, 1004 and 1007 (671 to 1,199 mm) and 1009 and 1014 (48.6 and 84.0 mm). Machine 1014 still moved 2.5 mm in its last 0.1 s. High confidence.

### 7. HOLDARM 9: the headline count [program, `short()`]

- Old: `bad runs went from 132 of 180 to 9 of 180. The software alone brings them to 98.`
- New: `bad runs went from 138 of 180 to 9 of 180, counting every arm that nothing held. 20 of the 138 did not fall: the arm ignored an ordered stop and went on working. The software alone brings them to 102.`
- **Source:** hand: three old-board rows gain 2 each, 132 + 6 = 138. The software keeps two of those rows as they were, 98 + 4 = 102. High confidence.
- **Same step:** `library/BRIEF.md` line 42 still says 132 and 98.

### 8. HOLDARM 12: healthy stops were not all healthy [program, `short()`]

- Old: `the handover ended well on 20 of 20 machines. The drive stays on for 287 / 293 ms (middle / worst). Without a handover it is 46 / 46.`
- New: `with one brake the handover ended well on 20 of 20 machines, and the drive stays on for 287 / 293 ms (middle / worst). On 2 of the 20 the arm hung and the brake was not tested. With both brakes and no handover the drive is off after 46 ms. On 1 of 20 the board then took a ringing arm for a moving one and cut the supply. Both brakes held the arm, but a cut can take healthy neighbours down. With both brakes and the handover, 1 of 20 called for help although nothing was wrong, and the drive stayed on for up to 330 ms where the handover ended well. 1 of 20 allows up to 22 % of such machines.`
- **Source:** opened: `stops-confirmation.jsonl`, machine 1017: "joint still moves after the stop" and reset at 96 ms, "supply cut" at 105 ms; with the handover "the arm sinks" at 361 ms. Longest time 329.6 ms on machine 1016. Hand: (1 − p)^20 + 20 p (1 − p)^19 = 0.05 gives p = 0.22. High confidence.

### 9. HOLDARM 59, 64, 65, 72, 73: the first table [program, `holding()`]

| Line | Old | New |
|---|---|---|
| 59 | `Brake does not grip \| 18 of 20` | `Brake does not grip \| 20 of 20` |
| 64 | `Frozen, stop board stuck at run \| 18 of 20` | `Frozen, stop board stuck at run \| 20 of 20` |
| 65 | `Frozen, brake does not grip \| 18 of 20` | `Frozen, brake does not grip \| 20 of 20` |
| 72 | `19 of 20 \| 19 of 20 \| 97 / 97 \| 97` | `20 of 20 \| 20 of 20 \| - \| -` |
| 73 | `18 of 20 \| 2 of 20 \| 39 / 54 \| 54` | `20 of 20 \| 3 of 20 \| - \| -` |

(The backslash before each bar belongs to this table, not to the page.)

Add below the mark `<!-- /holding -->`:
- New: `**Two arms that hung almost straight down count as fallen wherever nothing held them,** here and in the next two tables, although they often moved less than 100 mm.`

- **Source:** opened: machines 1009 and 1014 in each row. The review's note said "in lines with 20 of 20". That is wrong for the broken coupling, where the same two arms fell 129 and 127 mm. High confidence.

### 10. HOLDARM 85: brake lets go during the stop [program, `arm()`]

- Old: `19 of 20, held 49 / 49 mm`
- New: `20 of 20`
- **Source:** opened: `during-confirmation.jsonl`, machine 1009, drive off, 48.6 mm. High confidence.

### 11. HOLDARM 101, 102, 104, 111: drive faults with a dead brake [program, `inside()`]

| Line | Old, last two cells | New |
|---|---|---|
| 101 Drive program frozen | `5 of 6 \| 0 of 6` | `6 of 6 \| 0 of 6` |
| 102 Program frozen at full voltage | `6 of 7 \| 0 of 7` | `7 of 7 \| 0 of 7` |
| 104 Weak wrong voltage | `5 of 6 \| 0 of 6` | `6 of 6 \| 0 of 6` |
| 111 Drive answers nothing | `6 of 7 \| 0 of 7` | `7 of 7 \| 0 of 7` |

- **Source:** opened: machine 1014 twice (84 mm) and 1009 twice (49 mm), the drive off in all four. Line 109 stays at 2 of 7, because its five held arms still have a running drive. High confidence.

### 12. HOLDARM 66: one arm sank unseen [page]

Add below the note of item 9:
- New: `**Gear slips with the joint angle sensor frozen:** on one more machine with the second gear the arm sank 71 mm, and nobody noticed.`
- **Source:** opened: machine 1002, 71.5 mm, drive on. Empty log: review. High confidence.

### 13. HOLDARM 134: a column with the wrong name [program, `ways()`]

- Old: `Peak on the holder, N·m`
- New: `On the holder, 19 of 20 machines stay below, N·m`
- **Why:** the program prints the value that 95 % of machines stay below. The second brake alone can pull 4 × 15 × 1.75 = 105 N·m; the table says 88.
- **Source:** opened: `compare.py` line 57, `np.quantile(x['top'], .95)`. High confidence.

### 14. WHOLELEG 118: quote the corrected HOLDARM counts [page]

- Old: `Letting go slowly while watching the angle might help. Not tried.`
- New: `Letting go slowly while watching the angle helped on the single joint ([HOLDARM](HOLDARM.md)): with a dead brake nothing held the arm on 5 of 20 machines instead of 20 of 20. Not tried on a leg.`
- **Source:** item 6. High confidence.

---

## C. Wrong facts, page text only

### 15. HOLDARM 146, 147: "held" arms that were still falling [page]

Add below the mark `<!-- /ways -->`:
- New: `**Read 0 of 300 for the spring and the counterweight when the coupling breaks,** not 9 and 28. Nothing holds those arms. They were still in the air when the run ended.`
- **Why:** the runs last 0.6 s. The cells must stay until a new run, because a test compares them.
- **Source:** `code-studies/holdarm.md`, bug 3, upheld in its review. High confidence.

### 16. HOLDARM 46: a second weak spot [page]

Add after
- Old: `A better rule needs new tuning and new test machines.`
- New: `**A second one.** The test starts when the motor is still, not when the arm is. In 15 stored runs with both brakes and the handover, a ringing arm led to the message "the arm sinks, the drive keeps it" although a brake held it. In 5 of them the coupling was broken, so the drive could not keep it. Do not open a brake on the strength of that message.`
- **Source:** opened: 1 healthy stop, 6 runs in `hold-confirmation.jsonl` and 8 in `during-confirmation.jsonl`; `hold.py`, state `closed`. High confidence.

### 17. HOLDARM 41: the program does not watch the swing [page]

- Old: `2. After 180 ms, once the motor is still and the arm has finished one whole swing on its gear, lower the drive's torque limit to nothing over 100 ms.`
- New: `2. After 180 ms, once the motor is still, lower the drive's torque limit to nothing over 100 ms. The 180 ms should cover one swing of the arm on its gear, but the program does not check that the arm is quiet.`
- **Source:** opened: `hold.py`, `if since >= c['wait_s'] and calm`; `calm` is the motor's angle. High confidence.

### 18. HOLDARM 92: a broken coupling gives misleading messages [page]

- Old: `A coupling that breaks once both brakes are shut is held, but nobody reports it. Look for it before the next start.`
- New: `A coupling that breaks once both brakes are shut is held, but nobody names the fault. Without a handover the board only noticed on 2 of 20 machines that the joint still moved, and cut the supply. With the handover it said on 5 of 20 that the drive keeps the arm, which it cannot. Look for a broken coupling before the next start.`
- **Source:** opened: machines 1008 and 1016 without the handover; 1003, 1006, 1008, 1016 and 1017 with it. High confidence.

### 19. HOLDARM 50: one rule has no test [page]

- Old: `Each rule has its own test.`
- New: `Most rules have their own test; the rule for missing health pulses has none yet.`
- **Source:** opened: no planted mistake for pulses in `mutants.py`, no test for them in `test_holdarm.py`. The words "caught all ten" stay, because a test searches for them. High confidence.

### 20. HOLDARM 23, 127: some machines were not new [page]

**Line 23**
- Old: `All scoring runs used the finished virtual joint and machines not used before.`
- New: `All scoring runs used the finished virtual joint. The fault runs used machines on which no fault had been played. The healthy work repeats machines and jobs that the joint's own healthy runs had already used.`

**Line 127**
- Old: `The 20 new machines had no false stop, which still allows up to 14 % of machines with one.`
- New: `The 20 machines had no false stop, which still allows up to 14 %. For the mixed jobs they were not new: the joint's own healthy runs had played the same machines and jobs, and machine 1022 of that longer list was stopped once for no reason. A rate needs fresh machines.`

- **Source:** `tests/holdarm-REVIEW.md`, hole 2; `joint/cases/report.py`. Machine 1022 was opened by an earlier reader. High confidence.

### 21. WHOLELEG 183: how far the foot went [page]

- Old: `A slipping gear or a brake that does not grip lets the foot travel up to 0.7 m too far.`
- New: `A slipping gear took the foot up to 0.2 m off its plan. A brake that does not grip let it travel up to about 0.5 m too far (hand correction).`
- **Why:** nobody noticed the slipping gear, so the rest of a healthy swing was counted as error. The brake was compared with a stop made 50 ms earlier.
- **Source:** the page's own table, line 177: 207 mm off the plan. `code-studies/wholeleg.md`, bugs 1 and 2. Hand: 580 mm − 2.1 m/s × 0.05 s = about 480 mm. High confidence for the gear, medium for the brake.

### 22. WHOLELEG 171 to 180: remove a column [program, `table()` in `wholeleg/page.py`]

- Old, line 171: `| Fault while the leg swings | Legs | Runs | Foot off the plan, mm | Foot past a planned stop, mm |`
- New: `| Fault while the leg swings | Legs | Runs | Foot off the plan, mm |`
- Line 172 loses one `---: |`. Lines 173 to 180 lose their last cell. In the program, drop the last heading and the last `mid(...)` of the swing table.
- **Why:** see item 21. The column can return when it is measured from the first action.
- **Source:** as item 21. High confidence.

### 23. LANDCATCH 90, 88, 93, 105, 143, 6, 9: the table counts hops, not rest [page and program]

**Line 90** [page]
- Old: `Machines that ended still, with the foot on the floor, at all eight moments:`
- New: `Machines whose foot never rose more than 10 mm after the fault, and which were not still folding at the end, at all eight moments. A leg can fail this and still come to rest. With tied windings the leg ends folded, resting on its block. In the column "Wrong way" the motor itself often lifts the foot.`

**Line 88** [page]
- Old: `### Caught legs still bounce, and the brake is the reason`
- New: `### Caught legs hop, and the brake makes it worse`

**Lines 93, 105, 143** [program: `held()`, `bounce()`, `adds()` in `landcatch/page.py`]
- Old: `Held still, of 200 at 1.8 m/s`, `Held still, of 48 at 1.8 m/s`, `Held still, torque gone`
- New: `Did not hop, of 200 at 1.8 m/s`, `Did not hop, of 48 at 1.8 m/s`, `Did not hop, torque gone`

**Line 6** [page]
- Old: `and the leg comes to rest more often.`
- New: `and the leg hops less often.`

**Line 9** [page]
- Old: `With the full set nearly every leg still hopped or moved at 1.8 m/s, and forces reached about 930 N.`
- New: `With the full set nearly every leg hopped more than 10 mm at least once or was still moving at 1.8 m/s. Leg forces reached about 930 N, with a broken gear. That is 11 to 12 times the weight on the leg.`

- **Source:** `code-studies/landcatch-REVIEW.md`, bug 3, A and E; `landing/SECOND.md`, "Changes that fell"; `model.py`, `verdict()`. Hand: 930 ÷ (8 × 9.81) = 11.9. A test needs the words "forces reached about 930 N". No link to the old heading exists in our pages. High confidence.

### 24. LANDCATCH 182: the fold before the brake grips [page]

- Old: `folds the leg by another 35 to 76 mm before the brake grips (pencil sum, noticed after 2 or 17 ms).`
- New: `folds the leg by another 4 to 45 mm before the brake grips, and up to about 10 mm more while it stops (pencil sum, noticed after 2 or 17 ms). So an early notice matters a lot.`
- **Why:** the old sum lets the motor pull until the brake grips. The simulation switches it off at the notice.
- **Source:** `code-studies/landcatch.md`, bug 1, upheld; opened: `gait.py`, `pushed_fold()`. Hand, at 68.3 m/s²: 17 ms gives 9.9 + 34.8 = 45 mm, 2 ms gives 0.1 + 4.1 = 4 mm. High confidence.
- **Later, together:** `pushed_fold()` and the test that asserts 35 and 76 mm. The page edit alone breaks no test.

### 25. LANDCATCH 86: energy kept is not energy put in [page]

- Old: `a landing leg carries little energy. In the full set the block took at most 4.4 J at 1.2 m/s and 14.2 J at 3.0 m/s. Its maker allows 34.5 J per hit.`
- New: `a leg with 8 kg on it lands with little energy. In the full set the block **kept** at most 4.4 J at 1.2 m/s and 14.2 J at 3.0 m/s. By hand, with the sprung foot and a broken gear, one hit puts in at most 10.5 J at 1.8 m/s and 26 J at 3.0 m/s. Its maker allows 34.5 J per hit. At 3.0 m/s a motor pulling the wrong way, or a stiff foot on a hard floor, may reach 36 J.`
- **Source:** `landing/SECOND.md`, change 1 (3 of 3); ACE TUBUS sheet, issue 08.2016, p. 101. High confidence for "kept", medium for the hand sums.

### 26. LANDCATCH 255, 273: withdraw the transistor [page]

**Line 255**
- Old: `| Tying without power | Transistor that conducts when unpowered, onsemi UJ3N065025K3S | Normally on, 25 mΩ typical, 250 A pulsed (UJ3N065025K3S/D rev. 4, pp. 1-2). **A candidate, not a design** |`
- New: `| Tying without power | Transistor that conducts when unpowered | No part chosen. The onsemi UJ3N065025K3S we first listed falls short when hot: with no gate voltage its typical curve ends near 150 A, and our worst case at 1.8 m/s is 168 A (UJ3N065025K3S/D rev. 4, pp. 4-5) |`

**Line 273**
- Old: `The transistor above is rated 85 A without a break at 25 °C case temperature, and 250 A for pulses short enough to keep it below 175 °C.`
- New: `Test the magnets up to 168 A before trusting this. A pass at 71 A proves little, because the maker already allows 80 A for 3 s.`

- **Source:** `landing/SECOND.md`, changes 4 and 7; the 168 A is in the page's table, line 270. Maker's curve, read by the library's three reviewers, not reopened here. High confidence.

### 27. LANDCATCH 254: the shorter block hits harder [page]

- Old: `Higher forces, see above`
- New: `**Do not use it here:** in our model, with a broken gear, the leg force reached 2,209 N, against 1,721 N on the bare stop. That stop is modelled with a rubber face, so a metal one would hit harder`
- **Source:** opened: `fail.json` at 1.8 m/s, gear broken. High confidence, in our model only.

### 28. LANDCATCH 227 to 242: show one force per fault [program, `fail()`]

- Old, line 227 only (line 66 has the same words and stays): `Largest leg force at 1.8, N`
- New: `Largest leg force at 1.8, N: gone / wrong way / gear`

| Row | Old | New |
|---|---:|---|
| Windings + block | 883 | 485 / 488 / 883 |
| Damper + block | 510 | 510 / 499 / 450 |
| Brake + block | 883 | 512 / 790 / 883 |
| Only the block works | 1130 | 951 / 1130 / 875 |
| Windings, block missing | 1721 | 485 / 456 / 1721 |
| Damper, block missing | 510 | 510 / 499 / 450 |
| Windings with one wire open + block | 883 | 458 / 636 / 883 |
| Windings tied 10 ms late + block | 883 | 474 / 751 / 883 |
| Windings through diodes + block | 883 | 465 / 540 / 883 |
| Damper at half strength + block | 715 | 586 / 715 / 532 |
| Windings + TS35-19 | 2209 | 485 / 1016 / 2209 |
| Windings + TR76-46 | 900 | 485 / 456 / 900 |
| Damper + TR76-46 | 510 | 510 / 499 / 450 |
| Only TR76-46 | 996 | 945 / 996 / 903 |

- **In the program:** print the three values of `d[c, 1.8, k]['leg'][1]` for k = 1, 3, 4 instead of their largest.
- **Why:** a broken gear sets the 883 in all five rows that show it, which hides what late tying costs.
- **Source:** opened: `fail.json`, all 42 rows at 1.8 m/s. High confidence.

### 29. LANDCATCH 247: an open wire does cost force [page]

- Old: `**One open wire or late tying hardly shows** in hits, so it must be tested on purpose, for example at every start.`
- New: `**One open wire or late tying hardly shows** in hits, but raises the leg force by 30 and 54 % when the motor pulls the wrong way. Test for it on purpose, for example at every start.`
- **Source:** item 28. Hand: 636 ÷ 488 = 1.30, 751 ÷ 488 = 1.54. High confidence.

### 30. LANDCATCH 68, 69: machines hit by either fault [program, `three()`]

| Row, speed | Old | New |
|---|---|---|
| Planned 4 N·m brake, 1.8 m/s | `183 / 200 / 200` | `185 / 200 / 200` |
| Planned brake + block, 3.0 m/s | `4 / 82 / 65` | `5 / 82 / 65` |
| Planned brake + block, 3.6 m/s | `133 / 192 / 171` | `137 / 192 / 171` |

- **In the program:** count the machines in either hit list, not the larger of the two counts.
- **Source:** opened: the hit lists in `score.json`. The "4" of the planned brake at 1.2 m/s stays (review). High confidence.

### 31. LANDCATCH 74: what the largest force shows [page]

Add below the mark `<!-- end score -->`:
- New: `The largest force nearly always comes from a broken gear. When the motor pulls the wrong way at 1.8 m/s, brake and block give 804 N, tied windings and block 521 N.`
- **Source:** opened: `score.json`; both show 932 N with a broken gear. High confidence.

### 32. LANDCATCH 196: this run is older than the finished joint [page]

- Old: `The joint model was still being reviewed, so it must be repeated on fresh machines and at several moments when the joint is final.`
- New: `This run was made before the joint was finished and has not been repeated. It also needs fresh machines and several moments.`
- **Source:** opened: `on_joint.json`, `"joint_final": false`; `independent/commercial/build/JOINT_READY` exists. High confidence.

### 33. WHOLELEG 81: the winding was warm in the sum [page]

- Old: `1.5 × I² × 24 mΩ.`
- New: `1.5 × I² × 26.4 mΩ, the winding at 50 °C.`
- **Source:** hand: 1.5 × 32.5² × 0.0264 = 42 W, as in the table; 24 mΩ gives 38 W. High confidence.

---

## D. Numbers that wait for a new run

### 34. HOLDARM 32: our healthy stop is too long [page]

Add after
- Old: `The tables also give the larger distance **from the fault itself**.`
- New: `For a moving arm our healthy stop is probably 8 to 15 mm too long, perhaps 23 mm. Where nobody ordered a stop, the distances are too small by up to that much. Where a stop was ordered, the faulty run has the same error, so the direction is open. All must be run again.`
- **Why:** the robot computer leaves out the slowing torque.
- **Source:** `code-joint/FIXLIST.md`, F3; `CONFLICTS.md`, row 21. Medium confidence.
- **What it could change:** the 0 of 20 with a second gear should survive, 65 + 23 = 88 mm. The whole fault list is at the edge: its largest held value is 77 mm, and 77 + 23 = 100 mm.

### 35. LANDCATCH 194: the same yardstick [page]

Add below the mark `<!-- end joint -->`:
- New: `The first row must be made again: its planned stop is probably 8 to 15 mm too long. The two frozen rows do not use it.`
- **Source:** as item 34. Medium confidence.

### 36. HOLDARM 131: the small model is a little kind [page]

Add after
- Old: `a strong but slow brake on the joint itself lets the hand drop further than a small fast one behind a gear.`
- New: `Drops of arms that were moving down fast are too small, by hand 20 to 30 mm. So the counts within 100 mm are a little too high. The order of the holders should stay; the numbers need a new run.`
- **Source:** opened: `compare.py` line 45, 50 ms of free travel. The 20 to 30 mm is a hand sum in `code-studies/holdarm-REVIEW.md`, N1. Medium confidence.

---

## E. Advice that is too strong or too weak

### 37. HOLDARM 20, 21: the two advice rows [page]

**Line 20**, add after
- Old: `This is no permission to stand under the arm`
- New: `. Before building it, repair the rule "joint still moves after the stop": it cut the supply in 1 of 20 healthy stops. The arm stayed held`

**Line 21**
- Old: `It also saves the arm when both brakes are dead.`
- New: `When both brakes were dead, the drive went on holding the arm on 17 of 20 machines, for as long as it has power.`

- **Source:** item 8; `CONFLICTS.md`, row 24. Opened: 17 of the 20 rows end with the drive on. High confidence.

### 38. HOLDARM 154: the second gear is not a full second path [page]

- Old: `the shortest drop of the brakes, and a whole path of its own. It adds about 0.6 N·m of friction, and the hand sinks up to 15 mm while it takes over from a dead motor brake. It is the same kind of gear as the first, so a design flaw in that gear would hit both.`
- New: `the shortest drop of the brakes. It is a path of its own only if it has its own shaft, hub and clamp on the arm. It adds about 0.6 N·m of friction. In simulation the hand sinks up to 15 mm while it takes over from a dead motor brake. By hand it is about 25 mm with the 2.0° of play that one user reports for other stages of this kit. It is the same kind of gear as the first, so a design flaw in that gear would hit both. Its aluminium output shaft may be too weak in the same way.`
- **Source:** `gears/play.md`, "Sinking onto the second holder". Hand: (34.9 + 27.8) mrad × 0.4 m = 25 mm. A test needs "sinks up to 15 mm". The 2.0° is one user report, low confidence; the sum is sound.

### 39. HOLDARM 174: the steel shaft is not in the cost [page]

Add below the mark `<!-- /cost -->`:
- New: `Not in this sum: a steel output shaft for the second gear. Do not order one yet. Its strength depends on the top speed, which is not decided.`
- **Source:** `guide/apply/win-08.md`, line 67. High confidence that it is open.

### 40. HOLDARM 43: a good brake may be blamed [page]

- Old: `If the motor turned meanwhile, its brake slips and the board says so.`
- New: `If the motor turned more than 3.4° meanwhile, the board blames its brake. With a second brake it says so and lets go; with one brake the drive takes the load back. The brake's maker allows at least 5° in such a test, so a good brake may be blamed. Measure a good brake first.`
- **Source:** opened: `hold.py`, `motor=.004`. Hand: 0.004 rad × 15 = 0.06 rad = 3.4°. The 5°: mayr static brake test leaflet, read by the library (`brakes/SECOND.md`, change 2). High confidence.

### 41. HOLDARM 48: a dead brake can still pass [page]

Add at the end of the paragraph
- Old: `An earlier version reported a good brake.`
- New: `By hand, the handover can still pass a dead brake when the arm hangs about 74 to 79° below level, and from about 63° with a cold, stiff gear. We have not simulated that.`
- **Order:** [win 2](../guide/apply/win-02.md), edit 9, searches for the same old sentence and adds its own text there. Leave the sentence in place. Apply win 2 first and put this one last.
- **Source:** `code-studies/holdarm.md`, bug 4, upheld. Hand: cos⁻¹(4.8 ÷ 17.28) = 74°, cos⁻¹(3.3 ÷ 17.28) = 79°, cos⁻¹(7.8 ÷ 17.28) = 63°. Medium confidence.

### 42. LANDCATCH 114, 196: do not carry the delay or the tying over to an arm [page]

**Line 114**, add after
- Old: `That is an idea to test, not a result: it was not run on fresh machines.`
- New: `Do not delay the brake on an arm or a standing leg: in our gentle landings a prompt brake kept every leg off its stop when the torque was gone, and tied windings alone let every leg sink to it.`

**Line 196**, add after
- Old: `**This may help every joint, not only legs.**`
- New: `It slows an arm, it does not hold one. With a dead brake the hand would still sink at about 0.5 m/s (hand sum).`

- **Source:** `landing/SECOND.md`, change 2 and "Changes that fell"; `landing/shorting.md`, finding 18. Hand: 13.9 A through about 74 mΩ gives 1.24 rad/s × 0.4 m = 0.5 m/s. Medium confidence.

### 43. LANDCATCH 57, 58: two verdicts on ideas [page]

**Line 57**
- Old: `**Out.** Its force grows with speed squared: huge at first contact, then almost nothing to hold the weight`
- New: `**Out for one fixed hole.** Its force grows with speed squared: huge at first contact, then almost nothing to hold the weight. The sizes we tried could not pass our 0.3 m/s limit, so the count of 24 says little`

**Line 58**
- Old: `**Stays.** Fast and free, but the leg keeps sinking slowly`
- New: `**Stays.** Fast, and it costs no walking power. It needs its own switches, resistors and stored charge, and the leg keeps sinking slowly`

- **Source:** `code-studies/landcatch.md`, bug 4; `landing/SECOND.md`, change 5. Hand: √(78.5 ÷ 600) = 0.36 m/s. High confidence.

### 44. LANDCATCH 256, 262, 321: three missing conditions [page]

**Line 256**
- Old: `Works only while the drive is alive`
- New: `Works only while the drive is alive and without a fault. Our stop board's reset ends it, so the two cannot be used together`

**Line 262**, add after
- Old: `ACE offers the curves of all types on request.`
- New: `A cold block may be stiffer than we assumed. Test it at room temperature, then at the lowest temperature the robot must meet.`

**Line 321**, add after
- Old: `The switch-over needs its own study.`
- New: `Two conditions are known. The circuit may close only after the drive is off, or it shorts the supply (about 380 A by hand). If it needs a voltage to turn on, it must store its own charge.`

- **Source:** `landing/shorting.md`, finding 11 (code reading); `landing/SECOND.md`, changes 5 and 6. The cold warning rests on another plastic, so low confidence there; medium for the rest.

### 45. LANDCATCH 175: the two slowest columns are nearly one test [page]

Add below the mark `<!-- end gait -->`:
- New: `The speeds are those 1 to 4 mm above the floor. In the first two columns the legs touch down at about 0.15 to 0.28 and 0.24 to 0.34 m/s, so they are nearly one test.`
- **Source:** `code-studies/landcatch.md`, bug 2. Hand: √(0.05² + 2 × 9.81 × 0.004) = 0.28 m/s. High confidence.

### 46. WHOLELEG 164: a better program would not be enough [page]

- Old: `The balance program and the limits were tuned for half the body. Better ones might do better.`
- New: `The balance program and the limits were tuned for half the body. Better ones would not be enough: standing undisturbed, the knee already takes 39 to 49 A with the whole body and 50 to 60 A with the other leg as well. The motor's maker allows 40 A in still air, and our drive's limit is 60 A. This joint is too weak for that load.`
- **Source:** `code-studies/wholeleg-REVIEW.md`, C; `load.json`, read by an earlier reader. High confidence.

### 47. WHOLELEG 115, 105, 107, 155: small differences mean little [page]

**Line 115**
- Old: `Runs last 3 s after the cut, less if the leg comes to rest.`
- New: `Runs last up to 3 s after the cut. A leg that seems at rest ends its run early, sometimes 0.25 s after the cut. Small differences between "stood" and "rocked" therefore mean little. The knee result does not depend on this: its distance to the edge was larger with the wait on 12 of 12 legs.`

**Line 113**, add below the `<!-- end -->` of the fault table
- New: `A standing hip and ankle carry little torque, so a slipping gear there was hardly tested.`

**Line 156**, add below the `<!-- end -->` of the load table
- New: `With all of the body, or the other leg too, "stood" and "rocked" after a planned stop are not reliable. The falls are.`

- **Source:** `code-studies/wholeleg-REVIEW.md`, A and B; `code-studies/wholeleg.md`, bug 4 and hidden assumptions. High confidence.

### 48. WHOLELEG 217: a fuse for each drive is not the answer [page]

- Old: `A fuse or trip for each drive might protect the other two. We have not tried it.`
- New: `A fast switch for each drive might protect the other two, but we plan none now: on paper our switch breaks its driver chip's speed limit. A fuse for each drive does not replace the branch trip. Neither was tried here.`
- **Source:** `followup/shorted-drive-COUNT.md`, rows 1 and 3; `debates/switch-per-FINAL.md`. Medium confidence: hand sums and simulation.

---

## Dropped

- **WHOLELEG 178**, a corrected cell for the brake that does not grip: item 22 removes the whole column.
- **HOLDARM 146, 147**, cells "corrected by hand": the table test would fail. Item 15 is a note instead.
- **HOLDARM 165**, a new table row "steel shaft, at least 650 MPa": same test, and win 8 holds that order. Item 39 replaces it.
- **HOLDARM 48**, deleting "An earlier version reported a good brake.": win 2 needs that sentence.
- **HOLDARM 154**, "sank up to 15 mm" and "needs the same steel replacement": a test needs "sinks", and the steel is not decided.
- **HOLDARM 59**, the note "2 of these came to rest by themselves": machine 1014 was still swinging.
- **LANDCATCH 175**, new column headings: a program writes them. Item 45 is a note instead.
- **LANDCATCH 196**, "The joint model is final now": later proposals change the joint again.
- **WHOLELEG 217**, "the branch switch opens first" as the reason: the later vote gives a firmer one.

## Still stands

- **HOLDARM:** a second gear with its own brake, both closing at the order. 9 of 180 bad runs with it, all from one double fault. The software cannot help when a gear slips or a coupling breaks. Speed matters more than torque for the holder.
- **LANDCATCH:** the 46 mm block does nearly all the catching, for 8 kg up to 1.8 m/s. Tied windings roughly halve the force while the gear is whole, and cannot hold a leg up. A missing block is the failure that matters.
- **WHOLELEG:** the knee result, 2 of 12 falls against none, with the page's own caution that this can be chance. No clear difference for hip and ankle. Something must end the current of the known fault; when and how is open.

## What needs a run

- **Light:** the small model of item 36, with the correct free travel and longer runs for item 15.
- **Heavy, after the joint's planned stop is repaired:** the HOLDARM distances, the WHOLELEG current and swing tables, and LANDCATCH 188 to 194.

## What this version does not cover

- **No test was run.** Which edits keep the tests green is a prediction from reading `test_holdarm.py`, `test_landcatch.py`, `test_wholeleg.py` and the three page programs.
- **Not reopened here:** the makers' sheets, the stored whole-leg currents, the walking sums, and the masses and prices of the holders.
- **Wins 5, 14 and 15** also touch these pages (HOLDARM 215, WHOLELEG 274). Nothing here changes those lines.
