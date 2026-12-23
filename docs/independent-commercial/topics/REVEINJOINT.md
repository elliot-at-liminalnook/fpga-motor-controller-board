# Revision E in the virtual joint: its extra sensors catch what moteus misses, but its monitor also stops half of the healthy machines

We put this project's own controller, Revision E, into the simulated joint that so far had only run the bought moteus drive. Same motor, gear, brake, supply, sensors and stop boards, same 87 faults, same 8 fresh machines and moments.

- **With the same outside help, Revision E's loop is not better.** It was better in 16 of 640 runs, worse in 34, and tied in 590. moteus leads mostly through firmware: our repaired moteus checks its own voltage, and Revision E's loop leaves that to its monitor. With 8 machines, luck could still explain the lead.
- **With its own best design, Revision E caught more.** Better in 52 runs, worse in 25, tied in 563. Bad runs fell from 66 to 20. Most of the gain is wrong current and angle readings, which **second sensors** see and moteus cannot. With 8 machines this total could be luck too, but a dead current sensor went the same way on all 8.
- **That monitor is not usable yet.** It stopped 7 of 14 healthy machines, mostly in fast moves. The stop boards stopped 1 of 14 with moteus. On all 7 the drive believed a winding resistance 18 to 26 % too low, because copper resists more when warm. With the right value the monitor stayed quiet on every one.
- **The advantage probably does not need custom power electronics.** It comes from extra sensors and a checking program. We have not tried those beside a moteus. The one part that needs Revision E's own circuit, a cutoff past the program, helped in 15 of 640 runs and hurt in 13, and **nobody has built it**.
- **Neither drive helps when the only part holding the arm breaks.** All 56 such runs went wrong with every drive.

Revision E's loop and monitor rules were **project code, executed unchanged** (commit `00001f2e`). moteus was the **maker's code with our repairs, executed**. Everything around them is **our simulation**. Nothing was built or measured. Written 2026-12-23 20:47 UTC.

**Provisional:** the joint itself was still under review. These numbers belong to its files `0c5d0fc3bc20`. The commands below repeat everything.

## Words

- **Loop:** the program that sets the motor current, many thousand times a second.
- **Monitor:** Revision E's second program, meant for its own small chip. It compares the drive's readings with a second pair of current sensors and a second shaft sensor.
- **Cutoff:** a circuit that turns the power transistors off without asking the drive's program.
- **Bad run:** the arm was not stopped, or nobody noticed while the hand left its path, or the hand moved over 25 mm further than in a planned stop. That counts distance along the path as well as off it.
- **Tie:** both good and within 5 mm of each other, or both bad.

## Who got what

Decided before scoring. The full list is in [CONDITIONS](../../../independent/commercial/studies/reveinjoint/CONDITIONS.md).

| | moteus | Revision E |
|---|---|---|
| Stop boards, brake, joint sensors, clamp | the same | the same |
| Current limit, highest voltage, reading noise, wrong motor values | the same | the same |
| Switching | 20 kHz, as the joint sets it | 60 kHz, its planned stage |
| Health wire, stop wire, 0.2 ms timer for a frozen program | our repairs | **our model. Its design has none today** |
| Law that turns angle orders into torque | the maker's | **ours.** Revision E has no general one |
| Second sensors and monitor | none | only in the two "monitor" rows |

Most of these gifts favour Revision E.

**Not built by anybody:** our two stop boards and their wires, and Revision E's power stage, monitor chip, second sensors and cutoff. moteus can be bought, but our repairs to its program have never run on a real one.

## All faults together

640 runs per drive: 80 faults on 8 machines. Left out are the 7 faults that break the only holding part, and one fault that the repaired moteus library cannot take (see [below](#one-fault-on-its-own)).

<!-- totals -->
| Drive | Runs | Stopped | Not stopped | Unnoticed, off its path | No effect | Bad runs | Wrong motion, middle / worst, mm |
|---|---:|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 640 | 549 | 2 | 31 | 58 | 66 | 7.5 / 429 |
| Revision E, loop only | 640 | 540 | 2 | 40 | 58 | 84 | 6.6 / 380 |
| Revision E, monitor without a cutoff | 640 | 588 | 2 | 7 | 43 | 27 | 9.0 / 350 |
| Revision E, own best design | 640 | 588 | 2 | 7 | 43 | 20 | 12 / 350 |
<!-- / -->

**The middle distance is larger for Revision E's best design because it stops more often.** A stop lets the arm drop until the brake grips: about 13 mm at the hand. For the motor shaft alone a hand calculation gives 8.6 mm and the simulation 8.4 to 8.5. The gear's spring adds the rest. The largest distances, over 300 mm, are mostly the planned move itself, finished before anybody noticed.

## Which part makes the difference

<!-- steps -->
| Comparison | Better | Tie | Worse | Machines better / worse | Chance, sign test |
|---|---:|---:|---:|---:|---:|
| **Same outside help:** Revision E, loop only, against moteus | 16 | 590 | 34 | 1 / 7 of 8 | 0.07 |
| **Each with its own best design:** Revision E against moteus | 52 | 563 | 25 | 6 / 1 of 8 | 0.12 |
| What the monitor and its sensors add, without a cutoff | 60 | 568 | 12 | 8 / 0 of 8 | 0.01 |
| What the cutoff adds that nobody has built | 15 | 612 | 13 | 3 / 3 of 8 | 1.00 |
<!-- / -->

"Machines better / worse" adds up each machine's runs. "Chance" is how often luck alone would give so uneven a split. **Only the third row, the monitor and its sensors, is clearer than luck.** With 8 machines the two totals against moteus are not proven. Single faults can be: a dead current sensor went the same way on 8 of 8.

The cutoff's gains are in weak wrong voltages, where it is faster than the stop board. Its losses are mostly frozen programs, where it lets go of an arm that the last voltage still held.

**Who acts first:**

<!-- first -->
| Drive | Runs that somebody ended | Drive first | Boards first | Drive first, middle / worst, ms | Boards first, middle / worst, ms |
|---|---:|---:|---:|---:|---:|
| moteus, repaired | 475 | 198 | 277 | 0.4 / 442 | 2.9 / 444 |
| Revision E, loop only | 475 | 172 | 303 | 0.3 / 339 | 3.4 / 444 |
| Revision E, monitor without a cutoff | 520 | 207 | 313 | 0.2 / 96 | 2.0 / 444 |
| Revision E, own best design | 520 | 330 | 190 | 0.2 / 387 | 7.4 / 444 |
<!-- / -->

In more than half of the moteus runs the stop board acted before the drive.

## Bad runs by kind of fault

<!-- groups -->
| Kind of fault | Runs | moteus, repaired | Revision E, loop only | Revision E, monitor without a cutoff | Revision E, own best design |
|---|---:|---:|---:|---:|---:|
| Motor angle sensor | 32 | 7 | 10 | 0 | 0 |
| Current sensor | 40 | 26 | 32 | 2 | 0 |
| Wrong voltage | 24 | 0 | 5 | 2 | 0 |
| Drive program | 56 | 7 | 0 | 0 | 0 |
| Messages | 64 | 7 | 7 | 7 | 7 |
| Supply | 64 | 3 | 2 | 2 | 2 |
| Hot winding | 8 | 0 | 0 | 0 | 0 |
| Stop parts, then a planned stop | 104 | 5 | 5 | 5 | 5 |
| Joint sensors, then a planned stop | 48 | 0 | 0 | 0 | 0 |
| Two or three at once | 144 | 11 | 23 | 9 | 6 |
| During a planned stop | 56 | 0 | 0 | 0 | 0 |
| **Only holding part broken** | 56 | 56 | 56 | 56 | 56 |
<!-- / -->

"Two or three at once" are mostly the same faults again, in pairs. **The seven bad message runs are the same for both:** one order repeated for ever looks like an order to hold still, so no drive can know.

## Where they differ, with the same help

Only faults where at least 2 of 8 machines went the same way.

<!-- same_help -->
| Fault | Revision E better | Worse | moteus: wrong motion, middle / worst, mm | Revision E | Bad runs, moteus / E |
|---|---:|---:|---:|---:|---:|
| current limit lost and wild orders | 7 of 8 | 1 of 8 | 83 / 142 | 13 / 18 | 7 / 0 |
| wrong share of the voltage asked for | 4 of 8 | 0 of 8 | 6.3 / 16 | 0.5 / 0.7 | 0 / 0 |
| motor angle frozen, one current sensor dead | 1 of 8 | 2 of 8 | 17 / 60 | 29 / 72 | 4 / 6 |
| motor angle sensor frozen | 0 of 8 | 2 of 8 | 34 / 61 | 56 / 73 | 4 / 6 |
| one current sensor stuck | 0 of 8 | 2 of 8 | 14 / 250 | 14 / 22 | 4 / 6 |
| motor angle sensor noisy | 0 of 8 | 3 of 8 | 0.1 / 1.2 | 0.1 / 21 | 0 / 0 |
| one current sensor stuck near its end | 0 of 8 | 4 of 8 | 13 / 17 | 17 / 38 | 0 / 3 |
| weak wrong voltage, joint angle sensor frozen | 1 of 8 | 5 of 8 | 13 / 17 | 57 / 93 | 0 / 5 |
| weak wrong voltage, watcher limits far too large | 0 of 8 | 4 of 8 | 13 / 17 | 48 / 380 | 0 / 4 |
| weak wrong voltage | 0 of 8 | 7 of 8 | 13 / 18 | 41 / 88 | 0 / 5 |
<!-- / -->

- **Weak wrong voltage** is where moteus wins. Its voltage rule is one of our repairs, not the maker's. Without the monitor, Revision E's loop waits for the stop board.
- **Current limit lost** is where Revision E wins, also without its monitor. Its loop stops itself when a reading leaves its range, which ends at 100 A. The range of moteus x1 ends at 165 A. A tighter limit in moteus or in the stop board would probably do the same. We did not test that.

## Where they differ, each at its best

<!-- own_best -->
| Fault | Revision E better | Worse | moteus: wrong motion, middle / worst, mm | Revision E | Bad runs, moteus / E |
|---|---:|---:|---:|---:|---:|
| current sensors read too little | 8 of 8 | 0 of 8 | 8.2 / 13 | 13 / 17 | 8 / 0 |
| one current sensor dead | 8 of 8 | 0 of 8 | 11 / 429 | 13 / 17 | 8 / 0 |
| current limit lost and wild orders | 7 of 8 | 1 of 8 | 83 / 142 | 13 / 18 | 7 / 0 |
| one current sensor drifts | 7 of 8 | 1 of 8 | 7.9 / 427 | 13 / 19 | 6 / 0 |
| motor angle frozen, one current sensor dead | 5 of 8 | 1 of 8 | 17 / 60 | 13 / 17 | 4 / 0 |
| motor angle sensor slipped | 4 of 8 | 0 of 8 | 18 / 94 | 13 / 17 | 3 / 0 |
| motor angle sensor frozen | 4 of 8 | 1 of 8 | 34 / 61 | 14 / 18 | 4 / 0 |
| one current sensor stuck | 4 of 8 | 1 of 8 | 14 / 250 | 13 / 18 | 4 / 0 |
| motor angle slipped, joint angle sensor frozen | 2 of 8 | 0 of 8 | 14 / 56 | 13 / 17 | 2 / 0 |
| winding hot | 0 of 8 | 3 of 8 | 0.1 / 0.1 | 0.3 / 15 | 0 / 0 |
| frozen, own watchdog dead, reset lead broken | 0 of 8 | 7 of 8 | 1.3 / 4.6 | 13 / 17 | 0 / 0 |
| motor angle sensor noisy | 0 of 8 | 7 of 8 | 0.1 / 1.2 | 13 / 19 | 0 / 0 |
<!-- / -->

- **Wrong current readings:** Revision E's clear win. But read the distances too. moteus usually carried on, up to about 13 mm off its path, with nobody aware. Revision E stopped, and the arm dropped 13 mm. We call the first one bad because nobody knew.
- **Needless stops:** a hot winding or a noisy angle sensor did moteus no harm. Revision E's monitor stopped the arm.
- **Frozen, own watchdog dead, reset lead broken:** the cutoff lets go at once and the arm drops until the brake grips. The frozen moteus kept pushing with its last voltage and happened to hold the arm.

## Healthy work

14 other machines did 14 jobs each.

<!-- healthy -->
| Drive | Runs | Simulated hours | Runs stopped | Machines stopped | At most, exact 95 % limit | Worst off its plan, mm |
|---|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 196 | 0.061 | 1 | 1 of 14 | 30 % | 41 |
| Revision E, loop only | 196 | 0.061 | 2 | 2 of 14 | 39 % | 41 |
| Revision E, monitor without a cutoff | 196 | 0.061 | 10 | 7 of 14 | 74 % | 41 |
| Revision E, own best design | 196 | 0.061 | 10 | 7 of 14 | 74 % | 41 |
<!-- / -->

The stops that the drives share are the stop board's: a person pushed the arm down and it judged "off its path". The rest are the monitor's. We ran those again with one thing changed:

<!-- why -->
| The same runs again with | Runs still stopped | Machines still stopped |
|---|---:|---:|
| nothing changed | 8 of 8 | 7 of 7 |
| the right winding resistance | 0 of 8 | 0 of 7 |
| the right torque constant | 3 of 8 | 3 of 7 |
| no noise in the current readings | 6 of 8 | 6 of 7 |
<!-- / -->

**So the monitor needs to know the winding's temperature, or needs wider limits.** We looked at this after scoring and only at the machines that had been stopped. It explains the stops. It does not prove that a corrected monitor would be quiet on others, or still catch as many faults.

## Noisier current readings

The first 7 of these machines with 0.09 A of noise instead of 0.04 A, and 0.3 % error between the phases, for both drives.

<!-- noise -->
| Drive | Runs | Simulated hours | Runs stopped | Machines stopped | At most, exact 95 % limit | Worst off its plan, mm |
|---|---:|---:|---:|---:|---:|---:|
| moteus, repaired | 98 | 0.030 | 0 | 0 of 7 | 35 % | 39 |
| Revision E, loop only | 98 | 0.030 | 0 | 0 of 7 | 35 % | 38 |
| Revision E, monitor without a cutoff | 98 | 0.030 | 33 | 5 of 7 | 95 % | 59 |
| Revision E, own best design | 98 | 0.030 | 33 | 5 of 7 | 95 % | 50 |
<!-- / -->

**The monitor expects very quiet readings.** One of its rules wants the three phase currents to add up to less than 0.29 A. At this noise it stopped 5 of 7 healthy machines, one of them in 10 of 14 jobs. 0.09 A is about the most that the maker's plots show for sister boards of moteus. What Revision E's own stage will have is unknown.

## Without the stop boards

22 of the faults again on the first 4 machines, with both boards taken away. Then nothing closes the brake unless a stop is ordered.

<!-- alone -->
| Drive | Runs | Stopped | Bad runs |
|---|---:|---:|---:|
| moteus, repaired | 88 | 12 | 67 |
| Revision E, loop only | 88 | 12 | 68 |
| Revision E, monitor without a cutoff | 88 | 12 | 68 |
| Revision E, own best design | 88 | 12 | 68 |
<!-- / -->

**The drives tie, because letting go does not hold an arm up.** The choice of drive changes how soon the motor lets go. The brake and the board that closes it decide whether the arm falls.

## One fault on its own

The program works out a wrong voltage and believes it. This cannot be planted in the repaired moteus library, so moteus ran an **older build without most of our repairs**. It is in no total.

<!-- believed -->
| Drive | Runs | Stopped | Drive noticed first | Noticed, middle / worst, ms | Wrong motion, middle / worst, mm | Bad runs |
|---|---:|---:|---:|---:|---:|---:|
| moteus, older build without most repairs | 8 | 8 | 3 | 19 / 258 | 23 / 69 | 4 |
| Revision E, loop only | 8 | 8 | 3 | 18 / 32 | 18 / 75 | 3 |
| Revision E, monitor without a cutoff | 8 | 8 | 3 | 1.0 / 32 | 14 / 75 | 1 |
| Revision E, own best design | 8 | 8 | 6 | 0.9 / 32 | 13 / 75 | 1 |
<!-- / -->

Do not read this as a win over moteus as it is today. The voltage rule we added there cannot see this fault either ([Weak voltage](WEAKOUT.md)). Revision E noticed within 2 ms on 6 of 8 machines: 3 through the monitor, 3 through its loop's own range check. On the other 2 the stop board acted, after 26 and 32 ms.

## What it means

- **Keep the bought drive for the first joint.** With equal help Revision E's loop is not better, and moteus exists.
- **Borrow the idea, not the board.** A second pair of current sensors and a second shaft sensor, compared by a small separate chip, is what moteus lacks. It could sit beside a bought drive. We have not simulated that combination.
- **If Revision E goes on,** fix the monitor's warm-motor stops first, then build the cutoff. Give the loop its own voltage check, so that it does not depend on the monitor.

## Run it

From the repository root:

    M=independent.commercial.studies.reveinjoint
    independent/commercial/bin/light python3 -B -m $M.run freeze
    QTIMEOUT=3500 independent/commercial/bin/heavy python3 -B -m $M.run faults confirmation 8      # about 40 minutes; also: healthy confirmation 14, noise confirmation 7, alone confirmation 4, believed confirmation 8
    RTIMEOUT=300 independent/commercial/bin/light python3 -B -m $M.why
    independent/commercial/bin/light python3 -B -m $M.table fill
    RTIMEOUT=300 independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_reveinjoint

For a changed joint: `freeze` again, then the same commands. The extra list `frozen confirmation 8` was needed only for the correction below. The machines above are then spent, so a changed **rule** needs new ones (`FIRST` and `HEALTHY` in `run.py`).

## One mistake of ours, found after scoring

Our model of the stop wire still switched a **frozen** Revision E off. A frozen moteus cannot read that wire. We corrected it and ran all 14 frozen-program faults again on the same 8 machines, not on fresh ones. The arm moved differently in one of them, and only in the rows without a cutoff. "Same outside help" went from 41 worse to 34, and the cutoff from 6 worse to 13. **That turned the first from "clearer than luck" into "could be luck".** A test checks that no other distance changed.

## What this does not show

- **Real hardware.** No power stage, sensor, wire or monitor chip of either side was tested. Revision E's second sensors are our copy of its own simulation.
- **A safe rate.** 8 machines and one moment each. Even 8 good out of 8 allows 31 % bad ones (exact limit, 95 %). Healthy work was 0.061 simulated hours per drive, under four minutes.
- **The monitor's own faults.** Its chip, its link and its second sensors never failed here, and the link had no delay. All of that favours Revision E.
- **Revision E's best possible tuning.** Its gains are its own for this motor. The angle law is ours.
- **moteus with second sensors,** or with a tighter current limit.
- **How often each fault happens.** We count kinds of fault, so a rare one weighs as much as a common one.
- **Cost, size, heat or efficiency.**
