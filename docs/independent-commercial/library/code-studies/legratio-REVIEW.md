# Second review: the leg gear ratio study (legratio)

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

Reviewed 2026-12-23. This page tries to refute the [first review](legratio.md) by reading the same code and redoing the sums. Nothing was run. All study numbers are calculation or simulation, not measurement.

## Verdict

**Seven of the eight reported bugs are upheld. The eighth is right about the sum but probably wrong about the direction.**

**15:1 does not have a real bad-day margin.** The first review showed that motor drag removes it. We found the result holds for the drag of each of the three outrunner motors that the drive maker measured. For the smallest of them it is only just gone. We also found a second, separate way to lose it: a slightly heavier rotor. Easing does not help with that one.

**Two more published sentences fall with the drag.** The U13II no longer passes a bad day at 16:1. A badly wrong load estimate can overheat a joint even at normal friction.

## Words used here

- **Drag:** torque lost inside the motor itself.
- **Bad day:** motor 10% weak, 30% more winding resistance, twice the gear friction.
- **s:** where the motor torque sits in the friction band. +1 means the motor pays for all friction, 0 means it carries the load alone.
- **Easing:** slowly lowering the motor torque after a stop.
- **Rigid gear, springy gear:** whether the model lets the gear wind up under load.

## The eight reported bugs

| # | Reported problem | Our ruling | Change to the first review |
|---|---|---|---|
| 1 | Motor drag missing while standing | **Upheld** | Stronger: holds for three measured motors. Double counting is a real risk |
| 2 | Sticking added on top of friction | **Upheld** | None. Stored proof found |
| 3 | Rigid gear in landings | **Upheld** | Gear torque is 30 to 82 N·m over the study's own stiffness range |
| 4 | Soft foot keeps the floor's full damping | **Upheld** | None |
| 5 | Only slow lifts test the heat limit | **Upheld** | None |
| 6 | Rises and unsettled landings hidden | **Upheld, one sentence unproven** | Some landing rows may be affected after all |
| 7 | Slow torque return at light load | **Upheld**, trivial | None |
| 8 | Second stage charged twice its source | **Sum upheld, direction disputed** | 2% is more likely too kind than too harsh |

### 1. Motor drag at rest: upheld

`studies/package/sweep.py` adds `iron` to `move` but not to `hold`. `legratio/sweep.py:71` adds the same drag to the published back-drive torque. The two disagree.

**Redone by hand, 15:1, bad day, motor pays all friction:**

- Torque now: (17.28 × 1.2377 + 1.217) ÷ 15 = 1.507 N·m, or 20.3 A.
- Allowed: 21.0 A, which is 1.559 N·m. So only **0.052 N·m** of drag fits.

**Attack 1: is the drag figure a bad pick?** It is scaled by weight from one motor. The maker measured others (`vendor/moteus/docs/mpat.html:2786, 2814, 2870`). Scaled to 0.84 kg:

| Source motor | Drag, scaled | 15:1 heat margin, bad day |
|---|---:|---:|
| MAD8318 (used by the study) | 0.165 N·m | -7% |
| be8108 | 0.110 N·m | -4% |
| mj5208 | 0.056 N·m | about 0% (just under) |

A gimbal motor in the same file scales to only 0.036 N·m, which would pass. It is a different kind of winding. The attack fails for the three drone-style motors.

**Attack 2: is the drag already in the gear figure?** Possibly. The 0.37 N·m was measured on a whole actuator, motor included ([mechanics.md](../guesses/mechanics.md), item 6). Suppose all of it was motor drag, so we drop the gear's fixed part entirely:

- Torque: 17.28 × 1.2377 ÷ 15 + 0.165 = 1.591 N·m. Allowed: 1.559. Margin about **-2%**.
- The pass then survives if drag is below 0.133 N·m. Two of the three motors would allow that.

**Ruling.** The code fault is certain. "15:1 misses by 7%" is one estimate. "15:1 has no margin you can rely on" is the safe statement. Confidence: high on the fault, medium on the sign, low on the size.

### 2. Sticking: upheld

`ease.py:43` passes `sticky × F ÷ ratio` as `static_nm`. `bench/plant.hpp` (`FricP::step`) computes `ss = max(fs + extra, cc)`, and `extra` is already the gear friction. So breakaway is (1 + sticky) × F.

**Stored proof, checked in `ease.json`, "searching for the slip":**

- Labelled 1.001, load 13.95 N·m: rests at s = -1.63. The label allows about -1.0. The code allows 1 + 1.001 × 2.663 ÷ 2.267 = 2.18.
- Labelled 1.044, load 8.29 N·m: rests at s = -2.53. The code allows 1 + 1.044 × 2.663 ÷ 1.594 = 2.74.

We found no other route to those values. Confidence: high.

### 3. Rigid gear: upheld, with a better range

The two-mass sum is right. We could not open the compressed landing table, so the inputs are the first reader's.

**What we add.** The easing tests draw gear stiffness from 243 to 5,000 N·m/rad. Using that range at 12:1, with the first reader's 121,750 N/m floor, 2.735 kg and 1.238 m/s:

| Gear stiffness | At the foot | In series with the floor | Gear force | Gear torque |
|---:|---:|---:|---:|---:|
| 243 N·m/rad | 12,400 N/m | 11,250 N/m | 217 N | 30 N·m |
| 1,614 | 82,300 | 49,100 | 454 N | 64 N·m |
| 5,000 | 255,100 | 82,400 | 588 N | 82 N·m |
| rigid (published) | – | 121,750 | 676 N | 95 N·m |

**The foot's own bounce adds some.** At 1,614 N·m/rad the 0.287 kg foot rings between floor and gear with an amplitude of about 0.88 mm. If both peaks line up, that adds up to 107 N at the floor and 72 N in the gear. So the upper bounds are about **561 N at the floor and 74 N·m in the gear**. The first reader's "450 to 600 N" stands.

**The published error is on the safe side for strength.** It could wrongly reject a gear. It does not wrongly approve one. Confidence: high on the omission, low on the size.

### 4. Soft foot damping: upheld

For two springs in series with one damper on the floor, the damper acts through the square of the floor's share. That is 38.1 × 0.33² = 4.2 N·s/m. `plant.py:57` uses 38.1 on the full foot speed. The damping ratio falls from 0.055 to 0.006. The peak loses about 8% now and should lose about 1%. So 428 N becomes about 460 N. Confidence: high on the fault, medium on the size.

### 5. "0 of 240": upheld

We read all 48 stored rows without easing (seed 7101). All 12 above 1.083 are slow lifts, at 1.18 to 1.29. The highest other value is 1.079.

So 60 joints were at risk at 12:1. Zero failures in 60 allows a true rate of about 5% (95% confidence), not 1%.

The limit is also built in. The load estimate is drawn up to 1.08 and the limit is 1.083. With the weak motor it is easier still: the motor makes 10% less than asked, so the target can end at 0.97 at most.

### 6. Hidden rises and unsettled landings: upheld, with one correction

`good` in `ease.py` has no limit on a rise. Three joints in the wider mix rose more than 15 mrad with and without easing, the worst by 35.3 mrad. That joint was still swinging when the baseline was taken (s = 2.49).

**The correction.** The first review says no published landing row is affected, because the longest stroke was 56 mm of 65. But `plant.py:76` also stops a run when the leg gets 5 mm **longer** than it started. No stored field shows that. After it, the peak is frozen.

- Rows where all 20 landings settled are safe, because settling needs a live run.
- The U15II (12 of 20 settled) and the 30 kN/m foot at 12:1 (15 of 20) are **unclear**. They may simply have been slow to settle.

### 7. Slow return: upheld

`ease.c` sets the return rate from `u_top`, the total torque before easing. Near zero load the rate is near zero. No published result moves.

### 8. Second stage loss: the sum is right, the direction is doubtful

The catalogue gives 98% for one stage and 97% for two (`docs/datasheets/revc/ple.pdf`, efficiency row). That is 1.0% more, not 2.04%.

**But the first stage in the model is not that catalogue gear.** Its measured share is 9.65%. A second stage of the same quality would add about as much again: 1.0965² - 1 = 20.2%, against 11.9% used.

By hand at 15:1, bad day: (17.28 × 1.404 + 1.217) ÷ 15 = 1.699 N·m. That is 22.9 A and a margin of about **-8%**.

So calling the current value "slightly too harsh" is not safe. The true second stage is unknown. Record it as a guess with a range of 1% to 10%.

## New bugs

### N1. The U13II claim falls with the same drag

**Published:** the U13II passes a bad day without easing at 16:1 and 8 cells, by 9%.

**Where:** the same missing term. The stored limit there is drive heat, 8.6%, at 24.8 A (`points.csv`).

- Drag: 0.1272 × 0.990 ÷ 0.646 = 0.195 N·m.
- Standing torque: 22.605 ÷ 16 = 1.413, then 1.608 N·m. That is 13.8% more.
- Margin: 1.086 ÷ 1.138 - 1 = **-5%**.

The U15II at 10:1 goes from 10% to about -4%. By hand it still passes near 11:1 on 8 cells, by about 4%.

**Confidence:** high that the term is missing, low on the size. Same doubts as bug 1.

### N2. The 15:1 pass also hangs on a guessed rotor

**Where:** `studies/gearing/catalog.py`, `j_rule`: rotor inertia = 0.30 × mass × radius². Its own comment gives 0.25 to 0.43.

**By hand, 15:1, bad day, battery voltage for speed:**

- Now: 56.7 A needs 12.48 V. The empty battery gives 12.60 V. Margin +1.0%, as published.
- With 0.43: torque rises by 0.35 N·m to 4.39 N·m, and current to about 62 A. That needs 12.73 V. Margin **-1.0%**.
- The pass ends at about 0.36.

**Why it matters.** This check does not depend on friction at rest, so **easing cannot rescue it**. The 62 A is also above the 60 A limit that the package sets in the drive (`studies/package/spec.py`, `i_max`). The study's own check uses the drive's rating instead.

**What softens it.** The check asks for full acceleration at top speed while holding the load. The page already says to treat the 1% as zero.

**Confidence:** high on the sum, medium that the rotor is that heavy.

### N3. "Up to 50% wrong" is only safe without motor drag

**Published:** with normal friction, a load estimate up to 50% wrong leaves the motor at 0.87 to 1.07 times the load.

The easing bench has no motor drag. The project's own rule for this case is (1 + friction ÷ load) × 0.92 (`tests/test_legratio.py`).

- Without drag: (1 + 2.66 ÷ 17.28) × 0.92 = 1.06. Stored: 1.07.
- With 0.165 N·m of drag at 12:1: friction is 2.66 + 1.98 = 4.65 N·m. Result: 1.269 × 0.92 = **1.17**, above the 1.083 limit.

The error that goes unnoticed also grows, from 15% to about 27%.

**The swaying leg has the same problem.** The page says its heat matches 1.05 times the load at 12:1 on a bad day. With drag, friction is 7.31 N·m and the figure is √(17.28² + 7.31²) ÷ 17.28 = **1.09**, just over the limit.

**Confidence:** high on the omission, low on the size.

### N4. The confirmation table leaves out movement

`confirm` stores sag for every joint. The page prints only torque and current.

- 15:1: worst sag **10.7 mrad**. Five of 48 joints sagged more than 5 mrad, the study's own limit for "good". All five are fast lifts.
- 12:1: worst sag 6.7 mrad, and one joint rose 11.1 mrad.
- Two of 288 joints were still easing when the run ended.

There is no un-eased 15:1 run, so we cannot say whether easing caused the sag. It is probably the same leftover swing as in bug 6. The page should print it anyway, because 15:1 is the recommended ratio.

**Confidence:** high.

### N5. Other motors land with the M8325s's torque

**Where:** `land.py`, `other_motors`. Only the rotor is changed. `drops.py` keeps the M8325s torque per ampere.

By the catalogue rule, the U15II makes 25% more torque per ampere and the U13II 23% less. This matters only when the 60 A or 30 A ceiling is reached. The first impact peak should barely move. "12 of 20 settled" for the U15II could.

**Confidence:** high on the fault, low on the effect.

### N6. Gear damping does not follow gear stiffness

**Where:** `bench/bm.py`, `joint`, and `ease.py:42`. Damping is worked out for 1,614 N·m/rad. The random stiffness is written in afterwards.

The intended damping ratio is 0.05. By hand it becomes about 0.13 at 243 N·m/rad and 0.03 at 5,000. So soft gears, the ones that swing most, stop swinging too easily.

**Confidence:** high on the fault, low on the effect. No published number is known to move.

## Ranked list: what to fix

| Rank | Bug | Why this place | Fix |
|---:|---|---|---|
| 1 | 1, N1 | Changes the main advice and the U13II claim | Add drag to `hold`, with a range of 0.05 to 0.17 N·m. State the double-counting risk |
| 2 | 2 | Every easing test ran on the wrong joints | Pass only (sticky - 1) × F, with the case's own load. Run `repair` and `confirm` again on new seeds |
| 3 | N3 | A safety-looking sentence is too broad | Add drag to the easing bench. Correct the 50% and swaying sentences |
| 4 | 5, N4 | The page claims more proof than it has | Report each arrival alone, with sag. Say 0 of 60 |
| 5 | N2 | A second way to lose 15:1 | Show the margin for rotor factors 0.25 to 0.43. Check against 60 A |
| 6 | 3 | Gears may be wrongly rejected | Add a gear spring. Report a range |
| 7 | 4 | Soft-foot figure about 7% low | Scale the damper by the square of the floor's share |
| 8 | 6 | Scores can hide a failure | Limit rises. Report runs that ended early, either way |
| 9 | 8 | A guess dressed as a source | Relabel, with a range |
| 10 | N5, N6, 7 | Small or unproven effect | Fix when the file is next open |

**What to change on the page now, before any rerun:**

- Read the 15:1 bad-day row as "no margin", not "passes".
- Easing at 15:1 is "probably needed", not "not needed on paper".
- Replace "about 1%" with "about 5%" for the easing failure rate.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Does 15:1 survive its own guesses?**

- **Question:** for which drag and rotor values does 15:1 pass a bad day?
- **Why it matters:** it is the first ratio the page tells people to build.
- **Method:** sweep drag from 0 to 0.17 N·m and rotor factor from 0.25 to 0.43. Do it with and without easing.
- **Expected by hand:** un-eased, the pass ends at 0.052 N·m of drag. In both cases it ends at a rotor factor of about 0.36.
- **Would change our minds:** a pass at 0.11 N·m and 0.43.
- **Load:** light. **Priority:** high.

**B. Is the easing repair still good on correct joints?**

- **Question:** do 150 ms and 2 mrad still work with true sticking and motor drag?
- **Why it matters:** both settings were chosen on joints with about twice the labelled sticking.
- **Method:** fix bug 2, add drag, then run 300 slow lifts on new seeds.
- **Expected by hand:** joints that reach the target end at 1.08 or less. Holding should survive, because an 8% error asks friction for only 1.4 N·m.
- **Would change our minds:** more than 3 of 300 above 1.083.
- **Load:** heavy. **Priority:** high.

**C. Bare motor drag**

- **Question:** what torque turns one unpowered M8325s, from rest and slowly?
- **Why it matters:** it settles bug 1, N1 and N3 together.
- **Method:** motor clamped and unpowered, no gear, a small known weight on a short arm.
- **Expected by hand:** 0.05 to 0.17 N·m.
- **Would change our minds:** below 0.05 N·m.
- **Load:** hardware. **Priority:** high.

## What this review does not cover

- We did not open the compressed landing table, so bugs 3 and 4 use the first reader's inputs.
- We did not recheck the servo logs behind the friction readings, or shop prices.
- Every corrected number here is a hand estimate. None replaces a rerun.
