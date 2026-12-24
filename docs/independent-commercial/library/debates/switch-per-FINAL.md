# Final: one supply switch per joint, or one per leg?

*2026-12-23. Third judge. Reading and hand sums. Project numbers are simulation or estimates.*

**Neither. Plan two supply branches per leg, one switch each: three hip joints; knee with ankle. Build no joint switches now.** This is not shown safe near people.

**Words.** *Reset*: a wire that turns a drive's motor transistors off. *Trip*: a switch opening by itself on too much current.

**My view before reading the verdicts:** two branches per leg. Reset, not the cut, stops the bad joint.

## The vote

| Question | Judge 1 | Judge 2 | Judge 3 |
|---|---|---|---|
| Joint switches now? | No | No | No |
| One switch per leg? | No | No | No |
| Two branches per leg? | Yes | Yes | Yes |
| Wait after a reset | About 1 s | Not known | Not known |

## Why

1. **The fall counts do not test a joint switch.** 2 of 76 robots fell with only the bad joint cut, 22 of 76 with its leg cut. But reset stopped that joint at 3.5 or 12 ms, before its cut at 13 or 21 ms (`studies/robotstop/plant.cpp`). Confidence: high.
2. **They do argue against an early whole-leg cut.** Foot in the air: 23 of 39 fell with a branch per limb, 9 with two per leg, 5 with joint switches ([ROBOTSTOP](../../topics/ROBOTSTOP.md)). Nine against five may be chance. Confidence: medium.
3. **Today's switch does not fit a leg.** Four heavy joints peak near 4 × 41 = 164 A; it may trip from 140 A. Half a leg needs about 88 A. Confidence: high.

## Conditions

- **A short:** the branch opens at once.
- **A reset:** neighbours stay powered; the cut comes later.
- **Pin speed:** the driver chip allows 60 V/µs (TI sheet, read by Judge 2). We simulate 196 or more. This blocks every layout.
- **Filling capacitors:** 110 ms suits two drives. Three reach 87% by hand (15 Ω × 3.6 mF = 54 ms). End on measured voltage.

## Where the judges differ

- **The wait.** Judge 1 accepts about 1 s. Judge 2 found that the current behind it is counted only in part. I checked: the [leg-study review](../code-studies/wholeleg-REVIEW.md) estimates up to about 120 A unseen. The motor's maker allows 80 A for 3 s. So "later" stands, but 1 s does not.
- **If drive shorts prove common.** Judge 2 asks only that joint switches save the neighbours. Judge 1 also wants fewer falls. So do I.

## What to do now

1. Build no switch. Brake and reset stop a joint.
2. RECOMMENDATION: credit the 2 of 76 to brake and reset. Choose two branches per leg, each fused and clamped.
3. STOPBOARD rule 4: cut later than 9 ms after a reset; mark the wait "not set".
4. Repeat the leg runs storing the whole motor current, then set it.
5. Log every drive failure by type.

## Cheapest evidence that would reverse it

**A circuit model of one shorted drive, then one shorted cable, in all three layouts** (light, priority 1).

- **By hand:** joint switches leave a dip near 0.2 V. With two branches, that half leg loses power.
- **Below moteus's 10 V even with joint switches:** their case is mostly gone.
- **Above it:** we also need signs that drives do short, and a whole-robot run (heavy, priority 2) with clearly fewer falls.

**One switch per leg** returns only with a larger switch, harmless late cuts, and cable shorts far commoner than drive shorts.

Nobody here found a rate for these shorts. I did no web search.
