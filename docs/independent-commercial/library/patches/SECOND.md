# Moteus patches, final count: eight changes stand, most of them narrower

**2026-12-23. Three reviewers voted; two votes keep a change.** Where they clashed, I opened the code. Nothing was run, built or measured.

**First: lock the drive after every start, and start it in a fixed order.** Votes are for–against; "c" counts votes with a correction.

## Changes that stand

| # | Final wording | Votes | Evidence | Affects |
|---|---|---|---|---|
| 1 | **Lock after every start.** The computer then sends stop, settings, position, and only then motion. | 3–0, 2c | `joint.patch:879` tests 2 of 7 reset causes. | `first.patch`, WATCHDOG, STOPBOARD |
| 2 | **Keep the stop wire open after a reset until the position is set.** This needs an extra stop board state. | 2–1 | `stopboard.c:141-146` closes it as the reset is released. | `stopboard.c`, STOPBOARD |
| 3 | **Compare settings at every start, guards and limits included.** Give no joint address 1, where a damaged drive falls back to (2 votes). | 3–0, 1c | `conf.py` compares listed names only. The robot file I opened lists no guard and uses address 1. | `openstack/path/conf.py`, robot files |
| 4 | **Never answer with more bytes than the type asked for.** Refuse the read where a smaller type makes no sense. | 3–0, 1c | `micro_server.cc` checks the asked size but writes the real one: 68 bytes in a 64-byte frame. | `motor.patch`, `motor-and-check.patch`, `joint.patch` |
| 5 | **Repair the emulator before any lock test:** a pin reset sets only the pin flag. | 3–0, 1c | `prepare.py:262-266`; `joint.rs:93` gets the watchdog flag. | `studies/watchdog/prepare.py`, virtual joint |
| 6 | **Never use a mode that ignores silence:** current, zero-velocity, PWM, voltage, or a position order without a timeout. | 2–1, 1c | `bldc_servo_control.h:1805-1808`. MEASURE rule 8 bans only part of this. | MEASURE, PACKAGE, FAULTWIRE |
| 7 | **Report a fault if the stop wire, health wire, permission or current check is not set.** Leave out the reflex and rules 74 and 75. | 2–1, 1c | All start switched off. | patches, PATCHREVIEW |
| 8 | **Keep rules 74 and 75 off for first motor tests.** Before use on a loaded joint, run them after the voltage write and stop on NaN ("not a number"). | 2–1, 2c | Healthy steps take 4,561–4,566 cycles; the deadline is 4,250. The write was never logged. | WEAKOUT, `settings.py` |

**No change needed:** the current check stays at 2 times, field weakening off (2–1). CURRENTCHECK already says so, tested at 15 kHz, not our 20 kHz.

## Clashes settled in the code

- **Does the lock replace change 2?** No. Any stop opens the lock, even with the position unknown.
- **Does the health wire replace change 7?** Partly. Losing it keeps the brake shut. The other three are lost silently.
- **Can change 4 refuse?** Yes. The library drops the partial answer and sends an error.

## Two traps in the start order

- **Fault 63.** A motion order to a locked drive causes it. From about 150 ms after release, the stop board answers with another reset (`stopboard.c:121-123`, `decide.h:58`).
- **Turn count (my reading, not reviewed).** The board notes the drive's turn count at its first report (`stopboard.c:196`). Setting the position later may look like a mismatch and cause a reset. Change 2 should make the board count again.

## Changes that fell (one vote each)

| Change | Why |
|---|---|
| Firmware timeout for current mode | The ban is free, and required permission covers it. |
| Checksum in saved settings | The comparison finds the same loss. |
| "Room" 0 for a hot winding | Rule 74 acts first, at 50 A × 0.0351 Ω = 1.8 V. |
| Reflex direction, limits, retreat | It is off. Repair it before first use. |
| Health wire redesign | Only the page is wrong: the pulse shows mode, not torque. |

## Undecided

**Hardware steps are proposals, not approved procedures** ([status](../procedures/README.md)).

- **15 kHz instead of moving the rules (1 vote).** The deadline becomes 5,667 cycles, but PACKAGE chose 20 kHz for power reserve. Log the write at 20 kHz and work out the ripple heat at 15 kHz.
- **Does the lock survive the board's reset?** Time a restart on a bare board.
- **Compare all settings or a short list?** Time reading the full 78 kB.
- **Do the traps occur?** Run the stop board's program against a locked drive in the emulator, after change 5.
