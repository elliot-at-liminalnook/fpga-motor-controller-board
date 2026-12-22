# HEADLINE

LEAD

**Nobody may be under or within reach of a powered or raised joint, at any step. That includes you.** Before a hand goes in: arm hanging, supply off, and the meter reads close to 0 V. No stop described here is certified, and none protects people.

Everything here is **our simulation**. The maker's drive program, with our patches, was executed inside it. No motor, gear, brake or drive was touched. Written 2026-12-22.

## Words

- **Drive:** the board that runs the motor, here a moteus x1. **Flange:** the torque sensor between gear and arm.
- **Play:** how far the output moves before the gear teeth touch. 17 mrad is 1 degree.
- **Torque per ampere** (kt): how much the motor pushes for each ampere.
- **Locked prediction:** [nine readings of this joint](VIRTUALJOINT.md#a-prediction-locked-before-anything-is-bought), written down with a checksum before anything is bought.
- **Healthy machine:** a simulated joint with ordinary spread between parts and nothing wrong.

## The day, in order

<!-- plan -->

<!-- end plan -->

- **Steps 1 to 6 are done with the arm hanging,** where letting go cannot drop it. Only step 7 lifts it, and only if nothing before said stop.
- **24 V for steps 0 to 6.** The values do not depend on the voltage.
- **Connect the clamp before step 3.** A clamp is a resistor that burns returned energy, and a bench supply takes none back. One 70 degree stroke down returns up to 11 J. By hand, 1.9 J already lift the capacitors from 24 to 46 V.
- **Each step has its own limits** for angle, speed, torque and voltage. Past one, the program closes the brake, lets the motor damp for 60 ms and switches it off.
- **Nothing moves without a typed sentence for each step.** Without it the program only prints the plan. A test checks that.

The full "must be true before" list: `python3 -B -m independent.commercial.studies.benchday.steps`

## Which messages it uses

Only ordinary ones: the maker's position order, stop, and one question for mode, position, speed, currents, power, voltage and fault. Besides those it needs the joint angle sensor, the flange and a switch for the brake coil.

**One plain reading, the drive's power (register 0x007), gives both winding resistance and torque per ampere.** At rest all the power is heat. While turning, the rest of it is motion.

**Inductance is not measured.** Our try from the running voltages read about twice the true value, so we took it out. Use the maker's own set-up tool.

## Pass marks, written beforehand

<!-- marks -->

<!-- end marks -->

A value passes only if its whole range is inside. If the range straddles a mark, the answer is "cannot tell". More limits, for supply jumps, slipping and poor fits, are in [marks.json](../../../independent/commercial/studies/benchday/marks.json).

## What would overturn the advice to buy

<!-- overturn -->

<!-- end overturn -->

**A bad brake, gear, magnet, flange or supply does not.** Change that part. A custom drive would have the same brake, gear and motor.

## The blind rehearsal

A separate program drew each machine and sealed it with a checksum. The kit got only what a bench shows, through another process. Limits were set on development machines. The machines below were new, and were run once.

<!-- kinds -->

<!-- end kinds -->

COUNTS

## How good are the values?

<!-- values -->

<!-- end values -->

VALUENOTES

## Against the locked prediction

<!-- locked -->

<!-- end locked -->

LOCKNOTES

## What the rehearsal changed

CHANGES

## Run it

From the repository root:

    python3 -B -m independent.commercial.studies.benchday.steps                    # the plan, sends nothing
    python3 -B -m independent.commercial.studies.benchday.build                    # once, about a minute
    independent/commercial/studies/benchday/lane.sh development 6000 healthy 'weak brake'      # rehearse on two machines
    python3 -B -m independent.commercial.studies.benchday.judge independent/commercial/build/benchday/development/6000

The link to a real drive is [hardware.py](../../../independent/commercial/studies/benchday/hardware.py). **It has never met a drive.** It also needs two small functions from you: one that switches the brake coil, one that reads the two sensors.

## What this does not show

NOTSHOWN
