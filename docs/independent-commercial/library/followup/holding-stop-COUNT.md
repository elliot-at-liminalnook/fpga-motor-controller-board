# Holding a load: count of three reviews

**2026-12-23. Desk review; nothing was run.** Reviewer 3 voted before reading the [review](holding-stop-REVIEW.md) (vote 1, on an earlier version of [the page](holding-stop.md)) and [vote 2](holding-stop-VOTE2.md). A dash means no view on the change itself.

**Result: plan a knee brake of about 5.5 N·m, and ask mayr first.** The mayr Lean 80 needs no change to the stop board's brake output.

## Changes that stand

| # | Final wording | Votes 1/2/3 | Evidence | File affected |
|---|---|---|---|---|
| 1 | At the knee, plan room for a 5.5 N·m motor brake (82 N·m after 15:1, cold). The virtual joint keeps its 4 N·m brake | yes/yes/yes | The package gives heavy joints 37.8 N·m; a deep crouch needs 35 (simulation). Lean 80 and Cobot 80 share coil values: 24 V, 60.6 W, then 8 V, 6.7 W (mayr P.898000.V06, pp. 6, 8) | `topics/PACKAGE.md`, brake row |
| 2 | Ask mayr and KEB first, Kendrion third. Ask KEB by torque and diameter | yes/yes/– | KEB's two tables disagree. Kendrion's sister manuals ask for 24 V ±10 % and breaking-in | `RECOMMENDATION.md` |
| 3 | No deep crouch on one leg | yes/yes/yes | 40 kg × 9.81 × 0.212 m = 83 N·m; the Lean gives 82 | `topics/ROBOTSTOP.md` |
| 4 | Give each brake a service plug that disconnects the board, gives 24 V and 2.5 A to open, then 8 V. Prop the limb first: it will drop | –/yes/yes | Vote 2 found no hand release in the mayr manuals | `topics/STOPBOARD.md` |
| 5 | Open a loaded brake only when its motor carries the load | –/yes/yes | One at a time is already there. "Motor first" is our own rule | `topics/STOPBOARD.md`, step 5 |
| 6 | KEB and Kendrion: break in before the gear is fitted. mayr: measure the torque first, run in only if low | –/yes/yes | mayr B.8981 and B.8982, section 10.2: the torque is valid for new linings | Assembly steps, not yet written |

**Limit of change 1:** it rests on hand sums. In [ROBOTPACK](../../topics/ROBOTPACK.md), 60 instead of 37.8 N·m showed no gain on 12 simulated robots.

## Changes that fell

- **Break in every brake.** Two against, none for: mayr's manuals contradict it.
- **A larger brake for one-leg crouches.** Vote 1 refuted it and the page dropped it. A robot locked on one foot tips over anyway.
- **"Lock the knees, not all joints".** It is a question, not a change. ROBOTSTOP already has a rule.
- **Check joints after a sink; second holder on the heavy arm.** Already covered by STOPBOARD's start test and [HOLDARM](../../topics/HOLDARM.md).

## Undecided

| Point | Raised by | What settles it |
|---|---|---|
| Travel a stronger brake saves: 62 against 25 mm (vote 1), or 170 against 42 mm with a lever that grows as the knee folds (vote 2) | 1, 2. Both sums repeat | Card E, from the 80° crouch, with 3.6 N·m included |
| 200 N·m bench flange for a Lean | 2 | 5.5 × 1.75 × 15 = 144 N·m passes the 100 N·m flange's safe limit (120), not its last one (150). Decide before a geared bench test |
| Shaft for the Lean | 3, new | Smallest bore 15 mm (mayr p. 6); our planned shaft is 8 mm (`outside/data.py`). Needs a drawing |
| Holding voltage for KEB | 3, new | If its coil is for 24 V, 37.5 W means 15.4 Ω. Our 8 V gives 4.2 W; KEB states 9.4 W. Ask KEB |
| Slipping torque of KEB and Kendrion | 2 | Only mayr states it. Ask both |

**Order:** ask the makers, run card E, then choose. Changes 3 to 5 need no maker's answer.
