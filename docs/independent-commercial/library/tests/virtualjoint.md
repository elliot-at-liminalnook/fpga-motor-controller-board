# Would the virtual joint's tests fail if its page were wrong?

**Verdict: the sums are guarded well, the parts fairly well, and the words around the tables badly.**
Of the eight claims below, none is fully guarded. Seven are guarded in part. The one about a plain relay is hardly guarded at all, and it is the one that could change what we build.

- **Most headline tests read stored results.** They prove that the page matches the files. They do not prove that today's programs still give those files.
- **The live tests are good where they exist.** Several plant the old mistake again and demand that it shows.
- **The weakest claim is "a plain relay did nearly as well as both boards".** The simulated relay has the stop board's own fast timer and fast brake switch. No test says so, and the page does not either.

How this was done: the page, the six `test_joint_*.py` files, the programs under `independent/commercial/joint/` and the stored tables were read on 2026-12-23. No test was run. "Would slip through" is therefore our reading of the code, not an observed result. All project numbers are **our simulation**.

Page: [VIRTUALJOINT](../../topics/VIRTUALJOINT.md). Tests: `independent/commercial/tests/`. Short names below: *all*, *cases*, *core*, *image*, *outside*, *repairs* stand for `test_joint_<name>.py`.

## Words

- **False world:** a planted bug or changed number that makes the claim untrue.
- **Stored test:** reads a results file. **Live test:** plays the joint again.
- **Inert fault:** a planted fault that in truth changes nothing.

## The eight claims

| # | Claim on the page | Guard | Fails if the claim is false? | A false world that slips through |
|---|---|---|---|---|
| 1 | Nobody asked for a stop: 771 of 992 runs stopped, 699 within 25 mm | *all* `test_the_headline_counts` counts the stored rows a second way. *cases* `TheScoreCanFail` and `Arithmetic` check the scoring, some of it live | **Partly.** Wrong counting: yes. Old rows: no | Somebody doubles the board's "faster than ordered" limit from 1.5 to 3 rad/s. The stored rows stay, so every count still matches. (Doubling "off its path" would be caught: *outside* times that rule) |
| 2 | At top speed downwards 295 of 320 stop, only 44 within 25 mm | *all* `test_the_headline_counts` | **Partly.** Counts: yes. The moment: no | The job's start time or length changes and the strike at 0.70 s misses the peak. After a new run the page still says "top speed" |
| 3 | A stop part broken and a stop ordered: 444 of 464 still stop, fault noticed in 285 | *all* counts the 444. The 285 comes only from `report.py`, which also writes the page | **Partly** | Planting "watcher limits far too large" does nothing. Its row is already 16 stopped, 0 noticed, 0.0 mm, and would stay so |
| 4 | Drifting orders, and a joint sensor slipped by one motor turn, pass every layer on every machine | *repairs* has one live test for each, with a hand value (180 mm and 168 mm, 5 %) | **Mostly.** Best guarded of the eight | A new rule catches drift above 1.0 rad/s or on some machines only. Each test plays one machine and one value. The table would say 13, the sentence "every machine" |
| 5 | Both boards gone: 106 of 154 turn bad. A plain relay instead: 1 | *all* `test_numbers_in_the_text` compares with the stored summary. *repairs* `test_every_layer_can_be_taken_away` covers "both boards", **not the relay** | **No**, for the relay | The relay opens 10 ms late, or its coil current dies through a plain diode. See hole 1 |
| 6 | Healthy work was stopped on 1 of 28 machines | *all* pins 392 runs, 28 machines, 14 jobs. *cases* plants a nervous board and checks the exact limits | **Partly** | The simulated person pushes with 10 N.m instead of 20. No test pins the size of that push, and the page does not state it |
| 7 | The fast version tells the truth: same outcome in 52 of 52 | *all* rebuilds the table and checks equal fault values. *image* compares other, shorter runs with real limits (2 mm, 4 A), from a stored file | **Partly** | Agreement falls to 40 of 52. The table then says 40, the heading stays, and no test sets a floor |
| 8 | The prediction is locked, and three machines replay digit for digit | *all* `test_prediction_is_unchanged_and_an_edit_shows` and the replay file's checksum | **Mostly.** An edited file: yes. A mislabelled page: no | Two row names on the page are swapped, "planned stop" and "program frozen". The test looks for three numbers in a row and ignores the name |

## Holes, worst first

### 1. The relay in the simulation is not a plain relay

**Harm: high.** This claim says our boards may not be worth building.

- In `cases/layers.py` the relay row only sets `off=('boards',)` and `alive_ms=inf`. The health wire stays on.
- In `outside/boards.py`, `step()`, the health timer then still works. It drops the brake 0.17 to 0.29 ms after the last pulse (range in `outside/data.py`).
- The brake model is unchanged too. Its coil current dies fast, against 68 V, so the brake grips in 24 to 32 ms.
- A coil with only a diode across it takes 90 to 108 ms. That is our own circuit study, used in *outside* `test_times_are_those_of_the_circuit_study`.
- The stored top speed table shows what that costs. Frozen program: 39 mm in the middle beyond a healthy stop. The same with the slow coil: 258 mm.

**By hand, for a relay that opens 10 ms late at top speed:** 6.25 rad/s x 0.4 m x 0.010 s = 25 mm. That alone uses up the whole 25 mm allowance, before the arm gains speed in the fall.
A real relay's release time was not looked up here: **unverified**.

**A second difference:** the simulated relay has no memory. If the pulses come back, an armed joint gets its brake opened again. A drive that crashes and restarts could do that. At level 1 a crashed drive never restarts (comment in `cases/level1.py`), and "drive crashes in motion" is not among the 22 faults of this comparison. So the comparison cannot show it.

Confidence: high that the model works this way (code reading). Medium that a real relay would be much worse, because that depends on how it is built.
Affects: VIRTUALJOINT "Which layers earn their place", and any page that repeats "a plain relay does nearly as well".

### 2. Nothing notices that the results are older than the programs

**Harm: high,** because it touches claims 1, 2, 3, 5, 6 and 7 at once.

- Every table stores a short checksum of the programs that made it (`state_of()` in `cases/report.py`).
- No `test_joint_*.py` compares it with today's programs.
- The page rightly says that some tables were repaired in part. The rows not run again rest on a small random replay: 48 rows for the main table.
- File dates suggest that the tables are current today: the newest file that counts is from 19:40 UTC, the repairs from 20:04 UTC onwards. That is a hint, not a check.

### 3. A planted fault that does nothing looks like a success

**Harm: medium to high.** It makes the stop system look tougher than was tested.

- Six rows of the ordered-stop table show 16 of 16 stopped and exactly 0.0 / 0.0 mm beyond a healthy stop, with the fault noticed in 0 or 1 runs. They are: limits far too large, force sensor frozen, force sensor dead, reset lead broken, branch switch stuck closed, output stage ignores off. That is 6 x 16 = **96 of the 444 stops**.
- The two force sensor rows (32 runs) cannot fail by design: `outside/boards.py` says that this sensor stops nothing.
- For "reset lead broken" and "output stage ignores off" a live test does prove that the fault bites: *all* `test_only_the_supply_cut_ends_this_push`. The stuck switch is tested alone in *outside*.
- For "limits far too large" and both force sensor faults, the only live check found is *outside* `test_every_listed_fault_plays`. It asks only that the numbers stay finite.

The same trap exists for layers. Four rows say "0 of 66" when a layer is taken away. `test_every_layer_can_be_taken_away` covers 5 of the 13 removals. The own watchdog, reset lead and stop wire are shown to matter only in a stored table.

### 4. Sentences are not tied to their tables

**Harm: medium.** A reader remembers the sentence.

Not checked by any joint test found: "on every machine", "up to 19 cm", "noticed in only 285" (no second count), "1 of 20" from a reviewer, "three of those four were already past 25 mm", "48 V instead of 41 V" without the clamp, and the row names of the prediction.

### 5. The level comparison has no pass mark

**Harm: medium.** 52 of 52 also sounds stronger than it is. Four of the 52 are "no effect" at both levels. The outcome "stopped" hides differences such as 86 ms against 52 ms until somebody noticed a frozen angle sensor. The page does give the 17 mm.

### 6. "Top speed" and "a person pushes" are not pinned

**Harm: low to medium.** Today both are right. The stored speeds lie between -6.27 and -6.53 rad/s. By hand the peak of this smooth move is 15/8 x 1 rad / 0.3 s = 6.25 rad/s.
No test or table was found that searches for a worse moment. The page heading says "the worst moment"; the code says, more carefully, "the worst moment we know".

## Tests to add

Each should be shown to fail once with its false world before it is trusted.

1. **Relay is what it says** (live, light). Play "drive program frozen" on one moving machine with the relay row. Demand that only the health timer acts: no reset, no supply cut, no watcher line. Then give it 10 ms extra delay, and separately the slow coil. Demand that the hand goes further each time, by at least 15 mm at top speed for the 10 ms.
2. **Relay forgets** (live, light). Stop the pulses for 5 ms, then let them return. Record whether the brake opens again, with the relay and with the boards. The page should state the answer.
3. **Results are fresh** (stored, light). For each table, compare the newest stored checksum with `state_of()`. If they differ, fail with the text "tables are older than the programs". Allow an exception only with a written reason and a replay of at least one row per kind of fault.
4. **Every fault bites** (live, light). For each kind in the fault list, name one situation where it must change a reading. For "limits far too large": a joint driven off its path, noticed without the fault and not noticed with it. For a frozen force sensor: its reading stops changing. A kind without such a situation fails the test.
5. **Every layer removal bites** (live, light). Extend `test_every_layer_can_be_taken_away` to all 13 rows of `layers.OFF`. Use the setups of `backups.py` for the quiet ones.
6. **Count the ordered stops apart** (stored, light). Recount the 285 without `report.py`. Also count the stops whose fault cannot touch a planned stop, and print that number on the page beside 444.
7. **Sentences follow tables** (stored, light). Demand 16 of 16 missed for both faults of claim 4 before the words "every machine" may stand. Check "19 cm" against the largest stored value (187 mm).
8. **Prediction rows keep their names** (stored, light). Match each page row by name and numbers together. Also demand that the checksum printed on the page is the start of the file's.
9. **A pass mark for the two levels** (stored, light). Fail under 50 of 52 equal outcomes, over 20 mm difference in movement, or if fewer than 40 runs were stopped at both levels. These limits are **our choice**, set after seeing the numbers.
10. **Top speed is top speed** (stored, light). Every row of the fast table must have a speed between -5.9 and -6.9 rad/s.
11. **The push has a size** (light). Demand that the peak of "person lifts" and "person pushes down" is 20 N.m, 50 N at the hand, and print it on the page.

## Experiment cards

**A. How slow may the relay be?**
- Question: at what delay does the plain relay stop being nearly as good as the boards?
- Why: it decides whether the first joint needs our stop board or a bought relay.
- Method: repeat the relay row on the same 7 machines and 22 faults with 0, 5, 10 and 20 ms extra delay, then with the slow coil. Add "drive crashes in motion" with a drive that restarts.
- Expected by hand: about 2.5 mm more for each ms at 6.25 rad/s, less at slower moments. So many fast runs pass 25 mm near 10 ms.
- Would change our minds: under 5 of 154 runs turn bad at 20 ms.
- Load: heavy. Priority: **high**.

**B. Is top speed really the worst moment?**
- Question: which strike time gives the longest distance beyond a healthy stop?
- Method: one nominal machine, "drive program frozen" in the fast lowering, struck every 20 ms from 0.55 to 0.85 s.
- Expected by hand: the largest value lies near 0.70 s, or slightly before it, because the arm still falls for 24 to 32 ms before the brake grips.
- Would change our minds: another moment is more than 20 % worse.
- Load: light. Priority: medium.

## What is already good

- **The two unseen faults** are kept as named holes, each with a hand value.
- **The cut supply wire** has the old bug planted again, and an energy account checked over more than 1,000 stored runs.
- **The supply cut as last resort** is played live both with and without the cut, and the leftover power is checked by hand within 10 %.
- **The list of falling arms** is written out a second time in the test. Nobody can quietly move a bad fault into it.
- **The prediction is in Git.** The page says to commit it before ordering. The same checksum is in commit `f9445748` of 2026-12-22, about two hours after it was made.

## Limits of this review

- Eight claims were chosen. The clash table, the three joints on one branch and the limit code story were not judged.
- Other test files were only searched by keyword, so a guard elsewhere may have been missed.
- Whether the tests pass today is unknown. No project program was run. One `python3 --version` call was made by mistake; it reads and changes nothing.
