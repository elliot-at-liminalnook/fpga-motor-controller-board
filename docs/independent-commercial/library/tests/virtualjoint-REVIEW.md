# Second reading: are the holes in the virtual joint's tests real?

**Verdict: all six holes are real, but three details in them are wrong. The relay hole is worse than the first reader said.**

- **The relay row gets help from the board it is meant to replace.** In 14 of its 154 runs the deleted stop board still carries out the planned stop. The page itself says that a relay cannot do that.
- **Corrected by hand, the relay turns 8 to 15 of 154 runs bad, not 1.** This is an estimate from the stored rows. No new run was made.
- **One example of the first reader is refuted.** Doubling the "faster than ordered" limit would be caught by a live test.

How this was done: the [first reading](virtualjoint.md), the tests, the programs and the stored rows were read on 2026-12-23. No test was run. All project numbers are **our simulation**. Paths below start at `independent/commercial/`.

## Words

- **Health wire:** the drive toggles it while its control loop runs. When it goes quiet, the brake must close.
- **Planned stop:** a stop that the test itself orders.
- **Live test:** plays the joint again. **Stored test:** only reads a results file.
- **Stamp:** a short checksum of the program files, saved with each table.

## Verdict on each hole

| # | Hole in the first reading | Verdict | What the code shows |
|---|---|---|---|
| 1 | The simulated relay is not a plain relay | **Confirmed, and larger** | `joint/cases/layers.py` only sets `off=('boards',)` and `alive_ms=inf`. The fast health timer and the fast brake switch stay. See "Holes missed", 1 |
| 1b | The relay forgets, so the brake can open again | **Confirmed by reading** | In `joint/outside/boards.py`, `think()` returns early without the boards, so nothing clears the brake order. When pulses return, `l.coil` is true again. With the boards, `rules()` in `studies/stopspec/walk.py` clears it for good |
| 2 | Nothing notices that results are older than programs | **Confirmed** | `state_of()` writes the stamp. No `test_joint_*.py` reads it. The proposed cure is too weak: see "Holes missed", 2 |
| 3 | A planted fault that does nothing looks like a success | **Confirmed, two corrections** | The six rows are 96 of the 444 stops. All 96 lie within 0.001 mm of a healthy stop. Corrections below |
| 4 | Sentences are not tied to their tables | **Confirmed** | The prediction test accepts any row name (`[^\|]+`). "Three of those four" is not checked: the test counts the four only |
| 5 | The level comparison has no pass mark | **Confirmed** | The test demands equal fault values, not equal outcomes. The four "no effect" rows and the 86 against 52 ms are in the stored table |
| 6 | "Top speed" and "a person pushes" are not pinned | **Confirmed, one correction** | Stored speeds are -6.27 to -6.53 rad/s. By hand 15/8 x 1 rad / 0.3 s = 6.25 rad/s. No joint test names the size of the push |

## Corrections to the first reading

**Claim 1, the example is refuted.** The first reader says that a "faster than ordered" limit of 3 instead of 1.5 rad/s slips through.
- `test_board_sees_a_joint_that_does_not_obey` in `joint/outside/contract.py` lets the joint run off at 3 rad/s. It demands a stop 4 ms later, within 1.6 ms.
- With a limit of 3 rad/s the speed never clearly passes it. The "off its path" rule needs 0.10 rad / 3 rad/s = 33 ms. So the test fails.
- Both `test_joint_core.py` and `test_joint_outside.py` run this check. The first reader did not list the two `contract.py` files among the tests.
- A better example: change the size of a fault in `joint/cases/faults.py`, such as "strong wrong voltage" from 0.5 to 1.0 down to 0.3 to 0.5. No test found compares the stored fault sizes with the list, except for "weak wrong voltage", and there only new draws.

**Claim 2, half of the example is refuted.** The strike is set as `work.T0 + .15` in `play.fastest()`. The job starts at the same `T0`. So a changed start time moves both together. A changed length does break it.

**Claim 4, the example does not make the claim false.** Drift is drawn from 0.2 to 1.0 rad/s, so a rule that acts above 1.0 changes no row. A rule that acts only while the joint moves would do it: the live test plays "hold" on one machine.

**Hole 3, the dead or frozen force sensor has no live test at all.** The first reader names `test_every_listed_fault_plays` as a weak check. Its condition skips every force sensor fault except "offset".

**Hole 3, five layer rows say "0 of 66", not four:** own watchdog, reset lead, stop wire, supply cut and clamp. The supply cut has good live tests elsewhere.

**Claim 8, "an edited file: yes" is too kind.** The test checks that the file agrees with the checksum inside it. Whoever edits the file and works out a new checksum passes that test. The replay file holds a second copy of the checksum, so it must be changed too. The outside proof is the commit: `f9445748` does contain the same checksum.

## Holes missed

### 1. The deleted board still stops the arm for the relay

**Harm: high.** It touches the advice on whether to build our own boards.

- `think()` in `joint/outside/boards.py` says it openly: without the boards, only an ordered stop closes the brake. It then closes the brake itself.
- Two of the 22 faults in this comparison order such a stop: "health wire stuck healthy" and "joint angle sensor slipped" (`ask_stop` in `joint/cases/faults.py`).
- That is 2 faults x 7 machines = **14 of 154 runs**. All 14 are stored as "stopped" in `joint/cases/results/layers-moving-selection.json`. Nobody is named as having acted.
- For each machine, the two faults give the same distances to the last stored digit. So the sensor fault and the stuck wire played no part. Only the ordered stop did.
- The page says of the relay: "it cannot do a planned stop". It adds that such cases are "hardly in this list". They are 9 % of it.

**By hand, what a true relay would score:**

| Assumption | Runs that turn bad |
|---|---:|
| As published | 1 of 154 |
| The robot computer can make a healthy drive silence its health wire. Then only the stuck wire defeats the relay | 1 + 7 = 8 of 154 |
| Nobody can order the relay to close | 1 + 14 = 15 of 154 |

All 14 runs are good with everything in place, so each counts as "turned bad". A joint that its motor still holds is scored "not stopped" (`score()` in `joint/cases/scoring.py`).
The "both boards" row has the same gift: 106 would become up to 120.
The relay is still far better than nothing. "Nearly as well as both boards" is no longer supported.

Confidence: high for the 14 runs (code and stored rows agree). Medium for the range 8 to 15, because it is not simulated.
Affects: VIRTUALJOINT "Which layers earn their place" and its summary, and the 21:10 entry in STATUS.

**A smaller gift:** the robot computer hears of the relay's action 2 ms later, through the board's message. A plain relay sends none. The effect on the distances is unknown.

### 2. The stamp does not cover the programs that decide the stop

**Harm: high,** because the first reader's test 3 would rely on it.

- `state_of()` covers only files under `joint/`.
- The board's rules live outside: `studies/watcher/watcher.c`, `studies/stopspec/walk.py` and `studies/stopspec/limits.json`. So does the compiled drive library.
- Change one of them and the stamp stays the same.
- `inputs()` in `joint/predict.py` already lists all of these files. The tables should store that list instead.
- Today there is no sign of old results. Every table's newest stamp is `eac6b63c191c`. File dates show the outside files unchanged since 22 December.

### 3. The live tests can vanish without a failure

**Harm: medium.**

- In `test_joint_cases.py` and `test_joint_repairs.py` the live classes are skipped when `build/joint/image/joint_x1.so` is missing.
- `build` is not in Git. The README says that `setup.sh` does not build this library.
- The README also warns that `bin/check` prints `pass` even when a suite skipped everything.
- So every planted-bug test in `test_joint_repairs.py` can be absent while that quick check looks green. The full run does name the skipped tests.

### 4. A 10 ms delay already matters at ordinary moments

The first reader worked this out for top speed only. The stored relay rows for "drive program frozen" allow a second hand check. Added distance = speed x 0.4 m x 0.010 s, without the extra speed gained in the fall:

| Machine | Speed, rad/s | Stored wrong motion, mm | Added, mm | Sum, mm |
|---|---:|---:|---:|---:|
| 2 | -1.72 | 21.0 | 6.9 | **27.9** |
| 14 | -3.02 | 18.3 | 12.1 | **30.4** |
| 5 | -0.73 | 11.0 | 2.9 | 13.9 |
| 18 | -0.12 | 14.0 | 0.5 | 14.5 |

- Two of the four machines on the way down pass 25 mm. The three on the way up are left out, because the fall there needs a simulation.
- The rows for "main loop stuck" and "robot computer silent" are close to these, so about six runs would turn bad from three faults alone.
- This assumes that the healthy stop used for comparison is not delayed as well.
- A real relay's release time is still **unverified**.

So the first reader's experiment A should use "under 5 runs at 10 ms", not at 20 ms, as the result that would change our minds.

## The three tests to write first

1. **The relay gets no help from the board** (live, light).
   - Play "health wire stuck healthy" with the relay row on one moving machine. Demand "not stopped". Today this fails, and it should.
   - Then play "drive program frozen" with the relay, with 0 and 10 ms delay. Demand at least 5 mm more at machine 2's moment.
   - Before the page is changed, decide how a relay is told to stop, and write it in `layers.py`.
2. **Results are fresh, with the full list of files** (stored, light).
   - Save `predict.inputs()` with every table. Fail when a file differs, and name the file.
   - Prove it once: change one number in a copy of `limits.json` and demand a failure.
   - Also fail when the live classes are skipped, unless the caller asks for a run without the library.
3. **Every fault bites** (live, light).
   - For each fault kind, name one situation where a reading must change. A kind without one fails.
   - Start with the three that have no proof today: watcher limits far too large, force sensor frozen, force sensor dead.
   - For the limits: a joint that runs off at 3 rad/s is noticed after about 4 ms without the fault, and not by the motion rules with it. The first half exists in `contract.py`.

The first reader's other tests are sound. Next in line would be the row names of the prediction and the pass mark for the two levels.

## Experiment card

**What does a true relay score?**
- Question: how many of the 154 runs turn bad when nothing of the board remains except a timer on the health wire?
- Why it matters: the page and STATUS use "1 of 154" to doubt our own boards.
- Method: the same 7 machines and 22 faults. Two versions of the planned stop: the drive is told to silence its wire, or nobody can stop it. Then 0, 5 and 10 ms delay.
- Expected by hand: 8 and 15 of 154 without delay. At 10 ms at least 6 more.
- Would change our minds: 3 or fewer without delay.
- Load: heavy. Priority: **high**.

## Limits of this second reading

- Everything here is code reading and stored rows. Whether the tests pass today is unknown.
- Test files outside the joint were only searched by keyword.
- The hand ranges leave out the extra speed gained while falling, so the delay figures are on the low side.
