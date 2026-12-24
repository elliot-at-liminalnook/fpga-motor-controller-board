# Which of our 15 experiments are already answered?

**One is mostly answered, 13 are partly answered, one is open. Drop one, shrink 13, keep one.** Most pages found enough to decide without the full job.

*2026-12-23. Merged from [the queue](../QUEUE.md) and the 15 linked pages. Outside sources were not reopened. Nothing was run. Project numbers are simulation or estimates.*

**Words.** *Guard:* a stop board with timers, no processor. *Drag:* torque needed to turn an unpowered motor.

## The 15 jobs

| # | Question | Known? | Answer and source | Verdict |
|---:|---|---|---|---|
| [1](prior-1.md) | Healthy stop length | **Known**, size by hand | Send the slowing torque (Modern Robotics, KUKA test): about 48 mm, not 62.9 | Shrink: 10 runs |
| [2](prior-2.md) | Board rules against healthy work | Partly | They misfire (our code; Danfoss, KEB, Siemens manuals) | Shrink: 9 tiny inputs |
| [3](prior-3.md) | 15:1 with drag, 60 A | Partly | 60 A leaves 6% (our study); drag from moteus data | Shrink: 1 test, 1 table |
| [4](prior-4.md) | Shoulder brake, sensor | Partly | Brake size 80 (mayr, German insurers) | Shrink: measure gear, 4 runs |
| [5](prior-5.md) | n1, c1 current | Partly | n1 held still: 8.4 A, or 13 A with a shorter temperature taper (moteus tables) | Shrink: maker's calculator |
| [6](prior-6.md) | Force on a blocked hand | Partly | A held stop leaves a squeeze (2,250 measured collisions) | Shrink: 72 runs |
| [7](prior-7.md) | Relay, guard, watching board | Partly | Brake plus motor-off (Siemens, IFA). Lying health pulses: open | Shrink: logic check, 61 runs |
| [8](prior-8.md) | Wrong current readings | Partly | Sum check works, except for three equal errors (VESC code) | Shrink: fix filter, 32 runs |
| [9](prior-9.md) | When to cut supply | Partly | Settle, then cut (Spot). Safe blind wait: open | Shrink: 2 light cards, 1 heavy |
| [10](prior-10.md) | Stop button while stepping | Partly | Stop first, cut second (Spot, Digit). Timer: open | Shrink: 71 runs |
| [11](prior-11.md) | Ninth cell | Partly | Eight cover slow walking, stairs, crouching (Duke robot, human data) | **Drop**; add counters to later runs |
| [12](prior-12.md) | Reset wire | Partly | Works on paper (ST, TI); some chips need a power cut (NXP) | **Keep**, new mix |
| [13](prior-13.md) | Brake time | Partly | 20 ms mean (mayr); ours by hand 25, slow end 34 | Shrink: 10 cool clicks per brake |
| [14](prior-14.md) | M8325s good enough? | **Not known** | No heating test found; one reading each of resistance and drag | Shrink: two gates |
| [15](prior-15.md) | Gentle fingers | Partly | 0.5 N shown; 0.2 N once (raspberry robot) | Shrink: choose force level first |

"Drop" for job 11 is this editor's word; its page says "shrink".

## Work saved

**Computing.** Four jobs state enough to count runs.

| Job | Planned | Now |
|---|---:|---:|
| 1 | 3 machines × 2 = 6 | 10 |
| 4 | 6 brakes × 4 speeds = 24 | 4 |
| 7 | 154 × 4 × 2 = 1,232 or more | 61 |
| 10 | 80 × 4 = 320 or more | 71 |
| **Sum** | **1,582** | **146** |

**About 1,436 runs saved, or 91%.** We give no hours, because these runs were never timed.

**Bench.**

- **Job 13:** no warm closings saves two to three hours.
- **Job 14:** shorter later runs save about 190 minutes, if the first full run proves them.
- **Job 15:** the $298 c1 noise test waits.
- **Job 12:** 535 varied pulls replace 3,000 similar ones. Better coverage, little time saved.

## What truly needs running, in order

The order is judgement. Computing needs no purchase, so it comes first.

**Computing**

1. **Job 1, ten runs.** Later distances are measured against this stop. Repair F3 first.
2. **Job 7, logic check, then 17 + 44 runs.** The 44 runs with lying pulses can still change which board is drawn first.
3. **Job 8.** By hand, our patch misses a dead sensor above about 3 rad/s. Plant one at 5 rad/s, repair the filter, then do the 32 runs.
4. **Job 9, two light cards.** They test the silence rule and size the current nobody notices, which sets the blind wait.
5. **Job 10, 71 runs.** Heavy. Needed before the timer is fixed, not before the wiring is drawn.

**Bench.** Parts need the owner's yes. The brake and motor procedures are not approved for use. Nobody within reach of a powered joint.

1. **Job 12.** The plan to buy drives rests on this wire. Repair the restart lock and the emulator's reset flag first.
2. **Job 14.** Resistance and drag, then one heat run.
3. **Job 4, gear stiffness and play.** Simulation only returns the values we typed in.
4. **Job 13,** every brake on arrival.

**Can wait:** job 2 until somebody writes the board program; job 6, whose rule can be adopted now; job 9's heavy card; job 15.

## Where the pages disagree

- **Motor drag.** Page 3 found no M8325s figure and tests up to 0.165 N·m. Page 14 found one motor at 0.102. Use 0.10, range 0.05 to 0.17. At 0.102, 15:1 on a bad day lands between 3% short and 2% spare, not 7% short.
- **Arm shape.** Page 7 finds our simulated load too compact. Job 1 therefore repairs our yardstick, not a real arm's stop distance.

## Change now, without a run

- Do not quote 62.9 mm as our healthy stop.
- Choose size 80 for the shoulder brake.
- Consider the n1's shorter taper before an x1 at the elbow.
- Never wait 3 s blindly before cutting the supply.

## Limits

"Not found" means not found in short searches. Many hand sums share the simulation's inputs, so agreement is not proof.
