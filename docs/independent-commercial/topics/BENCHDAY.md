# The bench-day kit names big faults well. It cannot see a coupling too weak for a brake stop

The kit is a list of steps, a program that plays them on the drive, and a judge that turns the recordings into values, a verdict, and a yes or no on the advice to buy. We tried it blind on a virtual joint with hidden faults. This is the third round, on 140 new machines and the finished virtual joint.

- **Large faults, far outside the pass marks: 64 of 65 were named** among at most three suspects. One unusual gear passed, and its arm was lifted.
- **Small faults, just outside the healthy range: 8 of 45 passed.** Five of those were couplings that give way at 52 to 66 N·m. A planned stop can load the coupling with 84.
- **So prove the coupling to 84 N·m by other means before the arm is ever lifted.** The kit prints how far it has been loaded.
- **Healthy joints: 29 of 30 passed, 1 got "cannot tell", none was stopped.**
- **The advice to buy was overturned on all 10 drives that were badly wrong,** and on none of the 125 joints with a good drive.
- **It has never met real hardware,** and there it cannot yet say "the advice stands". The last step needs a stop board that is not built.

**Nobody may be under or within reach of a powered or raised joint, at any step. That includes you.** Before a hand goes in: arm hanging, supply off, and the meter reads close to 0 V. No stop described here is certified, and none protects people.

Everything here is **our simulation**. The maker's drive program, with our patches, was executed inside it. No motor, gear, brake or drive was touched. Written 2026-12-23, corrected after review the same day ([list](#what-the-review-changed)).

## Words

- **Drive:** the board that runs the motor, here a moteus x1. **Flange:** the torque sensor between gear and arm.
- **Play:** how far the output moves before the gear teeth touch. 17 mrad is 1 degree.
- **Torque per ampere:** how much the motor pushes for each ampere.
- **Weighed arm:** weight times the distance to its balance point, from a scale and a ruler. It is a torque you know without any electronics.
- **Locked prediction:** [ten numbers for this joint](VIRTUALJOINT.md#a-prediction-locked-before-anything-is-bought), written down with a checksum before anything is bought.
- **Healthy machine:** a simulated joint with ordinary spread between parts and nothing wrong.
- **Pass mark:** the limits a measured value must lie within. All were written before the machines were drawn.

## The day, in order

<!-- plan -->
| | Step | Moves? | Must have passed | Shows |
|---:|---|---|---|---|
| 0 | Read only: does everything answer? | no | - | answers, supply, both angle sensors, flange at zero |
| 1 | Currents against the closed brake | **yes** | 0 | resistance |
| 2 | Robot computer silent for 25 ms, brake closed | **yes** | 1 | does the drive let go by itself? |
| 3 | First move, 7 degrees each way | **yes** | 2 | direction, gear ratio, brake opens |
| 4 | How hard does the brake hold? | **yes** | 3 | brake torque, up to about 4 N.m |
| 5 | Brake closed while turning slowly, within 17 degrees of hanging, twice | **yes** | 4 | brake delay, before the arm is raised |
| 6 | Slow strokes: the arm is RAISED up to 70 degrees | **yes** | 2, 5 | friction, play, stiffness, arm weight, magnets |
| 7 | Quick strokes, up to 52 degrees | **yes** | 6 | rotor inertia, supply under load |
| 8 | Brake closed while turning at 3 rad/s, twice | **yes** | 7 | brake delay |
| 9 | The readings of the locked prediction | **yes** | 8 | compare with the prediction that was locked before buying |
<!-- end plan -->

- **Steps 6, 7 and 8 raise the arm,** up to 70 degrees from hanging. If the drive lets go there and the brake fails, the arm swings back. By hand that is 11 J, or up to 3.4 m/s at the hand.
- **So the brake is tested first.** Its torque, its delay and the drive's answer to silence are all measured within 17 degrees of hanging. If one is clearly bad, the arm is never raised. In our first order of steps it was.
- **Step 9 lifts the arm to level and holds it there.** It needs every step before it finished, and seven parts not just "not bad" but passed: gear ratio, magnets, both torque instruments and their agreement, brake torque and brake delay.
- **24 V for steps 0 to 8.** The values do not depend on the voltage.
- **Connect the clamp before step 5.** A clamp is a resistor that burns returned energy, and a bench supply takes none back. One 70 degree stroke down returns up to 11 J. By hand, 1.9 J already lift the capacitors from 24 to 46 V.
- **Weigh the arm first.** The kit does not start without that number and its error. It tells later which instrument is wrong, the flange or the drive.
- **Each step has its own limits** for angle, speed, torque and voltage. Past one, the program closes the brake, lets the motor damp for 60 ms and switches it off. **A sensor that goes dead or freezes ends the step too:** after 8 ms without a fresh number, or 0.1 s if the flange repeats one value.
- **Nothing moves without a typed sentence for each step.** Without it the program only prints the plan. A test checks that.

The full "must be true before" list: `python3 -B -m independent.commercial.studies.benchday.steps`

## What works on real hardware today

| | State |
|---|---|
| Steps 0 to 8 | Written, tried only against a made-up drive that speaks the maker's messages |
| Recordings | Saved after every step, also after one that breaks down |
| Verdict | One command turns the folder into words, at any point of the day |
| Step 9 | **Refused.** It needs the stop board and its recorder, which are not built |

**So on hardware the kit cannot yet say "the advice to buy stands".** Of its four rules for overturning the advice, two can fire today (table below).

You must bring two small functions: one that switches the brake coil, one that reads the two sensors **with the time each reading was taken**. A time made up at the call would hide a dead sensor.

**Only ordinary messages are used:** the maker's position order, stop, and one question for mode, position, speed, currents, power, voltage and fault. One plain reading, the drive's power (register 0x007), gives both winding resistance and torque per ampere. At rest all the power is heat. While turning, the rest of it is motion.

**Inductance is not measured.** Our try from the running voltages read [1.6 to 2.4 times the true value](../../../independent/commercial/studies/benchday/results/inductance.json) on 18 of 18 machines, and we did not find out why. Use the maker's own set-up tool.

An earlier program sets up [small joints from the motor side alone](../COMMISSIONING.md). This kit is for the heavy joint, which has a brake and a flange.

## Pass marks, written beforehand

<!-- marks -->
| Part | Passes at | Because |
|---|---|---|
| Winding resistance | 0.0235 to 0.038 ohm | 24 mohm on the data sheet at 25 C, copper +0.39 %/K from 20 to 110 C, plus our 3.1 mohm for transistors and leads (joint/outside/data.py): 26.6 to 35.1 mohm. The method reads 3 % low and is good to 7.5 % |
| Torque per ampere | 0.0755 to 0.0865 N.m/A | 0.083 on the data sheet, down 5 % at 110 C, 3 % spread allowed: estimate |
| Gear ratio | 14.4 to 15.6  | two stages 3:1 and 5:1; the next possible ratios are 12 and 16 |
| Play | up to 0.032 rad | 2 to 30 mrad assumed when the prediction was made |
| Gear stiffness | 650 to 2900 N.m/rad | half to one and a half of 1614 assumed, 15 to 20 % for the method |
| Fixed gear friction | 0.17 to 1.05 N.m at the joint | half to one and a half of the estimate, 0.13 for the method |
| Friction that grows with load | 0.03 to 0.21 share of the torque | half to one and a half of the estimate, 0.03 for the method |
| Rotor inertia | 0.0004 to 0.00092 kg m2 | 0.25 to 0.43 x mass x radius^2 plus brake rotor and gear input: 4.8 to 8.0 e-4. 15 % for the method |
| Motor torque against flange | 0.93 to 1.07 motor torque through the gear / flange torque | flange 0.5 %, this method up to 3 % on development machines. Says THAT the two instruments disagree |
| Drive's torque against the weighed arm | 0.93 to 1.07 motor torque by the drive's current / weighed arm | 3.7 % for the method and the scale together |
| Flange against the weighed arm | 0.94 to 1.06 flange / weighed arm | flange 0.5 %, 2.1 % for the method and the scale together |
| Brake torque | at least 3.6 N.m at the motor | maker: 4 N.m up to 60 C and 10 % less up to 80 C, "very likely" but not guaranteed (B.8981.EN p. 15, notes 2 and 3). A hotter brake is weaker still: 20 % up to 100 C, 30 % up to 120 C. The pass holds for the temperature of the day |
| Brake delay | 18.6 to 30.2 ms until 2 N.m | 24.3 to 31.9 ms to 90 % with a 68 V clamp (studies/stopspec/circuits.json) is 20.1 to 28.8 ms to 2 N.m, for brakes of 3.6 to 7 N.m (joint/outside/brake.py); 1.5 ms for the method |
<!-- end marks -->

- **A value passes only if its whole range is inside.** If the range straddles a mark, the answer is "cannot tell".
- **The marks are our guesses about healthy parts plus the error of the method.** Our healthy machines are drawn from the same guesses. So "healthy joints were not stopped" tests the fits, not the marks. Nobody has published friction, play or stiffness of this gear, and a good real one may fail.
- **After the second round we moved five marks outwards,** by the error of the method: resistance, stiffness, both frictions and rotor inertia. Healthy parts at the end of their range had failed through that error alone. The brake delay mark moved the other way, from 33 to 30.2 ms.
- **A brake is weaker when hot.** The maker takes off 10 % above 60 °C, 20 % above 80 and 30 % above 100, and says the rated torque is very likely but not guaranteed (B.8981.EN p. 15). The pass holds for the temperature of the day, so write it down. To hold 3.6 N·m at 110 °C this brake would need 5.1 N·m cold.

More limits, for supply jumps, slipping and poor fits, are in [marks.json](../../../independent/commercial/studies/benchday/marks.json).

## What would overturn the advice to buy

<!-- overturn -->
| If the bench shows | Then | Can this kit find it on hardware today? |
|---|---|---|
| Robot computer silent and the drive still works after 25 ms (it was told to wait 20 ms at most) | ADVICE OVERTURNED until explained: the drive does not let go by itself. Check that our permission patch and its setting are loaded; if they are, buy no more of these | Yes, from step 2 |
| Two or more of the six readings end in a drive error although every part passed | ADVICE OVERTURNED for this joint: the bought drive does not do the job. Compare another drive on the same bench before a custom one | No: needs step 9 |
| The torque that the drive's current stands for is more than 7 % off the weighed arm, beyond the error of both, although the flange weighs the arm right, and magnets and ratio pass | ADVICE OVERTURNED until explained: torque from this drive cannot be trusted. Swap in a second drive of the same type first: one bad board is not a bad design | Yes, after step 6 |
| More than 25 mm behind the plan although every part passed | ADVICE IN DOUBT: control loop or simulation is wrong. Buy nothing more until a second drive was tried on the same bench | No: needs step 9 |
<!-- end overturn -->

**A bad brake, gear, magnet, flange or supply does not.** Change that part. A custom drive would have the same brake, gear and motor.

**Which instrument is wrong?** The flange is compared with the weighed arm, and so is the torque that the drive's current stands for. If both are off by the same amount, the arm was weighed wrong. By a draw of 200,000 made-up cases with 0.75 % scatter of the scale, fewer than 1 in 1,000 blame the wrong one. That assumes the errors we gave the instruments.

## The blind rehearsal

One program drew all machines and sealed them with checksums, in one go with the [checksums of the rules](../../../independent/commercial/studies/benchday/results/frozen.json). The kit then ran in processes that got only a number. A third program scored.

**This is the third set.** Each earlier set showed mistakes, so we changed rules, froze them again and drew **other** machines:

<!-- rounds -->
| Troubles far outside the healthy range | First 95 | Second 95 | Third, counts now |
|---|---:|---:|---:|
| Trouble passed unnoticed | 1 of 65 | 0 of 65 | 1 of 65 |
| Trouble answered with "cannot tell" | 1 of 65 | 0 of 65 | 0 of 65 |
| Trouble stopped with the wrong suspect | 3 of 65 | 0 of 65 | 0 of 65 |
| Arm lifted to level although a part was bad | 7 of 65 | 5 of 65 | 1 of 65 |
| Healthy, but stopped | 0 of 30 | 0 of 30 | 0 of 30 |
| Healthy, but "cannot tell" | 8 of 30 | 9 of 30 | 1 of 30 |
| A value outside its stated range | 2 of 95 | 2 of 95 | 6 of 95 |
<!-- end rounds -->

The first set showed an arm lifted on a brake that never gripped in time. In the second, all five drives that ignore silence were lifted, because silence was first tried with the arm up. Our page had left those five out of its count, and a reviewer found it. In the third, the one that passed is an unusual gear only slightly outside the form our fit knows.

### Troubles far outside the healthy range

<!-- kinds -->
| Hidden trouble | Machines | Stopped, right suspect named | Stopped, wrong suspect | "Cannot tell" | Passed: missed |
|---|---:|---:|---:|---:|---:|
| Bent flange | 5 | 5 | 0 | 0 | 0 |
| Loose magnet | 5 | 5 | 0 | 0 | 0 |
| Noisy supply | 5 | 5 | 0 | 0 | 0 |
| Other form | 5 | 4 | 0 | 0 | 1 |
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
- **Healthy machines: 30.** Passed 29, "cannot tell" 1, stopped for nothing 0. Not passed: 1 of 30. The true share may be 0.2 to 15 %.
- **Large trouble that passed unnoticed:** 1 of 65. The true share may be 0.1 to 7 %. That holds for this mix of kinds and sizes only.
- **Machines with at least one value outside its stated range:** 10 of 140. The true share may be 3.9 to 12 %. Among the healthy ones 2 of 30. The true share may be 1.2 to 20 %.
- **Arm lifted to level although a part was bad:** 1 of 65. The true share may be 0.1 to 7 %.
- **Brakes under a lifted arm, 40 machines, large and slight troubles included:** the weakest held 3.8 N·m, the slowest reached 2 N·m after 28.3 ms.
- **Advice to buy overturned although the drive was good:** 0 of 125. The true share may be 0.0 to 2 %.
<!-- end counts -->

The limits are exact 95 % limits, one side each, and count machines. **Five machines of a kind say little about that kind:** none missed in five still allows 45 %.

### Troubles just outside the healthy range

Here a judge finds it hard. "Cannot tell" is a good answer: the arm stays down.

<!-- slight -->
| Trouble, drawn from | Machines | Named | "Cannot tell" | Wrong suspect | Passed | Arm lifted | Sizes that passed |
|---|---:|---:|---:|---:|---:|---:|---|
| Bent flange: 3 to 12 % off | 5 | 2 | 2 | 0 | 1 | 1 | 3 |
| Drive misreads: 3 to 12 % off | 5 | 3 | 2 | 0 | 0 | 0 | - |
| Loose magnet: slips 2.0 to 10.0 mrad | 5 | 5 | 0 | 0 | 0 | 0 | - |
| Noisy supply: jumps by 50 to 250 W | 5 | 5 | 0 | 0 | 0 | 0 | - |
| Slipping coupling: gives way at 40 to 70 N·m | 5 | 0 | 0 | 0 | 5 | 5 | 52, 55, 60, 60, 66 |
| Slow brake: 32 to 45 ms to 90 % | 5 | 4 | 0 | 0 | 1 | 1 | 34 |
| Weak brake: holds 2.9 to 3.6 N·m | 5 | 3 | 0 | 2 | 0 | 0 | - |
| Weak magnets: 3 to 12 % weak | 5 | 4 | 1 | 0 | 0 | 0 | - |
| Wide play: 30 to 45 mrad | 5 | 2 | 2 | 0 | 1 | 3 | 30 |
<!-- end slight -->

- **Couplings: 5 of 5 missed, 5 of 5 lifted.** The hanging steps loaded healthy joints to between 31 and 55 N·m only. No rule in this kit can see what gives way above that.
- **Two brakes, 2.9 and 3.2 N·m, ended the day in step 4 as they should,** but the suspects named magnet, coupling and gear. The cause is a range we widened just before the rules were frozen. The printed verdict now says "suspect the brake first". The rule itself is unchanged and still open.
- **The slow brake that passed** needs 34 ms to 90 %, but it is a strong one. It reached 2 N·m after 28.3 ms, as a healthy brake does.
- **Three joints with 30 to 34 mrad of play were lifted.** Play is not among the seven parts that must pass.
- **A drive that misreads by up to 12 % overturned the advice only once in five.** The other four got "cannot tell", or drive and flange were both named. None was lifted.

## How good are the values?

<!-- values -->
| Value | Machines | Middle error | Worst error | Typical stated range | Truth outside the range |
|---|---:|---:|---:|---:|---:|
| Winding resistance | 120 | 3.3 % | 54.3 % | ±7.0 % | 1 |
| Torque per ampere | 94 | 0.4 % | 1.8 % | ±1.7 % | 1 |
| Rotor inertia | 75 | 2.8 % | 5.1 % | ±10.6 % | 0 |
| Fixed gear friction | 62 | 5.0 % | 11.3 % | ±23.9 % | 0 |
| Friction that grows with load | 62 | 2.7 % | 8.1 % | ±21.4 % | 0 |
| Play | 79 | 1.9 % | 3.8 % | ±9.0 % | 0 |
| Gear stiffness | 70 | 1.0 % | 2.9 % | ±15.2 % | 0 |
| Brake torque, where it slipped | 13 | 2.3 % | 14.2 % | ±11.0 % | 1 |
| Brake torque it held (a lower limit) | 92 | - | - | ±8.7 % | 0 |
| Arm weight torque | 85 | 0.6 % | 2.2 % | ±2.4 % | 0 |
| Arm inertia | 85 | 0.6 % | 2.2 % | ±5.8 % | 0 |
| Brake delay | 99 | 0.3 % | 5.5 % | ±6.4 % | 2 |
| Gear ratio | 128 | 0.6 % | 1.4 % | ±1.5 % | 0 |
| Motor torque against flange | 82 | 0.6 % | 1.6 % | ±2.6 % | 0 |
| Drive's torque against the weighed arm | 94 | 0.6 % | 2.0 % | ±3.4 % | 0 |
| Flange against the weighed arm | 94 | 0.8 % | 2.9 % | ±2.1 % | 5 |
<!-- end values -->

- **Errors are against the hidden truth.** "Stated range" is meant to hold 95 times in 100.
- **The flange against the weighed arm missed 5 times in 94,** as a 95 % range should. Most of it is the error of the scale.
- **The worst resistance, 54 % off, came with a brake of 1.9 N·m** that let the shaft creep during the measurement. The kit stated ±33 % and stopped the day.
- **Two brake delays of about 60 ms read 3 ms long.** Both were rightly called too slow.
- **Winding resistance reads about 3 % low,** because the transistors' switching pause takes a little less at small current.

## Against the locked prediction

<!-- locked -->
| Reading | Locked range | Inside, of 29 healthy joints |
|---|---:|---:|
| Holding current, A | 10.84 to 12.94 | 25 |
| Furthest behind the plan, mm | 2.61 to 12.73 | 28 |
| Planned stop, mm | 57.8 to 71.05 | 26 |
| Silent computer: drive lets go, ms | 18.5 to 18.5 | 29 |
| Silent computer: hand moves, mm | 115.22 to 147.66 | 28 |
| Highest voltage, V | 40.42 to 41.12 | 29 |
<!-- end locked -->

- **This is no test of the prediction.** The same simulation made both, so most readings should fall inside.
- **One reading outside:** repeat it. That happened on 4 of 29 healthy joints. **Two or more:** an estimate or the simulation is wrong. That happened on 2 of 29, so it is no proof either.
- **It helped once.** The unusual gear that passed every step was caught here: two readings were outside, and the kit did not say "the advice stands".
- **The locked ranges came from only 40 machines.** A new prediction should use more.

## What the review changed

Each has a small test with a known answer.

| Found | Now |
|---|---|
| A dead sensor switched its own limit off: a comparison with "not a number" is always false. Step 0 passed with both sensors dead | Missing, unreadable or frozen readings end the step. Step 0 checks both sensors, the supply and the flange's zero |
| The brake mark, 33 ms, was a time to 90 % of the torque. The kit measures the time to 2 N·m, which comes earlier. Brakes of 35 ms passed and the arm was lifted | The mark is worked out for 2 N·m: 18.6 to 30.2 ms |
| The "weighed arm" was the number on the label. An arm 5 % off blamed the wrong instrument | You weigh it, and its error counts |
| With a drive that misreads by 8 to 10 % the kit stated wrong resistance with confidence | What rests on an instrument that has not passed is not stated |
| The arm went up before the brake and the drive's silence had been tested | Both come first, near hanging |
| A real session could not be saved or judged | Saved after every step, one command to the verdict |
| The program that ran the kit also drew the machine | Drawn and sealed before, by another program |
| 13 of 21 planted program bugs were caught by no behaviour test | 41 planted bugs, all noticed ([list](../../../independent/commercial/studies/benchday/planted.py)) |
| Our own new step order: the quick strokes began before the drive's supply reading had settled, and torque per ampere read 1.2 % low | The smoothing is carried through the whole day |
| Second round, not changed then: "the brake held at least this much" was 6 to 7 % too high on two joints | Stated with 8 % |

## Run it

From the repository root:

    python3 -B -m independent.commercial.studies.benchday.steps                    # the plan, sends nothing
    python3 -B -m independent.commercial.studies.benchday.build                    # once, one to two minutes
    printf '6000 healthy\n6001 weak brake\n' > list.txt
    python3 -B -m independent.commercial.studies.benchday.hidden development list.txt      # draws two machines
    independent/commercial/studies/benchday/lane.sh development list.txt                   # the kit works on them
    python3 -B -m independent.commercial.studies.benchday.report independent/commercial/build/benchday/development/6000

A new confirmation: write new numbers into `confirmation.txt`, move `build/benchday/confirmation` aside, then `score freeze`, `lane.sh confirmation` with that list, `score confirmation` and `report`.

The link to a real drive is [hardware.py](../../../independent/commercial/studies/benchday/hardware.py). **It has never met a drive.**

## What this does not show

- **Real hardware.** The hidden machines come from the same kind of model as the fits, except the "other form" ones. The small errors above are therefore a best case.
- **That the coupling holds a brake stop.** A planned stop can put [84 N·m](../../../independent/commercial/joint/outside/PARTS.md) on it, and the hanging steps reach 55 at most. We have not worked out a safe way to load it to 84.
- **How often faults happen.** We drew the same number of each kind. The shares above hold for that mix only.
- **Trouble we did not think of.** We chose the thirteen kinds and their sizes. Two troubles at once were not played.
- **That a pass means safe.** A pass says that the parts match their labels within the marks, on this one joint, on one day.
- **The stop board, precharge, heat or long running.** The day lasts seconds of motion. Neither winding nor brake gets hot.
- **Three of the ten locked numbers.** They need a frozen drive program, and no ordinary message can freeze it.
- **Whether a real supply, 1 ms message timing and two sensors behave like ours.** Step 0 shows some of it.
