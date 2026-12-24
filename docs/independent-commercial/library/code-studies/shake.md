# Desk review of the what-if study (`studies/shake`)

**Verdict: the paid-time answer, "buy the open drive", survives this review. The free-time ranking and one push table do not deserve their stated precision.** I found one clear programming error (bug 1). The rest are rules in the model that do not match what the page says. Bugs 2 and 5 are too hard on the bought drive, so fixing them should widen its thin free-time lead.

This was a reading review on 2026-12-23. **No code was run.** Effects on published shares are therefore estimates by hand, except where stored results show them. All project numbers are simulation or judgement.

- **Read in full:** `model.py`, `study.py`, `extract.py`, `by_hand.py`, `arm_weak.py`, `params.csv`, `tests/test_shake.py`, and the page [SHAKE](../../topics/SHAKE.md).
- **Read in part:** `report.py`, `data.json`, `results.json`, the scoring functions of `watcher`, `guard` and `currentcheck`, and the hours code of `schedule`.
- **Not checked:** the simulations that produced the distances, and whether the judged prices are right.

Line numbers refer to `independent/commercial/studies/shake/` unless a path is given. "Draw" means one random guess at all inputs. "Coin" means a yes/no input drawn with a chance.

## Suspected bugs, most important first

### 1. The push table makes all yes/no inputs fail together

- **Where:** `study.py:68`.
- **What it does:** each pushed coin restarts the same two random generators, `default_rng(9)` and `default_rng(10)`. Every coin therefore gets identical random numbers. Low chances fail in the same draws.
- **What it should do:** use separate numbers for each coin, as `model.draw` does (`model.py:53`).
- **By hand, full push:** the reset line works with chance 0.6, and so does its fix. Both should fail in 0.4 x 0.4 = 16% of draws. With shared numbers both fail in 40%.
- **By hand, 25% push:** the ordinary chances of failure are about 0.203 and 0.193.
  - Separate numbers: (0.25 x 0.4 + 0.75 x 0.203) x (0.25 x 0.4 + 0.75 x 0.193) = 0.252 x 0.245 = 6.2%.
  - Shared numbers: 0.25 x 0.4 + 0.75 x 0.203 x 0.193 = 12.9%.
- **Published result that moves:** SHAKE's push table, last two columns ("plus everything measurable"). At 25% it shows 15% changed copy and 10% custom. The changed copy's share is probably too high. The sign for custom is uncertain, because other coins are tied together too.
- **Not affected:** the main shares, the single-input tables, and the other push columns. Those two groups hold at most one coin (`own_ok`).
- **Confidence:** high that it is an error. Medium on the direction.

### 2. A working fix for the reset line still costs 28 mm

- **Where:** `model.py:139`. `by_hand.py:47` repeats it.
- **What it does:** if the reset line fails, a bought drive's hand goes 28 mm further (15 mm on the arm). This happens even when the fix works. The plan has then already paid 60 hours, $200 and three weeks for that fix (`model.py:223`).
- **What it should do:** add the distance only while the reset line is still dead, or state how much slower the fix is. `params.csv` says only "if not, a smaller fix does".
- **By hand, arm, likely inputs, 28 ms brake:**
  - Healthy stop: 0.506 x 62.6 mm x 1.015 = 32.1 mm.
  - Worst fault: 1.029 x (56.0 - 19.1) = 38.0 mm. Sum: 70 mm.
  - With the penalty: 85 mm. At an allowance of 80 mm the arm passes without the penalty and is worth nothing with it.
- **Stored evidence:** this penalty is the only difference in travel between a bought drive and a changed copy. `why_fork.only_too_far` therefore counts exactly the wins it creates: 40% of the copy's arm wins and 61% of its leg wins.
- **Published results that move:**
  - Arm wins of the changed copy: from 4.0% toward 2.4%. Leg: from 1.6% toward 0.6%. Whole robot: from 3.9% toward roughly 2%.
  - Average cost of the bought drive: about $2,000 lower. By hand: (2.8 + 1.8 points) x 0.81 x about $56,000.
  - With free time, its lead over changed copies everywhere would grow from $1,700 to about $3,700.
- **Confidence:** high on what the code does. Medium that it is unintended, because a slower fix is possible. I did not find the source of the 28 mm in the two pages that the code comment names.

### 3. One worst distance decides everything, so several inputs are dead and one has the wrong sign

- **Where:** `model.py:125-131` and `143-144`.
- **What it does:** it keeps only the largest distance over all faults. The weak wrong output is always largest on a bought drive: 128.1 mm on the leg, 56.0 mm on the arm.
- **Dead inputs:** on bought drives and copies, "our checks work", "the current check works" and "time to notice" can never change anything.
  - The slowest frozen-sensor case is 40.65 x 3 = 122 mm on the leg, under 128.1. On the arm it is 16.84 x 3 = 50.5 mm, under 56.0.
  - The stored single-input table confirms it. The bought drive costs $144,387 at both ends of all three inputs.
- **Wrong sign:** on the leg, Revision E goes 133.9 mm when its own stop works and 128.1 mm when it fails.
  - At a 28 ms brake that is 164.8 against 158.8 mm.
  - With an allowance of 160 mm, a *working* stop makes the leg worthless and a *broken* stop saves it.
- **What it should do:** weigh faults by how often they happen, or at least never let a broken protection shorten the distance.
- **Published results that move:** the "changed no choice" list for time to notice, and the 84% of Revision E legs beyond the allowance. The page explains the dead current check. It does not say that the other two are dead, or that one sign is reversed.
- **Confidence:** high. The size of the effect on shares is small on average.

### 4. The watcher can be switched off for free

- **Where:** `model.py:177` and `180-181`.
- **What it does:** each draw takes the cheaper of "watcher on, pay for false stops" and "watcher off, pay for more runaways". The travel limit is always judged with the watcher on.
- **What it should do:** if the watcher is off, use travel without a watcher. By the page's worst-fault rule, that joint fails.
- **By hand, arm:** 0.5 x 10 = 5 false stops per branch over 5,000 h, two branches, $300 each. Harm $10,000 per runaway.
  - On: 5 x 2 x $300 + $10,000 x 0.0124 x 10 / 2 = $3,620.
  - Off: $10,000 x 0.0549 x 10 / 2 = $2,745.
  - The model charges $2,745 and still calls the arm usable. The honest choice is $3,620, or $2,745 plus the lost arm.
- **How often:** stored `watcher_left_off` is 5.8% of draws on the arm and 11.0% on the leg. Most legs already fail, so the leg effect is smaller.
- **Published results that move:** average costs of every route are slightly too low. Shares barely move, because all routes get the same gift.
- **Confidence:** high on the logic, medium on the size.

### 5. Finger "points" are not the page's points

- **Where:** `model.py:71` and `85-86`, used in `165`.
- **What it does:** it returns the loss as a percentage of the perfect source's score, which is 81.7 jobs out of 100. The page defines points as jobs out of 100. The 5-point tie also comes from [SHOWDOWN](../../topics/SHOWDOWN.md), which counts jobs.
- **What it should do:** multiply the noise and loop loss by 0.817 before comparing with 5 and with "useless at".
- **By hand, likely inputs:** noise 7.0 mA and a 0.3 ms loop give 13.1 in the model, or 10.7 jobs. With $15,000 fingertips and "useless at 50":
  - Model: (13.1 - 5) / 45 x $15,000 = $2,700.
  - In jobs: (10.7 - 5) / 45 x $15,000 = $1,900.
- **Published results that move:**
  - The middle loss of a bought finger: 19 becomes about 15 to 16.
  - The noise limits in step 1 (7 to 23.5 mA) rise.
  - Bought drives gain, most of all with free time. Revision E's finger loss is near zero, so it does not change.
- **Confidence:** high on the units. "Useless at" is a judgement that could have been meant either way.

### 6. A mixed plan is counted under its most custom part

- **Where:** `model.py:235` and `248-249`.
- **What it does:** a plan with Revision E fingers and bought arms and legs counts as a win for "Full custom". So 37 of the 64 plans count for custom, 19 for the changed copy, 7 for the revised board and 1 for the bought drive.
- **What it should do:** show mixed plans apart, or say so under the table.
- **Why it matters:** the same page's average costs use one route on every joint. "Revision E wins 21% with free time" sits beside "$97,000 for Revision E", but the two describe different robots.
- **Published results that move:** no number is wrong. The reading of 21%, 14% and 6% changes. I found no explanation on the page.
- **Confidence:** high.

### 7. Motor heat is listed as an unknown but is not connected

- **Where:** `model.py:184-187`. `common_heat` feeds one summary number and no cost.
- **By hand:** a heat factor of 2 with friction 2 gives 1.43 / 1.414 / 1.11 - 1 = -9%. The leg motor is too hot, and the cost does not change.
- **Stored evidence:** the bought drive costs $144,387.33 at heat 0.7 and at heat 2.0.
- **Published results that move:** "motor heat changed no choice" is true only because it cannot. Two of the "110 single moves" test nothing. The motor is too hot in 0.23% of draws, so connecting it would hardly move the shares.
- **Confidence:** high.

### 8. Replacement boards are charged once, however many board versions there are

- **Where:** `model.py:194-197`.
- **What it does:** three versions (finger, arm, leg) pay for one set of replacements. `params.csv` gives the chance "that each Revision E board needs no replacement".
- **By hand, Revision E, likely inputs:** 1 / 0.3 - 1 = 2.33 replacements. If each version needed as many, that is 4.67 more. The cost is 4.67 x 140 h = 653 h and 4.67 x $1,900 = $8,900.
- **Published results that move:** Revision E and the changed copy would cost more. With free time the cash alone adds about $8,900 and $2,500.
- **Confidence:** low to medium. A later version may copy a proven one, and SCHEDULE counts the same way. The page should state the assumption.

## Smaller points

- **Harm ignores a dead stop.** `model.py:153` fixes the chance of a dead reset lead at 2.4%, even in draws where the reset line and its fix both fail. This is kind to bought drives in about 4% of draws.
- **One stale hand calculation.** The first test's text gets 2.96 and 6.57 mA. Its assertion uses 3.83 mA, which matches the code: 37.9 x 0.980 / 9.70. The code is right and the text is old.
- **Amplifier noise is added in a straight line.** `model.py:91` mixes two noise sources by amplitude. If they are independent, they add as squares. At a half share by power that is 0.79 instead of 0.75, about 5% more noise on a bought finger.

## Hidden assumptions

1. **A slow brake adds the same distance after a weak wrong output as after a healthy stop, plus 0.36% per ms.** This was compared only with full reversed voltage. All weak-output runs used a 20 ms brake, while the likely brake is 28 ms. A joint already moving faster would go further.
2. **Any overshoot beyond the allowance makes both arms, or both legs, worth nothing.** 1 mm too far costs as much as 100 mm.
3. **All inputs are independent.** The page says this.
4. **Every own board works in the end.** The page says this. Only quiet fingers carry a doubt.
5. **The bought drive's distances come from 8:1 gears.** The page says this. The recommended leg uses 15:1.
6. **"Best with hindsight" uses knowledge that no builder has.** It is a fair measure of regret, not a success rate.

## Right, and checked by hand

- **Units of waiting time.** Hours divided by (hours a week x 4.33) gives months, and months are priced per month (`model.py:228-231`).
- **Random inputs in the main run.** Each input has its own generator (`model.py:53`), and the triangular formula is correct on both sides of the peak (`model.py:44`).
- **Distances now start from the same place.** At 20 ms the healthy stop cancels, and the result equals the stored distance off the plan. The error withdrawn on 2026-12-22 is gone.
- **Healthy-stop curve.** It gives 35.5, 62.6 and 219 mm at 20, 28 and 60 ms. The runs gave 30.5, 60.1 and 217.6 mm. The 5 mm miss at 20 ms cancels there.
- **Runaways of a bought drive.** By hand 0.0124 with a watcher and 0.0549 without, per 500 h. The fault tree gives 0.0120 and 0.0522.
- **Stop board hours.** 545 and 202 h, with the beginner's pace counted once.
- **Learning an unknown.** The choice uses half of the draws and its value uses the other half (`study.py:39-47`), so luck is not counted as knowledge.
- **The straight-line shortcuts** for the value of an hour, of arms and of openness are valid, because the cost is linear in each.

**The second program is weaker evidence than it looks.** `by_hand.py` agrees to the dollar, but it repeats bugs 2, 4 and 5. It shows that the arithmetic was copied correctly, not that the rules are right. It covers only two plans: bought everywhere and Revision E everywhere.

## Test proposals (described, not coded)

| Bug | Test | Known answer |
|---|---|---|
| 1 | Push the reset line and its fix fully, then count draws in which both fail | 16%, within 1 point. Today 40% |
| 2 | Likely arm, 28 ms brake, reset line fails, fix works. Compare with a working reset line | Same distance, or a stated extra for the fix. Today 15 mm |
| 3 | For each route and joint, switch each protection from working to failed | Distance never gets shorter. Today Revision E's leg goes from 133.9 to 128.1 mm |
| 3 and 7 | Move each input to both ends and compare every cost to the cent | At least one cost changes, or the input is on a list of known dead inputs |
| 4 | The arm example above | $3,620, or $2,745 plus the value of the arm. Today $2,745 |
| 5 | Feed 10.1 mA of slow noise at 0.25 ms | 11.3 jobs lost in SHOWDOWN's data, within 3. Today 15.7 |
| 6 | One planted draw in which Revision E fingers with bought arms and legs is cheapest | Counted as "mixed", not "full custom" |
| 8 | Work for one and for three Revision E versions with a 0.3 chance | Replacements follow a rule written in `params.csv` |

## Experiment card

- **Question:** do the free-time ranking and the push table survive fixes 1, 2 and 5?
- **Why it matters:** the page says that the bought drive has "only a thin lead" when design time is free.
- **Method:** fix one bug at a time on the same 100,000 draws, as the "what changed" table already does.
- **Expected by hand:** paid time stays at 94 to 96% bought. With free time the bought drive gains about $2,000 on average from fix 2. Fix 5 also helps it, by an amount I did not estimate.
- **Would change our minds:** any plan other than "bought everywhere" becoming cheapest with paid time.
- **Load:** light, about one minute per run by the study's own note.
- **Priority:** high for fixes 1 and 2, medium for fix 5.
