# Queue: the 15 best experiments

**Start with the corner machines: eight short runs, no repair to old code needed, and they can change the shaft, the torque sensor and the bench's top speed. Then the two-joint arm (job 10), then the stop board (jobs 2 and 3). On the bench, the reset wire comes first.**

*2026-12-23, fourth edition. The [combined-board page](specs/combined-board.md) changed jobs 2 and 3. The wave 3 votes changed jobs 5, 8 and 10. Job numbers are labels: other pages cite them, so job 10 keeps its place in the list although it runs second. Apply repairs in the order of the [repair plan](repairs/README.md). None of these was run. "By hand" is what we expect. All project numbers are simulation or estimates. Jobs whose answer was already known have left the list ([what was dropped](#what-left-the-list)).*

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
| Dead current sensor at 10 rad/s in the emulator. At 5 the old filter may still catch it ([repair 9](repairs/09-sum-check.md)) | Old filter misses it, repaired filter catches it | Job 4 |
| [Silence rule](guide/prior-9.md) alone, without a robot | One silent leg never locks the robot under the newer rule | The late supply cut, now [outside the 15](#what-left-the-list) |

## Computing jobs, best first

### 1. What do the weakest and the strongest brake do with a real arm?
- **Decides:** output shaft, torque sensor and the bench's top speed. It gives no clear space for people.
- **Method:** freeze the drive at 4.7 rad/s with a 0.705 kg·m² arm. Four corner runs: brakes of 2.8, 4 and 7 N·m, slow and fast grip. Four more without play: brakes of 60 and 105 N·m at the joint, gear stiffness 1,614 and 8,000 N·m/rad.
- **By hand:** 211 mm for the weak corner. Gear peak 165 N·m for the strong one, 201 with the stiff gear, both without damping.
- **Changes our mind:** a strong-corner peak under 120 N·m. That reopens the small sensor and the advised steel. It does not clear them, because gear stiffness and damping are guesses. Or any distance more than 10% off, so our hand method is wrong.
- **Load:** light, 8 runs. **Repair first:** nothing, by our code reading, but the small study file must still be written. It reads the furthest hand position, not the faulty comparison.
- **Limit:** the bought gear's real stiffness is unknown (job 12).
- **Source:** [win 20](guide/apply/win-20.md), [prior 4](guide/prior-4.md).

### 2. Do the guard's two reset paths hold with any one part stuck?
- **Decides:** whether those paths may go into any drawing. The narrow favourite is one combined board: the watching board with the guard's reset paths and stop memory in plain hardware. Walk that board and the watching board the same way ([Card 1](specs/combined-board.md#tests)).
- **Method:** logic simulation with delays, for one joint and its source circuit, then two joints on one button. Plant one fault, then ask for a stop in three ways: button, computer, silent drive. Run without a computer, then with one that answers in 5 ms. Ask separately: motor off, brake closed, stop remembered. "Brake slow" is its own result.
- **By hand:** the [table of 23 cases](specs/small-stop-board.md#first-does-the-logic-hold). With the computer, three things stay bad: a drive that ignores its reset and a broken reset lead with a frozen drive, both on a shared branch, and a slow brake. How soon it notices lying pulses is unknown.
- **Changes our mind:** any other case with the motor on, or a press that leaves the brake open. Either stops the design.
- **Load:** light. **Repair first:** nothing. Nobody has reviewed version 5's repairs, so this is their first check.
- **Limit:** it shows no voltages, no brake torque and no bus delay.
- **Source:** [verdict](specs/small-stop-board-FINAL.md).

### 3. Is the small guard alone enough for the first loaded joint, or which board is?
- **Decides:** relay, guard (29 parts), watching board (22) or combined board (33). The combined board's page is about 6 in 10 sure that it beats the watching board.
- **Method:** 147 runs in [seven groups](specs/combined-board.md#what-the-comparison-must-include). The first 61 play only the guard: 17 with honest pulses, 44 with pulses that lie while the robot computer compares both angles. **They cannot choose between four designs, so 86 are added:** the same 44 with a board that has a program, 16 with a silent drive, 8 with a broken health wire, 8 with a press while the arm sinks, 10 with a dead program. Store "motor off" and "arm still" separately.
- **By hand:** with lies, 9 bad of 44 for the guard and 7 for either board with a program. The combined board drops the arm 59 mm at the press; the watching board 30 to 35 mm when a silent drive pushes. **So expect no winner by count.**
- **Choice rules, to be fixed before the run:** the guard wins with at most 10 bad of 44 and at most 3 more than a board with a program. Otherwise a 25 mm line in the added groups decides. The full table is on the combined board's page. Say first whether the press counts, because it is not a fault. [Repair 4](repairs/04-relay-help.md) still uses another line (14 better than the relay): choose one.
- **Changes our mind:** a result more than 3 runs clear of a line. Closer than that, repeat the two groups with lies on all 7 machines.
- **Load:** light, about 3 minutes by estimate, plus writing the models: guard, button, dead program. **Repair first:** F3 to F7 and F9, the [relay's hidden help](repairs/04-relay-help.md), and "ignores off" [planted with value 1](repairs/03-planted-and-still-on.md). Use one failed-reset rule for all designs, not [repair 5](repairs/05-board-false-resets.md)'s: it would cut the supply after good resets of a loaded joint.
- **Source:** [combined board](specs/combined-board.md), [prior 7](guide/prior-7.md).

### 4. Does the repaired sum check find a bad current sensor?
- **Decides:** the strongest remaining case for Revision E's monitor, and whether moteus needs second current sensors.
- **Method:** 32 runs with a 6 A limit: 16 stuck or drifting sensors, 8 dead ones at 5 rad/s, 8 healthy machines. We add 0.36 A of noise, the maker's figure. One more healthy case: 60 A held at standstill with the worst sensor errors.
- **By hand:** 1 to 4 bad of 16, 0 to 1 of 8, no healthy stop at the 14 A holding current. The 60 A case may well stop: about once in 8 s at that rare corner, because the repaired filter no longer smooths noise.
- **Changes our mind:** over 4 of 16, over 1 of 8, or any healthy machine stopped. If only the 60 A case stops, choose the limit again; 8 A leaves room.
- **Load:** light to medium. **Repair first:** the patch's filter, as a small extra patch, then F3. The joint's present firmware image leaves this check out, so the job needs a test image of its own.
- **Source:** [prior 8](guide/prior-8.md), [repair 9](repairs/09-sum-check.md) section 6.

### 5. Does the angle check stop a healthy joint with a real arm?
- **Decides:** the 65 mrad limit, and whether the check must pause while a brake closes.
- **Method:** healthy hard work and planned stops with 0.70 kg·m², soft and stiff gears, with and without subtracting gear twist. New from the [limb votes](wave3/limbs/SECOND.md): position stiffness of 100, 200 and 400 N·m/rad, and a rule for "standing still". First guess: under 0.2 rad/s with under 10 mrad of swing for 0.5 s; give up after 5 s.
- **By hand:** 67 to 71 mrad in hard work without subtraction. In some planned stops 67 to 79, even with it. An arm still shaking after a good stop could read 79 to 87.
- **Changes our mind:** healthy work stays under 60 mrad on every machine. Or a softer loop passes the start test, which by hand it fails at 145 N·m/rad. Until then keep 400.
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
- **Load:** light. **Repair first:** the heat sum counts only part of the current, in `joint/cases/backups.py:24` for one joint and `studies/wholeleg/study.py:49` for a leg ([repair 10](repairs/10-leg-heat.md)).
- **Source:** [prior 9](guide/prior-9.md), card 9b.

### 8. Which path limit lets a robot walk and still catches a runaway?
- **Decides:** whether one board program can serve arms and legs.
- **Method:** log each joint's distance from its order in 12 healthy walks. Then plant freezes and slips under a second, walking rule.
- **By hand:** 0.10 rad trips in at least 7 of 12 walks. That is inferred: at a looser 0.22 rad limit in the drive only 5 of 12 finished, and at 0.6 all did.
- **Changes our mind:** no healthy walk passes 0.10 rad.
- **Load:** light, about 6 minutes of one processor core: no trace is stored, but the walk is quick to run again ([repair 14](repairs/14-own-walk.md)). Before a leg's speed limit is raised, split it from the filter for bad angle readings.
- **Any new speed limit:** choose limit, time window and filter together. Over 5 ms, a slow limit has less than one angle step of room ([orders vote](wave3/orders3/SECOND.md), 3).
- **Source:** [conflict 33](CONFLICTS.md), [full robot](fullsim/SECOND.md).

### 9. How soon does a stepping robot stand after the stop button?
- **Decides:** the timer, one changeable part. Not the wiring.
- **Method:** 61 healthy robots, one press each at a random moment, lock at 3.2 s. Ten more braked at once.
- **By hand:** settled at 1.5 to 2.8 s, 0 to 3 falls. Braked at once, about 6 of 10 fall.
- **Changes our mind:** a robot still moving at 2.9 s, or 11 or more falls. 0 to 2 falls show a rate under 10%; 3 to 10 decide nothing.
- **Load:** heavy, 71 runs. **Repair first:** a "still moving" result, and brake grip from 0.7 of the rating.
- **Source:** [prior 10](guide/prior-10.md).

### 10. How far does a two-joint arm go, and does a braking shoulder trip the elbow? (new; run it second)
- **Decides:** the elbow brake, the rule "a shoulder fault also closes the elbow brake", and the size of the elbow end stop.
- **Method:** a small three-joint arm model with the torque that turning links put on each other, and an end stop at +0.05 rad. Raise and lower, elbow from 0 to 120°. Shoulder brakes of 60, 82.5, 105 and 144 N·m, alone and with the elbow's. Add a planned stop with brakes.
- **By hand:** hand travel 0.27 m for a straight arm at 4.7 rad/s; 0.44 m with the elbow at 60°, one reviewer's sum. When raising, the elbow trips from about 2.9 rad/s at the shoulder.
- **Changes our mind:** over 0.4 m straight, or no elbow trip at 4.7 rad/s.
- **Load:** light. **Repair first:** nothing, but the existing three-joint model (`studies/capstone/arm.hpp`) needs this arm's masses and the end stop.
- **Limit:** drawn arm, estimated masses. A heavier elbow motor (1.79 kg) needs a run of its own ([elbow](followup/elbow-size.md)). No clear space for people.
- **Source:** [two joints](wave3/twojoints/REPORT.md), card R1, and its [votes](wave3/twojoints/SECOND.md).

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
| 9 | Split into job 7, the silence check and the late supply cut (below) |
| 10 | Shrunk to job 9 |
| 11 | **Dropped.** Eight cells cover slow walking, stairs and crouching. Add peak voltage and power counters to later runs instead |
| 12, 13, 14 | Jobs 11, 14 and 13 |
| 15 | Waits until somebody chooses how gentle the fingers must be |

**Third edition's job 10, "does a late supply cut itself topple the robot?"**, made room for the two-joint arm. It is heavy and must wait for job 7 and the silence rule. Its text is card 9c of [prior 9](guide/prior-9.md).

**Just outside the 15:** which rule is best when all orders stop ([two joints](wave3/twojoints/SECOND.md), card R2, heavy), a frozen tilt sensor in mid step ([tilt](wave3/tilt/SECOND.md)), a stop wire that flickers for 0.1 ms, a ground shift between boards, a stiffer floor in the push study, and the elbow at 25:1 and 36:1 ([elbow](followup/elbow-size.md), light).

## What this page does not show

- **The order is judgement,** and no job here has been timed.
- **The hand values are not independent.** Many use the same inputs as the simulation, so agreement is not proof.
- **Simulation cannot supply the missing inputs.** Gear stiffness, brake time and motor cooling come only from the bench.
- **Code lines move.** Other sessions edit the files; search for the words.
