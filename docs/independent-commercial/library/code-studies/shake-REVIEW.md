# Attack on the desk review of the what-if study (`studies/shake`)

**Verdict: of the eight reported bugs, seven stand and one is a modelling choice (bug 8). None overturns "buy the open drive" with paid time.** Bug 2 is worse than reported. The 28 mm it adds comes from a run of a different failure. I also found that a stop which cannot work costs the bought drive no extra runaways. That pulls the other way, so the first review's estimate of the free-time lead ($3,700) is too high. My estimate is about $2,900.

Reading review, 2026-12-23. **No code was run.** All project numbers are simulation or judgement. "By hand" means my own arithmetic from the code and the stored files. Reviewed page: [shake.md](shake.md). Line numbers are in `independent/commercial/studies/shake/` unless a path is given.

- **Draw:** one random guess at all 55 inputs.
- **Free-time lead:** how much cheaper the bought drive is than changed copies on every joint, on average, when hours and waiting cost nothing. Stored: $90,888 - $89,211 = $1,677.

## Verdict per bug

| Bug | Verdict | Confidence | In one line |
|---|---|---|---|
| 1. Push table's yes/no inputs fail together | **Upheld** | high | Real error, and larger at 50% than at the 25% row the review examined |
| 2. A working fix still costs 28 mm | **Upheld, and worse** | high | The 28 mm was measured with the supply cut working. The input means that both stops failed |
| 3. Dead inputs, and one wrong sign | **Upheld in part** | high | True, but the worst-fault rule itself is disclosed, and the wrong sign is on the leg only |
| 4. Watcher switched off for free | **Upheld, one claim refuted** | high on logic | The gift is not equal on all routes. Bought drives get more |
| 5. Finger points are not jobs | **Upheld** | high | Copies gain from the fix too, so their gap to the bought drive moves less |
| 6. Mixed plans count as "full custom" | **Upheld** | high | It contradicts the page's own definitions |
| 7. Motor heat not connected | **Upheld** | high | Six of the 110 moves test nothing, not two |
| 8. Replacement boards charged once | **Unclear** | medium | Same rule as SCHEDULE. A choice to state, not a coding error |

### 1. Push table: upheld

- `study.py:68` builds `default_rng(9)` and `default_rng(10)` afresh inside the loop over inputs. Every pushed coin gets the same numbers.
- Six coins are marked `measure`, one is `judged`, none is `owner`. So only the last two columns of the table are hit, as the review says.
- Chance that the reset line and its fix both fail, by hand (ordinary failure chances 0.203 and 0.193):

| Push | Shared numbers (today) | Separate numbers | Excess |
|---:|---:|---:|---:|
| 25% | 0.25 x 0.4 + 0.75 x 0.0393 = 12.9% | 0.2525 x 0.245 = 6.2% | 6.7 points |
| 50% | 0.5 x 0.4 + 0.5 x 0.0393 = 22.0% | 0.3017 x 0.2967 = 9.0% | 13.0 points |
| 75% | 31.0% | 0.3508 x 0.3483 = 12.2% | 18.8 points |
| 100% | 40% | 16% | 24 points |

- **What survives:** "full custom takes over at 50%". The neighbouring columns, which have no shared coins, already show it. At 75% and 100% custom wins every draw, so nothing visible changes there.
- **What does not:** the 25% and 50% rows of the last two columns. The words "and more firmly" are untested until a rerun.

### 2. The 28 mm: upheld, and the source makes it worse

The first review did not find where 28 mm comes from. It is in [WATCHER](../../topics/WATCHER.md), table "With one thing broken": 92 mm with a dead reset lead against 64 mm with nothing broken. The stored runs (`watcher/results/summary.json`, "reset lead dead") show three mismatches.

1. **Wrong failure.** In those runs the reset lead was dead but the brake and the supply cut worked. In this study `reset_ok` = 0 means that *both* ways of stopping failed. Its likely 0.84 is 1 minus [SCHEDULE](../../topics/SCHEDULE.md)'s 16% chance "that both ways of stopping a drive fail on the bench".
2. **Wrong branch.** The run had no repair. The model adds the distance even after the repair has been paid for and works (`model.py:139`).
3. **Wrong fault.** The 28 mm exists for one fault only, full voltage reversed. The model adds it to a weak output at 30% of full voltage, which was never run with a dead reset lead.

| Fault, heavy joint, 20 ms brake, 2 machines, our simulation | Nothing broken | Reset lead dead |
|---|---:|---:|
| Healthy stop | 32.8 mm | 1.2 mm |
| Frozen program | 31.5 mm | 23.7 mm |
| Angle sensor slips | 34.4 mm | 32.8 mm |
| Angle sensor freezes | 60.8 mm | 56.6 mm |
| Stuck at full voltage | 6.7 mm | 30.5 mm |
| **Stuck at full voltage, reversed** | **64.3 mm** | **92.0 mm** |

**Size, recalculated.** The line fails and the fix works in 0.2033 x 0.8067 = 16.4% of draws. From the stored shares beyond the allowance:

- Arm: 19.5% without the penalty, 33.2% with it. Leg: 82.7% and 91.5%.
- Extra lost joints: 0.164 x (0.137 + 0.087) = 3.7% of draws.
- Mean value of arms or legs: $55,600. Cost charged in error: about **$2,050**. This confirms the review's "about $2,000".

The review's arm example is right: 32.1 + 38.0 = 70 mm, and 85 mm with the penalty.

### 3. Dead inputs and the wrong sign: upheld in part

- **Dead inputs confirmed.** Frozen sensor at the slowest notice: 40.65 x 3 = 122 mm on the leg, under 128.1. On the arm 16.84 x 3 = 50.5 mm, under 56.0.
- **"Time to notice" is dead on Revision E too.** On its arm the margin is a hair: 16.57 x 3 = 49.7 mm against 49.8.
- **Wrong sign confirmed on the leg.** 133.9 mm with its own stop, 128.1 mm without. At 28 ms: 164.8 against 158.8 mm.
- **It also happens when "our checks" fail.** `model.py:120` then gives Revision E the moteus weak-output distance, although the comment on line 121 says that Revision E switches itself off.
- **But the average has the right sign.** Stored cost of Revision E: $287,589 with its stop at the low odds, $287,101 at the high odds. The arm (56.0 against 49.8 mm) outweighs the leg.
- **Not a bug:** judging a joint by its worst fault, however rare. The page says so twice.

### 4. Watcher off for free: upheld, one claim refuted

- The arm sums are right: $3,620 with the watcher, $2,745 without. The model takes $2,745 and keeps the shorter, watched distance.
- **Refuted:** "all routes get the same gift". Revision E has more runaways without a watcher (0.117 against 0.055 per 500 h).
- Same example on Revision E: with, $3,000 + $10,000 x 0.0269 x 5 = $4,350. Without, $10,000 x 0.1174 x 5 = $5,870. It keeps the watcher and gains nothing. The bought drive gains $875.
- So this bug leans toward the bought drive. The average size needs a run.

### 5. Finger points: upheld

- `fit_noise` divides by the perfect source's 81.7, and `finger_points` never multiplies it back. The study's own `worst_miss_points` *does* multiply by it, so the code uses both meanings.
- Likely draw by hand: noise 7.01 mA. Loss 0.8685 x 8.04 + 0.1315 x 44.6 + 0.22 = 13.1. In jobs: 12.84 x 0.817 + 0.22 = 10.7. The review's $2,700 and $1,900 are right.
- **Correction:** a changed copy and a revised finger board also lose points (middle draw 9). They gain from the fix as well. The bought drive gains most against Revision E, less against copies.
- **Extra:** the code calls 5 points "a tie by SHOWDOWN's rule". [SHOWDOWN](../../topics/SHOWDOWN.md)'s rule is stricter: the whole 95% interval must stay above -5.

### 6. Mixed plans: upheld

Plans containing Revision E: 64 - 27 = 37. Then 27 - 8 = 19 for the copy, 8 - 1 = 7 for the finger board, 1 bought. The page defines a changed copy as our boards "everywhere", but the shares count any plan with one such joint. The cost table beside it uses one route on every joint.

### 7. Motor heat: upheld and extended

By hand 1.43 / 1.414 / 1.11 - 1 = -9%, with no cost attached. Stored costs are identical to the cent on every route for motor heat, time to notice and the current check, at both ends. **That is six empty moves out of 110.** Gear friction is nearly empty as well: it moves the bought drive's cost by less than $3 in $144,000.

So four of the seven unknowns on the page's "changed no choice" list could not have changed one.

### 8. Replacement boards: unclear

The sums are right (4.67 x 140 h = 653 h, 4.67 x $1,900 = $8,900). But SCHEDULE's `own_board` also draws replacements once and adds later versions as fixed hours. The wording in `params.csv` ("each Revision E board") says otherwise. Fix the wording, or add a what-if row.

### The review's smaller points

- **Harm ignores a dead stop: upheld, and not small.** See new bug A.
- **Stale hand calculation in the test text: upheld.** 37.9 x 0.980 / 9.70 = 3.83 mA. The text says 2.96.
- **Noise added in a straight line: unclear.** `params.csv` does not say whether the share is by amplitude or by power.
- **"The 5 mm miss at 20 ms cancels there": true at 20 ms only.** See new bug C.
- **"by_hand.py repeats bugs 2, 4 and 5": too few.** It also repeats 3, 8 and new bug A.

## New bugs

### A. A stop that cannot work causes no extra runaways

- **Where:** `model.py:153` and `158`. The chance of a dead stop is fixed at 2.4%, also in draws where the reset line and its fix have both failed. The model then calls the arms and legs worthless, but still credits the watcher with catching runaways.
- **By hand:** this is 0.2033 x 0.1933 = 3.9% of draws. Runaways per 500 h rise from 0.0108f + 0.0015 to 0.0425f + 0.0124, where f scales the set-up faults (mean 1.24). The difference averages 0.050.
- **Cost:** 5.19 periods of 500 h x $85,700 a runaway x 0.050 = $22,200 in such a draw. Over all draws: about **$870**, in favour of the bought drive. This is an upper figure, because in some draws the watcher is already off.
- **Matters because** it is half of the free-time lead. With fix 2 the lead becomes about 1,677 + 2,050 - 870 = **$2,900**, before bugs 4 and 5.
- **Confidence:** high on the code, medium on the size. The brake alone would catch some of these.

### B. Own boards' stop input always works

- **Where:** `model.py:139` and `178`. Only bought drives can fail their bench stop test (20% of draws). A changed copy and Revision E never can.
- **Evidence:** FAULTTREE's inputs give both the same likely chance of being dead before any test: 0.12 for the reset lead (`reset_dead`) and 0.12 for a custom stop (`veto_dead`), in `studies/faulttree/params.py`.
- **Stored result:** 96% of the copy's arm wins and 89% of its leg wins come from this one difference (`why_fork`: 56 + 40% and 28 + 61%).
- **Status:** an assumption that the page does not list under "treated alike". SCHEDULE makes the same one. Not a coding error.
- **Direction:** kind to own boards.
- **Confidence:** high on the code, medium that it is unfair. An own board can be repaired during its replacements, and those are paid for.

### C. Slower brakes start from the wrong point

- **Where:** `model.py:146-148`. The fitted healthy stop at 20 ms is 35.5 mm. The run gave 30.5 mm. The model subtracts the fitted value and adds back the fitted value at the drawn brake time, so the miss cancels at 20 ms only.
- **By hand, leg, 28 ms, moteus:** model 62.6 + 1.029 x (128.1 - 35.5) = 157.9 mm. From the runs: 60.1 + 1.029 x (128.1 - 30.5) = 160.5 mm. The model is 2.6 mm short.
- **Effect:** small and the same on every route. Low priority.

### D. The "reset line" label is wrong on the page

- The input means "the reset line *or its backup*". The page and its tables call it "Reset line works", and give it the top value among the unknowns ($1,962 with free time).
- A bench test of the reset pin alone does not settle this input. The supply cut must be tried as well. The page's step 3 does list both.

## Ranked list of bugs worth fixing

| Rank | Fix | Why | Work |
|---:|---|---|---|
| 1 | **Bug 2:** no 28 mm once the fix works | Wrong number, wrong branch. Moves the free-time lead by about $2,050 and most copy wins | One line, also in `by_hand.py` |
| 2 | **New bug A:** no watcher credit when the stop is dead | Opposite direction, about $870. Fix it with bug 2, or the correction is one-sided | One line, also in `by_hand.py` |
| 3 | **Bug 1:** separate random numbers per coin | Clear error. Two published columns | One line |
| 4 | **Bug 5:** finger loss in jobs | Moves the finger table and the noise limits of step 1 | One factor |
| 5 | **Bug 4:** no watched distance with the watcher off | Leans toward the bought drive | Two lines |
| 6 | **Bug 6:** show mixed plans apart | The 21% is easy to misread | Report only |
| 7 | **Bugs 3 and 7:** list the dead inputs. A failed protection never shortens a distance | Honest "changed no choice" list | Text and one rule |
| 8 | **New bug B, new bug D and bug 8:** state the assumptions | Fairness between routes | Text, one what-if row |
| 9 | **New bug C** and the stale test text | Tidy | Minutes |

**Direction overall.** Fixes 1 and 4 help the bought drive. Fixes 2 and 5 hurt it. The four together may still leave a thin lead with free time.

## Experiment card

- **Question:** with fixes 1 to 5 applied one at a time, who is cheapest on average with free time, and by how much?
- **Why it matters:** the page's second headline is "only a thin lead". Bugs of $870 to $2,050 are as large as that lead.
- **Method:** same 100,000 draws, one new row per fix in the "what changed" table. Correct `by_hand.py` from the written rule, not from the new code.
- **Expected by hand:** paid time stays about 94 to 96% bought. The free-time lead goes from $1,677 to about $3,700 after fix 1 and $2,900 after fix 2. I have no figure for fixes 4 and 5.
- **Would change our minds:** changed copies or Revision E becoming cheapest on average with free time, or any other plan with paid time.
- **Load:** light, about one minute a run by the study's own note.
- **Priority:** high.

## Not checked

- The simulations behind the distances, and the judged prices and odds.
- Shares after any fix. Only a rerun can give them.
- The arm with a dead reset lead. The study scales the heavy joint's 28 mm by 0.54, and I found no arm run of this case in the stored `ways` files.
