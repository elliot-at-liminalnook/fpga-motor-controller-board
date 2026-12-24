# Test review: catching a landing leg

**Verdict: the tests guard the simulation program well and the page's advice only partly.** Two of the eight main claims are well guarded: the block works alone, and 46 mm beats 25 mm. The speed limit of 1.8 m/s has no guard at all. One claim about the block's energy is wrong today, and its test keeps the wrong meaning in place.

Read only. No test was run, so "would pass" is a prediction from reading. All project numbers are **our simulation** or estimates. Nothing was measured.

Read: `topics/LANDCATCH.md`, `tests/test_landcatch.py`, the source files of `studies/landcatch`, and the stored results named below. State of 2026-12-23. "Line" means a line of the test file.

## Words

- **False world:** the claim is wrong, but every test still passes.
- **Stored check:** a test that compares the page with a saved result file. It cannot see a mistake that was already there when the file was made.
- **Rerun:** a test that computes some machines again and compares them with the file.
- **Frozen hash:** a fingerprint of `model.py`, `sim.c` and `fail.py` (line 102). It shows that they did not change after scoring. It does not show that they were right.

## The eight claims

| # | Claim on the page | Guard | Would it fail if the claim were false? | A false world that slips through |
|---|---|---|---|---|
| 1 | The full set kept 200 of 200 legs off the hard stop up to 1.8 m/s, for every failure | Stored sum is zero (line 152). Rerun of 3 machines, one failure kind, one speed (line 146) | **Partly.** A nonzero stored count fails. The rerun only asks for "not more than stored" | `built.json` made with one moment of failure instead of eight. Only `score.json` has its number of runs checked (line 105) |
| 2 | The planned brake is too late: 183 of 200 hit at 1.8 m/s with torque gone or stuck, 200 for the other two kinds | Rerun of 24 machines, exact hits, at 1.2 m/s, wrong way only (line 108) | **Partly.** It repeats our own program with our own grip time | The brake grips the moment it is ordered. Line 54 sets only a latest time, 32 ms after the notice. The pencil sum for the brake has no delay |
| 3 | The block alone works, without signal, power or gear | Stored zero for "only" rows up to 1.8 m/s (line 156). Broken gear, 6 machines (line 90). Pencil sum on the block's curve (line 11) | **Mostly yes** | The broken-gear rerun uses the crush block, not the rubber one. The share of energy the block keeps is never tested. Set it to zero and the energy books still close |
| 4 | Tied windings roughly halve the leg force while the gear is whole | Stored ratio below 0.56 (line 165). Two pencil sums (line 11) | **Only against a changed file.** Both sides of each sum use the same motor constants | The factor 1.5 left out when torque per ampere is turned into magnet strength. Sum and simulation both move from 994 to about 2,240 N and still agree |
| 5 | The brake is why caught legs do not come to rest | Stored counts (line 168). `bounce.py` is imported but never called | **No** | Legs hop once by 11 mm, then stand quietly. The program keeps the highest hop at any time after the fault, so they still count as "not still" |
| 6 | Use this up to 1.8 m/s, because a healthy leg runs out of travel at 2.4 | Only "table equals file" (line 122). No test reads the healthy counts | **No** | `healthy-pick.json` is made again and 10 of 48 healthy legs reach the stop at 1.8 m/s. The table is refilled, the headline stays, all tests pass |
| 7 | The block took at most 14.2 J at 3.0 m/s, and its maker allows 34.5 J per hit | Text equals the stored `block_J` (line 154) | **No. The claim is false now** | This world. `block_J` is energy kept, not energy put in |
| 8 | On the virtual joint, tied windings stop the arm in about half the distance, on all 16 machines | Stored: each machine below 0.7 of the distance and 0.8 of the gear load (line 134) | **Only against a changed file** | The joint model changes and the result is old. The file stores a fingerprint of the joint, but no test here compares it. No test imports `on_joint.py`, which inserts the tying |

**Best guarded of the rest: "46 mm is robust, 25 mm is not".** Line 158 checks the zero sums, the failing cells and the rounded forces. It also reruns one cell on 5 machines, with exact hits.

## Holes, worst first

**1. The speed limit has no test.**
- The page tells a builder where to stop, and that rests on `healthy-pick.json`.
- The margin is thin: the deepest healthy fold at 1.8 m/s is 62.8 mm of 65 mm.
- 0 of 48 still allows up to 7.4 % bad machines: 1 − 0.025^(1/48). The page does not say so.
- Confidence: high. The test file never opens this result.

**2. The energy test protects a wrong sentence.**
- `sim.c` line 97 adds force times movement in both directions. Energy given back is subtracted.
- By hand, from the stored fold of 100.9 mm at 3.0 m/s with a broken gear: the block was squeezed by 35.9 mm. The softest block allowed (half the scaled curve) then takes in about 20 J.
- The stored force agrees. 1,628 N on the stiffest block allowed means at least 18 J.
- So 14.2 J cannot be the energy of the hardest hit. It is still below the 34.5 J rating in this case.
- The [landing report](../landing/REPORT.md) and the [code review](../code-studies/landcatch.md) found this first. New here: correcting the page alone would make line 154 fail, so test and page must change together.
- Confidence: high.

**3. The gain on the joint may be out of date.**
- `on_joint.json` says the joint was not final.
- The joint was declared final later the same day, with changes listed in `build/JOINT_READY`. `joint/run.py` also has a later file time than the result.
- We did not compute the fingerprint again, so whether the numbers move is **unverified**.
- `tests/test_benchday.py` line 356 already has the right check for another study.
- Confidence: high that no guard exists.

**4. Nobody checks the brake's delay by hand.** The whole study exists because of that delay.
- The grip range, 24.28 to 31.85 ms, is typed into `model.py`. Its source is `studies/stopspec/limits.json`. No test here links the two.
- A hand sum with the delay (proposal 4) gives about 80 mm at 1.8 m/s. That is past the 65 mm stop, so it supports the claim.

**5. The motor constants are typed twice.** They stand in `model.py` and in `joint/outside/data.py`. They agree today at 0.083 N·m/A, 24 mΩ and 9.9 µH. No test here keeps them equal. Claim 4 depends on all three.

**6. Seven result files have no rerun:** `pick`, `fail`, `gait`, `bounce`, `healthy-pick`, `on_joint` and `reve_check`. The test file never names `pick.json`, which holds the table that rejects most ideas. None of the seven records which version of the landing program made it. A file left from the first round would pass wherever its numbers fit.

**7. "Still" has no test of its own.** Line 75 tries a hit, a soft arrival, a sinking leg and a held leg. It never tries a hopping one.

**8. The pencil test for soft landings leaves the motor on.** Line 138 compares with a run whose notice comes after 1 s. The page's "35 to 76 mm" needs the motor switched off at the notice. The code review gives about 4 to 45 mm.

## Proposed tests, in words

"Light" means seconds of computing. We estimate the loads and have not timed them.

| # | Test | Passes when | Must fail when | Load | Priority |
|---|---|---|---|---|---|
| 1 | Read the healthy table. Rerun its 48 machines at 1.8 and 2.4 m/s | The advised speed is the highest with no contact. The counts match exactly. The page prints the 7.4 % limit | One healthy leg reaches the stop at the advised speed | light | high |
| 2 | Record energy put in per squeeze and energy kept, as two results. Squeeze a block once with a known energy | Energy in matches the area under the curve within 4 %. Energy kept is the set share of it. The page compares energy **in** with 34.5 J | The two are swapped, or the share is set to zero | light. Refilling the tables is heavy | high |
| 3 | Compare the stored joint fingerprint with the joint now, and require "final". Rerun one machine with and without tying | Same fingerprint. Distances match to 0.1 mm. With tying switched off, the changed program equals the original joint | Any joint file changes, or the tying does nothing | the comparison is light, the rerun heavy | high |
| 4 | Pencil sum: full 4 N·m grip after exactly 28 ms, bare leg, stop moved away | Fold is 46.9 mm at 1.2 m/s and 79.6 mm at 1.8 m/s, within 5 % | The delay is dropped: 14.5 mm at 1.2 m/s | light | high |
| 5 | Compare the brake's grip range with `limits.json`, and the motor constants with `data.py` | All equal | Either source changes alone | light | high |
| 6 | Check that force per ampere from the magnet strength equals torque per ampere times 85.7 /m | Both give 7.11 N/A | The factor 1.5 is left out | light | medium |
| 7 | Every scored file must state speeds, kinds, runs, machine numbers and program fingerprint | Runs are 8 times the machines. The numbers are the promised ones | One moment is used, or machines are reused | light. Old files must be made again: heavy | high |
| 8 | Rerun 5 machines from `pick`, `fail`, `gait` and `bounce`, choosing cells with some hits | The same machines hit. For `bounce`, the same machines are still | A file comes from an older program | light | medium |
| 9 | Give the verdict an 11 mm hop followed by a quiet last 100 ms, then a leg still hopping at the end | The first is "still at the end" with the hop reported beside it. The second is not | The highest hop ever decides | light | medium |
| 10 | Make the rerun of the full set two-sided: 5 machines, all four kinds, each machine's force stored | Forces match within 1 % | The windings are missing from the set | light | medium |

**Hand sum for proposal 4.** Body 8 kg, rotor seen at the foot 3.99 kg, so the shared speed is 0.667 of the landing speed. The brake's 4 N·m is 343 N at the foot.
- At 1.2 m/s the leg starts folding at 0.80 m/s. In 28 ms it folds 22.4 + 2.6 = 25.0 mm and reaches 0.983 m/s.
- Stopping takes 11.99 kg × (0.983 m/s)² ÷ 2 ÷ (343 − 78.5) N = 21.9 mm. Total 46.9 mm.
- At 1.8 m/s the same steps give 36.2 + 43.4 = 79.6 mm.

## What already works well

- A planted bug proves that brake and windings wait for the notice (line 59).
- The eight moments of failure are checked to cover the whole landing (line 68).
- Two cells of the main table and one of the harsh table are rerun, and the very same machines must hit (lines 108 and 158).
- The ten pencil sums do check the solver. They do not check the inputs both sides share.

## What this review does not cover

We did not check the datasheets behind the inputs or recompute any fingerprint. We looked for guards in this test file only, apart from the one example named in hole 3.
