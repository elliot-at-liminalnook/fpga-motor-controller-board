# Second verdict: start with a small timer guard, not the bare relay and not both boards

*Second judge, 2026-12-23. First verdict not read. Nothing was run. Project numbers are our simulation or estimates.*

## Decision

- **First loaded joint, nobody in reach:** side A wins the order, with additions. Per joint: two electronic timers on the health wire (the drive's "I am working" pulses), each with its own brake switch, and a reset transistor. Shared: a memory that stays stopped, and a planned-stop input. Test it at every start.
- **Before a joint works unwatched:** side B wins. The guard must measure the joint itself. The watching board comes next, once its rules are repaired.
- **Supply-cutting board:** stays on paper. Use a fuse, main contactor and stop button.
- **Near people:** neither is shown enough.
- **Draw nothing yet.** Repeat the comparison first. Our drive patch is [not cleared for a loaded joint](../../topics/PATCHREVIEW.md).

## How sure

- Not both boards first: **high**.
- Small guard over bare timer: **medium**. Nobody has simulated it.

## Deciding facts

1. **The relay's "8.7 mm less wrong motion" is a scoring error.** Side B concedes it needlessly. Corrected by hand, the relay is 1.9 mm *worse*: a tie ([scoring review](../code-joint/scoring-REVIEW.md), bug 1).
2. **The table hides a false stop.** The boards stopped one of eight undisturbed machines, and its rows were dropped. The relay let it run (same review, bug C).
3. **B's "stuck wire" is misnamed.** A wire stuck high or low gives no pulses, so the brake closes ([FAULTWIRE](../../topics/FAULTWIRE.md), line 45). "Always healthy" needs a stuck timer or switch, or false pulses. Doubling and a start test address the stuck parts.
4. **B's 119 of 154 is an upper figure.** In the code, the robot computer hears a drive fault but only slows its plan. It never asks for the brake (`joint/host.py`). A real one could.
5. **A's "1 of 154" is too kind.** In 28 more runs the motor never let go; I found the rows. In 21, a "stop" should cure it. The other 7 need the reset lead.
6. **"Never without the supply cut" does not hold.** That run also removed the main contactor, which by hand ends the push after about 43 ms ([faults review](../code-joint/faults-REVIEW.md), N1).
7. **Falling robots argue against an early cut, not against watching.** Braking and resetting only the bad joint, branch left on, does as well as a switch per joint ([switch count](../switch/SECOND.md), change 1).
8. **Hours for four joints:** timer 220, small guard 276, watching board 445, both boards 607. I repeated the `hours.csv` sums. Low confidence.

## What the small guard still misses

- Wrong orders, and a drive that pulses while it is wrong. Slow drift passes both boards too.
- A loose health wire resets a healthy drive. After 3 ms, the arm falls until the brake grips (24 to 32 ms). After 45 ms, a wild drive has pushed longer. Simulate both.
- If the brake does not grip, "motor off" drops the arm. In planned stops the robot computer should check first.

## What would reverse it

Repeat the comparison with "ignores off" planted, "motor off" counted, a computer that sends "stop", a stuck timer, and healthy work. Limits: my judgement.

- **To the bare timer:** the small guard ends fewer than 3 more runs, or stops healthy work.
- **To the watching board first:** the small guard has over 10 more bad runs of 154 than the boards, wrong orders aside, **and** repaired boards stop none of 28 healthy machines.

Load: heavy. Priority: 1.
