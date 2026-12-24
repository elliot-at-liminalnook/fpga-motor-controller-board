# Corrections: RECOMMENDATION, WHERE-CUSTOM, REV-E-ADVICE

**Proposal only: needs the owner's yes. Nothing applied.**

**The main advice stands: buy open drives, keep Revision E on paper, draw no board yet.** But several sentences that support it are wrong or have lost their conditions. The four to fix first:

1. The plain relay "did nearly as well" (R1). It often left the motor switched on.
2. A robot leg "misses by 3% in a fast crouch" (R2). By hand it is about 10% short at our 60 A setting.
3. The kit's output shaft needs replacing, and the steels advised so far may bend too (R3).
4. "2 of 76 robots fell when only the bad joint lost its supply" (R4). The brake and reset did that, not the supply cut.

*2026-12-23, third version, after a [review](RECOMMENDATION-REVIEW.md). Reading, text search and hand sums only. No simulation, program or test was run. Every distance and count is our simulation unless marked. The three pages were not edited.*

## How to use this

- **Find the old text, not the line number.** Each OLD below is one unbroken piece of a line and occurs once in its page. NEW replaces it whole.
- **Links in NEW start from the main page's own folder.**
- **Some lines get two or three edits.** Their old texts do not overlap, so the order does not matter.
- **The [win cards](../guide/apply/README.md) come first.** Cards 2, 4, 5 and 6 also touch RECOMMENDATION. No edit here changes a text that they look for.
- **One test must change with R12.** See [Tests](#tests).

**Words.** *Bad day*: weak motor, more winding resistance, double gear friction. *Slow noise*: error in a current reading that changes slowly. *Reset*: holding the drive's processor still, which switches its transistors off.

**"Opened"** means that I read the source line for this version. **"Library"** means that I rely on the page named.

## RECOMMENDATION.md

Most important first.

### R1. Line 44: draw neither board yet

```text
OLD: Start with the one that watches; it can guard a first joint. The one that cuts the supply is real power electronics, and its switch is unproven ([design](topics/STOPBOARD.md)). **Do not start on them yet:** in our newest simulation a plain relay did nearly as well on most faults, and we are still checking that ([virtual joint](topics/VIRTUALJOINT.md))
NEW: **Draw neither board yet.** The first candidate for a loaded bench joint is a small guard: a stop board with timers but no processor, if a repaired comparison agrees. In our first comparison 13 of 154 runs were bad with both boards. A plain relay in their place added only 1 by our score, but left the motor switched on in 28 more. One fault in that list was never really planted. The board that cuts the supply is real power electronics, and its switch is unproven ([design](topics/STOPBOARD.md), [virtual joint](topics/VIRTUALJOINT.md))
```

- **Reason.** Our score also counts a joint as stopped when the brake is closed and the motor still pushes.
- **Source.** Opened: `joint/cases/scoring.py`, line with `z['held']`; `joint/cases/faults.py`, where "ignores off" has value 0; [VIRTUALJOINT](../../topics/VIRTUALJOINT.md) 183 and 194; [final verdict](../debates/relay-or-boards-FINAL.md), 3 votes to 0. Library: the count of 28.

### R2. Line 30: the leg

```text
OLD: Our 43.5 kg simulated robot misses its worst case by 3% in a fast crouch and by 28% holding a half crouch.
NEW: On a bad day (weak motor, more winding resistance, double gear friction) our 43.5 kg simulated robot misses by 28% when it holds a half crouch, because the motor overheats. If a program eases the motor's torque after each stop, the miss is 7%. Drag inside the motor is not counted, so both may be worse. By hand, a half-second crouch is about 10% short at our 60 A setting, so crouch more slowly. Do not expect it to climb stairs or catch a hard stumble.
```

- **Reason.** The 3% joined the knee's torque to 12 rad/s. That is the speed of an invented example leg. This knee peaks at 3.75 rad/s.
- **By hand.** 48 N·m available at 60 A, 53.6 needed: 48 ÷ 53.6 = 0.90.
- **Source.** Opened: `studies/legratio/checks.json`, 15:1 rows (−0.031, −0.279, −0.068); [leg load count](../legloads/SECOND.md), findings 2 and 8, 3 votes on both facts, 2 on slowing down.

### R3. Line 68: the output shaft

```text
OLD: 15:1 gears made from stages of one bought kit.
NEW: 15:1 gears made from stages of one bought kit. Its aluminium output shaft must be replaced by a short steel one before any brake stop. Do not order that shaft yet: first choose the top speed of the test. By hand, a stop from 4.7 rad/s puts 116 to 165 N·m on it, and the 690 MPa steel we looked at stays bent from about 147.
```

- **Reason.** By hand the kit's own shaft may stay bent from about 92 to 107 N·m.
- **Source.** Opened: [card 8](../guide/apply/win-08.md), lines 55, 56 and 132; [gears count](../gears/SECOND.md), change 1, 3 votes; [CONFLICTS](../CONFLICTS.md) 31. All loads are estimates.

### R4. Line 72: stop one joint

```text
OLD: In simulation 2 of 76 robots then fell when only the bad joint lost its supply, 22 of 76 when its whole leg did, and 45 of 76 when every brake closed. A switch for each joint is not designed or priced yet
NEW: In simulation 2 of 76 robots then fell when only the bad joint was stopped, by its brake and reset. 22 of 76 fell when its whole leg also lost its supply within 21 ms (a 23rd was still toppling), and 45 of 76 when every brake closed. So we plan no supply switch for each joint. A short cuts the branch at once. Whether a branch is also cut some time after a reset is not decided
```

- **Reason.** In the program the joint lets go at 3.5 or 12 ms. The supply cut follows at 13 or 21 ms.
- **Source.** Opened: `studies/robotstop/plant.cpp`, function `strike`; [final verdict](../debates/switch-per-FINAL.md); CONFLICTS 3 and 7. Library: the 23rd robot, [code review](../code-studies/robotstop-REVIEW.md).

### R5. Line 73: two branches for a leg

```text
OLD: Use 1.0 Ω for two heavy joints, and 0.5 Ω or two branches for a whole leg.
NEW: Use 1.0 Ω for two heavy joints. Give a whole leg two branches, each with its own fuse, diodes and clamp: the three hip joints on one, knee and ankle on the other.
```

- **Reason.** Four heavy joints peaking together draw 4 × 41 = 164 A. Our paper switch may trip from 140 A.
- **Source.** Opened: CONFLICTS 7; [PACKAGE](../../topics/PACKAGE.md) 46, which already says "Use two branches"; [ROBOTSTOP](../../topics/ROBOTSTOP.md), table "What one cut takes with it".

### R6. Line 74: eight cells, not nine

```text
OLD: We chose 9 lithium cells, 37.8 V full, for speed when the battery is low.
NEW: Plan on 8 lithium cells, 33.6 V full, with the legs held to 10 rad/s. By hand that leaves only about 4% of voltage to spare on a bad day. We first chose 9 because our example leg turns at 12 rad/s, a speed we made up. Most of our other pages still use 9.
```

- **By hand.** 11.20 V per phase available, 10.78 V needed: 0.42 ÷ 10.78 = 4%.
- **Source.** Opened: [battery, final](../debates/battery-FINAL.md), 2 votes to 1, about 60% sure. The advice to buy no battery yet stays.

### R7. Line 74: the short

```text
OLD: A short could draw 840 A or more and start a fire.
NEW: A short could draw more than 1,000 A and start a fire (estimate: 600 to 2,500 A for a small pack, up to 7,600 A for a stiff one).
```

- **By hand.** 8 full cells at 30 mΩ: 33.6 ÷ 0.030 = 1,120 A.
- **Source.** Opened: [comparison](../blind/pack-short-COMPARE.md). Every value is an estimate, for 9 cells.

### R8. Line 110: more faults in our firmware

```text
OLD: A review found four faults in it that could hurt someone. They are repaired, and not yet tried on a board.
NEW: A first review found four faults in it that could hurt someone. Those are repaired, and not yet tried on a board. Later readings found more that are not repaired. One example: after our stop board resets a drive, the lock that should make it ignore motion orders is open. The motor does not start by itself, but a robot computer that keeps sending orders can move it.
```

- **Reason.** The lock closes only after a watchdog reset, not after a reset through the pin.
- **Source.** Opened: `joint/image/combined/joint.patch`, function `Boot`; [lock review](../followup/lock-after-reset-REVIEW.md). Library: [patches count](../patches/SECOND.md).

### R9. Line 71: what the brake cannot do

```text
OLD: a brake, and a second angle sensor after the gears.
NEW: a brake, and a second angle sensor after the gears. This brake holds nothing once the gear or coupling breaks. A heavy arm that could ever come down on somebody also needs a second holder after the gear. Even two are not shown to be enough near people.
```

- **Source.** Opened: [brake verdict](../debates/brake-side-VERDICT.md), "Decision".

### R10. Line 89: a bad current sensor

```text
OLD: Revision E's second sensors do catch a dead current sensor, which our firmware rule cannot
NEW: Our voltage rule cannot see a stuck current sensor. Revision E's second sensors can. In simulation a separate check, that the three currents add up to zero, noticed a stuck or dead sensor in every moving run on six machines, some only after 43 ms. At rest it missed most stuck ones. It can never see all three sensors reading low together. The version in our firmware patch must be repaired first: by hand it misses a dead sensor above about 3 rad/s. This check is not in our virtual joint
```

- **Reason.** The tested sensor was stuck, not dead, and only the voltage rules were tried.
- **Source.** Opened: `studies/guardpack/results/faults.json`, `sum_new`. Moving: 24 of 24 stuck, 24 of 24 zero, slowest 42.9 ms. Holding: 2 of 6 and 5 of 6. Also [WEAKOUT](../../topics/WEAKOUT.md) 21 and [prior 8](../guide/prior-8.md).

### R11. Lines 84, 80 and 83: Revision E's lead, with its conditions

```text
OLD: Our outside board takes 9 to 65 ms.
NEW: It is not usable yet: in our joint it also disturbed 9 of 14 healthy machines, even with very quiet current readings. Our outside board takes 9 to 65 ms for a slipped angle sensor, and up to 86 ms for a weak wrong voltage.
```

```text
OLD: Between about 40 and 50% of full voltage, Revision E is still clearly better on a heavy joint.
NEW: With that check alone, Revision E is still clearly better between about 40 and 50% of full voltage on a heavy joint. In simulation a second firmware rule closes that gap in distance off the path, but it is not ready (below).
```

```text
OLD: Revision E noticed a sensor 3 A wrong in 48 of 48 simulated runs, and moteus in none.
NEW: Revision E noticed a sensor 3 A wrong in 48 of 48 simulated runs, and moteus in none, with limits fitted to each drive. The 48 runs are 8 machines. With the same limits on both, neither saw it.
```

- **Source.** Opened: [REVEINJOINT](../../topics/REVEINJOINT.md) 9 (5 machines in ordinary work, 6 in a planned stop, 9 different ones); [GUARDPACK](../../topics/GUARDPACK.md), "One current reads 3 A off"; WEAKOUT 40 to 50; `studies/fresh2/published.py` for the 86 ms.

### R12. Line 87: 960 faults

```text
OLD: Each noticed all 960 faults on a falling joint, and kept the hand within 4 mm of where a healthy stop leaves it.
NEW: Each noticed all 960 planted faults, of one kind, on joints that were lowering, holding or lifting. At 12 to 50% of full voltage neither let the hand end more than 4 mm further off its path than a healthy stop does. Along its path moteus can go further: 86 mm at 15:1 in a reviewer's run, and 102 mm in one of our 960, against 8 and 7 mm on Revision E.
```

```text
OLD: with 15:1 gears. Both have a fix in simulation
NEW: with 15:1 gears. That needs a 20 ms brake. With 32 ms a later study gives 124 mm. Both have a fix in simulation
```

- **Reason.** Only 320 of the 960 runs lower the load.
- **Source.** Opened: WEAKOUT 3, 17 and 54; `studies/fresh2/published.py`, remarks on these sentences. The 102 mm run had 8:1 gears (CONFLICTS 28).

### R13. Line 89: why neither fix is ready

```text
OLD: **Neither fix is ready.**
NEW: **Neither fix is ready.** At the 20 kHz we plan, our two moteus rules probably make the new voltage 25 µs late, so keep them off in first motor tests. They also cannot be loaded on top of our main firmware file.
```

```text
OLD: both miss about half the cases where the program believes its own wrong voltage.
NEW: both miss about half the cases where the program believes its own wrong voltage. A second firmware rule raises moteus to 197 of 240, but 45 of those came after more than 2 ms.
```

- **Reason.** A control step takes about 4,561 processor cycles. The voltage must be written by cycle 4,250. Nobody has logged the write itself, so "probably" must stay.
- **Source.** Opened: [patches report](../patches/REPORT.md), finding 4; [count](../patches/SECOND.md), change 8, 2 votes to 1; WEAKOUT 64; `published.py`, remark on the 197.

### R14. Line 113: the ending only

```text
OLD: With a 20 ms brake it is 53 mm, so buy a fast one.
NEW: With a 20 ms brake it is 53 mm. We found no maker that guarantees that time, so fit the fast coil clamp and measure the grip time. These are ten simulated machines: six moteus and four Revision E.
```

- **Reason.** Grip time also depends on the coil's circuit, not only on the brake bought.
- **Source.** Opened: [brakes count](../brakes/SECOND.md), page corrections, 3 votes; `published.py`, remark on the machines. [Card 5](../guide/apply/win-05.md) adds the warning about real arms after line 116.

### R15. Line 116: a fault at top speed

```text
OLD: With faults striking at top speed downwards, only 44 of 320 simulated runs stayed within 25 mm of wrong motion, against 249 at random moments.
NEW: With faults striking at top speed downwards, 295 of 320 simulated runs still stopped, but far fewer stayed close to the path than at random moments. The exact counts wait for a rerun ([virtual joint](topics/VIRTUALJOINT.md)).
```

- **Reason.** Our "healthy stop" is 8 to 15 mm too long, and both counts were measured from it.
- **Source.** Opened: VIRTUALJOINT 7; [repair list](../code-joint/FIXLIST.md), F3 rows; CONFLICTS 21.

### R16. Lines 111 and 112: false stops and blind spots

```text
OLD: The outside board stopped 3 of them, all from noise on the fault wire, and we made up how much noise there is.
NEW: The outside board stopped 3 of them. All three were pauses: the brake closed and the drive kept its torque. Our stop board, as designed, lets the drive go after 45 ms, so there they would be full stops. All came from noise on the fault wire, and we made up how much noise there is.
```

```text
OLD: and never in a one-second move.
NEW: and never in a one-second move. Part of this is our own mistake: the limit of our angle-jump check is too wide to act on this joint. It must be repaired and rerun.
```

- **By hand.** The check acts above 10 × 450 rad/s × 50 µs + 0.02 = 0.245 rad. The largest slip is 0.157 rad.
- **Source.** Opened: GUARDPACK 9 and the table "Arms paused"; `studies/guardpack/snap/guard/drivecheck.c` 11; [second reading](../code-studies/guardpack-REVIEW.md), bug 1.

### R17. Lines 41 and 70: the fingertip button first

```text
OLD: No motor needed ([checklist](topics/FIRSTJOINT.md))
NEW: No motor needed ([checklist](topics/FIRSTJOINT.md)). First bench-test one padded force button, about $111–130 in parts, not counted in this row. It decides whether gentle fingers are worth pursuing
```

```text
OLD: plus a force sensor in each fingertip, about $111–130. Without one, even a perfect drive passed 0 of 24 gentle-force tests.
NEW: plus a force sensor in each fingertip. One button costs about $111–130 and senses pressing only. The two-button tip we simulated costs $193–230, and its sideways sensing is unproven. Without one, even a perfect drive passed 0 of 24 gentle-force tests, on a cable finger with friction.
```

- **Reason.** A finger without friction passed 22 of 24 with no force sensor.
- **Source.** Opened: [sensing count](../sensing/SECOND.md), changes 1 and 2, 3 votes each ("before the c1": 2); `published.py`, remark. I did not look up the prices again.

### R18. Lines 104 and 106: the shares

```text
OLD: They have been corrected three times.
NEW: They have been corrected three times, and two reviewers since found more errors in this model. The paid-time answer survives them. Treat the free-time column as a thin lead for bought drives until it is rerun.
```

```text
OLD: In 83 to 85% of these draws the leg moves further after a fault than we assume you would allow, on every route
NEW: In 83 to 85% of these draws the leg moves further after a fault than the 40 to 250 mm we assumed you would allow, on every route. That was worked out for 8:1 gears and a 20 ms brake, so it is too high for the 15:1 leg advised here. It has not been rerun
```

- **Source.** Opened: [SHAKE](../../topics/SHAKE.md) 7 to 9; [second reading](../code-studies/shake-REVIEW.md), verdict. By that reading the free-time lead over a changed copy is near $2,900, not $1,677.

### R19. Lines 114 and 115: landing, and wrong orders

```text
OLD: 98 at 20 ms and 17 at 30 ms.
NEW: 98 at 20 ms and 17 at 30 ms. With 20% less damping and 10% more stiffness, only 111 of 160 were caught at 10 ms.
```

```text
OLD: and nobody here has designed one ([catch]
NEW: and nobody here has designed one for a robot of this weight. A [rubber end block](topics/LANDCATCH.md) worked in simulation for an 8 kg body on one leg ([catch]
```

```text
OLD: left the hand up to 169 and 187 mm off its path.
NEW: left the hand up to 169 and 187 mm off its path. The 169 mm is only where our run ended, 0.45 s after the fault. Drifting orders would have gone on.
```

- **Source.** Opened: `docs/rev-e/RACK-STOP.md` 36; [LANDCATCH](../../topics/LANDCATCH.md), first section; VIRTUALJOINT 103 for the 169. Library: the 8 kg and the 0.45 s.

### R20. Lines 31 and 34: two missing conditions

```text
OLD: The two tie only if the bought drive's slow noise is at most about 1 to 7 mA per phase above the custom board's.
NEW: With a 0.25 ms force loop, the two tie only if the bought drive's slow noise is at most about 1 to 7 mA per phase above the custom board's. With a 1 ms loop we showed no tie, but 6 mA was the quietest we tried.
```

```text
OLD: **Closed actuators cost $3,000 to $3,900 less for 24 joints.**
NEW: **Closed actuators cost $3,000 to $3,900 less for 24 joints.** That holds for low-priced units. At CubeMars list prices the saving disappears.
```

- **Source.** Opened: [SHOWDOWN](../../topics/SHOWDOWN.md) 3 and 58; [ARCHITECTURE](../../ARCHITECTURE.md) 7.

### R21. Lines 13, 66 and 75: three small voted additions

```text
OLD: Then you need a drive with a proper stop input.
NEW: Then try a small repair of the reset wiring first, which is untested. If that fails too, you need a drive with a proper stop input.
```

```text
OLD: **Do not buy motors for a whole limb until step 3 has checked the heat.**
NEW: **Do not buy motors for a whole limb until step 3 has checked the heat.** Buy one M8325s first, as a motor on test.
```

```text
OLD: **In simulation, most of these parts stand, crouch, lift 1 kg and take slow steps.**
NEW: **Use it indoors, dry and clean.** After a cold trip, wait overnight before powering it.

**In simulation, most of these parts stand, crouch, lift 1 kg and take slow steps.**
```

- **Source.** Opened: [own boards count](../ownboards/SECOND.md), row "Table", 2 votes; [motor count](../followup/motor-choice-COUNT.md), change 1, 3 votes; [surroundings count](../wave3/emissions/SECOND.md), rows 1 and 8, 3 votes.

## WHERE-CUSTOM.md

### W1. Line 16: a bad current sensor

```text
OLD: | **A dead current sensor** | Revision E's second sensors stopped 18 of 18 simulated runs at once. A firmware rule cannot see it, and 7 of 18 moteus runs were never stopped. One reviewer's runs, not yet a stored test | Second sensors, on any board or in an outside watcher |
NEW: | **A stuck or dead current sensor** | Revision E's second sensors stopped 18 of 18 simulated runs with a stuck sensor at once. Our voltage rule misses it: 7 of 18 moteus runs were never stopped. One reviewer's runs, not yet a stored test. In an earlier study a separate check, that the three currents add up to zero, noticed stuck and dead sensors in all 48 moving moteus runs, some only after 43 ms, but in only 7 of 12 at rest. It never sees three sensors that all read low together. The version in our firmware patch must be repaired first | First a repaired firmware sum check. Second sensors for small errors and for errors that all three share |
```

- **Reason.** This row is the main case for custom electronics, and it leaves out our own check.
- **Source.** As R10. 24 + 24 = 48 moving runs, 2 + 5 = 7 of 12 at rest.

### W2. Line 15: a weak wrong voltage

```text
OLD: noticed 960 of 960 on a falling joint and stayed within 4 mm of a healthy stop
NEW: noticed 960 of 960 faults on joints that lowered, held or lifted. At 12 to 50% of full voltage the hand ended at most 4 mm further off its path than after a healthy stop
```

```text
OLD: It is slower at its worst: the joint turned up to 86 mm further along its path, against 8 mm on Revision E
NEW: It is slower at its worst. In a reviewer's runs at 15:1 the joint turned up to 86 mm further along its path, against 8 mm on Revision E. Our own stored runs hold a worse one, at 8:1: 102 mm, against 7
```

```text
OLD: With 8:1 gears, 128 and 134 mm.
NEW: With 8:1 gears, 128 and 134 mm. All with a 20 ms brake. With 32 ms: 124 mm at 15:1, and 159 and 165 mm at 8:1.
```

- **Source.** As R12; `published.py`, remarks. The 159 and 165 are in WEAKOUT's table, opened.

### W3. Line 41: a load cell that breaks drops the load

```text
OLD: cut torque error 10 to 17 times on finger and arm joints, if its mount hardly sticks
NEW: cut torque error 10 to 17 times on finger and arm joints, if its mount hardly sticks. On a heavy joint in motion it was only 2.3 times. The cell then carries the whole load, so the joint needs two solid stops that nobody has designed yet, and nobody may be under it
```

- **Source.** Opened: [TORQUECELL](../../topics/TORQUECELL.md) 5 to 12.

### W4. Line 18: the monitor

```text
OLD: Our outside watcher takes 9 to 65 ms
NEW: Our outside watcher takes 9 to 65 ms for a slipped angle sensor. The monitor is not usable yet: it also disturbed 9 of 14 healthy machines in our joint
```

- **Source.** As R11.

### W5. Line 14: a strong wrong voltage

```text
OLD: At half voltage: 45, 39 and 17 mm
NEW: At half voltage: 45, 39 and 17 mm. These need a 20 ms brake. With 32 ms, on other machines, the last two become 50 and 46 mm, and 92 and 53 mm at half voltage
```

```text
OLD: It stopped 1 of 400 healthy x1 machines with heavy motors below top speed.
NEW: It stopped 1 of 400 healthy x1 machines with heavy motors below top speed. We chose the limit on the first 200. The other 200 had no stop, which still allows a rate of 1.5%. All ran at 15 kHz, not at the 20 kHz we plan.
```

- **By hand.** No stop in 200 still allows about 3 ÷ 200 = 1.5%.
- **Source.** Opened: [CURRENTCHECK](../../topics/CURRENTCHECK.md) 9; `published.py`, remarks.

### W6. Lines 5 and 11: scope of the page, and finger noise

```text
OLD: Revision E's fault results use its early control loop (commit `b4a9646`), without the separate fault monitor its team added later.
NEW: Unless a row says otherwise, Revision E's fault results use its early control loop (commit `b4a9646`), without the separate fault monitor its team added later.
```

```text
OLD: Above about 6 to 8 mA of slow noise per phase, gentle force suffers, if Revision E has 3 mA.
NEW: With a 0.25 ms force loop, gentle force suffers above about 6 to 8 mA of slow noise per phase, if Revision E has 3 mA.
```

```text
OLD: It passed 46 of 48 simulated fingers in one noise test and 40 of 48 in another.
NEW: It passed 46 of 48 simulated fingers in one noise test and 40 of 48 in another. That is 12 different fingers with four objects each.
```

- **Source.** Opened: the page's own rows 15, 16 and 18; SHOWDOWN 3; `published.py`, remark on the 48.

## REV-E-ADVICE.md

**Apply this block whole or not at all.** The page has exactly 700 words, and `test_latest.py` allows no more. By `wc -w` on each piece, the edits add 42 words and the cuts remove 44. Run `wc -w` on the page afterwards.

### E1. Edits

```text
OLD: All eight items are still open at `7cf471c6`.
NEW: All eight still look open at `00001f2e`, the study's close.
```

```text
OLD: the hand moves up to 262 mm too far on moteus and 227 mm on Revision E
NEW: the hand moves up to 262 mm on moteus and 227 mm on Revision E beyond a healthy stop, planned lowering included
```

```text
OLD: copper 20% above its set value stopped 7 of 20.
NEW: copper 20% above its set value stopped 7 of 20. Test cold ones and real reading noise too: at 0.145 A it disturbed all 7 healthy machines. We estimate 0.104 A for yours, untested. Let the 0.293 A limit grow with current.
```

```text
OLD: you list the x1 at 625 W.
NEW: you list the x1 at 625 W at 15 kHz.
```

```text
OLD: caught ours on a falling joint.
NEW: caught ours on a heavy joint.
```

```text
OLD: *Falling joint, newest loop:*
NEW: *Heavy joint, newest loop:*
```

- **Noise.** Opened: REVEINJOINT 262 to 282 (96 of 98 healthy runs at 0.145 A, 7 of 7 machines). The 0.104 A is a [hand estimate](../evboard/REPORT.md). The new limit had 2 votes ([logic count](../evlogic/SECOND.md), change 4).
- **Still open.** Opened: `git diff --stat 7cf471c6 00001f2e` over the files that the items name is empty. That does not prove that no other file answers them.
- **262 mm.** Opened: CURRENTCHECK, the table's 12% row and the note on planned lowering.
- **625 W.** Opened: `docs/rev-e/COMMERCIAL.md` at `00001f2e`.

### E2. Cuts that pay for them

```text
OLD: 20 of 240 went unnoticed for 20 ms, all on the D50 and D63.
NEW: 20 of 240 went unnoticed for 20 ms.
```

```text
OLD: Your table shows 0 of 160 reversals at 20 µs, 1 at 50, 5 at 100, 27 at 500.
NEW: See your table.
```

```text
OLD:  No fix given. (Our "8 of 2,024" mixed versions.)
NEW:  No fix given.
```

Also delete two command lines. The file each one reads is named just above it.

```text
DELETE:    - `git show HEAD:docs/rev-e/PRICE.md | grep "outside companion"`
DELETE:    - `git show HEAD:reve/lab/hub_trials.py | sed -n '13,30p'`
```

**Must stay for the test:** "20 of 240", "all 480 faults", "0.27 ms" and "922 W".

## Tests

From reading the test code. Nothing was run.

- **R12 removes a sentence that `test_fresh2.py` looks for:** "Each noticed all 960 faults on a falling joint". It is false, so it must go. Change its row in `studies/fresh2/published.py`, then run `published.py` and `tables`.
- **The other 24 sentences that this test looks for stay word for word.**
- **USEIT will lag.** Its table still says "condition missing" for sentences that now carry their condition. Correct those verdicts in `published.py` in the same run.
- **Links:** `test_documents.py` checks every link on the first two pages. The new ones point to `topics/LANDCATCH.md` and `topics/VIRTUALJOINT.md`, which exist.

## Dropped

- **RECOMMENDATION 74, "8 or 9 cells is open":** the final vote says 8.
- **RECOMMENDATION 30, withdrawing the crouch miss completely:** the crouch still fails by hand.
- **RECOMMENDATION 72, "a branch should be cut later":** CONFLICTS 3 leaves that open.
- **RECOMMENDATION 84, "5 to 7 of 14":** the topic page now says 9 of 14.
- **RECOMMENDATION 113, "about 125 mm":** card 5 gives that number for another cause, three lines further down.
- **RECOMMENDATION 113, a new first sentence:** card 5 keeps the old one, and a test looks for it.
- **RECOMMENDATION 117, brake test at every start:** card 2 has the text, and it waits for the owner's decision D1.
- **RECOMMENDATION 73, a main fuse:** card 4 has the text.
- **WHERE-CUSTOM 14, "0 of 200" in place of "1 of 400":** the old sentence stays, with its condition added.
- **REV-E-ADVICE 10, "5 of 7 at 0.09 A":** its source page no longer holds that run.
- **REV-E-ADVICE 20, the 750 W case at 18 kHz:** true, but it changes nothing that team must do.

## What this does not show

- **Not opened again:** the prices, the schedule and cost figures, and the count of 28 relay runs.
- **The 10% crouch miss, the 4% voltage room and the shaft loads are hand sums.** Nobody has measured any of them.
- **After F3 is repaired,** every distance from the virtual joint must be read again, not only R15.
- **A match with a stored result is not proof.** It shows only that a page quotes our simulation correctly.
- **None of this makes a joint safe to stand near.**
