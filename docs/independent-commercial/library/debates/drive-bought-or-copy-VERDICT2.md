# Second verdict: buy moteus drives, and do not start a copy

*Independent judge, 2026-12-23, reading only. Project numbers are simulation or estimates. Nothing was built or measured.*

## Decision

**Buy, and test the stop on one bought x1 before drawing a board.** A **changed copy** (our own board, edited from the maker's files) stays a fallback.

**How sure:** high on buying first; both sides want that test. Medium on never needing a copy: no real chip was tried.

## Deciding facts

**1. The copy still needs our firmware repair.**
- The copy's stop memory is set again when the processor raises its enable pin ([FORK](../../topics/FORK.md)). The maker's firmware raises it on a motion order (`bldc_servo.cc:347`).
- So a restarted copy with its run wire back on should also start on the next motion order.
- *Type:* my code and page reading, not simulated. *Confidence:* medium.

**2. An unplugged reset lead is no longer silent on paper.**
- Our written stop board sees it and closes the brake ([STOPBOARD](../../topics/STOPBOARD.md), "Reset lead"; `decide.h`, `W_LEAD`).
- **Still open:** that lead cannot stop the motor. An open resistor on the stop board looks healthy ([review](../code-joint/boards-REVIEW.md), bug 1), and a lost ground is undecided ([open](../open/SECOND.md)). Test the stop at every start.
- The copy is better here: a fallen wire stops it. A run wire shorted to a supply defeats that.
- *Type:* code reading. *Confidence:* medium.

**3. The lock repair is one line and survived review.**
- Without it (the drive locked after every start), switching can begin 32 to 59 ms after reset is released. A reviewer found no way round it ([review](../followup/lock-after-reset-REVIEW.md)).
- **Limit:** any stop message opens the lock. The robot computer must set the position before motion ([patches](../patches/SECOND.md)).
- *Type:* code reading. *Confidence:* high for the source.

**4. The copy costs about 900 hours more, net.** Side B is right: the model already credits its smaller watching board (`model.py:133`).
- *Type:* estimate. *Confidence:* low on the hours.

**5. The copy's few wins rest on a kind assumption.**
- Only bought drives can fail the model's stop test. That explains 96% of the copy's arm wins and 89% of its leg wins ([review](../code-studies/shake-REVIEW.md), bug B).
- With free design time, two corrections move the bought lead from $1,677 to about $2,900.
- *Type:* estimate. *Confidence:* medium.

**6. Speed does not decide.** Neither stop holds a load, and the brake needs 24 to 32 ms.

## Where side B is right

- Reset loses the motor's turn count.
- Our firmware stop wire keeps it, but is unproven. On an n1 r1.2 it may ignore an ordinary stop ([field](../field/SECOND.md), finding 8).
- Learning board design is a fair reason to copy.

## What would reverse it

| Result | Then |
|---|---|
| Reset misses once in 100 pulls, or takes over 100 µs, and a simple fix fails | Copy the x1 |
| The repaired lock lets motion through, and a second repair fails | Test a copy the same way first |
| A bought c1 has over about 6 to 8 mA of slow noise, and gentle force matters | Copy the c1 only ([WHERE-CUSTOM](../../WHERE-CUSTOM.md)) |
| A design hour is worth about $13 *to* the owner | The copy draws level ([SHAKE](../../topics/SHAKE.md)) |

**Test first (hardware, high priority):** bare x1, no motor, current-limited supply. Freeze the program and pull reset. Then release reset while motion orders continue. Expected: off in about 15 µs, and no switching with the repair.

## Not covered

Prices and stock were not rechecked. Nothing here protects people.
