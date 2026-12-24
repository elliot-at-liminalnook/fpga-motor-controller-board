# The case for one supply switch per joint, against one per leg

*2026-12-23. One side only. Reading and hand sums; nothing built or measured. Project numbers are simulation or estimates.*

**If this robot gets fast supply switches, put them at the 12 leg joints, not at the two legs.** A leg switch takes five healthy drives with the bad one. It also cannot stop those neighbours feeding a shorted drive.

**But not now:** the [switch review](../switch/SECOND.md) says wait, and I agree.

**Words.** *Trip*: opening by itself on too much current. *Reset*: a wire that turns the drive's motor transistors off.

## The two worst facts for my side

1. **Our good fall count does not need a switch.** 2 of 76 stepping robots fell when only the bad joint lost supply, 22 of 76 when its leg did. But in the code, reset stops that joint before its cut (`studies/robotstop/plant.cpp` 18–32). So the switch matters only when a drive shorts the battery or a reset fails. We found no rate for either.
2. **More switches can open wrongly, and none is proven.** At equal false-opening rates, twelve joint switches cause about a third of the falls of two leg switches (0.33 against 0.89–1.0). The sample is small: the truth could be 1.7, which is worse. A falsely cut knee may have only 26 ms of stored energy. Its brake needs 24–32 ms ([failures](../switch/failures.md) 11, 12).

## The case

**1. A leg switch cannot stop the neighbours feeding a shorted drive.**
- Five neighbours store 5 × ½ × 1.2 mF × (37.8 V)² = 4.3 J, all on the drive side of the leg switch.
- A moving neighbour also generates into the short: 212 A at 12 rad/s for about 11 ms, against the x1's 120 A peak rating. The branch switch cannot help ([LATEST](../../topics/LATEST.md)).
- A joint switch cuts them off from it.
- Estimate; our simulation. Confidence: high for the wiring, medium for the amps. Affects LATEST, SHORT.

**2. Industry protects each drive on a shared supply.**
- Control Techniques warns that a failed drive receives the whole bus's energy. It wants a fast fuse at *every* drive ([AN0127](https://controltechniquesfaqhelp.zendesk.com/hc/en-us/article_attachments/360071045713), pp. 2–3). Limit: that is for 480 V machines.
- Fuses per drive do not rescue the leg layout. Ours melts in about 2 ms. The leg switch opens at most 1.6 µs after its trip level ([TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf) p. 10), so the leg goes first.
- Maker's advice and specification; estimate. Confidence: high. Affects WHOLELEG.

**3. When a leg switch opens, the robot pays.**
- With a foot in the air, 16 of 36 robots fell after a frozen drive and a leg cut. With only the bad joint cut, 0 of 36 ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).
- The frozen drive stands in for a short, which was not simulated.
- Our simulation. Confidence: medium. Affects ROBOTSTOP.

**4. A leg switch must wait. A joint switch need not.**
- In one known triple fault the drive ignores "off" and its reset lead is broken. The motor then pushes against its closed brake.
- Our latest rule waits one second, so the robot can steady itself, then cuts the leg. Just before that, a knee still carried 18 A, 34 A at worst ([WHOLELEG](../../topics/WHOLELEG.md)).
- A joint switch can cut once the brake grips, while the other joints keep balancing.
- Our simulation, one leg with half the body. Confidence: medium; the joint version was not run. Affects STOPBOARD rule 4.

**5. A smaller switch fits its load better.**

| | Two heavy joints | One |
|---|---:|---:|
| Healthy peak | 82 A | 43 A |
| Trip, same 1.7 margin | 140 A | about 73 A |
| Drive capacitors filled after 110 ms through 15 Ω | 95% | 99.8% |

- Six drives: 64%.
- Estimate ([switch report](../switch/REPORT.md) 6, 7). Confidence: medium. Affects SHORT 113, STOPBOARD 302.

**6. The silicon is cheap:** about $12.54 per heavy joint, $150 for twelve ([silicon](../switch/silicon.md)). Boards and hours cost more. Estimate, low confidence. Affects ROBOTSTOP 128.

## What I would build, if anything

- One transistor direction, so braking energy still reaches the shared clamp.
- A trip that stays off, and a test at every start.
- A fuse per leg and **no fast leg switch in front**. Only that fuse then clears a cable short: a real loss.

## What stays open

- Our driver chip allows 60 V/µs on its supply pins (SLUSEE5E p. 7). We simulate 196 or more. Both layouts suffer; mine twelve times.
- We found no published robot with a tested switch per joint, in two more web searches today.

## Experiment cards

| | A. Shorted drive | B. Broken reset |
|---|---|---|
| Question (tests) | Do five neighbours survive it? (1, 3) | Does an early joint cut beat a leg cut after 1 s? (4) |
| Method | Circuit model, both layouts, neighbours at 0, 6, 12 rad/s | Whole robot, foot in the air |
| By hand | Leg: supply lost. Joint: dip near 0.2 V | Joint: 0–1 of 36 fall |
| Changes our minds | Below 10 V even with joint switches | Leg cut falls no more often |
| Load, priority | light, 1 | heavy, 2 |

**If A fails, most of my case is gone.**
