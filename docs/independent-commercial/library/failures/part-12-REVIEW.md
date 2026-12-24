# Review of part 12: the gaps are real, but the force sums need correcting and two of its top cases need no simulation

*2026-12-23. Review of [part 12](part-12.md). Code reading and hand sums only. Nothing was built, run or measured. Joint values are our simulation's inputs or estimates. This is not a safety assessment.*

## Verdict

- **"Not in the 97" holds.** We counted 97 cases in `joint/cases/faults.py`. None adds an end stop, a blocked hand, extra load, a mirrored joint, a loose base or a snag.
- **"Who notices" is wrong or incomplete in six rows.** The main cause: part 12 leaves out the twist of the gear, and once counts gravity twice.
- **The top-ranked gap is a job for a mechanic, not a simulator.** If the hub slips beyond the joint sensor, no stop can hold the arm, because the brake sits on the motor side.
- **Simulate five things,** listed at the end. First: a blocked hand.

## Words

- **Path rule:** the board stops the joint when joint and order differ by more than 0.10 rad.
- **Speed rule:** it stops the joint when the joint leaves its order faster than 1.5 rad/s.
- **Cross rule:** it stops the joint when motor and joint angle differ by more than 0.065 rad.
- **Gear twist:** the gear bends like a spring under load. The drive steers the motor, but the board looks at the joint.

## The sum that changes several rows

The board measures order against **joint** angle (`studies/watcher/watcher.c`). The drive holds the **motor** angle. So the gear's twist counts towards the 0.10 rad.

- Control and gear in series: 1 / (1/400 + 1/1,614) = **about 320 N·m/rad**, not 400.
- The normal load already hangs 17.28 / 1,614 + half the play of 0.010 = **0.016 rad** below the order.
- Extra load that trips the rule at rest: (0.10 - 0.016) × 320 = **27 N·m**, not 40.
- Check: healthy simulated machines already reached 0.057 rad ([PARTS](../../../../independent/commercial/joint/outside/PARTS.md), table of readings). That includes motion, soft gears and wide play.

Confidence: medium. One nominal machine, friction left out. Gear stiffness is an estimate and varies by half either way between simulated machines.

## Corrections to "who notices"

| Part 12 row | It says | Corrected | Why |
|---|---|---|---|
| 2, slow contact | 130 N when the path rule acts | **About 70 to 100 N** | The order already carries a torque that cancels gravity (`joint/host.py`, `orders()`). Adding gravity again counts it twice. 0.10 × 400 / 0.4 m = 100 N at most. With gear twist and play about 85 N, less friction |
| 2, after a fast stop | 130 to 170 N stays | **About 90 to 170 N, not settled** | In the 33 ms to brake grip the order runs on 0.12 rad: (0.12 - 0.01) × 320 / 0.4 = 88 N. Damping can still add up to 33 N·m, or 80 N. Whether it passes the 140 N hand limit is open. The 65 N face limit is passed either way |
| 3, extra load | Nobody below about 40 N·m (10 kg) | **At rest about 27 N·m (7 kg). In fast moves about 4 kg** | 4 kg needs 0.64 kg·m² × 36 rad/s² = 23 N·m more in a move of 1 rad in 0.4 s. Weight 15.7 + 23 = 39 N·m, and 39 / 320 + 0.016 = 0.14 rad. 2 kg gives about 0.08 rad and stays silent |
| 4, mirrored | A coin toss between speed and path rule | **Only the path rule can act** in our model | The jump comes about 30 ms after release at 0.03 s. The watcher's motion rules start at 0.15 s. By hand the joint ends 0.080 + 0.016 = 0.096 rad off, so soft-geared machines trip and stiff ones do not. Near hanging, nobody notices |
| 6, snag at 300 N | Nobody before the tear | **Depends on direction** | 300 N × 0.1 m = 30 N·m. While lifting it adds to the hanging load: 30 / 320 + 0.016 = 0.11 rad, noticed. While lowering it is not |
| 7, orders swapped | Two boards, about 70 ms | **Nobody, if the robot computer mixes up the joints** | Board and drive then hear the same wrong order. Swapped drive *addresses* are different: the cross rule finds about 69% before any move ([part 7](part-07.md)) |
| 12, transport pin | Path rule, about 0.1 s | **Speed rule, about 70 ms** | The plan passes 1.5 rad/s at 68 ms. Our run agrees: "brake never opened" was noticed at a middle value of 611 ms, with moves starting at 550 ms |

**Row 1 is probably right, not certain.** A sudden full release lets the gear spring back about 0.01 rad within a few milliseconds. The board averages speed over 5 ms, so a few machines might trip the speed rule. A slow slip hides from it. Either way the arm falls.

**Rows 5, 8, 9, 10, 11, 13 and 14:** we found no error in who notices. Row 5's 31% repeats [part 5](part-05.md). It is one sum, not two confirmations.

## Corrections to the repairs

1. **"Set the angle limits that already exist" is cheap in the board, less so in the drive.**
   - The drive forgets its turn count at every reset. Its limits mean nothing until the position is set again (register 0x130, moteus `docs/protocol/registers.md`).
   - [STOPBOARD](../../topics/STOPBOARD.md), power-up step 4, plans that. Our simulated computer does not do it: it keeps the turn count to itself (`host.py`, `zero`).
   - Both limits trust the joint sensor. A sensor one motor turn off moves both limits by 24°.
   - Outside its range the drive refuses to start (code 39), and the board's rule trips again at once. Decide beforehand how a person brings such a joint back.
2. **Limits do not turn "orders drift away" from 16 missed to 0 by themselves.** The drift is 0.2 to 1 rad/s and the run ends 0.45 s after the fault. That is 0.09 to 0.45 rad. Many runs end before any sensible limit. Use longer runs.
3. **Comparing force with expected load cannot save a slipping hub.** It gives notice only. As a check at every start it is still worth having, for rows 1, 3 and 4.
4. **"Nobody has looked at a wrong load" would be too strong.** The earlier false-stop study tells the computer the wrong load 5% of the time (`studies/watcher/life.cpp`, `wrong_load`). It asked whether healthy work gets stopped, not how far a stop runs.

## Failures that part 12 missed

| Missed failure | Who notices | What happens | Simulate? |
|---|---|---|---|
| **Load too heavy for a hot brake.** 8 kg extra: 48.7 N·m, less about 6.4 of friction, leaves 42.3. The weakest hot brake gives 42 | Board, "joint still moves after the stop" | **By hand a tie: the stop may never end.** Cutting power does not help | Yes, in case 2 |
| **Somebody hangs on a braked arm.** 60 N·m / 0.4 m = 150 N slides the weakest cool brake, less gravity if they pull down: about 107 N | Nobody while power is off | Arm sinks under the person | No, one sum |
| **Restart while the person is still trapped.** The board needs a person to ask again, but nothing checks the hand is free | Nobody before the drive pushes | Squeeze returns | Yes, as a second phase of case 1 |
| **Robot base tilted or fallen.** The computer assumes gravity points the usual way | Usually nobody. Upside down the error is that of a mirrored joint, close to the path rule | Arm sags or rises | No, covered by case 2's sweep |
| **Neighbour joint moves.** Its motion loads this joint, and the computer plans each joint alone | Path rule, if large | False stop or larger sag | Later. It needs a real multi-joint model; `joint/leg.py` keeps its links independent |
| **First 0.12 s after brake release** | In our model no motion rule is active. The health wire still works | A wrong push in that window runs until 0.15 s | Fix the model first: on a real board the watcher would long be running |

A dragging brake, swapped addresses and a hub slipping on the shaft are also absent from part 12. [Part 4](part-04.md), [part 7](part-07.md) and [part 3](part-03.md) cover them.

## Final short list worth simulating

| Order | Case | Values | Expected by hand | Would change our minds | Load |
|---|---|---|---|---|---|
| 1 | **Blocked hand** | Spring 10 to 100 N/mm at 0.4 m, met at 0.5 to 4.7 rad/s, up and down. Score force after 1 s, then after a restart | Stopped 16 of 16. 70 to 100 N left if slow, 90 to 170 N if fast | Under 65 N everywhere | heavy |
| 2 | **Load heavier than believed** | 1, 2, 4, 6 and 8 kg; brake cool and at 70% | 1 and 2 kg silent; 4 kg noticed in 0.3 to 0.4 s moves only; 8 kg noticed at rest. 4 kg stop 242 mm, 490 mm with a hot brake. 8 kg on the weakest hot brake may never hold | 4 kg silent in fast moves, or a stop under 150 mm | heavy |
| 3 | **Angle limits, then end stops** | Limit 0.29 rad (one 114 mm stop) before the block. Replay drifting orders, wrong orders and one-turn slip, at least 2 s after the fault | Drift caught when it reaches the limit. One-turn slip still missed by the limits; the block catches it only if the arm gets there | Healthy work stopped, or drift still missed | heavy |
| 4 | **Wrong at start: any zero, and mirrored** | Offset 0 to 2π; signs reversed. With and without a "hold still, compare torque" check | Zero: about 5 of 16 pass. Mirrored: fewer than half noticed. With the check, mirrored is found except near hanging | The check stops healthy joints | heavy |
| 5 | **Cable torn, several wires at once** | Joint sensor, brake coil and health wire open together. Second version: 24 V on a signal wire | First version: brake grips in 24 to 32 ms | Any run without a stop | heavy |

**Leave out of the simulator:**

- **Hub slips beyond the sensor.** The result is known: the arm falls. Spend the effort on a keyed or pinned hub and paint marks. A second brake on the arm is the only stop that helps.
- **Loose base.** No sensor sees it. Inspect the screws.
- **Orders swapped in the computer.** Missed by construction. Move one joint at a time after each change.
- **Hung robot.** It needs the whole-robot model and a rule: no balancing without floor force.

## Limits of this review

- We checked the board's rules, the fault list and the hand sums. We did **not** open the outside sources S1 to S10 again.
- Sums use one nominal machine and are good to about 20%. The blocked-hand range is wider, because damping and friction pull in opposite directions.
- The mirrored result of 0.096 rad sits 4% under its limit. Only the simulation can settle it.
