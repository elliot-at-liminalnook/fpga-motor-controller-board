# One virtual joint: how the parts fit together

One heavy joint lowers a load, its drive program freezes, the brake closes, and distances and a recording come out. It runs end to end, at level 1 and at level 0, through one interface. Everything except the maker's code is **our simulation**. Nothing here shows how real hardware behaves. The parts in `outside/` and `cases/` are first versions that their owners replace. Written 2026-12-22 19:34 UTC.

Run from the repository root:

    independent/commercial/bin/light python3 -B -m independent.commercial.joint.run smoke     # about 5 s
    ... run one 'drive program frozen' lower 0.62      ... run steps      ... run chip     (level 0, about 12 s)
    python3 -B -m independent.commercial.joint.image.prepare        # once, builds level 0, no network
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_joint_core     # about 45 s

## Words

- **Level 1**: the maker's control source, compiled for this computer. The repairs (guard, health wire, stop wire, reset) are our model of them.
- **Level 0**: the maker's compiled firmware with our repairs, run as machine code on the maker's processor model. The motor, gear, brake and reset lead are ours.
- **Health wire**: a line the drive toggles while its control loop runs. **Stop wire**: a line that makes the drive let go when it opens.
- **Clamp**: a resistor switched across the supply when braking lifts its voltage.

## Clock

`core.Rig` owns the only clock. The exchange step is 50 us, one control step of the drive at 20 kHz. Inside it a drive takes its own finer steps: bridge edges at level 1, 2 us at level 0. A step is cut short so that a fault, release or push starts at its exact time.

Order inside a step from t to t+h. Every output holds for the whole step.

1. Events due at t: faults, start-up, outside pushes.
2. Sensors sample the joint. They hand out old values.
3. Bus: orders and answers that have arrived. The robot computer sends every 2 ms.
4. Boards read wires, sensors and bus, then set their lines. The recorder writes a row each millisecond.
5. The supply solves the branch voltage.
6. Brake torque from its coil's history.
7. Each drive advances with its motor and gear, given the joint angle and an expected mean speed.
8. The supply books the currents really drawn. The link moves.

## Units and signs

SI throughout. q = 0 is level, positive q lifts, so gravity's torque is `-G cos q`. "Joint side" is after the gears, "rotor side" is the motor shaft: rotor = ratio x joint. Orders to a drive are rotor side. Current from the branch into a drive is positive; braking makes it negative.

## Interfaces (`parts.py`, exact fields there)

| Part | In | Out |
|---|---|---|
| Drive, with its motor and gear | joint angle and speed, branch volts, brake torque, reset, stop wire, lead; orders | mean gear torque, mean branch current, capacitor volts, last health edge; one answer per order |
| Supply | capacitor volts and the resistance each drive shows over h; branch switch, contactor | branch volts; then `settle(h, amps)` |
| Brake | time, coil | friction it can give on the motor shaft |
| Sensor | plant state at t | (time of sample, value) |
| Board (both boards) | `BoardIn`: health edges, sensors, overheard orders and answers, branch volts and amps, planned stop | `Lines` per joint, `BranchLines`, `log` |
| Recorder | `BoardIn` and the lines only | 0.5 s before the first action, 0.25 s after |
| Fault | name, time, part, kind, joint, value, end | an unknown kind raises `KeyError`: "not tested", never "passed" |
| Job | start angles, smooth moves, release time, pushes | the plan q, speed, acceleration |
| Score | a fault run and a planned stop of the same machine, job and moment | `past_plan_mm`, `moved_mm`, `beyond_healthy_mm`, who noticed and when |

`inject()` and `truth()` are for the fault player and the scorer. `test_nobody_sees_the_fault_coming` compares a faulted run with a healthy one bit for bit up to the fault.

**Another controller** (Revision E): write one `Drive` class and pass `drive=` to `core.run`. **A leg**: pass three machines; replace `load.Link`, which has independent links today. Three copies on one branch and one board already run.

## Why the step can be trusted

Lowering, program frozen at 0.75 s, `run steps`:

| Step | Moved after the fault | Healthy stop | Energy unexplained, worst account |
|---|---|---|---|
| 100 us | 103.01 mm | 62.87 mm | under 0.00001 J of 24.5 J |
| 50 us | 102.86 mm | 62.87 mm | under 0.00001 J |
| 25 us | 102.86 mm | 62.87 mm | under 0.00001 J |

**Energy**: four accounts are kept, one per hand-over: supply, inside each drive, gear to link, link. Each must close to 0.01 % of the energy moved (0.1 % for the supply while the clamp chops). A planted booking error is caught. This checks arithmetic. It does not check that friction or loss values are right.

Hand calculations with a tolerance: holding current, fall before the brake, brake stop, brake timing, capacitor charging, clamp level, board delays, score distances. They are in `tests/test_joint_core.py` and the three `contract.py` files.

## Level 0 and gear friction: solved

The maker's emulator holds the load still through a whole motor step and has one small motor built in, so friction could not hold a joint at rest. `image/motor.rs` replaces that motor in our own copy: our motor, gear play and friction are solved together every 2 us. The joint now holds.

Level 0 against level 1 on the 0.15 s motion: the hand differs by less than 1.5 mm from the start of the move, and by up to 2.5 mm before it, while the drive takes over from the opening brake. With the program frozen in the long lowering: 104.6 mm against 102.9 mm moved. Both levels share our friction law and motor data, so their agreement says nothing about those.

Level 0 needs 13 to 28 s for a simulated second, its start-up included, level 1 about 1 s.

## First result, one nominal machine

| Program frozen at | Moved | Beyond a healthy stop | Past the plan |
|---|---|---|---|
| 0.30 s, holding | 14.3 mm | 14.3 mm | 0 mm |
| 0.62 s, speeding up | 38.9 mm | 19.8 mm | 0 mm |
| 0.75 s, top speed | 102.9 mm | 40.0 mm | 0 mm |
| 0.90 s, slowing down | 28.5 mm | 22.5 mm | 25.8 mm |

**No single moment shows every distance.** A fault at top speed scores zero past the plan, because the plan had further to go. Cases must spread their moments over the whole motion. One machine is no statistic.

## Known limits

- **Clamp and trip** act once per step. The real 5 us and 1.6 us delays are not resolved.
- **Boards** hold only a few rules of topics/STOPBOARD.md; `outside/boards.py` lists what is missing. They trust a joint only after 20 ms of health pulses, so a drive without the repaired image is not guarded.
- **Reset** is final at level 1. Level 0 can start again, which no test covers yet.
- **Start-up** is squeezed: the brake opens at 0.03 s, and moves start at 0.55 s because the drive's speed ceiling climbs slowly after power-up.
- **Level 0** has no bridge losses, ripple or dead time, and no bus time for frames. It takes the drive's processor as dead under 8 V: assumed.
- **Left out on purpose**: oversampling and the self-check patch. The weak-voltage rule (patch 0006) is not in the image.
- **Estimates**: battery and lead resistance, neighbour, play, gear stiffness, sensor noise. Sources are in `outside/data.py`.
- **20 kHz needs two settings.** `servo.pwm_rate_hz` tells only the maker's code. The bench needs `options.pwm_hz` as well, or it runs at 15 kHz and the drive misreads speed by 4/3. `drives.py` sets both.

## Who replaces what

- `image/`: build of the image, emulator, more faults at level 0. Contract: `image/contract.py`.
- `outside/`: supply, clamp, brake, both boards, sensors, data. Contract: `outside/contract.py`. Reuse `studies/stopspec/walk.py` `rules()` and `studies/watcher/watcher.c`.
- `cases/`: faults, healthy work, scores, report. Contract: `cases/contract.py`.

Add your own `tests/test_joint_<name>.py`. Change `core.py` or `parts.py` only by agreement.
