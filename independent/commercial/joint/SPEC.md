# One virtual joint: how the parts fit together

How the virtual joint is put together, for somebody who wants to change it or plug in another drive. What came out of it: `docs/independent-commercial/topics/VIRTUALJOINT.md`. Everything except the maker's code is **our simulation**. Nothing here shows how real hardware behaves. Brought up to date after joining, 2026-12-22.

Run from the repository root:

    independent/commercial/bin/light python3 -B -m independent.commercial.joint.run smoke     # under 60 s
    python3 -B -m independent.commercial.joint.run all                                        # everything, two hours or more, queues itself
    ... run one 'drive program frozen' lower 0.62      ... run steps      ... run chip     (level 0, about 12 s)
    python3 -B -m independent.commercial.joint.cases.report --drive my.module:my_drive        # another controller through the same lists
    for t in core outside image cases repairs all; do independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_joint_$t; done

## Words

- **Level 1**: the maker's control source with our repairs, compiled for this computer. Only the 200 us guard timer and the reset lead are our model. `drives.HostDrive` is the older level 1 without the new rules.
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

**Another controller** (Revision E): write one `Drive` class and pass `drive=` to `core.run`. Four rules keep the contest fair:

- **States.** `Report.mode` 10 means "makes torque as ordered", anything else means it does not. `fault` is a reason to stop. `limit` is a drive that holds itself back and works on. `codes` tells the scorer which of your fault codes mean watchdog, permission or stop wire.
- **Same motor and gear.** The class brings its own motor model, because the motor must be solved together with the bridge. Run `cases/contract.py same_plant(yours, level1.image, machine)` first. It compares inertia, gear, play and friction. It does not compare the winding.
- **A refused fault counts against you.** It is printed beside the score.
- **The class is handed the machine with its true values**, because it builds the motor from them. Nothing stops a program inside from reading them. Give the controller only what `config` says it was set up with.

Two things are not neutral. The board's motion limits were tuned with the moteus drive, and `layers.py` takes layers away by moteus settings. 
**A leg**: pass three machines; replace `load.Link`, which has independent links today. Three copies on one branch and one board already run.

## Why the step can be trusted

Lowering, program frozen at 0.75 s, `run steps`:

| Step | Moved after the fault | Healthy stop | Energy unexplained, worst account |
|---|---|---|---|
| 100 us | 103.01 mm | 62.87 mm | under 0.00001 J of 24.5 J |
| 50 us | 102.86 mm | 62.87 mm | under 0.00001 J |
| 25 us | 102.86 mm | 62.87 mm | under 0.00001 J |

**A cut supply wire** must be cut for the supply too: `Drive.lead_on`. Until 2026-12-23 the supply went on as if the cut drive's capacitor were connected, and up to 1.4 J of its account did not add up. Nobody looked, because only healthy rows stored that number. Now every row does.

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

- **Boards**: rails, precharge and the start test are missing. They trust a joint after 20 ms of health pulses. A drive that dies before that is braked and reported.
- **Reset** is final at level 1. At level 0 the chip restarts, but the board holds it in reset.
- **The neighbour's current** reaches the board exactly and at once. The rule "clamp on without cause" needs it: with that reading taken away, a reviewer saw 2 of 4 healthy jobs stopped. With it 2 or 10 ms late, none.
- **Start-up** is squeezed: the brake opens at 0.03 s, and moves start at 0.55 s because the drive's speed ceiling climbs slowly after power-up.
- **Motor solver**: our copy carries a cure for a defect in `bench/plant.hpp` (outside/PARTS.md).
- **Level 0** has no bridge losses, ripple or dead time, and no bus time for frames. It takes the drive's processor as dead under 8 V: assumed.
- **Left out on purpose**: oversampling and the self-check patch. The weak-voltage rule (patch 0006) **is** in the image.
- **Estimates**: battery and lead resistance, neighbour, play, gear stiffness, sensor noise. Sources are in `outside/data.py`.
- **20 kHz needs two settings.** `servo.pwm_rate_hz` tells only the maker's code. The bench needs `options.pwm_hz` as well, or it runs at 15 kHz and the drive misreads speed by 4/3. `drives.py` sets both.

## Where things are

- `image/`: the firmware image, the emulator, the drive at both levels. `outside/`: supply, clamp, brake, both boards, sensors, data. `cases/`: faults, healthy work, scores, reports, layers taken away (`layers.py`; the quiet ones again with the part in front of them broken: `backups.py`). `leg.py`: three copies on one branch. `predict.py`: the locked prediction.
- Each part has a `contract.py` with tests that a replacement must pass.
- **A stopped report goes on where it was.** Finished pieces are kept in `build/joint/pieces` under a name made from the piece, the files of joint/ and the compiled drives. `report.py`, `backups.py`, `run.py`, `predict.py` and `leg.py` are left out of that name, because they cannot change a run.
- `cases/results/superseded/`: tables from before the parts were joined. Do not quote them.
