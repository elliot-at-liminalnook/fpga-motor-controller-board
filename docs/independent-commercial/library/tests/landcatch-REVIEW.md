# Second reading: test review of the landing leg

**Verdict: the eight holes in [landcatch.md](landcatch.md) are real. Seven stand as written or nearly so, one is worse than reported, and four of the eight claim rows need a small correction.** We add six holes. The most useful one: the fingerprint stored with the joint result is taken when the parts are joined, not when they are run. So the proposed fingerprint test could pass on old numbers.

This was reading and hand arithmetic only. Nothing was run. Project numbers are **our simulation** or estimates. "Line" means a line of `independent/commercial/tests/test_landcatch.py` on 2026-12-23. Other files are in `independent/commercial/studies/landcatch/`.

**Words.** *Energy in*: work done on the block in one squeeze, which its maker rates. *Energy kept*: the part it does not give back. *Notice*: the moment the stop electronics learn of the fault. *Pencil sum*: a hand calculation the simulation must match. *Hop*: the foot leaves the floor after the fault.

## Verdict per hole

| # | Hole | Verdict | Confidence | What the code shows |
|---|---|---|---|---|
| 1 | The 1.8 m/s limit has no test | **Confirmed** | high | `healthy-pick.json` is read only by `page.py:32`, which refills the table (line 122). Nothing links it to the headline |
| 2 | The energy test protects a wrong sentence | **Confirmed, one detail refuted** | high | `sim.c:97` books force × movement both ways. See below |
| 3 | The joint gain may be out of date | **Confirmed, and worse** | high for the code, medium for the dates | The parts are older than the joint they are compared with. See below |
| 4 | Nobody checks the brake's delay by hand | **Confirmed** | high | The brake sum uses full grip from the start (`hand.py:25`). We repeated both delay sums: 46.9 and 79.6 mm |
| 5 | Motor constants are typed twice | **Confirmed** | high | `model.py:23` and `joint/outside/data.py:21,33` agree today. So does the grip range with `stopspec/limits.json` |
| 6 | Seven result files have no rerun | **Confirmed** | high | Also true: no result file names its program version. The only hashes are in `frozen.json`, plus the joint's own |
| 7 | "Still" has no test of its own | **Confirmed, with a partial guard missed** | high | Line 76 sets every hop to zero. Line 32 does check live that a braked leg hops more than 10 mm |
| 8 | The soft-landing sum leaves the motor on | **Confirmed, ranked too low** | high | Line 140 asserts 35 and 76 mm. Like hole 2, it holds a wrong sentence in place |

### Hole 2: the size of the error

We repeated the sum with the scaled block curve (`fail.py:14`), gear broken, where the block is the only force on the leg. The deepest fold gives the squeeze. The part tolerance (0.5 to 1.25) gives the lower limit. The largest stored force gives the upper one.

| Landing speed | Squeeze | Stored "block_J" | Energy in, that machine |
|---:|---:|---:|---:|
| 1.2 m/s | 17.5 mm | 4.4 J | 4.7 to 5.7 J |
| 1.8 m/s | 22.4 mm | 6.5 J | 7.6 to 10.5 J |
| 3.0 m/s | 35.9 mm | 14.2 J | 20 to 26 J |
| 3.6 m/s | 42.8 mm | 27.0 J | 30 to 38 J |

- **Example, 3.0 m/s:** the full curve holds 40.2 J at 35.9 mm. Half of that is 20 J. The force there is 2,497 N on the full curve and at most 1,628 N in the result, so the factor is at most 0.65 and the energy at most 26 J.
- **At the advised 1.8 m/s the 34.5 J rating is safe with a broken gear.** At 3.6 m/s it may be passed. These rows cover the machine with the deepest fold, not every machine.
- **Refuted detail:** the page can be corrected without touching the test. Line 154 only looks for "at most … J at 1.2 m/s and … J at 3.0 m/s". "The block **kept** at most …" would still pass. So the test guards two numbers, not their meaning.

### Hole 3: why the proposed test is not enough

- `on_joint.py:47` computes the joint's fingerprint inside `join()`. The part files store none.
- The part files carry the time 13:30. `core.py`, `drives.py`, `parts.py`, `boards.py` and `faults.py` of the joint carry 14:28 or 14:29. The joined file carries 15:35.
- If the join ran after 14:29, the stored fingerprint describes a joint that did not make the numbers. File times can mislead, because most of the study folder carries the same 15:35.
- **Change to proposal 3:** each part must store the fingerprint when it runs, and the join must refuse parts that differ.
- Whether the numbers move is still **unverified**. The page itself says this table must be repeated.
- **In its favour:** if the tying no longer fits the joint's source, `joint/native.py` stops with an error. It cannot drop out unnoticed that way.

### Hole 8: why it matters more

- `sim.c:55` and `sim.c:59` switch the motor off at the notice. The pencil sum in `gait.py:17` pushes for the whole time.
- Pull: 42 A × 0.083 N·m/A × 85.7 /m = 299 N on 4.37 kg, so 68.3 m/s².
- Notice after 2 ms: 0.14 mm, then 0.137 m/s × 30 ms = 4.1 mm. Together **4 mm**, not 35.
- Notice after 17 ms: 9.9 mm, then 1.16 m/s × 30 ms = 34.9 mm. Together **45 mm**, not 76.
- The advice survives, because the simulated table uses the right rule. The sentence and line 140 must change together.

## Corrections to the claim table

- **Claim 5 (the brake makes legs bounce): "No" is too harsh.** Lines 171 and 172 fail if the stored counts change, so it is "only against a changed file", like claims 4 and 8. Line 32 adds half a live check, without a comparison leg that has no brake.
- **Claim 3 (the block alone):** the review says the broken-gear rerun uses only the crush block. That is true of line 92. But lines 37, 120 and 166 also run the 25 mm rubber block with a broken gear, and line 166 asks for the exact machines. What is missing is the **bought 46 mm block** with a broken gear.
- **Claim 1 (the full set):** the rerun is stricter than described. "Not more than stored" means zero hits, because the stored count is zero. It still covers only 3 machines and one kind of failure.
- **Claim 2 (the brake is too late):** the example world with an instant brake may not slip through. Line 144 demands hits for a wrong-way motor even at 0.05 m/s, and an instant brake might give none. We cannot settle this by reading. The missing delay sum is real either way.

## Holes missed

1. **The bought block is never rerun in its hardest case.** The full set folds deepest with a broken gear: 87.4 mm at 1.8 m/s, against 78.9 mm for the wrong way. Line 147 reruns only the wrong way. Line 166, the harsh-table rerun, uses the 25 mm block. So the "46 mm is robust" half of the best-guarded claim rests on stored numbers. Confidence: high.
2. **"Kept off the hard stop" is tested as "no hard hit".** A leg that arrives below 0.3 m/s counts as "soft", and line 155 sums only "hit". The claim is true today: all 20 full-set rows store zero soft arrivals. No test would notice a change. Confidence: high.
3. **The healthy speed limit was found on a leg without the brake.** `healthy-pick.json` holds only the concept "nothing". The brake's rotor adds 25.6e-6 kg·m² × (85.7 /m)² = 0.19 kg to 3.99 kg, about 5 %. The margin is 2.2 mm. Its effect on the fold is **unverified**. Confidence: high that it was not run.
4. **A wrong-way fault can fail "held still" before any catch acts.** The motor lifts the foot until the notice. By hand the leg folds 9.9 mm in 17 ms and is still moving at 1.16 m/s, and the limit for a hop is 10 mm. So part of the "wrong way" column may measure the fault, not the catch. Confidence: medium, because hop heights are not stored.
5. **The energy books of the full set are not checked.** Line 106 checks `score.json` only, and line 19 does not include the bought block. The stored error looks small: 0.004 J at 1.2 m/s. Confidence: high.
6. **An old file could not be told by its machines.** Only the "score" and "again" streams got new seeds for the second round. `pick`, `bounce` and `healthy-pick` use streams that are not on the retired list, so a first-round file would name the same machines. Confidence: high for the code. We saw no sign that it happened.

## The three tests to write first

All three are light by our estimate. We have not timed them.

**1. The speed limit**
- **Question:** is 1.8 m/s the highest speed at which no healthy leg reaches the stop?
- **Method:** rerun the 48 stored machines at 1.8 and 2.4 m/s, once bare and once with the full set fitted. Read the advised speed from the page.
- **Expected:** 0 and 45 of 48 for the bare leg, exactly as stored. The page also prints that 0 of 48 allows up to 7.4 % bad machines.
- **Must fail when:** one healthy leg touches the stop at the advised speed.
- **Would change our minds:** contact at 1.8 m/s once the brake's rotor is added. Priority: high.

**2. Energy in and energy kept**
- **Question:** does the page compare the right energy with the maker's 34.5 J?
- **Method:** book the two separately, with energy in as the largest single squeeze. Use the existing pencil case for the bought block, and give the block a 35 % share.
- **Expected by hand:** 11.99 kg × 1.49 m²/s² ÷ 2 + 78.5 N × 18.5 mm = **10.4 J in**. The area under the curve gives the same 10.4 J. Kept after one squeeze: 3.6 J.
- **Must fail when:** the two are swapped, the share is set to zero, or the page says "took" beside the kept figure.
- **Would change our minds:** energy in above 34.5 J at 1.8 m/s. Refilling the tables afterwards is a heavy job. Priority: high.

**3. The brake's delay, with the motor off at the notice**
- **Question:** does the simulated brake wait as long as the page says, and does the motor stop pushing at the notice?
- **Method, part A:** bare leg, torque gone, stop moved away, 4 N·m from 28 ms on. **Expected:** 46.9 mm at 1.2 m/s and 79.6 mm at 1.8 m/s, within 5 %.
- **Method, part B:** wrong way from rest with a 0.40 kg foot, notice after 2 and 17 ms, fold read 30 ms later. **Expected:** 4.2 and 44.7 mm, within 6 %. Add the landing speed's share if the leg is not at rest. This replaces the 35 and 76 mm in line 140.
- **Must fail when:** the delay is dropped (14.5 mm at 1.2 m/s), or the motor keeps pushing (35 and 76 mm).
- **Trap:** first grip and full grip must not be the same time. `sim.c:87` divides by their difference, so use a gap of about 1 µs.
- **Would change our minds:** a fold under 65 mm at 1.8 m/s. Priority: high.

**Next in line:** the joint fingerprint stored at run time, then 5 machines of the full set with a broken gear. The joint comes fourth because the page already warns about it, and its rerun is heavy.

## What this review does not cover

We did not compute any fingerprint, run any test, or check the datasheets behind the inputs. The dates in hole 3 come from file times, because these folders are not yet in Git. We did not search other test files for guards beyond a name search, which found none.
