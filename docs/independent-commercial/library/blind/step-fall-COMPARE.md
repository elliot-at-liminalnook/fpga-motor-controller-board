# One leg joint fails while stepping: blind answer against ours

Written 2026-12-23. Compares [step-fall.md](step-fall.md), written without our numbers, with [ROBOTSTOP](../../topics/ROBOTSTOP.md), [STEPPING](../../topics/STEPPING.md) and their saved results.
Everything on both sides is simulation. Nothing was measured, and nothing was run for this page.

## Conclusion

**The headline numbers, 85% and 2 of 76, answer different questions. They do not contradict each other.**

- **The blind 85%** is for a robot that keeps walking on a limp or locked joint.
- **Our 2 of 76 (2.6%)** is for a robot that puts its foot down and stands, with a brake holding the bad joint and only that joint cut.
- **Limp joint, walking on: the two agree.** We have 86% falls, the outside paper 78%. On the pitch axes (hip pitch, knee, ankle pitch) both have 100%.
- **Locked joint, walking on: they disagree.** We have 32% falls, the outside paper 92%. Our very slow walk and short watch probably explain part of it. That is not tested.
- **Keep 2 of 76, but state its conditions.** The brake must grip, the walk is about 0.05 m/s, and the watch is 4 s. No outside study supports or refutes it.

## Terms

- **Limp:** the motor makes no torque. **Locked:** the joint is held at the angle where it failed.
- **Carry on:** the healthy joints keep following the walking plan.
- **Settle:** our rule. Put the lifted foot down, stop the plan, keep balancing.
- **Pooled:** all joints counted together.

## Same question side by side

Share that fell. "Outside" is the ordinary controller in TOLEBI, [arXiv 2602.05596](https://arxiv.org/abs/2602.05596), Table II. I reopened the table, and the blind page copied it correctly.

| Case | Outside | Ours | Agree? |
|---|---:|---:|---|
| Limp, carry on, all six leg axes | 77.7% | 248 of 288 = 86% | Yes |
| Limp, carry on, three pitch axes | 100% | 144 of 144 = 100% | Yes |
| Locked by a brake, carry on, all six | 91.7% | 24 of 76 = 32% (95% limits about 22 to 43%) | **No** |
| Locked by a brake, carry on, three pitch axes | 95.1% | 8 of 35 = 23% (about 12 to 39%) | **No** |
| Drive's own "hold", carry on, all six | no match | 214 of 288 = 74% | Not comparable: this hold sags under load |
| Limp, settle | not published | 177 of 288 = 61% | Nothing to compare |
| **Locked by a brake, settle** | not published | **2 of 76 = 2.6%** (0.3 to 9%) | Nothing to compare |

**Where our rows come from**

- Limp and "hold": `studies/stepping/results/dropconfirm.json`. These are 288 trials on only 6 robots, all in one step, watched for 5 s.
- Brake: `studies/robotstop/results/final-confirmation.json` and `final-repeat.json`, wiring "a switch per joint". These are 76 robots with one trial each, watched for 4 s.
- I counted the pitch rows from the saved files. Limp: 0 of 144 stayed up. Brake: hip pitch 3 of 14 fell, knee 0 of 11, ankle pitch 5 of 10.
- The limits in the brake rows are hand sums (Wilson's formula), except 0.3 to 9%, which is the page's.

**A trap: 65 of 76 is also 85.5%.** That is "carry on" with the whole leg cut, so six joints are lost. Its match with the blind 85% is chance and confirms nothing.

## Why the locked rows differ

None of these causes has been tested. The size of each is unknown.

1. **Speed.** Our robot moves 0.1 m in 1.87 s, or 0.053 m/s, and four of its nine steps are on the spot. TOLEBI trained at up to 0.6 m/s and does not state the speed behind Table II. The blind page's other study shows the trend: falls rose from 19% at 0.5 m/s to 32% at 1.0 m/s.
2. **Length of the watch.** Ours is 4 s, theirs at least 20 s. Of our 24 falls, 8 came at 1 to 2 s, 7 at 2 to 3 s and 9 at 3 to 4 s. They had not tailed off, so **32% is a lower bound**. One more robot was toppling at the end ([code study](../code-studies/robotstop.md)), which makes 25 of 76.
3. **The walk ends.** Our plan is a fixed list of nine steps. A late failure leaves few steps to fall in.
4. **The controller.** Ours follows a planned path. Theirs is a learned program that had never met the fault.

Both do agree that hip yaw and knee are the mildest joints to lock. Ours fell 0 of 13 and 0 of 11. Theirs fell 76% and 85%, the two lowest in that column.

## Which is better supported

| Question | Better source | Why |
|---|---|---|
| Walking on with a limp joint | Both together | Two separate models give nearly the same answer. Confidence medium |
| Walking on with a locked joint | Outside, for a normal walk | 20 s watch, and trained at up to 0.6 m/s. Still one paper, one robot, one controller. Confidence medium to low |
| Foot down, then stand | Ours, the only one | No published test was found. One model, one slow walk, stiff floor assumed. Confidence low to medium |

The blind page says itself that neither of its main studies tried a planned stop.

## Should our value change?

**No number changes. Four sentences should.** This page edits none of them.

1. **ROBOTSTOP, first paragraph, and RECOMMENDATION line 72.** Add: "at about 0.05 m/s, watched for 4 s, with a brake that grips".
2. **ROBOTSTOP, "How the joint stopped matters less than the cut".** Add "if the brake grips". In that table a limp joint is braked within tens of milliseconds. Left limp, 61% fell even under our rule, in STEPPING's test. The two tests used different robots and moments, so the gap is a guide, not a measured benefit of the brake.
3. **ROBOTSTOP, rules table, "carry on".** Note that 24 of 76 is a lower bound and that a faster walk probably does worse.
4. **"Do not ask it to walk away"** stands, now with outside support.

**What this moves in the design**

- **It strengthens the case for a brake on every loaded leg joint.** By hand, if the brake fails to grip in a share p of stops, falls are about 2.6% x (1 - p) + 61% x p. For p = 5% that is 2.5 + 3.0 = 5.5%, about double. The 5% is an example, not a known failure rate.
- **It does not move** the choice of drive, the stop board's timing or the wiring advice.
- **Do not carry 2 of 76 over to a faster walk.** Our own healthy robot already fails there: 1 of 12 finished at 1.0 s a step (STEPPING, "Limits of the controller").

## Experiment card

- **Question:** does the locked gap come from the 4 s watch and the slow walk?
- **Why it matters:** it decides whether 2 of 76 says anything about a normal walk.
- **Method:** repeat "carry on" and "settle" with only the bad joint cut, on the same 76 robots. Watch for 20 s, with a plan long enough to keep stepping. Add a third arm in which the joint stays limp because its brake does not grip.
- **Expected by hand:** carry on rises from 32% to well over 50%, because 9 of 24 falls came in the last second. Settle stays under 10%. Limp with settle lands near 61%.
- **Would change our minds:** settle above 10% at 20 s, or carry on still near 32%.
- **Load:** heavy. **Priority:** high for the longer watch, medium for the rest. A faster walk needs a better controller first.
