# Largest push while standing: blind answer against ours

Written 2026-12-23. Compares [push.md](push.md), written without our numbers, with [ROBOTSTOP](../../topics/ROBOTSTOP.md) and the study behind it. Our numbers are simulation or hand sums. Nothing of ours was built or measured.

## Conclusion

**The simple sum agrees. The advice built on it does not, quite.**

- **Same physics, same number.** Level with the weight centre, the blind page gets 15.1 N·s and our inputs give 15.2. At our push height that is 10.4 against our 10.6.
- **The contrast disagrees.** Our page says balancing is much better than closed brakes at 10 N·s. The blind page finds both limits about equal, and expects a real locked robot to do slightly better (13 against 10 N·s).
- **The likely reason is our springy stance.** By hand, our floor and gears together cost a braked robot about a third of its limit (11.9 down to 8.1 N·s). The floor alone costs about a fifth (10.0 down to 8.1), and its stiffness is a guess.
- **Keep 10.6 N·s as the simple sum. Stop calling it an upper limit, state the push height and length, and make the brake comparison depend on the floor.** No input of the joint model changes.

## Terms

- **N·s (newton-second):** force times time, the size of a push. 10 N·s is 100 N for 0.1 s.
- **Weight centre:** the point where the whole mass balances.
- **Braked, or locked:** every joint held still. The robot is a statue, in our simulation a statue on springs.
- **Simple sum:** the robot as one mass on a stick, which must stop before its weight centre passes the edge of the sole.

## The conditions differ

| | Blind page | Ours |
|---|---|---|
| Mass | 43.5 kg | 45.5 kg (1 kg in each hand) |
| Height of weight centre | 0.70 m, assumed | 0.71 m, from the drawing |
| Weight centre to sole edge, front | 0.093 m, from other robots | 0.09 m, from the drawing |
| Same, to the side | 0.1465 m | 0.125 m |
| Where the push lands | weight centre, 0.70 m | 1.02 m above the floor |
| Length of the push | short, under about 0.1 s; sums are instant | 0.1 s in the simulation; the sum is instant |
| Floor | rigid | 20,000 N/m under each sole corner, a guess |
| Balance program | ankles only | ankles, and the trunk swings with what is left over |

ROBOTSTOP does not state the push height or the length. They stand only in `studies/robotstop/hand.py` (`bump`) and `__init__.py` (`push`). Without them the two pages cannot be compared.

## Both values on our conditions

A push high up tips the robot more. So a limit at the weight centre is multiplied by 0.70 / 1.02 = 0.69 (blind) or 0.71 / 1.02 = 0.70 (ours). A push spread over 0.1 s is easier: the feet push back meanwhile, a factor of about 1.2.

| Front or back, push at 1.02 m | Blind, converted | Ours | Agree? |
|---|---:|---:|---|
| Simple sum, instant push | 15.1 × 0.69 = 10.4 N·s | 10.6 N·s | yes, within 2% |
| Simple sum, 0.1 s push | 10.4 × 1.2 = 12.5 | 12.7 ([pushes](../fall/pushes.md), step 2) | yes |
| Locked, rigid floor and gears, instant | 16.5 × 0.69 = 11.3 | 11.9 (same page, floor table) | yes, within 5% |
| Locked, with losses, instant | 13 × 0.69 = 8.9, range 6.9 to 11.0 | 8.1 by hand. Simulation: 0 of 48 fell at 5 N·s, 47 of 48 at 10 | yes |
| Balancing, expected on hardware, 0.1 s | 10 × 0.69 × 1.2 = 8.2, range 6.6 to 10.7 | Simulation: 2 or 10 of 48 fell at 10 N·s, 48 of 48 at 15 | **no: ours is higher** |
| To the side, simple sum, instant | 23.8 × 0.69 = 16.3 | 14.7 | yes, the sole edge explains it |

The simulation counts by side come from pushes.md. Its [review](../fall/REVIEW.md) recounted them. I did not count again. "2 or 10" means only the bad joint cut, or its whole limb cut.

## Where they disagree

**1. Does balancing beat closed brakes?**

- Ours: at 10 N·s all 24 braked robots fell from at least one side, against 2 or 10 of 24 balancing ones.
- Blind: ideal limits 15 against 15 to 16.5 N·s, so no real difference.
- The hand sum explains the gap. The soles resist at most 45.5 × 9.81 × 0.09 = 40.2 N·m. Our floor and gears give 588 N·m per radian, so the robot has already leaned 40.2 / 588 = 0.068 rad when that limit is reached.
- It is lost at 40.2 / 317 = 0.127 rad. More than half the margin is gone in sag.
- The limit drops from 11.9 to 8.1 N·s. With a rigid floor and our gears it is 10.0 (pushes.md).
- 10 N·s lies between our braked and balancing limits. That one test size shows the contrast at its largest.
- **Better supported:** the blind page on the principle, because a rigid statue is plain mechanics and a second author's sum gives the same result (TUlip robot: 6.23 N·s locked, 6.58 with ankles). Ours is better for a springy robot on a soft floor. Neither has a measured locked robot.

**2. How much of the ideal does real balancing keep?**

- Blind: about 0.6 to 0.7, from two measured robots (0.59 and 0.72).
- Ours: nearly all of it, in simulation.
- **Better supported:** the blind page for "expect less than the sum", because it rests on hardware. The size of the loss is weak. One robot had slow, springy ankles. The other was not tested for its limit.
- Against it: a real 43 kg robot stood 12 N·s without a step (pushes.md, finding 5). Its push height was not found.
- A fair range for our robot is still "6 to 12 N·s, unknown until tested", as the review says.

## How independent is this check?

- The blind sum used its own mass, height and foot length. So its match with our 10.6 is a real check of our arithmetic and geometry.
- It is not a check of the method. Both use the same textbook formula.
- The hardware ratios are not new evidence. pushes.md uses the same two theses. Count them once.

## Should our value change?

| Place | Now | Change |
|---|---|---|
| ROBOTSTOP, "By hand", bump line | 10.6 front, 14.7 side, "upper limits" | Keep the numbers. Say "instant push, 1.02 m up". For our 0.1 s push the same sum gives 12.7 and 14.7 × 1.2 = 17.6. With the body's real inertia the front is about 14.0 |
| ROBOTSTOP, "Harder bumps" | no height or length given | Add: 0.1 s, 1.02 m above the floor |
| ROBOTSTOP, summary, step 6 and "much better" | brakes lose clearly at 10 N·s | Add: on our guessed floor. On a firm floor the two may be close |
| STATUS, 21:30 entry | braked robots fall at 10 N·s | Add the same condition |
| Joint model inputs | arm pushes only | None. "Person pushes down" is 20 N·m at one arm joint for 0.3 s, a different quantity |

**What that would move**

- The rule "keep balancing while people are near" stays, with a weaker reason. Closed brakes have not been shown to be better either.
- "Braking everything while stepping is wrong" does not move. It rests on 45 of 76 falls without any push.
- The drive choice and the stop boards do not move.
- If a firm floor closes the gap, closing all brakes on a robot that stands still becomes a fair and simpler choice.

## Experiment card

**Does the floor decide "brake or balance"?** This is card 1 of pushes.md. The blind result is a second reason to run it.

- Question: how far apart are the two limits on a firm floor?
- Why it matters: it decides whether step 6 needs its warning about pushes.
- Method: repeat the bump study at floor stiffness × 0.5, 1, 4 and 16, pushes of 5 to 14 N·s in steps of 1, front and back.
- Expected by hand, braked: 5.5, 8.1, 9.6 and just under 10.0 N·s. Balancing: 11 to 14.
- Would change our minds: less than 1 N·s between the two on a firm floor.
- Load: heavy. Priority: high.

## Confidence

- The simple sums agree: **high**. I redid the conversions and the braked energy sum by hand.
- Floor and gears cause the disagreement: **medium**. The hand sum supports it, but no run on a firm floor exists.
- The real limit of our robot: **low**. No measurement exists for a locked humanoid, and I did no new search.
