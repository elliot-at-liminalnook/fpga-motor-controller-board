# Final: buy moteus drives, and draw no copy yet

*Third judge, 2026-12-23, reading only. Project numbers are simulation or estimates. Nothing was built or measured.*

## The vote

**3 to 0: buy, and test the stop on a bought x1 before drawing a board.** A **changed copy** is our own board, edited from the maker's files.

All three are highly confident on buying first, and only medium that an x1 copy stays unnecessary ([first](drive-bought-or-copy-VERDICT.md), [second](drive-bought-or-copy-VERDICT2.md)). We read the same pages, so this is agreement, not three proofs.

## Conditions

No bought drive carries a load until:

1. The **lock** (our rule that a restarted drive refuses motion until it gets a stop) closes after every restart.
2. The reset stop passes on a real board.
3. An unplugged reset lead is found before motion.
4. The brake and supply cut work.

Buying still needs the owner's written yes.

## Why

- **The copy's gain is narrow.** It stops a drive whose program is wrong, and also stops if its wire falls out. The bought reset pin does only the first.
- **Speed is no reason.** Reset takes about 15 µs in simulation, the brake 24 to 32 ms.
- **The price is about 900 extra hours** (2,800 − 1,900) to a two-joint arm. *Estimate, low confidence on size* ([SCHEDULE](../../topics/SCHEDULE.md)).

## Where the judges differ

| Point | First | Second | My finding |
|---|---|---|---|
| Does a copy need the lock too? | Says only that it needs our checks | Yes | **Yes, by code reading.** The copy's stop memory is set when the processor raises its enable pin ([FORK](../../topics/FORK.md)). The firmware does that while starting the motor (`bldc_servo.cc:346`, `drv8323.cc:118`). Medium confidence: not simulated after a restart |
| Is an unplugged lead solved? | The stop board is designed to see it | An open resistor can still look healthy | **No.** The board is unbuilt. Test the stop at every start |
| When do costs draw level? | Nearly, if design time is free | If an hour is worth about $13 *to* the owner | Both rest on guesses |

## What to do now

1. Keep the copy on paper. Save the maker's files and licence at commit `dfd74db`.
2. Add the one-line lock repair. Make the emulator report a pin reset correctly, then test it there.
3. Fix our host program: its normal start opens the lock, and a second start does not set the position again ([review](../followup/lock-after-reset-REVIEW.md)).
4. Say in FORK that a restarted copy probably needs the lock too.
5. Let the c1 noise test ($298, 12 h) decide the finger copy separately.

## Cheapest evidence that would reverse this

| Experiment card | |
|---|---|
| Question | Does reset stop a frozen x1 every time, and does it stay off? |
| Why | It is the main reason for an x1 copy |
| Method | Bare board, no motor, current-limited supply. Freeze the program, pull reset 100 times, record the gates. Release it while motion orders continue |
| Expected by hand | Off in about 15 µs. Switching after 32 to 59 ms without the repair, none with it |
| Changes our minds | One miss or a stop over 100 µs, **and** a simple fix that also fails |
| Load, priority | Hardware, high. Cost not worked out |

**100 clean pulls still allow a true miss rate near 3%** (3 ÷ 100, 95% confidence). The test can reject the reset pin, not prove it dependable.

If only the lock fails, a copy may fail the same way.

After this test, an owner who values the design work itself may fairly choose the copy.
