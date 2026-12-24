# Queue: the 15 best experiments

**Start with the corner machines: eight short runs, no repair to old code needed, and they can change the shaft, the torque sensor and the bench's top speed. Then settle the small guard. On the bench, the reset wire comes first.**

*2026-12-23, third edition, corrected by a critic. None of these was run. "By hand" is what we expect. All project numbers are simulation or estimates. Jobs whose answer was already known have left the list ([what was dropped](#what-left-the-list)).*

**How it is ranked.** Chance of changing a decision, divided by computing time. The chances are judgement. Stored joint tables took about 0.5 to 4 s a run ([win 9](guide/apply/win-09.md)), so most joint jobs should take minutes. Whole-robot runs were not timed. Bench tests use no computing and have their own list. For most jobs the repairs take far longer than the runs.

**Words.** *Reset:* a wire that holds the drive's processor off. *Branch:* the drives behind one supply switch. *Small guard:* a stop board with timers but no processor. *Grip time:* from switching the brake off to 90% of its torque. *mrad:* a thousandth of a radian. "F" numbers are repairs in the [joint repair list](code-joint/FIXLIST.md); read [its corrections](code-joint/FIXLIST-REVIEW.md) before coding.

## Repair checks to do first

These are not experiments. Their answers are known, and each only proves that a repair works. **Run each check on the unrepaired code first. It must fail there.**

| Check | Known answer | Needed by |
|---|---|---|
| Planned stop with the slowing torque sent (F3), 10 runs | About 48 mm instead of 62.9; accept 8 to 23 mm shorter | Jobs 4, 5, 6 |
| Stop-board rules on [nine made-up inputs](guide/prior-2.md) | A working clamp must stay quiet; a stuck one must trip in 20 ms | Any board program |
| Motor drag in the holding sum | 17.28 N·m at 15:1, no friction, 0.165 N·m of drag: 1.317 N·m | Gear tables |
| Lock after a reset through the wire; the emulator must report a pin reset correctly | Old patch: motion within about 60 ms. New patch: none until "stop" | Job 11 |
| Dead current sensor at 5 rad/s in the emulator | Old filter misses it, repaired filter catches it | Job 4 |
| [Silence rule](guide/prior-9.md) alone, without a robot | One silent leg never locks the robot under the newer rule | Job 10 |

## Computing jobs, best first

### 1. What do the weakest and the strongest brake do with a real arm?
- **Decides:** output shaft, torque sensor and the bench's top speed. It gives no clear space for people.
- **Method:** freeze the drive at 4.7 rad/s with a 0.705 kg·m² arm. Four corner runs: brakes of 2.8, 4 and 7 N·m, slow and fast grip. Four more without play: brakes of 60 and 105 N·m at the joint, gear stiffness 1,614 and 8,000 N·m/rad.
- **By hand:** 211 mm for the weak corner. Gear peak 165 N·m for the strong one, 201 with the stiff gear, both without damping.
- **Changes our mind:** a strong-corner peak under 120 N·m. That reopens the small sensor and the advised steel. It does not clear them, because gear stiffness and damping are guesses. Or any distance more than 10% off, so our hand method is wrong.
- **Load:** light, 8 runs. **Repair first:** nothing, by our code reading, but the small study file must still be written. It reads the furthest hand position, not the faulty comparison.
- **Limit:** the bought gear's real stiffness is unknown (job 12).
- **Source:** [win 20](guide/apply/win-20.md), [prior 4](guide/prior-4.md).

### 2. Can one stuck part in the small guard leave the motor on and the brake open?
- **Decides:** whether the guard may be drawn at all.
- **Method:** logic simulation of its states. Hold each timer, latch and switch stuck in turn.
- **By hand:** always brake and reset, with one exception. A latch stuck at "armed" with a silent drive gives brake but no reset. The same latch with the stop button pressed stops the joint, but forgets the stop when the button is let go.
- **Changes our mind:** any other case with the motor still on.
- **Load:** light. **Repair first:** nothing more on paper. The [specification](specs/small-stop-board.md) (R7, R8) now answers the [review](specs/small-stop-board-REVIEW.md), which found that a stuck latch disabled the stop button. Nobody has rechecked that repair, so test it first.

### 3. Small guard or watching board first?
- **Decides:** which stop part is drawn first, the largest single choice here.
- **Method:** 17 runs with honest health pulses. Then 44 runs with pulses that lie, while the robot computer compares both angles and may order a stop. Store "motor off" and "arm still" separately.
- **By hand:** motor off in 10 of 10 honest runs with a working brake. With lies, about 9 bad of 44 with the angle check and 15 without.
- **Changes our mind:** over 10 bad of 44 with the angle check. Repeat on all 7 machines, then consider the watching board first.
- **Load:** light, 61 runs instead of 1,232. **Repair first:** F3 to F7 and F9, the relay's hidden help, and "ignores off" planted with value 1. The guard's model must be written.
- **Source:** [prior 7](guide/prior-7.md).

### 4. Does the repaired sum check find a bad current sensor?
- **Decides:** the strongest remaining case for Revision E's monitor, and whether moteus needs second current sensors.
- **Method:** 32 runs with a 6 A limit: 16 stuck or drifting sensors, 8 dead ones at 5 rad/s, 8 healthy machines. We add 0.36 A of noise, the maker's figure.
- **By hand:** 1 to 4 bad of 16, 0 to 1 of 8, no healthy stop.
- **Changes our mind:** over 4 of 16, over 1 of 8, or any healthy machine stopped.
- **Load:** light to medium. **Repair first:** the patch's filter, then F3.
- **Source:** [prior 8](guide/prior-8.md).

### 5. Does the angle check stop a healthy joint with a real arm?
- **Decides:** the 65 mrad limit, and whether the check must pause while a brake closes.
- **Method:** healthy hard work and planned stops with 0.70 kg·m², soft and stiff gears, with and without subtracting gear twist.
- **By hand:** 67 to 71 mrad in hard work without subtraction. In some planned stops 67 to 79, even with it.
- **Changes our mind:** healthy work stays under 60 mrad on every machine.
- **Load:** light. **Repair first:** F3, the damping for the heavier arm, and board timers that follow the longer stop ([review](specs/virtual-joint-two-REVIEW.md)).

### 6. Which stop leaves the least squeeze on a blocked hand?
- **Decides:** whether a contact alarm must back off before braking. Simulation only: nobody goes near a joint.
- **Method:** contact at 0.5 and 1.1 rad/s; brake, go limp, or back off; two springs, two directions, three machines. 72 runs.
- **By hand:** 58 to 100 N at 0.5 rad/s and 71 to 117 N at 1.1 today, under 10 N after backing off with a known load.
- **Changes our mind:** under 30 N everywhere today. Or backing off drops the hand over 25 mm or trips the board.
- **Load:** light. **Repair first:** F3, F4, F7 and a contact in the load model.
- **Source:** [prior 6](guide/prior-6.md).

### 7. How much current flows, unnoticed, after a reset that failed?
- **Decides:** how long a backup supply cut may wait.
- **Method:** one joint, brake closed, the known triple fault. Count the whole motor current, each winding apart.
- **By hand:** 97 to 120 A.
- **Changes our mind:** over 98 A, even 1 s is too long. Below 57 A, 3 s would fit.
- **Load:** light. **Repair first:** the heat sum counts only part of the current (`studies/wholeleg/study.py:49`).
- **Source:** [prior 9](guide/prior-9.md), card 9b.

### 8. Which path limit lets a robot walk and still catches a runaway?
- **Decides:** whether one board program can serve arms and legs.
- **Method:** log each joint's distance from its order in 12 healthy walks. Then plant freezes and slips under a second, walking rule.
- **By hand:** 0.10 rad trips in at least 7 of 12 walks. That is inferred: at a looser 0.22 rad limit in the drive only 5 of 12 finished, and at 0.6 all did.
- **Changes our mind:** no healthy walk passes 0.10 rad.
- **Load:** probably heavy. The result files we checked keep peaks, not full traces. **Repair first:** split the 10 rad/s limit from the filter for bad angle readings.
- **Source:** [conflict 33](CONFLICTS.md), [full robot](fullsim/SECOND.md).

### 9. How soon does a stepping robot stand after the stop button?
- **Decides:** the timer, one changeable part. Not the wiring.
- **Method:** 61 healthy robots, one press each at a random moment, lock at 3.2 s. Ten more braked at once.
- **By hand:** settled at 1.5 to 2.8 s, 0 to 3 falls. Braked at once, about 6 of 10 fall.
- **Changes our mind:** a robot still moving at 2.9 s, or 11 or more falls. 0 to 2 falls show a rate under 10%; 3 to 10 decide nothing.
- **Load:** heavy, 71 runs. **Repair first:** a "still moving" result, and brake grip from 0.7 of the rating.
- **Source:** [prior 10](guide/prior-10.md).

### 10. Does a late supply cut itself topple the robot?
- **Decides:** a cut after every reset, or a second way to switch the drive off.
- **Method:** the same 39 stepping robots twice: no cut, and half a leg cut after the wait that job 7 allows.
- **By hand:** nearly equal.
- **Changes our mind:** at least 6 robots fall only with the cut, and none only without it.
- **Load:** heavy. **Do first:** job 7 and the silence rule. Skip it if a second switch-off is built anyway.
- **Source:** [prior 9](guide/prior-9.md), card 9c.

## Bench tests, no computing

Buying parts needs the owner's written yes. The [bench procedures](procedures/README.md) are not approved for use. Nobody within reach of a powered joint.

| # | Question | Method | By hand | Changes our mind | First |
|---:|---|---|---|---|---|
| 11 | Does our reset wire stop a frozen x1, and does it stay off? | Bare board, no motor, limited supply. 535 pulls over five kinds of freeze and two bad settings ([card](guide/prior-12.md)) | Off in 15 to 61 µs. One bad setting: unknown | A gate still high after 1 ms, or switching before "stop" | Lock repair and its check |
| 12 | How stiff and loose is the bought gear? | No motor power. Load the output both ways, up to 17 N·m with the kit's shaft; read both angles | Twist about 26 mrad, play 10 to 35 | Under 480 or over 2,400 N·m/rad, or play over 35 mrad | Procedure approval |
| 13 | Is the M8325s good enough? | Resistance and drag, unpowered or at 5 A. Then one full heat run at 20 A ([card](guide/prior-14.md)) | 48 mΩ between leads, 0.06 to 0.17 N·m of drag, 43 °C rise | Over 62 mΩ: redo the gear tables. Over 4.2 K/W of heating: reject it | Procedure approval |
| 14 | How fast does each real brake close? | Brake alone, ten cool closings, every brake on arrival. Judge the spread too ([card](guide/prior-13.md)) | Click at 19 ms, range 15 to 23 | A click after 24 ms contradicts the maker. After 28 ms: change the reset timer or the brake | Procedure approval |
| 15 | How long are the real gaps between orders? | Robot computer, adapter and one bare drive, no motor. 8 hours, then 100 ([page](followup/permission-time.md)) | Worst published computer delay on a reserved core: 9.4 ms | A gap over 10 ms that no repair removes: the 20 ms permission changes | Real-time priority set |

A clean 100 hours in job 15 is not proof: it still allows 15 false stops in 500 hours.

## What left the list

Other pages use the first edition's numbers, so they are kept here.

| Old job | Now |
|---:|---|
| 1, 2, 3 | Answers known by hand or from published sources. Only the repair checks above remain |
| 4 | Brake size settled: size 80. The rest is jobs 1 and 12 |
| 5 | The maker has published the heat tables. Choose the taper setting, then use the maker's calculator ([prior 5](guide/prior-5.md)) |
| 6, 7, 8 | Shrunk to jobs 6, 3 (with 2) and 4 |
| 9 | Split into jobs 7 and 10 and the silence check |
| 10 | Shrunk to job 9 |
| 11 | **Dropped.** Eight cells cover slow walking, stairs and crouching. Add peak voltage and power counters to later runs instead |
| 12, 13, 14 | Jobs 11, 14 and 13 |
| 15 | Waits until somebody chooses how gentle the fingers must be |

**Just outside the 15:** a stop wire that flickers for 0.1 ms, a ground shift between boards, a stop board whose program hangs, and a stiffer floor in the push study.

## What this page does not show

- **The order is judgement,** and no job here has been timed.
- **The hand values are not independent.** Many use the same inputs as the simulation, so agreement is not proof.
- **Simulation cannot supply the missing inputs.** Gear stiffness, brake time and motor cooling come only from the bench.
- **Code lines move.** Other sessions edit the files; search for the words.
