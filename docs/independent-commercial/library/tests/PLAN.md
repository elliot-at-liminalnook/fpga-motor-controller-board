# One plan for the project's tests

**The programs are tested better than the pages. Fix six shared weaknesses first, correct 18 sentences, then add about 60 small tests.** Most of the new tests are light. The urgent ones guard safety advice: a recommended brake arrangement that cut the supply in a healthy stop, stop rules never tested from a raw reading, and warnings on the main page that nothing protects.

Merged on 2026-12-23 from the 12 test reviews in this folder and their 12 second readings. Where the two disagree, this plan follows the second reading and says so. Corrected the same day after [a second reading of the plan itself](PLAN-REVIEW.md); the last section lists what changed.

**How sure is this?** Nothing was run and no bug was planted. "Passes today" and "fails today" are predictions from reading code. All project numbers are **our simulation** or estimates. Nothing was measured. The stored rows or code behind the items marked **[seen]** were opened for this plan. The rest is taken from the reviews.

Paths to code start at `independent/commercial/`. Paths to pages start at `docs/independent-commercial/`. Line numbers are those of 2026-12-23, 17:25 local time. Other sessions are editing, so search for the words if a line has moved.

## Words

- **Plant:** put a mistake in on purpose, to prove that a test can fail.
- **Stored row:** the saved result of one simulated run.
- **Live test:** runs the simulation again. A **file test** only reads stored rows.
- **Fingerprint:** a checksum of the files that made a result. If a file changes, it no longer fits.
- **Judge:** the code that turns a run into "fell", "held", "better" or "noticed".
- **Positive control:** a case where a check must act, to show that it was switched on.
- **Light:** seconds to a few minutes on one thread. **Heavy:** goes through the project's queue. Both are guesses. Nothing was timed.

## 1. Shared weaknesses, each with one repair

### S1. Old results can stand beside new code

**Found in:** all studies. Fingerprints are missing, never compared, or leave out files that decide the numbers.

| Study | What the fingerprint misses |
|---|---|
| Virtual joint | Tables store one, no test reads it. It covers only `joint/`, not `watcher.c`, `walk.py`, `limits.json` or the drive library |
| HOLDARM | `study.py` (the judge) and `compare.py`. `compare.json` has none |
| ROBOTSTOP | No test reads it **[seen]**. Leaves out `study.py`, the walking settings, the motor list. Two different ones are in use |
| WATCHMORE | Not compared. Leaves out `bench/`, `openstack/`, `adapters/` and the maker's source |
| Stop board | Leaves out `walk.py`, `watcher.c`, `core.cpp`, `part.c`. The comparison ran before the joint was final |
| LANDCATCH, joint part | Taken when the parts are **joined**, not when they ran |
| WEAKOUT | The libraries on disk come from a later draft than the published rule |
| REVEINJOINT | `why.json` has another fingerprint than the four new lists, and the test does not open it |
| SHAKE, GUARDPACK, FALSESTOP, CURRENTCHECK (three files) | None |

**One repair:** one shared helper, used by every study.
1. Start from `inputs()` in `joint/predict.py`. It already lists sources, settings, far files and compiled libraries **[seen]**. It leaves out `report.py`, which picks runs and counts, so add that.
2. Use a **fixed list of files**. HOLDARM's present helper hashes whatever is loaded in memory, so two processes can differ although nothing changed.
3. Store the fingerprint when a row is computed. A join must refuse parts that differ. Cached pieces use the same key.
4. Compare in one test, `test_fresh_results.py`. Its message says "score again: file X changed", not "wrong".
5. Old files go on a short list, each with a reason, and the page names them. Otherwise every study turns red on the first day.
6. `test_package.py --lock` must refuse when results are older than the inputs.

- **Plant:** change one character in a copy of `limits.json`, `rules.c` and the maker's control source. Each must be named.
- **Pattern to copy:** `test_the_joint_was_final` in `tests/test_benchday.py` **[seen]**.
- **Load:** light for the test. Heavy for the reruns it will ask for.

### S2. A test that did not run looks like a pass

**Found in:** CURRENTCHECK, HOLDARM, WATCHMORE, WEAKOUT, the virtual joint, PACKAGE and the stop board.

- `bin/check` looks at the exit code and prints only the line starting with "Ran" **[seen]**. Skipped tests stay in a log.
- `studies/fresh/suites.py` names the skips. But it returns an error only for "FAIL" **[seen]**, so "NOTHING TESTED" also ends as success.
- FALSESTOP and GUARDPACK build a program only when it is missing. After an edit, "live" tests run the old program.
- Smaller silent skips: a missing result file (REVEINJOINT), a missing row (SHOWDOWN), a misspelt table marker (ROBOTSTOP), "no source in this copy" (`test_fresh2.py`), an unknown signal name (REVEINJOINT).

**One repair:** let `bin/check` use the runner in `suites.py`, print "INCOMPLETE" with the count, and return an error unless the caller passes a flag for a copy without libraries. Rebuild when a source is newer than its program. Everywhere else: missing means fail.

- **Plant:** hide the joint library, a result file, a row and a marker. Each must be named.
- **Load:** light.

### S3. The page is compared with the code that wrote it

**Found in:** nearly all. Tables are filled and checked by the same function. Sentences are free, or searched anywhere on the page. "2 of 76" is also found inside "12 of 76". "2%" is found inside "12%".

**One repair:** a list of claims, one row for each number in a sentence.
- Each row holds page, sentence, number, rounding, rule (equal, at most, at least), condition, and a short count of its own over stored rows.
- The program decides "does not hold", and that verdict **fails**. "Condition missing" is allowed only with a written reason.
- No digit may stand directly before a searched number. Row names are matched together with their numbers.
- Start from `studies/fresh2/published.py`, which already has 25 rows. By the second reading, 21 of those 25 can go stale after a rerun: only the four rows of shares are drawn again.

- **Plant:** swap 2 and 22, write "12 of 76", change one stored distance by 20%, change 33 months to 40 and regenerate.
- **Limit:** no test understands a sentence. A person must reread a page after each edit.
- **Load:** light.

### S4. The judge has never been given rows with a known answer

**Found in:** HOLDARM, REVEINJOINT, ROBOTSTOP, LANDCATCH, FALSESTOP and GUARDPACK (torque flag).

**One repair:** each judge gets a small table of made-up rows with answers written by a person first, one on each side of every limit. The rows go through the same entry point as real ones.

| Judge | Made-up row | Answer |
|---|---|---|
| HOLDARM `measure()`, drive off | stands still; rings; sinks 60 mm and still moves; falls 300 mm; stops at 101 mm | held; held; falls; falls; falls |
| REVEINJOINT `compare` | 10 against 14.9 mm; 10 against 15.1; the reverse; bad against good; both bad | 0; −1; +1; +1; 0 |
| REVEINJOINT luck test | 1 up, 7 down; 1 up, 6 down; 3 up, 3 down | 2 × 9 / 256 = 0.070; 2 × 8 / 128 = 0.125; 1 |
| ROBOTSTOP | after 4 s, leaning 0.41 rad and moving 0.54 m/s | "still moving", not "standing" |
| LANDCATCH "still" | one 11 mm hop, then quiet; still hopping at the end | still, hop reported beside it; not still |

- **Plant:** turn one sign round, set the tie width to 0, treat every arm as at rest.
- **Trap:** in HOLDARM a still arm with the drive **on** and an empty log counts as "works on". Keep the drive off.
- **Load:** light. The ROBOTSTOP and LANDCATCH rows need a new outcome in the judge first.

### S5. A zero without a positive control, and errors planted on one side only

**Found in:**
- WATCHMORE: torque and order jumps are planted only upwards.
- Virtual joint: 96 of 444 "stopped" runs carry a fault that never changed the movement.
- CURRENTCHECK: 0 of 200 machines stopped, with no run in that batch where the check had to act.
- FALSESTOP: the angle term is tested only with an angle error of zero.

**One repair:** every "0 of N" claim names the case that must give more than 0. Every limit is tried just below and just above, with both signs. Every fault kind names one situation where a reading must change. **Load:** light.

### S6. The same limit is typed in several places

**Found in:** stop board (`limits.py`, `sb_default`, `decide.h`, bare numbers in `stopboard.c`), LANDCATCH motor constants, PACKAGE's 60 A and brake time, GUARDPACK's own copy of the settings.

**One repair:** give bare numbers names, then compare every copy with one source file. In `stopboard.c` the clamp time is a bare `40` steps, so a test that reads only `sb_default` and `decide.h` would miss it. **Load:** light.

## 2. Tests per study, most harmful wrong claim first

"Today" is a prediction. "Red" means that the new test should fail on the present files, and that this is right. Shared repairs are not repeated.

### 2.1 Main pages: RECOMMENDATION and WHERE-CUSTOM

**Harm:** a person near a powered joint, or a builder who cuts the whole leg.

| Test | Plant | Answer by hand | Today | Load |
|---|---|---|---|---|
| A. Five warnings must stand on RECOMMENDATION: the reach sentence before the first table, nothing cleared for a loaded joint, the helper with a debug probe, do not buy the battery, a short of 840 A or more | Remove each in turn | 5 removals, 5 failures | Green. All five are on the page **[seen]**, but the test's page list leaves RECOMMENDATION out **[seen]** | light |
| B. Stop advice rebuilt from ROBOTSTOP's rows, each count tied to its rule | Swap 2 and 22 | 2, 22 and 45 of 76 | Green | light |
| C. S3's claim list for all 25 rows. Add: finger-board and changed-copy shares, the 30-hour months, leg 3% and 28% "on a bad day", 169 and 187 mm, 44 of 320 | Move one stored distance by 20% | 86 against 102.3 mm: 19% apart | **Red** | light |

**Trap for C:** two tests in `test_fresh2.py` rely on the wrong 86 mm being on the page. Give them a made-up row in the same change, or correcting the page breaks them.

### 2.2 HOLDARM: brakes for a heavy arm

**Harm:** the advised arrangement can switch off a whole branch of healthy joints.

| Test | Plant | Answer by hand | Today | Load |
|---|---|---|---|---|
| A. For each arrangement, count healthy stops whose log holds more than the order and a good ending. The page prints the counts | Drop machine 1017 from the count | 0, 1 and 1 of 20 | **Red** | light |
| B. Machine 1017 as two small live cases, kept **before** any rule is changed | Remove the "joint still moves" rule | Reset at 96.4 ms and supply cut at 105.4 ms; call for help at 360.9 ms **[seen]** | Reproduces the fault | light |
| C. The judge, S4 | Every arm at rest | See S4 | Green | light |
| D. Used machine numbers worked out from the joint's own files | List typed by hand | 1000 to 1027 were used for healthy work | **Red** | light |
| E. Small model against the full joint: slipping gear, and belt with a broken coupling | Swap belt and second gear | 46.1 / 21.8 = 2.1 for the slipping gear; the limit is 1.35 | **Red** | light if rows exist |
| F. Speed of the second brake: 1.4 times slower, not 3 times | Grip at 38 instead of 28 ms | 64 mm becomes 87 mm | Unknown | light |
| G. One test and one planted mistake for each rule without one: no health pulses, arm does not stay, not where ordered, torque does not go down | Switch each rule off | Caught by an assertion, not by a crash | Unknown | light |

### 2.3 Stop board: STOPBOARD and BOARDFIRMWARE

**Harm:** a dead rule for a shorted coil looks exactly like a working one.

| Test | Plant | Answer by hand | Today | Load |
|---|---|---|---|---|
| A. One raw reading at a time, with the limits a real board would use, starting more than 1,200 steps after the brake opened | `.hot_a = 14.5`, `.cross = .65` | See the table below | Green, by reading | light |
| B. The answer to the robot computer's trick question, worked out separately, then with one damaged limit | Answer with the power-up checksum | A different answer | Green | light |
| C. One table of limits, S6 | Clamp time 40 ms in one place | 37.8² V² / 1 Ω × 0.040 s = 57 J, inside the 50 to 72 J rating range | Red until the bare numbers have names | light |
| D. What **each board** decided, not who came first. Drive's own checks off for the slip and wrong-voltage faults | Angle rule times 0.1 | Both boards within about 1 ms | Unknown | light to heavy |
| E. Twenty break results written by a person from the circuit, before looking at the model | Forget "brake minus touches ground" | That break grips after 98.5 ms: "weaker" | Unknown | light |
| F. Every output pin against `pins.csv`, and `signals.csv` against `pins.csv` | Swap permit and stop wire | One order, one pin | **Red**: six planned signals have no pin **[seen]**. They are the clamp test, the power watcher test, the second branch voltage, the clamp resistor's temperature, the board's temperature and the branch switch's fault line | light |

**Rows for test A:**

| Reading, held | Must happen |
|---|---|
| Brake current 0.84 A | Nothing for 1 s |
| 0.3 A, or 1.6 A | Brake in the same step |
| 5.5 A | Brake, then supply cut one step later |
| 24 V rail at 29 V, or 12 V rail at 15 V | Brake |
| Branch 25 A above the drives' reports | Reset and cut after 40 steps × 0.5 ms = 20 ms |
| Reset lead still at 2.9 V after a reset | Cut asked for after 9 steps = 4.5 ms: `fw/decide.h` 16 and 125 want more than 8 **[seen]** |
| Motor angle 0.08 rad off at the joint | Brake and reset at the second such answer. At 0.05 rad, nothing |
| Branch at 46.5 V | Brake after about 2 ms. At 45.0 V, nothing |
| Branch at 90 A | Brake and reset after about 3 ms |
| 5.5 A only 100 ms after opening | Today nothing, for up to 1,200 × 0.5 ms = 600 ms. **Decide whether that is wanted** |

### 2.4 Virtual joint

**Harm:** the page doubts our stop board because of a relay that got help from that same board.

| Test | Plant | Answer by hand | Today | Load |
|---|---|---|---|---|
| A. The three faults that order a stop, with the relay row, one moving machine: "health wire stuck healthy", "output stage ignores off", "joint angle sensor slipped" **[seen]** | Let the removed board close the brake again | If nobody can order the relay: none of the three is stopped, and the motor still holds the joint. If the drive can silence its wire: the first is still not stopped, the third is, and the second is unknown | **Red** | light |
| B. Frozen program with the relay, 0 and 10 ms late | Ignore the delay | Machine 2: 1.72 rad/s × 0.4 m × 0.010 s = 6.9 mm more. Require 5 | Unknown: the delay option must be added | light |
| C. Pulses stop for 5 ms, then return | – | With the relay the brake opens again; with the boards it stays closed | Not recorded | light |
| D. Every fault bites, S5. Start with limits far too large, force sensor frozen, force sensor dead | A fault that does nothing | A joint running off at 3 rad/s is noticed after about 4 ms without the fault, and not by the motion rules with it | Unknown | light |
| E. Every layer removal bites, all 13 rows | A removal that does nothing | From `backups.py` | Unknown | light |
| F. Prediction rows matched by name and numbers | Swap two row names | – | Green | light |

**Decide first:** how is a relay told to stop? Without an answer, A has no agreed meaning. The answer moves 21 of the 154 runs.

### 2.5 ROBOTSTOP

**Harm:** advice to people standing nearby.

| Test | Plant | Answer by hand or from rows | Today | Load |
|---|---|---|---|---|
| A. Numbers for people: earliest fall in every file, for our rule and for all rules. Each file says whether robots that fall by themselves were taken out | "1.3 s" | Under 1 s: 0.958 s under our rule, 0.745 s over all. The tuning file `choose-selection` was not checked for weak robots | **Red** | light |
| B. A third outcome, "still moving", S4: 0.10 m/s or more at the end of the 4 s, with the lean printed beside it | Limit of 1 m/s | Under our rule one row: robot 1 of `final-repeat`, whole leg cut **[seen]** | **Red** | light |
| C. Whole leg cut, live: robots 7, 9 and 10 of `confirmation` | Remove the brake order for the neighbours | Fall at 1.522 s, fall at 1.836 s, stands. With the single cut all three stand | Green, if the rows are current | light |
| D. Crouching, left hip yaw stopped, whole leg cut: the left knee stays locked from 60 ms on | The same | Limit from the first run | Unknown | light |
| E. Push of 10 N·s on robot 1 of `bumps`, both rules, both wirings | Give the balancing robot the brake rule | Braked falls at 3.778 s; balancing stands | Green, if current | light |
| F. Knee alone, single cut, then crouch: robots 1 and 2 | Swap knee and hip yaw | Falls at 2.326 and 2.448 s | Green, if current | light |
| G. The label "news after 100 ms" against the real delay; joint groups against the page's words; seeds that differ | 0.01 for 0.1 s; swap knee and hip roll; equal seeds | – | Green | light |

C and D replace the first reading's version. Its standing robot might not move even with a limp leg.

**The limit in B is our choice.** It was set at 0.10 m/s before the rows were counted. Robots that stand under our rule end at about 0.04 m/s or less in the rows opened first. A lean limit would be wrong: robots that crouch safely ended leaning up to 0.22 rad.

The count, by reading the two final files **[seen]**:
- **Our rule and "lower the hands":** robot 1 only, whole leg cut.
- **Everything brakes:** 8 robots, at 0.10 to 0.14 m/s. Seven lean less than their largest lean, so they may only be rocking. Robot 4 of `final-repeat` was at its largest lean.
- **"Carry on" is no use here:** that robot is meant to be walking.

So also mark the rows where the last lean is the largest lean. Those are the robots that may still be tipping. This second mark was chosen **after** seeing the rows.

### 2.6 PACKAGE and LEGRATIO

**Harm:** somebody buys the 12:1 stage for a margin that our own settings remove.

| Test | Plant | Answer by hand | Today | Load |
|---|---|---|---|---|
| A. Current needed by every printed pass, at most `servo.max_current_A` | Limit of 50 A: 15:1 on a bad day, 56.7 A, must fail | 12:1 bad day needs 65.8 A and 13:1 needs 62.1 A, against 60 A. 14:1 needs 59.1 A and must pass | **Red** | light |
| B. One build sheet: ratio, brake time and both stop orders in `spec.json` agree with PACKAGE | 14:1 gains at 15:1 | 12.823 / 6.283 × 15² = 459, not 400 N·m/rad | **Red** on ratio, time and order | light |
| C. The clamp at 15:1 | 1.5 Ω | Returns 1,466 W; 1.0 Ω burns 1,665 W; 1.5 Ω burns 1,110 W | Green | light |
| D. Tables compared cell by cell, S3 | 5% for 2% | – | Green | light |
| E. Each eased joint against its own run without easing | One sag of 50 mrad | At 12:1: 2.4 against 2.5 mrad | The 15:1 runs do not exist | heavy |

Do not use a fixed 10 mrad limit for E. It would fail 15:1 without showing the cause.

### 2.7 LANDCATCH

**Harm:** a leg dropped faster than it can bear.

| Test | Plant | Answer by hand | Today | Load |
|---|---|---|---|---|
| A. Healthy legs at 1.8 and 2.4 m/s, 48 machines, bare **and** with the full set | One contact at the advised speed | 0 and 45 of 48 bare. 0 of 48 still allows 7.4% bad machines | Bare green. With the set: **never run**. The brake rotor adds 0.19 kg to 3.99 kg, and the margin is 2.2 mm | light |
| B. Energy **in** and energy **kept**, stored apart | Swap them; share kept set to 0 | 11.99 kg × 1.49 m²/s² / 2 + 78.5 N × 18.5 mm = 10.4 J in, 3.6 J kept | Cannot pass yet: only one is stored | light; refilling tables heavy |
| C. The brake's delay: full grip after 28 ms, stop moved away | Drop the delay | 46.9 mm at 1.2 m/s and 79.6 mm at 1.8 m/s. Without delay 14.5 mm at 1.2 m/s | Green, by hand | light |
| D. Motor off at the notice | Leave it on: 35 and 76 mm | 4.2 mm (noticed at 2 ms) and 44.7 mm (at 17 ms) | Present line 140 holds the old numbers in place | light |
| E. The bought 46 mm block with a broken gear, 5 machines | The 25 mm block | Same machines as stored | Unknown | light |
| F. The joint part: fingerprint at run time, S1 | Any joint file changed | – | Unknown | rerun heavy |

### 2.8 WATCHMORE

**Harm:** a rule that sees only half of the wild torques.

| Test | Plant | Answer by hand | Today | Load |
|---|---|---|---|---|
| A. Both signs, chosen limits, error from tick 100 | Remove `fabs` for torque and jump. For volts write `board − drive` without it | Plan − 61 N·m fires at 101; − 59 never; drive 3 V above the board at 105; jump of − 0.05 rad at 100 | Green | light |
| B. Torque rule and standing-number rule each stop the full joint | Lose the alarm on its way to the brake | −40 N·m at the motor is −600 at the joint: outputs off 1 ms after the stop. Repeated order: outputs still on after 5 ms | Green | light |
| C. Order counter that starts again | Today's plain comparison | 65,536 / 500 per second = 131 s | **Red** with 16 bits. Decide the width first | light |
| D. An order and a torque answer that are "not a number" | – | Alarm on the first (proposal) | **Red** | light |
| E. The voltage answer keeps its error, noise and 0.1 V steps; no true value in a reading's column | Remove them | Known offsets come back | Green | light |

### 2.9 WEAKOUT

**Harm:** the recommended drive looks faster than its slow cases.

| Test | Plant | Answer by hand or from rows | Today | Load |
|---|---|---|---|---|
| A. The library under test is the published rule | One changed byte | Equal checksums | **Red**: a later draft was built | light, plus a rebuild |
| B. A lowering joint at 15:1, 12% reversed, live | `error_ratio` 0.5 for 0.05 | Noticed within 15 ms, extra travel under 40 mm. A stored machine gave 8.9 ms and 26 mm | Unknown | some minutes |
| C. The main table from its rows; range and "off its path" beside every "4 mm" | One digit | 102 mm worst extra travel | **Red** on the two main pages | light |
| D. The patch file equals the simulated rule | Limit 10 V instead of 0 in a copy | – | Unknown | light |

Leave out the first reading's check of the arm credit of 8.2 mm. It would fail for a reason that cannot move the shares.

### 2.10 FALSESTOP, GUARDPACK and CURRENTCHECK

**Harm:** a calibration that is half as good as needed, and healthy joints that stop under load.

| Test | Plant | Answer by hand | Today | Load |
|---|---|---|---|---|
| A. Angle and inductance terms, formula run **live** against the real check | Half the angle term | Angle: 300 / 968.5 = 0.31. Inductance: 327 / 1,248 = 0.26. Take off the formula's own 5% and 0.04 first | Unknown | light |
| B. Pause or torque lost | Flag forced to 0 | Arm 36: 0. Arm 181 with the old flaw: 1. Three stored flags: false | Green, by reading | light |
| C. Lowering joint at 30% reversed, machine 2416, as sold and with the check at 2; then at 100% | Check off | Same travel in both 30% runs, 137 mm, peak near 88 A. At 100% the drive stops it | Green, if current | light |
| D. Slip threshold at 40 and 60 A | Current left at 0 | (1.5 V + 0.3 × 0.024 Ω × 40 A) / 0.563 = 3.2 rad/s; at 60 A 3.4 | Green against a band of 2.8 to 4.0. The page needs the current beside its 2.8 | light |
| E. One x1 machine that stops at 1.5 times the limit and not at 2 | Check off | 1, then 0 | Unknown | light |

**Trap for A:** the formula and the real check count the 30% inductance error from different sides (0.30 against 0.23). Convert first.
E replaces the heavy rerun of 200 machines for now.

### 2.11 REVEINJOINT

**Harm:** money spent on second sensors for what a sum of three currents may do.

| Test | Plant | Answer from rows | Today | Load |
|---|---|---|---|---|
| A. Split wins and false alarms by "needs a second sensor", "own readings only", "no alarm" | Credit all to second sensors | Of 52 wins: 17, 24 and 9, plus 1 for a missing record and 1 not traced | **Red** against the page | light |
| B. The judge, S4 | Sign turned round | See S4 | Green | light |
| C. Page markers equal the tables that can be written; one fingerprint for all files, `why.json` included | Remove a result file | – | **Red** | light |
| D. The monitor without its second sensors, by the rule mask the drive already has (2947) | – | The 24 wins stay, most of the 17 go | Never run | heavy |

### 2.12 SHOWDOWN and SHAKE

**Harm:** the wrong purchase. No person is in danger.

| Test | Plant | Answer by hand or from rows | Today | Load |
|---|---|---|---|---|
| A. Stored results belong to the inputs, and `extract.check()` returns nothing | One byte in `params.csv` | – | Red until one rerun stores fingerprints | light |
| B. Average costs and cheapest plan drawn again | Leave out the finger board's price | Bought drive ahead by $31,224 (paid time) and $897 (free time) | Green | light |
| C. SHOWDOWN's opening sentences from stored passes, all six late-command rows by name | Delete a row; a loss of 3.5; the old wording | One exception: bare wall, 1 ms, fast noise, −6.4 points. Late loss at most 2.0 | Green | light |
| D. Shares within 0.5 points for the two large routes and 0.25 for the two small | Full custom at 0 | Chance alone: 0.06 to 0.16 points | Green | light |
| E. Slow noise in the full switched simulator | – | Current loop keeps about 0.95 of it | Never run | heavy |

The first reading ranked the wide noise tolerance worst. The second showed that both drives share that code, so a size error moves both together.

## 3. Published sentences to correct

A sentence stands here when our own stored rows or code speak against it, or when it leaves out something that changes its meaning. "Now" is shortened, not quoted in full.

### 3a. Stored rows or code disagree

| # | File and line | Now | Evidence | Corrected sentence |
|---:|---|---|---|---|
| 1 | `topics/HOLDARM.md` 12 and 19 | Handover ended well on 20 of 20. The advice for a heavy arm names no cost | `studies/holdarm/results/stops-confirmation.jsonl`, machine 1017 **[seen]**. Both brakes, no handover: reset at 96.4 ms, supply cut at 105.4 ms. Its own drive was already off at 45.7 ms, so the harm is the cut of the whole **branch**. Then handover: call for help at 360.9 ms, drive still on | "On one of 20 healthy machines, closing both brakes without a handover raised a false alarm and cut the supply. With the handover after it, the same machine called for help and kept the drive on. Up to 22% of machines could do this." |
| 2 | `topics/HOLDARM.md` 23, also 127 | Machines not used before | `joint/cases/report.py` 181: the joint's healthy work used machines 1000 to 1027. HOLDARM's fault runs used 1000 to 1019, and `all-confirmation.jsonl` used 1020 to 1027 **[seen]** | "The fault runs used machines new to fault work. The healthy work repeats machines that the joint had already played." |
| 3 | `topics/HOLDARM.md` 50 | Each rule has its own test | No test and no planted mistake for missing pulses. They ended 164 of the 336 broken-off handovers in `during-confirmation.jsonl`. `hold-confirmation.jsonl` has 43 more, none from pulses: 164 of 379 in both **[seen]** | "Most rules have their own test. Four do not yet, among them missing health pulses." |
| 4 | `topics/STOPBOARD.md` title, 3, 9 and 361 | 30 breaks, and a brake that does not grip, are found at the next start | `topics/BOARDFIRMWARE.md` 222 **[seen]**: the program has no start test | "30 would be noticed by a test at the next start. The program does not have that test yet, so today no start test looks for them, nor for a brake that does not grip." |
| 5 | `topics/STOPBOARD.md` 79 and 414 | 68 pins for four joints, pins not assigned, program not written | `pins.csv` and the program exist. The start button adds 2 pins. Six planned signals have no pin yet **[seen]**, test 2.3 F | "70 pins with the start button; the 100-pin part has 86. Every signal the present program uses has a pin. Six planned ones, mostly for the start test, have none. The program is written. Nothing has run on a board." |
| 6 | `topics/VIRTUALJOINT.md` 12, 193, 194 and 200; `RECOMMENDATION.md` 44; `STATUS.md` 142 | A plain relay did nearly as well: 1 of 154, against 106 with neither | `joint/outside/boards.py`, `think()` **[seen]**: with the boards "removed", an ordered stop still closes the brake. **Three** of the 22 faults order one (`ASK` in `joint/cases/faults.py` 88, 92 and 95) **[seen]**: 3 × 7 = 21 runs got that help. See the note below | "Our relay row was too kind: in 21 of 154 runs the removed board still closed the brake. By hand, 8 to 22 runs turn bad, not 1. The row with neither had the same help. A slower real relay would add more. Not simulated yet." |
| 7 | `topics/ROBOTSTOP.md` 226 | First falls at 1.1 s, 1.3 s under our rule | `studies/robotstop/results/choose-selection.json` **[seen]**: robot 12 at 0.958 s under our rule, when the cut took knee **and** ankle. Robot 19 at 0.745 s under a faster variant. `news-news.json` **[seen]**: robot 18 at 1.117 s. The page's two numbers fit the final sets only | "In our runs the first robot was past saving 0.96 s after the stop, under our rule, with a cut that took its knee and ankle. A faster variant lost one after 0.75 s. Assume less than 1 s." |
| 8 | `topics/LANDCATCH.md` 86 | The block took at most 14.2 J at 3.0 m/s | `studies/landcatch/sim.c` 97 subtracts the energy given back. Stored fold 35.9 mm: half the scaled curve already holds 20 J | "At 3.0 m/s the block **kept** at most 14.2 J. It took in about 20 to 26 J in one squeeze, by hand, against 34.5 J allowed. At 1.8 m/s it took in 8 to 11 J." |
| 9 | `topics/LANDCATCH.md` 182 | The motor folds the leg by another 35 to 76 mm | `sim.c` 55 and 59 switch the motor off at the notice. The hand sum left it on | "by about 4 mm if noticed after 2 ms, and 45 mm after 17 ms (pencil sum). With the 20 to 40 mm it already stood folded, that makes at most 44 mm in the first case and up to 85 mm in the second. The travel is 65 mm. So the pencil sum explains the hits only after a late notice." Change line 140 of the test with it |
| 10 | `RECOMMENDATION.md` 87 | All 960 faults noticed, hand within 4 mm of a healthy stop | `studies/weakout/results/faults.json`: the distance ignores travel along the path. Worst stored cases there: 26 mm (15:1, 12% reversed) and 102 mm (8:1, 5% reversed). The grid has no 15% point. `topics/WEAKOUT.md` 17 reports 86 mm there, on 15:1, from a reviewer's run without a stored row **[seen]** | "At the shares we stored from 12 to 50%, the hand stayed within 4 mm **off its path**. Along the path moteus went up to 26 mm further. A reviewer's run at 15% reached 86 mm with 15:1 gears, and one stored run at 5% reached 102 mm with 8:1 gears." |
| 11 | `WHERE-CUSTOM.md` 15 | Up to 86 mm further, against 8 mm; within 4 mm of a healthy stop | `studies/fresh2`, `numbers.json` **[seen]**: 102.3 and 6.8 mm. The store marks the sentence "does not hold" **[seen]**. The 8 mm is from the reviewer's runs | "Up to 102 mm further along its path with 8:1 gears, and 86 mm with 15:1 in a reviewer's runs. Revision E went at most 8 mm further in either set." Add "at 12 to 50%, off its path" to the 4 mm |
| 12 | `WHERE-CUSTOM.md` 16 | A firmware rule cannot see a dead current sensor | `topics/WATCHMORE.md` 163 to 170 **[seen]**: the sum of three currents finds it in 8 of 8, by our estimate, at 6 to 8 A | "Our present firmware rules do not see it. A sum of the three phase currents should, by our estimate. That patch must be repaired and run first." |
| 13 | `topics/REVEINJOINT.md` 6 and 223 | Most of the gain comes from second sensors | `results/earlier-joint/faults-confirmation.json`: of 52 wins, 24 came with an alarm that uses the drive's own three currents, 17 needed a second sensor. The 14 false alarms counted earlier are 8 of the first scoring and 6 of the second. The page shows only the first | "Of 52 wins, 24 came with a check of the drive's own currents and 17 needed second sensors. The second shaft sensor also caused all 8 false alarms of the monitor in healthy work at quiet noise." |
| 14 | `topics/REVEINJOINT.md` 241 | A test checks that no other distance changed | No such test in `tests/test_reveinjoint.py` | "We compared the other distances once. No test repeats that." If nobody did, delete the sentence |
| 15 | `RECOMMENDATION.md` 30 | The leg motor is too small, short by 3% and 28% | `studies/legratio/checks.json`: the 3% is battery voltage at speed, the 28% is motor heat. Both on a bad day | "On a bad day it misses by 3% in a fast crouch, for lack of battery voltage, and by 28% in a held half crouch, from motor heat." |

**How row 6 gets 8 to 22.** The project calls a run bad when it is not stopped, not noticed in time, or over 25 mm wrong **[seen]**. So these runs turn bad because the ordered stop never comes, not because the arm drops.
- **Upper end:** nobody can order the relay to close. 1 + 21 = 22.
- **Lower end:** the robot computer can make the drive silence its wire. Then only "health wire stuck healthy" stays unstopped: 1 + 7 = 8. This assumes that a relay also copes with an output stage that ignores "off". Not simulated.
- **With neither boards nor relay:** none of the three faults is among the 106 **[seen]**, so by hand it becomes 106 + 21 = 127 of 154.
- `VIRTUALJOINT.md` 200 says the cases a relay cannot do "are hardly in this list". They are 3 of its 22 faults. Correct that too.

**How sure row 7 is.** The tuning set has no run in which nothing stops, so robots that fall by themselves were not taken out. But robot 12 **stood** at the same moment when only its knee was cut, under every rule tried **[seen]**. So the wider cut made it fall then. Robot 19 stood under one of the five rules with the two smaller cuts **[seen]**.

**After any edit to 10 or 11:** `studies/fresh2/published.py` and two planted tests must change in the same step.
**For 13:** a second scoring is arriving. Count again from the finished files before printing.

### 3b. Hand sums disagree: mark now, confirm with one light run

| # | File and line | Now | Evidence | Until it is run, write |
|---:|---|---|---|---|
| 16 | `topics/LEGRATIO.md` 5, 69, 71, 73, 85 and below, 103, 104, 106 and 107; `topics/PACKAGE.md` 107, 113, 241 and 243 | 12:1 has 8% to spare on a bad day; some other passes from 9:1 to 14:1; stretch limits of 67.4 N·m and 181 rad/s² | `studies/package/spec.py` 37 sets 60 A **[seen]**. 12:1 needs 65.8 A: 4.725 / 5.125 N·m = 0.92. **Not every pass falls:** see the table below | For 12:1: "This pass needs 65.8 A. With our 60 A setting 12:1 is about 8% **short**. Raising the limit has not been checked for heat, clamp or stop checks." Give each other short pass its own current |
| 17 | `topics/ROBOTSTOP.md` 3, 49 and 51; `RECOMMENDATION.md` 72 | 22 of 76 fell with a whole-leg cut | Robot 1 of `final-repeat` ended leaning 0.414 rad, its largest lean, at 0.54 m/s **[seen]**. It counts as standing. Under "lower the hands" it ended at 0.336 rad and 0.376 m/s **[seen]** | "At least 22 of 76. One more was still tipping when the run ended." Mark both table cells |
| 18 | `topics/SHAKE.md` 11 and 208; `RECOMMENDATION.md` 105 | If only Revision E's fix works, it wins 53% | `studies/weakout/results/leg_20ms.json`: with limits that leave hot motors alone, its leg ends 134.3 mm off, no better than without the fix | "53% holds only for alarm limits that also stop healthy hot motors. With wider limits we expect about 21%, by hand." |

**Which passes of row 16 stand at 60 A.** Peak current from `studies/legratio/points.csv`: M8325s, two-stage planetary gear, 9 cells, 20 kHz **[seen]**. Our calculation.

| Ratio and case | Needs | At 60 A |
|---|---:|---|
| 9:1, expected | 66.1 A | short |
| 10:1, expected | 60.5 A | short by about 1% |
| 11:1 to 15:1, expected | 46.3 to 56.2 A | **stand** |
| 12:1, bad day | 65.8 A | short |
| 13:1, bad day | 62.1 A | short |
| 14:1, bad day | 59.1 A | **stands** |
| 15:1, bad day | 56.7 A | **stands** |

These have no stored current. The hand sums are from [the second reading of PACKAGE](package-REVIEW.md):
- **Motor that loses torque like the small U8, expected day:** 15:1 is 3% short and 14:1 is 6% short. The page gives both 3% to spare.
- **12:1 with the robot's 54 N·m peak:** 10% short. The page gives 12% to spare.

### 3c. True, but a condition or a contradiction needs a line

- `RECOMMENDATION.md` 89: "**our** firmware rule cannot" see a dead current sensor is true of today's rule. Add that a sum of the three phase currents should see it, by our estimate, once its patch is repaired.

- `topics/GUARDPACK.md` 5 and 92: "above 2.8 rad/s" is for 14 A. By hand it is 3.2 rad/s at 40 A and 3.4 at 60 A.
- `topics/WATCHMORE.md` 27 and 188: the table switches the drive off after a wild torque. The text says holding is better except when an order jumps **[seen]**. The stored comparison never tried a wild torque. Say so. Also say that one bad torque answer is enough.
- `topics/BOARDFIRMWARE.md` 121: equal results do not show that the motion rules were translated correctly. In 4 of 10 faults the drive or a timer chip acted first in most runs. Lines 6 and 226 still call the joint not final. Keep that until the comparison is run again.
- `topics/LANDCATCH.md` 8: add that 0 of 48 healthy legs allows up to 7.4% bad ones, and that the healthy legs had no brake fitted.
- `topics/ROBOTSTOP.md`, crouch table: with a hip pitch stopped and **only that joint cut**, all 24 robots stood but ended leaning 9 to 12°. With the whole leg cut, all 24 fell, 2.2 to 2.4 s after the stop **[seen]**.
- `topics/WEAKOUT.md` 17: "26 against 6 mm on our own grid" leaves out the 5% row, 102 mm on 8:1 gears.
- **Not a sentence, but loaded by programs:** `studies/package/spec.py` 71 and 72 say 20 ms and one stop order **[seen]**. PACKAGE says 24 to 32 ms, and that a silent drive is reset only after the brake grips.

## 4. Order of work

Each block is meant to be about an hour of work for one person at the keyboard. That is a planning size, not a measurement. Waiting for heavy jobs is not included. Plant each fault once, see red, then take it out.

| Block | Do | Done when |
|---:|---|---|
| 1 | Correct rows 1, 4, 5, 6 and 7 of section 3a, with the texts as they now stand. Mark row 16 pass by pass | A reader no longer meets these six safety and purchase errors, and the passes at 14:1 and 15:1 that stand are still there |
| 2 | Tests 2.1 A and B | Removing any of the five warnings fails, and so does swapping 2 and 22 |
| 3 | Correct rows 10 to 12 and 15, with 2.1 C for those rows. Give the two planted tests a made-up row | "Does not hold" fails, and no row carries it |
| 4 | S2 in `bin/check` | A hidden library gives INCOMPLETE and an error code |
| 5 | Stop board 2.3 A, first eight rows | The planted `.hot_a = 14.5` fails |
| 6 | Stop board 2.3 A, the rest, and B. Write down the decision on the first 600 ms | Both planted mistakes fail |
| 7 | HOLDARM 2.2 A, B and C | Machine 1017 is a small case with a known answer, and the judge has five |
| 8 | Virtual joint 2.4: decide how a relay is told to stop, then A and B | The relay row gets no help from the board |
| 9 | PACKAGE 2.6 A and B, `spec.py` corrected | Every printed pass names its current |
| 10 | S1 helper, first for the virtual joint and HOLDARM | One changed character in `limits.json` is named |
| 11 | S1 for ROBOTSTOP, WATCHMORE and the stop board, with the list of allowed old files | Each old file has a reason |
| 12 | S4 judges for REVEINJOINT and ROBOTSTOP. ROBOTSTOP 2.5 A and B | Row 17 is settled |
| 13 | ROBOTSTOP 2.5 C, D and E | A limp neighbour fails the test |
| 14 | WATCHMORE 2.8 A and B. Decide the counter's width | All three one-sided plants fail |
| 15 | LANDCATCH 2.7 A, C and D. Rows 8 and 9 | Healthy legs have run with the full set |
| 16 | WEAKOUT 2.9 A: rebuild, then B | The published rule is the one tested |
| 17 | FALSESTOP and CURRENTCHECK 2.10 A, B and C | Half the angle term fails |
| 18 | SHAKE 2.12 A and B, SHOWDOWN C | The dollars come from the model |
| 19 | REVEINJOINT 2.11 A and C, after its second scoring is complete. Rows 13 and 14 | No table from the older scoring is left unmarked |
| 20 | Remaining sentences, then S5 and S6 leftovers | Section 3 is empty |

**If only three blocks can be done:** 1, 2 and 5.

**Heavy jobs, one at a time, in this order:**
1. True relay on 154 runs, with 0, 5 and 10 ms delay. Run it once with a way to silence the health wire and once without. By hand, without delay: 8 bad with a way, 22 without. Three or fewer without a way would change our minds: a plain relay would then be nearly as good after all.
2. Healthy stops with both brakes on 100 unused machines. By hand: about 5 false calls, give or take 2. None in 100 would let the advice stand as it is.
3. Stop board against model with the final joint (2.3 D).
4. A 10 N·s push on a floor 4 times stiffer, 288 runs. If braked robots fall no more often than balancing ones, the advice for people nearby must change.
5. The monitor without second sensors (2.11 D).
6. Slow noise in the full simulator (2.12 E).

## What this plan does not show

- **That any prediction is right.** Each "red" or "green" needs one run.
- **That the simulations are right.** These tests guard what we say about our simulation. Only a bench shows whether a real joint behaves like it.
- **That the list is complete.** The reviews chose about eight claims for each study. Studies without a review in this folder are not covered, for example BENCHDAY, STEPPING and THERMAL.
- **Every copy of a wrong number.** The main pages and `topics/` were searched for the main phrases. The `site` folder was searched for five of them, with none found.
- **That the 52 wins of row 13 are split correctly.** Nobody has recounted them one by one.
- **The passes of row 16 without a stored current.** Those are hand sums only.

## Changed after review

[The second reading](PLAN-REVIEW.md) confirmed that all 18 sentences need a change. It found four of our replacements wrong or too strong. The points were checked again in the files on 2026-12-23, except row 13 and the 26 mm of row 10, which are taken from the two readings. Nothing was run.

| Where | Before | Now | Settled by |
|---|---|---|---|
| Row 6, test 2.4 A, heavy job 1 | 14 helped runs, 8 to 15 bad | **21 helped runs, 8 to 22 bad.** With neither: 127, not 106 | `faults.py`, `layers.py` and the stored rows. The review was right |
| Row 10 | "up to 26 mm at 12 to 50%" | 26 mm at the shares we stored, 86 mm in a reviewer's run at 15% | `WEAKOUT.md` 17. The review was right |
| Row 11 | 102 against 8 mm, no gear ratio | Gear ratios named, both sets named | `numbers.json` |
| Row 5, test 2.3 F | All pins assigned; two outputs missing | Six planned signals have no pin | `signals.csv` against `pins.csv`. The review was right |
| Row 7, test 2.5 A | "The first robots", no condition | One robot, with its cut and its limits | The review was right about the condition. **We did not take its sentence "we cannot tell whether that robot would have fallen anyway"**: the same robot stood at the same moment with the smaller cut |
| Row 16, test 2.6 A | Passes from 9:1 to 14:1 all in doubt | 14:1 and 15:1 on a bad day stand, and so does 11:1 to 15:1 on an expected day | `points.csv`. The review was right |
| Row 9 | New number only | Both cases added up against the 65 mm travel | Hand sum |
| Row 12 | Named `RECOMMENDATION.md` 89 too | That line moved to 3c, because it is true of today's rule | The page |
| Row 13 | 14 false alarms | 8, the scoring the page shows | Taken from the review, not recounted |
| Rows 1 to 4 and 17 | – | Harm, machine numbers, file names and the second table cell made exact | Stored rows |
| 3c, hip pitch | All 24 ended leaning | Only with the single cut. With the whole leg cut all 24 fell | `crouching-crouching.json` |
| Test 2.5 B | No limit | 0.10 m/s, with the lean beside it | Our choice. It also shows 8 braked robots still moving, which neither reading had named |
| Test 2.3 A, reset lead | 9 steps, not traced by the review | Traced: more than 8 steps | `decide.h` |

The order of work stays. Blocks 1, 2 and 5 are still the three to do first.
