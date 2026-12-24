# Steel bar or another gear: count of three reviews

**2026-12-23. Desk review: nothing was built or measured.** Reviewer 3 voted before reading the [review](steel-shaft-or-other-gear-REVIEW.md) (vote 1) and [vote 2](steel-shaft-or-other-gear-VOTE2.md); votes marked * came after.

**Result: keep the $100 kit for a guarded bench, with a short, strong steel bar. All three agree. The bar's margin is thinner than the page says.**

*First yield*: the surface starts to stay bent. *Play*: free movement before parts touch. "None": no view given.

## Changes that stand

| # | Final wording | Votes 1/2/3 | Evidence | File affected |
|---|---|---|---|---|
| 1 | Fit half-inch 1144 steel, at most 40 mm free, with a test report showing 100 ksi (690 MPa) **yield**. No 1018 or annealed 4140 | Yes/yes/yes | First yield 147–154 N·m; 1018: 83 | `joint/outside/PARTS.md`; `library/gears/REPORT.md` change 1 |
| 2 | Hand peak: 128 N·m falling, about 148 if a driving fault ends as the brake bites. Margin 1.0–1.15 | None/yes/yes* | Recomputed: 68.6 + 0.97 × 81.6 = 148, no friction or play | Steel page, sum 2, card A |
| 3 | Bar length alone does not meet the 65 mrad stop rule. Measure the bar, shim if loose, zero sensors at mid-play | Yes/yes/yes | Bar tolerance alone gives 28 mrad | Steel page |
| 4 | Subtract expected twist before using that rule | None/yes/yes | Gear half as stiff: 8.5 + 8.5 + 49 = 66 mrad, even zeroed | Watcher; already in `topics/ROBOTPACK.md` |
| 5 | Keep corners sharp in the socket, after a trial fit. Turn only bearing seats | Yes/yes/yes | About 350 against 680 MPa at 105 N·m | Frame drawing |
| 6 | Measure the input key; inspect it after each set of stops | Yes/yes/yes | About 270 MPa on its side; no maker rating | `PARTS.md`; card D |
| 7 | Rated fallback: Neugart PLE080, 15:1 or 12:1. Count hard stops. Not the PLE060 | 12:1 only/yes/yes | 15:1: 176 maximum, 220 emergency, but 110 cyclic. PLE060: 109 against 88 | `topics/LEGRATIO.md` 210 (names it already) |
| 8 | Card C: 128 N·m must leave no lasting twist. Then load a spare bar to 150 and record | 128/150/both* | 150 is about first yield, so a small set there does not prove wrong steel | Steel page, card C |

**What steel does not fix:** the key, the socket and the gear's own play. The PLE080 clamps a 19 or 24 mm shaft, so switching later needs a new motor shaft.

**Order:** card E (loose fit), B (play, twist), C, then stops.

## Changes that fell

- **"40 mm of steel gets under 65 mrad."** Withdrawn; bar tolerance breaks it.
- **PLE060 as best rated gear.** It fails our own sum.
- **An 80 ksi certificate.** 128 N·m needs 87 ksi before any margin.
- **Widen play in the model.** Already `library/gears/REPORT.md` change 3.

## Undecided

| Question | Votes | What settles it |
|---|---|---|
| How likely is 148 N·m? | 2, 3* | Card A, motor stopping 0–20 ms before the brake bites. By hand, 18 ms gives about 118 |
| Is €650 a fair PLE080 budget? | 2 only, from a similar gear's search extract | A written quote |
| Is the WCP kit "equal"? | 2, 3*: "similar, unproven" | Its price, mass and play |
| Is "5:1 stage at 240" a joint limit? | 3 only: no | That stage sits next to the motor: 240 there is 720 at the joint. The socket's 250 is lowest (`library/gears/REPORT.md` 67, 99). Correct the row |
| Does 1144's sulphur weaken it in twist? | 1 only | Card C |

**Not checked by reviewer 3:** shop pages, forum posts, and the other gears' figures.
