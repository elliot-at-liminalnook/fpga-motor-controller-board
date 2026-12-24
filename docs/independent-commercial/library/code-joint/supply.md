# Desk review of the supply model

**Read:** `independent/commercial/joint/outside/supply.py` and `native.py` in full, plus the function `sup` in `outside/part.c`, where the supply is really solved. Of the callers: `core.py`, and parts of `boards.py`, `cases/play.py`, `cases/layers.py`, `data.py`, `studies/stopspec/walk.py`.
**Date:** 2026-12-23. Nothing was run. All voltages, currents and times below are **our simulation or hand sums**, not measurements. "Stored" means read from a result file already in the project.

## Verdict

**The circuit equations are right.** I found no wrong sign, wrong unit or unstable step in them.

**Two published statements do not hold as written:**

1. "Clamp stuck on" is noticed in 0.3 ms only because the model shows the board a gate signal that a shorted transistor would not give. With a shorted transistor, expect about 20 ms (bug 1).
2. "46.8 V, only 1 V under the drive's own limit" is mostly the diode voltage we typed in, 46.75 V. A part from the top of the same data-sheet range, or a warm one, starts to conduct above the drive's 47.8 V limit (bug 2).

**One check is weaker than it looks.** The supply's energy account tests that currents add up. It cannot find a wrong resistor, diode or battery value (bug 3).

Nothing here changes the advice to buy moteus drives or to build stop boards.

**Words used**

- **Branch:** the cable that feeds a few drives.
- **Clamp:** a 1 ohm resistor that a transistor switches across the branch to burn braking energy.
- **Suppressor diode:** a part that conducts above a set voltage. The model puts eight SMCJ40A at each drive.
- **Exchange step:** 50 us, after which all parts of the simulation swap values.
- **Lead:** the short wire from the branch to one drive, 10 mohm.

## Suspected bugs, most important first

### 1. A stuck clamp gives itself away through the gate wire

- **Where:** `supply.py:52` and `:61`; `part.c:21` and `:32`; used at `studies/stopspec/walk.py:114`.
- **What it does:** the fault `clamp_stuck` ("conducts all the time") forces the variable `gate` to 1. `pins()` then tells the board "the clamp's gate is on". The board's rule "gate on while the branch is more than 1.5 V under the switch-on level" fires at its next look.
- **What it should do:** there are two different faults. If the *comparator* sticks high, the gate wire is high and the fast rule is right. If the *transistor* shorts, the gate wire stays low. Then only the slower rule is left: over 20 A that no drive reports, for 20 ms. The project's own fault walk separates the two (`walk.py:199`), and [STOPBOARD](../../topics/STOPBOARD.md) says a stuck clamp is seen after 20 ms.
- **By hand:** 37.8 V / 1.02 ohm = 37 A. That is over 20 A, so the slow rule fires after 20 ms plus up to one board tick. The clamp burns about 37 A x 37 V x 0.020 s = 27 J, against 0.4 J in 0.3 ms.
- **Cross-check in stored results:** two weak shorts, 0.475 and 0.339 ohm, tripped nothing faster. They were noticed by this same rule after 20.1 and 20.3 ms. A shorted clamp transistor is electrically a 1 ohm short.
- **Which result moves:** `cases/results/level1-confirmation.md`, row "clamp stuck on", noticed 0.3 / 0.5 ms. For a shorted transistor it moves **up to about 20 ms**. The fault is still caught. At an empty 28.8 V pack the current is 28 A, still over 20 A.
- **Confidence:** high for the code path and the size. Evidence: code reading and stored rows.

### 2. The dead-clamp voltage is the diode value we chose, not a finding

- **Where:** `supply.py:26` (`diode_v=46.75`) and `:12`; `data.py:36`, where the nominal machine keeps that default; `data.py:41`, which draws 44.4 to 49.1 V for the varied machines.
- **What it does:** every diode on the branch gets one breakdown voltage, valid at 25 C, and shares current perfectly. 46.75 V is the middle of the 44.4 to 49.1 V range.
- **What it should do:** report a range. The project's own table gives +0.101 % per C for this part (`studies/regen/bus.py:108`).
- **By hand:** three drives and one neighbour have 32 diodes, so 0.661 ohm / 32 = 0.021 ohm together. The stored peak is 46.817 V. That is 46.75 V + 0.067 V, or only 3.2 A through the diodes.

| Diode | Starts to conduct at |
|---|---:|
| lowest part, 25 C | 44.4 V |
| nominal in the model | 46.75 V |
| highest part, 25 C | 49.1 V |
| nominal at 85 C: 46.75 x 1.0606 | 49.6 V |
| highest at 85 C: 49.1 x 1.0606 | 52.1 V |

- **Which result moves:** [VIRTUALJOINT](../../topics/VIRTUALJOINT.md), "46.8 V, only 1 V under the drive's own limit". With a high or warm diode the branch can pass 47.8 V, **if enough braking energy is left**. Going from 46.8 to 47.8 V takes 0.5 x 4.8 mF x (47.8² - 46.8²) = 0.23 J. I could not tell from the stored file whether that much was left.
- **What happens then:** the healthy drives stop themselves on overvoltage. That is a different outcome from "1 V to spare".
- **It already shows elsewhere:** with varied machines, stored peaks for "neighbours brake, battery refuses, clamp dead" run up to 49.3 V, and several drives stopped with an error. The package study found 52.9 V with diodes at 85 C and far more braking power.
- **Confidence:** high that the number follows the assumption. Medium that the outcome changes.

### 3. The supply's energy account cannot see a wrong part value

- **Where:** `supply.py:43-45`; `core.py:85`.
- **What it does:** every entry is one mean branch voltage times a mean current. Added up, one step leaves only `v x h x (change of the "owed" current)`. Battery loss is computed as (E - v) x I, so it takes up whatever is left.
- **What it should do:** book the loss of each part from its own law, then compare. For example: I²R in the battery, V²/R in the clamp, breakdown voltage times current in the diodes, 0.5 L I² in the cable. The neighbour's capacitor needs its own entry too.
- **By hand:** set the battery to 0.2 ohm instead of 0.02. At 30 A the branch sits 6 V under the battery instead of 0.6 V. "Battery loss" becomes 6 V x 30 A = 180 W instead of 18 W. The account still closes to zero.
- **Which result moves:** none. The claim gets smaller: `SPEC.md`, "Energy", already says it checks arithmetic. It should add that for the supply it checks only that currents add up.
- **Confidence:** high, by algebra.

### 4. The carried-over charge is stored as a current, so it is wrong when the step length changes

- **Where:** `supply.py:44` (`owed`, in amperes); `core.py:57`, which shortens a step so that a fault starts at its exact moment.
- **What it does:** what the drives really drew, minus what was expected, is put back in the next step as a *current*. If the next step is longer or shorter, a different *charge* goes back. The file header says no charge is lost. That holds only for equal steps.
- **What it should do:** carry ampere-seconds and divide by the length of the next step.
- **By hand, one drive and one neighbour, 0.1 ohm short, first step only 5 us:**
  - The supply solver expects 70.6 A per volt from the drive's capacitor. The drive's exact formula gives 81.8 A per volt.
  - The branch drops 2.46 V, so 173.7 A was expected and 201.3 A was drawn. Owed: 27.6 A.
  - Right charge: 27.6 A x 5 us = 0.14 mC. Returned over the next 50 us: 1.38 mC. The excess of 1.24 mC lifts 2.4 mF by **0.5 V**.
- **Which result moves:** the first 0.1 ms after sudden supply faults, by tenths of a volt. Notice times could shift by about one step. Distances should not change visibly. Between faults the steps are equal and the error is zero.
- **A possible trace:** the stored account of one "branch pulled down by a neighbour" run is off by 0.086 J of 14.2 J, or 0.6 %. SPEC allows 0.1 %. A fast-falling voltage alone also leaves such a rest, so this is a hint and no proof.
- **Confidence:** high for the error, medium for "small".

### 5. The clamp resistor never overheats, and its heat is never reported

- **Where:** `supply.py:41` sums `heat` and `diode_j`. Outside this file only one contract test and one unit test read `heat`. No score, row or table does.
- **What it does:** the clamp and the diodes survive any energy.
- **What it should do:** write both energies into each row and flag rows over the rating. [STOPBOARD](../../topics/STOPBOARD.md) works with a rating of 50 to 72 J.
- **By hand:** in "battery refuses while neighbours brake" the neighbour returns a constant power for 0.15 s. 72 J / 0.15 s = 480 W. The stored values run from 365 to 889 W, and **14 of 16 are above 480 W** (two of them only just). The largest is 889 W x 0.15 s = 133 J, less whatever our joint uses at that moment.
- **Which result moves:** that row says "no effect" 16 times and peaks near 41 V. That is true only for a resistor rated for about 135 J. If it burns open, the case becomes "clamp dead", with stored peaks up to 49.3 V.
- **Also:** 0.15 s of constant braking is our choice, and it is harsher than the package study's 27 J per hard stop. Either shorten the pulse or rate the resistor for it.
- **Confidence:** high that heat is ignored. Low on what a real resistor would do, because none is chosen.

### 6. Smaller points

| Where | What it does | What it should do | Effect today |
|---|---|---|---|
| `part.c:21`, `supply.py:39` | A stuck branch switch still opens when the short-circuit trip fires | "Never opens" should ignore the trip | None: no case pairs the two faults. A new pair would look too good |
| `supply.py:41` (`top`) | Records the peak at the branch node | Also record the peak at each drive's capacitor, which is what the drive measures | Reads low by lead ohms x current: 0.2 V at 20 A |
| `part.c:19` | A step shorter than 5 ns gives zero inner steps, so 0 V comes back and the next step gets a huge current | At least one inner step | None: fault times are rounded to 0.1 us (`play.py:158`). A hand-written fault time could hit it |
| `supply.py:54` | Turning "diodes missing" off sets 46.75 V, not the machine's own value | Remember the old value | None: no listed case uses it |
| `supply.py:56` | A short with the default value 0 means *no* short | Refuse a value of 0 | None: listed cases give a value. The danger is a fault that passes because it never happened |
| `part.c:19` | Room for 8 drives, unchecked | Refuse more | None with 1 to 3 joints |
| `native.py:11` | Rebuilds only when a source file is *newer* than the library | Compare a hash of the sources and compiler options | An older source copied back with its old date keeps the wrong library. `predict.py:30` hashes the source, not this library, so it would not notice |

## Hidden assumptions

- **The battery belongs to this branch alone.** Other branches neither lift nor pull down its voltage.
- **The neighbour is blind.** It keeps braking at the same power whatever the voltage, and after the branch is cut. That is pessimistic for peak voltage.
- **The board knows the neighbour's current exactly and at once.** The pages say so. It matters for the 20 A rule in bug 1.
- **There is no fuse.** By hand a short above about 37.8 / 160 - 0.02 = 0.22 ohm does not trip the switch in steady state. The board has to find it.
- **The trip acts on current out of the battery only, and stays off for ever.** Current rushing back into a sagging battery has no limit except resistance and cable.
- **The open switch drops a constant 0.8 V** backwards, at any current and temperature. The file calls it an estimate.
- **Sudden cuts are gentle.** The energy in the battery cable, 0.5 x 2 uH x (160 A)² = 26 mJ, is booked as battery loss. No voltage spike appears at the switch.
- **A machine with a nearly empty pack keeps its clamp at 40.8 V.** From 28.8 V, returned energy has 12 V of room before the clamp acts.
- **A drive whose wire is cut still lends its diodes to the branch.** The effect is tiny.

The file header already admits these: lead inductance, heating of clamp and diodes, precharge and bridge ripple are left out.

## Right, and checked by hand

- **Order of the numbers handed to C.** All 13 parameters, the 4 states and the 14 arguments match between `supply.py`, `native.py` and `part.c`.
- **Capacitor and lead.** Solving i = (v - x') / r with x' = x + (d/C)(i - bridge) gives lines 22 and 30 exactly. Current into a drive is positive, as SPEC says.
- **Battery and cable.** i = (E + (L/d) i_old - v) / (L/d + R) is the correct backward step.
- **Direction of current.** A closed switch carries both ways. An open one carries only back into the battery, 0.8 V higher. An open contactor carries none.
- **Damping.** The branch rings at 1/sqrt(2 uH x 2.4 mF) = 14,400 rad/s. In 5 us steps the method adds about 0.036 of damping, against about 0.43 from the resistances. The short circuit's shape is therefore credible.
- **A short that seemed too weak to trip.** The stored 0.218 ohm row at 31.6 V has a steady current of 133 A, yet it tripped a 140 to 180 A switch. The damping is 0.41, so the current overshoots by at least 24 %, to 165 A or more. The result is consistent.
- **Equal steps.** With equal steps the owed current does not pile up. Each step's debt replaces the one before.
- **Random numbers.** `supply.py` draws none. The busy neighbour's phase, length and strength come from one seed by three different factors. I found no harmful link.
- **Parallel runs.** Each process builds under its own name and swaps the file in at once, so two runs cannot read a half-written library.

**Not checked:** the Vishay data sheet itself. I compared our diode numbers only with the copy in `studies/regen/bus.py`. The drive's own capacitor code was not reviewed either.

## Test proposals, one for each bug

| Bug | Question | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| 1 | When is a *shorted* clamp transistor noticed? | Split the fault in two: comparator high (gate wire on), transistor shorted (gate wire off). Play both on the same 16 machines | under 1 ms; 20 to 21 ms | The shorted one missed, or found under 5 ms | light | high |
| 2 | Do healthy drives stop themselves with a dead clamp? | The three-joint run with the diodes at 44.4, 46.75, 49.1 and 52.1 V. Store diode energy and each drive's error | Peak follows the diode value while energy lasts. Above 47.8 V the drives stop | Peak stays under 47.8 V at 52.1 V: too little energy, and the published margin is real | light | high |
| 3 | Does the account notice a wrong part? | Book each part by its own law. Plant a 10 % error in one booking at a time | Each planted error shows as 10 % of that part's energy | The new account does not close within 1 % on a healthy run | light | medium |
| 4 | Is charge kept across a short step? | One capacitor pair, 0.1 ohm short, first step 5, 20 and 50 us. Compare charge drawn with charge booked | Today 1.24 mC off at 5 us, 0 at 50 us. After the fix 0 in all | Error at equal steps too | light | medium |
| 5 | Which rows overload the clamp? | Store clamp and diode energy in every row. Flag over 72 J | About 12 to 14 of 16 rows in "battery refuses while neighbours brake" | Under 72 J everywhere: our joint uses the energy | light | high |
| 6 | Do the small guards work? | Six tiny cases: stuck switch plus 0.05 ohm short; peak at the capacitor at 20 A; a 1 ns step; diode value restored; a short of value 0 refused; nine drives refused. For `native.py`: an older source with an old date must rebuild | As in the table of bug 6 | - | light | low |

The planted-fault tests should fail on today's code first and pass after the fix, as the project's rules ask.
