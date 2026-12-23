# If your design time costs money, buy the open drive. If it is free, the bought drive has only a thin lead

**In 100,000 joint draws, a bought moteus with our add-ons was the best plan for the whole robot in 94%.** A changed copy of the open board won 4%, a revised finger board 1% and full custom 1%. On average it cost $145,000, against $204,000, $206,000 and $288,000. No single guess we tried makes another plan cheaper on average.

**If design time costs you nothing and you are in no hurry, the bought drive leads by little.** It wins 59% of draws, Revision E 21%, a revised finger board 14% and a changed copy 6%. The average costs are $89,200 bought, $90,900 changed copy, $95,300 revised finger board and $97,000 Revision E. A mixed plan, with own boards on some joints, comes within $900 of the bought drive. One changed guess can still turn that round.

**Winning here does not mean that the bought drive is safe.** In our draws the leg goes further than **the limit we assumed for you (40 to 250 mm; you have not set one)** in 83 to 85% of cases, on every route. The main cause is a wrong output at about 30% of full voltage. In the worst of 60 simulated machines it moved the hand 128 mm off its plan on moteus and 134 mm on Revision E.

**Those figures are for 8:1 gears and a 20 ms brake.** With the 15:1 gears we now recommend, the same fault moved the hand about 77 mm on both, so the 83 to 85% is too high for such a leg. A full rerun is not done.

**The drive versions counted on this page do not stop that fault in time. A later test found a fix for each, in simulation only** ([weak wrong voltage](WEAKOUT.md)). If both fixes work, or neither, the bought drive still leads. If only Revision E's works and your time is free, Revision E wins 53% of draws.

**So the moteus [current check](CURRENTCHECK.md) no longer changes the answer, but only because of how we count.** We judge a joint by its worst fault, however rare. The check ends strong wrong outputs, not weak ones, so the worst fault stays. If you count only strong wrong outputs, it matters a lot: with free time and a check that fails, Revision E is the cheapest on average.

**These percentages are our judgement, not measured odds.** Each draw is one guess about prices, hours, noise and faults.

**Corrected three times on 2026-12-22.** The shares are bought, revised finger board, changed copy, full custom:

| Published, UTC | Shares, design time paid | What was wrong |
|---|---|---|
| 07:52 | 67, 25, 8, 0.1% | It took quieter fingers for a resistor swap. They need a revised c1 board ([short circuits](SHORT.md)) |
| 10:06 | 96, 1, 2, under 1% | It added two distances that start from different places, so fault travel was about three times too long |
| 11:11 | 92, 1, 5, 2% | It left out weak wrong outputs, counted Revision E's own stop as certain, and charged one stop board of the two |
| Now | 94, 1, 4, 1% | |

**Corrected again on 2026-12-23, in words only:** the top of this page did not say that its leg figures use 8:1 gears, that the travel limit is our guess, or that fixes now exist.

**Withdrawn from the 11:11 version:** "if the check fails, Revision E becomes the cheapest route with free time". That holds only if weak wrong outputs do not count.

Everything is **our simulation or estimate**, except the sister-board noise, which others measured. Nothing was bought or powered. Written 2026-12-22 07:52 UTC, corrected 10:06, 11:11 and 13:47 UTC.

## Terms

- **Stock plus add-ons:** a moteus drive with our firmware additions, two stop boards, brakes and joint sensors.
- **Revised finger board:** the same robot, but the finger drives are our own version of the c1. Each motor phase gets a 20 mΩ sense resistor, a 10 Ω resistor, two small diodes and a 10 A diode.
- **Changed copy:** our own version of the open moteus boards everywhere, with those finger parts, a stop input and a fault wire.
- **Full custom:** Revision E.
- **Best with hindsight:** the route with the lowest total cost once everything in that draw is known. The shares count this.
- **Cheapest on average:** the route to pick today, before knowing.
- **Past the plan:** how far the hand ends up from where it was meant to go, everything counted. A hand that merely carries on along its planned path is not past the plan.
- **Current check:** a rule in the drive's firmware that switches off when the measured current is far above its limit. It is now written, and has run only in simulation.
- **Wrong output:** the program still runs but puts the wrong voltage on the motor. *Strong* means 70% of full voltage or more, *weak* means less.
- **Own stop:** what makes a drive end a strong wrong output by itself. On moteus that is the current check. On Revision E it is the range of its current reading.
- **Stop boards:** a logic board that holds the drives in reset, and a branch board that cuts the supply and absorbs returned energy ([stop board](STOPBOARD.md)).
- **Points:** finger jobs passed out of 100, as in the [showdown](SHOWDOWN.md).

## Check works, check fails, time paid, time free

<!-- cases -->
| Case | Stock plus add-ons | Revised finger board | Changed copy | Full custom | Average cost, same order | Cheapest on average |
|---|---:|---:|---:|---:|---|---|
| Design time paid | 94% | 1% | 4% | 1% | $145k / $206k / $204k / $288k | stock everywhere |
| Design time paid, check works | 94% | 1% | 4% | 1% | $145k / $206k / $204k / $288k | stock everywhere |
| Design time paid, check fails | 94% | 1% | 4% | 1% | $145k / $206k / $204k / $288k | stock everywhere |
| Design time paid, only strong wrong outputs count, check works | 93% | 1% | 5% | under 1% | $110k / $171k / $168k / $256k | stock everywhere |
| Design time paid, only strong wrong outputs count, check fails | 90% | 1% | 5% | 4% | $126k / $187k / $184k / $256k | stock everywhere |
| Design time free, no hurry | 59% | 14% | 6% | 21% | $89k / $95k / $91k / $97k | stock everywhere |
| Design time free, no hurry, check works | 59% | 14% | 6% | 21% | $89k / $95k / $91k / $97k | stock everywhere |
| Design time free, no hurry, check fails | 59% | 14% | 6% | 21% | $89k / $95k / $91k / $97k | stock everywhere |
| Design time free, no hurry, only strong wrong outputs count, check works | 59% | 14% | 7% | 19% | $54k / $60k / $54k / $66k | finger: revised board, arm: changed copy, leg: changed copy |
| Design time free, no hurry, only strong wrong outputs count, check fails | 46% | 11% | 7% | 36% | $70k / $76k / $70k / $66k | custom everywhere |
<!-- end -->

**The first three rows of each group are the same to the dollar.** We checked that this is not a wiring mistake. On moteus the worst wrong output is the one at 30% of full voltage, and it goes just as far with the check. In the strong-only rows the same switch changes the cost.

**Those strong-only rows show what the check is worth.** With paid time it saves about $16,000 on average on every open drive. With free time it decides the route.

**Do not read this as "skip the check".** It takes the worst strong runaway on the heavy joint from 74 mm off the plan to 36 mm. Our count cannot see that.

## What changed, one step at a time

The same 100,000 draws, with each correction added to the ones above it:

<!-- changes -->
| Rules, each added to those above | Stock plus add-ons | Revised finger board | Changed copy | Full custom |
|---|---:|---:|---:|---:|
| As published on 2026-12-22, 07:52 UTC | 67% | 25% | 8% | under 1% |
| 1. Quieter fingers need a revised c1 board | 91% | 1% | 8% | under 1% |
| 2. The same doubt about that board for the changed copy | 91% | 1% | 7% | under 1% |
| 3. Repaired stop arrangement, the same for every route | 94% | 1% | 4% | under 1% |
| 4. Our firmware checks cost hours on open drives | 94% | 1% | 4% | under 1% |
| 5. The same smaller stop board and the same bench for every own board | 93% | 1% | 5% | under 1% |
| 6. Revision E may use larger finger resistors too | 93% | 1% | 5% | under 1% |
| 7. Full voltage with the program alive, which GUARD did not run | 92% | 1% | 5% | 2% |
| 8. New odds for the current check, now written and tried in simulation | 92% | 1% | 5% | 2% |
| 9. Weaker wrong output, and the same doubt about every drive's own stop | 94% | 1% | 4% | 1% |
| 10. Both stop boards, and their slower brake | 94% | 1% | 4% | 1% |
<!-- end -->

The same, if design time and waiting cost nothing:

<!-- changes free -->
| Design time free, no hurry | Stock plus add-ons | Revised finger board | Changed copy | Full custom | Cheapest on average |
|---|---:|---:|---:|---:|---|
| As published on 2026-12-22, 07:52 UTC | 29% | 41% | 22% | 8% | changed copy everywhere |
| 1. Quieter fingers need a revised c1 board | 52% | 14% | 22% | 13% | changed copy everywhere |
| 2. The same doubt about that board for the changed copy | 56% | 14% | 11% | 19% | finger: revised board, arm: changed copy, leg: changed copy |
| 3. Repaired stop arrangement, the same for every route | 60% | 15% | 6% | 19% | stock everywhere |
| 4. Our firmware checks cost hours on open drives | 60% | 15% | 6% | 19% | stock everywhere |
| 5. The same smaller stop board and the same bench for every own board | 59% | 14% | 7% | 19% | finger: revised board, arm: changed copy, leg: changed copy |
| 6. Revision E may use larger finger resistors too | 59% | 14% | 7% | 19% | finger: revised board, arm: changed copy, leg: changed copy |
| 7. Full voltage with the program alive, which GUARD did not run | 53% | 13% | 7% | 27% | finger: revised board, arm: changed copy, leg: changed copy |
| 8. New odds for the current check, now written and tried in simulation | 55% | 13% | 7% | 25% | finger: revised board, arm: changed copy, leg: changed copy |
| 9. Weaker wrong output, and the same doubt about every drive's own stop | 59% | 14% | 7% | 21% | stock everywhere |
| 10. Both stop boards, and their slower brake | 59% | 14% | 6% | 21% | stock everywhere |
<!-- end -->

**Exactly what we changed:**

| Step | Before | After | Source |
|---|---|---|---|
| 1. Quieter fingers | A job on a finished c1, no waiting, no replacement boards | Our own c1 version. Its hours, boards, chance of replacement, delay and price per robot are those of a changed copy, without the stop input and new firmware (75% of the hours, range 50 to 100%). Work shared with a changed copy is paid once | [Short](SHORT.md), [Schedule](SCHEDULE.md) |
| 2. Does it work? | 60% for the finger change, 100% for the changed copy | 60% for both. The new network passes in simulation, but nobody has shown that the transistors survive | [Short](SHORT.md) |
| 3. Worst travel after a fault, 20 ms brake | Beyond a healthy stop: heavy joint 41 mm or more, arm 23 to 49 mm, less with a built-in fault wire | Past the plan, everything counted: heavy joint 43 mm on bought drives and copies, 42 mm on Revision E. Arm 25 mm on all. If our checks in the drive fail: 73 and 34 mm | [Guard](GUARD.md), column `off_path_mm` of its stored runs |
| 3. False stops per branch in 500 h | 4.5 (0.3 to 30) | 0.5 (0.02 to 11). None were seen; the top is what the test cannot exclude | [Guard](GUARD.md) |
| 4. Our firmware checks | Free | 150 h (60 to 400) and $194, on bought drives and copies. Revision E's firmware hours already include such work | [Open hardware](../OPEN-HARDWARE.md) |
| 5. Stop board and bench | Only Revision E got a smaller stop board, and it paid nothing for a test bench | Both own boards get the smaller stop board. Every route pays for its bench | [Schedule](SCHEDULE.md) |
| 6. Finger resistors on Revision E | 5 mΩ only | 20 mΩ too, with the same 60% doubt | [Short](SHORT.md) |
| 7. Full voltage, program alive | Left out | Bought drives and copies: heavy joint 83 mm, arm 44 mm, unless the current check works (70%, range 40 to 90%). Revision E stops itself, so its worst fault stays the one in step 3. If its fault wire fails, its heavy joint goes 91 mm | [Fault wire](FAULTWIRE.md), [Watcher](WATCHER.md) |
| 8. Odds of the current check | 70% (40 to 90%), a guess made before the check existed | 80% (50 to 95%). Reasons below | [Current check](CURRENTCHECK.md) |
| 9. Weak wrong output | Left out. Revision E's own stop counted as certain | On every route, each drive's own runs: heavy joint 128 mm on moteus with or without the check, 134 mm on Revision E. Arm 56 and 50 mm. Revision E's own stop gets the same 80% (50 to 95%), drawn separately. If it fails we use the distances of a drive without one | [Current check](CURRENTCHECK.md), and new arm runs (below) |
| 10. Stop boards and brake | One board, likely 442 hours and $1,800. Brake most likely 22 ms | Both boards, 747 hours and $3,365 with expected replacements, once per robot. An own board on every loaded joint saves part of the logic board, none of the branch board. Brake most likely 28 ms | [Stop board](STOPBOARD.md) |

Steps 4 to 6 hardly matter. We made them because the routes were not treated alike. In the second table, steps 3 to 7 change the cheapest plan back and forth over a few hundred dollars.

**What moved the shares this time:**

- **Step 8 moved little.** Bought drives gained 0.3 points with paid time and 1.4 with free time.
- **Step 9 moved most.** Revision E fell from 1.5 to 0.6% with paid time, and from 25 to 21% with free time. It had led because it alone stopped itself at full voltage. The weak output takes that lead away. It also added about $32,000 to the average cost of a bought drive and $37,000 to Revision E's.
- **Step 10 raised costs, not shares.** The second board and the slower brake cost every route $20,000 to $22,000 with paid time, and about $5,000 with free time.

**Why 80% for the check?** For: it is written, runs in the maker's code in an emulator, stopped 60 of 60 heavy joints at 70% and at 100% of full voltage, and stopped none of 200 fresh healthy machines. Against: no real board has run it, noise at high current is unknown, and near top speed it stopped 188 of 200 healthy machines with small arm motors. **This is a judgement.** Today it changes no result, as the rows above show.

**The arm runs are new.** The current check study had tried weak outputs on the heavy joint only. We ran 60 arm joints (20 machines, 3 joints each) with the same program. Worst distance off the plan, 20 ms brake, **our simulation**:

| Wrong output | moteus as sold | with the check at 2 times | Revision E |
|---|---:|---:|---:|
| 12% of full voltage | 49 mm | 49 mm | 50 mm |
| 20% | 47 mm | 47 mm | 48 mm |
| 30% | 56 mm | 56 mm | 42 mm |
| 50% | 40 mm | 19 mm | 47 mm |
| 70% | 38 mm | 16 mm | 30 mm |
| 100% | 44 mm | 16 mm | 21 mm |

**On the arm the check did better than Revision E's own stop from 40% up.** Revision E's limit suits a big motor. It ended 44 of 60 runs at 70%, the check all 60. The gap of 56 against 50 mm between the worst cases hangs on single machines, so do not read it as a real lead.

**What a quieter finger costs now.** Middle draw, with the range holding 8 in 10:

<!-- board -->
| Quieter fingers | As we first costed it | Now: a revised c1 | Changed copy, fingers only |
|---|---:|---:|---:|
| Hours | 65 (43 to 106) | 580 (360 to 920) | 760 (480 to 1,210) |
| Development cash, USD | 190 (90 to 390) | 4,100 (3,100 to 5,800) | 4,100 (3,100 to 5,800) |
| Weeks waiting for boards | 0 | 11 (8 to 18) | 11 (8 to 18) |
| Chance that a board needs no replacement | not asked | 52% | 52% |
| Chance that it ends up quiet and safe | 60% | 60% | 100% before, 60% now |
<!-- end -->

**Three newer studies changed no input:**

- **[Fresh copy](FRESH.md):** with the newer settings the tendon finger gap disappears, 47 of 48 against 46. Our finger curve already came from those settings. A test now checks that it shows no gap at small noise.
- **[Newer Revision E work](REVENEW.md):** no bought drive was run on any task. Harder landings at high gearing hit every drive alike. Its own fault monitor stopped 8 of 2,024 healthy runs at start-up; we do not charge that.
- **[Fast test program](ENGINE.md):** it compares no drives. It does add a need on every route: the drive checks trip healthy drives unless a 0.5 Ω resistor on the shared supply switches in early.

## How often each route is best

<!-- wins -->
| | Stock plus add-ons | Revised finger board | Changed copy | Full custom |
|---|---:|---:|---:|---:|
| Finger | 98% | 1% | under 1% | under 1% |
| Arm | 95% | 0% | 4% | 1% |
| Leg | 98% | 0% | 2% | under 1% |
| Whole robot | 94% | 1% | 4% | 1% |
<!-- end -->

Three other sets of 100,000 draws gave the same robot figures within 0.2 points. That shows the count is steady, not that the guesses are right.

Average cost of each route, everything included. For the robot, one route is used on every joint:

<!-- loss -->
| | Stock plus add-ons | Revised finger board | Changed copy | Full custom |
|---|---:|---:|---:|---:|
| Finger | $14k | $45k | $52k | $109k |
| Arm | $80k | $121k | $114k | $182k |
| Leg | $114k | $155k | $150k | $220k |
| Whole robot | $145k | $206k | $204k | $288k |
<!-- end -->

<!-- spread -->
| Middle draw, with the range holding 8 in 10 | Stock plus add-ons | Revised finger board | Changed copy | Full custom |
|---|---:|---:|---:|---:|
| Finger points lost, of 100 | 19 (7 to 50) | 9 (3 to 33) | 9 (3 to 33) | 0 (0 to 0) |
| Extra hours, whole robot | 1,150 (820 to 1,670) | 2,300 (1,660 to 3,190) | 2,360 (1,660 to 3,360) | 3,900 (2,610 to 5,940) |
| Development cash | $3,600 (3,600 to 3,800) | $10,900 (9,100 to 13,800) | $10,400 (8,500 to 13,200) | $14,600 (10,900 to 21,000) |
| Runaways in 500 h, watcher on | 0.012 | 0.014 | 0.015 | 0.027 |
<!-- end -->

The first version of this table gave Revision E's fingers 6 points lost. That used the bought drive's force loop by mistake. The shares did not have this error.

**The leg (at 8:1) misses our travel allowance in 83 to 85% of draws, the arm in 17 to 22%.** We count such a joint as worth nothing. The version of 11:11 UTC said 26 to 37% and 3 to 7%, without weak outputs. The 10:06 version had 87 to 89% for another reason, a sum of two distances that start in different places. We did not repeat that: every distance here is measured off the planned path, everything counted, and compared with one allowance.

**A route that could end a weak wrong output would change the picture.** The last row of the table of [assumptions](#which-result-hangs-on-one-guess) gives Revision E that power: with free time it then wins 79%. **That row is an upper limit, and a later test replaced it.** *Added 18:11 UTC:* on a falling joint in simulation, Revision E's newest loop with its monitor ends such faults, and so does a firmware rule on moteus ([weak wrong voltage](WEAKOUT.md)). Counting those distances, with free time:

| Which fix works | Bought plus add-ons | Finger board | Copy | Revision E |
|---|---:|---:|---:|---:|
| Neither (the tables on this page) | 58% | 14% | 7% | 21% |
| Both | 53% | 12% | 7% | 28% |
| Only Revision E's | 34% | 8% | 4% | 53% |
| Only the moteus rule | 59% | 14% | 7% | 19% |

With paid time, bought drives win 88 to 94% in all four. The extra work for either fix is not priced. Command: `bin/light python3 -B -m studies.weakout.credit`.

**Two arm faults that we used to leave out are now counted:** a cut supply wire and a dead current reading. The hand moves on for 328 and 150 mm, but along its planned path. With our checks working it is never more than 15 mm off that path, so neither is the worst fault.

**Revision E on the arm is now partly tested.** [Fault wire](FAULTWIRE.md) ran it on two simulated arms for a frozen drive, stuck output and full voltage with the program alive: 15 to 20 mm past the plan. We have now added weak outputs, up to 50 mm. For slipped or frozen sensors, a cut cable, a cut supply wire, wrong torque and a stopped host, nobody has run it on an arm with the repaired arrangement. There we use the bought drive's figures.

## Which result hangs on one guess?

**As drawn, none.** We moved each of the 55 inputs alone to both ends of its range. The bought drive stayed cheapest on average every time. These moves cut its share the most. Money is in dollars, noise in converter steps, and hours are multiples of our likely figure ([params.csv](../../../independent/commercial/studies/shake/params.csv)):

<!-- weakest -->
| One guess, moved alone | Set to | Stock plus add-ons | Revised finger board | Changed copy | Full custom |
|---|---:|---:|---:|---:|---:|
| What gentle fingertips are worth | 80000 | 74% | 17% | 4% | 5% |
| Value of an hour | 0 | 82% | 7% | 6% | 5% |
| What usable arms and legs are worth | 200000 | 89% | 1% | 7% | 3% |
| Changed-copy hours | 0.4 | 89% | 3% | 7% | 1% |
| Reset line works | 0.6 | 90% | 1% | 8% | 1% |
| Share of noise that is slow | 0.7 | 91% | 5% | 4% | 1% |
<!-- end -->

**With free design time, the bought drive stays cheapest in 92 of 110 moves.** We moved each input to both ends of its range:

<!-- moves -->
| Cheapest on average, time free | Of the 110 single moves | Of those, stock leads or trails by over $3,000 |
|---|---:|---:|
| Stock everywhere | 92 | 1 |
| Our own version of the open board on some or all joints | 10 | 2 |
| Revision E on some or all joints | 8 | 4 |
<!-- end -->

Most leads are small. These moves put the bought drive behind by over $3,000:

<!-- fragile -->
| One guess, moved alone | Set to | Stock costs more than the best other plan by | Cheapest on average, free time |
|---|---:|---:|---|
| What gentle fingertips are worth | 80000 | $21,400 | finger: custom, arm: stock, leg: stock |
| What usable arms and legs are worth | 200000 | $8,800 | finger: revised board, arm: changed copy, leg: changed copy |
| How fine the hand's work is | 2.6 | $4,900 | finger: custom, arm: stock, leg: stock |
| Share of noise that is slow | 0.7 | $4,300 | finger: custom, arm: stock, leg: stock |
| Weight on openness | 60000 | $4,100 | finger: revised board, arm: changed copy, leg: changed copy |
| Time step of the force loop | 1 | $3,200 | finger: custom, arm: stock, leg: stock |
<!-- end -->

**Revision E wins the clear cases about fingers:** when gentle fingertips are worth a lot to you, the work is fine, the noise is slow or the force loop is slow. Own versions of the open board win when arms and legs, or openness, are worth a lot to you.

**Some assumptions are not inputs.** We changed those too:

<!-- views -->
| Suppose that | Stock plus add-ons | Revised finger board | Changed copy | Full custom | Cheapest on average, as drawn | the same, time free |
|---|---:|---:|---:|---:|---|---|
| Our result | 94% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| The old, cheap resistor swap would have worked | 70% | 26% | 4% | 1% | stock everywhere | finger: revised board, arm: stock, leg: stock |
| Larger resistors are certain to work | 93% | 2% | 4% | 1% | stock everywhere | finger: revised board, arm: changed copy, leg: stock |
| Every route has a 0.25 ms force loop | 95% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| Fast noise hurts twice as much | 93% | 2% | 4% | 1% | stock everywhere | finger: revised board, arm: changed copy, leg: stock |
| Revision E is as noisy, in steps, as a c1 | 94% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| Revision E gets the same force loop as a bought drive | 94% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| Our checks always work on own boards, not always on bought ones | 94% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| The moteus current check works for certain | 94% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| The moteus current check fails | 94% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| Revision E's own stop is certain, as we said before | 94% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| Neither drive's own stop works | 94% | 1% | 4% | under 1% | stock everywhere | stock everywhere |
| A weak wrong output moves the hand equally far on both drives | 94% | 1% | 4% | under 1% | stock everywhere | stock everywhere |
| Weak wrong outputs do not count, only 70% of full voltage and more | 93% | 1% | 5% | 1% | stock everywhere | finger: revised board, arm: changed copy, leg: changed copy |
| The same, and the current check works | 93% | 1% | 5% | under 1% | stock everywhere | finger: revised board, arm: changed copy, leg: changed copy |
| The same, and the current check fails | 91% | 1% | 5% | 4% | stock everywhere | custom everywhere |
| The same, it fails, and Revision E's own stop is certain | 89% | 1% | 5% | 5% | stock everywhere | custom everywhere |
| Only the first stop board counts, with a 22 ms brake, as before | 94% | 1% | 4% | 1% | stock everywhere | stock everywhere |
| The allowance counts all movement after the fault, not the distance off the plan | 96% | 1% | 2% | under 1% | stock everywhere | stock everywhere |
| Revision E goes no further than a healthy stop after any fault | 83% | 1% | 3% | 13% | stock everywhere | custom everywhere |
<!-- end -->

**With free time, what counts as a fault matters most.** Leave out weak wrong outputs and the cheapest plan changes. It then depends on the current check. If "how far may the hand go" means all movement after the fault, and not the distance from the plan, stock leads the next best plan by about $1,400. That row leaves out the two arm faults above, which would then fail on every route.

**The stop board hours are now in the main result.** The version of 11:11 UTC used 442 likely hours for one board. [Stop board](STOPBOARD.md) gives 445 for the logic board and 162 for the branch board, or 545 and 202 with expected replacements. **A what-if row of that version also multiplied those hours by a beginner's pace, although they already contain it.** That row is gone and a test now guards the sum.

## Was every option treated alike?

| Topic | Now |
|---|---|
| Watcher, brakes, false stops | The same on every route |
| Stop boards | The branch board in full on every route. The logic board in full with bought drives, 60% of it when all loaded joints have an own board with a stop input. Neither is paid twice |
| Wrong output with the program alive | Each drive's own simulated runs, strong and weak, measured the same way. The chance that a drive's own stop works has the same range on every route |
| Checks in the drive | The same code and the same chance of working on every route |
| Quiet fingers | The same 60% chance for all three own boards |
| Replacement boards | Counted for all three own boards. Revision E's first board works less often (10 to 50%, against 25 to 75%), from [Schedule](SCHEDULE.md) |
| Shortage of chips | Own boards need the same chips, so they share most of the wait |

**Still kind to Revision E:** lower noise than measured on sister boards of the c1, a force loop that is always fast, no charge for its start-up refusals, and the assumption that it works in the end. The table above shows that the first two do not change the answer as drawn. **Still kind to a changed copy:** it also works in the end.

**Still kind to the bought drive:** nobody has shown that its spare pin can carry the fault wire. We gave that the same chance as our checks.

## Openness and simulation

You asked for open designs and a robot you can simulate. We drew a weight for each, $0 to $60,000 for going from "none" to "complete".

<!-- wishes -->
| Whole robot | Stock plus add-ons | Revised finger board | Changed copy | Full custom |
|---|---:|---:|---:|---:|
| Both wishes, as drawn | 94% | 1% | 4% | 1% |
| No weight on either | 94% | 1% | 4% | 1% |
| Openness only | 94% | 2% | 4% | 1% |
| Simulation only | 95% | 1% | 4% | 1% |
| Openness at the top of our range, no simulation | 93% | 2% | 5% | 1% |
| Both at the top of our range | 94% | 1% | 4% | 1% |
<!-- end -->

**With your time costed as drawn, the two wishes hardly matter among these four routes,** because all four are open and they pull opposite ways. The scores are ours: openness 0.75, 0.92, 0.92 and 1.0, simulation 0.85, 0.70, 0.70 and 0.60, in the order of the table. A revised c1 is our own copy, so it now scores like one. With free time openness can decide: at the top of our range it puts own versions of the open board in front.

**They decide against closed actuators.** Without the wishes, a closed actuator beat the bought open drive on arms and legs in 82% of draws. With them, in 2%. (The version of 11:11 UTC said 58 and 3%.) The jump comes from weak wrong outputs. They fail most legs on the open drive too, so its better checks no longer earn much. We assume that a closed actuator does the same as a moteus without our checks.

To make full custom win on openness alone, openness would have to be worth about $572,000 to you.

## What you value can change the answer

<!-- reasons -->
| Owner's view | Stock plus add-ons | Revised finger board | Changed copy | Full custom | Cheapest on average |
|---|---:|---:|---:|---:|---|
| As drawn | 94% | 1% | 4% | 1% | stock everywhere |
| Design time is free and there is no hurry | 59% | 14% | 6% | 21% | stock everywhere |
| Usable arms and legs are beyond price | 89% | 1% | 7% | 3% | finger: stock, arm: custom, leg: changed copy |
| The same, and the current check works | 89% | 1% | 7% | 3% | finger: stock, arm: custom, leg: changed copy |
<!-- end -->

- **Time.** Including the cost of waiting, a changed copy or full custom matches stock on average only if an hour of design work is worth about $13 or $14 *to* you, instead of costing you.
- **Arms and legs.** They would have to be worth about $730,000 each before changed copies pay there. If they are beyond price, the table puts Revision E on the arm and a changed copy on the leg. **The arm result is luck of the worst machine:** it rests on the 56 against 50 mm above. Give both drives the same weak-output distance and changed copies lead on both.

## Which unknowns decide

**As drawn, no single test changes the plan for the whole robot.** The reset line comes closest. If neither it nor a smaller fix can stop a bought drive (4% of draws), changed copies become cheaper for the arm taken alone. With free time, 13 unknowns could change the plan. These ten are worth most to know:

<!-- unknowns -->
| Unknown | Knowing it changes the plan, time as drawn | the same, time free | What that is worth, time free |
|---|---:|---:|---:|
| Reset line and its fix | 0% | 4% | $1,962 |
| What gentle fingertips are worth | 0% | 20% | $1,248 |
| Revised c1 board works | 0% | 60% | $817 |
| C1 current noise | 0% | 20% | $614 |
| What usable arms and legs are worth | 0% | 10% | $474 |
| How fine the hand's work is | 0% | 20% | $427 |
| Weight on openness | 0% | 10% | $233 |
| Time step of the force loop | 0% | 10% | $213 |
| Weight on simulation | 0% | 5% | $91 |
| How much loss makes a hand useless | 0% | 5% | $65 |
<!-- end -->

**These changed no choice, even with free time:** the current check, motor heat, rotor inertia, gear friction, brake time, time to notice and moteus shortages. Most of them act alike on every route. They still decide whether the robot is any good.

## If we are wrong in our own favour

We moved the inputs toward the values that hurt our conclusion. 0% is the normal draw and 100% puts every one at its worst for us at once.

<!-- push -->
| How far we push | Own judgement only: changed copy | custom | Plus what the owner values: changed copy | custom | Plus everything measurable: changed copy | custom |
|---|---:|---:|---:|---:|---:|---:|
| 0% | 4% | 1% | 4% | 1% | 4% | 1% |
| 25% | 6% | 2% | 8% | 6% | 15% | 10% |
| 50% | 10% | 3% | 26% | 45% | 13% | 78% |
| 75% | 47% | 7% | 6% | 94% | 0% | 100% |
| 100% | 85% | 14% | 0% | 100% | 0% | 100% |
<!-- end -->

- **Our own judgement alone** (hours, board failures, bugs, prices): stock stays the cheapest on average at 50%, and changed copies take over at 75%.
- **Add what you value** (time, waiting, fingers, arms, openness, allowed travel): full custom takes over at 50%.
- **Add the measurable inputs:** also at 50%, and more firmly.

**So our conclusion depends on your values more than on our engineering guesses.** One at a time:

<!-- one push -->
| One input at its worst end for us | Set to | Changed copy or custom best | Average lead of stock over full custom |
|---|---:|---:|---:|
| Value of an hour, with waiting (the hour alone) | 0 | 11% | $41k |
| What usable arms and legs are worth | 200000 | 10% | $130k |
| What gentle fingertips are worth | 80000 | 9% | $119k |
| Hours for a changed copy | 0.4 | 8% | $143k |
| Revision E hours | 0.4 | 6% | $59k |
| Stop board hours | 2.3 | 6% | $131k |
| Value of an hour, with waiting (the wait alone) | 0 | 6% | $110k |
| Beginner's pace | 1 | 6% | $108k |
<!-- end -->

## What to do first, starting with nothing

<!-- cost -->
| Step | What | New cash | Hours | Cash so far |
|---|---|---:|---:|---:|
| 0 | Answer the owner questions below | $0 | 3 | $0 |
| 1 | Record c1 current noise, and check debug pin 2 with the meter | $298 | 12 | $298 |
| 2 | Only if the noise is over the limit: fit 20 mΩ on a spare c1 that never goes in a robot, and record again without a motor | $158 | 14.5 | $456 |
| 3 | Supply cut, then reset with a frozen program | $590 | 29 | $1,046 |
| 4 | Force loop time, then hold a gentle force | $120 | 16.5 | $1,166 |
| 5 | Time one brake | $60 | 6 | $1,226 |
<!-- end -->

Prices are the likely ones in [MEASURE](../MEASURE.md) or our estimates. Hours are estimates. Follow MEASURE's safety steps, and get a helper for the frozen-program test in step 3.

**Step 0. Five questions only you can answer, most useful first:**

1. What are gentle fingertips worth to you, in dollars or months?
2. Is design time a cost to you or the point? How many hours a week do you have?
3. What must the hand do: hold a grip, or make one-gram steps?
4. What are usable arms and legs worth to you?
5. How far may a hand go past its plan after a fault?

**Step 1. Record c1 noise**, all three phases at the same moment, at gain 20 and then 40. Above this level, a revised finger board is cheaper on average, with your time costed as drawn:

<!-- limit -->
| Work of the hand | Fingertips worth $15,000 | $50,000 | $100,000 | $200,000 |
|---|---:|---:|---:|---:|
| Holding a grip | never | never | never | 23.5 mA |
| Our mix of ten jobs | never | never | 11.5 mA | 7 mA |
| One-gram steps | never | never | 8 mA | 4.5 mA |
<!-- end -->

"Never" means the board costs more than it can win. The old limits, 2.5 to 11 mA, assumed the cheap swap and are withdrawn. Work out the figure to compare like this, from the noise per phase after removing what all three share:

> √( slow² + (fast ÷ 9.7)² ), where slow is below about 300 Hz

**In the same step, check debug pin 2 with the meter**, unpowered. The maker's drawing of some boards calls it ground. If it is ground, the reset lead does nothing.

**Step 2, only if step 1 is over the limit.** Fit 20 mΩ on a spare c1 as a bench test of noise only. Use a current-limited supply, connect no motor, and never put this board in a robot. It answers whether larger resistors are quiet before you spend about 580 hours and $4,100 on a revised board. It does not answer whether the transistors survive. This step is our suggestion.

**Step 3. The reset line** decides whether a bought drive can be stopped from outside. With free time it is the unknown most worth settling.

**Between steps 3 and 4: try the current check on a bare board.** It is written, so this is now a bench test ([current check](CURRENTCHECK.md)). As we count, it does not change which drive to buy. It decides how hard a strong runaway hits.

**Steps 4 and 5** test the finger's force loop and the brake, which decide whether the robot works.

How much the answers help if your time is free, taken in order:

<!-- learn -->
| Time free. After learning, in this order | Plan right for the finger | for the whole robot | Average cost of still being wrong, robot |
|---|---:|---:|---:|
| Nothing | 65% | 59% | $8,381 |
| What gentle fingertips are worth | 66% | 61% | $7,106 |
| How fine the hand's work is | 70% | 64% | $6,829 |
| C1 current noise | 74% | 68% | $6,452 |
| Revised c1 board works | 79% | 66% | $6,043 |
| Reset line and its fix | 79% | 69% | $5,945 |
<!-- end -->

As drawn, the plan is already right in 94% of draws.

## How it works

Each draw picks 55 inputs at once, listed with ranges and reasons in [params.csv](../../../independent/commercial/studies/shake/params.csv). Three more, marked `old`, serve only to replay the first version. Short formulas turn the inputs into dollars: hours, cash, waiting, lost finger ability, unusable joints, runaways, false stops and the two wishes.

| Short formula | Checked against | Largest difference |
|---|---|---:|
| Finger points lost against noise | [Showdown](SHOWDOWN.md), 16 slow-noise cases | 3 points |
| Distance past the plan, 20 ms brake | [Guard](GUARD.md)'s runs. This only shows that we copied them correctly | 0.1 mm |
| The same with 28, 40 and 60 ms brakes | [Fault wire](FAULTWIRE.md), other machines, not used in the fit | 12% |
| The same with a 10 ms brake | [Fault wire](FAULTWIRE.md) | 6 mm of 17 |
| Runaways | [Fault tree](FAULTTREE.md), three cases | 5% |
| Hours to a tested arm | [Schedule](SCHEDULE.md), full custom minus moteus, recounted 2026-12-22 | 23% |
| Motor heat | [Package](PACKAGE.md), bad day | 1 point |

Hand calculations for the finger, the revised board, the custom hours and both stop boards are in the test. **A second, separate program works out whole draws from the start** ([by_hand.py](../../../independent/commercial/studies/shake/by_hand.py)). It imports nothing from the model. Eight draws, with working and failed checks, agree within $1 for the bought plan and for Revision E. Under the old rules the program returns the published shares exactly. A made-up unknown with no effect never changed a choice, and a planted one with a known answer was found.

**Mistakes worth keeping.** We compared the summed travel with a sum of the same two numbers, so the test passed and the page claimed 4% agreement. The test now reads the distance straight from GUARD's stored runs, and shows that the old sum would fail. Our first push moved five inputs the wrong way, which helped us. The first model also gave the changed copy quiet fingers for certain while the c1 change had a 60% chance. Both have a test. Several directions of push were set again, because the repaired travel changed what hurts us. For the brake and the allowance a middle value hurts most: 18 ms and 70 mm. A tighter allowance than that fails every route alike.

From `independent/commercial`:

```
studies/shake/arm_weak.sh                           # the arm runs, about 20 min, three light jobs
bin/light python3 -B -m studies.shake.extract      # copies the source numbers, once
bin/light python3 -B -m studies.shake.model        # about 55 s, writes results.json
bin/light python3 -B -m studies.shake.report write # tables on this page
bin/light python3 -B -m unittest tests.test_shake
```

## What this does not show

- **Real odds.** The ranges are our judgement, not measured. The dollar values of fingertips, limbs, harm and waiting are ours too, and they matter.
- **That any route works.** The model assumes that an own board reaches its goal after enough replacements. The 60% doubt covers only quiet fingers.
- **How travel after most faults grows with a slow brake** in the repaired arrangement. GUARD ran 20 ms only. We add the same extra distance to a slower healthy stop, which fits the faults that FAULTWIRE ran.
- **Travel that is robust.** GUARD's arm figures come from one simulated machine, the others from two to four. The distances are the worst seen, so more machines would give longer ones.
- **Danger along the path.** After a cut supply wire the arm may move on 328 mm along its plan. We do not charge for that. If someone stands in the way, it matters.
- **How likely each fault is.** A joint counts as failed if its worst fault goes too far, however rare that fault is. Nobody knows how often a program puts out 30% of full voltage in error. That unknown now decides most legs.
- **Revision E without its own stop.** Nobody ran it. There we use the distances of a moteus without the check.
- **A cure for weak wrong outputs.** No route has one in the main tables. [Two fixes](WEAKOUT.md) now exist in simulation. The outside watcher ends them, too late for a tight allowance.
- **Weak outputs at every moment.** The heavy joint and the arm each had 60 falling cases per strength, 20 ms brake, one direction.
- **Other ways to a quiet finger.** A copy with the resistor in the motor lead avoids the short-circuit problem. That design is being studied and is not a route here.
- **The leg at 15:1.** The leg figures here use 8:1. We now recommend [15:1](LEGRATIO.md), which shortens the travel on every route.
- **Benefits of custom hardware that our other studies did not find,** such as [friction-free fingers at sub-gram force](SMOOTHFINGER.md), knowledge, or something to sell. They have no value here.
- **More than one robot.** At hundreds of robots the sums change ([architecture](../ARCHITECTURE.md)).
- **Inputs that move together.** Each is drawn on its own. A slow builder who also designs poor boards would be a worse case than most draws.
- **Safety.** Turning harm into dollars allows a comparison. It is not a way to decide what is safe near people.
