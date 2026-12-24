# Desk review: how faults are played (`play.py`, `work.py`, `more.cpp`)

Read on 2026-12-23. Nothing was run. We read the three files completely, their callers as far as needed, and the stored result files. All joint numbers here are **our simulation**; nothing was measured. Paths are under `independent/commercial/joint/` unless a full path is given.

## Verdict

**The player itself is mostly sound, but one fault was never planted, and one published sentence gives people too little distance.**

1. **"Output stage ignores off" did not happen** in the fault tables. It was planted with value 0, and the code reads 0 as "healthy". The stored times confirm it.
2. **The advice to plan padding with the "beyond a healthy stop" column is unsafe.** That column leaves out the healthy stop, about 80 to 98 mm at top speed. The full distance is stored in every row but not shown in the tables.
3. **Smaller faults of the method:** the hot winding is heated twice, 16 machines share one pattern of lost orders, and a 2 mm limit can move a score by hundreds of millimetres.

Units, signs, gear side and event order in these files are right where we checked them (list below).

## Words

- **Healthy stop:** the same machine, stopped as planned at the same moment.
- **Beyond:** how much further than that healthy stop the hand went. **Moved:** the whole way from where the fault struck.
- **Wrong motion:** like "beyond", but counted from the first reaction if the hand was still within 2 mm of its undisturbed run.
- **Health wire:** a line the drive toggles while it works. **Clamp:** a resistor that burns braking energy.

## Suspected bugs, worst first

### 1. "Output stage ignores off" is planted with strength zero

- **Where:** `cases/more.cpp:13`, called from `cases/level1.py:50`, with the value from `cases/faults.py:46`.
- **What it does:** `keep_on = v != 0`. The fault list gives no value, so `v` is 0 and the stage still obeys. Two side effects stay: the 200 us guard is off, and a drive without its own stop-wire input ignores that wire.
- **What it should do:** make the stage keep going. `cases/backups.py:12` passes 1 and gets that.
- **Evidence in stored results** (`cases/results/level1-confirmation.json`), time from fault to transistors off:

| Fault | Machine 0 | All 16 machines |
|---|---:|---:|
| Strong wrong voltage | 0.152 ms | 0.11 to 0.35 ms |
| The same, "output stage ignores off" | 0.152 ms | 0.13 to 0.39 ms |

- In machine 0 the board ordered its reset only at 3.4 ms. A stage that ignores "off" could not have let go at 0.15 ms.
- With value 1, `backups.py` got 3.8 ms in simulation with the reset lead and 30 ms without it (one machine, weak wrong voltage).
- **What would move:** three rows of the fault table and two of the 22 faults in the layer comparison. For "strong wrong voltage, output stage ignores off", expect let-go near 3.5 ms instead of 0.3 ms, and longer distances. The plain relay and the "reset lead" row would look worse, because only a reset or a supply cut ends this fault.
- **"Frozen, output stage ignores off" should hardly change.** A frozen program never says "off".
- **Confidence: high.** Found separately by [faults.md](faults.md) and the [stop board report](../stopboards/REPORT.md). `studies/wholeleg/study.py` already works around it for one combined fault.

**A second weakness behind it.** Even with value 1, the stage keeps its last duty (`level1.py:17`, the early `return` in `apply`). `spoil()` also stops when the program says off. So a voltage that turned with the motor becomes a fixed one. A fixed voltage pulls the rotor to one place and may act like a brake. A real broken stage might go on turning. The repaired test should state which of the two it means. Confidence: high on the code, medium on the effect.

### 2. Total distance is stored but not published, and the page points to the wrong column

- **Where:** `play.py:231` stores `moved_mm`. `report.py` shows only "past the plan", "beyond" and "wrong motion" in its fault table. `topics/VIRTUALJOINT.md` line 92 says to plan padding, end stops and distances to people with the "beyond a healthy stop" column.
- **What it should do:** use the total distance from the strike. A person beside the arm is hit by the healthy part of the stop too.
- **Stored examples at top speed downwards** (`fastest-confirmation.json`):

| Fault | Machine | Beyond | Moved | Left out |
|---|---:|---:|---:|---:|
| Drive program frozen | 3 | 56 mm | 145 mm | 89 mm |
| Robot computer silent | 3 | 99 mm | 188 mm | 89 mm |
| Current limit lost and wild orders | 5 | 240 mm | 330 mm | 91 mm |
| Frozen, brake minus switch stuck on | 3 | 324 mm | 413 mm | 89 mm |

- **By hand:** `SPEC.md` gives 102.9 mm moved and 40.0 mm beyond for its nominal case. The difference, 62.9 mm, is the healthy stop it lists.
- **What would move:** the worst case behind the padding advice rises from 324 to 413 mm. Of the 359 stopped runs at top speed, 346 moved more than 100 mm, while only 25 went more than 100 mm "beyond".
- **Confidence: high.** The numbers are in the result file. The code is right; the published use of it is not.

### 3. "Winding hot" heats the winding twice

- **Where:** `cases/more.cpp:11` sets the winding temperature `Tw`. `bench/plant.hpp:78` then multiplies the resistance by 1 + 0.00393 x (Tw - 25).
- **Why that is wrong:** `outside/data.py` has already put the machine's own temperature into that resistance, and the plant starts at `Tw` = 25 C.
- **By hand, a "hot" machine (110 C) told to jump to 197 C** (the value of machine 2):
  - Already in: 1 + 0.00393 x 85 = 1.334.
  - Added: 1 + 0.00393 x 172 = 1.676.
  - Result: 0.024 ohm x 1.334 x 1.676 = 0.0537 ohm. Right would be 0.024 x 1.676 = 0.0402 ohm.
  - 0.0537 ohm belongs to about 340 C, not 197 C.
- **What it should do:** set the resistance to the value for the target temperature, whatever the machine started with.
- **What would move:** the test was harsher than its label, and all 16 runs still had no visible effect. The row probably stays the same. The magnets do not weaken in this fault, which works the other way.
- **Confidence: high.** Also found by [faults.md](faults.md).

### 4. A 2 mm limit decides whether hundreds of millimetres count

- **Where:** `play.py:228`. If the hand was less than 2 mm off its undisturbed run at the first reaction, wrong motion is counted from the reaction. At 2 mm or more it is counted from the fault, with all the planned travel in between.
- **What it should do:** change smoothly. For example: distance off the undisturbed run at the first reaction, plus distance beyond a healthy stop from then on.
- **Stored examples:**

| Run | Off path at first reaction | Wrong motion |
|---|---:|---:|
| Top speed, limit lost, machine 12 | 1.50 mm | 0 mm (beyond: 17 mm) |
| Top speed, limit lost, machine 9 | 2.05 mm | 181 mm |
| Random moment, supply wire cut, machine 14 | 2.07 mm | 244 mm, noticed after 77 ms |

- **By hand:** at 4.7 rad/s and 0.4 m the hand does 1.9 m/s. A reaction 50 ms late covers up to 94 mm that was planned. One tenth of a millimetre decides whether it counts.
- **What would move:** "within 25 mm" (699 of 771) could rise a little. The error is on the careful side. In the random-moment table, six stopped runs over 25 mm were between 2 and 4 mm off their path at the first reaction.
- **Confidence: high** on the jump, **medium** on the count that would change. Also found by [scoring.md](scoring.md).

### 5. All machines lose the same orders

- **Where:** `play.py:94`, `default_rng(79)`. The seed is fixed, not taken from the machine. Numbers are drawn only while the fault is on, so every machine starts at the same place in the same list.
- **What it should do:** seed from machine and stream, as `Sensor` does in `play.py:76`.
- **Example:** two machines that lose 0.339 and 0.338 of their orders lose the same ones, apart from a rare number between those shares.
- **By hand, how likely is a gap that matters?** The permission runs out after 20 ms, about 10 orders in a row. For a share of 0.48 and 225 orders: 225 x 0.48^10 x 0.52 = 0.08. For 0.3 it is about 0.001.
- **What would move:** "orders lost: no effect on 16 of 16" is one draw of luck seen 16 times. The published "at most 17 % bad" limit does not apply to this row. We expect most runs to stay without effect.
- **Also missing:** a lost order is lost for the drive and the board together. On a real bus one may hear it and the other not.
- **Confidence: high.** Also found by [faults.md](faults.md).

### 6. A stuck clamp shows itself on a wire that a real one might not move

- **Where:** the row "clamp stuck on" as played by `play.py`. The cause is `outside/supply.py:61`: `clamp_gate` is true whenever the clamp conducts.
- **What it does:** the board reads the clamp's gate as "on" and reacts in 0.3 to 0.5 ms on all 16 machines.
- **What it should do:** if the clamp's transistor itself is shorted, its gate wire stays low. Then only the extra current is left. That rule needs more than 20 A for 20 ms (`studies/stopspec/limits.json`).
- **By hand:** 37.8 V over 1 ohm is 37.8 A, so the slower rule does fire, at about 20 ms instead of 0.3 ms. The resistor takes 37.8^2 x 0.020 = 29 J by then.
- **What would move:** noticed 0.3 ms becomes about 20 ms. The runs should still stop.
- **Confidence: medium.** It is right if the fault means "gate driven on", wrong if it means "transistor shorted". The fault list does not say which. Also found by [supply.md](supply.md) and [boards.md](boards.md).

### 7. Neighbours are always at rest during the top-speed strike

- **Where:** `work.py:32` ties the neighbours to the absolute clock. `play.py:181` always strikes at 0.70 s.
- **By hand:** "neighbours brake" returns 500 W from 0.60 to 0.70 s, then takes 100 W until 0.90 s. "Neighbours work" takes 900 W from 0.60 to 0.68 s, then 50 W until 0.80 s. The strike at 0.70 s falls just after both.
- **What it should do:** give each run its own phase, drawn from the machine's seed.
- **What would move:** 4 of the 16 machines in the top-speed table are in these states. For them the stop happens beside quiet neighbours, so the table says nothing about a stop during their braking. Healthy runs share the same fixed phase. Distances depend little on supply, so we expect small changes.
- **Confidence: high** on the timing, **low** that a distance moves.

### 8. The "hot" and "cold" states leave the brake as it was

- **Where:** `work.py:23-25` changes winding and friction only.
- **By hand:** a machine drawn at 40 C with a 4.0 N.m brake keeps 4.0 N.m in the "hot" state at 110 C. The maker takes off 30 % above 100 C (B.8981.EN p. 15, as quoted in `outside/PARTS.md`), so 2.8 N.m if the brake is as warm as the winding.
  - At the joint: 60 against 42 N.m. Gravity takes 17.3 N.m of that when lowering.
  - Left for slowing down: 42.7 against 24.7 N.m, 42 % less. Friction left out.
- **What would move:** distances in hot states grow. `PARTS.md` admits this for the healthy list. It also applies to every fault run in a hot state.
- **Confidence: high** on the code. How warm the brake really gets is unknown.

### 9. Any missing key counts as "not tested"

- **Where:** `play.py:217` catches every `KeyError` of a whole run.
- **What it should do:** catch only the refusal when a fault is planted. A programming mistake in a board or drive raises the same error and would leave the statistics quietly.
- **What would move:** nothing today. The confirmation table has 16 refused runs, and all are explained by one fault this drive cannot do.
- **Confidence: high** that the risk exists. It matters when another controller is plugged in.

### 10. A slipping gear loads the motor with more than its limit

- **Where:** `play.py:58`. The torque on the arm is cut to the limit. The motor inside the step has already felt the uncut torque, and the slip is corrected only for the next step.
- **By hand:** slipping at 10 rad/s, one step winds the gear up by 10 x 50 us = 0.5 mrad. At 1614 N.m/rad that is 0.8 N.m too much on the motor side, against a limit of 4 to 14 N.m.
- **Also:** the heat of slipping is in no account, so the "hand over" energy check should not close for this fault and for "coupling broken". That is expected and not marked.
- **What would move:** nothing that matters. The arm falls either way.
- **Confidence: medium.**

## Hidden assumptions

- **A planned stop is never checked.** `play.py:213` uses it as the yardstick without asking whether it held. A bad healthy stop would make every fault look good.
- **"Stopped" can include a motor that still pushes.** A joint counts as held if the closed brake holds it, even with the motor powered. With both boards taken away, the stored planned stops have no motor-off time and still say "stopped".
- **Hidden faults have 0.45 s to show** (`play.py:13`). "No effect" means "no effect within 0.45 s".
- **The wire player knows time stamps and counters.** The board notices a repeated answer because a counter in it stands still. The maker's register list has a millisecond counter (0x070), but the drive must be asked for it. The model also gives the board the exact age of each answer; a real board must assume it.
- **"One motor turn off" shifts the order, not the answer.** After a real wrong turn count the drive's reported angle would be off too. Then the board's motor-against-joint check would also see it: one turn is 24 degrees, 0.42 rad, against a limit of 0.065 rad. The drive's own check acts first in all 16 runs, so the table should not change.
- **A table is a push, not a wall.** "Lower onto a table" (`work.py:18`) adds a constant 12 N.m for 0.1 s and then lets go. A real table stays and pushes harder the deeper the arm goes. This may flatter the false-stop count.
- **Neighbours are quiet**, 12 W, except in two states. The page says so.
- **The same machine, job and moment serve every fault.** So a row has 16 cases, and the whole table still has only 16 machines. The page says so.

## What is right, and how we checked

- **Sign of the gear slip** (`play.py:53,58`): if the motor leads, the shift is positive and reduces the twist. Correct.
- **Broken coupling** (`play.py:52`): the motor sees a joint that turns with it, so no torque passes, and the arm gets zero. Correct.
- **Wrong and drifting orders** (`play.py:99-100`): motor side times 15, joint side times 1, and speed agrees with position. Correct.
- **Strike moments** (`play.py:150-159`): one random moment in each of n equal parts of the laid-out jobs. Every second of work is equally likely. Correct.
- **Top speed:** 1.875 x 1 rad / 0.3 s = 6.25 rad/s. The stored speed of machine 0 is 6.27. For "lower", 1.875 / 0.4 = 4.69; the comment says 4.7.
- **Healthy list:** 14 jobs over 7 states. Seven machines cover all 98 pairs, 28 machines each pair four times. Correct.
- **Push sizes:** 25 N x 0.4 m = 10 N.m, as written.
- **"Hard work" current:** at its hardest, about 0.09 s into the move, we get 17 (speeding up) + 16 (gravity) + 9 (push) = 42 N.m. Over 15 and 0.083 N.m/A that is 34 A. The comment's 38 A is plausible with a warm motor and weaker magnets at high current.
- **State changes keep the drive's own set-up errors** (`work.py:25`): the formula is the exact inverse of `data.hot`. Correct.
- **Current faults in `more.cpp`:** the scale works on the true gain, `(1 + g) x v - 1`. The drift adds amps per second times the step. Both correct.
- **Wrong voltage:** 0.95 / sqrt(3) in the right phase gives a line voltage of 95 %. The code trims it only at the highest duty.
- **Faults start at their exact time.** Steps are cut there, and the health wire keeps its last true edge when it "breaks".
- **Runs that break down are not called good.** They become "not stopped" or "error", and both count as bad.

## A test for each bug

All are light, except where noted.

1. **Deaf stage.** Strong wrong voltage with and without the deaf stage. The transistors must stay on until the reset (over 3 ms), not end at the same time. Also: every fault in the list must change the run in at least one scenario made for it. Today's test lists this fault among those allowed to do nothing.
2. **Total distance.** For a downward run, "moved" must equal "beyond" plus the healthy stop. The report must show "moved" next to any advice on padding.
3. **Hot winding.** After the fault, a 50 C and a 110 C machine must have the same resistance for the same target, within 1 %.
4. **2 mm limit.** Make up two runs that differ by 0.02 mm around the limit. Their scores must differ by less than 1 mm.
5. **Lost orders.** Two machines with the same share must lose different orders; the same machine twice must lose the same ones.
6. **Clamp.** Two separate faults: "gate driven on" and "transistor shorted". The second must leave the gate reading low.
7. **Neighbours.** Over many machines, the neighbours must be braking at the strike in about one third of the "neighbours brake" runs.
8. **Hot brake.** The brake torque in a state must follow the state's temperature, not the machine's drawn one.
9. **Missing key.** A drive that raises `KeyError` in the middle of a run must give "error", not "not tested".
10. **Slip.** Average torque on motor side and arm side must agree within 1 % while slipping at 10 rad/s.

## Experiment card

- **Question:** how far do the published stop results change once the deaf stage is real?
- **Why it matters:** the comparison between a plain relay and our two boards rests partly on this fault.
- **Method:** plant it with value 1. Rerun the three fault rows on the 16 machines, and the two rows of the layer comparison on its seven machines, for every layer.
- **Expected by hand:** motor off near 3.5 ms with both boards, near 30 ms with the reset lead also broken, and never with the relay alone unless the supply trips.
- **What would change our minds:** let-go times that stay under 1 ms, or a relay that ends the fault without help.
- **Load:** heavy (the full fault run took 862 s; this is a small part of it). **Priority:** first.

## Limits of this review

- We did not check the motor equations, the maker's code, the board's rules or level 0 beyond what these files touch.
- Effects marked "expect" are hand estimates. Only a rerun can confirm them.
