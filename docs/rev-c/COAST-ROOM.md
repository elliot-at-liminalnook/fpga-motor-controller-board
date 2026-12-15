# A slower approach can leave enough room for a catch

**Give each load-bearing move its own speed and clearance check.** In the heavy joint example, a 68 ms stroke needs as much as 17.21° of room after a power cut under the assumed response. Stretching the same stroke to 97 ms lowers that estimate to 13.06°. Even after motion ends the calculation asks for 7.23°. A tight hinge still needs structural support or a path that already carries its weight.

The figures are upper bounds **under stated assumptions**. Exceeding a clearance means this calculation cannot establish that it fits. The real catch may require more room than the model if the assumed minimum brake torque, motion allowance or closing time fails. No brake, position limit, failure response or payload has been qualified.

## The moving joint retains energy after the switches turn off

The [position trials](HOLD-POSITION.md) ran two controlled motors with the actual programmable logic and a simulated mechanism. Each side makes the same 4.59° stroke in opposite directions, then returns to the starting angle. The [new calculation](../../revc/coast_room.py) considers a fresh failure at each recorded 50 µs boundary after the full load is transferred at 12 ms. It reads the earlier trace. It does not run the power circuit or a brake inside that loop.

The comparison assumes an independent brake on a separate 10 to 1 drive from the load. Use [Mayr Cobot size 90](https://new.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf#page=15) as a numerical example. On a broken primary shaft, assume all energy in the twisted primary connection can reach the load. On a power cut with the shaft intact, also include the motor rotor energy. Treat an additional 0.10 J of positive work as a sensitivity test. The actual energy coupled from the windings or a live supply is unknown.

| Full heavy load at 12 to 1 | 68 ms each way | 97 ms each way |
|---|---:|---:|
| Highest output speed | 2.38 rad/s | 1.53 rad/s |
| Maximum energy on power loss | 0.632 J | 0.274 J |
| Travel after a shaft break | 16.15° | 12.32° |
| Travel after loss of power | 17.21° | 13.06° |
| Same with 0.10 J added | 18.19° | 14.36° |
| Extra onset delay that still fits 15°, power loss | −3.71 ms | +3.62 ms |
| Same with 0.10 J added | −5.23 ms | +1.16 ms |

Use the worse of the two sides. A negative time means the assumed brake already starts too late for this test. The 15° space and 0.10 J addition are examples. At the worst 68 ms sample on side A, 0.519 J resides in the output and assumed backup rotor, 0.010 J in the coupling and 0.102 J in the main rotor. The delay to full minimum torque is 40.5 ms. The worst room below the starting position is 15.08°, because the joint has already moved before the interruption. The [cut table](../../revc/evidence/coast-room-cuts.csv) gives both definitions of room.

At one quarter of the gravity load with the same inertia the 68 ms power-loss estimate falls to 7.60°. On the full load at 8 to 1 it is 16.50°. Direction, payload, surrounding space and time matter more here than the choice between the two motor reductions.

## The brake must oppose motion even when the processor fails

The independent path has an assumed 37.8 N·m sliding torque at the output. This uses 6 N·m nominal, a 30% temperature reduction, 10 to 1 gearing and a separate 10% transmission allowance. For the late example, stretch the 20 and 30 ms mean connection times by 20% and add 3 ms. A linear rise between 10% and 90% implies a 25.5 ms wait and a 15 ms rise. The [manufacturer's conditions](datasheet-log.md#brake-torque-alone-does-not-establish-useful-support) include the coil protection circuit. Friction and switching times are not guaranteed by this exercise.

Allow 0.33° for **all change of relative position** across the independent transmission during any interval, including slack and twisting. This is a demanding assumption. At 4,000 N·m/rad, even static twist under 37.8 N·m is 0.54°. The [parked comparison](LOAD-PATH.md) also needs independent proof of the load carried. A loose gear cannot receive the small-displacement credit here.

The [clearance table](../../revc/evidence/coast-room-inverse.csv) shows how much initial energy a response could accommodate. For example, 15° leaves 0.427 J with the delayed size 90 path. An intact 12 to 1 model with no stored spring energy, no added work and both equivalent speeds equal could begin at 1.93 rad/s. The 12 rad/s working example requires much more space. An [ideal rigid calculation](../../revc/evidence/coast-room-rigid.csv) with the primary shaft gone still travels 84.00° with that load and response.

The tables include faster and stronger paths. The hypothetical 55 N·m path starts in 2 ms and rises over 4 ms. It leaves a 2.11° estimate for the fast stroke, even granting only 0.15° of slack and no added brake inertia. No part has demonstrated this response. Check the attachment, peak force on each side, remaining support through rest, heating and limits on emergency use. The speed and work columns are screening comparisons assuming the brake speed follows the output. Free rotation of the brake mechanism requires separate analysis.

## An energy calculation bounds travel without assuming instantaneous stopping

Let E include all energy available for further motion and J be the output inertia alone. Take 0.18 kg·m² and a constant upper bound T of 17.28 N·m on gravity torque. The largest displacement possible by time t without braking is at most

`d(t) = sqrt(2 E / J) t + (T / 2J) t²`.

This follows from the energy inequality since the output kinetic energy cannot exceed E plus T times absolute displacement. Ignore help from drag or the motor. The assumed brake torque rises monotonically to B. When it reaches any small increment of torque, the joint could already have moved by d(t). That increment must then absorb work over at least the remaining displacement less the relative motion allowance g. If the peak occurs earlier, extending the stopped position until full application preserves the bound.

Average d(t) over the linear rise of length r beginning at time s. Write m = s + r/2. The average is `D = sqrt(2 E / J) m + (T / 2J) (m² + r²/12)`. For any excursion x the brake therefore absorbs at least `B (x − D − g)` of work. Total work available is at most `E + T x`. When B exceeds T this yields

`x ≤ (E + B (D + g)) / (B − T)`.

This requires a surviving path with opposing friction through any reversal, bounded relative motion, no extra uncontrolled power and bounded load work. The argument permits elastic energy to reach the output at any time. It gives no assurance of restraint if a common mounting breaks or remaining drive torque persists.

## Check both the inputs and the limiting cases

Run `python3 -B -m revc.coast_room` and `python3 -B -m unittest revc.test.test_coast_room`. The [input record](../../revc/evidence/coast-room.json) covers six source traces, 54,532 axis samples and three failure assumptions for five mechanisms. Each input hash must match the earlier trial. Reconstructing the kinetic and coupling energy agrees within 1 nJ. A separate 2 µs integration of three rigid stops matches the analytical angle within 0.00000002 rad. With instantaneous full engagement after a delay and no play, rigid arrest and the energy calculation agree within 0.0000000001 rad. In 60 finite-rise cases the energy calculation brackets the rigid result between the exact stop and ignoring the entire ramp.

The trace excludes a physical backup mechanism. Its reflected inertia enters the energy estimate at the recorded speed. The primary brake's own extra inertia, changed trajectory, actual transmission motion, detection delay, residual drive energy and motion between recorded samples remain unresolved. A powered hold command cannot replace any of these checks.
