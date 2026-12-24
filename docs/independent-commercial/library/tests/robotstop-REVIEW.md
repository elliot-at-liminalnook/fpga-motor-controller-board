# Second reading of "Do the ROBOTSTOP tests guard its claims?"

**All eight holes are real.** We followed each one through the test code and refuted none. The wrong sentence on the page is wrong too, by more than the review says. Four details need a correction, and we found five more holes.

This checks [robotstop.md](robotstop.md) against `tests/test_robotstop.py`, `studies/robotstop/` (`plant.cpp`, `study.py`, `__init__.py`, `hand.py`), parts of `studies/stepping/` and the saved rows. The page is [ROBOTSTOP](../../topics/ROBOTSTOP.md).

Written 2026-12-23 from reading and text search. **No test was run and no bug was planted.** "Would pass" is a prediction. All robot numbers are our simulation. Nothing was measured.

**Terms.** *Live test:* runs the simulated robot. *Saved row:* one stored run in `results/`. *Code stamp:* a fingerprint of source files, stored in each result file. *Whole-limb cut:* all six drives of a leg lose their supply. *Single cut:* only the bad joint does. *Our rule:* foot down, then stand (`settle` in the code).

## Verdict per hole

| # | Hole | Verdict | What the code shows |
|---|---|---|---|
| 1 | Nothing ties saved results to the program | **Confirmed, and worse** | No test reads `code`. Seven files carry one stamp and four an older one, as stated. The stamp also misses more files than `study.py` (below) |
| 2 | Whole-limb cut never judged live | **Confirmed. The planted bug is not proven to pass** | No live test runs our rule on a stepping robot with a whole-limb cut. But two tests the review does not mention might notice its bug (below) |
| 3 | Advice for people nearby rests on saved rows | **Confirmed** | The only live bumps are 5 and 13 N·s, both with the `brake` rule. Nothing pushes a balancing robot |
| 4 | Grip and limp-drive times unchecked | **Confirmed** | `test_stop_runs_as_the_virtual_joint_says` promises reset and grip times. It checks only the 13 ms cut and the count of six. The word "limp" is nowhere in the test file |
| 5 | Crouch rule tested on the wrong failing case | **Confirmed** | `test_a_locked_leg_cannot_crouch` names no wiring, and the default in `strike()` is `one per limb` |
| 6 | Text checks accept wrong text | **Confirmed, one detail narrower** | "12 of 76 fell: one in each set" contains the searched text. A misspelt *start* marker switches a table check off. A misspelt *end* marker does not, except in the last table: the search runs on to the next end marker and the test fails |
| 7 | "Two separate sets" unchecked | **Confirmed** | `test_fresh_robots` counts robot numbers inside each file. It never compares two files or two seeds |
| 8 | A real bug has already passed | **Confirmed** | `walk.hpp` stores the measured joint angles in `notice()` and sends them as motor targets without the gear twist (`wound`). The hold rule runs in one test only, which stops 0.1 ms before the stop |

Confidence: high for what each test asserts. Medium for "would slip through".

## Corrections

### The wrong sentence is worse than reported

The page says the first falls came "1.1 s after the stop, 1.3 s under our rule". The four rows in the review are correct. Two points are missing.

- **The 1.1 s is wrong as well.** Robot 19 of `choose-selection.json` fell after **0.745 s** ("settle very fast", single cut). It fell in 13 of its 15 runs and stood in two, so it does not always fall by itself. That group has no run without a stop, so a weak robot is not ruled out.
- **Without that robot, the soonest among the stopped robots is 0.949 s.** That is robot 12, same rule, knee and ankle branch. Under our rule it fell after 0.958 s. It stood with the single cut.
- **This clock stops before the body lands.** A fall counts from a lean of 0.6 rad (34°), a trunk origin below 0.5 m, or a touch by anything but a foot (`step.cpp`, `score`).
- **Better wording:** "the first robots were past saving less than 1 s after the stop, under our rule too".

### Hole 2: choose another planted bug

The review removes the order that closes the neighbours' brakes. It expects every test to pass. That is likely but not certain.

- `test_hand_scores_against_the_traced_hands` also uses a whole-limb cut. It compares a score that stops at the fall with a trace that goes on. If the limp leg makes the robot fall before 6.1 s, the two differ and the test fails.
- `test_the_robot_computer_survives_a_fall` uses one too. It needs the balance program to crash after the fall, which depends on how the robot lands.
- Both would fail by accident, with a misleading message. The hole stays.

### Two proposed tests are weaker than they look

- **Review's test 3 (neighbours lock)** stops the left knee of a standing robot. The knee is the most loaded joint, and it is braked in any case because it is the stopped one. A leg with a locked knee can still carry weight as a strut, so limp neighbours may hardly move in 0.3 s. **Stop the left hip yaw of a crouching robot instead.** Then the bent knee is a neighbour, and the test file puts 34 N·m on it.
- **Review's test 2** plants "a whole-limb cut takes only the bad joint". The count of six already catches that. It proves nothing new.

### Hole 1: the stamp misses the walking settings

- `version()` covers `plant.cpp`, this study's `__init__.py` and six C++ files. It leaves out `studies/stepping/__init__.py`, which holds the balance gains, the message times and the sensor errors. It also leaves out the motor list and the robot drawing. The [code study](../code-studies/robotstop.md) reported this gap as well.
- **A rerun can be fooled.** `piece()` keeps finished robots in `build/` under the same stamp. After a change of the balance gains, a rerun would load the old pieces and write them out with a new date.
- `piece()` also makes a second fingerprint, `key(part)`, from the rules and settings. It covers most of the `study.py` gap, but it is not saved in the result file.
- Robots 9 and 10 run live, so they would probably catch a large change of gains.

## Holes the review missed

| # | Hole | Evidence | Harm |
|---|---|---|---|
| A | **A robot still falling after 4 s counts as standing** | Robot 1 of `final-repeat`, our rule, whole-limb cut: saved as "not fallen" at a lean of 0.414 rad, moving at 0.54 m/s. No test reads the final lean or speed of a saved row. The code study found this bug, and the tests cannot see it | High. 22 of 76 is probably 23 |
| B | **"The crouch worked" hides a lean** | With a hip pitch stopped, all 24 robots of `crouching`, single cut, ended leaning 0.155 to 0.204 rad (9 to 12°). With a hip roll, hip yaw or ankle roll stopped it was at most 0.024 rad. The page does not say so. The only live crouch that must stand uses the hip yaw | Medium to high. The robot is then asked to wait for help |
| C | **`choose` is in no quality check** | `test_fresh_robots` lists ten result files and leaves out the eleventh, `choose-selection`. That file picked the rule and gives the 19 of 24. A run that ends in an error has no fall time, so the count of falls would treat it as standing. No file has such a row today | Low now |
| D | **The link to the virtual joint is a saved file** | `test_times_are_still_those_of_the_virtual_joint` reads `joint/results/leg.json`. It does not run the joint. A changed joint program passes until someone runs it again. If the file held no supply cut, that check would be skipped without a word | Medium |
| E | **The brake's hold is scored and never read** | Each row saves `slip`, the stopped joint's movement after its brake has gripped. The page says "a cut leg locks where it is". In the two scored sets, among stepping robots that stood under our rule, `slip` reaches 0.069 rad (4°). No test sets a limit | Low to medium. Part of it may be gear twist and play, which we did not separate |

Evidence type for A to E: code reading and saved rows of our simulation. Confidence: high for the rows, medium for the harm. File affected: `topics/ROBOTSTOP.md`.

## The three tests to write first

**1. Every result file belongs to a known program.** Light, no robot.

- **Must hold:** the `code` of all eleven files equals `version()`, or stands on a short list with a reason that the page also names.
- **Also:** save `key(part)` and a fingerprint of the Python settings in new files. Use the same fingerprint for the pieces in `build/`. Do not widen `version()` first, or all eleven files fail at once.
- **Fails today** on `choose`, which the page does not name. That is correct.
- **Why first:** claims 2, 4, 5, 6 and 7 rest on saved files. Without this, no count can be trusted after an edit.

**2. The whole-limb cut, live.** Light, about 4 more robot runs (a guess).

- **Method:** extend `test_two_saved_robots_live` with robot 7 and the wiring `one per limb`, under our rule.
- **Must hold, from the saved rows:**

| Robot of `confirmation` | Single cut | Whole-limb cut |
|---:|---|---|
| 7 | stands | falls at 1.522 s |
| 9 | stands | falls at 1.836 s |
| 10 | stands | stands |

- **Robot 10 matters.** It shows that the whole-limb cut does not simply fell everything.
- **Add one short run:** crouching, left hip yaw stopped, whole-limb cut. From 60 ms on, the left knee must stay locked. Take the limit from the first run.
- **Plant:** remove `close(j, t())` in `cutbranch`. The knee check must fail.

**3. A balancing robot takes the push that fells a braked one.** Light, 4 runs.

- **Method:** robot 1 of `bumps`, 10 N·s from 180°, both rules, both wirings.
- **Must hold, from the saved rows:** braked falls at 3.778 s with both wirings. Balancing stands with both.
- **Plant:** give the balancing robot the `brake` rule.
- **Limit:** one robot guards the program, not the advice. [push-COMPARE](../blind/push-COMPARE.md) finds that the contrast depends on our guessed floor. That needs the review's experiment A.

**Next in line,** both without a robot: a third outcome, "still moving", for saved rows that end above 0.25 rad and faster than 0.3 m/s (hole A, fails today), and the review's test 8 for the numbers people rely on (fails today).

## What this does not cover

- We did not work out whether today's program still gives the stamp `0b1d640bdf7d`. The dates fit: the stamped files were last changed before the seven newer results were written.
- We checked the rows quoted here and the rows behind the review's tests 2, 4, 5 and 12 (for test 5, the falling knees only). They match. We did not recount every table.
- We did not check the arithmetic of the review's experiment A.
