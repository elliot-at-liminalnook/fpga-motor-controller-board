# Revision E in the virtual joint: its extra sensors catch what moteus misses, but its monitor also stops half of the healthy machines

We put this project's own controller, Revision E, into the simulated joint that so far had only run the bought moteus drive. Same motor, gear, brake, supply, sensors and stop boards, same 87 faults, same 8 fresh machines and moments.

- **With the same outside help, moteus did better.** Revision E's control loop alone was better in 16 runs, worse in 41, and tied in 583. The biggest reason is firmware: our repaired moteus checks its own voltage, and Revision E's loop leaves that to its monitor.
- **With its own best design, Revision E caught more.** Better in 52 runs, worse in 25, tied in 563. Bad runs fell from 66 to 20. Nearly all of the gain is wrong current and angle readings, which **second sensors** see and moteus cannot.
- **That monitor is not usable yet.** It stopped 7 of 14 healthy machines, mostly in fast moves. The stop boards stopped 1 of 14 with moteus. On all 7 the drive believed a winding resistance 18 to 26 % too low, because copper resists more when warm. With the right value the monitor stayed quiet on every one.
- **The advantage does not need custom power electronics.** It comes from extra sensors and a checking program. The one part that needs Revision E's own circuit, a cutoff past the program, changed 20 of 640 runs, and **nobody has built it**.
- **Neither drive helps when the only part holding the arm breaks.** All 56 such runs went wrong with every drive.

Revision E's loop and monitor rules were **project code, executed unchanged** (commit `00001f2e`). moteus was the **maker's code with our repairs, executed**. Everything around them is **our simulation**. Nothing was built or measured. Written LASTDATE.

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
<!-- / -->

**The middle distance is larger for Revision E because it stops more often.** A stop lets the arm drop until the brake grips: about 13 mm at the hand. By hand we get 8.6 mm for the shaft alone, the simulation gives 8.4 to 8.5. The gear's spring adds the rest.

## Which part makes the difference

<!-- steps -->
<!-- / -->

"Machines better / worse" adds up each machine's runs. "Chance" is how often luck alone would give so uneven a split. **Only the first and third rows are clearer than luck.** With 8 machines, the total for "own best design" is not proven.

## Bad runs by kind of fault

<!-- groups -->
<!-- / -->

"Two or three at once" are mostly the same faults again, in pairs. **The seven bad message runs are the same for both:** one order repeated for ever looks like an order to hold still, so no drive can know.

## Where they differ, with the same help

Only faults where at least 2 of 8 machines went the same way.

<!-- same_help -->
<!-- / -->

- **Weak wrong voltage** is where moteus wins. Its voltage rule is one of our repairs, not the maker's. Without the monitor, Revision E's loop waits for the stop board.
- **Current limit lost** is where Revision E wins, also without its monitor. Its loop stops itself when a reading leaves its range, which ends at 100 A. The range of moteus x1 ends at 165 A. A tighter limit in moteus or in the stop board would probably do the same. We did not test that.

## Where they differ, each at its best

<!-- own_best -->
<!-- / -->

- **Wrong current readings:** Revision E's clear win. But read the distances too. moteus usually carried on, up to about 13 mm off its path, with nobody aware. Revision E stopped, and the arm dropped 13 mm. We call the first one bad because nobody knew.
- **Needless stops:** a hot winding or a slightly noisy angle sensor did moteus no harm. Revision E's monitor stopped the arm.
- **Frozen, own watchdog dead, reset lead broken:** the cutoff lets go at once and the arm drops until the brake grips. The frozen moteus kept pushing with its last voltage and happened to hold the arm.

## Healthy work

14 other machines did 14 jobs each.

<!-- healthy -->
<!-- / -->

The stops that both share are the stop board's: a person pushed the arm down and it judged "off its path". The rest are the monitor's. We ran those again with one thing changed:

<!-- why -->
<!-- / -->

**So the monitor needs to know the winding's temperature, or needs wider limits.** We looked at this after scoring and only at the machines that had been stopped. It explains the stops. It does not prove that a corrected monitor would be quiet on others, or still catch as many faults.

## Noisier current readings

The first 7 of these machines with 0.09 A of noise instead of 0.04 A, and 0.3 % error between the phases, for both drives.

<!-- noise -->
<!-- / -->

NOISETEXT

## Without the stop boards

22 of the faults again on the first 4 machines, with both boards taken away. Then nothing closes the brake unless a stop is ordered.

<!-- alone -->
<!-- / -->

**The drives tie, because letting go does not hold an arm up.** The choice of drive changes how soon the motor lets go. The brake and the board that closes it decide whether the arm falls.

## One fault on its own

The program works out a wrong voltage and believes it. This cannot be planted in the repaired moteus library, so moteus ran an **older build without most of our repairs**. It is in no total.

<!-- believed -->
<!-- / -->

BELIEVEDTEXT

## What it means

- **Keep the bought drive for the first joint.** With equal help Revision E's loop is not better.
- **Borrow the idea, not the board.** A second pair of current sensors and a second shaft sensor, compared by a small separate chip, is what moteus lacks. It could sit beside a bought drive. We have not simulated that combination.
- **If Revision E goes on,** fix the monitor's warm-motor stops first, then build the cutoff. Give the loop its own voltage check, so that it does not depend on the monitor.

## Run it

From the repository root:

    M=independent.commercial.studies.reveinjoint
    independent/commercial/bin/light python3 -B -m $M.run freeze
    QTIMEOUT=3500 independent/commercial/bin/heavy python3 -B -m $M.run faults confirmation 8      # about 40 minutes; also: healthy confirmation 14, noise confirmation 14, alone confirmation 8, believed confirmation 8
    RTIMEOUT=300 independent/commercial/bin/light python3 -B -m $M.why
    independent/commercial/bin/light python3 -B -m $M.table fill
    RTIMEOUT=300 independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_reveinjoint

For a changed joint: `freeze` again, then the same commands. The machines above are then spent, so a changed **rule** needs new ones (`FIRST` and `HEALTHY` in `run.py`).

## What this does not show

- **Real hardware.** No power stage, sensor, wire or monitor chip of either side was tested. Revision E's second sensors are our copy of its own simulation.
- **A safe rate.** 8 machines and one moment each. Even 8 good out of 8 allows 31 % bad ones (exact limit, 95 %). Healthy work was 0.061 simulated hours per drive, under four minutes.
- **The monitor's own faults.** Its chip, its link and its second sensors never failed here, and the link had no delay. All of that favours Revision E.
- **Revision E's best possible tuning.** Its gains are its own for this motor. The angle law is ours.
- **moteus with second sensors,** or with a tighter current limit.
- **How often each fault happens.** We count kinds of fault, so a rare one weighs as much as a common one.
- **Cost, size, heat or efficiency.**
