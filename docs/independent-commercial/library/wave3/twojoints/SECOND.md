# Count of the second reviews: two joints at once

**Seven changes stand, most with corrected wording. The slower planned stop (16 to 25 rad/s²), the 0.37 m distance and a new "orders gone" state fell.**

Written 2026-12-23 from [1](SECOND-1.md), [2](SECOND-2.md) and [3](SECOND-3.md). Nothing was run, built or measured. Arm figures are hand estimates for a drawn arm.

## Stands

| No. | Final wording | Votes | Evidence | File affected |
|---|---|---|---|---|
| 1a | **A shoulder fault also closes the elbow brake, as a planned stop of the elbow.** The elbow drive stays on, and keeps its supply, until the shoulder is still. Needs a mayr 8982 size 60 brake | 3 | Elbow needs about 27 N·m; its drive has 17. Brake and drive hold about 49. The listed 7 N·m brake leaves no margin | topics/ROBOTSTOP.md, STOPBOARD.md, PACKAGE.md:28 |
| 1b | **Size the elbow end stop by motion energy plus motor push, then add the braking shoulder.** Do not use 27 N·m as the design load | 2 (vote 3: our rule already covers it) | 3.1 J at 5 rad/s. The shoulder adds 27 N·m at the brake's minimum, 48 to 65 at its maximum: mayr allows +75 % (B.8981 and B.8982, p. 15, opened) | library/guide/mechanics.md, rule 3 |
| 3 | **100 rad/s² is impossible for the arm. Plan each stop for its pose:** close both brakes with the order to slow down, send the other joint's torque ahead, and limit speed first | 3 | Elbow would need 52 N·m. The shoulder drive itself allows about 54 rad/s² (straight, level, lowering) | topics/PACKAGE.md:142, `joint/host.py` |
| 4a | **Keep the 20 ms permission. Put all four clocks in one table that says which acts first** | 2 (vote 3: already settled) | Opened: [CONFLICTS](../../CONFLICTS.md) line 139 and row 20 | topics/VIRTUALJOINT.md, PACKAGE.md:140, RECOVER.md |
| 5 | **Add a self-distance check that slows the arm near the body.** Needed once an arm can reach a trunk or second arm. Legs: report only at first | 3 | 59 mm at 1.4 rad/s, 0.29 m at 4.7. The second blocks normal work | topics/ROBOTSTOP.md, WHERE-CUSTOM.md |
| 6 | **State that the whole-robot simulation cannot show a self-hit** | 3 | `collide` in `body.cpp`; missing from ROBOTSTOP's limits | topics/ROBOTSTOP.md, STEPPING.md |
| 7 | **Draw gap shapes before the frame: 25 mm finger, 100 mm hand. Cover what cannot keep them** | 3 | ISO 13854:1996, Table 1. The same rows of the 2017 edition are unverified | library/openmech |

**Cards.**
- R1 runs first. Add shoulder brakes of 105 and 144 N·m, and a planned stop with brakes.
- R2 needs a row for today's rule with its real 28 ms limp, and one for RECOVER's agreed path. Merge it with NEWFAULTS N26.
- R3 is **heavy**, not light. The columns of `robotstop/results/final-confirmation.json` hold no joint angles (opened).

## Fell

| Change | Votes to keep | Why |
|---|---|---|
| Plan stops at 16 to 25 rad/s² | 0 as written | It assumes a straight elbow that can still bend down. In front, the end stop prevents that. At 16 the hand travels about 0.7 m, further than with dead drives |
| 0.37 m from a 60° bend | 1 | The sum leaves out speed terms (torque that turning links put on each other). At the shoulder they are 13.8 N·m |
| "Orders gone" gets its own state now | 1 | No run shows fewer falls |
| Today's let-go rule is "wrong" | 1 | Say "unproven". In the "brake everything" runs healthy drives held for 45 ms (`robotstop/plant.cpp`, line 30, opened). Our rule goes limp first |
| A sharply bent elbow is within its drive | 0 | Same missing terms. At 100° about 22 N·m, not 16.6 |

**0.27 m for a straight arm** has two upholds. Use it only as a prediction for R1.

**Number to correct:** the elbow's speed rule is 2.0 rad/s, not 1.5 (`watcher/results/limits.json`, opened). It then trips from about 2.9 rad/s, not 2.3. One reviewer's sum.

## Undecided, and what settles it

| Question | Settled by |
|---|---|
| Bent-arm distance: 0.44 m is one reviewer's sum | R1 with speed terms |
| Which rule for a dead computer | R2 |
| Do Spot and Digit support our rule? One reviewer: only the order of stop, then cut | A maker's text on a dead balance computer |
| How the elbow's board learns of a shoulder fault | A design choice. Reviewer 3 suggests the robot computer, with no new wire |
