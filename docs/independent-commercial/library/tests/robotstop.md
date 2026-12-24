# Do the ROBOTSTOP tests guard its claims?

**Verdict: the tests guard the copying of the numbers well, and the physics behind them only in part.** Live tests cover the main case of two of the eight claims (1 and 3) and a part of two more (4 and 5). Three rest only on saved result files (2, 6 and 7), and nothing checks that those files still belong to the present program. One has no test at all (8).

- **Best guarded:** "foot down, then stand" with only the bad joint cut, and "do not brake everything on one foot".
- **Worst guarded:** "a whole-limb cut is much worse", "balance instead of braking when people are near", "news within 100 ms is enough", and what a person nearby should assume.
- **One sentence on the page looks wrong today, and no test sees it.** The page says that falls under our rule came no sooner than 1.3 s after the stop. Saved runs under that rule show 1.12 and 1.18 s ([below](#a-wrong-sentence-that-passes-today)).

Written 2026-12-23 from reading alone. No test was run, so every "would pass" is a prediction from the code. All robot numbers are our simulation. Nothing was measured.

Read in full: [ROBOTSTOP](../../topics/ROBOTSTOP.md), `tests/test_robotstop.py`, and `studies/robotstop/` (`__init__.py`, `plant.cpp`, `study.py`, `hand.py`). Rows of the result files were looked up with text search.

## Terms

- **Live test:** runs the simulated robot again and looks at what it does.
- **Saved-count test:** counts falls in a stored result file and compares them with the page. It simulates nothing.
- **False world:** a planted bug or changed number that makes a claim false.
- **Whole-limb cut:** the supply switch takes all six joints of a leg. The code calls it `one per limb`. **Single cut** takes only the bad joint (`a switch per joint`).
- **Code stamp:** a short fingerprint of the source files. Each result file stores one.

## The eight claims

| # | Claim on the page | What guards it | Would the guard fail if the claim were false? | A false world that slips through |
|---|---|---|---|---|
| 1 | Foot down, then stand, single cut: 2 of 76 fell | Live: `test_foot_down_plan_stopped_still_standing`, `test_two_saved_robots_live`. Saved: tables and text | **Yes with a foot in the air.** Robots 9 and 10 must fall without the rule, stand with it, and give back their saved numbers. **No with both feet down** | The rule does nothing when the stop comes with both feet down, so the robot simply walks on. All three live runs start with a foot in the air |
| 2 | The same rule with a whole-limb cut: 22 of 76 fell | Saved counts only. `test_stop_runs_as_the_virtual_joint_says` checks that six joints go out at 13 ms | **No** | The five healthy joints on a cut branch go limp, because their brakes are never told to close |
| 3 | Braking everything while stepping: 45 of 76 fell | Live: `test_a_statue_on_one_foot_falls_sideways_as_fast_as_by_hand`, `test_braking_on_one_foot`. Saved counts | **Yes on one foot.** It is compared with a hand sum, within 15%. **No with both feet down** (11 of 37) | Weight in motion is lost at the stop, so a walking robot with both feet down always stands |
| 4 | A crouch fails with a knee or ankle pitch stopped, and works with a hip or ankle roll | Live: one failing case, one working case. Saved table | **In part.** The failing case cuts the *whole leg*, so it does not test the knee alone | A robot whose knee alone is stopped crouches safely, and only the whole-leg cut fails |
| 5 | Near people keep balancing: at 10 N·s all 24 braked robots fell, against 2 or 10 of 24 | Live: a *braked* robot stands 5 N·s and falls at 13. Saved: 50, 10 and 2 of 96 | **No.** No live test pushes a balancing robot. None pushes at 10 N·s | Balancing robots fall at 10 N·s as well |
| 6 | Branches: a switch per joint is best, then hips apart from knee and ankle. Never both legs on one | Saved table only | **No** | The group called "three hip joints, knee with ankle" really holds other joints. Nothing checks who is in a group |
| 7 | News of the stop within 100 ms is as good as within 2 ms | Saved table only | **No** | The rule named "news 100 ms" is typed as 0.01 s. The table still says "after 100 ms" |
| 8 | What a person should assume: first falls at 1.1 s, 1.3 s under our rule, up to 4 m/s, keep a body height plus an arm away | **Nothing** | **No** | Any other number. The present 1.3 s is already an example |

Claim 3 also has a speed check, `test_a_braked_robot_falls_no_faster_than_its_height_allows`. It reads saved rows, so it cannot see a later change of the program.

## A wrong sentence that passes today

The page says "In our runs ... the first falls came 1.1 s after the stop, 1.3 s under our rule". That holds for the 80 scored robots only. Other saved runs used the same rule and fell sooner.

| Result file | Robot | Joint, what was cut | Fell after | Same robot, single cut |
|---|---:|---|---:|---|
| `news-news.json` | 18 | right knee, whole leg | 1.117 s | stood |
| `news-news.json` | 20 | left ankle roll, whole leg | 1.181 s | stood |
| `choose-selection.json` | 12 | right knee, knee and ankle branch | 0.958 s | stood |
| `wires-wiring.json` | 4 | right ankle roll, single cut | 1.123 s | this is that run |

- The first three stood through the 4 s watch with a single cut. So they are unlikely to be robots that fall by themselves.
- Robot 4 fell under every wiring and has no run without a stop. It may be one that falls by itself.
- **Suggested wording:** "about 1 s after the stop, under our rule too".
- Type: our simulation, saved rows. Confidence: high for the rows, medium that robots 18, 20 and 12 are otherwise healthy. Affects: `topics/ROBOTSTOP.md`, "What a person nearby should assume".

## Holes, worst first

### 1. Nothing ties the saved results to the present program

Each result file stores a code stamp. No test compares it with `version()`.

- **Two stamps are in use now.** Seven files carry `0b1d640bdf7d`. Four carry the older `3112b0178901`: `after`, `choose`, `kinds` and `wires`.
- **The page names three of those four.** It leaves out `choose`. That file picked the rule, and it supplies the 19 of 24 in the cut-leg list.
- **The stamp leaves out `study.py`,** where rules, joints and moments are chosen. A changed rule would not change the stamp.
- **The only live link is narrow:** robots 9 and 10, stepping, frozen program, single cut. A change that touches only standing, crouching, lifting, whole-limb cuts, limp drives or bumps passes.
- **Harm: high.** Claims 2, 4, 5, 6 and 7 could all go stale without a sign.

### 2. The whole-limb cut is never judged live

- **Planted bug:** in `cutbranch` (`plant.cpp`), remove the order that closes the brakes of the healthy neighbours. They then go limp 45 ms after the cut.
- **Why it passes:** six joints still go out at 13 ms. `test_a_locked_leg_cannot_crouch` still sees a fall, now for the wrong reason. Robots 9 and 10 have no neighbours on their branch.
- **Harm: high.** "The wiring matters as much as the program" is the reason for one switch per joint.

### 3. The advice for people nearby rests on saved rows alone

- The page reversed its first advice because of the bump runs (1,152 saved rows).
- The live test covers only the braked half of the comparison.
- [push-COMPARE](../blind/push-COMPARE.md) finds that the contrast depends on the guessed floor stiffness. No test repeats it on a stiffer floor.
- **Harm: high,** because the advice is about people.

### 4. Brake grip and limp-drive times are not checked

- `test_stop_runs_as_the_virtual_joint_says` promises "brake at 90 % at the robot's own grip time". It checks only the 13 ms cut and the count of six.
- `test_the_gap_before_the_brake_is_shorter_than_free_fall` sets only an upper limit. A brake that grips at once passes.
- `test_times_are_still_those_of_the_virtual_joint` compares the joint's log with numbers typed into the test. It does not read those in `plant.cpp`.
- The limp drive's 12 ms (noticed) and 21 ms (cut) appear in no test.
- **Planted bug:** the limp branch is cut at 210 ms instead of 21. The 18 of 36 in the kinds table would then describe another machine.
- **Harm: medium to high.** Robots 9 and 10 would probably notice a changed grip time for a frozen drive. They cannot notice one for a limp drive.

### 5. The crouch rule is tested on the wrong failing case

- `test_a_locked_leg_cannot_crouch` names no wiring, so it uses the default, a whole-limb cut.
- The page's rule is about a knee or ankle pitch stopped *alone*.
- The hip roll, hip pitch and ankle roll are never tested live. Only the hip yaw is.
- **Harm: medium.** The saved table is clear (24 of 24 against 0 of 24), but see hole 1.

### 6. The text checks can be satisfied by the wrong text

- **Longer numbers pass.** The test looks for "2 of 76 fell: one in each set" anywhere on the page. A page that says "12 of 76 fell: one in each set" contains it. "1 of 220" inside "21 of 220" passes in the same way.
- **"One in each set" is never counted.** The words are typed into the test. They are true today: robot 6 in the first set, robot 19 in the second.
- **Three group counts are found in the wrong place.** "23 of 39", "16 of 36" and "19 of 35" also stand in tables. The sentence that lists the groups could be wrong for them.
- **A broken table marker switches its check off.** `fill` replaces only what it finds between markers. If a marker is misspelt, the page stays as it is and equals itself.
- **Not counted at all:** the 95% limits in the summary, "18 robots fell ... none did the reverse", 14 against 0, 11 against 2, and all speeds in the last section.
- **Harm: medium.** It needs a typing slip, but these are the sentences people read.

### 7. "Two separate sets" is not checked

- `test_fresh_robots` counts 40 robots in each file. It does not check that the files hold *different* robots.
- **Planted bug:** the seed of `repeat` equals that of `confirmation`. A new run would count 38 robots twice and call them 76.
- Today the seeds in `__init__.py` differ (9103 and 9106), so the claim is true.
- **Harm: low now, high after a careless edit.**

### 8. A real bug has already passed

- [The stepping review](../code-studies/stepping.md), bug 1, found by reading that "the other drives hold still" orders a slightly wrong motor angle. This study uses the same code.
- No robotstop test looks at that rule. It appears live only before the stop, in `test_same_robot_until_the_stop`.
- The page rejects the rule on 56 and 61 of 76 falls. The review expects fewer after a fix.
- **Harm: low for the advice.** Our rule fell far less often. The row itself may be wrong.

## Tests to add

Write them in this order. Each one names the bug to plant once, to show that the test can fail. Loads are guesses from the number of robot runs.

| # | Test | Must hold | Plant this, see it fail | Load |
|---|---|---|---|---|
| 1 | **Stamp.** Compare the code stamp of every result file with `version()`. Keep a short list of allowed older files, each with a reason, and check that the page names each one | All equal, or on the list and on the page | Change one digit in a stamp. `choose` fails at once, as it should | light, no robot |
| 2 | **Whole limb against single cut.** Run robots 7 and 9 of `confirmation`, stepping, our rule, both wirings | Both stand with the single cut. Both fall with the whole limb cut, at 1.522 and 1.836 s, within 0.05 s | Make a whole-limb cut take only the bad joint | light, 4 runs |
| 3 | **Neighbours lock.** Standing, left knee frozen, whole-limb cut. Trace all joints for 0.3 s | From 60 ms after the stop, the five neighbours move less than 10 mrad (a first guess, set it from the first run) | Remove the brake order in `cutbranch` | light, 1 run |
| 4 | **Push a balancing robot.** Robot 1 of `bumps`, 10 N·s from 180°, both rules, both wirings | Braked falls at 3.778 s, within 0.05 s. Balancing stands with both wirings | Give the balancing robot the "brake" rule | light, 3 or 4 runs |
| 5 | **Knee alone.** Robots 1 and 2 of `crouching`, single cut, then crouch. Add the ankle pitch, and one hip roll that must stand | Knee falls at 2.326 and 2.448 s, within 0.05 s. The hip roll stands and sinks over 0.1 m | Swap the knee for the hip yaw | light, 5 runs |
| 6 | **Limp and grip times.** Standing, left knee limp, trace every step. Then run a frozen knee twice, with grip times of 28 and 56 ms | The cut comes at 21 ms, within 0.2 ms. The later grip lets the knee turn further | Cut at 210 ms. Ignore the grip time | light, 3 runs |
| 7 | **News arrives when the label says.** For each news rule, take the milliseconds from its *name*. Check the `heard` flag just before and just after | `heard` is 0 up to that time after the brake order. It is 1 one control cycle later (4 ms at 250 Hz) | Type 0.01 for 0.1 | light, 4 short runs |
| 8 | **Numbers for people.** From every file, work out the earliest fall, fastest first contact and fastest head point, for our rule and for all rules. Leave out robots that fall with nothing stopped | The page's words agree after rounding | It fails today on "1.3 s" | light, no robot |
| 9 | **Exact text.** Require that no digit stands directly before a searched number. Search each sentence by its own words, not the whole page. Count falls per set. Demand that every table name is found exactly once between markers | As stated | Write "12 of 76". Misspell one marker | light, no robot |
| 10 | **Who is in a branch.** For each wiring, compare the joint groups with a list written out from the page's words | Same groups, and each joint in one group only | Swap the knee and the hip roll in one group | light, no robot |
| 11 | **Different robots.** All seeds differ, and `confirmation` and `repeat` share no pair of joint and moment for the same robot number | As stated | Set two seeds equal | light, no robot |
| 12 | **The rule with both feet down.** Robots 23 and 35 of `confirmation`, single cut, with "carry on" and with our rule | "Carry on" falls at 1.480 and 1.459 s, within 0.05 s. Our rule stands, and the plan has stopped | Ignore the stop while both feet are down | light, 4 runs |

Tests 2, 4, 5 and 12 use rows that are already saved. If one fails on the first run, the saved file is stale. That is a result too.

## Two experiment cards

**A. Does "balance, do not brake" survive a stiffer floor?**

- **Why it matters:** the advice for people nearby depends on it, and our floor stiffness is a guess.
- **Method:** repeat the 10 N·s bumps for both rules with the floor 4 times stiffer (80,000 N/m under each corner of a sole).
- **Expected by hand:** two feet on our floor alone give 8 × 20,000 × 0.09² = 1,296 N·m per radian forward. The page has 588 with the gears in line, so the gears give 1 / (1/588 − 1/1,296) = 1,076. With the stiff floor, 5,184 and 1,076 in line give 891. Less gravity (317), 574 is left instead of 271. So braked robots should stand more often.
- **Would change our minds:** braked robots fall no more often than balancing ones.
- **Load:** heavy, 24 robots × 4 sides × 3 cases = 288 runs. **Priority:** high.

**B. Rerun the four older files with the present program.**

- **Why it matters:** the wiring and kinds tables come from `wires` and `kinds`. The rule itself was chosen in `choose`.
- **Method:** the page's own commands for `wires`, `kinds` and `after`. For `choose` the page gives none. Its command is stored inside the file: `choose selection 1 24`.
- **Expected:** no fall changes. The page says the crash fix changed none in the first scored set.
- **Would change our minds:** one changed fall or fall time.
- **Load:** heavy. **Priority:** medium. Do it before test 1 is made strict.

## What this review does not cover

- **No bug was planted for real.** "Slips through" is a reading of the code.
- **Whether today's `version()` equals `0b1d640bdf7d`** was not worked out. That needs a program.
- **Whether the simulated robot is right.** A test can guard a claim about our simulation, not about a real robot.
- **Counts were spot-checked, not all repeated.** These agree with the page: 2 falls with the single cut, 3 falls with nothing stopped, 24 of 24 and 0 of 24 in the crouch table, and 50 of 96 braked falls at 10 N·s.
