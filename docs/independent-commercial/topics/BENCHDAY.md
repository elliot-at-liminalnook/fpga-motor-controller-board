# HEADLINE

LEAD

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

<!-- end marks -->

A value passes only if its whole range is inside. If the range straddles a mark, the answer is "cannot tell". More limits, for supply jumps, slipping and poor fits, are in [marks.json](../../../independent/commercial/studies/benchday/marks.json).

## What would overturn the advice to buy

<!-- overturn -->

<!-- end overturn -->

**A bad brake, gear, magnet, flange or supply does not.** Change that part. A custom drive would have the same brake, gear and motor.

## The blind rehearsal

A separate program drew each machine and sealed it with a checksum. The kit ran in another process and got only what a bench shows. Rules were set on development and selection machines and then [frozen with checksums](../../../independent/commercial/studies/benchday/results/frozen.json).

**We needed two rounds.** The first 95 new machines showed real mistakes:

<!-- first -->

<!-- end first -->

The worst: a brake so slow that it never gripped while we watched gave "cannot tell", and the kit then lifted the arm. Now nothing is lifted before ratio, magnets, torque agreement, brake torque and brake delay were each measured and passed. We changed the rules, froze them again and drew 95 **other** machines. Only these count:

<!-- kinds -->

<!-- end kinds -->

<!-- counts -->

<!-- end counts -->

COUNTNOTES

## How good are the values?

<!-- values -->

<!-- end values -->

VALUENOTES

## Against the locked prediction

<!-- locked -->

<!-- end locked -->

LOCKNOTES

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
- **Trouble we did not think of.** We chose the thirteen kinds and their sizes. Two troubles at once were not played.
- **That a pass means safe.** A pass says that the parts match their labels within the marks, on this one joint, on one day.
- **The stop board, precharge, heat or long running.** The day lasts seconds of motion. The winding does not get hot.
- **Three of the ten locked numbers.** They need a frozen drive program, and no ordinary message can freeze it.
- **Whether a real supply, 1 ms message timing and two sensors behave like ours.** Step 0 shows some of it.
