# Second reading of package.md

**All six holes are real. The first one is bigger than reported: the 60 A setting also breaks a 15:1 row, a 13:1 row and several numbers in PACKAGE.** The sag hole is milder than it sounds. The brake hole should move up to second place.

Read on 2026-12-23. This is code reading, stored results and hand sums. No test was run. All project numbers are calculation or simulation. Paths start at `independent/commercial/`.

## Verdict per hole

| # | Hole | Verdict | What I found |
|---|---|---|---|
| 1 | The 60 A setting is left out | **Confirmed, and wider** | `joint` in `studies/package/sweep.py` checks the motor's 80 A and the board's limit, never `servo.max_current_A`. More failing cells below |
| 2 | An eased joint may sink and still pass | **Confirmed as a missing check. Milder as a danger** | `test_fresh_joints` reads `over`, `errors`, `codes` and `worst`, not the sag. The stored data suggest that easing is not the cause |
| 3 | The settings file is for 14:1 | **Confirmed** | `settings.csv` has no ratio. The hand values 459 N·m/rad, 0.209 rad and 93 rad/s² are right |
| 4 | A changed input skips 18 of 29 tests | **Confirmed** | I counted 11 in `Sweep`, 6 in `Supply` and 1 in `Settings`, plus 4 live runs. All ten hashes match today |
| 5 | PACKAGE's numbers are searched for anywhere | **Confirmed** | `test_quoted_numbers` uses `assertIn(text, whole page)`. Every digit stands before a % sign somewhere on the page |
| 6 | Gear strength and brake have no test | **Confirmed. Rank it second** | `spec.py`, list `HARDWARE`, says 20 ms and one stop order. The tests compare only the `settings` part of `spec.json` |

## Hole 1 is wider than reported

**At 60 A the M8325s makes 0.083 × 60 / (1 + (60/258)²) = 4.72 N·m, or 4.25 N·m when 10% weak.** These printed passes need more. The need includes iron drag and the motor's own inertia, as in `joint`.

| Page and cell | Printed | Current needed | At 60 A, by hand |
|---|---:|---:|---|
| LEGRATIO, 12:1, bad day, eased | 8% | 65.8 A, stored | 8% short |
| LEGRATIO, 13:1, bad day, eased | 11% | 62.1 A, stored | 3% short |
| LEGRATIO, 10:1, expected, load only | 14% | 60.5 A, stored | 1% short |
| LEGRATIO, 9:1, expected, load only | 3% | 66.1 A, stored | 8% short |
| LEGRATIO, 12:1, robot's 54 N·m peak, expected | 12% | not stored | 10% short |
| **LEGRATIO, 15:1, motor loses torque like the small U8, expected** | 3% | about 64 A | **3% short** |
| LEGRATIO, 14:1, the same | 3% | about 70 A | 6% short |
| PACKAGE, 14:1, the same | 5% | about 67 A | 4% short |
| PACKAGE, 12.5:1, load only at rest, bad day | 13% | not stored | 2% short |

The three 12:1 passes in LEGRATIO's cooling table fail too. They describe the same joint and the same 65.8 A.

**So "15:1 is not hurt on the example leg" holds only if the motor keeps its torque.** By hand for the 15:1 row:

- Joint torque with friction: 35.28 × 1.1189 + 0.609 = 40.08 N·m. Divided by 15 that is 2.672.
- Iron drag 0.234 and the motor's own inertia 5.43e-4 × 15 × 100 = 0.815. Total 3.72 N·m.
- The lossy motor at 60 A makes 0.083 × 60 / (1 + (60/98)²) = 3.62 N·m. 3.62 / 3.72 = 0.97.
- Check of the method: at 80 A the same sum for 14:1 gives 3.985 / 3.852 = 1.034. The stored margin is 0.034.

**PACKAGE's "What the package can stretch to" is also too high for 14:1.** Its search stops at the drive's power limit, not at 60 A.

| Need | Printed, expected / bad day | At 60 A, by hand |
|---|---:|---:|
| Peak at 12 rad/s, N·m | 67.4 / 56.0 | 57 / 46.5 |
| Acceleration, rad/s² | 181 / 144 | about 143 / 109 |

The example job still fits: it asks 34.56 N·m and 100 rad/s². `test_quoted_numbers` looks up only the hold and speed rows of that table.

**What stands.** PACKAGE's 145 expected and 5 bad-day passes all need 60 A or less, by `passes.csv`. 15:1 keeps its 1% on the bad day, at 56.7 A.

Confidence: high where the current is stored, medium for the hand rows, because no run has confirmed them. Affects LEGRATIO and PACKAGE.

## Hole 2: what the sag really shows

- **The counts are right.** Of 48 joints at 15:1, two sank more than 10 mrad and five more than 5.
- **The same joints with easing off moved just as much, where we can compare.** Only seed 7101 at 12:1 was run both ways. Worst sag was 2.4 mrad eased and 2.5 not eased. The largest climbs were 7.82 and 7.79 mrad.
- **The reference is early.** The code measures sag from the average position 100 to 150 ms after the command stops. Easing cannot start before 150 ms. So late settling counts as sag.
- **A better test compares each joint with its own un-eased run.** A fixed 10 mrad limit would fail 15:1 without saying why. Those un-eased 15:1 runs do not exist yet.
- **The missing push test is confirmed.** No test reads `push`, and the live runs do not appear to need the `shove` line. I could not prove the second part without running them.

## Smaller corrections to package.md

- **Its test 1 lists too few failures.** It should expect every LEGRATIO cell in the table above. It should also cover PACKAGE.
- **Its test 1 plant needs care.** At 70 A the 12:1 bad day passes, but the lossy 14:1 row still falls just short.
- **Its test 2 has no page number to correct.** LEGRATIO prints no bad-day row for the 54 N·m job. The stored 14:1 value, 0.2% to spare, is what would turn into a failure.
- **Hole 3 needs one addition.** `studies/guardpack/sim.py` does run at 15:1, with its own typed copy of the settings. It rescales them itself and never reads `settings.csv`. The file and that copy can drift apart unnoticed.

## Holes missed

1. **The stretch table and the lossy-motor rows ignore the set current.** See above.
2. **Unfinished easing is stored and never tested.** Two of 240 joints at 12:1 were still easing at the end: seeds 7102 and 7104. Both sat below the load, so heat is not the worry. The page does not mention them.
3. **Climbing is not checked either.** Eased joints rose up to 10.6 mrad at 15:1 and 11.1 mrad at 12:1. `good()` limits sinking only, and the page's column is called "worst sag".
4. **The push result is told from one side.** A 5 N·m push the other way left the joint about 14.7 mrad higher, eased or not. The page gives only 8.6 against 6.0.
5. **The input lock can be renewed without a rerun.** `test_package.py --lock` writes new hashes and checks nothing. After that, old stored results count as fresh.

## The three tests to write first

All three are light. Each needs a planted fault that must fail.

1. **Set current in every quoted pass.** Recalculate each printed pass and stretch limit in LEGRATIO and PACKAGE. Require the larger of burst and move current to be at most `servo.max_current_A`.
   - Expected today: fails at the cells listed above.
   - Plant: set the limit to 50 A. The 15:1 bad day, at 56.7 A, must then fail.
2. **One build sheet.** Require ratio, brake time and both stop orders in `spec.json` to match PACKAGE. Work back from `kp` and the ratio to 400 N·m/rad within 1%.
   - Why second: PACKAGE says a silent drive may be reset only after the brake grips. `spec.json` gives one order for all faults. Until the brake grips, nothing holds the load.
   - Expected today: fails on ratio, time and order.
   - Plant: 14:1 gains with ratio 15 give 459 and must fail.
3. **No silent skip.** When an input hash differs, fail and name the file. Still run the hand sums that need no stored file. Let `--lock` refuse when the stored results are older than the inputs.
   - Expected today: passes.
   - Plant: change one hash in a copy of `inputs.json`.

Next in line is the eased joint against its own un-eased run. It needs new bench runs first, so it is a heavy job.

## What this review does not cover

- No test or sum was executed. The hand rows need the first test to confirm them.
- I did not reopen the gear maker's page or any datasheet.
- I did not check pages outside PACKAGE and LEGRATIO for copies of the affected numbers.
