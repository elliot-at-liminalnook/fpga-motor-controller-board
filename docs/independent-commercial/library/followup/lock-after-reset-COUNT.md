# Lock after a reset: count of three reviews

**2026-12-23. Desk review; nothing was run.** Reviewer 3 voted before reading the [review](lock-after-reset-REVIEW.md) (vote 1) and [vote 2](lock-after-reset-VOTE2.md).

**Result: close the lock in `Boot()` after every start. All three agree, and none found a way round it in the source.**

J:n is a line of `independent/commercial/joint/image/combined/joint.patch`. A dash means no view on the change itself.

## Changes that stand

| # | Final wording | Votes 1/2/3 | Evidence | File affected |
|---|---|---|---|---|
| 1 | In `Boot()`, close the lock always. Never decide by reset flags | yes/yes/yes | J:879 tests two watchdog flags; the pin has its own (RM0440 Rev 9, p. 327) | `joint.patch`, four sets in `studies/patchreview/combined/` |
| 2 | Open the lock at the end of `Command()` | yes/yes/yes | J:65 opens it before the old order is replaced. Tidy, not urgent | Same |
| 3 | Copy the flags before clearing; add one read-only register with flags and "locked" | –/yes/yes | J:142 shows fault 63 only after a motion order | Same |
| 4 | Emulator: mark a lead reset as a pin reset **before** testing | yes/yes/yes | It sets the window-watchdog flag, so today's test passes falsely | `studies/watchdog/prepare.py:262` |
| 5 | Send no motion during release until stop and position are done | yes/yes/yes | The stop board answers fault 63 with another reset | STOPBOARD step 4, host program |
| 6 | After a restart, find the lost turns from an output angle, or refuse a second `start`. **Do not just clear `_homed`** | fault only/yes/yes | `start` declares that the joint stands at `q0_rad`; false once it has moved | `openstack/interface/bot.py`, `core.py` |
| 7 | Never send "stop all drives" while a joint starts | –/yes/yes | Any stop opens the lock (J:65) | Host program |
| 8 | Say "stays off after a *watchdog* reset only" until change 1 is in | finding 1 upheld by all; wording itself: 3 only | J:879 | `topics/WATCHDOG.md:145` |
| 9 | Board resets a frozen drive after 3.2-3.7 ms, not 3.5-4 | –/yes/yes | 0.23 ms lapse + six 0.5 ms steps + up to 0.5 ms | `lock-after-reset.md`, sum B |

**Cost of change 1:** one stop per start. After a supply dip the drive also stays off, so the brake must catch the joint.

**Order:** 4, card A on today's patch (it should fail), 1, card A again. Do 6 before any joint can leave its starting angle.

## Changes that fell

- **Add only the pin flag to the test.** No votes. Power-on and brown-out look alike.
- **Open the lock only for a number made at this start.** One against (3), none for. Larger patch; 5 and 7 cover the known cases.

## Undecided

| Change | Votes | What settles it |
|---|---|---|
| Keep the stop wire open in "ready" until the position is set | –/yes/unsure (needs a new host message, partly repeats 1) | Card E. The wire must close while still in "ready": the first pulse takes 15.8-22.1 ms, the board allows 20 |
| Fault 63 text: "restarted, send stop first" | 3 only | No test needed; the old text becomes wrong with change 1 |
| Set the position **before** the stop, so the lock holds until the turn is known | 3 only, new | Registers 0x130/0x131 bypass `Command()` (`moteus_controller.cc:818`). Add to card A |
| Stop board learns the turn only after the position is set | 3 only, new | `stopboard.c:196` keeps the turn from the first report. A turn corrected later in the drive shifts it 0.419 rad; the limit is 0.065. Add to card E |

**Unknown on a real chip:** whether a watchdog reset also sets the pin flag, the delivered option word, the time to `Boot()`. None changes the result.
