# The bench-day kit found every trouble we hid from it, but only after a first round in which it lifted an arm on a bad brake

The kit is a list of steps, a program that plays them on the drive, and a judge that turns the recordings into values, a verdict and a yes or no on the advice to buy. We tried it blind on a virtual joint with hidden faults.

- **Second round, 95 new machines:** all 65 bad ones were stopped or flagged with the right cause among at most three suspects. No healthy one was stopped.
- **About a third of healthy machines get "cannot tell":** 9 of 30. That is the price of not guessing.
- **The advice to buy was overturned on all 10 machines whose drive was bad,** and on none of the other 85.
- **It has never met real hardware.** With five machines for each kind of trouble, a kind could still be missed up to 45 % of the time (exact 95 % limit).

**Nobody may be under or within reach of a powered or raised joint, at any step. That includes you.** Before a hand goes in: arm hanging, supply off, and the meter reads close to 0 V. No stop described here is certified, and none protects people.

Everything here is **our simulation**. The maker's drive program, with our patches, was executed inside it. No motor, gear, brake or drive was touched. Written 2026-12-23.

## Words

- **Drive:** the board that runs the motor, here a moteus x1. **Flange:** the torque sensor between gear and arm.
- **Play:** how far the output moves before the gear teeth touch. 17 mrad is 1 degree.
- **Torque per ampere:** how much the motor pushes for each ampere.
- **Locked prediction:** [ten numbers for this joint](VIRTUALJOINT.md#a-prediction-locked-before-anything-is-bought), written down with a checksum before anything is bought.
- **Healthy machine:** a simulated joint with ordinary spread between parts and nothing wrong.

## The day, in order

<!-- plan -->
| | Step | Moves? | Must have passed | Shows |
|---:|---|---|---|---|
| 0 | Read only: does everything answer? | no | - | answers, supply, both angle sensors, flange at zero |
| 1 | Currents against the closed brake | **yes** | 0 | resistance |
| 2 | First move, 7 degrees each way | **yes** | 1 | direction, gear ratio, brake opens |
| 3 | Slow strokes, up to 70 degrees from hanging | **yes** | 2 | friction, play, stiffness, arm weight, magnets |
| 4 | How hard does the brake hold? | **yes** | 3 | brake torque, up to about 4 N.m |
| 5 | Quick strokes | **yes** | 3, 4 | rotor inertia, supply under load |
| 6 | Brake closed while turning, twice | **yes** | 4, 5 | brake delay |
| 7 | The readings of the locked prediction | **yes** | 6 | compare with the prediction that was locked before buying |
<!-- end plan -->

- **Steps 1 to 6 are done with the arm hanging,** where letting go cannot drop it. Only step 7 lifts it, and only if nothing before said stop.
- **24 V for steps 0 to 6.** The values do not depend on the voltage.
- **Connect the clamp before step 3.** A clamp is a resistor that burns returned energy, and a bench supply takes none back. One 70 degree stroke down returns up to 11 J. By hand, 1.9 J already lift the capacitors from 24 to 46 V.
- **Weigh the arm first.** Weight times the distance to its balance point is a torque you know. It later tells which instrument is wrong, the flange or the drive.
- **On real hardware the kit stops after step 6.** Step 7 needs the stop board, which is not built. In the rehearsal the simulated board did its part. The judging program is ready for readings taken by hand.
- **Each step has its own limits** for angle, speed, torque and voltage. Past one, the program closes the brake, lets the motor damp for 60 ms and switches it off.
- **Nothing moves without a typed sentence for each step.** Without it the program only prints the plan. A test checks that.

The full "must be true before" list: `python3 -B -m independent.commercial.studies.benchday.steps`

## Which messages it uses

Only ordinary ones: the maker's position order, stop, and one question for mode, position, speed, currents, power, voltage and fault. Besides those it needs the joint angle sensor, the flange and a switch for the brake coil.

**One plain reading, the drive's power (register 0x007), gives both winding resistance and torque per ampere.** At rest all the power is heat. While turning, the rest of it is motion.

**Inductance is not measured.** Our try from the running voltages read [1.6 to 2.4 times the true value](../../../independent/commercial/studies/benchday/results/inductance.json) on nine of nine machines, and we did not find out why. So the kit does not state it. Use the maker's own set-up tool.

An earlier program sets up [small joints from the motor side alone](../COMMISSIONING.md). This kit is for the heavy joint, which has a brake and a flange.

## Pass marks, written beforehand

<!-- marks -->
| Part | Passes at | Because |
|---|---|---|
| Winding resistance | 0.025 to 0.0375 ohm | 24 mohm on the data sheet at 25 C, copper +0.39 %/K up to 110 C, plus our 3.1 mohm for transistors and leads (joint/outside/data.py), 5 % for the method |
| Torque per ampere | 0.0755 to 0.0865 N.m/A | 0.083 on the data sheet, down 5 % at 110 C, 3 % spread allowed: estimate |
| Gear ratio | 14.4 to 15.6  | two stages 3:1 and 5:1; the next possible ratios are 12 and 16 |
| Play | up to 0.032 rad | 2 to 30 mrad assumed when the prediction was made |
| Gear stiffness | 700 to 2700 N.m/rad | half to one and a half of 1614 assumed, 10 % for the method |
| Fixed gear friction | 0.2 to 1 N.m at the joint | half to one and a half of the estimate, 0.1 for the method |
| Friction that grows with load | 0.04 to 0.2 share of the torque | half to one and a half of the estimate |
| Rotor inertia | 0.00043 to 0.00088 kg m2 | 0.25 to 0.43 x mass x radius^2, 10 % for the method |
| Flange against motor torque | 0.93 to 1.07 motor torque through the gear / flange torque | flange 0.5 %, this method up to 3 % on development machines |
| Brake torque | at least 3.6 N.m at the motor | maker: 4 N.m, 10 % less when warm (B.8981.EN p. 15) |
| Brake delay | 12 to 33 ms until 2 N.m | maker's times with a 68 V clamp: 24.3 to 31.9 ms to 90 % (studies/stopspec/circuits.json) |
<!-- end marks -->

A value passes only if its whole range is inside. If the range straddles a mark, the answer is "cannot tell". More limits, for supply jumps, slipping and poor fits, are in [marks.json](../../../independent/commercial/studies/benchday/marks.json).

## What would overturn the advice to buy

<!-- overturn -->
| If the bench shows | Then |
|---|---|
| Robot computer silent and the drive's outputs still on after 25 ms (it was told to wait 20 ms at most) | ADVICE OVERTURNED until explained: the drive does not let go by itself, and only the stop board covered for it. Check that our permission patch and its setting are loaded; if they are, buy no more of these |
| Two or more of the six readings end in a drive error although every part passed | ADVICE OVERTURNED for this joint: the bought drive does not do the job. Compare another drive on the same bench before a custom one |
| Drive and flange disagree by more than 7 % although the flange weighs the arm right within 6 %, and magnets and ratio pass | ADVICE OVERTURNED until explained: torque from this drive cannot be trusted. Swap in a second drive of the same type first: one bad board is not a bad design |
| More than 25 mm behind the plan although every part passed | ADVICE IN DOUBT: control loop or simulation is wrong. Buy nothing more until a second drive was tried on the same bench |
<!-- end overturn -->

**A bad brake, gear, magnet, flange or supply does not.** Change that part. A custom drive would have the same brake, gear and motor.

## The blind rehearsal

A separate program drew each machine and sealed it with a checksum. The kit ran in another process and got only what a bench shows. Rules were set on development and selection machines and then [frozen with checksums](../../../independent/commercial/studies/benchday/results/frozen.json).

**We needed two rounds.** The first 95 new machines showed real mistakes:

<!-- first -->
| In the first 95 | Machines |
|---|---:|
| Trouble passed unnoticed | 1 |
| Trouble answered with "cannot tell" | 1 |
| Trouble stopped with the wrong suspect | 3 |
| Arm lifted although a part was bad | 2 |
| A value outside its stated range | 2 |
| Healthy, but "cannot tell" | 8 |
<!-- end first -->

The worst: a brake so slow that it never gripped while we watched gave "cannot tell", and the kit then lifted the arm. Now nothing is lifted before ratio, magnets, torque agreement, brake torque and brake delay were each measured and passed. We changed the rules, froze them again and drew 95 **other** machines. Only these count:

<!-- kinds -->
| Hidden trouble | Machines | Stopped, right suspect named | Stopped, wrong suspect | "Cannot tell" | Passed: missed |
|---|---:|---:|---:|---:|---:|
| Bent flange | 5 | 5 | 0 | 0 | 0 |
| Loose magnet | 5 | 5 | 0 | 0 | 0 |
| Noisy supply | 5 | 5 | 0 | 0 | 0 |
| Other form | 5 | 5 | 0 | 0 | 0 |
| Slipping coupling | 5 | 5 | 0 | 0 | 0 |
| Slow brake | 5 | 5 | 0 | 0 | 0 |
| Swapped lead | 5 | 5 | 0 | 0 | 0 |
| Weak brake | 5 | 5 | 0 | 0 | 0 |
| Weak magnets | 5 | 5 | 0 | 0 | 0 |
| Wide play | 5 | 5 | 0 | 0 | 0 |
| Wrong gear | 5 | 5 | 0 | 0 | 0 |
| Drive ignores silence * | 5 | 5 | 0 | 0 | 0 |
| Drive misreads its current * | 5 | 5 | 0 | 0 | 0 |

\* Here "right" means that the kit said the advice to buy is overturned.
<!-- end kinds -->

<!-- counts -->
- **Healthy machines: 30.** Passed 21, "cannot tell" 9, stopped for nothing 0. Not passed: 9 of 30. The true share may be 16.6 to 47 %.
- **Trouble that passed unnoticed:** 0 of 65. The true share may be 0.0 to 5 %.
- **Machines with at least one value outside its stated range:** 2 of 95. The true share may be 0.4 to 6 %. Among the healthy ones 2 of 30. The true share may be 1.2 to 20 %.
- **Arm lifted in step 7 although a part was bad:** 0 of 55. The true share may be 0.0 to 5 %.
- **Advice to buy overturned although the drive was good:** 0 of 85. The true share may be 0.0 to 3 %.
<!-- end counts -->

- **Why "cannot tell" on healthy joints:** friction, winding resistance or stiffness lay so close to a pass mark that the range straddled it. Repeat the step, or accept that part knowingly.
- **The share limits are exact 95 % limits, one side each, and count machines.**
- **Couplings were lucky this time.** The weakest link of the first round, one that gives way at 36 N·m, passed the hanging steps. In the second round the strongest hidden one gave way at 31 N·m. So that blind spot is still there.

## How good are the values?

<!-- values -->
| Value | Machines | Middle error | Worst error | Typical stated range | Truth outside the range |
|---|---:|---:|---:|---:|---:|
| Winding resistance | 84 | 3.2 % | 19.6 % | ±6.5 % | 0 |
| Torque per ampere | 77 | 0.6 % | 2.3 % | ±2.2 % | 0 |
| Rotor inertia | 62 | 1.8 % | 4.6 % | ±10.0 % | 0 |
| Fixed gear friction | 56 | 4.0 % | 19.3 % | ±20.1 % | 0 |
| Friction that grows with load | 56 | 3.8 % | 11.4 % | ±18.4 % | 0 |
| Play | 62 | 1.9 % | 2.8 % | ±9.4 % | 0 |
| Gear stiffness | 57 | 0.8 % | 7.1 % | ±14.0 % | 0 |
| Brake torque, where it slipped | 5 | 1.6 % | 18.5 % | ±5.0 % | 0 |
| Brake torque it held (a lower limit) | 67 | - | - | ±5.0 % | 2 |
| Arm weight torque | 71 | 0.6 % | 1.5 % | ±1.5 % | 0 |
| Arm inertia | 71 | 0.6 % | 1.5 % | ±5.0 % | 0 |
| Brake delay | 59 | 0.2 % | 1.7 % | ±5.8 % | 0 |
| Gear ratio | 87 | 0.7 % | 21.8 % | ±1.5 % | 0 |
| Flange against motor torque | 66 | 0.9 % | 2.6 % | ±3.0 % | 0 |
<!-- end values -->

- **Errors are against the hidden truth.** "Stated range" is meant to hold 95 times in 100.
- **The large worst errors came with large stated ranges:** a slipping coupling made the gear ratio read far off, and the kit said so.
- **The two wrong values are "the brake held at least this much".** They were 6 and 7 % too high on healthy joints, where 5 % is stated. Read that value as ±8 %. We did not change the rule after scoring.
- **Winding resistance reads about 3 % low,** because the transistors' switching pause takes a little less at small current.

## Against the locked prediction

<!-- locked -->
| Reading | Locked range | Inside, of 30 healthy joints |
|---|---:|---:|
| Holding current, A | 10.84 to 12.94 | 25 |
| Furthest behind the plan, mm | 2.61 to 12.73 | 29 |
| Planned stop, mm | 57.8 to 71.05 | 30 |
| Silent computer: drive lets go, ms | 18.5 to 18.5 | 30 |
| Silent computer: hand moves, mm | 115.22 to 147.66 | 29 |
| Highest voltage, V | 40.42 to 41.12 | 30 |
<!-- end locked -->

- **This is no test of the prediction.** The same simulation made both, so most readings should fall inside.
- **One reading outside:** repeat it. That happened on 5 of 30 healthy joints. **Two or more:** an estimate or the simulation is wrong. That happened on 1 of 30, so it is not proof either.
- **The holding current is the reading that strays most.** Its locked range came from only 40 machines.

## What the rehearsal changed

Each became a small test before or with its fix.

| Found | Now |
|---|---|
| The drive ignored a silent robot computer, our stop board stopped the joint after 52 ms, and the kit said "the advice stands" | The drive alone must let go within 25 ms |
| With a bent flange or an unusual gear the kit still stated arm weight, play and friction, wrongly | Values that rest on an instrument or model just found wrong are not stated |
| In wide play the arm swung into the teeth and knocked a good brake loose. The kit called the brake weak | A knock is recognised. The kit states what the brake held before |
| Weak magnets pushed too little to test the brake, and the kit called the brake weak | "Cannot tell" |
| The drive divides by a smoothed supply reading, so its power was off by some percent while the supply climbed | Corrected from the raw reading, register 0x00d |
| Flange and drive disagreed, and the kit could not say which was wrong | The weighed arm decides |
| *First 95:* a very slow brake gave "cannot tell", and the arm was lifted | "Not gripped after so many ms" is a finding. No lifting on "cannot tell" |
| *First 95:* the brake test pushed before a slow brake had closed, and read 0 N·m | It waits 0.4 s |
| *First 95:* a brake of 1 N·m was blamed on the wiring | A shaft that turns in step 1 means a weak brake |

## Run it

From the repository root:

    python3 -B -m independent.commercial.studies.benchday.steps                    # the plan, sends nothing
    python3 -B -m independent.commercial.studies.benchday.build                    # once, one to two minutes
    independent/commercial/studies/benchday/lane.sh development 6000 healthy 'weak brake'      # rehearse on two machines
    python3 -B -m independent.commercial.studies.benchday.report independent/commercial/build/benchday/development/6000

The confirmation again: `batch.sh confirmation independent/commercial/studies/benchday/confirmation.txt`, then `score confirmation` and `report`.

The link to a real drive is [hardware.py](../../../independent/commercial/studies/benchday/hardware.py). **It has never met a drive.** A test sends its orders to a made-up drive and reads the answers with the maker's own library. It also needs two small functions from you: one that switches the brake coil, one that reads the two sensors.

## What this does not show

- **That the coupling holds a brake stop.** The day loads it to the "highest flange torque seen" that the kit prints. A planned stop can put [84 N·m](../../../independent/commercial/joint/outside/PARTS.md) on it. In the first round a coupling that gave way at 36 N·m passed steps 0 to 6. Only step 7 showed it, by a stop that was too long.
- **Real hardware.** The hidden machines come from the same kind of model as the fits, except the "other form" ones. The small errors above are therefore a best case.
- **A final virtual joint.** It was still under review when these machines ran. The checksums of its files are in [the result](../../../independent/commercial/studies/benchday/results/confirmation.json), so the run can be repeated and compared.
- **Trouble we did not think of.** We chose the thirteen kinds and their sizes. Two troubles at once were not played.
- **That a pass means safe.** A pass says that the parts match their labels within the marks, on this one joint, on one day.
- **The stop board, precharge, heat or long running.** The day lasts seconds of motion. The winding does not get hot.
- **Three of the ten locked numbers.** They need a frozen drive program, and no ordinary message can freeze it.
- **Whether a real supply, 1 ms message timing and two sensors behave like ours.** Step 0 shows some of it.
