# Second verdict: balance first, and do not brake a standing robot on a timer

**Side A wins the rule for now. Side B wins one step: a slow crouch, for some joints only.**

1. Lock the failed joint, land the foot, stop the plan, keep balancing.
2. If only a hip, ankle-roll or arm joint stopped **and both legs still have supply**, a slow crouch is allowed.
3. Close all brakes when somebody supports the robot, or when the balance program goes silent.
4. Distance or an overhead support protects people. No stop rule does.

2026-12-23. Reading and hand sums; project numbers are our simulation. First verdict not opened.

## How sure

- **No braking in mid step:** high for our model, medium for a real robot.
- **Balancing over "crouch, then brake":** low to medium. Nobody has run the second one.

## Deciding facts

**1. Braking a stepping robot fells it.**
- All brakes: 45 of 76 fell. Landing and balancing: 2 with only the bad joint off, 22 with its whole leg cut ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).
- The [code review](../code-studies/robotstop-REVIEW.md) makes these at most 47, 2 and 23.

**2. Both sides wrongly say the "2" needs a switch per joint.**
- Braking and resetting only the bad drive, branch left on, gives the same result: three of three reviewers ([switch](../switch/SECOND.md)).

**3. A supply cut can take away side B's crouch.**
- Those reviewers want a cut after every reset; when is unsettled.
- With a whole leg cut, crouching felled 24 of 24.
- The crouch takes 2 s; the 1 s cut in [WHOLELEG](../../topics/WHOLELEG.md) comes too early.
- I would cut once the robot is still and held. The price: one rare fault pushes up to about 120 A (by hand) until then ([review](../code-studies/wholeleg-REVIEW.md)).

**4. The crouch evidence is fair but flawed.**
- 1 of 220 fell with the joints in rule 2. With a knee or ankle pitch, 82 of 96 fell.
- With a stopped hip pitch, all 24 ended leaning 9 to 12 degrees ([first reading](../code-studies/robotstop.md)).

**5. By hand, a braked crouch is still easier to tip than a balancing robot.**
- Method of [pushes](../fall/pushes.md), weight centre 0.12 m lower: gravity's pull drops from 317 to 263 N·m/rad.
- Energy to tip: 1.37 + 3.40 − 3.07 = 1.70 J. Inertia: about 22 kg·m².
- Push: √(2 × 1.70 × 22) / 0.90 m = **9.6 N·s**. Standing braked is 8.1, standing balancing 11 to 14.
- A floor four times softer gives 249 N·m/rad, below 263: it topples.
- Low confidence: floor guessed.

**6. Outside sources do not decide it.**
- [arXiv 2611.15928](https://arxiv.org/pdf/2611.15928), Fig. 4: crouching first cut the impact from 124 to 11 J. Simulated, healthy robot; powered damping, not brakes.
- [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), VIII: a passive safe state needs no energy. A braked biped is not clearly one: a bump or soft floor can topple it.
- [Digit 5](https://spectrum.ieee.org/agility-robotics-digit-5-redesign) sits before a person can touch it. Faults are not discussed.

## Unsolved

- **Stopped knee or ankle pitch, or a cut leg:** no safe way down is known.
- **Balancing for minutes:** our runs watched only seconds.

## What would reverse it

- Side B's 60 s trial: "crouch, then brake" falls no more often than balancing, bumps included.
- A firm-floor test with less than 1 N·s between braked and balancing.
- Balance programs often failing within a minute.
- A tested way to sit or kneel.

**Do first:** the 60 s trial (heavy, priority 1), with the supply cut at 1 s, after the crouch, and never.
