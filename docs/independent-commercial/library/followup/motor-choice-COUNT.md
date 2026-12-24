# Motor choice: the count of three reviews

*2026-12-23. Counts [vote 1](motor-choice-REVIEW.md), [vote 2](motor-choice-VOTE2.md) and my vote 3 on [motor-choice.md](motor-choice.md). Hand sums only; nothing was measured. Vote 1 read an earlier version, so it is silent on some changes.*

**Buy one M8325s to test. Hold any larger order. No rival is proven better or worse.**

*Bad day: motor 10% weak, 30% more resistance, twice the gear friction. Back-EMF: the voltage a turning motor makes.*

## Changes that stand

| # | Final wording | Votes | Evidence | Affects |
|---|---|---|---|---|
| 1 | Buy one M8325s, as a motor on test | 3 of 3 | Cooling and inertia unpublished, resistance disputed | `RECOMMENDATION.md` |
| 2 | Buy no set before the bench tests | 2, vote 1 silent | Bad-day speed margin 1% (`points.csv`) | `RECOMMENDATION.md` |
| 3 | Add the delta-parallel TQ ILM85x23 to the ratio study, 14:1 to 18:1. Until then, "too close to call" | 3 of 3 | Hand margins run from -4% to +2% | `studies/gearing/catalog.py`, `topics/LEGRATIO.md` |
| 4 | Note 15 mΩ beside 20.8 mΩ for the MAD 8318 | 3 of 3 | One drive maker prints both | `studies/gearing/catalog.py` |
| 5 | First test: resistance, inductance **and back-EMF**. Then rerun the ratio study | 2 of 3 | See "33 mΩ" below | `topics/LEGRATIO.md` |
| 6 | Once resistance is measured, remove that part of the 30%. Keep a share for spread between motors | 2, vote 1 silent | 32 mΩ plus 30% counts the doubt twice | `studies/package/sweep.py` |
| 7 | Above 2.4 K/W, look closer; first let the brake or an easing move carry the friction. Above about 4.2 K/W, reject | 2, vote 1 silent | Hold falls from 20.3 to 15.5 A: 2.4 × (20.3 / 15.5)² = 4.1. Heat report: 4.2 | `library/heat/REPORT.md` |
| 8 | Buy a MAD 8318 only if cooling is above 2.4 K/W | 2 of 3; vote 1 wanted both now | The M8325s has its own pass line. Saves about $247 | `RECOMMENDATION.md` |

## Changes that fell

- **"Over 33 mΩ fails at any cooling": 1 of 3.** The speed check keeps full back-EMF although the motor is 10% weak. If weak magnets are the cause, the limit rises to about 47 mΩ. With the 14.3 µH one drive stored, it drops to about 30.
- **"The MAD 8318 fails on x1 current, however well cooled": 0 of 2, vote 1 silent.** I first accepted this, then checked the code. The page divides the *moving* current by the hold; the project divides the *standstill burst*, about 2 times the hold. The MAD then has about 6% spare. Its bad-day failure is motor heat: 15% short at 20.8 mΩ, a 1% pass at 15 mΩ.
- **"The only motor that passes": 0 of 2.** True only for the resistances we chose.
- **Build an ILM85x23 now: no votes.** It needs a housing, and this wiring has no price.
- **Switch to a maxon or TQ ILM-E motor: no votes.** All miss on speed at 15:1 with 9 cells.

## Undecided

| Question | What settles it |
|---|---|
| Does the ILM85x23 fit at 15:1? | Change 3, plus a price from TQ, if the owner asks |
| Which burst should the x1 heat check use? | Run both in the x1 heat model |
| Would slower switching rescue a rival? | At 15 kHz the x1 holds more, but its power limit leaves the M8325s only 0.5% (`topics/PACKAGE.md:80`). Try 17 to 18 kHz in change 3 |
| Which motor runs cooler? | A side-by-side test, only if change 8 is triggered |

**Limit:** margins under about 5% are smaller than our input errors.
