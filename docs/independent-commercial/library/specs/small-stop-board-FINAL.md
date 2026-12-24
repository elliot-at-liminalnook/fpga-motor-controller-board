# Final verdict on the small stop board

On [version 5](small-stop-board.md), 2026-12-23. Reading and hand sums only. No hardware step is approved.

**Ready for the light logic check: yes. Ready to draw: no.** Nobody has reviewed version 5's repairs.

*A, B:* two permission wires. The stop button opens both, the computer drops B. *Latch:* remembers a stop. *Pulses:* the drive's sign that it is well.

## What single failure still leaves the motor on?

1. **A drive that ignores its reset.** At 60 A it overpowers the closed brake: 92 against 60 N·m. A bench joint has its own supply switch; a shared branch needs the main contactor, about 0.31 s.
2. **A wrong push with healthy pulses.** Brake open, until the computer notices.
3. **Torque without pulses while a drive wakes.** Brake closed but overpowered, until the computer sees motion: about 58 mm.

A shorted minus-side switch or clamp slows the brake: the hand drops 128 to 184 mm, not 16.

## Cases the check must contain

No computer reaction. **OK** = motor off, brake closed fast, stop remembered. **ON** = motor on until B drops. *Silent* = the drive freezes.

| Planted | Button | B dropped | Silent |
|---|---|---|---|
| Nothing; A, plus switch or one timer stuck | OK | OK | OK |
| B stuck high | OK¹ | **ON, open** | OK |
| Button's shared B line high | OK¹ | OK | OK |
| Latch stuck, or ARM low | Not remembered | Same | **ON,** closed |
| Quiet gate stuck | OK, late memory | Same | **ON,** closed |
| Minus switch or clamp shorted | Off, **slow** | Same | Same |
| First reset transistor or its 3.3 V lead dead | OK | OK | **ON,** closed |
| Second reset transistor dead | OK | OK² | OK |
| Reset lead broken | OK if program alive | Same | **On,** closed³ |
| Drive ignores reset | **On,** closed³ | Same | Same |
| Health wire broken, noisy | OK | OK | **ON, open** |
| Wrong push, healthy pulses | OK | OK | Never silent: **ON, open** |
| A or OPEN touches B | OK | **On, open**⁴ | OK |
| Torque without pulses, waking | Off, closed | Same | **ON,** closed |
| Pulses stop during ARM pulse | – | OK | **ON,** closed |
| Board loses power | OK | OK | OK |

¹ Not remembered before the first pulses. ² Before them, up to 170 ms late. ³ Dropping B does not help; on the bench the supply cut does. ⁴ Until A or OPEN falls too.

**Also:**

- ARM held or bouncing: one start at most. With B low: none. 5 µs of noise: none.
- B low while waking: 10 ms is not remembered, 300 ms is.
- Every gate input broken on its own.
- Everything again with a computer answering in 5 ms. Only the slow brake, and on shared branches the two ³ rows, may stay bad. When it notices lying pulses is unknown.

**Any other "on", or an open brake after a press, stops the design.**

## Recommendation

| Stage | Choose | How sure |
|---|---|---|
| (a) Bare motor | **Neither.** Low current limit and a hand switch that cuts the supply | High |
| (b) First loaded joint, nobody in reach | **Both, as one board:** the watching board with the guard's reset paths and latch in plain hardware | About 7 in 10 |
| (c) Robot | **The same board per joint,** plus branch switches and main contactor | High that it is needed, low that it is enough |

- **Not the guard alone:** 29 parts against 22, and it misses wrong pushes.
- **(b) departs from the [judges' vote](../debates/relay-or-boards-FINAL.md),** made before parts were counted. At most 10 bad of 44 runs with lying pulses ([queue](../QUEUE.md), job 3) would bring the guard back.
- **No loaded joint** before the drive patches are cleared and the start lock is written.
