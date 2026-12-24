# Do the tests guard the three stop-check pages?

**Partly. The pages match their result files well. Whether the result files are right is guarded unevenly.** Of the eight most important claims, two are well guarded and four have a clear hole. Two have no guard on the part that matters.

- **Best guarded:** the frozen program with a slow brake, and the blind zone of the current check. Each has a hand calculation, a live run and a page check.
- **Not guarded:** "no arm lost its torque" in [GUARDPACK](../../topics/GUARDPACK.md). No test in that suite reads the field that says so.
- **Also not guarded:** "none of 200 fresh machines stopped" in [CURRENTCHECK](../../topics/CURRENTCHECK.md). A check that was switched off would give the same zero.
- **Most harmful hole:** the calibration rule in [FALSESTOP](../../topics/FALSESTOP.md), "know the angle to 0.25°". The formula behind it is tested only with an angle error of zero.

We found no wrong number on the pages. A hole means that a wrong number could get in unseen.

Written 2026-12-23. **Method: code reading only.** No test was run and no bug was planted. "Would slip through" is our reading of the assertions, not an observed pass. All project numbers here are simulation, not measurements.

## Terms

- **Guard:** a test that fails if the claim is false.
- **False world:** a planted bug or changed number that makes the claim false.
- **Live test:** it runs the simulation again. A **file test** only reads stored results.
- **Page test:** compares the page with stored results. If the file is wrong, it makes the page repeat the error.
- **Positive control:** a run where the check must act, to show that it was switched on.
- **Share:** how much of a check's limit is used. At 100% it stops the joint.

## The eight claims

| # | Claim | Guard | Fails if the claim is false? | A false world that slips through |
|---|---|---|---|---|
| 1 | GUARDPACK: the new limits stopped 0 of 30 healthy joint runs and 0 of 12 arm runs | `test_the_headlines` (file); `test_healthy_runs_do_not_stop…` (live, one machine, one lift) | **Partly** | The simulated joint ignores its angle calibration error. Healthy joints then look too good. No test in this suite shows that a worse calibration fills the limit more |
| 2 | GUARDPACK: a 46° slip is seen above 2.8 rad/s and mostly missed below 2 | `test_slip` (live, by hand); one live run at rest, one in a fast lift; the speed table (file) | **Mostly** | The threshold rises with current. `test_slip` runs at 0 A only, and the page's 2.8 is for 14 A |
| 3 | GUARDPACK: a frozen program lets the hand go 53 mm with a 20 ms brake, 71 to 106 mm with 24 to 32 ms | `test_frozen_program_falls…` and `test_four_more_milliseconds…` (live, by hand); brake table (file) | **Yes** for the physics | The stop board's brake time changes to 40 ms. The suite compares PACKAGE and GUARD with the result, but never reads [STOPBOARD](../../topics/STOPBOARD.md) |
| 4 | GUARDPACK: 3 of 400 arms paused, none lost torque, and our noise guess explains all 3 | `test_noise_on_the_fault_wire…` and `test_the_stops_counted…` (live); headline (file) | **Count: yes. Torque: no** | All three stops remove torque. The stored field `torque_removed` turns true and every test still passes |
| 5 | [CURRENTCHECK](../../topics/CURRENTCHECK.md): at 70% of full voltage or more, at most 10 mm extra, against 62 mm without the check | `test_the_hole_is_there…`, page table (file); `test_planted_fault_on_a_falling_joint` (live, check at 1.5); `test_a_quarter_of_full_voltage…` (live, check at 2) | **Partly** | The joint model changes after the runs. The stored tables stay, and nothing links them to the code that made them |
| 6 | CURRENTCHECK: at 30% the hand moves 137 mm further, with the check or without | `test_a_weak_wrong_output_by_hand` (20 holding machines, stored rows); `test_a_quarter_of_full_voltage…` (live) | **Yes**, if the live test runs | The build folder is missing. The live test is skipped and the suite still reports a pass |
| 7 | CURRENTCHECK: at 2 times the limit, none of 200 fresh x1 machines stopped | `test_motors_and_boards_exchanged` (file) | **No** | The check was off in that batch. It had no positive control, so 0 of 200 is also what a dead check gives |
| 8 | FALSESTOP: with 1.5 V plus a tenth of the speed, no false stop in 8,000 arms, if the angle is known to about 0.25° | `test_the_formula_agrees` (live, by hand); `test_the_formula_is_not_far_below…` and page strings (file) | **Voltage part: yes. Angle part: no** | The angle term in the formula is half its true size. The real need would then be about 0.13° |

**Type:** code reading. **Confidence:** high for what each test asserts, medium for "slips through", because we planted nothing.

**Sources:** [test_guardpack.py](../../../../independent/commercial/tests/test_guardpack.py), [test_currentcheck.py](../../../../independent/commercial/tests/test_currentcheck.py), [test_falsestop.py](../../../../independent/commercial/tests/test_falsestop.py) and the study folders of the same names.

## Holes, worst first

### 1. The angle and inductance terms are never checked by hand

- **What we read:** `test_the_formula_agrees` sets the angle error to 0 and the inductance error to 0. The helper `go` also has both at 0, and no test changes them.
- **Why the other guard is too loose:** a file test compares formula and real check on 15 joints. It allows the formula to read up to 16.5 points of the limit too low. The stored worst case is 7 points.
- **By hand:** at the elbow, 2,000 electrical rad/s and 0.05 rad of error give a gap of 100. The room is 768.5 + 200 = 968.5. That is 10 points. Halving the term hides 5 points. 7 + 5 = 12, still under 16.5.
- **Harm:** a builder would trust a calibration that is half as good as needed. Healthy joints would then stop under load.
- **Affects:** FALSESTOP, and GUARDPACK's angle table, which uses the same formula.

### 2. Nothing tests "pause" against "torque lost"

- **What we read:** the counter writes one flag per stop for torque removed. `counting.py` stores it as `torque_removed`. The tests read the time, the reason and once the joint, but not this flag.
- **Today the file agrees with the page:** all three entries say false.
- **Harm:** the page's correction of 2026-12-23 rests on this flag. If it were wrong, 3 stops would mean 2.5 per branch in 500 hours, about 4 times the mark of 0.632.

### 3. The fresh 200 machines have no positive control

- **What we read:** the batch `again` in `stops.py` ran with no check and with the check at 2 times. It did not run 1.5 times, where stops are expected.
- **The only live test of this bench** uses the c1 board. The claim is about x1.
- **A second gap in the same test:** it asserts that no x1 machine stopped, but not that no run crashed. The file shows 0 crashes, so the claim stands today.
- **Harm:** the recommended setting for the heavy joints rests on this zero.

### 4. Skipped live tests count as a pass, and key results carry no fingerprint

- **What we read:** four tests in `test_currentcheck.py` carry the mark `@built`, and a fifth skips itself. Without the build folder they are skipped. `bin/check` looks only at the exit code and prints "pass".
- **Fingerprints:** `test_results_belong_to_this_patch` ties 12 result files to the patch. `joint.json`, `partial.json` and `stops.json` are not among them. `same_rule.json` helps, but it re-ran only 12 joint cases. GUARDPACK's and FALSESTOP's results have none, though their copied sources are hash-checked.
- **Harm:** on a fresh copy of the project, claims 5 to 7 are checked against old files only.

### 5. The slip threshold is tested without load

- **By hand, for the M8325s at 15:1:** the threshold is (1.5 V + 0.3 × 0.024 Ω × current) / 0.563 V per rad/s.

| Current | Threshold at the joint |
|---:|---:|
| 0 A | 2.7 rad/s |
| 14 A (the page) | 2.8 rad/s |
| 40 A | 3.2 rad/s |
| 60 A | 3.4 rad/s |

- This leaves out a smaller resistance term, as `hand.py` does. At 40 A it could move the threshold up to about 3.5 rad/s.
- **Harm:** "above 2.8 rad/s" may be too hopeful for a loaded joint. The 92 of 92 runs are real evidence, but no test records how much current they carried.

### 6. No test shows that calibration error matters in the simulated joint

- **What we read:** the setting is passed on in `sim.py` and used in the copied `joint.hpp`. A test of the older bench covers the same setting there. None covers it here.
- **Harm:** claim 1 could be zero for the wrong reason.

### 7. Revision E's lead rests on a limit no test watches

- **What we read:** the lead of 219 against 147 includes 48 stops on a current 3 A wrong. They need the tighter three-current limit of 2.0 A. `test_a_tighter_limit…` looks only at the winding share.
- **False world:** the tighter current limit never reaches the check. The lead falls to 171 against 147, and only a full rerun would show it.
- **Harm:** low for safety. It matters for the choice of drive.

### 8. Some page numbers are not compared with any file

- In CURRENTCHECK's first falling-joint table only one column of four rows is tested, "Reversed, worst". We compared the seven rows that carry numbers with `joint.json` by eye. All match.
- The time-to-off table is tested for physics but not for the printed numbers. The table "What it sees" and the headline sentences are not tested against the page.
- **Harm:** low. A typing error could stay.

### 9. The noise test is wide

- It expects 29.2 stops and accepts 13 to 45. A counter that loses half of them, 14.6, still passes.

## Proposed tests

All are proposals in words. "Light" means about a minute on one thread, by estimate.

**A. Angle and inductance by hand.** *Priority 1, light.*
- **Question:** does the formula weigh these two errors correctly?
- **Method:** in `Winding`, one steady elbow joint of the package at 2,000 electrical rad/s and almost no current. Every error is zero except 0.15 rad of angle. Run the formula and the real check. Then repeat with current and 30% inductance error, and no angle error.
- **Expected by hand, angle:** gap 300, room 968.5, so a share of 0.31 before the formula's own 5% and 0.04 allowance. Require both within 0.03.
- **Planted bug:** halve the angle term. The formula gives 0.155 and the test must fail.
- **Would change our mind:** any gap over 0.03. The 0.25° rule then needs a recount.

**B. Pause or torque lost.** *Priority 1, light.*
- **Question:** did the three arms really keep their torque?
- **Method:** in `test_the_stops_counted…`, also require the torque flag to be 0 for arm 36. In the headline test, require all three stored flags to be false and the page to say 0 of 400.
- **Positive control:** one planted case that must remove torque, with the flag at 1. Which existing plant does this is unverified.
- **Would change our mind:** a flag of 1 on any of the three arms.

**C. A check that is known to be on.** *Priority 1, heavy for the batch, light for the live test.*
- **Question:** was the check working in the fresh 200?
- **Method:** run the same 200 machines at 1.5 times too. Add one live x1 machine that stops at 1.5 and not at 2. Assert zero crashed runs.
- **Expected:** the first 200 gave 99 stops. By hand, the difference between two such batches has a spread of 10, so expect 69 to 129.
- **Would change our mind:** fewer than 69, or a crash.

**D. No silent skip, no old result.** *Priority 1, light.*
- **Question:** do the stored tables belong to today's code?
- **Method:** `bin/check` prints the number of skipped tests and reports "incomplete" when it is not zero. Each result file stores hashes of the patch, the libraries and the scripts that made it. A test compares them.
- **Planted bug:** change one character in a copy of the joint model. The test must name the stale file.
- **First step:** new hashes need one rerun of each study. That part is heavy.

**E. Slip threshold under load.** *Priority 2, light.*
- **Question:** how fast must a loaded joint move before a slip is seen?
- **Method:** repeat `test_slip` at 40 A and 60 A, with the slip in both directions.
- **Expected by hand:** the change from silent to stopped lies between 2.8 and 4.0 rad/s.
- **Would change our mind:** a threshold above 3.2 rad/s at 40 A. The page should then give the speed with its current.

**F. Calibration error must cost something.** *Priority 2, light.*
- **Question:** does the simulated joint feel a bad calibration?
- **Method:** one healthy machine, one lift, run with 0 and with 0.3 electrical rad of error.
- **Expected by hand:** at 5 rad/s the error adds a gap of 1.24 V. The room is 1.9 V without current and 2.2 V at 40 A. That is 56 to 65% of the limit. It adds at an angle to what is already there, so require at least 1.3 times the first share.
- **Would change our mind:** no clear rise. Claim 1 then has to be run again.

**G. The 3 A error, live.** *Priority 3, light.*
- **Method:** one holding joint with a current 3 A wrong. Revision E with its own limits must stop. Revision E with the shared 6 A limit and moteus must not.
- **Would change our mind:** any other outcome. The 219 against 147 then needs a rerun.

**H. Small repairs.** *Priority 3, light.*
- Read the brake time from STOPBOARD and require the same range in GUARDPACK.
- Compare every cell of CURRENTCHECK's first two result tables with the files.
- Run the noise test on 12 arms instead of 3. It then expects 117 stops, and three spreads are 32. A counter that loses half would fail.

## What this review does not cover

- We did not run or change any test, so no hole is proven by a planted bug.
- We read the main test and study files. We did not check every line of the simulators.
- Other suites may guard a claim by accident. We searched them for these pages' names, the torque flag and the calibration setting only.
- Good tests of a simulation do not show that a real joint behaves like it.
