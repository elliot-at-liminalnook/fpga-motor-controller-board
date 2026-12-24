# Debate, side A: keep balancing when one joint fails near a person

**Lock the failed joint, put the lifted foot down, stand, and keep balancing. Do not brake or lower the whole robot first.** A robot that locks in mid step usually falls, and the person is beside it.

Written 2026-12-23 from reading and hand sums. Project numbers are our simulation. Nothing was built.

**Braked:** every joint is locked by its spring brake. **Whole-leg cut:** the supply switch turns off all six drives of a leg. **N·s:** size of a push, force times time.

## The case

**1. Braking everything felled 45 of 76 stepping robots. Foot down and balance felled 2 of 76.**
- Same robots, joints, moments. The 2 needs a supply switch per joint, not designed yet. With a whole-leg cut it is 22, still half of 45.
- Foot in the air: all-brakes felled 34 of 39.
- Source: [ROBOTSTOP](../../topics/ROBOTSTOP.md), "What the healthy joints should do".
- Type: our simulation. Confidence: medium, one model, guessed floor.

**2. Going down at once is worse.**
- "Foot down, then crouch" felled 21 of 76 with only the bad joint cut, and 76 of 76 with a whole-leg cut.
- A stopped knee or ankle pitch keeps one leg long, which tips the robot.
- Source and evidence: as 1.

**3. The fall is the larger hazard.**
- By hand, the standing robot stores 45.5 kg × 9.81 m/s² × 0.71 m = 317 J above the floor.
- Falling parts reached the floor at up to 4 m/s, the head point 7.4 m/s. Hands stayed below 0.9 m/s in 95% of stepping runs, against 1.1 braked.
- Crash tests of a wheeled device, 60 kg empty and 133 kg with a rider, put serious-injury risk below 5% under 1.5 m/s or with soft covers ([Scientific Reports 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8960768/), abstract). Only a scale, not our limit.
- Type: estimate; our simulation; measured. Confidence: medium for speeds, low for injury. One search found no study of humanoids falling onto people.

**4. A braked robot cannot answer a touch.**
- A 10 N·s knock felled 24 of 24 braked robots from at least one side. Balancing: 2 of 24, or 10 of 24 with a whole-leg cut.
- Source: ROBOTSTOP, "Harder bumps". Type: our simulation. Confidence: low to medium. On a rigid floor the [hand sums](../fall/pushes.md) shrink the gap to 1 to 4 N·s.

**5. Work on real robots points the same way.**
- A 70 kg humanoid was pushed 15 times under each of two balance programs. One recovered 14 times. With the other, the operator always pressed stop. Switching to a "simple" controller would discard the one that recovers ([arXiv 2611.15928](https://arxiv.org/pdf/2611.15928), section IV). Measured, no failed joint.
- A Unitree G1 reached balanced standstill in 12 of 12 broken safety links, in 0.5 to 1.3 s. Freezing at once in mid step is "generally infeasible" ([arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), VII and VIII). Measured on a healthy robot.
- After an arm sensor fault felled Digit at a show, its maker changed it: the arm freezes and the robot stays up ([IEEE Spectrum](https://spectrum.ieee.org/falling-robots)). Maker's report.
- Confidence: medium. None tests our exact case.

## The two worst facts for my side

**1. Balancing trusts the part nobody can certify.** It needs power, sensors and a healthy program just after something failed. A closed brake needs none. The G1 paper says this risk has no failure figure and no governing standard (VIII). In another study, real G1 stops fell 1 to 28 times in 30, depending on the movement ([arXiv 2609.02358](https://arxiv.org/pdf/2609.02358), 5.3).

**2. With a stopped knee or ankle pitch we know no safe way down.** A crouch felled 24 of 24. So somebody must come and support a powered robot that may fall. Digit 5 is meant to do the opposite: sit and cut motor power before anyone is in reach ([IEEE Spectrum](https://spectrum.ieee.org/agility-robotics-digit-5-redesign)).

## Where I give way

- **Not stepping, nobody touching it:** braked and balancing fell about equally, 5 and 4 of 240. Braked hands sank 0.07 m in a lift, against 0.20 m. If a hand is about to trap someone, brake that arm.
- **Only a hip, ankle-roll or arm joint stopped and cut:** a slow crouch felled 1 of 220. Lower it, once both feet stand.
- **Balance program silent:** close the brakes after the agreed silence.
- **An arm bolted to a bench:** brake it.
- **Already falling:** neither side has an answer.

## What I ask the project to decide

1. Keep ROBOTSTOP steps 1 to 3 as the first response. Affects `topics/ROBOTSTOP.md`.
2. Design the switch per joint. Affects `topics/STOPBOARD.md`, `RECOMMENDATION.md`.
3. Say plainly: distance or an overhead support protects people. Balancing only makes a fall less likely.

## Experiment card

- **Question:** which rule gives a bystander the fewest hard hits?
- **Why:** we count falls and hand speed apart.
- **Method:** 80 stepping robots with one stopped joint. A virtual bystander at 0.5 and 1 m, on four sides. Count contacts above 1.5 m/s for: balance, all brakes, crouch, and balance that brakes past a lean limit. Repeat on a firm floor.
- **Expected by hand:** hits follow falls: about 45 to 2, or 45 to 22 with a whole-leg cut, before counting direction.
- **Would change my mind:** all-brakes hits no more often than balance.
- **Load:** heavy. **Priority:** 1.
