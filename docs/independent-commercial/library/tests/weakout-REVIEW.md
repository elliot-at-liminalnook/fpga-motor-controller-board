# Second reading: test review of the weak wrong voltage

**Seven of the eight holes are real. Hole 8 is real but harmless. The first review also missed a test file that already guards three of its claims.** I found six more holes. Two matter now: the live tests on this computer run a different firmware draft from the published one, and Revision E's 53% rests on alarm limits that stop healthy hot motors.

Written 2026-12-23 from reading code and stored results. I ran no test and planted no bug, so "would pass" is a prediction. Every number is the project's own simulation or estimate.

- First review: [weakout.md](weakout.md)
- Paths below start at `independent/commercial/`.
- **Off the plan:** how far the hand ends from its planned path. **Extra travel:** how much further the joint turned than in a healthy stop, times 0.4 m.
- **Pinned:** a test compares the number with a stored value and fails if it changes.

## Verdict per hole

| # | Hole | Verdict | What the code shows |
|---|---|---|---|
| 1 | The distance cannot see travel along the path, and a main page misstates it | **Confirmed, and wider** | See below |
| 2 | No live fault test lowers the joint or uses 15:1 | **Confirmed** | `tests/test_weakout.py`, class `Joint`: machine 1, default gear 8:1, only `hold` and `lift`. The rows show 10 notices over 2 ms: 7 lowering, including the six slowest, and 3 holding at 15:1 |
| 3 | No test reads the page's numbers | **Confirmed for WEAKOUT.md only** | `test_page` checks a date, the last heading and "32 ms". But `tests/test_fresh2.py` does check sentences on the two main pages, see below |
| 4 | Stored results are not tied to the program | **Confirmed, and it has already happened** | See new hole A |
| 5 | A missing build gives a green result | **Confirmed** | 7 tests in `Joint` and 2 in `Healthy` are skipped. `bin/check` looks only at the exit code. `studies/fresh/suites.py` does name skips |
| 6 | The patch file is not tested here | **Confirmed** | The cover from `test_joint_image.py` is thinner than stated. It uses an image built earlier, with patch 0007 on top and room for a hot winding switched on. A changed 0006 shows only after a rebuild |
| 7 | The page's corrections have no test | **Confirmed** | `results/forms.json` holds an unfinished rerun of some of them, with 1 to 5 machines per case in the parts I read. No test or page uses it |
| 8 | The credit study uses another moteus setting than the page | **True, but it cannot change the shares** | See below |

### Hole 1 is wider

- **The first review's numbers hold.** 32 of 60 healthy stops score 0.0 mm. On both good drives, 320 of 600 fault runs at 12 to 50% also score 0.0.
- **WHERE-CUSTOM.md has the same problem.** It says Revision E's newest loop "stayed within 4 mm of a healthy stop" and that moteus "did the same". It does give extra travel beside it, but as 86 mm. The stored worst is 102 mm.
- **"Within 4 mm" also needs its range.** RECOMMENDATION.md puts it beside "all 960 faults", but it holds only for 12 to 50%. At 5% reversed, machine 31007 on moteus ends 60.21 − 55.04 = 5.2 mm further off the plan.

### Hole 8 cannot change the shares

- `studies/shake/model.py` (`faults`, `worst`) keeps only the **worst** fault of each joint. The credited distances are lower than other faults already in the table:

| Joint | Credited, mm | Worst other fault, moteus / Revision E, mm |
|---|---:|---:|
| Leg | 33.7 and 34.2 | 43.25 / 41.86 |
| Arm | 9.6 and 13.6 | 24.64 / 24.64 |

- So any credited leg distance below 41.86 mm, and any arm distance below 24.64 mm, gives the same shares.
- **The two equal shares of 0.53224 look like chance.** One is moteus with both fixes, the other Revision E with only its own. They are different fields, and each set of four shares adds up to 1. A copied number would break one of the sums.

## The guard that the first review missed

`tests/test_fresh2.py` (`test_work_again`) recomputes 25 published numbers from the stored files and compares them exactly. That changes three rows of the first review's table:

| Claim | First review | Corrected |
|---|---|---|
| 4, believed voltage | Lateness and distances not guarded | Pinned for both rules together: 197 of 240, 45 after 2 ms, slowest 94 ms, worst 103 mm. Also 103 and 118 of 240. **Still open:** 161 and 165 mm |
| 6, moteus slower at its worst | No guard | Extra travel pinned: 102.3 and 6.8 mm. **Still open:** 28 ms, and any live check |
| 8, credit shares | Partly | 53% and 28% are pinned, and drawn again with new random numbers. **Still open:** the 53% for Revision E alone has only the repeat in `test_weakout_credit.py` |

**This guard has a limit.** It notices a changed store or a changed sentence. It cannot notice that the simulation would now give something else. It also records "86 mm" as "does not hold" and still passes, so a known wrong sentence stays green.

## Holes missed

**A. The live tests here run another draft of the rule.** *(code reading; high confidence)*
- The published rule is `studies/weakout/ext_asked.h`. The source tree that the build left in `build/weakout/moteus/alone/fw/` holds a later draft with a new setting, `error_ohm`.
- That tree and the three moteus libraries carry the same minute, 11:44 on 2026-12-22. The stored hashes in `build.json` are from 09:53.
- The new setting is 0 unless set, and `joint.py` never sets it. By reading, the rule then acts the same.
- So the published results are probably still right, but a pass here is not a pass of the published file. I did not compute the hashes.

**B. Revision E's credit uses limits that stop hot, healthy motors.** *(stored results; high confidence in the numbers, medium in the meaning)*
- The credit gives moteus the version **with** room for a hot winding, and Revision E the version **without**.
- With Revision E's hot version, the worst leg ends 134.3 mm off the plan (30% reversed, `leg_20ms.json`). Without any fix it is 133.9 mm. So that version earns no credit on the leg.
- `test_leg_numbers_are_the_runs` even requires more than 130 mm there. Neither WEAKOUT.md nor SHAKE.md says so beside the 53%.
- By hand, "only Revision E's fix works" would then fall from 53% towards the 21% of "neither". This needs one light run to confirm.
- Those hot limits come from an unfinished draft. Better ones may exist.

**C. The arm distance in the credit is not a worst case.** *(stored results; high confidence)*
- `credit.py` adds the worst extra to 8.2 mm, "a healthy stop". But the worst healthy arm stop is 23.5 to 24.0 mm in this study, and 14.1 mm in the 20 ms arm study.
- I could not trace the 8.2. It equals the *typical* healthy stop of Revision E's **early** loop.
- With 14.1 mm the credit would be 15.5 and 19.5 mm. Both stay below 24.64, so the shares do not move.
- The first review's proposed test 9 would therefore fail: in `faults.json` neither credited drive has a healthy arm stop of 8.2 mm, typical or worst.

**D. The arm numbers are not just unchecked, they do nothing.** *(code reading; high confidence)*
- The first review says a typing error would move the saved and repeated shares together. It would move neither. No test of the shares can ever guard these inputs.

**E. The limits of the two rules are only partly checked.** *(code reading; medium confidence)*
- The first review names `error_ratio`. The same holds for the smoothing time, the 50 A and the 12 steps: no test compares the stored values.
- Some live tests would notice large changes, because they set time limits.

**F. The healthy live test covers one machine and one kind of work.** *(code reading; high confidence)*
- It runs machine 0 with hard current steps. High speed, half supply, supply jumps and the voltage limit are only in the stored table.
- So a later change that trips only in those cases would pass the live test.

## The three tests to write first

**1. The program under test is the published one (light).**
- Compare the three moteus libraries with `build.json`. Compare the built `ext_asked.h` with the study's file.
- Expected today: **it fails**, because of hole A. Rebuild with `studies/weakout/build.py`, then it should pass.
- Planted fault: one changed byte in a copy of the header.
- Why first: until it passes, no live result speaks for the published rule.

**2. A lowering joint with the 15:1 gear, live (some minutes).**
- Use a development machine, 12% reversed, on which the voltage rule needs more than 2 ms. Finding one takes a few runs.
- Require notice within 15 ms and extra travel under 40 mm. These are the first review's limits, above the stored 8.9 ms and 26 mm.
- Check the travel, not only the distance off the plan, which reads 0.0 here.
- Planted fault: `error_ratio` 0.5 instead of 0.05.

**3. The page's main table and the "4 mm" sentences (light).**
- Work out every cell of the seven-row table from the rows of `faults.json` and compare it with WEAKOUT.md.
- For the two main pages, require the range "12 to 50%" and the words "off its path" beside "4 mm", and 102 mm for the worst extra travel.
- Expected today: the second part **fails** until the pages are corrected.
- Planted fault: one changed digit in a copy of the page.

## Experiment card: Revision E's credit with room for a hot motor

- **Question:** what is Revision E's share if its monitor must also leave hot motors alone?
- **Why it matters:** 53% is the strongest number for a custom drive in this study.
- **Method:** in a copy of `credit.py`, set Revision E's leg distance to 134.3 mm and run the four cases again.
- **Expected by hand:** a little above 21% for "only Revision E's fix", and a little above 19% for "both". Those are the stored shares without its fix. The arm credit stays in, because no hot arm run is stored.
- **Would change our minds:** a share above 40%.
- **Load:** light. **Priority:** high.

## Not covered

- I did not judge the motor, gear or brake models.
- I did not check the "over 10 mm extra" counts of the other five drives, or the bench numbers in the healthy table.
- I did not work out whether `test_joint_image.py` would notice `error_ratio` 0.5. Neither did the first review.
