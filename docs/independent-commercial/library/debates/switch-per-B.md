# The case for one supply switch per leg, against one per joint

*2026-12-23. One side only, answering [side A](switch-per-A.md). Nothing built or measured. Project numbers are simulation or estimates.*

**If this robot gets fast supply switches, fit one per leg and open it late.** Brake plus reset already stops a bad joint. The switch is only the backup, and two are easier to test than twelve.

**Words.** *Trip*: opening by itself on too much current. *Reset*: a wire that turns the drive's motor transistors off.

## The two worst facts for my side

1. **A drive that shorts the battery costs the whole leg at once.** The trip cannot wait. After a whole-leg cut with a foot in the air, 94 of 173 simulated robots fell ([ROBOTSTOP](../../topics/ROBOTSTOP.md)). Other faults stood in for the short.
2. **Our present switch is too small for a leg, and our pages prefer two branches per leg.** Four heavy joints could draw 4 × 41 = 164 A; the switch may trip from 140 A. [PACKAGE](../../topics/PACKAGE.md) line 46 advises two branches. The best split also cut falls from 23 to 9 of 39. A leg switch needs a new trip, fuse and clamp.

## My case

**1. The big fall gain needs no joint switch.**
- 2 of 76 fell, against 22 of 76. But the bad joint is off at 3.5 or 12 ms, before its cut at 13 or 21 ms.
- Code reading (`studies/robotstop/plant.cpp` 21–22). Confidence: high. Affects ROBOTSTOP 128.

**2. A leg switch also opens fast on a short in the leg's cable.**
- Side A gives that up. Its fuse needs about 2 ms; our switch opens at most 1.6 µs after its trip level ([TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf) p. 10).
- Until the fuse melts, the whole robot sags: to 15.6 V in a hand sum made for a shorted drive, with guessed resistances. moteus needs 10 V ([switch report](../switch/REPORT.md) 4).
- Maker's specification; estimate. Confidence: high for the times, low for the voltage. Affects SHORT.

**3. A cut leg has time to brake. A cut joint may not.**
- Six drives store 6 × ½ × 1.2 mF × (37.8² − 8²) V² = 4.9 J: 82 ms at 60 W. We allow 45 ms for braking.
- One loaded knee has 0.80 J for 30 W: about 26 ms.
- Estimate. Confidence: medium. Affects ROBOTSTOP 128.

**4. Twelve switches are twelve copies of an unproven circuit.**
- The chip allows 60 V/µs on its supply pins (SLUSEE5E p. 7). We simulate 196 or more.
- One branch board: 162 hours, likely. Joint version: not estimated.
- Maker's specification; our simulation; estimate. Confidence: high for the limit, low for the hours. Affects STOPBOARD.

## Answers to side A

| Its point | My answer |
|---|---|
| 1. Neighbours feed a shorted drive | **True, and a leg switch cannot stop it.** The 212 A needs 12 rad/s. At 6 rad/s it is 110 A, under the x1's 120 A peak ([LATEST](../../topics/LATEST.md)). Their survival is unknown |
| 2. Industry protects each drive | With a *fuse*, on 480 V machines. The same note treats disconnecting one drive as optional ([AN0127](https://controltechniquesfaqhelp.zendesk.com/hc/en-us/article_attachments/360071045713), pp. 2–3) |
| 3. 16 of 36 fell after a leg cut | That cut came at 13 ms. The [second review](../switch/SECOND.md) wants it late. With a failed knee, 0 of 12 legs then fell, against 2 of 12. That may be chance, at half body weight. At full weight, 3 of 7 fell ([WHOLELEG](../../topics/WHOLELEG.md)). For a real short, side A is right |
| 4. A leg switch must wait | The waiting knee carried 18 A, 34 A at worst; the motor's maker allows 40 A. An earlier joint cut was never run |
| 5, 6. Smaller switch, cheap silicon | Both true. But the leg needs two copies, and side A agrees hours cost more |
| Fewer falls from false openings | 0.33 against 0.89–1.0 rests on one fall in 36. At equal rates, twelve switches also end the walk six times as often |

## Outside example

One open quadruped has [one gate driver per leg](https://cp-legged-robots.github.io/cplrg-docs/Learn/Hardware/Power-Distribution-Board). It does soft start only, so it proves no protection.

## What I would build, if anything

- One switch per leg that conducts backwards, so braking energy can return.
- Normal stop: brake, reset, steady, cut.
- **Fallback:** two branches per leg, hips on one, knee and ankle on the other.

## What stays open

We found no rate for drive shorts, cable shorts or false trips. **If drive shorts are much commoner than cable shorts, side A wins.**

## Experiment cards

| | A. Two kinds of short | B. Broken reset |
|---|---|---|
| Question (tests) | How far does the robot's supply sag? (1, 2) | Does a late leg cut fell more robots than an early joint cut? (3, 4) |
| Method | Circuit model, both layouts: short a drive, then the leg cable | Whole robot, foot in the air |
| By hand | Cable short: 15.6 V on a fuse, under 1 V dip on a leg switch | Joint 0–1 of 36; leg unknown |
| Changes my mind | Fuse case stays well above 10 V | Leg cut fells clearly more |
| Load, priority | light, 1 | heavy, 2 |
