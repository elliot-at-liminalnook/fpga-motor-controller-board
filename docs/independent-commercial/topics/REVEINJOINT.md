# Revision E in the virtual joint: no better than the repaired moteus, and its monitor cannot run at the noise of a real board

We put this project's own controller, Revision E, into the simulated joint that so far had only run the bought moteus drive. Same motor, gear, brake, supply, sensors and stop boards, same 97 faults, same fresh machines and moments.

- **With the same outside help, Revision E's loop is not better.** It was better in 10 runs, worse in 26 and tied in 594. An earlier set of machines went the same way. Over both sets moteus came out ahead on 12 machines and Revision E on 1.
- **With its own best design it is not better either.** 23 better, 24 worse, 583 tied. An earlier version of this page reported 52 against 25 and far fewer bad runs. **That lead did not come back on new machines.**
- **The monitor does add something to Revision E's own loop:** 35 better, 12 worse. It sees wrong current and angle readings, because it has **second sensors**. moteus has none.
- **But this holds only with current readings far quieter than a real board gives.** We used 0.04 A of noise. The maker of moteus gives 0.36 A for the board we simulate. At that noise the monitor raised an alarm in all 98 healthy runs. At 0.145 A it was 96 of 98. What Revision E's own power stage would have is unknown, because it does not exist.
- **Even with quiet readings the monitor disturbed 9 of 14 healthy machines,** 5 in ordinary work and 6 in a planned stop. It does not know that a winding has more resistance when hot and less when cold.
- **The cutoff that nobody has built did not help on balance:** 11 better, 15 worse.

Revision E's loop and monitor rules were **project code, executed unchanged** (commit `00001f2e`), except one alarm rule that is ours. moteus was the **maker's code with our repairs, executed**. Everything around them is **our simulation**. Nothing was built or measured. Written 2026-12-23 22:39 UTC.

These numbers belong to the finished joint, files `eac6b63c191c`. The scoring machines were used for nothing else.

## Words

- **Loop:** the program that sets the motor current, many thousand times a second.
- **Monitor:** Revision E's second program, meant for its own small chip. It compares the drive's readings with a second pair of current sensors and a second shaft sensor.
- **Cutoff:** a circuit that turns the power transistors off without asking the drive's program.
- **Noise:** how much a current reading flickers while the true current stands still, as a typical size (RMS).
- **Bad run:** the arm was not stopped, or nobody noticed while the hand left its path by 2 mm or more, or the hand moved over 25 mm further than in a planned stop. That counts distance along the path as well as off it.
- **Tie:** both good and within 5 mm of each other, or both bad.

## Who got what

Decided before scoring. The full list is in [CONDITIONS](../../../independent/commercial/studies/reveinjoint/CONDITIONS.md).

| | moteus | Revision E |
|---|---|---|
| Stop boards, brake, joint sensors, clamp | the same | the same |
| Current limit, highest voltage, noise of one reading, wrong motor values | the same | the same |
| Current readings | one a period | the mean of 12, as it is designed |
| Switching | 20 kHz, as the joint sets it | 60 kHz, its planned stage |
| Health wire, stop wire, 0.2 ms timer for a frozen program | our repairs | **our model. Its design has none today** |
| Law that turns angle orders into torque | the maker's | **ours.** Revision E has no general one |
| Second sensors and monitor | none | only in the two "monitor" rows |

Most of these gifts favour Revision E. The quiet readings favour its monitor.

**Not built by anybody:** our two stop boards and their wires, and Revision E's power stage, monitor chip, second sensors and cutoff. moteus can be bought, but our repairs to its program have never run on a real one.

## All faults together

630 runs per drive: 90 faults on 7 machines. An eighth machine was drawn, but the stop board stopped it without any fault, with every drive, so it says nothing. Also left out are the 6 faults that break the only holding part, and one fault that the repaired moteus library cannot take (see [below](#one-fault-on-its-own)).

<!-- totals -->
| Drive | Runs | Stopped | Not stopped | Unnoticed, off its path | No effect | Bad runs | Wrong motion, middle / worst, mm |
|---|---:|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 630 | 531 | 9 | 32 | 58 | 91 | 1.2 / 398 |
| Revision E, loop only | 630 | 521 | 9 | 42 | 58 | 108 | 1.1 / 480 |
| Revision E, monitor without a cutoff | 630 | 557 | 10 | 18 | 45 | 75 | 1.2 / 175 |
| Revision E, own best design | 630 | 558 | 9 | 18 | 45 | 82 | 1.2 / 176 |
<!-- / -->

**Do not compare the drives by the column "Bad runs" alone.** One machine lowers its hand onto a table just when the fault strikes. There almost any stop costs 22 to 29 mm, right at the 25 mm limit, and that machine alone gives 36 to 45 of the bad runs. The limit decides who looks better:

<!-- limits -->
| A stop counts as bad beyond | moteus, repaired | Revision E, loop only | Revision E, monitor without a cutoff | Revision E, own best design |
|---|---:|---:|---:|---:|
| 20 mm | 100 | 115 | 87 | 86 |
| 25 mm, the joint's own limit | 91 | 108 | 75 | 82 |
| 30 mm | 66 | 82 | 47 | 45 |
<!-- / -->

**The largest distances are mostly the planned move itself.** In the 398 mm run a current reading drifted. The hand was 4 mm off its path when moteus noticed, after 449 ms. By then the arm had nearly finished its move.

For a stop, a hand calculation gives 8.6 mm at the motor shaft until the brake holds, and the simulation 8.4 to 8.5. The gear's spring adds the rest.

## Which part makes the difference

<!-- steps -->
| Comparison | Better | Tie | Worse | Machines better / worse | Chance, sign test |
|---|---:|---:|---:|---:|---:|
| **Same outside help:** Revision E, loop only, against moteus | 10 | 594 | 26 | 0 / 5 of 7 | 0.06 |
| **Each with its own best design:** Revision E against moteus | 23 | 583 | 24 | 4 / 3 of 7 | 1.00 |
| What the monitor and its sensors add, without a cutoff | 35 | 583 | 12 | 6 / 0 of 7 | 0.03 |
| What the cutoff adds that nobody has built | 11 | 604 | 15 | 4 / 1 of 7 | 0.38 |
<!-- / -->

"Machines better / worse" adds up each machine's runs. "Chance" is how often luck alone would give so uneven a split. We look at four comparisons, so one value of 0.03 is weak evidence.

**Two sets of machines agree on the first and third row, not on the second.** The first set ran on an earlier state of the joint and had other machines and moments. Here both are counted by the same rules, over the faults that both sets have:

<!-- twice -->
| Comparison | First machines: better / tie / worse | New machines | Machines better / worse, first | New | Both | Chance, both |
|---|---:|---:|---:|---:|---:|---:|
| **Same outside help:** Revision E, loop only, against moteus | 16 / 598 / 34 | 10 / 531 / 26 | 1 / 7 of 8 | 0 / 5 of 7 | 1 / 12 of 15 | 0.0034 |
| **Each with its own best design:** Revision E against moteus | 52 / 571 / 25 | 23 / 520 / 24 | 6 / 1 of 8 | 4 / 3 of 7 | 10 / 4 of 15 | 0.18 |
| What the monitor and its sensors add, without a cutoff | 60 / 576 / 12 | 35 / 520 / 12 | 8 / 0 of 8 | 6 / 0 of 7 | 14 / 0 of 15 | 0.0001 |
| What the cutoff adds that nobody has built | 15 / 620 / 13 | 11 / 541 / 15 | 3 / 3 of 8 | 4 / 1 of 7 | 7 / 4 of 15 | 0.55 |
<!-- / -->

We added the two sets together after we had seen both, so read the last column as a hint, not a proof. Without the faults that strike two or three at once, which mostly repeat single ones, the new machines give:

<!-- single -->
| Comparison | Better | Tie | Worse | Machines better / worse | Chance, sign test |
|---|---:|---:|---:|---:|---:|
| **Same outside help:** Revision E, loop only, against moteus | 8 | 466 | 16 | 1 / 5 of 7 | 0.22 |
| **Each with its own best design:** Revision E against moteus | 16 | 462 | 12 | 4 / 2 of 7 | 0.69 |
| What the monitor and its sensors add, without a cutoff | 26 | 455 | 9 | 6 / 1 of 7 | 0.12 |
| What the cutoff adds that nobody has built | 3 | 482 | 5 | 2 / 1 of 7 | 1.00 |
<!-- / -->

**Who acts first:**

<!-- first -->
| Drive | Runs that somebody ended | Drive first | Boards first | Drive first, middle / worst, ms | Boards first, middle / worst, ms |
|---|---:|---:|---:|---:|---:|
| moteus, repaired | 466 | 168 | 298 | 0.3 / 449 | 3.0 / 688 |
| Revision E, loop only | 459 | 152 | 307 | 0.3 / 192 | 3.4 / 688 |
| Revision E, monitor without a cutoff | 516 | 185 | 331 | 0.3 / 95 | 3.0 / 688 |
| Revision E, own best design | 516 | 318 | 198 | 0.1 / 134 | 8.8 / 688 |
<!-- / -->

In more than half of the moteus runs the stop board acted before the drive.

## When does an unnoticed fault count?

The joint counts 2 mm off the path as bad if nobody noticed. A needless stop costs about 13 mm and does not count. That favours whoever stops early. So here are the bad runs with later limits:

<!-- seen -->
| Unnoticed motion counts from | moteus, repaired | Revision E, loop only | Revision E, monitor without a cutoff | Revision E, own best design |
|---|---:|---:|---:|---:|
| 2 mm, the joint's own limit | 91 | 108 | 75 | 82 |
| 5 mm | 86 | 105 | 75 | 82 |
| 13 mm, about the cost of a stop | 76 | 92 | 73 | 80 |
<!-- / -->

With 13 mm, moteus has fewer bad runs than Revision E's best design.

## Bad runs by kind of fault

<!-- groups -->
| Kind of fault | Runs | moteus, repaired | Revision E, loop only | Revision E, monitor without a cutoff | Revision E, own best design |
|---|---:|---:|---:|---:|---:|
| Motor angle sensor | 28 | 5 | 6 | 3 | 4 |
| Current sensor | 35 | 13 | 20 | 2 | 5 |
| Wrong voltage | 21 | 2 | 7 | 2 | 2 |
| Drive program | 49 | 9 | 5 | 5 | 5 |
| Messages | 63 | 17 | 17 | 17 | 17 |
| Supply | 56 | 0 | 1 | 1 | 1 |
| Hot winding | 7 | 0 | 0 | 0 | 0 |
| Stop parts, then a planned stop | 112 | 14 | 14 | 15 | 14 |
| Joint sensors, then a planned stop | 42 | 0 | 0 | 0 | 0 |
| Joint angle sensor slipped while off | 14 | 10 | 10 | 10 | 10 |
| Brake closes or stays closed | 14 | 1 | 1 | 1 | 1 |
| Two or three at once | 140 | 20 | 27 | 19 | 23 |
| During a planned stop | 49 | 0 | 0 | 0 | 0 |
| **Only holding part broken** | 42 | 40 | 40 | 40 | 40 |
<!-- / -->

**Wrong orders are the same for both:** no drive can know that an order makes no sense. "Two or three at once" are mostly the same faults again, in pairs.

## Where they differ, with the same help

Only faults where at least 2 of 7 machines went the same way.

<!-- same_help -->
| Fault | Revision E better | Worse | moteus: wrong motion, middle / worst, mm | Revision E | Bad runs, moteus / E |
|---|---:|---:|---:|---:|---:|
| current limit lost and wild orders | 6 of 7 | 0 of 7 | 64 / 110 | 10 / 28 | 6 / 1 |
| current sensors read too little | 0 of 7 | 2 of 7 | 6.6 / 12 | 9.7 / 23 | 4 / 6 |
| motor angle frozen, one current sensor dead | 0 of 7 | 2 of 7 | 0.8 / 24 | 2.4 / 45 | 1 / 2 |
| one current sensor dead | 0 of 7 | 2 of 7 | 9.0 / 14 | 12 / 23 | 3 / 5 |
| weak wrong voltage | 1 of 7 | 3 of 7 | 11 / 26 | 12 / 61 | 1 / 3 |
| wrong share of the voltage asked for | 1 of 7 | 3 of 7 | 1.6 / 14 | 1.1 / 118 | 0 / 3 |
| one current sensor stuck | 0 of 7 | 3 of 7 | 0.1 / 30 | 13 / 234 | 1 / 4 |
| weak wrong voltage, joint angle sensor frozen | 0 of 7 | 3 of 7 | 10 / 28 | 43 / 107 | 1 / 4 |
| weak wrong voltage, watcher limits far too large | 0 of 7 | 4 of 7 | 11 / 27 | 26 / 480 | 1 / 4 |
<!-- / -->

- **Current limit lost** is where Revision E wins, also without its monitor. Its loop stops itself when a reading leaves its range, which ends at 100 A. The range of moteus x1 ends at 165 A. A tighter limit in moteus or in the stop board would probably do the same. We did not test that.
- **Wrong voltages and wrong current readings** are where moteus wins. Our repairs gave its firmware a check for each. Without its monitor, Revision E's loop leaves these to the stop board.

## Where they differ, each at its best

<!-- own_best -->
| Fault | Revision E better | Worse | moteus: wrong motion, middle / worst, mm | Revision E | Bad runs, moteus / E |
|---|---:|---:|---:|---:|---:|
| current limit lost and wild orders | 6 of 7 | 0 of 7 | 64 / 110 | 10 / 28 | 6 / 1 |
| current sensors read too little | 3 of 7 | 0 of 7 | 6.6 / 12 | 11 / 27 | 4 / 1 |
| motor angle sensor slipped | 2 of 7 | 0 of 7 | 6.5 / 27 | 11 / 27 | 3 / 1 |
| one current sensor drifts | 3 of 7 | 1 of 7 | 2.4 / 398 | 11 / 30 | 4 / 1 |
| one current sensor dead | 2 of 7 | 1 of 7 | 9.0 / 14 | 11 / 27 | 3 / 1 |
| program frozen at full voltage, own watchdog dead, reset lead broken | 2 of 7 | 1 of 7 | 9.7 / 23 | 11 / 27 | 0 / 1 |
| frozen, own watchdog dead, reset lead broken | 2 of 7 | 4 of 7 | 0.8 / 14 | 11 / 27 | 0 / 1 |
| motor angle frozen, one current sensor dead | 1 of 7 | 3 of 7 | 0.8 / 24 | 11 / 27 | 1 / 1 |
| motor angle sensor frozen | 0 of 7 | 2 of 7 | 0.5 / 26 | 0.0 / 28 | 1 / 1 |
| motor angle sensor noisy | 0 of 7 | 2 of 7 | 0.2 / 0.5 | 0.4 / 28 | 0 / 1 |
| one current sensor stuck | 0 of 7 | 2 of 7 | 0.1 / 30 | 11 / 27 | 1 / 1 |
<!-- / -->

- **Wrong current readings:** Revision E noticed them, moteus often did not. But moteus then stayed within 14 mm of its path for a dead sensor or readings that are too small. Revision E stopped, which cost as much. We call the first one bad because nobody knew.
- **Needless stops:** a noisy angle sensor did moteus no harm. Revision E's monitor stopped the arm.

## The cutoff

<!-- cutoff -->
| A stop counts as bad beyond | Bad runs without a cutoff | With it | Cutoff better | Cutoff worse | Machines better / worse |
|---|---:|---:|---:|---:|---:|
| 20 mm | 87 | 86 | 11 | 8 | 4 / 1 of 7 |
| 25 mm | 75 | 82 | 11 | 15 | 4 / 1 of 7 |
| 30 mm | 47 | 45 | 12 | 11 | 4 / 1 of 7 |
<!-- / -->

The cutoff lets go at once, but the brake needs about 25 ms to grip. With a weak wrong voltage, letting go early helps. When a frozen output still holds the arm, or the arm is being pushed down, letting go early only starts the fall earlier. On one machine the cutoff turned stops of mostly 22 to 25 mm into 27 mm. A cutoff that waits for the brake might avoid that. We have not tried it.

Of the 246 runs that the monitor ended, 91 were ended by the rule for a **missing record** alone. That rule is ours, not Revision E's. It would need a wire that senses the transistor gates, and nobody has designed one. It accounts for 3 of the cutoff's gains and 7 of its losses.

## Healthy work

14 other machines did 14 jobs each.

<!-- healthy -->
| Drive | Runs | Simulated hours | Runs stopped | Machines stopped | At most, exact 95 % limit | Farthest from its plan, mm: runs not stopped / all runs |
|---|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 196 | 0.061 | 3 | 3 of 14 | 47 % | 40 / 390 |
| Revision E, loop only | 196 | 0.061 | 2 | 2 of 14 | 39 % | 40 / 391 |
| Revision E, monitor without a cutoff | 196 | 0.061 | 8 | 6 of 14 | 67 % | 40 / 391 |
| Revision E, own best design | 196 | 0.061 | 8 | 6 of 14 | 67 % | 40 / 391 |
<!-- / -->

The last column is no fall: after a stop the plan goes on without the arm. The stops of moteus, and those of Revision E's loop, came from the stop board, all in the job *hard work*: lifting fast while something pushes back. The other 6 were the monitor's.

**Most, not all, of them happened with a hot winding.** Every machine does at least 4 of its 14 jobs at more than 90 C. That is our choice, and probably harsher than ordinary work.

<!-- warm -->
| Winding | Runs | Stopped by the monitor | Machines | Machines stopped by it |
|---|---:|---:|---:|---:|
| below 75 C | 124 | 1 | 14 | 1 |
| 75 to 90 C | 8 | 0 | 1 | 0 |
| above 90 C | 64 | 5 | 14 | 4 |
<!-- / -->

Each machine was also ordered to stop at 4 random moments. An alarm on the way down is false too:

<!-- stops -->
| Drive | Planned stops | False alarms after the order | Machines | Winding of those, C | Hand moved, middle / worst, mm | The stops with an alarm: middle / worst, mm |
|---|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 56 | - | - | - | 3.6 / 62 | 13 / 45 |
| Revision E, loop only | 56 | - | - | - | 3.6 / 61 | 13 / 45 |
| Revision E, monitor without a cutoff | 56 | 6 | 6 of 14 | 73 to 110 | 3.6 / 61 | 14 / 45 |
| Revision E, own best design | 56 | 6 | 6 of 14 | 73 to 110 | 3.6 / 61 | 16 / 45 |
<!-- / -->

We ran every one of these cases again with one thing changed:

<!-- why -->
| The same runs again with | Healthy work: still stopped | Machines | Planned stops: still a false alarm | Machines |
|---|---:|---:|---:|---:|
| nothing changed | 6 of 6 | 5 of 5 | 6 of 6 | 6 of 6 |
| the right winding resistance | 0 of 6 | 0 of 5 | 0 of 6 | 0 of 6 |
| the right torque constant | 4 of 6 | 3 of 5 | 4 of 6 | 4 of 6 |
| no noise in the current readings | 5 of 6 | 4 of 5 | 6 of 6 | 6 of 6 |
<!-- / -->

**So the monitor needs to know the winding's temperature, or needs wider limits.** The drive believed 13 to 31 % too little resistance for the warm and hot windings, and 20 % too much for the one cold winding. We looked at this after scoring and only at the runs that had an alarm. It does not prove that a corrected monitor would be quiet on others, or still catch as many faults.

## At the noise of a real board

One converter step of moteus x1 is 80.6 mA. Its maker gives 0.36 A of noise for one reading. The quietest channel in the maker's plot of the sister board n1 has 1.8 steps, 0.145 A ([evidence](../EVIDENCE-DRIVES.md)). First 7 of the healthy machines, **0.36 A:**

<!-- x1 -->
| Drive | Runs | Simulated hours | Runs stopped | Machines stopped | At most, exact 95 % limit | Farthest from its plan, mm: runs not stopped / all runs |
|---|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 98 | 0.030 | 2 | 2 of 7 | 66 % | 40 / 330 |
| Revision E, loop only | 98 | 0.030 | 2 | 2 of 7 | 66 % | 40 / 326 |
| Revision E, own best design | 98 | 0.030 | 98 | 7 of 7 | 100 % | - / 401 |
<!-- / -->

**0.145 A:**

<!-- n1 -->
| Drive | Runs | Simulated hours | Runs stopped | Machines stopped | At most, exact 95 % limit | Farthest from its plan, mm: runs not stopped / all runs |
|---|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 98 | 0.030 | 2 | 2 of 7 | 66 % | 40 / 330 |
| Revision E, loop only | 98 | 0.030 | 2 | 2 of 7 | 66 % | 40 / 391 |
| Revision E, own best design | 98 | 0.030 | 96 | 7 of 7 | 100 % | 33 / 418 |
<!-- / -->

**A hand calculation says the same.** One rule wants the three phase currents to add up to less than 0.293 A, taken as the mean of 12 readings. Noise makes that sum flicker by half the noise of one reading. At 0.04 A the limit is 14.6 times the flicker. At 0.145 A it is 4 times, which luck passes about 3 times a second. At 0.36 A it is 1.6 times, passed in every tenth period.

The two loops do not mind the noise. These are the 18 faults inside the drive, on the same machines:

<!-- loud -->
| Current readings | Runs | Bad runs, moteus | Bad runs, Revision E, loop only | Revision E better | Tie | Worse | Machines better / worse |
|---|---:|---:|---:|---:|---:|---:|---:|
| quiet, 0.04 A | 126 | 29 | 38 | 8 | 103 | 15 | 1 / 5 of 7 |
| the maker's figure, 0.36 A | 126 | 30 | 38 | 7 | 105 | 14 | 1 / 4 of 7 |
<!-- / -->

## Without the stop boards

22 of the faults again on the first 4 machines, with both boards taken away. Then nothing closes the brake unless a stop is ordered.

<!-- alone -->
| Drive | Runs | Stopped | Bad runs |
|---|---:|---:|---:|
| moteus, repaired | 88 | 12 | 66 |
| Revision E, loop only | 88 | 12 | 66 |
| Revision E, monitor without a cutoff | 88 | 12 | 66 |
| Revision E, own best design | 88 | 12 | 67 |
<!-- / -->

**The drives nearly tie, because letting go does not hold an arm up.** The choice of drive changes how soon the motor lets go. The brake and the board that closes it decide whether the arm falls.

## One fault on its own

The program works out a wrong voltage and believes it. This cannot be planted in the repaired moteus library, so moteus ran an **older build without most of our repairs**. It is in no total.

<!-- believed -->
| Drive | Runs | Stopped | Drive noticed first | Noticed, middle / worst, ms | Wrong motion, middle / worst, mm | Bad runs |
|---|---:|---:|---:|---:|---:|---:|
| moteus, older build without most repairs | 7 | 7 | 3 | 16 / 50 | 15 / 177 | 3 |
| Revision E, loop only | 7 | 7 | 6 | 0.3 / 25 | 10 / 20 | 0 |
| Revision E, monitor without a cutoff | 7 | 7 | 6 | 0.3 / 1.0 | 9.5 / 15 | 0 |
| Revision E, own best design | 7 | 7 | 7 | 0.3 / 1.0 | 10 / 25 | 0 |
<!-- / -->

Do not read this as a win over moteus as it is today. The voltage rule we added there cannot see this fault either ([Weak voltage](WEAKOUT.md)).

## What it means

- **Keep the bought drive for the first joint.** With equal help Revision E's loop is not better, with its own best design it is not better, and moteus exists.
- **Second sensors are worth a study, not a board.** A second pair of current sensors and a second shaft sensor, checked by a small separate chip, could sit beside a bought drive. We have not simulated that. The gain here was knowing about a fault, rarely a shorter way.
- **If Revision E goes on,** its monitor needs limits that fit the noise of a real stage and a value for the winding's temperature. Until then nothing speaks for building the cutoff.

## Run it

From the repository root:

    M=independent.commercial.studies.reveinjoint
    independent/commercial/bin/light python3 -B -m $M.run freeze
    QTIMEOUT=7000 independent/commercial/bin/heavy python3 -B -m $M.run faults confirmation 8      # about 40 minutes; also: healthy 14, stops 14, x1 7, n1 7, loud 8, believed 8, alone 4
    RTIMEOUT=900 independent/commercial/bin/light python3 -B -m $M.why
    independent/commercial/bin/light python3 -B -m $M.table fill
    RTIMEOUT=300 independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_reveinjoint

The machines above are now spent. A changed **rule** needs new ones (`FIRST`, `HEALTHY` and `MOMENTS` in `run.py`).

## What changed after a review

- **The noise.** We had called 0.04 to 0.09 A typical of moteus. That was about four times too small for this board.
- **The joint.** The first scoring ran on an unfinished one. All of it was repeated on the finished joint with new machines. The old files are kept.
- **A column that hid the worst runs.** "Farthest from its plan" had left out every run beyond 60 mm. Now it covers all.
- **The stop we compare with.** Distances now count from a planned stop without the monitor. Before, a false alarm in that stop could make the monitor look better.
- **Our wire.** The first scoring let a frozen Revision E still read its stop wire. It was corrected then on the same machines, and now ran on fresh ones.

## What this does not show

- **Real hardware.** No power stage, sensor, wire or monitor chip of either side was tested. Revision E's second sensors are our copy of its own simulation.
- **A safe rate.** 7 machines and one moment each. Even 7 good out of 7 allows 35 % bad ones (exact limit, 95 %). Healthy work was 0.061 simulated hours per drive, under four minutes.
- **What the monitor catches at a real board's noise.** We ran only healthy work there, and it did not get through that.
- **The monitor's own faults.** Its chip, its link and its second sensors never failed here, and the link had no delay. Two of its rules, on its supply reference and on the second sensors' own clip flag, could not fire, because we feed them constants.
- **Revision E's best possible tuning.** Its gains are its own for this motor. The angle law is ours.
- **moteus with second sensors,** or with a tighter current limit.
- **How often each fault happens.** We count kinds of fault, so a rare one weighs as much as a common one.
- **Cost, size, heat or efficiency.**
