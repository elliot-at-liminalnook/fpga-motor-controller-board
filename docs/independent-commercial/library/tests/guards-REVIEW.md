# Second reading of "Do the tests guard the three stop-check pages?"

**The review of the tests holds up. Of its nine holes, eight are confirmed and one is only partly right.** Two confirmed holes are worse than it says. One of its eight claim ratings is wrong: the 30% result in [CURRENTCHECK](../../topics/CURRENTCHECK.md) has no live guard.

Second reading of [guards.md](guards.md), written 2026-12-23. **Method: code and stored results only.** We ran no test and planted no bug. All project numbers here are simulation, not measurements. We found no wrong number on the pages in the parts we compared.

**Terms.** A *live test* runs the simulation again. A *file test* only reads stored results. A *positive control* is a run where the check must act, to prove that it was on.

## Verdict per hole

| # | Hole | Verdict | What the code shows |
|---|---|---|---|
| 1 | Angle and inductance terms never checked by hand | **Confirmed, and worse** | The file test compares two stored columns. It cannot see a change in the formula at all |
| 2 | "Pause" against "torque lost" not tested | **Confirmed, and worse** | The stop reason the tests read is 31 in both cases |
| 3 | Fresh 200 machines have no positive control | **Partly refuted** | Two sister batches from the same runner did stop, and the same test asserts them |
| 4 | Skipped tests pass; key results carry no fingerprint | **Confirmed** | Five tests can skip. There is also a stale-program gap, below |
| 5 | Slip threshold tested without load | **Confirmed** | `test_slip` passes 0 A for every motor and size |
| 6 | Calibration error not shown to matter in this bench | **Confirmed** | The setting reaches the copied joint model, but no test in the suite varies it |
| 7 | Tighter current limit of Revision E not watched | **Confirmed** | `test_a_tighter_limit…` scales both limits but reads only the winding share |
| 8 | Some page numbers not compared | **Confirmed, low harm** | Only "Reversed, worst" is tested, in four rows |
| 9 | Noise test is wide | **Confirmed** | 29.2 expected, 13.0 to 45.4 accepted. Half, 14.6, passes |

**Confidence:** high for what each test asserts. Medium for "would slip through", because nothing was planted.

## Where we differ from the first reading

### Hole 1: the file test is no guard on the formula

- `test_the_formula_is_not_far_below_the_real_check` reads both numbers from [windings.json](../../../../independent/commercial/studies/falsestop/results/windings.json). It never calls the formula.
- So a halved angle term in `rates.py` changes nothing in that test today. The "7 + 5 = 12 points, under 16.5" sum applies only after the study is run again.
- After a rerun the loss would be 5 points at most. The formula adds the angle gap at a right angle to the resistance gap, so the real loss is usually smaller. The conclusion stands.
- **The hand numbers are right.** Elbow, 2,000 electrical rad/s, 0.05 rad: gap 100. Room 1.5 V / 0.00195 V·s = 768.5, plus a tenth of the speed, 200. Share 10%.
- **A trap for the new test.** The formula takes the *check's* inductance as nominal and scales the true one. `winding.c` takes the *true* one as nominal and scales the check's. With 30% error the same words mean a gap of 0.30 L in one and 0.23 L in the other (1 − 1/1.3). The existing resistance test converts between the two. The comparison in `windings()` does not, for inductance.

### Hole 2: the reason code cannot tell the two apart

- In [duty.cpp](../../../../independent/commercial/studies/falsestop/duty.cpp) (`Arr::tick`), a stop by the drive's own jump check is passed to the card as a fault-wire signal. It then reports reason 31, just like noise on the wire.
- Only the jump-check stop takes torque away at once. The tests read time, reason and once the joint. They never read the fifth field, which holds the torque flag.
- **A positive control already exists.** `test_a_gear_does_not_untwist…` runs arm 181 of stream 71 with an old flaw switched back on. The jump check stops it. By reading, its flag must be 1. This answers the "unverified" in proposal B.
- **The count is also guarded less than stated.** The live test repeats one of the three stops, arm 36. The other two, arm 176 of stream 71 and arm 167 of stream 72, exist only in the file.
- Today all three stored flags are false, as the page says.

### Hole 3: a dead check would be noticed, a fault in that one batch would not

- `more()` in [stops.py](../../../../independent/commercial/studies/currentcheck/stops.py) runs the fresh 200 and the sister batches with the same code, the same x1 library and the same setting, 2 times.
- With small motors, 43 of 60 machines were stopped by the check. With M83 near top speed, 16 of 60 were.
- The same test asserts 60 of 60 "crashed or stopped" for the small motors. Without the check that batch had 0 crashes. A dead check would therefore fail this test.
- Two live tests on the falling joint also use the x1 library, at 1.5 and at 2 times.
- **What remains:** nothing shows that the setting reached the fresh batch itself, and the file does not say which library made it. Crashes are not asserted there either. The file shows 0.
- **So priority 1 is too high for the heavy rerun.** One live x1 machine on this bench, stopping at 1.5 and not at 2, is enough for now.

### Claim 6: "at 30%, the check makes no difference" is not guarded live

The first reading says "yes, if the live test runs". We disagree.

- The live test plants **20%** on a **holding** joint. The page's sentence is about **30%**.
- At 30% the check at 2 stopped all 20 holding joints. The hand test even requires that.
- The 16 machines it missed at 30% were all **lowering**. The worst is machine 2416: 137 mm, with a peak of 88 A against the 120 A limit.
- So the headline rests on lowering joints, and only stored rows guard it.
- **Type:** stored results of our simulation, [partial.json](../../../../independent/commercial/studies/currentcheck/results/partial.json). **Confidence:** high.

## Holes the first reading missed

1. **Old compiled programs can answer for new source.** `setUpModule` in the FALSESTOP tests builds only when a program is missing. GUARDPACK's does the same, plus one search for the text `gear_lag`. Change the source, keep the build folder, and the "live" tests run the old program. The slip tests are safe, because they compile the check fresh. The falling-joint bench is safe for the joint model, because it names the program by a hash of its source.
2. **The x1 library on disk is not compared with the build record.** `test_results_belong_to_this_patch` compares the patch with `build.json`. No test hashes the library that the live tests load. We hashed it by hand: it matches today.
3. **The 30% lowering case,** above.
4. **The three-joint arm sentence in CURRENTCHECK** (41, 5 and 11 mm) is not compared with its file. By eye it matches: 40.5, 5.4 and 11.0.

For hole 8 we also compared all seven numeric rows of the first falling-joint table with `joint.json`. All match.

## The three tests to write first

All three are light, by estimate: about a minute each on one thread.

### 1. Angle and inductance by hand (proposal A, corrected)

- **Question:** does the formula weigh these two errors as the real check does?
- **Why:** the rule "know the angle to 0.25°" rests on it. With half the weight, the real need would be about 0.13°.
- **Method:** elbow motor, 2,000 electrical rad/s, limit 1.5 V plus a tenth of the speed. Run the formula **live** and the real check. First 0.15 rad of angle error at almost no current. Then 20 A with the check's inductance 30% too high and no angle error. Convert the inductance between the two conventions.
- **Expected by hand, angle:** 300 / 968.5 = 0.31.
- **Expected by hand, inductance:** gap 0.3 × 53.2 µH × 20 A × 2,000 / 0.00195 = 327. Room 968.5 + 0.3 × 0.091 Ω × 20 A / 0.00195 = 1,248. Share 0.26.
- **Take off first:** the formula's own 5% and 0.04 allowance.
- **Would change our minds:** a difference above 0.03. A planted half-weight must fail.

### 2. Pause or torque lost (proposal B, with its control)

- **Question:** did the three stopped arms keep their torque?
- **Why:** the page's correction of 2026-12-23 depends on this flag alone.
- **Method:** require flag 0 for arm 36 in the live test. Require flag 1 for arm 181 with the old flaw on. Require three stored flags false, and the page's words to match.
- **Expected:** 0, 1, and three times false.
- **Would change our minds:** a 1 on any of the three arms. Three real losses would be 2.5 per branch in 500 hours, four times the mark of 0.632.

### 3. A lowering joint at 30% (new)

- **Question:** does the check at 2 really miss a weak wrong output on a moving joint?
- **Why:** the page calls this the bigger hazard, and no live run covers it.
- **Method:** machine 2416, 8:1, 30% reversed, as sold and with the check at 2. Then the same machine at 100% as the positive control.
- **Expected from the stored rows:** the same travel in both 30% runs, peak near 88 A, and the outside watcher ends them. At 100% the drive ends it.
- **Would change our minds:** the drive stopping itself at 30%, or a clear difference between the two runs.

**Do this alongside; it is a change to the runner, not a test.** Let `bin/check` print skipped tests and report "incomplete" when there are any. Let both `setUpModule`s rebuild when a source file is newer than its program. This closes most of hole 4 without a heavy rerun.

## What this second reading does not cover

- We did not read every line of the simulators, and we did not run anything.
- "Must be 1" for arm 181 is our reading of the code, not an observed value.
- We did not repeat the first reading's search of every other suite. We searched the test folder for the page names, the torque flag and the calibration setting.
