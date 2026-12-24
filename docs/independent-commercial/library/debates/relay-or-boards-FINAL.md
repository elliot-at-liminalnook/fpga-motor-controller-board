# Final: plan a small guard between the relay and the boards; draw nothing yet

*Third judge, 2026-12-23. My view was written before I read the [first](relay-or-boards-VERDICT.md) and [second](relay-or-boards-VERDICT2.md) verdicts. Nothing was run. Project numbers are our simulation or estimates.*

## Vote: 3 to 0 for the small guard

- **Small guard:** the relay plus stop memory, doubled timers, reset transistor and stop wire. No processor. Never simulated.
- **Likely hours, four joints** ([list](../../../../independent/commercial/studies/stopspec/hours.csv), low confidence): relay 220, small guard 276, watching board 445, both boards 607.
- All judges read the same pages: agreement, not extra evidence.

## Decision and conditions

1. **First loaded bench joint, nobody in reach:** small guard, if the repaired comparison agrees. Fuse, main contactor and stop button must work without it. Test it at every start.
2. **Before a joint works unwatched:** the watching board, with its false stops repaired.
3. **Supply-cutting board:** stays on paper.
4. **Near people:** none is shown to be enough.
5. **Until our drive patch is [cleared](../../topics/PATCHREVIEW.md):** bare board or unloaded motor only.

## Why

- **The relay leaves the motor on** in 28 of 154 runs. A strict count gives 14 + 28 = 42 bad, against 13 with both boards. A "stop" order should cure 21; the other 7 need the reset lead.
- **The cure costs about 276 − 220 = 56 hours.**
- **The relay believes the drive.** With a health signal that always reads healthy, 119 of 154 relay runs were bad, against 25 with both boards.
- **A wire stuck at one level is safe:** it goes quiet and closes the brake. The danger is false pulses or a stuck timer. The small guard cures only the stuck timer.

## Two figures to stop using

- **"The relay had 8.7 mm less wrong motion."** A scoring error. Corrected by hand it is 1.9 mm more: a tie ([review](../code-joint/scoring-REVIEW.md), bug 1).
- **"Never lets go without the supply cut."** That run also disabled the main contactor, which by hand ends it after about 43 ms ([review](../code-joint/faults-REVIEW.md), N1).

## Where the judges differ

| Point | First | Second | My view |
|---|---|---|---|
| 119 of 154 | Shows how bad, not how often | Too high: the simulated computer never orders the brake | Both hold |
| Check the brake before the drive lets go? | Yes | In planned stops; for faults, simulate 3 and 45 ms | Second: a wild drive cannot wait |
| Healthy machines the watching board may stop | 1 of 28 | 0 of 28 | Too few to separate: 0 of 28 still allows about 3 ÷ 28 = 11% |

## What to do now

1. Draw nothing.
2. Repair the scoring, plant "output stage ignores off" with value 1 (it was zero), then run the comparison below.
3. Never quote "1 of 154" without "and 28 with the motor still on".
4. Name the small guard as first candidate in RECOMMENDATION step 5.

## Cheapest evidence that would reverse this

**Experiment card: does the small guard earn its place? Load heavy, priority 1.**

- **Rows:** relay, small guard, watching board, both boards.
- **Method:** each fault with an honest and a falsely pulsing signal. Add a stuck timer, a brake that does not grip, healthy work, and a computer that orders "stop". Count "motor off" separately.
- **By hand:** honest signal, the small guard ends most of the 28. False pulses, it stays near 119 unless the computer steps in.

Limits are our judgement:

- **Back to the relay:** the small guard ends fewer than 3 more runs, or stops healthy work the relay does not.
- **Watching board first:** the small guard has over 10 more bad runs of 154, wrong orders aside, **and** the repaired board stops no healthy machine in a set larger than 28.
