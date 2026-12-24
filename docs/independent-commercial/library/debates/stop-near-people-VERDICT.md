# Verdict: keep balancing first. The ending depends on which joint stopped

**Side A wins the first seconds: foot down, stand, balance. Side B wins part of the ending: a slow crouch is allowed after a stopped hip, ankle-roll or arm joint. B's last step, braking with nobody holding the robot, is not adopted yet.**

Neither rule protects a person. Distance or an overhead support does.

Judged 2026-12-23 from [A](stop-near-people-A.md), [B](stop-near-people-B.md) and their main sources. Project numbers are our simulation or hand sums. Nothing was built.

**Braked:** every joint locked by its spring brake. **Cut:** the supply switch opens. **N·s:** size of a push, force times time.

| Decision | How sure |
|---|---|
| Do not brake everything in mid step | High in our model, medium for a real robot |
| Stopped knee or ankle pitch, or a cut leg: stand until supported | Medium: one crouch tried |
| Other single joint: slow crouch once both feet stand | Medium: flat floor only |
| Then brake, nobody holding | Low: never bumped |

## What decided it

**1. Braking in mid step fells the robot.**
- 45 of 76 stepping robots fell. With "foot down, then stand" and only the bad joint cut, 2 of 76 fell.
- Source: [ROBOTSTOP](../../topics/ROBOTSTOP.md), rule table.

**2. The crouch fails for two joints, not in general.**
- A quotes 21 of 76 falls for "foot down, then crouch". I split those stored runs by joint (`studies/robotstop/results/final-*.json`).
- Knee or ankle pitch: 20 of 21 fell. Any other leg joint: 1 of 55.
- So the program must know which joint stopped. A wrong name was never tried.

**3. A braked robot is easier to tip, but the gap rests on a guessed floor.**
- At 10 N·s, 24 of 24 braked robots fell from at least one side. Balancing: 2 of 24, or 10 of 24 with a whole leg cut.
- By hand the limits are 8.1 N·s braked and 11 to 14 balancing. On a rigid floor, braked rises to 10.0 ([pushes](../fall/pushes.md)).
- Same sum for B's braked crouch, weight centre 0.12 m lower, stiffness unchanged: about 9.6 N·s (my estimate).
- On a floor four times softer even that crouch tips by itself: gravity pulls with 45.5 × 9.81 × 0.59 = 263 N·m/rad, the floor gives 249.

## Corrections to both sides

- **The good result may not need a switch per joint.** In the code (`studies/robotstop/plant.cpp`, `strike`) the bad drive is off at 3.5 or 12 ms, before the cut at 13 or 21 ms. A leg cut that waits until the robot stands might do as well. Untested; no help when a drive shorts the supply.
- **The outside evidence is for healthy robots, on both sides.** B's 11 J against 124 J is simulated ([arXiv 2611.15928](https://arxiv.org/pdf/2611.15928), IV-C). A's 12 of 12 stops were lost links ([arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), VII).
- **B is right that balancing has no known failure rate** (same paper, VIII). Our runs last seconds, so they cannot show that waiting is safe.

## Cheapest evidence that would reverse it

**Card: bump the braked crouch.**
- **Question:** is "crouch, then brake" as hard to tip as "stand and balance"?
- **Method:** 24 robots, one stopped hip, ankle-roll or arm joint. Bumps of 8, 10 and 12 N·s from four sides, on our floor and one four times stiffer.
- **By hand:** the crouch tips near 9.6 N·s on our floor.
- **Changes our mind:** it falls no more often than balancing at 10 N·s. Then B wins this ending.
- **Load:** heavy. **Priority:** 1.

## What to do now

1. Keep ROBOTSTOP steps 1 to 6. If the joint's name is in doubt, stand and do not crouch.
2. Keep "close all brakes only once somebody holds it" until the card has run.
3. If the balance program goes silent, let hardware close the brakes after a short agreed silence ([second review](../fall/SECOND.md)).
4. Test a late leg cut before designing 12 joint switches. Affects `topics/STOPBOARD.md`, rule 4.
5. Write in `RECOMMENDATION.md`: nobody within reach of a stepping robot, and an overhead support for every test.
