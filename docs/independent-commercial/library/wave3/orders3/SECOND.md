# Who may move the robot: which design changes stand

*2026-12-23. Count of reviews [1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md) of the [report](REPORT.md). Two votes keep a change. Nothing was built, run or measured; joint numbers are estimates. Not a safety assessment. Code paths start at `independent/commercial/`.*

**All six changes stand, five of them corrected. As written, the text rule blocks a stop, the count rule can lock a joint out, and the adapter lock can miss a forgotten program.** "Confirmed" means I reopened the code.

## Changes that stand

**1. Drive: while running, refuse orders without a valid number (findings 1 to 3). 3 of 3, corrected.**
- The text channel may read and stop (`d stop`), nothing else (3 votes).
- While stopped: close it too, or read settings back before each start (one vote each).
- Refuse every unnumbered register write: some move the position reference at once (one vote; confirmed).
- Evidence: `vendor/moteus/fw/board_debug.cc:441`, `moteus_controller.cc:818-835`.
- Affects: `topics/PATCHREVIEW.md`.

**2. Drive: always obey a stop; only a valid number or the board restarts the count (4). 3 of 3, corrected.**
- After a planned stop the board starts again *without* resetting the drive; a restarted program stays refused.
- So the drive forgets the number when its stop wire closes again (one vote; board code confirmed).
- Without the board, only a power cycle clears it: a bench step (2 votes).
- Replaces part of `library/orders/SECOND.md`, change 1.
- Evidence: `studies/boardfirmware/fw/decide.h:44`; `stopboard.c`, `sb_wires`.
- Affects: `topics/PATCHREVIEW.md`, `topics/BOARDFIRMWARE.md`.

**3. Board: measure a slow speed limit over more than 5 ms; choose limit, window and filter together (6). 3 of 3, corrected.**
- With 0.625 rad/s allowed and a 0.9 limit, 5 ms leaves less than one angle step of room.
- In a full-torque runaway, 10 ms costs about 10 mm more travel and 20 ms about 26 mm, not 3 (one vote; sums rechecked).
- Evidence: `stopboard.c:109-126`; MA600 Rev 1.0, page 7.
- Affects: `topics/BOARDFIRMWARE.md`.

**4. If key and held button are built: losing HANG while hanging must lock (5). 2 of 3.**
- Cheaper rival (one vote): a button in the stand's plug needs no bridge.
- Affects: `library/followup/stop-button.md`.

**5. Computer: one program owns the adapter and listens 1 s before a start (11). 3 of 3, corrected.**
- It takes orders from one source only (one vote).
- First look for programs that already have the port open (one vote). The lock blocks only later ones.
- Affects: `openstack/path/live.py`.

**6. Tie the start request to this button press (8). 2 of 3, corrected.**
- Guard the open-brake order too: a start alone opens no brake (confirmed, `decide.h`, `S_READY`).
- Affects: `topics/BOARDFIRMWARE.md`.

**7. Pages to correct**
- `library/guide/safety-B.md:84`: 1.5 turns/s does not hold 0.25 m/s; the push ends at 0.59 (3 of 3).
- `topics/STOPBOARD.md:244`: a restart needs the start button (3 of 3).
- `topics/BENCHDAY.md`: without the board, a software stop does not last; use the supply switch (2 of 3).

## Clashes settled

- **Restart time (4):** at our 20 kHz, 256 / 20,000 = 12.8 ms, plus up to 3 ms of waiting: **13 to 16 ms, 2 to 3 mm**. With the gate driver off first, up to about 21 ms and 5 mm.
- **Unnoticed gap (3):** 0.20 rad is no ceiling with uneven senders (2 votes).
- **MIT program (9):** it uses switch positions, not a start press.

## Changes that fell

- **"No motion orders from the network":** 1 of 3. A keyword search of `openstack/` found no network input..
- **`joint-mechanics.md:87` as a contradiction:** the smaller filter matters little (2 votes).

## Undecided

| Question | What settles it |
|---|---|
| Window of 10 or 20 ms? Only 10 fits today's memory | Card B with both, plus noise and a fast chip clock |
| Is a 2.3 rad/s limit safe over 5 ms? | Card B at 2.0 rad/s |
| Slow tests: send `velocity_limit`, or set 1.0 with fade 0.5? | Emulator: wrong order, then runaway |
| Does the adapter show its own sent orders? | Its source code |
| Key, or button in the plug? | The owner |
