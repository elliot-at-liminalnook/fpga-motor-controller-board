# Attack on the landing-catch desk review

**Verdict: none of the seven main bugs could be refuted. Two of the first reader's predictions about their effect are too confident. We found eight more, three of which change how a published table reads.** The main advice survives: fit the 46 mm block, tie the windings, keep the brake for holding.

This was reading and hand arithmetic only. Nothing was run. Project numbers are **our simulation** or estimates.

Target: [landcatch.md](landcatch.md). Code: `independent/commercial/studies/landcatch`. "Page" means `topics/LANDCATCH.md`. Line numbers are from 2026-12-23.

**Words.** *Fold*: how far the leg has shortened. *Notice*: the moment the stop electronics learn of the fault. *Hit*: the leg reaches its hard stop faster than 0.3 m/s. *Held*: the page's "held still". *Air rows*: the stored runs whose fault comes in the last 160 ms of flight (`rough.json`).

## The reported bugs

|Bug|Verdict|What we would change in the report|
|---|---|---|
|1. "35 to 76 mm" keeps the motor pulling|**Upheld**, high|The corrected sum leaves out the braking distance|
|2. Slowest landings are not that slow|**Upheld**, high, small effect|Nothing|
|3. "Ended still" uses the highest hop|**Upheld** for code and heading|"More machines would count as still" is **unclear**|
|4. Oil block and damper sit at the limit|**Upheld** as a weak test, not a code error|Even the strongest part in tolerance settles above the limit|
|5. Zero hits can hide a worse blow|**Upheld**, high|A same-machine comparison exists, and it is stronger|
|6. Only the first touch is judged|**Upheld** for code, effect unproven|Nothing|
|7. Block energy is the part kept|**Upheld**, already known|It is also summed over all bounces|
|8. Smaller points|**Upheld**, all five|Two corrections below|

### Bug 1: upheld, and the stored runs fit better than reported

- `sim.c:55` and `:59` set the motor force to zero at the notice. `gait.py:17` applies it for the whole delay.
- Our sum: 298.8 N ÷ (0.381 + 3.991) kg = 68.3 m/s². Page's way: ½ × 68.3 × 0.047² = 75.5 mm. Correct way: 9.9 mm + 1.16 m/s × 30 ms = 44.7 mm.
- **Missing piece:** the brake then needs distance too. At 1.16 m/s that is 4.37 × 1.16² ÷ (2 × 343 N) = 8.6 mm.
- **Check:** with braking distance, and with or without 2.9 mm of gravity, we expect 30 to 35 of 96 machines at the stop. The first reader's 20 left this out. `gait.json` has 26 hits + 9 soft = 35.
- **Better sentence:** "about 4 to 45 mm before the brake grips, and up to about 10 mm more while it stops".
- `test_soft_landing_does_not_save_the_brake` asserts 35 and 76 mm, so it must change with the page.

### Bug 2: upheld

- With a 4 mm gap: √(0.05² + 2 × 9.81 × 0.004) = 0.28 m/s, reached after 24 ms. The code uses 80 ms.
- The stored rows agree that the columns are one test: 26, 28 and 28 hits at 0.05, 0.2 and 0.4 m/s.
- The air rows are not affected. `rough.py:37` includes gravity.

### Bug 3: the heading is wrong, the prediction is not proven

- `sim.c:100` keeps the highest hop after the fault. `model.py:113` fails the leg for it. Upheld.
- **The "3 % left after 0.7 s" sum does not cover a hopping leg.** The foot's damper works only while the foot is on the floor.
- By hand, with 12 % damping each floor contact returns 68 % of the speed, so each hop is 47 % as high as the last.

|First hop|Time from lift-off until hops are about 1 mm|
|---:|---:|
|11 mm|about 0.5 s|
|40 mm|about 1.0 s|

- A run ends 0.7 s after the notice. A leg that hops 40 mm would still be hopping. The hop heights were not stored, so nobody can say which case is common.
- **A trap for the fix:** the existing end test, fold swing over the last 100 ms, cannot see a leg with a gripped brake hopping as one stiff piece. Use foot height or body speed. `sim.c:103` already computes the body's top speed in the last 40 ms, but the verdict ignores it.

### Bug 4: upheld

- Oil block, strongest part (750) under the lightest body (7.2 kg): √(70.6 ÷ 750) = 0.31 m/s. Still above 0.3 before friction.
- The block is also too short to slow the leg that far. Excess speed squared fades over about 12 kg ÷ (2 × 600) = 10 mm, and the block has 25 mm.
- Damper: `pick.json` has 5 of 24 hits with a top arrival of 0.342 m/s. `tune.json` has 0 of 24 at 500 N·s/m. Both confirmed.
- The page says the damper alone "lets the leg sink to the stop", so it does not hide this.

### Bug 5: upheld, with better evidence

- The first reader compared different machines. `fail.json` has the same 96 machines in two rows, gear broken, 1.8 m/s:

|Fitted|Hits|Middle leg force|Largest leg force|
|---|---:|---:|---:|
|Windings, block missing (bare stop)|96 of 96|1,286 N|1,721 N|
|Windings + TS35-19|0 of 96|1,545 N|2,209 N|

- **Why:** the scaled TS35-19 curve starts at 1,357 N ÷ 2.59 mm = 525 kN/m. The model's "hard stop" is rubber-faced at 300 kN/m (`model.py:16`, an estimate). The bought block is stiffer than the stop it protects.
- So the bare-stop forces on the page may be too low for a metal stop.

### Bug 6: upheld, effect unproven

- `sim.c:78` stores the first contact only, and `model.py:113` does not ask whether it came before the fault.
- At 1.8 m/s no healthy leg of 48 touched the stop (deepest 62.8 mm). At 2.4 m/s, 45 of 48 did. So only no-block rows from 2.4 m/s are open to it.

### Bug 7: upheld, not new

- `sim.c:97` adds force × movement both ways and never resets. The figure is energy kept, summed over every squeeze.
- [The landing review](../landing/SECOND.md) already bounds energy in: with a broken gear, at most 10.5 J at 1.8 m/s and 26 J at 3.0 m/s.

### Bug 8: two corrections

- **One-way friction** can hide up to 228 N, not 190 N. The part's tolerance is ±20 % (`model.py:71`).
- **"Sinks" deserves high confidence,** see new bug D.
- One open wire: we get 55.7 % against a true 50 %. Upheld.

## New bugs

### A. The "wrong way" column of "held still" mostly measures the motor lifting the foot

- **Where:** `sim.c:100`, `model.py:113`; page tables "held", "bounce" and "adds".
- **Does:** counts any foot height above 10 mm after the fault as a hop. A motor pulling the wrong way lifts the foot before any catch may act.
- **By hand, tied windings:** they stop the leg with a time constant of 4.37 kg ÷ 426 N·s/m = 10 ms. The foot passes 10 mm if the notice takes longer than about 9.5 to 12 ms. That is 33 to 50 % of machines, or 67 to 100 of 200. Stored: 89 of 200.
- **Stored proof, same 100 machines at 1.8 m/s:**

|Held, motor pulling the wrong way|Fault while landing|Fault in flight|
|---|---:|---:|
|Windings + 25 mm block|55|99|
|Damper + 25 mm block|21|100|
|Full set|2|0|

- **Moves:** the 111 for windings and 64 for the damper are not bouncing. The brake's real hopping still shows in the "torque gone" column: 200 held without it, 0 in the full set.
- **Confidence:** high.

### B. The "largest leg force" column hides what the failed part did

- **Where:** `page.py:23` and `:58` take the largest force over all faults. A broken gear nearly always wins, and nothing on the motor side matters then.
- **Result:** five different rows of the "When the catch itself fails" table show the same 883 N. The real differences are in the wrong-way runs:

|1.8 m/s, `fail.json`|Page shows|Wrong way only|
|---|---:|---:|
|Windings + block|883 N|488 N|
|Windings through diodes + block|883 N|540 N|
|One wire open + block|883 N|636 N|
|Tied 10 ms late + block|883 N|751 N|
|Brake + block|883 N|790 N|

- The score table does the same: brake + block and windings + block both show 932 N, but wrong way gives 804 and 521 N.
- **Moves:** late tying costs 54 % more force, and one open wire 30 % more. The page says they "hardly show" in hits, which is true, but its force column suggests they cost nothing.
- **Fix:** one force column per fault. No new runs needed.
- **Confidence:** high.

### C. "Torque gone or stuck" is the larger count, not the machines hit by either

- **Where:** `page.py:17` uses `max`. The heading promises "or".
- **Stored lists give:**

|Cell|Page|Machines hit by either|
|---|---:|---:|
|Planned brake, 1.8 m/s|183|185|
|Planned brake + block, 3.0 m/s|4|5|
|Planned brake + block, 3.6 m/s|133|137|

- All zeros stay zero. **Confidence:** high. **Effect:** small.

### D. With a broken gear, "sinks" is the phase of a bounce

- **Where:** `model.py:113` compares the mean fold of two neighbouring 50 ms windows, and counts only the folding direction.
- **Stored proof:** windings + spring + block, gear broken, 1.8 m/s, same 100 machines. Fault while landing: 100 "sink", 0 "hop". Fault in flight: 0 "sink", 100 "hop". Only the timing changed.
- **Why:** 8 kg on a 2.5 kN/m spring swings with a period of about 0.36 s. The last 100 ms catch it going down or up.
- **Moves:** no published table prints "sinks". Do not quote it. **Confidence:** high.

### E. "Held still" rewards a leg that has collapsed onto its block

- Tied windings sink at 0.179 m/s, so they use up 65 mm in about 0.36 s. The run lasts 0.7 s.
- The 200 of 200 "held" legs are therefore fully folded, lying on the block. A braked leg may stand higher and lose its place for one hop.
- The page mentions short legs only in its last section. The table should show the final fold beside "held".
- **Confidence:** high for the mechanism. The final fold was computed (`O_SEND`) but not stored.

### F. The earliest fault moments are cut off

- **Where:** `model.py:52` cannot start a fault before the run starts, 1 to 4 mm above the floor.
- At 1.8 m/s that is 0.6 to 2.2 ms before touchdown, not the 10 ms that `study.py:11` asks for. About four in ten first moments are moved to the start.
- The test `test_faults_cover_the_whole_landing` checks the request, not the time used.
- **Effect:** small. The air rows cover earlier faults. **Confidence:** high.

### G. The healthy drive does not know about the one-way friction

- **Where:** `sim.c:53` subtracts `S_FF`, and its comment says the drive knows the friction. No Python file ever sets `S_FF`, so it is always zero.
- **Effect:** friction legs may stand less folded than intended, which would flatter those rows. The idea was rejected anyway. **Confidence:** high for the code, low for the effect.

### H. Fixing `sim.c` or `model.py` breaks the freeze

- `frozen.json` stores hashes of `sim.c`, `model.py` and `fail.py`. A test fails if one byte changes, and its text demands a new scoring stream.
- So bugs 3, 6, 7 and D cost a full new scoring round. Do them together, once.
- Bugs 1, 5, B and C, and new labels for 2, A and E, need only `gait.py`, `page.py`, the page and its tests.

## Final ranking

|Rank|Bug|Why here|Cost|
|---:|---|---|---|
|1|1: 35 to 76 mm|A wrong explanation that a test protects|Text and one test|
|2|B: one force column hides the faults|Hides a 30 to 54 % rise|`page.py` only|
|3|A + 3 + E: "held still"|The table mixes foot lifting, old hops and collapsed legs|Relabel now, new runs later|
|4|5: no force limit beside the hits|The short block looks perfect and hits hardest|`page.py`, plus a chosen force limit|
|5|7: energy kept|Compared with a rating for energy in|Text now, `sim.c` later|
|6|C: "or" means "larger of"|Three cells off by 1 to 4 machines|`page.py` only|
|7|2: speed labels|Two columns are one test|Relabel|
|8|6: first touch only|No visible effect shown|With the next scoring round|
|9|4, D, F, G, rest of 8|Little or no effect on a published claim|With the next scoring round|

## Experiment card

- **Question:** does a braked leg come to rest, how high does it hop, and how folded does it end?
- **Why it matters:** bugs 3, A and E all block the claim that the brake keeps the leg from resting.
- **Method:** new seeds. Store hop height after the catch acts, time until hops stay under 1 mm, final fold and energy into the block per squeeze. Run 1.5 s after the notice.
- **Expected by hand:** a 40 mm first hop is quiet after about 1.0 s, an 11 mm hop after about 0.5 s.
- **Would change our minds:** braked legs still hopping above 10 mm after 1.5 s.
- **Load:** heavy. **Priority:** high, and it should carry every `sim.c` fix at once.

## What this review does not cover

- `on_joint.py` was read, but not the joint code it patches.
- We did not check catalogue numbers against the makers' sheets.
- Hand sums use one middle machine, so they predict counts only roughly.
