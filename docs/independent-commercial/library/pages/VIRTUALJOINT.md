# Corrections for VIRTUALJOINT.md and REALITY.md

**Proposal only: needs the owner's yes. Nothing applied.**

**VIRTUALJOINT: the counts of stopped runs mostly stand. The advice on padding is unsafe, the relay comparison is misleading, and no "within 25 mm" or "beyond a healthy stop" number should be quoted until one missing term is repaired and the runs are repeated. REALITY: no number is wrong, but four sentences need new words.**

*2026-12-23, third version, after a [review](VIRTUALJOINT-REVIEW.md). By reading code, stored rows and tests, and by hand sums. No test or simulation was run. Joint numbers are our simulation; "by hand" marks an estimate. Nothing was built or measured.*

## How to use this page

- **Find the old text, never a line number.** Each old text stands once on the page. "Insert after" means: keep the old line and put the new text below it.
- **Never edit between `<!-- name -->` and `<!-- /name -->`.** `cases/report.py` fills those tables from stored runs, and `tests/test_joint_all.py` fails on a hand change. So corrections to them are notes below the table.
- **Some sentences outside the tables are tested word for word.** The new texts keep those words, by reading.
- **An [edit card](../guide/apply/README.md) wins over this page.** What the cards already carry is [listed below](#left-to-the-edit-cards), not repeated.
- Paths: `joint/` means `independent/commercial/joint/`.

**The one cause behind most reruns.** Every faulty stop is compared with a healthy planned stop of the same machine. The simulated robot computer slows the arm at 100 rad/s² but sends 0 as acceleration (`joint/host.py`, stop branch of `orders`). The torque for slowing down, 0.308 kg·m² × 100 rad/s² = 30.8 N·m at the joint, is never ordered. So our healthy stop is about 8 to 23 mm too long by hand ([review of the repair list](../code-joint/FIXLIST-REVIEW.md), F3).

## VIRTUALJOINT.md: apply first

### 1. Advice on padding and distances to people

Old:

```text
Plan padding, end stops and distances to people with the right-hand column, not with the middle one.
```

New:

```text
The right-hand column is the harder case. **Do not size padding, end stops or distances to people with either column:** a weight in the hand goes further at this speed. Nobody may be within reach of a powered joint. The column also leaves out the healthy stop itself: in the worst of these runs the hand moved 413 mm in all.
```

- **Reason:** the column shows 324 mm for a run in which the hand moved 413 mm. The arm in the model is also lighter than a real one.
- **Source:** `joint/cases/results/fastest-confirmation.json`, "frozen, brake minus switch stuck on", machine 3: `moved_mm` 413.4, `beyond_healthy_mm` 324.1. All but the last sentence is [card 5](../guide/apply/win-05.md)'s text. If card 5 is in, add only the last sentence.
- **Confidence:** high for the stored numbers.

### 2. The headline on the relay

Old:

```text
With a plain relay on the health wire in their place, 1 did. Our boards are not yet shown to be worth much more than that relay.
```

New:

```text
With a plain relay on the health wire in their place, 1 did. **Do not read that as "a relay is enough".** It was an ideal, very fast relay, and in 28 more runs the motor stayed powered behind the closed brake: 7 with a frozen drive, and 21 in planned stops, where nobody told a working drive to let go. If a powered motor counts as bad, the relay has 42 bad runs of 154 and both boards have 13. This comparison must be repeated before it can say what our boards are worth.
```

- **Reason:** our scoring calls a joint "stopped" when the outputs are off **or** the brake holds. That hides a powered motor.
- **Source:** `joint/cases/scoring.py`, `held`. Recounted from `layers-moving-selection.json`: with the relay, four faults have no "motor let go" on all 7 counted machines, 4 × 7 = 28. With both boards in place there are none. The relay has 14 bad runs in `layers-moving-selection.md`, so 14 + 28 = 42. Same count in the [final verdict](../debates/relay-or-boards-FINAL.md).
- **Confidence:** high for the count, in our simulation.

### 3. Notes under the four headline counts

Insert after:

```text
<!-- /points -->
```

New:

```text
- **Do not quote the 25 mm counts above.** Eight of the 699 runs were compared from the wrong place, so 691 is the right count of these runs. Our healthy stop is also about 8 to 23 mm too long by hand. When that is repaired, 691, 44 and 249 will probably fall.
- **444 of 464 includes 16 empty runs.** The fault "output stage ignores off" was planted with strength zero. Without them it is 428 of 448. In at least 80 of these the broken part was never needed, so they show only that a planned stop works without it.
- **"Stopped" means that the brake had closed or the motor was off.** It does not prove both.
- **"Unnoticed" and "no effect" hold only for the time we watched,** 0.45 s after most faults.
```

- **Reason:** 699 − 8 = 691 (item 8). 444 − 16 = 428 and 464 − 16 = 448 (item 4). Five rows of 16 runs equal a healthy stop.
- **Source:** `joint/cases/play.py`, `AFTER = .45`; page rows "watcher limits far too large", "branch switch stuck closed", "reset lead broken" and both joint force sensor rows; [scoring review](../code-joint/scoring-REVIEW.md), bug A.
- **Confidence:** high for the counts, medium for "will probably fall" (a hand estimate).

### 4. Notes under "Stops with a broken part"

Insert after:

```text
<!-- /ordered -->
```

New (leave an empty line above it):

```text
- **Output stage ignores off: not tested.** The fault was planted with strength zero.
- **Reset lead broken: no real break.** Before the stop our model reads the lead as healthy, after it as low. No single break does both. A broken lead should be noticed at once; that was not played.
- **Watcher decides nothing:** the test question came at whole seconds. At a random phase about 7 of 16 would be caught within our 0.45 s by hand, the rest within 1 s.
- **For parts whose failure the board notices at once, the distances are too small:** the comparison starts 50 ms late.
```

- **Reason:** `IGNORES` has no value, so it is 0, and the model reads 0 as "healthy". 0.45 s × 16 machines ÷ 1 s = 7.
- **Source:** `joint/cases/faults.py` (`IGNORES`), `joint/cases/more.cpp` (`case 8`, `v != 0`), `joint/outside/boards.py` (`reset_V`, and `math.floor(t)` for the question), `joint/cases/play.py` (`self.stop(s.t + ask)`); [boards review](../code-joint/boards-REVIEW.md).
- **Confidence:** high, by code reading.

### 5. Dead parts that stay silent

Old:

```text
**Several dead parts stay silent until they are needed:** the reset lead, the output stage, the branch switch, the force sensor.
```

New:

```text
**Several dead parts stay silent until they are needed:** the branch switch, the force sensor, and a reset lead whose resistor is open. An output stage that ignores "off" was not really played in this table. By reading the code it would stay silent too, with the motor still on.
```

- **Reason:** follows from item 4. The sentences after it stay.
- **Source:** as item 4; [faults review](../code-joint/faults-REVIEW.md), bug 2.
- **Confidence:** high that it was not played, medium that it would stay silent.

### 6. "A plain relay did nearly as well"

Old:

```text
- **A plain relay did nearly as well as both boards.** It needs our changes in the drive, because they make the health wire go quiet. What it misses is wrong orders: four of the seven machines no longer noticed them at all. Three of those four were already past 25 mm with the boards, so the table counts only one. The relay also has no answer when the drive ignores "off", and it cannot do a planned stop. Those cases need two broken parts or are hardly in this list.
```

New:

```text
- **The fast relay closed the brake nearly as often as both boards, but it cannot switch the motor off.** In 28 runs the motor stayed powered behind the closed brake. In 21 of these a robot computer that says "off" should cure it. In the 7 with a frozen drive only a reset or a supply cut can. In those 21 our simulation also closed the brake for the relay, on an ordered stop.
- **The relay believes the drive.** It needs our changes in the drive, because they make the health wire go quiet. If the health signal always looks healthy, the relay should be no better than having no boards, by reasoning: 119 bad runs of 154.
- **It misses wrong orders.** Four of the seven machines no longer noticed them at all. Three of those four were already past 25 mm with the boards, so the table counts only one. A real relay contact is slower, and that was not played.
```

- **Reason:** the old text says these cases are hardly in the list. They are 28 of 154 runs.
- **Source:** `joint/outside/boards.py`, `think()`: without boards, an ordered stop still closes the brake. `joint/cases/layers.py`, `CASES`: three faults with an ordered stop. 119 is the "both boards" row of `layers-moving-selection.md`.
- **Confidence:** high for the counts, medium for the 119 (not played with the relay).

### 7. Notes under the layer table

Insert after:

```text
<!-- /layers -->
```

New (leave an empty line above it):

```text
**These counts will be repeated.** They hide a motor that stays powered behind a closed brake: 28 more runs with the relay, and 21 more with both boards gone. The relay in this table is ideal: it has our own 0.17 to 0.29 ms timer and fast brake circuit, not a relay contact. One fault in the list was never planted.
```

- **Reason:** as items 2 and 4. With both boards gone, three faults with an ordered stop keep the motor on: 3 × 7 = 21.
- **Source:** recounted from `layers-moving-selection.json`; `joint/outside/data.py`, `lapse_ms=u(.17, .29)`.
- **Confidence:** high.

### 8. Notes under "Every fault, on fresh machines"

Insert after:

```text
<!-- /kinds -->
```

New (leave an empty line above it; card 5's label goes here too, in either order):

```text
**Do not quote the 25 mm and "beyond" columns.** Our healthy stop is about 8 to 23 mm too long by hand, so most of these distances are too small. A few are too large (cut supply wire, lost battery). For faults during a planned stop the direction is open.

- **Joint sensor slipped while off:** 0 within 25 mm, not 8. The comparison began in the wrong place.
- **Stop parts:** 16 of the 256 runs never had their fault. Without these the row is 15 faults, 240 runs, 220 stopped, 210 within 25 mm. The row "A planned stop was ordered" becomes 28, 448, 428 and 418.
- **Two or three at once:** in 16 runs an output stage that should ignore "off" was healthy by mistake. 16 more repeat another row.
- **Messages:** "orders lost" used one random pattern for all machines, so count it as about one test, not 16.
```

- **Reason:** all 16 slipped arms moved 35 to 90 mm, yet 8 of them score 0.02 to 13 mm. 236 − 16 = 220, 226 − 16 = 210, 434 − 16 = 418.
- **Source:** `level1-confirmation.json`, 16 rows "joint angle sensor slipped otherwise while off", all opened; `play.py` (`stand` goes to the fault run only; `default_rng(79)` for the bus); `faults.py`.
- **Confidence:** high for the counts, medium for 8 to 23 mm.

### 9. The supply cut test

Old:

```text
| Supply cut | Weak wrong voltage, output stage ignores off, reset lead broken | 30 ms | **never** |
```

New:

```text
| Supply cut and main contactor | Weak wrong voltage, output stage ignores off, reset lead broken | 30 ms | **never** |
```

Old:

```text
- **The supply cut is the last resort, and nothing replaces it.** Without it the motor pushes against the closed brake for ever, with about 27 A. That needs three things broken at once.
```

New:

```text
- **Cutting the supply is the last resort, and it can be done in two places.** The test took away the branch switch and the main contactor together. The motor was then still pushing against the closed brake when our run ended, 0.45 s after the fault, with about 27 A that makes torque. The whole current is about 77 A by hand. That needs five things broken at once: the three in the table and both switches. The contactor alone should end it after about 43 ms by hand, but it stops every joint.
```

- **Reason:** taking away "cut" holds both switches closed. The stored 27 A is only the torque-making part of the current.
- **Source:** `joint/outside/boards.py`, `if 'cut' in self.off: c.branch = c.contactor = True`; `joint/cases/backups.py` (`late_a` from `iq_a`, end at 0.45 s). 77 A: 2.27 V ÷ 0.0295 Ω, [faults review](../code-joint/faults-REVIEW.md). 43 ms: 12.5 + 1 + 12 + 17, [repair list review](../code-joint/FIXLIST-REVIEW.md).
- **Confidence:** high for the two switches, medium for 77 A and 43 ms.

### 10. Notes under the top-speed table and the unnoticed faults

Insert after:

```text
<!-- /fastest -->
```

New (leave an empty line above it):

```text
**Do not quote the "beyond" columns** (our healthy stop is too long, see the note below the first table). The 244 mm for a cut supply wire is mostly the ordered move itself; by hand about 46 mm are wrong motion.
```

Insert after:

```text
<!-- /missed -->
```

New (leave an empty line above it):

```text
These distances are where the hand was when our runs ended, 0.45 s after most faults. Drifting orders were still growing.
```

- **Reason:** once the hand is 2 mm off its path at the first action, the score also counts the ordered move. 302.9 − 162 − 95 = 46 mm.
- **Source:** `play.py` (`scoring.SEEN_MM`); [scoring review](../code-joint/scoring-REVIEW.md), bug 4. "Brake never opened" was watched for 0.99 to 1.60 s (stored `seconds`).
- **Confidence:** medium for 46 mm (a hand sum), high for the rest.

### 11. Two kinds of "frozen" in the level comparison

Insert after:

```text
<!-- /levels -->
```

New (leave an empty line above it):

```text
Eight of the 52 pairs compare a crash with a freeze (next point). Without them it is 44 of 44 with the same outcome, and 37 of 44 with the same part first. Four of the seven differences left are the silent robot computer.
```

Old:

```text
- **A frozen program** is seen by two parts within 0.2 ms of each other, and either may win.
```

New:

```text
- **"Frozen" was not the same fault at both levels:** a crash at level 0, a stopped program at level 1. So the two rows with a frozen program compare different faults.
```

- **Reason:** 11 rows differ in the first part, 4 of them "drive program frozen". 52 − 8 = 44, and 11 − 4 = 7.
- **Source:** `levels-confirmation.md`, counted; `joint/image/chip.py`, `inject`: `hang` is sent, while its own comment says that `masked` equals level 1's freeze; [emulator review](../code-joint/emulator-REVIEW.md).
- **Confidence:** high.

### 12. Notes under the three-joint table

Insert after:

```text
| Corrected | 39 mm | 10 mm | 38.7 V | stays |
```

New (leave an empty line above it; after card 5's label if that is in):

```text
The three distances use the healthy stop that is too long, so they will be repeated. The 38.7 V says nothing about the clamp. It starts at 40.8 V, and the run with a working clamp gives the same 38.7 V.
```

Old:

```text
, only 1 V under the drive's own limit.
```

New:

```text
. That is the diode voltage in our model, 46.75 V, so the 1 V of room under the drive's own limit is not a result.
```

- **Reason:** the first number never reached the clamp. The second returns a value that we typed in, the middle of a data-sheet range.
- **Source:** `joint/results/leg.json`, 0.75 s: 38.7082 V with and without the clamp, 46.8166 V in the last case; `data.py` (`clamp_on` 40.4 to 41.2, `diode_v` 44.4 to 49.1); [supply](../code-joint/supply.md), bug 2.
- **Confidence:** high. The diode maker's own sheet was not opened here.

### 13. Notes under the locked prediction

Insert after:

```text
| Highest voltage, supply takes nothing back, V | 40.4 | 40.8 | 41.1 |
```

New (leave an empty line above it):

```text
**No distance here is clear space.** They were made with 0.18 kg·m², and without a working brake the arm falls all the way.

- "Hand moves" is the furthest point, not where the hand comes to rest.
- The planned stop is about 8 to 23 mm too long by hand, because our robot computer did not order the torque for slowing down. "Further than the planned stop" is too small by the same amount.
- The holding current depends on how the arm arrived: about 11.4 A after lowering, up to 15.6 A after lifting, by hand. Read it both ways.
```

- **Reason:** (16.51 − 2.57) ÷ 1.225 = 11.4 A and (16.51 + 2.57) ÷ 1.225 = 15.6 A. The locked numbers themselves stay.
- **Source:** `joint/predict.py` uses `moved_mm`, and `scoring.py` makes that the largest distance; [reality vote](../reality/SECOND.md), changes 1 and 7.
- **Confidence:** medium (hand sums on estimated friction).

## VIRTUALJOINT.md: weaker or overtaken, apply second

### 14. The branch cut after a reset

Old:

```text
That takes the branch's healthy joints down too.
```

New:

```text
That takes the branch's healthy joints down too. The 9 ms rule behind this is under repair: a joint at rest can trip it too. Whether a late cut follows a reset is not decided.
```

- **Reason:** "still moving" means over 0.15 rad/s. One step of the 12-bit angle over 5 ms already reads 6.283 ÷ 4,096 ÷ 0.005 s = 0.31 rad/s.
- **Source:** `studies/boardfirmware/fw/decide.h:131`; [CONFLICTS](../CONFLICTS.md), point 3. **Confidence:** high.

### 15. A slip that is no whole motor turn

Old:

```text
A slip that is no whole motor turn was caught, but only once the brake was already open.
```

New:

```text
The other slips we played, 0.1 to 0.3 rad, were caught, but only once the brake was already open. By hand, a slip under about 0.1 rad can pass unseen.
```

- **Reason:** smaller slips were never played. By hand up to 65 + 42 = 107 mrad, 43 mm at the hand, can pass.
- **Source:** `joint/cases/faults.py`, spread of that case; [angle vote](../angle/SECOND.md). [Card 14](../guide/apply/win-14.md) changes the last sentence of the same point; both fit. **Confidence:** medium.

### 16. A brake that never opened

Old:

```text
is noticed only about 0.6 s after the start, when the arm is far behind its plan.
```

New:

```text
is noticed only 40 to 140 ms after the first move begins, when the arm is about 40 mm behind its plan.
```

- **Reason:** the 0.6 s counts from power-up, and the first move begins at 0.55 s. The notices came at 591 to 688 ms on 9 machines, so 41 to 138 ms. The limit is 0.10 rad × 0.4 m = 40 mm.
- **Source:** `joint/cases/work.py`, `T0 = .55`; `level1-confirmation.json`; `boards.py`, `track=.10`. **Confidence:** high.

### 17. The machine left out of the layer table

Old:

```text
so there was nothing to compare with.
```

New:

```text
so there was nothing to compare with. This favours the boards in the table: without them, or with the relay, the same healthy run was not stopped.
```

- **Reason:** a false stop is a cost of the boards, and the table hides it.
- **Source:** `layers-moving-selection.json`: machine 11 is "spoiled" with everything in place, and has scored rows without the boards and with the relay. **Confidence:** high.

### 18. How often healthy work was stopped

Old:

```text
and once more on another set of 8.
```

New:

```text
and once more on another set of 8. A later study with the same board rules found 0 of 28 in a first scoring and 4 of 28 in a second.
```

- **Reason:** one number alone looks firmer than it is. The next sentence, "That is far too little work…", stays.
- **Source:** [WATCHMORE](../../topics/WATCHMORE.md), last points of its healthy-work section. **Confidence:** high, in simulation.

### 19. Better motion rules

Old:

```text
Better rules are the subject of a running study (`studies/watchmore`).
```

New:

```text
[WATCHMORE](WATCHMORE.md) has since tried extra rules. They do not cure this: today's own rules stopped 4 of 28 healthy machines there, three of them with a person pushing.
```

- **Reason:** the study is finished. **Source:** as item 18. **Confidence:** high.

### 20. Bad current readings

Old:

```text
The force sensor sees them, but today it only advises.
```

New:

```text
A force sensor sees some of them: in a later study it could warn in 27 of 64 runs, and 26 stayed unnoticed even so.
```

- **Reason:** the old sentence is too strong. 11 noticed + 27 warned + 26 unseen = 64.
- **Source:** WATCHMORE, first points. **Confidence:** high, in simulation.

### 21. A brake after the gears

Old:

```text
A second brake on the arm's side is being studied in [HOLDARM](HOLDARM.md).
```

New:

```text
[HOLDARM](HOLDARM.md) tried a second gear with its own brake on the arm's side, closing at the same moment as the first. With a broken coupling 0 of 20 arms fell instead of 20, with a slipping gear 0 instead of 18. With a slipping gear **and** a frozen joint angle sensor 9 of 20 still fell.
```

- **Reason:** the study is finished. **Source:** [HOLDARM](../../topics/HOLDARM.md), its tables. **Confidence:** high, in simulation.

### 22. The careful handover

Old:

```text
A careful handover is being tested in [HOLDARM](HOLDARM.md).
```

New:

```text
A careful handover ([HOLDARM](HOLDARM.md)) cut the falls from 18 to 5 of 20 machines. A brake that lets go after the handover still dropped 20 of 20.
```

- **Reason:** the study is finished, and the handover helps only if the brake is already dead when it is tested. **Source:** HOLDARM, first points. **Confidence:** high, in simulation.

### 23. The drive's own watchdog

Old:

```text
One moment, so not a reason to remove it.
```

New:

```text
The reset lead did the same at its own single moment: 87 mm with it, 29 mm without. One moment each, so not a reason to remove either.
```

- **Reason:** the page names only one of the two parts that hurt.
- **Source:** `joint/cases/results/backups.md`, last column. **Confidence:** high; one machine and one moment.

### 24. The clamp and 48 V

Old:

```text
The drive is set to stop itself at 47.8 V.
```

New:

```text
That value mostly returns the voltage of the protective diodes in our model, drawn between 44.4 and 49.1 V. The drive is set to stop itself at 47.8 V.
```

- **Reason:** the 48 V reads like a result. **Source:** `data.py`, `diode_v`; [supply](../code-joint/supply.md), bug 2. **Confidence:** high for the model.

### 25. Current out of the battery

Old:

```text
Only current *out of* the battery counts. Contactor stays
```

New:

```text
Only current *out of* the battery counts. Contactor stays. In hardware the limit, 0.5 A here, must be above the sensing chip's own error, about 0.8 A by hand
```

- **Reason:** 200 µV ÷ 0.25 mΩ = 0.8 A, more than the model's limit.
- **Source:** `boards.py`, `amps > .5`; the 200 µV is from [boards](../code-joint/boards.md), not reopened. **Confidence:** medium.

### 26. What "stuck healthy" means

Old:

```text
**Health wire:** the drive toggles it while its control loop runs.
```

New:

```text
**Health wire:** the drive toggles it while its control loop runs. "Stuck healthy" means that false pulses go on. A wire stuck at one level goes quiet and closes the brake.
```

- **Reason:** three readers asked for this difference. **Source:** [vote](../followup/smallest-stop-COUNT.md), row 8; `faults.py`, `health_stuck`. **Confidence:** high.

### 27. Perfect sensors

Old:

```text
rotor inertia, battery and cable values are estimates.
```

New:

```text
rotor inertia, battery and cable values are estimates. In healthy runs the current sensors are perfect, and friction does not grow with speed.
```

- **Reason:** two limits that the page does not name. **Source:** `data.py`, `sense={}` and `FRIC` (a fixed and a load part only). Cards 5 and 10 add points beside it; all fit. **Confidence:** high.

### 28. The prediction is committed

Old:

```text
Commit it before ordering.
```

New:

```text
It was committed on 2026-12-22 (`f9445748`).
```

- **Reason:** done. The commit holds the file with the same checksum, `175229a7ca4c…`. If card 7 is applied, a later sentence there changes too.
- **Source:** `git show f9445748`. **Confidence:** high.

## REALITY.md

`tests/test_reality.py` checks this page's tables and a few counts. By the review's reading, none of these edits touches them.

### 29. Inertia against dry friction

Old:

```text
**On a walking leg, the motor's own inertia matters more than dry friction.**
```

New:

```text
**In our fit of a walking leg, the motor's own inertia took more torque than dry friction.**
```

Old:

```text
Any torque estimate from current must include it.
```

New:

```text
Any torque estimate from current must include it. Another whole-robot fit found about two to three times less inertia. With its values the three numbers would be about 1.3, 1.5 and 2.9 N·m, each below our dry friction. So which one matters more is open.
```

Old:

```text
and rotor inertia was larger |
```

New:

```text
and rotor inertia was larger in our fit |
```

- **Reason:** the claim rests on our own fitted inertia. 2.6 × 0.080 ÷ 0.155 = 1.3; 3.9 × 0.061 ÷ 0.16 = 1.5; 7.0 × 0.062 ÷ 0.15 = 2.9 N·m.
- **Source:** [arXiv 2509.06342](https://arxiv.org/html/2509.06342v1), Table 5; `studies/reality/report.txt`, "law" rows. Read by the earlier readers, not reopened for this version. **Confidence:** medium: the two robots may differ in version.

### 30. The damping setting

Old:

```text
We do not know why; the units may differ.
```

New:

```text
Another study found a similar gap on this kind of robot: 4.3 to 5.5 beside a setting of 0.6. That makes a mix-up of units less likely. The cause is not known.
```

- **Reason:** outside evidence exists now. "Probably real" would go too far, because the [reality vote](../reality/SECOND.md) lists it as undecided.
- **Source:** same paper, Tables 2 and 5 (mean of twelve joints 4.98). **Confidence:** medium: its number lumps motor, gear and firmware together.

### 31. Borrowed planetary friction

Old:

```text
**Weakened.** Not a planetary test, but borrowed friction failed here. Use it only until your own gear is measured
```

New:

```text
**Weakened.** Not a planetary test, but borrowed friction failed here. The 0.37 comes from one 9:1 gear. One maker's two nearest 15:1 gears need about 1.1 and 1.8 N·m just to start turning from the output, three to five times as much. Use it only until your own gear is measured
```

- **Reason:** 1.1 ÷ 0.37 = 3.0 and 1.8 ÷ 0.37 = 4.9.
- **Source:** Harmonic Drive HPGP data, sizes 14 and 20, by [gears/friction](../gears/friction.md); the maker calls its values approximate. The sheet was not reopened for this version. **Confidence:** medium.

### 32. Friction belongs to one gear

Old:

```text
**A friction number belongs to one gear, not to a gear type.**
```

New:

```text
**A friction number belongs to one gear, not to a gear type.** It also belongs to one set of seals: in one robot's joint motor, taking the sealing rings out cut static friction by 70 %.
```

- **Reason:** outside support that goes further. **Source:** [arXiv 2503.01255](https://arxiv.org/pdf/2503.01255), Table III, read by the earlier readers. **Confidence:** medium: one motor.

## Left to the edit cards

- **"The drive lets go 20 ms after the last one."** and **"What could help, not tried: a counter in every order…"**: [card 16](../guide/apply/win-16.md), step D, has both texts.
- **"The load is 17.3 N·m with the hand 0.4 m from the joint."**: [card 5](../guide/apply/win-05.md) has a whole section. Write "a 4 N·m brake" there, not "the weakest brake".
- **The label "0.18 kg·m², not clear space"** under five tables, and the warning above the prediction: card 5.
- **The hot brake, "29 mm more"**: [card 20](../guide/apply/win-20.md).

## Dropped

- **Hand edits inside the filled tables** (691, 428 of 448, "not tested", 44 of 44, new row names): they break a test. Now notes in items 3, 4, 7, 8, 10 and 11.
- **Rewording the tested sentence "295 of 320 … only 44 … gave 249"**: breaks a test. Now in item 3.
- **"About, to be repeated" inside the three-joint table**: breaks a test. Now in item 12.
- **A new row name for "Program frozen: hand moves"**: it holds for all "hand moves" rows, so it became a note in item 13.
- **"Reset resistor open: 16, 0"** as the new name for "reset lead broken": only half right, see item 4.
- **"The 5.3 is probably real"** in REALITY: undecided, see item 30.
- **"44.4 to 49.1 V is our estimate"**: it is a data-sheet range at 25 °C, by the supply review.
- **One table of the four clocks (20, 30, 50, 100 ms)** under "Permission": two votes asked for it, but no text exists yet.

## Checked and still standing

- **Stops:** 771 of 992, 295 of 320 at top speed, and 94 of 96 falls when nothing can hold the arm, all as counts.
- **Two faults pass every layer on all 16 machines:** drifting orders, and a slip of one motor turn.
- **The 312 mm under "Supply" is no wild swing.** The page already says so.
- **16 good machines of 16 still allow 17 % bad ones:** 0.05^(1/16) = 0.83.
- **Something must close the brake** when the drive lets go.
- **The times for the reset lead, stop wire and watchdog,** each for one machine and one moment.
- **All five clashes between parts,** in the model.
- **The locked numbers,** for this one light arm.
- **REALITY:** the tables that earlier readers compared with stored results agree. The rival tables were not compared.

## Not checked

- Whether the tests pass after these edits. By reading they should; run `test_joint_all.py`, `test_reality.py` and `test_documents.py` after applying.
- Any number that needs a new run, above all how far 691, 44 and 249 fall.
- The library sums for 77 A, 43 ms, 46 mm, 107 mrad and 0.8 A, beyond their last step.
- Whether other main pages repeat the old sentences in other words.

## Changed in this version

Every item now has exact old and new text. This time I recounted the 28 and 21 runs, the 16 slipped arms, the 413 mm and the 11 level differences from stored rows, and reopened the code named in items 2, 4, 6, 9 and 11. The review's verdicts held. Three details differ from it: the 413 mm no longer depends on card 5, the row name of "Program frozen" is left alone, and "119 of 154" for a relay with a false health signal is marked as reasoning.
