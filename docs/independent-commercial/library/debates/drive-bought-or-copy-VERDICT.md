# Verdict: buy one moteus and test its stop before drawing a copy

*Judging [side A](drive-bought-or-copy-A.md) and [side B](drive-bought-or-copy-B.md), 2026-12-23. Reading only. Project numbers are simulation or estimates.*

**Buy. Do not start a changed copy now.** A **changed copy** is our own board made by editing the maker's files.

| Question | Answer | How sure |
|---|---|---|
| Buy before copying? | Yes | High: both sides end there |
| Will an x1 copy (arms, legs) stay unnecessary? | Probably | Medium: no real chip tested |
| Will a c1 copy (fingers) stay unnecessary? | Open | Low: its noise is unmeasured |

## What decided it

**1. The copy orders a stop better. It does not stop more kinds of damage.**
- It works with a wrong program and keeps the turn count. The bought reset pin does only the first.
- Neither stops a failed driver chip or shorted transistor. Both need the brake and supply cut.
- *Source:* [FORK](../../topics/FORK.md), "It does not cover everything"; [RESETSTOP](../../topics/RESETSTOP.md), "What the reset does not cover". *Type:* our simulation. *Confidence:* medium.

**2. Side B's strongest point shrinks once the stop board is counted.**
- B says a drive with its reset lead unplugged runs on silently. True of the drive alone.
- Our stop board is designed to see it: a good lead reads 86 to 93% of the drive's 3.3 V, a broken one 0%. The stop is weaker until repaired.
- B's other point stands: after reset is released, a motion order can restart the motor in 32 to 59 ms. The repair is one line, and a [second reader](../followup/lock-after-reset-REVIEW.md) found no way round it.
- *Source:* [STOPBOARD](../../topics/STOPBOARD.md), "Reset lead"; [lock study](../followup/lock-after-reset.md). *Type:* our design, code reading. *Confidence:* medium, the board does not exist.

**3. The copy costs about 900 extra hours to a tested two-joint arm.**
- 2,800 − 1,900 = 900 h, or 60 weeks at 15 h a week.
- B is right that this is net: the model charges a copy only 60% of the watching board (`studies/schedule/model.py:133`).
- *Source:* [SCHEDULE](../../topics/SCHEDULE.md). *Type:* estimate. *Confidence:* high on direction, low on size.

## Corrections to both sides

- **A's 16% is a different event:** the reset lead *and the supply cut* both failing (`model.py:80-86`, `:143`).
- **B's "no firmware needed" covers stopping only.** The model charges a copy the same 150 h for our checks.
- **If design time is free, money does not decide:** $89,200 against $90,900 is inside the guesswork. An owner who enjoys design can fairly choose a copy, after the test.

## The cheapest evidence that would reverse this

| Experiment card | |
|---|---|
| Question, and why | Does the reset pin dependably stop a frozen, bought x1, and does it stay off? If so, the x1 copy loses its main reason |
| Method | Bare board, no motor, current-limited supply. Unpowered, check by meter that debug pin 2 is not ground. Freeze the program, pull reset 100 times, record the gates. Release reset while motion orders continue. Unplug the lead and read its voltage |
| Expected by hand | Gates empty in about 15 µs. Restart in 32 to 59 ms without the repair, none with it. Unplugged lead reads 0% |
| Would change our minds | A stop over 100 µs, a restart despite the repair, or a broken lead that reads healthy, **and** a small fix that also fails |
| Load, priority | Hardware, high. Not priced; the c1 noise test is $298 and 12 h |

For fingers, the c1 noise test decides.

## What to do now

1. Keep the copy on paper. Save the maker's files and licence at commit `dfd74db`.
2. Add the one-line lock repair to the patches. Fix how the emulator labels a pin reset, then test it there.
3. Repair our host program: its normal start opens the lock, and a second start does not set the position again.
4. Do the card above before any loaded joint. Buying still needs the owner's written yes.
5. Spend design hours on the brake and supply cut; both routes need them.

## Not covered

A bare-board pass shows nothing about a loaded joint, motor noise or a damaged drive. No stop here holds a load or protects people.
